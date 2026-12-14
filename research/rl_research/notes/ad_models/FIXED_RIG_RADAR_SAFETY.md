# fixed-rig 前雷达与 safety layer：约 2.02m 的保守距离偏差

更新：2026-12-12  
来源：`sdk/ivfc_mkz_scene0061_rig.json`、`sdk/examples/ivfc_agent/{safety_layer,radar,geometry}.py`、`report.json` 的扁平 Reset spec。只读，未跑 CARLA/GPU。  
结论先行：`SafetyLayer._radar_front()` 把雷达球坐标转成 **雷达传感器系** XYZ，然后当作 ego 系点做前向走廊；固定 rig 前雷达安装在 `x=+2.0184m`、`yaw=-0.2°`，因此会**低估 ego 到目标的纵向距离约 2.02m**。这是保守偏差（更早刹车），不是碰撞漏洞；但会影响 TTC、动态分类和误触发。雷达 BEV 的 `radar_to_ego()` 正确应用了外参，问题只在 safety layer 的近似路径。

---

## 1. 固定 rig 前雷达安装

`RADAR_FRONT`：

```text
actor_location_m = [2.0184023, ~0, 0.4665244]
carla_rotation_deg = {pitch: 0, yaw: -0.2, roll: 0}
```

即雷达在前保险杠附近，比 ego 原点向前 **2.018m**，略向下/右偏（yaw −0.2°）。

---

## 2. `_radar_front()` 做了什么

`SafetyLayer._radar_front()`：

```python
depth = arr[:, 0]
altitude = arr[:, 1]
azimuth = arr[:, 2]
cos_alt = cos(altitude)
xyz = column_stack((
    depth * cos_alt * cos(azimuth),
    depth * cos_alt * sin(azimuth),
    depth * sin(altitude),
))
return xyz, velocity
```

它没有调用 `sensor_to_ego(xyz, radar_spec)`，注释写“ego 近似”。后续 `_front_obstacle_ex()` 直接把 `xyz[:,0]` 当 ego 前向距离。

`radar.py::RadarBEVBuilder.radar_to_ego()` 则不同：

```python
xyz_sensor = ...
xyz_ego = sensor_xyz_to_ego(xyz_sensor, spec)
```

所以 **BEV 雷达通道是正确的**；只有 safety layer 的 `_radar_front()` 是近似。

---

## 3. 量化偏差

用真实 `SafetyLayer._radar_front()` 对已知 ego 目标做逆投影：

| ego 目标 | 雷达 raw depth | safety 看到 | 正确 ego 距离 | 纵向偏差 |
|---|---:|---:|---:|---:|
| 前方 10m 居中 | 7.982 | 7.982 | 10.000 | **2.02m** |
| 前方 10m、右 2m | 8.228 | 7.975 | 10.000 | **2.03m** |
| 前方 20m 居中 | 17.982 | 17.981 | 20.000 | **2.02m** |

yaw −0.2° 还会带来约 3–6cm 的横向偏差；z 偏移 0.466m 影响高度/地面过滤，但前雷达不受 LiDAR 地面高度过滤影响，影响较小。

CPU-only 测试：`experiments/ad_models/test_fixed_rig_radar_safety.py`。

---

## 4. 影响评估

### 不构成“漏刹车”

雷达距离比 LiDAR/ego 距离短，`distance` 取 `min(LiDAR, radar)` 时更容易触发 AEB，方向是保守的：

- 可能更早刹车、误触发；
- TTC 被低估，动态目标更容易被判为紧急；
- 不会因为雷达距离偏大而漏掉障碍。

### 会影响的场景

1. **纯雷达回退**：LiDAR 缺失/点数不足时，radar 距离直接决定 AEB；2m 偏差会让 10m 目标按 8m 处理。
2. **雷达优先的最近距离**：LiDAR 看到 10m、雷达看到同一目标 7.98m，雷达会覆盖 LiDAR 距离。
3. **TTC/动态分类**：closing speed 不受 x 偏移影响，但 TTC = distance / closing 被低估。
4. **误触发/舒适性**：固定障碍可能过早刹车，影响乘坐体验/效率。

### 不影响

- `radar.py` 的雷达 BEV：`radar_to_ego()` 正确应用了扁平 spec；
- LiDAR 安全走廊：runtime 注入 `lidar_ego`，且 LiDAR 外参已校验；
- S7 模型输入：ORION/MindDrive 不使用雷达，该偏差与 S7 模型无关。

---

## 5. 建议

1. **不要在官方 SDK 里直接改** `_radar_front()`；如需精确雷达 AEB，在自定义 safety wrapper 里先做：

   ```python
   xyz_ego = sensor_to_ego(xyz_sensor, flat_radar_spec)
   ```

   或直接用 `T_actor_from_sensor_carla` 4×4 变换。

2. 若继续使用近似路径，明确它是**保守距离**，不要把 `_radar_front()` 的输出当作精确 ego 距离做日志/评估。
3. `report.json` / Reset spec 是扁平的 `x/y/z/yaw/pitch/roll`；不要传 rig JSON 的嵌套 dict（会触发第 46 轮的 identity 陷阱）。
4. 如果未来把前雷达用于 S5/S7 安全兜底，先跑本测试确认安装偏移。

---

## 6. 参考

- `Open_Docker/sdk/ivfc_mkz_scene0061_rig.json`（`RADAR_FRONT`）
- `Open_Docker/sdk/examples/ivfc_agent/safety_layer.py`（`_radar_front` / `_front_obstacle_ex`）
- `Open_Docker/sdk/examples/ivfc_agent/radar.py`（`radar_to_ego` 正确路径）
- `Open_Docker/sdk/examples/ivfc_agent/geometry.py`（`sensor_to_ego`）
- `Open_Docker/autopilot_collect/runs/pp_test_S6-0017_1/0001-S6-0017/report.json`（扁平 Reset spec）
- `experiments/ad_models/test_fixed_rig_radar_safety.py`
- `FIXED_RIG_SENSOR_EXTRINSICS.md`（第 46 轮外参/nested spec）
