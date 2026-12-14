# Weak base residual: PPO vs SAC (50k/20ep, 5 seeds)

**CPU、5 seeds；weak base 下统一 50k / 每 10k eval 20 episodes 协议。**  
目的：在同一个 weak base（固定 0.35 throttle、无转向，base eval 28.0）上比较 PPO 与 SAC，确认“weak→SAC”是否只是 20k/10ep 旧协议的假象。

## 1. 设计

- mock IVFC 10 维/3 维 residual；α=.25；weak base（`throttle=0.35, brake=0, steer=0`）。
- PPO：n_steps 512、batch 256、n_epochs 10、γ=.98、GAE .95、clip .2、ent .01、lr 3e-4；50k。
- SAC：lr 3e-4、buffer 100k、learning_starts 1000、batch 256、γ=.98、τ=.005、train_freq=1、gradient_steps=1；50k。
- 每 10k eval 20 episodes；SAC 取 best-of-5；PPO 同时跑“50k 单次 eval”和“best-of-5”两种。
- 5 seeds（0–4），CPU。

## 2. 运行

```bash
cd experiments/rl_algorithms/weak_base_unified_mock

# PPO 50k 单次 eval
for s in 0 1 2 3 4; do
  SEED=$s ALPHA=0.25 BASE_MODE=weak TAG=ppo_weak_s$s \
    ../../../envs/rl_smoke/bin/python run_ppo.py > ppo_seed$s.log 2>&1
done

# PPO best-of-5
SEEDS=0,1,2,3,4 ALPHA=0.25 BASE_MODE=weak \
  ../../../envs/rl_smoke/bin/python ../ppo_strong_bestof_mock/run.py > ppo_bestof.log 2>&1

# SAC best-of-5
SEEDS=0,1,2,3,4 ALPHA=0.25 BASE_MODE=weak \
  ../../../envs/rl_smoke/bin/python ../sb3_sac_bestof_mock/run.py > sac_weak.log 2>&1
```

日志：`ppo_seed0..4.log`、`ppo_bestof.log`、`sac_weak.log`。

## 3. 结果（5 seeds）

| 方法 | 协议 | best_reward | wall_s |
|---|---|---|---:|
| PPO α=.25 | 50k 单次 eval | **58.42 ± 10.75** | ~14 s/seed |
| PPO α=.25 | 5 × 10k，best-of-5 | **59.12 ± 9.31** | ~23.5 s/seed |
| SAC α=.25 | 5 × 10k，best-of-5 | **85.83 ± 0.92** | ~257 s/seed |
| weak base | 0 residual | 28.0 | — |

逐 seed：

| seed | PPO 单次 | PPO best-of-5 | SAC best-of-5 |
|---:|---:|---:|---:|
| 0 | 72.3 | 71.14 | 85.23 |
| 1 | 43.4 | 52.60 | 86.54 |
| 2 | 49.2 | 50.37 | 86.70 |
| 3 | 60.4 | 51.68 | 84.31 |
| 4 | 66.8 | 69.82 | 86.37 |
| **mean ± std** | **58.42 ± 10.75** | **59.12 ± 9.31** | **85.83 ± 0.92** |

SAC 逐 checkpoint（20 episodes）：

| seed | 10k | 20k | 30k | 40k | 50k |
|---:|---:|---:|---:|---:|---:|
| 0 | 69.1 | 73.5 | 73.8 | 82.5 | **85.2** |
| 1 | 50.7 | 74.0 | 75.8 | 78.6 | **86.5** |
| 2 | 52.6 | 79.8 | 85.7 | 81.3 | **86.7** |
| 3 | 55.9 | 75.7 | 84.1 | 83.0 | **84.3** |
| 4 | 49.6 | 81.9 | 82.0 | 78.9 | **86.4** |

- **5/5 SAC 的 best 都在 50k**；weak base 需要足够预算，20k 会低估。
- SAC 5 seeds 非常稳（84.31–86.70，std 0.92）；PPO 单次 43.4–72.3、std 10.75，best-of-5 也只到 50.37–71.14。
- 同协议下 SAC 比 PPO best-of-5 高 **+26.7**。
- SAC 的 `progress` 都 ~100.3；PPO seed2 的 `residual_progress=90.9`（并非全部到达），其余 ~100。SAC 的 reward 优势不是只靠“少走路”。

## 4. 结论

1. **50k/20ep 下“weak base → SAC”成立**：SAC **85.83±0.92**，远高于 PPO **59.12±9.31**（best-of-5）和 base 28.0。
2. **旧 weak SAC 75.5±3.6（20k/10ep）是预算不足的低估**；50k 后到 ~86，接近 strong-base SAC 的 90.38。
3. **PPO 不适合差 base/大修正**：5 seeds 方差大，best-of-5 也救不回来；强 base 才是 PPO 的甜区。
4. **算法选择按 base 强度分**：strong base → PPO α=.15（92.28/92.46，便宜且稳）；weak base → SAC（85.83，但 ~257 s/seed）。
5. 所有 SAC 条件都到终点附近；PPO 有 1 个 seed 进度 90.9；这是控制质量比较，不是安全结论。

## 5. 坑

1. SAC 只记录了 reward/progress，没有 `|lat|`/`|steer|`/off-road 指标；不能据此宣称“更安全/更舒适”。
2. PPO seed2 的 progress 90.9，reward 均值包含了未完全到达的 episode；SAC 全 ~100，比较略偏向 SAC。
3. PPO best-of-5 的训练拆成 5 × 10k，与一次性 50k 的 RNG/rollout 边界不同，不能逐 seed 对齐单次 eval。
4. SAC best-of-5 仍然昂贵：~257 s/seed（5 seeds ~21.5 min）；PPO ~23.5 s/seed。
5. 只测 α=.25；weak base 的 α=.5/更长训练/100k 未扫。
6. mock 是玩具环境，不能外推 CARLA；真实 weak base 可能还有感知/执行器问题。

## 6. 下一步

- 若真实 AutoMoT base 明显差：先试 SAC α=.25/.5、50k–100k；或先修 base controller，再回到 PPO。
- strong base 仍按 PPO α=.15 + shield；weak SAC 只作为备选路线。
- 补 SAC 的 `|lat|`/`|steer|`/off-road 评估，确认不是“只冲进度”。
- 仍 CPU-only，不接 CARLA。
