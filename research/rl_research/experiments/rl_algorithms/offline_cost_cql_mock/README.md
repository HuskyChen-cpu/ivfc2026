# Cost-penalized offline CQL（mock，CPU smoke）

**CPU、19.7k transitions、3 个 λ；检验“naive cost penalty + offline CQL”能不能得到 reward-cost Pareto。**  
不是 COptiDICE；只是最朴素的 scalar cost penalty baseline。

## 1. 设计

- mock IVFC 10 维/3 维 residual；weak base（0.35 throttle、无 steer）。
- 收集 160 episodes（约 19.7k transitions），residual 随机 `N(0,.4)`；记录 `cost = |lateral|>1.0`。
- d3rlpy CQL：batch 256、γ=.98、lr 3e-4、conservative_weight=5.0、3k steps；CPU。
- 训练 reward：`r - λ c`，λ = 0 / 0.5 / 1.0。
- 闭环 eval 10 episodes（seed 123–132）：reward、cost、progress、speed、`|lat|`、arrival、cost episodes。

## 2. 运行

```bash
cd experiments/rl_algorithms/offline_cost_cql_mock
CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 \
  ../../../envs/rl_offline/bin/python run.py
```

日志：`run.log`。

## 3. 结果

数据：n=19,686，cost step rate **0.2987**，reward mean 0.155。

| λ | reward | cost | progress | speed | `|lat|` | arrival | cost episodes |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.0 | 15.20 | **31.2** | 55.2 | 5.77 | 1.71 | 3/10 | 9/10 |
| 0.5 | 18.47 | 39.6 | 62.1 | 5.84 | 1.54 | 4/10 | 8/10 |
| 1.0 | **19.19** | **45.1** | 64.7 | 6.11 | 1.75 | 4/10 | 10/10 |

- **λ 越大，reward 和 cost 都上升**，没有形成“reward 接近、cost 下降”的 Pareto。
- λ=1 的 progress 更高（64.7 vs 55.2），说明策略更愿意前进/加速；cost 与 progress/speed 在这个任务里正相关。
- 3 个 λ 的 arrival 都只有 3–4/10；CQL 3k 在 weak-base 数据上远未学到好策略。
- 这是 **负结果**：朴素 scalar cost penalty 不足以做 offline safe；不能把它当 COptiDICE 证据。

## 4. 结论

1. **naive cost penalty 不会自动带来安全 tradeoff**：λ=0→1，reward +4.0、cost +13.9、progress +9.5。
2. cost 与 progress/speed 在 mock 中耦合；只压 cost 可能改变策略去“更少动/更多动”，需要分布级约束（COptiDICE/对偶）而不是标量惩罚。
3. CQL 3k 在 weak-base 数据上策略质量差（arrival 3–4/10），不能据此评价 CQL 本身；这是 smoke。
4. 对 IVFC：先做 cost 标签审计 + cost critic holdout；offline safe 仍 P2/P3；第一版继续 online cost critic + Lagrangian + shield。
5. 需要真正实现 COptiDICE/PDCA 或至少 cost critic + dual，而不是 `r - λc`。

## 5. 坑

1. **cost 与 reward 相关**：lateral cost 常在高速/转弯时触发；压 cost 可能同时改变速度/进度。
2. **λ 的尺度**：reward 每步均值 0.155、cost 0.299；λ=1 让 reward 目标变负，CQL 仍可能学“前进”，因为 Q 的排序/数据分布。
3. **CQL 3k 不够**：arrival 3–4/10、progress 55–65；不能评价算法上限。
4. **只 1 seed/λ**：这是 smoke，不是性能对比；需要 3 seeds/更长训练。
5. **数据是 weak base + 随机 residual**，不是专家数据；真实 r16 的 cost 分布更稀疏。
6. **不是 COptiDICE**：没有 stationary distribution correction、没有 cost dual；只是 scalar penalty baseline。
7. **闭环 eval 10 episodes** 方差大；arrival/cost episodes 只能看方向。

## 6. 下一步

- 若继续 offline safe：实现 cost critic + dual（或 COptiDICE-lite），而不是标量惩罚；先做 3 seeds/更长训练。
- 若回到主线：cost 标签审计 + failure 数据；第一版仍 online cost critic + shield。
- 仍 CPU-only，不接 CARLA。
