# BC base + filter-aware residual SAC mock smoke

**目的**：验证把 residual EMA 滤波放进**训练时**（而不是训练后硬套）能否解决上轮 post-hoc EMA 的负结果：策略能看到上一帧滤波后的 residual，理论上可以补偿滤波滞后。  
**不是 CARLA benchmark**：mock 环境；BC 300 epochs，SAC 20k 步；κ=.5/.7 × 3 seeds。

## 1. 设计

- Expert：固定 rule policy；BC：MLP 10→64→64→3，20 episodes / 3,216 states，300 epochs。
- Base = 冻结 BC；训练时 residual 滤波：

```text
f_t = (1-κ) f_{t-1} + κ r_t,   f_0 = 0
obs_aug = [env_obs (10), f_{t-1} (3)]   # SAC 输入 13 维
a_t = clip(a_BC + 0.1 * f_t)
```

- 训练奖励仍为 `r_env - 0.05*||r_t||²`（对 raw residual 罚）。
- 评估用同一滤波和同一 `f_{t-1}` 观测；raw env 计分。
- κ=0.5 / 0.7；seed 0/1/2；每个 run 20k 步。
- 记录 reward、`res_abs_l1`（滤波后 residual 幅度）、`res_diff_l1`（滤波后 residual 抖动）、`act_diff_l1`（物理动作差分）。

## 2. 运行

```bash
cd experiments/rl_algorithms/bc_residual_filteraware_sac_mock
bash sweep.sh
../../../envs/rl_smoke/bin/python analyze_sweep.py
```

日志：`run_s*_k*.log`、`sweep.log`。

## 3. 结果（2026-12-11，CPU）

| κ | seed 0 | seed 1 | seed 2 | mean ± sd（across seeds） |
|---:|---:|---:|---:|---:|
| 0.5 | 82.6 | 75.7 | 76.8 | **78.4 ± 3.7** |
| 0.7 | 80.9 | 78.3 | 80.5 | **79.9 ± 1.4** |
| L2-only（对照） | 81.2 | 83.4 | 80.4 | **81.7 ± 1.6** |

舒适度代理（3-seed mean）：

| κ | res_abs_l1 | res_diff_l1 | act_diff_l1 |
|---:|---:|---:|---:|
| 0.5 | 0.817 | 0.074 | 0.011 |
| 0.7 | 0.963 | 0.082 | 0.012 |
| L2-only | 0.836 | 0.063 | 0.010 |

**结论：filter-aware training 也是负结果。**  
κ=.5 有 seed 0 到 82.6，但 seed 1/2 只有 75.7/76.8，3-seed mean 78.4；κ=.7 mean 79.9，都低于 L2-only 81.7。`res_diff_l1`/`act_diff_l1` 没有改善（反而略高）。

## 4. 解释与坑

1. **滤波滞后是闭环问题**：把 `f_{t-1}` 给策略只能部分补偿；20k 步不足以让策略学会在滤波下重新规划。
2. **seed 方差大**：κ=.5 的 3 seeds 为 82.6/75.7/76.8（sd 3.7），不能只看 seed 0。
3. **滤波改变了有效动作幅度**：`f_0=0`、`f_t` 被 κ 缩放，前期 residual 偏小；策略需要额外学习补偿。
4. **comfort 不是单调改善**：κ=.5 的 `res_abs_l1` 略低，但 `res_diff_l1`/`act_diff_l1` 没降；κ=.7 反而更差。
5. 20k 步、10 eval episodes、玩具环境；不能外推 CARLA。
6. 如果要在 CARLA 用滤波，建议更长训练、把滤波状态作为显式输入、并同时惩罚物理 jerk；不要期待 20k 步 mock 就能稳定。

## 5. 对 IVFC 的意义

- “训练时滤波”比 post-hoc EMA 更有原理，但当前 mock 证据仍不支持默认启用；收益不足以抵消 reward 损失。
- 第一版仍建议：冻结 base、小 α、L2 幅度惩罚、SafetyMonitor；滤波默认关闭。
- 若 CARLA 的 comfort 是硬指标，优先：
  - 直接惩罚物理动作 jerk（`|Δsteer|`、`|Δthrottle|`）；
  - 更长的 filter-aware 训练 + 多 seed；
  - 把滤波状态与动作速率一起进观测/约束。
- 不要只凭 seed 0 的 82.6 宣称有效。

## 6. 下一步

- 物理动作 jerk 惩罚（不是 residual diff）3 seeds；
- filter-aware 训练扩到 50k–100k 步、5 seeds；
- 评估 episodes 加到 20–30；
- 仍不接 CARLA、不占 GPU。
