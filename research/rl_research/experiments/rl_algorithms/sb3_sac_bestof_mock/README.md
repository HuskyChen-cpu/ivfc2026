# SB3 SAC residual: 50k best-of-5 (mock, 5 seeds)

**CPU、5 seeds、50k/seed；和 PPO α=.15 5 seeds、Tianshou SAC 同预算对照。**  
旧 `residual_sac_mock` 是 20k/10ep，低估 SAC；统一到 50k + 每 10k eval 20 episodes。

## 1. 设计

- mock IVFC 10 维/3 维 residual；α=.25，strong base。
- SB3 SAC（与 `residual_sac_mock` 同超参）：lr 3e-4、buffer 100k、learning_starts 1000、batch 256、γ=.98、τ=.005、train_freq=1、gradient_steps=1。
- 50k/seed，每 10k eval 20 episodes，best-of-5；5 seeds。
- CPU。

## 2. 运行

```bash
cd experiments/rl_algorithms/sb3_sac_bestof_mock
SEEDS=0,1,2,3,4 ../../../envs/rl_smoke/bin/python run.py

# weak base 复用（5 seeds）
cd ../weak_base_unified_mock
SEEDS=0,1,2,3,4 ALPHA=0.25 BASE_MODE=weak \
  ../../../envs/rl_smoke/bin/python ../sb3_sac_bestof_mock/run.py > sac_weak.log 2>&1
```

日志：`run.log`（seed 0–2）、`run_seed34.log`（seed 3–4）。

## 3. 结果（5 seeds）

| seed | best_reward | best_step | ~wall_s |
|---:|---:|---:|---:|
| 0 | 91.88 | 50k | 245 |
| 1 | 91.59 | 50k | 245 |
| 2 | 89.76 | 50k | 245 |
| 3 | 88.54 | 40k | 250 |
| 4 | 90.15 | 50k | 246 |
| **mean ± std** | **90.38 ± 1.23** | 40–50k | ~245 s/seed |

- 4/5 seeds best 在 50k，seed3 在 40k；不是 cherry-pick；SAC 到 30k–50k 才到 90 左右。
- 同预算/同 20-episode eval 对比：
  - **PPO α=.15：92.28 ± 1.04（5 seeds，单次 50k eval，~14 s/seed）**；同 best-of-5 **92.46 ± 0.71**（~23.5 s/seed）；
  - **SB3 SAC：90.38 ± 1.23（5 seeds，~245 s/seed）**；
  - Tianshou SAC：86.32 ± 0.45（3 seeds）；
  - base：80.3。
- 同 best-of-5 协议下 PPO 比 SAC 高约 **+2.1**、方差更小，训练快约 **10×**（23.5 s vs 245 s）；用单次 eval 则是 +1.9、快 17×。
- best checkpoint 的 eval progress ~100；本次日志未单独记录 off-road 指标（每 checkpoint 20 episodes）。

## 4. 结论

1. **SB3 SAC 50k 是强 baseline**：90.38±1.23，接近 PPO；同 best-of-5 PPO 92.46±0.71，高约 2.1。
2. **Tianshou SAC 86.32 不优先**：同预算下低于 SB3 SAC；Tianshou 不是 SAC 首选实现。
3. **旧 77.3 是 20k/10ep 基线**；SAC 需要 30k–50k 才到 90+，不能和 50k/20ep 直接比。
4. **强 base 小修正仍 PPO α=.15 优先**；SAC 作为强基线/弱 base 备选。
5. 所有条件都到终点、无出界；差异是控制质量，不是安全。

## 5. 坑

1. best-of-5 让 SAC 看起来更好；PPO 已补同协议 92.46±0.71（`../ppo_strong_bestof_mock/`），仍胜 SAC。
2. 5 seeds/20 episodes；CARLA 不能外推。
3. SAC 训练成本 ~245 s/seed，PPO ~14 s/seed；样本效率/墙钟不同。
4. 超参未细调（γ=.98 为 mock 设）；SAC γ/α 可能还有空间。
5. 只测 strong base；weak base 50k/20ep：SAC 85.83±0.92 vs PPO 58.42/59.12，见 `../weak_base_unified_mock/`。

## 6. 下一步

- weak base 50k/20ep 已复核：SAC 85.83±0.92、PPO 58.42/59.12，“weak→SAC”成立；下一步扫 SAC α=.5/100k，或先修 base。
- SAC γ/α 微调，看能否追平 PPO；但计算成本仍是问题。
- CARLA 上先跑 PPO α=.15 + shield 基线，再考虑 SAC。
- 仍 CPU-only，不接 CARLA。
