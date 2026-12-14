# Residual PPO α=.15 + L2 penalty smoke

**重要：合成数据、玩具环境；不是 CARLA benchmark。**  
目的：在 strong PPO α=.15（5-seed mean 92.1）基础上，加 residual L2 惩罚 `r' = r_env - β||res||²`，看能否降低 residual 幅度/抖动而不损失 reward。

## 1. 设计

- strong base，α=.15，PPO 50k 步，CPU；
- 训练奖励：`r' = r_env - β * ||residual||²`；
- β = 0.01 / 0.05 / 0.10，各 3 seeds；
- 评估用 **raw env**（不加惩罚），固定 eval seeds 123–132；
- 记录 reward、`res_abs_l1`（mean |res|）、`res_diff_l1`（mean |Δres|）、`act_diff_l1`（执行动作差分）。

## 2. 运行

```bash
cd experiments/rl_algorithms/residual_ppo_penalty_mock
for p in 0.01 0.05 0.1; do for s in 0 1 2; do SEED=$s ALPHA=0.15 PENALTY=$p ../../../envs/rl_smoke/bin/python run.py > seed_p${p}_s${s}.log 2>&1; done; done
```

日志：`seed_p*.log`。

## 3. 结果（2026-12-12，CPU）

无惩罚 baseline（上一轮）：strong PPO α=.15，5 seeds **92.1 ± 1.1**。

| β | seed 0 | seed 1 | seed 2 | mean ± sd | res_abs_l1 | res_diff_l1 | act_diff_l1 |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.01 | 92.8 | 92.0 | 92.0 | **92.3 ± 0.5** | 1.28 | 0.017 | 0.011 |
| 0.05 | 90.6 | 92.9 | 88.8 | 90.8 ± 2.1 | 1.00 | 0.019 | 0.011 |
| 0.10 | 82.5 | 84.9 | 83.3 | 83.6 ± 1.2 | 0.37 | 0.009 | 0.011 |

**结论：**

1. **β=.01 基本中性**：92.3±0.5，与 baseline 92.1±1.1 持平；residual 幅度/差分没有明显下降。
2. **β=.05 略降**（90.8±2.1），β=.10 明显伤 reward（83.6±1.2）。
3. β=.10 确实把 `res_abs_l1` 从 ~1.3 压到 .37、`res_diff_l1` 从 .017 压到 .009，但 **`act_diff_l1` 仍是 ~.011**：residual 更平滑，执行动作没有更平滑。
4. 没有“既保持 92.1 又降低物理动作抖动”的配置；L2 惩罚不是免费午餐。
5. 合成/proxy/单环境；不能据此选 CARLA β。

## 4. 坑 / 注意

1. **raw eval**：训练 reward 含惩罚，评估必须用 raw env；否则分数不可比。
2. **residual 平滑 ≠ 动作平滑**：base 动作变化主导，`act_diff` 几乎不变。
3. β=.01 的中性结果说明：在 α=.15 下，residual 幅度可能已经不大；惩罚没有额外收益。
4. β 越大越保守，但 reward 损失明显；不要用 β=.1 换“看起来平滑”。
5. 单环境、3 seeds；CARLA 下 residual/动作尺度不同，β 必须重扫。

## 5. 对 IVFC 的意义

- strong PPO α=.15 **不需要默认加 L2 residual 惩罚**；β=.01 中性，β≥.05 伤 reward。
- 若要 comfort，优先：
  - 物理动作 jerk 惩罚（不是 residual diff）；
  - 动作速率限制/SafetyMonitor；
  - 训练时把实际执行动作差分纳入 cost。
- 第一版仍建议：PPO α≈.15（strong base）+ 无惩罚或极小 β + SafetyMonitor；真实 AutoMoT 上重扫。
- 仍 CPU-only，不接 CARLA。

## 6. 下一步

- 在真实 AutoMoT base 上重扫 α/β，不沿用 mock 值；
- 试物理动作 jerk 惩罚（`|Δsteer|`/`|Δthrottle|`）而不是 residual L2；
- weak base 优先 SAC，并扩 5 seeds；
- 仍不接 CARLA、不占 GPU。
