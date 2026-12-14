# PPO α=.15 strong base: 5 seeds (mock)

**CPU、5 seeds、50k/seed、20 eval episodes；strong-base 最终对照。**  
用于和 SB3 SAC 同预算/同 eval 协议比较；PPO 仍是第一基线。

## 1. 设计

- mock IVFC 10 维/3 维 residual；α=.15，strong base。
- PPO（与 `residual_ppo_mock` 同超参）：n_steps 512、batch 256、n_epochs 10、γ=.98、GAE .95、clip .2、ent .01、lr 3e-4。
- 50k/seed；20 eval episodes；5 seeds；CPU。

## 2. 运行

```bash
cd experiments/rl_algorithms/ppo_strong_5seed_mock
for s in 0 1 2 3 4; do
  SEED=$s ALPHA=0.15 BASE_MODE=strong TAG=ppo_strong_s$s \
    ../../../envs/rl_smoke/bin/python run.py > run_seed$s.log 2>&1
done
```

日志：`run_seed0.log` … `run_seed4.log`。

## 3. 结果（5 seeds）

| seed | residual_eval | wall_s |
|---:|---:|---:|
| 0 | 93.5 ± 1.2 | 14.6 |
| 1 | 92.9 ± 1.2 | 14.3 |
| 2 | 92.4 ± 1.0 | 14.3 |
| 3 | 92.2 ± 1.0 | 14.3 |
| 4 | 90.4 ± 1.0 | 13.9 |
| **mean ± std** | **92.28 ± 1.04** | ~14 s/seed |

- base 80.3；eval progress ~100；本次日志未单独记录 off-road 指标。
- 同预算/同 20-episode eval 下：
  - **PPO 92.28 ± 1.04**（5 seeds，~14 s/seed）；
  - **SB3 SAC 90.38 ± 1.23**（5 seeds，50k best-of-5，~250 s/seed）；
  - Tianshou SAC 86.32 ± 0.45（3 seeds）；
  - base 80.3。
- PPO 比 SAC 高约 **+1.9**、方差略小，训练快约 **17×**（14 s vs 250 s）。

## 4. 结论

1. **strong base 上 PPO α=.15 仍是第一选择**：92.28±1.04，高于 SAC 90.38±1.23。
2. **SAC 已接近 PPO**：50k/20ep 下 SAC 90.4，不再是旧 77.3；但训练成本 ~17×，方差略大。
3. **Tianshou SAC 86.32 不优先**；SB3 SAC 更强。
4. **弱 base/大修正优先 SAC（50k/20ep 已确认：85.83±0.92 vs PPO 58.42±10.75）**；strong base 小修正优先 PPO。
5. 所有条件都到终点、无出界；差异是控制质量，不是安全。

## 5. 坑

1. PPO 是 50k 后单次 eval；SAC 是 best-of-5；同 best-of-5 复核 PPO 92.46±0.71，结论不变（见 `../ppo_strong_bestof_mock/`）。
2. 5 seeds/20 episodes；CARLA 不能外推。
3. PPO 超参是之前扫过的 α=.15；SAC 超参未细调。
4. 计算成本差异大：PPO 14 s/seed vs SAC 250 s/seed；样本效率/墙钟不是一回事。
5. 只测 strong base；weak base 50k/20ep：SAC 85.83±0.92 vs PPO 58.42±10.75（best-of-5 59.12±9.31），见 `../weak_base_unified_mock/`。

## 6. 下一步

- weak base 已完成 50k/20ep 复核：SAC 85.83±0.92、PPO 58.42/59.12，“weak→SAC”成立；下一步扫 SAC α=.5/100k，或先修 base。
- SAC γ/α 微调，看能否追平 PPO；但计算成本仍是问题。
- CARLA 上先跑 PPO α=.15 + shield 基线，再考虑 SAC。
- 仍 CPU-only，不接 CARLA。
