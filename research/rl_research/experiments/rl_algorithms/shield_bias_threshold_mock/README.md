# Shield lateral thresholds under constant sensor bias (mock)

**CPU、合成 mock、3 seeds；不是 CARLA benchmark。**  
Round 100 显示标准规则 shield（warn 1.2 / hard 1.7）在 bias 下完全不触发。本轮收紧 lateral 阈值，看能否把 shield 变成“bias 限幅器”。

## 1. 设计

- clean strong base + residual PPO α=.15，50k，3 seeds。
- 同一策略，5 种 shield 模式：
  - `off`：无 shield；
  - `standard`：warn 1.2 / hard 1.7；
  - `mid`：warn 0.8 / hard 1.3；
  - `tight`：warn 0.5 / hard 1.0；
  - `very_tight`：warn 0.3 / hard 0.7。
- 条件：clean / lat +0.5 / head +0.1 / both；20 episodes/条件。
- shield 使用带 bias 的观测，与真实部署一致。
- 对照：clean PPO 92.9、lat 77.65、head 87.83、both 70.90。

## 2. 运行

```bash
cd experiments/rl_algorithms/shield_bias_threshold_mock
SEEDS=0,1,2 ../../../envs/rl_smoke/bin/python run.py
```

日志：`run.log`。

## 3. 结果（3 seeds mean reward）

| 条件 | off | standard | mid | tight | very_tight |
|---|---:|---:|---:|---:|---:|
| clean | 92.9 | 92.9 | 92.9 | 92.9 | 92.9 |
| lat +0.5 | **77.7** | **77.7** | **77.7** | 76.6 | 64.2 |
| head +0.1 | 87.8 | 87.8 | 87.8 | 87.8 | **88.2** |
| both | **70.9** | **70.9** | **70.9** | 70.6 | 26.4 |

- arrival / off-road（3 seeds ×20 = 60）：
  - clean、head：所有模式 60/60、0 off-road；
  - lat：very_tight 59/60、0 off-road；
  - both：very_tight 55/60、0 off-road。
- 标准/mid 在所有条件与 off 完全一致（lateral 未触发，或只触发冗余 mutex）。
- tight 在 lat/both 略降（77.7→76.6、70.9→70.6），说明开始干预但收益为负。
- very_tight 在 lat/both 明显崩（64.2 / 26.4），且 both 有 5/60 未到终点；没有 off-road，但任务失败。
- 总耗时 72.7 s。

## 4. 结论

1. **收紧 lateral 阈值不能把 shield 变成 bias 限幅器**：标准/mid 不触发，tight 略伤，very_tight 严重过纠/振荡。
2. very_tight 的 lateral/hard 规则在 lat+0.5 下频繁触发，但用带 bias 的 lateral 做 sign 修正，会把真实 lateral 推向另一侧，形成过纠；both 更严重。
3. **不能靠固定阈值 shield 修 bias**：阈值基于带 bias 的观测，越紧越容易把 bias 当真实偏差处理。
4. 若要 bias-aware shield，必须先去偏观测/估计状态，或使用不依赖绝对 lateral 的约束（例如只限速/只做动作投影）。
5. 所有模式都无 off-road；very_tight 的失败是未到终点/控制质量，不是出界。
6. 与 Round 100 一致：shield 只做安全兜底，不解决 sensor bias。

## 5. 坑

1. mutex 干预率会显示 0–100%，但多数是 env 本就会做的冗余操作；不能当“实际改变动作”。
2. `very_tight` 的 hard 规则 (`|lateral|>0.7`) 在 bias 下几乎持续触发，导致频繁刹车/大转向。
3. 阈值只扫了 4 组；没有做 per-seed 调参，避免过拟合。
4. 只测常值 bias；noise/delay/时变 bias 未覆盖。
5. 所有条件用同一策略；没有针对 bias 重新训练。

## 6. 下一步

- 若要做 bias-aware shield，先做观测去偏，再评估阈值；
- 或只保留 speed/mutex 等与 lateral bias 无关的规则；
- 优先回到 PPO α=.15 + shield 的 clean 基线；
- 仍 CPU-only，不接 CARLA。
