# LEAD/TFv6 传感器 rig 与 fixed-rig：2L/4R vs 1L/5R，不是 drop-in

更新：2026-12-12  
来源：`PCLA/pcla_agents/transfuserv6/lead/common/{config_base.py,sensor_setup.py}`、`training/config_training.py`、`sdk/ivfc_mkz_scene0061_rig.json`。只读；未跑 CARLA/GPU。  
结论先行：LEAD/TFv6 是 **6V + 2 LiDAR + 4 radar**，fixed-rig 是 **6V + 1 LiDAR + 5 radar**，且 LiDAR/radar 的安装位置和 yaw 都不同。它不是 S7 drop-in 学生模型；要做 S7 必须复制/合并 LiDAR、重排 radar、处理 FOV 差异并微调。**LEAD 作为 S5 教师不受影响**：教师控制用特权 BEV/场景，传感器只做记录。

---

## 1. LEAD/TFv6 期望的 rig

`common/config_base.py`：

```python
use_two_lidars = True

lidar_pos_1 = [0.0, 0.0, 2.5]
lidar_rot_1 = [0.0, 0.0, -90.0]
lidar_pos_2 = [0.0, 0.0, 2.5]
lidar_rot_2 = [0.0, 0.0, -270.0]

num_radar_sensors = 4
radar_calibration = {
    "1": {"pos": [2.6, 0, 0.60],  "rot": [0,0,-45]},   # front-left
    "2": {"pos": [2.6, 0, 0.60],  "rot": [0,0,45]},    # front
    "3": {"pos": [-2.6, 0, 0.60], "rot": [0,0,135]},   # rear
    "4": {"pos": [-2.6, 0, 0.60], "rot": [0,0,225]},   # rear
}
```

- 两个 LiDAR 在同一位置，yaw -90 / -270，用两个扫描覆盖 360°；
- 4 个 radar 在 x=±2.6、z=0.60，yaw -45/45/135/225；
- 相机：6 路 384²、FOV60（与 fixed-rig 64.56 仍有差异）。

---

## 2. fixed-rig 实际

`ivfc_mkz_scene0061_rig.json`：

- **1 个 LiDAR**：`LIDAR_TOP`，x≈-0.45、z≈1.81、yaw≈-0.12°；
- **5 个 radar**：
  - `RADAR_FRONT` x≈2.018；
  - `RADAR_FRONT_LEFT/RIGHT` x≈1.028、y≈±0.8；
  - `RADAR_BACK_LEFT/RIGHT` x≈-1.956、y≈±0.63；
  - z≈0.47–0.75，yaw 各不相同；
- 6 相机：1600×900、FOV64.3–65.0（后视 89.34）。

CPU-only 校验：

```text
OK: LEAD/TFv6 sensor-rig gap (CPU only).
  LEAD: 2 LiDAR @ [0,0,2.5], yaw -90/-270
  fixed: 1 LIDAR_TOP @ [-0.45,0,1.81], yaw -0.12
  LEAD: 4 radar @ x=+/-2.6, z=0.60, yaw -45/45/135/225
  fixed: 5 radar @ x=[-1.956, -1.956, 1.028, 1.028, 2.018]
  => not a drop-in S7 student; duplicate/merge LiDAR + radar remap or retrain
```

---

## 3. 可选适配路径

### LiDAR

1. **复制同一 LiDAR** 成两路（yaw -90/-270）；
   - 点云内容相同，模型可能学到重复特征；
   - 需要确认模型是否把两路点云拼成 360°，若是则重复会改变密度。
2. **把单 LiDAR 拆成两半**，分别伪装成 -90/-270 两路；
   - 更接近两 scanner 覆盖，但需要按角度筛选点云；
3. **zero-fill 第二路**；
   - 最简单，但模型训练时从未见过空第二路，分布差大。
4. 改模型为单 LiDAR；
   - 需要重训，成本最高。

### Radar

- LEAD 4 个 radar 与 fixed-rig 5 个位置/朝向不同；
- 需要按最近位置映射 4 个，或把 5 个投影到 LEAD 的 4 个虚拟位置；
- 直接丢一个 radar 会改变覆盖，尤其前向/后向。

### 相机

- LEAD 384² FOV60 vs fixed-rig 64.56；
- 比 SimLingo/SafeDriveVLA 的 110 vs 64.56 好，但仍需 resize/裁剪和微调。

---

## 4. 对 S5/S7 的结论

### S5 教师

- LEAD expert 的控制主体是特权 BEV/route/scenario；
- 传感器 rig 不匹配不影响教师控制；
- fixed-rig 只做记录，可以继续用 LEAD 采 S5 教师数据。

### S7 学生

- LEAD/TFv6 不是 drop-in；
- 2L/4R vs 1L/5R 需要额外适配；
- 全量训练 4×H100，3090 只能推理/小规模微调；
- 不建议作为 S7 首选；SafeDriveVLA / SparseDriveV2 / ORION 仍优先。

---

## 5. 参考

- `PCLA/pcla_agents/transfuserv6/lead/common/config_base.py`
- `PCLA/pcla_agents/transfuserv6/lead/common/sensor_setup.py`
- `PCLA/pcla_agents/transfuserv6/lead/training/config_training.py`
- `sdk/ivfc_mkz_scene0061_rig.json`
- `experiments/ad_models/test_lead_tfv6_sensor_gap.py`
- `S7_FOV_MISMATCH.md`、`SPARSEDRIVEV2_FIXED_RIG_CALIB.md`
