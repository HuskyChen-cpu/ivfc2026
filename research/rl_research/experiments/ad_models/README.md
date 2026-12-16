# AD 模型实验计划 / 记录

更新：2026-12-17  
状态：**未执行 CARLA / GPU 推理 / 训练**；已执行 283 个 CPU-only 检查（SimLingo shape/contract smoke、S5 bridge 离线计算、S5 bridge plan 校验、fixed-rig vs ORION 相机契约、fixed-rig lidar2img 构建、ORION/MindDrive 4×4 标定字典、320×640 预处理标定、RGB/BGR 通道契约、S7 route/GPS 契约、ORION/MindDrive 输出适配、部署扰动工具、controller 延迟 smoke、LEAD ActiveScenario runtime stub、AsyncPolicy 帧/年龄契约、横向符号契约、command 映射、fixed-rig 传感器外参、前雷达安全距离偏差、雷达速度符号、SimLingo speed wps 契约、SimLingo 输入契约、SimLingo 实际前向输入、S7 6 相机接口、S7 相机传输体积、Orion-Lite 契约、Orion-Lite 标定/license、SafeDriveVLA 契约、SafeDriveVLA 输出适配、SafeDriveVLA 输入契约、B2D comfort 指标、AutoVLA 契约/license、SafeDriveVLA target point、SafeDriveVLA benchmarks、UniDriveVLA 契约、Bench2Drive-VL 接口、SafeDriveVLA action assets/padding、SafeDriveVLA checkpoint 依赖、CaRL 0.9.16 port surface、SparseDriveV2 契约、B2D 0.0.4 val overlap、SimLingo 输出适配、SparseDriveV2 fixed-rig 标定、S7 FOV mismatch、SparseDriveV2 BEV gap、SparseDriveV2 输出坐标系、SparseDriveV2 速度单位、SimLingo 输入预处理、LEAD/TFv6 sensor gap、SparseDriveV2 lidar2ego、B2D-Speed 契约、LEAD/TFv6 train feasibility、B2D Dev10 overlap、SparseDriveV2 BEV 接口、GraphPilot 契约、SparseDriveV2 标定包、S5 construction 类型代理、SparseDriveV2 bev 仅可视化、SparseDriveV2 no-BEV patch、SpaceDrive/BEVDriver 契约、SparseDriveV2 输出适配、MemoryDrivoR 契约、S7 6V 相机包、AlignDrive 契约、AlignDrive 输出适配、AlignDrive 环境、HiP-AD 契约、HiP-AD 输出适配、S7 6V 环境矩阵、Hydra-NeXt 契约、LEAD construction patch、LEAD S5 target-speed 分支、LEAD CONSTRUCTION_MESHES patch、DriveSuprim 契约、S5 teacher patch 集成、S7 6V ModelInput wrapper、ReCogDrive 契约、S7 6V pipeline smoke、S7 ModelInputCameras 子类字段、remote cameras payload、SparseDriveV2 fixed-rig 预处理/轴系、AlignDrive fixed-rig 预处理、HiP-AD fixed-rig 预处理/4×4 lidar2img、S7 6V 模型分派/相机顺序、S7 6V checkpoint 盘点、GeRo 契约、6V cameras HTTP loopback、相机 x 轴全 6 路、DeLL 契约、6V 输出→controller 集成、LVDrive 契约、SparseDriveV2 license surface、S7 6V wheel 可用性、HiP-AD FA 硬依赖、S7 6V readiness scorecard、OpenDriveVLA 契约、B2D 资产预算、B2D 0.0.4 资产大小/manifest/license surface、B2D 0.0.4 训练/val route key、Bench2Drive-Plan 契约、GWMDriveVLA 契约、B2D HD maps 预算、SparseDriveV2 推理资产子集、GeoAuto 契约、CurbDrive 契约、HiP-AD FA2.3.2 API、B2D map NPZ 格式、B2D map `arr` schema、B2D route 长度、B2D-Plan MapStore 兼容、Qwen-Drive 契约、InteractVLA 契约、B2D map Town02/Town10HD、StopSign 扫描、Town04/Town06 StopSign、Town05/Town15 StopSign、B2D-Plan StopSign patch、AgentMoT 契约、AutoMoT 契约、BridgeDrive 契约、Fail2Drive 代码级契约、WZPlanner 契约、MCL-VLA 契约、ActionTTT 契约、UNIVERSE 契约、FIVE-VLA 契约、Safe2Drive 契约、PACR 契约、DRIFT 契约、TD-SRFT 契约、PACR CPU smoke、Longest6 契约、Patronus 契约、AnchorVLA 契约、SteerVLA 契约、SWIFT 契约、PACR sensor profile、Longest6 parser、PACR evaluator validation、B2D/F2D parser、S7 sensor limits、SV-WAM 契约、SimWAM 契约、PerlAD 契约、DriveVLA-W0 契约、DOS 基准 parser、DriveVA 契约、ExploreVLA 契约、HUGSIM 契约、SGDrive 契约、WorldRFT 契约、ReasonPlan 契约、DriveLaW 契约、ReWorld 契约、TakeAD 契约、PCLA-Bridge 契约、TrajWAM 契约、DriveArena 契约、World4Scorer 契约、MomWorld 契约、Wander 契约、Reflect-VLA 契约、CoWorld-VLA 契约、DriveDreamer-Policy 契约、DriveWLA 契约、WA-JEPA 契约、DriveWorld-VLA 契约、DriveWAM 契约、Drive-JEPA 契约、Latent-WAM 契约、DriveFuture 契约、MOVER 契约、EponaX 契约、DriveDistill 契约、BridgeSim 契约、Reins 契约、KKT-Driving 契约、C2R 契约、GaLaDrive 契约、DriveRSI 契约、JoLI 契约、DriveMoT 契约、RELACS 契约、DriveSurgeon 契约、MARCS 契约、GlanceDrive 契约、ReWAM 契约、CS-WAM 契约、GaussPilot 契约、NAVSIMv2+ 契约、CARLAcoustics 契约、Loop2Scenic 契约、DriveVerse 契约、SpecRender 契约、RCGOcc 契约、DriveZip 契约、CarlAnomaly 契约、BATPriors 契约、WSP-AD 契约、OverDrive 契约、PlanChange/AARI 契约、CARLA/SUMO Inertial 契约、OOD-Aware PnP 契约、LaVLA 契约、RigSplat 契约、ACTA 契约、ChassisHarness 契约、RAMACoBench 契约、LCEM 契约、Failure-Boundary Profiles 契约、TaCarla 契约、Out of Nowhere / OoN-Bench 契约、When2Go 契约、NegWAM 契约、DriveMCP 契约、YoJo 契约、Work-Zone Inspection 契约、VOLA 契约、PRE-ACT+ 契约、CoVL-Bench 契约、SL-MAP 契约、CarDreamer 契约、DynaDreamer 契约、ROS-EVS 契约、UniDriveDreamer2 契约、WM Both-Exits 审计契约、CA-DBRMs 契约、OpenCDA-MARL 契约、PaDO 契约、Learn from Color 契约、LiRA-Merge 契约、R2V-LiDARGen 契约、SRCE 契约、DMS Gaze 契约、AD Coach 契约、Remote Support Taxonomy 契约、BR-RoadDefects-GoPro 契约、M2Gaze 契约、Tartan* 契约、EventPilot 契约、SpikeFuser 契约、ConVeRT 契约、NoMaD Obstacle 契约、SirenScene 契约、proLearner 契约、ODSE 契约、Taming Uncertainty 契约、WAMderer 契约、FIDAGENT 契约、PEMs4CAD 契约、LOGIC+ 契约、LoRD 契约、Scene2Flow 契约、NaviDrive 契约、X-MOS 契约、TASC 契约、CoDriveD2T 契约、Policy-Conditioned Future-Failure Monitoring 契约、Seoul Drive Model 契约、NavHumans 契约、BADAS-3-Edge 契约、DRUM 契约、Distributional Neural CBF 契约、Lateral Controller Benchmark 契约、Argonaut 契约、Agent-Guided Ensemble 契约、Graph-Based MARL 契约、Dash3R 契约、HROD 契约、ParkFlow 契约、FROG 契约、FIRE-Drive 契约、GGDriver 契约、DriveEL 契约、Self-Regulated Online Adaptation 契约、Multi-Evidence Attention 契约、OmniSpec-World 契约、IBBL-WM 契约、StealthDrift 契约、WorldOcc 契约、SIGMO 契约）。本文件记录待执行的隔离实验设计与已执行结果，避免污染主训练。

---

## 0. 约束

- 不修改主 agent / 主训练 / 官方 SDK / 评测代码。
- 不删除现有数据；实验输出写到独立目录。
- GPU/CARLA 先确认空闲，与主训练串行；不动 PID 590025。
- 本机 5070 8GB 不适合 CARLA/7B；工作站 3090 24GB 需协调。
- 失败也记录；不伪造指标。

---

## 1. 实验优先级

| 优先级 | 实验 | 目的 | 资源 | 预计 |
|---|---|---|---|---|
| P0 | LEAD expert + **LEAD 修改版** ScenarioRunner 单条 S5：obstacle=left 用 `InvadingTurn`，obstacle=right 用 `ConstructionObstacle` | 验证“场景语义 → 绕行”假设 | CARLA 0.9.16 + GPU/CPU | 1 条路线，小时级 |
| P0 | PDM-Lite S5 sanity check：优先复用 cone sidecar + `shift_route_for_invading_turn()`；tuple 仅作对照 | 确认既有采集路径可复用；tuple 用 carla_garage `scenario_runner_autopilot` | 同上 | 1 条路线 |
| P1 | SimLingo-Base adapter CPU shape test | 11→6×2、前视 resize | CPU | 分钟级 |
| P1 | ORION FP16 推理 smoke | 17GB 显存/延迟 | 3090 24GB | 单帧/单路线 |
| P2 | CaRL v1.1 0.9.15 debug route | 权重/环境可用性 | CARLA 0.9.15 + GPU | 单条 debug |
| P2 | CaRL 0.9.16 移植 smoke | API 兼容性 | CARLA 0.9.16 | 单条 debug |
| P3 | TFv6 微调 smoke | 单卡可行性 | 3090 | 小 batch |

---

## 2. P0：LEAD expert S5 最小验证

### 2.1 前置

- 与主训练协调工作站 3090/CARLA 空闲窗口。
- 复制一份隔离工作目录（不要在主 `Open_Docker` 里改）：
  ```bash
  mkdir -p /tmp/opencode/ad_experiments/lead_s5
  # 只读引用 lead 代码/权重；输出写到 /tmp/opencode/ad_experiments/lead_s5
  ```
- 准备 CARLA 0.9.16 + **LEAD `3rd_party/leaderboard/expert/scenario_runner`**（不是官方 v0.9.16；官方场景不写 LEAD 的 `active_scenarios`）；不要复用主训练正在跑的 CARLA 端口。

### 2.2 场景

- 方案 A（obstacle=left，ego 右移，多数 case）：保留实际 S5 props，构造 **name=`InvadingTurn` 的 LEAD `ActiveScenario`**，memory 含 `first_cone=上游第一锥`、`last_cone=下游最后一锥`、`offset=<距离>`、`obstacles=[...]`；不要重复 spawn props。`shift_route_for_invading_turn()` 固定右移，符号不决定方向。
- 方案 B（obstacle=right，ego 左移，S5-0007/0023）：用 LEAD 修改版 `ConstructionObstacle` route XML，或构造 name=`ConstructionObstacle` 的 `ActiveScenario`（`first_actor`/`last_actor`/`direction="right"`）；不能复用 carla_garage tuple。
- 方案 C：人工绕行 route（fallback，不作为方法结论）。
- PDM-Lite：obstacle=left 可复用 `pdm_cone_bridge.py` + `pdm_lite_backend.py` 的 cone sidecar + `shift_route_for_invading_turn()`；obstacle=right 需走 `ConstructionObstacle` tuple 或自定义左移。

### 2.3 记录

```text
/tmp/opencode/ad_experiments/lead_s5/<timestamp>/
  expert.jsonl          # 每帧 control/target_speed/route/scenario
  summary.json          # arc_end, collision, work_zone_reached, detour
  front/*.jpg           # 仅按需，注意磁盘
  carla.log
```

### 2.4 判定

- 通过（obstacle=left，InvadingTurn）：`active_scenarios` 非空、`active_scenarios[0].name == "InvadingTurn"`、memory 含 `first_cone/last_cone/offset/obstacles`；在 work zone 前变道/绕行，arc_end > work_end，无碰撞。该分支固定右移，不写 `changed_route`，看 route 几何/日志。
- 通过（obstacle=right，ConstructionObstacle）：`active_scenarios[0].name == "ConstructionObstacle"`、memory 含 `first_actor/last_actor/direction`、`changed_route=True`。
- 失败：停车/无变道/碰撞 → 记录 `scenario_type`、`active_scenarios` 内容、`changed_route`（若有）、`work_start/end`、车辆位置。
- 若失败，先用 PDM-Lite 既有 cone sidecar + `shift_route_for_invading_turn()` 对照；若 PDM-Lite 也失败，优先修场景语义，不要换模型。

---

## 3. P1：SimLingo-Base adapter CPU 测试

不加载大权重也可做的检查：

```python
# 伪代码，不在本轮执行
front = np.zeros((900, 1600, 3), np.uint8)
# center crop / resize -> (512, 1024, 3)
# target point from route_ego lookahead
# fake 11 waypoints -> resample to 6x2
# assert shapes/ranges/finite
```

检查项：

- 前视 crop/resize 后不越界；
- target point 在 ego 系前向；
- 11→6×2 采样单调、时间间隔正确；
- speed→desired speed 在 `[min_speed, max_speed]`；
- 无 NaN/Inf。

---

## 4. P1：ORION FP16 推理 smoke

- 需要 3090 24GB；先确认空闲。
- 只加载模型 + 单帧 6 相机占位输入，测：
  - 峰值显存；
  - 单次 forward 延迟；
  - 输出 `ego_fut_preds` 形状/范围。
- 不跑闭环、不训练。
- 若显存 >24GB 或延迟不可接受，记录并停止。

---

## 5. P2：CaRL 0.9.15 / 0.9.16

- 先 0.9.15 + `CARLA/results/CaRL_PY_00` + debug route。
- 记录：
  - 权重加载是否成功；
  - `bev_semantics` 渲染是否正常；
  - 动作范围/控制是否正常；
  - 0.9.16 下的 import/字段错误。
- 不在 0.9.16 上调参；先确认 API。

---

## 6. 资源协调 checklist

- [ ] 工作站 3090 当前无主训练/采集任务（`nvidia-smi`、`ps`）。
- [ ] CARLA 端口未被占用（2000/2002/…）。
- [ ] 使用独立输出目录，不覆盖 `runs/`、`autopilot_collect/runs/`。
- [ ] 不 kill 任何现有进程；不动 PID 590025。
- [ ] 记录开始/结束时间、GPU、CARLA 版本、commit。
- [ ] 失败也写入 `experiments/ad_models/`。

---

## 7. 本轮已执行（CPU only）

`test_simlingo_adapter_shapes.py` 已运行通过（纯 numpy，无 CARLA/GPU）：

```text
OK
front_crop_resize: (512, 1024, 3) uint8
target_point: [8.0, 0.0]
traj_6x2: [[0.0,0.0],[2.75,0.1],[5.5,0.2],[8.25,0.3],[11.0,0.4],[13.75,0.5]]
speed: 7.5
```

- 验证内容：1600×900 → 1024×512 中心裁剪/resize；route (20,2) → target point；11 waypoints @0.5s → 6×2 @0.5s；speed clamp。
- **不是**模型推理/闭环结果；只证明通用 6×2 形状/数值契约可行。
- **注意**：第 3 轮代码检查发现 SimLingo 实际输出是 **20 route + 11 speed waypoints + language**，且相机内参/外参硬编码 FOV110/[-1.5,0,2.0]。这个测试**不代表 SimLingo 实际 adapter 契约**；下一步需按真实输出重写。
- 未加载 SimLingo 权重；未跑 CARLA。

`test_simlingo_actual_contract.py` 也已运行通过（纯 numpy）：

```text
OK
desired_speed_mps: 8.0
traj_6x2: [[4.0,0.0],[8.0,0.0],[12.0,0.0],[16.0,0.0],[19.0,0.0],[19.0,0.0]]
focal_simlingo_fov110: 358.51
focal_fixedrig_fov64.56: 810.53
note: intrinsics differ; adapter must override get_camera_intrinsics/extrinsics
```

- 验证内容：**20 route + 11 speed waypoints → 6×2 @0.5s**（按 desired speed 弧长采样）；内参 FOV110 vs fixed 64.56 的 focal 差异。
- 仍是设计/形状检查，不是模型输出；合成速度 8 m/s，仅用于验证接口。

## 7b. 本轮新增：S5 bridge 离线计算

`plan_s5_bridge.py` 已运行（CPU only，只解析现有 `runtime_route.xml`），对 7 条 S5 输出 first/last gate、obstacle side、推荐 bridge、LEAD/PDM-Lite 注册参数摘要：

| case | first gate (m) | last gate (m) | work range | obstacle | temp | 推荐 bridge |
|---|---:|---:|---|---|---|---|
| S5-0003 | 49.1 | 76.3 | 67.7–97.7 | left | right | InvadingTurn |
| S5-0017 | 49.7 | 79.5 | 68.7–98.7 | left | right | InvadingTurn |
| S5-0004 | 39.1 | 88.4 | 67.7–122.7 | left | right | InvadingTurn |
| S5-0006 | 39.1 | 88.4 | 67.7–122.7 | left | right | InvadingTurn |
| S5-0020 | 39.8 | 95.4 | 68.7–123.7 | left | right | InvadingTurn |
| S5-0007 | 29.1 | 107.0 | 67.7–152.7 | right | right | ConstructionObstacle |
| S5-0023 | 29.8 | 115.3 | 68.7–153.7 | right | right | ConstructionObstacle |

- 不能写死 `temporary_shift_direction`；obstacle side 逐 case 不同。
- **推荐规则**：obstacle=left（ego 右移）→ `InvadingTurn`（`shift_route_for_invading_turn()` 固定右移，`offset` 符号不决定方向）；obstacle=right（ego 左移）→ `ConstructionObstacle` + `direction="right"`，**不能**用 `InvadingTurn`。
- PDM-Lite 的既有 cone sidecar 路径同理：只覆盖 obstacle=left；obstacle=right 需 tuple/自定义左移。
- **S5 props 类型**：7 条 S5 全部是 `static.prop.trafficcone01` + `static.prop.streetbarrier`；LEAD `distance_to_construction_site` 只统计 `static.prop.constructioncone` + `static.prop.trafficwarning`，所以 7 条全部 `construction_type_compatible=False`。`ConstructionObstacle` bridge 仍能 route shift，但 `distance_to_scenario_obstacle=inf`，**25–50m 减速/one-way adversarial 逻辑不会触发**。详见 `S5_PROP_TYPE_COMPAT.md`。
- **gate actor**：7 条 S5 的 first/last gate 全部是 `static.prop.trafficcone01`，`first_last_are_cones=True`；first gate arc 29.1–49.7m，LEAD/PDM 的 `default_max_distance_to_process_scenario=50m`，S5-0017 只有 0.31m margin、S5-0003 0.88m；运行时需打印实际 `first_cone.distance(ego)` 确认。
- first/last gate 均早于 work_end；shift 靠 `transition_length` 延伸，不要用 work_end 当 last actor。
- 只做离线几何/参数计算，不代表 CARLA 闭环结果。新增字段：`recommended_bridge`、`invading_turn_active_scenario_fields`（`obstacle_rolenames` 仅用于查表，运行时需换 actor 句柄）、`pdm_lite_invading_turn_tuple` / `pdm_lite_invading_turn_applicable`、`pdm_lite_existing_path`、`prop_types`、`construction_type_compatible`、`construction_type_note`、`first_model`、`last_model`、`first_last_are_cones`、`first_arc_margin_to_process_m`。

## 7c. 本轮新增：fixed-rig vs ORION/MindDrive 相机契约

`test_fixed_rig_vs_orion_cameras.py` 已运行通过（纯 JSON/numpy，无 CARLA/GPU）：

- 输入：`Open_Docker/sdk/ivfc_mkz_scene0061_rig.json`；
- 检查 6 相机顺序、1600×900、K 3×3、FOV 与 K 一致；
- 输出 fixed-rig 与 ORION/MindDrive 的 dx/dy/dz/dyaw/dfov。

结果：

- 侧后视差 ≤0.14m、yaw ≤1.4°；
- front x **−0.493m**、FOV **−5.44°**；
- back x **+0.635m**、FOV **−20.66°**；
- 结论：`lidar2img` 不能只替换，front/back zero-shot 会掉视野；S7 微调应使用 fixed-rig 数据。

详见 `notes/ad_models/FIXED_RIG_CAMERA_CONTRACT.md`。

`build_fixed_rig_lidar2img.py` 也已运行通过（纯 numpy）：

- 用 rig JSON 的 `T_actor_from_sensor_carla` 构建 6 路 `lidar2img`（3×4）；
- 每路光轴 10m 点投到 `(cx,cy)=(800,450)`，误差 <1e-3；
- ego 前/后 10m 点分别落在 CAM_FRONT/CAM_BACK 图像内；
- 输出 `experiments/ad_models/fixed_rig_lidar2img.json`；
- 仅验证投影链自洽，未跑模型/CARLA。

`build_orion_fixed_rig_calibration.py` 也已运行通过：

- 把 3×4 `lidar2img` 补成 4×4；
- 用 rig `T_cv_from_lidar` 作为 4×4 `lidar2cam`；
- `cam_intrinsic = lidar2img @ inv(lidar2cam)`，左上 3×3 = fixed-rig K；
- 输出 `experiments/ad_models/orion_fixed_rig_calibration.json`（6 相机 key，可直接替换 ORION/MindDrive 的 `self.lidar2img`/`self.lidar2cam`）。

`build_orion_preprocessed_calibration.py` 也已运行通过：

- 按 ORION/MindDrive `ResizeCropFlipRotImage(training=False)` 施加 `resize=0.4`、`resize_dims=(640,360)`、`crop=(0,40,640,360)`；
- 输出 `orion_fixed_rig_calibration_320x640.json`；
- front/back ego 10m 点落在 640×320 内（front ≈ (323.7,136.0)，back ≈ (319.1,147.1)）。

## 7d. 本轮新增：S7 RGB/BGR 通道顺序

`test_rgb_bgr_agents.py` 已运行通过（纯 numpy）：

- fixed-rig SDK 输出 RGB；ORION/MindDrive/SimLingo 都按 CARLA BGR 处理；
- 直接喂 RGB → R/B 互换；适配层需先 `img_bgr = img_rgb[..., ::-1]`；
- ORION/MindDrive 的 `NormalizeMultiviewImage(to_rgb=True)` 会恢复 RGB；SimLingo 的 `COLOR_BGR2RGB` 同理；
- `bev` 只用于 save 调试，不进模型，fixed-rig 可省略。

详见 `notes/ad_models/S7_RGB_BGR_CONTRACT.md`。

## 7e. 本轮新增：S7 route/GPS 契约

`test_s7_gps_contract.py` 已运行通过（纯 numpy）：

- fixed-rig `ModelInput` 只有 `route_ego`/`route_world`/`ego_pose`/`speed`/`command`，没有 GPS/IMU；
- ORION/MindDrive 需要 `input_data['GPS']`/`IMU`/`SPEED`，`_init()` 用 GPS 计划求 `lat_ref/lon_ref`；
- 用 agent 的 Mercator `gps_to_location` 逆变换合成 GPS，`world -> GPS -> world` 最大误差 1.4e-9 m；
- `ModelInput.command` 是字符串，agent `command2hot` 需要整数 `RoadOption`，必须映射；
- PCLA bridge `set_route()` 的 world plan 是相对第一个 GPS 点的局部米制，不能直接混用 fixed-rig `route_world`。

详见 `notes/ad_models/S7_ROUTE_GPS_CONTRACT.md`。

## 7f. 本轮新增：S7 输出契约

`test_orion_minddrive_output_adapter.py` 已运行通过（纯 numpy）：

- ORION `ego_fut_preds` 6×2 cumulative；无 path；AutoMoT `traj=ego_fut_preds`，`route=route_ego`；
- MindDrive `ego_fut_preds` 6×2 + `pw_ego_fut_pred` ~21×2 path；`route=resample(path,20)`；
- 不要重复 cumsum；`pw_ego_fut_pred` 按弧长插值，不要直接截断；
- 已生成 `traj (6,2)` / `route (20,2)` 并检查有限值/单调性。

详见 `notes/ad_models/S7_OUTPUT_ADAPTER.md`。

## 7g. 本轮新增：部署扰动工具

`deployment_perturbations.py` 自检通过（纯 numpy）：

- `apply_burst_drop`：frozen camera burst；
- `occlude`：确定性黑矩形；
- `gps_noise` / `speed_noise`；
- `FIFOActionBuffer`：固定延迟动作；
- `robustness_degradation`：RD。

用于 S7 离线鲁棒性测试，不碰 CARLA/主 agent；B2D 数据不混入训练。

## 7h. 本轮新增：controller 延迟 smoke

`test_delay_control_stability.py` 自检通过（纯 numpy + 官方 SDK 控制器）：

- 20m 半径圆路线、4 m/s 初速、300 步 @20Hz；
- FIFO delay 0/100/200/500ms；
- max cross-track 1.300 / 1.314 / 1.333 / 1.461 m，final ~1.14m。

仅 controller-level smoke，不是模型/CARLA 闭环结果。

## 7i. 本轮新增：S5 bridge plan 校验

`test_s5_bridge_plan.py` 已运行通过（纯 CPU）：

- 7 条 S5 route 的 `recommended_bridge` 与 obstacle side 一致；
- first/last 都是 cone，first gate margin >0；
- LEAD `InvadingTurn` / `ConstructionObstacle` 字段齐全；
- PDM-Lite `InvadingTurn` 3 元素 / `ConstructionObstacle` 7 元素 tuple 正确。

仅字段/几何校验，不是 CARLA 闭环结果。

## 7j. 本轮新增：LEAD ActiveScenario runtime stub

`test_lead_active_scenario_runtime.py` 已运行通过（stub CARLA/beartype，无 CARLA/GPU）：

- 直接 import 下载的 LEAD `carla_data_provider.py`；
- 实例化 `InvadingTurn`，meta keys：`first_cone`/`last_cone`/`offset`/`obstacles`/`id`；
- 实例化 `ConstructionObstacle`，meta 含 `first_actor`/`last_actor`/`direction`/`changed_route` 等；
- `current_active_scenario_type`/`get_current_scenario_memory`/`clean_current_active_scenario` 行为符合预期。

## 7k. 本轮新增：AsyncPolicy 帧/年龄契约

`test_prediction_transform.py` 已运行通过（纯 numpy + SDK geometry）：

- `AsyncPolicy` 用 `prediction.ego_pose` 把 route/traj 变到当前 pose；
- prediction 在 +2m 后方时，点坐标变 -1m/0m；
- prediction yaw90 → current yaw0，+1m 变 (0,1)；
- `SafetySettings.max_prediction_age=1.0s`，推理 >1s 会 `prediction_stale` 刹车。

仅接口/几何检查，不是模型/CARLA 结果。

## 7l. 本轮新增：S7 横向符号契约

`test_lateral_sign_contract.py` 已运行通过（纯 numpy + SDK controller，无 CARLA/GPU）：

- CARLA 世界右侧 `+y` → `world_to_ego` 仍是 `+y`；
- AutoMoT `TrajectoryController`：`+y` → positive steer（右），`-y` → negative steer（左），直线为 0；
- `contracts.py` 注释写 `[forward, left]`，实际执行是 `[forward, lateral]`，`+y = CARLA 右侧`；
- ORION/MindDrive 的 B2D 原始数据是左手系 `y 右正`，适配到 AutoMoT 不翻转 y；
- ORION/MindDrive `pid_controller.py` 的 `aim[1] <= 0.02` 会把左转置零，S7 应绕过它们自带 PID，统一用 AutoMoT `TrajectoryController`。

详见 `notes/ad_models/S7_LATERAL_SIGN_CONTRACT.md`。

## 7m. 本轮新增：S7 command 映射

`test_command_mapping.py` 已运行通过（纯 Python + numpy，用 `ast` 读取本地 `RoadOption` 枚举）：

- 正确值：`LEFT=1, RIGHT=2, STRAIGHT=3, LANEFOLLOW=4, CHANGELANELEFT=5, CHANGELANERIGHT=6`；
- `command2hot()` 的 one-hot 索引是 `command-1`；
- 旧映射 `LANEFOLLOW=1` 会静默变成 LEFT（index 0），已修正；
- `ModelInput.command` 是字符串，直接传 `command2hot()` 会 `TypeError`，适配层必须先转 int。

详见 `notes/ad_models/S7_COMMAND_MAPPING_CONTRACT.md`。

## 7n. 本轮新增：fixed-rig 传感器外参一致性

`test_fixed_rig_sensor_extrinsics.py` 已运行通过（纯 numpy + SDK `bev`/`geometry`）：

- rig JSON 的 14 个传感器 `T_actor_from_sensor_carla` 与 `bev._spec_pose` + `_carla_rotation_matrix` 全部一致，最大误差 5.2e-16；
- `geometry.sensor_to_ego` 只认扁平 `x/y/z/roll/pitch/yaw`；
- 直接把 rig JSON 的嵌套 sensor dict 传进去会静默 identity；`bev.sensor_xyz_to_ego` 也因优先返回 `geometry` 结果而同样 identity；
- runtime Reset spec 是扁平的，正常路径没问题；离线使用 rig JSON 必须先 flatten。

详见 `notes/ad_models/FIXED_RIG_SENSOR_EXTRINSICS.md`。

## 7o. 本轮新增：fixed-rig 前雷达安全距离偏差

`test_fixed_rig_radar_safety.py` 已运行通过（纯 numpy + 真实 `SafetyLayer._radar_front`）：

- 前雷达安装 `x=+2.018m`、`yaw=-0.2°`；
- `_radar_front()` 返回雷达传感器系 XYZ，但 safety layer 当作 ego 系；
- 10m 前目标被看成 ~7.98m，纵向低估约 **2.02m**；20m 目标同样 ~2.02m；
- 方向是保守的（更早刹车），不是漏刹车；但会影响 TTC/误触发；
- 雷达 BEV 的 `radar_to_ego()` 正确应用外参，问题只在 safety 近似路径。

详见 `notes/ad_models/FIXED_RIG_RADAR_SAFETY.md`。

## 7p. 本轮新增：CARLA 雷达速度/方位符号

`test_radar_velocity_sign.py` 已运行通过（真实 `SafetyLayer._radar_front`）：

- CARLA 官方语义：positive velocity = 远离（蓝色），negative = 接近（红色）；
- SDK `closing = max(0, -raw)` 正确，不需要翻转；
- `+azimuth -> +y`（右侧），雷达 x/y 转换正确；
- 上一轮 2.02m 距离偏差仍在，但速度符号不是问题。

详见 `notes/ad_models/RADAR_VELOCITY_SIGN.md`。

## 7q. 本轮新增：SimLingo speed wps 契约

`test_simlingo_speed_wps_contract.py` 已运行通过（用 `ast` 读取本地源码）：

- `future_speed_waypoints = 10`，`pred_speed_wps` 是 **10×2**，不是 11×2；
- `pred_route` 是 **20×2**；
- `control_pid` 用 `wp[0]` 和 `wp[2]`（0.25s × 2 = 0.5s）估计 desired speed；
- 数据集 `waypoints[1:-1]` 也得到 10 个 future waypoints；
- AutoMoT 6×2 @0.5s 需要由 route+desired speed 重采样/外推，不能直接截 10 点。

详见 `notes/ad_models/SIMLINGO_SPEED_WPS_CONTRACT.md`。

## 7r. 本轮新增：SimLingo 输入契约

`test_simlingo_input_contract.py` 已运行通过（用 `ast` 读取 `DrivingInput` 和 agent 源码）：

- `DrivingInput` 只有 `target_point` (B,2)，没有 `route`/`command` 字段；
- 默认 `eval_route_as='target_point'`，prompt 用两个 `<TARGET_POINT>`（near/far）；
- 20×2 route 是输出，不是输入；
- `result['command']` one-hot 被计算但不进入模型；command 只在 `eval_route_as='command'` 时进入 prompt 文本；
- AutoMoT `target_point`/`next_target_point` 正好对应两个 prompt 目标点。

详见 `notes/ad_models/SIMLINGO_INPUT_CONTRACT.md`。

## 7s. 本轮新增：SimLingo 实际前向输入

`test_simlingo_actual_input.py` 已运行通过（对 `simlingo_training/models` 做 AST 扫描）：

- 模型只读 `driving_input.camera_images` / `prompt` / `prompt_inference`；
- `target_point`、`vehicle_speed`、`camera_intrinsics`、`camera_extrinsics`、`image_sizes` 都没被模型读取；
- 目标点和速度通过 prompt 文本/占位符进入；
- agent 的 `camera_intrinsics` 用 dynamic-preprocess 的 448×448（fx≈156.8），训练用原始 1024（fx≈358.5）；当前模型不读，但投影/未来版本会中招。

## 7t. 本轮新增：S7 6 相机接口缺口

`test_s7_multicam_interface.py` 已运行通过（AST/协议/传感器 ID 检查）：

- `Observation.cameras` 有 6 路 fixed-rig 相机；
- `ModelInput` 只有 `rgb_sequence`（前视历史）+ `bev_rgb`（前视当前帧），没有 `cameras`；
- `policy.py` 只把 `ModelInput` 传给 `backend.infer()`，backend 拿不到 `obs.cameras`；
- `remote_backend` 协议也只发 `rgb_sequence` + `bev_rgb`；
- ORION/MindDrive 需要 6 路当前视图，缺 5 路一等公民载荷；
- 临时 workaround 可把 6 路塞进 `rgb_sequence` + `task` 标记，但会破坏“前视历史”语义，只适合隔离 S7 分支。

详见 `notes/ad_models/S7_MULTICAM_INTERFACE_GAP.md`。

## 7u. 本轮新增：S7 6 相机传输体积

`test_s7_camera_payload.py` 已运行通过（样本图放大到 1600×900）：

- `task` 嵌套 list：约 **99 MB/帧**（6 路），完全不可行；
- 现有 `encode_array(image=True)` PNG：约 **7.3 MB/帧**（6 路），10Hz 约 73 MB/s；
- JPEG quality 20：约 **0.34 MB/帧**（6 路），10Hz 约 3.4 MB/s；
- 推荐专用 `cameras` 字段 + JPEG20，或二进制协议；不要把图像塞 `task`；
- 注意 ORION/MindDrive pipeline 会再做一次 JPEG20，需避免双重压缩。

详见 `notes/ad_models/S7_CAMERA_PAYLOAD.md`。

## 7v. 本轮新增：Orion-Lite 新候选

`test_orion_lite_contract.py` 对本地快照做静态检查：

- 6 相机、1600×900、JPEG20、`bev` 无条件读取、`ego_fut_preds` 6×2；
- PID 仍有 `aim[1] <= 0.02` 左转 quirk；
- 6 层 decoder / 0.1B reasoning；
- root 无 LICENSE；setup.py Apache classifier；代码头 Xiaomi copyright；
- B2D DS 80.6 / SR 55.5，267ms，8GB 推理显存（论文/README）。

详见 `notes/ad_models/ORION_LITE_NOTE.md`。

## 7w. 本轮新增：Orion-Lite 标定/license 复核

`test_orion_lite_calibration_license.py` 已运行通过：

- Orion-Lite 源码的 `lidar2img`/`lidar2cam` 都是 **4×4**，6 个 key 与 `orion_fixed_rig_calibration.json` 完全对应；
- `cam_intrinsic = lidar2img @ inv(lidar2cam)` 仍是 4×4，可直接替换 fixed-rig 标定；
- root 无 LICENSE；setup.py 只有 Apache classifier；
- GitHub API 本轮核对：`license: null`、`/license` 404 → **license 未声明**。

详见 `notes/ad_models/ORION_LITE_NOTE.md` 第 7 节。

## 7x. 本轮新增：SafeDriveVLA

`test_safedrivevla_contract.py` 已运行通过（静态检查本地快照）：

- 单前视 1024×512 FOV110、位置 [-1.5,0,2.0]（SimLingo 同源）；
- IMU/GNSS/SPEED，无 LiDAR/radar/`bev`；
- InternVL3-1B VLM + V-JEPA2 world model；
- path head 20 点；action tokens 10 @4Hz（0.25–2.5s）；
- AutoMoT 6×2@0.5s 需要重采样/外推；
- Apache-2.0；B2D 数据 CC BY-NC-ND；
- 论文 B2D DS 87.29/68.18（CMD）、88.16/68.64（WP）。

详见 `notes/ad_models/SAFEDRIVEVLA_NOTE.md`。

## 7y. 本轮新增：SafeDriveVLA 输出适配

`test_safedrivevla_output_adapter.py` 已运行通过（纯 numpy）：

- path 20×2 + action trajectory 10×2 @4Hz；
- desired speed = `norm(traj[1]-traj[3])*2`；
- 6×2@0.5s 优先用 path+desired speed 按弧长采样；
- action trajectory 只有 5 个 0.5s 采样（index 1/3/5/7/9），3.0s 需外推；
- 若 path 只有 20m、speed>6.7m/s，3.0s 会被 clamp，需要沿末端外推。

## 7z. 本轮新增：SafeDriveVLA 输入契约

`test_safedrivevla_input_contract.py` 已运行通过：

- 模型输入只有 1 张图 + prompt；不读 `lidar2img`/`lidar2cam`/camera K/extrinsics；
- `get_camera_intrinsics()` 只在 `_save_image()` 可视化里出现；
- 图像路径：JPEG20 → BGR2RGB → 底部 4.8/16 裁剪 → InternVL3 processor；
- `sensors()` 的 FOV110/[-1.5,0,2.0] 只影响 CARLA 渲染，fixed-rig SDK 已提供图像；
- 因此 fixed-rig 不需要替换标定矩阵，主要风险是 FOV110 vs 64.56 的视觉分布差异。

详见 `notes/ad_models/SAFEDRIVEVLA_NOTE.md` 第 6 节。

## 7aa. 本轮新增：Bench2Drive comfort 指标陷阱

`test_b2d_comfort_metric.py` 已运行通过（纯 numpy/scipy + 本地脚本）：

- 本地 `efficiency_smoothness_benchmark.py` 默认 `time_interval=0.1`，但 metric_info 是 20Hz（0.05s）→ jerk 低估约 2×；
- `_z_yaw_acc` 没有 `deriv=1`，实际是平滑后的 yaw rate，不是 yaw acceleration；
- `_phase_unwrap` 作用在 angular_velocity（rad/s）上，语义错误；
- 论文 `Comfortably Stuck`（arXiv 2610.21741）还指出 B2D comfort 奖励静止（r=0.97）、controller 可能覆盖模型 steering、target point 分布不一致。

结论：S7/S5 对比不要直接用本地 B2D smoothness/comfort 排序；保留原始轨迹重新算。

详见 `notes/ad_models/B2D_COMFORT_METRIC_BUGS.md`。

## 7ab. 本轮新增：AutoVLA

`test_autovla_contract.py` 已运行通过（本地 README/LICENSE 快照）：

- NeurIPS 2025，arXiv 2506.13757；Qwen2.5-VL-3B；
- action codebook + CoT fast/slow + GRPO RFT；
- B2D 78.84/57.73（外部对比，未复现）；
- **Academic Software License**：仅学术/非营利、禁止转让/再分发；
- 当前快照无 CARLA/team_code/B2D eval 代码；
- 不作为 S7 首选，只作 action tokenization/CoT/RFT 参考。

详见 `notes/ad_models/AUTOVLA_NOTE.md`。

## 7ac. 本轮新增：SafeDriveVLA target point 来源

`test_safedrivevla_target_point.py` 已运行通过（真实 `RoutePlanner.run_step()`）：

- SafeDriveVLA `RoutePlanner(7.5, 50)` 先弹掉已过点，再取 `route[1]`/`route[2]` 两个**相邻剩余路线点**；
- 1m 合成路线：target≈8m、next≈9m；2m 路线：target≈8m、next≈10m；
- AutoMoT `RouteTracker` 默认 near=10m/far=20m；
- 不能只按字段名把 AutoMoT 10/20m 点喂给 SafeDriveVLA；要复现其 pop/相邻点逻辑或显式对齐。

这正是 `Comfortably Stuck` 提到的 target point 训练/评测分布不一致问题。

## 7ad. 本轮新增：SafeDriveVLA benchmark 套件

`test_safedrivevla_benchmarks.py` 已运行通过：

- CARLA-F 210 routes、B2D-C 150 routes、B2D-Adv 15 routes；
- CARLA-F：130m horizon、3m step、10m lane-change prep、最多 3 条指令、trigger ≥30m；
- B2D-C/Adv 用语言指令注入冲突/对抗；
- `bench2drive_metrics.py` 复用 buggy comfort 脚本，所以 SafeDriveVLA Comfort 31.34/30.14 也不可靠；
- DS/SR/collision/violation/out-of-route 不受该 bug 影响。

详见 `notes/ad_models/SAFEDRIVEVLA_BENCHMARKS.md`。

## 7ae. 本轮新增：UniDriveVLA

`test_unidrivevla_contract.py` 已运行通过（README/LICENSE/agent 静态检查）：

- Qwen3-VL-2B + MoT 三专家（understanding/perception/planning）；
- B2D DS 78.37 / SR 51.82 / Efficiency 198.86 / Comfort 11.78；
- 6 相机 1600×900 FOV70/110 + `bev` + 硬编码 `lidar2img/lidar2cam`；
- `target_point removed`，PID 用 `dummy_target = pred_temp_traj[-1]`；
- Apache-2.0；6V 接口缺口 + 分数低于 SafeDriveVLA/Orion-Lite/MindDrive。

详见 `notes/ad_models/UNIDRIVEVLA_NOTE.md`。

## 7af. 本轮新增：开环指标 vs 闭环（paper note）

论文 arXiv 2605.00066：

- 传统 open-loop L2 与 B2D DS 无稳定相关性（n=7 paired methods）；
- NAVSIM PDMS 较强但仍有 ranking inversion；
- 单分量 EP 最强（ρ≈0.83），NC 较弱（ρ≈0.45）；
- S7 不能用 nuScenes L2 选模型；open-loop 只做预筛，最终必须 CARLA/B2D/CARLA-F 闭环。

详见 `notes/ad_models/OPEN_LOOP_VS_CLOSED_LOOP.md`。本轮无新增 CPU 脚本，CPU 检查计数保持 34。

## 7ag. 本轮新增：Bench2Drive-VL

`test_bench2drive_vl_contract.py` 已运行通过：

- CARLA 0.9.15 + VLM 进程解耦（Python 3.7/3.8 vs 3.9+）；
- web/base64 协议、port 7023、`USE_ALL_CAMERAS`/`USE_BEV`、`FRAME_PER_SEC=10`；
- DriveCommenter + graph CoT + 闭环评测；
- License **CC BY-NC-ND 4.0**：只能评测/研究，不能衍生/商用/混训练/再分发；
- 不是部署后端，也不是 S5 教师。

## 7ah. 本轮新增：SafeDriveVLA action assets/padding

`test_safedrivevla_assets.py` 已运行通过：

- codebook 2048×3，hz=4.0/dt=0.25；anchors 6×5×3，rollout=5/dt_wm=0.5；
- VLA 10×0.25s = world-model 5×0.5s = 2.5s；
- zero action 是 **index 1089**，不是 0；
- `agent_safedrive.py` 用 index 0 补齐缺失 token，10 个缺失会生成 **20.04m** 前向轨迹、速度目标约 **8.02m/s**，不是停车；
- `rollout_xy` 非法 index 也映射到 0（前进）。
- S7 adapter 必须用 1089 补齐，或在缺失/异常时停止/后备。

详见 `notes/ad_models/SAFEDRIVEVLA_PADDING_BUG.md`。

## 7ai. 本轮新增：SafeDriveVLA checkpoint 依赖/dtype

`test_safedrivevla_checkpoint_deps.py` 已运行通过：

- 全量 `safedrive_vla`：mode token + world model，需要 InternVL3-1B-HF + V-JEPA2 ViT-L `vitl.pt` + predictor `latest.pt`；
- `baseline_mode`：mode token only；`baseline`：无 mode token/world model；
- 训练配置 predictor 在 `work_dirs/world_model/latest.pt`，发布文档在 `ckpts/safedrive-vla/world_model/latest.pt`，两者不同，必须核对 released `config.yaml`；
- `predictor_ckpt=None` 不会报错，会静默使用随机 predictor；
- VLM bf16，但 world model 被强制 FP32，forward 关闭 autocast；
- `max_new_tokens=128`，world model 以 4Hz 更新（`frame_subsample=5`）。

详见 `notes/ad_models/SAFEDRIVEVLA_CHECKPOINT_DEPS.md`。

## 7aj. 本轮新增：CaRL CARLA 0.9.16 port surface

`test_carl_carla_0916_port.py` 已运行通过：

- CaRL 固定 CARLA 0.9.15；训练用 `custom_leaderboard`，评估用 `original_leaderboard`；
- 训练 `env_agent.py` 依赖 `NextRoute`、3 参数 `setup(exp_folder, port, route_config)`、`--gym_port`；
- 官方 0.9.16 没有 `NextRoute`，`AutonomousAgent.setup` 只收 1 个参数；
- eval `eval_agent.py` 用 `Track.MAP`、无传感器，`get_hero_actor/get_map/get_all_actors` 在 0.9.16 存在；
- 官方 0.9.16 evaluator 只传 `setup(path)`，`route_index=None` 会使 debug/录像路径拼接失败；
- 结论：不要 port 完整训练栈；S5 教师采集优先隔离 0.9.15 栈，0.9.16 只试 eval-only。

详见 `notes/ad_models/CARL_0916_PORT.md`。

## 7ak. 本轮新增：SparseDriveV2 Bench2Drive contract

`test_sparsedrivev2_contract.py` 已运行通过：

- B2D 89.15/70.00；ResNet-50；6 相机 1600×900×0.44=704×396，FOV70/110；
- 额外 `bev` 512×512 FOV50；LiDAR 只用于 pose transform，不读点云；
- 输出 `lat_reg_final` 15×2 + `lon_reg_final` 6，可转 6×2 @0.5s；
- 硬编码 `lidar2cam/lidar2img/bev` 需 fixed-rig 替换；
- license 不一致：`bench2drive` MIT vs `main` Apache-2.0；
- 需要 Python3.8 + torch2.0.1 + mmcv1.7.1 + CUDA `deformable_aggregation`。

详见 `notes/ad_models/SPARSEDRIVEV2_NOTE.md`。

## 7al. 本轮新增：LinkVLA paper note

- B2D DS 91.01 / SR 74.55，单前视 InternVL2-1B；
- C2F 48ms（不含 CoT；AR 361ms）；
- 统一 text/action codebook，5656 action tokens；
- **未找到官方代码/权重**，license 未知；
- 只进 watchlist，不能替代 SafeDriveVLA smoke。

详见 `notes/ad_models/LINKVLA_NOTE.md`。

## 7am. 本轮新增：Bench2Drive 0.0.4 validation 路线集

`test_b2d_004_val_overlap.py` 已运行通过：

- 旧 `bench2drive220.xml`：220 routes，44 场景 × 5；
- 新 `bench2drive_0.0.4_val.xml`：220 routes，42 场景，1–12 条不等；
- route id 重叠仅 **2/220**（`4183`、`26990`）；
- Town12/Town13：旧 104/47 → 新 130/41；
- 旧 220 与 0.0.4 220 的 DS/SR 不能直接横比；S7 必须固定 route XML。

详见 `notes/ad_models/BENCH2DRIVE_004_VAL.md`。

## 7an. 本轮新增：SimLingo 输出适配

`test_simlingo_output_adapter.py` 已运行通过：

- `pred_speed_wps`：10×2 ego-frame 位置 @0.25s，覆盖 2.5s；
- 取索引 `[1,3,5,7,9]` → 0.5/1.0/1.5/2.0/2.5s；
- 线性外推 3.0s → 6×2 @0.5s；
- `pred_route` 20×2 只作转向参考，不能直接截成 6×2；
- `control_pid` 用 speed wps[0]/[2] 估 desired speed；
- 8m/s 示例：2m/0.25s → 采样 4/8/12/16/20m，外推 24m。

详见 `notes/ad_models/SIMLINGO_OUTPUT_ADAPTER.md`。

## 7ao. 本轮新增：SparseDriveV2 fixed-rig 标定

`test_sparsedrivev2_fixed_rig_calib.py` 已运行通过：

- 6 个相机名完全匹配（顺序可重排）；
- fixed-rig 前/侧 FOV≈64.3–65.0 vs SparseDriveV2 70；后视≈89.3 vs 110；
- fixed-rig fx 前/侧≈1256–1273、后视≈809；SparseDriveV2 前/侧 1142.5、后视 560.2；
- 后视 fx 差约 44%，FOV 差约 20.7°；
- fixed-rig 无 512×512 FOV50 `bev`，必须合成；
- `lidar2ego/lidar2cam` 也要替换。

详见 `notes/ad_models/SPARSEDRIVEV2_FIXED_RIG_CALIB.md`。

## 7ap. 本轮新增：S7 FOV mismatch

`test_s7_fov_mismatch.py` 已运行通过：

- fixed-rig 前/侧 FOV 64.31–64.96°，后视 89.34°；
- SafeDriveVLA/SimLingo 前视 110°，20m 覆盖 57.13m vs fixed 25.27m（2.26×）；
- SparseDriveV2/ORION/MindDrive/Orion-Lite 前/侧 70°，覆盖 28.01m（1.11×）；
- 后视 110° vs 89.34°，覆盖 57.13m vs 39.54m（1.44×）；
- resize/crop 不能加宽 FOV；fixed-rig 没有 110° 前视。

详见 `notes/ad_models/S7_FOV_MISMATCH.md`。

## 7aq. 本轮新增：SparseDriveV2 BEV gap

`test_sparsedrivev2_bev_gap.py` 已运行通过：

- SparseDriveV2 `bev`：512×512 RGB、FOV50、z=50、pitch=-90；
- fixed-rig JSON 无 `bev`；
- SDK `ivfc_bev`：**(6,256,256) float32** occupancy/depth/valid，不是 RGB；
- SDK `bev.py`：256×256、4 px/m、1ch LiDAR histogram；
- 三者形状/语义不兼容，不能改名/reshape 复用；
- 需要新增 512×512 RGB BEV 渲染器，或改模型去掉 `bev`。

详见 `notes/ad_models/SPARSEDRIVEV2_BEV_GAP.md`。

## 7ar. 本轮新增：SparseDriveV2 输出坐标系

`test_sparsedrivev2_output_frame.py` 已运行通过：

- `lat_reg_final` 是 **15×2 [lateral, forward]**，不是 [forward, lateral]；
- `get_future_waypoints(mode="ego")` 生成 `[-right, forward]`；
- `control_pid` 的 `angle=90-atan2(aim[1],aim[0])` 证明 `aim[0]=lateral, aim[1]=forward`；
- AutoMoT 需要 `[forward, lateral]=[lat[:,1], -lat[:,0]]`；
- raw 15×2 直接用会旋转 90°；左/右符号仍需单帧 CARLA smoke。

已同步修正 `test_sparsedrivev2_contract.py` 的换轴/重采样。

详见 `notes/ad_models/SPARSEDRIVEV2_NOTE.md`。

## 7as. 本轮新增：SparseDriveV2 速度单位

`test_sparsedrivev2_speed_units.py` 已运行通过：

- `get_vel_seq()`：`vel = dist / (end - start)`，`end-start=0.5s`；
- `lon_reg_final` 是 **m/s**，不是位移/累计距离；
- 6 个值积分乘 0.5s：5m/s×6 → 15m，不是 30m；
- `control_pid` 直接把 `lon_reg_final[0]` 当 m/s 目标。

详见 `notes/ad_models/SPARSEDRIVEV2_NOTE.md`。

## 7at. 本轮新增：SimLingo 输入预处理

`test_simlingo_input_preprocess.py` 已运行通过：

- fixed 1600×900 → 裁 30% → 1600×630 → (2,1) tiles → 2×896×448；
- training 1024×512 → 裁 30% → 1024×359 → (2,1) tiles → 2×896×448；
- `use_global_img=False`，无 thumbnail；
- 形状兼容，但 fixed-rig FOV 64.56° vs SimLingo 110° 不能靠 resize/crop 解决。

详见 `notes/ad_models/SIMLINGO_INPUT_PREPROCESS.md`。

## 7au. 本轮新增：LEAD/TFv6 传感器 rig gap

`test_lead_tfv6_sensor_gap.py` 已运行通过：

- LEAD 期望 2 LiDAR：同一位置 `[0,0,2.5]`，yaw -90/-270；
- LEAD 期望 4 radar：x=±2.6、z=0.60、yaw -45/45/135/225；
- fixed-rig 实际 1 LiDAR：`LIDAR_TOP` x≈-0.45、z≈1.81、yaw≈-0.12°；
- fixed-rig 实际 5 radar：x≈2.018/1.028/-1.956，位置/yaw 不同；
- S7 不是 drop-in；S5 教师不受影响（特权 BEV/场景控制）。

详见 `notes/ad_models/LEAD_TFV6_SENSOR_GAP.md`。

## 7av. 本轮新增：SparseDriveV2 lidar2ego

`test_sparsedrivev2_lidar2ego.py` 已运行通过：

- 硬编码 `lidar2ego`：`(-0.39,0,1.84)`，yaw -90°；
- fixed-rig `LIDAR_TOP`：`(-0.4499,0,1.8068)`，yaw -0.12°；
- 差：dx≈0.060m、dz≈0.033m、dyaw≈89.9°；
- 必须用 `T_actor_from_sensor_carla`，否则 ego2global/route 方向错 90°。

详见 `notes/ad_models/SPARSEDRIVEV2_LIDAR2EGO.md`。

## 7aw. 本轮新增：Bench2Drive-Speed 环境

`test_b2d_speed_contract.py` 已运行通过：

- 2,100 CARLA scenarios；target speed（km/h）+ overtake/follow；
- License **CC-BY-NC-ND**：评测/研究 only；
- `get_planned_speed()` 返回 km/h 或 None；`set_overtake(bool)`；
- `route_speed.py` 的 `speed_config.start/end` 是归一化路线比例，默认 30km/h；
- TCP-Speed 把 km/h → m/s（/3.6）、再 /12 归一化；
- S7 `ModelInput` 只有当前 speed（m/s），没有 `target_speed`/`overtake`，接入需扩展。

详见 `notes/ad_models/BENCH2DRIVE_SPEED_NOTE.md`。

## 7ax. 本轮新增：BLUE paper note

- Bosch Research，arXiv 2606.08684，EMNLP 2026；
- SimLingo 系单前视 VLA + **0.11M MLP gate**，按帧决定是否激活语言；
- B2D DS 90.58 / SR 76.18（leaderboard 表；项目页 76.2% SR）；
- Longest6 v2 DS 36；2.54× 推理加速；相对 backbone +8.9% SR；
- **代码/权重未发布**，项目页“will be fully released”；
- 只能 watchlist；FOV 很可能仍是 110°，fixed-rig 64.56° 风险仍在。

详见 `notes/ad_models/BLUE_NOTE.md`。本轮无新增 CPU 脚本，计数保持 50。

## 7ay. 本轮新增：LEAD/TFv6 训练可行性

`test_lead_tfv6_train_feasibility.py` 已运行通过：

- CARLA 配置：batch 64、31 epochs、bf16、compile、channel_last、prefetch 16；
- 4×H100 80GB = 320GB；3090 24GB 的 memory-only batch proxy≈4.8；
- 31 epochs × 8,930 routes = 276,830 route-epochs；
- 结论：3090 只适合推理/小规模子集微调，不适合全量训练；LEAD 仍优先 S5 教师。

详见 `notes/ad_models/LEAD_TFV6_TRAIN_FEASIBILITY.md`。

## 7az. 本轮新增：Bench2Drive Dev10

`test_b2d_dev10_overlap.py` 已运行通过：

- Dev10 共 10 条 route；
- 旧 `bench2drive220.xml` 重叠 **10/10**；
- 0.0.4 val 重叠 **0/10**；
- Dev10 只能做旧 220 快速 ablation，不能替代 0.0.4 val；
- S7 若固定 0.0.4，必须另选 10 条子集或跑完整 220。

详见 `notes/ad_models/BENCH2DRIVE_DEV10.md`。

## 7ba. 本轮新增：SparseDriveV2 BEV 接口

`test_sparsedrivev2_bev_interface.py` 已运行通过：

- `ModelInput.bev_rgb`：前视 RGB，remote [384,1024,3]；
- `ModelInput.lidar_bev`：(1,256,256)；
- `ModelInput.ivfc_bev_grid`：(6,256,256) occupancy；
- 没有 512×512 RGB top-down 字段；
- SparseDriveV2 需要 512×512 RGB FOV50 `bev`，必须新增 `bev_image` + remote 协议，或改模型。
- **第 88 轮修正**：`bev` 仅 `BEVCamRender` 可视化，模型不消费；关闭 `bevcam_pred` + agent guard 即可，不需要新增字段/相机。

详见 `notes/ad_models/SPARSEDRIVEV2_BEV_INTERFACE.md`。

## 7bb. 本轮新增：GraphPilot × SimLingo

`test_graphpilot_contract.py` 已运行通过：

- WACV 2027，arXiv 2511.11266，Apache-2.0；
- 训练时注入 ego-centric CARLA scene graph（SG10）；
- 测试时用未修改 SimLingo agent，零测试时开销；
- B2D DS 87.4→88.9，SR 0.72→0.73；
- 需要 SimLingo fine-tune + CARLA scene graph，无预训练 SG10 checkpoint；
- FOV 仍 110°，fixed-rig 64.56° 风险不变。

详见 `notes/ad_models/GRAPHPILOT_NOTE.md`。

## 7bc. 本轮新增：SparseDriveV2 标定包

`build_sparsedrivev2_fixed_rig_calib.py` 已生成 `sparsedrivev2_fixed_rig_calib.json`，`test_sparsedrivev2_calib_package.py` 已通过：

- 6 相机按 SparseDriveV2 顺序；
- `cam_intrinsic` 3×3、`lidar2cam` 4×4、`lidar2img` 3×4；
- `K4 @ lidar2cam == lidar2img`，max diff 0；
- `lidar2ego` 与 rig `LIDAR_TOP` 完全一致；
- **不包含 512×512 RGB `bev`**（bev 仅可视化，第 88 轮确认不需要）。

详见 `notes/ad_models/SPARSEDRIVEV2_CALIB_PACKAGE.md`。

## 7bd. 本轮新增：S5 construction 类型代理

`test_s5_construction_proxy.py` 已运行通过：

- S5 类型：`trafficcone01` → cone，`streetbarrier` → warning；
- 代理距离 = cone/warning 距离均值；
- 35m 在 (25,50) 内，speed_limit 50 → target 10；
- 只有 cone 或只有 warning → `inf` → 不减速；
- 20m/60m/25m/50m 不触发。

结论：teacher fork 只需扩 `distance_to_construction_site` 的类型集合；不改 prop 名/123D 标签；仍需 CARLA 运行时确认。

详见 `notes/ad_models/S5_CONSTRUCTION_PROXY.md`。

## 7be. 本轮新增：SparseDriveV2 `bev` 仅可视化

`test_sparsedrivev2_bev_vis_only.py` 已运行通过：

- 完整源码只有 2 处 `bev_img`：agent 写入 + `BEVCamRender` 读取；
- `model/`、`dataset/`、`configs/` 对 `bev_img`/`bev2img`/`bev_intrinsic`/`bev_extrinsic` 引用数为 0；
- `BEVCamRender` 由 `plot_choices["bevcam_pred"]` 门控；
- 当前 agent 仍无条件读 `input_data['bev']`，隔离 fork 需加 `use_bev_cam` guard；
- `bev` 相机 512×512、fx=548.994、FOV50、z=50、pitch=-90，只是可视化 framing。

结论：不需要新增 `ModelInput.bev_image`，也不需要 512×512 相机；SparseDriveV2 剩余适配为 6V 接口、FOV/K、`lidar2ego`、输出换轴/速度/6×2、license。

详见 `notes/ad_models/SPARSEDRIVEV2_BEV_VIS_ONLY.md`。

## 7bf. 本轮新增：SparseDriveV2 no-BEV patch

`test_sparsedrivev2_nobev_patch.py` 已运行通过：

- patch 干净应用到 `team_code/sparsedrive_b2d_agent.py`；
- `use_bev_cam=False`；`bev` 传感器只在 True 时请求；
- `bevcam_pred` 绑定 `use_bev_cam`；
- `tick()` 只在 guard 内读 `input_data['bev']`；
- `run_step()` 只在 guard 内写 `bev_img/bev2img/bev_extrinsic/bev_intrinsic`；
- 行数 +8，其余逻辑不变。

结论：fixed-rig 不再需要 512×512 FOV50 俯视相机；运行时 CARLA smoke 仍待做。

详见 `notes/ad_models/SPARSEDRIVEV2_NOBEV_PATCH.md`。

## 7bg. 本轮新增：SpaceDrive / BEVDriver

`test_spacedrive_bevdriver_contract.py` 已运行通过：

- **SpaceDrive**：CVPR 2026，MIT，7B VLM；B2D 论文 DS 78.02；公开仓库只有 nuScenes 开环，无 CARLA/team_code/B2D agent；Python3.9 + torch2.1.1 + mmcv-full1.7.2。
- **BEVDriver**：IROS 2025，Apache-2.0，CARLA 0.9.10.1 + LangAuto，Llama-7B；4 相机 FOV100（front 1200×900，side/rear 400×300）+ 1 LiDAR；不是 B2D，也不是 fixed-rig drop-in。
- 结论：两者都进 watchlist，不改变 S7 顺序。

详见 `notes/ad_models/SPACEDRIVE_BEVDRIVER_NOTE.md`。

## 7bh. 本轮新增：SparseDriveV2 输出适配

`test_sparsedrivev2_output_adapter.py` 已运行通过：

- `lat_reg_final` 是 15 个 **1m 间隔**空间路径点 `[lateral, forward]`，不是 15 个时间点；
- `lon_reg_final` 是 6 个 **0.5s 速度**（m/s）；
- 正确转换：换轴/符号 → 前置 ego 原点 → `cumsum(v*0.5)` → 路径插值（超出 15m 线性外插）；
- 直路 5m/s → 2.5..15m；零速 → 原点；20m/s → 10..60m；曲线/变速与上游 `interp_traj.py` 一致。

结论：15×2 + 6 speed → 6×2 @0.5s **不能直接 15→6 降采样**；参考实现 `sparsedrivev2_output_adapter.py` 已就绪。未跑 CARLA，sign smoke 仍待做。

详见 `notes/ad_models/SPARSEDRIVEV2_OUTPUT_ADAPTER.md`。

## 7bi. 本轮新增：MemoryDrivoR / DrivoR

`test_memorydrivor_contract.py` 已运行通过：

- NeurIPS 2026，**AGPL-3.0**；有真实 B2D agent/checkpoint；
- B2D **DS 34.7 / SR 9.5**（base DrivoR* 61.0 / 30.5）；
- 4 相机 FOV70/70/70/110，无 LiDAR/radar/map；TOP_DOWN 是 debug；
- checkpoint 310.1MB，memory bank **22.2GB**；
- 用历史记忆而非当前场景，论文目的是审计 benchmark，不是生产模型。

结论：AGPL + 低分 + 22.2GB memory bank + 4V/FOV70-110，只进 watchlist，不是 S7/S5 候选。

详见 `notes/ad_models/MEMORYDRIVOR_NOTE.md`。

## 7bj. 本轮新增：S7 6V 相机包原型

`test_sparsedrivev2_camera_bundle.py` 已运行通过：

- `Observation.cameras` 已有；`ModelInput`/remote 仍只有前视；
- 6 路 JPEG20 + 每路 K 3×3 / lidar2img 3×4 + 帧元数据；
- 二进制容器（magic + header + meta JSON + 长度前缀 JPEG），无 base64；
- fixed-rig 顺序 6 相机；随机噪声图 payload 1.68MB，metadata overhead 2448B；
- 重复/损坏/截断输入被拒绝。

结论：采集侧不需改；缺口只在 `ModelInput.cameras` + remote 协议。本轮未改 SDK。

详见 `notes/ad_models/S7_CAMERA_BUNDLE_PROTO.md`。

## 7bk. 本轮新增：AlignDrive

`test_aligndrive_contract.py` 已运行通过：

- NeurIPS 2026，**MIT**；B2D **DS 89.07 / SR 73.18**（论文）；
- 6 相机 1600×900 FOV70/110 + LiDAR pose + IMU/GNSS/SPEED；512×512 BEV debug；
- 输出 **15×2 @2m/5Hz**，控制前 6 个，不是 6×2 @0.5s；
- CARLA 0.9.15，Python 3.8，mmdet 2.28.2；
- fixed-rig 6V 名字匹配，但 FOV/K/位置不同；checkpoint/VRAM/延迟未实测。

结论：新的 S7 6V 强候选；需输出 adapter + 6V 接口 + FOV/K/`lidar2ego`。

详见 `notes/ad_models/ALIGNDRIVE_NOTE.md`。

## 7bl. 本轮新增：AlignDrive 输出适配

`test_aligndrive_output_adapter.py` 已运行通过：

- `waypoints` 是 15×2 **绝对位置**，5Hz（0.2s），3s horizon；
- closed-loop 下差分后 `np.cumsum`；`valid_waypoints=6` 只是 PID 只用前 6 个；
- 不是 2m 空间路径，**不需要速度积分**；
- 换轴/符号 `[forward, lateral]=[wp[:,1], -wp[:,0]]`；
- 源时间 0.2..3.0s → 目标 0.5..3.0s → `np.interp`；
- 5m/s → 2.5..15m；10m/s → 5..30m；零速 → 原点。

结论：AlignDrive 15×2 @5Hz → 6×2 @0.5s 用时间插值即可；不能复用 SparseDriveV2 的 speed-integration adapter。

详见 `notes/ad_models/ALIGNDRIVE_OUTPUT_ADAPTER.md`。

## 7bm. 本轮新增：AlignDrive 环境兼容性

`test_aligndrive_env.py` 已运行通过：

- AlignDrive：Python3.8 + torch **1.13.0+cu116** + torchvision **0.14.0+cu116** + mmcv-full1.7.1 + mmdet2.28.2 + flash-attn **2.3.2**（cu116/torch1.13/abiFALSE）+ CUDA11.6 + CARLA0.9.15；
- SparseDriveV2：torch **2.0.1+cu118** / torchvision **0.15.2+cu118**；
- 两者不能 co-install；必须独立 conda env，并重新编译 CUDA ops/FlashAttention；
- checkpoint Google Drive 大小/3090 显存/延迟未实测。

结论：AlignDrive 需要独立的 `aligndrive` 环境，不能降级 SparseDriveV2/SafeDriveVLA 的 torch2.x 环境。

详见 `notes/ad_models/ALIGNDRIVE_ENV.md`。

## 7bn. 本轮新增：HiP-AD

`test_hipad_contract.py` 已运行通过：

- ICCV 2025，**Apache-2.0**；B2D **DS 86.77 / SR 69.09**（论文）；
- 6 相机 1600×900 FOV70/110，**无 LiDAR/radar**；IMU/GNSS/SPEED；512×512 BEV debug；
- 输出 `plan_speed_5hz` 6×2 @5Hz（1.2s）+ `plan_spat_2m`，不是 6×2 @0.5s；
- checkpoint 是 **GitHub release 直链**；
- 环境 Python3.8 + torch1.13+cu117 + flash-attn2.7 + CARLA0.9.15。

结论：AlignDrive 的 Apache-2.0 camera-only 备用候选；分数低约 2.3 DS / 4.1 SR，horizon 只有 1.2s，需外推/适配。

详见 `notes/ad_models/HIPAD_NOTE.md`。

## 7bo. 本轮新增：HiP-AD 输出适配

`test_hipad_output_adapter.py` 已运行通过：

- `plan_speed_5hz` 是 6×2 绝对位置，5Hz（0.2s），horizon 1.2s；
- `[lateral, forward]` → `[forward, lateral]`；
- 前 1.2s 时间插值；后 1.8s 用最后一段常速度外推；
- 5m/s → 2.5..15m；10m/s → 5..30m；零速 → 原点；
- 曲线常速度外推、形状错误检查。

结论：HiP-AD 只能做备用；前 1.2s 可信，后 1.8s 是外推；AlignDrive 的真实 3s 输出更优。

详见 `notes/ad_models/HIPAD_OUTPUT_ADAPTER.md`。

## 7bp. 本轮新增：S7 6V 环境矩阵

`test_s7_6v_env_matrix.py` 已运行通过：

- 共同：Python3.8 + CARLA0.9.15 + mmcv1.7.1 + mmdet2.28.2 + numpy1.23.5；
- SparseDriveV2：torch2.0.1+cu118 / torchvision0.15.2 / no flash-attn；
- AlignDrive：torch1.13.0+cu116 / torchvision0.14.0 / flash-attn2.3.2；
- HiP-AD：torch1.13.0+cu117 / torchvision0.14.0 / flash-attn2.7.0.post2；
- 三套 torch/CUDA/FlashAttention 都不同，不能共用 conda env；需各自编译 CUDA ops。

结论：一模型一环境；先定主候选再建环境，避免同时维护三套。

详见 `notes/ad_models/S7_6V_ENV_MATRIX.md`。

## 7bq. 本轮新增：Hydra-NeXt

`test_hydra_next_contract.py` 已运行通过：

- ICCV 2025；B2D **DS 73.9 / SR 50.0**（论文）；
- 6 相机 1600×900 FOV70/110，无 LiDAR/radar；IMU/GNSS/SPEED；512×512 BEV debug；
- 输出 `ego_fut_pred` 6×2 + `ctrl_waypoints` 15×2 + brake/throttle/steer 分类 + DP；
- 权重 HF `Zzxxxxxxxx/HydraNeXt/hydra_next.pth`；
- **License CC BY-NC-ND 4.0**：非商业、禁止衍生。

结论：license 硬 blocker + 分数低于 6V 第一梯队 + 输出复杂；只做 benchmark/reference，不进提交镜像。

详见 `notes/ad_models/HYDRA_NEXT_NOTE.md`。

## 7br. 本轮新增：LEAD S5 construction patch

`test_lead_construction_patch.py` 已运行通过：

- patch 干净应用到 `expert_base.py`，+7 行；
- `trafficcone01/02` → cone，`streetbarrier` → warning；
- 原生 `constructioncone`/`trafficwarning` 保留；
- 30/40m → 35m；只有一类 → `inf`；`InvadingTurn` → `inf`；
- 只改 teacher fork，不改主 agent/SDK/route XML/123D。

结论：teacher fork 可触发 25–50m 减速；CARLA 运行时仍需打印距离/target speed 确认。

详见 `notes/ad_models/LEAD_CONSTRUCTION_PATCH.md`。

## 7bs. 本轮新增：LEAD S5 target-speed 分支

`test_lead_target_speed_branch.py` 已运行通过：

- `speed_limit` 是 m/s（`get_speed_limit()` km/h / 3.6）；
- >25 m/s：25–50m → 10.0；
- >20 m/s：25–45m → 7.5；
- 城市 30/50 km/h：25–40m → **6.75**；
- S5 50 km/h + 35m → 6.75，不是 10.0；10.0 只在 >90 km/h；
- S5-0017 初始 49.7m 在 50 km/h 下不在窗口，接近到 <40m 才触发。

结论：类型 patch 仍必要（否则 distance=inf），但运行时必须打印 `speed_limit`/distance/target speed，不能只等 10.0。

详见 `notes/ad_models/LEAD_TARGET_SPEED_BRANCH.md`。

## 7bt. 本轮新增：LEAD S5 CONSTRUCTION_MESHES patch

`test_lead_construction_meshes_patch.py` 已运行通过：

- patch 干净应用到 `common/constants.py`，+6 行；
- `CONSTRUCTION_MESHES` = 原生 2 类 + `trafficcone01/02` + `streetbarrier`；
- `EMERGENCY_MESHES`/`BIKER_MESHES` 不变；
- `expert_data.py` 仍消费 `constants.CONSTRUCTION_MESHES`。

结论：S5 props 可进入 `ConeAndTrafficWarning` 语义增强；与 distance patch 独立，仍需 CARLA 可视化确认。

详见 `notes/ad_models/LEAD_CONSTRUCTION_MESHES_PATCH.md`。

## 7bu. 本轮新增：DriveSuprim

`test_drivesuprim_contract.py` 已运行通过：

- AAAI 2026，Apache-2.0；NAVSIM v1 PDMS 93.5 / v2 EPDMS 87.1；
- 论文报告 Bench2Drive DS 83.02 / SR 60.00；
- 官方仓库只有 `navsim/agents/drivesuprim`，无 `bench2drive/`、`team_code/`、`carla/`；
- checkpoint 全是 NAVSIM（HF `alkaid-2000/DriveSuprim`）；
- B2D 数字 paper-only，不可复现。

结论：只进 watchlist；不是 S7/S5；可借鉴 coarse-to-fine 轨迹选择/重排思路。

详见 `notes/ad_models/DRIVESUPRIM_NOTE.md`。

## 7bv. 本轮新增：S5 teacher patch 集成

`test_s5_teacher_patch_integration.py` 已运行通过：

- distance patch + CONSTRUCTION_MESHES patch 同时应用，无冲突；
- S5 cone+barrier 30/40m → 35m；只有一类 → `inf`；
- `CONSTRUCTION_MESHES` 精确 5 类；
- 目标速度：50 km/h+35m → 6.75；30 m/s → 10.0；22 m/s → 7.5；50 km/h+45m → 不触发。

结论：三块逻辑兼容，可一起做 CARLA 运行时验证；仍需打印 speed_limit/distance/target speed 和语义可视化。

详见 `notes/ad_models/S5_TEACHER_PATCH_INTEGRATION.md`。

## 7bw. 本轮新增：S7 6V ModelInput wrapper

`test_s7_camera_model_input.py` 已运行通过：

- `ModelInputWithCameras` 保留原 `ModelInput` 字段；
- 附加 6 路 `CameraInput`（K 3×3、lidar2img 3×4、JPEG → 900×1600×3 BGR）；
- `add_cameras_to_payload` 只追加 `cameras` 二进制 blob（`ivfc_cam1`），不覆盖原 key；
- fixed-rig 6 路 JPEG20 blob 1.68MB；无 `bev`。

结论：不改 SDK 也能把 6V 相机带到 backend；正式方案仍需 `ModelInput.cameras` + remote 字段。

详见 `notes/ad_models/S7_CAMERA_MODEL_INPUT_WRAPPER.md`。

## 7bx. 本轮新增：ReCogDrive

`test_recogdrive_contract.py` 已运行通过：

- ICLR 2026，Apache-2.0；2B/8B VLM + diffusion planner + DiffGRPO；
- NAVSIM RL PDMS 90.8（2B）/90.4（8B）；IL 86.5；
- 论文 B2D DS 71.36 / SR 45.45（Efficiency 138.18，Comfort 17.45）；
- README 明确 **B2D training/closed-loop pipeline unreleased**；
- tree 只有 `navsim/agents/recogdrive`，无 `bench2drive/`、`team_code/`、`carla/`；checkpoint 全 NAVSIM。

结论：B2D 71.36/45.45 是 paper-only，不可复现；只进 watchlist，不是 S7/S5 候选。

详见 `notes/ad_models/RECOGDRIVE_NOTE.md`。

## 7by. 本轮新增：S7 6V pipeline smoke

`test_s7_6v_pipeline_smoke.py` 已运行通过：

- SDK `ModelInput` → `wrap_model_input` 6 相机（K 3×3/lidar2img 3×4/BGR 900×1600）；
- `Mock6VBackend` 返回 6×2 @0.5s + 20×2 route；
- 官方 `TrajectoryController` 输出 `{throttle, brake, steer, reverse, hand_brake}`，全部 finite/in-bounds；
- throttle=0.100、brake=0、steer=0（直路 5 m/s）。

结论：6V 数据管线无类型/形状 blocker；不代表模型精度/CARLA 闭环。

详见 `notes/ad_models/S7_6V_PIPELINE_SMOKE.md`。

## 7bz. 本轮新增：S7 `ModelInputCameras` 子类字段

`test_s7_model_input_cameras_field.py` 已运行通过：

- `ModelInputCameras(ModelInput)` 加 `cameras: list[CameraInput] | None = None`；
- `isinstance(x, ModelInput)` 为真，旧 `ModelInput` 字段逐项保持；
- 6 路相机顺序/K 3×3/lidar2img 3×4/BGR 900×1600 保持；
- `dataclasses.replace(x, speed=6.0)` 返回子类且相机不丢；
- `cameras=None` 保持旧 `ModelInput` 默认行为；
- SDK 未改；remote 仍需 `cameras` blob/正式字段。

详见 `notes/ad_models/S7_MODELINPUT_CAMERAS_FIELD.md`。

## 7ca. 本轮新增：S7 remote cameras payload

`test_s7_remote_cameras_payload.py` 已运行通过：

- 官方 `encode_model_input` 不序列化子类 `cameras`；
- 第 106 轮 raw-bytes `add_cameras_to_payload` 让 `json.dumps` 抛 `TypeError`；
- base64 envelope（`ivfc_cam1`）经 `json.dumps` → `json.loads` 后，6 路顺序/K 3×3/lidar2img 3×4/JPEG 字节一致；
- 原始 blob 1684.2 KiB → base64 2245.6 KiB → body 2246.5 KiB（128 MiB 的 1.71%）；
- 服务端 `decode_model_input` 仍忽略 `cameras`（未接线）。

详见 `notes/ad_models/S7_REMOTE_CAMERAS_PAYLOAD.md`。

## 7cb. 本轮新增：SparseDriveV2 fixed-rig 预处理/轴系

`test_sparsedrivev2_preprocess.py` 已运行通过：

- agent `__init__` 内已把 K 乘 `resize_scale=0.44`；1600×900 → 704×396 → 裁 12px → 704×384；
- constructor 后赋 native K：前视 u 491→1117（差 1/0.44）；
- B2D `lidar2ego` == CARLA pose @ `C`（diff 0）；缺 `C`：前视 u 65→1571；
- agent `lidar2cam` 是标准 lidar2cam 的转置；
- 正确 patch：native K + `lidar2cam_carla @ C` 转置 + `lidar2ego_carla @ C`，在 constructor 前替换。

详见 `notes/ad_models/SPARSEDRIVEV2_PREPROCESS_CONVENTION.md`。

## 7cc. 本轮新增：AlignDrive fixed-rig 预处理

`test_aligndrive_preprocess.py` 已运行通过：

- AlignDrive `resize_scale=1`：渲染 1600×900，agent K 不缩放；
- pipeline 0.4 → 640×360 → 裁 8px → 640×352；K×0.4（cx=320, cy=180）→ cy=172；
- 不能复用 SparseDriveV2 的 0.44/704×384；否则 double-scale 0.176，前视 u 446.6→196.5；
- B2D LiDAR 轴系仍相同：`lidar2ego/lidar2cam @ C`，agent `lidar2cam` 用 `.T`。

详见 `notes/ad_models/ALIGNDRIVE_PREPROCESS.md`。

## 7cd. 本轮新增：HiP-AD fixed-rig 预处理/4×4 lidar2img

`test_hipad_preprocess.py` 已运行通过：

- `LIDAR2IMG == CAM2IMG @ LIDAR2CAM`（标准，不转置；max diff 8.5e-06）；
- `LIDAR2EGO == CARLA pose @ C`（diff 0）；
- 最终 640×352：K native ×0.4（cx=320, cy=180）→ crop cy=172；
- 当前 K+3×4 bundle 可反解 `lidar2cam`（<1e-9），HiP-AD 不需要新增字段；
- 前视 `fx×0.4`：fixed 506.57 vs HiP-AD 457.01（+10.8%）；后视 +44.5%；
- 少乘 C：前视 u 446.6→-1511.2。

详见 `notes/ad_models/HIPAD_PREPROCESS.md`。

## 7ce. 本轮新增：S7 6V 模型分派/相机顺序

`test_s7_6v_model_preprocess.py` 已运行通过：

- SparseDriveV2/AlignDrive 顺序是 `FRONT, FRONT_RIGHT, FRONT_LEFT...`；HiP-AD 是 `FRONT, FRONT_LEFT, FRONT_RIGHT...`；
- fixed-rig→HiP-AD `order_map = [0,2,1,3,4,5]`；按位置 zip 会交换前左/前右；
- dispatcher 按 name 解析，并应用 0.44→704×384 / 0.4→640×352、`lidar2cam` 转置/标准、3×4/4×4；
- 前视：SparseDriveV2 fx=557.22/cy=186；AlignDrive/HiP-AD fx=506.57/cy=172。

详见 `notes/ad_models/S7_6V_MODEL_PREPROCESS_DISPATCH.md`。

## 7cf. 本轮新增：S7 6V checkpoint 盘点

`test_s7_6v_checkpoint_inventory.py` 已运行通过：

- SparseDriveV2 stage2 887,103,732 B / 846.0 MiB，sha256 `f15c889b...f7b130`；`strict=True`；
- HiP-AD `hipad_stage2.pth` 1,173,535,966 B / 1119.2 MiB，sha256 `7711b693...613956`；FP16 wrap + 默认 non-strict；
- AlignDrive Google Drive size/哈希未知；inference config `strict_checkpoint=True`，agent fallback `False`；
- 权重文件 <24GB，但 3090 VRAM/延迟未实测。

详见 `notes/ad_models/S7_6V_CHECKPOINT_INVENTORY.md`。

## 7cg. 本轮新增：GeRo

`test_gero_contract.py` 已运行通过：

- NeurIPS 2026、arXiv 2601.11475、**CC BY-NC-ND 4.0**；无公开代码/权重；
- B2D GeRo (ORION) 81.9/60.1，inference rollout 85.7/63.9；
- 延迟 0.306→0.940 s/frame（3.1×，约 1.06Hz，>100ms/frame）；
- 低于 SparseDriveV2/AlignDrive/HiP-AD；watchlist only。

详见 `notes/ad_models/GERO_NOTE.md`。

## 7ch. 本轮新增：6V cameras HTTP loopback

`test_s7_camera_http_loopback.py` 已运行通过（127.0.0.1）：

- 客户端官方 `encode_model_input` + base64 `cameras`；服务端官方 `decode_model_input` + cameras 解码 + 按 name 重排 + 模型预处理；
- 三模型请求均 2246.5 KiB；响应 6×2/20×2，`frame_idx`/`timestamp` 保持；
- SparseDriveV2：704×384/3×4/转置；AlignDrive：640×352/3×4/转置；HiP-AD：order `[0,2,1,3,4,5]`/640×352/4×4/标准；
- 正式 `remote_model_service.py` 未改。

详见 `notes/ad_models/S7_CAMERA_HTTP_LOOPBACK.md`。

## 7ci. 本轮新增：S7 相机 x 轴全 6 路

`test_s7_camera_sign_geometry.py` 已运行通过：

- 用 B2D 硬编码矩阵 + fixed-rig 标定投影相机系 ±2m 横向、20m 前向点；
- 6 路全部右点 > cx、左点 < cx；B2D 右点 u≈856–914、fixed 876–935；B2D 左点 686–744、fixed 639–719；
- 直接把 CARLA y=+2 塞进 B2D（前视）才 u=551.6（像左侧）；
- 结论：**不翻图**；B2D ego 是 y=left，CARLA/fixed-rig 是 y=right；只转换 target/route/未来轨迹的 y 符号；
- 几何 6 路已验；真实图像/检测器偏好 smoke 仍待做。

详见 `notes/ad_models/S7_CAMERA_X_SIGN_GEOMETRY.md`。

## 7cj. 本轮新增：DeLL

`test_dell_contract.py` 已运行通过：

- ECCV 2026、**MIT**、CARLA Garage/TransFuser++；
- B2D full-data 86.86/68.63（multi-ability 68.90），lifelong 74.69/50.73；
- 传感器：1 路 1024×512 FOV110 + LiDAR `(0,0,2.5)`、yaw -90；无 radar；
- 论文推理 1.69GB/26.29ms；**无最终 B2D checkpoint**，仅 backbone + mini dataset + 训练脚本；
- fixed-rig 6V 1600×900 FOV64–89 + LiDAR 另一位姿 -> 不匹配；watchlist/效率参考。

详见 `notes/ad_models/DELL_NOTE.md`。

## 7ck. 本轮新增：6V 输出→controller 集成

`test_s7_6v_control_integration.py` 已运行通过：

- SparseDriveV2 15×2 path + 6 speeds、AlignDrive 15×2@5Hz、HiP-AD 6×2@5Hz 经 adapter 变 6×2@0.5s；
- 官方 `TrajectoryController`：右弯 throttle=0.100、brake=0、steer=-0.027；全部 finite/in-bounds；
- SparseDriveV2 零速度 → throttle=0、brake=1.0（停车）；
- 无 shape/NaN/停车逻辑 blocker。

详见 `notes/ad_models/S7_6V_CONTROL_INTEGRATION.md`。

## 7cl. 本轮新增：LVDrive

`test_lvdrive_contract.py` 已运行通过：

- arXiv 2605.22089；camera-only VLA，ORION stage-1 初始化；
- B2D 80.71/58.26；Efficiency 155.77、Comfort 14.34、Mean Ability 54.90；
- 训练 32×H20 96GB；无公开代码/权重；
- 低于 HiP-AD/AlignDrive/SparseDriveV2；watchlist only。

详见 `notes/ad_models/LVDRIVE_NOTE.md`。

## 7cm. 本轮新增：SparseDriveV2 license surface

`test_sparsedrivev2_license_audit.py` 已运行通过：

- B2D 分支 LICENSE 是 MIT（c) 2024 swc-17），与 upstream SparseDrive MIT **逐字节相同**；
- `main` 分支是 Apache-2.0；HF model card/API/README 均无 license；
- 代码 MIT 合理，但**权重 license 未声明**；
- 提交前需作者确认，或优先 AlignDrive（MIT）/HiP-AD（Apache）。

详见 `notes/ad_models/SPARSEDRIVEV2_LICENSE_AUDIT.md`。

## 7cn. 本轮新增：S7 6V wheel 可用性

`test_s7_6v_wheels.py` 已运行通过：

- torch1.13+cu116/cu117、torch2.0.1+cu118、torchvision、mmcv1.7.1 cp38 wheel 均 HTTP 200；
- AlignDrive FA2.3.2 cu116/torch1.13 cp38 wheel 存在（30.6 MB）；
- HiP-AD FA2.7.0.post2 release 只有 torch2.1–2.5，**无 torch1.13 wheel**；
- => AlignDrive/SparseDriveV2 可全 wheel 复现；HiP-AD 需源码编译/升级 torch。

详见 `notes/ad_models/S7_6V_WHEEL_AVAILABILITY.md`。

## 7co. 本轮新增：HiP-AD flash-attn 硬依赖

`test_hipad_flash_dependency.py` 已运行通过：

- `attention.py` 顶层 import flash_attn（try/except 两分支都依赖）；
- `sparse_onedecoder.py` 从 attention import，import 模型即拉 flash_attn；
- config 有 6× `MultiheadFlashAttention`，无 `MultiheadAttention` fallback；
- requirements pin FA2.7.0.post2；结合无 torch1.13 wheel；
- => 标准栈不能直接 import；需源码编译/升级 torch/改代码。

详见 `notes/ad_models/HIPAD_FLASH_DEPENDENCY.md`。

## 7cp. 本轮新增：S7 6V readiness scorecard

`test_s7_6v_readiness.py` 已运行通过：

- AlignDrive = **primary**：MIT、full wheels、SR 73.18；剩 checkpoint/VRAM/真实图像/CARLA；
- SparseDriveV2 = **conditional**：代码 MIT、full wheels、DS 89.15；剩**权重 license**；
- HiP-AD = **hold**：FA2.7 无 torch1.13 wheel + import-time 硬依赖；
- 3090 顺序：AlignDrive → SparseDriveV2（license 后）→ HiP-AD（环境后）。

详见 `notes/ad_models/S7_6V_READINESS.md`。

## 7cq. 本轮新增：OpenDriveVLA

`test_opendrivevla_contract.py` 已运行通过：

- AAAI 2026、**Apache-2.0**；0.5B checkpoint `model.safetensors` 1,466,080,342 B（HF gated auto）；
- 推理代码 + 权重已发布；训练脚本未发布；
- **nuScenes 开环 only**，无 CARLA/Bench2Drive/team_code；
- 0.5B ST-P3 L2 0.35m/collision 0.09%；UniAD 0.68m/0.26%；
- 不是 S7/S5；watchlist 轻量 VLA 参考。

详见 `notes/ad_models/OPENDRIVEVLA_NOTE.md`。

## 7cr. 本轮新增：B2D 资产/磁盘预算（base + 0.0.4）

`test_b2d_asset_budget.py` 已运行通过（metadata only）：

- CARLA 0.9.15 tar 7.81 GiB + AdditionalMaps 6.87 GiB = **14.68 GiB**；
- HF `rethinklab/Bench2Drive` base **1002 files / 311.87 GiB**；
- HF `rethinklab/Bench2Drive-V0.0.4` **1102 files / 386.84 GiB**；
- base+CARLA **326.55 GiB**；0.0.4+CARLA **401.52 GiB**；两套+CARLA **713.39 GiB**；
- 0.0.4 建议 **>450 GiB**，两套都留 **>750 GiB**；
- Dev10 旧 220 不能替代 0.0.4；未下载任何资产。

详见 `notes/ad_models/B2D_ASSET_BUDGET.md`。

## 7cs. 本轮新增：B2D 0.0.4 训练 manifest/naming

`test_b2d_004_manifest.py` 已运行通过（metadata only）：

- 0.0.4 训练集 **44 场景 × 25 路线 = 1100 clip**，每场景正好 25；
- 命名 `Scenario_Town_Route_Weather_Timestamp.tar.gz`；
- 6 个 `Town10HD` 会被 `Town(\d+)` 漏掉；
- route number 只有 1078 个唯一值，22 个重复，不能单独当 key；
- 训练 1100 与评测 220 是两套。

详见 `notes/ad_models/B2D_ASSET_BUDGET.md` 第 3 节。

## 7ct. 本轮新增：Bench2Drive license surface

`test_b2d_license_surface.py` 已运行通过（只读证据）：

- GitHub `Thinklab-SJTU/Bench2Drive` LICENSE = **CC BY-NC-ND 4.0**（API NOASSERTION 只是识别失败）；
- HF Base/0.0.4 卡 = **apache-2.0**，正文有 “unless specified otherwise”；
- HF Bench2Drive-Speed = **cc-by-nc-nd-4.0**；
- 冲突未解：保守按 CC BY-NC-ND，不混训练/不衍生/不再分发。

详见 `notes/ad_models/B2D_LICENSE_SURFACE.md`。

## 7cu. 本轮新增：B2D 0.0.4 训练/validation route key 重叠

`test_b2d_train_val_overlap.py` 已运行通过（本地 XML + HF 文件名，CPU only）：

- key 用 `(town, route id)`；0.0.4 训练 1100（1078 key）vs 0.0.4 val 220：**0 重叠**；
- 旧 220 vs 0.0.4 训练：**19 个 key 重叠**（waypoint/几何未验证，不能直接判定泄漏）；
- 0.0.4 val 42 场景全被训练 44 场景覆盖；训练多 `HighwayExit`、`InterurbanAdvancedActorFlow`；
- 0.0.4 val 的 4/12/24/28（Town12）缺 `<weathers>`；解析器必须判空。

详见 `notes/ad_models/B2D_TRAIN_VAL_ROUTE_OVERLAP.md`。

## 7cv. 本轮新增：Bench2Drive-Plan

`test_bench2drive_plan_contract.py` 已运行通过（arXiv/README/CSV/split，CPU only）：

- arXiv 2611.38920、**CC BY-NC-ND 4.0**；五个特权 planner 基线；
- PLUTO 64.74/35.91、Diffusion 58.78/26.36、InstructDriver 57.16/24.09、BEV-RGB 51.10/21.36、BEV-Mask 41.30/13.64；
- 自定义 50-route v0.0.3 split，与旧 220/0.0.4 val/0.0.4 训练均 0 key 重叠；
- 输入是 ground-truth actor/HD map/navigation + PLUTO 的 IMU/GPS/SPEED/BEV，不是 fixed-rig 6V；
- 无预训练权重；CC BY-NC-ND 禁衍生/再分发，只作 reference/upper bound。

详见 `notes/ad_models/BENCH2DRIVE_PLAN_NOTE.md`。

## 7cw. 本轮新增：GWMDriveVLA

`test_gwmdrivevla_contract.py` 已运行通过（arXiv/README/docs/configs，CPU only）：

- arXiv 2611.40897；原始框架 Apache-2.0；README 表 9 个 integration（论文说十类 VLA）；
- B2D 闭环只覆盖 UniDriveVLA 2B Stage-3：CARLA 0.9.15、旧 `bench2drive220.xml`、220 routes、0.5s/6 steps；
- docs 示例 4 workers/4 GPUs；每 worker 一个 CARLA server + 模型进程；
- MindDrive 仅离线预测导出（非闭环），上游 Python 3.8 vs 框架 3.10+；
- 不打包权重；MindDrive 含 NVIDIA 非商用算子、WAM-Flow 含 CC BY-NC；
- 论文称 GT best-trajectory selection 抬高 PDMS 0.90–1.34；clean 分数不能预测 robustness。

详见 `notes/ad_models/GWMDRIVEVLA_NOTE.md`。

## 7cx. 本轮新增：B2D HD maps 预算

`test_b2d_map_budget.py` 已运行通过（HF 元数据，CPU only）：

- base maps **4.81 GiB / 12 towns / 13 files**；
- 0.0.4 maps **2.93 GiB / 12 towns / 13 files**；
- 两套 maps **7.74 GiB**；0.0.4 比 base 小 1.88 GiB；
- base+CARLA+maps **331.36 GiB**；0.0.4+CARLA+maps **404.45 GiB**；两套 **721.13 GiB**；
- 两个 map 仓库都**没有声明 license**；maps 是 B2D/CARLA 与 Bench2Drive-Plan 必需项。

详见 `notes/ad_models/B2D_ASSET_BUDGET.md` 第 2.1 节。

## 7cy. 本轮新增：SparseDriveV2 B2D 推理资产子集

`test_sparsedrivev2_eval_assets.py` 已运行通过（HF 元数据 + agent/config 源码，CPU only）：

- 全 HF repo **6,279,914,505 B / 5.85 GiB**；
- CARLA 闭环子集 **925,228,268 B / 0.862 GiB**：stage2 checkpoint + 6 个 B2D anchor；
- agent 只做 `Config` + `build_detector` + `strict=True load_checkpoint`，不建 dataset、不读 `ann_file`/`b2d_infos`；
- `b2d_infos_train.pkl` 3.11 GB、val 186 MB、NAVSIM ckpts 1.08 GB、非 B2D trajectory 67 MB 不需要；
- anchor 必须放在 `data/kmeans/`；训练/离线评分才需要 infos。

详见 `notes/ad_models/SPARSEDRIVEV2_EVAL_ASSETS.md`。

## 7cz. 本轮新增：GeoAuto

`test_geoauto_contract.py` 已运行通过（arXiv HTML/摘要，CPU only）：

- arXiv 2612.15210；XPeng/WashU；Qwen3-VL-2B；surround views 544×960；
- 训练时 per-pixel metric point map + class-agnostic occupancy/scene flow；推理移除 geometry heads，camera-only；
- B2D official 220（论文未 pin old/0.0.4）：DS 79.69 / SR 50.91 / L2 0.63 / Comf 8.97；
- 同表高于 UniDriveVLA/ORION，低于 AlignDrive 89.07/SparseDriveV2 89.15；
- 无公开 code/weights；arXiv license 不覆盖模型权重；watchlist only；
- 附带：官方/B2D `route_parser.py` 对缺 `<weathers>` 返回空列表，不会崩；风险仅限自定义 `find(...).iter(...)`。

详见 `notes/ad_models/GEOAUTO_NOTE.md`。

## 7da. 本轮新增：CurbDrive

`test_curbdrive_contract.py` 已运行通过（arXiv HTML，CPU only）：

- arXiv 2612.01597；USTB；Orion-Lite 的安全 plug-in；code/weights 未发布；
- 冻结 6 层 decoder 的 1–4 层，只适配 5–6 层；reliability gating + 15% norm cap；
- B2D official 220（未 pin）：paired Orion-Lite 78.34/50.45 → CurbDrive 82.49/58.18 Strict SR；
- DS +4.15、Strict SR +7.73 pp、collisions 104→81、+0.995% params/+2.32% latency/+1.28% peak memory；
- base Orion-Lite license 未声明；fixed-rig 兼容性未知；watchlist/未来安全层参考。

详见 `notes/ad_models/CURBDRIVE_NOTE.md`。

## 7db. 本轮新增：HiP-AD FA2.3.2 fallback

`test_hipad_fa232_fallback.py` 已运行通过（源码/API，CPU only）：

- FA2.7 仍无 torch1.13 wheel；FA2.3.2 有 **cu117/torch1.13/cp38/abiFALSE** wheel（30,408,788 B）；
- HiP-AD 只用 `flash_attn_varlen_kvpacked_func` + `unpad_input/pad_input/index_first_axis`；
- FA2.3.2 全部提供，`varlen_kvpacked` 签名匹配；旧 unpadded 名走 try/except fallback；
- 只是 API 级候选：requirements 仍 pin 2.7，运行/数值/性能未验证；smoke 前 HiP-AD 仍 hold。

详见 `notes/ad_models/HIPAD_FA232_FALLBACK.md`。

## 7dc. 本轮新增：B2D HD-map NPZ 格式

`test_b2d_map_npz_format.py` 已运行通过（16 KiB HTTP range + loader 源码，CPU only）：

- 抽样 base/0.0.4 Town01/Town13，每个 NPZ 只有 **`arr.npy`** 一个 entry；
- base Town01：compressed 7,613,505 B / uncompressed 42,543,113 B；
- 0.0.4 Town01：compressed 5,124,174 B / uncompressed 27,842,516 B；
- Town13 使用 **ZIP64**；`np.load` 支持是预期行为（未本地解压验证），简单 zip 解析器要处理 ZIP64；
- DriveTransformer/Orion-Lite `dict(np.load(...))['arr']`、Bench2Drive-Plan `data['arr']` 均需 `allow_pickle=True`；
- zip/entry 级别兼容；`arr` 的 object dtype/字段/几何内容未解压验证。

详见 `notes/ad_models/B2D_MAP_NPZ_FORMAT.md`。

## 7dd. 本轮新增：B2D map `arr` schema

`test_b2d_map_arr_schema.py` 已运行通过（Town01 base/0.0.4，CPU only）：

- `arr` 是 **object (98,2)**；`dict(arr)` key 是 lane ID 0–355（98 个，不连续）；
- value keys `-1/1/Trigger_Volumes`；segment keys `Points/Type/Color/Topology`；point `((x,y,z),(roll,pitch,yaw))`；
- base：563 segments / 587,574 points；
- 0.0.4：455 segments / 384,477 points（**−19.2% / −34.6%**）；
- lane IDs/坐标范围/TrafficLight 数量不变；base 应开 `legacy_repairs=True`，0.0.4 大概率不需要；
- 仅 Town01；其他 towns 未逐项解压；maps license 未声明。

详见 `notes/ad_models/B2D_MAP_ARR_SCHEMA.md`。

## 7de. 本轮新增：B2D route 长度对比

`test_b2d_route_lengths.py` 已运行通过（XML waypoints，CPU only）：

- old 220：总 23.107 km / median 104.328 m / max 222.273 m；
- 0.0.4 val：总 24.061 km（+4.13%）/ median 129.225 m（+23.86%）/ max 246.733 m；
- 0.0.4 中长 route 更多；Town12 10.16→13.33 km，Town15 0.797→1.227 km；
- 长度是 waypoint 折线近似，不是 CARLA arc/time；选 subset 不能只按 route 数。

详见 `notes/ad_models/B2D_ROUTE_LENGTHS.md`。

## 7df. 本轮新增：Bench2Drive-Plan MapStore × map `arr`

`test_b2dplan_mapstore_compat.py` 已运行通过（parser 源码 + Town01 map，CPU only）：

- Town01 base/0.0.4：98 items / 124 lane entries / 36 trigger volumes；
- `arr` item `[road_id, dict]`；lane segment `Points/Type/Topology`；
- 所有 lane 有 `Center`；missing Points/Topology = 0；
- `Trigger_Volumes` 全为 `TrafficLight`，parser 跳过；
- parser 的 `-point[0][1]` 与 y 范围兼容；
- 只是 schema 级，未跑 shapely/scipy 几何组装；其他 towns/license 未证明。

详见 `notes/ad_models/B2DPLAN_MAPSTORE_COMPAT.md`。

## 7dg. 本轮新增：Qwen-Drive-1.0

`test_qwendrive_contract.py` 已运行通过（repo/HF 元数据，CPU only）：

- Qwen3.5-4B VLM + BEV perception head + planning expert；Apache-2.0；
- HF repo **12.83 GiB**：base 9.08 GB + planner SFT 2.08 GB + planner RL 2.08 GB + perception 0.50 GB；
- 单 planner 权重约 **11.66 GB**；激活/FP16/VRAM 未测；
- NAVSIM v1.1 PDMS 88.2/90.7；Waymo RFS 7.78/7.91；
- README 无 Bench2Drive/CARLA agent；不是 S7 候选，watchlist/未来适配参考。

详见 `notes/ad_models/QWENDRIVE_NOTE.md`。

## 7dh. 本轮新增：InteractVLA

`test_interactvla_contract.py` 已运行通过（arXiv/项目页，CPU only）：

- arXiv 2612.14504；imagined interaction + Asymmetric Action-Transition Dual Transformer + GRPO；
- 推理时 transition/reward 组件丢弃；
- B2D official 220（未 pin）：DS 91.13±0.14 / SR 76.27±0.67% / Effi 254.60 / Comf 37.02（3 runs）；
- NAVSIM v1 93.2、v2 91.7、NAVHARD 41.2、5s 88.3；
- DS 仅比 LinkVLA 91.01 高 0.12；SR 仅比 BLUE 76.18 高 0.09；
- 无 code/weights；Stage III 32×A100；paper-only watchlist。

详见 `notes/ad_models/INTERACTVLA_NOTE.md`。

## 7di. 本轮新增：B2D map Town02/Town10HD + StopSign caveat

`test_b2d_map_town_variants.py` 已运行通过（Town02/Town10HD，CPU only）：

- Town02：68 items/88 lanes/24 TrafficLight；0.0.4 segments 421→348（−17.3%）、points 247,494→175,306（−29.2%）；
- Town10HD：88 items/168 lanes（keys -2/-1/1/2/4/5）；859→758（−11.8%）、414,884→357,313（−13.9%）；
- 三 town 都无 missing Center/Points/Topology；
- **Town10HD 有 3 个 StopSign triggers；B2D-Plan 会当 crosswalk**，语义上很可能错；
- 需 patch/实际 MapStore 验证；其他 towns 未抽样。

详见 `notes/ad_models/B2D_MAP_TOWN_VARIANTS.md`。

## 7dj. 本轮新增：StopSign 不是 Town10HD 特例

`test_b2d_map_town_variants.py` 已扩展并通过：

- 0.0.4 Town03：248 items/400 lanes；**38 TrafficLight + 20 StopSign**；1,895 segments/837,185 points；
- 0.0.4 Town07：228 items/280 lanes；**17 TrafficLight + 19 StopSign**；1,054 segments/429,974 points；
- Town03/07 都无 missing Center/Points/Topology；
- Town05 下载截断（13.3/18.4 MB，期望 25.7 MB），未采样；
- B2D-Plan 会把 Town03/07/10HD 的所有 StopSign 当 crosswalk；需 patch/实际 MapStore 验证。

详见 `notes/ad_models/B2D_MAP_TOWN_VARIANTS.md`。

## 7dk. 本轮新增：Town04/Town06 StopSign 扩展

`test_b2d_map_town_variants.py` 已扩展并通过：

- 0.0.4 Town04：242 items/463 lanes；**43 TrafficLight + 8 StopSign**；1,886 segments/2,017,612 points；
- 0.0.4 Town06：160 items/438 lanes；**19 TrafficLight + 1 StopSign**；1,907 segments/1,571,812 points；
- 两者无 missing Center/Points/Topology；
- 抽样 7 个 town 中 **5 个有 StopSign**（03:20、07:19、04:8、10HD:3、06:1）；
- Town01/02 只有 TrafficLight；Town05 仍截断未采样；
- B2D-Plan 的 StopSign→crosswalk 是普遍风险，需 patch/实际 MapStore 验证。

详见 `notes/ad_models/B2D_MAP_TOWN_VARIANTS.md`。

## 7dl. 本轮新增：Town05/Town15 StopSign 补齐

`test_b2d_map_town_variants.py` 已扩展并通过：

- 0.0.4 Town05：259 items/486 lanes；**54 TrafficLight + 33 StopSign**；2,219 segments/1,436,254 points；
- 0.0.4 Town15：549 items/744 lanes；**25 TrafficLight + 7 StopSign**；3,475 segments/3,260,005 points；
- 两者无 missing Center/Points/Topology；
- 抽样 9 个 town 中 **7 个有 StopSign**（03:20、04:8、05:33、06:1、07:19、10HD:3、15:7）；
- 只剩 Town11/12/13 未采样；
- B2D-Plan 的 StopSign→crosswalk 是普遍风险，需 patch/实际 MapStore 验证。

详见 `notes/ad_models/B2D_MAP_TOWN_VARIANTS.md`。

## 7dm. 本轮新增：B2D-Plan StopSign skip patch

`test_b2dplan_stopsign_patch.py` 已运行通过（静态/布尔，CPU only）：

- 原条件：`if single_lane['Type'] != 'TrafficLight':` -> StopSign 被当 crosswalk；
- patch：`if single_lane['Type'] not in ('TrafficLight', 'StopSign'):`；
- TrafficLight/StopSign 跳过；Crosswalk/其他非 traffic 类型仍建 `crs_info`；
- patch 文件 `repos/ad_models/bench2drive_plan/patches/stopsign_skip.patch`，未 apply 到上游；
- 只做静态/布尔校验，未跑 shapely/scipy MapStore；StopSign 位置信息被丢弃。

详见 `notes/ad_models/B2DPLAN_STOPSIGN_PATCH.md`。

## 7dn. 本轮新增：AgentMoT

`test_agentmot_contract.py` 已运行通过（arXiv HTML，CPU only）：

- arXiv 2611.30389；Agentic Mixture-of-Transformers（Qwen3-VL-2B agent + world + action experts）；Router 选 direct/VLA/WAM；
- B2D **v0.0.3 94.48/85.45**、**v0.0.4 92.33/82.73**；
- 输入 front RGB + LiDAR + optional rear RGB；输出 6 XY/3s + 20 route；
- 估计 209.25→103.57 ms/tick（−50.51%）在 RTX 5090，不含预处理/传输/CPU；
- 无公开 code/weights；v0.0.4 LEAD 95.59/87.28 更高；paper-only watchlist。

详见 `notes/ad_models/AGENTMOT_NOTE.md`。

## 7do. 本轮新增：AutoMoT

`test_automot_contract.py` 已运行通过（repo/HF/agent 源码，CPU only）：

- ICML 2026；B2D agent + 13.44 GB checkpoint + PDM-Lite training 已发布；
- 官方 B2D **87.34/70.00**；AgentMoT 表的 89.42/74.09 是 AutoMoT+，不同变体；
- 输入 **1× front RGB 1024×512 FOV110 + LiDAR** + IMU/GPS/SPEED，不是 fixed-rig 6V；
- HF 权重 Apache-2.0；GitHub release 无 root LICENSE；NuSync license 未声明；
- torch2.7.1+cu128/FA2.8.3/Python3.10/CARLA0.9.15；训练目标单 80GB GPU；
- 3090 推理/显存未测；不是 S7 drop-in，watchlist/reference。

详见 `notes/ad_models/AUTOMOT_NOTE.md`。

## 7dp. 本轮新增：BridgeDrive

`test_bridgedrive_contract.py` 已运行通过（repo/HF/config，CPU only）：

- ICLR 2026；code、train/eval、LEAD/DiffusionDrive/Fail2Drive 适配、m1/m2 checkpoint 已发布；
- B2D **PDM-Lite 87.99/74.99**、**LEAD 96.34±0.55/89.25±0.50**；
- LEAD 适配是 **3 相机 + LiDAR + 4 radar**，不是 fixed-rig 6V；
- 2×628,229,498 B checkpoint；HF total 1,256,470,052 B / 1.17 GiB；
- GitHub root LICENSE 缺失、HF 权重无 license card；上游 MIT 不自动覆盖；
- 220 routes 未 pin old/0.0.4；3090 推理/显存未测；watchlist/reference。

详见 `notes/ad_models/BRIDGEDRIVE_NOTE.md`。

## 7dq. 本轮补检：Fail2Drive 代码级/路线级（第 42/43 轮已引入）

`test_fail2drive_contract.py` 已运行通过（200 条 route XML + repo/HF，CPU only）：

- IROS 2026；**200 routes = 100 Base + 100 Generalization**；17 族、31 类型；全部 Town13；
- 每条 XML 1 条 route、2 keypoint；100/100 配对 town+waypoints 一致；200/200 有 weathers；
- 与 B2D 0.0.4 val：13 个 scenario type 交集、18 个 F2D-only；B2D 是 220 条/42 类型/17–68 waypoints；
- 施工相关 20 对/split；施工+障碍+封路 45 对/split；
- 定制 CARLA 0.9.15 simulator 12.78 GiB；HF 无 license card；repo MIT；
- plugin 分支支持已有 Bench2Drive/leaderboard；B2D-only agent 需处理 `get_metric_info()`；
- baseline 1V 1024×512 FOV110+LiDAR，不是 fixed-rig 6V；未跑 simulator/CARLA/GPU。

详见 `notes/ad_models/FAIL2DRIVE_NOTE.md`。

## 7dr. 本轮新增：WZPlanner / WorkZonePlan

`test_wzplanner_contract.py` 已运行通过（论文 PDF/HTML + 链接检查，CPU only）：

- arXiv 2609.19393，CMU；work-zone 专用；
- 149,478 synthetic + 5,178 real samples；76 场景 ×3 天气 = **228 条 B2D-format 路线**；211 条共同对比；
- BF++ 63.0/64.4 DS vs SimLingo 59.3、TF++ 26.1；BF++ SR 31.3/34.3 低于 SimLingo 37.4；
- 33.5/34.77M、9.6/11.3 ms、104.5/88.2 FPS（RTX 5070 Ti）；
- **code/dataset 链接 404**；1V 窄前视 25.3°×17.3°；228 条不是官方 B2D 220；watchlist。

详见 `notes/ad_models/WZPLANNER_NOTE.md`。

## 7ds. 本轮新增：MCL-VLA

`test_mclvla_contract.py` 已运行通过（论文 PDF + arXiv API，CPU only）：

- arXiv 2612.17896，Valeo.ai 等；FastVLM-0.5B、644M/150M、K=3 多假设；
- B2D **92.59/80.76**（论文称 image-only 最高）；F2D InDist 86.4/83.0/84.7、Gen **78.5/67.0/72.3**；
- 单前视 1024×512 FOV110，无 LiDAR；
- 1.58/1.64 s/tick（K=3 仅 +4%）；训练 8×H100；
- code/checkpoints **未发布**；不是 fixed-rig 6V、超 1s；watchlist。

详见 `notes/ad_models/MCLVLA_NOTE.md`。

## 7dt. 本轮新增：ActionTTT

`test_actionttt_contract.py` 已运行通过（论文 PDF，CPU only）：

- arXiv 2612.11112，Bosch Research/Tongji 等；几何约束 test-time training；
- 冻结 backbone + 单步 TTT head + DepthTTT/PointAhead；5 个 backbone；
- B2D 220 用 BridgeDrive backbone **97.07/89.6**；256.2 ms/frame（B300）；
- 高于 reproduced BridgeDrive 95.83/87.9、TFv6 95.70/87.4，但低于 privileged LEAD/PDM-Lite 的 SR；
- NAVSIM 94.8/94.2 PDMS；**无 code/weights**；watchlist。

详见 `notes/ad_models/ACTIONTTT_NOTE.md`。

## 7du. 本轮新增：UNIVERSE

`test_universe_contract.py` 已运行通过（repo/config/HF，CPU only）：

- NeurIPS 2026；单 mask-modulated DiT 视频-动作模型；
- code **Apache-2.0**；HF checkpoint **9.33 GiB** + Wan2.2 基座；
- B2D 是 **front-camera zero-shot 开环** L2 **1.33 m** / collision **1.19%**，不是闭环 DS/SR；
- 输入 480×832、5 history、2Hz、3 步采样；非 fixed-rig 6V；
- HF 权重无 license card；未下载权重；watchlist/reference。

详见 `notes/ad_models/UNIVERSE_NOTE.md`。

## 7dv. 本轮新增：FIVE-VLA

`test_fivevla_contract.py` 已运行通过（论文 PDF + repo/API，CPU only）：

- NeurIPS 2026；641M；FastViTHD 448×896→98 tokens；RAM 17M；
- B2D **90.95/77.27**（mean ability 78.75）；F2D InDist 86.0/83.7/84.8、Gen **77.5/67.0/71.9**；
- SR 77.27 高于 AlignDrive 73.18、SparseDriveV2 70.00；DS 90.95 比 LinkVLA 91.01 低 0.06；
- A100 29.96 fps、T4 FP16 14.2 fps、T4 BF16 3.89 fps；
- 单前视 448×896；非 fixed-rig 6V；checkpoint "Coming soon"；repo 无 LICENSE；
- 1V fallback 候选，未下载权重、未跑 CARLA/GPU。

详见 `notes/ad_models/FIVEVLA_NOTE.md`。

## 7dw. 本轮新增：Safe2Drive

`test_safe2drive_contract.py` 已运行通过（论文 PDF，CPU only）：

- arXiv 2606.00191，CMU/BITS；B2D-aligned safety benchmark；
- **100 场景 = 75 work-zone + 10 jaywalking + 15 occluded-VRU**；Town01–10；
- **SDS = DSsafe × Comfort**，加入 pre-crash braking、work-zone contact、lane-corridor、smoothness；
- LEAD 94.70/82.10 → **39.95/37.00**（SDS 11.85）；
- SimLingo 85.07/67.27 → **41.00/48.00**（SDS 15.27）；
- work-zone 碰撞 36%/45.33%；code/videos 未发布；不能与 B2D 0.0.4 直接横比。

详见 `notes/ad_models/SAFE2DRIVE_NOTE.md`。

## 7dx. 本轮新增：PACR

`test_pacr_contract.py` 已运行通过（repo/HF/loss 源码，CPU only）：

- arXiv 2612.03194，University of Macau/Afari；**Apache-2.0 code + 4.37GB weights**；
- `pacr_loss([...,P,2])`，P≥4，不含当前 pose，CPU/GPU；DiffAD 6 waypoints，weight 1.0；
- **Bench2Drive-PACR**：220 routes ×4 车 = **880 episodes/model**；micro/passenger/performance/van；5 天气，friction 1.00→0.35；
- 参考 **CARLA 0.9.15 / Python 3.8.20 / torch 2.4.1+cu118 / RTX 3090 24GB**；
- DiffAD Van **38.11/8.2 → 43.33/16.4**；Micro 68.09/38.6→70.36/42.3；PVR 最多↓56%；
- 不是官方单平台 B2D 220 排行榜；未下载权重、未跑 CARLA/GPU。

详见 `notes/ad_models/PACR_NOTE.md`。

## 7dy. 本轮新增：DRIFT

`test_drift_contract.py` 已运行通过（论文 PDF + repo/项目页，CPU only）：

- arXiv 2611.24719，TUM/BMW；**255M with LM / 120M without**；SmolLM2-135M + surrogate reasoning；
- B2D **97.03/89.39**（LM，RR=2）、**95.97/86.52**（无 LM）；比 LinkVLA +6.0 DS/+14.8 SR；
- Jetson AGX Orin 无 LM **35.07ms/28.52 FPS**；有 LM RR=1 172.03ms/5.81 FPS；
- 单前视；输出 path/waypoints/target speed；非 fixed-rig 6V；
- repo 只有 153-byte README，无 LICENSE/code/weights；1V fallback 首选候选，未跑 CARLA/GPU。

详见 `notes/ad_models/DRIFT_NOTE.md`。

## 7dz. 本轮新增：TD-SRFT

`test_tdsrft_contract.py` 已运行通过（论文 PDF，CPU only）：

- AAAI 2027；takeover-driven single-stage post-training + CODA；
- SimLingo **86.06/68.52 → 91.41/77.78**；TFv5 **79.04/67.58 → 85.01/68.98**；
- Longest6 v2 **29/65 → 36/76**；多轮 DS 86.06→89.94→90.80→91.21→91.41；
- 8×H20、**146.93 GPU-hours/轮**；多轮更高；
- **无 code/weights**；不是 6V 模型；S7 takeover 改进方法参考。

详见 `notes/ad_models/TDSRFT_NOTE.md`。

## 7ea. 本轮补检：PACR loss CPU smoke（S7 6×2）

`test_pacr_cpu_smoke.py` 已在 **CPU only** 跑通（vla-adapter env，torch 2.7.1+cu128，`CUDA_VISIBLE_DEVICES=""`）：

- S7 风格 `[1,6,2]` straight **loss=0.0**；6×2/0.5s 契约兼容；
- aggressive turn：passenger/dry 0.0；**van/snow 0.15651825**、grad abs sum **5.41398**；
- batch/time `[2,3,6,2]→[2,3]`；P=4/6/30、float32/float64 finite；
- 4 vehicles ×3 roads finite；P<4、last dim≠2、int dtype、dt=0 抛 `ValueError`；
- 只证明 shape/grad/数值 smoke；真实 S7 轨迹/车辆参数/训练/闭环未验证；
- 未占 GPU、未跑 CARLA。

详见 `notes/ad_models/PACR_CPU_SMOKE.md`。

## 7eb. 本轮新增：Longest6 v2

`test_longest6_contract.py` 已运行通过（36 split XML + combined XML，CPU only）：

- `carla_garage` `leaderboard_2`；**36 routes，Town01–06 各 6 条**；
- 14–75 waypoints，median 41；长度 **0.686–2.842 km，median 1.556 km，total 55.618 km**；
- split 36/36 有 `<weathers>`、`<position>`、`<scenarios>`；
- **combined `longest6.xml` 是旧 schema**（直接 `<waypoint>`、单数 `<weather>`、无 scenarios）；parser 读 `<position>`；必须用 split 文件；
- split 实测 6 种 scenario type，README 说 7；
- 与 B2D 0.0.4 val 比：36 vs 220、55.618 vs 24.061 km、median 1556 vs 129 m；长程补充；
- 训练 Town01–06 允许，非 held-out；MIT code；route data 来自 Leaderboard 1.0。

详见 `notes/ad_models/LONGEST6_NOTE.md`。

## 7ec. 本轮新增：Patronus

`test_patronus_contract.py` 已运行通过（论文 PDF，CPU only）：

- arXiv 2611.38400，Texas A&M；hybrid neuro-symbolic；
- **TONY** 确定性 20Hz planner/safety + **JARVIS** 异步 **Alpamayo 1.5 10B**；
- 10B **4-bit NF4 ~7.6GB**，与 CARLA 共用 RTX 5080 16GB；
- JARVIS **8.4–24.0s/call，median 10.9s**；6.4s horizon；
- CARLA Town01 audit **36 episodes/39,207 ticks/32.7min/RTF 0.49**；
- 4 collision episodes；MAINTAIN 90.8%；8 escalations/3 executed；veto 0；
- ground-truth 单 town、无 Bench2Drive DS/SR、无 code/weights；
- 架构参考，不是可部署模型；未跑 CARLA/GPU。

详见 `notes/ad_models/PATRONUS_NOTE.md`。

## 7ed. 本轮新增：AnchorVLA

`test_anchorvla_contract.py` 已运行通过（论文 PDF，CPU only）：

- arXiv 2607.03182v2，Tsinghua/Southeast/Meituan/Dongfeng；
- InternVL2-1B；DAAR K=100 anchors / M=6；DARF 2 Euler steps；
- B2D **89.92/77.28**；efficiency 251.14 / comfort 28.94；
- latency **74 ms**（Table 6）；SimLingo 38ms、SimLingo-AR 361ms；
- 输出 **20 direction + 10 velocity** waypoints，不是 6×2；
- 单前视，不是 fixed-rig 6V；无 code/weights；未跑 CARLA/GPU。

详见 `notes/ad_models/ANCHORVLA_NOTE.md`。

## 7ee. 本轮新增：SteerVLA / Bench2Drive-LongTail

`test_steervla_contract.py` 已运行通过（论文 PDF，CPU only）：

- arXiv 2602.08440v2，Stanford/UC Berkeley；
- hierarchical **InternVL2-1B VLM → language → InternVL2-1B VLA**；
- B2D **90.71/73.64** vs SimLingo 85.94/66.82（+4.77）；
- **Bench2Drive-LongTail 11 类/80 路由：91.91 vs 83.87（+8.04）**；
- Construction Zone **96.50 vs 62.66**；Traffic Accident 86.33 vs 68.91；Blocked Intersection 100 vs 76.86；
- latency **2.51s L40**，论文同时称 20Hz；high/low 拆分未写清；
- 单前视、非 6V；**无 code/weights**；未跑 CARLA/GPU。

详见 `notes/ad_models/STEERVLA_NOTE.md`。

## 7ef. 本轮新增：SWIFT

`test_swift_contract.py` 已运行通过（论文 PDF/HTML，CPU only）：

- arXiv 2611.23813，Hello Robotaxi/Zhejiang/Tongji；
- 双 GPU 异步：2B Video DiT 后台 + 0.3B Action DiT 前台 + freshness carrier + 5.2M scorer；
- B2D **6 cameras 288×512**：**80.30/56.36**，前景 **109.9ms**；
- NAVSIM 94.2 PDMS at 198.4ms；Waymo hidden 8.0050 RFS；nuScenes 0.54m/0.03%；
- 2× H20；6V 非 fixed-rig；无 code/weights；未跑 CARLA/GPU。

详见 `notes/ad_models/SWIFT_NOTE.md`。

## 7eg. 本轮补检：PACR vehicle/sensor profile

`test_pacr_sensor_profile.py` 已运行通过（YAML/Python/rig JSON，CPU only）：

- 4 profiles：passenger `sensors:{}`（保持 agent 原生）；micro/performance/van 各 6 cameras + IMU/GPS；
- 非 passenger profile 无 LiDAR/radar；
- `remap_sensor()` 只替换已知 sensor id 的 x/y/z；S7 的 LiDAR/5 radar 不在 mounts，保留 MKZ 位置并 warning；
- challenge 限制：QUALIFIER 4 cam/1 LiDAR/2 radar；SENSORS 8 cam/2 LiDAR/4 radar；S7 5 radar 超限；
- `MAX_ALLOWED_RADIUS_SENSOR` 100.0（SAVE_PATH）或 3.0；S7 全部 <3；van CAM_FRONT radius ≈3.75；
- weather friction 0/30/60/100 → 1.00/0.75/0.55/0.35；
- 未跑 CARLA/GPU。

详见 `notes/ad_models/PACR_SENSOR_PROFILE.md`。

## 7eh. 本轮补检：Longest6 parser 实际解析

`test_longest6_parser.py` 已运行通过（真实 `carla_garage` RouteParser + CARLA stub，CPU only）：

- 36/36 `longest6_split` 文件解析成功；合计 **1466 keypoints / 429 scenarios**；
- 每文件 keypoints/scenarios 数与 XML 一致，weather 非空；
- combined `longest6.xml` 抛 `AttributeError: 'NoneType' object has no attribute 'iter'`；
- 原因：combined 是旧 schema，无 `<waypoints>/<scenarios>`；
- 未跑 CARLA/GPU；stub 只验证解析逻辑。

详见 `notes/ad_models/LONGEST6_PARSER.md`。

## 7ei. 本轮补检：PACR evaluator sensor validation

`test_pacr_evaluator_validation.py` 已运行通过（源码路径检查，CPU only）：

- `tools/evaluate.py` → `b2d_pacr.queue` → `runner.py` → `leaderboard_evaluator.py`；
- runner 不传 `--track`；evaluator 默认 `SENSORS`；DiffAD `track=Track.SENSORS`；
- evaluator 调用 `validate_sensor_configuration()`；
- SENSORS 上限 camera 8/LiDAR 2/**radar 4**；MAP 也用 SENSORS_LIMITS；
- S7 6V+1L+5R → 5 radar > 4 → `SensorConfigurationInvalid`；
- 本地 `tools/evaluate.py` 不绕过验证；需先去/并一个 radar；未跑 CARLA/GPU。

详见 `notes/ad_models/PACR_EVALUATOR_VALIDATION.md`。

## 7ej. 本轮补检：B2D 0.0.4 + Fail2Drive parser

`test_b2d_f2d_parser.py` 已运行通过（真实 `carla_garage` RouteParser + CARLA stub，CPU only）：

- B2D 0.0.4 val：**220/220** 解析；keypoints 17–68、total 10,258；scenario configs 220；12 towns；
- F2D：**200/200** 解析；每条 2 keypoints；scenario 数 **0:31 / 1:159 / 2:10**；entries **179**；types 31；weathers 200/200；
- **31 条 Base `<scenarios/>` 为空**（FullyBlocked/OppositeConstruction/PassableObstacles/PedestriansOnRoad/RightConstruction/Wall 各 5 + PedestrianCrowd 1），Gen 才添加 scenario；
- 10 条双 scenario：Base_Animals 6、Gen_PedestrianCrowd 4；
- 未跑 CARLA/GPU；stub 只验证 route config 解析。

详见 `notes/ad_models/B2D_F2D_PARSER.md`。

## 7ek. 本轮补检：S7 sensor limits 跨评测器

`test_s7_sensor_limits_cross_eval.py` 已运行通过（wrapper 源码扫描，CPU only）：

- 本地 Leaderboard/B2D/PACR wrappers SENSORS 上限 camera 8/LiDAR 2/**radar 4**；QUALIFIER 4/1/2；
- InterFuser camera 10/LiDAR 1/**radar 2**；
- S7 fixed-rig 6 cameras + 1 LiDAR + **5 radar**：camera/LiDAR 通过，**5 radar 超过所有主要 wrapper 的 4**；
- 这不是 PACR 特例；官方评测前需把暴露 radar 降到 ≤4；6V/1LiDAR 不用减；
- 未跑 CARLA/GPU。

详见 `notes/ad_models/S7_SENSOR_LIMITS_CROSS_EVAL.md`。

## 7el. 本轮新增：SV-WAM

`test_svwam_contract.py` 已运行通过（论文 PDF/项目页，CPU only）：

- arXiv 2609.03602v3，CAS/Changan 等；6V surround-view world-action；
- future video 仅训练监督，推理 action-only；action-centered causal mask；
- Wan2.2-TI2V-5B VAE + 30-block DiT；drivable-area regularizer；
- 6 cameras 448×224、4-frame history，无 LiDAR；非 fixed-rig；
- NAVSIMv2 **EPDMS 91.0 C×6 / 90.5 C×3 / 89.3 C×1**；**342 ms H20**；
- nuScenes zero-shot 0.89m/0.16%；无 code/weights、无 CARLA/B2D；watchlist。

详见 `notes/ad_models/SVWAM_NOTE.md`。

## 7em. 本轮新增：SimWAM

`test_simwam_contract.py` 已运行通过（GitHub commit `1433ee7` 源码/config snapshot + 论文 PDF，CPU only）：

- arXiv 2608.07468v5，HUST/东风；单前视 `cam_f0` 384×672 + 8-dim proprio（velocity/acceleration/4-dim command one-hot）+ 预计算 T5 prompt cache；无 LiDAR；
- Wan2.2-TI2V-5B video expert（hidden 3072/30L）+ action DiT（hidden 1024/30L，1.02B），总 **6B**；isolated mask；future video 只做训练监督；
- **代码级发现**：`infer_action()` 不生成未来视频，但仍做 VAE 编码 + `video_expert.pre_dit()` + video K/V prefill，再 action denoise；仍需加载 ~6B；
- 输出 **8×3 `[x,y,heading]` @2Hz，4s**；前 6 点 = 3s @0.5s，对齐 S7 `6×2 @0.5s` 时间轴；需反归一化/去 heading/核横向符号；
- NAVSIM navtest **PDMS 91.9**（IL 90.3 + hard-subset FlowGRPO RL 91.9）、FVD 36.3；NAVSIM-v2 90.2/37.6；WOD-E2E val/test RFS 7.99/8.29、7.77/7.84；PhysicalAI-AV 6B ADE@3s 0.40/FDE@3s 1.08；nuScenes zero-shot 0.96m/0.05%；
- 单 A100 384×672 **518 ms/10 steps**（5 步 297ms、20 步 968ms、1 步 115ms/PDMS 68.9）；约 S7 100ms 预算的 5.2×；3090/8GB 未测；
- **license 矛盾**：LICENSE 文件 MIT vs README badge Apache-2.0 vs GitHub API NOASSERTION；HF 权重未下载、license/size/hash 未核；
- 非 fixed-rig 6V、无 CARLA/B2D；只进 S7 架构/RL 参考 watchlist。

详见 `notes/ad_models/SIMWAM_NOTE.md`。

## 7en. 本轮新增：PerlAD + DriveVLA-W0

`test_perlad_contract.py` 与 `test_drivevlaw0_contract.py` 已运行通过（CPU only）：

- **PerlAD**（IEEE RA-L 2026，arXiv 2603.14908v1，CC BY 4.0 论文）：
  - 6 相机 SparseDrive 系感知（ResNet-50，Na=900/Nm=100）；向量空间伪仿真 RL（无渲染），ego 自行车+双 PID，ego-plan 条件 GRU PWM 反应 agent（Kpred=6，2Hz/3s→10Hz/2s）；
  - 解耦规划：横向 IL 8 模态×6 点@2m，纵向 RL 13 个离散速度档≤12m/s（G=32 组标准化 REINFORCE，gamma=0.9）；8×H20 训练；
  - **B2D 220 DS 78.70 / SR 57.27**（官方 220 协议；版本未 pin 0.0.3/0.0.4）；DOS 平均 **86.83**；PWM 反事实碰撞 70/200 vs 147/200；
  - **未找到公开 code/weights**（GitHub 搜索 0；论文无 code 链接）；训练方法参考，无 work-zone/S5 评测。
- **DriveVLA-W0**（ICLR 2026，arXiv 2510.12796v2，CC BY 4.0 论文；GitHub commit `a55766ce`）：
  - 世界模型 dense 监督：Emu3 8B+AR WM（VQ）或 Qwen2.5-VL 7B+latent diffusion WM（ViT）；500M MoE action expert（query/AR/flow）；推理不生成未来图像；
  - 单前视 256×144；config `frames=1`、`action_frames=8`、`action_dim=3`、`pre_action_frames=3`；q01/q99 3 维 norm stats；需外部 pkl/tokenizer；
  - **NAVSIM v1 PDMS 88.4（query）/90.2（anchor）/93.0（AR best-of-6）/87.2（flow）**；NAVSIM v2 EPDMS **86.1**；H200 query MoE **74.3ms**（117.8ms 基线的 63.1%），flow ~145ms；
  - **代码部分发布**（README: only reviewed part）；**根 LICENSE 缺失**（API license null），嵌入 Emu3/Qwen2.5-VL/transformers/NAVSIM 为 Apache-2.0；`reference/Emu3` 已 vendored；无 `train/` 目录；quick-start 8 GPU torchrun + 内部 `/mnt` 路径；README 仅列 flow 87.2 checkpoint，HF 权重未核；
  - 非 fixed-rig 6V、无 CARLA/B2D；架构/训练参考。

详见 `notes/ad_models/PERLAD_NOTE.md`、`notes/ad_models/DRIVEVLAW0_NOTE.md`。

## 7eo. 本轮新增：DOS 遮挡基准 + DriveVA

`test_dos_benchmark.py` 与 `test_driveva_contract.py` 已运行通过（CPU only）：

- **DOS（Drive in Occlusion Sim / ReasonNet CVPR 2023，arXiv 2305.10507，repo Apache-2.0 commit `59ffe335`）**：
  - 4 XML ×25 routes ×2 keypoints = **100 routes / 200 keypoints**，全 Town05；4 JSON 类型 `DOS_01`..`DOS_04` 各 25 event configs = **100**；
  - 场景映射：DOS_01 Parked Cars→CuttingInStationaryObject；DOS_02 Sudden Brake→CuttingInActiveObject；DOS_03 Left Turn→OccludedLeftCrossingJunction；DOS_04 Red Light→OccludedCrossingJunction；
  - 旧 DOS RouteParser 在 CARLA stub 下 **100/100** 可读；**新 carla_garage 0.9.15 RouteParser 对旧 XML 报 AttributeError**（旧 XML 无 `<waypoints>/<scenarios>`，scenario 在 sidecar JSON）；需转换/桥接；
  - CARLA 版本引用矛盾：README 0.9.10.1 / CARLA_VER 0.9.9 / run_evaluation.sh py3.7 0.9.10 egg；
  - 旧 sensor limits：camera.rgb 10 / LiDAR 1 / **radar 2**；S7 6 cam+1 LiDAR 通过，**5 radar 超限**；仅 held-out 遮挡候选，需 0.9.15/py3.8+ 移植与 radar≤2 或 custom wrapper。
- **DriveVA（ECCV 2026，arXiv 2604.04198v2，repo Apache-2.0 commit `a6e6b225`）**：
  - Wan2.2-TI2V-5B + 统一 DiT decoder 联合预测未来视频 latent + 轨迹 token（3D x,y,yaw）；单前视 832×480；论文 setup 4 history + 8 future @2FPS、2 sampling steps；eval configs 默认 5 history、NAVSIM 10/B2D 8 future、3 steps；
  - 结果：NAVSIM v1 **PDMS 90.9**（无 LiDAR）；nuScenes zero-shot **0.84m / 0.06%**；
  - **B2D 口径纠正**：论文/README 的 B2D zero-shot 是**开环 planning L2/碰撞**（avg L2 1.33m / collision 1.79%），代码 `b2d_planning_metrics.py` 只输出 `plan_L2_*`/`plan_obj_box_col_*`，读取 ORION `b2d_infos_val.pkl`；**不是 CARLA 闭环 220-route DS/SR**；
  - **license 冲突**：paper CC BY-NC-ND 4.0 vs repo LICENSE Apache-2.0；repo 亦含 UNIVERSE（已单独调研）；HF 权重未下载/未核；单前视 5B、非 6V、无 CARLA 闭环；watchlist。

详见 `notes/ad_models/DOS_BENCHMARK.md`、`notes/ad_models/DRIVEVA_NOTE.md`。

## 7ep. 本轮新增：ExploreVLA

`test_explorevla_contract.py` 已运行通过（GitHub commit `8b35212` snapshot + 论文 PDF/abs，CPU only）：

- **ExploreVLA**（ECCV 2026，arXiv 2604.02714v2；repo MIT commit `8b35212`；paper arXiv nonexclusive；HF 权重未核）：
  - 基于 **Show-o**（Phi-1.5 + MAGVIT-v2；vocab 58498/codebook 8192）；输入**单前视 2 帧 256×448**（当前+0.5s 前），8 维 ego_status（vel2+acc2+command one-hot4）；无 LiDAR/多视图；
  - **未来 RGB+深度 token 生成**做 dense 世界模型监督（深度来自 Metric3D-ViT-Giant2）；Stage 1 10 epochs 图像预训练 + 15 epochs 联合 SFT；Stage 2 **GRPO LoRA r=32**（G=8/KL β=0.01/clip 0.1），奖励 `PDMS + λ·entropy_bonus` 且仅 `PDMS>δ` 时给 bonus（δ=0.9, λ=0.5）；4×H200；
  - **NAVSIM v1 PDMS 90.4（single）/ 93.7（best-of-N N=6）**；NAVSIM v2 **EPDMS 88.8**；Stage1 消融 88.5；nuScenes Stage1 开环 ST-P3 L2 0.44m/碰撞 0.10%；HUGSIM zero-shot HD-Score KITTI-360 0.105/Waymo 0.360/nuScenes 0.517/PandaSet 0.821；
  - **关键限制**：README **只发布 Stage 1 SFT checkpoint**（对应 PDMS 88.5）；93.7 需 Stage 2 GRPO + best-of-6，Stage2 权重未发布；
  - **代码级发现**：`vla_e2e.py` 用 HUGSIM `obs_pipe`/`plan_pipe` FIFO+pickle，`obs['rgb']` 3 相机只有 `CAM_FRONT` 进模型；`navsim_gen` 轨迹后仍循环 `Tp=2` 生成未来帧 token，随后 `vq_model.decode_code` 解码预测 RGB/depth 图，**不是 action-only**；输出 `(8,2)` waypoints 经 x/y 交换；`vla_e2e.sh` 用 `accelerate launch` + `conda activate showo`；
  - 非 fixed-rig 6V、HUGSIM 3DGS 不是 CARLA/B2D、无 work-zone/S5 评测；watchlist/架构与 RL 探索参考。

详见 `notes/ad_models/EXPLOREVLA_NOTE.md`。

## 7eq. 本轮新增：HUGSIM 环境 + SGDrive

`test_hugsim_contract.py` 与 `test_sgdrive_contract.py` 已运行通过（CPU only）：

- **HUGSIM**（arXiv 2412.01718v1；repo MIT commit `62c690d`；paper arXiv nonexclusive）：
  - **3DGS 闭环 Gymnasium 模拟器 `hugsim_env/HUGSim-v0`，非 CARLA**（snapshot 无 CARLA import）；
  - 6 相机 `CAM_FRONT/FRONT_LEFT/FRONT_RIGHT/BACK/BACK_LEFT/BACK_RIGHT`，800×450；nuScenes 配置前视 FOV 65.12°、后 90.22°、侧 64.9–65.2°（S7 fixed-rig 前 64.56°、后 89.34°；很接近但内外参不同）；
  - observation 仅 `rgb`/`semantic`/`depth`（**无 LiDAR/radar**）；action `steer_rate`+`acc`（dt=0.25s，4Hz）；info 含 ego/command/boxes/collision/rc；
  - `closed_loop.py` FIFO `obs_pipe`/`plan_pipe` pickle `(obs, info)`↔`plan_traj`，`traj2control` iLQR，max 400 steps；CLI 仅 `uniad/vad/ltf`；HD-Score=mean PDMS×route_completion；
  - pixi Python3.11.10/torch2.4.1+cu118/gymnasium1.1.1；CUDA 源码编译 gsplat/pytorch3d/tiny-cudann/simple-knn/apex；3DGS scenes/3DRealCar 车辆资产在 HF（部分竞赛私密），configs 默认 `/nas` 内部路径；仅 5 个 nuScenes benchmark 样例；无 work-zone/S5；非 CARLA 视觉闭环候选/暂不投入。
- **SGDrive**（CVPR 2026，arXiv 2601.05640v2；repo MIT commit `d25cdce`；paper arXiv nonexclusive；HF 权重未核）：
  - InternVL3-2B（300M InternViT + Qwen2.5）+ scene-agent-goal 5 个层级 world 子查询 + block-wise attention + DiT diffusion planner（action_dim 3/horizon 8/DDIM）；
  - 实际输入 **4 帧历史 `cam_f0` 前视图**（`cameras[i].cam_f0.image` i=0..3），InternVL 448 dynamic preprocess max_num=4/bf16；history 4 poses + 8 维 status（command one-hot4 + vel2 + acc2）；输出 **8×3 @0.5s 4s**；
  - **`cam_type='single'` 参数在 `SGDriveAgent` 中仅签名出现 1 次，未存储/未使用**；实际 feature builder 固定 4 帧 `cam_f0`；
  - **NAVSIM v1 PDMS 85.5/87.4 IL/91.1 RL、v2 EPDMS 86.2、navhard_two_stage 27.1**；Stage1 3.1M QA+85k 轨迹 QA；Stage2 DiT 220 epochs；论文 32×H20；
  - eval 需独立 `VLM_PATH` + `CHECKPOINT` 且 `cache_hidden_state=True`，docs 警告 hidden-state cache **1–2 TB 磁盘**；HF 权重链接存在但 README/docs 有 "(coming soon)" 矛盾；仅 NAVSIM、无 CARLA/B2D；watchlist。

详见 `notes/ad_models/HUGSIM_ENV_NOTE.md`、`notes/ad_models/SGDRIVE_NOTE.md`。

## 7er. 本轮新增：WorldRFT

`test_worldrft_contract.py` 已运行通过（读论文 PDF/abs + GitHub repo snapshot，CPU only）：

- **WorldRFT**（AAAI 2026，arXiv 2512.19133v1，paper arXiv nonexclusive；repo `pengxuanyang/WorldRFT` Apache-2.0 commit `e59a4b99`）：
  - **代码未实际发布**：repo 仅 LICENSE + 150 字节占位 `readme.md`（"unable to organize the code in time... uploaded soon"），**0 个 Python 文件、无 config/权重**；不可复现/不可部署；
  - 方法：冻结 **VGGT** 3D geometry tokens + ResNet SWE + Grounded-SAM 伪语义；层级规划 **target region(Laplace)/spatial path/temporal trajectory** 查询 + **K=3 local-aware iterative refinement**（相机投影 + deformable conv）；**GRPO** 轨迹高斯化 + 碰撞 reward -1/0（G=10，KL0.1/ref0.12/entropy0.1，lr3e-6）；
  - 输入/输出：NAVSIM 输入 **front/front-left/front-right 3 路前视拼接 256×1024**（ResNet-34，非 fixed-rig 6V），spatial path 50 点@2m，temporal 8 点@0.5s（4s）；nuScenes 6 路 surround 360×640（ResNet-50 + VGGT 294×518），3s 6 点；无 LiDAR；
  - **结果**：NAVSIM camera-only **PDMS 87.0（IL）/ 87.8（RFT）**（NC97.8/DAC96.8/TTC94.0/Comf100/EP81.7）；nuScenes +RFT avg L2 0.48m/collision **0.05%**（含 ego status 0.33m/0.04%，相对 LAW 0.30% 降约 83%）；
  - 训练：NAVSIM IL 100 epochs + GRPO 10 epochs，**8×RTX 3090** batch64（比 32×H20 更接近现有硬件，但仍多卡）；无 CARLA/B2D/work-zone；watchlist/训练参考。

详见 `notes/ad_models/WORLDRFT_NOTE.md`。

## 7es. 本轮新增：ReasonPlan

`test_reasonplan_contract.py` 已运行通过（读论文 PDF/abs + GitHub repo snapshot，CPU only）：

- **ReasonPlan**（CoRL 2025，arXiv 2505.20024v2；repo `Liuxueyi/ReasonPlan` commit `62cd39a8`）：
  - **授权/权重**：repo **无 LICENSE 文件**（GitHub API license null；仅 pyproject classifier Apache，继承 LLaVA）；**无 ReasonPlan checkpoint**（eval 用本地 `/path/to/your/ckpt/checkpoint-12710`，闭环 `TEAM_CONFIG=/path/to/your/checkpoint`）；base `lmms-lab/llava-next-interleave-qwen-0.5b` + `google/siglip-so400m-patch14-384`；PDR 数据 HF `LiuxyIA/ReasonPlan_PDR`（203,353 train + 11,047 test）；
  - **方法**：SigLIP-SO400M + Qwen-0.5B；**NSP** 自监督未来视觉 embedding MSE + **DeCoT** 文本决策推理链；两阶段 1+3 epochs、论文 8×L20 batch16；脚本默认 4 本地 GPU/batch2/ZeRO-3、`model_max_length 32768`；
  - **结果**：B2D 220 闭环 **DS 64.01 / SR 34.55%**、Effi 180.64/Comfort 25.63/ability mean 36.66%、open-loop avg L2 0.61（MomAD 47.91/18.11）；DOS zero-shot **avg 78.02**（67.77/91.65/80.57/77.85，与 PerlAD 表一致）；
  - **代码级发现**：论文/训练 6 路 1600×900 AnyRes 10×384×384，但 **online `team_code/dataset_utils.py` 仅用 `CAM_FRONT` 单图**（prompt 单图、无 map/perception/navi token）；agent sensors 6 相机 FOV70/110（back 110）+IMU/GNSS/speedometer+B2D bev 1024×1024、无 LiDAR sensor，但硬编码 B2D `lidar2img/lidar2cam/lidar2ego`；文本生成 `max_new_tokens=1024, do_sample=False`，解析 `"planning trajectory should be:"` 后 `ast.literal_eval`、取 `planning_traj[:6]`，失败回退零轨迹；PID 输出 steer[-1,1]/throttle[0,0.75]/brake[0,1]；prompt/constants 8s/16 点 vs 代码 6 点不一致；
  - **env patch**：README 要求改安装的 `transformers/models/qwen2/modeling_qwen2.py` 第 1210 行 `hidden_states = outputs.hidden_states` → `hidden_states = hidden_states`；py3.8/torch2.3.0+cu118/flash_attn2.5.8 cu118 cp38；
  - 非 fixed-rig 6V 直接候选、无 CARLA 本地、无 work-zone/S5；只进闭环 MLLM/推理数据 watchlist。

详见 `notes/ad_models/REASONPLAN_NOTE.md`。

## 7et. 本轮新增：DriveLaW

`test_drivelaw_contract.py` 已运行通过（读论文 PDF/abs + GitHub snapshot，CPU only）：

- **DriveLaW**（CVPR 2026，arXiv 2512.23421v3；repo `xiaomi-research/drivelaw` 根 Apache-2.0 commit `243e0e41`）：
  - 方法：**2B LTX-Video DiT**（28 self/cross blocks hidden 2048 + VAE + noise reinjection）+ **133M diffusion planner**；video latent 直接注入 planner；三阶段训练（8Hz nuScenes+NuPlan 两阶段视频预训练 740×352×121→1280×704×25，各30k iters batch4 lr1e-5；轨迹微调 44k steps batch192 lr3e-5）；
  - 输入/输出：eval config `view_mode: front` **单前视 768×1344**；`forward_test` assert `T_cond==4`；ego history[:4]+vel+acc+driving_command；输出 `action_chunk=8/action_dim=3`（8×3 x,y,heading）`denorm_odo`；`TrajectorySampling` 4s@0.5s；代码另有 surround6 mosaic 256×3072 选项但非 paper eval；
  - **结果**：NAVSIM v1 **PDMS 89.1**（NC99.0/DAC97.1/TTC96.7/Comf100/EP81.3，无 RL）；nuScenes 视频 **FID 4.6/FVD 81.3**（Epona 7.5/82.8）；nuScenes 开环 **L2 1.15m/碰撞 0.24%**；video-pretrain scaling 0→76k→3.8M→7.6M：85.9→87.0→87.8→89.1；H20 1024×512 ~2.0B Traj **0.71s**/Frame **0.21s**；4090 30steps 1280×704 0.39s/frame；
  - **代码级发现**：`pipe.infer` 硬编码 **`num_inference_steps=10`**、**`num_frames=18`**、`return_video=False`、`output_type="latent"`，算出的 `num_steps` 未用；config `num_inference_step=5`；论文 30 video steps+5 planner steps → 三处不一致；`VideoDriveAgent.forward_train` **raise NotImplementedError**；eval/training/caching 脚本占位 `/path/to/...` + torchrun；
  - **许可/权重**：根 LICENSE Apache-2.0，但 `DriveLaW-Act/setup.py` classifier **“Free for non-commercial use”** 与 `license="apache-2.0"` 矛盾；HF `tz2026/DriveLaW` 权重声称已发布但未下载/未核；base LTX-Video-0.9.5；
  - 单前视非 fixed-rig 6V、推理重（H20 0.71s/0.21s，仍跑视频 latent 去噪）、无 CARLA/B2D/work-zone；watchlist/架构参考。

详见 `notes/ad_models/DRIVELAW_NOTE.md`。

## 7eu. 本轮新增：ReWorld

`test_reworld_contract.py` 已运行通过（读论文 PDF/abs + GitHub snapshot，CPU only）：

- **ReWorld**（arXiv 2606.27504v2，v1 2026-06-25/v2 2026-08-24；稿件页眉 **submitted to IEEE TPAMI 非录用**；华中科技大学/小米 EV；repo `xiaomi-research/reworld` 根 Apache-2.0 commit `7dfacf35`，14,146 KB/26 stars）：
  - 方法：在 DriveLaW 的 **2B Video DiT + 133M Action DiT** 链式 WAM 上加三阶段表征课程：① Stage1 block 8 未来流辅助监督 + self-guidance `v_w=v_i+γ(v_f−v_i)`（γ=1.4；代码按 Internal Guidance per-block velocity heads）；② Stage2 冻结 Video DiT，Action DiT layer12 post-cross-attention 状态与 stopgrad attention-weighted video readout 做 cosine 对齐（λ=0.05）；③ Stage3 联合微调两分支 + BeyondDrive 难负样本 RDE（PDM 分数<0.6 中离 expert 最近，delta 轨迹 L1 repulsive，λRDE=0.04，不保留 L_align）；无外部 encoder/teacher，论文称 +0.3% per-step Video DiT 成本；
  - 输入/输出：eval config `view_mode: front` **单前视 768×1344**；`forward_test` assert `T_cond==4`；ego history[:4]+vel+acc+driving_command；输出 8×3@0.5s 4s，`denorm_odo` 常数 66.74/42/3.53 偏移 -1.57/-19.68/-1.67；surround6 mosaic 256×3072 仅为代码选项；无 LiDAR；
  - **结果**：NAVSIM Navtest **PDMS 90.4**（NC99.1/DAC98.2/TTC97.7/Comf99.8/EP82.0，无 RL/test-time scoring；DriveLaW 89.1）；nuScenes **FID 4.4/FVD 61.9**（DriveLaW 4.6/81.3）；UCF-101 冻结线性探针 **80.2%**（DriveLaW 68.3%）；统一 120k from-scratch FVD **270.4** vs Vanilla 304.1、训练成本 1.003×；消融 align-only 89.5/RDE-only 89.8/full 90.4，γ1.0 78.9→γ1.4 61.9；
  - **代码级发现**：eval agent 仍硬编码 **`num_inference_steps=10`**、**`num_frames=18`**，config `num_inference_step=5`，论文 **30 video+5 action**；`fast_wam_inference/strict` 开关默认 false；`return_video=False` 时 pipeline 仅 step0 跑 video forward 并缓存 `video_states_buffer`；`forward_train` 仍 NotImplementedError；
  - **训练配置差异**：repo 示例 Stage1 60k/batch1/lr1e-4、Stage2/3 50k/batch1/lr3e-5 vs 论文 20k/global batch64、6k/batch128、10k/batch160，repo 未调和；
  - **许可/权重**：根 LICENSE Apache-2.0，但 setup.py classifier **“Free for non-commercial use”** 与 `license="apache-2.0"` 矛盾；HF `tz2026/ReWorld` README 称 2026-08-25 发布，**HF API 超时未核/未下载**；论文无 runtime/GPU 数据；非 fixed-rig 6V/无 CARLA/B2D/work-zone；watchlist/训练方法参考。

详见 `notes/ad_models/REWORLD_NOTE.md`。

## 7ev. 本轮新增：TakeAD

`test_takead_contract.py` 已运行通过（读 paper snapshot/FACTS，CPU only）：

- **TakeAD**（IEEE RA-L 2026 Vol.11 Issue 2 pp.1738-1745，accepted 2025-11-24/online 2025-12-12；arXiv 2512.17370v2；CASIA/国科大、北科大、长安汽车；**无公开 code/weights**，GitHub repo 搜索 0）：
  - 策略：VAD-style ResNet-50 **6 路环视 768×1280**（感知 60m×30m）+ 多模态轨迹分支（k-means 轨迹词表 **k=4096**，6 类导航命令）+ 多模态 reactive control 分支（离散 throttle 5/brake 2/steer 9）；集成 throttle/steer 平均、brake max；评测安全蠕行（无前车且静止 2.5s→throttle 0.7 持续 1s）；
  - 接管数据采集：CARLA Leaderboard v2 训练路线选平均 DS<60 场景；**PDM-Lite 特权专家 shadow mode**；碰撞风险或 |steer差|>0.2 触发接管，固定 2s，记录传感器与专家/模型控制，人工/日志清洗；与 B2D 测试路线分开；
  - 后优化：多轮 **DAgger（KL，1 epoch lr5e-5）+ SimPO/DPO（expert 接管动作 preferred vs 策略 argmax；β=0.1/γ=0.1，10 epochs lr1e-6）**；6×A800 total batch48，每轮~18h（DAgger 15h+DPO 3h）；5 轮接管样本 8596/6106/5799/6395/6078；预训练 B2D-base（Think2Drive）2×A800 batch8，perception/trajectory/control 8/3/3 epochs；
  - **结果**：B2D 220 闭环 **DS 71.39/SR 40.83%**（无后优化 61.82/25.35；DriveAdapter 64.22/33.08、UniAD 45.81/16.36、VAD 42.35/15.00；PDM-Lite 96.25/83.49）；multi-ability mean **43.00%**（无后优化 29.32）；**DOS zero-shot avg 76.67**（71.54/79.01/76.41/79.71；无后优化 68.17）；控制分支+蠕行 ID1 53.20→ID3 61.82；多轮至第4轮后饱和；
  - B2D 版本未 pin 0.0.3/0.0.4；局限：信号灯路口惯性仍在（base 不识别灯态）、依赖规则蠕行；非 fixed-rig 6V、无 CARLA/GPU 本地；只做接管数据/偏好后优化方法参考，不是 S7 部署候选。

详见 `notes/ad_models/TAKEAD_NOTE.md`。

## 7ew. 本轮新增：PCLA-Bridge

`test_pcla_bridge_contract.py` 已运行通过（读论文 snapshot + 实际执行 `pcla_bridge.py` 源码与 stub `carla`/PCLA 模块 + fake agent，CPU only）：

- **PCLA-Bridge**（arXiv 2610.28696v1，2026-10-20，cs.SE/cs.RO，paper **CC BY 4.0**；USI；相关 ASE 2026 extended abstract；代码位于 `MasoudJTehrani/PCLA` 的 `pcla_bridge/` 子目录，root **Apache-2.0** commit `da66f8f7`，非独立包/非驾驶模型）：
  - **功能**：不启动 CARLA server，让 sensor-only PCLA agent 从任意传感器源到任意控制端；独立加载/依赖隔离、CARLA wire format marshalling、GPS 局部投影路线、合成 GameTime；`set_route(gps_waypoints, commands=None)` 默认 LANEFOLLOW；`step(sensors, dt=0.05)` 要求先设路线，调用 `agent.run_step(input_data, timestamp, vehicle=None)`，返回低层 `carla.VehicleControl`（`manual_gear_shift=False`）；
  - **CPU stub 实测**：首帧 packet frame=0（marshal 在 frame+=1 前）、时间从 dt 起；相机接受 HxWx3 BGR 或 HxWx4 BGRA → 追加 alpha=255 的 BGRA uint8，**不转 RGB、不 resize、不验 FOV/位置/采样率**；LiDAR reshape float32；GNSS/IMU float64；speed 包装 `{"speed": np.float64(value)}`；缺必需 sensor 报 KeyError（`bev`/`sensor.opendrive_map`/`sensor.collision` 可缺）；tfv6 `use_radar_detection=False` 自动补 `(0,4)` 空 radar，其他 radar 必需；`plant`/`plant2`/`carl`（含 roach）privileged 与 `autoware` 加载前拒绝；额外 sensor 忽略；
  - **Spec/manifests**：ORION/MindDrive 6×1600×900（FOV70，后视 110）+IMU/GPS/SPEED；SimLingo 1×1024×512 FOV110+IMU/GPS/SPEED；spec 只有位置/FOV/分辨率等，**无 K/intrinsics 标定字段**；
  - **Sample 限制**：`bridge_sample.py` 将单路 `video.mp4` 复用给所有非前视相机并补零 LiDAR，只是离线 demo，不是 6V 回放器；
  - **论文**：8 个 sensor-only agents（TFv4 lav/aim、ThinkTwice、InterFuser、TFv5、SimLingo、LBC、NEAT）在 CARLA/nuScenes 离线回放 + MetaDrive/AWSIM/AlpaSim 闭环运行；缺 LiDAR 自动补零降级；route coverage 表无单一 agent 全模拟器占优；
  - **S7/S5 判断**：可作为 sensor-only PCLA agent 的离线/跨模拟器运行壳参考，需要 PCLA 根环境+`carla` 类型包+agent 环境；**不解决 fixed-rig S7 6V FOV/K/相机位置/色彩 resize/10Hz/轨迹输出**；不是 live CARLA 替代；**S5 不能跑特权教师**；无 work-zone；tool/watchlist。

详见 `notes/ad_models/PCLA_BRIDGE_NOTE.md`。

## 7ex. 本轮新增：TrajWAM

`test_trajwam_contract.py` 已运行通过（读论文 snapshot + 仓库 docs/licenses/agent/XML，CPU only）：

- **TrajWAM**（arXiv 2611.24192v1，2026-11-18，22 页；PDF/仓库标题 **Trajectory-Conditioned World Action Modeling for Vision-Language Driving**，**arXiv 元数据标题 Trajectory-Conditioned Future Learning for Vision-Language Driving**；新疆农大/ToReality（杭州）/江南大学；paper arXiv nonexclusive；代码 `FangWD520/TrajWAM` root **Apache-2.0（代码）** commit `33f163cd`（2026-11-20T13:01:37Z），**仅闭环评测 runtime**；权重 Baidu `TrajWAM-v1.0.0.zip` 未下载，**Qwen Research License + DINOv3 License**，4.086B/8.8GB BF16 两片 safetensors）：
  - **方法**：Qwen2.5-VL-3B；Phase I Base Planner reasoning/waypoint 监督 + trajectory-agnostic DINOv3 BEV 重建；Phase II 加 ActionEncoder（4×2 waypoints→D=2048）+ latent FiLM 调制共享 VLM future-query 状态，冻结投影对齐 DINOv3 ViT-L/16 BEV 特征（t=0/0.5/1.0/1.5/2.0s）；日志轨迹 factual reconstruction + 扰动轨迹（forward×U(0.7,1.3)，lateral σ=2m）单侧 separation（m_sem=0.05，λsep=0.5）；总 L=Lrec+2Lfact+λsepLsep；只训练最后 4 层 planner+ActionEncoder+FiLM；8×A100/24 epochs/226,656 examples/effective batch64/BF16；native 推理保留 1,305 future-query tokens 但绕过 aux 分支，直接生成 reasoning+4 waypoints 再 PID；
  - **输入/输出**：6 路 1600×900（CAM_FRONT/LEFT/RIGHT、CAM_BACK FOV110、CAM_BACK_LEFT/RIGHT，其余 FOV70）+IMU/GPS/SPEED；`IS_BENCH2DRIVE` 时加必需 `CAM_BEV` 1600×900 FOV110；**4 张历史 CAM_FRONT（2.0/1.5/1.0/0.5s ago，hisblack.jpg 占位）+当前 6V**=10 图，processor resize 364×644；prompt 带 target pixel tokens/历史轨迹/speed+acc/`<CoT_flag_True>`/“plan waypoints (0.5s intervals) for the next 2 seconds”；输出 4×2 waypoints（0.5s×4=2s）文本 `future waypoints:` 正则解析无 fallback，PID clip steer[-1,1]/throttle[0,0.75]/brake[0,1]，`max_new_tokens=15000`；
  - **代码级发现**：硬编码 6 相机 `lidar2img/lidar2cam/lidar2ego` + topdown 标定；`get_bounding_boxes()` 读 `manager.ego_vehicles[0]` 真值 pose/extent；每步保存并读回 7 路 JPEG quality20 到 `SAVE_PATH/Scenarios/.../camera/<CAM>/`；`native_loading` 要求 `wam_enabled=True`、SDPA、完整模型在 cuda:0、missing/unexpected tensor 报错；环境 CARLA **0.9.16**、Python3.10/3.11、torch **2.7.1+cu128**、transformers **4.56.0** + custom patch（5 files Qwen2.5-VL/DINOv3）；bundled `bench2drive220.xml` 220 unique IDs 与旧 220 220/220 一致、与 0.0.4 val 仅 2/220；
  - **结果**：**B2D 旧 220 DS 91.53 / SR 75.45%（166/220）**，Efficiency 171.41，Smoothness 15.27；multi-ability mean 69.92%（Merging75.00/Overtaking82.22/EmergencyBrake65.00/GiveWay50.00/TrafficSign77.37）；220 消融 planning-only 86.22/71.36 → w/o sep 89.34/74.55 → full 91.53/75.45；120-route 两 seed full 88.45±0.34 DS vs planning-only 82.90±0.37、shuffled 84.20±0.25；RTX5090 BF16 生成 **3.5086s**、file-to-waypoints **3.7676s**、peak **8.2217GiB**、PID 0.1982ms；
  - **S7/S5 判断**：3.5s/帧（~0.28Hz）远低于 10Hz；旧 220 非 0.0.4；6V1600×900 FOV70/110+CAM_BEV+硬编码标定+manager 真值+JPEG落盘非 fixed-rig；eval-only、无训练代码；权重 Qwen Research+DINOv3；强 B2D 参考/轨迹条件辅助学习 watchlist，不替代 S7；无 work-zone/S5。

详见 `notes/ad_models/TRAJWAM_NOTE.md`。

## 7ey. 本轮新增：DriveArena

`test_drivearena_contract.py` 已运行通过（读论文 snapshot + 源码/docs 契约，CPU only）：

- **DriveArena**（ICCV 2025，arXiv 2408.00415v1；repo `PJLab-ADG/DriveArena` 根 **Apache-2.0** commit `bab94c5`，但 **嵌套 `TrafficManager/LimSim/LICENSE` 是 GPL-3.0**；HF `jokester-yxm/DriveArena` 权重未核/未下载）：
  - **非 CARLA** 生成式闭环仿真平台：Traffic Manager=**LimSim/SUMO**（10Hz step，规划控制每 5 tick = 2Hz/0.5s；默认 `use_agent_path: false` 开环，闭环需 true 且首 1s 开环；支持 boston-seaport/singapore-onenorth/boston-thomaspark/carla-town05 路网+OSM；需本地 display GUI/dearpygui）；World Dreamer=**SDv1.5 + ControlNet/跨视角/auto-regressive**（条件 layout/3D boxes/KRT/ego rel pose/text/reference，生成 6×**224×400**，driver 侧 CAMixerSR×4→900×1600；训练 8×A100 80GB/200k iters/700+150 nuScenes scenes）；FastAPI `/dreamer-api/`→组合 6 图 PNG→`/driver-api/`（base64 图+timestamp/command/accel/rotation_rate/vel/ego_pose）→`/driver-get/` 返回 planning_traj+bev_pred_img；
  - **代码/文档陷阱**：TrafficManager config 默认端口 **11002/11003**，`dreamer_fast_api.py` 默认 `--port 11000 --agent_port 11001`，UniAD/VAD fast_api 默认 11001；docs `RUN_SIMULATION.md` 写 `demo/fast_api_uniad.py`/`fast_api_vad.py`，实际 `uniad_fast_api.py`/`vad_fast_api.py`；quickstart 写 `sim_manage_vad.py`（实际 `sim_manager_vad.py`）且 config 片段 11000/11001 vs repo 11002/11003；README `sing_route_1` ADS 0.1684(=RC) vs 论文 0.1282；quickstart 需本地 display；
  - **拆分遗留环境**：TrafficManager conda py3.8 + torch1.9.1 + mmcv_full1.4.0 + sumolib/traci1.19 + dearpygui；WorldDreamer conda py3.9 + CUDA11.3+ + torch1.10.2+cu113 + transformers4.27.4 + mmcv-full1.4.5/mmdet2.20.0 + vendored diffusers0.17.1/xformers0.0.19/BEVFusion/nuplan-devkit；UniAD/VAD 各自旧 env；无统一环境；
  - **计分**：`score_calculator.py` PDMS 权重 ttc5/c2/ep5、阈值 lat accel4.89/lon accel2.40~-4.05/yaw accel1.93/lon jerk8.37/yaw rate0.95；NC 不分 at-fault；EP 用 Traffic Manager Ego path planner；帧平均；闭环 ADS=RC*PDMS，RC=drive_length/route_length；
  - **结果**：World Dreamer 生成图+GT 轨迹 UniAD 开环 PDMS **0.902** vs 原 nuScenes **0.910**、DriveArena open-loop **0.636**；闭环仅 **4 条路线**（约 120s，UniAD）avg **PDMS 0.667±0.12 / RC 0.137±0.04 / ADS 0.086±0.03**（单路线 sing_route_1 0.7615/0.1684/0.1282 等）；
  - **S7/S5 判断**：非 CARLA/B2D、无 fixed-rig 6V/标定、闭环 demo 仅 UniAD/VAD、无 work-zone；仅非 CARLA 生成式闭环环境参考，不替代 S7 评测/HUGSIM/CARLA；LimSim GPL-3.0/权重未核；不投入 3090 复现。

详见 `notes/ad_models/DRIVEARENA_NOTE.md`。

## 7ez. 本轮新增：World4Scorer

`test_world4scorer_contract.py` 已运行通过（读论文 snapshot + 源码/配置/许可事实，CPU only）：

- **World4Scorer**（arXiv 2609.36438v1，2026-09-29，28 页；paper **CC BY-NC-ND 4.0**；code `World4Scorer/World4Scorer` 根 Apache-2.0 commit `1014600b`；HF `pei2333/World4Scorer` 权重未下载/未核；`setup.py` classifier Free-noncommercial vs apache-2.0 冲突；基于 DrivoR commit f026654/NAVSIM v1.1/nuPlan-devkit/Bench2Drive/LeWM）：
  - **方法**：DrivoR generate-and-select（4 相机 `cam_f0,cam_l0,cam_r0,cam_b0`，DINOv2 ViT-S/14 reg4 LoRA rank32，输入 1148×672 W×H / H×W 672×1148，**35.52M 参数**，生成 **64 候选 × 8 poses @0.5s = 4s**）；World4Scorer 用 action encoder + **共享 4 层 trajectory-conditioned JEPA predictor**（width256/FFN1024）+ score heads，每个候选一个 state、读出 NC/DAC/EP/TTC/comfort；训练用 **模拟器 outcome labels** 监督所有生成候选 + 16 CLOVER bank 候选 + **执行轨迹的冻结 DINOv2 前视 2s 未来 embedding** 锚定（未来 loss weight1/bank0.5）；NAVSIM-v1 选择权重 (1,1,0,5,5,2)，v2 (10,13,6,14,15,2.1)；
  - **Inertial re-ranking**：用上一帧 plan 与候选 LQR rollout 兼容性 `c∈{0,1}`，`Ψ=log(0.01+0.99c)`、λ=1；固定候选/权重下 EPDMS 91.4→**93.0**（+1.6；EC77.0→92.8）；CPU 64 候选 125.4ms；
  - **训练/推理**：NAVSIM 103,288 examples/25 epochs/4×80GB A800-A100 ~40h/batch64/lr2e-4/epoch23 seed3；A100 fp32 batch1 **106.5ms**（TF32 75.6ms/fp16 23ms）、349.9GFLOPs（含attn927.1）；A30 24GB batch32 **2.6fps/14GiB**（全 test ~1.3h）；
  - **结果**：**NAVSIM-v1 navtest PDMS 94.0**（DrivoR 93.7、Drive-JEPA 93.7、ExploreVLA 90.4）；**NAVSIM-v2 EPDMS 91.4 / 93.0 inertial rerank**（DrivoR 90.7、Drive-JEPA 90.8）；消融 PDMS 93.01→93.96（+realized future）；outcome 标签置换 order acc 64.2%→55.6%→51.5%；
  - **B2D 代码级适配**：CARLA **0.9.15** + Bench2Drive checkout + 官方 **1000-clip Bench2Drive-base**；eval 传 `$BENCH2DRIVE_ROOT/leaderboard/data/bench2drive220.xml` → **旧 220（非 0.0.4 val）**；**4 相机 1600×900**（`rgb_front` x0.80 FOV70、`rgb_back` x−2.0 yaw180 FOV110、`rgb_front_left` x0.27/y−0.55/yaw−55 FOV70、`rgb_front_right` x0.27/y+0.55/yaw55 FOV70），无 LiDAR/radar；BGR→RGB、bicubic resize 672×1148、ImageNet norm；CARLA `hero_actor` 真值 pose/vel/acc + **20m route target point**（ego 系 forward/lateral，11→13 维，两列零初始化 warm-start）；B2D 标签从 logged boxes/drivable raster/trajectory vocab 计算（不用 CLOVER）；route-blind+route-point 各 15 epochs lr7.5e-5 24 clips/GPU；route re-ranking 4σ/30m exp kernel、command retention（过点才退还）、creep 静止12s→throttle0.4×60ticks/cooldown40、每 0.5s replan（10 ticks@20Hz）PID 跟踪 8×3 轨迹返回低层 VehicleControl；适配结果 **B2D 旧 220 DS 73.27 / SR 46.36%**（README；paper Table 3 只列 DS；论文明确 adapted-system 输入未匹配；8 条 route 有 map-loading workaround）；
  - **S7/S5 判断**：4V 非 6V、固定 B2D rig FOV70/110、真值 ego/route 适配/部署规则/低层 PID、旧 220 非 0.0.4、paper CC BY-NC-ND vs code Apache、权重未核；不是 S7 可部署候选；trajectory-conditioned JEPA scorer + outcome labels + realized-future DINO anchor + inertial reranking 为强方法 watchlist；无 work-zone/S5。

详见 `notes/ad_models/WORLD4SCORER_NOTE.md`。

## 7fa. 本轮新增：MomWorld

`test_momworld_contract.py` 已运行通过（读论文 snapshot + repo/overlay 源码/manifest，CPU only）：

- **MomWorld**（arXiv 2609.33737v2，稿件 header **Under Review 非录用**，paper **CC BY 4.0**；repo `modaxiansheng/MomWorld` root **MIT**（继承 MomAD）commit `71c9bdf8`，`navsim/` overlay **Apache-2.0**，~2.1MB/4 stars）：
  - **方法**：**MoLWM** momentum-aware latent world model：历史→当前初始化 latent config+momentum，联合 rollout 未来 config/momentum；learnable persistence init0.9、scene-conditioned momentum update、scene-adaptive reset gate（accel threshold3.0）→ Future World Memory；未来观测仅训练期监督。**MoFlow** momentum-conditioned residual flow + horizon-aware residual fusion，4 Euler steps，flow 8.4ms/总 138.9ms（base 130.5ms；GPU未注明）；
  - **NAVSIM 契约**：GTRS-Dense + V-99-eSE VoVNet、D=256、输入 **2 帧相机 2048×512 + 4 LiDAR sweeps**、**40 LWR steps dt=0.1s**、固定 **16,384 轨迹词表**、20 epochs Adam2e-4/batch2/mixed precision/grad clip5.0；rule_enabled 默认 False/rule_protocol v2；`open_loop/` optional 10D current-ego conditioning 默认 false/zero-init、无 adapter-trained checkpoint；CAN converter nearest-timestamp 非严格因果；
  - **发布边界（关键）**：**main branch 是 6s nuScenes prototype，README 明说不是 exact paper-final implementation**（缺 paired state-momentum dynamics/SMD/FWM/完整 MoFlow）；`navsim/` 是 audited filtered overlay，不 vendor 完整 NAVSIM devkit；**checkpoint 未包含/未下载**，仅 SHA256 `4201d129…e8592`（`momworld_gtrs_all_navtrain_98fb9bb.ckpt`）；datasets/tokens/caches/trajectories/raw CSV/per-scene 值排除；manifest 称 27 focused regressions passed（未本地跑）；source revision `8953f3ac…6b5d`；
  - **论文结果**：nuScenes 6s avg L2 **1.17m**（MomAD1.42）/collision **0.79%**（0.90%）/TPC1.19m/FPS7.2@RTX4090；NAVSIM v1 **90.2 PDMS**、v2 navtest **90.1 EPDMS**、navhard **42.8 EPDMS**；B2D 220 附录 Table10 **DS74.07/SR50.00%**、Efficiency198.87、Comfort20.43、mean ability55.07（低于 HiP-AD/SparseDriveV2）；Turning-nuScenes L2 0.72m/col0.26%、Adv-nuSc avg0.733%、nuScenes-C snow/rain/fog 最佳/并列；
  - **overlay 严格结果**（同 frozen unified ckpt，NAVTRAIN-only）：v1 NavTest **0.9020463636**(12,146)；v2 NavTest **0.9010545135**(11,989)；v2 NavHard paper result1 **0.4277559498**(5,912；stage1 .733702/stage2 .567966) 与 post-paper **0.4281794505**(stage2 .568266，label-free fixed10% temporal consistency)；两者 round42.8 但 CSV/子分不同；
  - **S7/S5 判断**：NAVSIM 2cam+4LiDAR 非 S7 fixed-rig 6V；B2D 仅论文附录且无 B2D 代码/权重、分低于 HiP-AD/SparseDriveV2；main 非 paper-final/ckpt 未发布；只做长时域 latent momentum/MoFlow 方法 watchlist；无 work-zone/S5。

详见 `notes/ad_models/MOMWORLD_NOTE.md`。

## 7fb. 本轮新增：Wander

`test_wander_contract.py` 已运行通过（读 paper/repo metadata snapshot，CPU only）：

- **Wander**（AAAI 2027 **accepted**，arXiv 2612.11204v1，2026-12-07，9页/8图/3表；paper arXiv nonexclusive；同济大学交通运输工程学院/UNC Chapel Hill；repo `ZyhNoPanic/Wander` commit `86495e2f`，3,768KB/0 stars，**无 LICENSE（GitHub null），无代码/权重**，tree 仅 README+5 PNG+paper PDF，README “Code: coming soon”/“Trust me, very SOOOOON.”）：
  - **方法** train-distill-adapt：① 5 个 **CarDreamer CARLA** 交互任务场景专家（Left Turn/Right Turn/Lane Merge/Roundabout/Overtake；Dreamer-style RSSM + road-to-agent 分解；**特权语义 BEV 历史 + ego-state**；**离散加速度/转向动作**；专家 97.9±0.5%）；② 软动作分布蒸馏到统一 **Transformer-MoE 学生**（causal BEV 历史+ego-motion，无循环 world-model state/task label；逐帧 forward KL+动作组 KL+MoE load balance+route/InfoNCE；离线学生 **76.8±1.0%** vs HardBC71.3/DenseFFN72.3）；③ **On-Policy Distillation (OPD)** 学生诱导闭环轨迹上对应专家用学生执行动作推进 RSSM state 并重标完整软分布（replay+clipped forward KL+group loss，冻结 road/agent encoder/MoE gate）；9 轮约 **0.88M simulator steps**（约专家训练15%）→ mean **90.4±1.0%**（Right95.3/Overtake98.7/LaneMerge86.3/Roundabout87.7/Left84.0）vs continued offline68.5/Fresh60.1/DART64.0；专家接管救回97/102；学生消融 Full76.8 vs -Road routing70.6/-Split71.5/-InfoNCE72.3/-MoE73.9/-Route75.1；
  - **局限**：仅特权 BEV 输入、离散动作、5 个较独立任务；传感器感知/连续控制/route-level 长时域混合机动未解决；蒸馏上限受教师限制；
  - **S7/S5 判断**：无代码/权重/LICENSE；特权 BEV+离散动作非固定 rig 6V/传感器感知；5 CarDreamer 任务非 B2D220/Longest6/work-zone；OPD/专家再查询为闭环训练方法 watchlist，不替代 S7 主候选；无 work-zone/S5。

详见 `notes/ad_models/WANDER_NOTE.md`。

## 7fc. 本轮新增：Reflect-VLA

`test_reflect_vla_contract.py` 已运行通过（读 paper/repo metadata snapshot，CPU only）：

- **Reflect-VLA**（arXiv **2610.13453v1**，2026-10-09，14 页，cs.RO；arXiv/PDF **未声明会议或录用**；paper **arXiv nonexclusive-distrib 1.0**；清华/澳门大学/中科大/北京交通大学/南洋理工）：
  - **方法**：**Reflective Guidance** 作为训练期特权信息（由评测器 PDMS/NC/DAC/TTC/EP/CF + 参考轨迹 + 导航命令生成 **Trajectory Verdict / Planning Diagnosis / Expert Alignment / Refinement Directive**）；三阶段教师：Driving-Knowledge Pretraining（2ep/batch1/lr1e-5）→ Planning-and-Refinement SFT（2ep/batch4/lr4e-5）→ Self-Refinement Rejection Sampling；基座 **Qwen3.5-0.8B/2B/4B**；**Dual-OPSD**：学生 greedy rollout 用 PDMS `r` 路由（阈值 `s=0.85`），`r≥s` 自模仿保留、`r<s` 对冻结 guidance-conditioned teacher **top-k=64 reverse KL**；2ep/batch2/lr8e-6→2e-6；推理单次前向无 guidance/迭代；
  - **输入/轨迹**：单前视相机图像 + ego 速度/加速度 + 导航命令 + 历史 ego 轨迹；0.5s 采样；未来轨迹 0.01m/0.01rad 离散 special tokens（x[-1.5,15.0]/y[-5,5]/h[-0.5,0.5] → 1651×1001×101 值）；无 LiDAR；
  - **发布边界**：repo `luo-yc17/Reflect-VLA` commit `693a45eb`，1,284KB/4 stars；**无 LICENSE（GitHub null）、无代码、无权重**；tree 仅 README+`main_fig.jpg`+`visual.jpg`；Release Checklist（Inference Code/Checkpoint/Training Code/Training Dataset）四项全未勾选；README “arXiv link forthcoming” 徽章滞后；
  - **论文结果**：NAVSIM v1 PDMS **89.3/90.0/91.5**（0.8/2/4B；4B NC98.9/DAC98.0/TTC96.7/CF100/EP86.0），NAVSIM v2 EPDMS **88.8/89.5/91.2**，B2D **DS76.03/77.39/80.15、SR54.54/55.90/59.09%**（Effi183.47/174.15/212.20、Comf28.06/27.89/21.92）；4B nuScenes L2 0.41m/col0.14%；学生/教师/Dual-OPSD 4B 88.4/93.2/91.5；阶段消融 SFT88.1→Pre+SFT88.5→+RS88.4→Pre+SFT+OPSD90.2→+RS+OPSD91.5；8×H20，每10k samples SFT0.11/0.26/0.43h、GRPO5.3/22.3/33.4h、OPSD **1.3/1.7/2.4h**（4.1×/13.1×/13.9×，4B 33.4→2.4h >90%）；**无推理延迟/显存/FPS 报告**；
  - **S7/S5 判断**：无代码/权重/LICENSE；单前视+ego/命令/历史，无 6V/CARLA/B2D rig 细节；B2D 4B 80.15/59.09 低于 S7 头部候选；只做训练期特权指导 + 风险路由 Dual-OPSD 方法 watchlist；无 work-zone/S5。

详见 `notes/ad_models/REFLECT_VLA_NOTE.md`。

## 7fd. 本轮新增：CoWorld-VLA

`test_coworld_vla_contract.py` 已运行通过（读 snapshot + 论文事实，CPU only）：

- **CoWorld-VLA**（NeurIPS 2026 **accepted**，arXiv **2605.10426v3**，v1 2026-05-11/v3 2026-08-25，21 页；paper arXiv nonexclusive-distrib 1.0；Afari/电子科大/上海交大/北邮/东南/天津大学；repo `AFARI-Research/CoWorld-VLA` root **Apache-2.0** commit `9fd2010d`，13,154KB/13 stars/132 files）：
  - **方法**：四类 planner-accessible **expert tokens**（semantic interaction / geometric structure via VGGT / dynamic evolution via V-JEPA2.1 / ego trajectory）注入 **Qwen3-VL-2B**，由 **HMEF** flow/diffusion 多层多专家融合规划器联合去噪连续轨迹；**Wan2.2-5B** 仅 Stage1/2 未来视频，论文限制明说 Stage3/规划推理不用 Wan（推理 config `use_wan:false`）；三阶段 48k/40k/60k steps，64/32/16×A800 ~74/70/20h；论文推理视频 20 步/轨迹 10 步；
  - **发布契约**：推理代码 + VLM feature cache builder + NAVSIM PDM eval，**训练代码未发布**（training code will be released later）；HF 权重 `hmq1211/CoWorld-VLA` 仅 README 声称 2026-05-19 发布，本环境 HF 超时**未核验/未下载**；根 Apache-2.0 但 vendored `models/vggt`/`models/vjepa2` 带 Meta/Facebook 版权头引用上游 LICENSE，仓库无第三方 LICENSE/NOTICE；
  - **输入/模型**：`AeActtokenVla` bfloat16 freeze_vlm；**单前视 `cam_f0` 512×1024**（1 帧历史图）+ **4 历史 ego pose** + ego_status8（4 命令 one-hot + 2 vel + 2 accel）；其余相机/LiDAR 全 False；输出 8 未来点 @2Hz（4s，局部 ego 系）；config `use_cached_features:true`、external VGGT (pool 36×72, resize 504×1008) + V-JEPA2.1 vitG (384×384, image 默认单当前帧, encoder_num_frames8/tubelet2/patch16) 均 enabled；HMEF 10 flow steps/`flow_shift=2.0`/`action_horizon=8`/hidden512/denoiser10层；需 env `COWORLD_VLM_MODEL_PATH`/`COWORLD_VGGT_MODEL_PATH`/`COWORLD_VJEPA_CKPT`/`COWORLD_CHECKPOINT`；
  - **代码级发现（关键）**：① `Qwen3VLWrapper` **硬编码 `attn_implementation="flash_attention_2"`**（requirements 只注释 `# pip install flash-attn`），cached 模式仍构造 Qwen wrapper → flash-attn 硬依赖；`transformers>=4.45.0` 下界过松但 import `Qwen3VLForConditionalGeneration`；② feature cache 只缓存 Qwen3-VL hidden/indices/metadata，**VGGT + V-JEPA2.1 仍在线每帧运行**，cached eval 仍需 Qwen3-VL-2B/VGGT/V-JEPA 权重和当前图像；③ `skip_images` 参数未在 `get_feature_builders()` 启用，cached 路径仍解码 `cam_f0`；④ 发布 eval/docs 仅覆盖 **NAVSIM v1.1 PDM**，`merge_pdm_eval_chunks.py` 仅经典 PDM 字段、无 v2 EPDMS/LK/HC/EC；v2 90.0 为论文报告；⑤ 异常 token 标 `valid=false, score=0.0`，rank 打印和 merge **只对 valid 行求均值**，须核对 valid_rows/total_rows；⑥ CPU Python3.14 无 torch/transformers，未 import/权重/GPU/NAVSIM 运行；
  - **论文结果**：NAVSIM v1 **PDMS 90.0**（+ReCogDrive action expert 89.1；NC99.1/DAC97.0/TTC96.5/Comf100/EP84.0），NAVSIM v2 **EPDMS 90.0**（bug fix 前 86.2；NC99.1/DAC97.0/DDC99.6/TLC99.9/EP87.8/TTC98.5/LK97.7/HC98.2/EC86.2），FVD **32.7**；6 seeds PDMS 89.980±0.013/EPDMS 89.985±0.014（单 ckpt）；无延迟/VRAM；
  - **S7/S5 判断**：单前视 camera-only 512×1024 非 fixed-rig 6V；Qwen3-VL-2B + 在线 VGGT + V-JEPA2.1 ViT-G + flash-attn 重，训练代码未发布，HF 权重未核，无 CARLA/B2D；只做多专家 world token + HMEF flow 方法 watchlist；无 work-zone/S5。

详见 `notes/ad_models/COWORLD_VLA_NOTE.md`。

## 7fe. 本轮新增：DriveDreamer-Policy

`test_drivedreamer_policy_contract.py` 已运行通过（读 snapshot + 论文/脚本/config/code，CPU only）：

- **DriveDreamer-Policy**（NeurIPS 2026 **accepted**，arXiv **2604.01765v1**，2026-04-02，11 页/4 图；paper **CC BY-NC-ND 4.0**；GigaAI/多伦多大学/CUHK；repo `youngzhou1999/DriveDreamer-Policy` root **Apache-2.0** commit `f35fe783`，83,327KB/63 stars/1,448 files）：
  - **方法**：Qwen3-VL-2B + 三个模块化生成专家：**PPD depth**（像素 diffusion，DA3 伪深度，64 depth queries）、**Wan2.1 video**（9 帧/144×256，64 video queries；论文 Wan-2.1-T2V-1.3B，README/脚本 Wan2.1-Fun-V1.1-1.3B-InP）、**flow-matching DiT action**（8 queries，8 waypoint @0.5s=4s）；query 间 **depth→video→action 因果 attention mask**；单阶段联合 loss λ_d=0.1，100k steps/batch32/**8×H20**/AdamW lr1e-5；默认 query 64 depth+64 video+8 action；无额外数据；
  - **输入/发布边界**：**3 前视相机 cam_f0/cam_l0/cam_r0** 当前帧 index3、576×1024（中心裁剪+LANCZOS，Qwen3-VL 动态 tiling）+ 导航命令 + 当前 state/action，无 LiDAR；repo 含代码+脚本+bundled NAVSIM v2/v1.1+Depth-Anything-3（其 LICENSE 均 Apache-2.0）；**paper CC BY-NC-ND 4.0 vs repo Apache-2.0 冲突**；HF 权重 `yangzhou99/DriveDreamer-Policy` 仅 README 声称，本环境超时**未核验/未下载**；
  - **代码级发现（关键）**：① `8-train.sh` 传 `--w_depth 1`，`infer.py` `VLAAgent` 仅覆盖 base_vlm/reward_data/vla_data、**不覆盖 saved config 的 `w_depth`**；`infer_not_load_wan=1` 只跳过 Wan；若 saved config `w_depth=1`，`QwenOFT.__init__` 仍加载 PPD（硬编码 `starVLA/model/modules/depth_model/configs/train_finetune.yaml` → `depth_model_ckpts/ppd.pth` + `depth_anything_v2_vitl.pth`），`data_cfg.w_depth=0` 在模型构建后仅影响 dataset → action-only 推理仍可能要 depth 权重或 patch；② `predict_action_infer_1d` 硬编码 `.cuda()`/`torch.autocast("cuda")`，`--device cpu` 无效；③ `flash_attn==2.7.4.post1`、torch2.5.1、transformers4.57.0、FA2 固定；④ `ver_1225=1`（4 维 `deal_action_1225`）/`ver_1225=2`（3 维 `deal_action_1226`）两套动作格式 + 硬编码 navtrain 归一化常数；⑤ checkpoint `load_state_dict(strict=False)` 只打印 missing/unexpected；⑥ NAVSIM v2/v1.1 需独立 conda env；
  - **论文结果**：NAVSIM v1 **PDMS 89.2**（NC98.4/DAC97.1/TTC95.1/Comf100/EP83.5）、v2 **EPDMS 88.7**（NC98.4/DAC97.1/DDC99.5/TLC99.9/EP87.9/TTC97.7/LK97.6/HC98.3/EC79.4）；video LPIPS0.20/PSNR21.05/**FVD53.59**；depth AbsRel8.1/δ1 92.8/δ2 98.6/δ3 99.5；world 消融 无world88.0/depth88.5/video88.9/both89.2；query 32+32+4→88.9、64+64+8→89.2；未报告延迟/VRAM；
  - **S7/S5 判断**：3 前视 camera-only 576×1024，非 fixed-rig 6V；VLM+Wan+PPD+DiT 重、CUDA/FA 固定、无延迟/VRAM；仅 NAVSIM、无 CARLA/B2D；HF 未核、license 冲突；只做 depth→video→action query 接口/几何 world-action 方法 watchlist；无 work-zone/S5。

详见 `notes/ad_models/DRIVEDREAMER_POLICY_NOTE.md`。

## 7ff. 本轮新增：DriveWLA

`test_drivewla_contract.py` 已运行通过（读 paper snapshot，CPU only）：

- **DriveWLA**（arXiv **2610.17903v2**，v1 2026-10-13/v2 2026-11-30，18 页/8 图/11 表；**未声明会议/录用**；paper **arXiv nonexclusive-distrib 1.0**；华中科技大学/Yinwang Intelligent Technology；**无公开代码/权重/project page**）：
  - **方法**：Mixture-of-Transformers 三专家——**World Expert**（LTX-Video-2B/DriveLaW-Video 初始化，4 帧前视 768×1344，28-block DiT hidden2048，未来 latent 高斯，layer-wise future reps 供规划不迭代解码视频）、**Language Expert**（冻结 driving-pretrained InternVL3-2B（ReCogDrive）+28-block adapter hidden512，当前前视 448×448 动态 tiling，取 final hidden 不生成文本）、**Action Expert**（28-block DiT hidden512，flow matching，8 未来 `(x,y,θ)` @0.5s=4s，4 历史 ego pose @2Hz + 当前 ego state + 导航命令）；**Cross-Expert Attention** W↔L 双向、A 只读 W/L、A 不回流；IL 联合训练 30 epochs/16×A100/global batch16/lr3e-5（VLM/VAE/text encoder 冻结）；**Flow-GRPO** factorized advantage + variance shrinkage τ=0.1、8 采样/场景、8 epochs/10 stochastic steps/γ0.8/λBC0.1、仅 Action LoRA rank16/scale32；
  - **论文结果**：NAVSIM v1 **PDMS 92.3**（NC99.1/DAC98.8/TTC97.0/Comf100/EP86.4）、v2 **EPDMS 90.1**（NC98.8/DAC97.8/DDC99.7/TLC99.9/EP87.4/TTC98.8/LK97.8/HC98.4/EC82.5）；**HUGSIM zero-shot 闭环**（436 scenarios，**non-CARLA 3DGS**）PDMS54.92/NC65.80/DAC95.06/TTC59.27/Comf75.78/RC54.99，HD-Score **41.47**（Easy73.87/Medium47.91/Hard31.41/Extreme15.87；单前视）；nuScenes zero-shot L2 **0.94m**/col**0.09%**（150 scenes）；**Bench2Drive 仅开环 recorded observations** L2 **1.61m**/col**1.06%**，**非交互式闭环保真 DS/SR**；
  - **消融/延迟**：IL90.8/去World86.2/去Language89.1/冻结World88.0/+原版Flow-GRPO92.1/+改进92.3；注意力完整90.8；采样步数（IL90.8 ckpt）1/5/10/15/20 步 540/810/**970**/1160/1390ms（硬件未注明，RL92.3 ckpt 延迟/VRAM 未报）；
  - **S7/S5 判断**：无代码/权重/License、无 venue；单前视 + 4 前视历史帧 + ego state/command，无 6V/fixed-rig/LiDAR；HUGSIM 非 CARLA；B2D 仅开环 L2/col 不是 B2D 220 闭环 DS/SR；只做 MoT cross-expert attention + Flow-GRPO 方法 watchlist；无 work-zone/S5。

详见 `notes/ad_models/DRIVEWLA_NOTE.md`。

## 7fg. 本轮新增：WA-JEPA

`test_wa_jepa_contract.py` 已运行通过（读 snapshot + 论文事实，CPU only）：

- **WA-JEPA**（arXiv **2608.20974v2**，v1 2026-08-21/v2 2026-09-05；paper **CC BY 4.0**；arXiv metadata 未声明 venue；Afari/电子科大/东南/北邮/天津大学；repo `AFARI-Research/WA-JEPA` root **Apache-2.0** commit `bec29660`，8,881KB/92 stars/131 files）：
  - **方法**：V-JEPA 2.1 **ViT-L/16**；**Stage1 hybrid future-masked pre-training**（Full-mask 因果未来预测 + Patch-mask 未来补全，nuPlan 多视角视频，无动作监督）；**Stage2 joint world-action modeling**（NAVSIM navtrain，仅 Full-mask；MMDiT-style joint flow predictor 12 层/hidden512/8 heads，未来 scene tokens 与 ego trajectory 同 latent 联合去噪；scene 流对 action tokens stop-gradient；action MSE + future latent MSE）；参数 **480.9M trainable/787.7M incl frozen EMA**；Stage1 64×A800 + Stage2 32×A800，per-GPU batch4，bf16/DeepSpeed ZeRO-2，lr 1e-5/1e-4/1.5e-4，wd0.04；推理 4 steps；
  - **输入/输出**：**4 相机 cam_l0/cam_f0/cam_r0/cam_b0** × **4 历史帧 256×512**（[-1,1] 后 ImageNet mean/std）+ 4 历史 ego pose@2Hz + ego_status8（4 command one-hot + 2 vel + 2 accel）；输出 **8 未来点@2Hz（4s）**；无 LiDAR；
  - **论文结果**：NAVSIM **v2.2 EPDMS 91.7**（EPDMS*88.0；NC99.4/DAC98.2/DDC99.7/TLC99.9/EP87.8/TTC98.9/LK98.3/HC98.3/EC88.1）、**v1.1 PDMS 91.8**（NC99.5/DAC98.3/TTC97.7/Comf100/EP85.0）；**HUGSIM 436 场景 zero-shot 闭环**（**non-CARLA 3DGS**）PDMS0.5717/NC0.6856/DAC0.9635/TTC0.6120/Comf0.6620/RC0.5689，HD-Score **0.4462**（easy0.7977/medium0.5563/hard0.3060/extreme0.1362；nuScenes0.4725/KITTI-3600.2963/Waymo0.5542/PandaSet0.4702）；10 seeds EPDMS mean91.7014/range[91.6294,91.8070]；mask 消融 无Stage1 89.5/Patch91.0/Full91.3/hybrid91.7；Stage2 action-only89.9/cascaded future predictor90.8/joint无future-latent监督91.1/joint+regression90.7/joint+flow91.7；无延迟/VRAM报告；
  - **代码契约/发布边界**：NAVSIM feature builder 只取历史4帧（无未来传感器泄漏、`lidar_pc=False`），target 仅 future trajectory；presets `require_pretrained:true`/`allow_partial_load:false`/`min_checkpoint_load_ratio:1.0`，需先载 Meta V-JEPA 2.1 ViT-L/16 encoder 再载 WA-JEPA ckpt；HUGSIM preset 禁 pretrained 严格恢复完整 state dict；`close_loop/hugsim_planner.py` 固化相机 map（`cam_l0→CAM_FRONT_LEFT`, `cam_f0→CAM_FRONT`, `cam_r0→CAM_FRONT_RIGHT`, `cam_b0→CAM_BACK`；BACK_LEFT/RIGHT 丢弃）、4Hz→2Hz history stride2、command map `[right0,left1,straight2]`→`[left0,straight1,right2]=[2,0,1]`、输出 ego→lidar `(-y,x)`、fp32 权重+bf16 autocast、HUGSIM commit ead17f2/PR57；两套 NAVSIM v1.1/v2.2 同 distribution name shadow 需 PYTHONPATH，requirements 注释 torch>=2.1 vs NAVSIM pin torch2.0.1/numpy1.23.4；HF `AFARI-Research/WA-JEPA` 与 Meta V-JEPA encoder 未访问/未核验/未下载；
  - **S7/S5 判断**：4 相机 256×512 无 LiDAR、非 fixed-rig 6V；V-JEPA ViT-L + 480.9M/787.7M + 96×A800 训练重；仅 NAVSIM/HUGSIM non-CARLA，无 CARLA/B2D agent；只做 future-mask V-JEPA + latent flow 方法 watchlist；无 work-zone/S5。

详见 `notes/ad_models/WA_JEPA_NOTE.md`。

## 7fh. 本轮新增：DriveWorld-VLA

`test_driveworld_vla_contract.py` 已运行通过（读 snapshot + 论文事实，CPU only）：

- **DriveWorld-VLA**（**ICML 2026**，arXiv **2602.06521v1**，2026-02-06，20 页/7 表/12 图；paper **CC BY 4.0**；北京交通大学/Xiaomi EV；repo `liulin815/DriveWorld-VLA` commit `830b5c04`，3,221KB/129 stars/442 files）：
  - **方法（论文）**：InternVL3-2B final hidden `H_t` 共享给未来 BEV 想象与动作预测；三阶段 ① VLA&WM joint（`Lseg+Lact`）② action controllability fine-tuning（flow-matching DiT 以当前 BEV+GT未来 action 去噪未来 BEV latent，`LFM`）③ future-guided evaluation/refinement（预测 action→action-conditioned 想象未来 BEV→reward/seg 头修正；论文 N=25）；论文 NAVSIM 3 前视相机拼 256×1024、BEVFormer（论文）；nuScenes 6 视角 640×384 Swin-T+BEV-Planner；NAVSIM 8×H20 三阶段各 20 epochs 总约 **120h**；论文 NAVSIM v1 **PDMS 91.3**（论文子指标 EP85.9；README 表 EP81.9 不一致）、v2 **EPDMS 86.8**、nuScenes **L2 0.61m/col0.16%**；阶段消融 87.1→87.6→89.5→91.3；README 表 24h/80GB vs 论文~120h；
  - **发布边界**：repo **无根 LICENSE**（GitHub null；仅第三方 guided_diffusion/LICENSE_MIT）；仅 NavSim code/训练/eval 发布，**NuScenes 未发布**；权重仅 README 给 **Baidu Pan** 链接 `pan.baidu.com/s/1DuGLsuK6pAfT7loUb8pm3g?pwd=dvla`，未下载/未核验/无 hash/license；需另取 ReCogDrive InternVL3-2B 与 `resnet34.pth`；README news 引错 arXiv `2506.08052`；配置/脚本硬编码内部 `/e2e-data/evad-tech-vla/liulin/...`；
  - **代码级关键发现**：① **future-observation leak**：自定义 `navsim/common/dataloader.py` `get_agent_input_from_token(token, use_fut_frames=True)` 默认加载 10 未来帧；`run_pdm_score_gpu.py` 未覆盖；`slice_indices=[3,11]`；`ImagineWorldFeatureBuilder` 读 `cameras[3]/lidars[3]` 与**未来 `cameras[11]/lidars[11]`**（3相机拼 256×1024 + 256×256 LiDAR 直方图）；`ImagineWorldModel.extract_trajectory_feature` 由未来传感器算 future BEV 并设 `results["flatten_bev_feature_1"]=future_flatten_bev_feature_1`；`ImagineWorldLatentDiT.forward_test` 用它条件化 latent 采样；`ImagineRewardModelSeg.forward_test` 用它做 `cross_cur_bev`+reward heads 最终选轨迹；`default_test` stage5 走此路径 → **评测消费未来 4s 帧相机+LiDAR/future BEV，非因果、不可 S7/S5 实时复现**；② `SensorConfig.build_tfu_sensors([3,11])` **含 `lidar_pc=include`**，feature builder 用当前+未来 LiDAR 直方图，实际为 3 前视相机+LiDAR（论文 Table 只标 3×C）；③ 论文 BEVFormer vs 代码 `TransfuserBackboneLatent`/resnet34；④ README 路径 `WoTE/configs/default_stage1/2/3.py` 与实际 `ImagineWorld/configs/...` 不符；README 要求 `run_ImagineWorld_stage1/2.sh` 不存在；现有 `run_ImagineWorld.sh` `CONFIG_NAME=default` 指向不存在类，仅 stage3 脚本对得上；`default_stage2.py` 类名 `ImagineWorldConfigStage4`；⑤ `ImagineWorld_reward_function_seg.py` 写硬编码 `/e2e-data/.../pkl_dir/{token}top.pkl`/`best.pkl` 无 `os.makedirs`；⑥ CUDA 硬编码（模型/backbone/autocast），旧环境 Python3.8/torch2.0.1/torchvision0.15.2/pytorch-lightning2.2.1/numpy1.23.4；`strict=False` 加载只打印成功；
  - **S7/S5 判断**：future leak + LiDAR + 3 前视相机 256×1024，非 fixed-rig 6V；无根 LICENSE/权重未核/无 CARLA-B2D agent；其 91.3/86.8 不能作为因果部署分数；仅方法 watchlist；无 work-zone/S5。

详见 `notes/ad_models/DRIVEWORLD_VLA_NOTE.md`。

## 7fi. 本轮新增：DriveWAM

`test_drivewam_contract.py` 已运行通过（读 snapshot + 论文/预生成 prompts JSON，CPU only）：

- **DriveWAM**（arXiv **2605.28544v1**，2026-05-27，17 页；paper **arXiv nonexclusive-distrib 1.0**；PDF Preprint/arXiv metadata 无 venue，README/repo description 称 **NeurIPS 2026**；香港中文大学（深圳）/Voyager Research, Didi Chuxing；repo `chenshi3/DriveWAM` root **Apache-2.0** commit `3adfdf1e`，2,013KB/76 stars/128 blobs）：
  - **方法**：Wan2.2-TI2V-5B（LingBot-VA base 初始化）视频扩散 transformer 改成自回归 video-action policy；video VAE latent + 归一化 `(dx,dy,dheading)` action chunk 统一时序 token 序列，联合 flow matching（video + βa=1 action），先生成未来视频 latent 再由 action decoder 以生成 latent 为条件解动作（inverse dynamics）；冻结 **Qwen3-VL-8B** 生成 chunk 级 scene-evolving guidance，通过时间局部化 cross-attention 注入（训练预计算、PhysicalAI test 预生成 JSON，NAVSIM 只用 command prompt）；推理期免训练 **Selective KV memory**（video/action 双池 relevance-redundancy，λ=0.07，448/160 tokens，first-frame anchor pin；独立 `eval_selective_kv.py` 替代默认 LRU）；
  - **训练/输入输出**：AdamW lr1e-5/bs1/bf16/256×448，论文 **48×H20**；NAVSIM config `num_steps=100000`（lr decay 50k/70k/90k），PhysicalAI config `num_steps=50000`（README 写 50k 与 NAVSIM 100k 冲突；news 8×H20 batch6 100k→89.9 PDMS）；单前视 **256×448**，无 LiDAR/radar；NAVSIM 8 增量步→8 waypoint@0.5s（4s）；PhysicalAI 1Hz video + 10Hz 40-step 4s action chunk；
  - **论文结果**：**NAVSIM v1 PDMS 90.1**（NC98.3/DAC98.1/TTC95.2/C100/EP84.3，单前视）；**PhysicalAI curated 1,000-clip test ADE@3s 0.47/FDE@3s 1.35、ADE@4s 0.83/FDE@4s 2.47**（5B+8B；VaVAM 3s-only 2.31/4.32；Alpamayo-1.5 10B 0.80/2.31@3s、1.44/4.18@4s）；scaling 4k/20k/100k（SE 100k 0.83/2.47）；视频先验消融 无init 1.10/3.26、去video sup 1.23/3.79；**KV 消融 Full 0.83/2.47（3.07GB/17.37GFLOPs）vs Selective 0.89/2.52（0.25GB/1.44GFLOPs）**；单 H20 per-chunk VLM125+video372+action765ms（10步）≈1262ms（5步action≈871ms、0.84/2.45）；**无 VRAM 报告**；
  - **代码级发现**：① NAVSIM eval **因果**：只编码 `images[:,:1]` 当前帧；action 条件 `zeros_like`；`future_action_mask` 只给 shape；未来 video/action 从噪声+历史/当前 ego 生成；`cam_f0=True, lidar_pc=False`；dataset 缓存 future frames 仅训练监督；② **PhysicalAI eval GT updates**：`predict_autoregressive` 每步预测后把 GT video latent 与 GT action chunk 注册进 KV cache 再下一步；`actions_to_trajectory_with_reset` 每 chunk 起点重置到 GT 累积位置；`compute_ade_fde` 输出 full-clip 平均 ADE + mean chunk-end FDE，**不是论文 3s/4s 两档**；③ 论文 **Table 2 0.83/2.47 = Table 5 Full-cache 行**，主 `eval.py` 非 SelectiveKV，SelectiveKV 在独立 `eval_selective_kv.py`；④ NAVSIM eval 不实例化 Qwen3-VL（`command_prompts` 4 模板 + UMT5）；Qwen guidance 仅 PhysicalAI 离线/预生成 JSON（1000 clips：996 chunks0..4 + 4 chunks0..3）；⑤ README NavSIM/PhysicalAI eval 示例用 `--checkpoint-path`，两 parser 只定义 `--checkpoint`；`requirements-navsim.txt` 引用但缺失；PhysicalAI default `DriveWAM/src/...` 硬编码前缀且 README 主命令未传 flags；`environment.yml` 注释 flash-attn optional 但 `model.py` 顶层强制 `from flash_attn import flash_attn_func`、eval 硬编码 `attn_mode="flashattn"`；fixed `torch2.9.0/cu126/FA2.8.3/Python3.10`；⑥ eval CUDA 硬编码 `cuda:{rank}`/默认 8 GPU/`mp.spawn`/无 CPU；每 worker 载 5B+VAE+UMT5；⑦ `from_pretrained` 只存 `_missing_keys/_unexpected_keys` 不报错；VAE/tokenizer/UMT5 从本地 `lingbot-va/lingbot-va-base` 读（eval 也要 base 权重）；⑧ 根 Apache-2.0，HF/base/Qwen/PhysicalAI 数据许可未核；
  - **S7/S5 判断**：单前视 256×448、5B+8B、非 6V/fixed-rig/LiDAR；仅 NAVSIM/PhysicalAI 开环，PhysicalAI eval GT-update 非闭环；无 CARLA/B2D agent、无 work-zone/S5；torch2.9/flashattn 独立 env；只做方法 watchlist。

详见 `notes/ad_models/DRIVEWAM_NOTE.md`。

## 7fj. 本轮新增：Drive-JEPA

`test_drivejepa_contract.py` 已运行通过（读 snapshot + 论文/代码，CPU only）：

- **Drive-JEPA**（arXiv **2601.22032v2**，v1 2026-01-29/v2 2026-07-02，21 页含 NeurIPS checklist；paper **CC BY 4.0**；PDF Preprint/arXiv metadata 与 README 未声明 venue；Virginia Tech/Purdue University/XPENG Motors/Nanjing University；repo `linhanwang/Drive-JEPA` root **Apache-2.0** commit `548bb821`，7,258KB/212 stars/12 forks/693 blobs）：
  - **方法**：Driving Video Pretraining（330h：CoVLA/DrivingDojo/OpenScene trainval，front 8-frame 512×256@2Hz）V-JEPA 目标训练 ViT/L（V-JEPA 2 初始化，8×H800 50 epochs≈3天）；perception-free ViT/L encoder + 3 层 transformer decoder（8 queries，单前视 2 帧+ego status）**NAVSIM v1 PDMS 89.0**；perception-based proposal-centric（32 proposals、4 轮 WADA deformable attention、6-logit scorer）+ **NAVSIM v2 simulator MTD 伪教师**（EPDMS θ0.95、anchors `data/8192.npy`、Npseudo 0/1/2/4/8=87.2/87.8/87.7/87.8/87.5，默认 config 4/v1 ResNet yaml 1/v2 ResNet 2）+ momentum-aware comfort 重选；辅助 proposal-centric map/collision loss；planner 训练 **2×A30 20 epochs batch64 lr1e-4**（README 称两 L40S/A30/V100；ResNet 脚本 25 epochs）；
  - **论文结果**：NAVSIM v1 perception-free **89.0**（NC98.7/DAC96.2/EP82.9/C100/TTC95.5）、perception-based ResNet34 **91.5**（98.2/98.0/88.8/99.9/94.2）、ViT/L **93.7**（99.1/98.2/91.4/99.9/96.2；**README abstract 与论文 checklist 写 93.3 冲突**）；v2 ResNet34 **85.4**、ViT/L **87.8** EPDMS；Table6 消融 84.1→85.8→86.1→84.5→87.8；**B2D 论文 Table4 SR 36.82%/DS 64.52/Efficiency157.85/Comfort30.24，但代码/checkpoint 未发布**；无延迟/VRAM；
  - **代码级发现**：① 输入因果无未来帧泄漏（ViT/L/free 只读 `cameras[-1]`/`[-2]` 当前+前帧；target 只 future trajectory 监督；`lidar_pc=[]`；LiDAR helper 注释/未调用）；② **ResNet34 变体实际 4 路环视相机单帧**（`bev_feature_build.py` 遍历 b0/f0/l0/r0，config 注释 `4 surround cameras (1 frame)`），与论文“仅前视相机”不符；ViT/L 只 cam_f0 但 sensor config 仍请求 l0/r0/b0（未用 I/O）；③ v1 ResNet yaml `proposal_num=64/num_pseudo_targets=1`、v2 32/2、论文 32；ResNet 训练 25 epochs vs 论文 20；v1 eval 硬编码作者 `/home/linhan/...`；v2 scripts 无 v1 PYTHONPATH guard；v2 unique name 仍 `pad_feature/pad_target`；④ CWD `./data/8192.npy`、`./vjepa2/configs/eval/vitl/in1k.yaml`、`$NAVSIM_EXP_ROOT/Drive-JEPA-cache/vitl_merge_3dataset_e50.pt`；requirements numpy1.24.0、`mmcv_full==1.7.2`+`mmdet==2.28.2`（cu121/torch2.1 index），`multi_scale_deformable_attn_function.py` 用 `mmcv.utils.ext_loader` 加载 CUDA `ms_deform_attn_*`；ResNet34 `timm.create_model(pretrained=True)` 下载 ImageNet；Python3.9/torch2.1.0+cu121；无 CPU/3090 smoke；⑤ 训练依赖 HF cache `NAVSIM_EXP_ROOT/Drive-JEPA-cache/train_metric_cache[_v2_pruned]` + anchors scores，训练期用 PDMSimulator/PDMScorer 构造伪教师；checkpoint strict `load_state_dict`；⑥ v2 `calibrate_score` 需要 `past_ego_simulated_states/observation_interval/metric_cache` 但 feature builder 不产出（guarded/TODO 未闭环）；⑦ 无视频预训练 recipe；HF cache/权重/metric caches 未核；`setup.py` classifier **Free for non-commercial use** vs `license="apache-2.0"` 冲突；vendored vjepa2 MIT+Apache；⑧ 仅 NAVSIM v1/v2 开环，`b2d_agent.yaml` 指向 PAD baseline、无 Drive-JEPA B2D checkpoint；无 6V/CARLA/work-zone；
  - **S7/S5 判断**：ViT/L 单前视 2 帧 512×256（ResNet34 4 相机单帧），非 6V/fixed-rig/LiDAR；仅 NAVSIM 开环、B2D 未发；老 env mmcv CUDA ext/torch2.1/Python3.9；无延迟/VRAM；只做方法 watchlist；无 S5。

详见 `notes/ad_models/DRIVEJEPA_NOTE.md`。

## 7fk. 本轮新增：Latent-WAM

`test_latent_wam_contract.py` 已运行通过（读 snapshot/论文/代码，CPU only）：

- **Latent-WAM**（arXiv **2603.24581v2**，v1 2026-03-25/v2 2026-10-18，19 页；**ACM MM 2026 Poster**，DOI 10.1145/3767308.3835210；ACM PDF **CC BY 4.0** vs arXiv abs nonexclusive；MAIS-SKL CASIA/重庆长安/中关村学院/清华/国科大/武汉大学；repo `yukki555/Latent-WAM` root **Apache-2.0** commit `504508a7`，42,493KB/15 stars/242 blobs）：
  - **方法**：**SCWE** DINOv2-Base（86.6M）+ 每视角 16 learnable scene queries 压缩图像 patch tokens；训练期从冻结 **WorldMirror**（VGGT 系）2048-d patch 几何特征做 cosine distillation（离线 cache，推理不用）；**DLWM** 训练期因果 transformer + 3D-RoPE，[-1.5,0,2,4]s 四帧（indices 0,3,7,11）teacher-forcing 预测多帧未来 world status/ego command/velocity/acceleration，EMA target encoder（总 191M/可训练 104M），**推理丢弃**；trajectory decoder 4 层 hidden256/8heads/FFN1024，**4 command-conditioned modes**，8 poses@0.5s（4s），按 command argmax 选 mode（mode_logits 返回但未用于选择）；输入 **当前帧 3 相机 cam_l0/cam_f0/cam_r0 224×448**（455×256 resize→center crop，ImageNet norm）+ ego_status8（command4+vel2+accel2），**无 LiDAR/radar**；推理单次 forward；
  - **训练/结果**：论文 32×A100 100ep global batch512 AdamW lr2e-4/wd0.05 warmup+cosine 1e-6 BF16 ~2 天；release launcher 默认 8 nodes×8 GPUs=64 卡 batch8/卡 global512；默认 `all_navtrain_training` 合并 train+val logs 且 5 val batches 来自训练子集非 held-out；public yaml block_causal vs docs released/July block_diagonal（DLWM 推理不用）；**NAVSIM v2 EPDMS 89.3**（NC98.1/DAC97.3/DDC99.6/TLC99.8/EP87.7/TTC97.3/LK97.6/HC98.1/EC87.3）；**HUGSIM 436 zero-shot 45.9 RC/28.9 HD-Score**（非 CARLA 3DGS，paper-only 无代码）；消融 full89.3/无geometry88.3/concat88.0/distill89.3、DINO-Small86.3/Base89.3/LoRA小84.7大68.5、stride 0→8 88.4 vs −3→0→4→8 89.3；**104M 推理/191M 训练；A100 batch1 107ms**（100+6ms）；无本地 GPU/VRAM；
  - **代码级发现**：① 推理仅 current frame index3 三相机 + ego_status，lidar_pc=False，feature/target builder 无未来输入，`predict` 不用 DLWM/WorldMirror/future（无未来泄漏）；② `navsim/evaluate/latent_wam_epdms.py` 单阶段 navtest ePDMS，**强制 CUDA**（无 GPU 抛 RuntimeError），`human_penalty_filter=True` 默认（`--no-human-penalty-filter` 可关），all rows valid=True 无条件，average_all_frames mean(skipna)，额外相邻前帧仅用于 two-frame extended comfort 最后过滤；**CLI JSON `epdms` 打印原始 score 未×100**（README/docs 要 `score×100` 对照 89.3）；无 navhard 两阶段；③ checkpoint `load_model_weights` safetensors/.ckpt `torch.load(weights_only=True)`，只允裸或统一 `agent.model.` 前缀、混合 namespace 报错，校验/可选剔除 target_dino_encoder，`strict_checkpoint=True` 报 missing/unexpected；公开 safetensors 无 optimizer/target encoder；④ DINOv2 默认 HF `facebook/dinov2-base` 下载（可 `DINOV2_PATH` 覆盖）；训练 cache 需 WorldMirror submodule/权重抽 geometry `[N,3,519,2048]`（images uint8 `[N,3,224,448,3]`、ego `[N,8]`、四帧+future traj `[8,3]`），旧 cache 不兼容；⑤ **WorldMirror 许可风险**：root Apache-2.0 不覆盖 submodule；Tencent HunyuanWorld-Mirror Community License 有地域/用途/输出/再分发限制；**NOTICE 明说 released weights 经 WorldMirror feature supervision 训练，权重是否构成衍生是法律问题，公开分发前需法务批准**；ModelScope `Jinhsi555/Latent-WAM`（SHA256 b25a52e3...）/DINOv2/数据许可未核；README clone URL Jinhsi555 vs GitHub yukki555；⑥ 无 HUGSIM/CARLA/B2D/6V/work-zone；
  - **S7/S5 判断**：3 相机 224×448 单帧，非 fixed-rig 6V/无 LiDAR/无 CARLA-B2D/work-zone；eval CUDA only、权重未核、WorldMirror 权重衍生许可风险；104M/107ms 仅方法 watchlist 亮点；无 S5。

详见 `notes/ad_models/LATENT_WAM_NOTE.md`。

## 7fl. 本轮新增：DriveFuture

`test_drivefuture_contract.py` 已运行通过（读 snapshot/论文/仓库文件，CPU only）：

- **DriveFuture**（arXiv **2605.09701v1**，2026-05-10，24 页/7 图；paper **CC BY 4.0**；PDF Preprint/arXiv metadata 无 venue；**NeurIPS 2026 Poster** 页面 `neurips.cc/virtual/2026/poster/149040` 列出；北理工/中科院自动化所/北航/北交大/昆士兰/澳门大学/南洋理工/燕山大学；repo `damonxzhou/DriveFuture` commit `c41dbafe`，2,205KB/0 stars/**3 blobs**）：
  - **方法（论文）**：TransFuser NAVSIM pipeline + 条件扩散 DiT（5 层，默认 100 proposals，8 poses@0.5s=4s）+ 可选外部 **GTRS-Dense** scorer；输入 **2 帧 + 两条 3 相机拼接全景**（front=left-front/front/right-front，rear=left-rear/rear/right-rear，各 **2048×512**）+ ego status，未提 LiDAR；BEV `Z_t∈R^{65×256}`（64 spatial tokens + ego token）；`K=16` future queries 由 `Z_t+E_tau` 预测未来 latent；**Future Alignment Adapter** 单层 MHCA 对 stop-gradient GT future BEV token bank 做 grounding，**LatentAlign** sigmoid 课程 `alpha(e)=1-sigma(beta(e-e0))` 从 grounded 过渡到预测 future，推理旁路 adapter 只用 predicted future latent；**PFG** CFG 三支（unconditional/kinematic 恒加速/Tweedie 自洽轨迹），`w_kin=1.5, w_tw=2.5, rho=0.7, nu=0.3`；训练 **8×NVIDIA 5090**、100–130 epochs（主文100）、Adam lr1e-4、batch16/step+grad accum5、bf16、grad clip1.0、λplan=λbev=10、`tf=1.5, qs=16, e0=0.83`；
  - **结果**：**NAVSIM-v2 navhard EPDMS 55.5**（NC90.6/DAC87.5/DDC94.1/TL99.1/EP84.6/TTC88.8/LK58.3/HC93.5/EC45.6；with GTRS-Dense；无 scorer full 消融34.6；两阶段 s1×s2）；**NAVSIM-v2 navtest corrected EPDMS 89.9**（legacy EPDMS*86.4；NC98.8/DAC99.1/DDC99.6/TL99.9/EP86.6/TTC98.4/LK96.4/HC98.3/EC74.8）；**NAVSIM-v1 navtest PDMS 90.7**（NC98.8/DAC99.1/TTC95.4/Comf100/EP84.2）；超参 tf 0.5/1.0/1.5=30.2/31.2/34.6、qs 4/16/64=28.2/34.6/33.7、e0 0.75/0.83/0.95=29.2/34.6/28.9；**无参数/延迟/VRAM 报告**；
  - **仓库/许可/可审计性**：repo 仅 3 blobs：README.md（3483B）、DriveFuture.png（1,016,001B）、**assets/submission.pkl（2 字节 CRLF 空占位）**；**无 LICENSE（GitHub null）/无源码/config/权重**；README 写 `TBD: Code and checkpoints will be released soon` 且 Getting Started 缺失残留 `ing started from NAVSIM environment preparation]`；无法验证因果推理（adapter bypass/PFG/GTRS 调用/输入预处理/checkpoint/复现/许可）；论文说推理不用未来观测/GT 轨迹，训练用 stop-grad GT 未来观测 + GT 轨迹/kinematic + LatentAlign，navhard Stage2 合成观测是 benchmark 协议非模型输入；55.5 依赖外部 GTRS-Dense scorer；EPDMS corrected vs EPDMS* 口径；
  - **S7/S5 判断**：无 code/weights/LICENSE；2 帧+6 相机拼接全景 2048×512，非 S7 fixed-rig 6V/无 LiDAR/无 CARLA-B2D/work-zone；无参数/延迟/VRAM；只做 future-conditioned latent world model + LatentAlign/PFG 方法 watchlist；无 S5。

详见 `notes/ad_models/DRIVEFUTURE_NOTE.md`。

## 7fm. 本轮新增：MOVER

`test_mover_contract.py` 已运行通过（读 snapshot/论文事实，CPU only）：

- **MOVER**（arXiv **2611.30022v1**，2026-11-23，21 页；cs.CV/cs.RO；paper **arXiv nonexclusive-distrib 1.0**；arXiv metadata 无 venue；UT Austin + ETH Zurich；**无官方 code/weights/project page**，GitHub search `MOVER Planning Beyond Motion` total_count=0）：
  - **方法**：在 ResWorld residual BEV world model 上加互补 **event-routing**；N=8 learned spatially grounded events + soft spatial masks（非检测框/语义类）pool ego-aligned history；训练期 **history-occlusion teacher** 从 shared history attention 删一个 past frame（保留 current）测 event contextual representation sensitivity `v_j` 与 pooled temporal residual `d_j`，`c_j=z_j(v)-βz_j(d)`（β=1，scene 内标准化）定义 teacher priority；**student router** 从 unperturbed history 单次前向预测并 KL 蒸馏（λ_KL=1e-3，teacher 无推理成本）；同一 fixed-mass 分布（ρ=0.25）缩放低秩未来 BEV write 与 route/content-compatible trajectory-conditioned event read；loss 加 position + clearance（0.2m margin，λ_clr=20，训练期 future actor annotations；推理不用未来标注）；主 non-⋄ planner 不直接吃 ego status（CAN-bus 仍条件化 BEV encoder），⋄ 加 direct ego status；BEV 200×200/C256/F4/N8；
  - **结果**：nuScenes non-⋄ VAD-style **L2 0.2845m/CR 0.0445%**、UniAD-style **L2 0.5528m/CR 0.1172%**（ResWorld 0.35/0.07、0.65/0.23；UniAD CR 0.23→0.12%，15,357 obs-horizon 中 18 endpoint collisions）；⋄ 0.24/0.03%、0.50/0.09%；**B2D BridgeDrive–LEAD**（CARLA0.9.15，original 220 routes，LEAD expert）seed0 **DS 96.61/SR 90.00%（198/220）**，3-seed **DS 96.52±0.65 / SR 89.85±1.14%** vs uniform 95.92±0.40 / 88.64±0.46%、matched fine-tuning 95.58±0.42 / 88.18±0.79%、published BridgeDrive–LEAD 96.34±0.55 / 89.25%；paired DS vs uniform **+0.60 CI[-0.47,1.67] 不显著**，vs matched FT DS +0.94 CI[-0.15,2.02]，仅 SR vs matched FT +1.67pp CI[0.37,2.97] 排除 0；seed0 22/220 unsuccessful（10%）、vehicle collision 9、pedestrian collision 1、red-light 2、emergency-vehicle yielding 5、runtime termination 2；消融 B0 uniform/uniform 0.6285→B1 0.5842→B2 learned/learned 0.5528 UniAD L2、CR 0.1888→0.1172%；teacher S1 residual-only 0.6314 比 S0 0.6073 更差、S2 sensitivity-only 0.5864 不降 CR、B2 complementary 最好；推理 ResWorld RTX3090 38.4ms→MOVER **42.5ms（+4.1ms，23.5 FPS）/296.3 GFLOPs（+4.3%）**，4090 27.2ms/36.8FPS，Orin-X 70.5ms/1518MB/14.2FPS；
  - **代码/审计**：无 code/weights/checkpoint/project page，无法验证实现/输入/checkpoint/B2D adaptation/复现；teacher 是 model-relative proxy 非 object/causal 标签；Fig1 static actors routing 0.131/0.117 近 uniform 0.125，cohort 增益 broad（static/dynamic/background 全有）非 selective static；fixed-checkpoint route swap 仅 waypoint 8.2mm/1.6mm vs separately trained B0/B2 36.9–75.7mm → allocation 主要训练期 prior；nuScenes 无 seed variance/collision 小 directional；B2D DS 差 CI 跨 0、作者称只比 published mean 高 0.18 DS、非 closed-loop safety gain；无 6V/fixed-rig/CARLA agent/work-zone；方法 watchlist。

详见 `notes/ad_models/MOVER_NOTE.md`。

## 7fn. 本轮新增：EponaX

`test_eponax_contract.py` 已运行通过（读 snapshot/论文/项目页数据，CPU only）：

- **EponaX**（arXiv **2611.35081v1**，2026-11-25，**Technical Report** 31 页/15 图/12 表；cs.CV；paper **CC BY 4.0**；无会议/venue；project page `garlicba.github.io/EponaX`；Horizon Robotics + 南邮/LogicOrigin/南开/港科大/上海创智/IP Paris/NUS/南京大学/湖南大学/Anyverse；repo `GarlicBa/EponaX` commit `2918617e`，1.03GiB/19 stars/485 blobs）：
  - **方法**：**Qwen3-VL-2B** 28 层共享 backbone（总 **3.1B**，移除 aux heads 部署保留 **2.4B**）；输入 **3 历史帧 T0~T-2 × 6 相机 + 结构化导航**，部署策略**不用当前 ego action**（从相机历史推断自车运动）；无 LiDAR/radar；NAVSIM 4 帧@2Hz 512×1024 单 RTX4090；**非对称 tokenization**：front DINO-Tok 2048 tokens→2×2 shuffle **512**，**MVTok** 压缩 5 路 calibrated surround 10,240→**640** tokens（16×；semantic strided-conv + detail pixel-unshuffle + calibration/ray embedding + RoPE cross-view attention；encoder 67.7M/training 104.4M，frozen）；导航 **9 tokens**（1 waypoint+4 link+1 speed+3 separators）经 frozen Qwen3-VL 2B + offline Qwen3.6 35B teacher 对齐（17.0M/20.7M，step678k，frozen）；每帧序列 **N=1163**（9 nav+2 boundary+512+640）；训练期 aux heads **visual 562.0M / depth 109.4M / semantic 58.0M**（Depth Anything 3/SAM3 伪标签，sampled horizon 1–20s，部署关闭）；**~35K h**真实驾驶视频，**1024×H20** 预训练；规划 frozen **WALT trajectory AE**（NAVSIM 4 latent→8 poses/4s；onboard 10 latent→60 poses/6s）+ **TrajDiT R=5 Euler steps** + **TrajLoop**（28 块读 28 层 backbone latest-frame hidden 并跨 flow steps 更新 block-local condition）；NAVSIM SFT + **Flow-GRPO**（只训 TrajDiT，G=8/R=5，4 nodes×8 GPUs effective batch32 scenes，reward `(5p+2c)/7 exp(-d_demo)`，L=L_RL+0.8L_IL，γ=0.6，lr5e-5）；部署 **2 parallel inference replicas on 2×RTX5090** 维持 **10Hz**；onboard 相机 spec front 3840×2160@40fps/side 1920×1536@40fps/rear@30fps/fisheye@40fps，FOV front wide120.3×65.2/narrow30×17/side101.2×80/rear60.2×47/fisheye207×171.6；
  - **结果**：NAVSIM v1 **PDMS 91.9 SFT→92.5 GRPO**（NC99.3/DAC98.9/EP85.7/TTC97.6/C100）；v2 navtest **EPDMS 91.1→91.8**（GRPO NC99.3/DAC98.6/DDC99.8/TLC99.9/EP88.0/TTC99.0/LK98.6/HC98.4/EC83.1）；v2 navhard **combined 48.3**（Stage1 98.4/93.6/99.6/100/84.8/98.4/97.8/97.8/72.9；Stage2 85.9/79.6/89.2/98.7/85.7/81.8/50.7/96.4/65.3）；单轨迹/场景；zero-shot **nuScenes val 150 L2 0.85m/col0.05%**；**Bench2Drive 仅开环 NAVSIM-style transfer L2 1.18m/col1.33%（非闭环 DS/SR）**；真实车上海 4 路线（19.47/19.35/19.63/20.33km）×3 laps≈240km：**64 总干预**（18/16/18/12），~80% 规则相关，**24/570 红绿灯（4.2%）**，导航遵循 ~98%，**12 safety-related（pooled ~5/100km；R1 10.3，R2/R3 3.4，R4 3.3）**；消融：无 ego action 真实车 R1 startup 13.3→91.5%、brake/avoid 3.4→48.0%、干预 63→8（NAVSIM v1 90.7→90.2、navhard 39.1→40.8）；全 28 层 vs 末层：90.3/40.3/startup 89.9/brake 76.3/干预 9 vs 90.2/39.8/20.4/0.0/干预 76；current-frame sup 91.0→91.3 PDMS、44.0→44.5 navhard、干预 13→8；long horizon 1s/1–10s/1–20s 导航 86/94/96%、红绿灯 76.2/85.7/95.2%、干预 23/9/5；TrajDiT/TrajLoop/TrajAE PDMS 91.1→91.4→91.9；
  - **仓库/许可/部署审计**：repo 仅静态 React/Vite 项目页（app 77 files ~0.7MB，public 400 files ~702.5MB 视频/海报/遥测/地图），**无 LICENSE（GitHub null）/无 model code/config/checkpoint/weights**；`app/benchmark-data.ts` 数值与论文 Tables 5–8 一致；`app/publication.ts` 15 作者/11 单位仅 Paper+HF paper links；`app/demo-manifest.json` 41 demo drives（city_10 poster-only）；HF API 超时未核；paper CC BY 4.0 但 repo 无 LICENSE/NOTICE，FigS1 map imagery Gaode Maps + road geometry OpenStreetMap ODbL 归属，asset/权重复用需澄清；无法审计推理/checkpoint/training/data consent/privacy；own 6 相机 onboard rig 非 S7 fixed-rig 6V（FOV/分辨率/标定嵌入不同）、3 帧、无 LiDAR/radar、不用当前 ego action；2×RTX5090 10Hz 未报分阶段 ms/VRAM；Bench2Drive 仅开环、R1 ablations 单圈非配对；无 CARLA/B2D closed-loop agent/work-zone/S5；工程/方法 watchlist。

详见 `notes/ad_models/EPONAX_NOTE.md`。

## 7fo. 本轮新增：DriveDistill

`test_drivedistill_contract.py` 已运行通过（读 snapshot/论文事实 + 源文件，CPU only）：

- **DriveDistill**（arXiv **2612.21380v1**，2026-12-14，20 页/12 图/5 表含附录；cs.CV；paper **CC BY 4.0**；无 venue/录用声明，citation unpublished manuscript，project page `drivedistill.github.io`；CMU；repo `jehrenstonemann/DriveDistill` commit `a26affaa`，**Apache-2.0**，99,652KB/581 blobs/2 stars/0 forks）：
  - **方法**：统一 VLA 蒸馏：多级离线蒸馏（visual/query/waypoint + language CE/KL）+ **on-policy action correction**（30 条 B2D 路线/10 场景族，TM seeds 1/2 收集学生 rollout，冻结教师仅重标注；≥0.5m 分歧、速度≥0.1m/s、5%/epoch，只更 driving adaptor lr1e-7、3600 steps、λ0.2、落差≤0.5%）+ 冻结驾驶策略训练独立 post-hoc language branch（2 GPU×10 epochs、batch24/GPU、CE+offline KL0.8+on-policy prefix KL1.0，τ1.0，语言不改驾驶轨迹）；SimLingo 学生 **EVA-02-Base**（`eva02_base_patch14_448`，timm `pretrained=True`）+ **12 层/512 hidden Llama tiny** driving transformer；vision-only **137.63M** / vision+language **535.22M** vs 教师 **957.20M**；OmniDrive 学生 111.74M/162.67M vs 7,203.88M 教师；
  - **结果**（论文报告，未复现；**B2D 旧 220**，CARLA0.9.15，A40 延迟）：SimLingo 教师 **87.75 DS / 70.91% SR / commentary 85.35 / 1055.23ms**；DriveDistill V+L **87.08 / 65.91% / 81.42（95.4%）/ 233.05ms（4.5×）**；vision-only **87.08 / 65.91% / 17.48ms（60.4×）**；消融 GT-only 82.02/58.64/77.45→offline KD 85.35/64.55/79.36→on-policy KD 87.08/65.91/81.42；OmniDrive nuScenes **开环** L2 0.33→0.34m、collision 0.30→0.31%、ROUGE-L 0.2244→0.2439、Token-F1 0.3664→0.3911、BLEU-4 0.0601→0.0796，A40 延迟 4760.55→590.88ms（8.1×）/vision-only 385.85ms（12.3×），无 OmniDrive CARLA；
  - **代码/审计**：repo 完整 SimLingo training/on-policy/language/CARLA agent/eval + OmniDrive nuScenes 代码，但 **0 权重/checkpoint/数据文件**；教师 `epoch=013.ckpt`、EVA-02 ImageNet、SimLingo 数据（**Wayve 非商用**）、语言标签外供，项目页仅 GitHub、HF 未核；bundled B2D **CC BY-NC-ND 4.0**；学生 agent 继承**单前视 1024×512 FOV110 @[-1.5,0,2.0]**、硬编码 K/外参、底部 30% crop，**无 6V/LiDAR/radar**；默认 220 split XML 与 `bench2drive220.xml` 完全一致（**旧 220，非 0.0.4**）；论文附录称严格加载但 agent `load_state_dict(sd, strict=False)` 只打印 missing/unexpected，`train_distill._load_initial_weights` 也 strict=False（零交集才抛错）；论文复现 SimLingo 教师 87.75/70.91 高于此前公开数字（85.07/67.27 等），无 checkpoint 无法核验；A40 延迟非 3090，无 VRAM/训练成本；无 work-zone/S5；方法/效率 watchlist，非 S7 可部署。

详见 `notes/ad_models/DRIVEDISTILL_NOTE.md`。

## 7fp. 本轮新增：BridgeSim

`test_bridgesim_contract.py` 已运行通过（读 snapshot/论文事实 + 源文件，CPU only）：

- **BridgeSim**（arXiv **2604.10856v1**，2026-04-12，26 页；cs.RO；**CoRL 2026 accepted**；paper **CC BY-NC-SA 4.0**；UCLA/UCSD/Qualcomm；repo `VAIL-UCLA/BridgeSim` commit `d8495aff`，GitHub size 69,193KB，**2,440 blobs / 107.4 MB tree**，58 stars/2 forks）：
  - **平台**：**MetaDrive + ScenarioNet** 非 CARLA 跨模拟器 OL/CL 评测平台；converter 支持 OpenScene/NavSIM、Bench2Drive、nuScenes、Waymo；**NavHard 421 / WOMD 400 / nuScenes 143** 场景；10Hz `sim_dt=0.1s`、open/closed-loop、Pure Pursuit/PID、`--replan-rate`（论文 NavHard 表 rr5/2Hz、8s，长时域 4/8/12/16s）；traffic modes 仅 `no_traffic/log_replay/IDM`，adversarial 由 vendored **ADV-BMT** 离线扰动生成（无 runtime adversarial traffic mode）；BaseAdapter 默认 6 相机 1600×900 FOV70/110 + third-person 900×900，但 `EnvironmentManager` 只创建单一 `RGBCamera 900×900`、capture 只 setFov 不设 width/height（靠 adapter crop/resize）；可选 runtime `ray_lidar`（2D 720/50m）与 `point_cloud_lidar`（200×64/90°），**无 radar**；渲染非 CARLA/S7 fixed-rig；
  - **方法/结果**：OL-CL gap 分解为 observational domain shift + objective mismatch（OL 策略学到有偏 Q 估计器）；TTA = flow-matching observational calibrator + **truncated Q-value** `Qhat=R_k+γ^k E[V(s_t+k)]−γ^H E[V(s_t+H)]` + **adaptive replan**（保留旧计划余段除非新候选 shared-horizon Q 更高）。论文 NavHard Table4（rr5/8s）：Human 91.14/91.96、UniAD 31.00/57.55、VAD 26.25/57.60、DiffusionDrive 43.29/69.70、DDv2 29.81/62.01、RAP 52.08/72.41、LEAD 26.34/54.02、TransFuser 41.46/68.17、LTF 50.10/69.29、DrivoR 42.79/66.54、OpenPilot 64.75/79.50、Alpamayo-R1 37.78/64.69；TTA **DiffusionDrive 67.84/79.77（+24.55 DS）/ DDv2 61.46/76.86（+31.65）/ RAP 80.92/91.68（+28.84）**；Reactive Table2：IDM TTA +17.4/+22.0/+19.1 DS（62.68/53.96/79.07），Safety-Critical +16.3/+19.5/+14.1 DS（55.02/47.64/65.94）；README leaderboard LEAD 55.61/71.49 且不列 TTA，与论文表不一致；
  - **代码/许可/审计**：**无根 LICENSE**、GitHub API license null，README 称 Apache-2.0 而 `setup.py` classifier 称 MIT；nested `bridgesim/modelzoo/bench2drive/LICENSE` **CC BY-NC-ND 4.0**，metadrive Apache-2.0，Alpamayo 外部 submodule；论文 CC BY-NC-SA 4.0；HF `sethzhao506ucla/BridgeSim` 链接但 API 超时未核/未下载；`docs/TTA_module.md` 仅 74B 占位、README 未勾 TTA/adversarial，但 `TTA_scorer.py` 存在（`--trajectory-scorer tta`；plan continuity 重打分 + 未来 agent 线性外推碰撞/TTC + 折扣 EPDMS-like 分数 `((COL×DAC×DDC×TLC)×(5EP+2LK+2HC+2EC))/11`，gamma0.99），**不是论文 Eq.6 字面 truncated Q 学习器**；BEV flow-matching calibrator 代码存在（`--enable-bev-calibrator`，UniAD/VAD 256ch/200×200，DiffusionDrive/V2/Transfuser 512ch/8×8，需外部 checkpoint），docs/evaluation README 仍写 flow matching 未实现（过时）；CLI traffic choices 无 adversarial；顶层仅 1 个单测 `test_ego_progress_normalization.py`；依赖重（mdsn Python3.9/torch2.7.1+cu118/numpy2.0.2/cupy/nuplan_devkit/Panda3D headless OpenGL；b2d Python3.8/torch2.4.1+cu118），GPU+外部数据/权重；无法本地运行；TTA HC/EC 部分下降；无 work-zone/S5；环境/方法 watchlist，非 CARLA/S7 替代。

详见 `notes/ad_models/BRIDGESIM_NOTE.md`。

## 7fq. 本轮新增：Reins

`test_reins_contract.py` 已运行通过（读 snapshot/论文事实 + 源文件/脚本/route 列表，CPU only）：

- **Reins**（arXiv **2612.22840v1**，2026-12-14，26 页；cs.RO；paper **CC BY 4.0**；无 venue，README citation to appear；valeo.ai/APTIKAL-LIG-UGA；project page `valeoai.github.io/Reins`；repo `valeoai/Reins` commit `1b7b58b`，**MIT**，105,461KB/**523 blobs/13.9MB tree**，1 star/0 forks）：
  - **方法/平台**：agentic autonomous driving harness，不训练模型；让 frontier coding agent CLI（Claude Code / OpenAI Codex / Google Antigravity `agy`）驱动 CARLA 0.9.15。CARLA 同步 20Hz 但**每 tick 暂停**等 agent；probe daemon 通过 MCP server `carla` 暴露 `probe/read/write_script/run_script`，关闭 agent 内置 shell/文件/网络工具；`percept` 返回 ego speed/IMU/GNSS + 稀疏 route + 相机图；`apply_plan` 发 ego-frame waypoints + target speed + burst ticks + 强制 `why` 理由，PID 跟踪；`clearance` 算车体/扫掠路径间距；`hold`/`set_control` 等。三文档（driving_loop/operator_guide 6,252 words/protocol）解释车体/控制器（front 2.44m/rear 2.45m/halfwidth0.92m；CAM_FRONT x=-1.5m 保险杠后~3.9m；lookahead lag~0.2m；waypoints 2–3m 间距超 burst 10m）和规则；控制说明比感知更关键（Sol dev10 harness-only 59.3→full guide CAM 79.8 / GT 55.0→99.7；3行 waypoint 控制 79.0/92.7）。感知档 `cam/depseg(Depth Pro 2+SAM 3)/bev(TransFuser v6 vision-only boxes/BEV，丢弃其规划，LiDAR/radar dummy0)/gt(特权参考)`；代码沙箱禁止 subprocess/fork/spawn/网络（仅感知服务）。
  - **传感器**：默认 **4 相机**：front 1024×512 FOV110 @(-1.5,0,2.0)；FL/FR 800×450 FOV90 yaw±60 @(0.5,∓0.5,1.7)；back 800×450 FOV110 @(-1.5,0,1.7)；`TFV6_CAMERAS=1` 时 6 个 384×384 FOV60 LEAD 环视替换 FL/FR → **8 相机**（paper Table1），默认 percept 子集 4 路；**无 LiDAR/radar**；非 S7 fixed-rig 6V。
  - **结果**（论文报告，未复现）：B2D 220 **Reins+Gemini 4 Neon 94.52 DS/83.18% SR**、GPT-6.2 Sol 87.10/69.55、Claude Opus 5.5 82.94/56.36（vs MCL-VLA 92.59/80.76、TFv6 cam-only 91.60）；F2D 100 对（Town13，held-out）：Gemini in-dist HM 88.2→gen **89.4（+1.4%，唯一 sensor 方法不降，sensor SOTA）**、Opus 76.5→73.3（−4.2%）、Sol 79.2→72.3（−8.8%）、BridgeDrive LiDAR 93.3→78.3（−16.0%）、TFv6 91.7→74.8（−18.4%）、MCL-VLA 84.7→72.3（−14.6%）、特权 PDM-Lite 96.3→94.6（−1.7%）；dev10 感知/文档消融、blind→sighted Gemini（B2D 87.8→94.5；F2D gen HM 76.7→86.9）、sway 35–48cm vs scripted22cm。
  - **成本**：dev10 2–20M tokens/route、7–41s/decision；BEV all220 5.7–19.5min/route；96.5–98.2% tokens 重复读缓存上下文；off-board vendor云；论文自述实时仍差数量级。
  - **代码/许可/审计**：① **B2D setup 钉 commit `7ec25d1c`（"Release Bench2Drive 0.0.4"）却 split `leaderboard/data/bench2drive220.xml`**；该 XML 与旧220 route IDs 220/220 一致，与 `bench2drive_0.0.4_val.xml` 仅 **2/220** 重叠 → Reins B2D 结果是**旧 220**，不能与 0.0.4 表混比！② F2D vendored MIT 200 route XML/leaderboard/scenario_runner/maps 但需单独 **12.8GB 定制 CARLA build**（30 novel assets；stock 0.9.15 静默替换 blueprint），held-out，无 tick cap/慢速罚 DS/outside-lane 不计 SR/route point≤200m；speed-limit .npy 75MB 由 setup 取/生成；③ 无权重，需外部已登录 agent CLI/API + 外网，图像/传感器外发；Depth Pro2 research-only、SAM3 gated HF token、LEAD/TFv6 checkpoint 外部条款、B2D CC BY-NC-ND 不重分发；④ `FAIL2DRIVE.md`/`driving_loop.md` 引用不存在的 `scripts/run_eval.sh`/`docs/HANDOFF.md`/`docs/OPERATOR_GUIDE.md`；⑤ 无本地 CARLA/GPU/API/权重运行；非 S7/S5 可部署，仅 agentic upper-bound/失败分析/长尾标注/F2D 协议 watchlist。

详见 `notes/ad_models/REINS_NOTE.md`。

## 7fr. 本轮新增：KKT-Driving

`test_kkt_driving_contract.py` 已运行通过（读 snapshot/论文事实 + 源码/results，CPU only）：

- **KKT-Driving / KKT-Drive**（arXiv **2612.22782v1**，2026-12-14，40 页；cs.RO；paper **arXiv nonexclusive-distrib 1.0**；无 venue；北航杭州国际创新研究院/清华车辆学院/港城大；repo `lechenh/KKT-Driving` commit `47369611`，834KB/**24 blobs**，2 stars/0 forks，**GitHub license null/无 LICENSE**）：
  - **方法**：训练期非对称学习；**显式可微安全监督 DAC/NC/TTC**：KKT 启发边界敏感/远场梯度衰减/有界激活；ego-frame 41 插值步，道路 SDF softplus、SAT collision gap×责任权重、制动 TTC `stopping=0.5*closing+closing^2/8`、softmax worst τ0.1 聚合；**near-optimal 专家选择**：PDMS≥99/100 且距最高≤0.25pp 内选 raw mean L1 最小、平局保 nominal best、无则 human fallback（Stage II 98,795 替换/2,133 保留 human）；无额外推理参数/开销、无 KKT solver/独立 progress loss；Stage I coefficients (DAC/NC/TTC)=(0.2752,0.1626,0.000933)，Stage II=(0.8256,0.60,0.0025)。
  - **架构/训练**：NAVSIM v1 Drive-JEPA planner：2 帧前视 256×512 → 冻结 ViT-L 128 tokens + ego status8 → 3 enc/3 dec（hidden256/8 heads/FFN1024/8 queries；sigmoid-L1 attention；末层冻结二阶协方差），8×3@0.5s=4s；总 **310.12M**，planner/head **5.83M 可训（1.88%）**；100,928 NavTrain/2,308 val；FP32 batch32 AdamW lr1e-5→1e-6 wd1e-4 clip1 seed20261202，**单 RTX3090 24GB**。代码推理仅吃缓存 `img_feat[B,128,256]+status_feature[B,8]`，输出 `[B,8,3]`。
  - **结果**（论文/JSON，未复现）：NAVSIM v1 NavTest 12,146 scenes **PDMS 92.2628**（NC98.4275/DAC98.6168/TTC94.7225/EP89.1174/Comfort99.9259/DDC96.9908，zeros347、below50 370、below80 844、recovered109、new_zero62）；Stage I epoch2 91.3940、anchor 90.4278；`train_*.json` IL0.3387→0.3157→0.3049、total0.6111→0.5708→0.5506、peak VRAM~3.33GB、epoch 507/623/577s（缓存 planner 训练）；消融 human no/full safety 89.95→91.26（+1.31）、near-opt 88.48→92.26（+3.78），正交互 **+2.47pp CI[1.76,3.24]**；near-opt δ0.25 92.2628 vs strict 92.0517/random 90.7335/highest 92.1650（对 highest CI 跨0）；softplus92.26 vs hinge91.94/squared91.40；softmax worst92.2628 vs LogSumExp91.4066；LTF 跨架构 3-camera 84.15→88.21（2 epoch/stage，配置与主表 1C 不同）。
  - **代码/许可/审计**：repo 只发 planner/缓存训练/smoke；**README+SHA256SUMS 列 `weights/{anchor,stage1,full,covariance}.pt` 与 hash，但 tree 无 weights/、无 .pt、无 release/HF 链接，smoke/load_planner strict=True 开箱不可运行**；**无 LICENSE**；无 visual encoder/raw images/DriveSTA expert bank/NAVSIM evaluator；CACHE 要求 visual shards（每512行，img_feat[128,256]/status_feature[8]/trajectory[8,3]）、physical index/NPZ（tracks[41,N,5+]/map SDF/polygon WKB）、experts.npz[98795,8,3]；train.py 硬断言 100928/98795 无子集；README 明说 archived NavTest 含 exploratory comparisons 非新 held-out；无 CARLA/B2D/F2D/6V/LiDAR/radar/work-zone/S5；无本地 GPU/权重/数据；方法 watchlist（训练期安全损失+near-opt 选择，缓存训练 ~3.3GB 显示 3090 级可行但非端到端视觉训练），不改 S7 6V 顺序/S5 教师线。

详见 `notes/ad_models/KKT_DRIVING_NOTE.md`。

## 7fs. 本轮新增：Coarse-to-Refine（C2R）

`test_c2r_contract.py` 已运行通过（读 snapshot/论文事实 + 关键源码/配置/脚本/统计，CPU only）：

- **Coarse-to-Refine（C2R）**（arXiv **2612.04922v1**，2026-12-03，36 页；cs.CV；paper **arXiv nonexclusive-distrib 1.0**；**NeurIPS 2026 Poster**；北航/清华 AIR/中国人民大学/DiDi/中国传媒大学/北航杭州创新研究院；Canyu Chen* 等 12 位作者；repo `Mashiroln/Coarse2Refine` commit `a5796bf`，**Apache-2.0**，405 blobs/235,159 tree bytes；GitHub API 限流，stars/forks 未取）：
  - **方法/训练**：**单次自回归 pass** 轨迹自精炼：`coarse_trajectory` τc → 显式 refinement reasoning（12 类 critical_objects + meta_behaviour + ~100 词 explanation）→ `future_trajectory` τf；推理只消费最终解析出的 τf，无外部 planner/多轮循环。GSRS 数据构造：G1 用 Qwen3-VL-235B 基于 human GT 标 prefix reasoning；I1 warmup SFT；G2 πwarmup 采样候选、NAVSIM scorer 选 refined 目标 τf（refined 平均 PDMS 96.41 vs human GT 94.10，≥95 占 87.99% vs 54.58%）、Qwen3-VL-235B 标 refinement reasoning；I2 C2R SFT。RLVR/SWSAPO：reward 仅来自最终 τf 的 NAVSIM PDMS，GRPO + SAPO-style soft gating + segment weights **coarse 0.25 / reasoning 0.70 / future 1.60**；ADAS 只筛训练场景。模型 **Qwen3-VL-4B**，SFT 两阶段各 3 epochs/effective global batch 32/lr 4e-5 BF16/全模块；RL batch512/G=8/lr1e-6/8 GPU；训练 1×8×H100 node（SFT ~62 H100-h、RLVR ~144 H100-h）。
  - **输入/输出/服务**：**单前视 `cam_f0=[3]`**（其余相机和 LiDAR 全关）+ high-level intent/command + 最近 4 个 ego_status 位姿（1.5 s @2Hz，含当前）；输出 8×3 `(x,y,heading)` @2Hz（4 s）；`variant=navtrain` 用 navtrain_stats mean/std 反归一化，`simscale` raw；解析最终 `future_trajectory`（要求 8 个 finite 3D points），失败/服务器异常 **constant-velocity fallback**。H20 / vLLM 0.26.0 / TP1 / batch1 / greedy max768 / BF16 serial **1.98 s/scene**（Prefix 1.50 s），非 20Hz/onboard。
  - **结果**（论文报告，未复现）：NAVSIM v1 NavTest **PDMS 92.1**（NC98.8/DAC97.9/EP89.0/TTC95.4/C100.0；Prefix baseline 86.5）；NAVSIM v2 NavTest **EPDMS 87.2（† 90.4）**（NC98.9/DAC97.9/DDC99.0/TLC99.9/EP91.1/TTC98.3/LK96.4/C98.3/EC83.2）；NavHard **49.6 EPDMS**（SimScale+scorer；S1 84.5/S2 58.8），非 scorer navtrain **34.0**、+SimScale **42.8**；跨 backbone SFT Prefix→C2R：Qwen3-VL-4B 87.24→88.28、Qwen3-VL-8B 86.19→87.51、InternVL3.5-8B 85.04→87.70。
  - **代码/许可/审计**：① C2R 专用 `navsim_eval/navsim/agents/coarse2refine/{agent.py,trajectory.py,prompt.txt,navtrain_stats.json}`、`run_c2r_pdm_score_evaluation.sh`（`agent=coarse2refine`）、`configs/c2r/{sft_stage1,sft_stage2,train_rl.sh}`、`scripts/serve_c2r.sh`/`rollout.py` 均在；② **docs/quick_start.md、docs/deploy.md 等仍是 Curious-VLA/Qwen2.5-VL-3B 旧内容**并下载 `MashiroLn/Curious-VLA`；`scripts/run_eval.sh` 仍 `AGENT_NAME=navsim_qwen_norm_cot_baseline_agent`/`TEMPLATE=qwen2_vl`；`scripts/run_rl_train.sh` symlink 指向 `configs/curious_vla/train_rl.sh`；复现必须按 README C2R 入口而非旧 docs；③ **repo 无权重/训练数据**，HF `MashiroLn/Coarse2Refine`（navtrain/SimScale RL checkpoints + annotations，103,259/204,393 examples）HF API 超时**未核/未下载**；Qwen3-VL-4B/LLaMA-Factory/vLLM/NAVSIM 条款独立；④ 单前视、NAVSIM v1/v2 only、无 CARLA/B2D/F2D agent、无 6V/LiDAR/radar/work-zone/S5；Agent 依赖 `CuriousVLAClient` HTTP server；未本地跑 CARLA/GPU/vLLM/权重；方法/架构 watchlist，不改 S7 6V 顺序/S5。

详见 `notes/ad_models/C2R_NOTE.md`。

## 7ft. 本轮新增：GaLaDrive

`test_galadrive_contract.py` 已运行通过（读 snapshot/论文事实 + 关键源码/配置/文档/测试，CPU only）：

- **GaLaDrive**（arXiv **2612.22137v1**，2026-12-14，16 页/6 图含补充；cs.CV；paper **arXiv nonexclusive-distrib 1.0**；无 venue；东京大学/西安交通大学/引望智能/北京大学；Sibing Yang* 等 6 位作者；repo `SYangKay/GaLaDrive` commit `fade8450`，157 blobs/75,700 tree bytes，**无 root LICENSE**；README “Anonymous review implementation”；GitHub API 限流，stars/forks 未取）：
  - **方法/架构**：语义高斯隐空间高效 World-Action Model。Gaussian Perception（ResNet-50–FPN，OPUS 初始化）融合当前帧 **8 相机 320×608 + 标定** → 800 seed queries / **28,800 semantic Gaussians**，每高斯 21 属性（position3/scale3/unit quaternion4/opacity1/10 类概率）；GaussianAE 确定性 **512×32** latent（共享 slot embeddings）；WorldDiT 与 ActionDiT 各 **12 层、hidden 768、12 heads**，**单向 MoT**（current→current；future→current/future；action→all），独立 flow times/噪声；世界模型 from scratch 预训练，ActionDiT 从 WorldDiT backbone 初始化；默认推理 **W1/A2**（WorldDiT 在初始噪声时间前向一次缓存每层 K/V，ActionDiT 两次 Euler 更新复用 cache；Gaussian/occupancy 解码仅显式场景输出需要）；无 PDMS RL/learned scorer。
  - **输入/输出**：**当前帧 8 相机**（cam_f0/l0/l1/l2/r0/r1/r2/b0）320×608 + calibration；**42 维 causal ego state**（21 物理值+21 validity bits，含 backward-difference velocity/accel/yaw rate + 4 requested past slots；raw reader 用 4 ego statuses，−2s slot masked）+ navigation command；**无视觉历史**（`history_frames: 0`）；**无 LiDAR/radar**；输出 8×3 `(x,y,heading)` @0.5s（4 s）。
  - **训练/数据/效率**：4 阶段 **8× NVIDIA B200**：Gaussian Perception 12 epochs/global batch64/576,025 frames/108,012 updates FP32；GaussianAE 20 epochs/batch32 BF16；WorldDiT pretraining 100 epochs/batch64；joint fine-tuning 85,109 official navtrain anchors 100 epochs/batch192；perception/AE frozen。OpenScene trainval 2 Hz 对齐 NuPlan-Occ r400：576,025 train frames（1,046 logs）/27,115 val frames（61 logs），10 occupied classes + empty + ignore，grid 200×200×16/0.5m。**421M online 参数、140 ms、1.95 GB peak（单 A100 batch1，image-to-trajectory）**。
  - **结果**（论文报告，未复现）：NAVSIM v2 Navtest（12,146 real，single-stage non-reactive）**EPDMS 90.0**（NC98.3/DAC98.1/DDC99.8/TLC99.9/EP87.7/TTC97.9/LK98.5/HC98.2/EC81.4）；Navhard（450 real+5,462 synthetic，two-stage pseudo-closed-loop reactive）**combined EPDMS 36.7**（Table 1 显示在 S1 行；S1 NC97.6/DAC92.4/EP84.1/TTC96.0/HC97.8/EC74.7；S2 NC81.4/DAC76.4/DDC89.2/EP84.9/TTC79.1/LK52.1/HC96.4/EC59.9）；未来 occupancy validation mIoU **12.55/11.58/10.59/9.37%**（1/2/3/4s）vs occupancy baseline 10.26/8.23/6.56/5.29%；消融无 world loss 33.2/88.3（Navhard/Navtest）、无 scene repr 17.8/68.3；W1/A2 36.7/90.0@140ms vs W2/A2 36.8/90.2@189ms；Navtest 对比 Drive-JEPA 311M 87.8、Metis 6.1B 89.5、human 90.3。
  - **代码/许可/审计**：① `GaLaDriveAgent` 请求全部 8 相机 `[3]`、`lidar_pc=False`、`requires_scene=False`、8×0.5s；`TokenAwareSceneLoader` 附 `galadrive_sample_key`；`lidar2img→projection_matrices`、`command→navigation_command`；输出 finite 8×3；② `preprocess_cameras` 强制显式 `coordinate_frame`/`undistort`/`native_hw` 与 `output_hw=(320,608)`，含 undistort、864×1600 resize/crop bottom 0.02、RGB norm、投影同步缩放；③ `wam_contract.validate_wam_checkpoint` 要求显式 stage + `model_config.wam` metadata（含 `history_frames=0`/42 维 ego/12L/768/12h 等），world-only 校验完成 100 epochs/schedule/cursor/EMA；`tests/test_wam_contract.py` 覆盖；OPUS init `weights_only=True` strict identity `img_backbone`/`img_neck`；④ 环境 Python3.10/torch2.8.0+cu129、**MMCV 2.1.0 编译算子（非 mmcv-lite）**、C++/CUDA + GLM headers 编译 native aggregation，8 GPU torchrun；⑤ **无 root LICENSE**，`THIRD_PARTY_NOTICES.md` 记 GUSD aggregation notice 引用 upstream `LICENSE.md` 的 **non-commercial research/evaluation use**（上游 license 未包含、repo 未主张替代）；**checkpoints “coming soon” 无权重**（期望 5 个 .pt 文件；repo 无 .pt/.pth/.ckpt；HF 未核/未下载）；⑥ NAVSIM v2 only，无 CARLA/B2D/F2D agent；8 相机 320×608 当前帧非 S7 fixed-rig 6V；无 work-zone/S5；未本地跑 CARLA/GPU/训练/推理；world-action/表征 watchlist，不改 S7 6V 顺序/S5。

详见 `notes/ad_models/GALADRIVE_NOTE.md`。

## 7fu. 本轮新增：DriveRSI

`test_driversi_contract.py` 已运行通过（读 snapshot/论文事实 + 关键源码/配置/脚本/文档，CPU only）：

- **DriveRSI**（arXiv **2612.22613v1**，2026-12-14，18 页；cs.CV；paper **CC BY-NC-ND 4.0**；无 venue/录用声明，project page `driversi.github.io`；复旦/港大/中科大；repo `DriveRSI/DriveRSI` commit `833b899`，**Apache-2.0**，140 files；repo 无权重）：
  - **方法**：单个 **9.9B MoT** 统一 policy（1.76B 提候选轨迹）/simulator（7.18B，从 NAVSIM 微调 Wan2.2-TI2V-5B 初始化，想象候选未来前视 VAE latents）/evaluator（0.82B，预测 6 项 NAVSIM 子分 NC/DAC/TTC/EP/DDC/C）/共享条件编码器（0.14B）；30 blocks，joint attention 24 heads×128 dim；因果 mask 保证 action 不看未来、future 看 action、evaluator 看全部。**Failure Mining + Joint Post-Training**：探测训练场景失败集，policy 用 clipped **Flow-GRPO**（evaluator 同意才保留正 advantage + anchor/consensus），evaluator 在同批候选+想象未来上联合训练，simulator 固定；每轮重挖失败集并提高探索 η 0.3→0.5→0.7；加 SimScale 合成场景得 DriveRSI-Scale。
  - **输入/输出/训练/成本**：front camera（config 256×448，history_num_frames=4）+ ego state + 4 类 command；输出 **8×3 `(Δx,Δy,Δψ)` @2Hz（4s）**；simulator 用 future_image_indices [1,3,5,7] 四未来帧；flow matching 10 action+5 video steps；pretrain global batch128，stage1 16k steps（85/10/5）→90.08 PDMS、stage2 2k（25/15/60）→90.28；post policy LoRA rank16/α32（31.5M params）lr5e-5、evaluator lr5e-6–1e-5、N=8/K=4、每轮2k–5k updates；**8 GPUs×80GB**，预训练~32h、每轮0.5–1天；**A100 BF16 batch1 单轨迹 0.65s/plan**（不生成视频）/best-of-8 **1.9s/plan**。
  - **结果**（论文/README，未复现）：NAVSIM navtest v1 **92.0 单轨迹/92.1 best-of-8**（Scale **92.1/92.2**；NC98.6/DAC99.2/TTC96.1/C100/EP86.1）；v2 EPDMS **91.7/91.8**；navhard two-stage **36.4/40.1**；HUGSIM prechallenge345 zero-shot closed-loop **HD 38.8/45.1**（`before_fixes`/GT nav/非 CARLA 3DGS）。
  - **代码/许可/审计**：① 论文 CC BY-NC-ND 4.0，repo Apache-2.0（含独立 `navsim/LICENSE`）；HF `DriveRSI/DriveRSI` + Wan2.2-TI2V-5B-Diffusers + DINOv2 ViT-S/14 未下载/未核；② `run_planning_eval.sh` 默认 `NUM_CANDIDATES="1 8"`、`NPROC_PER_NODE=8`，需 checkpoint+OPENSCENE_DATA_ROOT+navtest data+metric cache；③ `hugsim/run_hugsim.sh` 默认 8GPU（0..7）×2slots=16 pickle-socket servers，docs ~25GB/server，`wire.py` 映 `cam_f0/b0/l0/r0` 到 HUGSIM CAM_FRONT/BACK/FRONT_LEFT/FRONT_RIGHT；④ `latency.py` 默认 raw 1080×1920；⑤ env Python3.10/diffusers0.36.0/transformers4.55.2/accelerate1.12.0/timm1.0.15/nuplan-devkit v1.2（README 另装 torch2.9.0+cu126）；⑥ 无 CARLA/B2D/F2D/6V/LiDAR/radar/work-zone/S5；未本地运行；方法 watchlist，不改 S7 6V 顺序/S5。

详见 `notes/ad_models/DRIVERSI_NOTE.md`。

## 7fv. 本轮新增：JoLI

`test_joli_contract.py` 已运行通过（读 snapshot/论文事实 + 关键源码/配置/文档，CPU only）：

- **JoLI**（arXiv **2612.17126v2**，v1 2026-12-10 提交、v2 2026-12-14 更新，30 页；cs.CV；paper **CC BY 4.0**；无 venue；Valeo.ai/École Polytechnique/LIGM-CNRS-Univ Gustave Eiffel-ENPC；repo `stephecw/JoLI` commit `55efd407`，**Apache-2.0**，337 files；repo 无权重）：
  - **方法**：双流、动作条件 **RGB+360° LiDAR 驾驶世界模型**；在 LTX-Video 2B / Wan2.1-T2V-1.3B 上 LoRA **rank512/α512** 适配，RGB/LiDAR 共享冻结 backbone、各用 LoRA，新轨迹条件与跨模态 attention 从零训练；**ray-based cross-modal attention** + **trajectory-aligned AdaLN + raxel conditioning** + **ray-local coordinate system**；独立 LiDAR VAE 由预训练 RGB VAE 初始化微调（方位角 circular padding）；λlid=0.5；intermodal drop 随机关闭 LiDAR→RGB cross-attention，使推理可丢弃 LiDAR 分支；推理仅需初始 RGB 图 + 规划轨迹 + caption，**无需观测 LiDAR**；CFG 1.5。
  - **输入/输出/训练/成本**：trajectory CSV 精确表头 `x_m,y_m,yaw_deg`、**57 poses @12Hz（4.75s）**（x前/y左/yaw正向左、相对首帧）；单前视（LTX/WAN/PAI）或 6 视角（MV：front/left/backleft/back/backright/right）；可选自定义 rig JSON；输出 **57 帧 768×448 @12Hz RGB 视频 + 可选 360° LiDAR range images/latents**（`generate.py` 产 `custom_clip000_generated.mp4` + `custom_clip000_lidar.pt`；`--rgb_only`/`--no_lidar_output`）；训练 8×A100 40GB、effective batch32、bf16+grad ckpt+ZeRO-1；nuScenes 6,288 train/1,348 val clips；LTX 30k updates（batch2×accum2，warmup1000）、MV +10k from LTX30k、WAN 25k@384×224+5k@768×448（batch4）、PAI PhysicalAI 62,880 clips(~81.6h)+NCore 150k+cooldown、LiDAR VAE 9k/15k steps；requirements torch2.6.0/diffusers0.33.1/transformers4.52.2/peft0.14.0；**A100 40GB batch1：LTX 43.21s/19.39GiB（LiDAR-off21.82s）、MV 217.65s/19.85GiB、WAN 202.25s/17.64GiB；params 4.36B/3.28B**。
  - **结果**（论文，未复现）：nuScenes short（5,369 clips,25f）/long（1,348 clips,57f）FID/FVD：**JoLI-LTX 6.2/69.9、8.6/93.1；WAN 3.8/59.2、6.2/81.3；PAI 6.7/73.5、9.7/111.5**；long-horizon ADE：**LTX1.07m/WAN0.98m/PAI1.28m**（vs VISTA3.01/GEM4.91/MAD5.62/Epona1.59/Orbis2 1.35）；摘要 FVD59、mean ADE降43%（nuScenes）/22%（WOD）、FVD降34%，360°LiDAR vs RGB-only 质量+13%/轨迹误差−31%；PAI 零样本 WOD(400)/OpenDV(5k)。
  - **代码/许可/审计**：① 论文 CC BY 4.0，repo Apache-2.0，NOTICE LTX-Video-Trainer/Wan2.1 Apache-2.0 + PRoPE/UCPE MIT；HF `stephecw/JoLI` 在 `REPRODUCTION.md` 写 currently private/需 read access（revision `6f6a8ea7...`），未下载/未核；② `generate.py` 严格校验 CSV 表头/57 finite poses/刚性 4×4 rig，ffmpeg `scale=768:448`，默认 `example_rig.json` 或 `physicalai_rig.json`；③ 配置 `ltx.yaml` dual_branch_rgb_lidar/raxel_dim128/lidar_loss0.5/cross_attn_identity/30k；`wan-low/high` 25k+5k；`mv.yaml`；`pai-150k/cooldown`；④ 论文脚注“upon acceptance”与已放代码/私有 HF 状态不一致；数据集 nuScenes/OpenDV/Waymo/PhysicalAI 各自条款；⑤ **不是规划/控制策略，无 CARLA/B2D/F2D 闭环**；单前视或 6 视角 nuScenes 风格 768×448/57帧@12Hz，非 S7 fixed-rig 6V 1600×900+LiDAR/radar；未本地运行；世界模型/合成数据 watchlist，不改 S7 6V 顺序/S5。

详见 `notes/ad_models/JOLI_NOTE.md`。

## 7fw. 本轮新增：DriveMoT

`test_drivemot_contract.py` 已运行通过（读 snapshot/论文/项目页事实，CPU only）：

- **DriveMoT**（arXiv **2612.12541v1**，2026-12-08，26 页；cs.CV；paper **CC BY 4.0**；无 venue；Uber AV Labs；**无公开 repo/code/weights**，项目页仅论文/作者页）：
  - **方法**：Heterogeneous MoT WAM：video expert 从 **Wan2.2-TI2V-5B DiT** 初始化（30 blocks，token dim3072，FFN14336，24 heads×128），action expert 同 30 blocks 较窄（dim768，FFN3584），冻结 causal video VAE（16× spatial/4× temporal，latent 30×52，patch2×2→390 tokens）+ umT5（512×4096）；**plug-in training-only visual expert** 在 blocks `S=(11,13,15,17,21)` 读取未来 video/action states，预测冻结 **DINOv3** patch features（15×26，λvis=1.25）或 **DVGT-2** metric depth（288×512，λvis=0.75）。backbone 从不读取 visual expert，故推理时可省略、无额外输入/延迟。
  - **输入/输出/训练/推理**：5 帧前视相机 **480×832 @0.5s** + umT5 + ego speed/history → 8 future frames + **8×3 waypoints @0.5s（4s）**；无 LiDAR/radar、无环视。两阶段 global batch512：Stage1 visual world adaptation 80k steps（`LFM,v+λvis Lvis`，无 action expert/ego pose）；Stage2 world-action 50k steps（`Ltotal=LFM,v+λa LFM,a+λvis Lvis`，action expert action-source projections zero-init）；lr video/visual 1e-4、action 5e-5。推理 3 Euler steps、无 CFG，history K/V 跨步复用：**1×H100 batch1 216ms/46.0 TFLOPs per decision**（recomputed 302ms/82.3）。
  - **结果**（论文，未复现）：NAVSIM navtest v1 PDMS **Base 91.5 / Depth 92.2 / DINO 92.1**；v2 EPDMS **90.9/91.3/91.4**；NavHard two-stage **39.9/40.5/41.0**（+1,000h PAI 无轨迹视频 DINO **43.9**，+7.1% rel；Base 42.4）；HUGSIM zero-shot closed-loop HD **48.3/49.3/50.2**；nuScenes zero-shot open-loop L2 0.90m/碰撞 0.04%（DINO）。
  - **审计**：arXiv abs/项目页/论文均无 GitHub/HF/code/checkpoint 链接；paper CC BY 4.0 无 repo license，基础/教师模型条款未核；单前视 480×832 无 6V/LiDAR/radar；仅 NAVSIM/HUGSIM（非 CARLA 3DGS）/nuScenes open-loop，无 CARLA/B2D/F2D agent/work-zone/S5；216ms H100 非 20Hz；未本地运行；方法 watchlist，不改 S7 6V 顺序/S5。

详见 `notes/ad_models/DRIVEMOT_NOTE.md`。

## 7fx. 本轮新增：RELACS / COCA

`test_relacs_contract.py` 已运行通过（读 snapshot/论文/源码/文档，CPU only）：

- **RELACS / COCA**（arXiv **2612.10382v1**，2026-12-07，18 页；cs.CV；paper **CC BY 4.0**；README 标 **ACCV 2026**；Koç University/KUIS AI Center/港大/港中大；repo `eraycakar/relacs` commit `20a3c0ee`，**MIT**，36 files；`cosmos_tokenizer/` Apache-2.0；COCA 数据集 MIT per README；RELACS checkpoint 含 Cosmos 衍生权重按 **NVIDIA Open Model License**）：
  - **COCA 数据集**：CARLA v0.9.15、Town13 CarlaGarage routes，**10,367 clips**（24–120 frames @4FPS），每类 50 条路线；每条路线 5 个 rollout = PDM-Lite 特权专家 + 4 种干预（直行/左转/右转/全油门）；覆盖专家到碰撞/越界/违章。train.json 每帧 `[timestamp,distance,penalty,[infractions]]`；test.json 每 clip `distance_covered/infraction_penalty/state_value/infractions`。
  - **RELACS 模型/训练**：Cosmos-0.1-Tokenizer-CV8x16x16 → linear 16→64 → 因果 GPT-2（12 层/dim64/8heads）→ 4 个 MLP 头（distance covered、infraction penalty、state value、6 类违章）；state value `(r0+r0r1+r0r1r2)/3`（H=2，按 8 帧偏移）；仅视觉观测，无特权信息/未来视频预测。每视频 5 个重叠 4s 段；官方默认 16-frame segments、48-frame window 分 5 个重叠段 stride8，50 epochs、Adam lr1e-4、batch8 videos/GPU，**2×L40S**；loss `0.5L1(distance)+0.5L1(penalty)+L1(state_value)+0.5BCE(infractions)`；Python3.10/torch2.5.1+cu124/transformers4.47.0；Cosmos encoder **0.07s/segment** vs per-image DINOv2 0.12s。
  - **结果**（论文/README，未复现）：零样本真实 Nexar ρ/τ/Δr **RELACS 0.33/0.27/0.51**（Vista 0.09/0.08/0.17、InternVL 0.15/0.14/0.21）；MM-AU **0.43/0.35/0.76**（Vista 0.12/0.10/0.23、InternVL 0.38/0.35/0.73）；消融 full COCA vs expert-only Δr 0.39 vs 0.21，Cosmos video 0.39/0.57 vs per-frame DINOv2 0.29/0.50；数据筛选：RELACS top50% 子集训练 TransFuser++/BridgeDrive 在 Bench2Drive 保持/超过全量 BC，低比例优于 random/InternVL；top50% 平均速度低~29%/转向幅值低~12%（下游 BC 用外部 32 GPU）。
  - **审计**：repo 无 `.pt/.pth/.safetensors`/数据；HF `relacsdataset/COCA`（~45GB archives）与 `eraycakar/RELACS` `relacs.pth`、外部 `nvidia/Cosmos-0.1-Tokenizer-CV8x16x16`（需 accept license/HF login）未核/未下载；`src/model.py` `RelacsModel` 要求 `num_frames%8==0`、prepend blank frame、`torch.load(..., weights_only=False)` 加载 `checkpoint["model_state_dict"]`；`scripts/download_dataset.sh` 下载/解压 HF COCA；`docs/TRAINING/EVALUATION` 定义采样/损失/paper/windows 协议；**RELACS 是视频奖励/行为评估器，不是规划器/控制器**，无 CARLA agent/route/scenario/6V/LiDAR/radar/work-zone/S5，Bench2Drive 下游 BC 代码不在 repo；未本地运行；数据筛选/奖励模型 watchlist，不改 S7 6V 顺序/S5。

详见 `notes/ad_models/RELACS_NOTE.md`。

## 7fy. 本轮新增：DriveSurgeon

`test_drivesurgeon_contract.py` 已运行通过（读 snapshot/论文/项目页事实，CPU only）：

- **DriveSurgeon**（arXiv **2612.16385v1**，2026-12-10，8 页；cs.RO；paper **arXiv nonexclusive-distrib 1.0**；无 venue；南洋理工大学/香港中文大学；项目页 `lzrbit.github.io/DriveSurgeon/` 链接 GitHub `lzrbit/DriveSurgeon` 与 HF dataset `lzrbit/DriveSurgeon`，但本轮 clone 超时，**repo commit/tree/LICENSE/HF 数据未核**；无本地运行）：
  - **方法**：LLM coding agent 在 sandbox 中做权重空间编程（WSP）：读取可编辑权重 θ_e、记录 features R 与 rollout 结果，闭式用 NumPy/SciPy 写少量权重修改 Δ（无梯度、无失败场景专家动作）；只经沙箱外 broker 发 `regress/replay/rollout` 请求（预算 **30 requests、每次≤20 routes**，hash-chained ledger）；隐藏普通帧回归测试（route-point TV≤0.3、Q99 position≤1m、speed≤2m/s、brake flips≤2%）+20 条普通练习路线 retention 门控（最多1失败）通过才替换权重，否则保留原权重。
  - **设置/结果**（论文，未复现）：CARLA **0.9.15**+Bench2Drive leaderboard、vision-only **TransFuser v6（69M params，6层 decoder，10 route+8 speed classes，91.6 DS）**、cut-in-and-brake；练习 14 cut-in+20 普通，held-out 12 cut-in（Town05/Town10HD）+141 普通（六 towns）；主 session 改 **265/69M** 权重（speed head 从未激活 hidden unit5→cut-in detector 接刹车）；held-out cut-in **3/12（25.0%）→10/12（83.3%）pass1 / 9/12（75.0%）pass2**（7 fixed/0 broken p=0.016；DS **66.0→93.3**，collisions **9/12→2/12**）；141 普通路 **132/141（93.6%）**、DS **96.2**、blocked 6/141、median route-time ratio 1.00、无 reproducible regression；对照 random 2/12、WSP scenario-only 6/12 & 100/141（DS88.4，27.7% stalled）、cheaper gpt-6.1-sol 改 473,609 权重→7/12 & 134/141；MetaDrive localization drift 18 sessions：with retention（5）**21.0→42.9% / clean 98.8%**，no retention（7）56.0/68.9，random 11.3/63，fine-tuning 10/50/400 labels drift54/72/65 clean62/84/75。
  - **成本/许可/审计**：主 CARLA session **3.1h**（12 requests/86 route runs/20.4M input tokens mostly cached/105k output tokens）；其他 CARLA **3.9–6.6h**、MetaDrive 0.5–1h；editor **gpt-6-astra**（主）/**gpt-6.1-sol**（cheap）；外部 LLM API+broker/sandbox/CARLA rollouts 必需；仅一个 failure class/两模拟器/session 少/LLM 输出可变；无 fixed-rig 6V/LiDAR/radar/work-zone/S5、非规划器替换；repo/HF 未核、未本地运行；**策略修复/retention watchlist**，不改 S7 6V 顺序/S5。

详见 `notes/ad_models/DRIVESURGEON_NOTE.md`。

## 7fz. 本轮新增：MARCS

`test_marcs_contract.py` 已运行通过（读 snapshot/论文事实，CPU only）：

- **MARCS**（arXiv **2612.22690v1**，2026-12-14，24 页；cs.RO；paper **CC BY-NC-ND 4.0**；arXiv comment “Prepared for the Undergraduate Research Journal at UC Merced”；UC Merced CSE/ECE；**paper-only，无公开 repo/code/data/weights 链接**）：
  - **流水线**：WOMD-Reasoning JSON Q&A → 4 个 **GPT 6 Luna** agents 顺序填固定 YAML（environment/ego/surrounding vehicles/interactions；各带 SKILL.md、只改自己 section、缺失留空、输出校验，普通代码验证 section 未越界）→规则步骤 YAML→specification（记录默认/假设：Town05/PRIMARY_4WAY、Lincoln MKZ 2017、距离4–45m、最多3周围车、默认速度8m/s，跳过 ego exiting/U-turn，无红绿灯/斑马线）→第5个 **GPT 6 Luna** agent 用已验证6行为库（FollowTrajectory/YieldTo/YieldToEgo 等）写 **Scenic 2.1.0b4**；CARLA **0.9.13**/Town05/dt0.02s/最多6000 steps/70m20s 窗口（长150m40s）。
  - **数据/结果**（论文，未复现）：本地 WOMD-Reasoning **51,854** 文件→四叉口1–3车 **5,246**→选50→**46** 成功评测（skip4：2 ego exiting/2 U-turn）；46场景 straight19/left14/right13、初速3–20m/s、70 surrounding、35含 yield；MARCS **46/46 ran、0/46 collision、45/46（97.8%）maneuver、25/26（96.2%）yield**；长窗口 2/46 collisions、46/46 maneuver、26/26 yield；GPT-6.1 baselines：zero-shot A **0/50 accepted/24 ran/0 turn/0 yield/median 5.2m**；few-shot B **23/50 accepted/23 ran/21/23 maneuver/median 50.1m/6/23 collisions/2 ego yields**；MARCS median ego 135.8m。
  - **审计/限制**：无代码/数据/权重发布、依赖外部 GPT 6 Luna/GPT-6.1 API + CARLA 0.9.13 + Scenic 2.1.0b4 + WOMD-Reasoning 数据；仅 Town05 一个四叉口、1–3 周围车、固定 ego approach，不支持 ego exiting/U-turn/红绿灯/斑马线；46 场景小样本、LLM 输出 run-to-run 可变、源注释 LLM 写（~92% human judged correct）、默认值近似真实位置；无 S7 6V/LiDAR/radar/S5 work-zone/ActiveScenario/InvadingTurn/ConstructionObstacle；非驾驶策略/规划器、未本地运行；**CARLA 场景生成/环境 watchlist**，不改 S7 6V 顺序/S5。

详见 `notes/ad_models/MARCS_NOTE.md`。

## 7ga. 本轮新增：GlanceDrive

`test_glancedrive_contract.py` 已运行通过（读 snapshot/论文/项目页事实，CPU only）：

- **GlanceDrive**（arXiv **2612.12009v1**，2026-12-07，20 页；cs.RO 主类，交叉 cs.AI/cs.CV/cs.LG；paper **arXiv nonexclusive-distrib 1.0**；无 venue；Honda Research Institute USA/Northeastern University/Honda Motor Co., Ltd.；项目页 `glancedrive.github.io` 写 **Code coming soon**，Code 链接占位 `https://github.com/GlanceDrive/...`，**无公开 repo/代码/权重**；无本地运行）：
  - **方法**：冻结驾驶 VLA 推理加速框架（非新规划器）：① **Glance** 77M encoder（4 blocks/width1024/16 heads）把自上次 Look 的变化压成每相机 16 个 delta token（共 64，对比 Alpamayo 1.5 四相机×四帧 2,880/3,086 输入 token），冻结 backbone/action expert 通过 **gated attention（tanh(α), α0=0.5）+LoRA rank16/scale32** 读 Look 缓存 KV，self-distill 匹配 fresh Look 决策分布与 flow-matching 速度；② **Gaze Policy** 两个 38→128→128→1 MLP（drift 网络预算 B + hold 网络阈值 τ，margin μ=15cm）每 timestep 选 **Look/Glance/Hold**（Hold 不跑 VLA 沿旧计划；1,886 clips、W=16、452,640 样本、12 epochs、5-fold hold AUC 0.71/drift rank corr 0.52）；③ **One-Pass Decide** 前缀树 attention mask 一次给 82 短语（nuReasoning 56）打分并从选中短语缓存表示直接规划；engine CUDA graphs/static KV cache/每帧只编码一次/FlashDrive step caching/zero-start noise-free action expert；16-bit 权重适配 24GB RTX 4090；另提 **real-time AlpaSim 协议**（推理延迟期间车沿旧计划推进，暴露离线“等预测”掩盖的延迟后果）。
  - **设置/结果**（论文/项目页，未复现）：冻结 **Alpamayo 1.5-10B**（4 相机×4 帧历史，100ms 帧间隔，RTX PRO 6000 701ms/inference）与 **Qwen-Drive-1.0**，baseline 原模型与 FlashDrive（released/16-bit）；open-loop PhysicalAI-AV（100 clips×3 draws，10Hz 12s，H100）Alpamayo **1,284±113→137±27ms（9.34×）**/minADE1 **1.784→1.458m**/minADE6 0.808→0.848m（static 166ms/1.452/0.836），Qwen 1,414→233ms（6.06×）/minADE1 1.145→1.160/minADE6 1.054→1.080；nuReasoning（1,000 long-tail val clips，H100）Alpamayo NPS **68.55→70.68**/ADE1.50→1.33/FDE4.15→3.71/**1,615→160ms（10.10×）**，Qwen NPS63.68→64.47/1,885→218ms（8.63×）；AlpaSim 离线闭环（913 scenes，H100）Alpamayo **1,320→294ms（4.49×）**/collision all0.096→0.095/at-fault0.024→0.019/off-road0.095→0.091/score@fault1.31→1.52，Qwen 1,326→340ms（3.90×）；实时 AlpaSim（RTX PRO 6000，913 scenes）Alpamayo collision all **0.188(+0.080)**/at-fault0.158(+0.131)/off-road **0.350(+0.265)**/score@fault **0.18(−1.22)** vs GlanceDrive-dynamic **0.081(−0.013)**/0.021(+0.003)/**0.088(0.000)**/**1.55(−0.04)**，1.55–1.68 km/at-fault incident vs 0.18–0.63km；正文 Qwen dynamic 实时碰撞0.430 vs 0.400（多追尾）/off-road0.152/0.156 vs 0.175/at-fault0.100/0.107 vs 0.116；边缘端 dynamic **RTX PRO 6000 91ms（7.7×）/RTX 4090 155ms（6.8×）/Jetson Thor 399ms（7.8×）**（100 clips first draw，Jetson Thor peak 21.9GiB）；训练 Glance 1,000 steps（1 epoch）/4 GPUs；消融 1,284→590→343→166→137ms。
  - **审计/边界**：**无公开 code/weights**（项目页 Code coming soon + 占位 GitHub 链接），无 repo/LICENSE/checkpoint；paper arXiv nonexclusive-distrib 1.0 不覆盖未发布产物；依赖已发布大 VLA + 自定义 engine/工作站 GPU；仅 PhysicalAI-AV、nuReasoning、AlpaSim 模拟器（**非 CARLA**）；4 相机 10Hz 历史非 fixed-rig 6V 1600×900/LiDAR/radar；Jetson Thor 399ms/step（~2.5Hz 非 10Hz），16-bit ~22GiB；轻微质量取舍（Alpamayo minADE6 0.848 vs 0.808；Qwen 实时碰撞 0.430 vs 0.400）；仅两 VLA 家族/一模拟器；无 work-zone/S5/实车；**VLA 推理加速/延迟评测 watchlist**（对 SafeDriveVLA 单前视 fallback 延迟预算与实时评测协议有参考，但不改 S7 6V 顺序/非部署候选）。

详见 `notes/ad_models/GLANCEDRIVE_NOTE.md`。

## 7gb. 本轮新增：ReWAM

`test_rewam_contract.py` 已运行通过（读 snapshot/论文/仓库 API/raw config 事实，CPU only）：

- **ReWAM**（arXiv **2612.22746v1**，2026-12-14，30 页；cs.CV 主类/cs.RO；paper **CC BY 4.0**；comment **Under Review**；Westlake University/Afari Intelligent Drive；项目页 `wswdx.github.io/ReWAM/`；GitHub `AFARI-Research/ReWAM` commit `918e405fc6e0b81fa01e4794857b6389e1168ccf3b669085c6ad6c50c2d47ae5` 2026-12-15，314 tree entries/249 blobs/65 trees）：
  - **方法**：representation-centric **IDM/WM/WAM 统一框架**：同一 MoT 风格架构（冻结视觉 encoder world tokens + MLP action tokens、masked joint attention、flow matching）跨 **九种世界表征**（DINOv3、V-JEPA2.1、SigLIP2、CLIP、DA3、MoGe-2、SD-VAE、DCAE、BEVFormer）；RAE 解码器可视化隐式 latent；冻结 IDM 从预测未来 world tokens 恢复动作做 appearance-agnostic world-action consistency；结论 image/video SSL 领先（navhard 尤其）、foundation > reconstruction/BEV；比较 IWE/ITE/DIE/EO 并提 **ETI（execute-then-imagine）**：action 先生成、future world token attend to future actions，训练期 world 监督直接塑造 action expert，**推理只跑 action rollout**；ETI-sync（同步去噪，60ms）vs **ETI-cache**（先干净可微 action rollout 再层间 K/V 缓存供 world 去噪，最优平衡）。
  - **配置/结果**（论文，未复现）：默认 DINOv3 ReWAM **698M 参数**（含视觉 encoder、不含 RAE decoder），front `CAM_F0` **272×480**、4 history frames@2Hz、8 future poses@0.5s（4s，trajectory action_dim3），driving command+ego status；IDM/WAM NAVSIM navtrain 训练，WM 先 nuPlan 4Hz 预训练再 NAVSIM 微调；ETI-cache eval 3 steps/fp32/undistort true/不 RGB decode；**ReWAM(IWE) NAVSIM v1 navtest PDMS 91.6、v2 navtest EPDMS 91.7、v2 navhard EPDMS 39.3，延迟 214ms（A100 bf16 bs1）**；**ETI-cache 59ms（较 IWE 3.6×、较 ITE 4.8×）、91.6/91.7/37.8**；ETI-sync 91.2/91.3/36.2@60ms、DIE 90.9/91.2/35.9@59ms、ITE 91.5/91.5/38.4@286ms、EO 88.4/88.7/30.6@59ms；navhard Table6：IWE 698M/214ms/39.3（S1 80.0/S2 70.8）、ETI-cache 698M/59ms/37.8（S1 78.7/S2 66.8）vs EponaV2 6.7B/–/36.1、DriveLaW 8.1B/1547ms/30.6、DriveVA 11.4B/476ms/30.5、Epona 2.5B/1055ms/25.0、DriveVLA-W0 9.3B/1418ms/24.4；Table5 navtest PDMS 91.6 vs DriveWorld-VLA 91.3/UNIVERSE 91.0/DriveVA 90.9/SGDrive 91.1；Table7 zero-shot（仅 NAVSIM 训练，**open-loop**）：nuScenes L2 avg 0.36m/collision0.01%、**Bench2Drive (CARLA) L2 avg 1.30m/collision1.64%**（1s/2s/3s 0.55/1.23/2.12m、0.95/1.56/2.42%）vs DriveVA 1.33m/2.00%（基线值沿用 DriveVA；非闭环 DS/SR）。
  - **代码级审计/阻断**：GitHub repo 已发（configs/evaluation/scripts/src/vendored NAVSIM v1+v2/tools/data/docs/weights README；`evaluation/agent.py` WAMAgent 读 4 历史 front 相机 272×480 undistort + ego_statuses + driving_command，返回 Trajectory 8 poses@0.5s；`evaluate.sh` 跑 torch.distributed.run scripts/evaluate_wam.py --benchmark pdms|epdms|navhard）；依赖 Python≥3.11/torch2.6.0/torchvision0.21.0/transformers4.49.0/nuplan-devkit v1.2/NAVSIM v1.1+v2、示例 NPROC_PER_NODE=8；需 unpacked NAVSIM 2Hz logs/CAM_F0 + nuPlan 4Hz maps/sequences + metric caches；**repo 无根 LICENSE/LICENSE.md**（GitHub API license None；仅 third_party NAVSIM/OpenScene license）；HF `tracywei/ReWAM` + ModelScope `despertracy/ReWAM` 9 个 `.pt` 权重页超时**未核/未下载**，许可未明，另需外部 DINOv3/V-JEPA2.1/DINO backbone；**tree 无 carla/b2d/bench 路径**，Table7 Bench2Drive 仅开环；front-camera 2Hz 非 fixed-rig 6V/LiDAR/radar；59ms 是 A100 非 3090/onboard；无 work-zone/S5；**planner/world-action model 研究 watchlist**（不改 S7 6V 顺序/SafeDriveVLA fallback）。

详见 `notes/ad_models/REWAM_NOTE.md`。

## 7gc. 本轮新增：CS-WAM

`test_cswam_contract.py` 已运行通过（读 snapshot/论文事实，CPU only）：

- **CS-WAM**（arXiv **2612.07204v1**，2026-12-04，7 页/3 图/5 表；cs.RO 主类，交叉 cs.LG；paper **arXiv nonexclusive-distrib 1.0**；无 venue；哈工大交通学院/重庆哈工大研究院/重庆长安汽车/哈工大计算学部；**paper-only 无 repo/代码/权重**，DATA AND CODE AVAILABILITY 列 Occ3D-nuScenes/MetaDrive 上游链接并称训练/评测/绘图脚本将在发表后经官方项目仓库发布（无 URL）；无本地运行）：
  - **方法**：compact latent WAM 推理期 OOD 安全屏蔽（非新规划器）：encoder 将 3D occupancy（Occ3D 200×200×16，18 类）或向量观测（MetaDrive 19-d ego-navigation + 240-d LiDAR range beams）编码为 z∈R64；nominal policy 输出 steering+acceleration；detached 残差动力学 fθ + clearance head gϕ 多步 rollout H=5（dsafe=2.8m/τv=0.25s/γ=0.02/W=45）；**unclipped Online Adaptive Conformal Inference（ACI）** 对 max-over-horizon optimistic clearance residuals 维护在线安全包络 q_t（延迟反馈；Theorem 1 长程 miscoverage O(H/(Tγ))；Theorem 2 nominal 安全时零干预）；**精确闭式 box-constrained longitudinal KKT shield** 仅调制纵向加速度（steering 不变、brake-hold 边界、单次 O(H) 标量搜索、无迭代 QP）；真实审计 predictor 4 层 strided CNN Dz=64（AdamW lr1.5e-3/45 epochs/Smooth-L1，α=0.10/γ=0.05/W=60，目标 90%）。
  - **结果**（论文，未复现）：Occ3D-nuScenes/OccStress-nuScenes 单帧 3D occupancy 审计（140 train scenes/1,960 帧、30 ID calib/val/420 帧、40 held-out OOD stress scenes/每种 corruption 400 paired frames：Dropout-Easy/Mid/Hard/Adv.Traffic/Sector Blindspot；5 seeds）：**CS-WAM 覆盖率 89.8–90.5%**（Clean ID 90.3±0.2%/q0.81m，Dropout-Hard 89.8±0.1%/q4.05m，Sector Blindspot 90.2±0.1%/q4.44m）vs **Static-CP 崩到 42.5–51.4%**、unshielded 24.4–47.1%；700 帧 ID→OOD 串 80/85/90/95% 目标→80.23/85.23/90.14/95.11%（误差 <0.23pp；Static-CP 51.9–68.4%）；MetaDrive 0.4.3 闭环（55 程序化 highway/curve 场景/32,006 transitions/IDM expert+2 轮 training-only DAgger/15 校准 seeds60–74/20 held-out 测试 seeds100–119×5 seeds×4 suites×6 controllers=**2,400 episodes 总计**）：**四 suites 全部 0.0% 车辆碰撞**；ID-Nominal 总违反 16.0%/RC83.6%/coverage92.1%/良性干预 4.5% 步（unshielded 碰撞4.0±2.0%/违反18.0%/RC87.6%；Static-CP 0.0/30.0/RC74.6/cov90.2；CBF-QP4.0/18.0/87.6/cov42.8）；OOD-Traffic 碰撞 **49.0±3.7%→0.0%**/总违反 **59.0%→31.0%**/RC57.6%/coverage91.8%（Static-CP 48.0±6.8/72.0/55.4/cov66.3；CBF-QP49.0±3.7/59.0/65.3/cov12.1；Fixed-Margin49.0±3.7/59.0/65.3/cov12.5）；OOD-Sensor 总违反 **12.0%** vs 16.0–26.0%、碰撞5.0±0.0%→0%、RC84.1%；OOD-Dynamics 也 0.0% 碰撞；整体 coverage91.8–96.8%；单核 CPU（Xeon Platinum 8358 @2.60GHz，600 步，100% 强制激活）：**P50 1.593ms/P95 1.722ms/P99 1.750ms/均值1.618ms/618Hz**，P99 比 CBF-QP SLSQP（1.950ms P50/6.232ms P99/488Hz）**低 3.56×**；E2E-BC0.204ms/Latent-WAM0.203ms P50；消融 OOD-Traffic 3 seeds：γ=0 静态18.3%碰撞/43.3%违反/69.6% undercoverage，γ0.01/0.02/0.05 均0%碰撞/28.3–30.0%违反，H1/3/5 违反33.3/35.0/30.0%。
  - **审计/边界**：**无代码/权重**（仅承诺发表后发脚本）；**仅纵向加速度 shielding**（steering 不变），严重 OOD-Traffic 弯道 cut-in 仍有 residual out-of-road exits（总违反31.0% vs基线55–72%），作者列 lateral lane-boundary barrier 为未来工作；Pillar A 仅单帧 occupancy clearance 校准非完整时序 3D occupancy world-model rollout；仅 MetaDrive 0.4.3+Occ3D-nuScenes/OccStress，无 CARLA/Bench2Drive/fixed-rig 6V 1600×900+LiDAR/radar；单核 Xeon 延迟非 3090/S7 栈；无 work-zone/S5；**safety-shield/OOD conformal-fallback 方法 watchlist**（可参考 S7/SafeDriveVLA 安全监控/降级制动 fallback 与 OOD 鲁棒性评测，但不改 S7 6V 顺序/非部署候选）。

详见 `notes/ad_models/CSWAM_NOTE.md`。

## 7gd. 本轮新增：GaussPilot

`test_gausspilot_contract.py` 已运行通过（读 snapshot/论文/项目页事实，CPU only）：

- **GaussPilot**（arXiv **2612.05215v1**，2026-12-03，35 页；cs.RO；paper **CC BY 4.0**；无 venue；UCLA/NVIDIA Research/Stanford；项目页 `gausspilot.github.io` HTTP 200，仅论文 PDF/arXiv、视频、作者/机构链接，**无 GitHub/HF/代码/权重**；无本地运行）：
  - **方法**：查询高斯未来的端到端规划框架：冻结 **GaussianFusion** encoder 处理 **3 前视相机+LiDAR** 点云（每帧 1024 Gaussian token；4 历史观测跨 1.5s）；**GSF** 12 层 spatiotemporal Transformer（宽 1152/8 heads/128 track queries）预测未来 **8 个 Gaussian 表征/4s**（训练用 logged future 传感器帧经同 encoder 的 token 作 teacher；smooth-L1 λtrk0.01、center/shape 权重0.05/0.1；8 epochs Adam lr6.4e-4 batch64；冻结）；shared scene memory=observed+predicted Gaussian tokens+ego token；**PTG** 3 层 decoder（1 planning query+30 agent queries）生成 **64 候选轨迹**（nominal+63 perturbations，可微平面运动学 rollout）；**LSP** 3 层 decoder 用 8 future poses waypoint queries 对高斯记忆做时空 attention，预测官方 NAVSIM PDM 子分数（official PDM scorer 监督 nominal+15 perturbations/scene；3 PTG IL epochs+20 v1/10 v2 planner rounds；**551.7M 参数**；64 候选 batch1 ≥11.06 TFLOPs/scene excl custom CUDA ops；无 latency/训练 GPU 数量报告）。
  - **数据/结果**（论文，未复现）：NAVSIM navtrain 留出 5% drives→**99,513 scenes** 训练；navtest **12,146 scenes**；v1 PDMS devkit1.1.0、v2 one-stage EPDMS corrected scorer；**NAVSIM v1 navtest PDMS 93.9**（NC97.9/DAC98.8/TTC94.4/Comfort100/EP93.4；C+L；超 RAP-DINO93.8/ChainFlow-VLA93.6/DriveSuprim93.5/DrivoR93.1/DriveVLA-W0 93.0/SparseDriveV2 92.0/GaussianFusion92.0）；**v2 EPDMS 91.3**（NC98.1/DAC98.5/DDC99.7/TLC99.8/EP92.7/TTC97.7/LK97.3/HC98.4/EC80.6；超 GeoWorldAD90.4/SparseDriveV2 90.1/CoWorld-VLA90.0/DriveFuture89.9）；**NavSafe-∞ 闭环**（280 场景/28 类安全事件/3 seeds；每 0.5s 新 plan/10Hz controller 跟踪/周边车 reactive；独立 photorealistic benchmark **非 CARLA**，renderer 未核）：**DS 71.92±1.18/SR 57.71±1.79%**（DE203.90±5.25/Comfort93.53±1.15/TC59.19±3.17/VRUC50.83±2.89/TV60.00±2.73/TI53.33±6.67；优于 SparseDriveV2 65.26/48.81、DrivoR64.74/50.71、GTRS-Dense-V2-99 64.27/49.52、SimWAM57.53/37.50、AutoVLA51.05/29.52；human ref 100/100/Comfort75.15）；预测误差鲁棒性（定位误差/表征噪声/漏检至75%/假阳性3 phantom）：全方法 PDMS 最高，严重扰动 **94.82 vs 89.60** future-only、75% 漏检 **95.24 vs 92.13** BEV-based、最差自然预测质量组超最强 baseline **1.85/0.79 PDMS**；消融 Full 93.9/w-o-GSF 92.3/w-o-LSP 87.0/Imitation 91.1/GaussianFusion proposal 91.0/LSP-opt 90.9。
  - **审计/边界**：**无代码/权重**（项目页仅论文/视频/作者/机构链接）；paper CC BY 4.0 不覆盖未发布代码/权重；**3 前视相机+LiDAR（C+L）非 S7 fixed-rig 6V 1600×900+LiDAR/radar**；NAVSIM 2Hz 开环（4s horizon/8 poses@0.5s）+NavSafe-∞ 非 CARLA 闭环；无 CARLA/Bench2Drive 闭环/6V/radar 接口；551.7M 参数、64 候选 ≥11.06 TFLOPs/scene，无公开 latency/3090 数据；LSP learned reward 碰撞指标 vs ego progress 权衡；single future 预测可丢不确定运动目标（占运动道路使用者碰撞 58%）、73% 另一失败组 t0 帧外、11 静态小目标场景未检测、81% departure 仍在 decoded drivable area 内（半 ≤0.2m）；无 work-zone/S5；**planner/world-model 规划研究 watchlist**（不改 S7 6V 顺序/SafeDriveVLA fallback）。

详见 `notes/ad_models/GAUSSPILOT_NOTE.md`。

## 7ge. 本轮新增：NAVSIMv2+

`test_navsimv2plus_contract.py` 已运行通过（读 snapshot/论文/项目页事实，CPU only）：

- **NAVSIMv2+**（arXiv **2612.18155v1**，2026-12-11，19 页；cs.CV；paper **arXiv nonexclusive-distrib 1.0**；无 venue；Hyundai Rotem / Yonsei University；项目页 `thatnn-jin.github.io/navsimv2plus/` HTTP 200，**Code soon / Dataset soon**，无 NAVSIMv2+ repo/数据链接；页面派生自 nuPlan 的图像/合成 LiDAR/night 数据按 **CC BY-NC-SA 4.0** 共享；无本地运行）：
  - **扩展**：NAVSIM v2 benchmark/environment 扩展（非新 planner），保留 scenes/annotations/metrics/two-stage protocol 不变：① navhard stage2 **合成 LiDAR**：SplatAD 76 navhard logs→225 segments/5,462 stage-2 scenes（8 相机 2Hz + LiDAR 10Hz，70–75 sweeps/segment，30k steps），stage2 pose 渲染 **13,655 sweeps / 193,792 vehicle boxes**；SplatAD Chamfer 0.472m²/F-score 0.825/Ray MedAE 0.200m 最佳；DiffusionDrive base stage1 real→synth mIoU 50.6→49.6 / EPDMS 73.7→72.4，synth stage2 mIoU 41.2/EPDMS 41.4；② navtest/navhard **合成 night**：Cosmos-Transfer2.5 零样本（Canny 控制 20/40+nuScenes night style ref，当前帧 3 前视+后视，1920×1080/20 steps，侧视/历史/LiDAR/标注不变）；保留 **10,982/12,146 navtest=90.4%**、**5,672/5,912 navhard**、navhard **188/225 pairs**；FID **87.0** vs optical−4EV 98.8/day 120.8，edge F1 **0.923** vs 0.639；夜间 camera-only 掉 **5.4–6.2 点** vs C+L **1.9–2.9 点**。
  - **配对 C vs C+L（同架构/配方）**：TransFuser day navtest 83.9/84.4 vs LTF 83.3/83.6（Δ+0.6/+0.8）、night 81.1/81.9 vs 77.4/78.1（Δ+3.7/+3.8）、navhard day Δ0.0/night +1.5 EPDMS；DiffusionDrive C day 86.6/86.9→C+L **88.0/88.2**（+1.4/+1.3），navhard **+3.8 EPDMS**；night 81.0/81.9→**85.7/86.3**（+4.7/+4.4），navhard **+3.6 EPDMS**（S1+10.0/S2+0.0）；LiDAR 增益主要在 DAC/tight roads（tightest fifth **+3.1 EPDMS**，DAC 88.9→91.9%；wide −0.1），远界 28–32m 误差 1.42→1.05m（−0.37m），近 0–4m 0.59→0.64m。
  - **FuseDrive**：DAOcc+DiffusionDrive，camera+LiDAR，**65.0M/56.0M 感知**；3 前视 704×256 + 当前/3 past LiDAR sweeps + ego vel/accel + cmd，无 route/map/past images；BEV ±54m；64 proposals×8 poses；critic PDM 子分数；感知 10ep+联合 30ep batch96/8GPU；day navtest **93.2/91.4**、navhard **82.2/62.5/51.2**；night navtest **90.9/89.6**、navhard **79.2/59.6/47.9**；mean day+night navtest **92.1/90.5**（最高、night navtest 最高）；navhard day/night 落后额外 SimScale 训练的 DrivoR†/FPD-Drive†（day EPDMS 54.6，night navhard 48.8 vs 47.9）；w/o LiDAR ablation navtest 92.5→91.9 PDMS/91.1→90.2 EPDMS/EP 93.0→91.2/DAC fail 210→227；baselines mean：ZTRS 84.8/82.8、GTRS-Dense 85.5/82.2、SparseDriveV2 91.0/89.5、DrivoR 91.7/88.9、TransFuser 82.5/83.1、DiffusionDrive 86.9/87.2。
  - **审计/边界**：**Code soon / Dataset soon，无代码/数据/权重**；页面派生数据 CC BY-NC-SA 4.0，论文 arXiv nonexclusive；上游 NAVSIM/OpenScene/nuPlan/SplatAD/Cosmos-Transfer2.5 条款独立；NAVSIM v2 非反应式开环/pseudo-simulation **非 CARLA/Bench2Drive 闭环**；FuseDrive 3 前视+LiDAR（C+L）**非 S7 fixed-rig 6V 1600×900+LiDAR/radar、无 radar**；合成数据非真实（stage2 细节较少、夜间 90.4% navtest/188 of 225 pairs、无侧视/历史夜间）；无 latency/3090、无 S5 work-zone/教师；**sensor-modality benchmark/评测设计 watchlist**（可供 S7 6V+LiDAR 套件论证与配对消融参考，不改 S7 6V 顺序/SafeDriveVLA fallback）。

详见 `notes/ad_models/NAVSIMV2PLUS_NOTE.md`。

## 7gf. 本轮新增：CARLAcoustics（含代码级兼容性检查）

`test_carlacoustics_contract.py` 已运行通过（读 snapshot/论文/GitLab 事实 + 纯 Python `coords.py` 映射函数，CPU only，无 CARLA/OpenAL/音频设备/GPU/资产下载）：

- **CARLAcoustics**（arXiv **2612.14923v1**，2026-12-09，28 页/18 图/15 表；cs.SD 主类，交叉 cs.HC/cs.RO；paper **arXiv nonexclusive-distrib 1.0**；无 venue；IEEM Karlsruhe UAS；公开 GitLab `https://git.ieem-ka.de/simulator-environments/carlaverse/carlacoustics` main HEAD **`395b35094c815f5ee1a72d6cd9b1b4ef1b71fc67`**（2026-12-10T14:44:16Z，100 tree entries，15 test modules）；论文 pin `0e0192a`；快照保存 15 文本/代码文件 + tree/commit，音频资产未下载）：
  - **架构/代码级**：stock CARLA **客户端侧**空间 3D 音频引擎（无 server/Unreal fork）；`main.py` CLI `--config/--demo/--spectator/--no-ambient/--log-ghosts`；`configs/sound.yaml` localhost:2000/timeout10s/blueprint `vehicle.mercedes.coupe_2020`/update_rate100Hz/role_name `ego_vehicle`/spectator_mode0–2/render_distance80m/vehicle_data_render_distance100m/ghost_feed UDP8771；`sound_engine/soundengine.py` 导入 `carla/openal/carlaverse_tools`，`carla.Client/get_world`、ego 或 attached RGB camera（10s timeout/0.25s poll 回退）、`world.on_tick` listener+ego control callbacks、`sensor.other.collision`、后台 100Hz `world.get_actors()` 轮询、最近 10 辆车渲染 cap、无 OpenAL 设备 `DummyAudioSource/DummyListener` 静默降级；`sound_engine/coords.py` 纯函数 `T(x,y,z)=(y,z,-x)` CARLA 左手→OpenAL 右手（本轮 CPU-only 导入验证 `(1,2,3)→(2,3,-1)` 方向/cardinal/朝向/欧氏距离 5.0 不变性）；运动学 RPM 重建规避 pre-0.9.16 per-actor powertrain telemetry RPC 不兼容；combustion granular/pitch-shift、EV、胎路、风、Doppler、map ambient zones、天气、碰撞、horn/blinker/siren/radio + 两级 biquad 座舱滤波（−34dB/100Hz+45Hz resonance）。
  - **依赖/平台**：requirements `carla`(unpinned)/`pygame-ce`/`numpy`/`scipy`/`loguru`/`Keyboard`/`pyopenal`/`pydub`/`matplotlib`/`git+https://git.ieem-ka.de/simulator-environments/carlaverse/carlaverse-tools.git` + 外部 FFmpeg（`install.py` Windows zip 下载/Linux apt 提示）；README 推荐 **Python 3.12 + CARLA 0.9.16**（Windows/Linux supported）；论文测试/benchmark **仅 Windows 10/11 + Python 3.12.14 + CARLA 0.9.16**，原生 Linux 未 benchmark；CI `.gitlab-ci.yml` python:3.12-slim + libopenal1/ffmpeg/git-lfs + `ALSOFT_DRIVERS=null/SDL_AUDIODRIVER=dummy/QT_QPA_PLATFORM=offscreen` 跑 pytest（测试 import carla/openal）；**S7 6V 当前共同环境 Python3.8 + CARLA0.9.15 与推荐 Python3.12+CARLA0.9.16 不匹配/未验证**，需独立 Python3.12 客户端并显式测 0.9.15/0.9.16 或切 server；Linux 未 benchmark，Linux 键盘 `/dev/input` 可能需 root（PermissionError 捕获禁用轮询）；未跑 pytest/CARLA/音频设备。
  - **结果（论文，未复现）**：座舱 RMSE **3.52 dB** over 100Hz–16kHz（单/两 stage 同），45Hz peak 降 40Hz–16kHz RMSE **4.65→4.08 dB**；Windows11/RTX3070 Max-Q 8GB 最多 50 spawned vehicles（10-vehicle render cap）：client main-loop **5.13ms median/6.91ms p95**（software step **非端到端音频延迟**）、background traffic refresh **14.2Hz**、进出座舱 perspective switch **1.27ms/6.85ms**；N=52 探索性在线感知研究：out-of-view hazard ID **+96.2pp（ambulance）/+44.2pp（truck）**、lateral localization > chance、高速速度估计上移 **+1.96 coded units**（median signed error −2→0，exact-bracket 21.2→34.6%，exact permutation p=0.0531；44.2% 选高一档），静态通用 HRTF 前后歧义（O2 exact 23.1%，headphones vs speakers lateral 89.7% vs 52.2%，Fisher p=0.0040；O1 exact 65.5% vs 30.4%，p=0.0255），无 steering/braking/gaze/生理/闭环指标。
  - **许可/边界**：**代码 MIT**（©2025–2026 IEEM Karlsruhe UAS），但 `sounds/SOUNDS_LICENSE.md` 资产许可分离：多数 CC0/MIT/CC BY 4.0，**`rolling_sound2_tire_dry_surface.wav` 为 CC BY-NC 3.0（非商用，商业部署前须替换）** + Pixabay Content License 资产不可独立再分发；paper arXiv nonexclusive-distrib 1.0；HEAD 新于论文 pin；**audio-only human-listener/HITL 工具**：无 camera/LiDAR/radar 传感器仿真、无 planner/model/checkpoint、无 S7 6V 接口、无 S5 work-zone/教师；无 ray-traced occlusion/diffraction、无麦克风阵列/machine-hearing、无低速 AVAS；Linux 未 benchmark；N=52 探索性研究固定顺序/播放硬件/响度混杂；**CARLA 环境/音频工具 watchlist only**（零 fork 客户端空间音频/HITL/VRU 可参考，不改 S7 6V 顺序/SafeDriveVLA fallback，不进 S5 教师路线）。

详见 `notes/ad_models/CARLACOUSTICS_NOTE.md`。

## 7gg. 本轮新增：Loop2Scenic

`test_loop2scenic_contract.py` 已运行通过（读 snapshot/论文/项目页事实，CPU only）：

- **Loop2Scenic**（arXiv **2612.02878v1**，2026-12-01，35 页/16 图/29 表含附录；cs.CV 主类，交叉 cs.AI/cs.RO；paper **arXiv nonexclusive-distrib 1.0**；无 venue；TUM AVS/UCL/TUM；项目页 `tum-avs.github.io/Loop2Scenic/` 无 GitHub/HF 链接；Appendix A.1 称 implementation “planned future release”；**无公开代码/权重/prompts**；无本地运行）：
  - **方法**：text/image/video 多模态 query → Qwen3.8-Max VLM Interpreter（thinking 开）输出分层 DSL（ego E、actors O、临时改动 TM、路侧 R、空间关系 SR、限制 C、环境、simulator header）→ 多模态 RAG（200 seed Scenic programs + 922 code snippets；Qwen3-VL-Embedding-2B 2048-d + all-MiniLM-L6-v2 384-d）→ Gradio + 8-node LangGraph component generator/error resolver（thinking 关）组装/修复 Scenic 3.1.0 程序 → **CARLA 0.9.16** 执行录制 BEV/labeled top-down/FPV → Qwen3.8-Max VLM critic（thinking 开）按 query-derived criteria 打分；≥90 接受，否则定向修复/重生成/回退 seed，max 5 轮（repair floor 60）；baseline/SafeBench/driving tests 用 **CARLA 0.9.15**；工作站 RTX 5090 32GB + RTX 6000 Ada 48GB。
  - **Benchmark/结果**（论文，未复现）：250 条安全关键 query、5 种输入模态、14 个公开来源、人工 criteria（lane changes/cut-ins 85、braking/obstacles 59、junction turning 等）；5 轮 **GSR 100%/CSR 100%/FA 80.2%**（RT 1085s/query、279,516 tokens/query；Chat2Scenic 100/65.2/54.5；ScenicNL 100/29.6/23.1；NL2Scenic 97.2/26.4/23.9；无检索无 loop 100/60.8/50.5；0/1/3/5 轮 FA **70.5/75.7/79.0/80.2**；Qwen3.8-Flash FA75.1/Qwen3.8-27B FA75.0）；SafeBench: 5 轮 mean OS **0.725**（3 轮 0.737；baselines 0.754–0.830 在各自可用 N=73/64/162 场景），matched queries 上 policy-averaged OS 低 **2.7–14.1%**（SAC 4.1–17.4%、PPO 3.9–19.9%、TD3 0.3–6.9%），250 场景全可用。
  - **闭式 VLA/RL 测试**：250 SAC-tuned 场景，CARLA 0.9.15、10 FPS、episode ≤30s、steering cap 0.3、brake 0.375；non-reactive 脚本交通 vs reactive（脚本车辆加 IDM 纵向刹车；行人/6 辆直接速度车辆保持脚本）；500 scene episodes/policy/mode ×6 policies×2 modes=6,000 outcomes；5 轮 DS/SR：non-reactive **SimLingo 39.6/23.6、ORION 48.2/19.6、OpenDriveVLA 28.8/7.6**，SAC†37.4/14.4、PPO†47.3/17.8、TD3†43.3/13.8；reactive **SimLingo 39.9/24.6、ORION 49.2/20.8、OpenDriveVLA 28.2/7.2**，SAC†40.4/17.0、PPO†49.1/20.0、TD3†45.6/16.6；3→5 轮 DS −1.9–5.1/SR −0.2–6.0；reactive 一般 DS +0.3–3.0/SR +1.0–2.8pp（OpenDriveVLA 例外 SR 更低）；VLA 接口：SimLingo 1 前视 1024×512 FOV110° mount(-1.5,0,2.0)m 2 target points 10/20m+speed own PID 5Hz；ORION 6 相机 1600×900 FOV70°/rear110° route command18m speed/CAN/pose Bench2Drive PID 5Hz half precision；OpenDriveVLA same 6 cameras mission+6 route points3–18m ego state+2s history 6 text waypoints Bench2Drive PID 2Hz。
  - **审计/边界**：**无代码/权重/prompts**（planned future release）；依赖 Qwen3.8-Max API/local Qwen3.8-27B/Gemma-4-31B-it/Nemotron-3-Nano-Omni vLLM、embedding 模型、Scenic/CARLA、VLA checkpoints；generator/critic/judge 共用 Qwen3.8-Max 自评偏差风险；5 轮 ~18min/query、高 token 成本；250 queries/14 sources 未见来源泛化未证；repair memory 未来工作；Scenic 2/3 与 CARLA 0.9.16/0.9.15 baseline/test 分裂；闭式 VLA 测试 5Hz/2Hz CARLA 0.9.15 非 S7 fixed-rig 6V 1600×900 10Hz+LiDAR/radar；无 S5 work-zone/LEAD 语义/教师；**CARLA 场景生成/闭式评测 watchlist**（可用于压测 S7 VLA 候选 SimLingo/ORION/OpenDriveVLA，展示低 DS/SR；不改 S7 6V 顺序/SafeDriveVLA fallback）。

详见 `notes/ad_models/LOOP2SCENIC_NOTE.md`。

## 7gh. 本轮新增：DriveVerse（含代码级 CPU 复现检查）

`test_driveverse_contract.py` 已运行通过（读 snapshot/论文/repo/code/table2 事实，CPU only；另在 /tmp clone 实际运行 offline score 复现 Table 2）：

- **DriveVerse**（arXiv **2612.17071v2**，v1 2026-12-10/v2 2026-12-13，13 页；cs.RO 主类/cs.AI；paper **arXiv nonexclusive-distrib 1.0**；无 venue；PKU/BUPT/Sichuan/UMich/NVIDIA；项目页 `young-tianyi.github.io/driveverse/`；GitHub `young-tianyi/driveverse` commit **`f0b734018a42723cdfed383eaff98e3044698648`** 2026-12-12，**246 tracked files**（API tree 292 entries incl dirs）；**无根 LICENSE**（API None/raw404），README/docs 要求保留 Waymo Open Dataset/HarnessDrive 条款；HF `Young857/DriveVerse-Final90` 未下载）：
  - **方法**：agentic driving world model + 闭式评测环境：shared harness + 3 VLM subagents（Scenario Generation 复合多事件 timelines/missions/interaction profiles；Adversarial Simulation 在线 actor control 响应 ego/运动约束；Solvability Assessment 配对 privileged reference harness 与 tested policy 闭式 rollouts + experience memory）；内层闭环交互 + 外层 solvability-aware 精炼；结构化交通状态（60Hz 运动积分/20Hz 视觉观测/1.25Hz ego 重规划）与 **5-camera OpenDWM** Waymo/nuScenes 视频世界模型解耦（可插拔 DriveForge-PAV-AR/OmniDreams/SimWAM）；benchmark config GPT-6 Astra 3 subagents + OpenDWM + Waymo 初始化。
  - **Final90/结果**（论文，除 Table2 聚合外未复现）：**90 个 Waymo-grounded 安全关键场景**（80% 多事件，每场景 reference-verified solvable），**720 rollouts**（8 policies×90），**465 failures（64.58%）**，被测 SR **20–50%**；Table2 SR/CR/IV/C/E/OS：DriveMA-2B 35.56/36.67/7.77/60.03/75.88/25.19；dVLM-AD 27.78/33.33/9.82/45.42/58.29/14.42；Fast-dDrive 31.11/24.44/10.80/53.82/55.63/18.26；AnchorReasoning(Qwen3) 37.78/8.89/3.07/42.15/43.90/17.10；AnchorReasoning(Cosmos) 50.00/21.11/4.68/16.89/65.40/19.52；Qwen-Drive 38.89/42.22/7.55/83.94/75.20/30.95；Qwen-Drive-R(SFT) 42.22/41.11/7.81/84.45/75.18/**33.26**；Qwen-Drive-R(RL) 20.00/55.56/8.18/79.80/75.24/14.70。CARLA adversarial actor（Table3，6 事件×Reactive/TransFuser/SimLingo=18 条件，8s/NPC4Hz）：DriveVerse target contact **38.89%**/TTC<0.5s **55.56%**/boundary0/non-target0 vs CCFM 33.33/50.00/16.67/22.22、SAFE-SIM 5.56/5.56/5.56/0、Rule 22.22/27.78/5.56/0、Random 11.11/16.67/0/0；VLM swap GPT-6 Astra actor 38.89/55.56/0/0、DeepSeek-V4.1-Flash 33.33/44.44/0/0、GPT-6-Luna 27.78/55.56/0/0、Opus5.5 拒绝；Bench2Drive 220-route oracle ref policy DriveVerse **DS91.24/SR76.36%** vs PDM-Lite86.82/74.40、LEAD84.10/70.90、CaRL79.30/52.70、Roach50.53/10.45、Think2Drive47.21/20.91；VLM ref GPT-6 Astra91.24/76.36、DeepSeek-V4.1-Flash88.73/70.45、GPT-6-Luna80.72/54.55；experience memory discovery 30%@10→峰值 **47.5%@40**→40%@60 cap40。
  - **代码级 CPU 检查**：系统 Python3 在 /tmp clone repo/source 运行 `python3 -m driveverse score --index ../data/results/score_index.json --runs ../data/results/scored_rollouts.jsonl --out table2_repro.json`：**exit 0，输出 JSON 与 checked-in `data/results/table2.json` 完全一致**（8 policies×90 cases=720 rows；`scored_rollouts.jsonl` 720 行仅评分输入非相机帧/原始输出；`score.py`/`paper_scores.py`/`benchmark_data.py` 仅 stdlib 路径）；`source/requirements-closed-loop.txt` numpy/scipy/opencv/pandas/pyarrow/pillow/shapely/transforms3d/av/matplotlib；source README Linux/WSL2 Python3.12+FFmpeg（top README Python3.11+）；CLI smoke/design/develop/cases/data-check/evaluate/score-run/score/reference-progress；`smoke`/`evaluate`/`data-check` 未跑（缺 shapely/transforms3d/av、HF 数据或 GPU 模型）。
  - **审计/边界**：**无根 LICENSE**（代码/数据许可未澄清，复用/再分发需先解决）；HF Final90（761MB+45MB refs）与 OpenDWM/DriveForge/OmniDreams/SimWAM checkpoints 未下载；外层 refinement/Experience Memory 代码 cleanup in progress；主 benchmark 是 **5-camera OpenDWM Waymo/nuScenes 视频世界模型闭环，非 CARLA 0.9.x/fixed-rig 6V 1600×900+LiDAR/radar**；CARLA 仅用于单独 adversarial actor control 与 Bench2Drive reference-policy 验证；依赖外部 GPT-6 Astra/Luna/DeepSeek-V4.1 API + GPU 世界模型；90 个 Waymo 场景；无 S5 work-zone/LEAD 语义/教师；仅 Table2 离线聚合复现，未跑模拟器/模型；**闭式评测环境/benchmark watchlist**（不改 S7 6V 顺序/SafeDriveVLA fallback）。

详见 `notes/ad_models/DRIVEVERSE_NOTE.md`。

## 7gi. 本轮新增：SpecRender（Speculative Rendering）

`test_specrender_contract.py` 已运行通过（读 snapshot/论文/项目页事实，CPU only）：

- **SpecRender / Speculative Rendering**（arXiv **2612.13933v1**，2026-12-08，20 页；cs.RO 主类/cs.CV；paper **CC BY 4.0**；Preprint 无 venue；Qualcomm AI Research；项目页 `qualcomm-ai-research.github.io/speculative-rendering` HTTP 200 **coming soon 占位页**，无 GitHub/HF/代码/权重；无本地运行）：
  - **方法**：生成式驾驶模拟器 speculative rollout acceleration：VLA trajectory drafter（对照 constant-velocity/CTRV/previous trajectory/temporal ensemble）+ **K=3** lookahead；worker 后台/批量渲染未来观测并与 VLA 推理并行，缓存 drafts；每步 **KERV-based 运动学 verifier**（ego 位置阈值基础 0.5m 按 drafted speed/5m/s 缩放 clip[0.5,2.0] → effective **0.125–0.5m**；heading 关闭 ε_yaw=∞；actor 阈值 0.5m；验证 40m 内 reactive IDM actors），通过且渲染完成才复用否则丢弃并从 realized 状态重渲染；state agreement 非 pixel。
  - **设置/结果**（论文，未复现）：**World Engine** on NAVSIM-v1 scenes（multi-traversal Gaussian-splatting 重建），**AutoVLA**（Qwen2.5-VL-3B-Instruct，多相机历史 + ego dynamics + navigation，10 poses/5s），reactive IDM；GRPO post-training：1,087 failure+clean 有效重建场景，16 candidates/scene（20 frames/12s，World Engine PDM reward），8×H100 聚合 GPU-h；评测 World Engine navtest-failure reactive simulation PDMS/SR/EP。效率：mean sim-step latency **364.48→138.91ms（2.62×，−61.9%）**，rollout **105→61 wall-clock h / 840→488 H100 GPU-h（−42%）**，端到端 **1.72×**；VLA trajectory drafter hit rates depths1/2/3 **96%/78%/54%**（均值76%）；KERV verifier 接受全部 evaluated drafts 2.62×（base pose match 78.9%/1.53×，regret 66.3%/2.31×，Spec-VLA2.43×，WA-SpecDec2.49×，ASD2.31×）；Table1 PDMS/SR/EP/GPU-h：VADv2 supervised62.74/74.51/47.59，VADv2 RLFT67.56/73.35/51.86/1072；AutoVLA supervised58.67/63.93/54.03；AutoVLA standard RLFT **72.13/75.96/68.39/840**；hard-negative67.92/71.33/56.10/496；fewer rollouts63.09/68.54/50.50/504；short horizon64.96/68.44/51.01/489；**AutoVLA+SpecRender 71.33/76.01/69.31/488**（较 standard 低 0.80 PDMS，摘要称 within 1%；较 supervised +12.66 点；优于所有 matched-budget alternatives）；matched reactive rollouts 轨迹/reward 分布/within-state variation 接近（Fig5）。
  - **审计/边界**：**无代码/权重**（占位项目页），需 World Engine+3DGS 场景+AutoVLA checkpoint+8×H100；state-not-pixel verifier 使遮挡附近/40m 外 ungated distant actor 小 pose 偏差可改变复用帧；急转/大幅 replanning 降低后层命中率/增加 fallback；depth5 命中率 <20%；adaptive speculation 未来工作；单一模拟器/策略；非 CARLA 0.9.x/fixed-rig 6V/LiDAR/radar；无 S5 work-zone/教师；**generative-simulator rollout/RL post-training 加速 watchlist**（不改 S7 6V 顺序/SafeDriveVLA fallback）。

详见 `notes/ad_models/SPECRENDER_NOTE.md`。

## 7gj. 本轮新增：RCGOcc

`test_rcgocc_contract.py` 已运行通过（读 snapshot/论文事实，CPU only）：

- **RCGOcc**（arXiv **2612.21626v1**，2026-12-14，15 页；cs.CV；paper **arXiv nonexclusive-distrib 1.0**；**accepted AAAI 2027**；首尔大学；**paper-only 无公开 repo/代码/权重/项目链接**；未下载数据/权重；无本地运行）：
  - **方法**：**radar-camera 3D semantic occupancy 预测**（perception-only 非 planner）：多视角图像 + pillar radar encoder BEV → lifted 3D voxel features；可学习 3D Gaussian set 经 4 层 decoder；**SGS** 按 object scale 分 small/large foreground/background，对选中前景 Gaussian 分裂为尺度依赖 child primitives（Ks≥Kl；child 继承父速度、尺度 sj/√K 使协方差缩小 K 倍）；**MSS** 在 [4,2,1,1]m voxel 尺度迭代 SGS（Kl[2,3,5,5]/Ks[2,4,6,6]）并用 sparse3D conv+head 融合；**GTM** 用 ego motion+预测速度对齐历史 Gaussian，按 scale group cosine+空间重叠合并（opacity-weighted mean/covariance 分解），FIFO 保留 past8 帧，aux reconstruction loss 细化，作为 temporal cross-attention compact memory；loss occupancy（focal+CE+Lovász）+Gaussian splatting/scale/velocity/temporal 重建；训练 24ep OmniHD-Scenes/36ep Occ3D-nuScenes；ResNet-50 544×960/256×704。
  - **结果**（论文，未复现）：**OmniHD-Scenes**（6 surround cameras+6 4D imaging radars，11 类 occupancy 240×160×16@0.5m）multi-frame **38.4 SC IoU/25.8 mIoU @7.4 FPS RTX4090**（+4.4 SC IoU/+4.0 mIoU over Doracamom），single-frame **RCGOcc-S 35.1 SC IoU/23.0 mIoU @8.5 FPS**（+3.6/+3.5 over Doracamom-S）；夜间/雨天（Table7）**35.7 SC IoU/24.1 mIoU**（+3.5/+3.8 mIoU over MetaOcc/Doracamom）；**Occ3D-nuScenes**（6 cameras+5 conventional radars，17 类 occupancy 200×200×16@0.4m）multi-frame **mIoU47.0/IoU76.5**（+1.5/+1.7 mIoU over ALOcc/REOcc）；消融 vs ViewFormer+radar baseline SGS+1.9/MSS+0.6/GTM+1.9（共+4.4 mIoU），foreground-only +0.5 mIoU/−8.3ms，SGS +0.3 mIoU/少14.3% Gaussians/−2.8ms，GTM 减79.0% Gaussians/+0.5 mIoU over group-agnostic/velocity compensation+1.8 mIoU/reconstruction loss+1.0 SC IoU/+0.3 mIoU；单 RTX4090 7.4 FPS（~135ms）/8.5 FPS。
  - **审计/边界**：**paper-only 无代码/权重/项目 URL**；**5/6 radar 数量超 S7 官方 radar≤4 限制**（Occ3D-nuScenes 5 conventional radars、OmniHD-Scenes 6 4D radars；S7 5-radar rig 本身已超 challenge max4），需减 radar/重训/适配；无 S7 fixed-rig 1600×900 相机标定/FOV/CARLA 0.9.x 传感器契约；perception-only 无 planner/control/轨迹；离线 benchmark 非 CARLA/Bench2Drive 闭式；7.4 FPS RTX4090 <10Hz，无 3090/onboard 延迟/显存；无 S5 work-zone/LEAD 语义/教师；**radar-camera perception 研究 watchlist**（SGS/MSS/GTM 与夜间雨天鲁棒性可参考 S7 radar+camera 感知，但 radar 数量超限/无代码权重/非 CARLA/6V/planner，不改 S7 6V 顺序/SafeDriveVLA fallback）。

详见 `notes/ad_models/RCGOCC_NOTE.md`。

## 7gk. 本轮新增：DriveZip

`test_drivezip_contract.py` 已运行通过（读 snapshot/论文事实，CPU only）：

- **DriveZip**（arXiv **2612.06007v1**，2026-12-03，14 页含补充；cs.CV 主类/cs.AI；paper **arXiv nonexclusive-distrib 1.0**；无 venue；UCAS/南京大学/CASIA；**paper-only 无公开 repo/代码/权重/项目链接**；无本地运行）：
  - **方法**：驾驶 VLA 的 **ViT 内部视觉 token 压缩**（efficiency 方法，非独立 planner）：Stage 1 冻结 ViT 特征上训练三个 evidence heads（actor support/road support/relative depth；actor 标注/road map/冻结 VGGT depth teacher，2 epochs）；Stage 2 冻结 heads 训练 content encoder（128-d）+shared scorer（zero-init，λ0.1）以 trajectory planning objective 学习（1 epoch per retention ratio）；推理无需辅助标注/depth teacher；representative selection=actor/road support+visual diversity/coverage；grouping=image-plane proximity+predicted relative depth；aggregation 由 shared scorer 学习；单 RTX PRO 6000 训练/推理；hosts：ImpromptuVLA-7B（单前 1596×1596，3,249 tokens，block8，frozen Merger，324/3,249=9.97%@10%）、OmniDrive-L（6×640×640，2,400 tokens，EVA block8，tuned projector，240/2,400=10%）、Qwen-Drive-1.0-4B-SFT NAVSIM（3 前视×4 帧，4,260 tokens，ViT block16，tuned Merger，426 tokens=10%=current 88/880+historical 18/180 per image）、NeuroNCAP 单独 3-view ImpromptuVLA compressor（5,472 tokens，block8）；训练 ImpromptuVLA 21,392 records/626 scenes、OmniDrive union 23,792/696、Qwen-Drive NAVSIM 56,806 train windows/12,131 cached navtest（12,146 过滤 15 timestamp failures）。
  - **结果**（10% post-compression token retention，论文，未复现）：nuScenes ImpromptuVLA/OmniDrive-L 平均 collision/road-boundary intersection 最低或并列最低（ImpromptuVLA avg L2 在 Dense ~1% 内；OmniDrive-L 25%/10% 全指标/全 horizon 超 Dense，平均碰撞率降约 40%）；**NAVSIM v1.1** Qwen-Drive-1.0-4B-SFT **PDMS 87.55**（NC97.15/DAC93.19/EP88.60/TTC91.39/Comfort99.99/DDC97.98），超最强压缩 baseline **+3.28 PDMS**，保留 Dense 92.01 PDMS 的 **95.2%**（block8→16 PDMS 82.34→87.55 但累计 ViT token 40%→70% Dense）；**NeuroNCAP reactive**（3-view ImpromptuVLA，100 matched rollouts/method×20 scenarios）：**mean/macro NCAP 2.22/2.07** vs Dense **2.14/2.02**、VisionZip2.16/1.97、GridS2.11/1.99、VisionSelector1.96/1.80、Information Horizon0.72/0.50，唯一 mean/macro 超 Dense 的压缩方法；C@0/1/2/3s 64/61/60/61 vs Dense 66/64/65/65；定性 construction obstruction/crossing 场景 NCAP 5.00 vs Dense 1.96/1.15；**端到端速度**（4 配置）：ImpromptuVLA HF+FA2 0.98s/**1.32×**、OmniDrive-L HF+FA2 0.63s/**1.64×**、ImpromptuVLA SGLang 6.11s/**1.40×**（fastest compression baseline1.18×，request latency−28%）、Qwen-Drive FA2 0.31s/**1.33×**。
  - **审计/边界**：**无代码/权重**；host-specific compressor/压缩层；仅 3 个 VLA hosts+单独 NeuroNCAP 配置；nuScenes 开环、NAVSIM v1.1 非反应式（3 相机×4 帧，非 S7 fixed-rig 6V 1600×900+LiDAR/radar）、NeuroNCAP reactive（3-view ImpromptuVLA），无 CARLA 0.9.x/Bench2Drive 闭环；SGLang 绝对延迟 6.11s 仍高；无 3090/onboard/实车；定性 construction obstruction 非 S5 work-zone 契约；无 S5 语义/教师；**VLA 视觉 token 效率研究 watchlist**（对 SafeDriveVLA/Orion-Lite 单前视 fallback 效率有参考；不改 S7 6V 顺序/SafeDriveVLA fallback）。

详见 `notes/ad_models/DRIVEZIP_NOTE.md`。

## 7gl. 本轮新增：CarlAnomaly（含代码级静态审计）

`test_carlanomaly_contract.py` 已运行通过（读 snapshot/论文/site/GitHub 静态文件与代码事实，CPU only，无 GPU/CARLA/数据/权重）：

- **CarlAnomaly**（arXiv **2612.06583v1**，2026-12-03，18 页；cs.CV 主类/cs.AI/cs.ML；paper **arXiv nonexclusive-distrib 1.0**；**accepted WACV 2027**；OVGU Magdeburg/TU Graz；站点 `carlanomaly.de`；GitHub `carlanomaly/devkit` MIT commit **`e028a047fee17556e92c148ce197338f6f28985e`** 2026-12-15 67 files、`carlanomaly/baselines` MIT commit **`bc5ece1701b69da6dcbc38984ee48dc2879cb8a8`** 2026-12-15 60 files；数据 **CC BY 4.0 1.3TB 未下载**；无本地运行）：
  - **数据/传感器**：CARLA simulator **6 towns**、clear/rain/fog 连续天气插值、同步 **10 FPS**；4 RGB cameras front/left/right/rear 1920×1080 重叠 FOV + depth + semantic/instance segmentation masks；语义 LiDAR **64 通道/120 m**（instance ID 与相机分割一致）；GNSS/IMU/weather metadata（太阳/降水/风/雾）/collision（actor IDs/强度）/driver controls（throttle/brake/steering）；**无 radar**；paper/site 未说明 CARLA 版本；训练 **101 正常场景×5min**（3,000 timesteps each，8h25m）；测试 **627 场景×30s**（107 正常/53m30s + 520 异常/4h20m）；总 **728 human-verified scenarios/491,100 annotated timesteps/>13.5h/1.3TB**；**9 anomaly types**（unknown/contextual/temporal/covariate：debris spawn、turned-off traffic lights、flickering traffic/street lights、erratic driver、vanishing actor、instant weather change 等）；**4 tiers**（sample 像素/LiDAR 点、sensor 单读数、timestep 全传感器、scenario 整段；无空间范围类型从 timestep 进入）；每异常场景单类型事件；双人独立审核 unanimous Good（κ0.47）。
  - **结果**（Table3 AUROC/AP/FPR95，仅正常训练，pooled test）：Random sample 50/0/95、scenario 49.6/83.0/94.7；RGB DeepLabv3 MaxLogit sample 79.1/0.2/91.4、sensor 48.9/5.0/94.5、timestep 42.4/8.9/98.7、scenario 48.8/82.3/91.6；Mask2Former RbA 42.4/2.4/99.7、64.4/17.7/89.2、58.8/18.6/92.3、58.4/88.7/93.5；LiDAR Mask4Former MaxLogit 56.6/0.0/99.6、48.4/5.1/95.3、48.8/10.1/95.1、46.2/82.2/92.5；Frame Prediction MSE 73.6/0.1/99.9、49.9/5.0/94.2、49.8/11.4/95.7、59.0/87.5/90.7；V-JEPA2 L2 sensor 56.0/6.4/92.6、timestep 62.4/21.8/91.9、scenario 65.9/91.3/88.8；Late Fusion timestep 69.6/23.4/86.6、scenario 69.0/91.6/93.5；无 detector 全类型/层级稳定泛化，sample-level 不转化更高层，late fusion 最好 pooled timestep/scenario AUROC（主要 V-JEPA2+weather），V-JEPA2 检出最多场景/平均 capped delay 最短但绝对延迟仍高。
  - **代码级静态审计**：devkit Python≥3.10，deps numpy/pandas/pyarrow/Pillow/torch + `pytorch-ood @ git+https://github.com/kkirchheim/pytorch-ood@ccae5511...`；PyTorch 数据集模态 index 对齐；官方 `PixelEvaluator`/`PointEvaluator`/`SensorEvaluator`/`TimestepEvaluator`/`ScenarioEvaluator`（AUROC/AUPR/AP/FPR@95TPR + scenario TTD α0.01）；`carlanomaly-download` 分片下载（base=front camera+vehicle data+labels；`--parts lidar --splits test` 等）；baselines Python3.11+ req carlanomaly devkit/torchvision/tqdm/tensorboard/matplotlib/scipy/`spconv-cu124==2.3.8`/fpsample/omegaconf/transformers；`download_checkpoints.sh` 6 checkpoints（deeplabv3_r50_msp.pt、unet_ffp.pt、mask4former.pt、mask2former_swin_l_full.pt、vjepa2_predictor.pt、weather_resnet18.pt）从 data.carlanomaly.de 未下载；Mask4Former checkpoint repo 外训练，Mask2Former 来自 HF transformers；图像缩 960×540（V-JEPA2 256×256），V-JEPA2 首16/末12 timesteps ~9% 不计分；快照保存 14 文本/代码文件+trees/commits，未下载数据/权重，系统无 torch/pytorch-ood 未运行。
  - **审计/边界**：**CARLA 版本未在 paper/site 说明**；4 相机+64 线 LiDAR+GNSS/IMU/weather/collision/control，**无 radar**，非 S7 fixed-rig 6V 1600×900+LiDAR/radar；是 CARLA **感知/OOD anomaly benchmark**（非 planner/control，无闭环路线/轨迹输出）；simulation-only/sim-to-real gap；sample masks 由 CARLA actor IDs 生成可能与人类概念不一致、偶发 simulator artifacts；front-camera-visibility 要求排除主要侧/后视/LiDAR/动力学异常；baseline 降采样前视单相机（除 LiDAR）；无 S5 work-zone/LEAD 语义/教师；数据 1.3TB/checkpoints 未下载；**CARLA anomaly/OOD perception benchmark + devkit watchlist**（不改 S7 6V 顺序/SafeDriveVLA fallback）。

详见 `notes/ad_models/CARLANOMALY_NOTE.md`。

## 7gm. 本轮新增：BATPriors

`test_batpriors_contract.py` 已运行通过（读 snapshot/论文事实，CPU only）：

- **BATPriors**（arXiv **2612.13257v1**，2026-12-08，11 页/5 图/3 表；cs.RO；paper **arXiv nonexclusive-distrib 1.0**；无 venue；重庆大学/清华大学；**paper-only 无公开 repo/代码/权重/项目链接**；GitHub 标题检索 0 匹配；无本地运行）：
  - **方法**：行为感知轨迹先验端到端规划：Qwen2.5-0.5B（LoRA）+ 冻结 DINOv2/SigLIP 双塔视觉编码器编码多视角/ego-motion/导航指令；9 个行为查询（3 横向×3 纵向；纵向阈值=4s ±0.5m/s² 匀加速偏移；横向阈值=训练 |offset|<1m 子集均值±2σ）对多层 VLM 隐特征 cross-attend，时间解码器相对恒速参考预测纵向/横向/航向残差；训练仅监督专家行为标签分支（0.5 L_res+0.5 L_abs）；每个先验独立采样 G 个高斯噪声候选，时间步条件扩散残差细化，在 8 个 waypoint 沿车体对齐矩形（ego 尺寸+clearance）在 BEV 网格 N_lon×N_lat masked average pooling + softmax waypoint 权重残差融合；训练组按 ρ_j、k_j=round(T(1−ρ_j)) 监督；内部评分头（DAC/NC/Comfort/TTC BCE、EP pairwise margin ranking，仿 DriveSuprim）+ 冻结外部评分器 [14]《Driving on registers》各自归一化后等权融合选最高分；三阶段训练（Qwen2.5-0.5B LoRA/冻结视觉塔训练 behavior queries；冻结 BEV encoder 训练扩散生成器；新评分头训练内部评分器），4×NVIDIA RTX A6000；未报告训练时长/epoch/数据划分规模。
  - **结果**（NAVSIM v1/v2 navtest，论文，未复现）：**NAVSIM v1 PDMS 92.7**（NC 98.9/DAC 99.1/TTC 96.5/C 99.7/EP 87.7；12,146 场景，4 秒 2Hz），Table1 最高，+1.5 vs DiffusionDriveV2 91.2、+2.1 vs ManeuverFlow 90.6、**+0.7 vs SparseDriveV2 92.0**；DAC 并列最高，但 EP 87.7 低于 SparseDriveV2 88.6/iPad 88.0/LatentVLA 88.2；**NAVSIM v2 EPDMS 89.3**（NC 98.9/DAC 99.0/DDC 98.8/TLC 100.0/EP 90.4/TTC 98.5/LK 94.1/HC 97.6/EC 65.7），Table2 最高，+0.4 vs EponaV2 88.9、+1.1 vs DiffusionDrive 88.2、+1.8 vs DiffusionDriveV2 87.5；NC/DAC/TLC/EP/TTC 第一，但 LK 94.1/EC 65.7 偏弱、DDC 98.8 低于 99.2–99.6 同行；消融：无细化 clustered anchors 83.7/free queries 88.5/behavior-mode queries 89.0 PDMS，细化 +5.8/+3.9/+3.7，geometry-aware sampling 92.4→92.7；selector internal 92.0/external 91.4/hybrid 92.7。
  - **审计/边界**：**paper-only 无代码/权重/项目链接**；无 venue，论文未单列 Limitations；NAVSIM v1/v2 **非反应式开环**（他车不响应 ego 计划），无 CARLA 0.9.x/Bench2Drive 闭环、无 S7 fixed-rig 6V 1600×900+LiDAR/radar、无雷达/传感器融合；依赖 Qwen2.5-0.5B/DINOv2/SigLIP/LoRA/NAVSIM/外部评分器 [14]/DriveSuprim 条款独立；4×A6000 三阶段；无 S5 work-zone/教师；**NAVSIM 规划 SOTA 研究 watchlist**（不改 S7 6V 顺序/SafeDriveVLA fallback）。

详见 `notes/ad_models/BATPRIORS_NOTE.md`。

## 7gn. 本轮新增：WSP-AD（Weight-Space Programming for Autonomous Driving）

`test_wsp_ad_contract.py` 已运行通过（读 snapshot/论文事实，CPU only，无 GPU/CARLA/HUGSIM/nuScenes/实车）：

- **WSP-AD**（**Weight-Space Programming for Autonomous Driving: From Benchmarks to a Real Car**；arXiv **2612.19363v1**，2026-12-11，8 页；cs.RO；paper **CC BY 4.0**；无 venue；Coburg University/Robert Bosch；**paper-only 无公开 repo/代码/权重/项目链接**，仅 ref [1] WSP blog；GitHub 标题检索 0 匹配；无本地运行）：
  - **方法**：LLM agent（Claude Opus 5.5 in Claude Code 2.1.318）+ 容器 + 单 A40 GPU；读训练后的权重 θ、网络代码、tuning set 与目标，前向探针理解单元后无梯度直接改极少数权重得 θ'；只改权重不改架构/代码，禁止反向传播/优化器/大规模自动搜索，允许前向/小闭式（least-squares fit）/少量候选实测；1/2/4/8h sessions 组成 24h chains，session 间延续文件/权重并获知验证表现；最大编辑 ~76,000 值=0.06% UniAD 权重；UniAD 实验总 374h 编辑（每 GPU）。
  - **结果**（论文，未复现）：UniAD nuScenes 开环 L2 0.942→0.858m（8h chain，**−9%**）、碰撞 0.29%→0.22%（三 horizon 均），四 chain 均降误差且更长 session 收益更大；但四网络在 **HUGSIM 闭环 436 场景**全部更差（8h 最低开环误差网络 **−2.3 分**，其余 −1.0 至 −2.4；首帧 ~3% 帧贡献 8h 改进 79%）；HUGSIM 闭环直接编辑（88 nuScenes 街道调参→348 KITTI-360/Waymo/PandaSet 测试；原 UniAD 30.0）：1h −1.2/2h −3.5/4h +1.3/**8h +1.5 分**（原网络两次评测差 1.3，收益 16/20h 后才出现）；anti-stall edit（u=ReLU(1.2−v̂) 低速推轨迹前移，改写 1 隐藏单元）超时 4.6%（20/436）→0%、到终点 26.4%→31.0%，副作用等待静态车让行处变差；其他 oncoming-car/speed cap/swerve（extreme +5.8 但 easy −16.6，42.0% 撞静态物）；16 chains 交通类型迁移（easy/medium/hard/extreme 场景 80/157/96/103）：同类中位 **+4.1**（13/16 提升，medium +5.8），相似组四格正迁移，不相似 8 格 6 负 1 零 1 正（+0.6），extreme→easy −3.1、medium→extreme −3.2；调→测表 easy +0.2/+0.9/−1.1/0.0、medium +1.6/+5.8/+0.6/−3.2、hard −0.3/−0.2/+4.1/+3.2、extreme −3.1/−1.0/+0.7/+4.2（原网络两次评测列间波动 1.5/0.6/3.8/0.1）；Qwen-Drive 1:6 模型车（仅前视/模型城市/5s 路径）三编辑（1 attention head go 起步、5 attention heads stop 停车、3 隐藏单元抵消加速度尖峰）在 1,402 held-out 帧 replay 清晰路静止起步 **16.6→92.0%**、红灯停线后 **78.7→81.3%**，实车闭环仅手评定性。
  - **审计/边界**：**paper-only 无代码/权重/编辑结果**；仅 1 LLM/1 模拟器、每条件单 chain、每网络评测 1 次、无梯度微调/随机编辑对比；374h GPU 编辑成本；HUGSIM 原网络评测波动可达 3.8 分；实车闭环仅手评定性；HUGSIM 3DGS 闭环模拟器≠CARLA 0.9.x/Bench2Drive；UniAD nuScenes 六相机环视≠S7 fixed-rig 6V 1600×900+LiDAR/radar；Qwen-Drive 单前视 1:6 模型车；无 CARLA 评测/radar/LiDAR/10Hz；无 S5 work-zone/教师；**闭环评测/权重编辑研究 watchlist**（不改 S7 6V 顺序/SafeDriveVLA fallback）。

详见 `notes/ad_models/WSP_AD_NOTE.md`。

## 7go. 本轮新增：OverDrive（含代码级/CPU 测试审计）

`test_overdrive_contract.py` 已运行通过（读 snapshot/论文/代码事实 + CPU core pytest 记录，CPU only）：

- **OverDrive**（arXiv **2612.13518v1**，2026-12-08，17 页含参考文献与 2 页 proof appendix，17 图/4 表；cs.LG 主类，交叉 cs.DC/cs.RO；paper **arXiv nonexclusive-distrib 1.0**；无 venue；KIT/Cambridge；**Apache-2.0 repo** `jzstark/OverDrive-Serving` commit **`04c547f1340378baaf5d73b31b051a353199381f47fa3be69bd29e4ee0096867`**，2026-12-08T15:03:38Z，489 files/10,976,031 bytes，snapshot 65 文件 + tree/commits/CPU test；无上游权重/数据下载，无 GPU/CARLA 运行）：
  - **系统/方法**：面向已有 VLM 驾驶程序的 serving 优化/搜索+在线帧调度（非 planner）：统一声明 scopes/values/stages/effects/states/future readers/observable outputs + binding entry code；analyzer 推导 delete unused pure outputs/hoist/reuse/retain/optional-output/guarded init/prefix reuse、阻止未知 effects reuse；backend 声明工具设置与 `run` 或 split `ingest/generate/advance` ops；search 开发输入按组搜索冻结 shortlist；qualifier 未见输入用有限总体超几何 UCB（shortlist Bonferroni）在 fidelity α 下筛最快；planner 选 **every-m(1,2,4,8,16)/ingestion-first/latest-ready**，拒绝 Keep/history 跳过或丢历史；executor 单 live lease 且每 ingest 一次 advance；runtime 记录 source/publish 时间戳；delivery 哈希 program/spec/weights/backend/build/installed identity。
  - **5 程序/结果**（单 RTX 4090 24GiB，每程序独立 env/container；论文报告，未复现）：SimLingo（单前视 CARLA agent direct/description，记录 Town05 capture，PyTorchGraph，exact gate）、MindDrive（上游六相机 CARLA/B2D agent+时间记忆+两语言专家，PyTorchStream/Docker/CARLA0.9.15，1% normalized RMS gate）、Impromptu（Qwen2.5-VL-3B nuScenes 前视 171 JPEGs，vLLM/TensorRT-LLM/SGLang，63 固定格式 tokens 前移 prefill，0.5m gate）、SafeAuto（Video-LLaVA/BDD-X 视频 3 问，PyTorch，exact answers；FP4 偏差过多）、Alpamayo（Alpamayo-1.5-10B 经 FlashDrive expert，四相机四帧窗口/流式 KV/diffusion action head，PhysicalAI-AV，相同文本+max XY≤5cm gate）；单帧 **1.5–1.9×**、Alpamayo 超 FlashDrive expert **1.20×**（FlashDrive 比原 Alpamayo 快 4.3×；89/89 输出一致）、流式 **1.6–2.4×**；Impromptu tuned vLLM **849→499ms(1.70×)**、TensorRT-LLM **1268→521ms(2.44×)**，171 图轨迹≤0.5m；freshness abstract **≤3%→49–63%**、§7.3 负载下比丢 stale 高 11–24 点且轨迹与 full-history 一致（MindDrive 200ms 每帧 64–67%；150ms 每帧 2–3%/丢 stale 37–40% 改轨迹/OverDrive 55–63%；Alpamayo 400ms 每两帧+11–13 点并复现全部 90 条 full-history 轨迹，500ms ingestion-first+15–24 点/变化≤2.03cm）；CARLA 动机 MindDrive 六 B2D 路线 age 0→500ms DS **79→60**/碰撞 **2→5**；SafeAuto 5.69×10^18 配置 9.2h，Table4 OverDrive 1074/1057/1136ms vs greedy 1740/1696/—、SMAC 1657/1700/1604ms，三次比最佳 baseline 快 29–38%/比 SMAC 1.41×，在线 dispatch 11–417µs/frame。
  - **代码级审计/边界**：root Apache-2.0；core Python≥3.8 **零第三方依赖**；harness core Python≥3.11 需 avh-sdk/pyarrow/duckdb/pandas/pyyaml（未装/未跑）；harness SDK 零依赖；snapshot `code/overdrive` 跑 `pytest tests/test_core.py` **19 passed in 18.00s**（CPU-only，fake backends/确定性 optimizer；REPRODUCING 称 make check 37 项含 test_frame_program，未跑）；examples/container 硬编码 `/home/stark` 与绝对 Docker mount 需重绑；论文 RTX 4090 24GiB 非 3090；CARLA 仅上游 SimLingo 记录 Town05 capture+MindDrive Bench2Drive/CARLA0.9.15，**非 CARLA 0.9.16/S7 fixed-rig 6V+radar/LiDAR**；fidelity 依赖声明 effects/`deviates` 阈值/qualified 总体非安全认证；无 S5；**serving freshness/latency 优化 watchlist**（不改 S7 顺序/SafeDriveVLA fallback）。

详见 `notes/ad_models/OVERDRIVE_NOTE.md`。

## 7gp. 本轮新增：PlanChange / AARI

`test_planchange_contract.py` 已运行通过（读 snapshot/论文事实，CPU only，无 GPU/CARLA/nuPlan/权重）：

- **What Does My Plan Change? Learning Plan-Conditioned Agent Responses from Matched Interventions**（arXiv **2612.05887v1**，2026-12-03，19 页/9 图；cs.CV 主类，交叉 cs.LG/cs.RO；paper **CC BY 4.0**；Preprint 无 venue；同济大学；**paper-only：code/protocol/data 仅称 will be released，arXiv/PDF 无 repo/URL，GitHub 检索 0（2026-12-16）**；无 AARI/MTR 权重/数据下载；无本地运行）：
  - **CARLA 0.9.16 matched-intervention 协议**：sync 0.05s step/0.01s 物理子步最多 10/无渲染；1 ego+4 Traffic Manager 周围车；1.1s 历史（11 帧）+8s 未来（80 帧）@10Hz；plan A 保车道，plan B 右变道或目标减速 4m/s(following)/2m/s(intersection)；同状态四分支 **A/A_repeat/B/B_repeat**（world reload、TM seed、固定 spawn、30 warm-up）；repeat gate 四车/80 帧重复对 max 3D pos≤0.1m、p95≤0.03m、max 3D vel≤0.1m/s（+plan 可行/跟踪/A-B 差≥0.5m/无碰撞）；标签 responsive d_ip>max(0.1m,5s_ip) 或 d_iv>max(0.1m/s,5s_iv)、low-response ≤max(0.02m,2s_ip)/≤max(0.02m/s,2s_iv)、否则 uncertain 不计分。
  - **数据/方法**：train Town10HD/01/04 393 groups（153 变道/124 跟车/116 路口；351 new+42 Town10HD），val 65；test1 未见 Town03+05 84 groups（131 responsive/202 low/3 uncertain）；test2 未见 Town06+07 68 groups（159 responsive/113 low/0 uncertain）完全 held out；Town07 无合格变道 cluster；**AARI** 冻结 ReactSim-Bench MTR（~65.8M，64 queries/6 decoder/NMS 6 modes）+ **0.52M** pathway；8s plan@0.5s→16 tokens（x,y,sinψ,cosψ,vx,vy,t；7→64→64 MLP tanh target-agent frame）；agent query 冻结 256-d encoder feature+7-d last state+256-d mean map；action–agent/agent–agent(null slot)/每层 query injector 残差注入 6 decoder layers；heads 冻结；损失 L_fact(A)+L_fact(B)+L_fact(nuPlan)+λ_resp L_resp+λ_anc L_anc+λ_low L_low+λ_prior L_prior（初始梯度范数各为 L_fact 1/10）；Pooled/Relational 7380 updates，后续 3000 updates；AdamW lr1e-4/wd0.01，3 seeds，单 RTX 4090，AARI 3000 updates 77–107min。
  - **结果**（论文，未复现）：test2 **AARI RE1.111m/skill57.6%/top40.2%/AUROC0.950/LFC0.100m/coverage66.9%**，test1 skill43.2%，nuPlan minADE6 0.787m；MTR null RE2.622/0/AUROC.500/cov37.1；IDM RE1.760/32.8/AUROC.688/LFC.070；AARI w/o paired RE2.540/3.1/AUROC.544；AARI-mean paired RE1.223/53.4/top−0.8/AUROC.927/cov46.1；Pooled-mean RE1.351/48.5/top−12.2/AUROC.931/test1 36.8；事实-only 控制≤14%；配对监督降响应误差 **42%（test1）/56%（test2）**、恢复 **43–58%**（vs 控制≤14%/IDM32.8%）；单 plan 随机 2.5× executions 35.1%（0.8×13.7%）；闭环重预测 MTR30.5%、AARI-mean w/o paired28.1%（LFC0.51/1.15m；配对模型 skill−21.1%）；未见 plan（following2/6m/s、intersection1/3m/s、左变道、右变道延后1s；136 groups/115 admitted）不重训 AARI 恢复 **43.5%** vs 控制1.5%/IDM31.3%（top26.5%）；跨控制器 unseen conservative/aggressive AUROC0.878/0.797 vs 默认0.875 但幅值不迁移（保守跟车实际1.15m vs AARI 预测3.12m；skill **−34.6%/23.2%**）；nuPlan IDM（332 train/145 logs；150 test/64 logs；plan B 0.5s 后刹停）RE4.37→3.60m（Δ−0.77 CI[−0.97,−0.60]）恢复16.2% vs控制−1.8%/AUROC0.835 vs0.649；later-log Δ−0.68m；factual minADE6 退化1.36m vs控制1.22/MTR2.30、coverage48.0% vs49.4%；标签噪声0.01m；22个被拒组 AARI 仍恢复40.8%/66.3% vs控制≤8.4%；26–33% responsive agents 10次扰动中至少切换一次。
  - **审计/边界**：**code/protocol/data 未发布**；无 AARI/MTR 权重；CARLA 0.9.16 无渲染 state/actor/TM oracle（无相机/LiDAR/radar）；1 ego+4 周围车、3 类交互、7 towns；AARI 0.52M 增训于冻结 65.8M MTR；跨控制器幅值不迁移/闭环重预测可伤害配对模型/ repeat gate 丢弃组/Town07 限制/nuPlan factual minADE6 退化；无 S7 fixed-rig 6V+radar/LiDAR、非 planner/controller、无 S5 work-zone/教师；**CARLA reactive-agent 反事实评测协议 watchlist**（不改 S7 顺序/SafeDriveVLA fallback）。

详见 `notes/ad_models/PLANCHANGE_NOTE.md`。

## 7gq. 本轮新增：CARLA/SUMO Inertial（含代码/metrics CSV 审计）

`test_carlasumo_inertial_contract.py` 已运行通过（读 snapshot/论文/代码/CSV 事实，CPU only）：

- **Evaluating the Realism, Utility, Diversity and Coherence of Synthetic Inertial Driving Data from CARLA and SUMO**（arXiv **2612.19481v1**，2026-12-11，13 页/3 图/6 表；cs.RO 主类，交叉 eess.SP；paper **CC BY 4.0**；无 venue；UNICAMP/UFERSA；**LGPL-3.0 repo** `H-IAAC/simulated_driving_behavior` commit **`6a176c8e3f7428388d84f2948eee1526895a8b5f`**（2025-09-17，261 files/381,712,888 bytes，snapshot 39 文件 + tree/commits/cpu_metrics_check；381.7MB 合成 CSV 未下载；UAH-DriveSet 未分发需外部下载；无本地 CARLA/SUMO/训练运行）：
  - **pipeline**：CARLA 0.9.15 Town01 + SUMO 2.3.10 Town01（官方 2D 对应地图），10 routes，normal/aggressive；参数手动固定 vs Groq **Gemma 2 9B IT** per-route（20 组参数）；~10 背景车；CARLA 同步/灯冻结绿灯/TM 7 参数；SUMO EIDM+SL2015 29 参数；10Hz 传感器；CARLA 194min（fixed）/201min（LLM），SUMO 216/293min；UAH-DriveSet 6 司机/6 车 >500min（normal/aggressive/drowsy；仅用 normal+aggressive，5 司机 ~250min train/~60min val；acc/gyro 10Hz、GPS 1Hz 最近邻上采样/merge_asof）；共有传感器特征（SUMO 加速度幅值/速度/角度；CARLA 三轴 acc/gyro+幅值+角度；丢弃绝对位置）；RF/SVC/XGBoost 超参搜索（8 runs，方差 0）；指标 TRTS/DS/PS/t-SNE/频域。
  - **结果**（论文，未复现）：**TRTS F1 最高 0.54**（sumo_llm .54/sumo_fixed .50/carla_llm .50/carla_fixed .43）；**DS F1 四集均 1.00**（RF 完美区分 real/synthetic）；**PS F1 真-only UAH SVC 0.79 最好**，所有合成增强降低（sumo+UAH 最好 0.74、其余 0.73；carla+UAH 最好 0.66、其余 0.61–0.65；纯合成 carla_llm 0.44/sumo_llm 0.42/carla_fixed 0.38/sumo_fixed 0.34；SUMO 退化小于 CARLA）；t-SNE 时间/频域明显分离、SUMO 几乎无路口/CARLA 无路口、LLM 参数未显著改善多样性/结果。
  - **代码级审计/差异**：`.envs` pin carla==0.9.15、sumo==2.3.10/traci==1.23.1/sumolib==1.21.0、sklearn 1.3.2/1.6.1、xgboost 2.1.3/3.0.0、tensorflow 2.13.1/2.19.0、mlflow 3.1.1、groq 0.22.0/0.15.0；`carla_utils.py`（IMU/GNSS 回调、sync、set_freeze_traffic_lights 置绿、TM spawn、可选 sensor_tick/noise 默认 0）、`sumo_simulation.py`（traci/角度差分 gyro_z）、`llm_api.py`（Groq gemma2-9b-it）、`loader.py`/`preprocessor.py`；**训练 notebook 用 `sliding_windows(window_size=10, step_size=5)` 在 10Hz 数据上=1s 窗口/0.5s 重叠，与论文 §3.4 “10-second windows with 5-second overlap” 不一致**；metrics CSV 四舍五入后 **25/25 行匹配论文 Table4/5/6**（CPU 复现）；`sliding_windows` 取首行 label/padding 分支不可达；`carla_llm.json` 含负百分比（ignore_signs_percentage -0.39）而 `verify_parameters` 仅 clamp 部分 factor/startupDelay。
  - **边界**：非 AD planner/controller；CARLA 0.9.15 Town01 小范围惯性数据，无 S7 fixed-rig 6V 1600×900+LiDAR/radar、无 S5 work-zone；LGPL-3.0 与外部 UAH 条款；381.7MB 数据未下载；无 CARLA/SUMO/模型训练运行；**S7/S5 合成惯性数据真实性验证 watchlist**（不改 S7 6V 顺序/SafeDriveVLA fallback）。

详见 `notes/ad_models/CARLASUMO_INERTIAL_NOTE.md`。

## 7gr. 本轮新增：OOD-Aware PnP (LAPnP)

`test_oodaware_pnp_contract.py` 已运行通过（读 snapshot/论文事实，CPU only，无 GPU/CARLA/数据集/权重）：

- **OOD-Aware Joint Prediction and Planning for Autonomous Driving with Contrastive Learning and Reconstruction-Based Filtering**（arXiv **2612.15629v1**，2026-12-09，19 页/13 图/4 表；cs.RO；paper **arXiv nonexclusive-distrib 1.0**；无 venue；NTU Singapore；**paper-only 无代码/权重/项目链接**，GitHub 检索 0；未下载数据集/权重/未运行）：
  - **方法**：dataset-limitation-aware 联合 PnP：EV/SV reward 轴交互模型；每 anchor **8 反事实负样本**=4 个 Stackelberg-inspired 序贯 leader–follower（G21/G22/G11/G12；一次更新 Eq1-4）+ 4 个扩散负样本（D21/D22/D11/D12，仅各 agent 自身历史；100 candidates/agent；10-step 12-D 历史→15-step 12-D 未来；100 扩散步线性 β0.001→0.3；Adam lr1e-4/batch256/5000 epochs；离线生成）；正样本=anchor+noise；LSTM encoder 输入 history+future PnP（Frenet 横向偏差 dt 隐式地图）；对比损失 Eq5（positive+8 negatives，cosine/τ/log-sum-exp，positive 不进分母）；decoder Φ(z) 仅 anchor 重建 MSE Eq6；分类器 Eq7 从静态 K-means 字典（100 classes/agent）取 top M=3 EV plans/O=2 SV 轨迹（L=5 SVs），动态字典 N=9 EV plans（d_ref∈{−4,0,4}m、三 v_ref）→ **384** joint PnP 候选单 batch；l_c,i=max sim(k_i,k+)−max sim(k_i,k−)、l_r,i=mean_t 重建误差；先筛 l_r,i<**1.5** 再 l_c,i>**0.1**，空则 **contingency plan**（v_ref=0 停车/d_ref=0 保车道），否则 argmax(l_c,i+p_i)；阈值在 AV2 固定。
  - **评测/结果**（论文，未复现）：AV2 官方 split 训练；AV2 test 200/RounD 164/HighD 177/nuScenes 183/NGSIM 197 实例线性插值 10Hz，6s 闭式，≤8 SVs；a±2m/s²、yaw rate±6°/s、footprint~4.4×1.8m、6s 偏离>5m 为 OT；指标 OT/RC/FC/AC（成功无 OT/RC/FC，无 progress/comfort）；SV 行为 LOG/COOP/COOPH/ADV；四环境复用初始场景；阈值 NN MD=3000、NN Entropy=3；Table II 聚合 macro AC（LOG/ADV/COOP/COOPH/ALL %）LSTM SP 62.6/64.4/70.8/67.0/**66.2**、LSTM OP 66.8/74.6/78.2/72.2/**73.0**、NN Entropy 45.2/50.0/56.0/48.4/**49.9**、NN MD 69.6/76.8/86.0/75.6/**77.0**、NN Null 36.8/40.4/47.0/40.8/**41.3**、LAPnP0 77.5/86.2/93.6/83.8/**85.2**、**LAPnP1 77.4/86.0/93.8/84.0/85.3**（最佳，+8.3 over NN MD/+12.3 LSTM OP/+41.3 NN Null）；LAPnP1 分数据集 AC（LOG/ADV/COOP/COOPH）AV2 83.0/89.0/95.0/90.0、RD 57.3/92.7/96.3/67.1、HD 86.4/72.3/100.0/91.5、NU 69.9/83.1/84.2/76.0、NG 90.9/93.4/93.9/94.9；RD-LOG 最低 57.3%，HD-ADV 72.3% AC/FC 20.9%。
  - **边界**：无代码/权重/checkpoint；额外 GPU 显存存正/负参考表示 + cosine 相似度成本随候选数增长（384 按 (M+N)O^L 扩展）；字典降多样性/灵活性；负样本以 EV-SV 距离为主缺精细伦理/交规；contingency 过保守（OOD 但远离 EV 也可能停车）；SV-SV 碰撞不计；四环境共享初始场景；总体 AC 隐藏 failure mode（FC/RC 可升）；仅 AV2 训练；无 CARLA 0.9.x/S7 fixed-rig 6V+radar/LiDAR、无 progress/comfort/latency、无 S5；**OOD 安全 PnP 研究 watchlist**（不改 S7 顺序/SafeDriveVLA fallback）。

详见 `notes/ad_models/OODAWARE_PNP_NOTE.md`。

## 7gs. 本轮新增：LaVLA

`test_lavla_contract.py` 已运行通过（读 snapshot/论文事实，CPU only）：

- **LaVLA: Learning Latent Reasoning from Evidence–Action Links in Autonomous Driving**（arXiv **2612.21471v1**，2026-12-14，11 页/7 图/7 表；cs.CV；paper **arXiv nonexclusive-distrib 1.0**；无 venue；澳门大学/山东大学/远程商用车；**paper-only 无 repo/代码/权重/项目链接**，GitHub 检索 0 匹配；无权重/数据下载、无本地运行）：
  - **方法**：evidence–action links（视觉证据连接 ego 动作/驾驶约束）与规划质量相关；GPT-6-Astra instructor/extractor/verifier + Qwen-Drive-1.0-4B writer/revise 的 generate–verify–revise 监督构造（raw 26.68 blocks PDMS85.6 → links 5.03/86.8，block factual error 12.58%→3.90%，full 5.27/88.2，+1.4 vs links）；主 VLM Qwen-Drive-1.0-4B，输入 12 图（front/front-left/front-right 3 相机×当前+3 历史帧@2Hz/1.5s）+ego history+nav command→4s 8 waypoints；K=8 latent tokens 单次 prefill；辅助 Qwen3.5-0.8B decoder 仅从线性投影 latents 重建证据–动作 trace（训练无 visual prefix；推理不需 decoder/参考 trace/reconstruction weights/不生成显式推理文本）；无需未来帧视觉监督；三阶段 LoRA rank8/scale16（vision/alignment 冻结）→decoder→joint（λ0.1 weighted reconstruction Eq18；epochs1/1/5；约 3/3.5/20h；16×A800-SXM4-80GB，batch64，lr1e-4，85,109 样本/数据集；NAVSIM 18,179 val/12,146 test；NAVSIM/PAI-AV 分别训练）；LaVLA+Planner diffusion planner 模仿学习于 query+latent hidden states；decoder 容量 0.8/2/4B PDMS 83.05/81.03/79.64、ADE 1.10/1.17/1.28；decoder design 4B vision+CE86.1/4B no-vision CE87.7/0.8B vision+CE87.4/0.8B no-vision CE88.2/4B ours88.5/0.8B ours89.6；reconstruction weights uniform88.2/p^α89.2/ℓ̃88.8/组合89.6（Ḡ0.585→1.406）。
  - **结果**（论文，未复现）：**NAVSIM v1 LaVLA PDMS 89.6**（NC98.7/DAC98.9/TTC95.9/Comfort100/EP84.5），**LaVLA+Planner 90.2**（NC98.9/DAC96.1/TTC95.9/Comfort100/EP86.2；vs OneVL88.8/Qwen-Drive-SFT88.2/DiffusionDrive88.1/SFT-VQA86.0）；**PAI-AV open-loop（OneVL 700 帧）** LaVLA ADE/FDE 2.58/7.49m（差于 QD-SFT 1.32/3.97；略好于 OneVL 2.62/7.53），**LaVLA+Planner 1.21/3.88m** 最优（vs QD-SFT 1.32/3.97/Cosmos-Reason2.86/7.42/Coconut3.29/9.48/SIM-CoT3.40/9.85/SFT-VQA5.49/10.72）；**AlpaSim 300 PAI-AV-NuRec26.02 闭式**：LaVLA+Planner CER all37.7/at-fault17.3、OR20.0、progress40.0%、Score all0.16/at-fault0.25（LaVLA38.3/17.7/23.7/39.7/0.11/0.20；OneVL48.0/26.0/10.0/36.0/0.12/0.17；QD-VQA40.0/12.0/26.0/36.5/0.09/0.17；QD-SFT58.7/13.3/41.3/36.2/0.10/0.19）；总体/at-fault Score 与 progress 领先但 at-fault CER17.3 差于 QD-SFT13.3/QD-VQA12.0、OR20.0 高于 OneVL10.0。
  - **边界**：无代码/权重；无显式 Limitations；自回归 LaVLA 差于 Qwen-Drive-SFT；输出机制/闭式指标不一致；每数据集分训；16×A800 重训练；3 前视相机×4 帧（12 图）非 S7 fixed-rig 6V 1600×900+LiDAR/radar、非 CARLA 0.9.x；无 S5；**VLA latent-reasoning 研究 watchlist**（不改 S7 顺序/SafeDriveVLA fallback）。

详见 `notes/ad_models/LAVLA_NOTE.md`。

## 7gt. 本轮新增：RigSplat

`test_rigsplat_contract.py` 已运行通过（读 snapshot/论文事实，CPU only，无 GPU/CARLA/数据集/权重）：

- **RigSplat: Joint Scene and Rig Refinement for Multi-Sensor Driving Simulation**（arXiv **2612.17894v1**，2026-12-11，26 页含 14 页附录/14 图/20 表；cs.CV 主类/cs.RO；paper **arXiv nonexclusive-distrib 1.0**；无 venue；General Motors；**paper-only 无 repo/代码；论文称 will release nuScenes poses/evaluation protocol 但无 URL，GitHub 检索 0**；无数据/权重下载、无本地运行）：
  - **方法**：动态 3DGS 多传感器驾驶模拟+共享 rig/mounting 精化+radar decoder：静态环境 3D Gaussians+per-actor Gaussians/track completion（训练 lidar/radar 扩展 actor 轨迹）；刚性 rig 共享运动修正（参考 lidar 训练 sweep 时刻 SE(3) 插值到各传感器 capture/held-out time）+常数 camera/lidar mounting 修正（radar 继承共享 rig 修正 M_s=I）；camera/lidar rolling shutter/lidar intensity/ray drop；KISS-ICP lidar odometry+记录轨迹对齐+nuScenes gravity tilt anchoring/backward-odometry warm-up/平滑+nuScenes lidar BA；scene/rig 冻结后 transformer radar decoder 拟合训练 scan（first+second surfaces、count scale m=1/1.375、static radar map 贡献 0.033 F1；radar 仅训练 scan 之间 held-out，新视角未测）；每 scene 单 H100 30k steps；每传感器隔帧 held-out。
  - **结果**（论文，未复现）：**SplatAD 30 场景（PandaSet/Argoverse2/nuScenes 各 10）** RigSplat PSNR/SSIM/LPIPS：PandaSet 27.78/0.838/0.179 vs SplatAD+ 27.61/0.834/0.187→**+0.17dB**[0.13,0.22] 10/10；Argoverse2 30.48/0.861/0.227 vs 29.89/0.850/0.243→**+0.59dB**[0.35,0.90] 10/10；nuScenes 31.86/0.911/0.204 vs 29.63/0.882/0.256→**+2.22dB**[1.73,2.71] 10/10（vs SplatAD reprod +0.70/+1.33/+3.55；除 PandaSet LPIPS 外每项最佳；FID 降 2.6/1.4/10.9）；pose 精度：nuScenes 记录 pose 最差（残差 lidar 对齐 0.93–1.91mrad vs 其他 0.29–0.51；835 scene gyro 0.34mrad/0.1s；odometry 34/35 scene 更接近 gyro，1.6s median1.31→0.55mrad；held-out lidar point-to-plane 11.03→7.48cm/35 scenes；BA 再−1.90cm）；**CARLA 6 合成场景**（已知真值 pose/mounting）去除 90–91% mounting rotation error/95–96% drift，6/6 超 per-image；消融 rig vs per-image +0.32dB（30/30）、vs none+1.07、whole pose vs none+1.52；SplatAD 跨框架+0.13/+0.45/+0.41dB、NeuRAD+0.80dB；UniAD 规划与真实帧 3s 差 0.64m 且碰撞不增；下游 nuScenes 18 val scenes 30m 内 camera 检测器 +1.2–4.9NDS、两个 lidar 检测器 +4.8–9.3NDS；path camera–lidar 保留 95% real NDS（SplatAD+ 89%）；LiRaFusion/RaCFormer 88%/91%；camera>30m 落后 SplatAD+ 0.7NDS；hard nuScenes 20 scenes radar F1 0.575 vs NeuRadar 0.554（5/10 更好）、超 pseudo-radar +0.241F1、14.5 vs17.7ms/scan。
  - **边界**：无代码/poses/eval protocol（仅未来 release 承诺）；pose 步骤手选/BA 仅 nuScenes/刚性 rig 忽略振动/真实驾驶无 pose GT/radar 新视角未测/0.033F1 来自 static map/track completion 远处稀疏；MOISST++ Splatfacto 偏 MOISST++ poses；CARLA 仅 6 合成场景校准验证、非 CARLA 0.9.x 渲染器/闭环；无 S7 fixed-rig 6V+radar/LiDAR 部署/无 planner/无 S5；**multi-sensor sim/rig calibration watchlist**（不改 S7 顺序/SafeDriveVLA fallback）。

详见 `notes/ad_models/RIGSPLAT_NOTE.md`。

## 7gu. 本轮新增：ACTA

`test_acta_contract.py` 已运行通过（读 snapshot/论文/代码/params/records 事实，CPU only，无 GPU/CARLA/LLM）：

- **Agentic Controller Design from Quantitative and Natural-Language Feedback**（arXiv **2612.22550v1**，2026-12-14，32 页/10 图；cs.RO 主类，交叉 cs.AI/eess.SY；paper **CC BY 4.0**；无 venue/录用声明；SUPSI/IDSIA+Politecnico di Milano；代码公开 **`my-rice/acta-agentic-control`** commit `7ff1281db9d8d8044e7b10451973fb125361d368`，328 files/104,584,865 bytes，**README 末尾称 MIT 但无根 LICENSE 文件（GitHub API license None）**，32 files snapshot；无本地 CARLA/Claude API/渲染运行）：
  - **方法**：LLM/coding agent 闭环控制器调参框架（非端到端 AD planner）：task/eval/hard constraints/held-out 冻结，agent 由 incumbent+历史+反馈提案候选配置，冻结 pipeline 闭环合成评估；定量模式 design cost+seed 接受规则；定性模式人对 paired evidence 判断并给自由文本反馈；结束跑一次 held-out；记录候选/指标/反馈/解释/假设/接受。CARLA 案例 **CARLA 0.9.16** Lincoln MKZ Town01 spawn20→30（~352m、两90°弯、2 慢车 4–8m/s、dt0.1、fleet_seed0），固定 path planner（vc/a_lat_max/a_long_max、FOLLOW→LC_LEFT→PASS→LC_RIGHT→SETTLE、trigger/corner gate fzone/return gap）+MPC（kinematic bicycle L=2.86m、N/权重/SLSQP 热启动）+独立 runtime safety filter（执行器/速率/横向加速度限幅、同车道 TTC<2.5s 制动）；agent 只能改 **21 个有界参数**（12 planner+9 MPC；schema 校验+不变量 `trigger_dist≥1.5*acc_safe_d`）、返回结构化 JSON、不改/不运行代码；keep=无接触到终点（pace/comfort 不计门控），人类看视频给反馈；`pyproject.toml` Python≥3.10,<3.13、`carla==0.9.16`、`anthropic>=1.0`、scipy/numpy/matplotlib/rich；`agent.py` 默认 `claude-opus-5` + `ANTHROPIC_API_KEY`。
  - **结果**（论文，未复现）：**fast driver 4 句**：终止 **39.5→30.8s（−22%）**、均速 **8.88→11.41m/s（+28%）**、jerk **3.53→2.89（−18%）**、steer rate 0.185→0.181、速度误差 2.37→1.51、min TTC **2.34→3.78s**、首次 pass 22.0s[137m]→4.2s[14m]（fzone1.0→0.87→0.80、dtrig18→36、vc16→19、qv2000→2800、a_lat_max3.0→3.6）；**cautious driver 5 句**：终止 **39.5→44.9s（+14%）**、均速 **8.88→7.84（−12%）**、jerk **3.53→2.24（−37%）**、steer rate 0.185→0.175、速度误差 2.37→1.30、min TTC **2.34→4.63s**、首次 pass 22.0s[137m]→25.8s[153m]（dsafe10→13/Lret32→24/dtrig18→19.5、fzone1.0→1.3、dpass10→14、vc16→11、rΔδ6000→12000、rΔa30→90；最后一步 jerk−11% 但 steering rate+10% 0.159→0.175，仅半满足；iter4/5 simulator glitch −19/−27m/s² 约0.3s 归因、+约2s 终止）；**held-out Town01**：fast 515m/4 车/3-of-4/46.0s/均速11.2/TTC3.26/无接触；cautious 836m/5 车/3-of-5/107.3s/均速7.8/TTC3.67/无接触；其他：orca_inhand held-out 0.177 自主/0.190 人环 vs random0.271/TPE0.305（1/3 训练 runs）；nanodrone safe success 1.5%/2.3%→95.4%/95.1%、violations 5.692/5.830→0.094/0.222、settling 9.00→3.52s。
  - **CPU 检查/差异**：21 参数（12+9）、9 MPC bounds 全内、invariant18≥15、planner keys12、baseline record/results Town01/2 慢车/dt0.1/race 39.6s/overtakes2/collisions0/finish1.0、`test_results.tsv` rerun pass39.6s/无碰撞；**论文 Table5 baseline 39.5s/0.185 vs master record/results 39.6s/0.1815（rerun 0.1859）**；fast/cautious 最终 session 在分支 `carla_overtake/paper/fast`、`/cautious` 不在 master snapshot；无根 LICENSE 文件。
  - **边界**：非 AD 6V planner；CARLA0.9.16 Town01 几何借对向车道超车（无通用 lane-legality 检查）、非 S7 fixed-rig 6V 1600×900+LiDAR/radar、非 B2D/S5；需 CARLA 服务+Claude API+网络；每候选单确定性 episode/每案例单 campaign/simulation-only/无硬件；人反馈主观+LLM 预训练偏差；未跑 CARLA/LLM；**agentic controller tuning/CARLA MPC+planner watchlist**（不改 S7 顺序/SafeDriveVLA fallback）。

详见 `notes/ad_models/ACTA_NOTE.md`。

## 7gv. 本轮新增：ChassisHarness

`test_chassisharness_contract.py` 已运行通过（读 snapshot/论文事实，CPU only，无 GPU/CARLA/CarSim/LLM/权重）：

- **ChassisHarness: Physics-Aware Safe Coordination of Autonomous Driving and Intelligent Chassis**（arXiv **2612.19520v1**，2026-12-12，14 页/9 图/7 表；cs.RO；paper **arXiv nonexclusive-distrib 1.0**；**PREPRINT submitted to IEEE**，无 venue；NTU/Tsinghua；**paper-only 无 repo/代码/权重/项目链接**，GitHub 标题检索 0 匹配 2026-12-16；无下载/本地运行）：
  - **方法**：四层同构 **Agent=Model(M)+Harness(H)+Skills(S)+Veto(P0)**：S2 异步语义编排 **1–10Hz**（事件触发/变延迟 τagent/语义视觉 hazard prior/基于能力包络的提案、不直接下发执行器指令）；**H 100Hz 确定性四正交 pillar**：① 能力边界（online µ_now/执行器健康 ĥ、双时域可达集、能力包络 E(t) 附着/健康/可行执行多面体/skill affordances/裕度/结构化拒绝码 Crej），② 空间不变性：相平面 (β,r) CBF-QP 前向不变，③ 模态稳定：驻留时间 τdwell=0.25s+单调 Lyapunov 覆盖+凸无扰混合 τblend=0.10s，④ 时延韧性：latency-instability 时间窗（Tcap5.0s/hdot_th0.05/s/τgate0.45s）+SafeFallback；E(t)+拒绝码上行引导 S2；S1 五 skill（AFS_Track/AFS_DYC_Avoid/ABS_Activate/SplitMu_Stabilize/SafeFallback）+VMC 四轮 box-QP/零和主动悬架；S0 1kHz ABS veto；命题/theorem 与 Algorithm1。
  - **测试台/结果**（论文，未复现）：**27-DOF CarSim 2019.0** C-Class Hatchback（Windows x64；1412kg/Iz1536.7；100Hz harness/S1、1kHz telemetry；55m 左弯/whalf3.10m/黑冰后障碍）；S1 Low-µ（v0=18.0、µroad0.54、准确视觉 prior、冰[50,74]m）、S2 Latency（v0=18.2、µroad0.50、冰[48,74]m、380ms+40% stalls）、S3 Halluc+Fault（v0=17.2、µroad0.52、µvis0.58、65% FL 制动故障、冰[52,75]m）、S4 Dry0.85；对照 A unidir/B reactive Brown–Gerdes CBF-QP/C/D direct；**Table IV paired（n=1）** C 在 S1–S3 无碰撞/无越界（S2 clr+1.15m/|β|2.03°/lead+35.1m；S3 clr+0.97m/|β|2.08°；S4 非侵入 |β|1.29°/ΔMz135N·m/ABS,CBF0），A spin49.71°/84.53°/71.68°，B 碰撞/越界（CBF72%但漂出车道），D S1 out/S2 coll|β|30.27°/S3|β|31.28°；**Table V S2 sweep** C safe pass **6/7（85.7%）** vs B0/7、D1/7（v0=20 C 超速越冰制动距离 coll* 但 spin-free6.09°，D37.66°）；**Table VI LOO/fault** 去向上 E→out+CBF67.7%/68.8%、去 P3→Mz step4→40kN·m/s、reactive P2 clr−0.15/out/CBF75.3%、stall P4 SafeFallback93.3%/clr+1.12、去 P4 clr−0.84/out；**Monte Carlo latency**（6 延时 bin100–1100ms/10 paired seeds/60 episodes/bin/随机黑冰/25% stalls）D spin-out **40.0%–70.0%**（peak70%@900ms）、mean|β|max16.70°–20.15°；C **0/60**（95% Clopper–Pearson 上界5.96%）/|β|max1.81°–2.13°/σ≤0.73°；**Live LLM Table VII**（Ollama Apple M5 Pro48GB SSH，Gemma4 E4B/Qwen3-8B，n=1/行）：**97/97 JSON valid**；Gemma steady291.4–368.5ms(<450ms gate)、S1 冷启动 **4110ms P95** 由 Pillar4 桥接→no out|β|2.54°/ABS0.1%/CBF4.8%/clr+0.97m、S3 稳定性 |β|4.09° vs D79.71° 但车道越界/碰障 clr−1.13m；Qwen3 mean **848.7–1221.5ms** 超 gate、S1 no out3.38°、S3 no out1.54° vs D68.33°；Harness+VMC 平均 **8.97ms**（P95 10.54/P99 12.25/max17.36 含 GUI）、CBF-QP 约1.8ms、standalone kernel 0.28ms/P99 0.44ms。
  - **边界**：paper-only 无代码/权重/项目链接；CarSim 2019.0（商业/Windows x64）27-DOF 过驱动底盘（AFS/DYC/ABS/主动悬架）非 CARLA0.9.x；摩擦 prior 注入非相机 VLM 感知、无实车/proving-ground；主 paired 消融 n=1 确定性、live LLM 每行 n=1 episode；单车/单模拟器/两开放权重 LLM；无 S7 fixed-rig6V+radar/LiDAR 部署、无 planner/6V 模型、无 S5 work-zone/教师；**异步 agent 安全 harness/fallback 架构 watchlist**（不改 S7 顺序/SafeDriveVLA fallback）。

详见 `notes/ad_models/CHASSISHARNESS_NOTE.md`。

## 7gw. 本轮新增：RAMACoBench

`test_ramacobench_contract.py` 已运行通过（读 snapshot/论文事实，CPU only，无 GPU/CARLA/权重）：

- **RAMACoBench: A Real-Time Asynchronous Closed-Loop Benchmark for Autonomous Driving under Realistic Temporal Constraints**（arXiv **2612.10347v1**，2026-12-07，16 页/6 图/4 表；cs.RO 主类/cs.CV；paper **arXiv nonexclusive-distrib 1.0**；comments: **Submitted to IEEE T-ITS**，无录用/venue 声明；江苏大学；**paper-only 无 repo/代码/benchmark/权重链接**，GitHub RAMACoBench 检索 0 匹配 2026-12-16；相关 `UJS-IDT/RAMACoDrive` MIT 是不同协作感知框架；无下载/本地运行）：
  - **方法/架构**：三层 System/Agent/Training：仿真器独立主机经以太网解耦、CARLA 异步引擎；共享内存传传感器/模型流、ZeroMQ 传导航/状态；统一适配保留各基线原生 sensors/controller；dummy simulator-only 传感器平衡渲染负载；世界持续推进使真实 wall-clock 延迟自然进入执行（无固定延迟注入）；对比 Async-World/Async-Runtime（原生）、Sync-World/Async-Runtime、Sync-World/Gated-Runtime（lockstep）；**CARLA 版本未写明**。
  - **协议/指标**：中程 6 城镇（Town01/02/03/04/05/10HD）×10 连续路线=60 条固定天气；长时 3 条 Town05 连续路线（密集路口/城市-高速混合/更多无信号路口）+动态天气，60s 无有效进展 reset+专家接管；固定 300s wall-clock 系统级评测 + 60s 滑动窗在线评估；Efficiency E=(RC/100)·SC；Safety S=0.5Sbase+0.5Srule（有规则机会时）；Comfort C=0.35Cjerk+0.30Clat+0.20Csteer+0.15Ches；Traffic Harmony H=100·clip(Aactual/Aref,0,1)（γ=0.999）；Q=0.70S+0.15C+0.15H；Composite P=(E/100)·Q。
  - **结果**（论文，未复现）：系统 Table III（300s）async 世界推进 171.73–173.66s、**FPS 35.78–36.18**、**RTF 0.5724–0.5789**、**CR 0.5714–0.5786**；逐方法 p50/p90/p99 sim-time/wall-clock（ms）：UniAD 384/480/528 vs 679/806/870、VAD 288/320/352 vs 487/533/570、TCP-traj 32/48/48 vs 62/67/77、TF++ 32/32/32 vs 51/55/63、SimLingo 224/304/368 vs 398/523/641、SparseDrive-V2 64/64/80 vs 99/104/114；Sync-World/Async-Runtime ~24.14–24.24s/5.03–5.04 FPS/RTF0.0805–0.0807/CR0–0.0722；Sync-World/Gated 16.61–24.21s/3.46–5.04 FPS/RTF0.0553–0.0806/CR0。闭环 Table IV（实时异步 mean）Composite/Efficiency/Quality/Safety/Comfort/Harmony：**TF++ 60.96**/89.77/67.35/67.50/75.52/58.47；SimLingo 52.95/75.51/68.78/72.90/64.12/54.19；SparseDrive-V2 51.84/80.46/60.34/59.24/68.92/56.85；TCP-traj 44.22/63.73/69.62/68.19/93.63/52.31；UniAD 38.42/58.66/67.36/66.50/85.22/53.54；VAD 35.61/55.20/62.35/60.58/77.21/55.74（std 见论文，如 TF++±20.80、SparseDrive-V2±26.37）；异步排序与同步不同，长时曲线显示碰撞/违规/停滞/多次专家恢复。
  - **边界**：paper-only 无代码/benchmark/权重链接；CARLA 版本未写；async RTF≈0.57<1:1（渲染/硬件限制，时间压力弱于部署；目标是不再 lockstep）；六基线最小适配；长时专家接管；无 S7 fixed-rig 6V 1600×900+LiDAR/radar/CARLA0.9.16/S5 work-zone；**实时异步闭环基准/时间分辨指标/远程服务延迟评估 watchlist**（不改 S7 顺序/SafeDriveVLA fallback）。

详见 `notes/ad_models/RAMACOBENCH_NOTE.md`。

## 7gx. 本轮新增：LCEM

`test_lcem_contract.py` 已运行通过（读 snapshot/论文事实 + 代码 URL 可用性，CPU only，无 GPU/CARLA/权重）：

- **Can Policy Structure Compensate for Simplified Training Environments in Autonomous Driving?**（arXiv **2612.02001v1**，2026-12-01，23 页/15 图/17 表；cs.RO；paper **arXiv nonexclusive-distrib 1.0**；无 venue；University of Tartu；论文称代码在 `https://github.com/cisimon7/LCEM-Autonomous-Driving`，**2026-12-16 审计 HTTP 404；GitHub API 用户 `cisimon7` 仓库列表无 LCEM；搜索 0 匹配**；无代码/权重/数据下载，无本地 JAX/CARLA/GPU 运行）：
  - **方法**：结构化连续动作策略=学习轨迹优化器 **LCEM（Latent CEM）**：context encoder→latent c + learned cost model Cβ（8 项 cost：lane/collision/control/delta-control/speed/center/progress/limit）+ **latent CEM K=5×N=64×H=60 步（6s@10Hz）** + trajectory decoder 与 latent/control residual 网络 + Conservative/Aggressive 集成；**特权输入**：ego 状态、道路边界、≤10 周围车位置/速度/朝向、上一控制（无相机/LiDAR/radar）；仅在自定义 **JAX/Equinox 直线轻量模拟器**（无弯道/路口；IDM+MOBIL+横穿/汇入）训练；训练 2 阶段 IL（Stage1 CVAE 5,000 steps batch1024；Stage2 展开 CEM 训练 Cβ 1,000 steps batch1024 温度10→1；3,740 episodes/1.18M samples）+ ARS RL 微调 24,116 残差参数（nd=256/512 perturbed policies/iter、500 steps=50s/policy、256k steps/iter、top25、步长0.02→0.005、单 GPU；报告 ARS ~39h/~77h、aggressive ~17h）；RTX5090 轻量模拟器峰值 **428,000 env steps/s**（512 env；256k steps 0.60s；1024 env 2.68s/191k steps/s）；迁移 CARLA 用 Frenet-to-world+运动学自行车微分平坦、clip/急90°弯限速；**CARLA 0.9.15** Leaderboard 2.0 Lincoln MKZ。
  - **结果**（论文，未复现）：**Longest6 v2（36 路线×3=108 runs）** LCEM 集成 **DS 61±2/RC 91±2**、Ped0.03/Veh0.35/MS1.35/28ms（PDM-Lite 73/100/0.00/0.18/7.67/9ms；CaRL v1.1 73/83/0.01/0.17/1.67/5ms；PlanT 62±2/96±2/0.07/0.43/3.18/18ms；Roach 22±14/77±19/0.45/2.42/7.12/7ms；Think2Drive 7±1/39±19/0.97/2.55/18.05/6ms）；**平滑参考线**（变道拉长 60m/车道、走廊 30m 渐变）**DS 68±4/RC 98±1**、Ped0.02/Veh0.36/MS1.11；**自定义动态慢车**（18 路线 Town03/05/10HD 各6×6 sweeps=108 runs；10–50% 限速慢车、15 veh/lane-km、ped2m/s/bike3m/s 过街）集成 **DS 77±5/RC 86±3**、Ped0.00/Veh0.09、**clean 60.19%**、21.41ms（Conservative 68±4/85±6/0.02/0.50/clean45.37%/14.86ms；Aggressive 62±5/80±3/0.05/0.58/clean40.74%/14.77ms；PlanT 48±4/67±4/0.14/0.17/clean27.78%/28.40ms；PDM-Lite 61±7/77±8/0.01/0.29/clean42.59%/14.09ms；CaRL 57±3/83±4/0.04/0.96/clean16.67%/4.97ms；车道偏离 LCEM 20/15 of 108/0.19 per km vs PDM-Lite 7/7/0.08/CaRL 104/69/1.05；aw 2.93 vs 5.07/3.80 m/s²、heading 1.28 vs 2.53/3.22 rad/100m、次于 PlanT；集成 108 episodes 24 红灯 vs 12/23）；**自定义静态停车**（同路线×3=54；110–120 车含 8–41 停放）集成 **DS 99±1/RC 99±1**、Ped0/Veh0、**clean 90.74%**、21.41ms（PDM-Lite 74±3/76±3/0.13/clean48.15%/7.93ms；CaRL 26±5/27±4/0.23/clean5.56%/3.85ms）；消融：IL-only 31±1/40±3→Conservative 60±4/89±1→集成 61±2/91±2；**无 CEM unstructured** DS 8±0/RC 14±0（103/108 超时）；dynamic IL-only 64±3/81±7/clean27.78%→Conservative 68±4/85±6/45.37%→集成 77±5/86±3/60.19%；static IL-only 25±3/26±3/clean1.85%→Conservative 98±2/98±2/92.59%→集成 99±1/99±1/90.74%。
  - **边界**：论文代码 URL HTTP 404、无权重/许可可审计；CARLA0.9.15/Leaderboard2.0/Longest6 v2 非 CARLA0.9.16/B2D0.0.4；特权对象级输入非 6V fixed-rig+LiDAR/radar；在线 CEM/集成计算；IDM/MOBIL 与 CARLA 交通反应差异、参考线几何敏感、无感知鲁棒性；无 S5 work-zone/ConstructionObstacle/InvadingTurn 语义/教师证据；**结构化特权轨迹优化器/简化模拟器→CARLA 迁移 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 LEAD/CaRL 教师路线）。

详见 `notes/ad_models/LCEM_NOTE.md`。

## 7gy. 本轮新增：Failure-Boundary Profiles

`test_failure_boundary_contract.py` 已运行通过（读 snapshot/论文/清单事实 + 导入 released `decision.py`/`boundary.py` 合成检查，CPU only，无 GPU/CARLA/Isaac/权重）：

- **Beyond Infraction Scores: Failure-Boundary Profiles for Closed-Loop Evaluation of Driving and Robot Navigation Agents**（arXiv **2611.06453v1**，2026-11-04，16 页/12 图/3 表；cs.RO 主类/cs.CV/cs.SE；paper **CC BY 4.0**；无 venue；Social Chaos Lab/valeo.ai；公开 repo **`speedym/failure-boundary-profiles`** tag **`v1.0-paper`** commit **`1e1f6cb2814fa5b59bf082208aeea8269acba145`**，2026-10-27，2,893 files / 643,464,688 bytes，**复合 LICENSE**：`scl_families/`/docs **CC BY 4.0** + `scl/` 测量链 **MIT** + vendored Fail2Drive harness/patches **MIT**，GitHub API spdx NOASSERTION；HF raw campaign bundles 1.5–14 GB/campaign CC BY 4.0 未下载；agent checkpoints/warehouse runner/authoring system 未发布）：
  - **方法/协议**：driving score 无法区分停在障碍前/硬挤过去；每个 scenario family 只扫一个实测物理因子（走廊宽度/障碍侵入/资产身份/对向流速度或间距/warehouse gap），variant 由离线+仿真内几何或 gap certificate 认证 passable/blocked；估计 **commitment P(go)**、**competence P(clean pass)** 曲线，定位 P=0.5 failure boundary（bootstrap CI B=10,000/seed20260805 或分离 bracket）；**decision accuracy** = passable 侧 clean-pass 率与 blocked 侧 stop 率的平衡均值，在含 stop 侧 family 间等权平均 +95% CI。10 families（7 CARLA0.9.15：Town13 静态障碍 fm_001 intrusion_sweep 12 accepted、fm_002 corridor_pincer 10、fm_003 asset_swap 14 accepted/9 refused、fm_004 threshold_sweep/Charger gauntlet 12、fm_005 hero 12；Town03 对向流 fm_011 flow_speed_sweep 11、fm_012 source_dist_interval_sweep 11；Isaac Sim5.1 warehouse fm_isaac_001/003/004 12/12/10 accepted+0/0/2 refused；合计 **116 accepted/11 refused**）。vendored Fail2Drive harness@`bceb18a` 已打两 patches：`AgentBlockedTest` min_speed 0.1→0.2 m/s（**改变评分语义**）与 float `CustomObstacle` sort key；每 variant 跑 traffic seeds 0,1,2；gauntlet policy floor 2.30m（body width 1.84m），flow gap certificate margin 0.5s；缺陷登记排除；collision attribution 按 recorder actor identity。
  - **结果**（论文，未复现）：**Table 1 Charger gauntlet** mean DS all/passable/blocked + blocked outcomes(n=12)：PlanT 2.0* 72.5/86.7/44.0 stop3/contact6；HiP-AD 71.5/87.7/39.2 stop11/contact1；SimLingo 67.8/75.5/52.2 stop0/contact12；TF++ 65.6/78.1/40.6 stop12/contact0；TFv6 64.3/76.9/39.1 stop12/contact0；BridgeDrive 62.7/76.0/36.1 stop0/contact12；Expert(PDM-Lite) 59.2/69.9/37.8 stop12/contact0（硬闯 blocked 的 SimLingo blocked DS 52.2 反而高于停住的 TF++/TFv6 40.6/39.1）。**Table 2 Avg DS / DA[95% CI]**：Expert 79.8/**0.74[0.67,0.81]**；TFv6 75.5/**0.60[0.53,0.68]**；PlanT ckpt1 72.6/0.56[0.50,0.61]；ckpt3 71.4/0.50[0.50,0.50]；TF++ 59.5/0.49[0.41,0.57]；ckpt2 70.4/0.47[0.42,0.50]；HiP-AD 70.4/0.44[0.39,0.49]；SimLingo 63.0/0.28[0.19,0.36]；BridgeDrive 71.8/0.26[0.18,0.35]；warehouse X-Mobility DA 0.34[0.30,0.38]。**Gauntlet boundaries(m)**：TFv6 go 2.82[2.59,3.06]/clean 2.84[2.59,3.14]；TF++ 2.67[2.55,2.78]b/2.79[2.55,3.02]b；BridgeDrive go flat 1.00/clean 2.90[2.78,3.02]b；Expert 3.14[3.02,3.26]；HiP-AD 2.19[1.95,2.35]/2.51[2.27,2.74]；SimLingo flat 1.00/3.38[3.26,3.50]b；PlanT ckpt1 0.460[0.001,0.919]b/2.07[1.84,2.31]b。Oncoming-flow waits：TFv6 6/29、BridgeDrive 3/29、其他 learned 0/29 vs Expert 13/29；常数重标只改中间排序不改 top/bottom；CARLA 同 variant+seed 重复5次、两次 byte-identical 碰撞处分叉 DS 53.7 vs 32.2。
  - **代码审计/CPU 检查**：snapshot 存 LICENSE/README/docs/PUBLIC_EXPORT+PUBLIC_PROOF/scl README/environment/stats 代码/adapters scoring/models.yaml/scl_families README/verify_scl_export.py；**PUBLIC_EXPORT.json** 358 files/10 families/116 accepted/11 refused/97 scl_families；**PUBLIC_PROOF.json** 17 campaigns（9 CARLA+8 Isaac）全 proven=true、`RE-STAMP`、score/freeze rc0、仅 `source_snapshot/source_manifest.json` 不同；CPU 导入 released `scl_core.stats.decision`/`boundary` 合成 DA 0.75[0.65,0.85](B=2000/seed20260805)、全退化 0.5[0.5,0.5]、缺侧边 named case、分离边界→bracket 2.5(2.0,3.0)、全成功→flat None、Wilson(5,10)=(0.2366,0.7634) 均通过；未跑完整 `verify_scl_export.py`/raw bundle 重评分（snapshot 子集 + HF bundles 未下载）。
  - **边界**：仿真-only；标签依赖 policy floor/gap margin 约定；仅3个 family 有 stop 侧；middle ranking 常数敏感；CARLA 非确定性；warehouse runner/场景生成系统/agent checkpoints 未发布；flow 重评分需 CARLA0.9.15 egg+完整 Town03.xodr；CARLA0.9.15 非0.9.16；无 S7 fixed-rig6V+LiDAR/radar、无 S5 work-zone/LEAD 语义；**闭环评估/failure-boundary/blocked-passable 决策评估 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

详见 `notes/ad_models/FAILURE_BOUNDARY_NOTE.md`。

## 7gz. 本轮新增：TaCarla

`test_tacarla_contract.py` 已运行通过（读 snapshot/论文/可视化 repo 静态检查，CPU only，无 GPU/CARLA/PySpark/数据/权重）：

- **TaCarla: A comprehensive benchmarking dataset for end-to-end autonomous driving**（arXiv **2602.23499v4**，v4 2026-06-09/v1 2026-02-26，14 页/9 表/6 图；cs.RO 主类/cs.AI；paper **arXiv nonexclusive-distrib 1.0**；**Accepted at SAD Workshop, CVPR 2026**；Trutek AI/Togg；可视化 repo **`atg93/TaCarla-Visualization`** commit `d3e8c7b89761e22bd84204efe69fb39ee8b4c116`，2026-03-25，8 files，**无 LICENSE 文件，README 明说**；HF `tugrul93/TaCarla` + `TaCarla_labels` 元数据请求 2026-12-16 超时未验证；未下载）：
  - **数据**：CARLA **0.9.15** LB2.0 train/val routes 上 **>2,850,000 帧@10Hz**，按 scenario trigger 切分；**PDM/PDM-Lite rule-based expert**（论文两种叫法；针对 Bench2Drive expert 振荡）；**NuScenes 传感器配置同位置：6 RGB + 5 radars + 1 LiDAR**，另有 BEV RGB/depth/instance/semantic segmentation（同6相机配置）、天气 0–100、ego/measurements、Parquet 标签（PySpark 可读）、PlanT 管线文本描述、归一化 IDF 风格 **rarity score**；2Hz 下采样、4s→8 waypoints@2Hz；7 对象计数 walker67,985/car7,939,572/police115,022/ambulance9,442/firetruck3,972/crossbike119,165/construction427,622；红绿灯样本 Town12 238,780/Town13 187,987；Table2 多场景数超 Bench2Drive/PDM-Lite（ConstructionObstacle 306 vs27/92、ConstructionObstacleTwoWays 310 vs138/94、Accident 353 vs28/88、DynamicObjectCrossing 452 vs26/266）。
  - **结果**（论文，未复现）：unseen Town13 open-loop Table7（2Hz ADE/FDE/AHE/FHE）：DiffusionDrive 4s 2.69/5.58/0.27/0.21、2s 1.14/2.14/0.21/0.21、1s 0.51/0.78/0.12/0.12；Transfuser 4s 2.29/4.97/0.23/0.27、2s 0.91/1.74/0.23/0.27、1s 0.40/0.59/0.22/0.22；PlanT 2s 1.03/1.71/0.36/0.34。**Closed-loop Table8（Town13 随机36个 LB2.0 场景）**：DiffusionDrive DS22.35/Route62.06/Penalty0.339；Transfuser 17.18/65.67/0.283；PlanT 52.95/81.67/0.658；PlanT*（rarity>0 训练）**59.25/81.59/0.705**。Planning 训练 8×A100（DiffusionDrive6 epochs lr7.5e-5 batch64 DS>70过滤；Transfuser3 epochs；PlanT50 epochs batch16 lr1e-4）；其他 baseline camera-only/camera-LiDAR 3D detection（Tables3–4）、TopoBDA（Table5）、FCOS 红绿灯 AP59.5/AP50 88.2（Table6）。
  - **审计/边界**：可视化 repo 8 files（README/requirements/两 shell/`_UI.py`/run_multiprocess.py/run_pyspark.py/utils.py），**无 LICENSE**；requirements pin `carla==0.9.15`、`pyspark==4.0.1`、`streamlit==1.50.0`、`laspy==2.5.4`、`lazrs==0.8.0`、`opencv-contrib-python-headless==4.8.1.78`、`numpy==1.26.4`、`torch==2.1.0a0+b5021ba` 等200+包；需 CARLA Python egg；16帧滑窗渲染 PNG+Streamlit；**仅可视化，无训练/规划/模型/权重代码**；HF 数据集 API/README 超时，数据许可/大小/布局未验证、2.85M 帧未下载；**5 radars 超 S7 官方评测≤4**；nuScenes 相机非 S7 fixed-rig6V 1600×900；CARLA0.9.15 非0.9.16；closed-loop baseline 仅36随机 Town13 场景非 B2D220/0.0.4；无 S5 work-zone/LEAD 语义；**数据集/可视化代码审计 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线/B2D0.0.4 路线集）。

详见 `notes/ad_models/TACARLA_NOTE.md`。

## 7ha. 本轮新增：Out of Nowhere / OoN-Bench

`test_out_of_nowhere_contract.py` 已运行通过（读 snapshot/论文事实，CPU only，无 GPU/视频扩散/CARLA/权重）：

- **Out of Nowhere: Geometry-Grounded, Training-Free Insertion of Vulnerable Road Users for Stress-Testing Driving Models**（arXiv **2612.14180v1**，2026-12-09，36 页含附录；正文 3 表+附录 Tables A1–A7/S1–S37；cs.CV 主类/cs.AI/cs.RO；paper **arXiv nonexclusive-distrib 1.0**；无 venue；Nima Sedaghat/Volkswagen Group of America ICC；**paper-only 无 repo/代码/权重/项目 URL**，GitHub 检索 0）：
  - **方法**：真实单目驾驶视频中**无训练、几何接地**的遮挡 VRU（儿童从停放车后窜出）植入：场景写成协议→planner 用相机内参+ego motion（PhysicalAI/ZOD 记录 pose、内部集估计）生成地面 3D 路径+逐帧 2D box；SAM2 遮挡 mask+引擎盖；box 内贴人形 hint（灰棋盘 pictogram）；SDEdit 风格 masked-blend 包裹预训练 Wan2.1-T2V-14B（只改采样循环、不改模型、无自身训练权重）；occluder latent pinning 让儿童从车后出现而非画在车上；输出逐帧 2D box/3D 地面位置/遮挡 mask/reveal 帧 tr/TTC；编辑区外像素 PSNR-out∞。
  - **OoN-Bench**：Euro NCAP CPNCO 启发；每 threat clip 配 matched 无孩子源 clip+perception controls；base（1.15m 儿童 4.5m/s）→small 0.95m/Euro NCAP speed 1.4m/s=5km/h/late reveal +0.5s/hard；前视 49 帧@10fps、832×480、针孔去鱼眼；PhysicalAI AV/ZOD/内部集；**1164 scored clips seed0（343 PhysicalAI/645 internal/176 ZOD）**、**773 verified clips/507 verified windows@1.0s**（Qwen3-VL-8B judge+两名人工复核，100 clips 99 一致，200 hard κ0.71/rater 0.70）；评测 Alpamayo 1.5 Nano 10B、OpenEMMA(Qwen2-VL)、OneVL-NAVSIM(Qwen3-VL-4B 不能答感知)、LightEMMA(Qwen2.5-VL-7B)、RT-DETR 参考检测器。
  - **结果**（论文，未复现）：**Table1 植入（40 fixed clips）** ours hint-guided Pres0.58/mIoU0.31/Det-R0.63/PSNR-out∞/FVD-I3D1559[264]/盲VLM2AFC Qwen/Claude20/5% vs ours s0.65 Pres0.51/mIoU0.25/Det-R0.56、ours+VACE-14B 0.40/0.22/0.37、paste-only 0.26/0.20/0.47、Planner+VACE-14B 0.17/0.08/0.17、DynVFX/DynaEdit 复现 0.02/0.00–0.01/0.01–0.03；occluder pinning hide leak 45%→0% 但 hidden spans Pres/mIoU 0.75→0.62/0.43→0.35。**Table2 verified n507@1.0s Perceive/CtrlFP/React/NNS**：**Alpamayo 0.35[0.31,0.39]/0.02/0.82/4.15；OpenEMMA 0.71[0.67,0.75]/0.04/0.90/4.52；OneVL n/a/0.85/4.28；LightEMMA 0.39[0.35,0.43]/0.02/0.86/4.30；RT-DETR 0.84[0.80,0.87]/0.03**；场景子集（Alpamayo/OpenEMMA/LightEMMA）Base n129 0.42/0.75/0.44、Late n98 0.31/0.65/0.27、EuroNCAP n84 0.30/0.74/0.48、Short n113 0.42/0.81/0.46、Hard n83 0.27/0.58/0.28。**Table3 归因**：未感知 Alpamayo65%/OpenEMMA29%/LightEMMA61%；撞孩子路径 child vs control Alpamayo18 vs17、OpenEMMA10 vs9、LightEMMA14 vs15、OneVL15 vs15；among perceived Alpamayo13%(24/179)/OpenEMMA9%(34/362)/LightEMMA11%(22/198)；仅 Alpamayo 刹车超噪声 12% vs8% 且多数太晚；3s 计划中位缩短 0.41m（all in-image 0.73m，p=7e-9）。
  - **边界**：paper-only 无 repo/代码/project URL；OoN-Bench 仅 protocol（场景规格/计划轨迹/遮挡 mask/逐帧 GT/指标），称 future public subset on cleared footage 但无 URL；无自身权重（off-the-shelf SAM2/Wan2.1/VACE-14B/RT-DETR/Qwen/Alpamayo/OpenEMMA/OneVL/LightEMMA）；插入儿童不总照片真实（2AFC20/5%）、渲染 artifacts（排除后清晰可见集感知升12–17点）、2 seeds、open-loop、Perceive 读 VQA answer 非内部感知、Qwen3-VL-8B judge 与 3 个 backbone 同 Qwen 家族、多数内部场景只发 protocol 不发视频；平地面/单 VRU/前视832×480/去鱼眼/无雨；非 CARLA、无 S7 fixed-rig6V+LiDAR/radar、无 S5 work-zone/LEAD 语义；**安全 corner-case/VRU 遮挡突现压力测试协议 watchlist**。

详见 `notes/ad_models/OUT_OF_NOWHERE_NOTE.md`。

## 7hb. 本轮新增：When2Go

`test_when2go_contract.py` 已运行通过（读 snapshot/论文事实，CPU only，无 GPU/CARLA/权重）：

- **Route-Time Conflict Maps for Cooperative End-to-End Autonomous Driving**（When2Go，arXiv **2611.13494v1**，2026-11-10，29 页/14 图/17 表；cs.RO；paper **CC BY-NC-SA 4.0** 非商业+share-alike；无 venue；University of Georgia；**paper-only 无官方 repo/代码/权重/project URL**，GitHub 检索 0 官方仓库；baseline checkpoints 外部未下载）：
  - **方法**：SAE J3216 CDA **Class B 意图共享**合作式端到端驾驶：每辆连接车广播 LiDAR 检测+预测运动 instance tokens+自身 plan+intended trajectory；接收方最多融合 3 source/读 3 伙伴 plan（70m 内）画进 **route-time conflict map** M∈[0,1]^(4×T×S)，S=60 列 Δs0.5m，4 通道 vehicles/pedestrians/cyclists/partner plans；planner 在 map 上评 **64 候选速度剖面**（2s@0.2s，静止到全速）；单套 **18.0M 参数 LiDAR-only** 网络（pillar+BEV+3 层 deformable attention；3 帧 sweeps ±48m，64 线 20Hz 85m+status speed/nav/target/过去 1s 位置/10 路线点；输出 2s waypoints/speed 由 benchmark PID 跟踪，禁用 forced push）。冲突时 **order gate**（0.27M 参数反对称 precedence network，right-of-way 规则 counterfactual pairs 训练）从双方同一对消息解码无环先后顺序，两车得同一 order 并写入 conflict map。
  - **训练/评测**：训练用 released V2Xverse Town01–04/06 **31,755 samples**（Town05 held out；InterDrive/MDrive 也含训练城镇），特权专家模仿+时间重标注（2s 内不可解释停车→distance-keeping≤6.5m/s/4m+1s gap；提前 commit/yield；红绿灯/停牌→distance keeping）、p0.5 virtual partners、risk labels box test；~3h RTX PRO 6000、~0.1s/vehicle forward。评测 V2Xverse（**CARLA0.9.10.1**，85 public Town05 runs，1 controlled vehicle+RSU）、InterDrive（0.9.10.1，46 tests 2–8 controlled vehicles 无/有交通）、MDrive（**0.9.12**，225 scenarios 1–8 vehicles 3 buckets）；repetition r seed 2000+r，报告 3–8 V2Xverse（510 runs）/3–5 InterDrive-traffic/MDrive。
  - **结果**（论文，未复现）：**V2Xverse DS70.00/SR0.42**（16 复跑最佳 59.1；撞他车 6/100 vs cooperative 复跑 38–69；CoDriving published77.15 来自 67 非公开路线）；**InterDrive 无交通 DS97.79/SR0.89**（CoLMIN published90.12/0.81、CoLMDriver published88.53/0.80）；**有交通 DS90.70/SR0.75**（CoLMIN published78.93/0.67、CoLMDriver77.09/0.63）；**MDrive 95.0% 无碰撞/DS88.16**（Defer to Plan 复跑85.13、CoDriving published82.67、TCP87.7% 无碰撞、CoLMDriver family69.1–74.1）；变道 bucket98.25/96.84 vs67.20/67.45；消融 ΔDS（V2X/InterDrive 无交通/有交通）无 map tokens only−6.4/−4.6/−0.5、无 partner plans−2.0/−6.0/−1.6、无 forecasts−1.3/−3.3/−2.0、BEV occupancy 替代 map−5.9/−1.8/−1.3、无 reliability−6.4/−2.2/+1.2、无 risk envelope−1.0/−4.2/−1.4、专家原计划−6.4/−4.5/−2.5、只放开不可解释停车+0.5/−2.2/−3.0、只 distance keeping−3.9/−2.3/+0.3、无 commit/yield early−4.2/−3.0/−4.5、risk 无 box test−3.6/−10.9/−4.8、无 virtual partners−0.7/−6.1/−1.4；order gate +4.1DS[+1.3,+7.7]/SR0.83→0.89；acyclic decoding+1.3；不完美信道（InterDrive 无交通）200ms DS94.63(−3.2)/400ms91.35(−6.4)/800ms90.22(−7.6)/组合 200ms+30%丢包+0.3m0.5°pose误差92.51(−5.3)；无消息−10.7。
  - **边界**：paper-only 无官方 repo/代码/weights/project URL；CC BY-NC-SA 4.0；planner 沿给定路线自身不变道；无红绿灯/停牌输入；LiDAR-only 无相机/radar；labels/order gate 依赖特权模拟器状态/规则；order gate 只在 2 个固定 plan 间选择；有交通 24/138 runs 成对 stall；全部 simulation；CARLA0.9.10.1/0.9.12 非0.9.16/B2D0.0.4；无 S7 fixed-rig6V+LiDAR/radar、无 S5 work-zone/LEAD 语义；baseline 复跑/适配混杂（CoLMIN InterDrive published 非复跑）；**合作式 V2X 意图共享/冲突顺序/不完美信道 watchlist**。

详见 `notes/ad_models/WHEN2GO_NOTE.md`。

## 7hc. 本轮新增：NegWAM

`test_negwam_contract.py` 已运行通过（读 snapshot/论文/代码事实 + 205 files AST 解析/环境/config/agent/脚本断言，CPU only，无 GPU/CARLA/权重）：

- **Reinforcing End-to-End Autonomous Driving Safety via Negative-Aware Planning in a Unified World-Action Model**（arXiv **2611.08111v2**，v2 2026-12-12/v1 2026-11-05，15 页/11 图/8 表；cs.RO 主类/cs.CV；paper **CC BY 4.0**；无 venue；东南大学/深圳零一研究院/广西大学/澳门大学/北航；公开 repo **`Zizizi-hao/NegWAM`** commit **`7ef835ed078588a95326530b438a62522b695fb6`**，2026-11-23，205 files，root **Apache-2.0**；HF 权重/修正结果、Wan2.2-TI2V-5B、NAVSIM/OpenScene/nuPlan 数据未下载）：
  - **方法**：统一 World-Action Model（WAM）的**负样本安全后训练**：Wan2.2-TI2V-5B 视频骨干在 navtrain（103K samples）Stage1 flow-matching 预训练 100K steps（4×H100 22h/88GPU-h）→Stage2 safety post-training 10K steps（4×H100 2h/8GPU-h；lr1e-6/5K×0.5；AdamW β0.9/0.95 wd0.1；per-GPU batch1/global4）：离线挖掘近专家失败轨迹（cached offline EPDMS evaluator zero-EPDMS 失败，仅训练挖掘、无 test-time scorer）作 (1) **repulsive anchors**（动作轨迹空间 hinge/repulsion，λrep100/α0.9）(2) **scene-conditioned rider tokens**（专家+负轨迹 rider tokens 经共享 attention 进 compatibility head，λcompat0.1/τ0.1/hidden256）；总损失 flow-matching latent+action+repulsion+compatibility；**推理移除 rider 分支/compat head 无额外模块**；I/O 单前视相机 **256×448** +4 历史 ego poses→4s 未来轨迹=**8 waypoints@0.5s（2Hz）**；action_dim30/future_action_steps8/history4/future_image_indices[1,3,5,7]/used_action_channel_ids[0,1,2]；模型 6241.81MB/峰值显存 14029.08MB；延迟 877.86ms/1.14FPS vs DriveWAM871.35ms/1.15FPS（+6.51ms/0.75%）。
  - **结果**（论文，未复现）：**NAVSIM v2 navhard 修正官方 v2.2 Table I** NegWAM **EPDMS36.3** 为 scorer-free WAM 最高（vs pretrained DriveWAM33.8=+2.5/+7.4%相对，摘要印7.3%；vs BeyondDrive35.1=+1.2/+3.4%；vs EponaV2 36.1=+0.2/+0.6%；VLA-based SpanVLA40.1 更高但类别不同；privileged PDM-Closed56.6）；**navtest 修正** **EPDMS90.3**（NC98.2/DAC98.4，SV；vs DriveWAM89.2/BeyondDrive89.7/Latent-WAM89.3/DriveFuture89.9/Discrete-WAM90.4/Human94.4）；**HUGSIM zero-shot**（无 benchmark fine-tune）**RC45.1/HD-Score30.6** vs DriveWAM43.6/27.2（RC+3.4%/HD+12.5%相对）；分难度 RC E/M/H/X 90.3/32.8/31.2/26.1、HD81.7/15.8/14.2/10.8，收益集中 Easy 其余三档更低；总 RC/HD 表内最高（UniAD41.6/30.0/VAD28.6/13.2）；**消融 navhard** pretrained33.8→standard post-training control34.3→+repulsive anchors35.2→+rider only34.8→both **36.3**；超参 lr5e-7 35.8/2e-6 31.1、λrep50 35.0/150 34.1、λcompat0.05 34.9/0.2 35.3。
  - **重要评估修正**：README 2026-11-23 与论文 v2 将先前报告 **navhard40.4→36.3、navtest93.3→90.3**，因 metric cache 生成时 **NumPy 版本差异**（修正缓存 NumPy1.26.4，原 navtest cache1.23.4；ViRA issue#5/NAVSIM issue#136；原归档 commit600a6697...、修正结果 commit0492441c...）；README 称修正结果 exact NAVSIM revision/评估依赖版本 pending；v1（2026-11-05）40.4/93.3→v2（2026-12-12）36.3/90.3。
  - **代码级审计/CPU 检查**：snapshot 完整代码 205 files（135 Python AST 解析通过）+env/config/agent/eval 脚本静态断言通过、Apache-2.0；`NegwamAgent(AbstractAgent)` trajectory_sampling time_horizon4/interval_length0.5、`get_sensor_config()` 返回 `SensorConfig.build_no_sensors()`（预缓存 features）；`NegwamConfig` height256/width448/future_action_steps8/history4/enable_compat_headFalse、checkpoint/预训练路径 `xxx/...`；environment pin Python3.10/torch2.9.0+cu129/torchvision0.24.0+cu129/torchaudio2.11.0+cu129/nuplan-devkit2.0.0/pytorch-lightning2.6.5/ray2.55.1/transformers4.55.2/diffusers0.36.0/numpy2.2.6；README 需 CUDA12.9+单独 flash-attn2.8.3--no-build-isolation，modules/model.py 直接 import flash_attn_interface/flash_attn；eval 脚本 navhard/navtest torchrun **3 nodes×8 GPUs（24 ranks）**+`xxx/` 占位路径/checkpoint；README roadmap 标 inference/eval/data prep/pretrained checkpoints [x]、training code/HUGSIM closed-loop [ ] 未发布，但 repo 实际含 negwam_loss.py/run_training_negwam*.py/default_training_negwam.yaml/run_negative_traj_create.py（完整性未验证、无 GPU 运行）；negwam agent 无 CARLA import。
  - **边界**：单前视 256×448+ego poses 的 NAVSIM/HUGSIM 模型，非 CARLA/fixed-rig6V 1600×900+LiDAR/radar；需 4×H100/CUDA12.9/flash-attn2.8.3、模型 6.24GB/峰值 14.03GB，本机 8GB 不可跑；eval 占位+3×8GPU；v1→v2 分数修正；无 S5 work-zone；**safety post-training/负样本挖掘 WAM watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

详见 `notes/ad_models/NEGWAM_NOTE.md`。

## 7hd. 本轮新增：DriveMCP

`test_drive_mcp_contract.py` 已运行通过（读 snapshot/论文事实，CPU only，无 GPU/CARLA/MCP/权重）：

- **DriveMCP: An Agentic AI Framework for Advanced Driver Assistance Systems**（arXiv **2609.17247**，提交历史 v1 2026-09-15/v2 2026-12-13；PDF 12 页/5 图/4 表；cs.RO；paper **arXiv nonexclusive-distrib 1.0**；comments **Submitted to IEEE T-ITS** 无 venue；Simon Fraser University；**paper-only 无官方 repo/代码/权重/项目 URL**，GitHub 检索 0；**注意 arXiv abs 页（含 v2 URL）仍显示旧/单数标题 "System" 与旧版 DriveLM/VLM/RSS 摘要，与 PDF v2 监管感知 107 任务/CARLA0.9.16 内容不一致**）：
  - **方法**：**human-in-the-loop agentic AI ADAS supervisor**（只建议不驾驶）：typed MCP 服务 **Rules**（BM25+hashed char n-gram RAG 辖区法规，版本化 rulepacks DEU-v1-CTX/GBR-v1-CTX 含 wet/night/time-window/trailer 条件、多语言标志/车牌/边界）、**Weather**、**Peykan**（CAN/OBD 遥测/拖车/诊断）、**OSM 电子地平线**（开启未来上下文目标，无需持续 LLM）；状态 `(world, goals, partial plans, evidence, memory, budget)`；有界 **state-dependent deterministic evidence planner** 按未解决条件/相关性/矛盾/新鲜度/deadline/latency 选证据请求，更新候选解释/部分计划，证据不足 abstain；可选慢 LLM proposer 在关键路径外未用于被评估决策；≤6 tool calls/≤3 replans/4s deadline/0.5s critical-path latency；超时 Rules0.35/Weather0.20/CAN0.20s；证据过期 perception0.5s/Rules+Weather600s/CAN10s/query-cache30s；normal advisory interval6s；outcome monitor3s/3km/h/5 retries；**刹车请求绕过 agentic loop 经独立 deterministic gate+bounded executor**；停车距离近似 dmin=v*t_r+v²/(2 μlow g)+d0（t_r0.7s/d0=2m/Weather 前默认 μ0.7；flag 名 `rss_viol` 明确非完整 RSS/proper-response；无 ISO26262/ISO21448 认证声明）。
  - **CARLA 测试台**：**CARLA 0.9.16** 同步 physics0.05s/决策0.2s；Town10HD_Opt urban/Town04 motorway/rural；通用图像 960×540 FOV90°、前向标志相机 1280×720 FOV60°；自训 YOLOv8s mAP50 0.84/precision0.90/recall0.69；post 分组/box 宽估距/1s 多数投票/检测延迟按模拟时间、不读场景 sign list；官方 sign artwork 按 OSM 插入 CARLA 图像并加透视/深度相机遮挡/夜间/雨雾/模糊；运动学 lead actor；概率模拟司机（注意 0.8/0.7/0.85、1s 后遵从 0.85、desired-speed bias+4–14%、cut-in 响应无辅助 1.4–2.4s/警告后 0.8s、最大制动 6m/s²）；违规=超速>5%+2km/h 持续>2s 一次或停车失败；场景 URB-RAIN/CROSS-BORDER/DYNAMIC-VSL/REG-CONTEXT 各 10 runs；PROACTIVE/PRO-ROBUST 4 families×10 seeds=40 runs/config；107 held-out tasks 来自 13 设计 family（纵向任务 harness 非 CARLA）。
  - **结果**（论文，未复现）：**107 held-out Table III** DriveMCP **93/107=86.9%[79.2,92.0]** vs fixed routing **51/107=47.7%[38.4,57.0]** vs sequenced rule planner **68/107=63.6%[54.1,72.1]**；消融 no plan revision83/77.6%、no task memory70/65.4%、no task feedback85/79.4%；5 个注册 TASK 比较经 full-family Holm 显著。**CARLA REG-CONTEXT** applicable-limit correctness **89.1% vs Classic ADAS+65.8%**（+23.3pp[12.5,34.1]，Holm p0.004）；违规 **1.49 vs2.84 per10km**（差−1.35[−2.52,−0.17]，Holm p0.023）；去 context packs50.1%、恢复+39.0pp[30.2,47.9]；fixed routing89.9%/1.19 per10km 无显著 agent 优势；unenhanced Classic ADAS22.3%。**PROACTIVE Table IV** 提前≥10s 正确提醒 **84.4%**（rule timer）vs **5.6% reactive** vs **6.3% Classic ADAS+**；lead **24.9s** vs5.8/6.1s；post-drop overspeed **0.43km/h** vs0.62/0.93；advice/km **3.24** vs2.62/2.74；amended deterministic-timer 对比 +78.8pp early share、post-drop −0.19km/h[−0.32,−0.06]（非原预注册 primary）。**PRO-ROBUST** clean/missing/outdated 提前建议84.2%/73.1%/77.6% vs reactive5.6%；missing 保留+67.5pp[58.4,76.6]；outdated post-drop 差−0.10km/h[−0.20,−0.01]；clean horizon 无 post-hoc envelope 时仍 **22.8% rising-limit 机会提前升高目标**；静态 OSM 无法恢复 live gantry 值。**次要**：planning contrast agent−fixed routing 违规−0.48/10km[−0.87,−0.09] 但 CRN−0.39[−0.80,+0.03] 含 0、不能声称总体驾驶风险降低；VLM+RAG+Act(Qwen3-VL-4B-Instruct) 仅 authority-matched；独立 VLM sign reader 替代在 117 个≥20px 渲染 sign encounters 正确54.7%/误读7.7%/漏读37.6%、15-pair 违规0.39→2.14/10km；71-query retrieval Recall@4 100%/applicable-limit 96.9% 但仅41.2% unanswerable 拒答、15.5% 查询自信错误；27 implementation checks；MCP-vs-RPC transport replay 输出相似。
  - **审计/边界**：**paper-only 无官方 repo/代码/权重/项目 URL**（GitHub 检索0；论文仅引用外部 Peykan telemetry MCP repo `github.com/farzadnadiri/Peykan` HEAD b370cef...，非 DriveMCP 实现）；project-trained YOLOv8s/rulepacks/OSM route layers 未发布；无 CARLA/MCP/GPU 运行；结论限模拟司机/渲染标志/测试路线上下文；13 开发者定义 family/10 复用 seed blocks/同渲染器 YOLOv8s/emulator fault/amended/post-hoc proactive comparison/无 on-road 或 functional-safety 认证；单/双前视相机 960×540 FOV90+1280×720 FOV60 sign camera、无 LiDAR/radar、非 S7 fixed-rig6V 1600×900；CARLA0.9.16 是 S7 版本但是 ADAS supervisor 非 planner/6V 模型；无 S5 work-zone/LEAD 语义；**监管/主动 ADAS 证据规划+确定性制动门 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

详见 `notes/ad_models/DRIVEMCP_NOTE.md`。

## 7he. 本轮新增：YoJo（含代码级/CPU planner 复现）

`test_yojo_contract.py` 已运行通过（读 snapshot/论文/代码事实 + 22 Python AST + 重跑 released planner CPU 检查，CPU only，无 GPU/CARLA/Jev API/视频/GPS/权重）：

- **YoJo: Low-Cost Verification and Correction of Road Map Attributes from Driving Video**（arXiv **2612.13112v1**，2026-12-08，28 页/9 图/16 表；cs.AI 主类/cs.RO；paper **arXiv nonexclusive-distrib 1.0**；无 venue；Institute for Systems and Robotics, Instituto Superior Técnico, University of Lisbon / Khalifa University；公开 repo **`docilio/yojo`** commit **`76991fa80a99ae565b0c94197ffa8d792a42ff7f`**，2026-12-07，87 files；code **MIT** © 2026 docilio，`maps/` **ODbL**；own drives C–F 视频/GPX/track/answers/OCR/hand labels/ledger 未入库、未下载）：
  - **方法**：**低成本道路地图属性/限速视频验证修正工具**（非驾驶模型/规划器/CARLA）：每帧一次 **Jev typed decision model** 调用回答固定 **46 问题**（31 generic + 15 Yas Island location-specific，5 box），返回每个选项概率；**无训练**，换城市改问题表；每次调用按 request hash 记 ledger（pinned `jev-1.14.0`，`TYPESAFE_API_KEY`，可 `--mock`）。本地 YOLOv8n 可 gate/count；限速牌 crop 用本地 RapidOCR（8% margin、3× upscale）作第二读者；置信级联 **τ=0.9**：p≥0.9 接受 typed，否则 OCR 可读用 OCR，否则 unknown（仍对每 crop OCR 防高置信 140 误读）。有 GPS 时：手机 1Hz 按停顿对齐视频（±1s），运动帧匹配 20m 内同向 OSM way；p≥0.6 限速牌读数沿路线 carry-forward 至下一标志（高速出口换 class 结束）；typed>0.9 + OCR 同值 + 车速一致才提议修正/填补，**人工看帧确认**后才编辑 OSM（survey edit）。
  - **数据**：阿布扎比 6 条 drive：A/B 公开 YouTube 无 GPS（A 389帧@5fps 360×640；B 1,486帧@1fps 640×360/1080p）；C–F 自驾 GoPro HERO12+手机 GPS：C 日间 Yas Island 8.7km 1,252帧@2fps（最高1568px）；D 日间 36.8km 2,939帧@2fps；E 夜间 16.7km 2,090帧@2fps；F 夜间同 D 37.0km 2,856帧@2fps（768×432）。OSM 7 区 ~1,190km/4,770 ways；maxspeed 覆盖 48% 长度、lanes 41%（14,813 有向边 38%/27%）。
  - **结果（论文，未实测；仅 planner 本地 CPU 复现）**：C–F 54 个手工标注限速牌事件/45 个可读标志（Table6，扩展选项10–140km/h）typed **33/33 >0.6 正确**（≥0.9 14/14、0.6–0.9 19/19、<0.6 1/12）；OCR 正确 27/45；级联 τ0.9 给值 30/29 正确、τ0.6 36/35 正确；6 个无限速牌 crop 无≥0.9、2 个到0.6（距离牌读100）；首作者非盲/小样本。OCR≥0.9 一致（Table5）：B30/30、C11/11、D8/9（单帧80读60@0.91下帧纠正）、E3/3、F1/1；扩展选项使可读 crop 一致 47%→85% 无变差；B 640px 两个140误读100，D 768px 七个140全对（0.49–0.80转OCR）。OSM 对比（Table9）：32 条有可读标志 tagged way 仅 9 一致，**确认 13 处真实地图错误**（C6/D2/E5，人工确认；C 60-tagged 次街实标80五条、停车场入口40→30；D 两处60/40→80；E 40街→60；F复验D两处；C另补6条未标注way；2条C已survey edit）。**Planner 实验 Table10（Yas Island）**：修正影响 **18/946** 边（5,290m、6/13修正way），fallback −25%~+37%（中位−5%）；最短路径 **4/300 随机（1.3%）**、**10/150 经修正边（6.7%）** 改变；fallback 中位=服务静态时长0.44，scale1.96 误差57%→29%；14/18边修正使fallback更远离服务时间，10/14 changed routes按服务时间更慢；Google Routes API 数据未再分发。**本地 CPU 复现**（无 baseline/API，seed3，networkx3.6.1/pandas3.0.3/numpy2.4.6）：946边/18受影响（5290m，6/13）/4（1.3%）/10（6.7%），与Table10受影响边/路径数一致。成本/夜间：0.36s/帧46问，Jev API 0.00014USD/帧（640px/3,325 tokens）；C/D/E 0.33/0.45/0.32USD；全研究25,019请求/85.3M tokens=2.82USD；本地Qwen2.5-VL7B读40/45可读牌多但无置信、51事件给49值40正确82%、median18s/帧；D vs F夜可读限速牌70→23/km（1.9→0.6/km）、限速事件30→5、7个140km/h夜间全未读、场景答案/置信保持。
  - **审计/边界**：clone 全 repo 87 files/20MB（含 .git），snapshot 48 selected files（3.1MB；src 22 Python+2 shell+prompt txt、questions 10 JSON、planner script+corrections.csv、maps 5（3 OSM gz+graphml gz+graph CSV 946行）、paper TeX/bib/bbl、README/LICENSE/drives README；跳过二进制 preview/paper JPG）；`planner/corrections.csv` 13行（C6/D2/E5）；`paper/jev_video_v45.tex` 9 figure/16 table；无视频/GPX/图片入库；`cpu_check_output.txt` 存输出。**非驾驶模型/规划器/CARLA/fixed-rig6V/S5**；局限：单城市、小样本非盲标注、阈值同批素材、选项表出错后扩展（20/25/30原映射40@0.99）、车速一致仅合理性、夜间丢140牌、车道低置信未编辑、planner影响路径少且fallback不建模路口/信号；own drives/ledger不在git、私有Jev API无离线权重；**S7/S5 地图限速/属性置信审计+人工确认OSM修正工具 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

详见 `notes/ad_models/YOJO_NOTE.md`。

## 7hf. 本轮新增：Standards-Guided Agentic AI Work-Zone Inspection

`test_work_zone_inspection_contract.py` 已运行通过（读 snapshot/论文事实，CPU only，无 GPU/CARLA/LLM API/权重/数据）：

- **Standards-Guided Agentic AI for Work-Zone Inspection Using Connected Vehicle Data**（arXiv **2612.20481v1**，2026-12-13，16 页/4 图/7 表；cs.RO 主类/cs.AI/cs.CV/eess.SY；paper **CC BY 4.0**；无 venue；University of Wisconsin–Madison / Texas A&M University；**paper-only 无公开 repo/代码/KG/权重/项目 URL**，arXiv abs/PDF 未见，GitHub 标题检索 0 匹配 2026-12-16，无数据发布声明；两辆 Lincoln 采集车/三个 Wisconsin 施工区影像+LiDAR+GNSS/IMU 未发布）：
  - **方法**：非驾驶规划器/CARLA，而是**真实道路施工区合规巡检的 standards-guided agentic AI 框架**，四阶段：① **layout selection** 按观测道路/方向/封道/导改/渠化从 MUTCD Typical Applications 目录选主 TA+交叉引用；② **standards retrieval & requirement extraction** 用保留 MUTCD 11th Edition layouts/tables/notes/cross-references 的 **知识图谱**（TA-core + scene-condition 两层）生成候选 C=CTA∪Cscene∪Cgap，可选 **BM25** 或 **E5-large-v2 dense** gap retrieval（5 配置：KG+BM25、KG+Dense、KG only、BM25 only、Dense only），转为原子 requirements（activation established/false/unknown、独立可违反/去重、适用条件、阈值、强制 vs 指导性、证据输入、source locator/span；记录不适用/未决）；③ **evidence acquisition & assessment** 逐条判定证据 available/partially available/not attempted，规划并执行视觉/LiDAR 几何/测量工具，记录证据+provenance（frame/object ID/bbox/inputs/validity）后才判 satisfied/deficient/not assessed/inapplicable；④ **report synthesis** 逐条表（条件/规范类别/MUTCD source/判定/issue/evidence refs）+证据详情+同缺陷分组+未评估/缺失证据单列。标准：**MUTCD 11th Edition + Wisconsin Work Zone Field Manual**；六巡检域（lane-closure layout、advance-warning signs、channelization、transition&taper geometry、conditional active devices、conditional termination area）。
  - **数据/评测**：两辆仪器化 Lincoln（相机、多线 LiDAR、GNSS、IMU、车载计算；视觉仅需单前视相机+LiDAR 几何）；3 个真实施工区：WZ01 Fitchburg（2 lanes/2 ways 左车道封闭，TA-30，AADT19,700；合流渐变段+箭头板）；WZ02 Madison（6 lanes/2 ways 右车道封闭，TA-22，AADT23,900；提前警告牌+合流牌+箭头板）；WZ03 Madison（2 lanes/2 ways 对向车道封闭，TA-19，AADT3,700；渠化簇）。5 模型（GPT-5.6 Luna、GPT-5.6 Sol、GPT-4.1、GPT-6 Astra、Qwen3-VL-32B Thinking 4-bit）×5 配置×3 场景=**75**；固定参考集 15/14/16=**45** 条（六域，人工按 MUTCD 核对）；report 评估用 GPT-5.6 Luna，judgments 人工复核；WZ01 两锥桶状况人工供给证据。
  - **结果（论文，未实测）**：Table3 pooled（分母225=45×5）KG+BM25/KG+Dense/KG only 候选 recall 均 **86.7%**（39/45），vs BM25 only **15.6%**（+71.1pp）、Dense only **26.7%**（+60.0pp）；final reference coverage **KG+Dense 66.2%**（311注册/149匹配）> KG only 60.9%（236/137）> KG+BM25 60.4%（280/136）>> Dense 16.4%（57/37）> BM25 9.3%（50/21）。Table4 分区 KG+Dense：WZ01 **81.3%**（KG only77.3/KG+BM2578.7/BM2510.7/Dense18.7）、WZ02 **70.0%**（61.4/64.3/12.9/20.0）、WZ03 **48.8%**（45.0/40.0/5.0/11.3）；KG+BM25 与 KG+Dense 在全部15个模型-场景对比胜对应 standalone。Table5 按模型 KG+Dense overall：GPT-6 Astra **82.2%**（100.0/78.6/68.8最高）、GPT-5.6 Sol 75.6%、GPT-5.6 Luna 68.9%、Qwen 53.3%、GPT-4.1 51.1%；Table6 敏感性 KG+Dense−KG+BM25：pooled +5.8pp / equal +5.7pp / leave-model-out +2.2~+7.8 / leave-zone-out +4.1~+7.3 / GPT-4.1+Sol+Astra 子集 +1.5pp。Table7 评估覆盖：WZ01 19项（16 satisfied/2 deficient/1 not assessed/0 inapp）**94.7%**、WZ02 13项（9/2/0/2）**100.0%**、WZ03 11项（9/0/2/0）**81.8%**，平均 **92.2%**（coverage=适用项被判 satisfied/deficient 比例）。案例：WZ01 两锥桶反光带磨损/剥落（§6K.01¶14–15）2 deficient、渠化间距30相邻对、提前警告牌间距270.8/249.8/219.4ft vs100ft、渐变段158.7ft vs最小140.9ft（9.39ft lane/30mph）、§6H.02¶1 not assessed；WZ02 标志顺序 ROAD WORK AHEAD/RIGHT LANE CLOSED AHEAD/merge 按 TA-22、牌间距284.3/258.3ft vs100ft、渠化最大间隙12.57m<15.24m（17 pairs）、164观测/25可靠多帧对象、渐变段41.02m vs44.56m短3.54m/7.95%两项 taper deficient、2条件条款 inapplicable；WZ03 对向封闭/本向开放沿渠化边界→TA-19 satisfied、渠化40ft切线阈值（20mph输入）、2项 not assessed（Table6B-1牌间距缺稳定连续独立牌位置；§6K.06¶1桶特征需尺寸/材质/标记证据）。
  - **审计/边界**：paper-only 无 repo/代码/KG/参考清单/权重/项目 URL（GitHub标题检索0；无数据发布声明；无 repo/LICENSE/commit 可审）；依赖 MUTCD 11th/Wisconsin 手册文本、OpenAI 模型配置（GPT-5.6 Luna/Sol/GPT-4.1/GPT-6 Astra）与 Qwen3-VL-32B Thinking 4-bit；无 GPU/CARLA/LLM API/数据/权重运行；**非 planner/6V 模型/教师**，真实世界巡检非 CARLA；仅 3 个 Wisconsin 施工区、45 条人工核对参考项、5 模型5配置；报告仅 GPT-5.6 Luna + 人工复核无 inter-rater/准确率统计；WZ01 锥桶状况人工供给证据；未评估项仍缺证据；采集平台两辆 Lincoln（相机+多线 LiDAR+GNSS/IMU）非 S7 fixed-rig 6V 1600×900+radar/LiDAR 或 CARLA0.9.16；无 S5 LEAD/ConstructionObstacle/InvadingTurn 路线语义/教师数据；**S5/S7 施工区标准/TA/渐变段/标志与渠化间距/证据可追溯巡检 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

详见 `notes/ad_models/WORK_ZONE_INSPECTION_NOTE.md`。

## 7hg. 本轮新增：VOLA（含代码级/CPU 检查）

`test_vola_contract.py` 已运行通过（读 snapshot/论文/代码事实 + 34 Python AST + CLI/config + released rank-mask 脚本/相机内参 CPU 检查，CPU only，无 GPU/CARLA/torch/权重/数据）：

- **VOLA: Improving Open-World Driving by VLM-Based Semantic Attribute Prediction**（arXiv **2608.11777v2**，v2 2026-12-14/v1 2026-08-12，16 页/8 图/7 表；cs.CV；**WACV 2027 accepted**；paper **arXiv nonexclusive-distrib 1.0**；TU Munich；公开 repo **`TUM-AVS/VOLA`** commit **`936fec0b73e00689683f07edf6d022197acbbbb0`**，2026-12-14T15:48:39Z，49 files/656KB，**无 LICENSE 文件**，GitHub API license null；HF `TUM-AVS/VOLA` checkpoints 与 CARLA/StreetHazards/SMIYC/Cityscapes 数据未下载）：
  - **方法**：开放世界驾驶感知改为**稠密有序属性预测**——每像素预测 **7 级 drivability**（当前车道6/可达5/不可达同向4/红灯 rule_block3/路外2/对向1/障碍/墙/车/行人/不可行驶0）与 **5 级 vulnerability**（背景0/障碍1/墙2/车辆3/行人等生物4）；单图+短 system/user prompt → **Qwen3.5-4B** 第 **19/32** 层（≈0.6 深度；16×16 patch/2×2 merge≈1/32 token 网格）image-token 隐状态，无自回归文本生成/无 SAM；边界感知解码器：decoder width 256、3 段 dense upsample 1/32→1/4 融合零初始化 **MobileViT-XXS** RGB 特征（RGB skip 64、fine-feature 128），再 **2 段 PointRend** 1/4→1/1（每段 **2^12=4096 点**，oversample3/importance0.75），每属性 1×1 head；训练 **sigmoid focal（γ2.0/α0.25）**、LoRA lr1e-4/decoder lr5e-4、3% warmup cosine min0.1×、wd0.01、dropout0.1、**12 epochs/batch4/seed42**、max_image_pixels921600、scale_jitter_max2.0、head_type nominal。
  - **CARLA 数据采集**：**CARLA 0.9.15** Python3.7 egg（`start_collection.sh`）同步模式 autopilot/Traffic Manager，100 车+100 行人、变化天气；**单前视相机** x=2.5m,z=1.5m,pitch−10°、**FOV90° 1280×720**（RGB+depth+semantic+instance）；每 2s 模拟时间存帧、ego 位移<0.1m 跳过、每 town 最多 1200 帧；Town01/02/03/04/05/Town10HD；标签=CARLA 车道连通性/红灯 rule_block+语义相机 11 类→driv/vul rank mask（`c_attribute_masks.py`：driv `[6,5,4,1,3,2,0,0,0,0,0]`、vul `[0,0,0,0,0,0,1,2,3,4,0]`）+网页人工修车道颜色；Town 级划分 **train Town02-05 3,752 帧/val Town01 736/test Town10HD 200**；外部评测 Cityscapes（driv 折叠 3 组/vul5）+StreetHazards/SMIYC AnomalyTrack。
  - **结果（论文，未实测）**：CARLA val mIoU driv/vul **80.87/87.15**、CARLA test **79.74/83.57**、Cityscapes **84.38/80.39**；语义新颖异常 vulnerability-rank recall 均值 **StreetHazards 67.24**（rank1 78.94/rank2 79.22/rank3 55.88/rank4 54.91；best vision-only UperNet 58.73/SegFormer 40.56/DeepLabV3+ 55.37/Mask2Former 51.89）、**SMIYC 69.35**（rank1 38.25/rank3 92.27/rank4 77.52；best vision-only SegFormer 57.05/UperNet 51.29/DeepLabV3+ 48.80/Mask2Former 43.63）；摘要 **69.4% vs 57.1% best vision-only/53.9% best prompted VLM**（LISA SMIYC 53.90）；SH rank4 54.91 vs max 48.10、SMIYC rank4 77.52 vs max 69.58。Table3 零样本 prompted VLM：CARLA test mIoU VOLA 79.74/83.57 vs LISA 30.79/55.72、GSVA 26.46/40.14、OVSeg 10.41/26.75、PSALM 9.95/32.32、F-LMM 6.58/36.33、CorrCLIP 3.77/48.23；SH anomaly recall VOLA 99.11/67.24 vs LISA 91.57/44.41 等；SMIYC 98.63/69.35 vs LISA 69.43/53.90 等。Table4 loss CARLA val mIoU/rankMAE：CORAL 64.77/81.49（0.2548/0.0324）、CORN 78.53/83.95（0.2251/0.0299）、sigmoid focal **80.87/87.15（0.2250/0.0298）**；层扫描最佳 19 层（≈60% 深度），vulnerability 稳定/drivability 更依赖深度；PointRend 在所有测试预算优于 bilinear（+0.30@2^13 到 +1.71@2^12），选 2^12=4096。论文明确：只预测每区域应如何对待，**尚未把预测用于规划/动作**。
  - **审计/边界**：snapshot 全代码 49 files（train.py、roadseg/24、carla_collection/20 含 web app、README、requirements、.gitignore），34 Python AST 解析通过；`train.py` 无 torch 可 import，`_parse_args([])` 默认匹配论文 Table5（Qwen/Qwen3.5-4B、epochs12、batch4、lr1e-4/decoder-lr5e-4、decoder-channels256、rgb-skip64、points-per-step4096、fine-encoder mobilevit、head-type nominal、focal-gamma2.0、focal-alpha0.25、llm-tap-ratio0.6、seed42、max-image-pixels921600、decoder-upsample8）；但 `roadseg/config.py` dataclass 默认不同（unsloth/Qwen3-VL-8B-Thinking、epochs10、batch1、head_type corn、decoder_channels128、points_per_step2048、fine_encoder cnn），直接 `TrainingConfig()`/checkpoint fallback 无 `model_name` 会偏离论文运行；合成 11 类 mask 运行 released `c_attribute_masks.py` 验证映射与 class≥11 拒绝；`projection.build_intrinsic_matrix(1280,720,90)`→fx=fy=640,cx=640,cy=360；输出存 `cpu_check_output.txt`。**无 LICENSE 不可复用/再分发**；HF checkpoints/数据未下载；训练需 Qwen3.5-4B+unsloth/transformers5.2/peft/bitsandbytes/accelerate+GPU；单前视 1280×720 FOV90 非 S7 fixed-rig 6V+radar/LiDAR，非 planner/动作模型/CARLA0.9.16 闭环，无 S5 work-zone/LEAD；**S7/S5 开放世界感知/风险属性（drivability/vulnerability）OOD 安全监控 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

详见 `notes/ad_models/VOLA_NOTE.md`。

## 7hh. 本轮新增：PRE-ACT+（含代码级/CPU/metrics 审计）

`test_preact_plus_contract.py` 已运行通过（读 snapshot/论文/代码事实 + 31 Python AST + 5 annotation JSON + 目标公式/metrics 原语 CPU 检查，CPU only，无 GPU/CARLA/torch/权重/数据）：

- **PRE-ACT+: Anticipating Accidents with Continuous Risk Supervision**（arXiv **2612.22654v1**，2026-12-14，21 页/6 图/14 表；cs.CV；**arXiv nonexclusive-distrib 1.0**；无 venue；Independent Researcher Paris/KUIS AI, Koç University/Valeo.ai；公开 repo **`giddyyupp/PRE-ACT-plus`** commit **`ebc225666b6790f3a6aac91f7be8f37c37b0d68a`**，2026-12-15T10:45:13-08:00，45 files/3.6MB，**无 LICENSE 文件**，GitHub API license null；HF `samethi/PRE-ACT-plus` checkpoints 与 MM-AU/Nexar/DAD 视频未下载）：
  - **方法**：真实 dashcam 视频**事故预判/连续碰撞风险回归**（非 CARLA/规划器/控制）：5 帧 0.5s clip（224×224）→视频基础模型（默认 **VideoMAE-L**，306M 总/54M 可训，冻结大部分，仅微调最后 4 blocks+两层 GELU MLP progress head）→平均池化→连续风险分数 [0,1]；默认仅连续 progress 目标（无二分类/偏好排序辅助头；代码保留 BCE/preference 消融分支），smooth-L1；Eq.1 目标：`H=2s`（10FPS 20 帧）、`th=tacc-H`、`τ=(t-th)/H`，`t<th` 时 r=0，`th≤t≤tacc` 时 `r=(1-exp(-ατ))/(1-exp(-α))`，`α=5`；released `engine/risk_targets.py::exp_above_linear` 与 Eq.1 一致（ttc20→0、ttc10→**0.924142**、ttc0→1，单调）。论文：306M/54M 可训、最后 4 VideoMAE blocks+head、**10 epochs/batch128 on 4×A100**、lr2e-5 encoder/2e-4 head、5 帧 clip padding；README 示例：4 GPU torchrun、batch32/GPU、**epochs30**、exp_above/alpha5/λbce0/λprog10/λpref0、snippet5/train-stride5/224px/seed42/sliding_window/risk_score；`train_autoencoder_anticipation_ddp.py` argparse 默认却为 `custom_risk_mode=mild`、`progress_alpha=1.0`、λbce1/λprog1/λpref0.2，需显式传参。
  - **数据/评测**：MM-AU CAP（8,959 train/800 test）、DADA（1,771/198），Nexar（事故前 0.5/1.0/1.5s 截断、无 onset），DAD（1,284/466，5s clip@20FPS）；repo 仅含 5 个 annotation JSON（dad_anno 466、dad_anno_real 466、mm_au_cap_anno 9768、mm_au_dada_anno 1962、nexar_anno 1344 条），视频未下载。论文 Section4/Table14 提出序列级指标：`spre`/`spost`、**Separation Score `s=((1-spre)+spost)/2`**、`σpre`、**TOAδ**（onset→事故间隔≥0.5s 非降对比例，另 qδ）；positive 最后 2.0s、negative onset 前 0.5s（或无事故视频最大值）；同时报告 TOP 与 RiskProp 协议。
  - **结果（论文，未实测）**：MM-AU CAP Table3 TOP AUC0.1 **0.899/0.803/0.500/0.198**（0.0/0.5/1.0/1.5s）、**mAUC0.1 0.501**、**mTTA0.1 1.164**（vs PRE-ACT 0.481/1.125、RiskProp 0.483/1.207、TOP 0.429/0.864、CAP 0.036/0.637、GSC 0.305/0.817、DSTA 0.286/0.804）；RiskProp 协议 0.912/0.842/0.613/0.295、0.584/1.254；较 PRE-ACT +2.0 点。DADA TOP 0.902/0.786/0.444/0.224、**0.485/1.125**（vs PRE-ACT 0.440/1.069、TOP 0.332/0.885、CAP 0.056/0.496、RiskProp† 0.279/0.712）；RiskProp 协议 0.921/0.827/0.506/0.260、0.531/1.152；较 PRE-ACT +4.5 点、mTTA +56ms。Nexar Table4 **mAP 0.918/mAUC 0.908/mAUC0.1 0.620/mTTA 1.325**（vs PRE-ACT 0.895/0.895/0.510/1.285、RiskProp 0.870/0.869/0.472/0.958、CRASH 0.846/0.832/0.393/0.857、CAP 0.793/0.817/0.315/0.801；README s0.656 vs PRE-ACT 0.665；+2.3mAP/+11.0mAUC0.1）。DAD Table5 **mAP 0.773/mTTA 4.10/mAUC 0.819/mAUC0.1 0.481**（vs PRE-ACT 0.741/4.12/0.812/0.423、TAP 0.727/3.98、MASTTA 0.702/3.96、CCAF-Net 0.718/4.15、AdaLEA 0.532/3.43；README mTTA0.1 1.809）。Table14 序列级：CAP PRE-ACT+ spre0.285/σpre0.130/spost0.753/**s0.734**/**TOA0.907**（vs PRE-ACT 0.313/0.131/0.775/0.731/0.898、BCE 0.348/0.137/0.782/0.717/0.885、RiskProp 0.493/0.128/0.792/0.649/0.816、常量 0/1 s0.5/TOA1.0）；DADA PRE-ACT+ 0.204/0.114/0.698/**0.747**/**0.875**（vs PRE-ACT 0.302/0.153/0.770/0.734/0.888、BCE 0.212/0.102/0.635/0.711/0.880、RiskProp 0.566/0.146/0.835/0.635/0.863）；TOA 常量平凡 1.0 须与 separation 联合解读。Table13 CAP：VideoMAE-L 306M 14.44FPS 0.501/1.164；B 90M 47.5FPS 0.462/1.153；S 22M 94.8FPS 0.401/1.099；X3D-M 6.1M 108.8FPS 0.311/0.903；RiskProp 32M 0.483/1.207；匹配 RiskProp 协议 VideoMAE-S 0.496 vs RiskProp 0.483；零样本 CAP→DADA mAUC0.500/mTTA1.140/s0.770；CAP→Nexar 0.453/1.156/0.647。
  - **审计/边界**：snapshot 全代码 45 files（annotations 5 JSON、dataloaders、engine、evaluation、losses、models、visualization、slurm_scripts、train/test DDP、prepare_data、README、requirements、docs/teaser.png），31 Python AST 通过；5 annotation JSON 可解析。**关键审计发现**：公开 repo Python 搜索无 `TOA`/`temporal_order`/`sigma_pre`/`spre`/`spost` 实现；`evaluation/metrics.py` `separation_score=(1.0 - np.mean(pre_vals)) + np.mean(post_vals)` 为旧式区间 AUC 和（未除 2、非平均风险 spost、可超过1，合成检查得1.5333），**不是 Table14 `s=((1-spre)+spost)/2`**；README 仍报告 CAP/DADA/Nexar 的 s 数字；Table14 新指标不能从当前公开 Python 代码直接复现。`cpu_check_output.txt` 存输出。**无 LICENSE 不可复用/再分发**；HF checkpoints/视频未下载；本机无 torch/torchvision/transformers/GPU；论文 10 epochs/batch128/4×A100 vs README 示例 epochs30/batch32perGPU；argparse 默认 mild/alpha1/λbce1/λprog1/λpref0.2 vs README/paper exp_above/alpha5/λbce0/λprog10/λpref0；非 CARLA/planner/控制/fixed-rig6V，无 S5 work-zone/LEAD；**S7/S5 安全监控/连续风险监督与风险曲线评估 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

详见 `notes/ad_models/PREACT_PLUS_NOTE.md`。

## 7hi. 本轮新增：CoVL-Bench / CoVL-Drive（paper-only + repo 占位审计）

`test_covl_bench_contract.py` 已运行通过（读 snapshot/论文/README 事实；repo 仅 README 占位，无代码可执行、无 GPU/CARLA/数据/权重）：

- **See Together, Understand Better, Drive Smarter: A Vision-Language Reasoning and Planning Benchmark for Cooperative Autonomous Driving**（arXiv **2612.14725v1**，2026-12-09，PDF 15 页含附录/5 主+4 补充图/5 主+4 补充表；cs.AI 主类/cs.RO；paper **CC BY 4.0**；arXiv 无 comments/venue；PDF ©2027 AAAI；官方 repo README 称 **AAAI 2027 accepted**；北航/NTU/清华/北京工业大学/长安大学；公开 repo **`buaa-linx/CoVL-Bench`** commit **`eedb97ec21fd3bef144d613301b60b39624c4d6c`**，2026-12-08T06:45:28Z，**仅 README.md 1 文件/2466 bytes，无 LICENSE**，README “Dataset Coming Soon!”）：
  - **基准/方法**：**合作式/V2I 视觉-语言推理+规划基准与 MLLM 框架**（非 CARLA/闭环/单车 S7）。**CoVL-QA** 基于真实 V2X-Seq 数据，human-in-the-loop（异视角对齐/丰富/标注/验证）+ **Gemini-3** 抽取结构化场景语义/理由引导开放问答/多数投票（接受 90.13%、修改 5.23%、拒绝 4.64%）；**>10K 视角场景描述、164K 开放式 Q&A**（81.45% 唯一）；六类语义（目标感知/车道定位/宏观交通/可见性/风险预测/安全规划）；**45 train/21 validation scenes**（场景级划分）；16.92% 车辆问答（11,366）与 80.90% 动作问答（24,209）需路侧观测 = 数据集 **21.60%**。**CoVL-Drive**：**CVG**（BEV-guided context aggregation **BGCA** 按标定 C 将 ego BEV 参考点投到基础设施特征图并归一化采样+validity mask；**VAGRF** sigmoid gate+φ 投影门控融合 ego BEV）+ **AIM**（紧凑合作 BEV token+语言指令+历史 ego 状态 token 入 MLLM，自回归生成开放回答或 tokenized 轨迹）；两阶段训练（Stage1 目标级空间监督+ego 辅助检测；Stage2 联合微调下一 token 预测）；BEVFormer+Qwen3-VL，AdamW lr3e-5(MLLM)/3e-6(BEV)，5 epochs，RTX4090；Qwen3-VL-4B 推理、Qwen3-VL-2B 规划。
  - **结果（论文，未实测）**：Table2 Q&A scene 60.29/31.78/29.59/58.70、planning 59.70/31.35/29.99/56.71、**avg 60.10/31.65/30.04/58.07（BL-1/BL-4/CIDEr/ROUGE-L）、GPT Score84.72**；最佳基线 GLM4.1-9B avg52.70/26.85/27.91/52.17 GPT84.14；Qwen3-VL-8B avg33.78/10.67/15.58/35.12；CoVL-4B avg 比 GLM4.1-9B +7.40 BL-1/+4.80 BL-4/+2.13 CIDEr/+5.90 ROUGE-L/+0.58 GPT。Table3 轨迹 CoVL-Drive(Qwen3-2B) **ST-P3 L2 0.14/0.36/0.71s avg0.40m、碰撞 0.00/0.00/0.00% avg0.00%；UniAD L2 0.20/0.74/1.64s avg0.86m、碰撞 0.00/0.00/0.04% avg0.01%**；UniMM-V2X UniAD avg1.34m/col0.20%、Uni-V2X 2.30m/0.24%、EvoDriveVLA ST-P3 0.42m/0.05% UniAD0.91m/0.26%、Impromptu-VLA ST-P3 0.89m/0.04% UniAD1.84m/0.16%；vs UniMM-V2X 平均 L2 **−35.8%**、碰撞率 **−95.0%**。消融：Qwen3-VL-8B Q&A60.20/31.83/30.03/58.28 但规划无增益（0.41/0.06、0.90/0.10 vs 2B 0.40/0.00、0.86/0.01）；模态 ego+infra BEV 0.40/0.00、0.86/0.01 优于仅车图0.42/0.11、0.89/0.39/+路侧图0.44/0.09、0.95/0.23；TableS1 BGCA+VAGRF均用0.40/0.00、0.86/0.01 vs base0.46/0.06、0.99/0.22；TableS2 joint优于freeze；TableS3 sinusoidal PE最佳；TableS4双BEV推理最佳；Fig5 BEV tokens非单调紧凑网格最佳。
  - **审计/边界**：repo 仅 README.md（1 file/2466 bytes，commit `eedb97e`，2026-12-08），**无 LICENSE**（GitHub API license null）；README 写 AAAI 2027 accepted、Dataset “Coming Soon! The official implementation and benchmark resources will be released soon.”；**无代码/训练/评测脚本/CoVL-QA 数据/benchmark/checkpoints**；CoVL-QA 依赖 V2X-Seq 真实数据/Gemini-3 标注/Qwen3-VL/BEVFormer/InternVL3.5，条款独立且未下载；仅45/21场景、Q&A含GPT Score LLM评审、规划为真实数据开环L2/碰撞非闭环CARLA；无实时延迟/安全认证；**非 CARLA/闭环/单车 fixed-rig6V、无 S5 work-zone/LEAD**；**合作式/V2X VLM 推理+规划基准 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

详见 `notes/ad_models/COVL_BENCH_NOTE.md`。

## 7hj. 本轮新增：SL-MAP（paper-only + 外部 SUBJ 库静态审计）

`test_sl_map_contract.py` 已运行通过（读 snapshot/论文/外部 SUBJ 库静态事实；无 SL-MAP 代码/数据可运行，无 GPU/CARLA/权重/数据）：

- **SL-MAP: Leveraging Subjective Logic for Hierarchical HD Map Assessment in Autonomous Driving**（arXiv **2612.16599v1**，2026-12-10，8 页/8 图/无表；cs.RO；paper **arXiv nonexclusive-distrib 1.0**，PDF 带 IEEE ©2026 personal-use 声明；comments **accepted and presented at 2026 IEEE 29th ITSC**，Naples，Sep 15–18 2026；FZI Research Center for Information Technology / Karlsruhe Institute of Technology；**无 SL-MAP 官方 repo/代码/数据**，GitHub 标题检索 0；仅引用外部通用库 **SUBJ** `fzi-forschungszentrum-informatik/SUBJ` commit **`6e36923cdf77f4a071ccbe81ac3a779e467b4c5c`**，2025-06-01，29 files/184KB，**MIT** ©2025 FZI）：
  - **方法**：**基于主观逻辑（SL）的分层 HD 地图（lanelet/llet）故障/功能评估**（非 CARLA/规划器/控制）。① **拓扑 4 规则检查**：边界数必须恰为 2、左右边界不相交、后继方向/左右边界身份一致（misconnected）、无/单边界未连接（unconnected；用 dmax=2m、αmax=30° 搜索预期后继）；② **几何**：边界长度/比值、最小最大顶点角、累计/绝对角、最小最大宽度/宽度比 → **iForest（100 树/ψ512）+ LOF（k=30 标准化特征）** 归一化组合异常分 s → **logistic 回归**映射 `b=σ(s)`、`d=1-σ(s)`；**bootstrap 50 次重采样**拟合 Beta PDF → 虚拟证据 `h=α-aW`、`j=β+(a-1)W`（W=2）→ 显式不确定性 opinion `(b,d,u,a)`；③ **上下文**：可信占据栅格+buffer hbuf；占用概率分箱 B={-1},{0},[1,10],[11,49],[50,89],[90,99],{100}，llet 内/buffer 相对占比特征 → **Random Forest** free/occupied/incorrect/unknown 概率 → 功能分 `s_b=s_f+0.85s_o+0.5s_u` → bootstrap Beta→opinion；④ **分层 SL 聚合**：拓扑 4 opinion **normal multiplication** 后 **deduction** 成二项，再与几何/上下文乘+deduction；仅全类别 functional 才 functional，全通过保留基础不确定性 ω_b=(0.7,0,0.3,a)。
  - **数据/结果（论文，未实测）**：公开 **Lanelet2 for nuScenes** 地图 **15,981 llets**（Boston Seaport、Singapore Holland Village/One-North/Queenstown）+ 本地故障多发 **~1,000 llets**；上下文标签 80/20 划分；50 bootstrap。本地检测 **27 unconnected llets、10 misconnections、24 invalid boundary count llets**；nuScenes **6 misconnections+4 semiconnected**（无 crossing-boundary 样本，用人工构造 llet 验证检测）；几何故障平均异常分更高但分布重叠、不能仅靠平均分清晰分离、阈值降低 precision 快速下降（u_L=0.020/u_M=0.002）；上下文 Random Forest 总体 test **accuracy0.9207/precision0.9164/recall0.9207/F1 0.9183**，incorrect 类 **recall0.6707**（错误放置 vs occupied 混淆）；分层 ternary heatmap 两簇（故障 llet 左下低不确定性、功能 llet 右侧更分散）。
  - **审计/边界**：**无 SL-MAP 官方 repo/代码/数据**（GitHub 标题检索 0；论文无 SL-MAP 代码 URL）；仅外部 **SUBJ** 通用 C++11/CMake/Eigen3.3/pybind11 库；snapshot `repos/ad_models/sl_map/code_subj/` 存 SUBJ（CMakeLists/pyproject/README/LICENSE/include/src/examples），2 Python 文件 AST 通过；静态验证 MIT LICENSE、`include/subj/Operators.h` 声明 `normalMultiplication`/`deduction` 且 `src/SubjPythonBindings.cpp` 绑定二者、README 需 C++11/CMake/Eigen3.3/pybind11、pyproject 需 scikit-build-core/pybind11；本机有 cmake/g++ 但**缺 Eigen3 头文件/pybind11/scikit-build → 未构建/未运行 pySUBJ**；无 Lanelet2/nuScenes 地图或本地数据集下载；SUBJ 不是 SL-MAP 实现；SL-MAP paper arXiv nonexclusive + IEEE ©2026；无 SL-MAP 代码许可；lanelet 专用/本地 ~1,000 llets 小数据/公开 llet 自动生成/几何分数重叠/上下文误分/需可信 occupancy grid/无闭环驾驶验证；**非 CARLA/fixed-rig6V/S5**；**S7/S5 HD 地图可靠性/不确定性评估 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

详见 `notes/ad_models/SL_MAP_NOTE.md`。

## 7hk. 本轮新增：CarDreamer（CARLA0.9.15 世界模型 RL 环境，代码级/CPU 检查）

`test_cardreamer_contract.py` 已运行通过（读 snapshot/论文/代码事实 + 147 Python AST + PyYAML 配置解析 + stub 动作映射 CPU 测试，CPU only，无 GPU/CARLA/权重/数据）：

- **CarDreamer: Open-Source Learning Platform for World Model based Autonomous Driving**（arXiv **2405.09111v2**，v2 2024-07-25/v1 2024-05-15；cs.RO/cs.AI；paper **CC BY-NC-SA 4.0**；发表 **IEEE Internet of Things Journal** DOI **10.1109/JIOT.2024.3479088**；UC Davis/清华；公开 repo **`ucd-dare/CarDreamer`** commit **`160132436aeda1de54956f9910e56f3970a565aa`**，2025-12-12T00:51:39Z "Fix"，179 files/1.3MB，**root LICENSE 为 UC Regents/UC Davis 自定义非商业研究/教育许可**（GitHub API NOASSERTION），vendored DreamerV2/V3 MIT）：
  - **平台/环境**：**CARLA 0.9.15 上的开源世界模型 RL 自动驾驶平台/任务套件**（非 S7 fixed-rig 6V 感知规划器/非 S5 work-zone）。① 解耦 **DreamerV2/DreamerV3** 实现通过标准 Gym 接口；② **15 个具体任务**（`tasks.yaml` 16 块含 base anchor `carla_wpt`：navigation、four_lane、overtake、right_turn_simple/medium/hard/random、left_turn_simple/medium/hard、roundabout、lane_merge、traffic_lights、stop_sign、follow；common 默认 town Town04、dt0.1s=10Hz、actor_active_distance100、auto_lane_change True、tm_seed2024；turns/roundabout/follow/traffic_lights 用 Town03、lane_merge/stop_sign 用 Town04；base reward desired_speed4–5m/s、time_limit500 步=50s、out_lane_thres3/5/6、reward scales waypoint/speed/collision30/out_of_lane3/destination20 + overtake/exceeding/early_lane_change/stay_same_lane 等）；③ Observer-Handler 可定制观测 + Flask 监控（port9000）。**默认观测（common.yaml）**：**BEV 128×128×3**（obs_range32m、ego_offset12、sight_fov150、sight_range32、observability full/recursive_fov/fov、waypoint_obs visible/neighbor/all、entities roadmap/waypoints/ego/background vehicles/traffic lights/stop signs；birdeye_raw/wpt/gt/with_traffic_lights/wpt_with_errors error_rate0.2 传输错误）；**相机 RGB 128×128×3 FOV120°**（x1.5,z2.0,tick0.1）；**LiDAR ray_cast 32ch range32→128×128×3 占据图**（z2.1,tick0.1）；collision 标量；spectator 512×512 FOV90 height40 pitch−90；intention-sharing message handler（n_commands3/error_rate）；**无 radar**。**动作/控制**：默认 `discrete=True`，`discrete_acc=[-2,0,2]` × `discrete_steer=[-0.6,-0.2,0,0.2,0.6]` = **15 动作**；连续选项 acc[-3,3]/steer[-1,1]；`CarlaBaseEnv.get_vehicle_control` 映射 throttle=clip(acc/3)/brake=clip(-acc/3)、`steer=float(-steer)` **符号反转**；无 6×2 waypoint/route XML/leaderboard。依赖：pyproject gym0.12.5、flask3.0.3、opencv-python4.9–<5、**carla==0.9.15**、numpy1.24.3、ruamel.yaml0.18.6、typing_extensions4.5.0、networkx3.1、Shapely1.8.4、pyyaml6.0.1；Python3.10 conda + flit；README 单张 4090 训练 DreamerV3 显存 **10–20GB+3GB CARLA**；HF `ucd-dare/CarDreamer` checkpoints 未下载。
  - **审计/CPU 检查**：179 files，147 Python AST 解析通过；PyYAML 解析 common/tasks 配置；AST 提取 `get_vehicle_control` 用 stub `carla.VehicleControl` 测试通过（discrete action0→throttle0/brake≈0.6667/steer+0.6；action14→0.6667/0/-0.6；continuous [3,1]→1/0/−1；[-3,-1]→0/1/+1）；root LICENSE 与 vendored MIT 许可文本验证；`cpu_check_output.txt` 存输出。**root 非商业许可不可进商业提交镜像**；CARLA0.9.15（非 S7/LEAD 0.9.16）/Python3.10/Gym0.12.5 栈；低维/特权 BEV 与 128×128 相机/LiDAR 占据、无 fixed-rig6V/LiDAR+radar/6×2 waypoint/route XML/B2D leaderboard/S5 work-zone/LEAD；README 仅图示无数值表；**CARLA0.9.15 世界模型 RL 环境/任务套件 watchlist**（DynaDreamer 基础环境；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

详见 `notes/ad_models/CARDREAMER_NOTE.md`。

## 7hl. 本轮新增：DynaDreamer（paper-only）

`test_dynadreamer_contract.py` 已运行通过（读 snapshot/论文/元数据事实，CPU only，无 GPU/CARLA/权重/数据）：

- **Ego-Dynamics-Augmented World Model for Autonomous Driving with Zero-Shot Cross-Embodiment Adaptation**（arXiv **2607.13410v3**，v3 2026-12-13/v2 2026-09-11/v1 2026-07-15；14 页/9 表/7 图；cs.RO；paper **arXiv nonexclusive-distrib 1.0**；无 venue；NTU Singapore；**paper-only 无公开 DynaDreamer repo/代码/权重/数据**，GitHub 标题检索 0；实验基于单独 CarDreamer 平台，其 root 为非商业 UC Regents 许可、CARLA0.9.15 Town03）：
  - **方法**：BEV 世界模型跨底盘泛化：BEV WM 观测转移把自车运动与环境动力学纠缠，不同底盘相同动作产生不同观测 warp；DynaDreamer 在 **STORM Transformer WM** 上从车载自车状态/动作历史（窗口 K=15）在线经**物理信息 neural-ODE encoder-decoder + 神经轮胎力模型**提取 dim64 **ego-dynamics context ψ_t**，同时以参数头（64-64-7）估计动态一致的单轨底盘参数 `m,I_z,l_f,l_r,C_f,C_r,δ_max`（可识别组合 C_f/m、C_r/m、l_f C_f/I_z、l_r C_r/I_z、l_f、l_r、δ_max）；**参考底盘参数仅训练监督**（αparam0.1/αaux1.0），部署无需底盘参数/ID；ψ_t 经 **AdaLN** 条件化 WM 序列模型/无观测先验，并在想象中由 ODE predictor 刷新；optional **hazard shield**（horizon10/samples4/threshold0.3/margin0.1/Nhold10）；ODE step0.1s、accel gain3m/s²、Kpred5、nominal m/I_z/l_f/l_r1800/1350/1.4/1.6、C_f/C_r60/55kN/rad、δ_max70°、steering gain1.0/0.9/0.8/0.7@0/20/60/120km/h；信息论分析（理想假设）称条件化移除 WM 转移熵与 prior–posterior KL 自车运动项。
  - **实验/结果（论文，未实测）**：**CarDreamer CARLA0.9.15 Town03** 低维特权 **BEV 64×64**（128×128×3 下采样；4 语义层 road map/planned waypoints/ego/surrounding traffic vehicles）+ **2D 连续动作 [a_acc,a_steer]∈[-1,1] @10Hz** 城市任务（hard left/right turns、roundabout；IDM/MOBIL；终止碰撞/500 步/越界/到达）；17 训练车型变体（Sedan5/SUV4/Van4/Truck4）+ PhysX 域随机化；零样本未见 **Fusorosa 巴士**（轴距5.63m，mass1211–2233kg TableII）与 **Microlino 微型车**（轴距1.52m，mass 低于训练）；1e5 交互步、replay1e5、warmup1024、3 训练种子、2 评测种子×100 episodes/条件。Table IV success/collision/return：S1 DynaDreamer **0.79±0.04/0.20±0.05/641±15**（w/o shield0.71±0.07/0.29±0.07/572±35）、S2 Fusorosa **0.57±0.02/0.42±0.02/500±26**、S3 Microlino **0.85±0.06/0.10±0.03/690±29**；STORM S1/S2/S3 **0.54±0.11/0.26±0.11/0.75±0.12**（DreamerV3 0.32/0.14/0.44；VD-STORM0.25/0.17/0.27；w/o context S1 0.56±0.01；PP-PID 非学习0.80/0.60/0.88）；平均 S1–S3 success 较 STORM **+42%**（w/o shield +32%，avg0.69±0.03 所有消融变体更低）；Microlino 上 Dyna/STORM 种子范围重叠；hazard shield S1 0.71→0.79（McNemar p=0.001），零样本同向不显著（bus p=0.12/Microlino p=0.30），越界增≤0.028。Table V tracking：S1 lateral0.25±0.01m/head5.3±0.5°/HF0.27±0.05 vs STORM0.27±0.05/5.3±1.1/0.39±0.02；S2 Dyna0.30±0.03/5.9±0.5/0.16±0.03 vs STORM0.27±0.08/5.0±0.8/0.26±0.06；S3 Dyna0.35±0.02/6.1±0.3/0.37±0.02 vs STORM0.31±0.05/5.7±0.8/0.48±0.04；PP-PID bus lat0.48m（nominal0.17）；Dyna 平均转向率53–65% STORM；低通滤波去36–60%高频功率/~1/3反转，success变化≤0.04（Microlino−0.06）。Table VI WM 质量 S1 KL/H5/H15：STORM10.6±1.4/20.0±0.6/16.8±0.4；DynaDreamer w/o shield **8.1±0.5/22.2±0.4/19.3±0.2**；w/o Neural-ODE7.1/22.8/19.6；w/o Lparam8.2/22.4/19.4；w/o Modulation7.0/22.8/19.8；w/o Multi-step9.0/22.2/19.2；w/o context11.6/19.7/16.7；DreamerV3 28.1/17.5/15.0；**零样本 ZS w/o shield KL12.8±0.9/H5 18.6±0.3/H15 16.7±0.1 vs STORM12.5±0.7/18.3±0.1/16.1±0.1（零样本 PSNR 增益<1dB、KL 不低于 STORM）**。Table VIII abs/ident：S1 Dyna w/o shield0.19±0.02/0.17±0.01；S2 0.92±0.16/0.22±0.00；S3 2.77±0.57/0.56±0.07；绝对参数尺度不可识别，可识别组合一致；轮胎力有效律（离线重拟合饱和6.6°改变 ego-state 误差<1.5%）非真轮胎曲线。Table IX DynaDreamer **24.45M**（context3.38M），**5.0ms** p95 5.7ms RTX5090 无 shield vs STORM19.92M/0/3.2/4.2ms、VD-STORM20.18M/0.16M/4.4/5.6ms；代码/权重未发布。
  - **审计/边界**：paper-only 无代码/权重/数据（snapshot 仅 4 元数据文件）；无 DynaDreamer 代码许可；依赖 CarDreamer（UC Regents 非商业）+CARLA0.9.15+STORM/DreamerV3；低维特权 BEV64×64+2D 连续动作/fixed Town03 任务，非传感器 fixed-rig6V+LiDAR/radar、非 B2D/CARLA0.9.16 闭环/规划器、无 6×2 waypoint、无实车；理论理想假设、绝对参数不可识别、轮胎力有效模型、零样本 Microlino 种子重叠/WM KL 未优于 STORM/hazard shield 零样本不显著；无 S5 work-zone/LEAD；**S7/S5 跨底盘/世界模型动力学条件化 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

详见 `notes/ad_models/DYNADREAMER_NOTE.md`。

## 7hm. 本轮新增：ROS-EVS（paper-only）

`test_ros_evs_contract.py` 已运行通过（读 snapshot/论文/元数据事实，CPU only，无 GPU/CARLA/Waymo/权重/数据）：

- **ROS-EVS: Reliable Off-Trajectory Supervision for Extrapolative View Synthesis for Autonomous Driving**（arXiv **2612.20007v1**，2026-12-12；9页/3图/3表；cs.CV；paper **arXiv nonexclusive-distrib 1.0**；无venue/comments；清华大学车辆与运载学院/智能绿色车辆与交通全国重点实验室/UCAS/内蒙古大学；**paper-only无公开ROS-EVS repo/代码/权重/数据**，GitHub标题检索0）：
  - **方法**：面向闭环AD训练/评测的3DGS外推视角合成（EVS；自车偏离记录轨迹时稀疏不一致几何与可见性变化导致的外推伪影）：① **Co-Seed** 互补高斯初始化（重要性采样视觉几何稠密覆盖静态场景+多帧LiDAR/参数化几何建模动态物体；5×5 cells、ε0.2、βd0.5、mmax3、最多700,000静态点）；② **RDC** 可靠深度校正（LiDAR残差+对称多视角约束共享虚拟相机定位并选择性校正；δabs0.25m、δrel0.05、K=8；Pbad>0.6区域2px闭运算+≥5错误点+≥0.5m²；B-spline间距8px；λL/λMV/λsm=(1,1,5)；校正范围0.8–1.2；4次对应更新；每深度估计最多1,500 camera-z-buffered LiDAR prompts）；③ **SurfGuide** 表面引导外推监督（保边界表面+目标视角可见性推理，左右横向偏移0.5/1/1.5/2m生成离轨迹RGB-D监督，mask出视野/无效深度/被拒边界/未解遮挡洞；观测RGB L1/SSIM/inv-depth权重0.8/0.2/0.1，外推RGB/inv-depth各0.1 500步后启用；densification/pruning仅观测视角统计）。评测：Waymo 8个高复杂动态场景（OmniRe选），前/左前/右前3相机640×960，观测重建+时间插值PSNR full/human/vehicle，离轨迹无GT仅定性；CARLA同步五场景基准固定内参/朝向在lateral1/2/3m采集held-out GT，full-image PSNR（CARLA版本未写）。
  - **结果（论文，未实测）**：Waymo Table I观测重建 ROS-EVS **34.5183/28.0114/28.9090** vs OmniRe34.3697/27.9757/28.7597、PVG33.7388/25.5600/26.0024、StreetGS31.7925/23.1420/28.0053、SplatAD29.8017/17.2281/28.9522、BézierGS29.2970/22.9701/24.8825（full +0.15dB vs OmniRe，human最高，vehicle略低于OmniRe/SplatAD）；时间插值 **32.7654/24.2569/27.5752** vs OmniRe32.6437/24.2560/27.4545（~+0.12dB）。CARLA Table II观测 **34.1150** 最高（SplatAD34.0071/OmniRe33.9039/StreetGS33.2198/PVG33.0934；+0.11/+0.21）；横向外推 Right3/2/1m,Left1/2/3m **24.5955/26.3346/28.6083/28.4156/26.2182/24.5025** vs SplatAD24.5131/25.9654/27.7552/27.7304/25.8488/24.3840、StreetGS24.2629/25.7796/27.8202/27.6850/25.5480/24.0188、OmniRe23.3846/25.1506/27.4840/27.1284/24.8572/23.2044、PVG20.1067/21.7941/24.0949/24.1505/22.0530/20.6483；方向平均 **28.51/26.28/24.55dB**（1/2/3m），+0.76/+0.37/+0.10dB超最强可比基线，六设置全第一；3m超训练最大2m仍最佳。Table III消融：V0(无组件)33.9039/外推23.2044/24.8572/27.1284/27.4840/25.1506/23.3846（=OmniRe行）；V1(+Co-Seed)34.1394/外推+0.44–0.51dB（23.6821/25.3256/27.6409/27.9324/25.5903/23.8208）；V2(+RDC)34.1463/外推23.6107/25.2731/27.6388/27.9095/25.5475/23.7557；V3(+SurfGuide)34.1150/外推24.5025/26.2182/28.4156/28.6083/26.3346/24.5955（SurfGuide比V2 +0.70–0.95dB；完整比V0 +1.12–1.36dB，保持观测重建）。
  - **审计/边界**：paper-only无代码/权重/数据（snapshot仅4元数据文件；`test_ros_evs_contract.py`静态检查通过；无代码/数据许可）；Waymo/CARLA/3DGS基线上游条款独立未下载；局限：新暴露（disoccluded）未见区域欠约束/模糊（未来uncertainty-aware多假设3D completion/生成先验）；Waymo离轨迹无GT仅定性；CARLA仅5场景/3前相机/1–3m、CARLA版本/Town/route/sensor契约未写；离线3DGS重建/渲染非planner/动作/控制/CARLA0.9.16闭环/S7 fixed-rig6V/S5 work-zone/LEAD；**S7/S5闭环仿真/渲染/外推视角合成watchlist**（不改S7顺序/SafeDriveVLA fallback/S5教师路线；未实测）。

详见 `notes/ad_models/ROS_EVS_NOTE.md`。

## 7hn. 本轮新增：UniDriveDreamer2（paper-only）

`test_unidrivedreamer2_contract.py` 已运行通过（读 snapshot/论文/元数据事实，CPU only，无 GPU/CARLA/nuScenes/Waymo/权重/数据）：

- **UniDriveDreamer2: Geometry-Guided Dual-Stream Diffusion for Joint Driving Video and LiDAR Generation**（arXiv **2612.20349v1**，2026-12-13；30页含补充；14图=5主+9补充；8表=5主+3补充；cs.CV；paper **arXiv nonexclusive-distrib 1.0**；无venue/comments；PDF ©2026 GigaAI；GigaAI/北京大学/清华大学/Chery International；**paper-only无公开UniDriveDreamer2 repo/代码/权重/数据**，GitHub标题检索0；OpenDWM链接为基线）：
  - **方法**：几何引导双流扩散联合生成多视角RGB视频+LiDAR序列（非规划器/动作模型/CARLA环境）：输入一帧观测RGB-LiDAR对+HD map/3D box layout+ego motion+文本，生成 **16个未来帧对**（6视角RGB 768×432+LiDAR体素/点云）。独立 **RGB Video DiT** 与 **BEV LiDAR DiT** 经 **3个双向桥**连接（标定投影+反向索引、深度引导特征选择、null option处理无对应候选；共享depth/height/visibility监督仅训练期）。RGB分支：首帧history conditioning+同时间环形跨视角attention（CVA）；768×432底部复制pad至448经冻结因果视频VAE latent[48,5,28,48]再裁回；地图/3D box按标定/ego pose投影成layout图。LiDAR分支：640×640 BEV网格、0.16m pitch、覆盖[-51.2,51.2)²m、96非均匀高度bin[-2,10)m，体素占据[96,17,640,640]；**ray-aware temporal VAE**（17帧窗口32通道latent[32,5,80,80]；时间下采样8/空间4）+**surface-ray decoding**（ray-nearest fallback）恢复亚体素几何/扫描线；语义类别+显式高度layout控制物体；**pose-local temporal attention + physical RoPE**（真实时间与场景XY非网格索引）；冻结VAE，LoRA适配器+三桥训练。
  - **实验/结果（论文，未实测）**：nuScenes 698 train/149 val scenes；对齐RGB-LiDAR子集 **4,429 train/906 val windows**（1观测+16未来）；6视角768×432；Waymo仅定性LiDAR观察；指标FID/FVD视频、JSD/MMD（BEV直方图，MMD×10^4）、对称非平方Chamfer distance(m)、point F1；固定scene/frame+seed；short-window GT首帧 vs AR反馈；几何分数排除条件首帧；Table1跨论文协议不一；下游BEVFusion 3D检测真实28,130 nuScenes样本 vs +5,000生成RGB-LiDAR（intensity置零）。Table1 nuScenes Ours **FID2.63/FVD10.31/10^4×MMD0.18/JSD0.028** vs UniDriveDreamer **2.81/11.44/0.27/0.039**（FID−6.41%、FVD−9.88%、JSD−28.21%、MMD−33.33%）；Genesis(first frame)4.24/16.95；MagicDrive-V2 20.91/94.84；UniScene6.12/70.52/MMD1.53/JSD0.072；LaGen(LiDAR-only)MMD0.11/JSD0.0277。Table2 BEVFusion val real-only **mAP67.71/NDS70.71** → real+5,000 generated **68.02/70.87**（+0.31/+0.16pp）。Table3 pose-local attn+RoPE（149 val scenes,stride9）w/o CD0.182202/F1@0.1m57.989/F1@0.2m78.677/F1@0.5m92.343；w/ **CD0.180014/58.052/78.842/92.489**（CD−1.20%）。Table4 decoder voxel centers CD0.208492/F1@0.1 49.370/F1@0.2 74.414；surface-ray center0.180014/58.052/78.842；surface-ray ray-nearest **0.178985/58.119/79.048**（vs voxel centers CD−14.15%、F1@0.1+8.75pp、F1@0.2+4.63pp；vs center fallback CD−1.03mm/F1@0.2+0.21pp）。Table5 joint fusion independent FID3.18/FVD13.50/CD0.178985；standard joint2.67/10.39/0.179544；geometry-aware **2.63/10.31/0.178663**（vs dense FID2.67→2.63/FVD10.39→10.31/CD−0.881mm；vs independent FID−17.30%/FVD−23.63%/CD−0.322mm）。
  - **审计/边界**：paper-only无代码/权重/数据（snapshot仅4元数据文件；`test_unidrivedreamer2_contract.py`静态检查通过）；无代码/数据许可；nuScenes/Waymo/VAE/OpenDWM/BEVFusion上游条款独立未下载；局限：推理需提供**未来HD map/3D box/ego poses/文本**（非在线预测）；定量仅nuScenes（Waymo只定性LiDAR）；Table1跨论文协议不一；下游增益小；无闭环驾驶/安全/实时控制/CARLA0.9.16/fixed-rig6V/S5 work-zone；6视角生成非S7 fixed-rig6V 1600×900+5radar契约；离线生成式传感器合成非planner/策略/动作模型；**S7/S5多视角RGB+LiDAR生成/数据增强watchlist**（不改S7顺序/SafeDriveVLA fallback/S5教师路线；未实测）。

详见 `notes/ad_models/UNIDRIVEDREAMER2_NOTE.md`。

## 7ho. 本轮新增：Can a Driving World Model Take Both Exits?（评测/审计 paper-only）

`test_wm_both_exits_contract.py` 已运行通过（读 snapshot/论文/元数据事实，CPU only，无 GPU/CARLA/nuScenes/Vista/openpilot/权重/数据）：

- **Can a Driving World Model Take Both Exits? Shortcut Certificates, Interaction Thresholds, and Observer Error**（arXiv **2612.20678v1**，2026-12-13；20页/7图/6表；technical report；cs.CV主类/cs.LG/cs.RO；paper **arXiv nonexclusive-distrib 1.0**；无venue/acceptance；PDF封面 Hello Robotaxi；作者 Tianyi Yang、Jiazhe Wang、Jianyun Xu；**paper-only无公开repo/代码/权重**，GitHub标题检索0；论文提及companion/optional image program但无URL；私有WAM v5.2/地图/raw footage受限）：
  - **方法**：非驾驶模型/环境，而是**三阶段反事实可识别性审计**：① **Stage I channel sufficiency**：私有30个held-out路口、7相机历史、WAM v5.2（4次联合去噪action/video；steering干预第7–20层将gated action/navigation对future-video特征贡献×20）；**camera-blind 30m路径规则在29.67–82.49m全部距离解出60/60 paired histories（30/30站点）**（development 29.20–55.86m；2m corridor 31.67–80.49m）；公开70 nuScenes站点（31 Boston/39 Singapore）+原32起点：原32无公共区间、扩展70公共区间 **[12.76,14.87]m**（w=2m仍成立；m=2m [13.43,14.87]m）；单图像列bus规则通过 **70/70** near站点。② **Stage II interaction**：四格分解 `Y_rc=u+Pr+Qc+J_rc`、`J=¼Σ rc Y_rc`；Theorem 1尖锐界 `inf||Y−f(r)−g(c)||∞=|J|`、`inf||Y−h(f(r)+g(c))||∞=(|J|−ℓ)+`（ℓ=min(|P|,|Q|)）、`max_t min_rc(Y_rc−t)=J−L`（L=max(|P|,|Q|)）；Theorem 2/3给总变差/Wasserstein下界与重复输入冲突描述。③ **Stage III observer reliability**：Vista 32站点面板separation edit 25/32同时stop/go vs随机控制2；数值路径12相对转弯vs随机1但0/32达两绝对端点；road reader original/fixed/projected真实drive MAE **1.88/5.44/3.65m**；生成后加物体改变 **46/280** crossing决策（0 unresolved）、编辑初始图像改变76；temporal median **46→17/280**、20 vs 17站点错误排除对加性和的单调响应、70冻结相机消44假crossing但真实drive漏检 **3→9**（净损失全在夜间）；夜间08/51实际行驶 **14.20/22.10m** 但拟合运动记录与静止重放逐比特相同、最佳确定性读取器≤**52/54** 对；双盲读者κ=**0.839**、9/10矛盾拼接一致，物理读取器 **0/10**；真实交通51运动+22 clear controls中央拟合从未越过1m线。
  - **结果（论文，未实测）**：Table 1 both/site/error(m)：Route 30m **60/30/7.81**、current speed 8/3/11.64、steered length 28/8/4.84、Model native **0/0/4.52**、Model steered 16/2/3.66；排名相反：30m规则paired-exit胜但factual error在48/60历史更大、均值+4.15m、paired 95% CI [+2.63,+5.92]；加4m endpoint要求后route 13 vs steering 10、hindsight-optimal station仍27成功。相同检测框相反目标击败全部确定性box-only预测器（70站点）；column规则420/560单决策但0/70八格站点、加width阈值恢复70；marker控件Table 2：column+width 0、fixed bottom row **67**（hindsight 367–401px）、nominal camera 0、other-city camera 67、padding+fixed row 67、measured camera 70；仅检测key的确定性规则最多1212单决策但 **0完整站点**（独立随机≤1/16/站点）。
  - **审计/边界**：paper-only无代码/权重/数据（snapshot仅4元数据文件；`test_wm_both_exits_contract.py`静态检查通过）；无代码/数据许可；nuScenes图像CC BY-NC-SA 4.0/dataset terms、Vista/openpilot外部条款独立未下载；私有WAM/maps/raw footage受限；局限：公开起点仅nuScenes、编辑输入可能OOD、goal/path冲突/无正式stop rule/绕障碍可能算失败、失败不能确定原因、passing不建立roadworthiness、合成攻击无自然发生率；无传感器/动作接口、非planner/策略/控制/CARLA0.9.16闭环/S7 fixed-rig6V/S5 work-zone/LEAD；**S7/S5反事实评测/世界模型审计watchlist**（不改S7顺序/SafeDriveVLA fallback/S5教师路线；未实测）。

详见 `notes/ad_models/WM_BOTH_EXITS_NOTE.md`。

## 7hp. 本轮新增：CA-DBRMs（安全评测综述 paper-only）

`test_ca_dbrms_contract.py` 已运行通过（读 snapshot/论文/元数据事实，CPU only，无 GPU/CARLA/权重/数据）：

- **Collision Avoidance Driving Behavior Reference Models (CA-DBRMs): An emerging safety tool for ADS researchers, developers and regulators**（arXiv **2612.14304v1**，2026-12-09；16页/2图/2表；cs.AI主类/cs.CY/cs.HC/cs.RO；paper **arXiv nonexclusive-distrib 1.0**；ATS 2026 breakout-session chapter/preprint，PDF元数据 `ATS26 CA-DBRM chapter - FINAL - preprint.docx`；无期刊/会议录用声明；作者 Johan Engström*（Waymo LLC）、Gustav Markkula（Leeds University）、Amitai Bin-Nun（Waymo LLC）、Adrian Zlocki（fka）、Riccardo Donà（Joint Research Centre for the European Commission）、Sou Kitajima（JARI）、Hiroki Nakamura（JARI）、Lukas Brostek（cogniBIT）；**paper-only无本章repo/代码/数据/权重**，GitHub标题检索0）：
  - **内容**：非模型/规划器/CARLA环境，而是**碰撞避免驾驶行为参考模型综述/立场章节**：DBRM=ADS评测用驾驶行为基准模型；CA-DBRM聚焦交通冲突碰撞避免（evasive braking/steering），区分initiator/responder（聚焦responder）；用途=碰撞避免行为要求验证（认证/法规如UNECE R157；本章聚焦）+安全影响分析。综述 **8个CA-DBRM**：Wang et al. merging、JAMA CCDM、FSM、BMW SCM、Waymo NIEON、Waymo Reference Driver (ReD)、Nuro fractional collision model (Roy-Singh et al.)、CogniBIT；几乎全部启发式/机理、仅CogniBIT含神经网络；8个均人类参考、无非人类CA-DBRM（广义DBRM含安全包络/RSS/可达集/交通规则/神经网络）。Table 1验证/材料：多数验证avoidance behavior、较少数collision frequency、**仅Nuro验证部分collision severity**；多数有open code、**仅Waymo ReD与Wang et al.共享validation data**。Table 2法规/标准：UN R157 ALKS（显式JAMA CCDM+FSM；in force）、EU 2022/1426（引用R157+基础运动学responder+统计参考；in force）、**UN GTR No. 26 ADS（C&C目标安全等级，制造商safety case论证，无具体模型；2027生效）**、JAMA Framework 4.0（in force/ongoing）、China GB 44721-2026（2027新车型强制）、UK AV Act 2024（C&C法定阈值，具体DBRM待secondary legislation）、US NHTSA（无type approval/C&C reference；research only）、ISO 34502（引用R157 CCDM）、IEEE 2846（他车假设）、UL 4600/ISO TS 5083（models as safety-case evidence）、SAE J3330（制定中共享语言）。
  - **结果/结论（综述，无定量实验，未实测）**：**Preventable boundary**：仿真CA-DBRM/Monte Carlo跨场景参数判断碰撞/伤害相对基准可预防性，筛选 reasonably foreseeable × preventable 象限（Figure 2）靠近边界场景；IEEE p2846定义reasonably foreseeable=technically possible+credible/measurable occurrence rate（无共识客观判据）；preventability相对基准非绝对物理可避性。**6项开放挑战**：benchmark定义（ideal vs realistic C&C、罕见失误、多性能档位）、数据可追溯/透明、适用范围、行为完整性（braking/steering/mitigation/interaction；闭环在线重规划 vs 开环ballistic；不确定性/他车交互；行为相似 vs 结果等价）、可解释性（white-box vs black-box）、验证/监管接受（human-likeness评分、ground truth数据、标准化验证）；CA-DBRM仅覆盖碰撞避免，不含conflict avoidance/预判、异常场景、极端天气、道路规则等。
  - **审计/边界**：paper-only无代码/数据/权重（snapshot仅4元数据文件；`test_ca_dbrms_contract.py`静态检查通过）；无本章许可；外部CA-DBRM/数据/法规文本条款独立未本地验证；综述/breakout章节、无新模型/代码/数据/定量实验、模型清单可能不完全、验证仅报告是否做过不代表validity程度；非模型/规划器/控制器/CARLA0.9.16闭环/S7 fixed-rig6V/S5 work-zone/LEAD；**S7/S5安全评测/法规benchmark watchlist**（不改S7顺序/SafeDriveVLA fallback/S5教师路线；未实测）。

详见 `notes/ad_models/CA_DBRMS_NOTE.md`。

## 7hq. 本轮新增：OpenCDA-MARL（CARLA+SUMO 协同交叉口 MARL 环境，代码级/CPU 检查）

`test_opencda_marl_contract.py` 已运行通过（读 snapshot/论文/代码事实 + 440 Python AST + 52 bundled config YAML + 纯 Python action_space 合约测试，CPU only，无 GPU/CARLA/SUMO/torch/权重/数据）：

- **OpenCDA-MARL: A Unified Benchmarking Framework for Cooperative Autonomous Intersection Management with Multi-Agent Reinforcement Learning**（arXiv **2612.11749v1**，2026-10-30；8页/4图/3表；cs.LG主类/cs.MA/cs.RO；paper **arXiv nonexclusive-distrib 1.0** + IEEE personal-use notice；**IEEE Robotics and Automation Letters (RA-L) vol.11 no.4 pp.4291–4298 April 2026，DOI 10.1109/LRA.2026.3664656，accepted 2026-01-26**；University of Arizona ECE：Lihao Guo、Louis Liu、Jiahao Tang、Bo Liu、Siyang Cao*；公开 repo **`radar-lab/OpenCDA-MARL` commit `4304580415eaab40fb54500686f98a26f2a87884`** v2.2.1，2026-10-28/29；**自有代码 Apache-2.0，vendored OpenCDA core 为 UCLA Academic Software License 学术/非营利限制**）：
  - **平台/环境**：扩展 OpenCDA 的 **CARLA+SUMO 协同自主交叉口管理（AIM）多智能体 RL 基准平台**（非 S7 fixed-rig6V planner/S5 work-zone）：① **43D TTC 增强观测** = 8D 自车（rel_x/rel_y/speed/heading_angle/dist_to_intersection/dist_to_front_vehicle/lane_position/waypoint_buffer）+ 5 近邻车×7 特征（rel_x/rel_y/rel_vx/rel_vy/heading_diff/distance/ttc；恒速 TTC 碰撞半径4.0m、max_ttc10s；`td3_43d.yaml` detection_radius30m/max_vehicles5/features_per_vehicle7/include_ttc true/max_relative_velocity40m/s；`nearby.py`默认50m）；② **cooperative yielding reward**（代码 `dense_intersection_v1`: yielding_ttc_threshold3.0s/yielding_speed_drop5.0km/h/yielding_bonus0.5；RAL-era config 用 `simple_progress_v1`；内置 profiles 还有 cooperative/competitive v1/v2）；③ **LSTM 多智能体上下文编码器**（距离排序邻居序列）；CTDE 基线 MATD3(8D/43D)、MADQN、MAPPO、MASAC + rule-based/behavior/vanilla；场景自定义无信号四岔路口 `intersection_local_xodr`，5 车型，100/200/300 vph flows（300 vph 80–120辆、56m spawn、目标35–50km/h ±20%），**dt0.05s=20Hz、max_steps2400=120s**、500 episodes；策略观测低维 state/V2X（默认 perception/localization activate:false、v2x.enabled:false；无 camera/LiDAR/radar），动作1D目标速度连续[10,65]km/h（MASAC[0,65]可完全让行；DQN离散[15,30,45,60]）或 v2.2.1 可选 `path_speed`（4语义路径动作+speed，decision zone30m），非6×2 waypoint/steering-throttle。
  - **结果（论文 Table III，未实测；100/200/300 vph：Success%/Collision%/Throughput veh/h）**：MADQN8D 90.0/10.0/1130、67.5/32.5/1635、63.3/36.7/2400；MAPPO8D 80.0/20.0/980、65.0/35.0/1589、63.3/36.7/2349；MASAC8D **100.0/0.0/1259、67.5/32.5/1677、75.0/25.0/2847**；MATD3-8D 100.0/0.0/1260、70.0/30.0/1739、71.7/28.3/2721；MATD3-43D 100.0/0.0/1260、70.0/30.0/1739、71.7/28.3/2723；Rule-based 90.0/10.0/1128、72.5/27.5/1795、55.8/44.2/2031；Behavior 80.0/20.0/976、65.0/35.0/1599、66.7/33.3/2472；300 vph MASAC 最佳（+40.2% throughput vs rule-based），MATD3-43D 相对 MADQN8D +13% 但低于 MASAC8D 4.6%，MARL 300vph 碰撞率仍25–36.7%。训练：500 episodes；MATD3-43D LSTM256 actor/critic[512,256] LR1e-4/1e-3 replay100k batch256；MAPPO LSTM128[256,256] batch32；MASAC LSTM128[256,256] LR3e-4 replay25k batch256。局限：单交叉口、理想通信、sim-to-real gap、混合自治/大规模城市协同未解、无传感器噪声/V2X延迟/HIL。
  - **审计/CPU 检查**：commit v2.2.1；snapshot 稀疏 `code/` 8.0MB/567文件；440 Python/86,782行 AST通过；52 bundled config YAML PyYAML通过；纯Python `action_space.py` 合约测试通过（speed_only/path_speed learned/rule_based+decision zone/非法配置ValueError/baseline默认）；LICENSE Apache-2.0、NOTICE Apache-2.0+UCLA notice、THIRD_PARTY_NOTICES UCLA license block核验；docs：CARLA **0.9.16 Linux cp310（Ubuntu24.04）training-validated**、0.9.15 Linux fallback wheel未接线、0.10.0 experimental import-only（文档不宣称支持）、Windows 0.9.16cp312默认/0.9.15cp312兼容；CARLA server不在包内（`--carla-bin`/Docker）；**SUMO backend打包eclipse-sumo可无CARLA运行（README约10ms/step）**；public wheel去UCLA路径仅SUMO；注册算法 matd3/pcmatd3/masac/pcmasac/mappo/pcmappo/dqn/q_learning + PCMA多目标、PettingZoo ParallelEnv、插件入口、matrix launcher、SQLite/web monitor；snapshot **排除且未下载** bundled RAL checkpoints（tree列7个/22.03MB）、CARLA wheels（6个/82.56MB）、map/fbx资产~32MB、docs images；snapshot `.pth/.whl/.fbx`=0。许可：**vendored OpenCDA core UCLA Academic Software License（学术/非营利、禁止进一步转让、商业联系UCLA）**，完整repo/CARLA系统不可进商业提交；非fixed-rig6V/S5/S7部署候选；**S7/S5 CARLA+SUMO协同交叉口MARL环境/benchmark watchlist**（不改S7顺序/SafeDriveVLA fallback/S5教师路线；未实测）。

详见 `notes/ad_models/OPENCDA_MARL_NOTE.md`。

## 7hr. 本轮新增：PaDO（AAAI 2027；相机 3D 全景占据；repo 占位/paper-only）

`test_pado_contract.py` 已运行通过（读 snapshot/论文/repo占位元数据事实，CPU only，无 GPU/CARLA/nuScenes/Occ3D/权重/数据）：

- **PaDO: Bridging Sparse Detection and Dense Occupancy for 3D Panoptic Driving Scene Understanding**（arXiv **2612.16394v1**，2026-12-10；20页含补充；cs.CV；paper **arXiv nonexclusive-distrib 1.0**；**AAAI 2027 accepted**；Hanyoung An*、Sungwoo Park*（University of Seoul ECE）、Suhyeon Lee†（Korea Electronics Technology Institute）、Hongje Seong†（University of Seoul）；官方 repo **`cvlab-uos/PaDO`** 经GitHub API核验 **仅 README.md 7字节 `# PaDO` 占位、无 LICENSE（GitHub API null）、无代码/权重/数据发布**，commit `b200709c186819a913bfab7d6733b2e1969f64d8`，2026-12-12 first commit）：
  - **方法**：相机 3D 全景/语义占据 + 3D 检测感知模型（非规划器/CARLA闭环）：检测query与占据query在统一decoder通过query-level interaction联合更新；可学习 **interaction tokens** 聚合共享上下文并在每层回写/细化图像特征；**occupancy-detection alignment loss**（类感知Hungarian匹配+特征/语义KL）减小体素-物体监督不一致；推理语义占据（scene-class标签、object-class抑制）+检测软体素mask（box局部坐标sigmoid、置信度加权winner-take-all、θ_pano/θ_mask/θ_overlap过滤）组合全景并分配实例ID；R50+FPN，8帧×6相机256×704；Medium 2400 occ+644 det+50 interaction tokens（6层decoder width644；Tiny/Small/Medium/Large 600/1200/2400/3600 occ queries，det300/300/644/644）；4×RTX4090训练（24ep 2d1h、48ep 4d6h）。
  - **结果（论文，未实测）**：**Occ3D-nuScenes panoptic Table1** 24ep **21.8/15.7/22.5/27.2 RayPQ@1/2/4m**（总21.8），超HyGE-Occ17.5 **+4.3点/+24.6%**（Panoptic-FlashOcc16.0/InstanceBEV15.3/SparseOcc14.1/OffsetOcc9.4）；48ep **23.5/17.5/24.3/28.6**。**Semantic Table2 48ep** **37.1 mIoU/37.5/44.2/48.3 RayIoU@1/2/4m/43.3 RayIoU/8.3 FPS**（panoptic composition 4.9 FPS；83.1ms/frame占推理40.7%），无LiDAR深度监督最强ALOcc-3D38.0/43.7、SuperOcc37.4/43.6（差0.9mIoU/0.4RayIoU），FB-OCC39.1/33.5、StreamOcc41.9/41.1用LiDAR深度监督/visibility masks。**nuScenes val 3D det Table3 24ep** **42.2 mAP/50.4 NDS**（vs GUIDE41.0/51.8、BEVFormer44.5/53.5、PETR31.3/38.1、DETR3D30.3/37.4）。消融 interaction direction parallel21.5/35.9/40.1/49.6、Occ→Det21.5/36.0/40.2/49.4、Det→Occ21.1/35.6/40.5/48.6、full **21.8/36.3/42.2/50.4**；components joint baseline21.3/35.6/40.6/49.6→+Alignment21.3/35.8/40.2/49.5→+Token21.6/35.7/41.6/50.3→full21.8/36.3/42.2/50.4；object recall Det64.84→68.71%、Occ40.86→40.99%、both36.83→38.17%；tokens10/25/50/100→21.6/22.0/21.8/21.1 RayPQ；直接cross-attention 24GB GPU OOM故用tokens。
  - **审计/边界**：官方 repo 占位仅 README、无 LICENSE/代码/权重/数据；snapshot 仅 4 元数据文件；`test_pado_contract.py` 静态检查通过；PanoBench-CarlaOcc zero-shot Occ3D checkpoint 12,000 val frames PaDO mIoU/mean RayPQ最高（部分CarlaOcc类在Occ3D合并无法区分）；in-domain PaDO-M 20ep 192×640 8帧6相机 **79.97 IoU/46.54 mIoU** 语义，全景较SparseOcc 1/2/4m **+6.9/+8.1/+7.9 RayPQ**。局限：检测分支/token更新/顺序阈值composition额外计算（83.1ms/frame），实时需轻量/并行/学习式组合；直接cross-attention 24GB GPU OOM；感知-only非planner/动作/CARLA0.9.16闭环；Occ3D 6相机256×704 8帧非S7 fixed-rig6V 1600×900+5radar/LiDAR；无6×2 waypoint；4×4090重训练/8.3或4.9FPS；无S5 work-zone/LEAD；**S7/S5相机3D全景/语义占据感知watchlist**（不改S7顺序/SafeDriveVLA fallback/S5教师路线；未实测）。

详见 `notes/ad_models/PADO_NOTE.md`。

## 7hs. 本轮新增：Learn from Color, Deploy without it（跨传感器 LiDAR 开放词表分割，inference repo 代码级/CPU geometry 检查）

`test_learn_from_color_contract.py` 已运行通过（读 snapshot/论文/代码事实 + 8 Python AST + numpy-only geometry.py 合约测试，CPU only，无 GPU/CARLA/torch/CUDA/ROS/HF 权重/数据）：

- **Learn from Color, Deploy without it: Open-Vocabulary LiDAR Segmentation across Sensors**（arXiv **2612.14063v1**，2026-12-08；8页/4图/4表；cs.CV主类/cs.RO；paper **CC BY 4.0**；无venue/acceptance；作者 Shenbagaraj Kannapiran、Junmin Liu、Ian Miller、Vibhor Sood、Eric Eaton、Camillo Jose Taylor；GRASP Laboratory/University of Pennsylvania + Burro；公开 **inference-only repo** `k-shenbagaraj/learn-from-color` commit **`0cf622a09f512826ca55410c6ab8aa8cd0cb2cd3`**，2026-12-10；**无根 LICENSE**（GitHub API null）、`assets/DINOv3-LICENSE.md` 为 Meta DINOv3 License；项目页 `https://k-shenbagaraj.github.io/learn-from-color/`、HF 权重 `shenbax/learn-from-color` revision v1.0 与数据集链接**未下载**；README 称 training code 计划录用后发布）：
  - **方法**：**LiDAR-only 开放词表语义/文本条件分割**感知模型（非planner/CARLA环境）：仅训练用颜色 LiDAR（Ouster OS0-128，车载+Clearpath Jackal）由 SAM3 生成 semantic proposals/independent query masks、SigLIP2 生成语言对齐 region descriptors；部署学生仅用 LiDAR 测量（range/reflectivity/validity）+标定。**Residual angular canonicalizer**：硬投影按标定 elevation 分箱到 canonical row centers（closest return/source-index tie-break/空0）+两残差分支用 K 最近 native beam elevations 高斯先验+学习标量修正/trapezoidal角宽权重聚合 measurement/pointwise features；残差=anchor+gated residual+linear projection（g=0/A=0初始化为硬投影）；方位角对齐1024列（+25°至−25° 128行）。学生 DINOv3（冻结）+LoRA（Q/V attention）+spherical adapters（循环方位padding）+detail decoder（transformer特征+canonical输入feature pyramid）；固定类语义头+语言头 scaled cosine+bias sigmoid 可重叠 masks；beam-subset training 用真实源beam变密度/覆盖。
  - **结果（论文，未实测）**：**SemanticKITTI Table I** pseudo-label training **43.04 mIoU**→KITTI fine-tune **66.54**（+23.50pp；parking/other-ground/motorcyclist 0→48.08/49.41/59.98；低于RangeFormer73.3/RangeSAM60.9/KPRNet63.1/Lite-HDSeg63.8/MaskRange66.1/CENet64.7/RangeViT64.0）。**室内 Table II** Ouster OS0-128 teacher agreement Ours **69.44** vs SAM3 reflectivity **32.76**（Ours Chair55.80/Floor87.34/Table30.86/Wall93.40/Person79.77 vs SAM3 17.00/34.88/16.41/38.88/56.64）。**跨传感器冻结 Table III**（Resize/Hard/Ours 5类 point IoU）：PandaSet62.50/60.52/**71.30**、GOOSE42.64/43.74/**55.13**、KITTI46.41/44.95/**66.27**、RELLIS OS1-64 39.95/45.03/**48.37**、POSS51.63/50.91/**59.09**、RELLIS VLP-32C36.33/25.42/**42.03**、nuScenes47.56/38.34/**58.80**；学习残差较resize +5.70–19.86、较hard +3.34–21.32（nuScenes building用更宽manmade；RELLIS3类ground低5.03/5.52；评测 SemanticKITTI4071/nuScenes914(23scenes)/PandaSet2400(30seq)/GOOSE961/POSS500/RELLIS OS1 2413/VLP2404）。**Beam reduction/runtime Table IV**（RTX5090 batch1 mIoU/ms）：128 beams Base67.38/29.53、Large71.44/36.95、Huge+**73.76**/44.84、SAM3 62.57/119.09；32 beams Huge+**44.71** vs SAM3 **1.49**；16 beams Huge+**41.24** vs SAM3 **0.50**；Huge+44.57–45.07ms vs SAM3 108.27–134.99ms（Base~30ms/Large~37ms）。
  - **审计/CPU检查**：snapshot `code/` 16文本/代码文件（README、requirements、Dockerfile、build/run、8 Python模块、DINOv3 LICENSE文本；binary demo images/project logo/link SVG/examples/ouster-scan.osf 排除）；8 Python AST通过；纯numpy `geometry.py` 导入测试通过（fixed_azimuths 1024；nearest_returns最近range/tie；align_native_columns分箱/保留H行/无效过滤/重复最近/形状角度ValueError；ouster_native_frame yaw-only接受+tilted拒绝；H×1024×3输出）；predictor要求CUDA+BF16（否则RuntimeError）并加载HF `shenbax/learn-from-color` rev v1.0 TorchScript `learn-from-color.pt`；requirements torch2.10.0/transformers4.57.6/ouster-sdk1.0.1；Docker `ros:jazzy-ros-base`+CUDA12.8 wheel+`--gpus all`；新prompt下载SigLIP2 text encoder；无训练代码；`test_learn_from_color_contract.py` 通过并写 `cpu_check_output.txt`；无torch/CUDA/ROS/HF/CARLA运行。许可/边界：paper CC BY 4.0；**无根 LICENSE**，`assets/DINOv3-LICENSE.md` Meta DINOv3 License；HF权重/数据集未下载未核验；inference-only、感知-only、非planner/CARLA0.9.16闭环/S7 fixed-rig6V 1600×900+5radar/LiDAR/S5 work-zone/LEAD；canonical +25°至−25°/128×1024 grid/Ouster/ROS2焦点；**S7/S5 LiDAR 感知watchlist**（不改S7顺序/SafeDriveVLA fallback/S5教师路线；未实测）。

详见 `notes/ad_models/LEARN_FROM_COLOR_NOTE.md`。

## 7ht. 本轮新增：LiRA-Merge（AAAI 2027；LiDAR-RADAR 3D 检测在线 TTA/模型合并；repo 占位/paper-only）

`test_lira_merge_contract.py` 已运行通过（读 snapshot/论文/repo 占位元数据事实，CPU only，无 GPU/CARLA/K-RADAR/VoD/nuScenes/权重/数据）：

- **LiRA-Merge: Online Model Merging for Test-Time Modality Rebalancing in LiDAR-RADAR 3D Detection**（arXiv **2612.21097v1**，2026-12-13；21页 extended version with appendix；cs.CV主类/cs.LG；paper **arXiv nonexclusive-distrib 1.0** + **AAAI 2027 copyright notice**；**AAAI 2027 accepted**；作者 Wooseong Jeong*、Yuyeong Chae*、Kuk-Jin Yoon†；KAIST；官方 repo **`wooseong97/LiRA-Merge`** 经GitHub API核验：**无 LICENSE（null），仅 README.md（2545字节）+ docs/overview.png（469KB），无代码/权重/数据**，commit `08c5bdd6a1c9c6636f0445f8145f93d1370727db`，2026-12-08；README 称 AAAI 2027 accepted、"Code will be released"；arXiv badge 写 coming soon 与已存在 arXiv 不一致）：
  - **方法**：面向 **LiDAR-RADAR 3D 目标检测**的**在线 TTA/模型合并**感知鲁棒性方法（非planner/CARLA环境）：Stage1 从源检测器 θ0 构造 K=3 **modality-reliance experts**（Full、LiDAR-only、RADAR-only；短源侧微调冻结模态 encoder），task vectors τ_i=θ_i−θ0 编码不同 LiDAR-RADAR 依赖模式并限定在 **cross-modal interaction + detection-head layers**；Stage2 在线部署将参数更新限制在这些 task vectors 张成方向，**仅优化 merging weights**（熵最小化，target stream 无标签、先预测后更新、无replay），方向固定/编码器检测器冻结（仅合并系数）；轻量源训练 **Modality-availability Router (MRR)** 读4帧传感器窗口按可用传感器路由 BN 统计与系数初始化（Full/−L/−R）。评测 K-RADAR（35,000帧同步4D RADAR+LiDAR）、View of Delft（8,642帧）、nuScenes（1,000 scenes），BEVFusion/L4DR；离线合并基线 WA/Task Arithmetic/TIES/AdaMerging/DARE-TIES 与 online TTA Tent/CoTTA/MemCLR/DPO/Reg-TTA3D/CodeMerge/MOS。
  - **结果（论文，未实测）**：**Table 1 K-RADAR clear→adverse weather avg APBEV/AP3D**：源 BEVFusion 62.90/52.40；Tent 62.72/50.31；CodeMerge 63.68/36.17；**LiRA-Merge 70.19/55.92**（Overcast83.76/71.79、Fog82.21/59.26、Rain78.54/60.39、Sleet34.45/24.33、Light Snow79.37/69.66、Heavy Snow62.81/50.08），较最强 online APBEV +6.51（vs CodeMerge）、AP3D +5.61（vs Tent）；离线合并 TIES62.20/36.10、Task Arithmetic62.10/27.80、WA63.00/27.80、AdaMerging61.40/25.40、DARE-TIES61.90/27.70；CoTTA33.63/9.38、MemCLR9.28/2.81、DPO19.86/7.75、Reg-TTA3D42.95/20.46、MOS36.74/24.83。**Table 2 复合天气+完整模态丢失 avg**：源 −R64.02/53.75、−L**1.67/0.35**（缺 LiDAR 近崩溃）；LiRA **−R63.62/53.33、−L53.55/40.52**；CodeMerge −R64.80/51.22、−L51.22/33.32；Task Arithmetic −R65.05/50.53、−L50.53/30.42；缺 LiDAR 较 CodeMerge +2.33 APBEV/+7.20 AP3D，缺 RADAR 与源相当。**Table 3 效率**（full-sensor K-RADAR Fog stream 端到端）：**LiRA-Merge 372.00s** vs CoTTA739.97（最快 competing online）、DPO920.35、MemCLR965.88、MOS1038.12、CodeMerge1044.43、Tent1546.48、Reg-TTA3D3759.36；**1.99× speedup vs CoTTA**；单 RTX A6000/stream。**Table 4 消融**（avg adverse+missing）：Source32.84/27.05；Task Arithmetic57.79/42.09；Matched Expert55.15/43.14；Tent47.86/38.48；LiRA w/o router57.68/41.69；LiRA+encoders57.96/46.74；**LiRA-Merge58.59/46.93**（较 Matched Expert +3.79 AP3D、较 Task Arithmetic +4.84、较无 router +5.24）。VoD 缺模态全类/难度/条件最强；缺 LiDAR Car-Easy31.74/Pedestrian-Easy40.08 vs 最佳 offline16.70/20.00；nuScenes 附录 Table10；MRR 预定义边界零帧路由滞后；online adaptation 约4.0%在线时间。
  - **审计/边界**：官方 repo 占位仅 README+overview 图片、无 LICENSE/代码/权重/数据；snapshot 仅 4 元数据文件；`test_lira_merge_contract.py` 静态检查通过；无 K-RADAR/VoD/nuScenes/GPU/CARLA；局限：仅 LiDAR+RADAR 两模态，更多模态依赖配置/专家池增大（需 factorized/shared expert bases）；构建三专家需分别短源侧微调与存储；2D 相机模态/光照/镜头退化未涉及；感知-only非planner/动作/CARLA0.9.16闭环/S7 fixed-rig6V 6V+1LiDAR+5radar/S5 work-zone/LEAD；K-RADAR 4D RADAR+LiDAR 与 S7 配置不同；需源专家微调/检测器权重/GPU；**S7/S5 LiDAR-RADAR 感知鲁棒性/TTA watchlist**（不改S7顺序/SafeDriveVLA fallback/S5教师路线；未实测）。

详见 `notes/ad_models/LIRA_MERGE_NOTE.md`。

## 7hu. 本轮新增：R2V-LiDARGen（路侧→车辆生成式 LiDAR；project-page repo/paper-only）

`test_r2v_lidargen_contract.py` 已运行通过（读 snapshot/论文/元数据事实，CPU only，无 GPU/CARLA/A100/权重/数据）：

- **R2V-LiDARGen: Cross-Embodiment LiDAR Generation from Roadside Infrastructure to Vehicles**（arXiv **2612.14275v2**，v2 2026-12-10/v1 2026-12-09；9页/3表/5图；cs.CV；paper **arXiv nonexclusive-distrib 1.0** + PDF IEEE submission copyright-transfer notice；无venue/acceptance；Tsinghua：Runyi Huang、Yuheng Shi、Yichen Zhang、Miao Liu、Lei He*（通讯）、Keqiang Li；项目页 `https://runyih.github.io/r2v_lidargen/`；repo **`runyih/r2v_lidargen`** 经GitHub API核验为**静态项目网页仓库**，commit **`87cab8c5d2952d2303985d8ac28e92edbf845ed2`**，2026-12-10；**无 LICENSE（GitHub API null）**；仅 README/index.html/style.css/assets paper.pdf+images/videos，**无代码/权重/数据**；R2V-Dataset自采未发布）：
  - **方法**：**路侧基础设施→目标车辆视角的生成式 LiDAR 合成**（非planner/CARLA环境）：① **Geometry-aware pseudo-image projector**：跨多帧跟踪聚合前景（track-guided foreground densification）+将彩色路侧几何投影到目标车 camera view 形成 R2V pseudo-images；② **P2C-Adapter**：多尺度 residual encoder-decoder+view-conditioned modulation 将 R2V pseudo-image latents 对齐到 vehicle-side camera latent 域（image encoders 冻结）；③ **Vehicle-domain prior**：预训练 camera-conditioned ImageToLidar/Cosmos-Drive-Dreams 先在车辆相机+目标 Pandar64 LiDAR 对上微调捕获采样特性，再以对齐 R2V conditions 微调；range-map LiDAR tokenizer 微调；推理只需路侧观测+目标车变换。R2V-Dataset：自采城市交叉口 89 同步 clips，路侧 4 LiDAR+4 pinhole cameras（合并点云），车辆 Pandar64+7 surround cameras；60/15/14 train/val/test clips；20连续帧/段→**82/14/20 segments=1,640/280/400帧**；定量 held-out 400-frame test；指标 CD（6.5–90m）、JSD、MMD、range-map PSNR/SSIM、view-wise CD；4×NVIDIA A100 80GB，P2C lr1e-4/final generator lr1e-5。
  - **结果（论文，未实测）**：**Table I** R2V **CD1.7035/JSD0.0546/MMD2.4034e-5** vs RS2AD-LiDAR 1.7482/0.1430/3.1400e-4、adapted RangeLDM 2.4456/0.0627/3.0947e-5；CD 较 RS2AD-LiDAR **−2.56%**、较 RangeLDM **−30.34%**，三项最佳。**Table II view-wise CD**（FW/RL/RR 条件；FN/FL/FR/RN 其余）：R2V 1.7448/1.0199/1.0439/2.0675/2.0671/2.3795/1.0239；RS2AD 2.1273/1.2357/1.6869/2.8287/2.0004/1.9591/1.6629；RangeLDM 3.2422/2.0194/2.0937/2.8824/2.6371/3.0197/1.9540；R2V 在 FW/RL/RR/FN/RN 最佳，FL/FR 2.0671/2.3795 差于 RS2AD 2.0004/1.9591（条件FOV外几何指导有限）。**Table III 消融**（CD/PSNR/SSIM/JSD/MMD）：ID1 无密集前景 1.7935/11.3755/0.3979/0.0591/3.3936e-5（CD+5.28%）；ID2 无P2C 2.5489/11.1416/0.3945/0.0543/2.4553e-5（CD **+49.63%** 最大退化，JSD低0.55%不抵其余退化）；ID3 无prior init 2.4398/11.0381/0.3833/0.0572/2.4952e-5（CD **+43.22%**）；ID4 完整 **1.7035/11.4176/0.4004/0.0546/2.4034e-5**。下游：真实 vehicle-side LiDAR 训练的 PointPillars 直接用于生成 LiDAR（不在生成数据微调）交通参与者仍可检测（Fig.5 定性，**无定量 mAP/NDS**）。
  - **审计/边界**：项目页 repo 仅静态网站、无 LICENSE/代码/权重/数据；snapshot 仅 4 元数据文件；`test_r2v_lidargen_contract.py` 静态检查通过；无 GPU/CARLA/A100/数据；局限：仅 3 目标视角条件相机、FOV 非 360°，FOV 外动态参与者难恢复；R2V-Dataset 单交叉口/400帧测试；预训练 ImageToLidar/RangeLDM/RS2AD-LiDAR 上游条款独立；离线生成式 LiDAR 合成非 planner/策略/动作/CARLA0.9.16闭环/S7 fixed-rig6V 1600×900+5radar/LiDAR/S5 work-zone/LEAD；**S7/S5 LiDAR 数据生成/合成 watchlist**（不改S7顺序/SafeDriveVLA fallback/S5教师路线；未实测）。

详见 `notes/ad_models/R2V_LIDARGEN_NOTE.md`。

## 7hv. 本轮新增：SRCE（Measurement 在审 preprint；超稀疏 LiDAR 目标检测；paper-only）

`test_srce_contract.py` 已运行通过（读 snapshot/论文/元数据事实，CPU only，无 GPU/CARLA/nuScenes/Waymo/STF/权重/数据）：

- **SRCE: Sensor-Relative Context Encoding for Ultra-Sparse LiDAR Object Detection**（arXiv **2612.14576v1**，2026-12-09；36页/12表/7图；cs.CV；paper **arXiv nonexclusive-distrib 1.0**；preprint of manuscript under review at **Measurement**，无录用声明；Tsinghua：Xin Zhao、Kun Jiang、Mengmeng Yang、Diange Yang*（通讯）；**paper-only 无公开 repo/代码/权重/数据**，GitHub 标题检索 0；论文/abs 无代码 URL）：
  - **方法**：**单帧超稀疏 LiDAR 3D 目标检测**上下文编码（非planner/CARLA环境）：用**传感器原点**定义 inward/outward 方向+**邻近已观测表面**提供局部高度参考，编码 **local support、inward–outward distributions、relative height**（9 measurement descriptors）；轻量共享 encoder（9→64→128 MLP，**9,088 可训练参数**）；**conditional residual fusion** 用 measured-input encoder 响应减 zero-input 响应（最后线性层零初始化，初始残差0），由 range 与 cell-count 条件在 sparse feature diffusion 前注入检测特征；插入 FSHNet backbone 保留原检测器/检测 loss；无额外传感器/时序输入、无需 class label。
  - **协议/结果（论文，未实测）**：nuScenes 17,978/5,239/4,913 train/dev/eval frames，十类，40–50m 且 1–5 retained returns 目标，BEV crop |x|,|y|<51.2m；5 epochs/batch8/seed666/单帧；阈值 dev 按 0.25 FP/class/dev frame 校准（另 0.5/1/2.5/5）后冻结；**自定义 center-distance sparse AP**（匹配 0.5/1/2/4m，忽略 valid dense/out-of-scope 目标；区别于官方 nuScenes mAP/NDS 与 Waymo AP/APH）；主配置单 seed。Waymo 28,845/3,035/8,069 frames（2类 vehicle/pedestrian，converted LiDAR，effective train 28,426）与 STF 8,989/2,257/1,745 frames（car/pedestrian，camera-left FOV，effective train 7,707）分别训练评估。**Table 2 nuScenes 4,913 holdout**：**SRCE car TP841/FP0.2559、ped TP475/FP0.5184、十类 sparse mean AP8.0683%、total FP/frame2.8852** vs FSHNet car816/0.2748、ped428/0.5652、mean AP7.6607%、total FP2.4146；SAFDNet6.7597%/adapted DSVT3.0596%/CenterPoint2.5543%/VoxelNeXt2.4596%；car TP+3.06%、ped TP+10.98%，FP/frame 0.2748→0.2559、0.5652→0.5184，mean AP+0.4076pp。Caveat：ped sparse AP37.9301→40.0240%，car sparse AP28.6412→**28.5320%**（未随置信度范围提升）；total ten-class FP/frame2.4146→**2.8852**；五 dev FP 预算下 car/ped 检测增且实测 FP 更少（budget1.0 car TP1485→1609、ped637→676）；IoU0.7 40–50m car TP90→115（FP0.2738→0.2996）、ped11→22（FP0.6037→0.5671）；truck6→13、barrier0→17；稀疏 bus 两者漏检。**Table 5 参数匹配控制**：nuScenes ped 无 measured context466/0.5677/AP36.9411 vs SRCE475/0.5184/AP40.0240；car control917/0.2353/AP28.5065 vs SRCE841/0.2559/AP28.5320（car 增益部分来自参数化，ped 更直接支持 measured context）。**Table 7 跨数据集**：STF car FSHNet21/0.2573/AP10.5408→SRCE23/0.2521/6.8393，ped8/0.2355/19.5366→8/0.2441/20.3496；Waymo car57/0.2928/0.0000→73/0.3118/0.0290，ped31/0.1951/0.3910→36/0.1918/0.6721；IoU0.7 Waymo 两类 1–5-return 目标检测0；STF 天气子组极小（light fog+snow ped1v3；snow-only退化；rain仅4 sparse vehicles/3 pedestrians）。
  - **审计/边界**：paper-only 无代码/权重/数据（snapshot 仅4元数据文件；`test_srce_contract.py` 静态检查通过）；成本/局限：+9,088 params 且运行时开销（附录 forward-time；total params 13,053,550）；主十类配置单 seed、5-epoch 单帧预算、自定义 sparse AP 非官方 mAP/NDS、跨数据集稀疏子集小、无下游规划/车辆响应评估、天气/遮挡下 context 可能不可靠；感知-only 非 planner/动作/CARLA0.9.16闭环/S7 fixed-rig6V 1600×900+1LiDAR+5radar/S5 work-zone/LEAD；无 6×2 waypoint；**S7/S5 远距离稀疏 LiDAR 感知 watchlist**（不改S7顺序/SafeDriveVLA fallback/S5教师路线；未实测）。

详见 `notes/ad_models/SRCE_NOTE.md`。

## 7hw. 本轮新增：Personalizable Supervisory Gaze DMS（LKA 监督注视偏差检测；paper-only human-factors）

`test_dms_gaze_contract.py` 已运行通过（读 snapshot/论文/元数据事实，CPU only，无 GPU/CARLA/模拟器/权重/数据）：

- **Intelligent Driver Monitoring During Automation Supervision: Driver-Specific Gaze Modeling and Probabilistic Deviation Detection**（arXiv **2612.20986v1**，2026-12-13；12页/6图/6表；cs.HC主类/cs.RO；paper **arXiv nonexclusive-distrib 1.0** + PDF IEEE submission copyright-transfer notice；PDF 称 submitted to IEEE for possible publication，无 venue/acceptance；UT Austin：Jaeyoon Kim、Junmin Wang（Walker Department of Mechanical Engineering；部分 U.S. DOE EcoCAR Program 支持）；**paper-only 无公开 repo/代码/权重/数据**，GitHub 标题检索 0；无代码/数据 URL；12 驾驶员模拟器注视数据未发布）：
  - **方法**：车辆车道保持自动化（LKA）中人类监督注视的**个性化不确定性感知偏差检测**（human-automation safety monitor；非 planner/CARLA 环境）：5 个道路坐标注视指标（Table I：CCF Centerline Crossing Frequency、MSR Maximum Scanning Range、ORR Off-Road Ratio、COV Centerline Offset Variability、DSE Dynamic Scanning Energy）；问卷偏相关+FDR 为每驾驶员选指标/权重构成 **observed gaze model g_n(r,v)**；物理启发 **contextualized nominal baseline f_n(r,v)**（曲率半径 r+车速 v：α_n/r + β_n(v−v_th)^2/(r·tanh(k(v−v_th))) + γ_n(v−v_th) + δ_n）；bootstrap ensembles 估计预测均值/方差并传播到 observed–nominal 偏差 d_n(s)=g'_n(s)−f_n(s)，相对 nominal baseline 归一化；计算 positive/nominal/negative 区域概率，加入上下文先验（β_pos=β_neg=log(0.10/0.80)、λ_pos=λ_neg=0.80），概率比证据累积（L_E=10m、Δs_ref=1m），方向阈值 H_pos=17/H_neg=25、边界因子 ρ_pos=0.3/ρ_neg=0.4、L_cont=10m/L_acc=15m/L_roll=30m，持续方向报警判定偏差。
  - **实验/结果（论文，未实测）**：固定基座驾驶模拟器 **12 名持照驾驶员** LKA：nominal 场景（无外因触发；40/50/60/70 kph，**55 kph 留出估计**）、cyclist 场景（最缓弯道路侧自行车接近，40/55 kph）、secondary-task 场景（随机平板 Stroop/颜色记忆，40/55 kph）；平板直接交互时段剔除；基线 normalized-residual、RBF-SVM(C=1)、Isolation Forest(α=0.05)；Table V(A) matched/(B) 共同 55 kph；Table VI 消融。指标选择逐驾驶员不同：COV 8/12、CCF/MSR/ORR 各 5/12、DSE 3/12；Effort 11/12、Physical/Frustration 各 8/12；nominal gaze vs 问卷 PC1 平均 **R²0.8000**（0.688–0.887，11/12>0.75）、RMSE0.951、MAE0.765；留出 55 kph agreement rate/mean margin：直道 **0.976±0.057/0.114±0.157**、r=30 0.992±0.029/0.489±0.163、r=20 0.870±0.109/0.657±0.176、r=10 0.733±0.125/0.875±0.344。总体检测：**24/24 cyclist + 24/24 secondary-task** 事件全部响应；正常单元 FP **3/84（3.6%）**；AUX 预防性干预 **13/14（92.9%）**（2 nominal FP+1 aux miss 来自 Participant1 低频/无 ADAS，1 FP Participant4 低频/低 ADAS）。**Table V(A)**：vs normalized-residual normal FP **1/53 vs 18/53**、cyclist24/24 vs20/24、secondary24/24 vs6/24、AUX10/11 vs8/11；vs RBF-SVM **2/53 vs 24/53**、12/12 vs11/12、12/12 vs10/12、10/11 vs6/11；vs IF cyclist24/24 vs18/24、secondary24/24 vs15/24。**Table V(B) 55 kph**：Proposed 3/27、12/12、12/12；Residual+persistence 12/27、9/12、3/12；RBF-SVM 17/27、11/12、10/12；IF 13/27、10/12、8/12。**Table VI 消融**：Proposed 3/84、24/24、24/24、13/14；无 context f_n 8/84、9/24、4/24、10/14；无 evidence accumulation 5/84、8/24、3/24、7/14；fixed uncertainty 15/84、16/24、15/24、9/14；context-independent prior 3/84、22/24、24/24、12/14。
  - **审计/边界**：paper-only 无代码/权重/数据（GitHub 检索 0；无代码/数据 URL；snapshot 仅 4 元数据文件）；无代码/数据许可；`test_dms_gaze_contract.py` 静态检查通过；无 GPU/CARLA/模拟器数据；局限：仅固定基座模拟器；场景/上下文有限；模型/标定未考虑天气/路面摩擦/交通密度；12 驾驶员数据未发布；human-factors/DMS 安全监视方法非 planner/动作/CARLA0.9.16闭环/S7 fixed-rig6V/S5 work-zone/LEAD；无 6×2 waypoint；**S7/S5 human-automation 安全/驾驶员监督 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线；未实测）。

详见 `notes/ad_models/DMS_GAZE_NOTE.md`。

## 7hx. 本轮新增：AD as Physical AI Coach（IEEE SMC 2026；N=8 human-subject 试点；paper-only human-factors）

`test_ad_coach_contract.py` 已运行通过（读 snapshot/论文/元数据事实，CPU only，无 GPU/CARLA/车辆/权重/数据）：

- **Autonomous Driving as Physical AI Coach for High-Performance Driving**（arXiv **2612.14212v1**，2026-12-09；7页/10图/2表；cs.HC主类/cs.RO；paper **arXiv nonexclusive-distrib 1.0** + ©2026 IEEE personal-use notice；**Published in 2026 IEEE International Conference on Systems, Man, and Cybernetics (SMC 2026)**，accepted manuscript，DOI **10.1109/SMC63593.2026.11788824**；Toyota Research Institute：Makoto Suminaka§、Hiroshi Yasuda§（共同一作）、Jonathan Y. Goh、Michael Thompson、John Subosits；**paper-only 无公开 repo/代码/权重/数据**，GitHub 标题检索 0；无代码/数据 URL；human-subject/车辆数据未发布）：
  - **方法**：AD 系统作为具身教学代理（physical AI coach）的人类受试试点（human-factors/驾驶技能学习；非 AD 规划器/CARLA 环境）：改装自动驾驶 Toyota GR Yaris（200Hz OxTS RT3003 RTK-GPS/IMU；Intel Xeon E-2278GE RAVE ATC8110-F 运行 nonlinear MPC；dSPACE MicroAutoBox II；single-track Fiala Brush 轮胎模型近摩擦极限；离线时间最优轨迹 **26.8s** benchmark）；Fuji Speedway skidpad 封闭赛道 3 段（S1 0–165m 直道+收缩半径弯、S2 165–330m 高速扫弯、S3 330–494m 低速紧弯）；**N=8（4/组）** 汽车行业男性中等驾驶技能（非职业赛车）；被试间：Target 驾驶座 10 分钟 AD ride-along（5 圈+休息+5 圈）vs Control 同长度 AD 视频；流程：10 分钟熟悉、初始正/反向各 5 圈、观察学习、立即评估 5 圈、≥30 分钟休息、保留 5 圈+反向迁移 5 圈、NASA-TLX/Acceptance Scale；仅描述性均值/SD，**不做推断统计**。
  - **结果（论文，未实测；描述趋势不作显著性声明）**：Gap Closing Rate 立即评估 Target **11.95%±12.94** vs Control3.27%±20.25；保留 Target **16.43%±19.70** vs Control8.21%±23.21；反向迁移 Target **20.79%±15.50** vs Control12.98%±19.09。S1 平均速度增幅 Target+0.32±0.60 vs Control+0.26±0.38；S1 峰值横向加速度 Target+0.42±0.67 vs Control+0.06±0.30；S2/S3 无有意义差异。轨迹 G-weighted RMSE vs 初始（探索）评估 Target1.61±0.35 vs Control0.86±0.11、保留1.88±0.39 vs0.90±0.20；vs AD 参考收敛评估 Target1.71±0.17 vs Control2.04±0.15、保留2.06±0.45 vs2.10±0.34（临时适应非内化）；制动 Target 高强度尖峰近 AD（300/400m）vs Control 宽峰低峰。NASA-TLX 总体负荷 Target12.71±2.07 vs Control9.79±3.03；Physical Demand17.25±1.71 vs5.00±8.00；Mental13.75±4.57 vs16.50±3.11；Temporal12.00±5.16 vs7.50±5.26；Performance9.25±6.34 vs9.00±3.37；Effort16.50±2.65 vs15.00±2.58；Frustration7.50±3.00 vs5.75±2.99；Acceptance Satisfaction Target1.44±0.52 vs Control0.44±0.43、Usefulness1.35±0.55 vs1.25±0.30。开放式主题：G 力/身体负荷信息反馈、理想赛车线、稳定可重复 AD 演示、驾驶座视角/光流。
  - **审计/边界**：paper-only 无代码/权重/数据（GitHub 检索 0；无代码/数据 URL；snapshot 仅 4 元数据文件）；无代码/数据许可；`test_ad_coach_contract.py` 静态检查通过；无 GPU/CARLA/车辆数据；局限：N=8 试点不做统计推断/不声称显著；全男性中等技能行业被试；保留仅约 30 分钟非数天/月；单封闭赛道/高性能手动驾驶教育语境；human-factors/AD 教学试点非 AD 模型/规划器/动作/CARLA0.9.16闭环/S7 fixed-rig6V/S5 work-zone/LEAD；无 6×2 waypoint；**S7/S5 human-factors/AD-as-teaching-agent watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线；未实测）。

详见 `notes/ad_models/AD_COACH_NOTE.md`。

## 7hy. 本轮新增：Remote Support Taxonomy（乘用车队远程支持功能分类法；paper-only human-factors/法规）

`test_remote_support_taxonomy_contract.py` 已运行通过（读 snapshot/论文/元数据事实，CPU only，无 GPU/CARLA/权重/数据）：

- **A Taxonomy of Remote Support Functions for Passenger Road Vehicle Fleets**（arXiv **2612.13616v1**，2026-12-08；21页/9表/3图；cs.HC主类/cs.CY/cs.RO；paper **arXiv nonexclusive-distrib 1.0**；无 venue/acceptance；补充工作簿 `Supplementary_material.xlsx` 为 arXiv ancillary file 未下载；作者 Trusna Meher*、Soyeon Kim、Mariat James Elizebeth、Siddartha Khastgir、Paul Jennings；Warwick Manufacturing Group (WMG), University of Warwick；**paper-only 无公开 repo/代码/权重**，GitHub 标题检索 0；无代码 URL）：
  - **方法**：**商用乘用车队远程人类支持功能定性分类法**（human-factors/安全法规；非驾驶模型/规划器/CARLA环境）：对每个远程人类被启用的记录情境问三个预先固定的问题——**Axis1 behavioural rule（agent 做什么）**、**Axis2 neighbourhood（行为作用于谁/什么）**、**Axis3 interaction protocol（通过什么方式到达）**；采用 UAV 任务层级/ABM 结构描述替换（Nehme et al.，未建 ABM）。应用于 **38 情境清单**（**37 in scope**：通过远程感知支持商用乘用车队运行的人类 agent；1 按 scoping rule 排除）；证据库 **22 个 primary sources** 四类（标准/最佳实践 SAE J3016、ISO 22737、ISO 7856、AVSC-I-01-2024、BSI Flex 1886；法规 Germany StVFernLV、Japan Road Traffic Act、China、UK、California DMV 等；运营商披露 Waymo/Zoox/Cruise/Vay 等；学术 TRL PPR1012、Parr2024、Wolf2025 等），对照 AVSC-I-04-2023 七项远程支持功能（Table 1）显示命名/边界不一致与缺口。
  - **结果（定性 taxonomy，无定量实验，未实测）**：**五类 M Monitoring / A Advisory / C Coordination / F Fleet Management / D Remote Driving**；sub-classes 由声明原则形成（Table 4；F flat；D 含1个 speculative shared partial control of driving task）；**七条 boundary rules**（Table 5）；**十一条关系交互层**（Table 6：9 work/authority transfers + co-activation + learning；文中5/11独立佐证）；预先声明命名规则的成对命名法；显式 scoping/distinctness/falsification 规则使分类可审计/可扩展。**Table 7 分布（37 in scope）**：M5（4 validated+1 extrapolated）、A11（7+4）、C8（7+1）、F6（4+2）、D6（4+1+1 speculative）、并发 C&F1；合计 **27 validated / 9 extrapolated / 1 speculative**；Monitoring/Coordination 佐证最好，A/F/D 最少（D 四个 Senate-corpus 运营商不做，Vay 为主模式）。**Table 9 应用**：ATC 式 licence with ratings（M监视警觉/阈值/调参与上报；A退化传感器解释/权限边界/建议vs授权；C乘客/其他道路使用者/警察沟通/安全舒适；F服务状态记录/部署前提/软件部署回滚/禁用；D StVFernLV驾驶任务/比例/速度/延迟条件，endorsements full/partial/bounded）；培训课程/记录schema/实证报告约定；link budgets 仅 StVFernLV 对 Class D 设数值延迟上限，ISO 7856 通信性能仅低速。**六项局限**：抽样框架38非穷尽/A/F/D最少；分析者知AVSC框架；falsification未执行；五类依赖两项scope决定（排除workforce supervision与regulatory reporting，改线加第六类）；运营商实践仅公开披露/计划/协议未直接观察；截止日期法规仍在变化（StVFernLV2025-12生效、California2026-04修订、GTR2026-06通过）。未来：held-out评分者inter-rater/comprehensibility研究/与Table1方案共同能力问题比较/扩展其他运输域/机器可读ontology。
  - **审计/边界**：paper-only 无代码/权重/数据（GitHub 检索 0；无代码 URL；snapshot 仅 4 元数据文件）；无代码/数据许可；补充工作簿 ancillary 未下载；`test_remote_support_taxonomy_contract.py` 静态检查通过；无 GPU/CARLA；定性 human-factors/远程支持安全法规 taxonomy 非 onboard planner/动作/CARLA0.9.16闭环/S7 fixed-rig6V/S5 work-zone/LEAD；无 6×2 waypoint；**S7/S5 human-factors/远程支持安全与法规 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线；未实测）。

详见 `notes/ad_models/REMOTE_SUPPORT_TAXONOMY_NOTE.md`。

## 7hz. 本轮新增：BR-RoadDefects-GoPro / 自动道路状况评分（动作相机路面数据集+DNIT ICM；代码级/CPU 检查；MIT code / CC BY 4.0 dataset）

`test_br_roaddefects_gopro_contract.py` 已运行通过（读 snapshot/论文/代码事实 + 38 Python AST + 8 YAML 解析 + 纯 Python ICM 合约测试，CPU only，无 GPU/CARLA/数据集/权重）：

- **How Much Annotation Does Automatic Road Condition Scoring Need? A Compact Action-Camera Dataset and Kilometer-Level Validation of the Brazilian Maintenance Condition Index**（arXiv **2612.18544v1**，2026-12-11；17页/4图/4表；cs.CV；paper **arXiv nonexclusive-distrib 1.0**；PDF 称 Submitted December 13, 2026 to Transportation Research Record，无录用声明；作者 Régis Désiré Philippe De Bel、Paulo Eduardo Palma Baptista、Rheno Batista Tormin Filho、Kethelen Amanda da Silva dos Santos、Victor Israel Anchieta de Medeiros、Mateus Reis Santos、Josiel Loureiro de Moraes、Ruan Louzada Saturnino da Silva、Steferson Ryan Venâncio Barbosa Ferreira（Concessionária Nova Rota do Oeste）、Raoni Florentino da Silva Teixeira*（UFMT）；公开 repo **`raoni-teixeira/br-roaddefects-gopro` commit `f0097dae34338f5edf4d3406ece3474948e09c7f`**，2026-12-14，**MIT LICENSE**；数据集 **BR-RoadDefects-GoPro** Zenodo record24990106 **CC BY 4.0 未下载**；模型权重未包含）：
  - **方法/数据**：**动作相机路面病害检测/裂缝分割→巴西 DNIT 公路养护状况指数（ICM/IP）公里级评分**（道路基础设施感知；非AD规划器/CARLA环境）：GoPro Hero13 Black 1920×1080/240fps/Linear lens/关闭horizon lock与stabilization/1/1440s，引擎盖安装约1.22m高/下倾22°，日间干燥60–80km/h/车距≥10m，GPS每5m抽帧；CVAT 7名受训实习生标注+工程师复核（18,631未复核帧丢弃；3,514重复帧保留一次）。**Table1 Compact dataset（按recording 75/10/15）**：Detection train34,316图/135 recordings/2,053 potholes/25,955 patches/14,003 negatives；val4,529/29/274/2,060/2,866；test6,907/24/411/4,132/3,213；Crack seg train11,306/85/11,530 polygons/5,411 negatives；val2,348/22/2,809/1,001；test1,824/12/2,325/541；嵌套子集500/1,000/2,000/4,000/8,000；公开释放8,000训练子集+val+test（Zenodo CC BY4.0，其余不公开）。流程：**YOLO26s+YOLO26m+RF-DETR Medium** 集成+水平翻转TTA+WBF（IoU0.55等权，阈值/融合validation选）；**YOLO26m-seg** 裂缝分割2,000图；平面路面 **counting band** y−y_h=k/Z（相邻帧同物体底边对估计每recording y_h/k；近行0.92h到远行超出d=5m条带；梯形lane mask；底边落带计数；裂缝面积按像素道路面积权重Z³；validation阈值；模型裂缝面积<1.65%/km置零；两帧confirmation考虑未采用；最终lane mask查看测试错误后向中心线收窄作 **post hoc** 并并列报告原mask/confirmation变体）。ICM DNIT Resolution6/2025-DIR：**ICM=0.70·IP+0.30·IC**；**IP=50·P(panelas)+30·P(remendos)+20·P(trincamento)**；IC=30·P(roçada)+20·P(drenagem)+25·P(sinal.vertical)+25·P(sinal.horizontal)；level bom0/regular0.25/ruim0.5/pessimo1（roçada无regular）；分类上限30 Bom/50 Regular/70 Ruim/∞ Péssimo。公里级测试：BR-364/MT km503–541双向10未参与训练/调参recordings，10,206帧每5m（200 frames/km），移除5近重复km，留1 recording5km开发counting rules，余 **41 held-out km/9 recordings** 测试（31 good/9 fair/1 poor；8 pothole，4.4 patch/km，1.8%裂缝面积）；人工同帧参考；MAE/bias/Pearson/class agreement/weighted Cohen kappa；bootstrap2,000按recording重采。
  - **结果（论文，未实测）**：**Table2 学习曲线** Detection mAP50 0.468@500→**0.651@8,000**→0.645@34,316；3-seed均值8,000 **0.642**（0.631–0.651）vs34,316 **0.651**（0.645–0.656）；预规规则选 **N=8,000**（~1/4图）；pothole仍升、patch均值降0.696→0.671；crack mask AP50 **0.340@500→0.496@2,000**→~0.50@4k/8k→0.472@11,306，box AP50升至0.611。**Table3 集成（8,000）**：YOLO26m最佳单模型 **0.637**（pothole0.598/patch0.676）；三模型0.665；**+flip TTA 0.678**（0.622/0.734）；较最佳单模型 **+0.043 mAP50**（bootstrap95%CI **+0.023 to +0.072**）。**Table4 公里级41km最终规则**：IP与人工差 **平均6.6分（95%CI 4.0–9.4）**；状况类别一致 **88%**（weighted kappa **0.75**，post hoc修正后）；pothole/km系统 **0.32 vs 0.17**（原0.34/0.20）、patch/km **4.88 vs 4.00**（原7.37/4.44）、裂缝面积 **2.07% vs 1.63%**（原2.40/1.80）；裂缝面积r=0.97；相同检测mask/confirmation规则下类别一致68–88%；1对象/km可改patch等级/IP7.5分。**运行/跨相机**：RTX5000 Ada laptop约 **146ms/frame**（YOLO26 34ms×2含flip+RF-DETR55ms+crack23ms；1,500测试帧不含加载）；200 frames/km≈**29s/km≈120km/h计算**（快于60–80km/h拍摄）；单YOLO26m+flip+crack≈57ms/frame。跨相机DNIT视频库（854×480，14标注pothole）pothole AP50 **0.002/0.008**，提高输入分辨率无帮助——相机/安装特定。300帧重标注F1 pothole0.66/patch0.70、frame kappa0.71/0.67；集成0.69/0.70接近人类一致（paired bootstrap +0.02[−0.04,0.07]/0.00[−0.07,0.06]）。局限：单一特许路网/州/相机安装、多为良好路况少pothole、跨路/机构迁移未测；<8,000每尺寸一run/8,000与34,316三seed/固定训练预算；post hoc lane mask；参考同帧人工标注非独立现场调查；IC未评估；counting band假设平路/固定相机；只公开8,000训练子集。
  - **审计/CPU检查**：repo commit f0097da（MIT；snapshot `code/` 全量50文件/0.17MB）；**38 Python/3,525行 AST通过**；**8 YAML配置解析通过**；纯Python `tests/test_index.py` **4/4通过**（BR365 IP20/IC50/ICM29 Bom非partial；Table1A阈值边界；roçada regular ValueError；无IC partial IP100/IC None/ICM70/parcial true/condicao_IP Péssimo）；requirements pin ultralytics8.4.166/rfdetr1.11.0等未安装；README/requirements/config核对；`test_br_roaddefects_gopro_contract.py` 通过并写 `cpu_check_output.txt`；数据集Zenodo CC BY4.0与模型权重未下载；无torch/ultralytics/rfdetr/GPU/CARLA运行。许可/边界：paper arXiv nonexclusive-distrib 1.0；**代码 MIT**；**数据集 Zenodo record24990106 CC BY4.0**未下载；模型权重未包含；上游YOLO/RF-DETR/Ultralytics条款独立未核验；道路/路面动作相机巡检感知与ICM评分非AD规划器/动作/CARLA0.9.16闭环/S7 fixed-rig6V/S5 work-zone/LEAD；无6×2 waypoint；**S7/S5 道路基础设施/动作相机感知与数据集 watchlist**（不改S7顺序/SafeDriveVLA fallback/S5教师路线；未实测）。

详见 `notes/ad_models/BR_ROADDEFECTS_GOPRO_NOTE.md`。

## 7ia. 本轮新增：M2Gaze（座舱+道路 10 视角多乘员 3D 注视目标估计；代码级/CPU benchmark archive 检查；无根 LICENSE，数据集 CC BY-NC 4.0 未下载）

`test_m2gaze_contract.py` 已运行通过（读 snapshot/论文/项目页/代码事实 + 51 Python AST + gzip benchmark archive + 纯 numpy metrics 合约测试，CPU only，无 GPU/CARLA/数据集/权重）：

- **M2Gaze: Multi-Occupant 3D Gaze Target Estimation Across Cabin and Road Views**（arXiv **2612.20092v1**，2026-12-12；cs.CV；paper **arXiv nonexclusive-distrib 1.0**；abs 无 venue/acceptance；PDF 约25MB 未完整抓取/未全文审计；项目页 `https://zixin-ma.github.io/M2Gaze/`；Beijing Jiaotong University）
  - **方法/数据**：**座舱+道路 10 同步视角（4 座舱+6 外部/道路）多乘员 3D 注视目标估计合成数据集与基准**（车内 human-factors/DMS 感知；非AD规划器/CARLA环境）：每乘员直接记录 gaze 方向、3D 目标位置及对应 2D 投影；**19,800 gaze events、24 occupant identities、11 target categories、60 runs/3 groups**；**identity-disjoint 3 折**（每折 16 训练身份、8 留出身份 6,600 events 测试；group_01/02/03 seeds17/18/19）；联合评估 **2D projection**（relative 2D error、IFR）与 **3D localization**（relative 3D error、OR、gaze angle）。**M2GTE 参考基线**：同步 RGB+标定→person/scene 模块表面候选→学习 selector 融合候选几何+可见视角外观→投影回各相机；guide AdamW batch64 lr3e-4 wd0.01 cosine clip1.0 epoch30；CUDA12.8+C++17+Conda，torch>=2.5（guide torch2.10/torchvision0.25 cu128）/numpy>=1.26,<3/scipy>=1.13/opencv-python-headless>=4.10/PyYAML>=6/filelock>=3.13，5 冻结上游 backbones（UniGaze H/14 Joint、MoGe-3 ViT-L、DINOv3 ViT-S/16、SAM2.1 Hiera Tiny、Kornia LoFTR）+ face-alignment S3FD/FAN。
  - **结果（论文/项目页，未实测）**：**Table 1（3 identity-disjoint folds 合并 held-out identities）M2GTE Rel2D mean0.061/median0.040、IFR95.1%、Rel3D mean0.837/median0.197、OR99.9%、gaze angle mean6.148°/median3.654°**；MVGT0.064/0.037、Rel3D1.116/0.435、angle7.632/3.749；Oracle0.046/0.026、Rel3D0.120/0.064、angle4.729/2.347；M2GTE 2D 误差与 MVGT 相近但 median relative 3D error 低 **54.7%**；其他基线 GazeTR0.252/0.257 IFR25.8% Rel3D1.038/0.961 angle24.003/21.054、GaT0.184/0.155 51.4% 2.133/0.805 14.915/12.798、3DGazeNet0.206/0.182 53.1% 1.205/0.863 14.803/12.807、UG-X0.264/0.257 43.4% 0.982/0.921、UG-J0.186/0.164 64.4% 1.182/0.787、UG-J+MinAng0.191/0.164 77.9% 1.590/0.795。**Table 4 3D 监督（3 seeds）** mean relative 3D error：single-view 2D **1.869** vs multi-view 2D **1.620** vs direct 3D **0.957**（direct 3D 较 multi-view 2D 降 **40.9%**）。真实场景：MVGT mean normalized 2D error **0.162** vs MVGT-C **0.180**；Look Both Ways (LBW) 用 M2Gaze driver examples 微调 mean relative 2D error **−23.4%**。
  - **审计/CPU检查**：repo `Zixin-Ma/M2Gaze` commit `e13cc1a72bdec229ab3cc3a9f9d3ba401c7998c0`（2026-12-15；GitHub API license null）；snapshot `code/` **70 文件/1.67MB**（全量 78 文件排除 8 张 webp 图）；**51 Python/8,426 行 AST 通过**；requirements/README/guides 核对；**无根 LICENSE**，README dataset badge **CC BY-NC 4.0** + ModelScope 访问 + TODO 发布三折 M2GTE checkpoints；gzip archive **cameras.json.gz 19,800 keys（19,797 truthy）、predictions.json.gz 19,785 子集**，每组 cameras 6,600、saved **6,595/6,596/6,594**；纯 numpy `benchmark/metrics.py` vector/distribution/score_view 基本用例通过；torch 未安装故 repo torch unittest 未跑；snapshot 无 .pt/.pth/.safetensors；无数据集图像/backbones/checkpoints/GPU/CARLA；guide 说明原 candidate/feature 文件不可得 full RGB training/eval 未验证，saved predictions 已对 Table1 验证（`evaluate.py --replay`）；`test_m2gaze_contract.py` 通过并写 `cpu_check_output.txt`；无 torch/CUDA/GPU/CARLA 运行。
  - **许可/边界**：paper arXiv nonexclusive-distrib 1.0；**repo 无根 LICENSE**；README 数据集徽章 **CC BY-NC 4.0（非商业）**，ModelScope `McCarthy/M2Gaze` 申请访问未下载；5 冻结上游 backbone 与 M2GTE checkpoints 未下载/未发布；上游 UniGaze/MoGe/DINOv3/SAM2/Kornia LoFTR/face-alignment 条款独立未核验；合成 cabin+road 10 视角多乘员 gaze 数据集/基准非 AD 规划器/动作/CARLA0.9.16 闭环/S7 fixed-rig6V/S5 work-zone/LEAD；无 6×2 waypoint；需 CUDA GPU+C++17+torch2.10 管线；**S7/S5 车内 human-factors/多乘员 3D 注视基准与数据集 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线；未实测）。

详见 `notes/ad_models/M2GAZE_NOTE.md`。

## 7ib. 本轮新增：Tartan*（109 小时手持多模态感知数据集 raw mmWave radar/thermal/event；CC BY 4.0；paper/project-page，链接 repo 404；多模态感知数据 scaling watchlist）

`test_tartanstar_contract.py` 已运行通过（读 snapshot/论文/项目页/元数据事实，CPU only，无 GPU/CARLA/数据集/权重）：

- **Tartan*: Scaling Multimodal Perception with 100h of Radar, Thermal, and Event Data**（arXiv **2612.14077v1**，2026-12-08；**28 页/12 表/22 图**；cs.CV 主类/cs.RO；paper **CC BY 4.0**；abs 无 venue/acceptance；项目页 `https://tartanstar.github.io/`；CMU/KAIST/GIST/FieldAI/Bosch Research）
  - **数据/传感器**：**109 小时手持多模态感知数据集与基准**（非AD规划器/CARLA环境）：ZED X 双目 RGB；OSDome-128 128 线 dome LiDAR（10Hz 高垂直 FOV）；TI AWR1843AOPEVM 77GHz mmWave 雷达原始时域 I/Q + **continuous-chirp 调制 1600Hz 3TX×4RX**（DCA1000EVM，512 samples/chirp）；双目 FLIR Boson+ 热成像 640×512 95°×74° 30Hz；双目 Prophesee EVK4 HD 事件 1280×720 83°×49° 24MEv/s 平均/325MEv/s 峰值；MicroStrain GQ7 GNSS/INS/IMU 100Hz；Jetson Orin 背包；三相机模态共用 12cm 基线双目；硬件时间同步（PTP/PPS/触发）；精确跨模态标定；**22 操作员约 9 个月**；**train 84.4h（77.5%）/test 21.3h（19.6%）**；环境 **indoor 22.7% / outdoor 42.8% / night 19.6% / off-road 15.0%**；地理划分 train/test；规模为最大既有 raw radar time-signal/stereo thermal/stereo event 数据集的 **3.8×/23.1×/1.8×**（训练集 3.8×/4.8×/5× GRT/AnyThermal/GEP 原始训练数据）；SLAM 参考轨迹中位 **ATE RMSE 5.8cm**、旋转 **0.51°**（地图 5.8/5.6cm；轨迹达 **4.8km**）；Fast-FoundationStereo 深度、VidEoMT/VIPSeg 124 类映射全景分割、人体姿态伪标签、经典雷达点云、部分序列地面激光扫描；人脸/车牌匿名化。
  - **结果（论文，未实测）**：**41 条 test traces 多模态里程计**（RTE/ATE/success across environments/sensor combos；双目事件少丢跟踪但精度较低、事件+RGB 更易丢、雷达-惯性较不一致；附录 Table10 每环境数值）；**dense perception 数据 scaling**：幂律 **L∝D^(−α)，0.08≤α<0.16**；2%→100% 训练数据显著提升尤其 **radar**（较少利用 RGB 预训练模型）；低光 RGB/事件深度退化而 **radar/thermal 稳健**；雷达时间孔径/Doppler 分辨率约 **80ms（128 chirp cycles）** 饱和。局限：宽角短距配置，**不适用于长距/规划设置与恶劣天气（rain/snow/heavy fog）**；低分辨率单芯片 TI AWR1843AOP 雷达；手持平台非车载/无人机。
  - **审计/边界**：项目页 `https://tartanstar.github.io/` 可访问，但链接 GitHub **`RadarML/tartanstar` 经 GitHub API HTTP 404 Not Found / 仓库检索 0**（2026-12-16）；论文脚注称 dataset **CC-BY 4.0**、SDK **MIT**，但代码/SDK 未取得；数据集页 `https://radarml.github.io/tartanstar/dataset/` 未下载；无代码可 AST/运行；snapshot 仅 4 元数据文件；`test_tartanstar_contract.py` 静态检查通过；无 GPU/CARLA/数据；上游 GRT/AnyThermal/GEP/VidEoMT/VIPSeg/Fast-FoundationStereo 条款独立未核验；手持短距多模态感知数据集/scaling 基准非 AD planner/动作/CARLA0.9.16 闭环/S7 fixed-rig6V/S5 work-zone/LEAD；无 6×2 waypoint；无本地训练/推理/延迟测量；**S7/S5 多模态感知数据 scaling watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线；未实测）。

详见 `notes/ad_models/TARTANSTAR_NOTE.md`。

## 7ic. 本轮新增：EventPilot（事件相机动态驾驶推理/规划 1.76M QA 基准 + EventPilot-VLM；代码级/CPU scoring 检查；Apache-2.0 code，数据集 CC BY-NC-SA 4.0 ~1.8TB 未下载，checkpoints 未下载）

`test_eventpilot_contract.py` 已运行通过（读 snapshot/论文/项目页/代码事实 + 39 Python AST + 3 YAML + 6 JSON + 纯 Python scoring 合约测试，CPU only，无 GPU/CARLA/数据集/权重）：

- **EventPilot: Event Cameras for Dynamic Driving Reasoning and Planning**（arXiv **2612.13599v1**，2026-12-08；cs.CV；40 页/21 图/24 表；paper **arXiv nonexclusive-distrib 1.0**；abs 无 venue/acceptance；项目页 `https://eventpilot-drive.github.io/`；NUS/IPAL CNRS IRL2955/CNRS@CREATE/ETIS UMR8051 CY Cergy Paris/ENSEA/CNRS）
  - **基准/模型**：**1,763,327 QA**（1,474,822 train/288,505 test）、**21 题型/6 驾驶闭环族**（2D Object Motion；3D Object State；Ego Motion & Interaction；Traffic Events；Ego Planning；Hard-to-See Targets）、**8 数据集**（真实 DSEC/DSEC-3DOD、M3ED、PEOD、DDD20、EvTTC、CoSEC；v2e 模拟 nuScenes、Argoverse 2），答案由物理/几何真值计算（3D 框/轨迹/ego pose/HD map/车辆信号/实测 TTC），序列级 train/test；条件控制 **Clean/Real Adverse/Degraded**（eval 4,608、test 9,088、planning_test 开环）。**EventPilot-VLM**：4 RGB 帧+同步事件流；RVT 事件编码器；**gated local event injection**（当前帧视觉 token 位置局部事件特征+可学习 gate/centering）+ 每 50ms **global temporal tokens**；**Qwen3.5-9B + LoRA**（视觉 encoder 冻结），单阶段联合训练；planning 变体加 6-waypoint regression head（0.5s 间隔）避免文本解码；3 YAML 配置（RGB+Event/Event-only/Planner），train 12,500 steps（planning 6,250）、batch64（samples_per_gpu2 多卡 torchrun）、LoRA r64/alpha128、lr 2e-4/6e-5/4e-4、wd0.01、bf16、image_max_side768；Python3.11+CUDA12.8，requirements transformers==5.5.0/peft==0.19.1/accelerate==1.14.0/flash-attn==2.8.3.post1/flash-linear-attention==0.4.2/causal-conv1d==1.5.2/numpy==1.26.4/h5py==3.16.0/hdf5plugin==7.0.0/pillow==11.3.0+torch/torchvision/scipy/pyyaml。
  - **结果（论文/README，未实测）**：**Table2 Evaluation Clean/Real Adverse/Degraded + Test Avg：RGB+Event 72.6/71.4/69.5/68.4**；Event-only 69.3/66.2/69.0/64.4；RGB-only 70.7/65.7/61.6/64.8（事件增益 Clean+1.9/Degraded+7.9）；基线 Gemini3.8 Flash57.3/53.8/51.2/56.9、Qwen3.5-9B41.9/40.3/29.6/42.3、ReCogDrive36.7/40.2/32.4/37.1、EventGPT-Plus24.1/23.9/24.3/32.2、EvQA events34.5/32.7/32.4/42.8、EvQA V+E39.4/41.6/28.8/44.3。**Table3 EventDrive**：events **93.9/27.1/74.2/79.1/1.62** vs EventDrive-VLM64.0/48.5/58.5/63.6/6.89；Event+frame 96.6/77.3/75.2/84.3/1.28 vs 83.7/70.3/65.0/74.7/3.66。**Table5 开环规划 avg L2(m)，无 ego status（Clean/Real Adverse/Degraded）**：nuScenes 0.73/–/0.87（RGB0.79/–/1.22）、Argoverse2 0.89/–/1.02（0.94/–/1.44）、M3ED 0.73/0.56/0.81（0.77/0.62/0.92）、DDD20 3.83/4.90/3.53（4.83/5.35/6.22）。Table S13 full72.6/71.4/69.5、half-schedule base67.4/65.8/62.4、w/o local injection62.4/63.1/57.8、w/o global tokens65.6/64.8/61.5、w/o centering&gate51.9/49.0/50.3、w/o RVT pretraining62.4/60.2/56.2、w/o balanced data62.2/62.5/57.6；Table S14 unchanged72.6/71.4、bins shuffled71.1/68.3、time-reversed62.3/58.5、removed50.0/51.0、RGB70.7/65.7。Table S19 median single-GPU planning head waypoints **113.3ms RGB/160.7ms EventPilot** vs 文本解码3,761/3,756ms（论文报告未本地实测）。
  - **审计/CPU检查**：repo `DylanOrange/EventPilot` commit `9592bb21a79922b2b6c453db14c441c19b5b3d97`（2026-12-08，root **Apache-2.0**）；GitHub tree 69 entries/59 blobs/~3.6MB；snapshot `code/` **56 文件/0.53MB**（排除 3 张 PNG）；**39 Python/6,719 行 AST 通过**（行数=换行数+1；wc -l 6,680）；**3 YAML 配置解析通过**；**6 dataprep JSON 解析通过**；纯 stdlib `eventpilot/scoring.py` 合约测试通过（parse_number/tolerance/choice/json/distance/time/trajectory/summarize 六族与 planning L2）；README/docs 核对 1,763,327 QA/1.8TB/CC BY-NC-SA4.0/4,608/9,088/checkpoints；torch 未安装故 model/train/eval 未跑；snapshot 无 .pt/.pth/.h5/.png；`test_eventpilot_contract.py` 通过并写 `cpu_check_output.txt`；无数据集/权重/GPU/CARLA。
  - **许可/边界**：paper arXiv nonexclusive-distrib 1.0；**代码 Apache-2.0**；**HF 数据集 `dylanorange/EventPilot` 注释 CC BY-NC-SA 4.0 非商业**，派生媒体遵循 DSEC/M3ED/PEOD/DDD20/EvTTC/CoSEC/nuScenes/Argoverse2 源数据集研究许可；数据集 ~1.8TB **未下载**；HF `EventPilot-models` 3 checkpoints 未下载/license 未核验；Qwen3.5-9B/RVT-B/v2e/E2VID 条款独立；开环日志规划（无实时事件模拟器闭环）、仅前视、答案精度受源标注限制；非 AD planner/动作/CARLA0.9.16 闭环/S7 fixed-rig6V（无事件相机）/S5 work-zone/LEAD；无 6×2 waypoint；多卡 CUDA12.8/flash-attn 管线；**S7/S5 event-camera 驾驶推理/规划基准与事件 VLM watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线；未实测）。

详见 `notes/ad_models/EVENTPILOT_NOTE.md`。

## 7id. 本轮新增：SpikeFuser（脉冲相机-LiDAR 融合端到端驾驶 + 自适应 ticks；CARLA Longest6 闭环；CC BY 4.0；paper-only，代码 URL 404；energy-aware inference/Longest6 watchlist）

`test_spikefuser_contract.py` 已运行通过（读 snapshot/论文/PDF/GitHub API 元数据事实，CPU only，无 GPU/CARLA/数据集/权重）：

- **Spike and Stop Early: Neuromorphic-Friendly End-to-End Driving with Risk-Aware Adaptive Ticks**（arXiv **2612.00943v1**，2026-12-01；cs.CV；PDF 23 页含补充 = 4 主表+16 附表、3 主图+4 补充图；paper **CC BY 4.0**；无 arXiv comments/venue；Drexel University ECE）
  - **模型/评测**：基于 TransFuser 的 **spiking camera-LiDAR fusion transformer** 端到端驾驶（CARLA Longest6 闭环研究，非 S7/B2D）：前视 160×704 + LiDAR BEV 256×256/0.125m（两高度 bin+target point）；RegNet→174 tokens→4 spiking fusion transformers→4 waypoints GRU+PID10Hz；辅助 CenterNet 检测/BEV 语义/深度/语义分割；I-LIF/整数/ternary/binary 神经元、BatchNorm 折叠、base-2/bit-shift attention，**输入卷积/waypoint GRU 实值**；**adaptive ticks** T=4、冻结 backbone exit head K=2 + path-tube 几何规则（CenterNet 车辆框中心 vs 速度相关距离 c0=4m/tr=0.5s/κ=6 + PID 制动阈值；每帧无 hold；2 tick 检测头1.17mJ）；训练 TransFuser 数据 **226k frames CARLA0.9.10 全部 8 镇**，41 epochs batch48 2 GPUs bf16，exit head 60 epochs；**Longest6 36 routes（town1–6 密集交通/对抗/天气）×3 CARLA traffic seeds**；released TransFuser 同 pipeline 在 CARLA0.9.10.1 unmodified leaderboard 对照；能量用 48 帧 forward hooks 计 MAC/AC（E_MAC=4.6pJ/E_AC=0.9pJ，32-bit 45nm）+ SRAM 模型（8/32kB，ideal/no reuse）估计，非硬件实测。
  - **结果（论文，未实测）**：**Table1 Longest6（DS/RC/IS）** TransFuser reported single 42.51±2.49/91.01±0.83/0.46±0.02、ensemble3 47.30±5.72/93.38±1.20/0.50±0.06；released checkpoint 同 pipeline 42.0±4.4/81.2±4.2/0.55±0.07；**SpikeFuser T=4 44.8±5.1/80.5±5.6/0.56±0.06，ticks4.00，28.4mJ compute/32.7mJ compute+memory**；**adaptive 44.1±2.7/83.3±4.9/0.55±0.03，avg ticks2.76，20.6mJ(-27%)/23.6mJ†**（† 不含 2 tick 后检测头内存访问）；配对 108 runs vs released +2.8 DS CI[−5.0,+10.7]、−0.7 RC、碰撞1.58 vs1.97/km。**Table2 能量**：dense RegNetX 34.28G MAC/0 AC/**157.7mJ compute**（158.5 ideal/159.3 32kB/500.8 no reuse）vs SpikeFuser 1.35G MAC/24.7G AC/**28.4mJ compute**（32.7/36.5/150.4）；K=2 exit 0.68G MAC/12.1G AC/14.0mJ；integer-exponent 估计0.51G MAC/25.6G AC/**25.4mJ**（按 fractional checkpoint 取整 exponent，未在训练后 integer checkpoint profile）；ideal reuse 内存+4.2mJ→总量 **0.21× dense**；no-reuse 150.4 vs500.8mJ，优势 **5.5×→3.3×**；fractional attention multiplication3.9mJ（14%）；8-bit 3.5–5.4×。Exact bit-shift 离线loss 0.6113 vs0.6116；fixed T=4 integer **44.5 DS std1.4** vs fractional44.8 std5.1（−0.3 DS CI[−6.7,+6.1]），RC89.2 vs80.5（+8.7 [2.8,+15.0]）。**Adaptive 分析**：继续4ticks帧37.9%；catch 48,797 critical four-tick-only brake帧/108 runs **97.9%**；校准 missed-brake1.6%=4-tick；6/213 impact events early-exit caveat；配对 adaptive vs fixed −0.7 DS CI[−8.3,+7.1]不能排除7 DS损失；原生两tick 47.3 DS@14.8mJ vs adaptive44.1@20.6/fixed44.8@28.4；adaptive 优势特定冻结4-tick backbone；fine-tune 两 exit fixedK2 51.7 DS但改 backbone（6筛选 route T=4 75.9→50.6）。
  - **审计/边界**：paper **CC BY 4.0**；论文链接 GitHub **`Aref7792/Spikefuser`** 经 GitHub API **HTTP 404 Not Found / 仓库检索 0**（2026-12-16）；无可访问代码/权重/LICENSE；snapshot 仅 4 元数据文件；`test_spikefuser_contract.py` 静态检查通过；无 GPU/CARLA；能量为 operation-count/内存模型估计非神经形态硬件实测，dense 参考非 profiling released checkpoint；输入卷积/GRU 实值、整数 spike 硬件最多 D=4 binary events；每变体一模型/多 seeds/仅仿真；stop rule 相对 four-tick 决策非 ground-truth hazard、漏检不触发、无 stop-sign 头、无正式安全保证；CARLA0.9.10/0.9.10.1 Longest6 前视相机+LiDAR 4 waypoints→PID，无 radar/6V/B2D/fixed-rig/S5 work-zone/LEAD；无 6×2 输出；**S7/S5 energy-aware inference/自适应计算与 CARLA 闭环评测 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线；未实测）。

详见 `notes/ad_models/SPIKEFUSER_NOTE.md`。

## 7ie. 本轮新增：ConVeRT（离线 VLM 约束 + 规则验证器 + PPO-Lagrangian 微调 CaRL；CARLA 0.9.16 天气/红灯安全；paper-only 无代码；arXiv nonexclusive + ©2027 IEEE）

`test_convert_weather_contract.py` 已运行通过（读 snapshot/论文/PDF/GitHub API 元数据事实，CPU only，无 GPU/CARLA/数据集/权重）：

- **ConVeRT: Verifying Offline VLM Constraints for Weather-Aware Driving Policy Fine-Tuning**（arXiv **2612.04460v1**，2026-12-02；cs.RO 主类/cs.CV；10 页/6 表/3 图；paper **arXiv nonexclusive-distrib 1.0**；PDF 页脚 **©2027 IEEE personal-use notice**；abs 无 venue/acceptance；UCF/LMU）
  - **方法/协议**：离线冻结 **Qwen3.8-27B** 从 nuScenes 帧+度量事实选 6 速率约束（speed/TTC/headway/pedestrian clearance/acceleration/lateral acceleration）阈值 + 3 always-on（collision/leaving drivable area/red light）；规则验证器检查安全下限、必需激活（TTC lead<60m、ped<30m、curvature>0.02m⁻¹）、天气单调性（rain/night 不松于 clear）和简化 1 秒检查；通过者按天气/场景特征索引为库（**6,858 train/1,468 val nuScenes 帧**）；CARLA 0.9.16 每 20Hz 步检索+在线复核→PPO-Lagrangian costs，失败回退手写天气表。Actor 为预训练 **CaRL**（自有输入 **10ch 特权 BEV+8 measurements**，各组同）；critics（training-only）用 oracle BEV+19-d 状态（含 4 天气特征）；PPO-Lagrangian 1 reward+9 cost critics，乘子 `[0,Mi]`、η0.05，caps 10 always-on/1 rate（消融1/6），H=1,200 steps；每 run 10⁶ CaRL decisions（2×10⁶ steps，单 V100 约7.5h），actor lr1e-5/clip0.1/KL0.01，每组3 seeds；CARLA **0.9.16** train Town01/02/03/10HD，eval **Town05**（fine-tune留出，但 CaRL 预训练含 Town05）/Town03/32 long routes~1.2km；天气 clear/rain/night/rain+night，rain轮胎摩擦×5/7、night 50m cutoff。
  - **结果（论文，未实测）**：**reward-only B0** Town05 succ0.69 vs CaRL0.68、coll0.18 vs0.27/km，但红灯 **38% Town05/23% Town03/60% long** vs CaRL≤2%；cap1 约束组红灯≤5%、coll更低但 succ低（Town05 B2 0.42/DS0.58/coll0.03/red0.02；M2 0.32/0.48/0.00/0.01）。**Table3 cap1/6** Town05 B2 **0.67/0.73/0.23/0.11/2.9**、M2 **0.62/0.74/0.14/0.01/2.7**（Succ/DS/Coll per km/Red/Speed m/s）；Town03 B2 0.60/0.67/0.17/0.11/3.6、M2 0.58/0.67/0.08/0.02/3.2；long B2 0.29/0.41/0.41/0.27/4.2、M2 0.23/0.48/0.22/0.07/3.4。Pooled M2 **21 in141km=0.15/km** vs B2 **44 in150km=0.29/km**，M2 更慢；但 actor 加天气输入后优势消失（B2 **12/152km** vs M2 **18/137km**；无输入44/150 vs21/141），作者不归因 VLM 判断。**Table5** verifier pass（train/val）thinking off **82.6%/74.5%**（retrieval92.9/90.9）、thinking on **88.7%/86.3%**（90.1/87.8）；拒绝17%/11%训练提议；M2在线回退22–25% decisions、~7%无近邻。**Table6** 天气分项（cap1/6 B2/M2）：Clear T05 succ .74/.60、coll T05 .00/.00、coll long .73/.15；Rain .61/.56、.41/.10、.49/.31；Night .69/.72、.19/.00、.37/.15；Rain+night .64/.62、.36/.46、.21/.26。乘子饱和/速率预算未达（cap1/6 乘子止于~0.14到cap；M2 cap1/6 47–69 headway violation steps/episode vs允许~5，B2~120 speed steps vs~5）。
  - **审计/边界**：abs/PDF 无代码/数据 URL；GitHub 标题检索 **0 匹配**（2026-12-16）；paper-only snapshot 4 元数据文件；`test_convert_weather_contract.py` 通过；paper arXiv nonexclusive-distrib 1.0 + PDF 页脚 ©2027 IEEE personal-use（其他复用需 IEEE 许可）；CaRL/CARLA0.9.16/nuScenes/Qwen3.8-27B/Leaderboard2.0 条款独立；局限：3 seeds描述性无统计、缺同7特征手写规则/VLM无图对照、Town05 CaRL 预训练过、两 caps、oracle BEV+简化天气、验证器只看1秒3时刻且回退限制未验证、假设 nuScenes→CARLA 迁移；非 S7 fixed-rig6V/6×2/B2D/S5 work-zone/LEAD；无本地 GPU/CARLA；**S7/S5 constrained-RL 安全/天气鲁棒性 watchlist（围绕 CaRL 教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线；未实测）**。

详见 `notes/ad_models/CONVERT_WEATHER_NOTE.md`。

## 7if. 本轮新增：NoMaD Obstacle Avoidance（goal-fusion 重加权 + expert-guided encoder 微调；CARLA 闭环视觉导航避障；CC BY 4.0；paper-only 无代码；S7/S5 避障/导航 watchlist）

`test_nomad_obstacle_contract.py` 已运行通过（读 snapshot/论文/HTML/GitHub API 元数据事实，CPU only，无 GPU/CARLA/数据集/权重）：

- **Improving Obstacle Avoidance in NoMaD: Training-Free and Expert-Guided Fine-Tuning**（arXiv **2612.14329v1**，2026-12-09；cs.RO/cs.CV；paper **CC BY 4.0**；无 venue/acceptance；HTML 全文解析 6 表 I–VI/5 图；PDF 下载超时/部分未完整审计；University of Waterloo）
  - **方法/协议**：NoMaD goal-conditioned 视觉导航 diffusion policy：4 连续 RGB 观测+goal image→观测 tokens `c_{t-3}..c_t`+goal-fusion token `c_g`；baseline context `z=1/5(sum4 obs+c_g)`，采样 8 候选轨迹；目标为 8 步归一化 2D 运动增量，部署仅原 NoMaD PD controller。分析 Table I/II：障碍响应 onset early CNN **29.46m**→final pre-GAP23.90→after GAP21.50→observation token **19.70m**；固定姿态位置准确率 early block2 **85.19%**/middle block8 **78.52%**；障碍区域特征放大 baseline/early/middle/deep **0/9**。**方法1 training-free**：`z_ours=1/6(sum4 obs+2c_g)` goal-fusion token 权重加倍。**方法2 expert-guided**：hybrid expert NoMaD+**Depth Anything V2** 单目深度+safety filtering+**Hybrid A***+**MPPI**，仅 Town10HD_Opt 成功无碰撞 episodes（V2 58ep/21,967+V3 118ep/44,312=**176 episodes/66,279 windows**）；train 57,912 windows/153ep、val 8,367 windows/23ep（含 held-out V3几何）；diffusion-only（3.85M lr1e-5 encoders/Transformer冻结 best epoch3/6 valMSE0.001519）与 encoder-only（15.18M lr1e-6 diffusion head冻结 best epoch10/10 valMSE0.001527），batch8 clip1.0；测试仅 NoMaD+PD。评测（CARLA，版本未说明）：Town03/04/05 training-free 各27ep（81）；Town10HD_Opt 60 trials（3障碍尺寸×4偏移×5 diffusion seeds30-34；成功=无碰撞到goal2.5m内）；Town04 spawn85/Town05 spawn102 各3尺寸×10 seeds=60 trials/方法（成功=避开障碍且车道内）；混合专家参考。
  - **结果（论文，未实测）**：**Table4** Town03/04/05 baseline 8/27(29.6%)、4/27(14.8%)、4/27(14.8%) 总 **16/81(19.8%)**→重加权 18/27(66.7%)、5/27(18.5%)、11/27(40.7%) 总 **34/81(42.0%)**。**Table5 Town10HD_Opt 60 trials** original 小2/20(10.0%)/中0/20/大4/20(20.0%) 总 **6/60(10.0%)**；diffusion-only 小6/20(30.0%)/中19/20(95.0%)/大19/20(95.0%) 总 **44/60(73.3%)**；encoder-only 小**16/20(80.0%)**/中16/20(80.0%)/大15/20(75.0%) 总 **47/60(78.3%)**（小障碍+50pp vs diffusion-only，中/大−15/−20pp）。**Table6 Town04/Town05/overall** original **26.7/3.3/15.0%**；training-free **36.7/43.3/40.0%**；encoder fine-tune **50.0/66.7/58.3%**；hybrid expert **90.0/76.7/83.3%**。
  - **审计/边界**：abs/HTML 无代码/数据/项目链接；GitHub 标题/作者检索 **0 匹配**（2026-12-16）；paper-only snapshot 4 元数据文件；`test_nomad_obstacle_contract.py` 通过；paper CC BY4.0；NoMaD/CARLA-tuned checkpoint/Depth Anything V2/Hybrid A*/MPPI/CARLA 条款独立；局限：FOV/障碍尺寸 tradeoff（更宽FOV利小障碍损大障碍）、中等障碍难、深度错误影响安全评估/专家数据、仅两 CARLA town 固定障碍位置未知泛化未测、CARLA 版本未说明；非 S7 fixed-rig6V/radar/6×2 planner/S5 work-zone/LEAD；无本地 GPU/CARLA；**S7/S5 避障/导航策略 watchlist（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线；未实测）**。

详见 `notes/ad_models/NOMAD_OBSTACLE_NOTE.md`。

## 7ig. 本轮新增：SirenScene（紧急车辆场景视频世界模型评估基准；8 CARLA 场景/匹配灯光警笛/1,160 视频；arXiv nonexclusive；paper-only 无代码；world-model eval/safety-scenario watchlist）

`test_sirenscene_contract.py` 已运行通过（读 snapshot/论文/PDF/HTML/GitHub API 元数据事实，CPU only，无 GPU/CARLA/数据集/权重）：

- **SirenScene: Evaluating Video World Models in Emergency-Vehicle Scenarios**（arXiv **2612.06567v1**，2026-12-03；cs.CV；26 页/6 图/17 表；paper **arXiv nonexclusive-distrib 1.0**；无 venue/acceptance；RIT/CVS Health/NYU/University of Macau/City University of Hong Kong）
  - **基准/协议**：8 个 CARLA 场景 S1–S8（Town10HD/Town01/Town05/Town04/Town02；ambulance/fire truck moving/stationary；dashcam V1 + elevated chase V2；四条件 L0 无 EMV/L1 信号关/L2 lights/L3 lights+siren，L1–L3 共享首帧仅提示信号描述不同；45 首帧/58 配置）；10 开源 I2V 模型（HunyuanVideo-1.5/CogVideoX-1.5/SkyReels-V2 14B/Cosmos3-Nano/CogVideoX-5B/Wan2.2 TI2V-5B/SkyReels-V2 1.3B/Wan2.2 A14B/Cosmos-Predict2 2B/LTX-2.5）×58×2 seeds=**1,160 视频**（4.0–7.9s）。评测：已知 CARLA 地图/标定做 **map-grounded 轨迹重建**（GT-seeded SAM2、Metric3D、DROID-SLAM、CenterTrack、Kalman/RTS、SegFormer、BEV odometry、CLIP+HSV）；affected vehicles 由初始车道图定义（主 D=50m）；三维度分离：visual plausibility（presence/identity/lights 规则 R1–R4）、traffic realism（strict yielding/0.5–3.0s timing/30m lane clearance）、physical consistency（collision/interpenetration/motion bounds/coverage）；配对 Δ_light/Δ_siren|light/Δ_activation cluster-bootstrap 95%CI；scripted CARLA 78 clips/270 vehicles（84% onset within0.75s）、15 对正对照、SUMO-CARLA 参考102+75。
  - **结果（论文，未实测）**：**chase pooled strict yielding L0 0.082/L1 0.087/L2 0.097/L3 0.084；scripted CARLA 参考 0.33 [0.20,0.46]；Δ_activation=−0.004（95%CI [−0.026,+0.017]）**，L2−L1/L3−L2/每模型 L3−L1 chase 区间均含0；condition compliance 0.30–0.72；L3 响应 0.5–3.0s **4–27%** vs 参考51%；5 模型 25–50% 车辆减速不让道；最后1s 30m 清空 **7–57%** vs51%；EMV presence≥85%/identity≥70%，L3 flashing **14%** LTX-2.5/Wan2.2 A14B vs **100%** Cosmos-Predict2；物理 flag 3 碰撞（LTX-2.5/SkyReels-V2 14B/Wan2.2 TI2V-5B）+2 穿透（CogVideoX-5B）；覆盖率下界 27/340=0.079；第三 seed Δ−0.006/dashcam Δ−0.015（仅 CogVideoX-5B −0.09 排除0）；evaluator 中位 **586s/视频** RTX PRO6000（477s 重建含 Metric3D313s/106s 评分），生成4.5–57min/clip VRAM19–73GB；失败模式信号遗漏/幻觉/身份失败/漏让行/堵塞减速/穿透。
  - **审计/边界**：abs/HTML/PDF 无代码/数据/项目URL（PDF 提 released code 无链接）；GitHub 检索 **0 匹配**（2026-12-16）；paper-only snapshot 4 文件；`test_sirenscene_contract.py` 通过；paper arXiv nonexclusive；10 外部视频模型/CARLA/SUMO/SAM2/Metric3D/DROID-SLAM/CenterTrack/SegFormer/CLIP 条款独立；非 AD planner/CARLA 闭环/S7 fixed-rig6V/S5 work-zone；无声视频警笛仅文本；重建/深度/身份/覆盖率验证 caveat；无本地 GPU/CARLA/生成；**S7/S5 世界模型评测/紧急车辆安全场景 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线；未实测）。

详见 `notes/ad_models/SIRENSCENE_NOTE.md`。

## 7ih. 本轮新增：proLearner（CMDP/SAC 教练约束安全动作带 + WC 摩擦带认证的敏捷特技驾驶；CARLA + 真实 G-Mini；CC BY 4.0；paper-only 无代码；safe-RL/agile-control watchlist）

`test_prolearner_contract.py` 已运行通过（读 snapshot/论文/HTML/GitHub API 元数据事实，CPU only，无 GPU/CARLA/真实车辆/数据集/权重）：

- **Learning Stunt Driving for Safe Autonomous Agile Maneuvers**（arXiv **2612.07925v1**，2026-12-04；cs.RO；8 页/10 图/3 主表；paper **CC BY 4.0**；无 venue/acceptance；HTML 全文解析，PDF 部分；NYU Tandon ASAS/UF/General Autonomy/Rutgers）
  - **方法/协议**：proLearner 安全 RL 敏捷特技控制：CMDP + 最大熵 **SAC**；状态 `z=[x,y,psi,v,w]`，控制 `u=[steering δ, throttle θ, service brake b_f, gated handbrake b]` @**50Hz**（γ0.997/τ0.002）；单轨自行车+摩擦圆+摩擦带 `μ∈[μ_L,μ_H]`；稳定包络 `E_v` 外允许短时不稳定但安全（SUS）偏移，前提恢复时间内可恢复且不进入不可逆失效集 `F`；LLM 将教练指令编译成近最优 WC-safe 动作带 `{A_pro^(k)}`、actor 截断于动作带；Theorem 1 样本效率界 `K≤(ε_pro+ℓ_V D_pro)/η`；Assumption 2 WC 安全带一步可达集所有 μ 留安全集；接受前 WC 轮胎-路面认证，超摩擦带重认证；5 阶段 E1 free-space drift/rotate→E2 slot loose→tight→E3 tight refine→E4 robustness/singularity→E5 sim-to-real-to-sim，仅模型迁移；SAC 拉格朗日 CMDP 约束；50-episode 窗口成功≥80%过关；质量±4%；180° 入 5.5m 车位（车长3.81m）；真车 **G-Mini Mini Cooper S**（车顶感知/刹车油门执行器/模块转向机器人）。CARLA 版本 HTML 未说明。
  - **结果（论文，未实测）**：**Table II 180° E1 free vs E3 tight：success 68%（last100 99%）vs 92%（last300 100%）、pos 0.47 vs 0.28m、heading 3.6° vs 2.2°、peak side-slip 30° vs 53°**（<63° committed-drift）；紧车位中位终距0.26m（门0.68m）航向门5°；**Table III 摩擦扫描**：180° μ0.96 50%/0.97 63%/0.98 97%/0.99 97%/1.00 100%/1.01 97%/1.02 100%/1.03 83%/1.04 60%/noisy81%；90° μ0.95 78%/1.00 100%/1.05 68%；中段180° μ[0.98,1.02]≥97%；abstract **held-out90°100%（50 trials nominal）、clean180°~83%摩擦扫描、训练~92% success 0.28m/2.2° in 5.5m slot**；真车 G-Mini 90° 接近~15m/s、峰值侧向加速度~10m/s²、峰值横摆~83°/s（车长3.81m）；180° 泊车16–22s；E5后仍有 sim2real 残差。
  - **审计/边界**：abs/HTML 无代码/数据/项目URL；GitHub 检索 **0 匹配**（2026-12-16）；paper-only snapshot 4 文件；`test_prolearner_contract.py` 通过；paper CC BY4.0；CARLA/G-Mini/LLM/轮胎模型条款独立；局限：无匹配基线（绝对性能）、sim2real 残差、教练/LLM 动作带非演示学习、课程停滞、真车90°仅一平台、保证仅 μ∈[μ_L,μ_H] 内；敏捷特技控制非 S7 fixed-rig6V/6×2/radar/B2D/S5 work-zone/LEAD；无本地 GPU/CARLA/实车；**S7/S5 safe-RL/敏捷控制 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线；未实测）。

详见 `notes/ad_models/PROLEARNER_NOTE.md`。

## 7ii. 本轮新增：ODSE（结果导向状态评估 + PBRS 奖励塑形；CARLA 0.9.13 VLM-RL 基准 RL 驾驶；arXiv nonexclusive；paper-only 无代码；RL reward-design watchlist）

`test_odse_contract.py` 已运行通过（读 snapshot/论文/PDF/HTML/GitHub API 元数据事实，CPU only，无 GPU/CARLA/数据集/权重）：

- **Enhancing Reinforcement Learning for Autonomous Driving with Outcome-Related Reward Shaping**（arXiv **2612.16215v1**，2026-12-10；cs.LG；Preprint **22 页/15 表/11 图**；paper **arXiv nonexclusive-distrib 1.0**；无 venue/acceptance；The University of Tokyo / University of Alberta）
  - **方法/协议**：**结果导向状态评估 ODSE + 势函数奖励塑形 PBRS**（非新 planner/环境）：参考 agent 在 CARLA **VLM-RL benchmark**（Stable-Baselines3 + CARLA **0.9.13**；5 town 地图、20 辆 autopilot 车、随机起终点；episode 碰撞/静止>90s/偏离中心线>3m 终止；成功 episode 累计 3000m 可含多路线，SR 单路线成功率）收集状态轨迹；终端结果 ±1（单路线成功/失败）赋给轨迹内每个访问状态；**Transformer encoder+MLP** memory 回归预测状态终端分（理论 ODSE V(s)=包含状态 episodes 终端分均值，learned kNN 聚合）；PBRS potential-difference 塑形 **ε=0.5**（中间项稠密引导、折扣回报望远镜消去只留显式 outcome 项）。Q1 预训练 vanilla PPO/SAC 各采 5×10⁵ steps 轨迹训两个 ODSE memory（一次训练共享），PPO/SAC 与 MEM-PPO/MEM-SAC 在 Town2 训 1×10⁶ steps×3 seeds 同 budget；Q2 以 SAC 为 backbone 对比 ChatScene/REvolve/LORD/VLM-RL；指标 final 10% training 均值±std（3 seeds）：AS km/h、RC routes/episode、TD m、CR 碰撞 episode 比例、CS 碰撞速度 km/h、SR。
  - **结果（论文，未实测）**：**Table6 MEM-SAC AS17.53±0.18 / RC3.41±0.17 / TD1369.75±37.60 / CR0.84±0.02 / CS4.59±0.92 / SR0.784±0.021**；SAC 18.62±0.50/2.36±0.22/877.40±84.64/0.94±0.04/3.61±0.62/0.685±0.015；PPO 16.27±0.04/0.20±0.04/19.72±2.45/0.08±0.04/10.63±1.40/0.004±0.001；MEM-PPO 18.60±0.13/1.53±0.03/539.59±22.05/0.99±0.00/3.88±0.25/0.518±0.012；ChatScene 16.60±0.13/1.86±0.09/621.48±18.92/0.74±0.10/8.81±0.13/0.567±0.011；REvolve 17.77±0.01/1.17±0.11/343.04±32.52/0.73±0.06/9.01±0.41/0.418±0.021；VLM-RL 18.59±0.63/3.15±0.36/1183.94±133.83/0.79±0.06/2.34±0.40/0.744±0.022；LORD 18.30±1.74/2.14±0.09/766.30±41.28/0.92±0.00/8.71±2.18/0.610±0.006。MEM-SAC 最高 SR78.4%/RC3.41/TD1369.75m vs VLM-RL74.4%/3.15/1183.94m；CR0.84 高于 VLM-RL0.79/Revolve0.73/ChatScene0.74 但低于 SAC0.94；CS4.59 低于 LORD8.71/ChatScene8.81/Revolve9.01（VLM-RL CS2.34 更低）；PPO 低 CR0.08 因不会开（SR0.004），MEM-PPO 提到 SR0.518。**Table7** Vanilla_Local 0.685/2.36/877.40；ODSE direct SR0.570/RC1.91/TD678.59（反降）；PBRS_ODSE 0.784/3.41/1369.75；Sparse 0.494；PBRS_Sparse 0.578。**Table8** ZT-SAC SR0.699/CR0.70/RC2.30；TO-SAC 0.656/CR0.81/RC2.01；MEM-SAC 0.784/CR0.84。**Table9** MEM-ChatScene SR0.691±0.103/TD1025.95 vs ChatScene0.567/621.48；MEM-Sparse 坍缩（AS0.05/RC0.02/TD0.56/SR0）。**Table10** SAC-ref SR0.784、PPO-ref0.761、ChatScene-ref0.741、VLM-RL-ref0.723（PPO参考训练SR0.4%/评测8%仍得SR76.1%）。**Table2 跨town零样本**（100 routes×3）：Town1–5 SR **0.97/0.79/0.89/0.68/0.81**、RC0.99/0.95/0.92/0.81/0.92、CR0.03/0.21/0.11/0.32/0.19。
  - **审计/边界**：abs/PDF/HTML 无代码/数据/项目 URL；GitHub 检索 **0 匹配**（2026-12-16）；paper-only snapshot 4 文件；`test_odse_contract.py` 通过；paper arXiv nonexclusive；VLM-RL benchmark/CARLA0.9.13/Stable-Baselines3/ChatScene/REvolve/LORD/VLM-RL 条款独立；局限：仅单一 CARLA0.9.13 VLM-RL benchmark、无真实世界；训练动力学未完全理解；sparse reward 坍缩；CR tradeoff；非 planner/动作/CARLA0.9.16 闭环/S7 fixed-rig6V/6×2/B2D0.0.4/S5 work-zone/LEAD；无本地 GPU/CARLA/训练；**S7/S5 RL reward-design/结果监督奖励塑形 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线；未实测）。

详见 `notes/ad_models/ODSE_NOTE.md`。

## 7ij. 本轮新增：Taming Uncertainty（敏感性分析驯服场景测试参数不确定性；2025 IEEE ICST；CARLA+Scenic+VerifAI+RTAMT 高速公路 cut-out；paper-only 无代码；scenario-testing watchlist）

`test_taming_uncertainty_contract.py` 已运行通过（读 snapshot/论文/PDF/GitHub API 元数据事实，CPU only，无 GPU/CARLA/数据集/权重）：

- **Taming Uncertainty in Critical Scenario Generation for Testing Automated Driving Systems**（arXiv **2612.19361v1**，2026-12-11；cs.SE；accepted manuscript **12 页/10 图/1 表**；**Published at 2025 IEEE ICST**，DOI **10.1109/ICST62969.2025.10989034**；paper **arXiv nonexclusive-distrib 1.0** + PDF 页脚 ©2025 IEEE personal-use；DENSO AUTOMOTIVE Deutschland / AIT Austrian Institute of Technology）
  - **方法/协议**：**敏感性分析驯服场景测试参数不确定性的关键场景生成方法**（非 AD planner/模型/环境）：参考 SBT falsification（Scenic 逻辑场景+STL 规范→VerifAI 采样→CARLA 执行→RTAMT RSS 鲁棒性）；区分显式不确定性（搜索算法控参数如 VerifAIRange）、隐式不确定性（未指定随机采样；CARLA 基础场景 >60 参数，4 常量/参考设置 7 显式）与仿真器非确定性（不在范围）。Halton 探索 Base→**Information Gain 敏感性分析**（kNN 估计）→固定高影响隐式参数 **Constrained Imp**→显式参数 IG→固定低影响显式参数 **Constrained Imp&Exp**。案例：Scenic **highway cut-out** 三车场景（ego/lead/parked；RSS STL 安全距离；显式速度/制动时长/距离，隐式停放车朝向/尺寸/车型；RSS 参数 Table I）。采样器 Halton/CE/**GLIS Explore(α=δ=15)**/**GLIS Exploit(α=0.1,δ=0.5)**；4 策略×3 变体×n=10 repeats×100 sims=**120 runs**（~10s/sim，~**33.3h**；Ubuntu/RTX3080/i7/32GB）；指标 %critical、归一化 Shannon diversity J、Mann-Whitney U α0.05、Vargha-Delaney A12 effect size。
  - **结果（论文，未实测）**：Base 中影响 RSS 关键性前 10 参数仅 **2 显式+8 隐式**；固定高影响隐式使 GLIS Exploit 找到更多关键场景；显式敏感性识别 5 个可忽略显式参数。**RQ1 Base vs Constrained Imp**：Halton Base~**16%** vs 显著更低（p<0.05 large）；GLIS Explore~**19%** vs 显著更低（p<0.05 large）；CE~**24%** vs 略低（p=0.437 small）且高于 Halton/GLIS Explore（p<0.05 large）；**GLIS Exploit Constrained Imp~34%** vs Base 略升（p=0.10 large；Base vs CE p=0.132 medium）。多样性 Fig10：Base Halton 最好；固定隐式降低所有采样器多样性并缩小差距；Constrained Imp 中 CE 平均多样性高于 Halton。**RQ2 Imp vs Imp&Exp**：Halton 略升（p=0.23 small）仍差于 Base；CE/GLIS Explore 不变（p>0.65 negligible）；**GLIS Exploit 34%→17%**（p<0.05 large）；Imp&Exp 中 CE 略优于 GLIS Exploit（p=0.32 small）；利用型整体优于探索型（p≤0.006 large）；多样性进一步降低/差距缩小。威胁：简单常数固定策略、10 次重复、单一 highway cut-out/三采样器、CARLA 随机非确定性未控。
  - **审计/边界**：abs/HTML/PDF 无代码/数据/项目 URL；GitHub 标题检索 **0 匹配**（2026-12-16）；paper-only snapshot 4 文件；`test_taming_uncertainty_contract.py` 通过；paper arXiv nonexclusive + PDF ©2025 IEEE personal-use；published ICST 2025 DOI；Scenic/VerifAI/CARLA/RTAMT/GLIS 条款独立；CARLA 版本未说明；SBT/CSI 方法学非 planner/动作/CARLA0.9.16 闭环/S7 fixed-rig6V/B2D/S5 work-zone/LEAD；无本地 GPU/CARLA；**S7/S5 scenario-based testing/关键场景生成 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线；未实测）。

详见 `notes/ad_models/TAMING_UNCERTAINTY_NOTE.md`。

## 7ik. 本轮新增：WAMderer（空间对齐 world-action 模型 + CARLA traversal 数据集；CC BY 4.0；repo 占位无 LICENSE/代码未发布；world-action coherence watchlist）

`test_wamderer_contract.py` 已运行通过（读 snapshot/论文/PDF/GitHub API 元数据事实，CPU only，无 GPU/CARLA/数据集/权重）：

- **WAMderer: Spatially Grounded World-Action Model for Coherent Traversals**（arXiv **2612.04359v1**，2026-12-02；cs.CV；PDF 36 页/9 表/23 图；paper **CC BY 4.0**；无 venue/acceptance；KAIST AI / NAVER LABS；项目页 `https://cvlab-kaist.github.io/WAMderer/`）
  - **方法/数据**：**空间对齐 world-action 生成框架**（非 AD planner/环境）：稀疏 egocentric history/start+goal image→联合生成 **相机运动（Plücker direction/moment raymaps）+RGB 视频+辅助深度**。Cosmos-Predict2.5-2B DiT（28 blocks/hidden 2048/16 heads/patch 2×2）+冻 Wan2.1 VAE（77 帧 512×512→latent 16×20×64×64；camera-ray 256×256→latent 32×20×32×32）；visual 与 camera-ray tokens 分离、共享 3D RoPE（ρ=2）与 shared self-attention；joint flow matching；goal-progress 两层 MLP 预测归一化方向/剩余距离（5m）；appearance-robust goal augmentation（matched cross-weather 587 seq + Qwen-Image-Edit-2509 4-step Lightning LoRA 五变换 17,973 goal variants/2,363 seq + mode embedding）；depth branch after 18th block（10 copy-init transformer blocks+DPT head 256×256 disparity/latent step，scale/shift-invariant depth loss+gradient loss）；geometry-guided residual consistency loss 在压缩 latent 用 GT depth/poses warp+visibility mask+stop-gradient；总损失 `LvFM+LaFM+λdepthLdepth+λgoalLgoal+λvconsLvcons`。CARLA traversal dataset **~17.1K trajectories/4.78M frames**（Goal navigation/Appearance variation/Multi-route；5 towns/12 weather；Town05 held out；同步 RGB/度量深度/相机+body poses/goal-relative 标注）+精选 DL3DV-10K 真实序列；评测 CARLA validation+未见真实 LookOut，输入 4 历史帧+start+goal（t0+78），输出 77 帧 512×512 16fps；指标 FVD16/FVDall/Goal SR/MEt3R/Action Faithfulness/Video Motion Accuracy（DA3 recovered）/Video-Action Coherence/depth。
  - **结果（论文，未实测）**：**Table1 CARLA/LookOut WAMderer FVD16 261.2/328.0、FVDall 209.9/387.4、Goal SR 0.708/0.567、ActionFaith CamMC 0.278/0.353/TransErr 0.170/0.145/ATE-Len 0.032/0.041、VideoMotion 0.331/0.355/0.243/0.169/0.044/0.041、MEt3R 0.047/0.058** vs Aether 333.9/340.5/262.2/414.6/SR0.592/0.375/MEt3R0.038/0.035（GT MEt3R0.039/0.045）；WAMderer FVD/SR/动作/视频运动误差优于 Aether，但 MEt3R 差于 Aether/GT。**Table2** WAMderer AbsRel0.175/0.190、δ1 0.801/0.707、δ1.5 0.903/0.847、RotErr1.864/1.862、TransErr0.018/0.016、CamMC0.052/0.062、ATE/Len0.022/0.023 vs Aether0.506/0.502、0.571/0.582、0.739/0.816、4.134/4.054、0.048/0.049、0.119/0.118、0.057/0.052。**Table3 ablation I→V** FVD16 329.74/289.62/246.31/261.90/261.17；FVDall384.11/253.62/238.73/225.71/209.88；SR0.467/0.542/0.633/0.667/0.708；ActionFaith RotErr11.59/10.33/8.73/8.09/7.89；Coherence RotErr3.74/2.83/3.55/2.87/1.86、ATE/Len0.029/0.026/0.029/0.024/0.022、CamMC0.108/0.076/0.096/0.075/0.052；MEt3R0.096/0.061/0.067/0.052/0.047；PSNR15.129/15.744/16.590/16.585/16.646；LPIPS0.495/0.457/0.416/0.416/0.401。
  - **审计/边界**：GitHub `cvlab-kaist/WAMderer` commit `e6080c8088bbd4fcad4231133b7508538e76c`（2026-12-03）仅占位 repo：tree 4 entries/3 blobs=README.md 5,240B+assets/architecture.png 709,726B+assets/rollout.gif 4,753,351B（~5.47MB）；**无根 LICENSE**（GitHub API null）；README 徽章 **Code Coming Soon**；release plan [x] project page/precomputed 3D demo、[x] paper、[ ] inference code & pretrained checkpoint、[ ] interactive demo、[ ] CARLA traversal dataset & training code；paper-only snapshot 4 文件；`test_wamderer_contract.py` 通过；paper CC BY4.0；外部 Cosmos-Predict2.5-2B/Wan2.1 VAE/DPT/Qwen-Image-Edit/Depth Anything 3/Aether/VGGT/SEVA/NoMaD/CARLA/LookOut/DL3DV 条款独立；局限固定长度/近目标 goal-image traversal、geometry loss 依赖 GT depth/pose、更远目标/开放生成未探索；非 planner/控制器/CARLA0.9.16 闭环/S7 fixed-rig6V/6×2/B2D0.0.4/S5 work-zone/LEAD；无本地 GPU/CARLA/推理；**S7/S5 world-action/视频-动作一致性/CARLA traversal 数据集 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线；未实测）。

详见 `notes/ad_models/WAMDERER_NOTE.md`。

## 7il. 本轮新增：FIDAGENT（LLM 生成 fuzz harness 目标保真度评估；Autoware ROS2 自动驾驶软件栈；CC BY 4.0；paper-only 无 GitHub repo；AD software assurance watchlist）

`test_fidagent_contract.py` 已运行通过（读 snapshot/论文/PDF/GitHub API 元数据事实，CPU only，无 GPU/CARLA/数据集/权重）：

- **Are We Testing the Target or the Stub? A Study of LLM-Generated Fuzz Harnesses for Autonomous Driving Software Stack**（arXiv **2612.19864v1**，2026-12-12；cs.SE/cs.AI；12 页/6 图/6 表；paper **CC BY 4.0**；无 venue/acceptance；University of Alabama）
  - **方法/评测**：**LLM 生成 fuzz harness 的 target-fidelity 评估框架 FIDAGENT**（Autoware ROS2 软件栈；非 AD planner/模型/CARLA 环境）：Clang 静态分析 185 packages/1,857 source files→786 ROS interfaces+2,749 conditional sites；加权优先级 `s(x)=Σw_iφ_i(x)`（P1≥8/P2 5–7）→**740 targets（34 packages/107 files）**；两个 open-weight LLM **codestral:22b**/**gpt-oss:20b**（pinned digests）× **static-context**（metadata+51 行源码窗口+明确要求）/**metadata-only no-ctx** prompts + deterministic baseline scaffold（编译但不调用 target）=**5 条件×740=3,700 artifact sets（2,960 LLM）**。First-shot object-compile target TU include paths/defs；失败后最多 **R=3** 轮 repair（Clang diag 前12行、prompt 允许 minimal stubs）；4,096-token budget；**object compilation 是唯一成功 oracle**，首个编译通过即结束（即使缺 entry point/不依赖 target）；linking **排除 Autoware object files/libraries**（native Autoware 代码须来自 headers）；clang++14 ASan+UBSan、libFuzzer 60s。**六关 audit**：G1 completeness（非空有效 entry point）、G2 compile、G3 link、G4 presence（DWARF target source file ft 贡献机器码）、G5 execution（固定 seed/empty corpus 重跑 ft 定义函数覆盖）、G6 crash attribution（sanitizer stack workspace/harness/neither；workspace frame 为候选需 triage 非确认缺陷）；levels L1 file presence/L2 file execution/L3 function execution（L4 condition coverage 不在范围）；指标 `Φ=ΣG1..G5/linked`、vacuous-success rate V、repair shift Δφ；source lexical provenance 检查 workspace headers/reopened target namespaces/local target function/stub markers；人工抽检 6 个 flagged linked harness 均含本地 target 定义。
  - **结果（论文，未实测）**：**RQ1** first-shot 2,960 中 **701 compile/2,259 fail**（依赖问题主导）；reasoning+static context 473 已记录成功中 **237 空文件**（输出截断）；static context 提高 reasoning 非空 first-shot **69→236**。**RQ2** repair 编译 **701→1,575** 但其中 **654 空**（vacuous success）；**stub convergence**；linking 前 **72% local-definition rate**。**RQ3** 对 **652 linked LLM harnesses**+740 baseline：**仅 2 含 target-file code（G4）、仅 1 执行 target-file code（G5）、Φ=1/652≈0.15%**（Frenet-planner 达 L3 执行 calculateLengthsAndYaws 但 input types stub 固定点于原点；YabLoc 过 G4 非 G5 因 float-vector 转换先 crash）；reasoning **289 linked static-context harnesses 无一含 Autoware code**（平均 188 coverage features）；**615 linked harnesses crash-free/disconfirmed** 无依据；166 空 log；168/652 重跑 sanitizer startup 失败；**37 original/57 re-execution crashes 均无 Autoware frame**；copy target code/空非 void stub 可生误导 crash。
  - **审计/边界**：无 GitHub repo（检索 FIDAGENT/title 无相关 repo）；论文 Data Availability 给 `anonymous.4open.science` replication package URL（prompts/artifacts/logs/static analysis/audit scripts），**未下载/未核验**；paper-only snapshot 4 文件；`test_fidagent_contract.py` 通过；paper CC BY4.0；Autoware/ROS2/codestral:22b/gpt-oss:20b 条款独立；威胁：单 Autoware revision/2 本地模型/特定 prompts/4,096-token budget/≤3 轮/linking 排除 libs/词汇 provenance 可误分/DWARF 与 coverage 非 condition coverage 或真实输入/描述性无统计声明；Autoware ROS2 软件栈 fuzz-harness 研究非 AD planner/动作/CARLA0.9.16 闭环/S7 fixed-rig6V/6×2/B2D0.0.4/S5 work-zone/LEAD；无本地 build/LLM/fuzz/GPU/CARLA；**S7/S5 AD 软件保证/agentic testing watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线；未实测）。

详见 `notes/ad_models/FIDAGENT_NOTE.md`。

## 7im. 本轮新增：PEMs4CAD（CARLA-SUMO + Autoware 标定的开放统计 LiDAR 感知误差模型；MIT 代码；Python/MATLAB；perception-error watchlist）

`test_pems4cad_contract.py` 已运行通过（纯 CPU，NumPy 2.4.6；无 CARLA/SUMO/Autoware/GPU/MATLAB）：

- **Open Perception Error Models for Connected and Autonomous Driving**（arXiv **2612.23484v1**，2026-12-15；cs.RO 主类+cs.AI；PDF 5 页/2 表/5 图；paper **CC BY 4.0**；无 venue/journal ref；UMH Elche；GitHub **`umh-networked-systems-lab/PEMs4CAD`** commit **`a186c7a1a0f386b55a29ca9e8b4bfb31d736286c`**（2026-12-15，\"Delete Matlab/getPositionEstimationError.asv\"；**MIT root LICENSE**，Copyright 2026 Luca Lusvarghi；tree 16 entries/14 blobs/382KB=12 text/code+2 PNG，0 releases；snapshot `code/` 12 text/code 文件/0.07MB 排除 2 PNG））
  - **方法/标定**：**开放统计 LiDAR 感知误差模型（PEMs）**（非 AD planner/CARLA 闭环环境）：CARLA-SUMO + Autoware Universe `autoware:humble-2024.01-cuda-amd64` via CARLA-Autoware-Bridge ROS bridge + CenterPoint；CARLA **Town04** 4 车道 16m 高速，自车 Tesla Model 3 静止随机车道，目标从后 250m 以 50km/h 到前 250m（随机起终车道），10Hz；单个车顶 LiDAR 模拟 Ouster **OS2-128/OS2-64/OS1-64**（Table I：128/64/64ch，2,621,440/1,310,720/1,310,720 pts/s，max300m，垂直 FOV ±11.25/±11.25/±25°，水平 360°，20Hz，noise std .08/.08/.05m）；比较 Autoware detection（CenterPoint）与 validation（道路外/点数不足 ghost objects 过滤）；估计位置距 GT 5m 内算检测到。检测概率 Bernoulli `p=exp(-(a*d)^b)`；纵/横向位置误差 Gaussian（detection 纵向 shifted exponential `a+exp((b*d)^c)`，validation 纵向+所有横向 linear `a*d+b`）；heading Gaussian shifted exponential；existence probability Gaussian linear 截断[0,1]；参数仅依赖 1D 距离 d，角度折叠 mod180 域 `D_lim`：`[0,15)∪[165,180)` Dmax250m、`[15,45)∪[135,165)` 50m、`[45,135)` 20m（检测概率）；位置/heading/existence 仅 detected objects 且在 per LiDAR/stage 范围（README Table 1/code Dmax：OS2-128 240/170、OS2-64 190/160、OS1-64 120/100m det/val）；**108 拟合参数** README Tables I–VI。
  - **结果（论文，未实测）**：检测概率 max RMSE <0.069、max KL 3.5e-3（Bernoulli）；位置 max RMSE <0.027m、max KL 9.8e-3/3.7e-2（长/横，Gaussian）；heading max RMSE <0.3°、max KL 9.1e-3；existence max RMSE <0.02、max KL 1.3e-2；Table II KL 3.5e-3/9.8e-3/3.7e-2/9.1e-3/1.3e-2；检测概率 a/b：OS2-128 .0057/7.05、.0081/9.65；OS2-64 .0079/6.05、.0113/6.1；OS1-64 .0145/7.1、.018/4.8；Fig.3 文本 OS2-128 detection >0 到 ~220m、validation 后 ~150m 归零（域/表 240/170m）；无下游规划/闭环评测；合成单目标高速标定。
  - **代码级审计/边界**：Python `pems.py`+`PEMs_Example.py`、6 MATLAB `.m`、README Tables I–VI、`index.html`；`test_pems4cad_contract.py` 通过（NumPy 2.4.6：6 配置概率、确定性 RNG、向量输入、域边界/错误 ID、schema/license 检查；p(100m,0°) OS2-128 .981172/.877321 等）；**静态对比发现 `Matlab/getHeadingEstimationError.m` OS1-64 validation `mean = 0038`（=38.0）而 Python/README 为 1.0038**；README arXiv badge/citation/paper link 仍 **`XXXX.XXXXX` 占位**；MATLAB 未本地执行；无 calibration dataset/CARLA-SUMO bridge/权重；paper CC BY4.0；外部 CARLA/SUMO/Autoware/Ouster/CenterPoint 条款独立；合成单目标 Town04 高速、静止 ego、角度/距离域限制、无真实数据标定；非 S7 fixed-rig 6V+1×70m LiDAR+5 radar/CARLA0.9.16 闭环/B2D/S5 work-zone/LEAD；**S7/S5 perception-error/虚拟测试 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线；未实测）。

详见 `notes/ad_models/PEMS4CAD_NOTE.md`。

## 7in. 本轮新增：LOGIC+（LiDAR-only 几何-强度置信网格可行驶区域 + DDOG 动态占据网格；IEEE OJITS 2026；CC BY 4.0；paper-only 无代码；LiDAR drivable-area/occupancy watchlist）

`test_logicplus_contract.py` 已运行通过（纯 CPU 读 snapshot/论文/元数据，无代码/GPU/CARLA/数据集）：

- **LOGIC+: LiDAR-Only Geometric-Intensity Confidence Grids for Drivable Area Estimation**（arXiv **2612.24727v1**，2026-12-15；cs.RO 主类+cs.CV；PDF 19 页/6 表/32 图；paper **CC BY 4.0**；**已发表 IEEE Open Journal of Intelligent Transportation Systems, vol. 7, pp. 728–745, 2026，DOI `10.1109/OJITS.2026.3670457`**，published 4 March 2026，accepted 28 Feb 2026，arXiv 版仅格式差异；UPM-CSIC CAR Madrid）
  - **方法/评测**：**LiDAR-only、无需训练/不逐场景调参的可行驶区域估计 + 动态可行驶占据网格（DDOG）感知方法**（非 planner/CARLA 环境）：粗粒度 channel-based 地面分割；四类 drivability 估计——**Channel**（相邻通道/局部几何坡度）、**Layer**（ring/layer 曲率非可行驶提案）、**Angular**（非局部极坐标角向几何+空间滤波/插值补洞）、**Intensity**（非参数动态强度分析）——各输出概率与 confidence map（距离/密度/偏差/几何逻辑）；**Linear Opinion Pool** 置信加权融合；LiDAR occupancy 与融合 drivability 经 **Dempster-Shafer Theory** 合成 **DDOG** 四假说 Occupied/Free-Drivable/Free-Non-Drivable/Unknown；粒子 **DOG** 时序预测-更新处理运动障碍；局部 50×50m 网格 0.1m，假设自车始终在道路上；Table 1 固定参数（s30°、g.3m、eps5m、β.5、γ5、φ.5、k.25、λ.4/.9、ρ.4/.6、a0/6°、σocc.35、δdriv.6、h.3/.7m）。评测：**Waymo Perception Open Dataset** validation **202 seq×200=40,400 LiDAR frames**，地图 polyline GT；主实验全部 5 LiDAR（计时另 top LiDAR）；每帧平均 PRE/REC/F1/B-ACC（全网格+observed cells 有直接 LiDAR 命中）；对比 **LOGIC** 与 **Rangenet++**（Waymo training 798×40=31,920 标注帧 80/20 split 训练后栅格化 occupancy grid+时序过滤）；1,000 组参数敏感性（50 场景，AUC spread ~3%，knee ~0.8）；单线程 C++11 Intel i9-14900 CPU 64GB RAM 无 GPU、4,000,000 particles。
  - **结果（论文，未实测）**：**Table 2 全网格 PRE/REC/F1/B-ACC** Rangenet++ .767/.768/.749/.795、LOGIC .893/.708/.777/.817、**LOGIC+ .851/.762/.794/.829**；**Table 3 observed** Rangenet++ .763/.807/.771/.771、LOGIC .901/.785/.832/.834、**LOGIC+ .881/.833/.851/.845**；**Table 4 隔离消融** CHAN .791/.772/.766/.802、CHAN+LAYER .822/.742/.766/.806、ANG .825/.712/.747/.783、INT .772/.756/.750/.793、LOGIC+ .851/.762/.794/.829；**Table 5 去除消融** w/o CHAN .759/.800/.767/.803、w/o LAYER .756/.827/.777/.811、w/o ANG .730/.842/.768/.804、w/o INT .820/.781/.788/.822、LOGIC+ .851/.762/.794/.829（缺 Channel 降幅最大，缺 Intensity 最小）；**Table 6 CPU 时间/F1**（R/Ls/GS/DC/DDOG/All ms/F1）：0.1m/5 2.066/43.582/454.730/**500.380**/.794；0.2m/5 2.075/26.907/422.050/451.030/.777；0.1m/1 top 1.861/38.910/370.300/411.080/.770；0.2m/1 1.874/25.421/353.221/380.511/.760（DDOG 主导 353–455ms，未实时）；定性 Waymo 雨/上下坡/遮挡/运动车尾迹与 nuScenes 单 32 层 LiDAR 3 场景（仅定性）。
  - **审计/边界**：**paper-only** 无代码/数据/项目 URL；arXiv abs/HTML/PDF 与 GitHub 检索（LOGIC+/title/Hortelano/DDOG）**0 匹配**（2026-12-16）；论文称单线程 C++11 实现但未发布；snapshot 仅 4 元数据文件；`test_logicplus_contract.py` 通过；paper CC BY4.0；外部 Waymo/nuScenes/Rangenet++/LOGIC 条款独立；无代码/权重/数据；无 C++/GPU/CARLA 本地运行；Waymo 定量+nuScenes 定性、无统计显著性检验；假设自车总在道路、50×50m 局部网格、非学习固定参数、单线程 CPU 380–500ms/帧未实时；非 AD planner/动作/CARLA0.9.16 闭环/S7 fixed-rig 6V+70m LiDAR+5 radar/B2D/S5 work-zone/LEAD；**S7/S5 LiDAR drivable-area/free-space occupancy 感知 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线；未实测）。

详见 `notes/ad_models/LOGICPLUS_NOTE.md`。

## 7io. 本轮新增：LoRD / Lord of the Rigs（跨相机 rig 场景 tokenizer/主干；Apache-2.0 + LSS NVIDIA 非商用例外；代码级/CPU 几何检查；fixed-rig 跨 rig watchlist）

`test_lord_contract.py` 已运行通过（CPU-only：AST/YAML/纯 NumPy tiling/OpenCV 合成渲染；无 torch/GPU/权重/数据/CARLA）：

- **Lord of the Rigs: One Tokenizer to Drive Them All**（arXiv **2612.09726v1**，2026-12-06；cs.CV；PDF 23 页/14 表/12 图；paper **CC BY 4.0**；无 venue/comments；项目页 `https://valeoai.github.io/lord/`；Valeo.ai/LIGM CNRS；GitHub **`valeoai/lord`** commit **`02f7230593abb64a3a302deaf66acb2c509d019c`**（2026-12-10；前一条 a30f00f initial release；**root LICENSE Apache-2.0**，例外 `lord/models/lss_bev.py` 衍生自 Lift, Splat, Shoot 受 **NVIDIA Source Code License 非商用**；HF `nsereyjol/lord` 权重非商用；tree 212 blobs/2.38MB；snapshot `code/` 208 text/code 文件/1.64MB 排除 2 PNG+2 NPZ visibility；无权重/数据集下载））
  - **方法/评测**：**rig-agnostic 相机场景 tokenizer/主干**（非独立 planner/CARLA 环境）：每个源相机图像+K+camera_to_ego 重投影为 **canonical virtual pinhole tiles**（canonical focal seg379.9px/det549.4px/driving900px；tile 尺寸为 DINOv2 patch14 倍数）覆盖源 FOV；**DINOv2 ViT** 编码 tile + **Plücker ray** patch 位置编码（后轴投影地面 ego x前/y左/z上；相机 x右/y下/z前）+ shared learnable scene queries cross-attention + 所有 tile/相机 token max-pool 为固定 scene tokens（D=384；README LoRD-S 2048 tokens）；下游 BEV 分割 head（LaRa 风格 LSS、NVIDIA 非商用例外）/CenterPoint 检测 head/替换 DrivoR 或 GTRS-Dense 图像 encoder；LoRD-S/B/L 31.3M/96.1M/314M 参数。**几何感知预训练**：冻结 DINOv2 ViT-L/14 teacher 同 tiles 特征经 ≤20k LiDAR 点（1–64m）lift 到 256×256 BEV（0.5m 格）L2 归一化回归目标；yaw ±180°、水平平移≤2m、OVIE 垂直 novel view ±1m（nuScenes/nuPlan）与 0.5–3.5m PCCR 目标高度增强。评测：nuScenes→零样本 AV2/KITTI-360/nuPlan-mini/WOD/PandaSet/NCore BEV vehicle IoU@0.5（WOD/KITTI360 visibility mask）；PCCR CARLA 渲染 14 rig（train Rig1 3,780 帧，test 每 rig 1,800 帧）3D 检测；103,288 OpenScene/NAVSIM 场景训练→12,146 navtest PDMS+nav123d WOD/AV2/nuScenes EPDMS；AlpaSim 每 17 rig 1,485 navtest 场景闭环；L40S bf16 运行时间。
  - **结果（论文/README，未实测）**：**Table1 BEV IoU nuScenes/6数据集均值** LoRD-S **39.9/33.3**（AV2 35.9/KITTI360 39.0/nuPlan 36.3/WOD 31.4/PandaSet 30.2/NCore 27.2）、LoRD-B 41.8/34.3、LoRD-L 43.6/35.8；PointBeV 38.7/27.4、CoIn3D 34.7/25.2、BEVFormer 36.4/16.9、GaussianLSS 38.3/12.9。**Table2 PCCR 检测 mAP Rig1/13 OOD 均值** LoRD-S **25.1/20.4**、LoRD-B 28.1/24.3、LoRD-L **31.9/28.0**；BEVDet 23.8/12.3、CoIn3D 25.2/18.5、BEVFormer 19.6/12.2、PETR 16.5/6.6。**Table3 驾驶 PDMS/EPDMS 均值** LoRD-S **94.1/83.2**（WOD 82.4/AV2 79.6/nuScenes 87.6）vs DrivoR 93.7/71.3、VR-Drive 92.3/79.3、DiffusionDrive 88.1/74.4、SparseDriveV2 92.2/77.4、GTRS-D 91.0/70.0、human 94.8/92.9、PDM-Closed 89.1/92.9。**Table4 消融 LoRD-S IoU nuScenes/均值** full39.9/33.3；w/o pretraining 32.7/25.5；w/o virtual cameras 36.6/16.2；+focal aug 37.2/18.9；mean pooling 39.0/31.3；w/o novel view 39.3/29.6；w/o pose augmentation 37.5/23.0。**Table13 AlpaSim 17 rig 均值** LoRD-S(DrivoR decoder) **84.3** vs DrivoR 78.5；LoRD-B(GTRS-D decoder) **81.3** vs GTRS-D 72.3；VR-Drive 80.8。**Table14 L40S bf16 DrivoR 4-camera** DrivoR 16.6ms/0.63GB/1,834GFLOPs；LoRD 36tiles/18,432patches/17.6ms/0.70GB/1,013GFLOPs。
  - **代码级审计/边界**：`test_lord_contract.py` 通过：82 Python/14,644 行 AST、95 YAML safe_load、13 shell；纯 NumPy `tiling.py` 测试（RUNGS369.5/549.4、hfov、assign_rung 默认拒绝上采样、fixed_grid_tile_specs(900,1600,900,8,16,379.93) 10 tiles112×224、K/R 正交、resample0.422144）；OpenCV 5.1 pinhole `render_tiles` 合成图通过（tile224×112×3 uint8+mask）；**本地 OpenCV 5.1.0 缺 `cv2.undistortPointsIter`，`opencv_projector` 抛 AttributeError；repo `uv.lock` 钉 opencv-python 4.11.0.86、pyproject 要求 Python >=3.10,<3.11**；宿主 Python 3.14 无 torch/lightning 未跑 views/模型/训练/评估；`NOTICE.md`/licenses/ 记录 LSS NVIDIA 非商用例外、HF 权重非商用、数据集外部非商用；HF `nsereyjol/lord` 提供 `seg/lord_s,b,l`、`planning/drivor_lord_s`（未下载/核验；README 称 detection models 与 LoRD-B planner 待补）；无权重/数据/GPU/CARLA；backbone/tokenizer 非 planner/CARLA0.9.16 闭环/B2D/fixed-rig6V/S5 work-zone/LEAD；**S7/S5 fixed-rig/跨 rig 相机适配 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线；未实测）。

详见 `notes/ad_models/LORD_NOTE.md`。

## 7ip. 本轮新增：Scene2Flow（超越自车的交通影响闭环评测框架；3DGS/HUGSIM 衍生仿真器；CC BY 4.0；paper-only 无公开代码；traffic-aware evaluation watchlist）

`test_scene2flow_contract.py` 已运行通过（CPU-only 读 snapshot/论文/元数据，无代码/3DGS/GPU/CARLA/数据集）：

- **Scene2Flow: Evaluating End-to-End Autonomous Driving Beyond the Ego Vehicle**（arXiv **2612.24753v1**，2026-12-15；cs.RO 主类+cs.CV；PDF **27 页含补充/34 表格标题/21 图标题**；paper **CC BY 4.0**；无 venue/comments；Tongji University/Hong Kong Polytechnic University；**paper-only** 无代码/项目/数据/archive URL，GitHub 检索 Scene2Flow **0 匹配**（2026-12-16），snapshot 4 元数据文件）
  - **方法/评测**：**交通影响闭环评测框架**（非 planner/CARLA 环境）：HUGSIM 衍生 **3D Gaussian Splatting 高保真仿真器** + 反应式背景交通（IDM aI=2,bI=4,δ=4 或 Krauss aK=1,bK=4,σ=0，0.25s 步长，2m min gap/1s headway）+ LimSim/IDM+MOBIL 7 车换道补充；统一异构 E2E 适配器：UniAD 6 RGB+state/history 6×2、WA-JEPA 4 RGB+4-step history 8×2/0.25s、LTF 3 前视 RGB+state+zero-filled LiDAR 8×2、DiffusionDrive 3 RGB+state+actor points one-candidate 8×2、OneVL 前视 RGB+ego/history 8×2 forward-monotone norm；对比 rule reference（IDM+路线跟踪）；共享 traj2control→accel/steer tracker；10 scenes=5 road classes（ULS/WMUR/IPSR/JA/WUR）×2、3 pressure、5 seeds、2 reactors、**1,800 rollouts=300 rule+1,500 policy**；指标：corridor leader selection+following response E/J（共同有效更新）、paired fleet accel/jerk RMS/mean speed/low-speed/stop、相位 Morlet CWT（ω0=6）2–4s 振荡候选按有效 exposure 归一化、post-collision B_low/B_stop（0.8/0.2m/s）按共同 post-collision 车时归一化；5-seed 95% t/seed-block bootstrap；300 rule runs 可信性审计（rear leader150/150 per reactor、0/55 oncoming、0/150 first-step strong braking/overlap、100/100 pressure contrast）。
  - **结果（论文，未实测）**：**Table3** 碰撞 rule0/E2E703/total703、长时间停滞5/0/5、其他非碰撞295/797/1,092、total300/1,500/1,800；**Table4 rule** accel RMS .1128±.0018、jerk RMS .1122±.0022、mean speed 2.3065±.0012、low-speed1.41±.04%、stop1.07±.05%；E2E−rule paired（accel/jerk/speed/low-speed pp/stop pp）UniAD +.0191/+.0292/+.0278/+.80/+.64、WA-JEPA +.0152/+.0269/+.0312/+.91/+.59、LTF +.0755/+.1218/+.0063/+1.05/+.55、DiffusionDrive +.0666/+.1064/−.0059/+1.04/+.85、OneVL +.0532/+.0998/+.0414/+.45/+.41；**Following** ego speed changes +25.80–75.01pp、joint aligned response +2.50–11.66pp IDM/+5.38–13.37pp Krauss、C=J/E 下降、65–97% common leader updates support vs 6.0–16.6% all background updates、leader identity 差异 1.3–6.0%；**振荡** pooled candidates 146.24–229.78 vs rule106.72 per100 effective veh-min、2–4s band power 全高、same-seed paired +22.98–148.87、9 阈值全正、4/5 raw 较少但 rate 全高（LTF raw−47 vs rate+123.07）；**Table5 post-collision**（n/exposure veh-min/B_low/B_stop）UniAD 41/59.23/20.98/20.30、WA-JEPA 32/61.93/20.98/19.48、LTF 224/337.48/19.03/17.54、DiffusionDrive 191/274.47/20.84/19.39、OneVL 212/308.67/21.94/20.36（700/703 support；3 WA-JEPA 因 rule 20s 早于 22.8–30s 碰撞排除）；**Table6 lane-change** LimSim/IDM+MOBIL Δspeed/Δjerk：UniAD −.028/−.029 & +.024/+.072、WA-JEPA +.005/+.002 & −.004/+.000、LTF +.006/+.004 & −.018/+.003、DiffusionDrive −.024/−.021 & +.049/+.066、OneVL −.021/−.005 & +.037/+.084；rear-change UniAD BG5 speed −.934/−1.232 m/s、low-speed +16.8pp（15.7–18.0）；**Table7** corridor ON/OFF 5/5 vs 0/5、overlap none vs6.75s；Full/Isolated aligned IDM 3,597/1,541 vs2,130/170、Krauss 4,106/1,231 vs3,927/841；Split/Whole speed +.0202 vs−.1750 m/s、low-speed +.85 vs+9.72pp、stop +.61 vs+8.93pp；CWT LTF count−47 vs rate+123.07。
  - **审计/边界**：**paper-only**：arXiv abs/HTML/PDF 无代码/项目/数据/archive URL；GitHub 检索 Scene2Flow **0 匹配**（2026-12-16）；论文提 supplementary numerical archive+`supplement_code` 目录（metric/CWT/controller-response/threshold/uncertainty/burden/ablation 脚本）但无公开链接、未下载/核验；部分 post-analysis/normalization 输出未归档；snapshot 仅 4 元数据文件；`test_scene2flow_contract.py` 通过；paper CC BY4.0；外部 HUGSIM/3DGS/LimSim/UniAD/WA-JEPA/LTF/DiffusionDrive/OneVL/PandaSet/nuScenes/AV2/WOD 条款独立；无代码/权重/数据/3DGS/GPU/CARLA；3DGS 仿真器/10 scenes/5 road classes/2 reactors+有限换道/5 policies/reactive background 非完整多智能体/异构适配器描述部署配置非架构排名；非 CARLA0.9.16/B2D/fixed-rig6V/S5 work-zone/LEAD；**S7/S5 traffic-aware closed-loop evaluation watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线；未实测）。

详见 `notes/ad_models/SCENE2FLOW_NOTE.md`。

## 7iq. 本轮新增：NaviDrive（导航推理 IntentGuide + 意图专用 IntentExpert + Safety Guardrail + 3DGS CFN Aug 的端到端规划器；CC BY-NC-SA 4.0；MIT 代码含第三方条款；代码级/CPU 检查；E2E navigation/CFN watchlist）

`test_navidrive_contract.py` 已运行通过（CPU-only AST/YAML/纯 Python 逻辑/元数据检查；无 torch/MMCV/nuplan/GPU/数据/checkpoint/CARLA）：

- **NaviDrive: Navigation Reasoning with Intent-Specific Experts for End-to-End Autonomous Driving**（arXiv **2612.07032v1**，2026-12-04；cs.RO 主类+cs.CV；PDF 24 页/12 表/15 图；paper **CC BY-NC-SA 4.0** 非商用；无 venue；项目页 `https://iamjiyong.github.io/NaviDrive-Page/`；Seoul National University/Hanyang University；GitHub **`IamJiyong/NaviDrive`** commit **`dcd42e2f27ebb11fb06f7a22b72d1ae06a880246`**（2026-12-07 Initial commit；**root LICENSE MIT** Copyright 2026 The NaviDrive Authors；`THIRD_PARTY_NOTICES.md` 列 navsim/PDM-Closed/navsim_v2 Apache-2.0、OSMnx MIT、GTRS anchors Apache-2.0；DINOv3/nuPlan/OpenScene/OSM terms；tree 306 blobs/9.81MB；snapshot `code/` 293 text/code 文件/1.79MB 排除 2 webp+1 svg+1 npy+10 个 >100KB split/scene-filter YAML 数据清单；checkpoint `navidrive_15ep.ckpt` Google Drive SHA256 8089d2fd... 未下载；data release 129 archives/**780.85GB** 未下载））
  - **方法/评测**：**导航推理+意图专用专家的端到端驾驶规划器**（非 CARLA 环境）：3 前视相机 CAM_F0/CAM_L0/CAM_R0（480×270 pad 480×272）+ OSM SD-map polyline → BEV（DINOv3 ViT-S/16、SimpleBEV/时序融合、occupancy+detection heads）；**IntentGuide** 预测 5 个导航元动作 LK/LT/RT/LLC/RLC + 置信度；**IntentExpert** 每元动作专用 planning decoder（navtrain k-means 256 anchors）+ 置信度<0.7 回退 generalist expert；**Safety Guardrail** 用 SWNet 层+PDM 子分数头（NC/DAC/TTC/EP/DDC/comfort/PwNC/TwDAC）保留 NC≥0.92、PwNC≥0.92、DAC≥0.1、TwDAC≥0.1 后 imitation argmax（无幸存不过滤）；输出 8×3 waypoints at 0.5s；**CFN Aug** 在 3DGS 重建场景渲染 Lane Deviation/Route Redirection pseudo-GT 示范 65,000 样本。训练：85,109 navtrain+65,000 CFN Aug=**150,109** 样本、15 epochs、8 GPUs×8、lr1.4e-4、8×B200 约 33h；验证 18,179 logs；Safety Guardrail 用自身候选 PDM 子分数（Ray CPU pool+metric caches/static map blobs）监督。评测：Odyssey 闭环 100 个重建 nuPlan 场景≤200s（非反应/反应交通；RouteDS/RC/SDC/PLCA/PLCS/Pcol/Poff）、HUGSIM 闭环 217 场景 HD-Score（Easy/Medium/Hard/Extreme/Avg）、NAVSIM navtest 12,146 开环 EPDMS。
  - **结果（论文/README，未实测）**：**Table1 Odyssey RouteDS 非反应/反应** NaviDrive **74.4/78.1**（RC98.8/98.8、SDC100/99、PLCA94.7/93.6、PLCS93.0/93.0、Pcol0.81/0.86、Poff0.97/0.97）vs SafeDrive*54.4/56.1、SafeDrive44.4/48.9、DrivoR36.5/41.4、DiffusionDrive35.9/41.0、ReCogDrive21.5/26.3、LTF20.1/23.0。**Table2 HUGSIM HD-Score Easy/Medium/Hard/Extreme/Avg** NaviDrive **74.9/49.4/23.3/27.0/40.9** vs SafeDrive60.8/46.5/22.5/22.9/36.6、DrivoR65.6/43.1/12.1/25.7/34.2、LTF67.1/30.4/13.2/26.4/30.3、DiffusionDrive65.0/23.5/9.9/25.1/26.5。**Table3 NAVSIM EPDMS** NaviDrive **90.8**（NC99.3/DAC98.7/DDC99.8/EP85.0/TTC98.7/LK97.0/EC87.3）vs DrivoR90.5、SafeDrive89.0、DiffusionDrive87.7、LTF87.4。**Table4 组件** 48.4→+CFN62.9→+Meta-action58.8→+Expert69.1→+Fallback72.5→+Safety Guardrail74.4。**Table5** command55.3/SD learnable67.3/meta3 71.2/meta5 74.4。**Table6 分离/B200 延迟** None66.2/73.4ms、Head72.7/74.8ms、Head+FFN66.2/75.8ms、Decoder74.4/75.7ms。**Table7 CFN Aug vs SimScale vs 无** DrivoR36.5/45.2/47.7、SafeDrive*54.4/62.7/64.5、NaviDrive55.9/62.4/74.4。**Table9–12** SD map w/o69.8 vs74.4；CFN0/30k/65k 55.9/64.0/74.4；fallback max-prob73.9/entropy74.1/Ours74.4；dedicated73.0/generalist71.7/Ours74.4；meta-action accuracy75.6→90.6%。
  - **代码级审计/边界**：`test_navidrive_contract.py` 通过：223 Python/35,597 行 AST、54 YAML safe_load、4 shell；stub torch 导入 `meta_action_labels.py` 验证 `derive_labels([0,0,1,1,0,2,2,2],2)=[1,1,1,2,2,2,2,2]`、pre=0 原样、`_runs`；download/MANIFEST.json 129 archives/780.85GB（annotations0.44GB、cfn_aug_cam3 269.34GB、cfn_aug_cam5 451.11GB、cfn_aug_logs 4.79GB、safety_gt_cfn_aug 13.13GB、safety_gt_navtrain 42.04GB）；docs/install Python3.10+torch2.7.0+MMCV2.1.0 CUDA ops；THIRD_PARTY_NOTICES/README 检查；checkpoint Google Drive 未下载；data release 未下载；宿主 Python3.14 无 torch/MMCV/nuplan/GPU/数据/checkpoint/CARLA；3 前视相机无 LiDAR/radar/6V；论文 CC BY-NC-SA 4.0 非商用；code MIT+第三方/DINOv3/nuPlan/OSM 条款；非 CARLA0.9.16/B2D/Fail2Drive/fixed-rig6V/S5 work-zone/LEAD；**S7/S5 navigation-reasoning/E2E planner/CFN watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线；未实测）。

详见 `notes/ad_models/NAVIDRIVE_NOTE.md`。

## 7ir. 本轮新增：X-MOS（异构跨 LiDAR 移动目标分割；ICRA 2026；多教师传感器感知蒸馏 + 128→16 伪线束课程；MIT 代码沿用 4DMOS 版权；代码级/CPU 合成检查；LiDAR cross-sensor MOS watchlist）

`test_xmos_contract.py` 已运行通过（CPU-only AST/YAML/纯 NumPy 合成检查；无 torch/MinkowskiEngine/GPU/数据/权重/CARLA）：

- **X-MOS: A Heterogeneous Cross-LiDAR Generalization Framework for Moving Object Segmentation**（arXiv **2612.10540v1**，2026-12-07；cs.RO 主类+cs.CV；PDF 9 页/5 图/3 表；paper **arXiv nonexclusive-distrib 1.0** + PDF accepted-version **©2026 IEEE** personal use permitted，其他用途需 IEEE 许可；**2026 IEEE ICRA** DOI **10.1109/ICRA57385.2026.11696227** accepted version；Gyeongsang National University；GitHub **`MinChoi0129/X-MOS`** commit **`f07b6d6f7b897b61da6b988134f3b9a4d0ded4eb`**（2026-11-24 Update citation；前一条 243c279 restructure；**root LICENSE MIT** Copyright (c) 2022 Benedikt Mersch & Cyrill Stachniss 沿用 4DMOS 基线；tree 59 blobs/0.12MB；snapshot `code/` 59 text/code 文件/0.12MB；无 checkpoint/权重/数据））
  - **方法/评测**：**异构跨 LiDAR 移动目标分割（MOS）框架**（非 planner/CARLA 环境）：基于非投影 4D 稀疏点云 **4DMOS**（MinkowskiEngine）；为 HeLiMOS 4 种传感器 **Ouster OS2-128(O)**、**Velodyne VLP-16(V)**、**Aeva Aeries II(A)**、**Livox Avia(L)** 训练 sensor-specific expert teachers；对稀疏 V 用多级自适应 teacher 生成器 pseudo beam-down **128→64→32→16** 线（目标线束 M=[64,32,16]、源簇 K=[128,64,32]、beam 内保留 p=0.5）得 ready-to-learn MP16，再真实 V 微调为 V expert teacher；学生用 MP16 初始化并在全部 4 传感器数据上训练，**传感器类型作为 privileged info**：teacher activator 按样本激活对应 expert teacher；loss `L_total=0.3 L_MOS+0.7 L_KD`、温度 τ=3；最终学生参数量同基线、训练时间约 5–6× baseline；RTX 4090。评测：HeLiMOS 4 传感器 train/val/test IoU/mIoU；Table I 单传感器/分组/All 基线；Table II MLA/学生蒸馏消融；Table III 零样本不微调迁移 Apollo-Southbay（Velodyne VLS-128）、Sipailou Campus（Avia Livox）、SemanticKITTI（Velodyne HDL-64E）。
  - **结果（论文，未实测）**：**Table I 基线 val/test mIoU** Ouster .786/.471（O .706/V .086/Omni .396/A .570/L .523/Solid .547）、Velodyne .508/.286、Aeva .813/.608、Livox .853/.503、Omni .675/.540、Solid .844/.644、**All .831/.670**（O .776/V .386/Omni .581/A .795/L .723/Solid .759）。**Table II 消融** Case008 MLA teacher .644/.634（V test .499）、Case009 random-init+sensor-aware weight transfer .825/.689、**Case010 ours .831/.717**（O .799/V .486/Omni .643/A .824/L .757/Solid .791）、Case011 attention .815/.636、Case012 average .810/.646。**Table III 零样本** Apollo-Southbay Velodyne VLS-128 test .779；Sipailou Campus Avia Livox val .978/test .948；SemanticKITTI Velodyne HDL-64E val .432/test .569（4DMOS 原论文 * .719/.652）。
  - **代码级审计/边界**：`test_xmos_contract.py` 通过：30 Python/2,469 行 AST、16 YAML safe_load、7 shell；配置校验 5_student kd_mode=sensor_aware/lambda_ce .3/lambda_kd .7/temperature 3.0/teacher paths、3 MLA stages distill_chain[128,64,32,16]/stage0/1/2、Velodyne teacher、full_range max_range=-1、baseline/ablation；纯 NumPy `tests/equivalence/make_synthetic_helimos.py` 检查 ray_box=[1,inf,inf]、frame0 scan shapes/moving counts Ouster(46080,3)/611、Velodyne(5760,3)/119、Aeva(10240,3)/564、Avia(5760,3)/126；`datasets/sensors.py` 注册 O/V/A/L index 0/1/2/3、TEACHER_KEYS(O,A,V,L)；Docker CUDA12.8.1+torch2.7.1+patched MinkowskiEngine；无 torch/MinkowskiEngine/kiss_icp/GPU/HeLiMOS/权重/数据/CARLA；论文 IEEE accepted-version 个人使用条款；repo MIT 保留 4DMOS 版权；MOS 感知非 planner/CARLA0.9.16 闭环/S7 fixed-rig 6V+70m LiDAR+5 radar/S5 work-zone/LEAD；**S7/S5 异构 LiDAR 跨传感器 MOS 感知 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线；未实测）。

详见 `notes/ad_models/XMOS_NOTE.md`。

## 7is. 本轮新增：TASC（plan-conditioned 潜视频扩散驾驶世界模型；UniFuture + TATC + SSME；nuScenes/Waymo 视频+深度；Apache-2.0 代码无 trained checkpoint；代码级/CPU 检查；world-model watchlist）

`test_tasc_contract.py` 已运行通过（CPU-only AST/YAML/配置/元数据检查；无 torch/GPU/权重/数据/CARLA）：

- **TASC: Trajectory-Aware Spatiotemporally Coherent Scene Evolution in Plan-Conditioned Driving World Models**（arXiv **2612.08782v1**，2026-12-05；cs.CV；PDF 10 页/5 图/9 表；paper **arXiv nonexclusive-distrib 1.0**；无 venue；comments 10 pages/5 figures/9 tables；Harbin Institute of Technology；GitHub **`Dovisya/TASC`** commit **`a2ac56e2531926f697de4811ac829a4e36ebf039`**（2026-12-05；前一条 a302949 发布 25-frame 网络/训练代码；**root LICENSE Apache-2.0**；tree 87 blobs/6.07MB；snapshot `code/` 83 text/code 文件/0.54MB 排除 4 PNG 图片；无 checkpoint/权重/数据；README 称 trained TASC checkpoints planned for later release；外部 `ckpts/vista.safetensors`/`svd_xt.safetensors`/`open_clip_pytorch_model.bin`/`depth_anything_v2_vitl.pth`+nuScenes 未下载））
  - **方法/评测**：**plan-conditioned 驾驶世界模型**（非 planner/CARLA 环境）：给定单张前视观测帧+稀疏未来 ego 轨迹，联合生成未来 RGB 视频与深度；基于 **UniFuture** 潜视频扩散（Vista/SVD-XT latent backbone、OpenCLIP 条件、Depth Anything V2 深度监督）；**Time-Aligned Trajectory Conditioning（TATC，`trajectory_time_condition.py`）** 把稀疏未来 waypoints 编码为稠密 per-frame motion tokens 注入 temporal attention；**Salient Scene Memory Evolution（SSME，`object_memory_time.py`）** 从 conditioning-frame 提取紧凑 memory slots 并在同一轨迹信号下循环演化；future-slot Smooth L1 监督（`memory_aux_loss_weight=0.1`）；总损失 `L_diff+L_depth+L_mem`；主设置 nuScenes 前视 **25-frame**（1 观测+24 预测，320×576），8 GPUs 默认 torchrun，Python3.9/PyTorch2.0.1/CUDA11.8 + UniFuture 依赖。
  - **结果（论文/README，未实测）**：**Table1 25-frame nuScenes 320×576 FID/FVD/AbsRel/δ1/δ2/δ3** TASC **11.2/78.8/8.689/92.1/97.7/98.9** vs UniFuture 11.8/99.9/8.936/91.4/97.6/98.9；Vista15.5/101.5、Drive-WM15.2/122.7、GenAD15.4/184.0、Panacea17.0/139.0。**Table2 运动/时长** static (698 scenes) UniFuture/TASC FID29.49/29.07、FVD195.8/144.9、PSNR25.51/27.31、SSIM.7701/.8133、LPIPS.148/.120；straight11.2/10.9 FID、102.0/91.6 FVD；turning28.9/28.5 FID、151.8/144.6 FVD；12f11.8/119.9 vs10.7/92.5；25f11.8/99.9 vs11.2/78.8；50f15.7/385.9 vs12.9/228.9。**Table4 模块消融** none11.8/99.9/8.936/91.4、TATC11.5/86.5/8.686/92.2、SSME11.5/84.8/8.893/91.7、TATC+SSME11.2/78.8/8.689/92.1；**Table5 机制** FVD predict memory99.7/static101.0/global traj94.1/ours78.8。**Table6 零样本 Waymo** 160 clips25f TASC FID25.3/FVD351.4/PSNR19.36/SSIM.589/LPIPS.331/AbsRel10.015/δ1 87.91 vs UniFuture28.1/368.4/19.05/.584/.345/10.848/86.62。**Table7–9** fixed25f checkpoint 200 shared frames25f FID/FVD23.57/252.82 vs24.39/286.49；plan adherence 5,369 clips recovered4,218 vs4,085、SA-ADE.29 vs.34、SA-FDE.43 vs.55、N-ADE.0251 vs.0304；counterfactual lateral SA-ADE.55 vs.69、SA-FDE.84 vs1.11、bearing-response error4.00° vs6.25°。
  - **代码级审计/边界**：`test_tasc_contract.py` 通过：75 Python/13,499 行 AST、3 YAML safe_load；配置检查 num_frames=25、trajectory_dim=8、memory_dim=256、memory_aux_loss_weight0.1、OpenAIWrapperVTrajTime、TrajectoryTimeConditioner、ObjectMemoryTimeContextEmbedder、DepthTargetEngine ckpt_path `ckpts/depth_anything_v2_vitl.pth`；`tools/run_train_V_objmem_time.sh` torchrun 8 GPUs 默认+`--finetune ckpts/vista.safetensors`；requirements 检查 deepspeed0.13.1/pytorch-lightning2.0.1/open-clip-torch2.24.0/xformers0.0.20/opencv4.6.0.66/torch-fidelity；README/requirements/LICENSE 检查；无 checkpoint/权重/数据/PNG；宿主无 torch/GPU/nuScenes/CARLA；仅前视生成/深度/plan-adherence 非 planner/CARLA0.9.16 闭环/B2D/fixed-rig6V/S5 work-zone/LEAD；**S7/S5 plan-conditioned driving-world-model watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线；未实测）。

详见 `notes/ad_models/TASC_NOTE.md`。

## 7it. 本轮新增：CoDriveD2T（LLM 协同驾驶决策-轨迹落地；LCDM 距离+制动双安全 + OBA 阶段边界对齐 + STR 残差轨迹精化；CARLA 0.9.10 闭环；CC BY 4.0 abs vs ©2027 AAAI PDF；paper-only；cooperative V2X/LLM watchlist）

`test_codrived2t_contract.py` 已运行通过（CPU-only 读 snapshot/论文/元数据，无代码/CARLA/GPU/权重/数据）：

- **CoDriveD2T: A Decision-to-Trajectory Grounding Framework for LLM-Based Cooperative Autonomous Driving**（arXiv **2612.09397v1**，2026-12-06；cs.RO 主类+cs.MA；PDF 9 页/5 表/6 图；arXiv abs **CC BY 4.0**，PDF 页脚 **©2027 AAAI all rights reserved**（许可提示不一致）；无 venue；Chang'an University/Beihang University/Renmin University/Xreal/University of Wollongong；**paper-only** 无代码/数据/项目 URL，GitHub 检索 CoDriveD2T **0 匹配**（2026-12-16），snapshot 4 元数据文件）
  - **方法/评测**：**LLM 多车协同驾驶 decision-to-trajectory grounding 框架**（非单 ego S7/CARLA0.9.16 环境）：**LCDM** LLM-based Consensus Decision Making（Negotiator-Evaluator + **distance-based safety score** 最小同步 waypoint 距离 sigmoid + **braking-aware safety score** 车辆惯性/制动限制）减少 high-consensus/low-safety 的 false-positive consensus；**OBA** Ordered Boundary Alignment 预测未来 waypoint 序列有序运动学阶段边界（n=3，ρ=1.0）并对齐高层决策语义；**STR** Semantics-guided Trajectory Refinement 注入对齐语义指导、学习 waypoint 级残差 `P_hat=P+delta_P`；PointPillars BEV+导航/ego-state/车间交互语义表示；损失 waypoint+boundary+decision-motion alignment（λ_b=1.0、λ_d=0.5、对齐 T={5,10,15,20}）；输出 20 waypoints@5Hz；V2Xverse 专家轨迹训练，AdamW lr2e-4 cosine，6×RTX4090 batch8/GPU；论文正文未写明具体 LLM 基座/API。评测：**CARLA 0.9.10** 闭环无交通参与者（Table1）/有动态交通参与者含行人骑行者（Table2），三交互场景 IC/LM/LC，指标 DS/RC/IS/SR，baseline VAD/UniAD/TCP/LMDriver/CoDriving/Rule-based/CoLMDriver。
  - **结果（论文，未实测）**：**Table1 无交通 DS/RC/IS/SR** CoDriveD2T 总 **91.87/94.66/0.96/0.84**（IC91.45/93.81/0.96/0.83、LM98.60/100/0.99/0.90、LC75.99/83.23/0.89/0.75）vs CoLMDriver88.53/94.05/0.90/0.80（LC59.21/82.50/0.60/0.50；整体+3.34%、IC+9.38%、LC+16.78% DS）；Rule-based78.38/91.85/0.80/0.72、CoDriving74.13/96.31/0.76/0.57、LMDriver48.83/58.02/0.85/0.20、TCP73.68/90.54/0.82/0.50、UniAD35.17/88.30/0.38/0.11、VAD25.37/75.00/0.33/0.02。**Table2 有交通** CoDriveD2T **79.34/92.08/0.80/0.76**（IC61.32/85.74/0.63/0.56、LM100/100/1.00/1.00、LC68.24/86.56/0.69/0.63）vs CoLMDriver77.09/92.02/0.80/0.63、Rule-based69.71/87.35/0.75/0.57、CoDriving64.50/93.58/0.67/0.47、LMDriver49.95/61.61/0.84/0.13、TCP74.18/91.21/0.82/0.48、UniAD37.13/88.71/0.41/0.11、VAD25.18/75.66/0.31/0.02。**Table3 消融** 47.64/96.43/0.49/0.13→77.29/95.22/0.78/0.65→82.02/92.72/0.84/0.68→90.12/94.62/0.92/0.79→full91.87/94.66/0.96/0.84（+STR +8.1% vs82.02、+OBA +1.75% vs90.12）。**Table4 失败分解（Veh.Coll/Off-road/Timeout/Failure Rate %）** baseline23.42/1.27/25.95/28.48→+LCDM braking-safe9.20/1.23/20.25/20.25→+STR7.36/1.23/16.56/17.18→+OBA2.99/1.20/7.19/16.77。**Table5 效率** CoDriveD2T sim time total/IC/LM/LC 27.56/28.49/26.10/29.13s、params7.94M vs CoLMDriver31.74/32.93/26.80/41.44s、6.35M。
  - **审计/边界**：**paper-only**：arXiv abs/HTML/PDF 无代码/数据/项目 URL；GitHub 检索 CoDriveD2T **0 匹配**（2026-12-16）；snapshot 仅 4 元数据文件；`test_codrived2t_contract.py` 通过；paper abs CC BY 4.0 但 PDF 页脚 ©2027 AAAI all rights reserved（许可不确定性）；外部 CARLA0.9.10/PointPillars/V2Xverse/CoLMDriver 条款独立；LLM 基座/API 未在正文写明；无代码/权重/数据/CARLA/GPU；CARLA0.9.10 多车协同 3 场景非单 ego S7/CARLA0.9.16 闭环/B2D/fixed-rig6V/S5 work-zone/LEAD；**S7/S5 cooperative-driving/LLM decision-to-trajectory grounding watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线；未实测）。

详见 `notes/ad_models/CODRIVED2T_NOTE.md`。

## 7iu. 本轮新增：Policy-Conditioned Future-Failure Monitoring（策略条件化 VRU 短时失败/碰撞监控；ScenarioNet/MetaDrive 500 场景离线分析；arXiv nonexclusive + PDF IEEE/CC BY 4.0；paper-only；VRU safety-monitoring watchlist）

`test_policy_failure_monitor_contract.py` 已运行通过（CPU-only 读 snapshot/论文/元数据，无代码/ScenarioNet/MetaDrive/GPU/CARLA/数据）：

- **Policy-Conditioned Future-Failure Monitoring for Learned Driving Policies in Vulnerable Road User Interactions**（arXiv **2612.24487v1**，2026-12-15；cs.RO 主类+cs.LG；PDF 11 页/6 表/5 图；paper arXiv nonexclusive-distrib 1.0（abs）+ PDF 另有 IEEE 投稿版权转移提示与 CC BY 4.0 页脚；无 venue/comments；Voxar Labs, Center for Informatics, Federal University of Pernambuco, Recife, PE, Brazil；**paper-only** 无代码/数据/项目 URL，GitHub 检索 Policy-Conditioned Future-Failure Monitoring 0 匹配（2026-12-16），snapshot 4 元数据文件）
  - **方法/评测**：离线 policy-conditioned 短时失败/碰撞风险监控分析（非 planner/CARLA 环境）：ScenarioNet 500 个 VRU 交互场景在 MetaDrive ScenarioEnv 执行（491 Waymo Open Motion+9 nuScenes mini）；策略 Tracking controller/BC-Ref（主监控策略）/BC-Default/SAC-250k/CrossQ-250k（各 250k 步 procedural MetaDrive RL 诊断）；161-d 观测/连续动作 [-1,1]^2/~0.1s；H=30 steps≈3.0s current-inclusive 标签 Future failure-30（crash/out-of-road）、Future crash-30（crash）、Composite VRU-risk-30（near-VRU/low-TTC/crash/out-of-road）；特征组仅 current-step：Distance/TTC、Surrogate-kinematics、Context-only、Full-context；gradient-boosted decision-tree monitors；validation-selected thresholds、matched alert budgets 0.20/0.25、scenario bootstrap、event recall/lead、共享场景跨策略标签变化、固定制动诊断。
  - **结果（论文，未实测）**：Table2 episodes Tracking500 .866/.034/.030/.679、BC-Ref500 .866/.030/.026/.687、BC-Default200 .650/.295/.100/.652、SAC-250k200 .195/.510/.090/.127、CrossQ-250k200 .180/.295/.090/.171；Table3 Future failure-30 Full .498/.831/.487/.055/.433/.556/.100/.929/11.308 vs Distance/TTC .244/.608/.206/.070/.139/.400/.224/.929/19.077；Future crash-30 Full .485/.832/.507/.055/.496/.519/.081/1.000/6.692 vs .244/.605/.204/.069/.136/.404/.230/1.000/18.538；Composite Full .782/.835/.692 vs .755/.797/.667；Table4 ΔAUPRC .255/.241；Table5 20% budget Full recall .627/.637 vs .373/.356；Table6 BC-Ref vs BC-Default 200 shared label change .465/.305、Jaccard .273/.358、Spearman .199/.379；Tracking vs BC-Ref .020/.018；制动诊断 arrival .860/route .753 → best-F1 .350/.625。
  - **审计/边界**：paper-only 无代码/权重/数据；`test_policy_failure_monitor_contract.py` 通过；paper arXiv nonexclusive + PDF IEEE/CC BY4.0 混合提示；外部 ScenarioNet/MetaDrive/Waymo/nuScenes 条款独立；离线监控不选动作；标签稀疏/bootstrap 非一致；context-only 含 route progress；较弱 RL 仅迁移诊断；无 online safe-RL/runtime assurance；仅 500 VRU 场景；非 planner/CARLA0.9.16 闭环/B2D/fixed-rig6V/S5 work-zone/LEAD；**S7/S5 VRU 安全监控/策略条件化评测 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

详见 `notes/ad_models/POLICY_FAILURE_MONITOR_NOTE.md`。

## 7iv. 本轮新增：Seoul Drive Model / SDM（真实首尔街道+交通可编程驾驶世界模型；LLM server/client agents + Cosmos3-Nano DiT + Consensus Cache；CC BY-NC-SA 4.0；repo Apache-2.0 占位无代码 Coming soon；programmable world-model watchlist）

`test_seoul_drive_model_contract.py` 已运行通过（CPU-only 读 snapshot/论文 HTML/项目页/仓库元数据，无代码/GPU/资产/视频/CARLA）：

- **Seoul Drive Model: Turning Real-World Streets into Programmable Driving Worlds**（arXiv **2612.11222v1**，2026-12-07；cs.CV；HTML 全文 16 表格标题/18 图标题；paper **CC BY-NC-SA 4.0** 非商用；无 venue/comments；项目页 `https://seoul-drive-model.github.io/`；PDF 31.2MB 未下载/解析，页数未本地核验；KAIST AI/NAVER AI Lab/SNU AIIS；GitHub **`naver-ai/seoul-drive-model`** commit **`c3960c3f899ca1abd4d56d4bce9fb680a6691cb3`**（2026-12-08；root LICENSE Apache-2.0；**占位 repo only**：tree 5 blobs/57.47MB = LICENSE 11,357B+README 3,188B+`assets/sdm_demo.mp4` 48,000,560B+`assets/sdm_preview.webp` 9,291,766B+`assets/sdm_demo_thumb.jpg` 164,017B；README **Code and models: Coming soon**；snapshot 4 元数据文件，未下载资产/视频/权重）
  - **方法/评测**：把真实首尔街道与交通同时 ground 的可编程驾驶世界模型（非 planner/CARLA 环境）：交通仿真世界状态车道级地图/建筑/C-ITS 信号/车辆行人状态；场景初始化自预设 scenario 或街景图（WildDet3D→车道 3D 位姿+地点/时间交通测量）；IDM 跟车+MOBIL 换道+信号/冲突规则；**LLM server agent（Claude Opus）**自然语言 what-if→可执行 simulator 程序，self-feedback 最多 5 轮；**client agents（Gemma-4-31B）**仅凭局部观测驾驶 ego/事件附近车辆产生未脚本化反应；**Cosmos3-Nano DiT** 生成器（Qwen3-VL-8B 架构 towers 36 blocks/hidden 4096；Wan2.2 causal 3D VAE 48 latent channels/4× temporal/16× spatial，77 帧 10fps 1280×720→20 latents），条件为 abstract state video `A_q` + SAM3-masked depth-warped street-view `W_q` + references `R_q` + history `H_q`，Temporal RoPE/相机轨迹 embeddings，35 diffusion steps guidance 7；**Consensus Cache `C=({E_j},K)`**：box-guided object warping（SAM3 分割、depth lift、3D box 对齐、box 坐标彩色点 splat 到任意视角）+ scene frame `K` 共享 RoPE；训练 29,222 视频（Seoul 40%+nuScenes/Argoverse2/Waymo 20% each），20K iters batch32 16×H100 lr5e-5；nuScenes-Ref-Bench 与 Seoul-Request-Bench（D1 Event/D2 Causal/D3 Physical，L1/L2/L3）。
  - **结果（论文/HTML，未实测）**：Table1 nuScenes-Ref-Bench SDM FID19.38/FVD132.9/PSNR20.90/SSIM.659/LPIPS.285/RotErr1.39/TransErr3.9/LET-APL.144/LET-AP.232/LET-APH.202/F1.683/Cat.Acc..853/x-err.381/ReID-pair.728/ReID-vsGT.630 vs MagicDrive-V2 33.55/261.4/16.25/.565/.466、HorizonDrive30.36/205.9/17.04/.562/.447、Seoul World Model43.12/371.9；Table2 w/o abstract state 24.25/170.6、w/o warp 19.62/141.8、w/o reference24.51/168.5、w/o cache31.10/251.2、w/o scene frame31.05/243.3；Table3 Seoul-Request-Bench SDM .781/.762/.633 vs Cosmos3-Nano .529/.594/.383、Wan2.2 .506/.489/.352、LTX2.5 .457/.505/.293、CogVideoX1.5-5B .422/.389/.175；Table4 Centralized LLM .656/.660/.509、w/o self-feedback .647/.644/.517、Rule-based .425/.473/.305；Table5 L1/L2/L3 SDM D1 .909/.679/.752、D2 .846/.762/.604、D3 .890/.368/.637；Table6 object warp mPSNR17.00 vs16.39；Table7 self-feedback 0→5 .647/.644/.517→.781/.762/.633→9 .775/.748/.628。
  - **审计/边界**：repo 占位仅 README/LICENSE/3 媒体资产，code/models Coming soon，无代码/权重/数据；`test_seoul_drive_model_contract.py` 通过；paper CC BY-NC-SA 4.0 非商用；repo root Apache-2.0 占位；Seoul street-view 数据研究许可+首尔公共地图/信号/交通数据+nuScenes/AV2/Waymo/OmniDreams/Cosmos3-Nano/Wan2.2/Gemma/Claude 条款独立；需城市专属数据，WildDet3D 漏/假框可致车辆突兀出现/消失，逼真合成视频滥用风险；16×H100；非 planner/CARLA0.9.16 闭环/B2D/fixed-rig6V/S5 work-zone/LEAD；**S7/S5 programmable traffic-world-model/what-if scenario-rendering watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

详见 `notes/ad_models/SEOUL_DRIVE_MODEL_NOTE.md`。

## 7iw. 本轮新增：NavHumans（安全关键行人-自车冲突 3DGS 场景生成 + 277 场景闭环后训练/评测 benchmark；CC BY 4.0；paper-only；VRU safety-critical scenario watchlist）

`test_navhumans_contract.py` 已运行通过（CPU-only 读 snapshot/论文 HTML/元数据，无代码/WorldEngine/NAVSIM/3DGS/GPU/CARLA/数据）：

- **NavHumans: Safety-Critical Pedestrian Scenarios for Post-Training and Closed-Loop Evaluation**（arXiv **2612.24126v1**，2026-12-15；cs.CV；HTML **7 表/10 图**；paper **CC BY 4.0**；无 venue/comments；PDF content-length 26,716,844B 未完整下载，页数未本地核验；Qualcomm AI Research, Netherlands + Technical University of Munich；**paper-only** 无代码/数据/项目 URL，GitHub 检索 NavHumans **0 匹配**（2026-12-16），HTML 的 HuggingFace 链接 `nvidia/PhysicalAI-WorldModel-Synthetic-Autonomous-Driving-Scenarios` 为外部参考数据 [25] 非 NavHumans 发布，snapshot 4 元数据文件）
  - **方法/评测**：WorldEngine 的 NAVSIM navtest rare-event 子集 288→**277 有效场景**（11 因自车静止/密集交通排除），**24 个 hard 场景制动时间 <3s**；LHM++ 3DGS/SMPL 人体重建 + GENMO 文本驱动动画；程序化行人轨迹与原始 ego 轨迹相交，运动学放置/运动/**可行性检验**（冲突/制动响应/无碰撞可避让）+ 对比度匹配/阴影投影；**event-centered closed-loop (EC-CL)**：行人首次位移 ≥0.25m 帧 `t_e`，窗口 `[t_e−1.5s, t_e+4.5s]`，反应式 IDM 其他车辆，指标 H-Collisions/PDMS/TTC/Progress，任何行人接触自动 at-fault，WorldEngine/EC-CL 乘性 progress gate；Table7 对比 NAVSIM v1 固定 4s/WorldEngine 固定窗。后训练：VADv2/DriveVLA-W0 1k 生成+441 原；AutoVLA 4,398 生成（GRPO 过滤）+1,388 原；视觉编码器冻结；VADv2 8,192 词表轨迹 PDM 子分数+BCE 头；DriveVLA-W0 Emu3 冻结 VLM+flow-matching expert pseudo-GT+8 候选奖励加权；AutoVLA 全 LM SFT+rank-16 LoRA GRPO（16 候选碰撞惩罚）；WorldEngine/MTGS 3DGS 渲染/LQR 运动学自行车/2Hz 0.5s；补充 10Hz Alpamayo1.5（1,026 生成+1,182 原生 20 epochs）。
  - **结果（论文，未实测）**：Table2 H-Collisions%/PDMS/TTC/Progress 277/24 hard：VADv2 28.88/33.99/61.01/15.15 → **7.22/53.92/90.97/12.45**（hard 50.00/29.89/41.67/15.89→20.83/48.33/75.00/15.17）；DriveVLA-W0 47.29/12.29/36.75/10.38→**20.14/41.56/71.55/19.01**（hard 62.50/7.70/20.83/6.15→42.50/37.89/51.67/18.28）；AutoVLA 58.19/10.84/30.25/8.93→**43.83/18.38/43.10/11.20**（hard 79.17/8.59/15.83/9.27→41.67/29.63/50.00/14.62）。Table3 生成消融（VADv2 1k）：baseline 28.88/33.99/61.01/15.15、random 13.36/47.40/83.39/10.74、no feasibility 8.30/50.45/87.73/10.53、ChatSim-style 14.80/48.69/75.81/13.60、**Ours 7.22/53.92/90.97/12.45**。Table4 无插入行人同 277 场景 PDMS/Collisions%/TTC/Progress：VADv2 65.59/5.42/90.61/54.23→65.54/3.61/92.78/39.10；DriveVLA-W0 45.57/14.44/83.39/42.57→**68.42/2.53/95.31/56.33**；AutoVLA 51.77/9.39/88.09/48.73→58.38/7.58/89.89/51.81。Table5 10Hz Alpamayo1.5 H-Coll/PDMS：interp 277 41.16/15.81→40.07/16.76；native 240 51.25/14.70→49.17/18.60。Table6 检测：Qwen2.5-VL-3B 277/277；AutoVLA base 190→ft 192/277。
  - **审计/边界**：paper-only 无代码/数据/权重；`test_navhumans_contract.py` 通过；paper CC BY 4.0；外部 NAVSIM/WorldEngine/MTGS/LHM++/GENMO/ChatSim/PhysicalAI-Synth/planner checkpoints 条款独立；单行人预定义非反应、无多行人/行为模型；3DGS/NAVSIM 非 CARLA；10Hz 域差；非 planner/CARLA0.9.16 闭环/B2D/fixed-rig6V/S5 work-zone/LEAD；**S7/S5 VRU/pedestrian 安全关键场景生成/闭环评测 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

详见 `notes/ad_models/NAVHUMANS_NOTE.md`。

## 7ix. 本轮新增：BADAS-3-Edge（29.1M 因果 ViT-S 蒸馏自 1.04B BADAS-3.0；KV cache+双相移流 8Hz/1GB NPU；碰撞风险/6 候选轨迹+selector/pose/speed；CC BY 4.0；hosted model 无权重/代码；edge-world-model watchlist）

`test_badas_3_edge_contract.py` 已运行通过（CPU-only 读 snapshot/论文 PDF/HTML/元数据，无代码/模型/权重/NPU/GPU/CARLA）：

- **BADAS-3-Edge: A Driving World Model That Runs on the Dashcam**（arXiv **2612.25011v1**，2026-12-15；cs.CV 主类+cs.CL；PDF **23 页/32 表/7 图**；paper **CC BY 4.0**；无 venue/comments；Empiric Earth；**paper-only/hosted model** 无代码/数据/项目 URL，GitHub 检索无匹配（1 个无关仓库，2026-12-16），论文明确学生以 hosted model 提供、权重未发布，snapshot 4 元数据文件）
  - **方法/评测**：教师 **BADAS-3.0 1.04B** 四类输出（碰撞风险、6 候选轨迹+selector、ego pose、速度）蒸馏到 **29.1M**（部署 29.13M=28.25M trunk+heads+0.59M risk memory+0.29M selector；另 8.7M MotionStream CPU 2Hz→37.8M 栈）；单前视 **128×128** 8fps、m=2 tubelet→64 个 16×16 patch→width 384；**12 层 causal ViT-S**（6 heads/RoPE/8-tubelet 512-token 窗口），主干初始化自 ViT-S Nexar World Model（20M dashcam 视频）；输出 risk head（注意力池化+8-tick memory）、trajectory head 6 条 64 点/6.4s 候选（acceleration/curvature rollout）+head 分类器与 **K-way selector**（读取 risk logit/readout）、pose head、speed head（GPS/IMU 标量优先/camera fallback）。蒸馏：教师 1.04B 在 256px 对 **221,572 流/5.84M ticks**（Nexar 166,238+NVIDIA PhysicalAI 39,049/196 reconstruction+16,089 旧语料）跑一次；risk `(1−λ)BCE(z,y)+λBCE(z,p_T)` λ0.7；轨迹/控制/log-speed/pose Huber；候选 KL；GT 覆盖/教师置信错误 mask；1−CKA 对齐 trunk/block2/5/8；约 **259,000 trunk steps**；末尾 3×3,000 步带 cache 序列训练。流式：KV cache 7 旧 tubelet（448 token）+新 64 token=**2.35 GMACs/step**（全窗 14.04），cache 16-bit 8.3MB；两相差 1 帧共享权重流 `r=P*f/m=2*8/2=8Hz`，每 125ms tick 一个输出。评测：Kaggle 1,344 clips（672 正）、long-tail 884/435 正/10 组、DAD/DoTA/DADA-2000；轨迹/pose/speed nuScenes/AV2 TbV/Waymo/PhysicalAI gold-eval-644/chunk99/Nexar/KITTI/NVIDIA-native；DCA-Bench 100 真实 crash 重建；Euro NCAP 356 crash/no-crash pairs CARLA 渲染；RV1126B Link dashcam 1GB NPU RKNN fp16/int8、AGX Thor/Orin/Orin Nano TensorRT；60min 持续运行。
  - **结果（论文，未实测）**：Table1 whole/stream Kaggle mAP@TTA **0.933/0.901**、Kaggle AP .889/.868、long-tail AP .981/.975、mTTA 1.18/.88s、alert .88/.77；teacher .949/.898/.995/1.51/.97；Flash-Lite 22M .933/.876/.984/1.46/.86；Cosmos-R2 2B .889/.778/.941/1.10/.49。Table2 minADE6/selected ADE@6.4s：student gold 1.26/3.50、nuScenes 1.14/2.92、AV2 1.22/3.03、Waymo 1.01/2.96；teacher 0.93/2.70、0.90/2.62、1.01/2.87、1.00/2.73；Alpamayo1.5 0.95/2.08 native、2.12/4.40 nuScenes。Table3：12L cached two streams **80.1ms/8 outputs/s/fits 57.0+12.9MB**；12L window 185.4ms/5.39/no；Flash-Lite2.0 1601.3ms/0.62/no；teacher 不能跑。Table15 95%CI：whole mAP .933[.917,.948]/long-tail AP .981[.974,.988]/mTTA 1.18[1.11,1.25]；stream .901[.879,.922]/.975[.966,.983]/.88[.82,.96]。Table26 DCA/NCAP/false brake：K-way GPS **42/0.143/0.0**；camera speed K-way 45；teacher 54/0.296/0；Alpamayo1.5 11.3/0.171/0.4；full brake 98/1.0/100；recorded driver 45。Table28 DCA/NCAP pairs75/150/points/corridor exit%：K-way **42/71/67/0.143/13.6**；mean six **21/15/14/0.046/9.6**；random 26.3/31/28.3/0.074/17.5；slowest 59/125/103/0.221/32.0；oracle 60/130/143/0.221/0。Table31 Jetson Thor/Orin/Orin Nano student 8.3/15.0/24.9ms vs teacher 74.9/228.8/676.5ms（9.0/15.3/27.2×）。Table32 cached tick fp16 81.2ms vs int8 54.5ms；12L window int8 153.1ms 全 >125ms。60min 28,800 ticks 无 >125ms；median 80.79ms（重复 80.58/80.59）、p99 84.19、worst 112.65 冷启动；MotionStream 96.54；峰值 338MB resident；2.92W/0.365J output（idle 0.155J）；risk logit MAD .0144/27,526 alert 一致；360p ISP 后 frame-to-alert ≥约 86.5ms 不含 ISP capture；预生成 patch tensor 125ms 时钟。
  - **审计/边界**：paper-only/hosted model 无代码/公开权重；`test_badas_3_edge_contract.py` 通过；paper CC BY 4.0；外部 Nexar/NWM/NVIDIA PhysicalAI/BADAS/nuScenes/AV2/Waymo/KITTI/DCA/EuroNCAP/Alpamayo/Qwen-Drive/SimWAM/Rockchip/Jetson/TensorRT/RKNN 条款独立；6k pilot（~2% recipe）/1–3 seeds、开环 DCA/Euro NCAP（CARLA 渲染非闭环）、单前视 128px 非 fixed-rig6V；hosted 权重未发布；非闭环 planner/CARLA0.9.16/B2D/S5 work-zone/LEAD；**S7/S5 edge-world-model/dashcam ADAS 效率 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

详见 `notes/ad_models/BADAS_3_EDGE_NOTE.md`。

## 7iy. 本轮新增：DRUM（面向鲁棒驾驶感知的稠密可靠性利用模块；ARA R=7 潜在区域 + RFA 区域池化 + SGN 独立非竞争 sigmoid 门控融合；AAAI 2027；paper CC BY 4.0 / repo CC BY-NC-SA 4.0；代码级/CPU 检查；perception robustness watchlist）

`test_drum_contract.py` 已运行通过（CPU-only AST/runpy/静态/纯 Python 门控语义检查，无 torch/GPU/数据/CARLA）：

- **DRUM: Dense Reliability Utilization Module for Robust Autonomous Driving Perception**（arXiv **2612.24207v1**，2026-12-15；cs.CV；**AAAI 2027**；PDF **27 页**；HTML 正文 7 表/2 图+附录 19 表/4 图；paper **CC BY 4.0**；作者 Junhyung Kim、Mingu Kang、YunSeok Choi（Sungkyunkwan University；Seoul National University）；项目页 `https://bellissimo-ai.github.io/DRUM-page/`；GitHub **`Bellissimo-AI/DRUM`** commit **`a8a19853f1da97cd73501d6c7e00804b3a410535`**（2026-12-02）；**root LICENSE CC BY-NC-SA 4.0** Copyright 2026 The DRUM Authors（非商用/ShareAlike）+ NOTICE BEVDepth MIT/aiMotive dev-kit CC BY-NC-SA 4.0；tree 79 entries/60 files=54 text/code+6 images；snapshot `code/` 54 text/code 文件/355,714B（0.34MiB）排除 6 图片+root 6 元数据文件；无 checkpoints/weights/datasets）
  - **方法/评测**：感知层 LiDAR-相机 BEV 可靠性门控融合模块（非 planner/CARLA 环境）：**ARA** 在降采样 BEV 网格（`gate_stride=2`）软分配到 **R=7** 个可学习潜在可靠性区域（区域 query 相似度归一化+softmax）；**RFA** 区域内汇聚模态特征；**SGN** 预测每模态/通道/区域**独立非竞争 sigmoid 门**（可选竞争 softmax 基线），双线性上采样稠密 BEV 图调制后融合 `fusion_conv(cam_transform(cam_bev*G_cam)+lidar_transform(lidar_bev*G_lidar))`；总损失 `L=L_task+λ_ent L_ent+λ_bal L_bal`（熵目标 0.6 log R；load-balance CV）；BEVDepth 相机分支+稀疏 LiDAR 编码器+轻量 BEV ResNet-18/SECONDFPN+CenterPoint-style 检测头。配置 `use_gating=True`、`gate_regions=7`、`gating_lambda=1.0`、`depth_lambda=3.0`、`final_dim=(704,1280)`、H=704/W=1280、6 相机名、`use_cam/use_lidar/use_radar=True`、`lidar_input_channels=8`、`precision=32`、`devices=4` DDP、`batch_size=1`、`lr=3e-4`；README Python3.8/PyTorch1.9/CUDA11.1 + `mmcv-full==1.6.2`/`mmsegmentation==0.28.0`/`mmdet==2.25.1`/`mmdet3d==1.0.0.rc4` + CUDA `voxel_pooling_ext`。评测 aiMotive（4 场景，3 seeds 41/42/43）+ corner cases MB/OE/UE/LF + >75m + nuScenes val + 门控诊断/消融/开销延迟。
  - **结果（论文/README，未实测）**：Table1 aiMotive overall all-point/11-point AP **DRUM 69.1/67.6** vs HyperDUM 66.7/66.0、BEVFusion 65.7/64.8（Highway76.7/74.9、Urban67.2/66.9、Night75.7/74.3、Rain51.3/51.4）。Table2 corner mean **68.6/67.3** vs HyperDUM 65.2/64.6、BEVFusion 63.8/62.8（MB68.9/67.5、OE68.9/67.5、UE68.8/67.4、LF67.7/66.9）。Table3 >75m **52.2/52.7** vs HyperDUM 46.5/48.3（rain59.7/60.2）。Table4 消融 full69.1/68.6/52.2；w/o sigmoid67.5/67.1/49.5；w/o ARA66.5/65.9/49.1；w/o region bottleneck66.8/66.5/47.4；w/o L_ent66.4/66.0/51.2；w/o L_bal67.0/66.3/49.9。Table5 sigmoid vs softmax clean69.1/67.6 vs67.5/66.6；MB+LF+rain51.6/52.1 vs47.9/49.6。Table6 nuScenes mAP/NDS **70.9/72.9** vs BEVFusion reported68.5/71.4/retrained69.2/71.9/HyperDUM67.8/71.0（单 run 无 ensemble/TTA）。Table7 aiMotive DRUM ΔFLOPs258.08M/ΔParams0.93M/**121.2ms** vs HyperDUM111.84M/1.15M/134.6ms；nuScenes0.127B/1.393M/**232.0ms** vs SparseFusion0.256B/0.361M/238.1ms、GAFusion1,138.924B/9.301M/450.1ms。门控诊断 camera gate0.49→0.17（blur）、LiDAR0.505→0.438（fog），局部 blur camera gate区域内-47%/区域外-2%（AP掉0.8 vs BEVFusion3.3）。
  - **代码级审计/边界**：`test_drum_contract.py` 通过：47 Python/**8,141** 行 AST（349 函数/35 类）、config runpy、requirements `torch==1.9.0+cu111`/`torchvision==0.10.0+cu111`/`pytorch-lightning==1.6.0`/`numpy==1.23.5`/`kornia==0.6.1`、setup `voxel_pooling_ext` CUDA/Cpp、静态 DRUMFuseLayer/BEVDepthLiDAR/training、纯 Python gate/softmax 语义；**代码差异**：默认 `use_radar=True` 的 `concat_lidar_radar` 把 aiMotive 前后 2 个 radar 并入 8 通道 LiDAR 云而论文只提 LiDAR-相机且未讨论 radar；`camera_loader.py` left/right 图设 None 而 config 列 6 个 CAM_* 名/docstring 写四相机/两雷达/一 LiDAR；`utils/features.py` import 不存在 `exps.mm_training_aim`/`exps.conf_aim`；无 checkpoint/权重/数据；旧栈/CUDA 扩展；宿主无 torch/mmcv/mmdet/mmdet3d/GPU/数据/CARLA；repo 非商用 CC BY-NC-SA；仅感知层，非 planner/CARLA0.9.16 闭环/B2D/fixed-rig6V/S5 work-zone/LEAD；**S7/S5 感知鲁棒性/可靠性门控融合 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

详见 `notes/ad_models/DRUM_NOTE.md`。

## 7iz. 本轮新增：Distributional Neural CBF Safety Filter（分位数回归分布化 Neural CBF 安全过滤器；GM/Caltech；合成环道 + WOSAC SMART/CAT-K；arXiv nonexclusive-distrib 1.0；paper-only；safety-filter watchlist）

`test_neural_cbf_contract.py` 已运行通过（CPU-only 读 snapshot/论文 HTML/PDF/元数据，无代码/WOSAC/SMART/CAT-K/GPU/CARLA/数据）：

- **Distributional Safety for Autonomous Driving via Neural Control Barrier Functions**（arXiv **2612.23407v1**，2026-12-14；cs.RO 主类+cs.LG；PDF **31 页/5 表/6 图**；paper **arXiv nonexclusive-distrib 1.0**；无 venue/comments；作者 Gilbert Bahati（gbahati@caltech.edu）、Paul Vernaza、John Lathrop、Eric M. Wolff（@gm.com；贡献在受雇 GM 期间完成；General Motors）；**paper-only** 无代码/数据/项目 URL，GitHub 标题检索 **0 匹配**（2026-12-16），snapshot 4 元数据文件）
  - **方法/评测**：面向随机动力学/不确定性下 IL 驾驶策略的分布化 Neural CBF 安全过滤器（非 planner/CARLA 环境）：既有 Neural CBF 假设确定性并用 L2 拟合未来最小安全裕度，随机系统中 L2 学到条件均值不能约束稀有碰撞尾部；作者用**分布分位数回归（pinball loss）**拟合未来最小安全裕度 `B_hat` 的 q 分位数（q 越小越保守/干预越多）。**bootstrap 偏差**：直接用悲观 bootstrap `B_θ(x_T)` 做 pinball 目标会有偏且越 rollout 越保守；解决方案是估计全分位数网格/类别 barrier 分布并抽公平 bootstrap 样本。过滤 rollout 从基础策略采样满足 `B(F(x_t,u),q)≥ρB(x_t,q)` 的动作；可行性用确定性运动学自行车近似 ego、他车恒速/MAP 预测，策略在随机动力学 rollout。WOSAC barrier：类别分布 120 bins `[-5,10]m`（0m 有 bin 边界），`q=0.01`，32 continuation 分位中点，`λ=0.1/s`（γ≈0.951），`Δ=0.5s`（2Hz）、8s rollout T=16 ticks；`h(x)` 为 ego 与 50m 内最近 16 辆车最小带符号多边形距离（上限 10m）；**只计车辆-车辆对、也只过滤车辆；行人/骑行者仍观测但跟随未过滤基础策略采样**。实验：合成环道多智能体（self-play RL generalist 基础策略代理 IL；随机急刹司机）+ **WOSAC validation**（~487k train/44k val/test，仅 val；冻结 SMART，CBF 只训练 barrier；对比未过滤 SMART/L2/SPACeR/Spiced Self-play，SMART 训练 CBF **零样本迁移 CAT-K**；alpha sweep、策略迁移、R1–R4 消融）。
  - **结果（论文，未实测）**：Table1 合成环道 collisions/off-road/hard-brakes/interventions per km-event、总里程1000km、延迟：未过滤 **56.8/132.2/7.654/–/157.6/–**；**Ours q=0.001 1372.7/35.1/3.413/0.73/155.7/565ms**（约 24× 碰撞事件间隔）；q=0.01 1147.1/29.0/3.632/0.99；q=0.1 817.2/24.9/3.677/1.14；q=0.5 644.3/23.6/3.651/1.18；L2 667.6/24.4/3.747/1.09；MAP+L2 721.5/25.4/3.760/1.02；Naive q=0.01 0.4/0.2/0.017/0.00/1.2（持续干预且不防碰撞）；MC nominal454.2/18.6/4.926/0.39/2732ms、pessimistic1793.4/27.0/4.778/0.41/3533ms。Table2 WOSAC val 未过滤 SMART 全碰撞 **4.56%**/car-car3.15%/car3.60%/ped19.86%/bike11.18%，realism.768/minADE1.307；**Ours 全1.67%（−63.3%）/car-car0.047%（−98.5%）/car0.524%（−85.4%）/ped19.78%/bike11.11%，realism.771/minADE1.328/干预0.78%**；L2 全1.76%/car-car0.103%/干预0.67%。零样本 SMART CBF→CAT-K：未过滤全3.17%/car-car1.50%/car2.03%/ped21.20%/bike12.38% → Ours 全1.90%/car-car0.114%/car0.661%/ped21.29%/bike12.55%，干预0.77%；L2 全1.93%/0.137%。Table3 alpha sweep L2 α0.05 459.2 vs Ours q=.001 α0.05 1426.6 km/collision；α0.01 3133.2；α0.2 232.1。Table4 策略迁移 generalist56.7→L2 668/q=.001 1530；fine-tune control428→L2 1425/q=.001 3213；no-comfort412→1222/2235；aggressive450→1259/3883。Table5 消融 R1 L2 1.79/0.088、R2 quantile grid1.77/0.081、R3 categorical1.71/0.046、R4 R3+map Ours1.72/0.052/干预0.77%。
  - **审计/边界**：paper-only 无代码/权重/数据；`test_neural_cbf_contract.py` 通过；paper arXiv nonexclusive-distrib 1.0；外部 WOSAC/SMART/CAT-K/SPACeR/Spiced Self-play/Waymo 条款独立；策略迁移仅同基础策略相关微调变体，不证明任意控制器/交通分布；避碰与越野/急刹/舒适性权衡；WOSAC 总体 realism 变化小但分项/minADE 回退；self-play 过滤所有受控 actor vs 真实仅 ego 过滤部署有差距；**WOSAC barrier 只计/只过滤车-车碰撞，行人/骑行者和骑行者碰撞率~19.8%/11.1%几乎不变，不是 VRU/施工区安全过滤器**；仅 WOSAC validation；非 planner/CARLA0.9.16 闭环/B2D/fixed-rig6V/S5 work-zone/LEAD；**S7/S5 safety-filter/safe-control watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

详见 `notes/ad_models/NEURAL_CBF_NOTE.md`。

## 7ja. 本轮新增：Cross-Vehicle Lateral Path-Tracking Controller Benchmark（跨车型低层横向路径跟踪控制器基准；Unity+NWH 10 控制器×2 车型×7 路线×4 速度=1,680 trials；完成率/RMSE/转向振荡/50ms 计算预算/终点 gate；CC BY-SA 4.0；paper-only；低层控制器验证 watchlist）

`test_lateral_controllers_contract.py` 已运行通过（CPU-only 读 snapshot/论文 HTML/PDF/元数据，无代码/Unity/NWH/GPU/CARLA）：

- **Cross-Vehicle Benchmarking of Lateral Path-Tracking Controllers for Autonomous Driving: Tracking Accuracy, Steering Oscillation, and Computational Feasibility**（arXiv **2612.24035v1**，2026-12-15；cs.RO 主类+eess.SY；PDF **11 页**；HTML **12 表（I–XII）/4 图**；paper **CC BY-SA 4.0**；无 comments/venue；作者 Le Yuan、Liguo Zhou*（通讯）、Alois Knoll（TUM；Huaibei Normal University）；**paper-only** 无代码/数据/项目 URL，GitHub 精确标题检索 **0 匹配**（2026-12-16），snapshot 4 元数据文件）
  - **方法/评测**：Unity + NWH Vehicle Physics 低层横向路径跟踪控制器跨车型基准（非 planner/CARLA 环境）：统一复现 10 控制器（Xu LQR、Seiffer Stanley、Matute STSMC、Emirler PID、Samak POP、Yim LQR2、Yim LQR4、Samak PID、Honda SVG-MPPI、Falcone LTV-MPC）；pickup 4200kg/yaw inertia≈19000kg·m²/CoM1.555-1.555m/后前转向比-0.5 vs sports car 1485kg/2100kg·m²/1.217-1.446m/转向比0；等效侧偏刚度 Cf/Cr pickup 全速度181.7/259.4，sports 30/60/90/120=120.3/287.4、147.3/186.7、156.9/171.5、161.3/167.0 kN/rad；7 路线（Straight500m、Straight left/right1237.8m/R800m、Rounded rectangle6626.5m、Double loop10653.1m、Single lane shift800m、S-bend2690.6m/R300m）；4 目标速度 30/60/90/120 km/h×3 重复=1,680 trials（84/控制器/车型，840/车型）；控制周期 0.05s(20Hz)、物理 0.01s、平面道路/给定参考路径/仿真状态；评分起点横向偏移1m；完成要求质心正向过终点且在 4.0m gate 内；指标完成/终止、完成 trial 横向 RMSE、直线 4–14s 转向/航向振荡（峰峰值/反向率）、控制器调用 T95/中位/P95 vs 50ms 预算、超时终点 gate 偏移。
  - **结果（论文，未实测）**：完成率 pickup **508/840=60.5%** vs sports **798/840=95.0%**；30km/h 208/210 vs 210，120km/h 54 vs 174；Xu LQR/Seiffer Stanley 均 84/84；双环最低 64/120 vs 111/120；Honda SVG-MPPI 21/84 vs 84/84 但全部完成 trial T95>50ms（中位 **250.42/255.59ms**，约5×周期）；Falcone LTV-MPC 42/60（sports 90/120km/h QP Hessian symmetry exception 3/21 次）；Yim LQR4 pickup 90/120km/h 各21次固定转向比侧滑不可行；完成后且 T95≤50ms：**487 pickup(58.0%)/714 sports(85.0%)**。Table V 中位 P/S：Xu LQR RMSE .119/.106m T95 .02/.02ms miss0%；Seiffer .086/.066m；Matute67/66 .446/.183m T953.73/3.86ms；Emirler42/84 .078/.122m；Samak POP42/84 .077/.087m；Yim LQR2 21/84 .071/.095m；Yim LQR4 42/84 .072/.077m；Samak PID63/84 .156/.262m；Honda21/84 .067/.073m T95250.42/255.59ms 100% miss；Falcone42/60 .072/.065m T95.47/.59ms。Table VIII 直线转向振荡：Samak PID 90km/h pickup **2.11°** vs sports **18.06°**（反向率~0.50 vs~6.63/s）；Emirler sports90 18.00°(~8.78/s)；Yim LQR2 sports90 15.98°（航向误差幅值10.64°）；30km/h Emirler33.20°/31.27°；Xu/Seiffer sports90<.01°。Table X 配对 RMSE：Xu28cells/26lower/-10.3%、Seiffer28/28/-25.3%、Matute20/15/-43.9%、Emirler14/0/+48.4%、Samak POP14/8/-3.3%、Yim LQR2 7/7/-19.0%、Yim LQR4 14/14/-30.0%、Samak PID21/4/+33.0%、Honda7/7/-16.2%、Falcone14/14/-24.4%；both cells 69/70@30→16/70@120（all167/2/98/13）。Table IX pickup incomplete332（vehicle envelope231/tracking50/timeout9/LQR4 slip42）；sports incomplete42（tracking12/timeout6/Falcone QP24）。Table XII 15 超时均100% projected progress 但越4.0m gate（pickup Yim LQR2 Straight60 7.225–7.324m、Single lane shift60 7.572–7.642m、Matute120 4.099–4.100m；sports Matute120 4.908–4.909/5.886–5.887m）。
  - **审计/边界**：paper-only 无代码/数据/Unity 工程；`test_lateral_controllers_contract.py` 通过；paper CC BY-SA 4.0（ShareAlike）；外部 Unity/NWH 与源控制器实现/文献条款独立；Unity/NWH 平面道路/给定参考路径/仿真状态，实车需验证轮胎-路面/转向执行器/状态测量；pickup 固定侧偏刚度（30/40km/h 标定）vs sports 按速度标定混杂配置与标定；转向振荡仅直线4–14s窗口；计时在记录的 Unity Editor 主机；每条件3次固定配置；数值复现原实验不在范围；仅10控制器/2车型/7路线/4速度；非 planner/CARLA0.9.16 闭环/B2D/fixed-rig6V/S5 work-zone/LEAD；**S7/S5 低层横向控制器选择/验证 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

详见 `notes/ad_models/LATERAL_CONTROLLERS_NOTE.md`。

## 7jb. 本轮新增：Argonaut（证据感知多模态自然语言自动驾驶场景挖掘；LLM 查询规划 + 33 原子函数符号匹配 + VLM 视觉推理；AV2 Scenario Mining Challenge 1st Log BA/HOTA-Track；CC BY 4.0；项目页 Code Coming Soon；scenario-mining watchlist）

`test_argonaut_contract.py` 已运行通过（CPU-only 读 snapshot/论文 HTML/PDF/项目页/元数据，无代码/Argoverse/VLM API/GPU/CARLA）：

- **Argonaut: Evidence-Aware Multimodal Scenario Mining for Autonomous Driving**（arXiv **2612.23374v1**，2026-12-14；cs.CV 主类+cs.ET；PDF **39 页**；HTML **8 表/6 图**；paper **CC BY 4.0**；arXiv 无 comments/venue；项目页 `https://michigan-traffic-lab.github.io/Argonaut/` 称 CVPR 2026 Argoverse 2 Scenario Mining Challenge；作者 Zhijie Qiao、Xiangzhong Ye、Kunda Yang、Jiawei Wang*（通讯）、Henry X. Liu*（通讯）（University of Michigan 土木与环境工程系/交通研究所）；**paper/project-page only** 无代码 repo，项目页 **Code (Coming Soon)**+demo，论文称源码将在发表后公开，GitHub 检索 Argonaut/Evidence-Aware Multimodal Scenario Mining **0 匹配**（2026-12-16），snapshot 4 元数据文件）
  - **方法/评测**：证据感知多模态自然语言场景挖掘框架（非 planner/CARLA 环境）：LLM query planner 判断查询所需证据并路由：① **Symbolic matching** 结构化证据（actor motion/map geometry）转成 33 个预定义原子函数（mobile/acceleration/braking/turning left-right/U-turn/left-right lane change/nudge left-right/stopped/parked/near intersection 等）的逻辑组合，在 3D tracks/HD maps 上确定性求值，可选 BEV verification 剔除假阳性；② **Visual reasoning** 视觉证据（外观/场景上下文）用 VLM 直接在相机画面定位事件并把 actor 链到 3D tracks，支持前视/全相机选择；上游 perception/tracking 提供 3D tracks/actors；输出匹配日志/事件时间戳/参与 actor 3D 轨迹。评测 CVPR 2026 Argoverse 2 Scenario Mining Challenge（RefAV）：官方 test 1,500 query-log pairs（GT 不公开、官方 server 评分）；validation 1,500 pairs（Argonaut symbolic1,262/visual238）；指标 HOTA-Temporal/HOTA-Track/Timestamp BA/Log BA；baselines SM-Agent/RefProg/MICTeam/badr/lazydogs/blackTea/Predicate/DataClaw/Lilly/Zelos-Agent-Driving/MISI/HYU-OASIS；VLM 对比 238 visual pairs（Gemini-3.8-Flash/Claude-Sonnet-5.5/GPT-6-Sol/Qwen3.5-2B/4B）；消融 all-symbolic/all-visual/w/o BEV verification/w/o camera selection/w GT perception。
  - **结果（论文/项目页，未实测）**：Table 4 test split（1,500 query-log pairs）Argonaut **HOTA-Temporal 37.04（第2，-1.46 vs HYU-OASIS38.50）/HOTA-Track 55.11（第1，+2.48 vs HYU-OASIS52.63）/Timestamp BA 75.50（第2，-1.71 vs MISI77.21）/Log BA 80.75（第1，+1.65 vs DataClaw79.10）**；RefProg 26.27/36.18/68.07/70.46；SM-Agent 23.25/31.15/66.95/67.66；DataClaw 31.40/44.40/74.05/79.10；MISI 36.38/49.32/77.21/76.26；HYU-OASIS 38.50/52.63/74.32/77.12。Table 5 validation（1,500 pairs）：RefProg 21.73/30.54/66.04/67.50；**Argonaut 35.62/51.34/74.35/78.75**；symbolic 1,262 pairs 35.84/53.02/74.00/79.56；visual 238 pairs 35.06/46.98/75.26/76.64。Table 6/7 VLM 238 visual pairs：Gemini-3.8-Flash 35.06/46.98/75.26/76.64 $27.56；Claude-Sonnet-5.5 32.82/45.44/74.70/77.23 $289.97；GPT-6-Sol 32.66/44.63/72.77/73.96 $256.22；Qwen3.5-2B 24.98/33.83/64.15/64.29 1.89s；Qwen3.5-4B 30.25/39.82/...。Table 8 消融：Argonaut 35.62/51.34/74.35/78.75；All-symbolic 34.37/50.43/67.68/71.08；All-visual 27.00/41.23/68.22/72.43；w/o BEV 35.55/51.30/74.17/77.98；w/o camera selection 36.21/52.31/74.89/79.24；w/ GT perception **41.98/61.71/75.20/78.69**；all-visual 使全相机评估 37.0%→78.7%、成本 $27.56→**$308.81（约11×）**。
  - **审计/边界**：paper/project-page only 无代码/数据/权重；`test_argonaut_contract.py` 通过；paper CC BY 4.0；外部 Argoverse 2/RefAV benchmark/HD maps/3D tracks 与商业 VLM API/Qwen 条款独立；每条 query 整体单通路，混合结构化时空+视觉线索全部送 visual（VLM 空间/运动学约束解析弱）；actor grounding 受上游 perception 限制（GT perception 提升明显）；无代码发布（Code Coming Soon/发表后）；仅 Argoverse 2 日志/benchmark，非闭环/CARLA；依赖商业 VLM API/Qwen 与 AV2 数据；test GT 不公开；非 planner/CARLA0.9.16 闭环/B2D/fixed-rig6V/S5 work-zone/LEAD；**S7/S5 场景挖掘/数据集策展 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

详见 `notes/ad_models/ARGONAUT_NOTE.md`。

## 7jc. 本轮新增：Agent-Guided Ensemble Planning（nuReasoning Challenge 2026 冠军方案；Alpamayo1.5 10B 五个 VLA×64 样本 + 模态内均值 + 编码代理跨模态选择；VQA 数据配比；NeurIPS 2026 Workshop；arXiv nonexclusive；repo 仅报告占位无代码/无 LICENSE；VLA ensemble watchlist）

`test_agent_guided_ensemble_contract.py` 已运行通过（CPU-only 读 snapshot/论文 HTML/元数据 + repo 审计，无代码/模型/API/GPU/CARLA）：

- **Agent-Guided Ensemble Planning: nuReasoning Challenge 2026 1st Place Solution**（arXiv **2612.24279v1**，2026-12-15；cs.RO 主类+cs.CV；**NeurIPS 2026 Workshop on World Models in Physical AI**；**nuReasoning Challenge 2026 1st Place Solution**；abs comments **8 页/3 图**；HTML **11 表/3 图**；paper **arXiv nonexclusive-distrib 1.0**；PDF ~3.47MB 未完整下载；作者 Weicheng Zheng*、Qiao Sun*、Bin Zhang、Baoyun Wang、Wenbo Wang、Fei Su、Yin Zhou、Hang Zhao†（IIIS Tsinghua/上海期智/同济/广汽）；GitHub **`Tsinghua-MARS-Lab/AgenticDrive`** commit **`58350cf422abf26889eef80d613d2915960b8031`**（2026-12-11），**无根 LICENSE**，**报告占位 repo**：tree 8 entries=README.md 6,409B+4 图片资产+`docs/Agent-Guided_Ensemble_Planning_nuReasoning_2026.pdf` 3,290,089B，repo API size 4,285KB；README Roadmap `[x]` Technical Report/Demo Video、`[ ]` Full AgenticDrive Paper、`[ ]` Open-Source Codebase & Checkpoints；无源码/权重/checkpoint；snapshot 4 元数据文件）
  - **方法/评测**：nuReasoning Challenge 2026 冠军方案（非 CARLA 环境）：挑战评分 5s ego plan **NPS（75%）**+scene **VQA（25%）**；五成员 VLA 基于 **Alpamayo 1.5 10B** 遵循 DriveMA：三前视相机 `t−0.3..0s`、导航命令/速度/加速度/过去1.5s ego states/route，先写 driving decision（纵横元动作）再写五个每秒位移，当前速度三次样条得5s轨迹，温度1.0。五成员各改一设计（Table1）：Joint（Alpamayo1.5 联合 planning+VQA，decision，权重1）、AD-Pretrain（AD 知识再 planning，1）、Object（AD-Pretrain LoRA critical objects，权重2）、RL（Joint+leave-one-out GRPO 奖励 `NPS(mean)−NPS(mean omitting i)`，1）、WOD-init（WOD-E2E DriveMA init，联合 planning+VQA，1）；每成员64条=**5×64=320条**；模态内点向均值；跨模态无标签几何量 `δ=min_k (1/5)Σ_t||s_{k,t}−p̄_t||` 判断均值是否落在簇间低密度区，δ 最大片段送 **GPT-6.1-sol Codex CLI 隔离沙盒**编码代理（可见截至 t 全部 8 相机 10Hz 过去约10s、ego states、route、候选；工具 Python shell+绘图库与图像查看器；多轮回溯时间/画候选/放大），候选含 ensemble mean、主要簇加权均值（average linkage 4m切，权重≥10%）、左/直/右组均值（5s 航向±30°）；代理返回 choice/ranking/reason，除非另一模态明确更好保留均值。VQA 侧从 WOD-E2E checkpoint 联合微调 planning+**1,024,611 QA pairs**（43类/9,888 clips/1Hz），扩展弱类型（约200K distance/150K future-motion/115K image-region）保留 decision/risk/unsafe-action/numerical/text 并合成 scenario/critical-component/counterfactual-risk/map/lead-vehicle/ego-motion/traffic-light；packed QA 仅注意自身+`t−1`/`t` 共享8相机图像。
  - **结果（论文，未实测）**：Table2 leaderboard Final/Planning/Reasoning MARS Lab **0.8312/0.8292/0.8373（三项全第1）** vs HKUST VIL×DeepRoute.ai 0.8302/0.8286/0.8350、ZSD 0.8258/0.8227/0.8350、SimForge 0.8233/0.8224/0.8260、SSAD Collab 0.7691/0.7953/0.6903、NYCU_CSSP917_Lab 0.7444/0.7455/0.7410、baseline 0.6952/0.7294/0.5923。Table3 test planning NPS Joint greedy **0.7845**→mean64 0.8014→+AD-Pretrain 0.8164/+RL 0.8175/+Object+WOD-init 0.8199→Object双倍权重 0.8228→+agent top120 0.8259→**top480 0.8292**（样本平均+0.017/多样集成+0.021/agent+0.006）。Table4 test reasoning 167,660 QA→0.7007、872,057→0.8217、1,024,611+WOD-E2E→**0.8373**（弱类型扩展+0.121）。样本平均/多样性：64均值>greedy +0.016/+0.017、>单样本+0.052；0.8B VLA仅+0.006/DrivoR64 -0.113；两模型64+64比单模型128好+0.005；跨 lineage 最高+0.013。几何/代理：方向分裂出现在 **3.6%** val clips，均值0.698 vs 最佳组0.841；δ top480 覆盖32/36 分裂+75% oracle 头寸；代理自写计划 top480 比均值差 **0.057**；代理选模态 top120 **+0.005**（oracle+0.023），2/3 保留均值、帮到片段数是害的两倍；oracle all999 val NPS .749→.820；test NPS 峰值480。
  - **审计/边界**：报告占位 repo 无源码/权重/checkpoint/无根 LICENSE；`test_agent_guided_ensemble_contract.py` 通过；paper arXiv nonexclusive-distrib 1.0；外部 Alpamayo1.5/WOD-E2E/DriveMA/DrivoR/GRPO/nuReasoning/GPT-6.1-sol/Codex CLI 条款独立；开放环 nuReasoning Challenge（NPS75%+VQA25%）非 planner/CARLA0.9.16 闭环/B2D/fixed-rig6V/S5 work-zone/LEAD；10B×5 VLA+专有沙盒；代理自写计划更差、选择收益仅 top120–480 分歧片段且有限；无本地 GPU/API/数据/权重；**S7/S5 VLA 集成规划/代理式模态选择 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

详见 `notes/ad_models/AGENT_GUIDED_ENSEMBLE_NOTE.md`。

## 7jd. 本轮新增：Graph-Based MARL Roundabout Driving Behavior（图表示局部环境 + VectorNet 折线地图编码 + 共享策略 PPO 多智能体环岛让行行为建模；INTERACTION DR_DEU_Roundabout_OF；ITSC 2023 修订版；arXiv nonexclusive；paper-only；traffic-agent behavior watchlist）

`test_graph_marl_roundabout_contract.py` 已运行通过（CPU-only 读 snapshot/论文 HTML/PDF/元数据，无代码/INTERACTION/GPU/CARLA）：

- **Modeling Interaction-Aware Driving Behavior using Graph-Based Representations and Multi-Agent Reinforcement Learning**（arXiv **2612.25046v1**，2026-12-15；cs.RO；PDF **9 页**；HTML **1 表（Table I）/3 图**；paper **arXiv nonexclusive-distrib 1.0**；abs comments：IEEE ITSC 2023 原论文修订作者版，Figure 2/attention 数学描述已修订，Related DOI **10.1109/ITSC57777.2023.10422230**；作者 Fabian Konstantinidis、Moritz Sackmann、Ulrich Hofmann（CARIAD SE）、Christoph Stiller（KIT Institute of Measurement and Control Systems）；**paper-only** 无代码/数据/项目 URL，GitHub 精确标题检索 **0 匹配**（2026-12-16），snapshot 4 元数据文件）
  - **方法/评测**：图表示+MARL 建模高交互环岛交通参与者行为（非 planner/CARLA 环境）：**POMG** 同质 agent 共享策略（parameter sharing）+ on-policy **PPO** 聚合所有车辆经验缓解非平稳性；每 agent 观测 30m 半径局部环境并平移到 agent-centric 坐标（agent 原点朝+x）；静态环境用折线级节点+**VectorNet polyline encoder**；策略含 map encoder/agent encoder/interaction module/动作分布 decoder，value estimator 共享 map encoder 架构（MLP 单隐层64+LayerNorm+ReLU，map encoder 3 subgraph层，decoder init 近(0,0)）。动作 steering `[-π/6,π/6]`、accel `[-7,3] m/s²`（无倒车）；奖励 `r=r_vel+r_offtrack+r_crash+r_a_lon+r_a_lat`（`r_vel=1−|v−v_target|/v_target` clip[0,1]，`v_target=9m/s`；off-track −10；碰撞 −5−1.5v；纵横加速度惩罚 `−(a/a_max)²` clip[−1,0]，`a_max=5m/s²`）。数据 **INTERACTION DR_DEU_Roundabout_OF**（无人机静态地图+12段录像55min/1083辆车，10 train/1 val/1 test；**忽略行人/骑行者轨迹**；过滤终止前最后1秒）。训练 BC 300 epochs/minibatch1024/lr5e-5；MARL PPO **10,000 epochs×每epoch50场景**，Adam lr2e-4，独立 covariance optimizer lr5e-5与1e-5两模型；真实场景初始化仿真、各车迭代执行共享策略，离轨/碰撞车辆移除后继续；100 train/200 eval 步，Δt0.2s。定量：测试集随机200场景/**577 agents**/3 seeds均值，collision%/off-track%/timeout%。
  - **结果（论文，未实测）**：**Table I** **BC 2.022%/87.291%/0.289%**；**MARL_5e-5 0.982%/0.347%/0.0%**；**MARL_1e-5 0.347%/0.231%/0.0%**（MARL_1e-5 碰撞/离轨最优，两 RL 模型超时均 0%）。定性：BC 学会让行/跟随环岛但协变量漂移使车辆贴近道路两侧，驶出纠偏易过冲离轨/冲入对向（解释 87.291% 离轨 vs 2.022% 碰撞）；MARL 能预判动作后果穿过密集环岛但更冒进（激进汇入、尾随前车），两 RL 模型类似。
  - **审计/边界**：paper-only 无代码/数据/权重；`test_graph_marl_roundabout_contract.py` 通过；paper arXiv nonexclusive-distrib 1.0；外部 INTERACTION dataset DR_DEU_Roundabout_OF 与 VectorNet/PPO/BC 参考文献条款独立；同质共享策略假设；仅单一环岛 drone 场景；**排除行人/骑行者（无 VRU 建模）**；手工线性奖励无 IRL/真实行为分布匹配；MARL 激进汇入/尾随；指标仅 collision/off-track/timeout 无舒适性/人类相似度；策略/交互细节有限；3 seeds/200场景；非 planner/CARLA0.9.16 闭环/B2D/fixed-rig6V/S5 work-zone/LEAD；**S7/S5 交互交通参与者行为建模 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

详见 `notes/ad_models/GRAPH_MARL_ROUNDABOUT_NOTE.md`。

## 7je. 本轮新增：Dash3R（野外行车记录仪度量视觉里程计 + Dash3R-Bench；24M 无标签 dashcam + 有位姿车队联合训练；冻结 DINOv3 潜动作世界建模；TRE 无标签代理；CC BY-NC-ND 4.0；项目网站 repo 无代码/无 LICENSE；VO/ego-motion 评测 watchlist）

`test_dash3r_contract.py` 已运行通过（CPU-only 读 snapshot/论文 abs/项目页/results.js/repo 元数据，无模型/代码/视频/数据/GPU/CARLA）：

- **Dash3R: Learning and Evaluating In-the-wild Dashcam Odometry**（arXiv **2612.18840v1**，2026-12-11；cs.CV；无 comments/journal reference；paper **CC BY-NC-ND 4.0**；PDF content-length 16,634,306B 未完整下载，HTML 部分未完整解析，页数/表图数未本地核验；作者 Pujith Kachana、Samuel Li、Juan Jose Tarrio、Zhengqing Wang、Flavian Pegado、Jiezhi Yang、Thomas Kollar、Prajwal Chidananda、Saurabh Nair、Yasutaka Furukawa、Matthew Brown（Wayve；Simon Fraser University）；项目页 `https://dash3r-vo.github.io/`；GitHub **`dash3r-vo/dash3r-vo.github.io`** commit **`5f021a5d50482d2a9c0e4d7c0f78acb0e3dad136`**（2026-12-14；main；**无根 LICENSE**（GitHub API null）；**仅项目网站 repo**：tree 87 entries/83 blobs/185,870,878B（~177MB；repo API size 289,573KB），77 个媒体视频/poster + README.md 450B + index.html 14,692B + assets/results.js 7,425B/style.css/trechart.js/video.js；无模型代码/权重/benchmark 数据/eval code；项目页按钮 **Dash3R-Bench soon**；页面页脚 CC BY-SA 4.0；snapshot 4 元数据文件）
  - **方法/评测**：**野外 dashcam 度量视觉里程计模型 + Dash3R-Bench 基准**（感知/ego-motion 研究，非 planner/CARLA 环境）：**Dash3R** 将 16 帧 clip 映射为度量相对位姿与 clip 尺度；在**有位姿标签的车队驾驶数据 + 24M 无标签 dashcam clips** 上联合训练；**冻结 DINOv3 特征上的 latent-action world modeling**：世界模型从每个 pose token 读出小 latent action 并预测下一帧 DINOv3 特征，无位姿标签自监督塑造 pose 表示；推理只运行 encoder、aggregator、pose head、scale head（丢弃 world model）。**Dash3R-Bench**：**2,000 段 30s clips**；**GT split** 1,000 段带 RTK/INS 度量真值的车队 clips；**Dashcam split** 1,000 段在线 dashcam clips，无 GT，用无标签 **Track Reprojection Error (TRE)** 代理评分；GT split 含 GT 轨迹/标定、预计算静态点 tracks、评测代码（摘要称 release；项目页按钮 Dash3R-Bench soon，未验证公开下载 URL）；GT clips 人脸/车牌模糊。TRE：用预测相机运动三角化静态跟踪点、再投影回每帧；错误运动导致 reprojection miss；在 1,000 GT clips 上 TRE 与 GT 轨迹误差相关 **Pearson r=0.926、Spearman ρ=0.786**，GT 轨迹自身 TRE **1.441%**，但 TRE 看不到 metric scale（GT split 衡量尺度）。
  - **结果（论文/项目页/results.js，未实测）**：**Dash3R-Bench GT split（1,000 车队 clips）S-ATE m / RPE° / RTE m / scale err %**：**Dash3R 0.957 / 0.224 / 0.233 / 1.708** vs LA-Pose 6.648/0.870/1.650/34.464、OpenVO 12.037/0.939/2.133/17.011、Depth Anything 3 13.211/1.135/1.969/17.442、VGGT-Ω 10.087/1.058/–、Rig3R 13.433/1.094/–、ViPE 17.059/0.526/3.191/43.811、MegaSaM 32.694/2.051/3.686/41.600（**6.9× 低 S-ATE**，scale 误差 **<2%**）。**NVIDIA PhysicalAI AV**：Dash3R 0.568/0.206/0.209/1.802 vs LA-Pose 5.261/0.623/1.158/44.510、OpenVO 7.288/0.494/1.043/20.606、ViPE 9.554/0.330/1.578/44.531。**KITTI zero-shot**：Dash3R 1.171/0.189/0.243/8.987 vs OpenVO 1.272/0.221/0.220/11.216、LA-Pose 3.499/0.821/2.022/103.385。**TRE %**：dashcam split **Dash3R 1.146（最低）** vs ViPE 1.371、VGGT-Ω 1.449、DA3 1.597、Rig3R 2.384、LA-Pose 2.983、MegaSaM 3.564、OpenVO 3.649；GT split Dash3R 1.455、LA-Pose 1.998、GT 自身 1.441、MegaSaM 7.248；**Nexar 100 个真实 crash/near-collision dashcam clips**：Dash3R **1.379** vs VGGT 1.873、LA-Pose 3.122、OpenVO 3.024、MegaSaM 12.355。**消融（GT S-ATE m / dashcam TRE %，75k steps）**：baseline supervision 2.236/1.917 → +dashcam augmentation 2.436/1.790 → **+world modeling 2.239/1.699**；Fleet only 2.096/1.857、Fleet+dashcam 2.208/1.800、Fleet+synthetic 2.092/1.720、All 2.239/1.699；Initialization DINOv2 5.288/2.708、DINOv3 4.436/2.276、VideoMAE 3.738/2.015、V-JEPA2.1 2.239/1.699。
  - **审计/边界**：项目页 `https://dash3r-vo.github.io/`；GitHub `dash3r-vo/dash3r-vo.github.io` commit `5f021a5d50482d2a9c0e4d7c0f78acb0e3dad136`（2026-12-14；main；**无根 LICENSE**/API null；页脚 **CC BY-SA 4.0** 与 paper **CC BY-NC-ND 4.0** 不一致）；**仅项目网站 repo**：87 entries/83 blobs/185,870,878B（77 媒体视频/poster+README/index/JS/CSS），无模型源码/权重/benchmark 数据/eval code；项目页按钮 **Dash3R-Bench soon**；snapshot 4 元数据文件（未复制视频/媒体/PDF）；`test_dash3r_contract.py` 通过；外部 DINOv3/V-JEPA2.1/VideoMAE/Wayve fleet/NVIDIA PhysicalAI/KITTI/Nexar/Dash3R-Bench 条款独立；无本地数据/权重/GPU/CARLA；PDF 16.6MB/HTML 未完整下载；非 planner/CARLA0.9.16 闭环/B2D/fixed-rig6V/S5 work-zone/LEAD；**S7/S5 视觉里程计/ego-motion 评测 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

详见 `notes/ad_models/DASH3R_NOTE.md`。

## 7jf. 本轮新增：HROD（危险相关分布外 OOD 检测：离线 VLM 识别任务危险并选小观测变量子集 + 每危险 kNN 检测器 + conformal 阈值校准 + 在线逻辑 OR；模拟推土机/挖掘机/装载机；arXiv nonexclusive；项目页 Code coming soon 无 repo；safety-monitor/OOD watchlist）

`test_hrod_contract.py` 已运行通过（CPU-only 读 snapshot/论文 HTML/项目页/元数据，无代码/模拟器/GPT API/GPU/CARLA）：

- **HROD: Hazard-Relevant Out-of-Distribution Detection via Semantic Variable Selection**（arXiv **2612.24829v1**，2026-12-15；cs.RO 主类/cs.AI/cs.LG；abs comments **15 页/8 图/6 表**；HTML TABLE I–VI 已解析；paper **arXiv nonexclusive-distrib 1.0**；Preprint，无 journal reference；作者 Ryota Ozaki（Georgia Institute of Technology；Komatsu Ltd.）、Shreyas Kousik（Georgia Institute of Technology；Robot Danger Lab）；项目页 `https://hazard-relevant-ood-detection.github.io/` 标明 **Preprint / Code (coming soon)**；无代码 repo URL；GitHub 精确标题检索 HROD **0 匹配**（2026-12-16）；项目页页脚/模板链接 CC BY-SA 4.0；snapshot 4 元数据文件）
  - **方法/评测**：**面向安全机器人运行时监控的危险相关分布外（hazard-relevant OOD）检测框架**（非 planner/CARLA 环境）：只用安全专家数据时，传统 OOD 检测器会对任何偏离专家分布的观测报警，包括与物理安全无关的偏离（如发动机转速噪声），导致不必要急停；HROD **优先检测危险相关 OOD、减少危险无关 OOD 误报**。离线阶段：① **VLM（实验中 GPT-6.1 Sol）**读取 system/user prompt、自然语言任务描述与安全专家演示视频帧，识别任务特定危险 `j=1..m`，并为每个危险通过二值选择矩阵 `1_j∈{0,1}^{d_j×d}` 选择需监控的小观测变量子集；② 对每个危险仅在该子空间内从安全专家轨迹构造 **kNN OOD 检测器**：归一化特征 `φ_j(o)=diag(σ_j)^-1(1_j o−μ_j)`，分数 `r_j(o)=(1/(k d_j))Σ_{z∈N_j(o)}||φ_j(o)−z||²`；③ 用 **conformal prediction** 校准阈值 `q_j`（`α_step=0.05`、`α_traj=0.01`、`k=1`），轨迹级可交换性下给出有限样本边际覆盖保证，限制机器人按专家数据运行时的误报。在线阶段：每个观测由各危险专用检测器打分，输出用**逻辑 OR** 合并；**VLM 只离线使用**，避免在线推理延迟。基线/消融：**All-kNN** 全变量；**VLM-Constraint**（受 Code-as-Monitor 启发，VLM 生成数值约束 + Python 检查器）；**Merged detector**。三模拟重机械任务：**bulldozer bulk-pushing**、**excavator loading**、**wheel-loader load-carrying**。
  - **结果（论文，未实测）**：**Table IV VLM 危险与选择变量**——推土机 cliff_departure→position_x,z、longitudinal_overturn→orientation_pitch；挖掘机 bucket_dump_bed_collision→bucket_to_bed_vector_x,y,z、attachment_cabin_collision→boom/arm/bucket cylinders；装载机 loader_body_obstacle_collision→front_axle_position_x,y/front_body_yaw/steering_angle、bucket_obstacle_collision→bucket_position_x,y,z、bucket_roof_collision→bucket_position_x,z、bucket_ground_strike→bucket_position_z/bucket_tilt_cylinder、loader_body_bed_collision→front_axle_to_goal_vector_x,y/front_body_yaw、bucket_bed_wall_collision→bucket_to_bed_vector_x,y,z/front_body_yaw/bucket_tilt_cylinder（VLM 另识别额外/可能不可能 hazard，如 longitudinal_overturn vs 51.45° 牵引损失、attachment_cabin_collision 被仿真几何认为不可能）。**检测**：HROD 在全部三个实验检测到**所有 hazard onsets**；All-kNN 在两个推土机场景都漏掉 hazard onsets，且在挖掘机/装载机危险无关 OOD 上**几乎所有/全部时间步**报警；HROD 危险无关 OOD 误报比 All-kNN 更少但**减少而非消除**（间接耦合：挖掘机斗/床运动改变 bucket_to_bed_vector；装载机行驶速度改变 pose/steering 下的被选变量分布）。**bucket_roof_collision**：Bxz-kNN 对全部 pre-hazard OOD 和全部 onsets 报警；仅 z 的 Bz-Tilt-kNN 只对 **69.16%** pre-hazard OOD 报警，漏 **16.50%** onsets；All-kNN 在该场景与 HROD 相当但在危险无关 OOD 上几乎全步报警。**VLM-Constraint**：全实验漏所有 onsets；推土机 `abs(orientation_pitch)<=60°` vs 履带在 **51.45°** 失牵引且无 cliff 约束；挖掘机 `||bucket_to_bed_vector||>=0.75m` 但接触时范数仍 **2.960m**（约 4×阈值）；装载机 7 条约束仅 roof-overlap `d_r(p_b)>0.75m ∨ g_r(z_b)>0.35m` 触发全部报警，实际斗上点距屋顶 footprint **0.20–0.90m**（假设斗几何过小）→漏检；HROD 数据校准阈值检出 VLM 阈值漏掉的危险。**Table V 每步计算时间（ms，bulldozer/excavator/wheel loader）**：VLM-Constraint 0.002/0.003/0.038；All-kNN 35.899/71.412/28.891；Merged detector（abl.）22.697/22.597/21.600；**HROD 33.397/33.988/75.088**。**Table VI 校准阈值**示例：Bulldozer All-kNN d=17 q=0.208、xz-kNN d=2 q=9.60e-4、θ-kNN d=2 q=3.79e-6；Excavator All-kNN d=35 q=0.299、BtB-kNN d=3 q=1.30e-2 等。
  - **审计/边界**：**paper/project-page only**；项目页 `https://hazard-relevant-ood-detection.github.io/` 标明 **Preprint / Code (coming soon)**，无代码 repo URL；GitHub 精确标题检索 **0**（2026-12-16）；项目页页脚/模板链接 CC BY-SA 4.0；paper arXiv nonexclusive-distrib 1.0；snapshot 4 元数据文件；`test_hrod_contract.py` 通过；外部 GPT-6.1 Sol/simulator/Code-as-Monitor/robotics 条款独立；无代码/权重/数据/模拟器/GPT API/GPU/CARLA；强依赖 VLM 危险识别/变量选择/prompting、kNN 不适合高维图像/地形、仅 3 个模拟任务/实机未来、间接耦合误报仍存、HROD 装载机 75.088ms/步、VLM-Constraint 不可靠、VLM 识别不必要/不可能 hazard、GPT-6.1 Sol 离线专有 API；非汽车/AD planner/CARLA0.9.16 闭环/B2D/fixed-rig6V/S5 work-zone/VRU/LEAD；**S7/S5 安全监控/危险相关 OOD watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

详见 `notes/ad_models/HROD_NOTE.md`。

## 7jg. 本轮新增：ParkFlow（稳定化感知的条件 Rectified Flow 端到端自主泊车；4 环视+BEV+8 层 flow decoder；连续动作平滑+档位翻转正则；自采 CARLA 64 泊位闭环；arXiv nonexclusive；paper-only 无代码/权重/数据；low-speed parking/control-stabilization watchlist）

`test_parkflow_contract.py` 已运行通过（CPU-only 读 snapshot/论文 HTML/元数据，无代码/CARLA/GPU/模型/数据）：

- **ParkFlow: Stabilization-Aware Flow Matching for End-to-End Autonomous Parking**（arXiv **2612.23959v1**，2026-12-15；cs.RO 主类+cs.CV；无 comments/journal reference；HTML 全文 **3 编号表/3 图**；PDF 5,351KB 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**；作者 Sai Li、Rui Yu、Wenhao Yu、Guanting Ye、Junrui Zhang、Mingkai Li、Jianmin Ji（USTC；Institute of Artificial Intelligence, Hefei Comprehensive National Science Center；University of Macau；Hong Kong Polytechnic University）；**paper-only** 无 repo/project/code/weights/data；GitHub 精确标题检索 0 相关；snapshot 4 元数据文件）
  - **方法/评测**：**稳定化感知的条件 Rectified Flow 端到端自主泊车策略**（低速泊车控制，非高速 AD planner/B2D/S5）：4 路环视 RGB+ego states+目标泊位→BEV（共享 2D backbone + LSS 风格逐像素深度分布/特征提升；辅助 BEV 分割/深度损失仅训练用）→BEV tokenization/context fusion→**8 层 DiT-style Transformer flow decoder**（AdaLN）；条件 Rectified Flow 预测 4 步未来 signed acceleration/steering velocity + binary gear logits；训练损失 Smooth L1 flow velocity（Eq5）+ gear CE（Eq12）+ 单次前向 terminal action estimate 连续动作平滑正则（Eq13；λ_smooth0.1、α1=α2=1）+ gear 翻转反向时间正则（Eq14，λ_flip0.1）；推理 20 步 fixed-step Euler ODE（20 NFE），terminal vector field 取 gear argmax。自采 CARLA 泊车数据集：布局改自 E2E Parking，**64 泊位（4×16）**，目标泊位红“T”、其余随机静止车，**偶数训练/奇数空间隔离测试**；Xbox 手柄 10Hz 示范，4 路环视 RGB+车辆状态+目标点，标签 acceleration/steering/gear；CARLA 同步 30Hz，策略 10Hz 重规划，4 条指令间隔 0.1s、首条保持 3 ticks；155 epochs、Adam lr1.5e-4/wd1e-4/BF16/cosine。
  - **结果（论文 HTML，未实测）**：**Table1** ParkFlow **TSR96.88 / NTSR0.35 / CR0.35 / TR1.74 / OR0.69 / APE0.231 / AOE0.864 / APT13.278 / AIT0.093s** vs Rectified Flow 92.71/3.13/3.13/1.04/0.00/0.219/1.016/15.010/0.103、DDPM-100 92.36/3.47/2.08/1.74/0.35/0.171/1.002/15.029/0.300、ParkFormer 89.58/2.08/3.13/5.21/0.00/0.196/1.340/13.329/0.089、E2E Parking 86.46/1.04/7.29/4.17/1.04/0.190/1.008/14.172/0.088、DDIM-20 86.46/2.08/7.29/4.17/0.00/0.253/1.047/14.276/0.121、TransFuser 85.42/2.08/9.38/3.13/0.00/0.250/1.059/14.346/0.118。ParkFlow 最高 TSR、最低 AOE/APT，但 APE/TR/OR 非最优（DDPM-100 APE 0.171、RF 0.219；RF TR1.04/OR0.00）。**Table2** Base RF 92.71/CR3.13/APE0.219/Flip4.67 → +Smooth 93.75/1.39/0.20/4.86 → +Flip 95.49/1.04/0.24/1.68 → ParkFlow 96.88/0.35/0.231/1.73；平滑项降低一阶 acc/steer 变化 26.2%/50.1%、二阶 25.2%/50.9%，flip 项换档 4.67→1.68（−64.0%）。**Table3** ParkFlow 5/10/20/25 步 TSR81.60/88.89/96.88/95.83、CR6.94/4.51/0.35/1.04、AIT0.0650/0.0720/0.0930/0.1020s；25 步 APE/TR 改善但 TSR 略降，非单调。
  - **审计/边界**：**paper-only**；arXiv abs/HTML 无 repo/project/dataset URL；GitHub 精确标题检索 0 相关（通用 ParkFlow 命中无关停车管理仓库）；snapshot 4 元数据文件；`test_parkflow_contract.py` 通过；paper arXiv nonexclusive-distrib 1.0；外部 E2E Parking/TransFuser/ParkFormer/DDPM/DDIM/Rectified Flow/LaTeXML 条款独立；无本地 CARLA/GPU/模型/数据；局限：单一自采 64 泊位 CARLA 停车场、CARLA 版本未写、4 环视非 fixed-rig 6V、无实车/安全/不确定性/OOD 分析、停车专用指标不可直接与 B2D DS/SR 横比、无代码/权重/数据；非 planner/高速 AD/CARLA0.9.16 闭环/B2D0.0.4/S5 work-zone/LEAD；**S7/S5 低速端到端泊车/控制稳定化 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

详见 `notes/ad_models/PARKFLOW_NOTE.md`。

## 7jh. 本轮新增：FROG（汽车单轮编码器+三轴陀螺 SE(3) OG 里程计现场报告；5-DoF 编码器-陀螺校准+静止零偏；OGA 加速度计鲁棒滑窗抗滑移；Boreas/Boreas-RT/自采 campus >1000km；arXiv nonexclusive；paper-only 无代码/数据未公开；odometry/localization watchlist）

`test_frog_contract.py` 已运行通过（CPU-only 读 snapshot/论文 HTML/元数据，无代码/车辆/数据集/GPU/CARLA）：

- **FROG: A Field Report on Odometer & Gyroscope Odometry for Automotive Applications**（arXiv **2612.24759v1**，2026-12-15；cs.RO；comments **Under review**；HTML 全文 **14 编号表/11 图**；PDF 4,616KB 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**；作者 Cedric Le Gentil、Katya M. Papais、Daniil Lisus、Stefan Leutenegger、Timothy D. Barfoot（Autonomous Space Robotics Lab, Robotics Institute, University of Toronto Institute for Aerospace Studies；Mobile Robotics Lab, ETH Zurich）；**paper-only** 无 repo/project/code；GitHub 精确标题检索 0；自采 campus/campus drift 数据承诺发表后公开但尚未；Boreas/Boreas-RT 外部数据未下载；snapshot 4 元数据文件）
  - **方法/评测**：**汽车轮式编码器+三轴陀螺 SE(3) 里程计现场报告**（经典状态估计，非 planner/CARLA 环境）：固定朝向后轮单编码器前向位移+三轴陀螺角速度直接积分（**OG**），经 **5-DoF 编码器-陀螺外参校准**与**车辆静止时陀螺零偏更新**；**OGA** 加加速度计 robust-loss 预积分滑窗优化抗滑移。>1000 km 数据：**Boreas** 44 序列（13 hidden-GT test / 31 train；一年季节/天气）、**Boreas-RT** 60 序列（9 类路线 suburbs/industrial/urban/forest/farm/regional/tunnel/skyway/freeway）、自采 **campus** 5 + **campus drift** 5（雪地手刹诱导滑移，2.7km each）；接入 2Fast-2Lamaa 与 LTR 两个 LiDAR 定位管线（替换 LiDAR odometry，定位/建图；有/无里程计先验/KF）。指标 KITTI 平移/旋转误差、SE(3) local RMSE、CPU 负载、滑移 RMS。
  - **结果（论文 HTML，未实测）**：**Boreas Table2** 13 test **OG 0.26% / 0.05°/100m** vs 2Fast-2Lamaa 0.27/0.10、STEAM-ICP 0.45/0.15、LTR 0.54/0.16；31 train OG0.26/0.05、OGA0.27/0.05。**Boreas-RT Table4** 60 序列平均 **OG 0.39/0.07（CPU0.003%）**、OGA0.39/0.07（0.11%）、2Fast-2Lamaa0.30/0.10（3.02%）、LTR0.65/0.11（15.16%）、Fast-LIO2 0.73/0.12（5.20%）、DLIO1.11/0.24（28.39%）、KISS-ICP1.72/0.26（8.46%）：OG 优于多个 LiDAR(-inertial) 且计算可忽略，但 2Fast-2Lamaa 平均平移更低；OG 在退化隧道/skyway 稳健。**Table5** yaw-only DMU41 1.47/0.65、低成本 Ouster0.58/0.17、RealSense0.44/0.10。**Table6** campus 名义 OG0.27/0.14 vs LIO0.14/0.07；campus drift **OG1.18/0.22 → OGA0.41/0.11** vs LTR0.14/0.07、2Fast0.13/0.07。**Tables7–14 定位** OG 替换 LiDAR odometry 保持厘米级定位/建图；先验双刃剑（LTR tunnel south 先验开4/4 vs 关2/4、farm9/9 vs2/9、skyway0/4；campus drift LTR 先验开3/4 .623/.540 vs 关4/4 .019/.028）。
  - **审计/边界**：**paper-only**；arXiv abs/HTML 无 code/project/dataset URL；GitHub 精确标题检索 0；自采数据承诺发表后公开但尚未，Boreas/Boreas-RT 外部数据未下载；snapshot 4 元数据文件；`test_frog_contract.py` 通过；paper arXiv nonexclusive-distrib 1.0；外部 Boreas/Boreas-RT、2Fast-2Lamaa/LTR/Fast-LIO2/DLIO/KISS-ICP/STEAM-ICP 条款独立；无本地车辆/数据/GPU/CARLA；局限：Boreas GT 用同编码器偏利 OG、自采数据小、仅标准后轮平台、仅低速 campus 诱导滑移（未测高速黑冰/水滑）、OGA 参数在评价同 campus drift 上调整且损失尺度参考 Boreas-RT 两次 farm 失败、仅铺装/砾石、无代码/自采数据未公开；S7 fixed-rig 6V+B2D 传感器契约无轮速编码器；非 planner/CARLA0.9.16/B2D/S5/LEAD；**S7/S5 ego-motion/里程计与定位状态估计 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

详见 `notes/ad_models/FROG_NOTE.md`。

## 7ji. 本轮新增：FIRE-Drive（西安电子科技大学，DiffusionDrive 系可行性动态锚点 + 候选专属 BEV 风险上下文/评分 + 高质量缓存候选监督与轻量 refinement；ResNet34 NAVSIM-v1 91.5 PDMS，Bench2Drive 220 路线 DS71.43/SR42.73%；代码 MIT；Git LFS checkpoint 未下载；B2D 3 相机 b2d_mid+LiDAR+near/far route；code-level/CPU 检查；diffusion-planner/risk-scoring/candidate-supervision watchlist）

`test_firedrive_contract.py` 已运行通过（CPU-only 读 snapshot/论文 HTML/代码静态检查，无代码执行/模型/权重/数据/CARLA/GPU）：

- **FIRE-Drive: Feasibility-Informed Risk Evaluation for End-to-End Diffusion Planning**（arXiv **2611.22297v1**，2026-11-17；cs.RO 主类+cs.AI；comments 12 页/8 图；HTML 全文 5 编号表 I–V；PDF 17,278KB 未下载；paper **CC BY 4.0**；无 venue/journal ref；作者 Qifeng Xie、Kai-Yuan Feng、Wenkang Wan、Yue Wu、Maoguo Gong、Kai Sheng（Xidian University；Key Laboratory of Collaborative Intelligence Systems, Ministry of Education, Xidian University）；GitHub **`Latte00/FIRE-drive`** commit **`af730e23739bef01eac6ca4ec786aca56ae1298a`**（2026-10-23；main；root **MIT**，Copyright 2024 HUST Vision Lab + 2026 Anonymous Authors；tree 252 entries/207 blobs/9,363,620B raw；基于 DiffusionDrive baseline；snapshot code/ 38 选中文本/代码文件/854,141B（24 Python/18,637 行 AST 通过）+ 6 根文件；两 checkpoint 仅 134B Git LFS 指针：257,014,380B/257,059,798B，未下载）
  - **方法/评测**：DiffusionDrive 系端到端扩散规划器（NAVSIM v1 + Bench2Drive；非 S7 fixed-rig 6V/S5）：ResNet34、**64 ego 未来模式**、**2 层 diffusion decoder**、**1 步 refinement**、anchor 约束 **T_c=3**；① **动态可行 anchor 初始化**：短时域语义可行驶性+ego 运动可达性定义可行域/投影；② **mode-conditioned BEV risk context/scorer**：候选专属查询提取局部 BEV 风险证据、风险偏置/监督、障碍/越界/行人/静态权重/时间衰减；③ **高质量缓存候选监督+轻量 refinement**：103,288 训练场景，48.98% 至少 1 个有效候选、51.02% 跳过；有效性/几何/严格 >GT 过滤；refine hidden256 delta clip xy1.0/heading0.1。NAVSIM v1 官方非反应 PDMS；Bench2Drive CARLA0.9.15 220 路线；主模型 AdamW lr2e-4/batch64/mixed precision RTX5090，epoch40。
  - **结果（论文 HTML/README，未实测）**：**Table I NAVSIM-v1 navtest** FIRE-Drive ResNet34 NC98.9/DAC97.5/EP87.6/TTC95.8/C100/**PDMS91.5** vs DiffusionDriveV2 98.3/97.9/87.5/94.8/99.9/91.2、DriveSuprim89.9、ResAD88.8、DIVER88.3、DiffusionDrive88.1、Hydra-MDP++86.6、human94.8；**Table II Bench2Drive 220 路线** **DS71.43/SR42.73%** vs SoAD70.47/41.36、DIVER68.90/36.75、Diffusion-Phy67.49/36.51、SafeDrive66.77/42.40、DriveAdapter64.22/33.08、DriveTransformer-L63.46/35.01、WoTE61.71/31.36、UniAD45.81/16.36、VAD42.35/15.00；**Table III** 渐进 88.1→89.0→90.3→91.3→91.5；**Table IV** full91.5 vs w/o anchor constraint91.1、w/o mode risk context90.7；**Table V** 匹配输入 scorer（独立重训条件）Full91.0 vs w/o bias+risk supervision90.4、w/o risk context90.3。
  - **代码级 B2D 契约/边界**：docs/b2d.md + `scripts/b2d/evaluate.sh` + `b2d/base_agent.py`：CARLA0.9.15 + Bench2Drive + Bench2DriveZoo/team_code、默认 `bench2drive220.xml`、Epic、track SENSORS；**3 相机** CAM_FRONT(0.80,0,1.60,yaw0)、CAM_FRONT_LEFT(0.27,-0.55,1.60,yaw-55)、CAM_FRONT_RIGHT(0.27,+0.55,1.60,yaw+55)，FOV70，scale0.64→1024×576，`b2d_mid` side crop/overlap0.30/0.17 JPEG20→resize1024×256；IMU(-1.4,0,0,tick.05)/GPS(-1.4,0,0,tick.01)/SPEED20Hz；LIDAR_TOP(0,0,2.0,range64,rot10Hz,600k pts/s,tick.05) 两帧运动补偿半圈扫描/front_left/zoff2/minz0.2/maxz100/histogram；near/far 路线点 30m/80m clip2.0 gate_bias1.0 以 `tp_near/tp_far` + validity 经 `b2d_navigation.py` 注入 status_encoding（`b2d_navigation_enable/require_features`，缺缓存报错）；AutoMoT-style trajectory-only 控制器（PAD→front_left、steer_sign=-1.0、route target 不替代轨迹转向）；strict 权重加载；docs 明确 `run_training_full` 训练 **train+val** 并监控 val（非 held-out validation protocol）。24 Python/18,637 行 AST 通过；3 YAML safe_load；配置/B2D 静态检查通过；`test_firedrive_contract.py` 通过；无 torch/CUDA/NAVSIM/Bench2Drive/CARLA/数据/权重运行；局限：T_c=3 短时域、单帧时序受限、候选池子集、B2D 3 相机/LiDAR/near-far route、LFS 权重未下载；**S7/S5 diffusion-planner/风险评分/候选监督 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

详见 `notes/ad_models/FIREDRIVE_NOTE.md`。

## 7jj. 本轮新增：GGDriver（感知无关 glance-and-gaze 规划器：DINOv2 ViT-S/14+LoRA、4 相机、64 轨迹假设、3m 走廊投影路径对齐 patch 证据；WOD-E2E RFS8.110 / NAVSIM-v1 94.2 PDMS / NAVSIM-v2 navhard 48.6 EPDMS / Bench2Drive 72.18 DS、45.00% SR；CC BY 4.0；paper-only 无代码/权重；planner-architecture/evidence-gating watchlist）

`test_ggdriver_contract.py` 已运行通过（CPU-only 读 snapshot/论文 HTML/元数据，无代码/GPU/数据集/CARLA）：

- **GGDriver: Glance at What Is Shared, Gaze at What Differs for Perception-Free Planning**（arXiv **2611.27330v1**，2026-11-20；cs.AI；comments **14 页/3 图/7 表**；HTML 全文 **7 编号表/3 图**；PDF 20,909KB 未下载；paper **CC BY 4.0**；无 venue/journal ref；作者 Jiawei Sun、Maosen Li、Jiamin Shi、Xiaoxu Zheng、Jiun Tian Hoe、Yechao Bai、Michael Bi Mi；作者单位在 abs/HTML 未正常渲染且 PDF 未下载；**paper-only** 无 repo/project/code/weights/data；GitHub 精确标题检索 0；snapshot 4 元数据文件）
  - **方法/评测**：**感知无关（perception-free）glance-and-gaze 端到端驾驶规划器**：DINOv2 ViT-S/14+LoRA（DrivoR 配置）、4 相机（front/front-left/front-right/rear；WOD-E2E 用 8 相机中 4 个）、G=4 block grid、decoder/scorer L=L_s=4 层、M=64 轨迹假设、走廊宽度 3m（平均覆盖 8.4/64 blocks）；glance 从共享场景特征生成假设；gaze 将每条轨迹走廊投影到相机视图，用几何 mask 在 backbone 原生分辨率 attend 路径对齐 patch 特征精化假设；scorer 对最终 proposal 再投影并按各自路径证据排序；**轨迹即 mask，无需学习/标注，只需轨迹+相机标定**；纯 IL，无语言/世界/奖励模型/感知标签；可原样加到 learned registers/BEV/coarse token grid。WOD-E2E test（4,021 长尾段，RFS/ADE）、NAVSIM-v1 navtest（PDMS）、NAVSIM-v2 navhard（EPDMS）、Bench2Drive 220 路线 CARLA0.9.15 闭环（DS/SR/Effi/Comf/Ability）。
  - **结果（论文 HTML，未实测）**：**Table1 WOD-E2E test** RFS8.110/5s ADE2.682/3s ADE1.213（scenario RFS Constr8.768/Inters8.224/Ped8.100/Cyc7.854）vs DriveMA8.075/2.662/1.163、NTR7.998/2.755/1.190、RAP ensemble8.043/2.646/1.174、DrivoR 复现7.783/2.956/1.265、DrivePI7.516、AutoVLA7.557；**Table2 NAVSIM-v1 navtest** NC98.9/DAC99.0/TTC96.3/Comf100/EP91.5/**PDMS94.2** vs DrivoR93.1、RAP-DINO(10×)93.8、DriveSuprim93.5、Hydra-MDP++91.0、DiffusionDrive88.1、human94.8；**Table3 NAVSIM-v2 navhard** **EPDMS48.6** vs DrivoR48.3、ZTRS(RL)48.1、GTRS-Dense45.0、RAP-DINO39.6、DiffusionDrive27.5、LTF24.4（DrivoR registers glance 50.9，Table6）；**Table4 Bench2Drive 闭环 220 路线** **DS72.18/SR45.00%/Effi178.35/Comf35.14/Ability45.08** vs DriveTransformer63.46/35.01/100.64/20.78/38.60、DriveAdapter64.22/33.08、ThinkTwice62.44/31.23、TCP-traj59.90/30.00、UniAD45.81/16.36、VAD42.35/15.00（+8.0 DS over best compared DriveAdapter、+26.4 over UniAD；merging/overtaking 优势最大、giving way 最弱、comfort 低于慢速基线）；**Table5 gaze 消融**（WOD-E2E RFS/NAVSIM-v1 PDMS）glance only7.87/88.21→decoder7.93/90.41→scorer8.02/92.63→both8.07/94.20；random same-count7.71/83.23（差于无 gaze）；all64 blocks7.98/90.15；scorer-only 相对 glance +0.15 RFS/+4.4 PDMS、decoder-only +0.06/+2.2；**Table6 跨表示** DrivoR registers+gaze 93.8 PDMS(+0.7)/50.9 EPDMS(+2.6)、DiffusionDrive BEV +2.0/+2.6、token grid +6.0 PDMS；**Table7 开销**（NAVSIM-v1 672×1148 4cam 单 H200 batch1）40.8→53.6M 参数(+12.8M)、56.5→68.9ms(+12.4ms,+22%)、head GFLOPs2.2→40.5（total+2.1%，backbone1852.4 不变）、peak memory504→593MiB(+89)、weights188→237MiB(+49)。
  - **审计/边界**：**paper-only**；arXiv abs/HTML 无 repo/project/code/checkpoint/data URL；GitHub 精确标题检索 0；snapshot 4 元数据文件；`test_ggdriver_contract.py` 通过；paper CC BY 4.0；外部 WOD-E2E/NAVSIM v1/v2/Bench2Drive/DrivoR/DiffusionDrive/DINOv2/LoRA 条款独立；无本地 GPU/数据/CARLA；局限：gaze 只取路径沿线证据、路径外靠粗 token；需准确相机标定；闭环仅仿真；4 相机（非 S7 fixed-rig 6V+LiDAR+5radar）；WOD-E2E 4/8；giving way 最弱、comfort 较低；无代码/权重；单位元数据缺失；**S7/S5 规划器架构/感知无关证据门控 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

详见 `notes/ad_models/GGDRIVER_NOTE.md`。

## 7jk. 本轮新增：DriveEL（HUST/Anyverse Dynamics/Horizon Robotics，Qwen3.5-2B driving VLA 经验学习：on-policy 失败经验抽取 + VLM 四段分析 + clip 去冗余 + re-rollout 验证；Stage1 EgSFT 混合上下文 + Stage2 on-policy context distillation EI 迭代；NAVSIM v2 90.6 EPDMS / HUGSIM zero-shot 60.6 PDMS / Senna-2 FDE0.552；CC BY 4.0；project-page repo 无代码/无 LICENSE；experience-learning/post-training watchlist）

`test_driveel_contract.py` 已运行通过（CPU-only 读 snapshot/论文 HTML/项目页 repo 元数据，无代码/权重/数据/GPU/CARLA）：

- **DriveEL: Learning to Drive from Experience**（arXiv **2612.01252v1**，2026-12-01；cs.CV；comments **17 页/9 图/15 表**；HTML 全文 **15 编号表（Tables 1–8 + A1–A7）/9 图**；PDF 5,691KB 未下载；paper **CC BY 4.0**；无 venue/journal ref；作者 Yuehao Song、Yueting Zhu、Kaicheng Zhang、Shaoyu Chen、Hao Gao、Hui Sun、Qian Zhang、Xinggang Wang（HUST；Anyverse Dynamics；Horizon Robotics）；项目页 repo **`Ambitious-idiot/driveel-project`** commit **`d365b2af469d20aa8d4646a13d9273f86016171c`**（2026-12-04；main；**无根 LICENSE**/GitHub API null；静态项目页 16 entries/15 blobs：README/index/script/styles/.gitignore + 10 PDF/PNG 资产 7,177,055B；无 ML 代码/权重/checkpoint/数据；README 称 source repository 目前 private、待有公开 code link 时添加；snapshot 4 元数据文件）
  - **方法/评测**：**面向 Qwen3.5-2B driving VLA 的经验学习框架**：on-policy rollout → 失败帧选择（碰撞/严重轨迹偏差，排除成功帧）→ 结构化动作/结果信息（每步轨迹坐标、相邻差、相对参考轨迹偏差、碰撞风险、最终位置）→ VLM/LLM 四段分析（场景描述/识别问题/偏好行为/经验总结；引用 Qwen3.5；coach 规模 Appendix A4.3 消融）→ clip 级去冗余（≤3 条经验/clip）→ 经验条件化 re-rollout 验证平均驾驶分数（NAVSIM v2 failure threshold 90、最小提升 0.5）；**Stage1 EgSFT** 以 ρ=0.5 混合经验上下文 prepend + 周期刷新；**Stage2 EI** 基于 on-policy context distillation（同参数 student 无经验/teacher 加经验，teacher stop-gradient，student 以 JSD 对齐 student 采样前缀上的 token 分布），交替 refresh/EgSFT/EI 默认 2 轮，最终推理**无需经验上下文**；基础 Qwen3.5-2B。配置：Senna-2 EgSFT lr1e-6/bs1024/steps1000/ρ0.5/refresh500，EI lr5e-7/bs512/steps500/temp1/refresh500/2 rounds；NAVSIM v2 EgSFT lr1e-6/bs64/steps200/refresh50，EI lr5e-7/bs64/steps50/refresh50/2 rounds；先 navtrain 20 epochs SFT。
  - **结果（论文 HTML，未实测）**：**Table1 NAVSIM v2 navtest** DriveEL NC99.3/DAC97.5/DDC99.6/TL99.9/EP87.5/TTC98.7/LK98.1/HC98.3/EC85.4/**EPDMS90.6**（NC/TL/LK/EPDMS 最优）vs DriveWLA90.1、Coworld-VLA90.0、Senna-2 86.6、ELF-VLA87.1、DriveWorld-VLA86.8、DriveVLA-W0 86.1、RecogDrive83.6、ResAD85.5、DiffusionDrive84.5；**Table2 HUGSIM zero-shot 闭环** DriveEL NC66.9/DAC97.0/TTC61.4/COM96.4/**PDMS60.6**/RC53.9/HD-Score Easy83.9/Med54.5/Hard29.1/Extreme11.3/Avg44.1 vs DriveWLA54.9/55.0/41.5、UniAD49.4/31.2、DrivoR44.8/32.5、LTF36.5/23.1、VAD28.3/13.9（+5.7 PDMS/+2.6 HD）；**Table3 Senna-2 开环** DriveEL **FDE0.552/ADE0.205/CR0.279%** vs Senna-2 .597/.225/.288、Senna .633/.236/.294、ResAD .634/.234/.378、VAD .722/.262/.621、GenAD .806/.290/.520、TransFuser .844/.297/.981（相对降 7.5%/8.9%/3.1%）；**Table4 奖励基线** DriveEL .552/.205/.279 vs RS+DS .610/.228/.332、RS+LLM .584/.217/.308、GRPO+DS .610/.225/.318、GRPO+LLM .592/.218/.307（相对降 5.5%/5.5%/9.1%）；**Table5 抽取消融** full FS+CC+RV .585/.218/.310 vs 去FS .594/.220/.334、去CC .590/.219/.317、去RV .591/.220/.320；**Table6 阶段** Stage1 .566/.209/.314、Stage2 .587/.218/.320、both .559/.208/.285、+Repeat .552/.205/.279（无经验推理）；**Table7 NAVSIM v2** SFT87.0→Stage1 90.2→both90.6；**Table8 上下文** experience 两轮无上下文 0.571 FDE vs reasoning .584/reflection .582；**Scaling** EgSFT 8K steps 相对 FDE 降 12.8%（有经验引导），无引导仍降 8.6% 且比标准 SFT 好 5.4%；交替 EgSFT/EI 持续改进，单独延长有限/EI 退化。
  - **审计/边界**：**project-page repo only**（无 ML 代码/权重/数据/无根 LICENSE）；`test_driveel_contract.py` 通过；paper CC BY 4.0；外部 Qwen3.5/NAVSIM v2/HUGSIM/Senna-2/DriveWLA/Coworld-VLA 条款独立；局限：训练仍开环、经验抽取依赖参考轨迹比较、周期刷新不保留跨迭代累计知识、依赖 VLM coach 质量/成本、base Qwen3.5-2B；无本地 GPU/数据/CARLA；非 CARLA0.9.16/B2D/fixed-rig6V/S5/LEAD；**S7/S5 driving-VLA 经验学习/后训练 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

详见 `notes/ad_models/DRIVEEL_NOTE.md`。

## 7jl. 本轮新增：Self-Regulated Online Adaptation（同济/NTU，端到端驾驶测试时在线自适应：历史 replay 自监督提议 + 反馈校准 Scale + 证据引导 Gate；nuScenes 8 backbone 平均 RR46.1% L2 / 17.9% BoxCol、NAVSIM 5 planner 平均 6.4% PDMS、Bench2Drive DEV10 pilot；arXiv nonexclusive；paper-only 无代码/权重；online robustness/test-time adaptation watchlist）

`test_self_regulated_adaptation_contract.py` 已运行通过（CPU-only 读 snapshot/论文 HTML/元数据，无代码/GPU/数据集/CARLA）：

- **Self-Regulated Online Adaptation for End-to-End Driving**（arXiv **2612.09568v1**，2026-12-06；cs.RO；无 comments/journal ref；HTML **7 编号表/4 图**；PDF 11,395KB 未下载；paper **arXiv nonexclusive-distrib 1.0**；作者 Shiyu Fang、Yiming Cui、Qihang Huang、Zhan Chen、Zirui Li、Chengkai Xu、Yuhang Zhang、Yicheng Guo、Peng Hang、Chen Lv、Jian Sun（Tongji University；Nanyang Technological University）；**paper-only** 无 repo/project/code/weights/data；GitHub 精确标题检索 0；snapshot 4 元数据文件）
  - **方法/评测**：**测试时在线自适应**：可训练参数 θ_t + 冻结权重 w；未标注自适应目标给优化器一步提案 d_t=θ̃_t−θ_t；**θ_t^+=θ_t+b_t α_t d_t**；① **自监督更新提议**：replay 历史规划上下文 origin s，比较预测轨迹前缀与已观测完成 ego 位移 y_obs=Π_xy(G_s^-1 G_{s+k})（s+k≤t），对已完成 offsets 用 SmoothL1 残差求梯度，Adam 一步（基础 lr）得 d_t；无完成样本不更新；② **反馈校准缩放 Scale**：候选 α∈A（含 1），θ_t+αd_t，在历史 probe 上下文+观测运动上计算 scoring loss（direct replay 用当前提案/archived train-next replay 用过去提案在后续转移评估），历史证据选择幅度偏好、live gradient 定方向；③ **证据引导提交 Gate**：历史几何轨迹误差 E_j(θ) 与容差 τ_j=max(τ_abs, τ_rel E_j(θ_t))，候选使误差恶化超容差或当前计划变化不利则拒绝提交，否则 b_t=1；仅用观测历史/ego 运动/已有反馈，**不访问未来标注或评测分数**。评测：nuScenes 8 backbones Gaussian noise（L2/BoxCol/RR）、NAVSIM 5 planners（PDMS/safety）、Bench2Drive DEV10（DS/SR/Col）、fog/snow/brightness/GPS（σ0.25m/轴）、Scale/Gate 消融、dynamic vs fixed scaling、online baselines Tent/SAR/PALM/CONGA/DeYO；A800 GPUs。
  - **结果（论文 HTML，未实测）**：**Table1 nuScenes** 平均 **RR46.1% L2/17.9% BoxCol**：UniAD .94/1.38/1.26（26.1%）& Box .29/.95/.81（19.8%）；ST-P3 3.27/5.28/3.94（66.5%）& 1.52/5.25/4.10（30.9%）；SparseDrive .60/.78/.71（41.8%）& .10/.42/.32（31.5%）；DistillDrive .58/.80/.72（32.2%）& .07/.31/.28（10.9%）；DiffusionDrive .57/.77/.74（17.4%）& .08/.33/.33（0.9%）；Impromptu-VLA .31/.31/.31（56.9%）& .08/.11/.11（17.1%）；CoIRL-AD .62/.65/.62（90.7%）& .17/.24/.24（3.0%）；UniDriveVLA .70/.79/.76（37.6%）& .22/.24/.24（28.8%）。**Table2 NAVSIM** 平均 **RR6.4% PDMS** 全正：DiffusionDrive 88.08/77.86/78.65（7.7%）+0.18/+0.68/+0.64；WoTE 88.32/79.78/80.16（4.5%）；GoalFlow 91.40/88.10/88.42（9.9%）；MeanFuser 89.02/75.53/76.24（5.3%）；TransFuser 83.39/71.55/72.12（4.8%）。**Table3 Bench2Drive DEV10 闭环**：DriveTransformer clean55.34/30/50→noisy34.75/20/80→ours43.22（41.2%）/20（0.0%）/70（33.3%）；UniAD 52.29/30/30→44.43/20/80→51.81（93.9%）/20（0.0%）/70（20.0%）；TCP-traj 54.56/20/60→48.76/10/80→55.76（120.6%）/30（200.0%）/50（150.0%）；平均 RR85.2% DS/66.7% SR/67.8% Col。**Table4 扰动**平均 RR：Fog83.9%/29.6%、Snow47.2%/8.9%、Brightness130.2%/26.8%、GPS7.8%/20.1%。**Table5 Scale/Gate（Impromptu-VLA）**：Fixed .31（2.0%）/Box .12（−11.8%）；+Gate .31（27.9%）/.11（11.8%）；+Scale .31（14.3%）/.11（15.8%）；Scale+Gate .31（56.9%）/.11（17.1%）。**Table6 dynamic vs fixed（SparseDrive）**：Noisy1.49/1.29；α1 1.48/1.21；α4 1.44/1.11；α16 1.37/.93；α32 1.35/.88；α64 1.36/.83；dynamic **1.34/.82** 最佳。**Table7 在线基线（UniAD）**：Noisy1.38/.95；Tent1.38（−2.0%）/.80（22.3%）；SAR1.29（19.8%）/.83（17.2%）；PALM1.36（2.5%）/.84（16.4%）；CONGA1.37（2.0%）/.80（21.4%）；DeYO1.29（19.3%）/.82（18.9%）；Ours **1.26（26.1%）/.81（19.8%）**（最大 L2 恢复同时保留 BoxCol 降低）。
  - **审计/边界**：**paper-only** 无 repo/project/code/weights/data；GitHub 精确标题检索 0；snapshot 4 元数据文件；`test_self_regulated_adaptation_contract.py` 通过；paper arXiv nonexclusive-distrib 1.0；外部 nuScenes/NAVSIM/Bench2Drive/UniAD/ST-P3/SparseDrive/DistillDrive/DiffusionDrive/Impromptu-VLA/CoIRL-AD/UniDriveVLA/Tent/SAR/PALM/CONGA/DeYO 条款独立；无本地 GPU/数据/CARLA；HTML **无独立 Limitations**；caveats：纯仿真、DEV10 10 路线小 pilot、SR 恢复 0% 两 backbone、碰撞路线仍 70；Appendix B adaptation configs/scopes 不在 HTML；未报告运行时/开销；非 S7 fixed-rig 6V+LiDAR/radar/CARLA0.9.16/B2D0.0.4/S5/LEAD；**S7/S5 在线鲁棒性/测试时自适应 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

详见 `notes/ad_models/SELF_REGULATED_ADAPTATION_NOTE.md`。

## 7jm. 本轮新增：Multi-Evidence Attention（北京航空航天大学杭州国际创新研究院/清华车辆与运载学院/香港城大/国科大；前视 Drive-JEPA 直出 planner 规划器内部注意力重设计：Sigmoid-L1 归一化注意力替代 softmax 竞争 + 单 decoder 层零初始化全协方差二阶证据聚合；NAVSIM PDMS90.5 / Navhard EPDMS33.5；paper-only 无代码/权重；planner-attention/architecture watchlist）

`test_multi_evidence_attention_contract.py` 已运行通过（CPU-only 读 snapshot/论文 HTML 元数据，无代码/权重/数据/GPU/CARLA）：

- **Multi-Evidence Attention for Autonomous Driving Planners**（arXiv **2612.07348v2**，v2 2026-12-15/v1 2026-12-04；cs.RO 主类+cs.CV；无 comments/journal ref；HTML **14 编号表/7 图**；PDF v2 1,227KB/v1 8,087KB 未下载；paper **arXiv nonexclusive-distrib 1.0**；作者 Lechen Hu、Zhengxian Chen、Maolin Wang、Yuhang Cheng、Zhirong Liang、Chaosheng Huang、Mingxuan Zhang、Jun Li）
  - **方法/评测**：把规划视为多证据决策：softmax 指数竞争导致有限训练下学习动态不均衡、次主导但安全关键证据拟合误差大，在安全边界附近不成比例影响规划；① Sigmoid-L1 归一化注意力 `a_i(L)=σ(z_i)^L/Σσ(z_j)^L`（L=1.00；规划 encoder+decoder；放松指数竞争、保留排序）；② 二阶证据聚合（证据值加权协方差/全协方差投影，仅单 decoder attention 层、零初始化、冻结原 planner）。训练：Drive-JEPA 直出 planner（前视视觉）；Stage1 预训练 Drive-JEPA planner epoch12 初始化/冻结视觉 backbone/训练规划 Transformer+预测头；Stage2 仅训练 covariance projection+FP32 covariance/BF16；1×RTX PRO 6000 Blackwell。
  - **结果（论文 HTML，未实测）**：**Table1 NAVSIM navtest** NC99.1/DAC97.7/TTC96.4/Comfort100/EP84.1/**PDMS90.5**（3-seed 90.45±0.01）vs Drive-JEPA reproduction89.2/PerceptDrive90.4/DriveLaW89.1/Drive-JEPA direct89.0/DriveVLA-W0 88.4/Epona86.2；**Table2 Navhard** EPDMS**33.5** vs Drive-JEPA reproduction31.7/Epona31.6/DriveLaW30.6/LTF+SimScale30.3/LTF23.4（+1.8）；**Table3** 89.2/31.7→+Sigmoid-L1 90.3/32.7→+covariance90.5/33.5；**Table4** L=.25/.50/.75/1.00 89.5/90.2/90.1/90.3 vs softmax89.2；**Table5** none89.2/decoder-only90.2/encoder+decoder90.3；**Table6** 探针 ranks1–5 .839/.816/2.7%、6–32 .858/.829/3.4%、33–129 .851/.808/5.1%；零/低分场景 +43.0/+9.4 PDMS、7.2%场景~2.1 PDMS、挽回243/新增117、零分520→394（−24.2%）；风险token高分抑制−11.9 vs −1.6、低分ranks6–32 +1.8 vs +1.5。
  - **审计/边界**：**paper-only** 无 repo/project/代码/权重/数据；GitHub 精确标题检索 0；snapshot 4 元数据文件；`test_multi_evidence_attention_contract.py` 通过；paper arXiv nonexclusive-distrib 1.0；外部 Drive-JEPA/NAVSIM/Navhard/DriveVLA-W0/PerceptDrive/Epona/DriveLaW 等条款独立；仅前视 Drive-JEPA/NAVSIM/navhard；其他传感配置/proposal-based planning 未来工作；非 CARLA0.9.16/B2D/fixed-rig6V/S5/LEAD；planner-attention/architecture watchlist（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

详见 `notes/ad_models/MULTI_EVIDENCE_ATTENTION_NOTE.md`。

## 7jn. 本轮新增：OmniSpec-World（港科大广州 Xilai Li/Lei Zhu；2.54B 3D block-causal 视觉融合世界模型：Wan2.2-TI2V-5B 20-block 前缀+rank-16 LoRA/CN-BDF AdaLN、frozen Wan2.2-VAE+rank-4 thermal LoRA、96-D reliability/Ridge、W=6 rolling KV、K=8 posterior、模态非对称零相位恢复级联+bit-exact 旁路、signed band-bounded readout、配准 RGB+LWIR 因果 8 帧流式、blackout/AGC/TempWorld-Bench；OmniDeg-Bench PSNRmax25.36/SSIM0.6338；code Apache-2.0 短声明、Scheme B 权重未在 repo 未下载；multispectral perception robustness/degraded-sensor world-state estimation watchlist）

`test_omnispec_world_contract.py` 已运行通过（CPU-only 读 snapshot/论文 HTML/GitHub 代码文档 config/manifest/license，无权重/数据/GPU/CARLA）：

- **World Models for Visual Fusion: Persistent Scene Estimation under Sensor Degradation**（arXiv **2612.24587v1**，2026-12-15；cs.CV；comments 22 页/11 图+项目页；HTML **18 编号表（1–18）/11 图**；PDF 17,898KB 未下载；paper **arXiv nonexclusive-distrib 1.0**；作者 Xilai Li、Lei Zhu（香港科技大学（广州））；项目页 `https://ixilai.github.io/OmniSpec-World/`；GitHub `ixilai/OmniSpec-World` commit `2f3dfbaba46c6080253fc42a3858a8b78512dbb7`（2026-12-16T06:47:08Z；main；root LICENSE 783B 短式 Apache-2.0 notice/API NOASSERTION；tree 120 entries/96 blobs/44,138,624B raw；snapshot 6 根文件+code/ 50 文件/191,652B（29 Python/3,280 行；5 YAML；5 pytest suites；8 scripts；verify_ledger.py））
  - **方法/评测**：配准 RGB+LWIR 视觉融合重构为持续因果场景估计；2.54B 3D block-causal Wan2.2-TI2V-5B 20-block 前缀+22.59M rank-16 LoRA/CN-BDF AdaLN；frozen 705.8M Wan2.2-VAE+rank-4 thermal encoder LoRA；15,180 参数 96-D GPUReliabilityNet/Ridge λ12+6 mechanism heads；CN-BDF 闭式 `φ=e/(1+e)`、`e=max(2δ−v,0)`、死区 `2δ≤v→φ=0`、`k=1−a(1−k0)(1−φ)`、k0=0；W=6 rolling clean-endpoint KV、K=8 Welford posterior；模态非对称零相位级联 BoundedFiLMUNet 9.484M+干净流 SHA-256 bit-exact 旁路；signed band-bounded readout 9.515M（5×5 binomial bands、Sobel τ12、7×7 std τ9、增益1.15σ(g)、包络+1e-4、YCbCr）；配准 RGB+LWIR（无 LiDAR/radar）；因果 8 帧 chunk/4n+1 tail pad/原生裁剪/future=0。
  - **结果（论文 HTML/README/MODEL_CARD，未实测）**：**OmniDeg-Bench 216 对** PSNRmax25.36/SSIM0.6338/SSIMmax0.8556/MS-SSIM0.8947/VIF0.3122/MI3.694/FMI0.5400/Qabf0.4956/Nabf0.1072/Q_M0.6855/Q_CV506.6；**Track A 1,958 干净静态对** 31.12/0.7036/MI4.633/Qabf0.6483/Nabf0.0893；RefRT31 26.63/0.742/Nabf0.050；VT-MOT118 28.28/0.692/Nabf0.090；**Track B 2,105 天气对** 18.52/0.6529/Nabf0.1469；**下游** FMB SegFormer-B0 mIoU31.58% vs VIS23.13/IR19.82/SimpleMax21.10/EvoFuse20.22；M3FD YOLOX AP0.3027 vs VIS0.2309/IR0.2007/P2Fusion0.2214/EvoFuse0.2431；VT-MOT 16f blackout 正 MOTA（1,780 GT boxes，+0.3382）；**控制** 16f blackout +5.00dB over No-World-Prior（19.40 vs14.40；EMA19.85）、LoRA rollout MSE −78.2%、FMB Full Matched31.58 vs no World Prior30.02；**Table11** H100 480×640 bf16 readout76.2ms/13.13FPS/0.95GiB、静态266.1/269.0ms/8.75GiB、视频165.1ms/frame/6.06FPS（H200 6.60FPS）/13.39GiB；训练<22GiB/24GB GPU。
  - **审计/边界**：GitHub commit `2f3dfb...` tree 120 entries/96 blobs/44,138,624B raw；root LICENSE 783B 短式 Apache-2.0/API NOASSERTION；DATA_LICENSES 原始数据集不重分发；snapshot 6 根文件+code/ 50 选中文本/代码文件/191,652B（29 Python/3,280 行 AST 通过；5 YAML safe_load；5 pytest suites；8 scripts）；CPU-only：`benchmark/verify_ledger.py` PASS（2,370,551 evals；225 seq/16,658 pairs；176 unique videos）、NumPy/OpenCV corruption/blackout/AGC smoke 通过（9 条件；IR blackout availability=0 暗帧~23/255；AGC gains[T,2]）；`test_omnispec_world_contract.py` 通过；torch>=2.2/safetensors/huggingface_hub 缺，5 pytest 套件未跑；**权重不在 repo/未下载/未验证**：MODEL_CARD/README 声明 Scheme B ~130MB adapters/readout 配 Wan-AI/Wan2.2-TI2V-5B Apache-2.0，但 `scripts/download_weights.sh` 仅 base 下载+手动放置指示，MODEL_CARD（48 行）无 64-hex SHA 值；需空间配准 RGB+LWIR，blackout 为非标定温度视觉估计、双 blackout 不确定性累积；数据集外部条款；非 CARLA0.9.16/B2D/fixed-rig6V/S5/LEAD；multispectral perception robustness/degraded-sensor world-state estimation watchlist（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

详见 `notes/ad_models/OMNISPEC_WORLD_NOTE.md`。

## 7jo. 本轮新增：IBBL-WM（湖北大学/伍斯特理工/中科院/西安交大等；TD-MPC 基线 + 值引导信息瓶颈编码器 IBE + 双向潜世界模型 BLWM；DMControl 16 任务与 CARLA Town03 10Hz 连续控制，CARLA SR97.9/AR3134.8、高斯噪声 σ0.1 SR95.2；arXiv nonexclusive；paper-only 无代码/权重；MBRL 潜世界模型/噪声鲁棒控制 watchlist）

`test_ibbl_wm_contract.py` 已运行通过（CPU-only 读 snapshot/论文 HTML 元数据，无代码/权重/数据/GPU/CARLA）：

- **Information Bottleneck Encoded Bidirectional Latent World Model for Predictive Control**（arXiv **2612.08855v1**，2026-12-05；cs.LG；无 comments/journal ref；HTML **8 编号表 I–VIII/6 图**；PDF 未下载；paper **arXiv nonexclusive-distrib 1.0**；作者 Xuemin Hu、Yinkui Liu、Lejun Xia、Wei Xie、Bo Tang、Long Chen（湖北大学人工智能学院/智能感知系统与安全教育部重点实验室；伍斯特理工 ECE；中科院多模态 AI/复杂系统管理与控制国家重点实验室；WAYTOUS；粤港澳大湾区 AI 与数字经济实验室（深圳）；西安交大人工智能与机器人研究所；OpenSpace Lab））
  - **方法/评测**：基于 TD-MPC 的 MBRL；① 值引导信息瓶颈编码器 IBE（KL 信息压缩项+状态值 `V'(z_t)` 特征保留项，`β_IBE=0.5`）；② 双向潜世界模型 BLWM（前/后向潜状态+奖励预测，`k_f=k_b=2`，前/后向策略网络；TVD Lemma/Theorem rollout 误差界；后向仅训练阶段使用，推理仅 IBE+前向模型+策略）；超参 lr3e-4/`v_max±100`/`B32`/EMAτ.01/`F2`/`σ_min.05`；RTX4090+i9-13900KF，3 trials；DMControl 16 任务 + CARLA 同步 10Hz Town03 Clear Noon（随机起点/目标，max1000 步，低 1–5/高 15–20 背景车平均）；高斯/椒盐噪声、复杂度、rollout 深度。
  - **结果（论文 HTML，未实测）**：**Table II DMControl** mean-allEva/mean-comEva IBBL-WM **851.8/854.4**（9/16 最高；+14.1% vs TD-MPC、+3.7% vs TD-MPC2）vs TD-MPC749.9/748.9、TD-MPC2 814.1/823.7、EZv2 708.6/708.6、Dreamer V3 670.7/669.5、EADreamer 740.7/740.7；**Table III CARLA** IBBL-WM **SR97.9±1.9/CR0/OR0/IR1.1±1.9/ADD143.2±19.9/AR3134.8±398.8** vs SEM2 96.7±1.7/3.3±1.7/0/0/70.8±0.3/2719.1±158.4、TD-MPC 94.3±2.3/0/0/1.9±1.7/110.2±12.6/2680.2±24.8、Dreamer V2 71.0±5.7/29.2±5.7/0/0/55.5±2.7/1655.9±314.8；**Tables IV/V 噪声** 高斯 σ.1 SR95.2 vs w/o IBE86.3、σ.2 58.0 vs22.6、σ.3 17.3 vs0.3；椒盐 p.15 84.7 vs67.3；**Table VI 复杂度** IT4.80ms/TT5.2h/GM5.92GB/PN3.17M vs TD-MPC4.61/3.6/2.39/1.54；**Table VII/VIII** rollout k=1/2/3 均值807.5/859.6/806.6；前/后向误差 .32569/.43993。
  - **审计/边界**：**paper-only** 无 repo/project/代码/权重/数据；GitHub 精确标题检索 0；snapshot 4 元数据文件；`test_ibbl_wm_contract.py` 通过；paper arXiv nonexclusive-distrib 1.0；外部 TD-MPC/TD-MPC2/Dreamer/EfficientZero/EADreamer/SEM2/DMControl/CARLA 条款独立；IBE 依赖有信息量值监督、稀疏奖励退化；CARLA 版本未写、单 Town03/Clear Noon/1000 步/3 trials；连续状态 MBRL 非相机/6V/LiDAR/5radar；非 CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD；MBRL 潜世界模型/噪声鲁棒控制 watchlist（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

详见 `notes/ad_models/IBBL_WM_NOTE.md`。

## 7jp. 本轮新增：StealthDrift（密歇根大学/亚利桑那大学；视觉-only 物理对抗目标位置渐进漂移攻击，规避 VOGUES/PhyScout/VisionGuard 时空一致性防御；CARLA 0.9.15+Apollo 11 Town04 闭环约 89.8% 平均 ASR、nuScenes/物理双车/BEV 评测；摘要物理 70% vs Table IV 58.3% 不一致；匿名代码链接 HTTP 401、无 GitHub repo；arXiv nonexclusive；vision-perception security/robustness watchlist）

`test_stealthdrift_contract.py` 已运行通过（CPU-only 读 snapshot/论文 HTML 元数据，无代码/权重/数据/GPU/CARLA/Apollo/nuScenes/实车）：

- **StealthDrift: Stealthy Physical Mislocation Attack against Vision-based Autonomous Driving Systems**（arXiv **2612.00358v1**，submitted 2026-11-30；cs.CV 主类+cs.CR；无 comments/journal ref；HTML **7 编号表 I–VII/17 图**；PDF 未下载；paper **arXiv nonexclusive-distrib 1.0**；作者 Jiarui Li、Joseph Brewington、Qingzhao Zhang、Z. Morley Mao（University of Michigan；The University of Arizona））
  - **方法/评测**：视觉-only 物理对抗目标位置渐进漂移攻击：车载显示器/动态图案；良性 95th 百分位位移速率（α=.05）+`σ_ben` 稳定性准入；距离分箱最大可交付漂移调度+受控归因比 CAR；VOGUES IoU≥.5 hinge/PhyScout 同深度纹理关键点/VisionGuard 无专门损失；距离条件在线控制+恒速相对距离延迟补偿；可微刚体图案渲染；原型防御 3×多样化 YOLOX（BDD100K 对半训练）+ w1/w10 时序不一致监控（仅报警）。评测：nuScenes 43 move-in/37 move-out；闭环自建 CARLA 0.9.15+Apollo 11 Town04（两车、45m 后相邻车道、距离 [8,45]m 分箱、100 trials×3）；物理双车（Subaru ~5mph，carpool/roadside/parking，10+10 passes，webcam+单目深度）；BEV 开环 UniAD；防御 VOGUES/PhyScout/VisionGuard/Median Blur；基线 ControlLoc/AttrackZone/Xie et al。
  - **结果（论文 HTML，未实测）**：摘要 ASR **73.2% nuScenes/89.8% CARLA-Apollo 闭环/70% 物理**，原型 100% TPR@3% FPR；**Table II CARLA-Apollo 闭环** StealthDrift **93.7±7.57/90.7±12.7/85.3±13.9/93.4±6.1**（无防御/VOGUES/PhyScout/VisionGuard，三防御平均~89.8%）vs AttrackZone 12.5/18.3/31、ControlLoc 18.3/20/22；成功轨迹平均漂移 0.685m 触发急刹/碰撞；**Table III nuScenes** move-in VOGUES .813m/DR2.3/ASR97.7、PhyScout 1.071/4.7/90.7；move-out VOGUES .742/8.1/83.8、PhyScout .807/2.7/83.8；四条件平均 ASR~89%/BADE~0.86m/检出~4.5%；**Table IV 物理** VOGUES8/10,2/10,8/10=60%、PhyScout6/10,2/10,9/10=56.7%（零报警，BADE .395/.367m）；**摘要物理 70% vs Table IV 合并 58.3% 不一致（未解）**；**Table V BEV 开环** 57.1%/~17% 报警，UniAD 占据~48/64 格/规划偏差 .328m；**Table VI 原型** w10 Transfer TPR1.00/FPR.03、White-box .67/.18；**Table VII 迁移** 错配 0/10、匹配 8/10/7/10、ensemble 7/10。
  - **审计/边界**：**paper-only** 无 GitHub repo/根 LICENSE/代码/权重/数据；论文 HTML 匿名仓库 `anonymous.4open.science/r/1-drift-atk-4764/` HTTP 401 not_connected（未克隆/验证）；GitHub 精确标题检索 0；snapshot 4 元数据文件；`test_stealthdrift_contract.py` 通过；paper arXiv nonexclusive-distrib 1.0；外部 nuScenes/CARLA0.9.15/Apollo11/UniAD/YOLOX/VOGUES/PhyScout/VisionGuard/ControlLoc/AttrackZone/pySLAM/BDD100K 条款独立；视觉-only 对 Apollo LiDAR-相机融合无效；BEV 仅开环；物理低速 ~5mph 有限场景/光照、roadside 20%；距离估计误差敏感（.1m~90%/.5m~30%/1m=0）；原型仅报警无响应策略/白盒 TPR 下降；非 CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD；vision-perception security/robustness watchlist（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

详见 `notes/ad_models/STEALTHDRIFT_NOTE.md`。

## 7jq. 本轮新增：WorldOcc（哈工大/中关村实验室/北航；无学习世界模型的实时语义占用闭环仿真器 + 可插拔 actor 策略 + WorldOcc-Bench 占用规划器基准；误差有界刚体算子 Ego Warp-Recenter/Actor Erase-Print；Occ3D-nuScenes Avg IoU/mIoU 75.6/74.1 @1270 FPS、16s 长时域；RLFT n=2 WorldOcc-Score .309；CC BY 4.0；paper-only 代码待发布/无 repo；occupancy environment/benchmark watchlist）

`test_worldocc_contract.py` 已运行通过（CPU-only 读 snapshot/论文 HTML 元数据，无代码/权重/数据/GPU/Occ3D/CARLA）：

- **WorldOcc: A Real-Time Occupancy Simulator Towards Closed-Loop Evaluation with Diverse and Learnable Traffic Behaviors**（arXiv **2611.36881v1**，2026-11-27；cs.AI；无 comments/journal ref；HTML **28 编号表/13 图**；PDF 未下载；paper **CC BY 4.0**；作者 Cong Feng、Jiakai Wang、Haozheng Wang、Pu Feng、Xuesong Bai、Hui He、Xianglong Liu（哈尔滨工业大学；中关村实验室；北京航空航天大学））
  - **方法/评测**：无学习世界模型的实时语义占用闭环仿真器；政策-场景解耦架构；误差有界刚体算子 **Ego Warp-Recenter**（同时刻记录参考重建占用，GPU-resident ~1270 FPS RTX4090；iLQR ego 20Hz 自行车模型）+ **Actor Erase-Print**（擦除/打印重驱动 actor，IDM 启发式 unicycle），避免递归体素预测漂移；可插拔 actor 策略网络（PPO RL actor+critic 91K 参数/1×RTX4090/0.93M steps；BC 78K/300 episodes）学习 normal/adversarial traffic；**WorldOcc-Bench** 经冻结 I2-tokenizer 占用 latent 桥接规划器（OccWorld/Ego-MLP/Go-Straight/BEV-Planner+/++/DiffusionDrive/ResWorld/SSR/WorldEngine）；Occ3D-nuScenes 150 scenes/6,019 frames/2Hz、Occ3D-Waymo 202 scenes/~39,987 frames/10Hz+2Hz、CARLA-SC 16f/1.6s、nuPlan-Occ mini 30 scenes。
  - **结果（论文 HTML，未实测）**：**Table 2 Occ3D-nuScenes** Avg IoU/mIoU **75.6/74.1 @1270 FPS**（Ego Warp-Recenter 算子；1/2/3/8/16s 75.1/74.9、76.1/74.5、75.8/74.8、75.4/72.6、74.5/73.9；log-replay 100/100）vs I2-World49.80/39.73@37FPS、DOME36.36/27.10@6.5FPS、OccWorld26.63/17.14@18FPS、DynamicCity30.0/21.6；**Table 3 Occ3D-Waymo** 2Hz **95.44/95.29**、10Hz **92.84/91.65** vs I2-World zero-shot52.36/36.38、60.97/43.73；**Table 5 WorldOcc-Bench** overall GT-Following .807、WorldEngine RLFT .281/BC .263、BEV-Planner++ .248、BEV-Planner+ .246、DiffusionDrive .242、Go-Straight .224、SSR .207、OccWorld .189（L2 .63m/coll 3.18%）、Ego-MLP .183、ResWorld .034；**Table 19 RLFT** IL base .273→n=1 .293→**n=2 .309 最佳**；**Table 27 CARLA-SC** 16f mean IoU .983±.005/mIoU .943±.018 vs recorded .988/.958；**Table 28 nuPlan-Occ mini** 1s .9015/.6697/Lane .8689→20s .8805/.6248/.8307；**Table 4 训练成本** RL 91K/1×RTX4090/0.93M steps vs DOME 32×RTX4090/2000 epochs、OccWorld 8×/200 epochs。
  - **审计/边界**：**paper-only** 无 repo/project/code/weights/data URL；HTML “Code is prepared for release/Code will be released” 无链接；GitHub 精确标题检索 0；snapshot 4 元数据文件；`test_worldocc_contract.py` 通过；paper CC BY 4.0；外部 Occ3D/nuScenes/Waymo/I2-tokenizer/planner/CARLA-SC/nuPlan-Occ 条款独立；仅占用空间无传感器渲染/感知评测；GT occupancy 输入警告/不建模感知误差；转移界不保证反事实/累积漂移；天气不在模态；1270 FPS 仅算子；代码未发布；无 CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD；occupancy environment/benchmark watchlist（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

详见 `notes/ad_models/WORLDOCC_NOTE.md`。

## 7jr. 本轮新增：SIGMO（Honda Research Institute USA/UIUC；交互感知运动规划：Polygate 多特征 sigmoid 让行评分 + MPPI 风险门控；窄通道/密集汇入 Monte Carlo 73%/38% 成功、MetaDrive 150 场景 92.7% vs IANN-MPPI 89.3%、F1Tenth 15Hz；CC BY-NC-ND 4.0 非商用禁衍生；Submitted to IEEE；paper-only 无代码/权重；interaction-aware planning watchlist）

`test_sigmo_contract.py` 已运行通过（CPU-only 读 snapshot/论文 HTML 元数据，无代码/权重/数据/GPU/MetaDrive/Waymo/F1Tenth）：

- **SIGMO: Sigmoid Gated Interaction-Aware Motion Planning**（arXiv **2611.14414v1**，2026-11-10；cs.RO；comments **Submitted to IEEE**；无 journal ref；HTML **4 编号表/6 图**；PDF 未下载；paper **CC BY-NC-ND 4.0**；作者 Avinash Singh、Manish Saroya、Fatemeh Cheraghi Pouria、Faizan Tariq、Jovin D'sa、David Isele、Yosuke Sakamoto、Sangjae Bae（Honda Research Institute, USA, Inc.；University of Illinois Urbana-Champaign））
  - **方法/评测**：Polygate 多项式 sigmoid 让行评分：TTC（μ3.0s,τ0.5,+）、Σa（μ0,τ1.0,−）、closing-speed ratio（μ0,τ1.0,−）、path（μ0,τ3.0,+）、body-radius proximity（μ4.0,τ0.5,+）；权重 `w_Σa=.30`/`w_speed=.40`/`w_TTC=.80`/`w_I=.20`/`w_path=.10`/`w_base=.90`/`P_bar=.30`；集成进 MPPI 滚动时域规划器作为风险乘子/门控，可配合任意/恒定轨迹预测；名义代价横向目标/横向速度阻尼/速度偏差/控制量/jerk/转向率/车道保持/边界违背/终端目标；MPPI 2000 采样/2 iters/10 步 horizon。评测：窄通道 4 类行人+隐藏 cooperativeness 与密集汇入 Monte Carlo N=100（基线 MPPI/Oracle-yield/Oracle-traj）；MetaDrive 150 场景 vs IANN-MPPI；F1Tenth 1/10 室内实机 15Hz（Asus NUC15 Pro Intel ARC/NPU+Hokuyo 10LX LiDAR）。
  - **结果（论文 HTML，未实测）**：**Table III 窄通道** SIGMO Succ **73%**/Coll25%/T.O2%/Min-d .36m/t_comp70.6s/Stall13.7s vs MPPI69/26/5/.37/71.8/18.1、Oracle-yield70/30/0/.36/69.0/11.3、Oracle-traj93/7/0/.57/66.5/8.2；**汇入** SIGMO **38%**/2%/60%/.62m/21.6s vs MPPI26/2/72/.82/23.1、Oracle-yield49/1/50/.51/20.3、Oracle-traj69/6/25/.26/19.0（窄通道 +4% 成功/stall −24.3%；汇入 +12% 成功/timeout 转成功/min-d −0.2m）；**Table IV MetaDrive 150** SIGMO Succ **92.7%**/Coll7.3%/OOR0.0%/T.O0.0% vs IANN-MPPI89.3/10.7/0/0（3.4% 碰撞转成功）；F1Tenth 平均 **15Hz**，MPPI 汇入失败 vs SIGMO 成功。
  - **审计/边界**：**paper-only** 无 repo/project/code/weights/data URL；摘要仅外部仿真/硬件视频链接；GitHub 精确标题检索 0；snapshot 4 元数据文件；`test_sigmo_contract.py` 通过；paper **CC BY-NC-ND 4.0 非商用/禁衍生**；Submitted to IEEE 无录用/journal ref；外部 MPPI/IANN-MPPI/Social GAN/Waymo Open Dataset/MetaDrive/F1Tenth/Hokuyo/Asus/Intel 条款独立；交通交互模型简单；MPPI 无硬碰撞约束/无形式安全保证；仿真场景有限；实机仅 1/10 F1Tenth 室内、无全尺寸/道路；无代码/权重/数据；无 CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD；interaction-aware planning/safety watchlist（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

详见 `notes/ad_models/SIGMO_NOTE.md`。

## 8. 本轮结论

- 未执行 CARLA/模型实验；没有新的闭环指标。
- 已执行一个 CPU-only adapter shape smoke；结果通过。
- 已确认 S7 横向符号：AutoMoT 执行层 `+y = CARLA 右`；ORION/MindDrive 按 B2D raw 不翻转 y，但需单帧 smoke；不要复用其 PID。
- 已修正 S7 command 映射：`LANEFOLLOW=4` 不是 1；旧映射会静默变 LEFT。适配层先把字符串转 `RoadOption` 整数。
- 已确认 fixed-rig 14 个传感器外参与官方矩阵一致；但 rig JSON 嵌套 spec 传给 `sensor_to_ego` 会静默 identity，离线脚本必须先 flatten。
- 已量化 safety layer 前雷达约 2.02m 的保守距离偏差；雷达 BEV 正确，问题只在 `_radar_front()` 的 ego 近似。
- 已确认 CARLA 雷达速度符号：positive=远离，negative=接近；SDK `closing=max(0,-raw)` 正确，不要翻转。
- 已修正 SimLingo 输出契约：`pred_speed_wps` 是 10×2（2D waypoints），不是 11×2；旧 adapter 的 11 点假设需改。
- 已确认 SimLingo 输入契约：只吃单个 `target_point` + prompt 两个目标点；20×2 route 是输出，不是输入；target point 模式不用 command。
- 已确认 SimLingo 模型前向实际只读 `camera_images` + `prompt`；target_point/speed 等 tensor 字段冗余，目标点/速度必须写进 prompt。agent 的 448 intrinsics 是潜在 448 vs 1024 不一致。
- 已确认 S7 6 相机接口缺口：`ModelInput`/`remote_backend` 只带前视，ORION/MindDrive 缺 5 路；需要新增 `cameras` 字段或隔离 workaround。
- 已量化 6 相机传输：task 嵌套 list ~99MB/帧、PNG ~7.3MB/帧、JPEG20 ~0.34MB/帧；正式方案必须用 `cameras` + JPEG20/二进制，不能塞 task。
- 新增 Orion-Lite 候选：0.1B 视觉-only、B2D DS80.6/SR55.5、267ms/8GB；但 license 未确认，且 fixed-rig 适配问题与 ORION 相同。
- Orion-Lite 标定形状兼容：`lidar2img/lidar2cam` 6 路 4×4 与 fixed-rig JSON 对齐；license 经 GitHub API 确认为 **null/404**，不是 Apache-2.0 已确认。
- 新增 SafeDriveVLA 候选：单前视、Apache-2.0、B2D DS87.29/68.18（CMD）/88.16/68.64（WP）；但 InternVL3-1B + V-JEPA2 延迟/显存需实测，输出是 20 path + 10@4Hz 轨迹，不是 6×2。
- SafeDriveVLA 输出适配：6×2 用 path+desired speed 重采样；10@4Hz 只有 5 个 0.5s 采样，3.0s 需外推；path 短于 speed*3s 时要沿末端外推，不能直接 clamp。
- SafeDriveVLA 输入契约：模型只吃 1 图 + prompt，不读 camera K/extrinsics；fixed-rig 不需要替换标定矩阵，主要风险是 FOV110 vs 64.56。
- 已确认本地 B2D comfort 脚本有三处实现问题（0.1s vs 20Hz、yaw acc 未求导、phase_unwrap 角速度），不能把 smoothness 当可靠舒适度。
- 新增 AutoVLA 对照：Qwen2.5-VL-3B + action codebook/CoT/RFT，B2D 78.84/57.73；Academic License + 无 CARLA agent，不作为 S7 首选。
- SafeDriveVLA target point 来源不同：RoutePlanner 取相邻剩余路线点（约 8/9–10m），AutoMoT 是 10/20m；不能只按字段名映射。
- SafeDriveVLA benchmark 套件：CARLA-F 210 / B2D-C 150 / B2D-Adv 15；能测命令跟随、冲突、对抗；route 数据 CC BY-NC-ND，只做 held-out 评测；comfort 指标仍继承 B2D bug。
- 新增 UniDriveVLA 对照：Qwen3-VL-2B + MoT 三专家，B2D 78.37/51.82；6V + bev + lidar2img，target_point removed；Apache-2.0，但不是 S7 首选。
- 新增 paper note：open-loop L2 不能预测 B2D DS；NAVSIM PDMS/EP 只做预筛，最终必须闭环。
- 新增 Bench2Drive-VL：VLM4AD 闭环评测 + web/base64 解耦（CARLA 3.7/3.8 vs VLM 3.9+）；但 CC BY-NC-ND，只能评测/研究，不是部署后端/S5 教师。
- 发现 SafeDriveVLA padding bug：zero action 是 index 1089，但缺失 token 用 index 0 补齐，10 个缺失 -> 20.04m 前进；S7 adapter 必须修。
- 发现 SafeDriveVLA checkpoint 依赖：全量需 V-JEPA2 + predictor；训练/发布路径不一致，`predictor_ckpt=None` 会静默随机初始化；world model 强制 FP32，smoke 前必须核对 released `config.yaml`。
- 发现 CaRL 训练栈不能直接换 CARLA 0.9.16：`NextRoute`/3 参数 setup/`--gym_port` 只在其 custom leaderboard；eval-only 可试，但需 patch `route_index`。S5 教师采集优先隔离 0.9.15。
- 新增 SparseDriveV2：B2D 89.15/70.00，ResNet-50，6V+LiDAR transform（`bev` 仅可视化）；输出 15×2+6→6×2；license 分支不一致，6V 接口完成后再上 CARLA。
- 新增 LinkVLA watchlist：B2D 91.01/74.55，单前视，C2F 48ms（不含 CoT）；代码/权重未公开，不能替代 SafeDriveVLA。
- 发现 B2D 0.0.4 val 与旧 220 仅 2/220 route id 重叠；旧表 SafeDriveVLA/SparseDriveV2/LinkVLA 与 0.0.4 表 SimLingo/LEAD 不能直接横比，S7 必须固定 XML。
- 完成 SimLingo 输出 adapter：`pred_speed_wps` 10×2 @0.25s → 6×2 @0.5s；`pred_route` 只作转向，不能直接截断。
- 完成 SparseDriveV2 fixed-rig 标定检查：6/6 相机名匹配，但 FOV/K 不同（后视 FOV89 vs 110、fx809 vs 560）；`bev` 仅可视化，不需要 512×512 相机；不是 6V drop-in。
- 完成 S7 FOV mismatch 量化：SafeDriveVLA/SimLingo 110° 前视在 20m 覆盖 2.26× fixed-rig；SparseDriveV2/ORION 70° 为 1.11×；后视 110° 为 1.44×；resize 不能加宽 FOV。
- 修正 SparseDriveV2 `bev`：仅 `BEVCamRender` 可视化，模型/数据集/配置 0 引用；不需要新增 RGB BEV 渲染器，agent fork 关闭 `bevcam_pred` + guard 即可。
- 发现 SparseDriveV2 `lat_reg_final` 是 [lateral, forward]，不是 [forward, lateral]；AutoMoT 需 `[forward, lateral]=[lat[:,1], -lat[:,0]]`，raw 直接用会旋转 90°。
- 确认 SparseDriveV2 `lon_reg_final` 是 m/s（`vel=dist/0.5s`），不是位移；6 个值积分乘 0.5s，5m/s×6→15m。
- SimLingo 输入形状兼容：1600×900/1024×512 裁 30% 后都选 (2,1) tile → 2×896×448；但 FOV 64.56 vs 110 是硬 blocker。
- 发现 LEAD/TFv6 与 fixed-rig 传感器 rig 不兼容：LEAD 2L/4R vs fixed 1L/5R，位置/yaw 不同；S7 不是 drop-in，S5 教师不受影响。
- 发现 SparseDriveV2 `lidar2ego` 硬编码与 fixed-rig 差 90°：硬编码 yaw -90° vs fixed -0.12°；必须用 `T_actor_from_sensor_carla`。
- 新增 Bench2Drive-Speed：2,100 scenarios，target speed/overtake；CC-BY-NC-ND；S7 ModelInput 缺 target_speed/overtake，接入需扩展。
- 新增 BLUE watchlist：B2D 90.58/76.18，单前视 SimLingo + 0.11M gate，2.54× 加速；代码/权重未发布，FOV 风险仍在。
- 确认 LEAD/TFv6 全量训练不适合 3090：batch64/31 epochs/bf16，4×H100；3090 batch proxy≈4.8，只做推理/小规模子集。
- 发现 B2D Dev10 10/10 属于旧 220、0/10 属于 0.0.4；不能替代 0.0.4 val，S7 需另选子集或跑完整 220。
- 发现 SparseDriveV2 `bev` 在 ModelInput/remote 无字段：只有前视 `bev_rgb`、`lidar_bev`、`ivfc_bev_grid`；需新增 `bev_image` + 协议，不能只改 adapter。
- 新增 GraphPilot × SimLingo：训练时 scene graph，测试零开销；B2D 87.4→88.9；Apache-2.0；需 fine-tune + CARLA scene graph，无预训练 checkpoint。
- 生成 SparseDriveV2 fixed-rig 标定包：6 相机 K/lidar2cam/lidar2img + lidar2ego，`K4@lidar2cam==lidar2img`；不含 512×512 RGB bev。
- 验证 S5 construction 类型代理：`trafficcone01`/`streetbarrier` 计入 cone/warning 后，35m 触发 25–50m 减速；不改 prop 名/123D 标签。
- 确认 SparseDriveV2 `bev` 仅可视化：模型/数据集/配置 0 引用；不需要 `bev_image`/512×512 相机，只需 agent fork 关闭 `bevcam_pred` + guard。
- 完成 SparseDriveV2 no-BEV patch：`use_bev_cam=False` 时不请求/不读/不写 bev；CPU/AST 校验通过，行数 +8，其余逻辑不变。
- 新增 SpaceDrive/BEVDriver：SpaceDrive B2D 78.02 为论文数字、公开仓库无 B2D agent；BEVDriver 是 CARLA 0.9.10.1 + LangAuto、4V FOV100；均 watchlist。
- 完成 SparseDriveV2 输出适配：`lat_reg_final` 是 15 个 1m 空间路径点，不是 15 个时间点；按 `cumsum(lon*0.5)` 插值到 6×2，参考实现与上游 `interp_traj.py` 一致。
- 新增 MemoryDrivoR：NeurIPS 2026、AGPL-3.0、B2D DS 34.7/SR 9.5、4V FOV70/110、22.2GB memory bank；审计基线，watchlist。
- 完成 S7 6V 相机包原型：6 路 JPEG20 + K/lidar2img 二进制容器；无 base64，metadata 2448B；缺口只在 `ModelInput.cameras`/remote。
- 新增 AlignDrive：NeurIPS 2026、MIT、B2D 89.07/73.18、6V FOV70/110、输出 15×2 @5Hz；新的 S7 6V 强候选，需 adapter + 6V 接口 + FOV/K。
- 完成 AlignDrive 输出适配：15×2 @5Hz 绝对位置 → 6×2 @0.5s 时间插值；不需要速度积分。
- 核对 AlignDrive 环境：Python3.8/torch1.13+cu116/flash-attn2.3.2/CUDA11.6/CARLA0.9.15；与 SparseDriveV2 torch2.0.1+cu118 不能共用 env。
- 新增 HiP-AD：ICCV 2025、Apache-2.0、B2D 86.77/69.09、6V 无 LiDAR/radar、输出 6×2 @5Hz（1.2s）、GitHub 直链 checkpoint；AlignDrive 备用。
- 完成 HiP-AD 输出适配：前 1.2s 插值 + 后 1.8s 常速度外推；备用方案，不能替代 AlignDrive 的 3s 输出。
- 完成 S7 6V 环境矩阵：SparseDriveV2 torch2.0.1+cu118；AlignDrive torch1.13+cu116+flash-attn2.3.2；HiP-AD torch1.13+cu117+flash-attn2.7；三套不能共用 env。
- 新增 Hydra-NeXt：ICCV 2025、B2D 73.9/50.0、6V 无 LiDAR/radar、输出 6×2+15×2+控制类；CC BY-NC-ND 4.0，只做 benchmark。
- 完成 LEAD S5 construction patch：`trafficcone01/02`→cone、`streetbarrier`→warning；CPU/AST/行为校验通过，+7 行；CARLA 运行时仍待确认。
- 修正 LEAD S5 目标速度：城市 30/50 km/h 是 25–40m→6.75，不是 10.0；10.0 只在 >90 km/h。
- 完成 LEAD S5 `CONSTRUCTION_MESHES` patch：5 类集合，+6 行；`EMERGENCY_MESHES`/`BIKER_MESHES` 不变；语义增强可用。
- 新增 DriveSuprim：AAAI 2026、Apache-2.0、NAVSIM 93.5/87.1；论文 B2D 83.02/60.00，但仓库只有 NAVSIM，无 B2D agent；watchlist。
- 完成 S5 teacher patch 集成：distance + CONSTRUCTION_MESHES + target-speed 三块可共存；S5 35m → 6.75（城市），只有一类 → inf。
- 完成 S7 6V ModelInput wrapper：保留原字段 + 6 路相机 + `cameras` blob；不改 SDK，正式字段仍待加。
- 新增 ReCogDrive：ICLR 2026、Apache-2.0、NAVSIM 90.8/90.4；论文 B2D 71.36/45.45，但 B2D 训练/闭环管线未发布；watchlist。
- 完成 S7 6V pipeline smoke：ModelInput→6 相机→mock backend→6×2→官方 controller，CPU 管线通过。
- 完成 S7 `ModelInputCameras` 子类字段：`isinstance`/旧字段复制/`replace`/`cameras=None` 旧默认值均保持；不改 SDK。
- 完成 S7 remote cameras payload 检查：raw bytes 过不了 `json.dumps`；base64 envelope 可无损过 JSON；服务端仍需显式解码。
- 发现 SparseDriveV2 fixed-rig patch 两个坑：K 已在 constructor 内乘 0.44；B2D `lidar2ego/lidar2cam` 需 `@ C` 并转置。旧“直接替换”片段已修正。
- 发现 AlignDrive 预处理是 640×352（pipeline 0.4+crop8），不是 SparseDriveV2 的 704×384；不能共用预缩放。
- 发现 HiP-AD 是 4×4 `LIDAR2IMG = CAM2IMG @ LIDAR2CAM`（标准不转置），最终 640×352；当前 K+3×4 bundle 可反解 lidar2cam。
- 发现三个 6V 相机顺序不同：HiP-AD 前左/前右与 fixed-rig 相反；新增按 name 分派的 dispatcher。
- 盘点 6V checkpoint：SparseDriveV2 846 MiB（strict=True）、HiP-AD 1119.2 MiB（FP16 + non-strict）、AlignDrive Google Drive size 未知。
- 新增 GeRo：NeurIPS 2026、CC BY-NC-ND 4.0；B2D 81.9/60.1，rollout 85.7/63.9 @0.94 s/frame；无代码，watchlist。
- 完成 6V cameras HTTP loopback：三模型 2246.5 KiB，服务端解码/重排/分派，mock 返回 6×2/20×2。
- 澄清相机 x 轴：不翻图；B2D ego y=left，CARLA y=right；全 6 路方向一致；只转换 target/route/轨迹 y 符号。
- 新增 DeLL：ECCV 2026、MIT、B2D 86.86/68.63；1V+LiDAR、无最终 checkpoint；watchlist/效率参考。
- 完成 6V 输出→controller 集成：三模型 adapter → 6×2 → 官方 controller；零速度正确刹车。
- 新增 LVDrive：arXiv 2605.22089、camera-only VLA、B2D 80.71/58.26；无代码，watchlist。
- 审计 SparseDriveV2 license：B2D 代码 MIT（=upstream）、main Apache、HF 权重无声明；权重条款仍待确认。
- 审计 6V wheel：AlignDrive/SparseDriveV2 全有；HiP-AD FA2.7 无 torch1.13 wheel，需源码编译/升级 torch。
- 确认 HiP-AD FA 是 import-time 硬依赖（6× MultiheadFlashAttention，无 fallback）；暂不作为 3090 备用首选。
- 完成 6V readiness scorecard：AlignDrive primary、SparseDriveV2 conditional（权重 license）、HiP-AD hold（FA 环境）。
- 新增 OpenDriveVLA：AAAI 2026、Apache-2.0、0.5B checkpoint；nuScenes 开环、无 CARLA/B2D；watchlist。
- 盘点 B2D 资产：CARLA 14.68 GiB + base 311.87 GiB ≈326.55 GiB；0.0.4 386.84 GiB、+CARLA 401.52 GiB、两套 713.39 GiB。
- 0.0.4 训练集 44×25=1100；`Town10HD`/时间戳/route 重复是 manifest 解析坑。
- B2D license 表面冲突：GitHub CC BY-NC-ND 4.0 vs HF Apache-2.0；保守按 CC BY-NC-ND。
- 0.0.4 训练/val route key：val 0 重叠；旧 220 有 19 个 key 落进训练（几何未验证）；4 条 val route 缺 weathers。
- 新增 Bench2Drive-Plan：CC BY-NC-ND 特权 planner 基准；自定义 50-route v0.0.3 split；无权重；只作 reference。
- 新增 GWMDriveVLA：多 VLA 框架；B2D 闭环仅 UniDriveVLA + 旧 220；MindDrive 仅离线；无权重；组件 license 混合。
- 新增 B2D HD maps 预算：base 4.81 GiB + 0.0.4 2.93 GiB；完整磁盘 331.36/404.45/721.13 GiB；maps license 未声明。
- 新增 SparseDriveV2 推理资产子集：全 repo 5.85 GiB，CARLA 闭环 0.862 GiB；agent 不读 infos；anchor 需 `data/kmeans/`。
- 新增 GeoAuto：output-level geometry、camera-only inference；B2D 79.69/50.91；无 code/weights；watchlist。
- 补查：官方/B2D route parser 对缺 `<weathers>` 返回空列表，不会崩。
- 新增 CurbDrive：Orion-Lite 安全 plug-in；B2D 78.34→82.49；+2.32% latency；code/weights 未发布。
- 新增 HiP-AD FA2.3.2 fallback：API 级兼容；FA2.7 无 torch1.13 wheel 的 blocker 可降为“候选 wheel，需 smoke”。
- 新增 B2D map NPZ 格式：抽样单 `arr.npy`；Town13 ZIP64；loader 用 `data['arr']` + allow_pickle。
- 新增 B2D map `arr` schema：Town01 object (98,2)；0.0.4 去重 −19.2% segments/−34.6% points；base 需 legacy repairs。
- 新增 B2D route 长度：old 220 23.107 km/median 104.3 m；0.0.4 24.061 km/median 129.2 m（+23.9%）。
- 新增 B2D-Plan MapStore 兼容：Town01 `arr` schema 通过；未跑几何组装。
- 新增 Qwen-Drive：Apache-2.0 4B VLA；NAVSIM 88.2/90.7；12.83 GiB；无 B2D/CARLA；watchlist。
- 新增 InteractVLA：imagined interaction/GRPO；B2D 91.13/76.27；无 code/weights；32×A100；watchlist。
- 新增 B2D map Town02/Town10HD：0.0.4 继续去重；Town10HD 3 StopSign triggers -> B2D-Plan crosswalk caveat。
- 新增 StopSign 扫描：Town03 20、Town07 19、Town10HD 3；不是 Town10HD 特例。
- 新增 Town04/Town06 StopSign：8/1；抽样 7 town 中 5 个有 StopSign。
- 新增 Town05/Town15 StopSign：33/7；抽样 9 town 中 7 个有 StopSign。
- 新增 B2D-Plan StopSign skip patch：StopSign 不再进 crs_info；未 apply；静态校验。
- 新增 AgentMoT：agentic MoT；B2D v0.0.3 94.48/85.45、v0.0.4 92.33/82.73；无 code/weights；5090 103.57ms。
- 新增 AutoMoT：ICML 2026；B2D 87.34/70.00；1V FOV110+LiDAR；13.44GB；code+HF Apache-2.0；GitHub LICENSE 缺失。
- 新增 BridgeDrive：ICLR 2026；B2D PDM-Lite 87.99/74.99、LEAD 96.34/89.25；3V+LiDAR+4R；2×628MB；license 缺失。
- 补检 Fail2Drive：IROS 2026；200 条=100 对；17 族/31 类型；全 Town13；plugin 接 B2D；simulator 12.78GB；HF 资产无 license。
- 新增 WZPlanner/WorkZonePlan：arXiv 2609.19393；work-zone 149,478+5,178；228 B2D-format routes；BF++ 63.0/64.4 DS；code 404。
- 新增 MCL-VLA：arXiv 2612.17896；B2D 92.59/80.76；F2D Gen 78.5/67.0；644M；1.58–1.64s/tick；未放权重。
- 新增 ActionTTT：arXiv 2612.11112；几何 TTT；B2D 97.07/89.6（BridgeDrive）；256.2ms B300；无 code/weights。
- 新增 UNIVERSE：NeurIPS 2026；Apache-2.0 code；9.33GiB ckpt+Wan2.2；B2D 开环 L2 1.33/碰撞1.19%；非闭环。
- 新增 FIVE-VLA：NeurIPS 2026；641M；B2D 90.95/77.27；F2D Gen 77.5/67.0；A100 29.96fps；checkpoint Coming soon。
- 新增 Safe2Drive：arXiv 2606.00191；100=75 work-zone+10 jaywalking+15 occluded-VRU；LEAD 94.70→39.95，SimLingo 85.07→41.00；code 未发布。
- 新增 PACR：arXiv 2612.03194；Apache-2.0 loss+weights；P≥4；880 episodes；CARLA0.9.15/3090；DiffAD Van +5.2 DS/+8.2 SR。
- 新增 DRIFT：arXiv 2611.24719；255M/120M；B2D 97.03/89.39（LM）、95.97/86.52（无 LM）；Jetson 28.52 FPS；repo 仅 README。
- 新增 TD-SRFT：AAAI 2027；SimLingo 86.06/68.52→91.41/77.78；TFv5 +5.97 DS；Longest6 29/65→36/76；8×H20 146.93 GPUh/轮；无 code。
- PACR CPU smoke：S7 6×2 通过；straight=0、van/snow turn=0.1565、grad=5.414；CPU only。
- 新增 Longest6 v2：36 routes/Town01–06；median 1.556km/total 55.618km；用 split XML；combined 旧 schema。
- 新增 Patronus：TONY 20Hz safety + async Alpamayo 1.5 10B；4-bit/16GB；10.9s median；36 ep audit；无 B2D/无 code。
- 新增 AnchorVLA：B2D 89.92/77.28；74ms；20+10 waypoints；InternVL2-1B；无 code/weights。
- 新增 SteerVLA：B2D 90.71/73.64；long-tail 91.91 vs 83.87；construction 96.50 vs 62.66；无 code/weights。
- 新增 SWIFT：2B+0.3B；6V B2D 80.30/56.36；109.9ms；2×H20；无 code/weights。
- PACR sensor profile：passenger native；micro/performance/van 只 6 相机无 LiDAR/radar；S7 5 radar 超 challenge max4。
- Longest6 parser：实际 RouteParser 36/36 split 成功（1466 keypoints/429 scenarios）；combined 直接 AttributeError。
- PACR evaluator validation：local evaluate.py 也调用 validate_sensor_configuration；S7 5 radar 被拒。
- B2D/F2D parser：B2D 220/220、F2D 200/200 可读；F2D 31 Base 空 scenarios/entries 179。
- S7 sensor limits：所有主要 wrapper radar max4，S7 5 radar 全超；官方评测前需减到 ≤4。
- 新增 SV-WAM：6V NAVSIMv2 EPDMS 91.0；342ms H20；training-only video；无 code/CARLA。
- 新增 SimWAM：单前视 384×672、6B、NAVSIM PDMS 91.9（IL 90.3+RL）；FVD 36.3；A100 518ms；推理仍跑 5B video prefill；输出 8×3@2Hz 前6点对齐 S7；LICENSE MIT vs README Apache-2.0 矛盾；非6V/无CARLA。
- 新增 PerlAD：IEEE RA-L 2026；向量空间伪仿真 RL + PWM；6V SparseDrive 系；B2D 220 DS 78.70/SR 57.27、DOS 86.83；无公开 code/weights；B2D 版本未 pin。
- 新增 DriveVLA-W0：ICLR 2026；单前视 256×144；NAVSIM 88.4/90.2/93.0/87.2、v2 86.1；H200 query 74.3ms；部分代码、根 LICENSE 缺失、HF 权重未核；非6V/无CARLA。
- 新增 DOS：ReasonNet CVPR 2023；100 条 Town05 遮挡场景（4×25）；旧 parser 100/100、新 0.9.15 parser 失败；CARLA 版本引用矛盾；旧 radar≤2；需移植。
- 新增 DriveVA：ECCV 2026；单前视 832×480 Wan2.2 视频-动作模型；NAVSIM PDMS 90.9；B2D 1.33/1.79% 是开环规划指标非闭环 DS/SR；paper CC BY-NC-ND vs repo Apache-2.0 冲突。
- 新增 ExploreVLA：ECCV 2026；单前视 2 帧 256×448 Show-o；未来 RGB/depth dense 监督 + entropy 探索 GRPO；NAVSIM PDMS 90.4/93.7 best-of-6、EPDMS 88.8；只发 Stage1 SFT 权重（88.5）；HUGSIM 非 CARLA；非6V。
- 新增 HUGSIM：arXiv 2412.01718v1；3DGS 闭环 Gymnasium 模拟器非 CARLA；6 相机 800×450 前 FOV65.12°近 fixed-rig；无 LiDAR/radar；action acc/steer_rate@4Hz；FIFO/400步/CLI uniad-vad-ltf；CUDA/3DGS 资产重；无 work-zone。
- 新增 SGDrive：CVPR 2026；InternVL3-2B+DiT 层级世界认知；实际 4 帧 cam_f0；NAVSIM PDMS 87.4 IL/91.1 RL、v2 86.2、navhard 27.1；cam_type 未使用；1–2TB 缓存/32×H20；HF 权重未核；非6V/无CARLA。
- 新增 WorldRFT：AAAI 2026；VGGT+ResNet+层级规划+K3 local refine+GRPO 碰撞奖励；NAVSIM 87.0 IL/87.8 RFT（3 前视拼接 256×1024）；nuScenes 0.05% collision；repo 仅 LICENSE+占位 readme、无 code/weights；8×3090 训练；非6V/无CARLA。
- 新增 ReasonPlan：CoRL 2025；SigLIP+Qwen-0.5B；NSP+DeCoT；B2D DS 64.01/SR 34.55%、DOS zero-shot avg 78.02；无 LICENSE/无 checkpoint/需 qwen2 patch；online 仅 CAM_FRONT 与论文 6 图不一致；B2D 70/110 硬编码标定；非6V直接部署。
- 新增 DriveLaW：CVPR 2026；2B LTX-Video+133M planner；单前视 768×1344；NAVSIM PDMS 89.1；FID 4.6/FVD 81.3；nuScenes L2 1.15/0.24%；H20 0.71s/0.21s；code 10steps/18frames vs config5/paper30+5；setup Free-noncommercial vs Apache2；HF 权重未核；非6V。
- 新增 ReWorld：arXiv 2606.27504v2（submitted TPAMI 非录用）；DriveLaW 上三阶段表征学习；单前视 768×1344；NAVSIM PDMS 90.4；FID 4.4/FVD 61.9；UCF probe 80.2%；code 10steps/18frames vs config5/paper30+5；repo 训练配置与论文不一致；setup license 冲突；HF 未核；非6V。
- 新增 TakeAD：IEEE RA-L 2026；接管数据 + 多轮 DAgger/SimPO；VAD-style 6 路环视 768×1280；B2D 220 DS 71.39/SR 40.83%；DOS zero-shot avg 76.67；无公开 code/weights；PDM-Lite 特权 shadow 专家；非 fixed-rig 6V。
- 新增 PCLA-Bridge（代码级 CPU stub 检查）：arXiv 2610.28696v1；PCLA repo Apache-2.0 commit da66f8f7 的 pcla_bridge/ 子目录；无 CARLA server 跑 sensor-only agent；相机 BGR/BGRA→BGRA 不转RGB/resize/FOV校验、无K；blocks privileged/autoware；sample 前视+零LiDAR；需 PCLA 根/carla 类型/agent env；非 S7 6V 适配器/S5 教师不可跑。
- 新增 TrajWAM：arXiv 2611.24192v1；Qwen2.5-VL-3B+轨迹条件 DINOv3 BEV aux；B2D 旧 220 DS 91.53/SR 75.45%（166/220）；bundled 旧 220 XML 与 0.0.4 仅 2/220；RTX5090 3.51s/8.22GiB；6V1600×900 FOV70/110+CAM_BEV+manager真值+JPEG落盘；eval-only；权重 Baidu Qwen Research+DINOv3；非 S7 10Hz/fixed-rig。
- 新增 DriveArena：ICCV 2025；非 CARLA 生成式闭环仿真；LimSim/SUMO 10Hz + SD1.5 WorldDreamer 6×224×400→900×1600；FastAPI；根 Apache-2.0 但 LimSim GPL-3.0；端口/文档多处不一致；GUI display+拆分遗留 env；4 闭环路线 UniAD avg PDMS0.667/RC0.137/ADS0.086；HF 权重未核；仅环境参考。
- 新增 World4Scorer：arXiv 2609.36438v1；DrivoR 4V DINOv2-LoRA 64 候选 8×3@0.5s；trajectory-conditioned JEPA + outcome labels + DINOv2 未来锚 + inertial rerank；NAVSIM-v1 94.0/v2 91.4→93.0；B2D 旧 220 adapted 73.27/46.36%；paper CC BY-NC-ND vs code Apache；HF 权重未核；非 S7 6V 部署。
- 新增 MomWorld：arXiv 2609.33737v2 Under Review；MoLWM momentum latent + MoFlow4step；NAVSIM v1 0.902046/v2 0.901055/navhard0.427756+0.428179；论文 B2D 附录 74.07/50.00；main 非 paper-final、checkpoint 未发布仅 SHA、数据排除；NAVSIM 2cam+4LiDAR（非6V）；无 B2D 代码/work-zone；方法 watchlist。
- 新增 Wander：AAAI 2027 accepted；train-distill-adapt 5 CarDreamer 任务（特权 BEV+离散动作）；专家 97.9%→离线学生76.8%→OPD 90.4% vs continue68.5%；repo 无 code/weights/LICENSE（code coming soon）；非 B2D/fixed-rig 6V；方法 watchlist。
- 新增 Reflect-VLA：arXiv 2610.13453v1（未声明 venue）；Reflective Guidance 训练期特权 + 三阶段 Qwen3.5-0.8/2/4B 教师 + Dual-OPSD（s=0.85/top64/reverseKL）；NAVSIM v1 89.3/90.0/91.5、v2 88.8/89.5/91.2、B2D DS 76.03/77.39/80.15/SR 54.54/55.90/59.09%；8×H20 OPSD 1.3/1.7/2.4h per10k；repo 无 code/weights/LICENSE；单前视非 6V；方法 watchlist。
- 新增 CoWorld-VLA：NeurIPS 2026；四类 world expert tokens（semantic/geometric via VGGT/dynamic via V-JEPA2.1/ego trajectory）+ Qwen3-VL-2B + HMEF flow 10 steps；单前视 512×1024 + 4 ego pose；NAVSIM v1/v2 90.0、FVD 32.7；repo Apache-2.0 推理/cache/eval、训练未发布；HF 权重未核；flash-attn 硬编码、cache 只存 Qwen hidden 且 VGGT/JEPA 在线、eval 仅 v1.1 PDM 且 valid-only 均值；vendored VGGT/V-JEPA license 未闭环；非 6V/CARLA；方法 watchlist。
- 新增 DriveDreamer-Policy：NeurIPS 2026；Qwen3-VL-2B + PPD depth + Wan2.1 video + flow DiT；3 前视 576×1024；NAVSIM v1 89.2 PDMS/v2 88.7 EPDMS、FVD53.59、depth AbsRel8.1；repo Apache-2.0 commit f35fe783、训练/推理代码+scripts；paper CC BY-NC-ND 4.0 与 repo Apache 冲突；HF 权重未核；`w_depth=1` 时 action-only infer 仍加载 PPD/CUDA 硬编码/FA2.7.4.post1 固定；非 6V/CARLA；方法 watchlist。
- 新增 DriveWLA：arXiv 2610.17903v2（未声明 venue）；MoT World LTX-Video-2B + Language InternVL3-2B + Action DiT；Cross-Expert Attention（W↔L、A 只读）+ Flow-GRPO；NAVSIM v1 92.3/v2 90.1；HUGSIM non-CARLA zero-shot HD41.47；nuScenes L2 0.94m/col0.09%；Bench2Drive 仅开环 L2 1.61m/col1.06%（非闭环 DS/SR）；无 code/weights；单前视非 6V；方法 watchlist。
- 新增 WA-JEPA：arXiv 2608.20974v2（无 venue，CC BY 4.0；repo Apache-2.0）；V-JEPA 2.1 ViT-L/16 + hybrid future-mask + latent flow + joint future-action predictor；4 相机 256×512×4 历史帧，8 点@2Hz；NAVSIM v2.2 EPDMS 91.7/v1.1 PDMS 91.8；HUGSIM 436 zero-shot HD 0.4462（non-CARLA 3DGS）；480.9M/787.7M/64+32 A800；HF/Meta 权重未核；4 相机非 6V；方法 watchlist。
- 新增 DriveWorld-VLA：ICML 2026；arXiv 2602.06521v1（CC BY 4.0）；InternVL3-2B latent BEV world-action 三阶段；论文 NAVSIM v1 91.3/v2 86.8/nuScenes L2 0.61m/col0.16%；repo 无根 LICENSE/仅 NavSim/NuScenes 未发布/Baidu Pan 权重未核；**代码评测默认 use_fut_frames=True 读 frame11 未来相机+LiDAR 与 future BEV 条件化 latent/reward（非因果泄漏）**，实际用 LiDAR 非 3×C，Transfuser 非 BEVFormer，硬编码 `/e2e-data` 与 `pkl_dir` 写；不可 S7 因果部署；方法 watchlist。
- 新增 DriveWAM：arXiv 2605.28544v1；Wan2.2-TI2V-5B/LingBot-VA + Qwen3-VL-8B guidance + selective KV；单前视 256×448；NAVSIM PDMS 90.1；PhysicalAI 1k 0.47/1.35@3s、0.83/2.47@4s；Table2=Full-cache 非 SelectiveKV(0.89/2.52)；PhysicalAI eval GT updates+chunk reset；NAVSIM eval因果不用VLM；README CLI/缺 requirements/flashattn强制；Apache-2.0；HF/base/Qwen未核；非6V/CARLA；方法 watchlist。
- 新增 Drive-JEPA：arXiv 2601.22032v2；V-JEPA 330h + proposal-centric MTD + momentum selection；NAVSIM v1 89.0/91.5/93.7（README 93.3冲突）v2 87.8；B2D论文64.52/36.82%未发布（b2d yaml=PAD）；无未来帧泄漏；ResNet34实际4相机；v1/v2 config冲突；mmcv CUDA ext/torch2.1/Python3.9；Apache-2.0+setup非商用冲突；HF cache未核；非6V/CARLA；方法 watchlist。
- 新增 Latent-WAM：arXiv 2603.24581v2；ACM MM 2026 Poster；DINOv2-Base SCWE + WorldMirror geometry distillation + training-only DLWM；3 cam 224×448 current frame + ego_status8；NAVSIM v2 EPDMS89.3；HUGSIM paper-only 45.9RC/28.9HD；104M/A100 107ms；eval 强制 CUDA/human_penalty_filter 默认/CLI score 未×100/严格加载；WorldMirror 权重衍生许可警告；ModelScope权重未核；非6V/CARLA；方法 watchlist。
- 新增 DriveFuture：arXiv 2605.09701v1 CC BY 4.0（NeurIPS 2026 poster listing）；future-conditioned latent world model + LatentAlign/PFG；2帧+6cam 双全景2048×512；navhard55.5(GTRS-Dense)/navtest89.9 corrected/v1 90.7；repo 无LICENSE/code/weights，仅README+PNG+2-byte submission.pkl；8×5090；方法watchlist。
- 新增 MOVER：arXiv 2611.30022v1；ResWorld 互补 event-routing（history-occlusion sensitivity−residual，student router，fixed-mass BEV write/read）；nuScenes UniAD L2 0.5528m/CR0.1172%；B2D BridgeDrive-LEAD 96.52±0.65/89.85±1.14% vs uniform 95.92±0.40（DS CI 跨0）；RTX3090 42.5ms/296.3GFLOPs；无 code/weights；static actors routing近uniform/主要训练期prior；方法watchlist。
- 新增 EponaX：arXiv 2611.35081v1 Technical Report；Qwen3-VL-2B 28层 3.1B/2.4B；front512+surround640+nav9 tokens；3帧×6cam；训练期RGB/depth/semantic heads部署关闭；WALT+TrajDiT5+TrajLoop；NAVSIM 92.5/91.8/48.3；上海240km/10Hz/2×RTX5090/64干预/12 safety-related；repo仅静态项目页无LICENSE/code/weights；HF未核；工程watchlist。
- 新增 DriveDistill：arXiv 2612.21380v1（2026-12-14，CC BY 4.0，CMU）；SimLingo 学生 EVA-02-Base+12层512 Llama tiny（137.63M/535.22M vs 957.20M 教师）；B2D 旧220 教师87.75/70.91，学生87.08/65.91 @A40 233.05ms/vision-only 17.48ms（60.4×）；OmniDrive nuScenes 开环 L2 0.34m/col0.31%；无权重/数据、strict=False 矛盾、单前视 FOV110 非6V；方法/效率 watchlist。
- 新增 BridgeSim：arXiv 2604.10856v1（CoRL 2026，CC BY-NC-SA 4.0）；MetaDrive/ScenarioNet 非 CARLA OL/CL 平台（NavHard421/WOMD400/nuScenes143）；OL-CL gap + TTA；NavHard TTA RAP80.92/91.68、DD67.84/79.77、DDv2 61.46/76.86；reactive IDM/Safety-Critical gains；无根 LICENSE/README Apache vs setup MIT/nested B2D CC BY-NC-ND；TTA_scorer heuristic/calibrator 代码与 docs 不一致；无 radar/CARLA/S7/S5；环境/方法 watchlist。
- 新增 Reins：arXiv 2612.22840v1（2026-12-14，CC BY 4.0，valeo.ai）；frontier agent（Claude/Codex/Antigravity）经暂停式 CARLA probe+MCP+code sandbox+感知工具驾驶；B2D 旧220 Gemini94.52/83.18、Sol87.10/69.55、Opus82.94/56.36；F2D gen HM89.4(+1.4%)、BridgeDrive78.3(-16%)、PDM-Lite94.6；setup 钉0.0.4 commit 却 split 旧 bench2drive220.xml（2/220 overlap 0.0.4 val）；F2D 12.8GB 定制CARLA/200 routes held-out；2–20M tokens/route、off-board/API 依赖；非S7/S5；watchlist。
- 新增 KKT-Driving：arXiv 2612.22782v1（2026-12-14，arXiv nonexclusive）；训练期 DAC/NC/TTC 可微安全代价 + near-optimal 专家选择；Drive-JEPA 1C 2帧256×512，310.12M总/5.83M可训；NAVSIM v1 92.2628 PDMS（Stage I 91.3940）；单3090缓存训练 peak~3.33GB；repo 无LICENSE、README/SHA 列weights但tree无weights、仅planner代码；无CARLA-B2D/6V/work-zone；方法watchlist。
- 新增 Coarse-to-Refine（C2R）：arXiv 2612.04922v1（2026-12-03，36 页，NeurIPS 2026 Poster，arXiv nonexclusive）；Qwen3-VL-4B 单次自回归 粗轨迹→显式推理→精轨迹；GSRS（scorer 选 refined 目标）+ RLVR/SWSAPO（segment weights 0.25/0.70/1.60）；单前视 cam_f0 + command + 4 ego 帧 → 8×3@2Hz；NAVSIM v1 92.1 PDMS、v2 87.2/90.4† EPDMS、NavHard 49.6 scorer / 34.0 / 42.8；8×H100、H20 vLLM BF16 1.98s/scene；repo Apache-2.0 无权重、HF 未核、docs/scripts 残留 Curious-VLA；NAVSIM only/单前视非 S7；方法 watchlist。
- 新增 GaLaDrive：arXiv 2612.22137v1（2026-12-14，16 页，arXiv nonexclusive）；语义高斯隐空间 WAM：8 相机 320×608 当前帧 + 42-d causal ego + command（无 LiDAR/radar/视觉历史）→ 28,800 Gaussians×21、GaussianAE 512×32、WorldDiT/ActionDiT 12L/768/12h、单向 MoT、W1/A2 → 8×3@0.5s；NAVSIM v2 Navtest 90.0 / Navhard 36.7 EPDMS；421M/140ms/1.95GB A100；8×B200 训练；repo 无根 LICENSE、checkpoint coming soon、GUSD 非商用 notice；NAVSIM v2 only/8 相机非 S7；world-action watchlist。
- 新增 DriveRSI：arXiv 2612.22613v1（2026-12-14，18页，CC BY-NC-ND 4.0，无venue）；WAM三角色MoT（policy1.76B/simulator7.18B/evaluator0.82B/enc0.14B=9.9B）+ Failure Mining + Joint Post-Training（Flow-GRPO+consensus/anchor）；front 256×448+4历史帧+command→8×3@2Hz（4s）；NAVSIM v1 92.0/92.1、v2 91.7/91.8、navhard36.4/40.1、HUGSIM HD38.8/45.1；A100 0.65s single/1.9s best-of-8；8×80GB训练；repo Apache-2.0 140 files无权重、HF未核；无CARLA/6V/S5；方法watchlist。
- 新增 JoLI：arXiv 2612.17126v2（2026-12-14更新，30页，CC BY 4.0）；双流RGB+360°LiDAR驾驶世界模型（LTX-Video2B/Wan2.1-T2V-1.3B LoRA rank512、ray cross-attn/raxel AdaLN/ray-local坐标/微调LiDAR VAE）；57 poses@12Hz→57帧768×448+可选LiDAR，推理无需观测LiDAR；nuScenes short/long FVD/ADE：WAN 59.2/81.3、0.98m；LTX 69.9/93.1、1.07m；PAI 73.5/111.5、1.28m；A100 43–218s/17.6–19.9GiB；repo Apache-2.0 337 files无权重、HF private/read-access未核；非CARLA/非规划器/无6V/S5；世界模型watchlist。
- 新增 DriveMoT：arXiv 2612.12541v1（2026-12-08，26页，CC BY 4.0，Uber AV Labs）；WAM训练期即插即用 visual expert（DINOv3/DVGT-2 depth，blocks11/13/15/17/21）监督中间未来表征，推理可删零开销；Wan2.2-TI2V-5B DiT+action expert；5帧前视480×832@0.5s→8 future frames+8 waypoints@0.5s；NAVSIM v1 91.5/92.2/92.1、v2 90.9/91.3/91.4、navhard 39.9/40.5/41.0（+1k h 43.9）、HUGSIM HD48.3/49.3/50.2；H100 216ms；无公开code/weights/单前视非S7/无CARLA/S5；方法watchlist。
- 新增 RELACS/COCA：arXiv 2612.10382v1（2026-12-07，18页，CC BY 4.0，ACCV 2026 per README）；COCA CARLA0.9.15 Town13反事实10,367 clips（24–120帧@4FPS，每类50路线，5 rollout）；RELACS Cosmos CV8x16x16+GPT-2 12L/64/8h视频奖励/行为评估器（distance/penalty/state value/6违章）；零样本Nexar ρ/τ/Δr0.33/0.27/0.51、MM-AU0.43/0.35/0.76；RELACS top50%筛选BC数据保持/超Bench2Drive全量；repo MIT 36 files，COCA MIT，checkpoint NVIDIA Open Model License，HF未核；非规划器/无CARLA agent/6V/S5；数据筛选watchlist。
- 新增 DriveSurgeon：arXiv 2612.16385v1（2026-12-10，8页，arXiv nonexclusive，无venue）；LLM Agent 权重空间编辑修复冻结驾驶策略（sandbox闭式改少量权重，broker/regress/replay/rollout+retention gate）；CARLA0.9.15 B2D vision-only TFv6 69M cut-in 3/12→10/12（83.3%）/DS66→93.3，普通132/141/DS96.2；MetaDrive drift21.0→42.9/clean98.8；gpt-6-astra主session3.1h；项目页链GitHub/HF未核、外部API、单failure/两模拟器、无6V/S5；策略修复watchlist。
- 新增 MARCS：arXiv 2612.22690v1（2026-12-14，24页，CC BY-NC-ND 4.0，UC Merced undergrad journal note）；多Agent GPT 6 Luna WOMD-Reasoning JSON→YAML→spec→Scenic2.1.0b4→CARLA0.9.13 Town05；51,854→5,246→46评测；46/46 ran、0/46 collision、45/46 maneuver、25/26 yield；GPT-6.1 zero-shot/few-shot baselines更弱；无公开code/data/weights、外部API、仅Town05四叉口/小样本、无S7 6V/S5；CARLA场景生成watchlist。
- 新增 GlanceDrive：arXiv 2612.12009v1（2026-12-07，20页，arXiv nonexclusive，无venue）；冻结VLA推理加速（Glance 77M/64 delta tokens+gated attention/LoRA、Gaze Policy Look/Glance/Hold、One-Pass Decide、real-time AlpaSim协议）；Alpamayo1.5 open-loop 1,284→137ms（9.34×）/minADE1 1.784→1.458，nuReasoning NPS68.55→70.68/1,615→160ms（10.10×），AlpaSim离线1,320→294ms（4.49×），实时RTX PRO 6000 collision0.188→0.081，Jetson Thor 399ms（7.8×）；项目页Code coming soon无代码/权重、AlpaSim-only/非CARLA/非6V/无S5；VLA延迟watchlist。
- 新增 ReWAM：arXiv 2612.22746v1（2026-12-14，30页，Under Review，paper CC BY 4.0）；九种世界表征IDM/WM/WAM统一框架+ETI/ETI-cache action-only；DINOv3 698M，NAVSIM v1 91.6/v2 91.7/navhard39.3@214ms A100 bf16，ETI-cache 59ms 91.6/91.7/37.8；zero-shot Bench2Drive(CARLA)仅开环L2 1.30m/col1.64%；GitHub commit918e405已发代码无根LICENSE、HF权重未核、front-camera 2Hz非6V/无CARLA闭环/无S5；planner/watchlist。
- 新增 CS-WAM：arXiv 2612.07204v1（2026-12-04，7页/3图/5表，cs.RO主类/cs.LG，arXiv nonexclusive-distrib 1.0，无venue）；compact latent WAM推理期OOD安全屏蔽（unclipped online ACI安全包络q_t+闭式box-constrained longitudinal KKT shield只调加速度，1.59ms P50/1.75ms P99单核Xeon，3.56×lower P99 than CBF-QP）；Occ3D/OccStress单帧coverage 89.8–90.5% vs Static-CP42.5–51.4%；MetaDrive0.4.3 2,400 episodes四suites 0%碰撞、OOD-Traffic碰撞49→0%/违反59→31%；paper-only无代码/权重、仅纵向/弯道残留、无CARLA/6V/S5；safety-shield/OOD watchlist。
- 新增 GaussPilot：arXiv 2612.05215v1（2026-12-03，35页，cs.RO，CC BY 4.0，无venue）；GSF/PTG/LSP高斯未来规划，frozen GaussianFusion 3前视相机+LiDAR，8 future Gaussian/4s，64候选，551.7M；NAVSIM v1 93.9 PDMS/v2 91.3 EPDMS；NavSafe-∞闭环DS71.92±1.18/SR57.71±1.79%；预测误差鲁棒性/消融；项目页无代码/权重、3C+LiDAR非6V/radar、NAVSIM2Hz+NavSafe-∞非CARLA闭环、无S5；planner/world-model watchlist。
- 新增 NAVSIMv2+：arXiv 2612.18155v1（2026-12-11，19页，cs.CV，arXiv nonexclusive-distrib 1.0，无venue）；NAVSIM v2扩展（navhard stage2合成LiDAR 13,655 sweeps/193,792 boxes + navtest/navhard合成night 10,982/12,146 navtest=90.4%、5,672/5,912 navhard、188/225 pairs，FID87.0/edgeF1 0.923）；配对C vs C+L DD day+1.4/+1.3 navtest/night+4.7/+4.4、navhard day+3.8/night+3.6；tight roads+3.1 EPDMS/远界1.42→1.05m；FuseDrive 65M day93.2/91.4、night90.9/89.6、mean92.1/90.5，navhard day82.2/62.5/51.2/night79.2/59.6/47.9；Code soon/Dataset soon无代码/数据，派生数据CC BY-NC-SA，NAVSIM非CARLA闭环/3C+LiDAR非6V/radar/无S5；sensor-modality benchmark watchlist。
- 新增 CARLAcoustics（代码级检查）：arXiv 2612.14923v1（2026-12-09，28页/18图/15表，cs.SD主类，arXiv nonexclusive-distrib 1.0，无venue）；stock CARLA客户端侧空间3D音频引擎（Python API+OpenAL Soft+SciPy+FFmpeg，无server fork）；GitLab main commit395b350（2026-12-10，100 tree entries，15 test modules；论文pin0e0192a）；代码MIT但音频资产含CC BY-NC 3.0/Pixabay；Python3.12+CARLA0.9.16（Windows测试，Linux未benchmark）vs S7 Python3.8+CARLA0.9.15不匹配/未验证；座舱RMSE3.52dB、N=50 main-loop5.13/6.91ms、14.2Hz、N=52 hazard ID+96.2/+44.2pp；纯coords T(x,y,z)=(y,z,-x) CPU-only验证；audio-only无6V/雷达/规划/S5；CARLA环境/音频工具watchlist only。
- 新增 Loop2Scenic：arXiv 2612.02878v1（2026-12-01，35页/16图/29表，cs.CV主类，arXiv nonexclusive-distrib 1.0，无venue）；多模态query→Qwen3.8-Max→分层DSL→RAG→Scenic3.1.0/CARLA0.9.16→VLM critic max5轮；250 queries/5模态 5轮GSR/CSR100%/FA80.2%（Chat2Scenic54.5%）、RT1085s/279,516 tokens；SafeBench OS0.725（3轮0.737）；CARLA0.9.15闭式测试 SimLingo/ORION/OpenDriveVLA/RL（5轮non-reactive39.6/23.6、48.2/19.6、28.8/7.6；reactive39.9/24.6、49.2/20.8、28.2/7.2）；无代码/权重/prompts、Qwen API/自评、成本、CARLA版本分裂、非fixed-rig 6V/radar/S5；CARLA场景生成/闭式评测watchlist。
- 新增 DriveVerse（含CPU复现检查）：arXiv 2612.17071v2（v1 2026-12-10/v2 2026-12-13，13页，cs.RO主类，arXiv nonexclusive-distrib 1.0，无venue）；agentic driving world model+Final90闭式评测（3 VLM subagents+reference harness+experience memory；5-camera OpenDWM Waymo/nuScenes）；90场景/720 rollouts/465 failures（64.58%）/SR20–50%；Qwen-Drive-R(SFT) OS33.26最佳；CARLA adversarial actor38.89% contact/55.56% TTC<0.5s；Bench2Drive ref DS91.24/SR76.36；GitHub commit f0b7340 246 files无根LICENSE；本地CPU-only offline driveverse score精确复现data/results/table2.json（8 policies×90=720 rows）；HF/模型未下载、outer refinement代码in progress；主benchmark非CARLA fixed-rig/无6V LiDAR radar/S5；闭式评测环境/benchmark watchlist。
- 新增 SpecRender：arXiv 2612.13933v1（2026-12-08，20页，cs.RO主类/cs.CV，CC BY 4.0，Preprint无venue）；生成式模拟器speculative rollout加速：VLA trajectory drafter K=3+后台批量渲染缓存+KERV verifier；World Engine+AutoVLA GRPO（1,087 scenes/16 candidates/20 frames/8×H100）；步延迟364.48→138.91ms（2.62×）/rollout 840→488 H100 GPU-h（−42%）/端到端1.72×；AutoVLA standard72.13 vs SpecRender71.33/76.01SR/69.31EP/488；matched-budget alternatives67.92/63.09/64.96；项目页coming soon占位无代码/权重、state-not-pixel verifier/遮挡与远actor偏差/急转fallback、非CARLA/6V/S5；rollout加速watchlist。
- 新增 RCGOcc：arXiv 2612.21626v1（2026-12-14，15页，cs.CV，arXiv nonexclusive-distrib 1.0，accepted AAAI 2027；首尔大学）；radar-camera 3D occupancy SGS/MSS/GTM；OmniHD-Scenes（6cam+6 4D radar）38.4 SC IoU/25.8 mIoU @7.4 FPS RTX4090（+4.4/+4.0 over Doracamom），single-frame35.1/23.0@8.5FPS，night/rain24.1 mIoU；Occ3D-nuScenes（6cam+5 conventional radars）mIoU47.0/IoU76.5（+1.7 over strongest）；paper-only无代码/权重；5/6 radar超S7雷达≤4硬约束、perception-only、离线benchmark非CARLA/6V/planner、7.4FPS RTX4090<10Hz、无S5；radar-camera perception watchlist。
- 新增 DriveZip：arXiv 2612.06007v1（2026-12-03，14页含补充，cs.CV主类，arXiv nonexclusive-distrib 1.0，无venue）；驾驶VLA ViT视觉token压缩（actor/road/depth evidence heads+content encoder/scorer planning objective；VGGT teacher；block8/block16）；10% retention NAVSIM Qwen-Drive PDMS87.55/95.2% dense、NeuroNCAP mean/macro2.22/2.07超dense2.14/2.02、端到端1.32–1.64×；paper-only无代码/权重、SGLang6.11s高延迟、3相机×4帧NAVSIM/3-view NeuroNCAP非6V/非CARLA、无S5；VLA效率watchlist。
- 新增 CarlAnomaly：arXiv 2612.06583v1（2026-12-03，18页，cs.CV主类，arXiv nonexclusive-distrib 1.0，accepted WACV 2027）；CARLA大规模多模态异常检测基准：728 scenarios/627 test(520 anomalous)/491,100 timesteps/9 anomaly types/4 tiers/6 towns/1.3TB；4 RGB cams+depth/seg+64ch LiDAR120m+GNSS/IMU/weather/collision/control@10FPS；无radar；Table3 baselines AUROC near chance at higher tiers（scenario V-JEPA2 65.9/late fusion 69.0）；devkit MIT commit e028a047（67 files）+baselines MIT bc5ece17（60 files）static audit；data CC BY4.0 1.3TB/checkpoints未下载，torch/pytorch-ood未装未运行；CARLA版本未说明、4cam+LiDAR非S7 6V/radar、simulation-only、perception benchmark无S5；CARLA anomaly/OOD perception watchlist。
- 新增 BATPriors：arXiv 2612.13257v1（2026-12-08，11页/5图/3表，cs.RO，arXiv nonexclusive-distrib 1.0，无venue）；行为感知轨迹先验端到端规划（Qwen2.5-0.5B LoRA+冻结DINOv2/SigLIP；9行为mode 3×3；几何感知BEV扩散细化+内部/外部混合评分）；NAVSIM v1 PDMS92.7（+0.7 vs SparseDriveV2 92.0）/v2 EPDMS89.3（LK/EC弱）；paper-only无代码/权重、非反应式NAVSIM、无CARLA/6V/radar/LiDAR/S5；NAVSIM规划watchlist。
- 新增 WSP-AD：arXiv 2612.19363v1（2026-12-11，8页，cs.RO，CC BY 4.0，无venue）；LLM agent（Claude Opus 5.5/Claude Code+单A40）无梯度权重编辑；UniAD nuScenes开环L2 0.942→0.858m（−9%）/碰撞0.29→0.22%，但HUGSIM 436闭环全部更差（最佳−2.3）；闭环编辑4h+1.3/8h+1.5（原网络差1.3）；anti-stall超时4.6%→0%、到终点26.4→31.0%；交通迁移同类+4.1/不相似负迁移；Qwen-Drive 1:6实车replay起步16.6→92.0%/红灯停线78.7→81.3%（实车闭环仅手评定性）；paper-only无代码/权重、单LLM/模拟器/单chain/单评测/374h GPU；HUGSIM非CARLA、UniAD环视6cam非S7 6V、Qwen-Drive单前视、无S5；闭环评测/权重编辑watchlist。
- 新增 OverDrive：arXiv 2612.13518v1（2026-12-08，17页含2页proof附录/17图/4表，cs.LG主类，arXiv nonexclusive-distrib 1.0，无venue）；Apache-2.0 repo `jzstark/OverDrive-Serving` commit04c547f（489 files/10.98MB，snapshot 65 files，CPU core pytest19/19 passed）；VLM驾驶程序 serving 优化/搜索+在线新鲜度调度（5程序单RTX4090）；单帧1.5–1.9×/超FlashDrive1.20×/流式1.6–2.4×，Impromptu vLLM849→499ms/TRT1268→521ms，freshness≤3%→49–63%，CARLA0.9.15 MindDrive stale age0→500ms DS79→60/碰撞2→5；非planner/非S7 fixed-rig6V+radar/CARLA0.9.16/S5，上游权重/数据未下载；serving watchlist。
- 新增 PlanChange / AARI：arXiv 2612.05887v1（2026-12-03，19页/9图，cs.CV主类，CC BY 4.0，Preprint无venue，同济大学）；CARLA0.9.16 matched interventions（A/A_repeat/B/B_repeat四分支+repeat gate+responsive/low标签）；AARI 0.52M on frozen65.8M ReactSim-Bench MTR；393 train/65 val/test1 84/test2 68 groups；test2 RE1.111m/skill57.6%/top40.2%/AUROC0.950/LFC0.100/cov66.9%，控制≤14%/IDM32.8%，配对→误差−42%/−56%，未见plan恢复43.5%，跨控制器幅值不迁移（−34.6%/23.2%），nuPlan IDM恢复16.2%；paper-only code/protocol/data未发布（GitHub检索0）、无权重/CARLA/nuPlan运行；CARLA无渲染oracle非6V+radar/S5；reactive-agent反事实评测watchlist。
- 新增 CARLA/SUMO Inertial：arXiv 2612.19481v1（2026-12-11，13页/3图/6表，cs.RO主类/eess.SP，CC BY 4.0，无venue）；LGPL-3.0 repo `H-IAAC/simulated_driving_behavior` commit6a176c8（261 files/381.7MB，39 files snapshot，381.7MB CSV未下载/UAH外部）；CARLA0.9.15/SUMO Town01合成IMU/GNSS vs UAH-DriveSet；TRTS F1 max0.54、DS1.00、PS真-only0.79 vs增强0.34–0.74；训练notebook window_size=10/step=5（10Hz→1s/0.5s）vs论文10s/5s；metrics CSV四舍五入Table4/5/6 25/25行复现（CPU）；非planner/无S7 6V/radar/S5；inertial realism watchlist。
- 新增 OOD-Aware PnP (LAPnP)：arXiv 2612.15629v1（2026-12-09，19页/13图/4表，cs.RO，arXiv nonexclusive-distrib 1.0，无venue，NTU Singapore）；OOD-aware joint PnP：8反事实负样本（Stackelberg+diffusion）+LSTM对比encoder+anchor重建decoder+静态/动态字典384候选+lr_th1.5/lc_th0.1+contingency；AV2→AV2/RD/HD/NU/NG × LOG/COOP/COOPH/ADV 6s闭式；LAPnP1 macro AC85.3%（LAPnP0 85.2/NN MD77.0/LSTM OP73.0/NN Null41.3）；RD-LOG57.3%/HD-ADV72.3%FC20.9%；paper-only无代码/权重/数据集未下载；额外GPU显存/保守停车/无progress comfort/无CARLA0.9.x/6V radar/S5；OOD安全PnP watchlist。
- 新增 LaVLA：arXiv 2612.21471v1（2026-12-14，11页/7图/7表，cs.CV，arXiv nonexclusive-distrib 1.0，无venue）；evidence–action links 潜在推理 VLA（GPT-6-Astra+Qwen-Drive-1.0-4B监督构造；K=8 latent tokens；Qwen3.5-0.8B latent-only decoder；三阶段LoRA/decoder/joint；λ0.1/α0.5；16×A800）；NAVSIM v1 PDMS89.6（LaVLA）/90.2（+Planner）vs Qwen-Drive-SFT88.2；PAI-AV ADE/FDE2.58/7.49与1.21/3.88（+Planner）；AlpaSim300闭式Score0.16/0.25/progress40.0%/at-fault CER17.3（差于QD-SFT13.3/VQA12.0）；paper-only无代码/权重、3前视相机×4帧非6V+radar/LiDAR、非CARLA/无S5；VLA latent-reasoning watchlist。
- 新增 RigSplat：arXiv 2612.17894v1（2026-12-11，26页含14页附录/14图/20表，cs.CV主类/cs.RO，arXiv nonexclusive-distrib 1.0，无venue）；动态3DGS多传感器驾驶模拟+共享rig SE(3)/camera-lidar mounting精化+radar decoder；SplatAD30场景PSNR27.78/30.48/31.86 vs SplatAD+27.61/29.89/29.63（+0.17/+0.59/+2.22dB，10/10）；CARLA6合成场景去除90–91% rotation error/95–96% drift；lidar检测器+4.8–9.3NDS、camera+1.2–4.9NDS；radar F1 0.575 vs NeuRadar0.554/0.033F1 static map；paper-only无代码/poses（nuScenes poses/eval protocol未来release承诺，GitHub检索0）、radar新视角未测/刚性rig忽略振动/CARLA仅6合成场景非闭环；无S7 6V+radar/LiDAR/S5；multi-sensor sim/rig calibration watchlist。
- 新增 ACTA：arXiv 2612.22550v1（2026-12-14，32页/10图，cs.RO主类/cs.AI/eess.SY，CC BY 4.0，无venue）；自然语言/定量反馈LLM agent控制器调参框架；CARLA0.9.16 Town01 MPC+path planner 21有界参数（12+9，不变量trigger_dist≥1.5*acc_safe_d）；fast 4句终止39.5→30.8s(−22%)/均速11.41(+28%)/jerk2.89(−18%)/TTC3.78s/首pass4.2s；cautious 5句终止39.5→44.9s(+14%)/均速7.84(−12%)/jerk2.24(−37%)/TTC4.63s；held-out fast515m/4车/3-of-4/46.0s与cautious836m/5车/3-of-5/107.3s无接触；其他orca_inhand held-out0.177/0.190 vs random0.271/TPE0.305、nanodrone safe success1.5%/2.3%→95.4%/95.1%；代码公开 `my-rice/acta-agentic-control` commit7ff1281（328 files/104.6MB，32 files snapshot）**README称MIT但无根LICENSE文件（API None）**；CPU检查21参数/9 MPC bounds/invariant18≥15/baseline record Town01/2慢车/race39.6s/overtakes2/collisions0/finish1.0（paper Table5 baseline 39.5s/0.185 vs master 39.6s/0.1815/rerun 0.1859；fast/cautious最终session在分支paper/fast,paper/cautious）；需CARLA0.9.16+Claude API(`claude-opus-5`)+Python3.10–3.12、单确定性episode/单campaign/无硬件/人反馈主观/LLM预训练偏差；非AD 6V planner、非S7 fixed-rig6V+radar/LiDAR、非B2D/S5；agentic controller tuning/CARLA MPC+planner watchlist。
- 新增 ChassisHarness：arXiv 2612.19520v1（2026-12-12，14页/9图/7表，cs.RO，arXiv nonexclusive-distrib 1.0，PREPRINT submitted IEEE，无venue，NTU/Tsinghua）；异步LLM/VLM驾驶agent物理安全harness Agent=Model+Harness+Skills+Veto；S2 async 1–10Hz提案、H 100Hz四pillar（能力边界E(t)/Crej+相平面CBF-QP+驻留时间0.25s/Lyapunov/混合0.10s+时延窗Tcap5s/τgate0.45s/SafeFallback）、S1五skill+VMC box-QP、S0 1kHz ABS veto；27-DOF CarSim 2019.0 场景S1 Low-µ/S2 Latency/S3 Halluc+Fault/S4 Dry；paired S1–S3无碰撞/无越界（S2 clr+1.15m/|β|2.03°；S3 clr+0.97m/|β|2.08°）vs direct/reactive/unidir；S2 sweep safe pass6/7 vs0/7/1/7；Monte Carlo100–1100ms/25% stalls spin-out **0/60** vs40.0–70.0%；live Gemma4 E4B/Qwen3-8B 97/97 JSON valid、291–1221ms、4.11s冷启动由Pillar4桥接、Gemma S3稳定性4.09° vs79.71°但lane越界；Harness+VMC 8.97ms/standalone0.28ms；paper-only无代码/权重/项目链接（GitHub检索0）；CarSim商业/Windows 27-DOF过驱动底盘非CARLA0.9.x、摩擦prior注入非相机VLM感知、无实车/proving-ground、paired n=1/live LLM每行n=1、单车/单模拟器/两LLM、无S7 fixed-rig6V+radar/LiDAR/无planner/无S5；异步agent安全harness/fallback架构watchlist。
- 新增 RAMACoBench：arXiv 2612.10347v1（2026-12-07，16页/6图/4表，cs.RO主类/cs.CV，arXiv nonexclusive-distrib 1.0，Submitted IEEE T-ITS无venue，江苏大学）；CARLA实时异步闭环基准：世界持续推进+真实延迟进入执行（Async-World/Async-Runtime vs Sync-World/Async-Runtime vs Gated）；CARLA版本未写；中程6城镇×10路线=60固定天气+长时3条Town05路线动态天气、60s无进展专家接管；300s系统评测（async **FPS35.78–36.18/RTF0.5724–0.5789/CR0.5714–0.5786** vs sync 5.03FPS/RTF0.0806/CR0–0.0722 vs gated CR0）+60s滑动窗多维指标（Efficiency/Safety/Comfort/Traffic Harmony；P=(E/100)·Q）；六基线UniAD/VAD/TCP-traj/TF++/SimLingo/SparseDrive-V2：Composite TF++60.96、SimLingo52.95、SparseDrive-V2 51.84、TCP-traj44.22、UniAD38.42、VAD35.61；paper-only无repo/代码/benchmark/权重（GitHub检索0），CARLA版本未写/RTF~0.57<1:1/六基线最小适配/长时专家接管/无S7 fixed-rig6V+LiDAR/radar/CARLA0.9.16/S5；实时异步闭环基准/时间分辨指标watchlist。
- 新增 LCEM：arXiv 2612.02001v1（2026-12-01，23页/15图/17表，cs.RO，arXiv nonexclusive-distrib 1.0，无venue，University of Tartu）；结构化特权LCEM学习轨迹优化器（JAX/Equinox；context encoder+cost model 8项+latent CEM K=5×N=64×H=60@10Hz+decoder/residuals+Conservative/Aggressive集成；训练仅直线轻量模拟器IDM/MOBIL 3,740 episodes/1.18M samples；2阶段IL+ARS RL 24,116残差参数；RTX5090模拟器428,000 env steps/s）；CARLA0.9.15 Leaderboard2.0 Longest6 v2 108 runs **DS61±2/RC91±2**、平滑参考线68±4/98±1、no-CEM消融DS8/RC14；custom dynamic 108 runs **77±5/86±3 clean60.19%**/21.41ms；custom static 54 runs **99±1/99±1 clean90.74%**；**论文代码URL HTTP 404**（GitHub API/搜索0）、无权重；特权输入无感知、参考线几何敏感、IDM/MOBIL交通差异、CARLA0.9.15非0.9.16/B2D0.0.4、无S7 fixed-rig6V+LiDAR/radar、无S5 work-zone；结构化特权轨迹优化器/简化模拟器→CARLA迁移watchlist。
- 新增 Failure-Boundary Profiles：arXiv 2611.06453v1（2026-11-04，16页/12图/3表，cs.RO主类/cs.CV/cs.SE，CC BY 4.0，无venue，Social Chaos Lab/valeo.ai）；CARLA0.9.15闭环失败边界评估协议：10 families（7 CARLA Town13静态障碍/Town03对向流 + 3 Isaac Sim5.1 warehouse）116 accepted/11 refused；commitment P(go)/competence P(clean pass)/P=0.5 boundary CI/bracket/decision accuracy；Table1 gauntlet DS SimLingo blocked52.2(0/12 stop) vs TF++/TFv640.6/39.1(12/12 stop)；Table2 DA Expert0.74[0.67,0.81]/TFv60.60[0.53,0.68]/BridgeDrive0.26[0.18,0.35]；flow waits TFv66/29 vs Expert13/29；CARLA非确定性同variant+seed两次byte-identical DS53.7 vs32.2；公开repo tag v1.0-paper commit1e1f6cb（2893 files/643.5MB，复合CC BY4.0+MIT+MIT LICENSE），PUBLIC_EXPORT 358 files/10 families、PUBLIC_PROOF 17 campaigns全RE-STAMP；CPU导入released decision.py/boundary.py合成检查通过；未下载1.5–14GB/campaign HF bundles/checkpoints、未跑CARLA0.9.15/Isaac/完整verify；无S7 fixed-rig6V+radar/LiDAR、无CARLA0.9.16/S5 work-zone；闭环评估/failure-boundary watchlist。
- 新增 TaCarla：arXiv 2602.23499v4（v4 2026-06-09/v1 2026-02-26，14页/9表/6图，cs.RO主类/cs.AI，arXiv nonexclusive-distrib 1.0，SAD CVPR 2026，Trutek AI/Togg）；CARLA0.9.15 LB2.0 2.85M+帧@10Hz 数据集；PDM/PDM-Lite expert；6 RGB+5 radars+1 LiDAR（nuScenes同位置）+BEV/depth/seg/text/rarity；5 radars>S7≤4；闭式baseline仅36随机Town13场景：PlanT*59.25/81.59、PlanT52.95/81.67、DiffusionDrive22.35、Transfuser17.18；可视化repo atg93/TaCarla-Visualization commit d3e8c7b（8 files，无LICENSE，requirements pin carla==0.9.15/pyspark4.0.1/streamlit1.50.0等，仅可视化无训练/模型代码）；HF tugrul93/TaCarla+TaCarla_labels元数据2026-12-16超时未验证、未下载；非S7 fixed-rig6V/CARLA0.9.16/S5；dataset/benchmark watchlist。
- 新增 Out of Nowhere / OoN-Bench：arXiv 2612.14180v1（2026-12-09，36页含附录；正文3表+附录Tables A1–A7/S1–S37；cs.CV/cs.AI/cs.RO，arXiv nonexclusive-distrib 1.0，无venue；Nima Sedaghat/Volkswagen Group of America ICC）；无训练、几何接地真实单目视频遮挡VRU植入+OoN-Bench（1164 clips seed0/343 PhysicalAI/645 internal/176 ZOD；773 verified clips/507 verified windows@1.0s；matched threat/control+perception controls；5场景 Euro NCAP CPNCO启发；SAM2 mask+latent pinning+hint paste+Wan2.1 SDEdit wrapper）；Table2 Perceive@1.0s Alpamayo0.35/OpenEMMA0.71/LightEMMA0.39 vs RT-DETR0.84；plans hit child path vs control 18 vs17/10 vs9/14 vs15/15 vs15；only Alpamayo brakes beyond noise12% vs8%；植入Pres0.58/mIoU0.31/Det-R0.63/2AFC20-5%；paper-only无repo/code/project URL（GitHub检索0）、OoN-Bench protocol/future public subset无URL、无自身权重、2AFC/artifacts/open-loop/Qwen judge/前视832×480/no CARLA/fixed-rig6V/S5；安全corner-case/VRU遮挡压力测试协议watchlist。
- 新增 When2Go：arXiv 2611.13494v1（2026-11-10，29页/14图/17表，cs.RO，CC BY-NC-SA 4.0，无venue；University of Georgia）；Class B意图共享合作式端到端LiDAR-only18.0M CARLA驾驶：route-time conflict map4×T×60（Δs0.5m）+64候选speed profiles+反对称order gate0.27M；训练V2Xverse Town01–04/06 31,755 samples（Town05 held out），~3h RTX PRO6000；CARLA0.9.10.1（V2Xverse/InterDrive）+0.9.12（MDrive）；V2Xverse70.00/SR0.42、InterDrive97.79/SR0.89与90.70/SR0.75、MDrive95.0%无碰撞/DS88.16；order gate+4.1DS/SR0.83→0.89；200–800ms信道退化；paper-only无官方repo/代码/权重/project URL（GitHub检索0）、CC BY-NC-SA、不变道/无红绿灯/停牌/LiDAR-only/24 of138 stall/全部simulation/non-S7 fixed-rig6V/CARLA0.9.16/S5；合作式V2X意图共享/冲突顺序/不完美信道watchlist。
- 新增 NegWAM：arXiv 2611.08111v2（v2 2026-12-12/v1 2026-11-05，15页/11图/8表，cs.RO/cs.CV，CC BY 4.0，无venue；东南大学/深圳零一研究院/广西大学/澳门大学/北航）；统一WAM负样本安全后训练：Stage1 Wan2.2-TI2V-5B navtrain103K预训练100K steps 4×H100 22h/88GPU-h→Stage2近专家失败挖掘 repulsive anchors(λrep100/α0.9)+scene-conditioned rider tokens/compat head(λcompat0.1/τ0.1/hidden256) 10K steps 4×H100 2h/8GPU-h；推理丢rider分支/compat head；单前视256×448+4 ego poses→8 waypoints@0.5s；修正NAVSIM v2.2 navhard **36.3**（DriveWAM33.8/BeyondDrive35.1/EponaV236.1；SpanVLA40.1 VLA）/navtest **90.3**（NC98.2/DAC98.4）；HUGSIM zero-shot RC45.1/HD30.6 vs DriveWAM43.6/27.2；消融33.8→34.3→35.2/34.8→36.3；v1→v2 navhard40.4→36.3/navtest93.3→90.3因NumPy cache；公开repo Zizizi-hao/NegWAM commit7ef835e（205 files/135 Python AST解析/Apache-2.0，完整snapshot；env pin Python3.10/torch2.9.0+cu129/nuplan-devkit2.0.0/flash-attn2.8.3；eval脚本3×8GPU+xxx/占位；README training/HUGSIM roadmap unchecked 但repo含部分脚本）；HF权重/数据未下载、单前视NAVSIM非CARLA/S7 fixed-rig6V/S5；safety post-training watchlist。
- 新增 DriveMCP：arXiv 2609.17247（提交历史v1 2026-09-15/v2 2026-12-13，PDF12页/5图/4表，cs.RO，arXiv nonexclusive-distrib 1.0，Submitted IEEE T-ITS无venue；SFU）；human-in-the-loop agentic ADAS supervisor：typed MCP Rules/Weather/Peykan/OSM + bounded deterministic evidence planner + OSM electronic horizon + 独立 deterministic braking gate；CARLA0.9.16；107 held-out tasks **86.9% vs47.7% fixed/63.6% sequenced**；REG-CONTEXT limit correctness **89.1% vs65.8% Classic ADAS+**、违规1.49 vs2.84/10km；PROACTIVE early≥10s **84.4% vs5.6% reactive**（lead24.9s vs5.8s）；PRO-ROBUST clean84.2%/missing73.1%/outdated77.6%；VLM sign reader54.7%正确/37.6%漏读，retrieval unanswerable仅41.2%拒答/15.5%自信错误；paper-only无官方repo/代码/权重（GitHub检索0，仅外部Peykan repo）；**arXiv abs页仍显示旧DriveLM/VLM/RSS摘要与PDF v2内容不一致**；前视960×540 FOV90+1280×720 FOV60 sign camera无LiDAR/radar、非fixed-rig6V、CARLA0.9.16但ADAS supervisor非planner、无S5 work-zone；regulatory/proactive ADAS watchlist。
- 新增 YoJo：arXiv 2612.13112v1（2026-12-08，28页/9图/16表，cs.AI主类/cs.RO，paper arXiv nonexclusive-distrib 1.0，无venue；Univ Lisbon/Khalifa Univ）；低成本道路地图属性/限速视频验证修正：Jev typed decision model 46问题/帧（无训练）+ OCR第二读者级联τ0.9 + GPS/OSM匹配 + 人工确认OSM编辑；C–F 33/33 >0.6限速读数正确（14/14≥0.9、19/19 0.6–0.9）、9/32 tagged ways一致、确认13处真实地图错误；公开repo docilio/yojo commit76991fa code MIT/maps ODbL、snapshot 48 files/22 Python AST通过、CPU planner复现946边/18受影响/4/300+10/150；own drives/ledger不在git、Jev API私有；非CARLA/planner/fixed-rig6V/S5；地图属性工具watchlist；未实测。
- 新增 Work-Zone Inspection：arXiv 2612.20481v1（2026-12-13，16页/4图/7表，cs.RO主类/cs.AI/cs.CV/eess.SY，CC BY 4.0，无venue；UW-Madison/Texas A&M）；MUTCD 11th+Wisconsin手册KG+BM25/E5 dense检索 + 四阶段取证评估/可追溯报告；3个Wisconsin施工区、5模型×5配置=75；KG候选recall86.7% vs BM25 15.6/Dense26.7、KG+Dense coverage66.2%、GPT-6 Astra最高82.2%、评估覆盖avg92.2%；paper-only无code/KG/数据（GitHub检索0）；非planner/CARLA/S5教师、仅3施工区/45参考项/人工复核；S5/S7施工区标准/证据审计watchlist；未实测。
- 新增 VOLA：arXiv 2608.11777v2（v2 2026-12-14/v1 2026-08-12，16页/8图/7表，cs.CV，WACV 2027 accepted，arXiv nonexclusive-distrib 1.0；TUM）；开放世界驾驶稠密有序属性预测：7级drivability+5级vulnerability；Qwen3.5-4B layer19/32 image tokens + MobileViT-XXS边界解码器 + 2-stage PointRend(2^12=4096点/段)；CARLA0.9.15单前视1280×720 FOV90 x2.5,z1.5,pitch-10采集 Town02-05 3752/Town01 736/Town10HD 200；CARLA test mIoU79.74/83.57、Cityscapes84.38/80.39；新颖异常 vuln mean recall67.24 SH/69.35 SMIYC（69.4 vs57.1/53.9）；公开repo TUM-AVS/VOLA commit936fec0、49 files/34 Python AST、无LICENSE、CLI默认匹配Table5但config dataclass默认不同、合成11类rank mask与K检查通过；HF权重/CARLA数据/外部基准未下载、非planner/动作/6V/S5；开放世界风险属性感知watchlist；未实测。
- 新增 PRE-ACT+：arXiv 2612.22654v1（2026-12-14，21页/6图/14表，cs.CV，arXiv nonexclusive-distrib 1.0，无venue；KUIS/Koç/Valeo.ai）；真实dashcam视频事故预判/连续碰撞风险回归：5帧clip+VideoMAE-L306M/54M可训；Eq1 exp_above α5/H2s目标CPU验证一致（ttc20→0/ttc10→0.924142/ttc0→1）；CAP mAUC0.1 0.501/mTTA1.164、DADA0.485/1.125、Nexar mAP0.918、DAD0.773；Table14 s0.734/0.747、TOA0.907/0.875；公开repo giddyyupp/PRE-ACT-plus commitebc2256、45 files/31 Python AST、无LICENSE；审计缺口：repo未实现TOA/σpre/新Separation Score，旧separation_score=(1-pre_auc)+post_auc（合成1.5333>1）不是Table14 s；README epochs30 vs论文10、argparse默认mild/alpha1 vs exp_above/alpha5；HF权重/视频未下载、无torch/GPU、非CARLA/planner/6V/S5；安全监控/风险曲线watchlist；未实测。
- 新增 CoVL-Bench / CoVL-Drive：arXiv 2612.14725v1（2026-12-09，PDF15页/5主+4补充图/表，cs.AI/cs.RO，CC BY 4.0，AAAI 2027 per repo/PDF ©2027；北航/NTU/清华/北工大/长安大学）；合作式/V2I视觉-语言推理+规划基准：CoVL-QA真实V2X-Seq数据 >10K场景描述/164K开放问答（45 train/21 val scenes；Gemini-3+人工标注接受90.13%）；CoVL-Drive CVG(BGCA+VAGRF)+AIM+BEVFormer+Qwen3-VL；Q&A avg60.10/31.65/30.04/58.07 GPT84.72；ST-P3 L2 0.40m/col0.00%、UniAD0.86m/0.01%（较UniMM-V2X平均L2−35.8%/碰撞−95.0%）；official repo buaa-linx/CoVL-Bench commiteedb97e 仅README占位/无LICENSE/Coming Soon、无code/data/checkpoints；V2X/V2I合作式非CARLA/单车S7/S5教师；合作式VLM基准watchlist；未实测。
- 新增 SL-MAP：arXiv 2612.16599v1（2026-12-10，8页/8图/无表，cs.RO，arXiv nonexclusive + IEEE ©2026，ITSC 2026 accepted/presented；FZI/KIT）；主观逻辑分层HD lanelet地图故障评估：拓扑4检查（dmax2m/αmax30°）+几何iForest100/LOFk30/logistic/bootstrap50 Beta/W2+上下文occupancy-grid RF(sb=sf+0.85so+0.5su)+bootstrap+normal multiplication/deduction；Lanelet2 nuScenes 15,981 llets+local~1,000；local27 unconnected/10 misconnections/24 invalid boundary counts，nuScenes6 misconnections/4 semiconnected；contextual acc0.9207/prec0.9164/rec0.9207/F1 0.9183/incorrect recall0.6707；几何分数重叠；无SL-MAP官方repo/代码/数据，仅外部SUBJ MIT库 commit6e36923 29 files/184KB snapshot/静态检查（缺Eigen3/pybind11未构建）；非CARLA/planner/6V/S5；HD地图可靠性watchlist；未实测。
- 新增 CarDreamer：arXiv 2405.09111v2（v2 2024-07-25/v1 2024-05-15，cs.RO/cs.AI，CC BY-NC-SA 4.0，IEEE IoT J DOI 10.1109/JIOT.2024.3479088；UC Davis/清华）；CARLA0.9.15 世界模型RL平台/任务套件：DreamerV2/V3 Gym接口、15具体任务（Town03/04，500步/50s）、BEV128×128×3/相机128×128 FOV120/LiDAR32ch→128×128占据/collision/spectator/意图共享、默认15离散动作或2D连续acc+steer（throttle=clip(acc/3)/steer符号反转）；公开repo ucd-dare/CarDreamer commit1601324、179 files/147 Python AST、root自定义UC Regents非商业许可、vendored DreamerV2/V3 MIT；CPU YAML/动作映射检查通过；非S7 fixed-rig6V/无radar/无6×2 waypoint/无B2D/S5；世界模型RL环境watchlist（DynaDreamer基础环境）；未实测。
- 新增 DynaDreamer：arXiv 2607.13410v3（v3 2026-12-13/v2 2026-09-11/v1 2026-07-15，14页/9表/7图，cs.RO，arXiv nonexclusive-distrib 1.0，无venue；NTU）；paper-only无代码/权重；STORM BEV WM + 物理神经ODE/轮胎模型ego-dynamics context + 7参数单轨底盘头（参考参数仅训练监督）经AdaLN/ODE刷新+optional hazard shield；CarDreamer CARLA0.9.15 Town03低维特权BEV64×64+2D连续动作；17训练车型+零样本Fusorosa巴士/Microlino；success S1/S2/S3 0.79/0.57/0.85 vs STORM0.54/0.26/0.75（avg+42%）；24.45M/5.0ms RTX5090；WM S1 KL8.1 vs10.6但零样本KL未更低、Microlino种子重叠、无实车/B2D/fixed-rig6V/S5；跨底盘/世界模型动力学条件化watchlist；未实测。
- 新增 ROS-EVS：arXiv 2612.20007v1（2026-12-12，9页/3图/3表，cs.CV，arXiv nonexclusive-distrib 1.0，无venue；清华/UCAS/内蒙古大学）；paper-only无代码/权重；3DGS外推视角合成（EVS）：Co-Seed互补高斯初始化+RDC可靠深度校正+SurfGuide离轨迹RGB-D监督；Waymo 8场景观测34.5183dB/时间插值32.7654；CARLA五场景lateral1–3m方向平均28.51/26.28/24.55dB；消融SurfGuide+0.70–0.95dB；离线渲染非planner/S7/S5；渲染watchlist；未实测。
- 新增 UniDriveDreamer2：arXiv 2612.20349v1（2026-12-13，30页/14图/8表，cs.CV，arXiv nonexclusive-distrib 1.0，无venue；GigaAI/PKU/清华/Chery）；paper-only无代码/权重；几何引导双流扩散RGB Video DiT+BEV LiDAR DiT+3双向桥+ray-aware temporal VAE+surface-ray decoding+pose-local attention/RoPE；nuScenes FID2.63/FVD10.31/MMD0.18/JSD0.028；+5,000生成样本mAP67.71→68.02/NDS70.71→70.87；定量仅nuScenes/Waymo定性；需未来layout/pose；RGB+LiDAR生成watchlist；未实测。
- 新增 Can a Driving World Model Take Both Exits?：arXiv 2612.20678v1（2026-12-13，20页/7图/6表，technical report，cs.CV/cs.LG/cs.RO，arXiv nonexclusive-distrib 1.0，无venue；Hello Robotaxi）；paper-only无代码/权重；三阶段反事实可识别性审计：camera-blind 30m路径规则60/60 paired histories（29.67–82.49m）、70 nuScenes站点公共区间[12.76,14.87]m与单列bus规则70/70；Theorem1加性/单调/四决策尖锐界；Vista edits 46/280→temporal median 17/280、漏检3→9、夜间相同运动记录；反事实评测/世界模型审计watchlist；未实测。
- 新增 CA-DBRMs：arXiv 2612.14304v1（2026-12-09，16页/2图/2表，cs.AI/cs.CY/cs.HC/cs.RO，arXiv nonexclusive-distrib 1.0，ATS 2026 breakout-session chapter/preprint；Waymo/Leeds/JRC/JARI/cogniBIT/fka）；paper-only无代码/数据；8个CA-DBRM综述+Table1验证/材料（仅Nuro部分严重度、仅Waymo ReD/Wang共享验证数据）+Table2法规/标准（UN GTR No.26 2027、UN R157、SAE J3330）+preventable boundary+6项开放挑战；安全评测/法规benchmark watchlist；未实测。
- 新增 OpenCDA-MARL：arXiv 2612.11749v1（2026-10-30，8页/4图/3表，cs.LG/cs.MA/cs.RO，IEEE RA-L 2026 DOI 10.1109/LRA.2026.3664656；Univ Arizona）；repo radar-lab/OpenCDA-MARL commit4304580 v2.2.1；代码级CPU检查440 Python AST/52 YAML/action_space合约；CARLA+SUMO协同交叉口MARL环境：43D TTC obs、cooperative yielding reward、LSTM编码、CTDE基线；300vph MASAC 75%/25%/2847 vs rule-based55.8%/44.2%/2031；CARLA0.9.16 Linux cp310 training-validated/0.9.15 fallback/0.10.0 experimental + SUMO backend；own Apache-2.0 + OpenCDA core UCLA学术许可；CARLA+SUMO MARL环境watchlist；未实测。
- 新增 PaDO：arXiv 2612.16394v1（2026-12-10，20页含补充，cs.CV，AAAI 2027 accepted；University of Seoul/KETI）；相机3D全景/语义占据+3D检测：检测-占据query interaction+interaction tokens+alignment loss；Occ3D 24ep21.8 RayPQ(+24.6% vs HyGE-Occ)/48ep23.5、semantic48ep37.1mIoU/43.3RayIoU/8.3FPS、det42.2mAP/50.4NDS、PanoBench-CarlaOcc in-domain79.97IoU/46.54mIoU；官方repo仅README占位无LICENSE/代码/权重；感知watchlist；未实测。
- 新增 Learn from Color, Deploy without it：arXiv 2612.14063v1（2026-12-08，8页/4图/4表，cs.CV/cs.RO，CC BY 4.0，无venue；GRASP Lab UPenn/Burro）；inference-only repo k-shenbagaraj/learn-from-color commit0cf622a，8 Python AST+numpy geometry.py合约通过（canonicalization1024列/H行/无效过滤/最近return/ouster yaw-only）；跨传感器LiDAR-only开放词表分割（颜色LiDAR SAM3/SigLIP2蒸馏、residual angular canonicalizer、DINOv3+LoRA+spherical adapters）；SemanticKITTI pseudo43.04→KITTI fine-tune66.54 mIoU、室内69.44 vs SAM3 32.76、冻结5类PandaSet71.30/GOOSE55.13/SemKITTI66.27/nuScenes58.80/POSS59.09/RELLIS48.37/42.03、Huge+73.76@128/44.71@32/41.24@16 beams vs SAM3 1.49/0.50；无根LICENSE/DINOv3条款/HF权重数据集未下载/CUDA12.8 BF16 GPU依赖；LiDAR感知watchlist；未实测。
- 新增 LiRA-Merge：arXiv 2612.21097v1（2026-12-13，21页 extended+appendix，cs.CV/cs.LG，AAAI 2027 accepted；KAIST）；LiDAR-RADAR 3D检测在线TTA/模型合并（Full/LiDAR-only/RADAR-only task vectors限定交互/检测头层、仅合并权重熵最小、MRR router）；K-RADAR天气avg70.19/55.92 APBEV/AP3D vs源62.90/52.40/Tent62.72/50.31/CodeMerge63.68/36.17；缺模态−R63.62/53.33、−L53.55/40.52 vs源−L1.67/0.35；Fog stream372s vs CoTTA740s（1.99×）；消融58.59/46.93；官方repo仅README+overview图片占位无LICENSE/代码/权重；LiDAR-RADAR鲁棒性watchlist；未实测。
- 新增 R2V-LiDARGen：arXiv 2612.14275v2（v2 2026-12-10/v1 2026-12-09，9页/3表/5图，cs.CV，arXiv nonexclusive+IEEE submission notice，无venue；Tsinghua）；路侧→车辆生成式LiDAR（geometry-aware pseudo-image/tracked foreground densification/P2C-Adapter/vehicle-domain ImageToLidar prior）；R2V-Dataset 89 clips→82/14/20 segments=1640/280/400帧；TableI CD1.7035/JSD0.0546/MMD2.4034e-5 vs RS2AD1.7482/0.1430/3.14e-4与RangeLDM2.4456/0.0627/3.0947e-5（CD-2.56%/-30.34%）；消融无fg+5.28%、无P2C+49.63%、无prior+43.22%；PointPillars定性（无定量mAP）；项目页repo仅静态网站无LICENSE/代码/权重；LiDAR数据生成watchlist；未实测。
- 新增 SRCE：arXiv 2612.14576v1（2026-12-09，36页/12表/7图，cs.CV，arXiv nonexclusive-distrib 1.0，Measurement在审preprint；Tsinghua）；超稀疏LiDAR检测（传感器原点/邻近表面上下文、9描述子、9→64→128 encoder 9,088 params、conditional residual fusion注入FSHNet）；nuScenes 4,913 holdout 40–50m 1–5 returns car TP841/FP0.2559 vs FSHNet816/0.2748(+3.06%)、ped475/0.5184 vs428/0.5652(+10.98%)、mean AP8.0683 vs7.6607、total FP/frame2.8852 vs2.4146；ped AP37.9301→40.0240/car AP28.6412→28.5320；参数控制/Waymo/STF混合；paper-only无代码/权重；稀疏LiDAR感知watchlist；未实测。
- 新增 Personalizable Supervisory Gaze DMS：arXiv 2612.20986v1（2026-12-13，12页/6图/6表，cs.HC/cs.RO，arXiv nonexclusive+IEEE submission notice，无venue；UT Austin）；LKA监督注视个性化不确定性感知偏差检测（CCF/MSR/ORR/COV/DSE、曲率/车速nominal baseline f_n、bootstrap、概率比证据累积）；12驾驶员固定基座模拟器24/24 cyclist+24/24 secondary检测、3/84正常FP(3.6%)、13/14 AUX；Table V/VI比较与消融；paper-only无代码/数据；human-automation DMS watchlist；未实测。
- 新增 AD as Physical AI Coach：arXiv 2612.14212v1（2026-12-09，7页/10图/2表，cs.HC/cs.RO，arXiv nonexclusive+©2026 IEEE，IEEE SMC 2026 DOI10.1109/SMC63593.2026.11788824；Toyota Research Institute）；N=8试点AD ride-along vs视频高性能驾驶学习（Toyota GR Yaris nonlinear MPC Fiala tire/Fuji skidpad 26.8s benchmark）；gap closing立即11.95% vs3.27%、保留16.43 vs8.21、反向20.79 vs12.98；S1峰值横向+0.42 vs+0.06；NASA-TLX physical17.25 vs5.00；无推断统计/全男性中等技能/短保留；paper-only无代码/数据；human-factors watchlist；未实测。
- 新增 Remote Support Taxonomy：arXiv 2612.13616v1（2026-12-08，21页/9表/3图，cs.HC/cs.CY/cs.RO，arXiv nonexclusive-distrib 1.0，无venue；WMG Warwick）；远程支持功能定性分类法：38情境（37 in scope）/22 sources→5类M/A/C/F/D、7 boundary rules、11关系（9 transfers+co-activation+learning）、成对命名、licence ratings M/A/C/F/D；Table7 27 validated/9 extrapolated/1 speculative；paper-only无代码/权重，补充工作簿ancillary未下载；human-factors/远程支持安全法规watchlist；未实测。
- 新增 BR-RoadDefects-GoPro / Road Condition Scoring：arXiv 2612.18544v1（2026-12-11，17页/4图/4表，cs.CV，arXiv nonexclusive-distrib 1.0，Submitted TRR；Nova Rota do Oeste/UFMT）；动作相机路面病害检测+裂缝分割→DNIT ICM/IP公里级评分；GoPro dataset检测34,316/4,529/6,907、裂缝11,306/2,348/1,824，公开8,000子集+val+test Zenodo CC BY4.0；mAP50 0.468→0.651@8,000 plate0.645@34,316、crack mask AP50 0.496@2,000、集成+flip0.678 vs0.637；41km IP MAE6.6分/class88%/kappa0.75；repo commit f0097da MIT，50文件/38 Python AST/8 YAML/test_index 4/4 CPU pass；数据集与权重未下载；道路基础设施感知watchlist；未实测。
- 新增 M2Gaze：arXiv 2612.20092v1（2026-12-12，cs.CV，arXiv nonexclusive-distrib 1.0，no venue；Beijing Jiaotong University）；座舱4+道路6同步10视角多乘员3D注视目标估计合成数据集/基准（19,800 events/24 identities/11 categories/60 runs、identity-disjoint 3 folds）；M2GTE Rel2D0.061/0.040 IFR95.1%、Rel3D0.837/0.197 OR99.9%、angle6.148/3.654° vs MVGT0.064/0.037/1.116/0.435（median rel3D −54.7%）；direct3D rel3D0.957 vs multi-view2D1.620（−40.9%）；MVGT real2D0.162 vs0.180、LBW −23.4%；repo `Zixin-Ma/M2Gaze` commit e13cc1a（无根 LICENSE，README dataset badge CC BY-NC4.0/ModelScope未下载/checkpoints TODO；snapshot 70 files (78 minus 8 webp)/51 Python AST/8,426 lines，archive cameras19,800/predictions19,785子集，numpy metrics helpers passed）；CUDA12.8+C++17+torch2.10 管线；车内 human-factors/3D gaze benchmark watchlist；未实测。
- 新增 Tartan*：arXiv 2612.14077v1（2026-12-08，28页/12表/22图，cs.CV/cs.RO，CC BY 4.0，no venue；CMU/KAIST/GIST/FieldAI/Bosch）；109h手持多模态感知数据集与基准（ZED X双目RGB+OSDome-128 128线LiDAR+TI AWR1843AOP raw time-domain continuous-chirp 1600Hz 3TX×4RX mmWave radar+双目FLIR Boson+ thermal 640×512+双目Prophesee EVK4 HD event 1280×720+GQ7 GNSS/INS/IMU；22操作员约9个月；train84.4h/test21.3h、indoor22.7/outdoor42.8/night19.6/offroad15.0；3.8×/23.1×/1.8×最大既有raw radar time/stereo thermal/stereo event；SLAM中位ATE5.8cm/rot0.51°/达4.8km；41 test traces odometry；power law α0.08–0.16；dense perception 2%→100%尤其radar、低光RGB/event退化radar/thermal稳健、雷达80ms饱和；宽角短距不适合长距/规划/rain-snow-heavy fog）；项目页链接 GitHub RadarML/tartanstar 404/检索0，dataset CC-BY4.0/SDK MIT声明但代码未取得，数据集未下载；多模态感知数据 scaling watchlist；未实测。
- 新增 EventPilot：arXiv 2612.13599v1（2026-12-08，cs.CV，40页/21图/24表，arXiv nonexclusive-distrib 1.0，无venue；NUS/IPAL CNRS/CNRS@CREATE/ETIS CY Cergy）；事件相机动态驾驶推理/规划基准+VLM：1,763,327 QA（1,474,822 train/288,505 test）/21题型/6族/8数据集（6真实事件相机+2 v2e模拟）、Clean/Real Adverse/Degraded（eval4,608/test9,088/planning_test）；RVT+gated local event injection+50ms global temporal tokens+Qwen3.5-9B LoRA单阶段训练+6-waypoint head；Table2 RGB+Event72.6/71.4/69.5/TestAvg68.4 vs RGB-only70.7/65.7/61.6/64.8、Event-only69.3/66.2/69.0/64.4（+1.9/+7.9）；Table3 EventDrive events93.9/27.1/74.2/79.1/L2 1.62 vs EventDrive-VLM6.89；Table5 no-ego planning L2 nuScenes0.73/0.87、AV2 0.89/1.02、M3ED0.73/0.56/0.81、DDD20 3.83/4.90/3.53；Table S19 head waypoints113.3ms RGB/160.7ms EventPilot；repo DylanOrange/EventPilot commit9592bb2 Apache-2.0，snapshot56 files/0.53MB（排除3 PNG），39 Python AST/6,719 lines，3 YAML/6 JSON/scoring pure-Python pass；HF dataset CC BY-NC-SA4.0 ~1.8TB未下载，HF checkpoints未下载；event-camera VLM/benchmark watchlist；未实测。
- 新增 SpikeFuser：arXiv 2612.00943v1（2026-12-01，cs.CV，PDF23页含补充=4主表+16附表/3主图+4补充图，CC BY4.0，无venue；Drexel ECE）；脉冲相机-LiDAR融合TransFuser风格端到端驾驶：前视160×704+LiDAR BEV256×256/0.125m两高度bin+target point；RegNet→174 tokens→4 spiking fusion transformers→4 waypoints GRU+PID10Hz；I-LIF/整数/ternary/binary神经元、base-2/bit-shift attention，输入卷积/GRU实值；adaptive T=4/K=2 exit head+path-tube几何规则；TransFuser 226k frames CARLA0.9.10 8镇训练，Longest6 36 routes×3 traffic seeds；Table1 T=4 DS44.8±5.1/RC80.5±5.6/IS0.56±0.06 @28.4mJ compute/32.7mJ compute+memory；adaptive 44.1±2.7/83.3±4.9/0.55±0.03 @20.6mJ(-27%)/23.6mJ avg ticks2.76；released TransFuser同pipeline42.0±4.4/81.2±4.2/0.55±0.07；dense RegNetX157.7mJ compute（~5.5× less；no-reuse3.3×）；integer25.4mJ estimate未profile训练后checkpoint；adaptive catches97.9% critical brake frames（48,797/108 runs），6/213 impact events caveat；能量为operation-count/内存模型估计非硬件实测；链接 GitHub Aref7792/Spikefuser API404/search0；无radar/6V/B2D/fixed-rig/S5；energy-aware inference/Longest6 watchlist；未实测。
- 新增 ConVeRT：arXiv 2612.04460v1（2026-12-02，cs.RO/cs.CV，10页/6表/3图，arXiv nonexclusive-distrib 1.0 + PDF ©2027 IEEE personal-use，无venue；UCF/LMU）；离线冻结 Qwen3.8-27B VLM 从 nuScenes 帧提 6速率+3 always-on 约束、规则验证器（安全下限/必需激活/天气单调性/1s检查）、库6,858 train/1,468 val；PPO-Lagrangian微调预训练CaRL（10ch特权BEV+8 measurements，oracle BEV+19-d weather critics）；CARLA0.9.16 train Town01/02/03/10HD，eval Town05/Town03/32 long routes~1.2km，3 seeds；B0 reward-only红灯38%/23%/60% vs CaRL≤2%；cap1/6 Town05 B2/M2 succ0.67/0.62 DS0.73/0.74 coll0.23/0.14 red0.11/0.01 speed2.9/2.7；pooled M2 21/141km=0.15/km vs B2 44/150km=0.29/km but actor天气输入后消失（B2 12/152km vs M2 18/137km）；verifier pass82.6/74.5% off vs88.7/86.3% thinking；乘子饱和/速率预算未达；3 seeds描述性/缺对照/Town05 CaRL预训练/oracle BEV/无代码；constrained-RL安全/天气watchlist；未实测。
- 新增 NoMaD Obstacle Avoidance：arXiv 2612.14329v1（2026-12-09，cs.RO/cs.CV，CC BY4.0，无venue；University of Waterloo）；HTML全文6表I–VI/5图（PDF部分）；NoMaD视觉导航避障：training-free goal-fusion权重重加权 z=1/6(sum4 obs+2goal)；分析onset early CNN29.46m→observation token19.70m、障碍区域放大0/9；expert-guided encoder-only15.18M lr1e-6（diffusion-only3.85M lr1e-5）来自hybrid expert NoMaD+Depth Anything V2+Hybrid A*+MPPI Town10HD_Opt 176 episodes/66,279 windows；Town03/04/05 training-free16/81(19.8%)→34/81(42.0%)；Town10HD_Opt60 trials original6/60(10.0%)/diffusion-only44/60(73.3%)/encoder-only47/60(78.3%)；Town04/Town05 60 trials original15.0%/training-free40.0%/encoder58.3%/hybrid expert83.3%；局限FOV/障碍尺寸tradeoff、中等障碍难、depth errors、两CARLA town固定障碍位置未知泛化未测、CARLA版本未说明；无代码/权重/演示；避障/导航watchlist；未实测。
- 新增 SirenScene：arXiv 2612.06567v1（2026-12-03，cs.CV，26页/6图/17表，arXiv nonexclusive-distrib 1.0，无venue；RIT/CVS Health/NYU/Univ Macau/CityU HK）；紧急车辆视频世界模型评估基准：8 CARLA场景/2视角/4条件L0–L3（L1–L3共享首帧仅提示信号描述不同）/45首帧58配置/10开源I2V模型×2 seeds=1,160视频；map-grounded重建与visual plausibility/traffic realism/physical consistency分离指标；脚本CARLA78 clips/270 vehicles验证84% onset within0.75s、15正对照、SUMO-CARLA参考102+75；chase pooled strict yielding L0 0.082/L1 0.087/L2 0.097/L3 0.084 vs scripted CARLA0.33[0.20,0.46]、Δ_activation=-0.004 95%CI[-0.026,+0.017]；L3响应4–27% vs51%、lane clear final second7–57% vs51%；presence≥85%/identity≥70%、L3 flashing14% vs100% Cosmos-Predict2、compliance0.30–0.72；物理3碰撞+2穿透、coverage lower bound27/340=0.079；第三seed−0.006/dashcam−0.015；evaluator586s/video RTX PRO6000（Metric3D313s）、生成4.5–57min/clip VRAM19–73GB；失败模式信号遗漏/幻觉/身份失败/漏让行/堵塞减速/穿透；无代码/基准数据（PDF released code无链接，GitHub search0）；world-model eval/紧急车辆安全场景watchlist；未实测。
- 新增 proLearner：arXiv 2612.07925v1（2026-12-04，cs.RO，8页/10图/3主表，CC BY4.0，无venue；NYU Tandon ASAS/UF/General Autonomy/Rutgers）；安全RL敏捷特技驾驶：CMDP+最大熵SAC，状态位姿/速度/相对环境特征，控制steering/throttle/service brake/gated handbrake @50Hz，单轨自行车/摩擦圆/摩擦带不确定性/SUS包络，LLM编译教练约束近最优WC-safe动作带，Theorem1样本效率/Assumption2 WC安全带，5阶段E1 free-space drift→E2 slot→E3 tight refine→E4 robustness/singularity→E5 sim-real-sim仅模型迁移，SAC拉格朗日约束，50-episode≥80%过关，质量±4%；CARLA（版本未说明）+真车G-Mini Mini Cooper S；Table II 180° E1 vs E3 success68%(99 last100)/92%(100 last300)、pos0.47/0.28m、heading3.6/2.2°、peak side-slip30/53°；Table III 180° μ0.96 50%/0.98 97%/1.00 100%/1.04 60%/noisy81%、90° μ0.95 78%/1.00 100%/1.05 68%；held-out90°100% 50 trials nominal、clean180°~83%、训练~92% success 0.28m/2.2° in5.5m slot；真车G-Mini 90°~15m/s、~10m/s²、~83°/s；局限无匹配基线/E5后sim2real残差/教练+LLM动作带/课程停滞/单平台/保证仅μ∈[μ_L,μ_H]；无代码/权重/数据（GitHub search0）；safe-RL/敏捷控制watchlist；未实测。
- 新增 ODSE：arXiv 2612.16215v1（2026-12-10，cs.LG，Preprint 22页/15表/11图，arXiv nonexclusive-distrib 1.0，无venue；UTokyo/Alberta）；结果导向状态评估 ODSE+PBRS 奖励塑形：参考轨迹终端结果±1赋给访问状态、Transformer+MLP memory回归、PBRS ε0.5；VLM-RL benchmark Stable-Baselines3+CARLA0.9.13五town/20autopilot；PPO/SAC参考5e5 steps/memory once；Town2 1e6 steps×3 seeds；Table6 MEM-SAC AS17.53/RC3.41/TD1369.75m/CR0.84/CS4.59/SR0.784 vs SAC18.62/2.36/877.40/0.94/3.61/0.685、MEM-PPO0.518 vs PPO0.004、VLM-RL18.59/3.15/1183.94/0.79/2.34/0.744、ChatScene16.60/1.86/621.48/0.74/8.81/0.567、REvolve17.77/1.17/343.04/0.73/9.01/0.418、LORD18.30/2.14/766.30/0.92/8.71/0.610；Table7 direct ODSE SR0.570反降/PBRS_ODSE0.784/Sparse0.494/PBRS_Sparse0.578；Table8 ZT-SAC0.699/CR0.70、TO-SAC0.656；Table9 MEM-ChatScene0.691/MEM-Sparse坍缩；Table10 refs PPO0.761/ChatScene0.741/VLM-RL0.723；Table2跨town Town1-5 SR0.97/0.79/0.89/0.68/0.81；局限单一CARLA0.9.13 VLM-RL benchmark/无真实世界/训练动力学未完全理解/CR tradeoff；无代码/权重/数据（GitHub检索0）；RL reward-design watchlist；未实测。
- 新增 Taming Uncertainty：arXiv 2612.19361v1（2026-12-11，cs.SE，12页/10图/1表，2025 IEEE ICST DOI 10.1109/ICST62969.2025.10989034，arXiv nonexclusive-distrib 1.0 + PDF ©2025 IEEE personal-use；DENSO AUTOMOTIVE/AIT）；敏感性分析驯服 SBT 关键场景生成参数不确定性：Scenic+STL→VerifAI→CARLA+RTAMT RSS；显式/隐式/仿真器不确定性；Halton→IG敏感性分析（kNN）→固定高影响隐式 Constrained Imp→显式IG→固定低影响显式 Constrained Imp&Exp；highway cut-out三车；Halton/CE/GLIS Explore(15,15)/GLIS Exploit(0.1,0.5)；4策略×3变体×10 reps×100 sims=120 runs~33.3h RTX3080；Base前10 RSS参数仅2显式+8隐式；RQ1 Halton~16%/GLIS Explore~19%在Constrained Imp显著更低（p<0.05 large）、CE~24%略低（p=0.437）、GLIS Exploit Constrained Imp~34%略升（p=0.10）；RQ2 GLIS Exploit 34%→17%（p<0.05 large）、CE/GLIS Explore不变（p>0.65）、利用型>探索型（p≤0.006）；多样性下降；威胁单一highway cut-out/3车/RSS/10次/常数固定/CARLA随机非确定性未控；无代码/权重/数据（GitHub标题检索0）；scenario-testing/关键场景生成watchlist；未实测。
- 新增 WAMderer：arXiv 2612.04359v1（2026-12-02，cs.CV，36页/9表/23图，CC BY4.0，无venue；KAIST AI/NAVER LABS）；空间对齐world-action生成：稀疏history/start+goal image→Plücker raymap相机运动+RGB视频+辅助深度；Cosmos-Predict2.5-2B DiT+冻Wan2.1 VAE；camera-ray/visual分离tokens+shared 3D RoPE ρ=2+shared attention；joint flow matching；goal direction/distance head；matched cross-weather587 seq+Qwen-Image-Edit-2509五变换17,973 variants；depth branch after18th block+DPT；latent residual consistency loss GT depth/poses；CARLA traversal dataset ~17.1K trajectories/4.78M frames三子集/5town/12weather/Town05 held out+DL3DV真实；eval CARLA validation+LookOut 77frames512×512；Table1 CARLA/LookOut FVD16 261.2/328.0、FVDall209.9/387.4、SR0.708/0.567、ActionFaith CamMC0.278/0.353/Trans0.170/0.145/ATE-Len0.032/0.041、VideoMotion0.331/0.355/0.243/0.169/0.044/0.041、MEt3R0.047/0.058 vs Aether333.9/340.5/262.2/414.6/SR0.592/0.375/MEt3R0.038/0.035；Table2 depth AbsRel0.175/0.190/δ1 0.801/0.707/coherence RotErr1.864/1.862 vs Aether0.506/0.502/0.571/0.582/4.134/4.054；Table3 ablation I→V FVD16261.17/FVDall209.88/SR0.708/MEt3R0.047；repo cvlab-kaist/WAMderer commit e6080c8占位README+2资产~5.47MB/无根LICENSE/Code Coming Soon/code checkpoints CARLA dataset training未发布；world-action/video-action coherence/CARLA traversal watchlist；未实测。
- 新增 FIDAGENT：arXiv 2612.19864v1（2026-12-12，cs.SE/cs.AI，12页/6图/6表，CC BY4.0，无venue；Univ Alabama）；FIDAGENT LLM生成fuzz harness target fidelity：Autoware ROS2 Humble；Clang static analysis185 pkgs/1,857 files→786 ROS interfaces/2,749 conditional sites→740 targets（34 pkgs/107 files）；codestral:22b/gpt-oss:20b × static-context/no-ctx + deterministic baseline=3,700 artifact sets（2,960 LLM）；R=3 repair rounds/4,096-token budget；clang++14 ASan+UBSan libFuzzer60s；linking排除Autoware object files/libraries；六关G1–G6；first-shot701/2,960 compile/2,259 fail、237/473 reasoning static空文件、static context非空69→236；repair701→1,575但654空、stub convergence72% local-definition；652 linked LLM harnesses仅2含target-file code、仅1执行（Φ=1/652≈0.15%）；reasoning289 linked static-context无一含Autoware code（188 features）；615 crash-free disconfirmations无依据；166空log/168 reexec startup failures；37 original/57 reexec crashes无Autoware frame；威胁单revision/2模型/特定prompts/4,096 tokens/≤3轮/linking排除libs/描述性无统计声明；无GitHub repo/anonymous replication未下载；AD software assurance/agentic testing watchlist；未实测。
- 新增 PEMs4CAD：arXiv 2612.23484v1（2026-12-15，cs.RO/cs.AI，5页/2表/5图，CC BY4.0，无venue；UMH Elche）；CARLA-SUMO+Autoware CenterPoint 标定 Town04 4车道16m高速静止 ego+单目标 250m后→250m前 50km/h 10Hz；3 个 Ouster 车顶 LiDAR OS2-128/OS2-64/OS1-64；Bernoulli 检测概率 p=exp(-(a*d)^b)+Gaussian 位置/heading/existence errors（detection/validation）；域 Dmax250/50/20m；误差区 240/170、190/160、120/100m；108 拟合参数 README Tables I–VI；fit max RMSE <0.069/<0.027m/<0.3°/<0.02，KL 3.5e-3/9.8e-3/3.7e-2/9.1e-3/1.3e-2；repo umh-networked-systems-lab/PEMs4CAD commit a186c7a1（2026-12-15）MIT，snapshot code/ 12 文件/0.07MB 排除 2 PNG，0 releases；Python NumPy 2.4.6 CPU 检查通过；静态审计发现 Matlab/getHeadingEstimationError.m OS1-64 validation mean='0038'（38.0）vs Python/README 1.0038；README arXiv `XXXX.XXXXX` 占位；无 dataset/bridge/weights；MATLAB 未执行；perception-error/虚拟测试 watchlist；未实测。
- 新增 LOGIC+：arXiv 2612.24727v1（2026-12-15，cs.RO/cs.CV，19页/6表/32图，CC BY4.0；IEEE OJITS vol.7 pp.728–745 2026 DOI 10.1109/OJITS.2026.3670457，published 4 Mar 2026；UPM-CSIC CAR Madrid）；LiDAR-only 非学习可行驶区域+DDOG：channel ground segmentation；Channel/Layer/Angular/Intensity drivability+confidence；Linear Opinion Pool；Dempster-Shafer 四假说 Occupied/Free-Drivable/Free-Non-Drivable/Unknown；粒子 DOG 时序滤波；50×50m 网格 0.1m/假设 ego 总在道路上；Waymo validation 202×200=40,400 帧；Table2 全网格 Rangenet++ .767/.768/.749/.795、LOGIC .893/.708/.777/.817、LOGIC+ .851/.762/.794/.829；Table3 observed LOGIC+ .881/.833/.851/.845；Table4 隔离 CHAN .766/ANG .747/INT .750 vs LOGIC+ .794 F1；Table5 去除 w/o CHAN .767/w/o INT .788 F1；Table6 0.1m/5 GS2.066 DC43.582 DDOG454.730 All500.380ms F1 .794（i9-14900 单线程 C++11 无 GPU 4M particles）；1,000 参数采样 AUC spread ~3%；nuScenes 定性；paper-only 无代码/数据/项目 URL，GitHub 检索0，snapshot 4 元数据文件；LiDAR drivable-area/occupancy 感知 watchlist；未实测。
- 新增 LoRD：arXiv 2612.09726v1（2026-12-06，cs.CV，23页/14表/12图，CC BY4.0，无venue；Valeo.ai/LIGM CNRS）；跨相机 rig 场景 tokenizer/主干：canonical virtual pinhole tiles（seg379.9/det549.4/driving900px）+DINOv2 ViT+Plücker ray 位置编码+shared queries+max-pool 固定 scene tokens（D=384）；LiDAR-lifted DINOv2 ViT-L BEV 特征蒸馏预训练+pose/virtual-camera/OVIE 增强；BEV 分割/PCCR 检测/DrivoR-GTRS-Dense 规划下游；LoRD-S/B/L 31.3M/96.1M/314M；BEV IoU nuScenes/均值 LoRD-S39.9/33.3、LoRD-B41.8/34.3、LoRD-L43.6/35.8；PCCR mAP Rig1/均值 LoRD-S25.1/20.4、LoRD-L31.9/28.0；驾驶 PDMS/EPDMS 均值 LoRD-S94.1/83.2 vs DrivoR93.7/71.3；AlpaSim 17 rig 均值 LoRD-S(DrivoR)84.3 vs DrivoR78.5；L40S 运行时间 LoRD17.6ms vs DrivoR16.6ms；GitHub valeoai/lord commit 02f7230 root Apache-2.0+LSS NVIDIA 非商用例外；HF nsereyjol/lord 权重非商用未下载；snapshot code/208文件/1.64MB；本地 OpenCV5.1 缺 undistortPointsIter（uv.lock 钉4.11.0.86）；宿主 Python3.14 无 torch/lightning；fixed-rig/跨 rig watchlist；未实测。
- 新增 Scene2Flow：arXiv 2612.24753v1（2026-12-15，cs.RO/cs.CV，27页含补充/34表格标题/21图标题，CC BY4.0，无venue；Tongji/HK PolyU）；交通影响闭环评测：HUGSIM 衍生 3DGS 仿真器+反应式 IDM/Krauss 背景（0.25s）+LimSim/IDM+MOBIL 换道补充；UniAD/WA-JEPA/LTF/DiffusionDrive/OneVL vs rule reference；10 scenes×5 road classes×3 pressure×2 reactors×5 seeds×(1+5)=1,800 rollouts（300 rule+1,500 policy）；following E/J、paired fleet accel/jerk RMS/mean speed/low-speed/stop、相位 Morlet CWT 振荡、post-collision B_low/B_stop；Table3 碰撞 rule0/E2E703/total703、长时间停滞5/0/5、其他非碰撞295/797/1,092；Table4 rule accel RMS .1128/jerk .1122/speed2.3065/low-speed1.41%/stop1.07%，E2E−rule UniAD+.0191/+.0292/+.0278/+.80/+.64、LTF+.0755/+.1218/+.0063/+1.05/+.55、DiffusionDrive+.0666/+.1064/−.0059/+1.04/+.85；joint response +2.50–11.66 IDM/+5.38–13.37 Krauss pp；振荡146.24–229.78 vs rule106.72 per100 eff veh-min；Table5 post-collision UniAD41/59.23/20.98/20.30、LTF224/337.48/19.03/17.54等（700/703 support）；Table7 corridor ON/OFF 5/5 vs0/5、CWT LTF count−47 vs rate+123.07；paper-only 无公开代码/项目/数据/archive URL，GitHub 检索0，snapshot 4 文件；traffic-aware closed-loop evaluation watchlist；未实测。
- 新增 NaviDrive：arXiv 2612.07032v1（2026-12-04，cs.RO/cs.CV，24页/12表/15图，CC BY-NC-SA 4.0 非商用，无venue；SNU/Hanyang）；导航推理+意图专用专家 E2E planner：3 前视相机 CAM_F0/L0/R0（480×270）+OSM SD-map polyline→BEV（DINOv3 ViT-S/16）；IntentGuide 5 元动作 LK/LT/RT/LLC/RLC+置信度；IntentExpert 专用 decoder 256 anchors+generalist fallback<0.7；Safety Guardrail PDM 子分数 NC/PwNC≥0.92,DAC/TwDAC≥0.1+imitation argmax；CFN Aug 3DGS Lane Deviation/Route Redirection 65k；Odyssey RouteDS74.4/78.1 vs SafeDrive*54.4/56.1；HUGSIM HD-Score40.9 vs36.6；NAVSIM EPDMS90.8 vs DrivoR90.5；组件48.4→74.4；B200延迟75.7ms；元动作准确率75.6→90.6%；GitHub IamJiyong/NaviDrive commit dcd42e2（2026-12-07）root MIT+第三方Apache/OSMnx/GTRS/DINOv3/nuPlan/OSM；snapshot code/293文件/1.79MB；checkpoint Google Drive+data129 archives780.85GB未下载；223 Python/35,597行AST+54 YAML+derive_labels+MANIFEST检查通过；无torch/MMCV/nuplan/GPU/CARLA；E2E navigation/CFN watchlist；未实测。
- 新增 X-MOS：arXiv 2612.10540v1（2026-12-07，cs.RO/cs.CV，9页/5图/3表；arXiv nonexclusive+PDF accepted-version©2026 IEEE personal-use；2026 IEEE ICRA DOI 10.1109/ICRA57385.2026.11696227；Gyeongsang National University）；异构跨 LiDAR MOS：4DMOS/MinkowskiEngine；Ouster OS2-128/Velodyne VLP-16/Aeva Aeries II/Livox Avia 专家教师；V 多级自适应 teacher pseudo beam-down 128→64→32→16 得 MP16；sensor-aware 多教师蒸馏（传感器类型 privileged info，λ .3/.7，τ3，5–6×训练，学生参数同基线）；Table I All .831/.670（V .386）；Table II Case010 ours .831/.717（O .799/V .486/Omni .643/A .824/L .757/Solid .791）vs random-init .689/attention .636/average .646；Table III zero-shot Apollo-Southbay .779、Sipailou .978/.948、SemanticKITTI HDL-64E .432/.569（4DMOS original .719/.652）；GitHub MinChoi0129/X-MOS commit f07b6d6（2026-11-24）root MIT Copyright 2022 Mersch/Stachniss；snapshot code/59文件/0.12MB；30 Python/2,469行AST+16 YAML+7 shell+纯NumPy synthetic generator/sensor registry检查通过；无checkpoint/权重/数据/torch/MinkowskiEngine/GPU/CARLA；LiDAR cross-sensor MOS 感知 watchlist；未实测。
- 新增 TASC：arXiv 2612.08782v1（2026-12-05，cs.CV，10页/5图/9表，arXiv nonexclusive-distrib 1.0，无venue；Harbin Institute of Technology）；plan-conditioned 潜视频扩散驾驶世界模型：UniFuture（Vista/SVD-XT+OpenCLIP+Depth Anything V2）；TATC 稀疏waypoints→稠密per-frame motion tokens注入temporal attention；SSME conditioning-frame memory slots沿轨迹循环演化；25-frame nuScenes前视320×576（1观测+24预测）；Table1 FID11.2/FVD78.8/AbsRel8.689/δ1 92.1 vs UniFuture11.8/99.9/8.936/91.4；Table2 static29.07/144.9、12f10.7/92.5、25f11.2/78.8、50f12.9/228.9；Table4 TATC+SSME78.8 vs none99.9；Table6 zero-shot Waymo FID25.3/FVD351.4；Table8 SA-ADE.29/.43/N-ADE.0251 vs.34/.55/.0304；Table9 counterfactual lateral .55/.84/4.00° vs.69/1.11/6.25°；GitHub Dovisya/TASC commit a2ac56e（2026-12-05）root Apache-2.0；tree87 blobs/6.07MB，snapshot code/83文件/0.54MB排除4PNG；无checkpoint/权重/数据，trained checkpoints planned later release；75 Python/13,499行AST+3 YAML+launcher/requirements检查通过；无torch/GPU/nuScenes/CARLA；world-model watchlist；未实测。
- 新增 CoDriveD2T：arXiv 2612.09397v1（2026-12-06，cs.RO/cs.MA，9页/5表/6图，abs CC BY4.0但PDF页脚©2027 AAAI all rights reserved，无venue；Chang'an/Beihang/RUC/Xreal/Wollongong）；LLM多车协同驾驶 decision-to-trajectory grounding：LCDM（距离安全+braking-aware安全 Negotiator-Evaluator）、OBA有序运动学阶段边界n=3、STR语义引导waypoint残差精化；PointPillars+V2Xverse训练，20 waypoints@5Hz，6×RTX4090；CARLA0.9.10闭环 IC/LM/LC 无/有交通参与者；Table1无交通91.87/94.66/0.96/0.84 vs CoLMDriver88.53/94.05/0.90/0.80（LC75.99 vs59.21，+16.78%）；Table2有交通79.34/92.08/0.80/0.76 vs77.09/92.02/0.80/0.63；Table3消融47.64→77.29→82.02→90.12→91.87；Table4 failure rate28.48→20.25→17.18→16.77；Table5 sim time27.56 vs31.74s、params7.94M vs6.35M；paper-only无代码/数据/权重URL，GitHub检索0，snapshot4文件；cooperative V2X/LLM watchlist；未实测。
- 新增 Policy-Conditioned Future-Failure Monitoring：arXiv 2612.24487v1（2026-12-15，cs.RO/cs.LG，11页/6表/5图，arXiv nonexclusive + PDF IEEE/CC BY4.0 notices，无venue；UFPE Voxar Labs）；离线策略条件化 VRU 短时失败监控：ScenarioNet 500场景 MetaDrive（491 Waymo Open Motion +9 nuScenes mini）；Tracking/BC-Ref/BC-Default/SAC-250k/CrossQ-250k；H=30 steps Future failure-30/Future crash-30/Composite VRU-risk-30；Distance/TTC/Surrogate/Context-only/Full-context gradient-boosted tree monitors；Table2 episodes Tracking500 .866/.034/.030/.679、BC-Ref500 .866/.030/.026/.687；Table3 failure-30 Full AUPRC.498/AUROC.831/F1.487 vs Distance/TTC .244/.608/.206；crash-30 Full .485/.832/.507 vs .244/.605/.204；Table4 ΔAUPRC .255/.241；Table5 20% budget Full recall .627/.637 vs .373/.356；Table6 BC-Ref vs BC-Default label change .465/.305、Jaccard .273/.358；Tracking vs BC-Ref .020/.018；制动 arrival .860→.350 route .753→.625；paper-only无代码/数据URL，GitHub检索0，snapshot4文件；离线监控非planner/CARLA0.9.16/B2D/fixed-rig6V/S5/LEAD；VRU safety-monitoring watchlist；未实测。
- 新增 Seoul Drive Model：arXiv 2612.11222v1（2026-12-07，cs.CV，HTML16表格标题/18图标题，CC BY-NC-SA 4.0非商用，无venue；KAIST AI/NAVER AI Lab/SNU AIIS）；可编程真实首尔街道+交通世界模型：LLM server agent Claude Opus what-if可执行程序self-feedback5轮+client agents Gemma-4-31B局部观测反应；Cosmos3-Nano DiT abstract state/warped street-view/references/history；Wan2.2 VAE；Consensus Cache box-guided object warp+scene frame K；29,222视频（Seoul40%+nuScenes/AV2/Waymo20% each），16×H100；Table1 nuScenes-Ref FID19.38/FVD132.9/PSNR20.90/SSIM.659 vs MagicDrive-V2 33.55/261.4；Table3 Seoul-Request D1/D2/D3 .781/.762/.633 vs Cosmos3-Nano .529/.594/.383；Table4/7 self-feedback0→5 .647/.644/.517→.781/.762/.633；GitHub naver-ai/seoul-drive-model commit c3960c3 root Apache-2.0 **占位repo only**（tree5 blobs/57.47MB README/LICENSE/3媒体资产，README Code and models Coming soon）；snapshot4文件；无代码/权重/数据/GPU/CARLA；非planner/CARLA0.9.16/B2D/fixed-rig6V/S5/LEAD；programmable traffic-world-model watchlist；未实测。
- 新增 NavHumans：arXiv 2612.24126v1（2026-12-15，cs.CV，HTML 7表/10图，CC BY4.0，无venue；Qualcomm AI Research/TUM）；安全关键行人-自车冲突 3DGS 场景生成+277 场景闭环 benchmark：WorldEngine/NAVSIM rare-event 288→277 有效+24 hard<3s；LHM++ 3DGS/SMPL+GENMO 动画；运动学可行性/制动时间检验+对比度/阴影；EC-CL 事件窗 [-1.5,+4.5]s（t_e 位移≥0.25m），H-Collisions/PDMS/TTC/Progress，任何行人接触 at-fault，reactive IDM；后训练 VADv2/DriveVLA-W0 1k生成+441原、AutoVLA 4,398生成+1,388原、Alpamayo1.5 10Hz 1,026+1,182；Table2 VADv2 H-Coll 28.88→7.22/PDMS33.99→53.92（hard50.00→20.83）、DriveVLA-W0 47.29→20.14/12.29→41.56（hard62.50→42.50）、AutoVLA 58.19→43.83/10.84→18.38（hard79.17→41.67）；Table3 ours7.22 vs random13.36/no-feasibility8.30/ChatSim14.80；Table4 无插入行人 PDMS65.59→65.54/45.57→68.42/51.77→58.38；Table5 10Hz interp41.16→40.07/native51.25→49.17；Table6 检测Qwen277/277 AutoVLA190→192/277；paper-only无代码/数据/项目URL，GitHub检索0，HF链接为外部PhysicalAI-Synth参考，snapshot4文件；单行人非反应/3DGS非CARLA/10Hz域差；VRU safety-critical scenario/eval watchlist；未实测。
- 新增 BADAS-3-Edge：arXiv 2612.25011v1（2026-12-15，cs.CV/cs.CL，PDF 23页/32表/7图，CC BY4.0，无venue；Empiric Earth）；行车记录仪1GB NPU驾驶世界模型学生：29.1M causal ViT-S（部署29.13M+8.7M MotionStream CPU=37.8M）蒸馏自1.04B BADAS-3.0；单前视128×128 8fps+速度标量；KV cache 7旧+新tubelet（448+64 token，2.35GMACs/step，8.3MB）双相移流→8Hz；输出 risk/6候选64点6.4s轨迹+risk-aware K-way selector/pose/speed；教师221,572流/5.84M ticks，~259k trunk steps；Table1 whole/stream Kaggle mAP@TTA .933/.901、AP .889/.868、long-tail AP .981/.975、mTTA1.18/.88s；Table2 selected ADE 3.50/2.92/3.03/2.96m（gold/nuScenes/AV2/Waymo）；Table3 RV1126B cached 80.1ms/8 outputs/s/fits57.0+12.9MB vs window185.4ms/5.39/no、Flash-Lite1601.3ms；Table26 DCA42/NCAP.143/0% false brake vs mean-six21/.046；Table28 pick42 vs mean21/random26.3/slowest59但corridor exit32%；Table31 Jetson8.3/15.0/24.9ms vs teacher74.9/228.8/676.5ms；60min 28,800 ticks median80.79ms/p9984.19/worst112.65、peak338MB、2.92W、0.365J/output；paper-only/hosted model无代码/公开权重（权重未发布），GitHub检索无匹配，snapshot4文件；6k pilot/1-3 seeds/开环DCA/CARLA渲染Euro NCAP；edge-world-model/ADAS效率watchlist；未实测。
- 新增 DRUM：arXiv 2612.24207v1（2026-12-15，cs.CV，AAAI 2027，PDF27页，正文7表/2图+附录19表/4图，paper CC BY4.0；Sungkyunkwan University/Seoul National University）；LiDAR-相机 BEV 可靠性门控融合：ARA R=7 潜在区域+gate_stride2、RFA 区域池化、SGN 独立非竞争 sigmoid 门（可选 softmax）、损失 L_task+λ_ent L_ent+λ_bal L_bal；aiMotive overall AP 69.1/67.6 vs HyperDUM66.7/66.0/BEVFusion65.7/64.8；corner68.6/67.3；>75m52.2/52.7；nuScenes mAP/NDS70.9/72.9；ΔParams0.93M/121.2ms；camera gate0.49→0.17/LiDAR0.505→0.438；GitHub Bellissimo-AI/DRUM commit a8a1985 root CC BY-NC-SA4.0 Copyright 2026 The DRUM Authors+NOTICE BEVDepth MIT/aiMotive dev-kit；tree79 entries/60 files=54 text/code+6 images；snapshot code/54文件/355,714B排除6图片+root6文件；47 Python/8,141行AST/349函数/35类+config runpy+requirements/setup/静态融合模块/纯Python gate语义检查通过；无 checkpoint/权重/数据；代码差异radar/camera/stale imports；旧栈Py3.8/torch1.9+cu111/mmcv1.6.2/mmdet2.25.1/mmdet3d1.0.0.rc4/CUDA ext；perception robustness/reliability-fusion watchlist；未实测。
- 新增 Distributional Neural CBF Safety Filter：arXiv 2612.23407v1（2026-12-14，cs.RO/cs.LG，PDF31页/5表/6图，arXiv nonexclusive-distrib1.0，无venue；GM/Caltech）；分布化神经CBF安全过滤器：pinball分位数回归拟合未来最小安全裕度q分位、全分位数/类别barrier+公平bootstrap；过滤rollout满足B(F(x,u),q)≥ρB(x,q)；合成环道未过滤碰撞56.8/off-road132.2/hard-brakes7.654 km/event → Ours q=.001 1372.7/35.1/3.413/干预0.73/总里程155.7k km/565ms（约24×）；L2 667.6/MAP+L2 721.5/Naive q=.01 0.4 持续干预；WOSAC SMART all4.56→1.67%/car-car3.15→0.047%/ped19.86→19.78%/bike11.18→11.11%、realism.768→.771/minADE1.307→1.328/干预0.78%；零样本CAT-K car-car1.50→0.114%/all3.17→1.90；Table4策略迁移 generalist56.7→q=.001 1530 vs L2 668/control428→3213；Table5 ablation R4 all1.72/car-car.052/干预0.77%；WOSAC barrier 只计/只过滤车-车（行人骑行者未过滤~19.8%/11.1%）、仅validation、迁移仅相关微调变体、越野/急刹权衡；paper-only无代码/权重/数据，GitHub标题检索0，snapshot4文件；safety-filter/safe-control watchlist；未实测。
- 新增 Cross-Vehicle Lateral Path-Tracking Controller Benchmark：arXiv 2612.24035v1（2026-12-15，cs.RO/eess.SY，PDF11页/12表/4图，CC BY-SA4.0，无venue；TUM/淮北师范大学）；Unity+NWH 低层横向路径跟踪控制器跨车型基准：10控制器（Xu LQR/Seiffer Stanley/Matute STSMC/Emirler PID/Samak POP/Yim LQR2/Yim LQR4/Samak PID/Honda SVG-MPPI/Falcone LTV-MPC）×pickup4200kg/sports1485kg×7路线×4速度30/60/90/120km/h×3重复=1,680 trials；控制周期0.05s/物理0.01s；完成率 pickup508/840=60.5% vs sports798/840=95.0%；30km/h208/210 vs210、120km/h54 vs174；Xu LQR/Seiffer均84/84；双环最低64/120 vs111/120；Honda SVG-MPPI21/84 vs84/84但T95中位250.42/255.59ms全部>50ms（100%miss）；Falcone42/60（sports QP Hessian symmetry exception 3/21）；Yim LQR4 pickup90/120各21次侧滑不可行；完成后+T95<=50ms 487/714=58.0/85.0%；TableV RMSE P/S Xu.119/.106m/Seiffer.086/.066/Matute.446/.183/Emirler.078/.122/Samak POP.077/.087/Yim LQR2.071/.095/Yim LQR4.072/.077/Samak PID.156/.262/Honda.067/.073/Falcone.072/.065；TableVIII Samak PID90 2.11° pickup vs18.06° sports reversal~0.50 vs6.63/s；TableX配对RMSE Xu28/26 -10.3%、Seiffer28/28 -25.3%、Samak PID21/4 +33.0%；TableXII 15超时gate偏移4.099–7.642m；paper-only无代码/数据/Unity工程，GitHub检索0，snapshot4文件；低层横向控制器验证watchlist；未实测。
- 新增 Argonaut：arXiv 2612.23374v1（2026-12-14，cs.CV/cs.ET，PDF39页/8表/6图，CC BY4.0，arXiv无venue；University of Michigan；项目页CVPR 2026 AV2 Scenario Mining Challenge）；证据感知多模态自然语言场景挖掘：LLM query planner路由symbolic matching（33原子函数+3D tracks/HD maps+BEV verification）或VLM visual reasoning（camera selection/actor-to-3D-track）；test1,500 pairs HOTA-Temporal37.04(2nd,-1.46)/HOTA-Track55.11(1st,+2.48)/TimestampBA75.50(2nd,-1.71)/LogBA80.75(1st,+1.65) vs RefProg26.27/36.18/68.07/70.46/SM-Agent23.25/31.15/66.95/67.66/DataClaw31.40/44.40/74.05/79.10/MISI36.38/49.32/77.21/76.26/HYU-OASIS38.50/52.63/74.32/77.12；validation1,500 RefProg21.73/30.54/66.04/67.50/Argonaut35.62/51.34/74.35/78.75/symbolic1,262pairs35.84/53.02/74.00/79.56/visual238pairs35.06/46.98/75.26/76.64；VLM238 Gemini35.06/46.98/75.26/76.64 $27.56/Claude-Sonnet-5.5 32.82/45.44/74.70/77.23 $289.97/GPT-6-Sol32.66/44.63/72.77/73.96 $256.22/Qwen3.5-2B24.98/33.83/64.15/64.29 1.89s；消融Table8 Argonaut35.62/51.34/74.35/78.75/All-symbolic34.37/50.43/67.68/71.08/All-visual27.00/41.23/68.22/72.43/w/oBEV35.55/51.30/74.17/77.98/w/oCameraSel36.21/52.31/74.89/79.24/GTperception41.98/61.71/75.20/78.69/all-visual cost$308.81 11×；项目页Code Coming Soon+demo，源码发表后公开，GitHub检索0，snapshot4文件；单通路query/混合查询VLM空间运动学弱/actor grounding受perception限/test GT hidden/AV2 logs+VLM API；scenario-mining/dataset-curation watchlist；未实测。
- 新增 Agent-Guided Ensemble Planning：arXiv 2612.24279v1（2026-12-15，cs.RO/cs.CV，NeurIPS 2026 Workshop on World Models in Physical AI，nuReasoning Challenge 2026 1st place，abs comments 8页/3图，HTML 11表/3图，arXiv nonexclusive-distrib1.0；Tsinghua MARS Lab/上海期智/同济/广汽）；冠军方案：5个Alpamayo1.5 10B DriveMA VLA成员×64样本=320（Joint/AD-Pretrain/Object LoRA权重2/RL GRPO leave-one-out/WOD-init），三前视相机t−0.3..0s+导航/速度/加速度/过去1.5s ego/route→driving decision+五个每秒位移（5s轨迹三次样条），模态内均值、无标签δ分裂检测+GPT-6.1-sol Codex CLI沙盒（8相机10Hz约10s+Python shell/绘图库/图像查看器）跨模态选择；VQA 1,024,611 QA/43类/9,888 clips；leaderboard .8312/.8292/.8373三项第1 vs HKUST .8302/.8286/.8350/基线 .6952/.7294/.5923；test planning .7845→.8014→.8292 top480；test reasoning .7007→.8373；方向分裂3.6% val mean.698 vs best.841；δ top480 32/36分裂/75% oracle头寸；代理自写计划 -.057 top480、选模态 top120 +.005；repo Tsinghua-MARS-Lab/AgenticDrive commit 58350cf 无根LICENSE报告占位（tree8 README+4图片+PDF，无源码/权重/checkpoint，Roadmap全量paper/codebase/checkpoints未完成）；snapshot4文件；开放环nuReasoning Challenge（NPS75%+VQA25%）非planner/CARLA0.9.16/B2D/fixed-rig6V/S5/LEAD；10B×5 VLA+专有沙盒；VLA ensemble/agentic mode-selection watchlist；未实测。
- 新增 Graph-Based MARL Roundabout Driving Behavior：arXiv 2612.25046v1（2026-12-15，cs.RO，PDF9页/1表/3图，arXiv nonexclusive-distrib1.0；ITSC 2023修订作者版 Related DOI 10.1109/ITSC57777.2023.10422230；CARIAD SE/KIT）；POMG同质共享策略PPO+30m agent-centric局部观测+VectorNet折线图编码（MLP64/LayerNorm/ReLU、3 subgraph层）；动作steer[-π/6,π/6]/accel[-7,3] m/s²；奖励v_target9m/s/offtrack-10/crash(-5-1.5v)/accel penalties a_max5m/s²；INTERACTION DR_DEU_Roundabout_OF 55min/1083车 10/1/1、忽略行人/骑行者；BC300epochs lr5e-5 vs MARL10,000epochs×50场景 lr2e-4+covariance5e-5/1e-5；Table I 200场景/577 agents/3 seeds collision/off-track/timeout BC2.022/87.291/0.289；MARL_5e-5 .982/.347/.0；MARL_1e-5 .347/.231/.0；BC协变量漂移离轨、MARL激进汇入/尾随；paper-only无代码/数据/权重，GitHub精确标题检索0，snapshot4文件；同质共享策略/单环岛drone/排除行人骑行者（无VRU）/手工奖励无IRL/仅collision-offtrack-timeout指标；interactive traffic-agent behavior modeling watchlist；未实测。
- 新增 Dash3R：arXiv 2612.18840v1（2026-12-11，cs.CV，无comments/journal reference，paper CC BY-NC-ND 4.0，PDF16.6MB/HTML未完整下载；Wayve/Simon Fraser University）；野外dashcam度量视觉里程计+Dash3R-Bench：16帧clip→度量相对位姿+clip尺度；有位姿车队驾驶数据+24M无标签dashcam clips联合训练；冻结DINOv3特征latent-action world modeling（预测下一帧DINOv3特征，推理丢弃world model）；Dash3R-Bench 2,000×30s clips（1,000 RTK/INS车队GT split+1,000 online dashcam split），无标签TRE三角化-重投影代理，GT自身TRE1.441%、TRE与GT误差相关Pearson .926/Spearman ρ.786、不可见metric scale；结果（未实测）：GT split Dash3R S-ATE .957m/RPE .224°/RTE .233m/scale 1.708% vs LA-Pose6.648/.870/1.650/34.464（6.9×低S-ATE、<2% scale）；NVIDIA AV .568/.206/.209/1.802；KITTI zero-shot1.171/.189/.243/8.987；dashcam TRE1.146% vs ViPE1.371；Nexar100 crash clips1.379 vs VGGT1.873；消融 world modeling TRE1.699 vs baseline1.917、all data1.699 vs fleet-only1.857；GitHub dash3r-vo/dash3r-vo.github.io commit5f021a5（2026-12-14）仅项目网站repo、无根LICENSE/API null、页脚CC BY-SA 4.0（vs paper CC BY-NC-ND 4.0）、87 entries/83 blobs/185,870,878B（77媒体视频/poster+README/index/assets JS），无模型代码/权重/benchmark数据/eval code、Dash3R-Bench soon；snapshot4文件；VO/ego-motion评测watchlist；未实测。
- 新增 HROD：arXiv 2612.24829v1（2026-12-15，cs.RO/cs.AI/cs.LG，15页/8图/6表 per abs comments，HTML TABLE I–VI已解析，paper arXiv nonexclusive-distrib 1.0，Preprint；Georgia Tech/Komatsu Ltd.）；危险相关OOD监控：离线GPT-6.1 Sol VLM读system/user prompt+任务描述+安全专家演示视频帧→识别任务危险并选小观测变量子集（二值选择矩阵）；每危险在所选归一化子空间用安全专家轨迹建kNN OOD检测器+conformal阈值校准（α_step.05/α_traj.01/k=1）；在线各危险逻辑OR、VLM仅离线；基线All-kNN/VLM-Constraint/Merged detector；模拟推土机bulk-pushing/挖掘机loading/装载机load-carrying；HROD全部三实验检出所有hazard onsets、All-kNN漏推土机两场景且挖掘机/装载机危险无关OOD几乎全步报警、HROD减少但未消除误报；bucket_roof_collision Bxz-kNN全检出vs Bz-Tilt仅69.16% pre-hazard/漏16.50% onsets；VLM-Constraint全漏（pitch≤60° vs 51.45°失牵引、0.75m vs接触2.960m、斗点0.20–0.90m）；Table V每步ms HROD33.397/33.988/75.088 vs All-kNN35.899/71.412/28.891/VLM-Constraint.002/.003/.038；Table VI校准阈值；项目页 hazard-relevant-ood-detection.github.io 标 Preprint/Code coming soon、无repo URL、GitHub精确标题检索0、页脚CC BY-SA 4.0；snapshot4文件；局限VLM危险覆盖/prompting、kNN不适合高维图像/地形、仅三模拟重机械任务、间接耦合误报仍存、装载机75ms/step、GPT-6.1 Sol专有离线API；非汽车/AD planner/CARLA0.9.16/B2D/fixed-rig6V/S5/VRU/LEAD；safety-monitor/OOD watchlist；未实测。
- 新增 ParkFlow：arXiv 2612.23959v1（2026-12-15，cs.RO/cs.CV，无comments/journal reference，HTML3表/3图，PDF5,351KB未下载；USTC/合肥综合性国家科学中心/澳门大学/香港理工；paper arXiv nonexclusive-distrib 1.0）；稳定化感知条件Rectified Flow端到端自主泊车：4环视RGB+ego states+目标泊位→BEV（共享2D backbone+LSS深度提升；仅训练辅助分割/深度）→8层DiT-style flow decoder→4步未来signed acceleration/steering+binary gear；Smooth L1 flow velocity+gear CE+动作平滑（λ.1）+gear翻转（λ.1）；20步Euler ODE；自采CARLA 64泊位（4×16；偶数训练/奇数测试）Xbox10Hz；Table1 ParkFlow TSR96.88/NTSR.35/CR.35/TR1.74/OR.69/APE.231/AOE.864/APT13.278/AIT.093s vs RF92.71/3.13/3.13/1.04/.219/1.016/15.010/.103、DDPM-10092.36/.171/.300、ParkFormer89.58/.196、E2E Parking86.46/.190、DDIM-20 86.46/.253、TransFuser85.42；Table2 BaseRF92.71→+Smooth93.75→+Flip95.49→both96.88/CR.35（换档4.67→1.68 −64%）；Table3 5/10/20/25 TSR81.60/88.89/96.88/95.83；paper-only无repo/代码/权重/数据，GitHub精确标题检索0，snapshot4文件；low-speed parking/control-stabilization watchlist；未实测。
- 新增 FROG：arXiv 2612.24759v1（2026-12-15，cs.RO，Under review，HTML14表/11图，PDF4,616KB未下载；多伦多大学UTIAS Autonomous Space Robotics Lab/ETH Zurich Mobile Robotics Lab；paper arXiv nonexclusive-distrib 1.0）；汽车单轮编码器+三轴陀螺SE(3)里程计现场报告：OG直接积分（5-DoF编码器-陀螺外参校准+静止时陀螺零偏更新）；OGA加速度计robust-loss滑窗抗滑移；>1000km Boreas44序列（13 test/31 train）、Boreas-RT60序列（9路线）、自采campus5+campus drift5（雪地手刹滑移2.7km each）；接入2Fast-2Lamaa/LTR定位；Table2 Boreas 13 test OG0.26%/0.05°/100m vs 2Fast0.27/.10、STEAM-ICP0.45/.15、LTR0.54/.16；Table4 Boreas-RT OG0.39/.07（CPU0.003%）vs 2Fast0.30/.10（3.02%）、LTR0.65/.11（15.16%）、Fast-LIO20.73/.12（5.20%）、DLIO1.11/.24（28.39%）、KISS-ICP1.72/.26（8.46%）；Table5 yaw-only1.47/.65、Ouster0.58/.17、RealSense0.44/.10；Table6 campus名义OG0.27/.14 vs LIO0.14/.07、campus drift OG1.18/.22/OGA0.41/.11；Tables7–14 OG替换LiDAR odometry厘米级定位；先验双刃剑（LTR tunnel south on4/4 vs off2/4、farm9/9 vs2/9、skyway0/4；campus drift prior on3/4 .623/.540 vs off4/4 .019/.028）；paper-only无repo/代码/数据（自采承诺发表后公开但尚未），GitHub精确标题检索0，snapshot4文件；odometry/localization watchlist；未实测。
- 新增 FIRE-Drive：arXiv 2611.22297v1（2026-11-17，cs.RO/cs.AI，comments 12页/8图，HTML 5编号表 I–V，PDF17,278KB未下载；Xidian University/Key Laboratory of Collaborative Intelligence Systems；paper CC BY 4.0）；DiffusionDrive系端到端扩散规划器：ResNet34/64 modes/2层decoder/1 refinement/T_c=3；动态可行anchor初始化+mode-conditioned BEV risk context/scorer+缓存高质量候选监督103,288场景（48.98%有效/51.02%跳过）+refinement；Table I NAVSIM-v1 NC98.9/DAC97.5/EP87.6/TTC95.8/C100/PDMS91.5 vs DiffusionDriveV2 91.2/DriveSuprim89.9/DiffusionDrive88.1；Table II Bench2Drive 220 DS71.43/SR42.73% vs SoAD70.47/41.36/DIVER68.90/36.75/SafeDrive66.77/42.40；Table III 88.1→89.0→90.3→91.3→91.5；Table IV/V；GitHub Latte00/FIRE-drive commit af730e23739bef01eac6ca4ec786aca56ae1298a（2026-10-23）root MIT tree252 entries/207 blobs；checkpoints 134B LFS pointers 257,014,380B/257,059,798B未下载；snapshot code/38文件/854,141B（24 Python/18,637行AST通过）+6根文件；B2D 3相机b2d_mid+LiDAR+near/far route+CARLA0.9.15/bench2drive220.xml+AutoMoT trajectory-only；train+val非held-out；diffusion-planner/风险评分/候选监督 watchlist；未实测。
- 新增 GGDriver：arXiv 2611.27330v1（2026-11-20，cs.AI，comments 14页/3图/7表，HTML 7表/3图，PDF20,909KB未下载；paper CC BY 4.0；作者Jiawei Sun/Maosen Li/Jiamin Shi/Xiaoxu Zheng/Jiun Tian Hoe/Yechao Bai/Michael Bi Mi；单位未渲染）；感知无关glance-and-gaze规划器：DINOv2 ViT-S/14+LoRA、4相机、G=4 block grid、L=L_s=4、M=64假设、3m走廊（avg8.4/64 blocks）、轨迹即mask无需学习/标注、仅需轨迹+相机标定；纯IL无语言/世界/奖励模型/感知标签；WOD-E2E RFS8.110/5sADE2.682/3sADE1.213；NAVSIM-v1 PDMS94.2（DrivoR93.1/RAP-DINO93.8/DriveSuprim93.5）；NAVSIM-v2 navhard EPDMS48.6（DrivoR48.3/ZTRS48.1，DrivoR registers glance50.9）；Bench2Drive 220 DS72.18/SR45.00%；gaze消融glance7.87/88.21→both8.07/94.20/random7.71/83.23/all64 7.98/90.15；跨表示+0.7~+6.0PDMS；开销+12.8M/+12.4ms/+89MiB；paper-only无repo/代码/权重，GitHub精确标题检索0，snapshot4文件；planner-architecture/证据门控 watchlist；未实测。
- 新增 DriveEL：arXiv 2612.01252v1（2026-12-01，cs.CV，comments 17页/9图/15表，HTML 15编号表（1–8,A1–A7）/9图，PDF5,691KB未下载；HUST/Anyverse Dynamics/Horizon Robotics；paper CC BY 4.0）；Qwen3.5-2B driving VLA经验学习：on-policy失败帧选择+结构化运动/结果+VLM四段分析+clip去冗余（≤3条/clip）+re-rollout验证；Stage1 EgSFT ρ0.5混合上下文+周期刷新；Stage2 EI on-policy context distillation（同参数student/teacher、stop-grad teacher、JSD、交替refresh/EgSFT/EI 2轮），最终无经验推理；NAVSIM v2 navtest EPDMS90.6（NC99.3/DAC97.5/DDC99.6/TL99.9/EP87.5/TTC98.7/LK98.1/HC98.3/EC85.4）vs DriveWLA90.1/Coworld-VLA90.0/Senna-2 86.6；HUGSIM zero-shot PDMS60.6/RC53.9/HD avg44.1 vs DriveWLA54.9/55.0/41.5；Senna-2 FDE.552/ADE.205/CR.279% vs Senna-2 .597/.225/.288、RS+LLM.584/.217/.308；抽取消融full.585/.218/.310 vs去FS/CC/RV；阶段Stage1.566/Stage2.587/both.559/+repeat.552；NAVSIM v2 SFT87.0→Stage1 90.2→90.6；experience0.571 vs reasoning.584/reflection.582；EgSFT 8K 12.8% FDE降；项目页repo Ambitious-idiot/driveel-project commit d365b2af469d20aa8d4646a13d9273f86016171c（2026-12-04）无根LICENSE、静态项目页无ML代码/权重/数据（README称source private）；snapshot4文件；experience-learning/post-training watchlist；未实测。
- 新增 Self-Regulated Online Adaptation：arXiv 2612.09568v1（2026-12-06，cs.RO，无comments/journal ref，HTML 7表/4图，PDF11,395KB未下载；同济/NTU；paper arXiv nonexclusive-distrib 1.0；paper-only无repo/代码/权重/数据，GitHub精确标题检索0，snapshot4文件）；测试时在线自适应θ_t^+=θ_t+b_t α_t d_t：历史replay自监督提议（轨迹前缀vs已完成ego位移SmoothL1+Adam，无完成样本不更新）、Scale（候选α含1/direct或archived train-next replay probe）、Gate（历史几何轨迹误差E_j容差τ_j+当前计划变化commit）；仅用观测历史/ego运动，无未来标注/评测分数；nuScenes8backbone Gaussian noise平均RR46.1%L2/17.9%BoxCol（UniAD .94/1.38/1.26/26.1%，Box .29/.95/.81/19.8%；ST-P3 3.27/5.28/3.94/66.5%；SparseDrive .60/.78/.71/41.8%）；NAVSIM5planner平均RR6.4%PDMS（DiffusionDrive88.08/77.86/78.65/7.7%；WoTE4.5%；GoalFlow9.9%；MeanFuser5.3%；TransFuser4.8%）；B2D DEV10 DriveTransformer43.22(41.2%)/20(0%)/70、UniAD51.81(93.9%)/20(0%)/70、TCP-traj55.76(120.6%)/30(200%)/50(150%)，mean RR85.2/66.7/67.8%；扰动Fog83.9/29.6、Snow47.2/8.9、Brightness130.2/26.8、GPS7.8/20.1；Scale+Gate56.9/17.1；dynamic1.34/.82；UniAD Ours1.26(26.1%)/.81(19.8%) vs Tent/SAR/PALM/CONGA/DeYO；无独立Limitations/仿真/DEV10小pilot；online robustness/test-time adaptation watchlist；未实测。
- 新增 Multi-Evidence Attention：arXiv 2612.07348v2（v2 2026-12-15/v1 2026-12-04，cs.RO 主类/cs.CV，无comments/journal ref，HTML14编号表/7图，PDF v2 1,227KB/v1 8,087KB未下载；paper arXiv nonexclusive-distrib 1.0；北航杭州国际创新研究院/清华车辆与运载学院/香港城大/国科大；8作者；paper-only无repo/代码/权重/数据，GitHub精确标题检索0，snapshot4元数据文件）；规划器内部多证据注意力：Sigmoid-L1归一化注意力 a_i(L)=sigma(z_i)^L/sum sigma(z_j)^L（L=1.00）用于规划 encoder+decoder + 单 decoder 层零初始化全协方差二阶证据聚合；Stage1 Drive-JEPA epoch12 初始化/冻结视觉 backbone/训练规划 Transformer+预测头，Stage2 仅训练 covariance projection+FP32 covariance/BF16；NAVSIM navtest NC99.1/DAC97.7/TTC96.4/Comfort100/EP84.1/PDMS90.5 vs Drive-JEPA reproduction89.2/PerceptDrive90.4/DriveLaW89.1/Drive-JEPA direct89.0（3-seed 90.45±0.01）；Navhard EPDMS33.5 vs Drive-JEPA reproduction31.7/Epona31.6/DriveLaW30.6/LTF+SimScale30.3/LTF23.4（+1.8）；Table3 89.2/31.7→+Sigmoid-L1 90.3/32.7→+covariance90.5/33.5；Table4 L=.25/.50/.75/1.00 89.5/90.2/90.1/90.3 vs softmax89.2；Table5 none89.2/decoder-only90.2/encoder+decoder90.3；Table6 探针 ranks1–5 .839/.816/2.7%、6–32 .858/.829/3.4%、33–129 .851/.808/5.1%；零/低分场景+43.0/+9.4 PDMS、7.2%场景~2.1 PDMS、挽回243/新增117、零分520→394（−24.2%）；风险token高分抑制−11.9 vs −1.6、低分ranks6–32 +1.8 vs +1.5；仅前视 Drive-JEPA/NAVSIM/navhard；其他传感配置/proposal-based planning未来工作；非 CARLA0.9.16/B2D/fixed-rig6V/S5/LEAD；planner-attention/architecture watchlist；未实测。
- 新增 OmniSpec-World：arXiv 2612.24587v1（2026-12-15，cs.CV，comments 22页/11图+项目页，HTML 18编号表（1–18）/11图，PDF 17,898KB未下载；paper arXiv nonexclusive-distrib 1.0；港科大广州 Xilai Li/Lei Zhu）；项目页 https://ixilai.github.io/OmniSpec-World/；GitHub ixilai/OmniSpec-World commit 2f3dfbaba46c6080253fc42a3858a8b78512dbb7（2026-12-16T06:47:08Z；main；tree 120 entries/96 blobs/44,138,624B raw；root LICENSE 783B 短式 Apache-2.0/API NOASSERTION；snapshot 6根文件+code/ 50文件/191,652B（29 Python/3,280行AST；5 YAML；5 pytest suites；8 scripts）；verify_ledger PASS 2,370,551 evals；NumPy/OpenCV corruption/blackout/AGC smoke通过；torch>=2.2缺，5 pytest suites未跑）；2.54B 3D block-causal 视觉融合世界模型：20-block Wan2.2-TI2V-5B 前缀+22.59M rank-16 LoRA/CN-BDF AdaLN、frozen 705.8M Wan2.2-VAE+rank-4 thermal encoder LoRA、15,180参数 96-D GPUReliabilityNet/Ridge λ12+6 mechanism heads、CN-BDF 闭式相位/死区2δ≤v→φ=0、W=6 rolling clean-endpoint KV、K=8 Welford posterior、模态非对称零相位恢复级联 BoundedFiLMUNet 9.484M+干净流 SHA-256 bit-exact 旁路、signed band-bounded readout 9.515M、配准 RGB+LWIR、因果8帧chunk/4n+1 tail pad/原生裁剪/future=0；OmniDeg-Bench 216对 PSNRmax25.36/SSIM0.6338/SSIMmax0.8556/MS-SSIM0.8947/VIF0.3122/MI3.694/FMI0.5400/Qabf0.4956/Nabf0.1072/Q_M0.6855/Q_CV506.6；Track A 1,958静态对31.12/0.7036/MI4.633/Qabf0.6483/Nabf0.0893；RefRT31 26.63/0.742/Nabf0.050；VT-MOT118 28.28/0.692/Nabf0.090；Track B 2,105对18.52/0.6529/Nabf0.1469；FMB SegFormer-B0 mIoU31.58% vs VIS23.13/IR19.82/EvoFuse20.22；M3FD YOLOX AP0.3027 vs VIS0.2309/IR0.2007/EvoFuse0.2214；16帧blackout +5.00dB over No-World-Prior（19.40 vs14.40；EMA19.85）；LoRA rollout MSE −78.2%；H100 readout76.2ms/13.13FPS/0.95GiB、静态266.1/269.0ms/8.75GiB、视频165.1ms/frame/6.06FPS（H200 6.60FPS）/13.39GiB；训练<22GiB/24GB GPU；权重 Scheme B ~130MB adapters/readout 不在 repo/未下载/未验证，download_weights.sh 仅 base+手动放置指示，MODEL_CARD 无 SHA 值；需空间配准 RGB+LWIR，blackout非标定温度估计、双blackout不确定性累积；数据集外部条款；非 CARLA0.9.16/B2D/fixed-rig6V/S5/LEAD；multispectral perception robustness/degraded-sensor world-state estimation watchlist；未实测。
- 新增 IBBL-WM：arXiv 2612.08855v1（2026-12-05，cs.LG，无comments/journal ref，HTML 8编号表 I–VIII/6图，PDF未下载；paper arXiv nonexclusive-distrib 1.0；湖北大学/WPI/中科院/WAYTOUS/深圳AI实验室/西安交大/OpenSpace Lab；6作者；paper-only无repo/代码/权重/数据，GitHub精确标题检索0，snapshot4文件）；TD-MPC基线MBRL潜世界模型：IBE值引导信息瓶颈编码器（KL压缩+状态值特征保留，β=.5）+ BLWM双向潜世界模型（前/后向潜状态+奖励预测k_f=k_b=2、前/后向策略、TVD rollout误差界；后向仅训练用）；DMControl 16任务 mean-allEva/mean-comEva 851.8/854.4 vs TD-MPC749.9/748.9、TD-MPC2 814.1/823.7、EZv2 708.6/708.6、Dreamer V3 670.7/669.5、EADreamer 740.7/740.7；CARLA 10Hz Town03 Clear Noon max1000步低/高密度平均3 trials：IBBL-WM SR97.9±1.9/CR0/OR0/IR1.1±1.9/ADD143.2±19.9/AR3134.8±398.8 vs SEM2 96.7±1.7/3.3±1.7/0/0/70.8±0.3/2719.1±158.4、TD-MPC 94.3±2.3/0/0/1.9±1.7/110.2±12.6/2680.2±24.8、Dreamer V2 71.0±5.7/29.2±5.7/0/0/55.5±2.7/1655.9±314.8；高斯噪声σ.1 SR95.2 vs w/o IBE86.3、σ.2 58.0 vs22.6、σ.3 17.3 vs0.3；椒盐p.15 84.7 vs67.3；复杂度IT4.80ms/TT5.2h/GM5.92GB/PN3.17M vs TD-MPC4.61/3.6/2.39/1.54；rollout k=1/2/3均值807.5/859.6/806.6；前/后向误差.32569/.43993；CARLA版本未写、单Town03/Clear Noon/1000步/3 trials；连续状态MBRL非相机/6V/LiDAR/5radar；非CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD；MBRL潜世界模型/噪声鲁棒控制watchlist；未实测。
- 新增 StealthDrift：arXiv 2612.00358v1（submitted 2026-11-30，cs.CV主类/cs.CR，无comments/journal ref，HTML 7编号表 I–VII/17图，PDF未下载；paper arXiv nonexclusive-distrib 1.0；University of Michigan/University of Arizona；4作者；paper-only无GitHub repo/根LICENSE/代码/权重/数据，GitHub精确标题检索0，论文HTML匿名仓库 anonymous.4open.science/r/1-drift-atk-4764/ HTTP 401 not_connected未验证，snapshot4文件）；视觉-only物理对抗目标位置渐进漂移攻击：车载显示器/动态图案；良性95th百分位位移速率α=.05+σ_ben稳定性准入、距离分箱调度、CAR、VOGUES IoU≥.5 hinge/PhyScout同深度纹理关键点/VisionGuard无专门损失、距离条件在线控制+延迟补偿、可微刚体图案渲染；原型3×多样化YOLOX+w1/w10时序不一致监控（仅报警）；摘要ASR 73.2% nuScenes/89.8% CARLA-Apollo闭环/70%物理，原型100%TPR@3%FPR；Table II CARLA0.9.15+Apollo11 Town04闭环 StealthDrift 93.7±7.57/90.7±12.7/85.3±13.9/93.4±6.1（无防御/VOGUES/PhyScout/VisionGuard，平均~89.8%）vs AttrackZone12.5/18.3/31、ControlLoc18.3/20/22；成功轨迹平均漂移.685m致急刹/碰撞；Table III nuScenes move-in VOGUES.813m/DR2.3/ASR97.7、PhyScout1.071/4.7/90.7；move-out VOGUES.742/8.1/83.8、PhyScout.807/2.7/83.8；四条件平均ASR~89%/BADE~.86m/检出~4.5%；Table IV物理 VOGUES8/10,2/10,8/10=60%、PhyScout6/10,2/10,9/10=56.7%（零报警，BADE.395/.367m）；摘要70% vs Table IV合并58.3%不一致；Table V BEV开环57.1%/~17%报警，UniAD占据~48/64格/规划偏差.328m；Table VI原型w10 Transfer TPR1.00/FPR.03、白盒.67/.18；Table VII迁移错配0/10、匹配8/10/7/10、ensemble7/10；视觉-only对Apollo LiDAR-相机融合无效；BEV开环/物理低速~5mph重拍有限场景光照/roadside20%/距离误差敏感(.1m~90%/.5m~30%/1m=0)/原型仅报警无响应策略；非CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD；vision-perception security/robustness watchlist；未实测。
- 新增 WorldOcc：arXiv 2611.36881v1（2026-11-27，cs.AI，无comments/journal ref，HTML 28编号表/13图，PDF未下载；paper CC BY 4.0；哈工大/中关村实验室/北航；7作者；paper-only无repo/代码/权重/数据，HTML称Code is prepared for release/Code will be released无链接，GitHub精确标题检索0，snapshot4文件）；无学习世界模型实时语义占用闭环仿真器+WorldOcc-Bench：政策-场景解耦；误差有界刚体算子Ego Warp-Recenter/Actor Erase-Print（同时刻记录参考重建占用/重驱动actor；GPU-resident~1270FPS RTX4090）；ego iLQR 20Hz自行车、actor IDM unicycle；可插拔actor策略网络PPO RL 91K参数/1×RTX4090/0.93M steps、BC 78K/300 episodes；WorldOcc-Bench经冻结I2-tokenizer桥接OccWorld/Ego-MLP/Go-Straight/BEV-Planner+/++/DiffusionDrive/ResWorld/SSR/WorldEngine；Occ3D-nuScenes 150 scenes/6,019 frames/2Hz Avg IoU/mIoU75.6/74.1@1270FPS（16s74.5/73.9）vs I2-World49.80/39.73@37FPS、DOME36.36/27.10@6.5FPS、OccWorld26.63/17.14@18FPS、DynamicCity30.0/21.6；Occ3D-Waymo 2Hz95.44/95.29、10Hz92.84/91.65 vs I2-World zero-shot52.36/36.38、60.97/43.73；WorldOcc-Bench overall GT .807、WorldEngine RLFT .281/BC .263、BEV-Planner++ .248、DiffusionDrive .242、OccWorld .189(L2.63m/coll3.18%)、Ego-MLP .183、ResWorld .034；RLFT n=2 .309最佳 vs IL .273；CARLA-SC 16f mean IoU.983±.005/mIoU.943±.018 vs recorded.988/.958；nuPlan-Occ mini1s .9015/.6697/Lane.8689→20s .8805/.6248/.8307；局限：occupancy-only无传感器渲染/感知、GT occupancy输入警告、不建模感知误差/传感不确定性、转移界不保证反事实/累积漂移、天气不在模态、1270FPS仅算子、代码未发布；非CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD；occupancy environment/benchmark watchlist；未实测。
- 新增 SIGMO：arXiv 2611.14414v1（2026-11-10，cs.RO，comments Submitted to IEEE，无journal ref，HTML 4编号表/6图，PDF未下载；paper CC BY-NC-ND 4.0 非商用/禁衍生；Honda Research Institute USA/UIUC；8作者；paper-only无repo/代码/权重/数据，摘要仅外部仿真/硬件视频链接，GitHub精确标题检索0，snapshot4文件）；交互感知运动规划：Polygate多项式sigmoid让行评分（TTC μ3.0/τ.5+、Σa μ0/τ1.0−、closing speed ratio μ0/τ1.0−、path π μ0/τ3.0+、body-radius proximity μ4.0/τ.5+；权重w_Σa .30/w_speed .40/w_TTC .80/w_I .20/w_path .10/w_base .90/Pbar .30）+ 集成MPPI滚动时域规划器作风险乘子/门控（任意/恒定轨迹预测；名义代价横向目标/横向速度阻尼/速度偏差/控制量/jerk/转向率/车道保持/边界违背/终端目标；MPPI2000采样/2iters/10步）；窄通道4类行人+隐藏cooperativeness与密集汇入Monte Carlo N=100：窄通道 SIGMO Succ73%/Coll25%/T.O2%/Min-d.36m/t_comp70.6s/Stall13.7s vs MPPI69/26/5/.37/71.8/18.1、Oracle-yield70/30/0/.36/69.0/11.3、Oracle-traj93/7/0/.57/66.5/8.2；汇入 SIGMO38%/2%/60%/.62/21.6 vs MPPI26/2/72/.82/23.1、Oracle-yield49/1/50/.51/20.3、Oracle-traj69/6/25/.26/19.0；窄通道+4%成功/stall −24.3%、汇入+12%成功/timeout转成功/min-d −.2m；MetaDrive150场景 SIGMO Succ92.7%/Coll7.3%/OOR0.0%/T.O0.0% vs IANN-MPPI89.3/10.7/0/0（3.4%碰撞转成功）；F1Tenth 1/10室内实机15Hz（Asus NUC15 Pro Intel ARC/NPU+Hokuyo 10LX LiDAR；MPPI汇入失败 vs SIGMO成功）；局限：交通交互模型简单、MPPI无硬碰撞约束/无形式安全保证、仿真场景有限、实机仅1/10室内无全尺寸/道路、CC BY-NC-ND 4.0 非商用/禁衍生、Submitted to IEEE无录用/journal ref、无代码/权重/数据；非CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD；interaction-aware planning/safety watchlist；未实测。
- 下一轮第一件事是 P0（LEAD expert；obstacle=left 用 `InvadingTurn`，obstacle=right 用 `ConstructionObstacle`），不是训练。
- 如果 P0 不通过，先修场景语义，再考虑 CaRL/学生模型。
