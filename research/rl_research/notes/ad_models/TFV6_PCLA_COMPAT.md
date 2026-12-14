# TFv6 / PCLA 本地代码级检查

更新：2026-12-11  
来源：`/home/husky/IdeaProjects/ivfc2026/PCLA/pcla_agents/transfuserv6`（只读） + `pcla_bridge/samples/sensor_packs/tfv6_*`。未加载权重、未跑 CARLA。  
结论先行：TFv6 是 **6V + 2LiDAR + 4Radar** 的 IL 学生，输出 **8 waypoints @4Hz（2s）+ 10 route checkpoints + target speed**；fixed-rig 适配成本高，不能直接部署，也不是 S5 教师。

---

## 1. 代码位置

- `PCLA/pcla_agents/transfuserv6/lead/`
  - `inference/sensor_agent.py`
  - `inference/closed_loop_inference.py`
  - `inference/config_closed_loop.py`
  - `tfv6/tfv6.py`（`Prediction` dataclass）
  - `common/sensor_setup.py`
  - `training/config_training.py`
- 传感器样例：
  - `PCLA/pcla_bridge/samples/sensor_packs/tfv6_4cameras+noradar+visiononly/manifest.json`
  - `PCLA/pcla_bridge/samples/sensor_packs/tfv6_regnet+resnet+notown13/manifest.json`

---

## 2. 实际传感器（manifest）

| 相机 | 位置 (x,y,z) | yaw | 分辨率 | FOV |
|---|---|---|---|---|
| rgb_1 front-left | (0.0, -0.3, 2.25) | -57.5° | 384×384 | 60° |
| rgb_2 front | (0.25, 0.0, 2.25) | 0° | 384×384 | 60° |
| rgb_3 front-right | (0.0, +0.3, 2.25) | +57.5° | 384×384 | 60° |
| rgb_4 rear-right | (-0.3, +0.3, 2.25) | +122.5° | 384×384 | 60° |
| rgb_5 rear | (-0.55, 0.0, 2.25) | 180° | 384×384 | 60° |
| rgb_6 rear-left | (-0.3, -0.3, 2.25) | -122.5° | 384×384 | 60° |

- LiDAR：2× `sensor.lidar.ray_cast`，位置 (0,0,2.5)，yaw -90° / -270°（前后各一）。
- Radar：4× `sensor.other.radar`，位置 (±2.6, 0, 0.6)，yaw -45/45/135/225°，FOV 90°×0.1°。
- IMU/GNSS/speedometer。

与 fixed-rig 对比：
- 相机数量/命名接近；但 **z=2.25 vs fixed≈1.48**，前视 FOV60 vs 64.56；后视 FOV60 vs 89.34；
- fixed 只有 1 LiDAR，TFv6 要 2；
- fixed 有 5 radar，TFv6 只 4 个（且位置/朝向不同）。

---

## 3. 模型输出/控制

`lead/tfv6/tfv6.py` 的 `Prediction`：

```python
pred_future_waypoints: (bs, n_waypoints, 2)
pred_route: (bs, n_checkpoints, 2)
pred_target_speed_scalar: (bs,)
```

`training/config_training.py`：

- `num_way_points_prediction = 8`（CARLA，4Hz，2s）
- `num_route_points_prediction = 10`
- `waypoints_spacing = 5`（4Hz）
- `target_speed_classes = [0,4,8,10,13.89,16,17.78,20]` m/s

`config_closed_loop.py` 默认控制模态：

```python
steer_modality = "route"
throttle_modality = "target_speed"
brake_modality = "target_speed"
```

- 即：横向用 `pred_route` -> LateralPID；纵向用 `pred_target_speed_scalar` -> PID/brake。
- `closed_loop_inference.py` 也提供 `execute_waypoints()`；可切换 `steer_modality`/`throttle_modality` 到 waypoint。
- 输出不是 6×2；8 waypoints 可按时间/弧长重采样到 6×2，但需确认时间间隔。

---

## 4. 权重

- `open_loop_inference.py` 从 `model_path` 加载 `*.pth`（prefix 匹配），没有仓库内权重。
- PCLA sensor pack 只是传感器样例，不包含 checkpoint。
- 因此本机没有 TFv6 权重；不能做加载 smoke。

---

## 5. 与 IVFC fixed-rig 的适配

| 项 | TFv6 | fixed-rig | 改造 |
|---|---|---|---|
| 相机 | 6×384² FOV60，z2.25 | 6×1600×900 FOV64.5/89.3，z≈1.48 | resize/crop + 重训 stem；z 差异大 |
| LiDAR | 2× | 1× 70m | 复制/补零或改输入 |
| Radar | 4× | 5× | 选 4 路或改输入 |
| 输出 | 8 wp @4Hz + 10 route + speed | 6×2 + 20×2 | 重采样/映射 |
| 训练 | 全量 4×H100 级 | 单 3090 | 只能推理/小规模微调 |

结论：**高改造**；适合作为“强基线”，不是 S5 教师，也不是最快 S7 落地。

---

## 6. 参考

- PCLA TFv6：`PCLA/pcla_agents/transfuserv6/lead/`
- 官方 LEAD：<https://github.com/kesai-labs/lead>
- 传感器样例：`PCLA/pcla_bridge/samples/sensor_packs/tfv6_4cameras+noradar+visiononly/manifest.json`
- 固定 rig：`sdk/ivfc_mkz_scene0061_rig.json`
