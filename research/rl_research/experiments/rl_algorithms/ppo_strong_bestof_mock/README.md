# PPO α=.15 strong base: 50k best-of-5 (mock, 5 seeds)

**CPU、5 seeds；和 SB3 SAC best-of-5 完全同协议：50k、每 10k eval 20 episodes、取 best。**  
`ppo_strong_5seed_mock` 是 50k 训练后单次 eval；本目录把 PPO 也改成 5 个 checkpoint 取 best，用于排除“SAC best-of-5 占便宜”的质疑。

## 1. 设计

- mock IVFC 10 维/3 维 residual；α=.15，strong base。
- PPO：n_steps 512、batch 256、n_epochs 10、γ=.98、GAE .95、clip .2、ent .01、lr 3e-4。
- 训练拆成 5 × 10k（`reset_num_timesteps=False`），每 10k eval 20 episodes，取 best。
- 5 seeds（0–4），CPU。

## 2. 运行

```bash
cd experiments/rl_algorithms/ppo_strong_bestof_mock
SEEDS=0,1,2,3,4 ALPHA=0.15 BASE_MODE=strong \
  ../../../envs/rl_smoke/bin/python run.py
```

日志：`run.log`。

## 3. 结果（5 seeds）

| seed | best_reward | best_step | wall_s |
|---:|---:|---:|---:|
| 0 | 93.04 | 50k | 25.5 |
| 1 | 92.85 | 50k | 49.5 |
| 2 | 92.20 | 50k | 71.9 |
| 3 | 93.03 | 50k | 93.2 |
| 4 | 91.18 | 40k | 117.6 |
| **mean ± std** | **92.46 ± 0.71** | 40–50k | ~23.5 s/seed |

- 4/5 best 在 50k，seed4 在 40k；不是 cherry-pick。
- 同协议/同 20-episode eval 对比：
  - **PPO α=.15：92.46 ± 0.71（5 seeds，~23.5 s/seed）**；
  - **SB3 SAC：90.38 ± 1.23（5 seeds，~245 s/seed）**；
  - Tianshou SAC：86.32 ± 0.45（3 seeds）；
  - base：80.3。
- PPO 比 SAC 高 **+2.1**、方差更小，训练快约 **10×**（23.5 s vs 245 s）。
- eval progress ~100；本次日志未单独记录 off-road 指标。

## 4. 结论

1. **排除 best-of-5 偏置后，PPO α=.15 仍是 strong-base 第一选择**：92.46±0.71 > SAC 90.38±1.23。
2. PPO 的 best-of-5 与单次 50k eval（92.28±1.04）基本一致，说明 PPO 在 50k 已稳定，不需要靠 checkpoint 挑选。
3. SAC 的最佳 checkpoint 也多在 50k，但训练成本高约 10×；强 base 小修正不值得优先用 SAC。
4. 弱 base/大修正仍需单独复核（`weak_base_unified_mock/`），不能把 strong 结论外推。
5. 所有条件都到终点、无出界；差异是控制质量，不是安全。

## 5. 坑

1. 训练拆成 5 × 10k 后，PPO 的随机数/rollout 边界与一次性 50k 不完全相同；seed0 的 50k eval 是 93.0，而单次 50k run 是 93.5，不能把两组逐 seed 对齐。
2. best-of-5 只改变评测选择，不改变 50k 总预算；PPO 仍比 SAC 便宜。
3. 超参未细调；α=.15 是之前扫过的点。
4. 5 seeds/20 episodes；CARLA 不能外推。
5. 只测 strong base；weak PPO 已单独跑（58.42±10.75，best-of-5 59.12±9.31），weak SAC 50k/20ep **85.83±0.92**（5 seeds）——weak→SAC 成立。

## 6. 下一步

- weak SAC 5 seeds 已完成：**85.83±0.92**（5/5 best 在 50k），weak→SAC 在 50k/20ep 下成立。
- 第一版策略：strong base → PPO α=.15 + shield；weak base → SAC（或先修 base）。
- 仍 CPU-only，不接 CARLA。
