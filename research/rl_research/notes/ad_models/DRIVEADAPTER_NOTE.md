# DriveAdapter 代码级检查（含不同 FOV 相机标定）

更新：2026-12-11  
来源：`OpenDriveLab/DriveAdapter` main 的 README / `docs/INSTALL.md` / `camera_calibration/README.md` / `leaderboard/team_code/driveadapter_agent.py`（只读 raw；未 clone、未跑 CARLA/GPU）。  
结论先行：DriveAdapter 是 ICCV 2023 的 ThinkTwice 系 4V+LiDAR 模型，CARLA **0.9.10.1** / Python 3.7，不能直接用于 IVFC 0.9.16；**不是 S5 教师，也不是 S7 首选**。唯一值得借鉴的是它的 **不同 FOV 相机标定/去畸变流程**。

---

## 1. 基本信息

- 论文：DriveAdapter: Breaking the Coupling Barrier of Perception and Planning in End-to-End Autonomous Driving，ICCV 2023 Oral（<https://arxiv.org/abs/2308.00398>）。
- 仓库：<https://github.com/OpenDriveLab/DriveAdapter>（main，未 pin commit）。
- License：**Apache-2.0**。
- 闭环环境：CARLA **0.9.10.1**，Python 3.7，torch 1.12.1 / mmcv-full 1.7 / mmdet / mmseg（`docs/INSTALL.md`）。
- 训练数据/权重：README 提供 189K frames / 2M frames 两套 checkpoint（Google Drive/Baidu），不是 PCLA HF，也没有 PCLA agent 端口。
- 关系：基于 ThinkTwice（CVPR 2023）；PCLA 的 `tt` 是 ThinkTwice 端口，不是 DriveAdapter。

---

## 2. 传感器（`driveadapter_agent.py`）

| id | 类型 | 位置/朝向 | 分辨率/FOV |
|---|---|---|---|
| rgb_front | RGB | (1.5, 0, 2.5), yaw 0 | 1600×900, FOV150 |
| rgb_left | RGB | (0, -0.3, 2.5), yaw -90 | 1600×900, FOV150 |
| rgb_right | RGB | (0, +0.3, 2.5), yaw +90 | 1600×900, FOV150 |
| rgb_back | RGB | (-1.6, 0, 2.5), yaw 180 | 1600×900, FOV150 |
| lidar | LiDAR | (0,0,2.5) | 默认 |
| imu / gps / speed | — | — | — |
| topdown | RGB debug | (0,0,50), pitch -90 | 192×192, FOV50，**模型不用** |

- 4 相机全部 **FOV150**，与 fixed-rig 的 6 相机 FOV64.5/89.3 差异很大。
- 有 LiDAR；模型输入是 4V + LiDAR + ego/command。
- 有 `data_queue` 历史，按 20Hz 仿真、2Hz 训练采样。

---

## 3. 输出与控制

- `pred_len = 4`；模型输出 `pred_wp`（4 个未来 waypoint）+ future action mu/sigma/action。
- 双分支：
  - `process_action(pred)` → control 分支 steer/throttle/brake；
  - `control_pid(pred['pred_wp'], ...)` → trajectory 分支。
- 最终 `carla.VehicleControl` 由两者融合（转向用 control，纵向按 brake/throttle 规则；有 turning/red-light 等覆盖）。
- 不是 6×2 trajectory；与 fixed-rig/AutoMoT 输出契约不同。

---

## 4. 不同 FOV 相机标定（唯一值得借鉴）

`camera_calibration/README.md` 的流程：

1. 从源码编译 CARLA（commit `0c97e9a5...`），用 UE4 editor 打开 Town3；
2. 放入 checkerboard 资产（IBISCape），运行 `collect_data_for_calibration.py` 采图；
3. `calculate_distortion_parameters.py` 计算 intrinsic matrix / distortion；
4. `undistort.py` 验证去畸变；
5. 若应用不涉及官方 benchmark，可在 `agent_wrapper.py` 把 `lens_circle_multiplier=0.0`、`lens_circle_falloff=5.0`、`chromatic_aberration_intensity=0.0`，直接去掉畸变。

对 IVFC 的意义：

- fixed-rig 的 FOV64.5 比 FOV150 畸变小，但不能假设“无畸变”；如果学生模型训练/推理的 FOV 与官方采集不同，应确认 env 是否已应用 lens 参数，必要时离线 undistort；
- 不能改官方 env 镜像；只能在训练/推理侧做标定或数据增强；
- 这套流程需要 CARLA 源码/UE4 editor，不适合当前“不占 CARLA”的调研阶段，只记录为后续可选工具。

---

## 5. 与 IVFC 的适配结论

| 项 | DriveAdapter | fixed-rig | 改造 |
|---|---|---|---|
| 相机 | 4×1600×900 FOV150 | 6×1600×900 FOV64.5/89.3 | 数量/FOV/位置差异大；需重映射/重训 |
| LiDAR | 1× | 1× LiDAR BEV | 可复用但参数不同 |
| 历史 | 2Hz 训练 + 20Hz 仿真 | 4 帧 | 需改 buffer |
| 输出 | 4 wp + action，双分支 | 6×2 + 20×2 | 重采样/适配 |
| 环境 | CARLA 0.9.10.1 / py3.7 | 0.9.16 | 无 PCLA 端口；旧栈移植成本高 |
| 数据/权重 | 189K/2M frames | — | 非 B2D，指标不可直接比 |

结论：

- **S5 教师：不适合**；没有施工区场景语义，也不是特权专家。
- **S7 部署：不优先**；4V FOV150、CARLA 0.9.10.1、旧 mmcv 栈，改造成本高于 MindDrive/ORION/SimLingo。
- **保留价值**：不同 FOV 相机标定/去畸变流程；trajectory + control 双分支可作为控制融合参考。

---

## 6. 参考

- README：<https://github.com/OpenDriveLab/DriveAdapter>
- 安装：`docs/INSTALL.md`（CARLA 0.9.10.1 / py3.7）
- 标定：`camera_calibration/README.md`
- Agent：`leaderboard/team_code/driveadapter_agent.py`
- 论文：<https://arxiv.org/abs/2308.00398>
