# CEM vs random-shooting MPC (mock)

**CPU、合成 mock、10 eval episodes；不是 TD-MPC2/Dreamer。**  
Round 126 的 MLP 动力学 + random shooting 只到 82.7（PPO 92.9）。本轮加 **CEM**，看优化器能否弥补模型误差。

## 1. 设计

- 数据/模型与 `mb_mpc_mock` 相同：200 episodes、base + 随机 residual，约 32k transitions；MLP 256 预测 `[Δobs, reward]`，50 epochs。
- 评估三种：
  - `base`：零 residual；
  - `random`：N=128、H=3、1 次采样，取 best；
  - `cem`：N=64、H=3、2 iterations、elite=8，取均值 first action。
- 10 episodes；指标 reward/progress/arrival/off-road/速度/`|lat|`。

## 2. 运行

```bash
cd experiments/rl_algorithms/mb_mpc_cem_mock
EVAL_EPISODES=10 ../../../envs/rl_smoke/bin/python run.py
```

日志：`run.log`。

## 3. 结果（10 episodes）

| 方法 | reward | progress | arrival | off-road | 速度 | \|lat\| |
|---|---:|---:|---:|---:|---:|---:|
| base | 80.3 | 100.4 | 10/10 | 0 | 6.23 | 0.034 |
| random (N=128) | 82.7 | 100.3 | 10/10 | 0 | 6.14 | 0.053 |
| CEM (64×2, elite 8) | **83.2** | 100.3 | 10/10 | 0 | 6.14 | **0.046** |

- CEM 比 random +0.5 reward，lateral 从 0.053 降到 0.046，速度不变。
- 仍远低于 PPO residual **92.9**；base 80.3。
- 所有条件 10/10 arrival、0 off-road；模型 val MSE ~0.013；总耗时 ~12.6 s CPU。

## 4. 结论

1. **CEM 只有小幅收益**（82.7→83.2）：优化器改了动作分布，但模型偏差/短 horizon/分布 shift 才是主瓶颈。
2. **random shooting 已抓住大部分收益**；CEM 主要改善 lateral，不改变“远不如 PPO”的结论。
3. **不是 TD-MPC2/Dreamer**：没有 latent、value function、ensemble/uncertainty、DAgger/在线数据聚合；不能据此评价 TD-MPC2。
4. model-based 仍 **P3**；第一栈仍 PPO/SAC residual + shield。

## 5. 坑

1. 同一模型/数据、单 seed、10 episodes；CEM 的 +0.5 不能做显著性结论。
2. CEM 超参只试了 64×2/elite 8；没有扫 N/iter/elite/std。
3. 奖励模型也是学的；终端/出界稀疏，预测可能不准。
4. 没有 ensemble/uncertainty，没有 CEM 的 warm start/轨迹平滑。
5. 动作后处理（mutex/rate limit）是隐状态；模型输入含 prev action，但不完全显式。
6. 不能把本结果当 TD-MPC2/Dreamer 的证据。

## 6. 下一步

- 加 ensemble + uncertainty penalty/保守 CEM，看能否改善 model bias。
- 用 MPC 自身数据做 DAgger/迭代训练。
- 或直接用 TD-MPC2 实现做对照；先验证 CARLA/r16 动力学模型误差。
- 仍 CPU-only，不接 CARLA；RL 主线回到 PPO α=.15 + shield。
