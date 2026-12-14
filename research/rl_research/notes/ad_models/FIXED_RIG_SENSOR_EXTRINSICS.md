# fixed-rig 传感器外参：14 个 `T_actor_from_sensor_carla` 与 SDK 变换一致性

更新：2026-12-12  
来源：`sdk/ivfc_mkz_scene0061_rig.json`、`sdk/examples/ivfc_agent/{bev,geometry,ivfc_bev}.py`、`autopilot_collect/.../report.json`。只读，未跑 CARLA/GPU。  
结论先行：rig JSON 的 14 个传感器（6 相机 + 5 雷达 + LiDAR + IMU + GPS）的 `T_actor_from_sensor_carla` 与 `bev._spec_pose() + _carla_rotation_matrix()` **完全一致**（最大误差 5.2e-16）。但有一个嵌套 spec 陷阱：`geometry.sensor_to_ego()` 只认扁平 `x/y/z/roll/pitch/yaw`；直接把 rig JSON 的 sensor dict（`actor_location_m` / `carla_rotation_deg`）传进去会**静默按 identity 处理**。runtime 的 Reset spec 是扁平的，所以正常路径没问题；离线脚本必须 flatten。

---

## 1. 14 个传感器的矩阵一致性

校验方法：

```python
x, y, z, roll, pitch, yaw = bev._spec_pose(spec)   # 支持嵌套
R = bev._carla_rotation_matrix(roll, pitch, yaw)   # Rz(yaw) Ry(-pitch) Rx(-roll)
T = [[R, [x,y,z]], [0,0,0,1]]
```

对比 rig JSON 的 `T_actor_from_sensor_carla`：

| 传感器 | 类型 | max error |
|---|---|---:|
| RADAR_FRONT / FL / FR / BL / BR | radar | ≤1.1e-16 |
| LIDAR_TOP | lidar | 1.1e-16 |
| CAM_FRONT / FR / BR / B / BL / FL | camera | ≤5.2e-16 |
| IMU | imu | 0 |
| GPS | gnss | 0 |

结论：SDK 的 `sensor_to_ego`/BEV 所用的 CARLA 旋转约定（pitch/roll 取负）与官方标定矩阵一致，覆盖全部传感器，不只 LiDAR。

CPU-only 测试：`experiments/ad_models/test_fixed_rig_sensor_extrinsics.py`。

---

## 2. 嵌套 spec 陷阱

rig JSON 的 sensor dict 是嵌套格式：

```json
{
  "actor_location_m": [-0.4498847, 0.0, 1.8067544],
  "carla_rotation_deg": {"pitch": -1.388, "yaw": -0.1247, "roll": 0.3381},
  "T_actor_from_sensor_carla": [[...], ...]
}
```

但 `geometry.sensor_to_ego()` 只读取扁平 key：

```python
yaw = radians(_spec_float(spec, 'yaw'))     # 嵌套时 = 0
pitch = -radians(_spec_float(spec, 'pitch')) # 嵌套时 = 0
x = _spec_float(spec, 'x')                   # 嵌套时 = 0
...
```

因此：

```python
sensor_to_ego(points, rig["sensors"]["LIDAR_TOP"])
# -> points 原样返回（identity），不报错
```

更隐蔽的是 `bev.sensor_xyz_to_ego()`：

```python
geometry_fn = _resolve_geometry_sensor_to_ego()
transformed = geometry_fn(points, spec)
if shape_ok:
    return transformed   # identity 也是合法 shape，直接返回
# 只有异常才 fallthrough 到本地 _spec_pose 版本
```

所以嵌套 spec 也不会走 `bev._spec_pose` 的 fallback，结果同样是 identity。

CPU-only 复现：

```text
nested LIDAR_TOP -> sensor_to_ego is IDENTITY (trap)
nested LIDAR_TOP -> bev.sensor_xyz_to_ego is IDENTITY (same trap)
```

### 影响范围

- **正常 runtime 路径没问题**：`report.json` 的 Reset sensors 是扁平字段：
  ```json
  {"id": "front", "x": 0.307, "y": -0.0159, "z": 1.477,
   "pitch": -0.323, "yaw": -0.325, "roll": -0.046}
  ```
  `runtime.py` 的 `SensorRegistry` 直接保存这些扁平 spec，`sensor_to_ego` 能正确读取。
- **离线脚本/自定义 adapter**：如果直接把 `rig.json` 的 `sensors` dict 传给 `sensor_to_ego` 或 `sensor_xyz_to_ego`，会得到 identity。LiDAR 的 x 偏移 −0.45m、pitch −1.39°，近距离影响不大，但雷达/远处点会偏；不能依赖这种“差不多”。
- **`ivfc_bev._rig_from_reset()`**：它用 `spec.get('x')` 等扁平字段重建 rig；如果未来 Reset 改成嵌套格式，这里也会得到零位姿。当前 report.json 是扁平的，所以正常路径没问题。
- **safety layer 回退**：`safety_layer._ego_points()` 在请求带 `sensor_specs` 时调用 `sensor_xyz_to_ego`；如果 spec 是嵌套的，会 identity。runtime 正常会注入 `lidar_ego`，所以优先走已变换点；但自定义 Step 请求要小心。

---

## 3. 正确用法

### 3.1 runtime / Reset spec（扁平）

无需改动：

```python
lidar_spec = registry.specs[registry.lidar_id]
lidar_ego = LidarBEVBuilder(config).to_ego(obs.lidar, lidar_spec)
```

### 3.2 使用 rig JSON（嵌套）

先 flatten：

```python
def flatten_sensor_spec(spec: dict) -> dict:
    loc = spec["actor_location_m"]
    rot = spec.get("carla_rotation_deg", {})
    return {
        "x": float(loc[0]), "y": float(loc[1]), "z": float(loc[2]),
        "roll": float(rot.get("roll", 0.0)),
        "pitch": float(rot.get("pitch", 0.0)),
        "yaw": float(rot.get("yaw", 0.0)),
    }

flat = flatten_sensor_spec(rig["sensors"]["LIDAR_TOP"])
ego = sensor_to_ego(points, flat)
```

或者直接用权威矩阵：

```python
T = np.asarray(rig["sensors"]["LIDAR_TOP"]["T_actor_from_sensor_carla"])
ego = (T @ np.hstack([points[:, :3], np.ones((len(points), 1))]).T).T[:, :3]
```

### 3.3 不要修改官方 SDK

这是 SDK 的边界行为，不建议在官方文件里直接改 `sensor_to_ego`；在适配层 flatten 即可。若后续允许提交 SDK patch，最小修复是让 `geometry.sensor_to_ego` 复用 `bev._spec_pose`（或支持嵌套字段）。

---

## 4. 对 S7/S5 的影响

1. 固定 rig 的 LiDAR/雷达外参与官方矩阵一致，S7 的 LiDAR BEV/安全走廊可以使用同一套 `sensor_to_ego`。
2. 相机 `lidar2img` 已单独校验；本检查只覆盖 LiDAR/雷达/IMU/GPS 的 4×4 外参。
3. 任何用 rig JSON 直接做离线点云变换的脚本，必须先 flatten；否则 identity 不会报错。
4. S5 teacher 数据采集如果记录原始 LiDAR（传感器系），回放/可视化时也要注意同一陷阱。

---

## 5. 参考

- `Open_Docker/sdk/ivfc_mkz_scene0061_rig.json`
- `Open_Docker/sdk/examples/ivfc_agent/bev.py`（`_spec_pose` / `_carla_rotation_matrix` / `sensor_xyz_to_ego`）
- `Open_Docker/sdk/examples/ivfc_agent/geometry.py`（`sensor_to_ego`）
- `Open_Docker/sdk/examples/ivfc_agent/ivfc_bev.py`（Reset spec -> rig row）
- `Open_Docker/sdk/examples/ivfc_agent/safety_layer.py`（`_ego_points`）
- `Open_Docker/autopilot_collect/runs/pp_test_S6-0017_1/0001-S6-0017/report.json`（扁平 Reset spec 样例）
- `experiments/ad_models/test_fixed_rig_sensor_extrinsics.py`
