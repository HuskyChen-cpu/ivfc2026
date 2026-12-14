# CARLA / Leaderboard 2.0 / fixed-rig 传感器契约核对

更新：2026-12-11  
范围：官方 Leaderboard 2.0 SENSORS 预算、IVFC fixed-rig-v1、ORION/MindDrive、LEAD/TFv6、SimLingo、PDM-Lite 数据 agent。只读文档/源码；未跑 CARLA。  
结论先行：**没有一个统一的 “Bench2Drive sensor suite”**；Leaderboard 2.0 只规定“预算”，每个 agent 自己声明传感器。fixed-rig-v1 是 IVFC 自定义契约（5 radar 超过 LB2 的 0–4 预算），所以“能在 Bench2Drive 跑”不等于“能直接接 fixed-rig”。

---

## 1. 官方 Leaderboard 2.0 SENSORS 预算

来自 Leaderboard 2.0 文档/评测页：

| 传感器 | 允许数量 | 备注 |
|---|---|---|
| RGB camera | 0–8 | 位置/FOV/分辨率由 agent 声明 |
| LiDAR | 0–2 | Velodyne 64 线级别 |
| Radar | 0–4 | long-range radar |
| GNSS | 0–1 | — |
| IMU | 0–1 | — |
| Speedometer | 0–1 | 伪传感器 |

- 没有“必须 6 相机”或“必须 1 LiDAR”的统一 rig；agent 的 `sensors()` 决定实际配置。
- 评测只校验类型/数量/预算，不校验具体安装位置。
- 因而 ORION/MindDrive 的 6 相机、TFv6 的 6V+2L+4R、SimLingo 的单前视，都是各自选择的配置。

---

## 2. IVFC fixed-rig-v1（当前基线）

来自 `sdk/fixed_sensors.py` / `sdk/ivfc_mkz_scene0061_rig.json`：

| 项 | 值 |
|---|---|
| RGB | 6× 1600×900；前视 FOV≈64.56°，侧/后视 FOV≈64.3–64.96°，后视 FOV≈89.34° |
| LiDAR | 1× 32 线，70m，20Hz，345600 pts/s，360° |
| Radar | **5×**（front/front-left/front-right/rear-left/rear-right） |
| GNSS/IMU/speed | 各 1 |
| 频率 | 20Hz，`SIMULATION_DT=0.05` |
| 标定 | 每相机有 `intrinsic`、`render_*`、`source_pixel_offset_xy`；安装位置/旋转在 rig JSON |
| 备注 | **5 radar 超出 LB2 的 0–4 预算**，是 IVFC 自定义；相机/雷达安装与 Bench2Drive agent 不完全一致 |

---

## 3. 各模型的传感器契约

| 模型 | RGB | LiDAR | Radar | 其他 | 输出 |
|---|---|---|---|---|---|
| **ORION** | 6× 1600×900；front 70°，front-L/R ±55° 70°，back 110°，back-L/R ±110° 70° | 无 | 无 | IMU/GNSS/speed；B2D `bev` 伪相机 512×512 FOV50 | 6×2 |
| **MindDrive** | 同 ORION | 无 | 无 | 同 ORION；`bev` 伪相机 | 6×2 + path |
| **LEAD/TFv6 学生** | 6× 384×384 FOV60° | 2× | 4× | ego/route；4Hz RGB / 20Hz LiDAR/radar | 轨迹 |
| **SimLingo** | 1× 前视 1024×512 FOV110，x=-1.5/z=2.0 | 无 | 无 | target point/command、speed；1 帧历史 | 20 route + 10 speed wps (2D) + language |
| **PDM-Lite 数据 agent** | 1× 前视（carla_garage 配置） | 1× | 无 | 主要用于记录/数据采集 | 连续控制 |
| **PlanT** | 无（object tokens） | 无 | 无 | 车辆 token + route | waypoint |

> 注意：ORION/MindDrive 的相机布局与 fixed-rig **命名/侧后视位置接近**（侧后视差 ≤0.14m、yaw ≤1.4°），但 **front x 差 0.493m/FOV 差 5.44°，back x 差 0.635m/FOV 差 20.66°**；不能只替换 `lidar2img`。精确表见 `FIXED_RIG_CAMERA_CONTRACT.md`。TFv6 的相机分辨率/FOV 完全不同；SimLingo 是单前视，不能用 fixed-rig 的 6 路直接喂。

---

## 4. 对 IVFC adapter 的含义

| 模型 | 可复用 | 必须改 | 结论 |
|---|---|---|---|
| ORION / MindDrive | 6 路图像数量/命名接近；ego/command | 替换 `lidar2img/lidar2cam` 为 fixed-rig 标定；补 `bev`；JPEG/尺寸；微调 | 中等改造，S7 首选 |
| TFv6 | 6 路相机数量对上；ego/route | 相机 resize/FOV；2 LiDAR→1 LiDAR；4 radar→5 选 4；重训 stem | 高改造 |
| SimLingo | 前视+route+speed | 覆盖 FOV110/外参；底部裁剪/dynamic preprocess；20 route+speed→6×2 | 中等，但几何差异大 |
| PDM-Lite/LEAD 教师 | 控制/场景 | 传感器只做记录；固定 rig 可替换 | 低（教师） |
| PlanT | 无 | 需 object-level 检测 + 加 static obstacle token | 不建议 |

**关键点：**
1. **不要假设“Bench2Drive 兼容”=“fixed-rig 兼容”**；LB2 是预算制，不是固定 rig。
2. fixed-rig 的 5 radar 超出 LB2 预算；TFv6 只支持 4 radar，需要选 4 路或改输入。
3. ORION/MindDrive 完全不用 LiDAR/radar，fixed-rig 的 1L+5R 对它们是“多出来的模态”，可以忽略；但 6 相机标定必须替换。
4. SimLingo 只吃前视；fixed-rig 的 6 路中只用 front，FOV 110 vs 64.5 的差异无法靠 resize 完全弥补。
5. 教师采集（LEAD/PDM-Lite/CaRL）不要求学生传感器契约；fixed-rig 只作为记录 rig 即可。

---

## 5. 参考

- Leaderboard 2.0 评测/传感器预算：<https://leaderboard.carla.org/evaluation_v2_0>
- fixed-rig：`sdk/fixed_sensors.py`、`sdk/ivfc_mkz_scene0061_rig.json`
- ORION：`team_code/orion_b2d_agent.py`
- MindDrive：`team_code/minddrive_b2d_agent.py`
- LEAD/TFv6：`src/lead/config/expert/sensor_rig_config.py`
- SimLingo：`team_code/config_simlingo.py`
- PDM-Lite/carla_garage：`team_code/data_agent.py`
- PlanT：`carla_agent_files/PlanT_agent.py`
