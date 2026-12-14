# BC base + physical-action jerk residual SAC mock smoke

**目的**：在 L2 幅度惩罚基础上，直接惩罚**执行后的物理动作 jerk**（不是 residual diff），看能否在不大幅损失 reward 的情况下降低 throttle/brake/steer 抖动。  
**不是 CARLA benchmark**：mock 环境；BC 300 epochs，SAC 20k 步；γ=.05 跑了 3 seeds，γ=.10/.20 只跑 seed 0。

## 1. 设计

- Expert：固定 rule policy；BC：MLP 10→64→64→3，20 episodes / 3,216 states，300 epochs。
- Base = 冻结 BC；residual = `a=clip(a_BC + 0.1*r)`。
- 训练奖励：

```text
r' = r_env - 0.05*||r||^2 - γ*||a_exec,t - a_exec,t-1||_1
```

- `a_exec = [info["throttle"], info["brake"], info["steer"]]`，是 env 互斥/速率限制后的真实执行动作；
- 第一帧不罚差分（`prev_exec=None`）；
- 评估用 raw env；记录 reward、`res_abs_l1`、`res_diff_l1`、`act_diff_l1`（执行动作 L1 差分）。

## 2. 运行

```bash
cd experiments/rl_algorithms/bc_residual_jerk_sac_mock
bash sweep.sh              # seed 0: γ=0.05/0.10/0.20
../../../envs/rl_smoke/bin/python analyze_sweep.py
```

日志：`run_*.log`、`sweep.log`。

## 3. 结果（2026-12-11，CPU）

### seed 0：γ 扫描

| γ | residual raw | res_abs_l1 | res_diff_l1 | act_diff_l1 |
|---:|---:|---:|---:|---:|
| 0.05 | **83.1 ± 0.9** | **0.723** | **0.048** | 0.011 |
| 0.10 | 82.5 ± 0.8 | 0.937 | 0.061 | 0.013 |
| 0.20 | 79.3 ± 0.6 | 1.004 | 0.059 | 0.012 |
| L2-only（seed 0，EMA 实验 κ=1 对照） | 81.2 | 0.940 | 0.070 | 0.011 |

### γ=0.05：3 seeds

| seed | BC | residual raw | res_abs_l1 | res_diff_l1 | act_diff_l1 |
|---:|---:|---:|---:|---:|---:|
| 0 | 74.1 | 83.1 ± 0.9 | 0.723 | 0.048 | 0.011 |
| 1 | 74.5 | 79.3 ± 0.7 | 0.844 | 0.052 | 0.011 |
| 2 | 73.6 | 80.7 ± 0.9 | 1.058 | 0.069 | 0.013 |
| **mean** | **74.1** | **81.0 ± 1.9（across seeds）** | **0.875** | **0.056** | **0.012** |

**结论：seed 0 看起来有希望（83.1、res_diff .048），但 3 seeds 不稳健：81.0±1.9，低于 L2-only 81.7±1.6。**  
residual diff 略低（.056 vs .063），但 residual 幅度（.875 vs .836）和物理 `act_diff`（.012 vs .010）略高；没有明确 comfort 收益。

## 4. 解释与坑

1. **不能只看 seed 0**：γ=.05 的 seed 0 是 83.1，但 seed 1/2 只有 79.3/80.7；3-seed mean 81.0，和基线 81.7 差异在噪声内。
2. **env 已有动作速率惩罚**：`-0.05|Δsteer| - 0.02|Δthrottle|`，再加外部 jerk 惩罚是双重约束；γ=.20 明显过强。
3. **物理 jerk 指标没有明显下降**：`act_diff` .012 vs 基线 .010，residual diff 降低不等于执行动作更平滑。
4. **γ 非单调**：seed 0 上 γ=.05 最好，γ=.10 次之，γ=.20 最差；但只有 seed 0，不能确定最优。
5. 20k 步、10 eval episodes、玩具环境；不能外推 CARLA。

## 5. 对 IVFC 的意义

- 物理 jerk 惩罚在小 γ 下可能作为正则，但当前 mock 证据**不支持稳定提升**；默认不加。
- 如果 CARLA comfort 是硬指标，优先：
  - 直接在动作后处理/SafetyMonitor 里做硬速率限制；
  - 用真实的 jerk 指标（`|Δ²steer|`、`|Δthrottle|`）做评估和课程，而不是只看 reward；
  - 更长训练、更多 seed、不同 γ 组合。
- 不要用单个 seed 的 83.1 作为“jerk 惩罚有效”的证据。

## 6. 下一步

- γ=.02/.03 更小范围 + 3 seeds；
- 把 jerk 作为 cost（约束）而不是 reward penalty，用 Lagrangian/PID-Lag；
- 评估 jerk 的分布（p95/最大），不只看 mean；
- 仍不接 CARLA、不占 GPU。
