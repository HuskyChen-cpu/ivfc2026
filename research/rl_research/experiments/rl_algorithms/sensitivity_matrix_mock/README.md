# Dynamics parameter sensitivity matrix (mock)

**CPU、合成 mock、3 seeds；不是 CARLA benchmark。**  
Round 115/116 分别做了 drag（正结果）和 steer gain（中性）；本轮不训练新的 oracle，而是先用 nominal residual PPO 做**参数敏感性矩阵**，回答“哪些参数真的值得 RMA”。

## 1. 设计

- 训练 nominal residual PPO α=.15，默认参数，50k，3 seeds（10 维观测，无参数输入）。
- 默认参数：`drag=.15`、`max_accel=3.0`、`max_decel=5.0`、`steer_gain=1.0`。
- 单参数网格：
  - `drag`: 0.075 / 0.105 / 0.150 / 0.195 / 0.300（0.5×/0.7×/1.0×/1.3×/2.0×）；
  - `max_accel`: 1.5 / 2.1 / 3.0 / 3.9 / 4.5（0.5×/0.7×/1.0×/1.3×/1.5×）；
  - `max_decel`: 2.5 / 3.5 / 5.0 / 6.5 / 7.5；
  - `steer_gain`: 0.70 / 0.85 / 1.00 / 1.15 / 1.30。
- 组合条件：
  - `combo_low`：drag .105、accel 2.1、decel 3.5、steer .85；
  - `combo_high`：drag .195、accel 3.9、decel 6.5、steer 1.15；
  - `combo_worst`：drag .30、accel 1.5、decel 2.5、steer 1.3。
- 每条件 20 episodes × 3 seeds；记录 reward/progress/arrival/off-road/speed/`|lat|`/`|steer|`。

## 2. 运行

```bash
cd experiments/rl_algorithms/sensitivity_matrix_mock
SEEDS=0,1,2 ../../../envs/rl_smoke/bin/python run.py
../../../envs/rl_smoke/bin/python diag_brake.py
```

日志：`run.log`、`diag_brake.log`。

## 3. 结果（3 seeds，mean±std）

所有条件 **60/60 arrival、0 off-road**；差异主要是速度/舒适，不是碰撞。

### 3.1 单参数

| 参数 | 值 | reward | drop vs nominal | 平均速度 |
|---|---:|---:|---:|---:|
| drag | 0.075 | 78.8 ± 0.4 | 14.2 | 6.36 |
| drag | 0.105 | 84.4 ± 0.4 | 8.5 | 6.15 |
| drag | 0.150 | 92.9 ± 0.4 | 0 | 5.87 |
| drag | 0.195 | 84.0 ± 0.3 | 9.0 | 5.61 |
| drag | 0.300 | 61.5 ± 0.3 | **31.5** | 5.08 |
| max_accel | 1.5 | **56.3 ± 0.4** | **36.6** | 4.98 |
| max_accel | 2.1 | 77.3 ± 0.3 | 15.6 | 5.45 |
| max_accel | 3.0 | 92.9 ± 0.4 | 0 | 5.87 |
| max_accel | 3.9 | 86.6 ± 0.4 | 6.4 | 6.14 |
| max_accel | 4.5 | 83.6 ± 0.4 | 9.3 | 6.26 |
| max_decel | 2.5 | 92.9 ± 0.4 | 0 | 5.87 |
| max_decel | 3.5 | 92.9 ± 0.4 | 0 | 5.87 |
| max_decel | 5.0 | 92.9 ± 0.4 | 0 | 5.87 |
| max_decel | 6.5 | 92.9 ± 0.4 | 0 | 5.87 |
| max_decel | 7.5 | 92.9 ± 0.4 | 0 | 5.87 |
| steer_gain | 0.70 | 92.5 ± 0.4 | 0.4 | 5.87 |
| steer_gain | 0.85 | 92.8 ± 0.4 | 0.2 | 5.87 |
| steer_gain | 1.00 | 92.9 ± 0.4 | 0 | 5.87 |
| steer_gain | 1.15 | 93.0 ± 0.4 | -0.1 | 5.87 |
| steer_gain | 1.30 | 93.1 ± 0.5 | -0.2 | 5.87 |

### 3.2 组合

| 条件 | reward | drop | 速度 |
|---|---:|---:|---:|
| combo_low | 90.4 ± 0.3 | 2.5 | 5.79 |
| combo_high | 93.4 ± 0.5 | -0.5 | 5.92 |
| combo_worst | **-7.3 ± 0.4** | **100.2** | **3.95** |

- `combo_worst` 的 drop 100.2 **大于单参数 drop 之和**（36.6+31.5+0+0.4≈68.5），说明组合/非线性会放大退化。
- 但它仍然 **60/60 arrival、0 off-road**；只是速度 3.95 m/s、reward 为负。**只看到达率/出界会漏掉严重退化**。

### 3.3 Brake 诊断

`diag_brake.log`（nominal，5 episodes）：

```text
nominal      brake_mean=0.0000 brake_max=0.000 throttle_mean=0.351 speed_mean=5.86
decel2.5     brake_mean=0.0000 brake_max=0.000 ...
decel7.5     brake_mean=0.0000 brake_max=0.000 ...
```

- 这个 nominal 策略**完全不刹车**，所以 `max_decel` 在 2.5–7.5 范围内对结果没有任何影响。
- 不能据此说“brake gain 不重要”；只能说**在这个不需要刹车的 mock 任务里不重要**。真实 IVFC 的急刹/停车/弯道需要单独场景重测。

## 4. 结论

1. **优先 RMA 的参数**：`max_accel`（低值 drop 36.6）和 `drag`（高值 drop 31.5、低值 14.2）。两者都直接影响速度跟踪，且 nominal 无法靠反馈完全补偿。
2. **暂不优先**：`steer_gain`（最大 drop 0.4）和 `max_decel`（本 mock 中 0）。前者与 Round 116 一致；后者是因为策略不刹车。
3. **组合最坏情况会崩**：drop 100.2，但 arrival/off-road 仍然完美；评测必须看 reward/速度/时间/comfort，不能只看到达率。
4. **敏感性矩阵是 RMA 的前置筛选**：先扰动参数、看 nominal 掉多少；只对“掉得多”的参数做 history/oracle 训练，避免为可辨识但无控制收益的参数加模块。
5. 本矩阵是 one-at-a-time + 3 个组合，不是全因子；真实系统参数耦合更强，需要更系统的 DoE/敏感性分析。

## 5. 坑

1. nominal 只训了 50k；200k 可能改变绝对 reward，但 drag/steer 的敏感性方向与 Round 115/116 的 200k 结果一致。
2. `max_accel`/`max_decel` 只在这个 mock 网格上测；真实车辆的低速/高速/弯道敏感性可能不同。
3. 没有把 latency 放进来；之前 delay 结果：clean 92.9、delay3 88.7（约 -4.5%），本轮不重复。
4. 所有条件都到达终点、无出界；不能把 reward 差异当安全结论。
5. `max_decel` 零效应是“策略不刹车”导致的，不是物理上不重要；需要 brake-required 场景（停车/急刹/弯道）重测。
6. 组合只测了 3 个点；`combo_worst` 的 -7.3 是极端组合，不代表任意组合都会崩。

## 6. 下一步

- 加 **brake-required** 场景（目标速度阶跃/停车/弯道），再测 brake gain；否则不要为 brake gain 做 RMA。
- 把 latency、sensor bias 加入同一个敏感性矩阵；先筛参数，再决定 RMA。
- 对 `max_accel` + `drag` 做双参数 RMA/history 估计，检查是否仍可辨识、是否会互相混淆。
- 仍 CPU-only，不接 CARLA；RL 主线回到 PPO α=.15 + shield。
