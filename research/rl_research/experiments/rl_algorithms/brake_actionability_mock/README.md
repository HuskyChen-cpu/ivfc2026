# Brake actionability: larger brake authority makes low-gain stops possible (mock)

**CPU、合成 mock、3 seeds；不是 CARLA benchmark。**  
Round 119 的 brake-gain RMA 结论是“可辨识但不可执行”：oracle 知道真实 brake gain 也救不了 2.5/3.5。本轮验证这是不是**刹车权限不够**导致的——把 brake residual 权限从 α=.15 提高到 **α_brake=.5**，重训 nominal/oracle/history。

## 1. 设计

- 任务同 Round 118/119：50 m 后 target=0，成功=50–65 m 内 `speed<=0.75`（rolling stop）。
- 动作：`a = base + [0.15*res_throttle, ALPHA_BRAKE*res_brake, 0.15*res_steer]`；本轮 `ALPHA_BRAKE=.5`。
- `nominal`：10 维观测，固定 `max_decel=5.0`；
- `oracle`：11 维观测，追加 true brake gain，训练时随机 `max_decel ∈ [2.5,7.5]`；
- `history`：11 维观测，追加 10 步 MLP 估计的 brake gain。
- nominal/oracle 各 200k，3 seeds；评估 2.5/3.5/5.0/6.5/7.5，20 episodes/条件。

## 2. 运行

```bash
cd experiments/rl_algorithms/brake_actionability_mock
ALPHA_BRAKE=0.5 NOMINAL_STEPS=200000 ORACLE_STEPS=200000 SEEDS=0,1,2 \
  ../../../envs/rl_smoke/bin/python run.py
ALPHA_BRAKE=0.5 ../../../envs/rl_smoke/bin/python diag_gain_feature.py
```

日志：`run.log`（3 seeds）、`run_ab05_200k.log`（seed0 screen）、`diag_gain_feature.log`。

## 3. 结果（3 seeds，20 episodes/条件）

### 3.1 Brake gain 估计

| 方法 | MAE |
|---|---:|
| nominal（固定 5.0） | 1.3399 |
| history MLP（10 步） | **0.1748 / 0.1825 / 0.4391**（3 seeds） |
| oracle | 0 |

- 比 Round 119 的 seed0/1（~0.04）差；策略刹车更多/更平滑后，10 步窗口的估计反而更 noisy。

### 3.2 闭环

| gain | method | success /60 | overshoot /60 | stop progress | reward | brake mean |
|---:|---|---:|---:|---:|---:|---:|
| 2.5 | nominal | 60 | 0 | 57.57 | 8.2 ± 0.9 | 0.1327 |
| 2.5 | oracle | 60 | 0 | 57.23 | **10.1 ± 0.7** | 0.1336 |
| 2.5 | history | 60 | 0 | 57.83 | 7.0 ± 1.2 | 0.1323 |
| 3.5 | nominal | 60 | 0 | 55.60 | 18.1 ± 0.5 | 0.1092 |
| 3.5 | oracle | 60 | 0 | 55.53 | **18.7 ± 0.2** | 0.1097 |
| 3.5 | history | 60 | 0 | 55.83 | 17.2 ± 1.0 | 0.1086 |
| 5.0 | nominal | 60 | 0 | 54.23 | 25.0 ± 1.1 | 0.0874 |
| 5.0 | oracle | 60 | 0 | 54.10 | 25.5 ± 0.3 | 0.0872 |
| 5.0 | history | 60 | 0 | 54.23 | 25.2 ± 0.2 | 0.0865 |
| 6.5 | nominal | 60 | 0 | 53.17 | 30.3 ± 1.0 | 0.0717 |
| 6.5 | oracle | 60 | 0 | 53.23 | 30.4 ± 0.2 | 0.0722 |
| 6.5 | history | 60 | 0 | 53.13 | 30.6 ± 0.3 | 0.0715 |
| 7.5 | nominal | 60 | 0 | 52.70 | 32.7 ± 1.0 | 0.0666 |
| 7.5 | oracle | 60 | 0 | 52.80 | 32.2 ± 0.2 | 0.0638 |
| 7.5 | history | 60 | 0 | 52.63 | 33.0 ± 0.1 | 0.0656 |

- **所有方法、所有 gain 都 60/60 success、0 overshoot、0 off-road、0 timeout**。
- 低 gain 不再失败：2.5 时 nominal reward 8.2（Round 119 是 -38.6）；3.5 时 18.1（Round 119 是 -38.5）。
- oracle 只在低 gain 有小幅收益：2.5 +1.9、3.5 +0.6；高 gain 反而略低（7.5 -0.5）。
- history 在低 gain 比 oracle 差（7.0 vs 10.1；17.2 vs 18.7），主要受估计误差限制；高 gain 与 nominal 持平。

### 3.3 Feature ablation（α_brake=.5）

真实 `max_decel=5.0`，只改 oracle 观测里的 gain feature：

```text
feature_gain=2.50 reward=22.36 success=5/5 progress=54.62 brake_mean=0.0886
feature_gain=5.00 reward=24.78 success=5/5 progress=53.99 brake_mean=0.0871
feature_gain=7.50 reward=23.74 success=5/5 progress=54.35 brake_mean=0.0850
```

- 与 Round 119 的“三组完全一致”不同：现在 feature 有可见影响，说明 policy 开始使用 gain 输入。
- 但影响不大（reward 22.4–24.8），与闭环里 oracle 只有 +0.6~+1.9 的收益一致。

## 4. 结论

1. **Round 119 的“不可执行”主要是刹车权限不够**：α_brake 从 .15 提到 .5 后，nominal 在 2.5–7.5 全部 60/60 success；不需要 gain 输入也能停住。
2. **actionability 是动作空间/权限问题，不只是观测问题**：加 feature 不够，得让 policy 真的能踩下足够的 brake。
3. **oracle 的增益有限**：低 gain +1.9 reward，高 gain 略负；history 在低 gain 还低于 nominal。**先修权限/base controller，再考虑 RMA；一个鲁棒的 nominal policy 可能已经够用。**
4. **RMA 的收益门槛**：只有 oracle 相对 nominal 有显著收益，且 history 能跟上时，才值得加 adaptation。本 mock 里 brake-gain RMA 的收益不足以抵消估计误差和复杂度。
5. **高 brake 权限的代价未测**：α_brake=.5 可能带来急刹/jerk/舒适性问题；真实 IVFC 要加 jerk/comfort 约束和 shield。

## 5. 对比 Round 119（α_brake=.15）

| 条件 | Round 119（.15） | Round 120（.5） |
|---|---|---|
| gain 2.5 nominal | 0/60 success, reward -38.6 | **60/60, +8.2** |
| gain 3.5 nominal | 0/60, -38.5 | **60/60, +18.1** |
| gain 5.0 nominal | 60/60, -20.6 | **60/60, +25.0** |
| oracle 低 gain 收益 | 0（仍失败） | +1.9（2.5）/ +0.6（3.5） |
| feature ablation | 2.5/5/7.5 完全一致 | 有可见差异（22.4–24.8） |

- 同一个 stop 任务，仅改 brake residual 权限，低 gain 从全失败变成全成功。
- 这说明 **actionability 必须作为 RMA 的前置检查**，不能只看 history 估计误差。

## 6. 坑

1. α_brake=.5 是人为放大的权限；真实 IVFC 的 brake 执行器/舒适性/安全限制可能不允许。
2. 仍是 0.75 m/s rolling stop；0.3 m/s 全停在 Round 118 已 0/20，本轮未重复。
3. 所有条件都成功，reward 差异变小；20 episodes/条件、3 seeds，统计功效有限。
4. history MAE 0.17–0.44 比 Round 119 差；可能是更大 brake 动作/更平滑减速让 10 步窗口更难估。
5. 没有测 jerk/急刹舒适性；高权限可能“停住但很冲”。
6. 只测单参数 brake gain；没有测动态/时变 brake gain。

## 7. 下一步

- 加 jerk/comfort 约束，扫 α_brake=.25/.5/1.0，找“能停住且不冲”的权限。
- 做 0.3 m/s 全停（更长 stop zone/更大权限/更多训练）。
- 比较“鲁棒 nominal + 足够权限” vs “oracle/history RMA”，确认 RMA 是否真的值得。
- 仍 CPU-only，不接 CARLA；RL 主线回到 PPO α=.15 + shield。
