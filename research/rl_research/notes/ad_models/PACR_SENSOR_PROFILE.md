# PACR vehicle/sensor profile vs S7 fixed-rig：passenger native，其他车体只 remap 相机 x/y/z

更新：2026-12-15  
来源：`lensfa-lzd/Bench2Drive-PACR` 的 `configs/vehicles.yaml`、`configs/weather_friction.yaml`、`b2d_pacr/vehicles.py`、`Bench2Drive/.../agent_wrapper.py`；S7 rig `sdk/ivfc_mkz_scene0061_rig.json`。CPU-only；未跑 CARLA/GPU。  
结论先行：PACR 的 4 个车辆 profile 里，**passenger 保持 agent 原生传感器**（`sensors: {}`），所以 S7 fixed-rig 6V+1LiDAR+5radar 只有 passenger 能原样用；micro/performance/van 只定义 **6 相机 + IMU/GPS** 的安装位置，**没有 LiDAR/radar**。`remap_sensor()` 只替换已知 sensor id 的 `x/y/z`；S7 的 LiDAR/5 radar 不在 mounts 里会保留原 MKZ 位置并 warning。Challenge 的 `validate_sensor_configuration()` 还限制 Track.SENSORS 相机 8/雷达 4/LiDAR 2，S7 的 **5 radar 超限**；qualifier 更严（相机 4/雷达 2）。因此 S7 在 PACR 上跨车体比较需要自定义 profile 或先去掉/合并雷达，不能直接当同 rig 结论。

---

## 1. PACR 车辆 profile

| Profile | Blueprint | sensors 内容 |
|---|---|---|
| passenger | `vehicle.lincoln.mkz_2020` | `{}`（保持 agent 原生 sensors） |
| micro | `vehicle.micro.microlino` | 6 cameras + IMU/GPS |
| performance | `vehicle.mercedes.coupe_2020` | 6 cameras + IMU/GPS |
| van | `vehicle.mercedes.sprinter` | 6 cameras + IMU/GPS |

非 passenger profile 的 6 相机 mount 都是重定位的（示例）：

| Profile | CAM_FRONT (x,y,z) |
|---|---|
| micro | `[0.36, 0.00, 1.47]` |
| performance | `[0.76, 0.00, 1.55]` |
| van | `[2.63, 0.00, 2.67]` |
| **S7 fixed-rig** | **`[0.307, -0.016, 1.477]`** |

- micro/performance/van 的 mounts 里**没有 LIDAR_TOP / RADAR_***；
- 所有 non-passenger profile 都有 6 个相机 ID：CAM_FRONT/FRONT_LEFT/FRONT_RIGHT/BACK/BACK_LEFT/BACK_RIGHT + IMU/GPS。

---

## 2. remap_sensor 行为

`b2d_pacr/vehicles.py`：

```python
def remap_sensor(spec, profile):
    """Replace the translation only. Agents can reuse their original specs."""
    mounts = profile["sensors"]
    if not mounts or spec["type"] in PSEUDO_SENSORS or not all(axis in spec for axis in AXES):
        return spec
    sensor_id = spec["id"]
    if sensor_id not in mounts:
        warnings.warn("Keeping agent mount for sensor ...")
        return spec
    return dict(spec, **dict(zip(AXES, mounts[sensor_id])))
```

对 S7：

- **passenger**：`mounts == {}` → 直接 return，S7 原生 14 个传感器全部保留；
- **micro/performance/van**：
  - 6 camera ID 匹配 → **只替换 x/y/z**，FOV/分辨率/旋转保持不变；
  - `LIDAR_TOP`、5 个 `RADAR_*` 不在 mounts → **保留原 MKZ 位置**并 warning；
  - 结果是相机在车体 body mount、LiDAR/radar 仍在 MKZ 位置；不是完整车体标定。

---

## 3. 传感器数量限制

`agent_wrapper.py`：

| 类型 | QUALIFIER 上限 | SENSORS 上限 | S7 fixed-rig |
|---|---:|---:|---:|
| sensor.camera.rgb | 4 | 8 | **6** |
| sensor.lidar.ray_cast | 1 | 2 | **1** |
| sensor.other.radar | 2 | 4 | **5** |
| sensor.other.gnss | 1 | 1 | 1 |
| sensor.other.imu | 1 | 1 | 1 |

结论：

- S7 的 **5 radar > SENSORS 上限 4**，也 > qualifier 上限 2；
- S7 的 6 camera > qualifier 上限 4，但 ≤ SENSORS 上限 8；
- 若走 challenge 的 `validate_sensor_configuration()`，S7 配置会被拒；
- 本地 `tools/evaluate.py` 是否调用该验证需看运行路径；即使不调用，跨模型比较也不公平。

另外：

- `MAX_ALLOWED_RADIUS_SENSOR = 100.0`（`SAVE_PATH` 设置时，Bench2Drive 模式）或 **3.0**（未设置时）；
- S7 fixed-rig 14 个传感器 radius 都 <3.0；
- PACR van `CAM_FRONT [2.63,0,2.67]` radius ≈3.75 >3.0 → 若未设置 `SAVE_PATH`，challenge 验证可能拒绝 van mount；
- B2D 模式通常设置 `SAVE_PATH`，但需确认。

---

## 4. 天气/摩擦表

`configs/weather_friction.yaml`：

| rain | friction scale |
|---:|---:|
| 0 | 1.00 |
| 30 | 0.75 |
| 60 | 0.55 |
| 100 | 0.35 |

中间值线性插值；对 ego 和新建 background vehicles 生效。

---

## 5. 对 S7/S5 的判断

**S7：**

- 若用 **passenger** profile，S7 fixed-rig 6V+1L+5R 可保留原生传感器；
- 若用 micro/performance/van，只有 6 相机被重定位；LiDAR/5 radar 保留 MKZ 位置，且 5 radar 超 challenge 限制；
- FOV/分辨率/旋转不重映射，fixed-rig（FOV64.6/89.34）与 PACR body mounts 仍不同；
- 因此 PACR 的 4 车跨平台结果不能直接代表 S7 fixed-rig 6V 在四辆车上的表现；
- 若要在 PACR 上做 S7 四车评测，需要自定义 vehicle profile（含 LiDAR/radar mounts）或去掉 radar/合并到 ≤4；
- 本地 `tools/evaluate.py` 可能绕过 challenge 验证，但结果要与官方规则分开报告。

**S5：**

- PACR 的 6 相机/车体 mount 不是 S5 施工区专用；
- 但车辆动力学 + 雨摩擦 + 6V 评测框架对 S5 执行层/窄道控制有参考价值。

---

## 6. CPU-only 校验

```text
OK: PACR vehicle/sensor profile compatibility (CPU only).
  4 profiles; passenger native, 3 bodies mount 6 cameras + IMU/GPS
  no LiDAR/radar in micro/performance/van profiles
  S7 6V+1L+5R: radar 5 > SENSORS max 4; cameras 6 > qualifier 4
  remap_sensor moves known camera x/y/z only; unknown LiDAR/radar kept
  weather friction 0/30/60/100 -> 1.00/0.75/0.55/0.35
```

测试：`experiments/ad_models/test_pacr_sensor_profile.py`。  
快照：`repos/ad_models/pacr/bench2drive_pacr/`。

---

## 7. 限制

- 只读 YAML/Python/Rig JSON；未启动 CARLA、未验证 `tools/evaluate.py` 是否调用 challenge 验证；
- 未检查 FOV/旋转/分辨率的实际 remap（代码只 remap x/y/z）；
- 未验证 van 3.75m radius 在 B2D `SAVE_PATH` 模式下的行为；
- 未改 PACR 代码，未提交 PR。

---

## 8. 参考

- <https://github.com/lensfa-lzd/Bench2Drive-PACR>
- `repos/ad_models/pacr/bench2drive_pacr/{vehicles.yaml,weather_friction.yaml,vehicles.py,agent_wrapper.py}`
- `sdk/ivfc_mkz_scene0061_rig.json`
- `experiments/ad_models/test_pacr_sensor_profile.py`
