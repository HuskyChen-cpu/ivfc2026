# BC base + smooth residual SAC mock smoke

**目的**：在 `bc_residual_penalty_sac_mock`（L2 幅度惩罚，3 seeds mean 81.7）基础上，再加 **residual 平滑惩罚**，看能否在不明显损失 reward 的前提下降低 residual 抖动/幅度，作为 comfort 代理。  
**不是 CARLA benchmark**：mock 环境；BC 300 epochs，SAC 20k 步；smooth=0.1 跑了 3 seeds，其余 γ 只跑 seed 0。

## 1. 设计

- Expert：固定 rule policy；BC：MLP 10→64→64→3，20 episodes / 3,216 states，300 epochs。
- Base = 冻结 BC；residual = `a=clip(a_BC + 0.1*SAC_residual)`。
- 训练奖励：

```text
r' = r_env - 0.05 * ||r||^2 - γ * ||r_t - r_{t-1}||^2
```

- 第一帧不罚差分（`prev=None`）；`r` 是 3 维 residual。
- 评估：**raw env**（不加任何惩罚），手动组合 BC+residual，10 episodes，固定评估 seed 123–132。
- 额外记录：
  - `res_abs_l1 = mean_t ||r_t||_1`（residual 幅度，越小越保守）；
  - `res_diff_l1 = mean_t ||r_t - r_{t-1}||_1`（residual 抖动，越小越平滑）。

## 2. 运行

```bash
cd experiments/rl_algorithms/bc_residual_smooth_sac_mock
SEED=0 ALPHA=0.1 PENALTY=0.05 SMOOTH=0.05 ../../../envs/rl_smoke/bin/python run.py
bash sweep.sh              # seed 0: γ=0.02/0.05/0.10
../../../envs/rl_smoke/bin/python analyze_sweep.py
```

日志：`sweep_*.log`、`sweep.log`。

## 3. 结果（2026-12-11，CPU）

### 3.1 seed 0：γ 扫描

| γ | residual raw | res_abs_l1 | res_diff_l1 |
|---:|---:|---:|---:|
| 0.02 | 72.4 ± 0.6 | 0.614 | 0.075 |
| 0.05 | 74.7 ± 0.7 | 0.482 | 0.058 |
| 0.10 | 77.1 ± 0.4 | 0.302 | 0.037 |
| **L2-only 基线（上轮）** | **81.2** | — | — |

- 三个平滑配置都低于 L2-only 的 81.2；
- γ 越大，residual 幅度/抖动越小，但 reward 仍没回到基线；
- γ=.02 反而最差（72.4），说明“小平滑”也可能只增加约束、没带来足够收益。

### 3.2 γ=0.10：3 seeds

| seed | BC | residual raw | res_abs_l1 | res_diff_l1 |
|---:|---:|---:|---:|---:|
| 0 | 74.1 | 77.1 ± 0.4 | 0.302 | 0.037 |
| 1 | 74.5 | 76.0 ± 0.4 | 0.250 | 0.036 |
| 2 | 73.6 | 71.1 ± 0.5 | 0.529 | 0.045 |
| **mean** | **74.1** | **74.7 ± 3.2（across seeds）** | **0.360** | **0.039** |

**结论：平滑惩罚是负结果。** γ=0.1 的 3-seed mean 74.7±3.2，明显低于 L2-only 的 81.7±1.6；虽然 comfort 代理（residual 幅度/抖动）下降，但闭环 reward 损失更大。

## 4. 解释与坑

1. **env 已经有动作速率惩罚**（`-0.05|Δsteer|`、`-0.02|Δthrottle|`），再罚 residual 差分可能是双重约束、过度保守。
2. **平滑 residual ≠ 平滑动作**：base 动作本身可能变化更大；真正该测的是物理动作 jerk / steer rate，而不只是 residual diff。
3. **γ 的非单调**：seed 0 上 γ=.02 最差、γ=.10 最好；只有 seed 0，不能解释为“越大越好”，更可能是约束强度与优化难度的折中。
4. **没有 L2-only 的 comfort 指标**：上轮日志没记录 `res_abs_l1`/`res_diff_l1`，所以只能在新实验内部比较，不能直接说“平滑把抖动降低了多少”。
5. 只有 10 个评估 episode；γ=.02/.05 只跑 seed 0；不能据此确定最优 γ。
6. 评估必须用 raw env；训练惩罚分不能和 BC/expert 比。

## 5. 对 IVFC 的意义

- **不要默认加 residual 平滑惩罚**。在 mock 上，L2-only 已经是更好的 reward/comfort 折中；平滑惩罚把 residual 压小，但去掉了有用修正。
- 如果 CARLA 下 comfort（jerk/steer rate）是硬指标，优先：
  - 推理端 residual 低通/EMA 滤波（不改 reward，易回滚）；
  - 直接惩罚物理动作 `|Δsteer|`、`|Δthrottle|`，而不是 residual；
  - 更小的 γ（0.005–0.01）并做 3 seeds；
  - 评估同时看 DS/SR、collision、jerk、route completion，不能只看 reward。
- 第一版仍建议：冻结 base、小 α、L2 幅度惩罚、SafetyMonitor；平滑作为可选项，默认关闭。

## 6. 下一步

- 加 L2-only 控制组的 `res_abs_l1`/`res_diff_l1`，做同口径 comfort 对比；
- 试推理端 EMA 低通（`r_t = (1-κ)r_{t-1} + κ r_t`）和物理动作 jerk 惩罚；
- γ 扫 0.005/0.01，3 seeds；
- 仍不接 CARLA、不占 GPU。
