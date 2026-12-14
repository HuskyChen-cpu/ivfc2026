# PPO vs gSDE on residual mock

**CPU、合成 mock、3 seeds；不是 CARLA benchmark。**  
测试 gSDE（generalized State-Dependent Exploration，Raffin et al., CoRL 2021）能否在 residual PPO 上改善平滑性/控制质量。

## 1. 设计

- mock IVFC residual PPO α=.15，50k，3 seeds。
- reward：`progress -0.2|lat| -0.05|steer| -0.05|Δsteer| -0.2|speed-6| + terminal`。
- 变体：
  - `gaussian`：标准 PPO；
  - `gsde4`：`use_sde=True, sde_sample_freq=4`；
  - `gsde8`：`use_sde=True, sde_sample_freq=8`。
- 20 eval episodes/seed；记录 reward、速度、`|lat|`、`|steer|`、applied-action `act_diff`、jerk。

## 2. 运行

```bash
cd experiments/rl_algorithms/sde_ppo_mock
SEEDS=0,1,2 ../../../envs/rl_smoke/bin/python run.py
```

日志：`run.log`。

## 3. 结果（3 seeds mean±std）

| variant | reward | speed | \|lat\| | \|steer\| | act_diff | jerk | arrival |
|---|---:|---:|---:|---:|---:|---:|---:|
| gaussian | **94.1 ± 0.7** | 5.88 | **0.054** | **0.014** | **0.0036** | **0.0009** | 60/60 |
| gsde4 | 87.9 ± 4.6 | 5.88 | 0.230 | 0.037 | 0.0048 | 0.0019 | 60/60 |
| gsde8 | 84.8 ± 2.3 | 5.89 | 0.308 | 0.057 | 0.0058 | 0.0021 | 60/60 |

- 所有条件 60/60 arrival、0 off-road。
- gSDE-4/8 的 reward 低 6–9，lateral 差 4–6×，steer 差 2.6–4×；act_diff/jerk 也更大。
- **没有看到 gSDE 让 deterministic eval 更平滑**；它反而损害了居中/转向。

## 4. 结论

1. gSDE 是训练期探索/磨损工具，不是免费的最终策略提升；本 mock 上标准 Gaussian 更好。
2. 50k 步、低维 residual、已有动作率/steer 惩罚的条件下，gSDE 没有优势。
3. 若真实训练动作抖动/磨损是主因，可试 gSDE-8，但必须记录训练期 continuity cost，并调 `sde_sample_freq/full_std/log_std_init/use_expln`。
4. 第一版仍标准 PPO/SAC + 动作率限制 + shield；gSDE 放“训练平滑性”专项。

## 5. 坑

1. deterministic eval 只代表均值策略；gSDE 训练期噪声的平滑性没有直接测到（需要 callback 记录训练动作）。
2. 只测 50k/3 seeds；更长训练/gSDE 超参可能改变结果。
3. mock 已有动作率/steer/jerk 惩罚，gSDE 的探索优势可能被掩盖。
4. 所有条件 60/60 arrival、0 off-road；差异是控制质量，不是安全。
5. gSDE 的 `log_std_init`/`full_std`/`use_expln` 使用默认值，未扫。

## 6. 下一步

- 加训练期 callback 记录 continuity cost，再比较 gSDE-4/8。
- 扫 `sde_sample_freq`、`full_std`、`log_std_init`、`use_expln`。
- 在真实/高维动作空间（如 CARLA 连续控制）再试；低维 mock 不作为最终结论。
- 仍 CPU-only，不接 CARLA。
