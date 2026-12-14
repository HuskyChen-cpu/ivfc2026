# Known start-offset correction for bias calibration (mock)

**CPU、合成 mock、3 seeds；不是 CARLA benchmark。**  
Round 90 显示：起点系统性偏移会污染 reset 校准。本轮测最直接的修复：**如果起点 pose 已知（地图/定位），先从校准样本减掉已知 offset，再估计传感器 bias**。

## 1. 设计

- clean strong base + residual PPO α=.15，50k，3 seeds；训练无 bias。
- 校准 K=10 次 reset，校准起点与评估起点同分布偏移。
- 方法：
  - `no_calib`：不校准；
  - `oracle`：减真实 bias（不修起点 offset，只做上限参考）；
  - `reset10_unknown`：直接用测量均值估计（Round 90 方法）；
  - `reset10_known`：估计时先减已知起点 offset，再取均值。
- 场景：lat +0.5（起点 lateral 0/±0.2/±0.5）、head +0.1（起点 heading 0/±0.05/±0.1）、both（0/±0.2,0.05）。

## 2. 运行

```bash
cd experiments/rl_algorithms/known_offset_bias_calibration_ppo_mock
SEEDS=0,1,2 ../../../envs/rl_smoke/bin/python run.py
```

日志：`run_seed0.log`、`run_seed12.log`。

## 3. 结果（3 seeds mean reward）

| 场景 | no_calib | oracle | reset10_unknown | reset10_known |
|---|---:|---:|---:|---:|
| lat+0.5 / off0 | 77.67 | 92.93 | **91.77** | **91.77** |
| lat+0.5 / off+0.2 | 77.37 | 92.63 | 89.67 | **91.33** |
| lat+0.5 / off-0.2 | 77.77 | 92.43 | 85.33 | **91.63** |
| lat+0.5 / off+0.5 | 76.53 | 91.10 | 79.53 | **89.93** |
| lat+0.5 / off-0.5 | 77.63 | 90.77 | 75.13 | **90.40** |
| head+0.1 / off0 | 87.83 | 92.93 | **91.77** | **91.77** |
| head+0.1 / off+0.05 | 87.87 | 92.50 | **92.07** | 91.57 |
| head+0.1 / off-0.05 | 87.53 | 92.57 | 88.37 | **91.47** |
| head+0.1 / off+0.1 | 87.57 | 91.70 | 88.80 | **90.90** |
| head+0.1 / off-0.1 | 87.10 | 91.73 | 84.63 | **90.83** |
| both / off0 | 70.90 | 92.93 | **91.77** | **91.77** |
| both / off+0.2+0.05 | 70.77 | 92.17 | 86.07 | **91.07** |
| both / off-0.2-0.05 | 70.60 | 92.00 | 81.63 | **91.23** |

- 所有场景 arrival 60/60、off-road 0；总耗时 82.3 s。
- `reset10_known` 在所有偏移下稳定在 **89.9–91.8**，接近 oracle（90.8–92.9）；`reset10_unknown` 在负偏移掉到 75.1–85.3。
- 相比 no_calib：lat+0.5/off+0.5 从 76.53 → 89.93；lat+0.5/off-0.5 从 77.63 → 90.40；both 负偏移从 70.60 → 91.23。
- 与 oracle 仍差 1–2 分，主要来自 K=10 的有限样本估计误差；不是起点 offset 残留。

## 4. 结论

1. **已知起点 offset 是 reset 校准的关键修复**：先把“起点不在中心”从测量中扣掉，剩下才是传感器 bias。
2. 在模拟中，`reset10_known` 对 ±0.5 m lateral、±0.1 rad heading 的起点偏移都稳定，接近 oracle。
3. **但“起点 pose 已知”是强假设**：需要地图定位/车道级 localization/固定发车工装；若只有车道线观测，起点 offset 仍在同一通道里，无法区分。
4. 实践决策树：
   - 起点 pose 已知 → `reset10_known`；
   - 起点零均值但未知 → `reset10_unknown`（Round 89）；
   - 起点可能偏移且未知 → shrink 0.5–0.8 + no_calib 兜底，或独立传感器；
   - 时变 bias → 在线/冗余估计。
5. 所有场景都到终点、无出界；reward 差异是控制质量，不是碰撞率。

## 5. 坑

1. “known offset”在 mock 中是精确值；真实定位误差会直接进入 bias 估计，需要把定位误差计入。
2. 校准 K=10 的估计误差仍让 clean/各条件比 oracle 低 1–2 分。
3. 起点 offset 只测了静态常量；真实发车位置可能随 episode 变化。
4. 3 seeds 主要改变策略；校准统计量固定，方法间差异很稳定。
5. 只测常值 bias；漂移/时变 bias 未覆盖。

## 6. 下一步

- 给 known offset 加定位噪声（σ=0.05/0.1/0.2），量化“定位误差 → bias 估计误差 → reward”；
- 真实 r16 起步分布与定位精度统计；
- 在线/冗余估计（IMU/里程计 + 车道测量）；
- 仍 CPU-only，不接 CARLA。
