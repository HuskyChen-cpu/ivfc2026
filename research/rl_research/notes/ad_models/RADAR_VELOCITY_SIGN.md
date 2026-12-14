# CARLA radar 速度/方位符号与 SDK safety layer

更新：2026-12-12  
来源：CARLA 0.9.7 release note、CARLA Talks 2020 "Sensors in CARLA"、CARLA Sensors reference、`sdk/examples/ivfc_agent/{safety_layer,radar}.py`。只读，未跑 CARLA/GPU。  
结论先行：CARLA 雷达 **positive velocity = 远离（receding，蓝色）**，**negative velocity = 接近（approaching，红色）**；`azimuth` 正值在雷达右侧。SDK 的 `closing = max(0, -raw)` 与 `y = depth*sin(azimuth)` 都是**正确**的。上一轮的 2.02m 距离偏差仍在，但速度符号不是问题。

---

## 1. CARLA 官方语义

CARLA 0.9.7 release note：

> red intensity means negative speed, and the blue one refers to positive speed in sensor coordinates.

CARLA Talks 2020 进一步说明：

> white = same speed as radar; **blue = object moves away from the radar; red = object is approaching the radar**.

因此：

| raw velocity | 含义 | 可视化 |
|---:|---|---|
| `v > 0` | 远离雷达 | 蓝色 |
| `v ≈ 0` | 与雷达同速 | 白色 |
| `v < 0` | 接近雷达 | 红色 |

CARLA Sensors reference 的 `velocity` 字段描述为 "Velocity towards the sensor"，这里应理解为“沿雷达到目标的径向分量”，**不是“恒为正的接近速度”**；以 release note/Talks 的颜色语义为准。

---

## 2. SDK 的公式

`SafetyLayer._radar_front()` 原样返回 `velocity`：

```python
velocity = arr[:, 3] if arr.shape[1] >= 4 else None
return xyz, velocity
```

`_front_obstacle_ex()`：

```python
# CARLA 雷达径向速度正值为远离，负值为接近。
raw = _finite_float(velocity[nearest_local], 0.0)
radar_speed_abs = abs(raw)
closing = max(0.0, -raw)
```

这与 CARLA 语义一致：

| raw | `max(0, -raw)` | 结果 |
|---:|---:|---|
| `-5` | `5` | 接近 5 m/s，参与 AEB |
| `0` | `0` | 同速，不触发 |
| `+5` | `0` | 远离，不触发 |

`radar.py` 的注释 “CARLA's convention is positive when receding” 也是正确的。

---

## 3. 方位角符号

`_radar_front()`：

```python
x = depth * cos_alt * cos(azimuth)
y = depth * cos_alt * sin(azimuth)
```

固定 rig 的 radar 坐标系 x 前、y 右；CARLA `azimuth` 正值在右侧，所以 `+azimuth -> +y` 正确。

CPU-only 验证（`test_radar_velocity_sign.py`）：

```text
+azimuth -> sensor y>0 (right): [9.95, 0.9983, 0.0]
raw velocity -5 -> closing 5.0 (approaching, red)
raw velocity +5 -> closing 0.0 (receding, blue)
```

---

## 4. 与上一轮 2.02m 偏差的关系

- **速度符号正确**：`closing = max(0, -raw)` 不需要改。
- **距离仍有约 2.02m 保守偏差**：`_radar_front()` 未应用 `RADAR_FRONT` 的 `x=+2.0184m`/`yaw=-0.2°`，详见 `FIXED_RIG_RADAR_SAFETY.md`。
- **BEV 路径正确**：`radar.py::radar_to_ego()` 应用了 `sensor_to_ego`，速度通道只是把 raw velocity 归一化，不改变符号。

因此：

1. 不要因为“CARLA 文档写 velocity towards the sensor”就翻转 `closing` 符号；官方可视化语义是 negative=approaching。
2. 雷达-only AEB 仍应先修距离外参，而不是改速度符号。
3. 如果接入其他雷达数据集，先确认其速度符号；不要默认与 CARLA 相同。

---

## 5. 参考

- CARLA 0.9.7 release note: <https://carla.org/2019/12/11/release-0.9.7>
- CARLA Talks 2020 "Sensors in CARLA"（blue=away, red=approaching）
- CARLA Sensors reference: <https://carla.readthedocs.io/en/latest/ref_sensors>
- `Open_Docker/sdk/examples/ivfc_agent/safety_layer.py`（`_radar_front` / `_front_obstacle_ex`）
- `Open_Docker/sdk/examples/ivfc_agent/radar.py`（`radar_to_ego`）
- `experiments/ad_models/test_radar_velocity_sign.py`
- `FIXED_RIG_RADAR_SAFETY.md`（第 47 轮距离偏差）
