# BC base + residual EMA inference mock smoke

**目的**：验证“不重训，只在推理端对 residual 做 EMA 低通”能否降低动作抖动/幅度，同时不损失 reward。  
**不是 CARLA benchmark**：mock 环境；训练与 `bc_residual_penalty_sac_mock` 相同（α=.1、L2=.05），只改评估端滤波；3 seeds。

## 1. 设计

- Expert：固定 rule policy；BC：MLP 10→64→64→3，20 episodes / 3,216 states，300 epochs。
- 训练：BC base + residual SAC，`alpha=0.1`，`r' = r_env - 0.05*||r||²`，20k 步。
- 推理端 EMA：

```text
f_t = (1 - κ) * f_{t-1} + κ * r_t,   f_0 = r_0
a_t = clip(a_BC + 0.1 * f_t)
```

- `κ=1.0` 为无滤波对照；κ 越小滤波越强。
- 每个训练 seed 只训练一次，然后用 κ=1.0/0.7/0.5/0.3 各评估 10 episodes。
- 评估用 raw env；记录 reward、`res_abs_l1`、`res_diff_l1`、物理动作 `act_diff_l1`。

## 2. 运行

```bash
cd experiments/rl_algorithms/bc_residual_ema_mock
bash sweep.sh
../../../envs/rl_smoke/bin/python analyze_sweep.py
```

日志：`run_seed*.log`、`sweep.log`。

## 3. 结果（2026-12-11，CPU）

| κ | reward mean（3 seeds） | reward sd | res_abs_l1 | res_diff_l1 | act_diff_l1 |
|---:|---:|---:|---:|---:|---:|
| **1.0（无滤波）** | **81.67** | 1.55 | **0.836** | **0.063** | **0.010** |
| 0.7 | 81.50 | 1.61 | 0.849 | 0.064 | 0.010 |
| 0.5 | 81.17 | 1.63 | 0.874 | 0.068 | 0.011 |
| 0.3 | 79.77 | 1.97 | 1.002 | 0.089 | 0.013 |

**结论：推理端 EMA 是负结果。**  
κ 越小，reward 越低；同时 `res_abs_l1`、`res_diff_l1`、`act_diff_l1` 都变差，而不是变好。

## 4. 解释与坑

1. **反馈回路滞后**：滤波后的 residual 落后于策略输出；状态被带偏后，策略为了纠偏会输出更大的 residual，所以 `res_abs_l1` 反而上升。
2. **base 动作主导**：物理动作 `act_diff_l1` 本身很小（~0.010），base 的变化占主导；只平滑 residual 不足以让物理动作更平滑。
3. **训练/推理不一致**：策略训练时没有滤波，评估时加滤波等于改变了闭环动态，分布偏移。
4. κ=.7 几乎中性（81.50 vs 81.67），但 comfort 指标没有改善，没有使用理由。
5. 只有 10 个评估 episode；mock 是玩具环境，不能外推 CARLA。
6. 如果 CARLA 需要平滑，应该在**训练时**加入滤波/物理 jerk 惩罚，而不是训练后直接套 EMA。

## 5. 对 IVFC 的意义

- **不要默认在推理端加 residual EMA**；它没有带来 comfort 收益，还会损失 reward。
- 正确做法：
  - 训练时就包含滤波器（把 `f_{t-1}` 或物理动作差分放进观测/惩罚）；
  - 直接惩罚物理动作 jerk（`|Δsteer|`、`|Δthrottle|`），而不是 residual；
  - 或者用动作速率限制/SafetyMonitor 做硬约束，RL 仍学原始 residual。
- 第一版仍建议：冻结 base、小 α、L2 幅度惩罚、SafetyMonitor；平滑作为训练时可选项，默认关闭。

## 6. 下一步

- 训练时加物理动作 jerk 惩罚（不是 residual diff），3 seeds；
- 把滤波状态纳入观测/策略（filter-aware training）；
- 5 seeds、20–30 eval episodes；
- 仍不接 CARLA、不占 GPU。
