# ReBRAC expert policy under observation noise / action delay

**CPU、合成 mock、2 seeds；不是 CARLA benchmark。**  
对比 PPO（Round 65）与 BC（Round 78），看 ReBRAC 专家策略是否更脆。

## 1. 设计

- 数据：`offline_to_online_calql_mock/expert_seed{0,1}.npz`（5,123/5,135 transitions，10 维/3 维）。
- ReBRAC：3×256 + LayerNorm，batch 256，γ=.999，lr 1e-3，β=1.0；离线 2k（Round 76 显示 2k 优于 5k）。
- 评估：复用 Round 65 的噪声/延迟条件：
  - clean；
  - noise 0.5 / 1.0 / 2.0；
  - delay 1 / 2 / 3。
- 每个条件 20 episodes（seeds 123–142），确定性策略；2 seeds。

## 2. 运行

```bash
cd experiments/rl_algorithms/rebrac_noise_delay_mock
SEEDS=0,1 N_STEPS=2000 ACTOR_BETA=1.0 ../../../envs/rl_offline/bin/python run.py
```

日志：`run.log`。

## 3. 结果（2 seeds mean reward）

| 条件 | ReBRAC | BC（Round 78） | PPO clean（Round 65） |
|---|---:|---:|---:|
| clean | **93.15** | 93.05 | 92.9 |
| noise 0.5 | 91.65 | 91.7 | 91.5 |
| noise 1.0 | 89.75 | 89.78 | 89.6 |
| noise 2.0 | 85.45 | 85.45 | 85.4 |
| delay 1 | **92.7** | 92.48 | 92.4 |
| delay 2 | **91.4** | 91.25 | 91.2 |
| delay 3 | **89.0** | 88.73 | 88.7 |

- 所有条件 arrival 80/80、off-road 0。
- ReBRAC 在 clean/delay 上略高（约 +0.2–0.3），noise 与 BC/PPO 基本重合。
- 结论：**ReBRAC 专家策略没有比 BC/PPO 更脆**；三种策略的退化曲线几乎重合。
- 总耗时 35.9 s（2 seeds，含 7 条件 × 20 episodes）。

## 4. 坑

1. 2 seeds、20 episodes/条件；不是大规模基准。
2. ReBRAC 用 2k checkpoint（Round 76 显示 2k 优于 5k），未扫 β。
3. mock 噪声只加 speed/lateral/heading/prev action；真实传感器噪声可能更复杂。
4. 所有条件都到终点、无出界；reward 差异只是控制质量。

## 5. 下一步

- 用 r16 真实专家数据训练 ReBRAC/BC，再测真实噪声/延迟；
- 同 seed 对比 ReBRAC / BC / Cal-QL / PPO；
- 真实 CARLA 先测分布，再决定增强；
- 仍 CPU-only，不接 CARLA。
