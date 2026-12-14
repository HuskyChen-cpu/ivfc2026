# Residual PPO α=.15 + executed-action jerk penalty

**重要：合成数据、玩具环境；不是 CARLA benchmark。**  
目的：在 strong PPO α=.15（5-seed mean 92.1）基础上，加**执行动作 jerk 惩罚** `r' = r_env - γ||a_exec,t - a_exec,t-1||_1`，看能否降低物理动作抖动并保持 reward。

## 1. 设计

- strong base，α=.15，PPO 50k 步，CPU；
- 惩罚对象：env 后处理后的 `throttle/brake/steer`（不是 residual diff）；
- 第一帧不罚；
- γ = 0.01 / 0.05 / 0.10，各 3 seeds；
- 评估用 raw env，固定 eval seeds 123–132；
- 记录 reward、`res_abs_l1`、`res_diff_l1`、`act_diff_l1`。

## 2. 运行

```bash
cd experiments/rl_algorithms/residual_ppo_jerk_mock
for j in 0.01 0.05 0.1; do for s in 0 1 2; do SEED=$s ALPHA=0.15 JERK=$j ../../../envs/rl_smoke/bin/python run.py > seed_j${j}_s${s}.log 2>&1; done; done
```

日志：`seed_j*.log`。

## 3. 结果（2026-12-12，CPU）

无惩罚 baseline（上一轮）：strong PPO α=.15，5 seeds **92.1 ± 1.1**。

| γ | seed 0 | seed 1 | seed 2 | mean ± sd | res_abs | res_diff | act_diff |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.01 | 91.7 | 92.1 | 91.8 | 91.9 ± 0.2 | 1.64 | 0.021 | 0.011 |
| 0.05 | 92.3 | 92.4 | 92.3 | 92.3 ± 0.1 | 1.82 | 0.022 | 0.011 |
| 0.10 | 93.1 | 92.4 | 91.6 | 92.4 ± 0.8 | 1.53 | 0.020 | 0.011 |

**结论：**

1. γ=.01/.05/.10 的 mean 91.9/92.3/92.4，都在 baseline 92.1 附近；γ=.05/.10 略高但在噪声内。
2. **`act_diff_l1` 始终 ~.011**，物理动作抖动没有下降；residual `res_abs/res_diff` 也没有单调下降。
3. env 本身已有动作速率惩罚（`-0.05|Δsteer| -0.02|Δthrottle|`），外部 jerk 惩罚是双重约束，收益被抵消。
4. 没有“保持 92.1 又降低物理动作抖动”的配置；jerk 惩罚不是免费午餐。
5. 合成/proxy/单环境；不能据此选 CARLA γ。

## 4. 坑 / 注意

1. **动作平滑 ≠ residual 平滑**：惩罚执行动作，但 `act_diff` 仍不变，可能因为 base 变化/速率限制主导。
2. **双重惩罚**：env 已有动作速率项；外部 jerk 再罚容易过约束。
3. **raw eval**：训练 reward 含 jerk 惩罚，评估必须用 raw env。
4. γ=.1 的 seed0 93.1 不能代表 3-seed mean 92.4；不要只看单 seed。
5. 单环境/3 seeds；CARLA 下动作尺度不同，γ 必须重扫。

## 5. 对 IVFC 的意义

- strong PPO α=.15 **不需要默认加 executed-action jerk 惩罚**；γ=.01–.1 都没有稳定 comfort 收益。
- 若要 comfort，优先：
  - 在动作后处理/SafetyMonitor 做硬速率限制；
  - 用真实 jerk 指标（p95/最大）做评估，而不是只看 mean；
  - 训练时把 jerk 作为 cost（约束）而不是 reward penalty。
- 第一版仍建议：PPO α≈.15（strong base）+ 无 jerk 惩罚 + SafetyMonitor；真实 AutoMoT 上重扫。
- 仍 CPU-only，不接 CARLA。

## 6. 下一步

- 用 p95/最大 jerk 而不是 mean 评估；
- 试 jerk-as-cost（Lagrangian/PID-Lag）；
- 真实 AutoMoT base 上重扫 α/惩罚；
- weak base 优先 SAC，并扩 5 seeds；
- 仍不接 CARLA、不占 GPU。
