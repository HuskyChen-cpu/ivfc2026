# ThinkTwice / PCLA `tt` 代码级检查

更新：2026-12-11  
来源：`PCLA/pcla_agents/tt`（只读）。未加载 515MB checkpoint、未跑 CARLA。  
结论先行：PCLA 的 `tt` 是 **ThinkTwice**（CVPR 2023），不是 Think2Drive；它是 4V+LiDAR 的 IL 闭环 agent，输出 4 个未来 waypoint/action，B2D DS 52.84 / SR 27.73。**不是 S5 教师**，也不是 S7 首选；只作为 “BEV + 多帧 decoder” 的对照。

---

## 1. 基本信息

- 论文：ThinkTwice, CVPR 2023（<https://github.com/OpenDriveLab/ThinkTwice>）
- PCLA agent 名：`tt_tt`；`PCLA/pcla_agents/tt/thinktwice_agent.py`
- 结构：相机 LSS + LiDAR（voxel/sparse conv）+ BEV fusion + deformable-attention decoder → `process_action` / `control_pid`。
- 原栈 py3.7/torch1.12/mmcv-full/mmdet3d + CUDA ops；PCLA 已移植到 torch2.2/mmcv-lite2.1/mmengine0.10，**无 mmdet/mmdet3d/nvcc**，只加了 `spconv-cu120`。
- 权重：PCLA README 说 515MB `thinktwice.pth` strict load（1344 param-tensors，0 missing/unexpected）；本机未加载。

---

## 2. 实际传感器（`thinktwice_agent.py`）

| id | 类型 | 位置 | 分辨率/FOV |
|---|---|---|---|
| rgb_front | RGB | (1.5, 0, 2.5), yaw 0 | 1600×900, FOV150 |
| rgb_left | RGB | (0, -0.3, 2.5), yaw -90 | 1600×900, FOV150 |
| rgb_right | RGB | (0, +0.3, 2.5), yaw +90 | 1600×900, FOV150 |
| rgb_back | RGB | (-1.6, 0, 2.5), yaw 180 | 1600×900, FOV150 |
| lidar | LiDAR | (0,0,2.5), yaw 0 | 默认 |
| imu/gps/speed | — | — | — |
| topdown | RGB debug | (0,0,50), pitch -90 | 512×512 FOV50，**模型不用** |

- 4 相机 FOV150，和 fixed-rig 的 6 相机 FOV64.5 差异很大。
- 需要 31 帧 sensor queue（PCLA README）。

---

## 3. 输出/控制

- `pred_len = 4`（`thinktwice_agent.py` / `configs/thinktwice.py`）。
- 模型输出 `pred_wp[:, -1, :, :]` + future action mu/sigma/action；
- `process_action()` 或 `control_pid()` → steer/throttle/brake；
- 有 turning/red-light 的规则覆盖（steer>0.07、speed threshold 3.5 等）。
- 不是 6×2 trajectory；是 4 个未来 waypoint/action。

---

## 4. 与 IVFC fixed-rig 的差异

| 项 | ThinkTwice | fixed-rig | 改造 |
|---|---|---|---|
| 相机 | 4×1600×900 FOV150 | 6×1600×900 FOV64.5/89.3 | 数量/FOV 差异大；需重映射/重训 |
| LiDAR | 1× | 1× 70m | 可复用但参数不同 |
| 历史 | 31 帧 queue | 4 帧 | 需改 buffer |
| 输出 | 4 wp/action | 6×2 + 20×2 | 重采样 |
| 性能 | B2D DS 52.84 / SR 27.73 | — | 低于 MindDrive/SimLingo/ORION |

结论：**不作为 S7 首选/S5 教师**；只保留为 BEV 多帧 decoder 的对照。若要试，需改 4V/FOV150→fixed-rig 输入并重训，成本高、收益低。

---

## 5. 参考

- PCLA README：`PCLA/pcla_agents/tt/README_PCLA.md`
- Agent：`PCLA/pcla_agents/tt/thinktwice_agent.py`
- 官方：<https://github.com/OpenDriveLab/ThinkTwice>
- B2D 表：DS 52.84 / SR 27.73
