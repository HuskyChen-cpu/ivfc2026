# Cost-critic PPO mock smoke：双 critic + Lagrangian λ

**目的**：对比上一轮 `lagrangian_ppo_mock` 的“reward penalty”做法，验证 **独立 cost critic + cost GAE + λ warmup/上限** 是否能更稳地处理约束。  
**环境**：`mock_ivfc_env` 玩具车道保持，3 维 `throttle/brake/steer`；CPU。  
**不是 benchmark**：动力学/奖励/cost 都是玩具，只有 3 个 seed。

## 1. 实现

- Actor：MLP 64×64 → 高斯均值 + 可学习 `log_std`；tanh-squash 到动作范围。
- 两个 critic：`V_r(s)`、`V_c(s)`，各自 MLP 64×64。
- 分别对 reward / cost 做 GAE：
  - `A_r = GAE(r, V_r)`，`A_c = GAE(c, V_c)`；
  - 策略优势：`A = A_r - λ * A_c`，minibatch 归一化后做 PPO clipped surrogate。
- 损失：`L_pi + 0.5 L_Vr + 0.5 L_Vc - 0.01 * entropy`。
- λ 更新（每个 rollout）：
  `λ ← clip(λ + η * (mean_cost - budget), 0, λ_max)`
  - `η=0.02`，`budget=0.10`，`λ_max=3.0`；
  - 前 5 个 rollout 不更新（warmup）。
- cost 定义：`speed > 6.0 m/s`（玩具限速）；baseline 也会违反，便于观察约束效果。
- 训练：100k 步 / seed，rollout 2048，epochs 6，minibatch 64，γ=0.99，GAE λ=0.95，lr=3e-4。

## 2. 运行

```bash
cd experiments/rl_algorithms/cost_critic_ppo_mock
../../../envs/rl_smoke/bin/python run.py          # seed 0
SEEDS=1,2 ../../../envs/rl_smoke/bin/python run.py
SEEDS=0,1,2 ../../../envs/rl_smoke/bin/python run.py
```

日志：`run.log`（seed 0）、`run_seeds12.log`（seed 1/2）。

## 3. 结果（2026-12-11，3 seeds，100k 步/seed）

| 模式 | reward mean±std | speed cost/step mean±std | 平均速度 | progress | λ |
|---|---:|---:|---:|---:|---:|
| baseline | 60.9 ± 6.1 | 0.901 ± 0.002 | 6.79 | 48.1 | 0 |
| constrained | 81.0 ± 5.6 | 0.575 ± 0.390 | 5.95 | 49.2 | 0.266 ± 0.021 |

逐 seed 的 constrained cost：`0.027 / 0.790 / 0.908`；baseline 三个 seed 都在 `0.90` 左右。

**结论：**

1. cost critic + 独立 cost GAE 比上一轮“直接 reward penalty”稳定：3 个 seed 的 reward 都高于 baseline（73.1–85.5 vs 55.7–69.5），没有出现 fixed λ 那种崩溃。
2. 但**约束满足不可靠**：只有 seed 0 把 cost 降到 0.027；seed 1/2 仍在 0.79/0.91，远高于 budget 0.10。
3. λ 收敛到 ~0.27，可能太小；`A_c` 与 `A_r` 的尺度没有分别归一化，`λ*A_c` 的实际权重不足。
4. 平均速度从 6.79 降到 5.95，说明策略确实在减速，但“6.0 限速”是硬阈值，速度在 6.0 附近抖动就会产生高 cost。

## 4. 与上一轮 naive penalty 的对比

| 做法 | 稳定性 | 约束效果 | 问题 |
|---|---|---|---|
| reward - λ*cost，λ 由 rollout cost 更新 | 差，fixed/adaptive 都崩 | 无 | λ 棘轮、无 cost critic、惩罚过强 |
| 双 critic + cost GAE + λ warmup/上限 | 好，3 seeds 都学到更高 reward | 部分（1/3 seed 达标） | λ/A_c 尺度不足、硬阈值抖动 |

## 5. 对 IVFC 的启示

- 约束 RL 至少需要 **cost critic + 独立 cost advantage**；只加 reward penalty 不够。
- `A_c` 要单独归一化（或给 cost 一个尺度系数），否则 `λ` 的物理意义不清晰。
- λ 要有 warmup、上限、可能的衰减；budget 要按 episode 长度/场景归一化。
- cost 阈值不要贴在策略工作点附近（如限速 6.0 而目标速度也是 6.0），否则 cost 噪声大；IVFC 的碰撞/出界是稀疏事件，反而没有这个问题，但需要足够的事件样本。
- 评估必须报告 cost 分布 + 逐 seed，不能只看均值。

## 6. 下一步

- 对 `A_r`、`A_c` 分别归一化，再扫 `λ`/`budget`/`λ_max`；
- 用 3–5 个 seed 重复，报告 mean±std；
- 把 cost 换成碰撞/出界的稀疏事件，检查 cost critic 在稀疏 cost 下是否还能学；
- 仍不接 CARLA、不占 GPU。
