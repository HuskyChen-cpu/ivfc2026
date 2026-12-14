# Learned dynamics + random-shooting MPC (mock)

**CPU、合成 mock、10 eval episodes；不是 TD-MPC2/Dreamer，也不是 CARLA benchmark。**  
最小 model-based 探针：用随机 residual 数据训练 MLP 动力学/奖励模型，再用 random-shooting MPC 选动作，验证“学模型 + 规划”在 mock 上是否可行。

## 1. 设计

- 数据：200 episodes、base controller + 随机 residual（std .4），约 32k transitions；输入 `[obs(10), action(3)]`，预测 `[Δobs(10), reward]`。
- 模型：MLP 256–256–256，50 epochs，batch 256，MSE；按 transition 随机 90/10 划分。
- MPC：H=3、N=128、residual std .3；每个候选从当前 obs 递归预测 3 步，奖励模型累加，选 first action；包含纯 base（零 residual）候选。
- 评估：10 episodes，base（0 residual）vs MPC；记录 reward/progress/arrival/off-road/速度/`|lat|`。
- 训练/评估全程 CPU；无 GPU。

## 2. 运行

```bash
cd experiments/rl_algorithms/mb_mpc_mock
EVAL_EPISODES=10 ../../../envs/rl_smoke/bin/python run.py
```

日志：`run.log`。

## 3. 结果（10 episodes，seed 123–132）

| 方法 | reward | progress | arrival | off-road | 速度 | \|lat\| |
|---|---:|---:|---:|---:|---:|---:|
| base（0 residual） | 80.3 | 100.4 | 10/10 | 0 | 6.23 | 0.034 |
| MPC（H=3,N=128） | **82.7** | 100.3 | 10/10 | 0 | 6.14 | 0.053 |

- MPC 比 base 高 **+2.4 reward**，速度更接近 target 6.0，但 lateral 略差（0.053 vs 0.034）。
- 远低于 PPO residual 的 **92.9**（之前 3 seeds/50k）；只说明“MLP 动力学 + random-shooting MPC”链路可跑，不能竞争 PPO。
- 模型 val MSE ~0.013（归一化目标）；训练/评估总耗时 ~10 s。

## 4. 结论

1. **最小 model-based 控制可行**：32k transitions 的 MLP 模型 + H=3/N=128 random shooting 能让 mock 车完成任务，并比 base 略好。
2. **但远不如 PPO residual**：没有 latent、value function、CEM、uncertainty、在线数据聚合/DAgger；模型在 MPC 自身分布上有 shift，lateral 变差。
3. **DDreamerV3/TD-MPC2 不能由此 smoke 代表**：这是玩具 MLP-MPC，不是 latent world model；真正的 TD-MPC2/Dreamer 需要更多工程/训练预算。
4. **IVFC 仍优先 PPO/SAC residual + shield**；model-based 作为二期 sample-efficiency 方向，前提是 CARLA 数据/模型误差可控。
5. 所有条件 10/10 arrival、0 off-road；差异是控制质量，不是安全。

## 5. 坑

1. 数据只来自随机 residual，覆盖窄；MPC 的动作分布会导致 model shift。
2. 奖励模型也是学的；终端/出界奖励稀疏，预测可能不准；MPC 里加了 heuristic terminal penalty。
3. 没有 uncertainty/ensemble，没有 CEM，也没有 receding-horizon 的模型更新。
4. 只测 10 episodes/单 seed；不能做显著性结论。
5. 动作后处理（mutex/rate limit）是环境隐状态；模型输入含 prev action，但不完全显式。
6. 没有和 TD-MPC2/Dreamer 代码对比；不能声称复现这些算法。

## 6. 下一步

- 加 ensemble/uncertainty + CEM，或直接用 TD-MPC2 实现做对照。
- 用 MPC 自身数据做 DAgger/迭代训练，减少 model shift。
- 在 CARLA/真实 r16 上先验证动力学模型误差，再谈 MPC。
- 仍 CPU-only，不接 CARLA；RL 主线回到 PPO α=.15 + shield。
