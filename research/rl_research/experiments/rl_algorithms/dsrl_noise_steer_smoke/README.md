# DSRL latent-noise steering smoke（多峰 bandit，3 seeds，CPU）

**不是官方 DSRL 代码，不是 r16/CARLA，不是性能 benchmark。** 验证 DSRL-NA 的核心链路：冻结一个 flow BC 策略，只在它的初始噪声空间 w 上训练 RL 策略（A-critic → W-critic 蒸馏 → latent actor），看能否把多峰行为导向 good mode。

## 1. 设计

- 复用 `fql_multimodal_smoke/` 的多峰 contextual bandit：10 维状态、3 维动作；数据 50% good mode `a_good=0.7·tanh(s[:3])` / 50% bad mode `-a_good` + 0.08 高斯噪声；reward `1 - ||a - a_good||²`；10,000 transitions。
- **Step 1**：训练 flow-matching BC 策略（`FlowField`，Euler 10 步，1000 updates，batch 256，lr 3e-4），然后 **freeze**；原论文场景里这等价于已经训练好的 diffusion/flow BC policy。
- **Step 2**：DSRL-NA（按论文 Algorithm 1 的固定 MDP/bandit 简化）：
  - `Q_A(s,a)`：离线 MSE critic，`(s,a,r)` 数据；1000 updates，lr 1e-3，hidden 128；
  - `Q_W(s,w)`：在噪声动作空间 w 上蒸馏 `Q_A(s, flow(s,w))`；w 在 actor 有界支撑 `[-1.5,1.5]^3` 均匀采样（论文 Algorithm 1 用 `w~N(0,I)`；这里用 uniform 覆盖 actor 输出范围，属于 toy 简化）；
  - `π_W(s)=1.5·tanh(MLP(s))`：maximize `Q_W(s, π_W(s))`；
  - DSRL 共 1000 步，每步依次更新 Q_A / Q_W / actor；**flow 权重从不更新**，无 BPTT。
- 评估 2000 个状态，固定 seed 123：`w~N(0,I)` 的 base flow 策略 vs `w=π_W(s)` 的 steered flow 策略；另在 2048 个随机动作上检查 Q_A 与真实 reward 的 Spearman。
- 3 seeds；每 seed 约 4.3–5.4 s，合计 14.15 s CPU。

## 2. 运行

```bash
cd /home/husky/IdeaProjects/ivfc2026/research/rl_research/experiments/rl_algorithms/dsrl_noise_steer_smoke
CUDA_VISIBLE_DEVICES="" \
  /home/husky/IdeaProjects/ivfc2026_data/envs/rl_research_envs/rl_smoke/bin/python run.py
```

日志：`run.log`。

## 3. 结果（3 seeds mean）

| 指标 | base flow（w~N(0,I)） | DSRL steered（w=π_W(s)） |
|---|---:|---:|
| good-mode success | 0.490 | **1.000** |
| MSE to good action | 0.9803 | **0.0260** |
| Q_A(s, action) mean | -0.048 | **0.999** |
| Q_A Spearman vs true reward | — | 0.981 |
| actor |w| mean | — | 0.882 |

逐 seed：

- base success：0.503 / 0.476 / 0.491；steer success：1.000 / 1.000 / 1.000；
- steer MSE good：0.0282 / 0.0265 / 0.0234；
- Q_A Spearman：0.982 / 0.981 / 0.981；
- qw_loss 0.00656 / 0.00866 / 0.00411；actor_loss -1.0308 / -1.0574 / -1.0259。

## 4. 结论

1. **DSRL-NA 链路在 toy bandit 上可跑通且有效**：冻结 flow 策略保持 50/50 多峰，base 成功率 ~0.49；只训练噪声空间里的 Q_W + actor，就能把策略导向 good mode（success 1.000，MSE .98→.026，Q_A .-05→1.0）。
2. DSRL 的“steering”确实是**改噪声分布**，不是修改 flow 权重；actor 平均 |w| .88 落在 ±1.5 内，说明 actor 学到有限的噪声偏移。
3. 这是一个非常容易的静态 bandit：noise 维度 3 与动作维度相同、无 dynamics、无 OOD 约束、无 steerability 限制，所以 1.000 不代表真实控制/机器人任务；论文在 Robomimic/Gym/OGBench/真机上的优势来自更复杂设置，也有失败任务（如 antmaze-giant、puzzle-3x3）。
4. 和 FQL 对照：同一个多峰 bandit，FQL 改策略权重（one-step 蒸馏）且会 Q 漂移；DSRL 冻结 flow，只学噪声空间 RL，天然不破坏 BC 多峰。两者都只证明链路，不是 IVFC 结论。

## 5. 坑 / 注意

1. **不是官方实现**：官方 `ajwagen/dsrl`（CoRL 2025）依赖 DPPO fork + SB3 fork + diffusion checkpoints；本 smoke 是 PyTorch 简化版，MDP/bandit、无 DDIM、无 online rollout、无 SAC 熵、无 target critic、无噪声 aliasing replay。
2. 论文 Algorithm 1 的 Q_W 蒸馏用 `w~N(0,I)`；本 smoke 用 `w~Uniform[-1.5,1.5]^3` 覆盖 actor 的有界输出，避免 actor OOD 利用；两者不完全等价。
3. 无 `action_magnitude`/UTD=20 的正式调参（只固定 1.5/1 update per step）；无 DSRL-SAC 对照。
4. 无成本/安全约束、无 shield；没有 r16 数据、没有 CARLA、没有 GPU。
