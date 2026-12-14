# Brake-gain RMA in the stop task (mock)

**CPU、合成 mock、3 seeds；不是 CARLA benchmark。**  
Round 118 证明 brake gain 在 stop 任务里重要（2.5/3.5 全失败、≥5 全成功）。本轮问三个问题：

1. oracle policy 知道真实 brake gain 后，能否在低 gain 下停住？
2. 10 步 history MLP 能否估出 brake gain？
3. history-conditioned policy 能否接近 oracle？

结论先行：**brake gain 可辨识，但在当前 residual 权限/任务设计下不可执行（not actionable）**；oracle 和 nominal 行为几乎完全一样，history 也跟着 oracle，甚至估计很差时闭环也不变。

## 1. 设计

- 复用 `brake_task_mock` 的 stop 任务：50 m 后 target=0，成功=50–65 m 内 `speed<=0.75`。
- `nominal`：10 维观测，固定 `max_decel=5.0` 训练；
- `oracle`：11 维观测，追加 true brake gain，训练时每个 episode 随机 `max_decel ∈ [2.5,7.5]`；
- `history`：11 维观测，追加 10 步 history MLP 估计的 brake gain。
- nominal/oracle 各 200k，3 seeds；评估 `max_decel ∈ {2.5,3.5,5,6.5,7.5}`，20 episodes/条件。

## 2. 运行

```bash
cd experiments/rl_algorithms/brake_gain_rma_mock
NOMINAL_STEPS=200000 ORACLE_STEPS=200000 SEEDS=0,1,2 \
  ../../../envs/rl_smoke/bin/python run.py
../../../envs/rl_smoke/bin/python diag_gain_feature.py
```

日志：`run.log`（3 seeds）、`run_200k.log`（seed0）、`run_50k.log`（50k smoke）、`diag_gain_feature.log`。

## 3. 结果（3 seeds，20 episodes/条件）

### 3.1 闭环

| brake gain | method | success /60 | overshoot /60 | stop progress | final speed | reward | brake mean |
|---:|---|---:|---:|---:|---:|---:|---:|
| 2.5 | nominal | 0 | 60 | 65.10 | 2.34 | -38.6 | 0.0448 |
| 2.5 | oracle | 0 | 60 | 65.10 | 2.35 | -39.4 | 0.0446 |
| 2.5 | history | 0 | 60 | 65.10 | 2.35 | -39.3 | 0.0446 |
| 3.5 | nominal | 0 | 60 | 65.07 | 1.49 | -38.5 | 0.0490 |
| 3.5 | oracle | 0 | 60 | 65.10 | 1.52 | -39.4 | 0.0488 |
| 3.5 | history | 0 | 60 | 65.07 | 1.52 | -39.4 | 0.0488 |
| 5.0 | nominal | 60 | 0 | 63.47 | 0.66 | -20.6 | 0.0501 |
| 5.0 | oracle | 60 | 0 | 63.50 | 0.66 | -21.7 | 0.0501 |
| 5.0 | history | 60 | 0 | 63.50 | 0.66 | -21.7 | 0.0501 |
| 6.5 | nominal | 60 | 0 | 61.47 | 0.65 | -10.8 | 0.0445 |
| 6.5 | oracle | 60 | 0 | 61.50 | 0.65 | -11.6 | 0.0445 |
| 6.5 | history | 60 | 0 | 61.50 | 0.65 | -11.6 | 0.0445 |
| 7.5 | nominal | 60 | 0 | 60.40 | 0.71 | -5.6 | 0.0410 |
| 7.5 | oracle | 60 | 0 | 60.43 | 0.71 | -6.2 | 0.0410 |
| 7.5 | history | 60 | 0 | 60.47 | 0.71 | -6.2 | 0.0410 |

- **oracle（true gain）没有改善低 gain**：2.5/3.5 仍 0/60；高 gain 的 stop progress 与 nominal 几乎一样。
- **history ≈ oracle**，但 reward 略低 0.6–1.1；success/stop 基本不变。
- 所有条件 off-road 0、timeout 0。

### 3.2 Brake gain 估计

| 方法 | MAE |
|---|---:|
| nominal（固定 5.0） | 1.3399 |
| history MLP（10 步） | **0.0413 / 0.0476 / 0.9174**（3 seeds） |
| oracle | 0 |

- seed0/1 估得很准（~0.04–0.05），seed2 失败（0.917）；估计器不稳定。
- 但 seed2 的 history 闭环仍≈oracle：说明策略**没有真正使用 gain 输入**，估计好坏不影响动作。

### 3.3 Feature ablation

`diag_gain_feature.log`：oracle policy 在真实 `max_decel=5.0` 下，仅把观测里的 gain feature 改成 2.5 / 5.0 / 7.5：

```text
feature_gain=2.50 reward=-20.37 success=5/5 progress=63.47 brake_mean=0.0501
feature_gain=5.00 reward=-20.36 success=5/5 progress=63.46 brake_mean=0.0501
feature_gain=7.50 reward=-20.37 success=5/5 progress=63.46 brake_mean=0.0501
```

- 行为几乎完全一致：**policy 忽略 gain feature**。
- 这不是估计器的问题，而是 conditioning 没有变成可执行的动作差异。

## 4. 结论

1. **brake gain 可辨识，但不可执行**：10 步 MLP 能估到 ~0.04–0.05（seed2 失败），但 oracle 和 nominal 的低 gain 失败模式完全一样。
2. **oracle 是上限**：知道真实 brake gain 也没有改善 2.5/3.5 的 stop；说明瓶颈是 residual 权限/任务设计，不是观测。
3. **policy 忽略 gain feature**：feature ablation 三组动作/结果几乎相同；history 在 seed2 估错也不影响闭环。
4. **RMA 需要 actionability**：参数可辨识只是必要条件；还要“知道参数后会采取不同且可执行的动作”。drag 满足（高 drag 加油门），brake gain 在当前 stop 任务不满足（低 gain 需要更早/更重的刹车，但 residual 权限/奖励不允许）。
5. 与前面串起来：
   - drag：可辨识 + 可执行 → 正结果；
   - steer gain：可辨识 + 不需要 → 中性；
   - brake gain：可辨识 + 需要但不可执行 → 负结果。

## 5. 坑

1. 3 seeds；history MAE seed2 0.917 是明显异常，不能只报平均。
2. oracle 200k 可能仍不足以学会“提前刹车”；但 feature ablation 表明它连 gain 输入都没用，训练不足不是唯一解释。
3. stop 任务是 0.75 m/s rolling stop；0.3 m/s 全停在 Round 118 已 0/20，本轮未重复。
4. 只测了 20 episodes/条件；低 gain 全失败、高 gain 全成功，梯度很陡。
5. 没有测更大 brake residual 权限、提前刹车 target、或 base controller 改刹车；这些可能让 oracle 变得可执行。
6. 没有测 jerk/急刹舒适性。

## 6. 下一步

- **先修 actionability**：把 brake residual 权限调大（如 α_brake=.5/1.0），或让 target speed 提前降到 0（40 m），或给 base controller 加刹车；再重跑 oracle/history。
- 如果 oracle 在低 gain 下能成功，再检查 history 是否跟得上；否则 RMA 对 brake gain 没有意义。
- 把“可辨识 + 可执行”作为 RMA 的准入条件；只对既能估、又能改变动作的参数做 adaptation。
- 仍 CPU-only，不接 CARLA；RL 主线回到 PPO α=.15 + shield。
