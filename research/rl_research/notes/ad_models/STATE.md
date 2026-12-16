# AD 模型 / 框架调研线 — STATE

更新：2026-12-16  
负责人：AD 模型/CARLA 环境调研子线  
工作目录：`/home/husky/IdeaProjects/ivfc2026/research/rl_research`

## 0. 边界（必须遵守）

- 不修改主 agent、主训练、官方 SDK、评测/评分代码。
- 不删除现有数据；不覆盖 `00_INDEX.md`（由协调方合并）。
- 不动 PID 590025；本机当前没有该 PID（`ps -p 590025` 为空）。
- GPU/CARLA 测试必须先确认空闲并与主训练串行；默认只做文献/代码/兼容性调研。
- 本机 GPU 是 RTX 5070 Laptop **8GB**，不是工作站 3090 24GB；本机 `nvidia-smi` 仅用于环境记录，**未跑任何模型/CARLA**。
- 不伪造结果；未跑的实验标“未实测”。

## 1. 本轮开始时的状态

- `notes/ad_models/`、`repos/ad_models/`、`papers/ad_models/`、`experiments/ad_models/` 已由协调方建好。
- 但 `STATE.md` / `SUMMARY.md` **尚不存在**（上一轮只建目录，未落盘）。本轮先补齐这两份基线文档；此前调研内容来自本次会话的 README/论文/仓库核验。
- 已存在的 PCLA S5 记录：`Open_Docker/tools/review_videos/pcla_s5_pilot/README.md`（TFv4-LAV 与 NEAT 均在施工区前停住，S5 未通过）。

## 2. 已完成

### Round 1（survey 骨架）

- 建立 `notes/ad_models/`、`repos/ad_models/`、`papers/ad_models/`、`experiments/ad_models/`、`licenses/ad_models/`。
- 读取 README/00_INDEX、fixed-rig-v1 传感器契约、AutoMoT agent 输入输出、PCLA S5 记录。
- 收集并核对 20+ 仓库的 README、license、CARLA 版本、传感器、动作、权重、数据。
- 浅克隆并记录：Roach、gym-carla、SparseDrive、Hydra-MDP、VAD、InterFuser；CaRL 部分 clone（仅 README/LICENSE，`CARLA/` blob 未拉全）。
- 失败/未完成：carla_garage、SimLingo、LEAD、ORION 全量 clone（网络/代理问题）；改为 README/raw/jsDelivr 读取。

### Round 2（本轮新增）

- **新增 CaRL**（CoRL 2025，`autonomousvision/CaRL`）：
  - CARLA 0.9.15 + Leaderboard 2.0；Civil-M license（MIT + 民用条款）。
  - 代码级检查：`EvalAgent.sensors()` 返回空列表；模型输入是 15ch 192×192 特权 BEV + 8 维 measurements；动作 2 维 `[steer, accel]`，`accel` 转 throttle/brake；训练 10Hz、评测 20Hz；`Track.MAP`。
  - 权重：Python 2 seeds + C++ 1 seed；longest6v2 DS 73（v1.1），PDM-Lite DS 73 / RC 100 对照；Think2Drive 复现 DS 7、Roach DS 22、PlanT DS 62。
  - 结论：**只适合教师/特权专家**，不能直接部署到 fixed-rig；是 S5 的第二条真正不同路线（第一条是 LEAD expert）。
- **补齐 SUMMARY/STATE**，并新增逐模型/环境/兼容性笔记。
- **代码级兼容性检查**（只读）：
  - InterFuser：3 相机 + LiDAR，CARLA 0.9.10.1，`carla.VehicleControl`，10 waypoints + PID。
  - CaRL：无 sensor、`CarlaDataProvider`/`srunner`/`leaderboard` 依赖，0.9.15；0.9.16 需移植验证。
  - Roach：CARLA 0.9.10.1，CC-BY-NC，gym wrapper。
  - gym-carla：CARLA 0.9.6，MIT，旧 gym API。
  - SparseDrive/VAD：nuScenes 为主，无 CARLA 闭环（VAD 有 Bench2Drive 变体）。
  - Hydra-MDP：仓库仅占位，无代码/权重。
- 记录 commit / license：见 `repos/ad_models/REPOS.md`、`licenses/ad_models/LICENSE_LOG.md`。
- **CPU-only shape smoke 通过**：`experiments/ad_models/test_simlingo_adapter_shapes.py`
  - 1600×900 → 中心裁剪/resize 1024×512；
  - route (20,2) → target point；
  - 11 waypoints @0.5s → 6×2 @0.5s；
  - speed clamp。
  - 结果：`OK`，形状/有限值/单调性检查通过；**仅验证 adapter 设计，不是模型/闭环结果**，未用 GPU/CARLA。

### Round 3（本轮新增：ORION / SimLingo 实际 agent 代码检查）

- 读取 `STATE.md` / `SUMMARY.md` 后，针对上一轮 P1 的 ORION/SimLingo 兼容性做源码级检查；未重复 survey。
- **ORION**（`team_code/orion_b2d_agent.py`）：
  - 实际 6 相机：1600×900；front FOV70，front-left/right ±55° FOV70，back FOV110，back-left/right ±110° FOV70；
  - 与 fixed-rig 对比：侧/后视位置和 yaw **高度接近**（如 front-left 0.27/-0.55/-55° vs fixed 0.130/-0.495/-55.16°），前/后 FOV 略大；
  - 硬编码 `lidar2img`/`lidar2cam`/`lidar2ego`，接 fixed-rig 必须替换为 fixed-rig 标定；
  - `IS_BENCH2DRIVE` 时增加 `bev` 伪相机（512×512 FOV50 top-down），但 `tick()` 无条件访问 `input_data['bev']`，fixed-rig 需补伪相机或 patch；
  - 输出 `ego_fut_preds` 6×2 → PID；JPEG quality 20 重编码；`speed>5` 时 throttle 置 0；
  - 依赖 mmcv/mmdet3d/Bench2DriveZoo；FP16 ~17GB；
  - **结论：适配成本比之前估计下调；S7 可优先做 FP16 单帧 smoke。**
- **SimLingo**（`team_code/agent_simlingo.py` / `simlingo_utils.py`）：
  - 仅前视 1024×512 FOV110，安装 x=-1.5/z=2.0；`image_history_length=1`；
  - 硬编码 `get_camera_intrinsics(W,H,110)` 与 `get_camera_extrinsics()`（平移 [-1.5,0,2.0]）；fixed-rig FOV64.56/安装不同，**不能只 resize**；
  - 预处理：JPEG 重编码 → 裁掉底部约 30%（`4.8/16`）→ InternVL2 `dynamic_preprocess(448,max_num=2)`；
  - 输出：`pred_route` 约 20×2 + `pred_speed_wps`（pred_len=11）+ language；`control_pid` 用 route 算 steer、speed wps 算 desired speed；
  - **结论：适配成本比之前估计上调；不是“11 waypoints + resize”。**
- 上一轮 CPU shape smoke 仍只验证通用 11→6×2，**不代表 SimLingo 实际输出契约**；本轮已新增 **20 route + 11 speed wps → 6×2** 的纯 numpy contract 测试并通过（`test_simlingo_actual_contract.py`），仍非模型/闭环结果。**第 49 轮修正：实际 speed wps 是 10×2，不是 11×2。**
- 本轮未跑 GPU/CARLA/模型；只读源码。

### Round 4（本轮新增：MindDrive 代码级检查）

- 读取 `STATE.md` / `SUMMARY.md` 后，选 watchlist 中的 **MindDrive**（ORION 后续，ECCV 2026）做代码级检查；未重复 CaRL/ORION/SimLingo。
- 仓库：`xiaomi-mlab/MindDrive`，commit `1a4085da`，Apache-2.0；CARLA 0.9.15 + Bench2Drive；数据 CC-BY-NC-ND。
- 模型：Qwen2-0.5B / Qwen2.5-3B；VLA + online RL（PPO），LLM 双 LoRA（Decision Expert / Action Expert）；权重 HF `poleyzdk/Minddrive`。
- 性能（B2D README）：0.5B DS 78.04 / SR 55.09%；3B DS 80.59 / SR 58.26%；ORION-7B 77.74 / 54.62%。
- 源码事实（`team_code/minddrive_b2d_agent.py`）：
  - 6 相机 1600×900（front 70°，侧/后 70/110°）+ IMU/GNSS/speed；`bev` 伪相机（B2D）；与 ORION 骨架高度同源；
  - 硬编码 `lidar2img`/`lidar2cam`/`lidar2ego`；接 fixed-rig 必须替换；
  - `tick()` 无条件访问 `input_data['bev']`；fixed-rig 需补/patch；
  - 输出 `ego_fut_preds` 6×2 + `pw_ego_fut_pred` path；PID（aim_dist=3.5m，throttle≤0.75，`speed>5` throttle=0）；
  - 依赖 mmcv/Bench2DriveZoo/leaderboard；`self.model.cuda()`；`final_dim=(320,640)`；`future_frames=6`。
- 结论：**MindDrive 3B 是 S7 新首选候选**（比 ORION 7B 更小、分数更高）；但 2026 新模型，权重/推理/延迟需实测；适配工作量与 ORION 相近。
- 本轮未跑 GPU/CARLA/模型；只读源码。

### Round 5（本轮新增：ScenarioRunner / S5 场景语义代码检查）

- 读取 `STATE.md` / `SUMMARY.md` 后，针对 S5 的核心 blocker 做环境级检查；未重复模型资料。
- 拉取并检查：
  - 官方 `carla-simulator/scenario_runner` v0.9.16（本地 `repos/ad_models/scenario_runner_0916/`，commit `94ff3b8a`）；
  - `carla_garage` `scenario_runner_autopilot`（本地 `repos/ad_models/carla_garage/`，commit `48e6a6d`）；
  - LEAD `3rd_party/leaderboard/expert/scenario_runner`（只读源码）。
- 关键结论：
  1. 官方 v0.9.16 的 `ConstructionObstacle` 在 `srunner/scenarios/construction_crash_vehicle.py`，但**不会 append `CarlaDataProvider.active_scenarios`**；官方 `CarlaDataProvider` 也没有 `ActiveScenario` / `get_current_scenario_memory()`。
  2. LEAD 的修改版有 `ActiveScenario` 类和 `CarlaDataProvider.active_scenarios`；`ConstructionObstacle._initialize_actors()` 会 append `ActiveScenario(..., extra_meta={first_actor,last_actor,direction,changed_route,...})`。
  3. LEAD expert 的 `path_planning.py` 只在 `active_scenarios` 非空且类型匹配时进入施工区绕行；`get_current_scenario_memory()` 返回队首 `.meta`。
  4. carla_garage 的修改版 append 的是 **tuple**，不是 `ActiveScenario`；PDM-Lite 用 tuple，LEAD 用对象，**不能混用**。
- S5 最小配方：
  - 用 LEAD `3rd_party/leaderboard/expert/scenario_runner` + route XML `<scenario type="ConstructionObstacle">`；
  - `distance` 设为 `work_start_s - trigger_s`，`direction` 按 S5 封闭侧；
  - 手动 props fallback 必须构造 LEAD `ActiveScenario` 并 append，完成后 `clean_current_active_scenario()`。
- 详见 `S5_SCENARIO_HARNESS.md`。
- 本轮未跑 CARLA/GPU；只读源码。

### Round 6（本轮新增：PlanT 代码级检查）

- 读取 `STATE.md` / `SUMMARY.md` 后，补查 watchlist 中的 **PlanT**（CoRL 2022）是否可作为 S5 教师；未重复已有模型。
- 仓库：`autonomousvision/plant`，MIT；CARLA **0.9.10**；预训练权重 `download.sh`。
- 源码事实（`carla_agent_files/PlanT_agent.py` / `data_agent_boxes.py`）：
  - 输入是 **object-level token**：`data_car` 只保留 `class == 'Car'`，加 `data_route` route segment；
  - 每个车辆 token：`[type=1, dx, dy, yaw_deg, speed_kmh, extent_z, extent_y]`；
  - 输出 waypoint → PID，不是 6×2 轨迹；
  - **没有 cone/construction/static obstacle token**，所以 S5 施工区不会进入输入。
- 结论：**PlanT 不能做 S5 教师**；可作为非 S5 的轻量/可解释 object-level planner 对照。若未来要用，必须给 tokenization 增加 static obstacle 类别并重训。
- 额外核实：官方 `carla-simulator/leaderboard` 当前默认分支是 **ue58-dev**（`8ee0dcb`，UE5 重构，使用 `SimulationData`），**不是 0.9.16**；CaRL 依赖其自带 `CARLA/original_leaderboard`（0.9.15）。所以 CaRL 0.9.16 移植不能假设当前 leaderboard master 可用。
- 详见 `PLANT_NOTE.md` / `COMPAT_CHECKS.md`。
- 本轮未跑 CARLA/GPU；只读源码。

### Round 7（本轮新增：PDM-Lite 消费 `active_scenarios` 的代码检查）

- 读取 `STATE.md` / `SUMMARY.md` 后，补查 PDM-Lite 如何消费 `CarlaDataProvider.active_scenarios`，确认 S5 sanity check 的版本要求。
- 源码：`carla_garage/team_code/autopilot.py`（`leaderboard_2`，commit `48e6a6d`）。
- 事实：
  - `_manage_route_obstacle_scenarios()` 遍历 `for (_, scenario_data) in CarlaDataProvider.active_scenarios`；
  - `scenario_type, scenario_data = active_scenarios[0]`；
  - `ConstructionObstacle` 分支取 `first_actor, last_actor, direction = scenario_data[:3]`，调用 `shift_route_around_actors()`，处理后 `active_scenarios = active_scenarios[1:]`；
  - 因此 PDM-Lite 需要 **carla_garage tuple**，不是 LEAD 的 `ActiveScenario` 对象。
- 结论：PDM-Lite 的 S5 sanity check 必须用 carla_garage `scenario_runner_autopilot`；不要用 LEAD 修改版，也不要手动摆 props 而不注册 tuple。
- 本轮未跑 CARLA/GPU；只读源码。

### Round 8（本轮新增：传感器契约核对）

- 读取 `STATE.md` / `SUMMARY.md` 后，补做 **Leaderboard 2.0 传感器预算 vs IVFC fixed-rig vs 各模型** 的核对；未重复单模型代码检查。
- 关键事实：
  - Leaderboard 2.0 SENSORS 预算是 0–8 RGB、0–2 LiDAR、0–4 radar、0–1 GNSS/IMU/speed；**没有统一 rig**，每个 agent 自己声明；
  - fixed-rig-v1 是 6 相机 1600×900（FOV≈64.5/89.3）、1 LiDAR 70m、**5 radar**、GNSS/IMU/speed；5 radar 超出 LB2 的 0–4 预算，是 IVFC 自定义；
  - ORION/MindDrive：6 相机 1600×900（FOV70/110）、无 LiDAR/radar、`bev` 伪相机；
  - TFv6：6 相机 384² FOV60 + 2 LiDAR + 4 radar；
  - SimLingo：1 前视 1024×512 FOV110，无 LiDAR/radar。
- 结论：**“Bench2Drive 兼容”≠“fixed-rig 兼容”**；ORION/MindDrive 相机布局接近但标定/FOV/`bev` 需改；TFv6 需 2L→1L、4R→5 选 4；SimLingo 单前视 FOV 差异大。
- 详见 `SENSOR_CONTRACTS.md`。
- 本轮未跑 CARLA/GPU；只读文档/源码。

### Round 9（本轮新增：S5 实际 runtime_route 检查）

- 读取 `STATE.md` / `SUMMARY.md` 后，检查现有 S5 运行产物，确认实际场景类型与 expert 触发条件的差距。
- 来源（只读）：
  - `autopilot_collect/runs/high-quality-s2-expand/038_S5-0004/0001-S5-0004/evaluation/case/runtime_route.xml`
  - 同目录 S5-0003/0006/0007/0017/0020/0023。
- 事实：
  - S5 runtime 场景类型是 **`S5BatchTemporaryLaneShift`**，不是 `ConstructionObstacle`；
  - 场景自带大量 `other_actor`（`static.prop.streetbarrier` / `trafficcone01`）和参数：
    - `work_start_s_m=67.71358986210964`（部分 case 68.669645）
    - `work_end_s_m=122.71358986210964`
    - `return_end_s_m=162.71358986210964`
    - `barrier_lateral_m=-0.3`（其他 case -0.7 / +0.5）
    - `temporary_shift_direction=right`
    - `temporary_lane_center_offset_m=1.2`、`transition_length_m=40`、`cone_spacing_m=4`
  - `S5BatchTemporaryLaneShift` 类不在公开 repo（在环境镜像里）；未找到它 append `CarlaDataProvider.active_scenarios` 的代码。
- 结论：**直接拿 S5 runtime XML 跑 LEAD/PDM-Lite 不会触发场景分支**。第 9 轮当时以为它们只认 `ConstructionObstacle`；**第 20 轮修正**：LEAD/PDM-Lite 也原生支持 `InvadingTurn`，但 `InvadingTurn` 固定右移，只适用于 obstacle=left。必须做 scenario type bridge：
  - obstacle=left：运行时构造 name=`InvadingTurn` 的 `ActiveScenario`，memory 含 `first_cone`/`last_cone`/`offset`/`obstacles`；
  - obstacle=right：构造 name=`ConstructionObstacle` 的 `ActiveScenario`，memory 含 `first_actor`/`last_actor`/`direction="right"`；
  - PDM-Lite：obstacle=left 可复用 cone sidecar + `shift_route_for_invading_turn()`；obstacle=right 用 tuple/自定义左移。
- 详见 `S5_RUNTIME_ROUTE_BRIDGE.md`。
- 本轮未跑 CARLA/GPU；只读现有运行产物。

### Round 10（本轮新增：`shift_route_around_actors` 语义检查）

- 读取 `STATE.md` / `SUMMARY.md` 后，补查 LEAD / PDM-Lite 的路由绕行函数，确认 S5 bridge 的 actor 顺序和方向语义。
- 源码：
  - LEAD `src/lead/expert/driving/privileged_route_planner.py`；
  - carla_garage `team_code/privileged_route_planner.py`。
- 事实：
  - `shift_route_around_actors(first_actor, last_actor, obstacle_direction, ...)`：
    - `shift_start = first_idx - (first_actor.extent.x + transition_length + extra_before)`
    - `shift_end = last_idx + (last_actor.extent.x + transition_length + extra_after)`
    - `obstacle_direction == "right"` → `shift_to_left_lane=True`，即“障碍在右，ego 左移”；
  - `first_actor`/`last_actor` 顺序反了会导致 shift 区间为空/错误。
  - S5 的 `temporary_shift_direction` 是 ego 临时车道方向，不是 `obstacle_direction`；不能盲传。
  - 应按实际 barrier/cone 相对 route 切线的横向符号计算 obstacle side；S5-0004 的 `barrier_lateral_m=-0.3` 与按 route 切线算出的 +0.33 说明不能靠 manifest 符号猜。
- 结论：S5 bridge 里要按 route 最近点计算 `first_actor`/`last_actor` 和 lateral sign，再传 `obstacle_direction`；不要直接传 `temporary_shift_direction`。
- 详见 `S5_RUNTIME_ROUTE_BRIDGE.md`。
- 本轮未跑 CARLA/GPU；只读源码。

### Round 11（本轮新增：`ConstructionObstacle` actor 顺序/extent 检查）

- 读取 `STATE.md` / `SUMMARY.md` 后，补查官方/LEAD `ConstructionObstacle` 的 actor 顺序，避免 S5 bridge 选错 first/last actor。
- 事实：
  - `_create_construction_setup()` 先加 `warning_sign`（index 0）、`debris`（index 1），再加 cones（index 2..N）；
  - LEAD 注册用 `traffic_warning = self.other_actors[1]`（按顺序其实是 debris）、`last_cone = self.other_actors[-2]`；
  - `shift_route_around_actors()` 用 `first_actor/last_actor.bounding_box.extent.x` 扩展 shift 起止范围。
- 结论：S5 bridge 应优先选“上游第一个 cone / 下游最后一个 cone”，不要直接拿大 barrier；否则 extent 会让 shift 过早/过晚。
- 详见 `S5_RUNTIME_ROUTE_BRIDGE.md` 的 4b 节。
- 本轮未跑 CARLA/GPU；只读源码。

### Round 12（本轮新增：S5 bridge 离线计算）

- 读取 `STATE.md` / `SUMMARY.md` 后，编写并运行 **CPU-only** `experiments/ad_models/plan_s5_bridge.py`，对现有 S5 runtime_route 解析出 first/last gate、obstacle side、LEAD/PDM-Lite 注册参数。
- 结果（7 条 S5）：
  - S5-0003/0017/0004/0006/0020：obstacle=left → ego 右移；barrier lateral -0.7/-0.295/-0.30；
  - S5-0007/0023：obstacle=right → ego 左移；barrier lateral +0.504/+0.500；
  - first gate arc 29–49m，last gate 76–115m；first 都在 work_start 前，last 都在 work_start 后但早于 work_end（gate 只覆盖锥桶段，shift 靠 transition_length 延伸）。
- 结论：**obstacle side 不能写死**，必须逐 case 按 route 切线计算；first/last gate 可作为 bridge 的 first_actor/last_actor，不要用 work_end 当 last。
- 脚本 `plan_s5_bridge.py` 可复用；未跑 CARLA/GPU。

### Round 13（本轮新增：ScenarioRunner route XML schema）

- 读取 `STATE.md` / `SUMMARY.md` 后，补查官方 `RouteParser` / `ConstructionObstacle` 的 XML schema，用于 S5 bridge 方案 B。
- 事实：
  - 顶层 `<routes><route id town>`；`<waypoints><position x y z/>`；`<scenarios><scenario name type>`；
  - `trigger_point` 有 `x/y/z/yaw`；其他子元素进入 `other_parameters[tag]=attrib`；
  - `ConstructionObstacle` 的 `get_value_parameter()` 读 `other_parameters[name]['value']`，所以必须写 `<distance value=.../>`、`<speed value=.../>`、`<direction value=right|left/>`；
  - `RouteParser.is_scenario_at_route()` 会过滤离 route 太远的 trigger。
- 结论：方案 B 的合法 XML 模板已确认；trigger 必须从 dense route 的 `work_start_s - distance` 取，`direction` 是障碍侧（不是 `temporary_shift_direction`）。
- 详见 `S5_ROUTE_XML_SCHEMA.md`。
- 本轮未跑 CARLA/GPU；只读源码/XML。

### Round 14（本轮新增：TFv6 / PCLA 本地代码检查）

- 读取 `STATE.md` / `SUMMARY.md` 后，检查本地 `PCLA/pcla_agents/transfuserv6` 与 `PCLA/pcla_bridge/samples/sensor_packs/tfv6_*`；未重复 LEAD/TFv6 的 README 层面。
- 事实：
  - 6 相机 384² FOV60，位置 z=2.25；2 LiDAR（yaw -90/-270）；4 radar（±2.6, z0.6）；
  - 输出 `pred_future_waypoints` **8 个 @4Hz（2s）**、`pred_route` 10 个、`pred_target_speed_scalar`；
  - 默认控制：`steer_modality="route"`、`throttle/brake="target_speed"`；
  - 权重：`open_loop_inference.py` 从 `model_path` 加载 `*.pth`，本地没有 checkpoint。
- 结论：TFv6 适配 fixed-rig 需 resize/FOV、2L→1L、4R→5 选 4、输出重采样；**高改造**，适合强基线，不是 S5 教师/最快 S7。
- 详见 `TFV6_PCLA_COMPAT.md`。
- 本轮未跑 CARLA/GPU；只读源码。

### Round 15（本轮新增：PlanT 2.0 本地代码检查）

- 读取 `STATE.md` / `SUMMARY.md` 后，检查 PCLA 本地 `pcla_agents/plant2`（PlanT 2.0）。
- 事实：
  - `carla_garage/data.py::parse_bounding_boxes()` 只保留 `traffic_light/stop_sign/car/walker`，显式忽略 static/extra bbox；
  - `plant2/model.py` 可选 `input_bev`（resnet18 BEV token），但默认配置需确认；
  - 输出 `pred_wp`/`pred_path`/`pred_target_speed`，控制走 `control_pid`。
- 结论：**PlanT 2.0 仍不是 S5 教师**；静态施工物不在 object tokens。要用需增加 static/construction 类并重训，或确认 `input_bev` 训练时见过 cone/barrier。
- 详见 `PLANT_NOTE.md` 4b。
- 本轮未跑 CARLA/GPU；只读源码。

### Round 16（本轮新增：ThinkTwice / PCLA `tt` 代码检查）

- 读取 `STATE.md` / `SUMMARY.md` 后，检查 PCLA `pcla_agents/tt`；确认它是 **ThinkTwice**，不是 Think2Drive。
- 事实：
  - 4× RGB 1600×900 FOV150 + LiDAR + IMU/GNSS/speed；31 帧 sensor queue；
  - `pred_len=4`，输出 4 个未来 waypoint/action；`process_action`/`control_pid` → steer/throttle/brake；
  - PCLA README：515MB checkpoint strict load（1344 tensors，0 missing/unexpected），未做 live closed-loop；
  - B2D DS 52.84 / SR 27.73。
- 结论：**不作为 S7 首选/S5 教师**；4V/FOV150/31 帧与 fixed-rig 差异大，改造成本高、收益低；只保留为 BEV 多帧 decoder 对照。
- 详见 `THINKTWICE_PCLA.md`。
- 本轮未跑 CARLA/GPU；只读源码。

### Round 17（本轮新增：PCLA 预训练权重清单）

- 读取 `STATE.md` / `SUMMARY.md` 后，检查 `PCLA/pcla_functions/download_weights.py` 和 HF dataset `MasoudJTehrani/PCLA` 的文件列表；未下载权重。
- 事实：
  - 下载脚本把 agent 映射到 `pcla_agents/<folder>_pretrained`；
  - HF 顶层有 carl/interfuser/lav/lmdrive/minddrive/neat/orion/plant/plant2/simlingo/tfv3/4/5/6/tt/wor 等目录；
  - 具体包括 `orion_pretrained/Orion.pth`、`minddrive_pretrained`（Qwen2.5-3B/0.5B）、`simlingo_pretrained/checkpoints/epoch=013.ckpt/pytorch_model.pt`、`transfuserv6_pretrained/4cameras_resnet34`、`tt_pretrained/thinktwice.pth`、`carl_pretrained`；
  - 文件列表不含大小，下载前需确认磁盘/带宽。
- 结论：PCLA 权重来源明确；S7 候选可直接按需下载，但本轮不下载、不加载。
- 详见 `PCLA_WEIGHTS_INVENTORY.md`。
- 本轮未跑 CARLA/GPU；未下载权重。

### Round 18（本轮新增：PCLA ORION/MindDrive 0.9.16 端口检查）

- 读取 `STATE.md` / `SUMMARY.md` 后，检查 PCLA 本地 `pcla_agents/{orion,minddrive}`，确认 0.9.16 适配补丁。
- 事实：
  - `orion_agent.py` / `minddrive_agent.py` 已把 `bev` 伪相机改为可选（`if 'bev' in input_data`），fixed-rig 不会 KeyError；
  - MindDrive 新增 `_gnss_guard`，修正 **CARLA 0.9.16 GNSS latitude 符号翻转**，避免 ego 镜像/target point 错误；
  - PCLA configs 指向 `pcla_agents/orion_pretrained` / `minddrive_pretrained`；
  - 仍需替换 `lidar2img/lidar2cam` 为 fixed-rig 标定、6 相机尺寸对齐。
- 结论：**优先用 PCLA 端口**，不要直接用 upstream `team_code` 跑 0.9.16；`bev` KeyError 和 GNSS 符号问题已解决，剩余是标定/微调。
- 详见 `PCLA_0916_PORTS.md`。
- 本轮未跑 CARLA/GPU；未下载权重。

### Round 19（本轮新增：PCLA agents.json / 变体清单）

- 读取 `STATE.md` / `SUMMARY.md` 后，核对 `PCLA/agents.json` 与 sensor packs，确认 S7 smoke 的 agent key/config/pack。
- 事实：
  - `orion_base` → `orion_pretrained/Orion.pth`，6 相机 + IMU/GPS/SPEED；
  - `minddrive_05b` / `minddrive_3b` → `minddrive_pretrained/minddrive_rltrain.pth` / `minddrive_3b_rltrain.pth`，共用 ORION/MindDrive pack；
  - `simlingo_simlingo` → `simlingo_pretrained/checkpoints/epoch=013.ckpt/pytorch_model.pt`，单前视 pack；
  - `tfv6_4cameras`/`tfv6_resnet`/`tfv6_regnet`/`tfv6_noradar`/`tfv6_visiononly`/`tfv6_notown13` → 对应 `transfuserv6_pretrained/*`，共用 6V+2L+4R pack。
- 结论：S7 smoke 直接按 `minddrive_3b`、`orion_base`、`simlingo_simlingo`、`tfv6_4cameras` 选；sensor pack 是 PCLA 原生 rig，不是 fixed-rig，仍需重映射。
- 详见 `PCLA_AGENT_REGISTRY.md`。
- 本轮未跑 CARLA/GPU；未下载权重。

### Round 20（本轮新增：DriveTransformer 检查 + PDM-Lite S5 路径 + `InvadingTurn` 方向修正）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **DriveTransformer**（ICLR 2025）代码级检查；同时核对项目内已有 PDM-Lite S5 采集实现，避免重复造 bridge。
- DriveTransformer 事实：
  - 6 相机 1600×900（front/left/right/back-left/right FOV70，back FOV110）+ IMU/GPS/SPEED；B2D 时追加 `bev` 512×512 伪相机；无 LiDAR/radar 传感器；`tick()` 无条件读 `input_data['bev']`，fixed-rig 需 patch；
  - 硬编码 `lidar2img/lidar2cam/lidar2ego`；`final_dim=(384,1056)`；
  - 输出 `ego_fut_preds_fix_time` 30×2 @0.1s + `ego_fut_preds_fix_dist` 20 点 @1m；`selected_mode=0`；`DecouplePIDController` → `VehicleControl`；
  - CARLA 0.9.15；B2D DS 63.46 / SR 35.01 / latency 211.7ms；权重 Google Drive/Baidu，无 PCLA 端口。
  - 结论：**不是 S5 教师，也不是 S7 首选**；只保留为任务并行/streaming query 架构对照。
- 项目内 PDM-Lite S5 路径事实：
  - `Open_Docker/sdk/examples/pdm_cone_bridge.py` 读 CARLA 锥桶/护栏，写 `/output/pdm_cones.json`；
  - `review_code/official_host_pattern/pdm_lite_backend.py` 用 `_ConeStub` + `shift_route_for_invading_turn(first,last,SHIFT)` 一次性平移，日志已有 `[pdm] cone shift applied shift=2.00`；
  - 该路径**不走** `active_scenarios` / `ConstructionObstacle` tuple，是既有可复用采集实现；
  - 方向注意：`shift_route_for_invading_turn()` 固定右移（`abs(offset)`），只覆盖 obstacle=left（ego 右移）；S5-0007/0023 是 obstacle=right（ego 左移），不能用它，需 `ConstructionObstacle` tuple/自定义左移；
  - `carla_garage` 真实 tuple 是 `(name, [traffic_warning, last_cone, direction, False, 1e9, 1e9, False])`，name 可能是 `ConstructionObstacleTwoWays`；给 S5 做 tuple bridge 时应用实际上游/下游 cone，而非机械复用 `other_actors[1]/[-2]`。
- **关键修正**：LEAD expert 也原生支持 `InvadingTurn`（`expert.py` `_solve_obstacle_scenarios` 第一分支），memory 字段是 `first_cone` / `last_cone` / `offset` / `obstacles`；但 `shift_route_for_invading_turn()` 的横向向量固定指向 ego 右侧，且用 `abs(offset)`，**只能右移**。因此：
  - obstacle=left（ego 右移，多数 S5）→ 注册 name=`InvadingTurn` 的 `ActiveScenario`；
  - obstacle=right（ego 左移，S5-0007/0023）→ 不能用 `InvadingTurn`，改用 `ConstructionObstacle` + `direction="right"`；
  - 项目内 PDM-Lite cone sidecar 路径同样只覆盖 obstacle=left。
- `InvadingTurn` 分支不写 `changed_route`；`ConstructionObstacle` 分支才看 `changed_route`。
- 详见 `DRIVETRANSFORMER_NOTE.md`、`S5_RUNTIME_ROUTE_BRIDGE.md` 4d/4e。
- CPU-only 重新运行 `experiments/ad_models/plan_s5_bridge.py`：7 条 S5 中 5 条 obstacle=left（推荐 InvadingTurn）、2 条 obstacle=right（推荐 ConstructionObstacle）；新增 `recommended_bridge` 等字段。
- 本轮未跑 CARLA/GPU；只读源码 + CPU-only 脚本。

### Round 21（本轮新增：LEAD `ActiveScenario` / `InvadingTurn` 源码核对）

- 读取 `STATE.md` / `SUMMARY.md` 后，继续上一轮“待运行时确认”的 LEAD modified ScenarioRunner 源码；从 `kesai-labs/lead` main 拉取 3 个 raw 文件并保存到 `repos/ad_models/lead_scenario_runner_src/`（只读快照，未跑 CARLA）。
- 已确认：
  - `ActiveScenario` 构造签名：`name, first_actor, last_actor, metadata, changed_route, from_index, to_index, path_clear, scenario_id, trigger_location, meta, extra_meta`；
  - `_initialize_meta_for_scenario_type("InvadingTurn")` 默认只有 `{"id", "obstacles"}`，**必须**用 `extra_meta` 补 `first_cone`/`last_cone`/`offset`；
  - LEAD `InvadingTurn` 实际 append：`first_cone = other_actors[-1]`、`last_cone = other_actors[0]`、`metadata=self._true_offset`、`extra_meta={"obstacles","first_cone","last_cone","offset"}`；
  - `ConstructionObstacle` 实际 append：`first_actor=traffic_warning`（实为 debris）、`last_actor=last_cone`、`metadata=direction`、`extra_meta` 含 `direction`/`changed_route` 等；
  - `get_current_scenario_memory()` 返回 `active_scenarios[0].meta`；`clean_current_active_scenario()` 弹队首并保存 `previous_active_scenario`。
- 官方 v0.9.16 `RouteParser` 支持 `<scenario type="InvadingTurn"><offset value="..."/></scenario>`（`RouteParser` 存 `other_parameters`，`RouteScenario` 按 `type` 动态导入），但官方场景不写 `active_scenarios`。
- 结论：S5 bridge 的 `ActiveScenario` 字段已可精确构造；`InvadingTurn` 仍只适用于 obstacle=left，obstacle=right 用 `ConstructionObstacle`。
- 详见 `LEAD_ACTIVESCENARIO_SOURCE.md`、`S5_SCENARIO_HARNESS.md` 2.2b、`S5_RUNTIME_ROUTE_BRIDGE.md` 4e。
- 本轮未跑 CARLA/GPU；只读源码。

### Round 22（本轮新增：PDM-Lite `active_scenarios` tuple 路径核对）

- 读取 `STATE.md` / `SUMMARY.md` 后，检查 carla_garage `scenario_runner_autopilot` 与 PCLA/carla_garage `autopilot.py`，确认 PDM-Lite 的两种 tuple 消费路径。
- 事实：
  - `InvadingTurn` tuple：`("InvadingTurn", [first_cone, last_cone, offset])`；PDM-Lite 取 `first_cone,last_cone,offset`，调用 `shift_route_for_invading_turn()`，处理后弹出队首；
  - `ConstructionObstacle` tuple：`(scenario_name, [traffic_warning, last_cone, direction, False, 1e9, 1e9, False])`；PDM-Lite 取 `scenario_data[:3]`，调用 `shift_route_around_actors()`；
  - `InvadingTurn` 仍是固定右移（`abs(offset)`），只适用于 obstacle=left；obstacle=right 用 `ConstructionObstacle`；
  - `ConstructionObstacleTwoWays` 走 7 元素 tuple，会检查 `changed_route` 并处理借对向车道；
  - 项目内既有 cone sidecar + `shift_route_for_invading_turn()` 路径仍可复用，同样只覆盖 obstacle=left。
- 结论：PDM-Lite 的 S5 数据采集有 3 条路径（sidecar / InvadingTurn tuple / ConstructionObstacle tuple）；按 obstacle side 选，不要混用 LEAD `ActiveScenario`。
- 更新 `experiments/ad_models/plan_s5_bridge.py`：新增 `pdm_lite_invading_turn_tuple` / `pdm_lite_invading_turn_applicable`；7 条 S5 中 5 条 left 可用 InvadingTurn tuple，2 条 right 用 ConstructionObstacle tuple。
- 详见 `PDM_LITE_TUPLE_PATHS.md`、`S5_RUNTIME_ROUTE_BRIDGE.md` 4d、`S5_SCENARIO_HARNESS.md` 3。
- 本轮未跑 CARLA/GPU；只读源码。

### Round 23（本轮新增：S5 props 类型 vs LEAD `ConstructionObstacle` 兼容性）

- 读取 `STATE.md` / `SUMMARY.md` 后，解析 7 条 S5 `runtime_route.xml` 的 `other_actor model`，并对照 LEAD `expert_base.py` 的 `distance_to_construction_site`。
- 事实：
  - 7 条 S5 全部是 **`static.prop.trafficcone01` + `static.prop.streetbarrier`**，没有 `static.prop.constructioncone` / `static.prop.trafficwarning`；
  - LEAD `distance_to_construction_site` 只统计 `constructioncone` + `trafficwarning`，对 S5 返回 `inf`；
  - `distance_to_scenario_obstacle = min(...) = inf`；`expert.py` 的 `ConstructionObstacle` 25–50m 减速分支不会触发；`adversarial_actors_ids` 的 one-way 分支也不会触发；
  - `ConstructionObstacle` 的 route shift 仍可用，因为 `_solve_obstacle_scenarios()` 直接用 `first_actor.get_location()` 算距离，不依赖 type_id；
  - `expert_py123d.py` 已把 `streetbarrier`/`trafficcone01` 映射为 `BARRIER`/`TRAFFIC_CONE`，数据记录本身认识 S5 props。
- 结论：obstacle=left 优先 `InvadingTurn`（无此类型依赖）；obstacle=right 用 `ConstructionObstacle` 时，正式采集前需在 teacher harness 里 patch `distance_to_construction_site` 接受 S5 类型，或 spawn 语义 proxy，否则“能绕但不减速”。
- 更新 `plan_s5_bridge.py`：新增 `prop_types`、`construction_type_compatible`、`construction_type_note`；7 条 S5 全部 `compatible=False`。
- 详见 `S5_PROP_TYPE_COMPAT.md`、`S5_RUNTIME_ROUTE_BRIDGE.md` 4e、`experiments/ad_models/README.md` 7b。
- 本轮未跑 CARLA/GPU；只读源码 + CPU-only 脚本。

### Round 24（本轮新增：S5 props 的语义分割/数据标签兼容性）

- 读取 `STATE.md` / `SUMMARY.md` 后，继续追查 S5 props 在 LEAD teacher 数据链路中的类型检查。
- 事实：
  - `common/constants.py` 的 `CONSTRUCTION_MESHES` 只有 `static.prop.constructioncone` + `static.prop.trafficwarning`；
  - `expert_data.py` 用它筛选 `bounding_boxes` 并给语义分割补 `ConeAndTrafficWarning`；S5 的 `trafficcone01`/`streetbarrier` 不在集合，BEV 语义可能缺 cone/barrier 标签；
  - `expert_py123d.py` 的 3D box 映射已包含 `streetbarrier`/`trafficcone01`，所以 3D bbox 标签不受影响；
  - `expert_data.py` 的 bbox size override 也只对官方两种类型生效，S5 类型用默认 extent。
- 结论：S5 teacher 数据如果要用 BEV 语义，需要在 teacher fork 里扩展 `CONSTRUCTION_MESHES` + `distance_to_construction_site` 的类型集；否则“3D 有标签、BEV 语义可能缺标签”。
- 详见 `S5_PROP_TYPE_COMPAT.md` 第 5 节。
- 本轮未跑 CARLA/GPU；只读源码。

### Round 25（本轮新增：DriveAdapter / 不同 FOV 相机标定）

- 读取 `STATE.md` / `SUMMARY.md` 后，检查 watchlist 里的 **DriveAdapter**（ICCV 2023，OpenDriveLab），重点看传感器/输出和 `camera_calibration` 流程。
- 事实：
  - CARLA **0.9.10.1** / Python 3.7 / torch1.12 / mmcv-full1.7；Apache-2.0；
  - 4× RGB 1600×900 **FOV150**（front/left/right/back）+ LiDAR + IMU/GPS/SPEED；topdown 192×192 仅 debug；
  - `pred_len=4`，输出 `pred_wp` + future action；`process_action`（control 分支）+ `control_pid`（trajectory 分支）融合 → `VehicleControl`；
  - 权重 189K/2M frames；非 B2D，无 PCLA 端口；
  - `camera_calibration` 流程：源码 CARLA + checkerboard 估 intrinsic/distortion → undistort；或把 `lens_circle_multiplier=0`、`lens_circle_falloff=5`、`chromatic_aberration_intensity=0` 去畸变。
- 结论：**不是 S5 教师/S7 首选**；旧栈 + 4V FOV150 改造成本高。只保留“不同 FOV 标定/去畸变”和“trajectory+control 双分支”参考。
- 详见 `DRIVEADAPTER_NOTE.md`。
- 本轮未跑 CARLA/GPU；只读源码。

### Round 26（本轮新增：S5 gate actor / 50m 阈值检查）

- 读取 `STATE.md` / `SUMMARY.md` 后，解析 7 条 S5 的 `s5b_gate_upstream/downstream` actors，确认为实际 cone 而非 barrier。
- 事实：
  - 7 条 S5 的 first/last gate **全部是 `static.prop.trafficcone01`**，`first_last_are_cones=True`；
  - first gate arc 29.1–49.7m；LEAD/PDM-Lite 的 `default_max_distance_to_process_scenario` 均为 **50m**；
  - S5-0017 只有 **0.31m** margin，S5-0003 0.88m；其余 10m+；
  - 运行时 `first_cone.get_location().distance(ego)` 与 route arc 可能有差异，S5-0017/0003 需在 CARLA 里打印实际距离确认。
- 结论：gate actor 选择正确（cone，不是大 barrier），不会因 `extent.x` 让 shift 过早/过晚；但 50m 阈值对 S5-0017/0003 很紧，运行时需确认触发。
- 更新 `plan_s5_bridge.py`：新增 `first_model`/`last_model`/`first_last_are_cones`/`first_arc_margin_to_process_m`。
- 详见 `S5_RUNTIME_ROUTE_BRIDGE.md` 4f、`experiments/ad_models/README.md` 7b。
- 本轮未跑 CARLA/GPU；只读源码 + CPU-only 脚本。

### Round 27（本轮新增：fixed-rig vs ORION/MindDrive 相机契约精确核对）

- 读取 `STATE.md` / `SUMMARY.md` 后，用 official fixed-rig JSON（`Open_Docker/sdk/ivfc_mkz_scene0061_rig.json`）对照 ORION/MindDrive 的 `sensors()`，新增 CPU-only 脚本。
- 事实：
  - fixed-rig 6 相机 K 均为 3×3、1600×900；front/side FOV 64.3–65.0°，back 89.3°；
  - 与 ORION/MindDrive 相比：front x **−0.493m**、FOV **−5.44°**；back x **+0.635m**、FOV **−20.66°**；侧后视差 ≤0.14m、yaw ≤1.4°；
  - 所以“侧后视接近”成立，但“前/后视高度接近”不成立；`lidar2img` 不能只替换，zero-shot 会有 front/back 视野损失。
- 更新 `experiments/ad_models/test_fixed_rig_vs_orion_cameras.py`：解析 rig JSON、计算 K/FOV、输出与 ORION 的 dx/dy/dz/dyaw/dfov，并做 6V/1600×900/K-FOV 一致性断言。
- 结论：S7 smoke 必须用 fixed-rig K/T 替换 ORION/MindDrive 硬编码标定；front/back 是重点检查对象；正式微调应使用 fixed-rig 数据。
- 详见 `FIXED_RIG_CAMERA_CONTRACT.md`、`ORION_SIMLINGO_COMPAT.md` 1.3、`SENSOR_CONTRACTS.md`。
- 本轮未跑 CARLA/GPU；只读 JSON + CPU-only 脚本。

### Round 28（本轮新增：fixed-rig `lidar2img` 构建/投影自检）

- 读取 `STATE.md` / `SUMMARY.md` 后，继续用 official rig JSON 构建 6 路 `lidar2img`，并做投影自检。
- 实现：
  - `T_camrig_from_lidar = inv(T_actor_from_cam) @ T_actor_from_lidar`；
  - rig 相机系（+X 光轴/+Y 右/+Z 上）→ OpenCV 相机系（+X 右/+Y 下/+Z 前）的基变换 `B = [[0,1,0],[0,0,-1],[1,0,0]]`；
  - `lidar2img = K @ T_cv_from_lidar[:3,:]`（3×4）。
- 自检结果：
  - 6 路相机沿光轴 10m 都投到 `(cx,cy)=(800,450)`，误差 <1e-3；
  - ego 前方 10m 投到 CAM_FRONT ≈ `(809.3,439.9)`，在图像内；
  - ego 后方 10m 投到 CAM_BACK ≈ `(797.7,467.8)`，在图像内；
  - 侧视相机对 ego 正前/正后点投到图像外，符合视野预期。
- 产物：`experiments/ad_models/build_fixed_rig_lidar2img.py`、`fixed_rig_lidar2img.json`（3×4，若模型要 4×4 需补底行）。
- 结论：fixed-rig `lidar2img` 投影链自洽，可作为 ORION/MindDrive S7 smoke 的标定输入；未跑模型，不代表 preprocessing 完全一致。
- 详见 `FIXED_RIG_CAMERA_CONTRACT.md` 第 3 节。
- 本轮未跑 CARLA/GPU；只读 JSON + CPU-only 脚本。

### Round 29（本轮新增：ORION/MindDrive 兼容的 fixed-rig 4×4 标定字典）

- 读取 `STATE.md` / `SUMMARY.md` 后，确认 ORION/MindDrive agent 的 `self.lidar2img` / `self.lidar2cam` 是 **6 个 4×4 矩阵**，`cam_intrinsic = lidar2img @ inv(lidar2cam)`。
- 实现 `build_orion_fixed_rig_calibration.py`：
  - `fixed_rig_lidar2img.json` 的 3×4 补底行 `[0,0,0,1]` → 4×4；
  - rig `T_cv_from_lidar` 作为 4×4 `lidar2cam`；
  - `cam_intrinsic = lidar2img @ inv(lidar2cam)`，左上 3×3 = fixed-rig K；
  - 输出 `orion_fixed_rig_calibration.json`（6 相机 key + 3 个 4×4）。
- 自检：
  - `cam_intrinsic[:3,:3]` 与 rig K 一致（atol 1e-9）；
  - `lidar2img`/`lidar2cam` 底行 `[0,0,0,1]`；
  - ego 前 10m → CAM_FRONT `(809.29,439.92)`、depth 9.69；ego 后 10m → CAM_BACK `(797.73,467.84)`、depth 8.63。
- 结论：S7 smoke 可直接用该 JSON 替换 ORION/MindDrive 的硬编码标定；但图像 resize/crop、JPEG、`final_dim` 仍需按模型 preprocessing 对齐。
- 详见 `FIXED_RIG_CAMERA_CONTRACT.md` 第 4 节。
- 本轮未跑 CARLA/GPU；只读 JSON + CPU-only 脚本。

### Round 30（本轮新增：ORION/MindDrive 320×640 预处理后的 fixed-rig 标定）

- 读取 `STATE.md` / `SUMMARY.md` 后，检查 ORION/MindDrive 的 `ResizeCropFlipRotImage(training=False)` / `ida_aug_conf`。
- 事实：
  - `H,W=900,1600`；`final_dim=(320,640)`；test-time `resize=max(320/900,640/1600)=0.4`；
  - `resize_dims=(640,360)`，`crop=(0,40,640,360)`，即底部 40px 裁掉；
  - `K` 变成 `fx'=0.4*fx`、`cx'=320`、`cy'=0.4*450-40=140`；
  - front fx'≈506.6；side fx'≈503–509；back fx'≈323.7。
- 新增 `build_orion_preprocessed_calibration.py`：
  - 对 `orion_fixed_rig_calibration.json` 施加同一 `ida_mat`；
  - 输出 `orion_fixed_rig_calibration_320x640.json`；
  - front ego 前 10m → `(323.71,135.97)`，back ego 后 10m → `(319.09,147.14)`，均在 640×320 内。
- 注意：如果 agent 的 `test_pipeline` 还会跑 `ResizeCropFlipRotImage`，不要重复施加预处理；直接把未预处理的 `orion_fixed_rig_calibration.json` 替换进 agent，让 pipeline 更新 `cam_intrinsic`。320×640 JSON 适合“已预处理图像、只喂 tensor”的自定义推理。
- 详见 `FIXED_RIG_CAMERA_CONTRACT.md` 第 5 节。
- 本轮未跑 CARLA/GPU；只读源码 + CPU-only 脚本。

### Round 31（本轮新增：S7 RGB/BGR 通道顺序契约 + `bev` 非模型输入）

- 读取 `STATE.md` / `SUMMARY.md` 后，核对 official SDK 图像颜色顺序与 ORION/MindDrive/SimLingo 的预处理。
- 事实：
  - `sdk/examples/ivfc_agent/sensors.py` 用 `Image.frombuffer('RGB', ..., 'BGRX')` 返回 **RGB**；`contracts.py` 也写 `rgb_sequence ... RGB uint8`；
  - ORION/MindDrive `tick()` 按 CARLA **BGR** 处理（`imencode/imdecode`），pipeline `NormalizeMultiviewImage(to_rgb=True)` 再翻成 RGB；
  - SimLingo `agent_simlingo.py` 用 `imdecode` + `COLOR_BGR2RGB`，同样假设 BGR；
  - 直接把 fixed-rig RGB 喂进去会 R/B 互换；适配层需 `img_bgr = img_rgb[..., ::-1]`。
- `bev` 伪相机：ORION/MindDrive 的 `bev` 只进入 `tick_data` 供 `save()` 调试，不进 `results` / `inference_only_pipeline` / 模型；fixed-rig 可省略，不需要为模型 spawn top-down 相机。
- 新增 CPU-only `test_rgb_bgr_agents.py`：RGB(10,20,30) → 直接喂给 ORION/SimLingo 得 (30,20,10)（错）；先转 BGR 得 (10,20,30)（对）。
- 结论：S7 smoke 必须先做 RGB→BGR；JPEG quality 20 也应复现；`bev` 不是 blocker。
- 详见 `S7_RGB_BGR_CONTRACT.md`、`ORION_SIMLINGO_COMPAT.md` 1.4b、`MINDDRIVE_COMPAT.md` 4b。
- 本轮未跑 CARLA/GPU；只读源码 + CPU-only 脚本。

### Round 32（本轮新增：S7 route/GPS 契约）

- 读取 `STATE.md` / `SUMMARY.md` 后，对照 `ModelInput` 字段、PCLA bridge `set_route`、ORION/MindDrive `_init`/`gps_to_location`。
- 事实：
  - fixed-rig `ModelInput` 只有 `route_ego`/`route_world`/`ego_pose`/`speed`/`command`(str)，**没有 GPS 经纬度/IMU compass**；
  - ORION/MindDrive `tick()` 需要 `input_data['GPS']`/`IMU`/`SPEED`；`_init()` 用 GPS 计划 + world plan `fsolve` 求 `lat_ref/lon_ref`；
  - PCLA bridge `set_route(gps_waypoints)` 要 WGS84；其 `global_plan_world` 是相对第一个 GPS 点的局部米制，不能直接混用 fixed-rig `route_world`；
  - `ModelInput.command` 是字符串，agent `command2hot` 需要整数 `RoadOption`，必须映射。
- 新增 CPU-only `test_s7_gps_contract.py`：用 agent 的 Mercator `gps_to_location` 逆变换合成 GPS，`world -> GPS -> world` 最大误差 **1.4e-9 m**，证明合成 GPS 可行。
- 结论：S7 正式路径优先走 AutoMoT 的 `route_ego`（不需要 GPS）；若 standalone 跑 PCLA agent，需合成 GPS + 静止点验证，不能直接把 `route_world` 塞给 bridge。
- 详见 `S7_ROUTE_GPS_CONTRACT.md`、`ORION_SIMLINGO_COMPAT.md` 1.4c、`MINDDRIVE_COMPAT.md` 4b。
- 本轮未跑 CARLA/GPU；只读源码 + CPU-only 脚本。

### Round 33（本轮新增：ORION/MindDrive 输出 → AutoMoT 适配契约）

- 读取 `STATE.md` / `SUMMARY.md` 后，检查 ORION/MindDrive `run_step` 输出与 AutoMoT `TrajectoryPrediction`。
- 事实：
  - ORION `ego_fut_preds` 是 **6×2 cumulative**，没有 path；`route` 只能用 `ModelInput.route_ego`；
  - MindDrive `ego_fut_preds` 是 **6×2 cumulative**（纵向），`pw_ego_fut_pred` 是 **~21×2 path**（0..20m，1m 间隔，横向）；
  - AutoMoT 需要 **6×2 traj + 20×2 route**；
  - 二者输出的 `ego_fut_preds` 已经 cumsum，**不要重复 cumsum**；`pw_ego_fut_pred` 要按弧长重采样到 20 点，不要直接截断。
- 新增 CPU-only `test_orion_minddrive_output_adapter.py`：合成 6×2 + 21×2，输出 `traj (6,2)` / `route (20,2)`，有限值/单调性检查通过。
- 结论：ORION/MindDrive 输出可直接映射到 AutoMoT；ORION 缺 path，用 `route_ego` 补；MindDrive path 可重采样成 route。
- 详见 `S7_OUTPUT_ADAPTER.md`、`ORION_SIMLINGO_COMPAT.md` 1.4d、`MINDDRIVE_COMPAT.md` 4b。
- 本轮未跑 CARLA/GPU；只读源码 + CPU-only 脚本。

### Round 34（本轮新增：ORION/MindDrive 输出时间间隔确认 0.5s）

- 读取 `STATE.md` / `SUMMARY.md` 后，追查 ORION/MindDrive `ego_fut_preds` 的时间间隔。
- 事实：
  - `mmcv/runner/iter_based_runner.py` 设 `frame_rate = 10`；
  - 数据集 `sample_interval=5`、`future_frames=6` → 5/10 = **0.5s**；
  - PID 里 `norm(waypoints[0]) * 2` 与 0.5s 一致；
  - AutoMoT `TrajectoryController` 也按 0.5s 估计速度（`|traj[1]-traj[0]| * 2`）。
- 更新 `test_orion_minddrive_output_adapter.py`：合成 4 m/s 轨迹，按 0.5s 间距估计得到 4.003 m/s，验证口径一致。
- 结论：ORION/MindDrive `ego_fut_preds` 可直接作为 AutoMoT 6×2 traj（0.5s 间隔），不需要重采样时间；但若改 `sample_interval`/`frame_rate`，必须重算。
- 详见 `S7_OUTPUT_ADAPTER.md`、`AUTOMOT_ALIGNMENT.md` 3.2。
- 本轮未跑 CARLA/GPU；只读源码 + CPU-only 脚本。

### Round 35（本轮新增：Bench2Drive-Robust 基准）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **Bench2Drive-Robust**（arXiv 2605.18059，2026-05-18）文献/协议检查。
- 事实：
  - 基于 Bench2Drive（CARLA 0.9.15，220 routes / 44 scenarios）；
  - 三类部署扰动：camera burst frame drop（1s/3s）、partial observation（mask 0.5/0.8）、GPS 噪声（σ=5/15m）、speed 乘性噪声（μ=0.2/0.5）、inference latency（100/200/500ms FIFO）；
  - 评估 TCP-traj / UniAD / VAD / SimLingo，固定 checkpoint；
  - 指标 DS/SR/Eff/Comf + RD = 1 - DS_pert/DS_clean；
  - SimLingo clean DS 85.94 / SR 66.82，但 occlusion 0.8 → DS 14.79 / SR 0，latency 500ms → 15.70 / SR 0；TCP GPS 15m → 21.12 / SR 0.45。
- 结论：clean 性能≠鲁棒；IVFC S7 应做 100/200/500ms 延迟、相机 burst/occlusion、GPS/speed 噪声测试；只借协议，不混 B2D 数据。
- 详见 `BENCH2DRIVE_ROBUST_NOTE.md`。
- 本轮未跑 CARLA/GPU；只读论文/README。

### Round 36（本轮新增：Bench2Drive-Robust 的 CPU-only 扰动工具）

- 读取 `STATE.md` / `SUMMARY.md` 后，把 Bench2Drive-Robust 的三类扰动落成纯 numpy 工具，便于 S7 离线鲁棒性测试。
- 新增 `experiments/ad_models/deployment_perturbations.py`：
  - `apply_burst_drop`（frozen camera burst）；
  - `occlude`（确定性黑矩形，route-level seed）；
  - `gps_noise` / `speed_noise`；
  - `FIFOActionBuffer`（固定延迟动作）；
  - `robustness_degradation`（RD = 1 - DS_pert/DS_clean）。
- 自检通过：burst drop 2 帧冻结、occlusion ~25%、GPS σ=15、speed μ=0.5、FIFO delay=3、RD=0.25。
- 结论：S7 可先离线注入这些扰动做回归，不占 CARLA/GPU；真正闭环仍需在 3090/CARLA 空闲窗口做。
- 详见 `BENCH2DRIVE_ROBUST_NOTE.md` 第 6 节、`experiments/ad_models/README.md` 7g。
- 本轮未跑 CARLA/GPU；纯 CPU 工具自检。

### Round 37（本轮新增：AutoMoT controller 延迟 smoke）

- 读取 `STATE.md` / `SUMMARY.md` 后，用上一轮的 `FIFOActionBuffer` + 官方 SDK `TrajectoryController` 做 CPU-only 延迟 stress。
- 实现 `test_delay_control_stability.py`：
  - 20m 半径圆路线、初速 4 m/s、300 步 @20Hz；
  - simple kinematic bicycle；
  - FIFO delay 0/100/200/500ms；
  - 记录 max/final cross-track。
- 结果：max cross-track **1.300 / 1.314 / 1.333 / 1.461 m**；final ~1.14m。温和场景下 500ms 仍稳定。
- 结论：controller-level smoke 通过；**不是模型/CARLA 闭环结果**，不能据此判断 ORION/SimLingo 延迟鲁棒性。
- 详见 `BENCH2DRIVE_ROBUST_NOTE.md` 6.1、`experiments/ad_models/README.md` 7h。
- 本轮未跑 CARLA/GPU；纯 CPU 仿真。

### Round 38（本轮新增：DriveMoE / Drive-π0 代码检查）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **DriveMoE / Drive-π0**（CVPR 2026）代码级检查；本地 tarball `repos/ad_models/drivemoe/`。
- 事实：
  - PaliGemma-3B + camera router/action router（MoE）；CARLA 0.9.15 + Bench2Drive，Python 3.10/CUDA≥12.1/torch2.5；
  - 6× RGB 1600×900 FOV70/110 + GPS/IMU/SPEED + bev 512×512，与 ORION/MindDrive 同一 B2D rig；
  - `data_queue_len=11`、`cond_steps=5`；`tick` 先 BGR→RGB 再 JPEG20；`bev` 无条件读取；
  - closed-loop `horizon_steps=10`，输出 **10×2 trajectory**；PID 用 waypoints[7] 估速度；
  - B2D：DrivePi0 55.85/30 ~ 67.41/44.09；DriveMoE-Base-bf16 74.22/48.64；
  - 仓库无根 LICENSE、pyproject 无 license 字段，使用前需核实。
- 结论：**不是 S5 教师/S7 首选**；低于 MindDrive/ORION/SimLingo，3B+MoE 显存/延迟风险高，fixed-rig 适配类似 ORION。只参考 MoE 架构。
- 详见 `DRIVEMOE_NOTE.md`。
- 本轮未跑 CARLA/GPU；只读代码/文档。

### Round 39（本轮新增：S5 bridge plan 字段校验）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 `test_s5_bridge_plan.py`，对 7 条 S5 route 的 bridge plan 做字段/几何校验。
- 校验内容：
  - obstacle=left → `InvadingTurn`；obstacle=right → `ConstructionObstacle`；
  - first/last actor 都是 cone；first gate margin >0（50m 阈值内）；
  - LEAD `InvadingTurn` 字段 `first_cone`/`last_cone`/`offset_m`/`obstacle_rolenames`；`applicable` 只在 left；
  - PDM-Lite `InvadingTurn` tuple 3 元素；
  - LEAD `ConstructionObstacle` 字段 `first_actor`/`last_actor`/`direction`；
  - PDM-Lite `ConstructionObstacle` tuple 7 元素。
- 结果：7 条全部通过；S5-0003/0017/0004/0020/0006 → InvadingTurn；S5-0007/0023 → ConstructionObstacle。
- 结论：bridge plan 的字段契约与 LEAD/PDM-Lite 源码一致；下一步只剩 CARLA 运行时验证。
- 详见 `S5_RUNTIME_ROUTE_BRIDGE.md` 4g、`experiments/ad_models/README.md` 7i。
- 本轮未跑 CARLA/GPU；纯 CPU 校验。

### Round 40（本轮新增：LEAD `ActiveScenario` runtime stub 校验）

- 读取 `STATE.md` / `SUMMARY.md` 后，用 stub `carla`/`beartype`/`GlobalRoutePlanner` 直接 import 下载的 LEAD `carla_data_provider.py`，不需要 CARLA/GPU。
- 已验证：
  - `ActiveScenario("InvadingTurn", extra_meta={obstacles, first_cone, last_cone, offset})` → meta keys `first_cone/last_cone/offset/obstacles/id`；
  - `ActiveScenario("ConstructionObstacle", extra_meta={first_actor,last_actor,direction,changed_route,...})` → meta 含 `first_actor/last_actor/direction/changed_route/source_lane/target_lane/obstacles` 等；
  - `current_active_scenario_type()`、`get_current_scenario_memory()`、`clean_current_active_scenario()` 行为与源码一致（清理后进 `previous_active_scenario`、队列清空）。
- 结论：S5 bridge 的字段契约已在**实际源码运行**层面验证；剩余只是 CARLA actor/距离/route 几何。
- 详见 `LEAD_ACTIVESCENARIO_SOURCE.md` 第 6 节、`experiments/ad_models/README.md` 7j。
- 本轮未跑 CARLA/GPU；stub 运行时校验。

### Round 41（本轮新增：AutoMoT AsyncPolicy 帧/年龄契约）

- 读取 `STATE.md` / `SUMMARY.md` 后，检查 `policy.py` / `contracts.py` / `config.py` / `safety_layer.py` / `geometry.py`。
- 事实：
  - `AsyncPolicy` 用 `prediction.ego_pose` 把 route/traj 变到当前 ego pose；
  - `prediction.timestamp` 用于 age，`SafetySettings.max_prediction_age=1.0s`；超过会 `prediction_stale` 刹车；
  - `model_period_steps=2` 默认（20Hz 下 0.1s 调用一次），但不代表推理能在 0.1s 完成；
  - `TrajectoryPrediction` 需要 `traj`/`route`/`ego_pose`/`timestamp`/`source`/`latency_s`；`meta['expert_arrays']` 只用于 SFT 日志。
- 新增 CPU-only `test_prediction_transform.py`：验证 prediction 在 +2m 后方时点变 -1m/0m、yaw90→yaw0 时 +1m 变 (0,1)、round-trip 通过。
- 结论：ORION 7B/SimLingo 若单帧 >1s，会被 safety 判 stale 并刹车；适配层必须把 `ego_pose`/`timestamp` 绑定推理帧。
- 详见 `S7_ASYNC_POLICY_CONTRACT.md`、`experiments/ad_models/README.md` 7k。
- 本轮未跑 CARLA/GPU；纯 CPU 几何/接口检查。

### Round 42（本轮新增：Fail2Drive 闭环泛化基准）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **Fail2Drive**（IROS 2026，arXiv 2604.08535）文献/README 检查。
- 事实：
  - CARLA 0.9.15，MIT；200 routes / 100 paired routes；17 unseen scenario classes + 30 novel assets；
  - paired in-distribution vs shifted，量化 generalization gap；
  - 评估 SimLingo/HiP-AD/ORION/PlanT2/Bench2DriveZoo；平均 SR 降 **22.8%**；
  - `CustomObstacle` 的 in-distribution 对照是 ParkedObstacle/ConstructionObstacle，与 S5 布局泛化相关；
  - 规则：禁止在 Fail2Drive 场景上训练/微调，只做 held-out test。
- 结论：可借鉴 paired-route 思路做 S5 锥桶/护栏布局泛化评测；不是 S5 教师，不能混数据；与 Bench2Drive-Robust 互补。
- 详见 `FAIL2DRIVE_NOTE.md`。
- 本轮未跑 CARLA/GPU；只读论文/README。

### Round 43（本轮新增：Fail2Drive Toolbox / S5 相关场景检查）

- 读取 `STATE.md` / `SUMMARY.md` 后，检查 Fail2Drive tarball 的 `toolbox/README.md` 与 `fail2drive_split` XML。
- 事实：
  - Toolbox 支持 `PermutedConstructionObstacle` / `PermutedConstructionObstacleTwoWays`、`CustomObstacle` / `CustomObstacleTwoWays`、`ConstructionObstacleOppositeLane` / `ConstructionObstaclePedestrian` / `ConstructionObstacleRightLane`；
  - `PermutedConstructionObstacle` 可替换 cones/debris/warning signs 布局；`CustomObstacle` 支持任意 props/vehicles；
  - 参数含 `baseline_overlay` / `overlay_direction` / `objects_map`，Toolbox 自动生成 in-distribution 对照；
  - 路线 XML 仍是标准 `<scenario type="ConstructionObstacleTwoWays"><distance ...>` 格式；
  - 但 Fail2Drive 是 CARLA 0.9.15 + 自定义资产，不是 IVFC fixed-rig/0.9.16。
- 结论：可借鉴 paired-route/布局变体做 S5 泛化评测；不能直接跑 IVFC case，也不能用于训练。
- 详见 `FAIL2DRIVE_NOTE.md` 第 5 节。
- 本轮未跑 CARLA/GPU；只读 README/XML。

### Round 44（本轮新增：S7 横向符号契约）

- 读取 `STATE.md` / `SUMMARY.md` 后，检查 `sdk/examples/ivfc_agent/{geometry,controller,contracts,expert_avoidance}.py` 与 `PCLA/pcla_agents/{orion,minddrive}` 的 dataset/PID 源码。
- 事实：
  - `geometry.world_to_ego()` 使用官方 `inverse_conversion_2d`，CARLA `+y`（右）保持 `+y`；
  - `controller._lateral_control()` 对 `+y` 输出 positive steer（右），对 `-y` 输出 negative steer（左）；
  - `contracts.py` 注释写 `[forward, left]`，实际执行是 `[forward, lateral]`，`+y = CARLA 右`；
  - B2D 原始数据是左手系 `x 前/y 右`；Drivetransformer 预处理显式 `left2right`，ORION/MindDrive 没有翻转，按 raw 读取时其 `ego_fut_preds`/`pw_ego_fut_pred` 也是 y 右正（代码/数据格式推断，未跑 CARLA）；
  - ORION/MindDrive `pid_controller.py` 的 `if aim[1] <= 0.02: angle=0` 会把左转置零，属于非对称阈值/疑似 bug；
  - 结论：S7 适配暂不翻转 y，上 CARLA 前做单帧符号 smoke；并绕过 ORION/MindDrive PID，统一用 AutoMoT `TrajectoryController`。
- 新增 CPU-only `test_lateral_sign_contract.py`：右/左/直线 steer 符号、ORION PID 非对称 angle 均通过。
- 详见 `S7_LATERAL_SIGN_CONTRACT.md`、`experiments/ad_models/README.md` 7l。
- 本轮未跑 CARLA/GPU；纯 CPU 几何/源码检查。

### Round 45（本轮新增：S7 command 映射修正）

- 读取 `STATE.md` / `SUMMARY.md` 后，核对 `ModelInput.command`、CARLA `RoadOption`、ORION/MindDrive `command2hot()`。
- 发现旧笔记/旧测试的映射是错的：
  - 旧：`LANEFOLLOW=1, LEFT=2, RIGHT=3, STRAIGHT=4`；
  - 实际：`LEFT=1, RIGHT=2, STRAIGHT=3, LANEFOLLOW=4, CHANGELANELEFT=5, CHANGELANERIGHT=6`。
- 危害：旧映射把 `LANEFOLLOW` 静默变成 LEFT（one-hot index 0）；直接传字符串则 `TypeError`。
- 修正：
  - `S7_ROUTE_GPS_CONTRACT.md` 第 5 节；
  - `experiments/ad_models/test_s7_gps_contract.py` 的示例映射；
  - 新增 `S7_COMMAND_MAPPING_CONTRACT.md` + `test_command_mapping.py`（用 `ast` 读取本地 `RoadOption`，验证 1..6 → index 0..5）。
- 结论：S7 适配层必须先把 `ModelInput.command` 字符串转 `RoadOption` 整数，再调 `command2hot()`；不要复用旧映射。
- 本轮未跑 CARLA/GPU；纯 CPU 源码/映射检查。

### Round 46（本轮新增：fixed-rig 传感器外参一致性）

- 读取 `STATE.md` / `SUMMARY.md` 后，核对 rig JSON 的 `T_actor_from_sensor_carla` 与 SDK `bev._spec_pose` + `_carla_rotation_matrix`，并检查 `geometry.sensor_to_ego` / `bev.sensor_xyz_to_ego` 的 spec 解析。
- 事实：
  - 14 个传感器（6 相机 + 5 雷达 + LiDAR + IMU + GPS）的权威 4×4 与 SDK 重建矩阵完全一致，最大误差 **5.2e-16**；
  - `geometry.sensor_to_ego` 只读取扁平 `x/y/z/roll/pitch/yaw`；
  - 直接把 rig JSON 的嵌套 sensor dict（`actor_location_m` / `carla_rotation_deg`）传入，会**静默 identity**；`bev.sensor_xyz_to_ego` 因优先返回 `geometry` 结果，同样 identity；
  - runtime Reset spec 是扁平字段（report.json 样例），正常路径没问题；离线脚本/自定义 adapter 使用 rig JSON 时必须先 flatten。
- 新增 CPU-only `test_fixed_rig_sensor_extrinsics.py`：矩阵一致性、flat 路径、nested identity 陷阱、intensity 保留均验证。
- 结论：fixed-rig 传感器外参本身正确；风险在 nested spec 的静默 identity。`S7`/`S5` 离线点云变换统一先 flatten 或用 `T_actor_from_sensor_carla`。
- 详见 `FIXED_RIG_SENSOR_EXTRINSICS.md`、`experiments/ad_models/README.md` 7n。
- 本轮未跑 CARLA/GPU；纯 CPU 标定/源码检查。

### Round 47（本轮新增：fixed-rig 前雷达安全距离偏差）

- 读取 `STATE.md` / `SUMMARY.md` 后，检查 `SafetyLayer._radar_front()`、`_front_obstacle_ex()`、`radar.py::radar_to_ego()` 与 fixed-rig `RADAR_FRONT` 外参。
- 事实：
  - 前雷达安装 `x=+2.0184m`、`z=0.4665m`、`yaw=-0.2°`；
  - `_radar_front()` 只做球坐标→传感器 XYZ，未应用外参，却当作 ego 系点做前向走廊；
  - 10m 前目标被看成 ~7.98m，纵向低估约 **2.02m**；20m 目标同样约 2.02m；yaw 造成 ~3–6cm 横向偏差；
  - 偏差方向保守（更早刹车），不是漏刹车；但会影响 TTC、动态分类和误触发；
  - `radar.py::radar_to_ego()` 正确应用 `sensor_to_ego`，所以雷达 BEV 没问题；问题只在 safety 近似路径。
- 新增 CPU-only `test_fixed_rig_radar_safety.py`：用真实 `SafetyLayer._radar_front()` + `sensor_to_ego` 量化偏差。
- 结论：若使用雷达-only AEB/TTC，先在自定义 wrapper 里应用扁平 radar spec 或 4×4 矩阵；不要把 `_radar_front()` 输出当精确 ego 距离。不要直接改官方 SDK。
- 详见 `FIXED_RIG_RADAR_SAFETY.md`、`experiments/ad_models/README.md` 7o。
- 本轮未跑 CARLA/GPU；纯 CPU safety/标定检查。

### Round 48（本轮新增：CARLA 雷达速度/方位符号）

- 读取 `STATE.md` / `SUMMARY.md` 后，核对 CARLA 0.9.7 release note、CARLA Talks 2020、Sensors reference 与 SDK `safety_layer/radar`。
- 事实：
  - CARLA 官方可视化语义：positive velocity = 远离（蓝色），negative = 接近（红色）；
  - Sensors reference 的 "velocity towards the sensor" 是径向分量描述，不能按字面理解成“恒正”；
  - SDK `closing = max(0, -raw)` 与 CARLA 语义一致；`radar.py` 的 positive=receding 注释正确；
  - `azimuth` 正值在右侧，`y = depth*sin(azimuth)` 的 `+azimuth -> +y` 正确；
  - 上一轮 2.02m 距离偏差仍在，但速度符号不需要改。
- 新增 CPU-only `test_radar_velocity_sign.py`：`+azimuth`、`-5 -> closing 5`、`+5 -> closing 0` 均验证。
- 结论：不要因为文档措辞翻转 `closing` 符号；雷达-only AEB 只需先修距离外参。
- 详见 `RADAR_VELOCITY_SIGN.md`、`experiments/ad_models/README.md` 7p。
- 本轮未跑 CARLA/GPU；纯 CPU 符号/源码检查。

### Round 49（本轮新增：SimLingo speed wps 契约修正）

- 读取 `STATE.md` / `SUMMARY.md` 后，检查 SimLingo `DrivingAdaptor`、`dataset_base.py`、`agent_simlingo.py::control_pid`。
- 发现旧笔记“11 speed wps”是错的：
  - `future_speed_waypoints = 10`，`speed_wps_head` 输出 **10×2**；
  - `pred_route = 20×2`；
  - 数据集 `waypoints[1:-1]` 也得到 10 个 future waypoints；
  - `control_pid` 用 `wp[0]`/`wp[2]`（0.25s × 2 = 0.5s）估计 desired speed。
- 影响：adapter 按 11×2 分配/索引会多一个点，甚至越界；`speed_wps` 是 2D waypoint，不是标量速度。
- 修正：
  - 新增 `SIMLINGO_SPEED_WPS_CONTRACT.md` + `test_simlingo_speed_wps_contract.py`（`ast` 读源码，验证 10/20 和 control_pid 索引）；
  - 更新 `test_simlingo_actual_contract.py` 为 10×2；
  - 更新 `ORION_SIMLINGO_COMPAT.md`、`SENSOR_CONTRACTS.md`、`DEPLOY_CANDIDATES.md`、`MODEL_NOTES.md`、`AUTOMOT_ALIGNMENT.md`、`COMPAT_CHECKS.md` 的“11”表述。
- 结论：AutoMoT 6×2 @0.5s 应用 `pred_route` + desired speed 重采样/外推，不能直接截 10 点。
- 详见 `SIMLINGO_SPEED_WPS_CONTRACT.md`、`experiments/ad_models/README.md` 7q。
- 本轮未跑 CARLA/GPU；纯 CPU 源码/契约检查。

### Round 50（本轮新增：SimLingo 输入契约）

- 读取 `STATE.md` / `SUMMARY.md` 后，检查 SimLingo `DrivingInput`、`config_simlingo_base.py`、`agent_simlingo.py` 的 target point/route/command 路径。
- 事实：
  - `DrivingInput` 只有 `target_point` (B,2)，没有 `route`/`command` 字段；
  - 默认 `eval_route_as='target_point'`，prompt 用两个 `<TARGET_POINT>`（near/far）；
  - `result['route']` 只是两个 target points 的 `(2,2)`，不是 20×2；20×2 route 是输出；
  - `result['command']` one-hot 被计算，但不进入 `DrivingInput`；command 只在 `eval_route_as='command'` 时进入 prompt 文本；
  - AutoMoT `target_point`/`next_target_point` 正好对应两个 prompt 目标点；`speed` 对应 `vehicle_speed`。
- 新增 CPU-only `test_simlingo_input_contract.py`：用 `ast` 读取 `DrivingInput` 字段，验证无 command/route、target point `(2,2)`、prompt 占位符。
- 结论：S7 adapter 不要把 AutoMoT 20×2 route 直接塞给 SimLingo 输入；用 `target_point`/`next_target_point` + speed + camera，target point 模式不需要 command。
- 详见 `SIMLINGO_INPUT_CONTRACT.md`、`experiments/ad_models/README.md` 7r。
- 本轮未跑 CARLA/GPU；纯 CPU 源码/契约检查。

### Round 51（本轮新增：SimLingo 实际前向输入）

- 读取 `STATE.md` / `SUMMARY.md` 后，对 `simlingo_training/models` 做 AST 扫描，检查 `driving_input.*` 实际读取字段。
- 事实：
  - 模型只读 `camera_images` / `prompt` / `prompt_inference`；
  - `target_point`、`vehicle_speed`、`camera_intrinsics`、`camera_extrinsics`、`image_sizes` 都没有被模型读取；
  - 目标点和速度通过 prompt 文本/占位符进入；只填 tensor 字段不够；
  - agent 的 `camera_intrinsics` 用 dynamic-preprocess 后的 448×448（fx≈156.8），训练 datamodule 用原始 1024（fx≈358.5）；当前模型不读 intrinsics，但投影/未来版本会中招。
- 新增 CPU-only `test_simlingo_actual_input.py`：AST 扫描、prompt 关键串、448/1024 焦距对比。
- 结论：SimLingo adapter 必须构造正确 prompt（speed + 两个 target point），不能只填 `DrivingInput.target_point/vehicle_speed`；fixed-rig 还要覆盖 K/extrinsics。
- 详见 `SIMLINGO_INPUT_CONTRACT.md` 第 5–7 节、`experiments/ad_models/README.md` 7s。
- 本轮未跑 CARLA/GPU；纯 CPU 源码/契约检查。

### Round 52（本轮新增：S7 6 相机接口缺口）

- 读取 `STATE.md` / `SUMMARY.md` 后，检查 `Observation.cameras`、`ModelInput`、`AsyncPolicy`、`remote_backend` 与 fixed-rig 6 相机。
- 事实：
  - `Observation.cameras` 有 6 路：front/rear/front_left/front_right/rear_left/rear_right；
  - `ModelInput` 只有 `rgb_sequence`（前视历史）+ `bev_rgb`（前视当前帧），没有 `cameras`；
  - `policy.AsyncPolicy` 只把 `ModelInput` 传给 `backend.infer()`，backend 拿不到 `obs.cameras`；
  - `remote_backend` 协议也只发 `rgb_sequence` + `bev_rgb`；
  - ORION/MindDrive 需要 6 路当前视图，当前缺 5 路一等公民载荷。
- 新增 CPU-only `test_s7_multicam_interface.py`：检查 `ModelInput` 字段、`policy` 调用、remote 协议、6 相机 ID，并标注 workaround 的语义风险。
- 结论：S7 6V 模型不能直接走现有 `DrivingBackend`/`remote_backend`；需新增 `ModelInput.cameras` + 协议扩展，或隔离的 `rgb_sequence`+task workaround。
- 详见 `S7_MULTICAM_INTERFACE_GAP.md`、`experiments/ad_models/README.md` 7t。
- 本轮未跑 CARLA/GPU；纯 CPU 接口/源码检查。

### Round 53（本轮新增：S7 6 相机传输体积）

- 读取 `STATE.md` / `SUMMARY.md` 后，检查 `remote_backend._json_safe` / `encode_array` / `encode_model_input`，用样本图量化 task/PNG/JPEG20 体积。
- 事实（1600×900 样本，6 路合计）：
  - `task` 嵌套 list：约 **99 MB/帧**，不可行；
  - `encode_array(image=True)` PNG：约 **7.3 MB/帧**，10Hz ~73 MB/s；
  - JPEG quality 20：约 **0.34 MB/帧**，10Hz ~3.4 MB/s；
  - `_json_safe` 把 ndarray 转 `tolist()`，无压缩/base64；decode 后仍是 list。
- 新增 CPU-only `test_s7_camera_payload.py`：task vs PNG vs JPEG20 体积/带宽估算。
- 结论：S7 6V 远程必须走专用 `cameras` 字段 + JPEG20（或二进制），不要复用 `task` 或现有 PNG；注意 pipeline 二次 JPEG20 的双重压缩。
- 详见 `S7_CAMERA_PAYLOAD.md`、`experiments/ad_models/README.md` 7u。
- 本轮未跑 CARLA/GPU；纯 CPU 体积/协议检查。

### Round 54（本轮新增：Orion-Lite 新候选）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **Orion-Lite**（arXiv 2604.08266，CVPRW 2026）调研；拉取 `tue-mps/Orion-Lite` main tarball 到 `repos/ad_models/orion_lite/`。
- 事实：
  - ORION 视觉 encoder/QT-Former/VAE planner + 6 层 decoder（0.1B reasoning），替换 7B LLM；vision-only；
  - B2D220：**DS 80.6 / SR 55.5**，Efficiency 157.7，Comfort 10.3，L2 0.79，**267ms**，**8GB** 推理显存；
  - 相对 ORION 7B：+2.9 DS/+0.9 SR，reasoning 约 150× 快，整体约 3× 快；
  - 6 相机 1600×900 FOV70/110、JPEG20、`bev` 伪相机、`ego_fut_preds` 6×2、ORION PID；fixed-rig 适配问题与 ORION 相同；
  - `tick()` 无条件读 `input_data['bev']`，fixed-rig 需 PCLA ORION optional-bev patch；
  - PID 仍有 `aim[1] <= 0.02` 左转 quirk；
  - **license 未确认**：root 无 LICENSE，setup.py Apache classifier，代码头 Xiaomi copyright。
- 新增 CPU-only `test_orion_lite_contract.py`：6 相机、JPEG20、bev、ego_fut_preds、PID、config、license 状态。
- 结论：Orion-Lite 成为 S7 新的首选 smoke 候选（8GB/267ms/DS80.6），但 license 未确认、fixed-rig 标定/`bev`/PID 问题仍需处理；不是 S5 教师。
- 详见 `ORION_LITE_NOTE.md`、`experiments/ad_models/README.md` 7v。
- 本轮未跑 CARLA/GPU；只读代码/论文 + CPU 静态检查。

### Round 55（本轮新增：Orion-Lite 标定/license 复核）

- 读取 `STATE.md` / `SUMMARY.md` 后，复核 Orion-Lite 的 `lidar2img/lidar2cam` 形状与 license。
- 事实：
  - 源码 6 个相机 `lidar2img`/`lidar2cam` 都是 **4×4**；
  - `orion_fixed_rig_calibration.json` 6 个 key 与源码完全对应，`cam_intrinsic = lidar2img @ inv(lidar2cam)` 仍 4×4 → 形状可直接替换；
  - root 无 LICENSE；setup.py 只有 Apache classifier；代码头 Xiaomi copyright；
  - GitHub API：`license: null`，`/license` 返回 **404** → **license 未声明**，不是“Apache-2.0 已确认”。
- 新增 CPU-only `test_orion_lite_calibration_license.py`：4×4 形状、6 key、cam_intrinsic、license 状态。
- 结论：fixed-rig 标定替换形状兼容；license 是硬 blocker，未澄清前不进提交镜像。
- 详见 `ORION_LITE_NOTE.md` 第 7 节、`experiments/ad_models/README.md` 7w。
- 本轮未跑 CARLA/GPU；纯 CPU 静态/API 检查。

### Round 56（本轮新增：SafeDriveVLA）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **SafeDriveVLA**（arXiv 2610.20609，CoRL 2026）调研；main tarball 快照到 `repos/ad_models/safedrive_vla/`。
- 事实：
  - 单前视 1024×512 FOV110、位置 [-1.5,0,2.0]；IMU/GNSS/SPEED；无 LiDAR/radar/`bev`；
  - InternVL3-1B VLM + V-JEPA2 ViT-L world model + path head 20 点 + 10 个 action tokens @4Hz；
  - B2D **DS 87.29/SR 68.18（CMD）**、**88.16/68.64（WP）**；Efficiency 263.51/264.51；Comfort 31.34/30.14；
  - Apache-2.0；V-JEPA2 MIT；B2D code MIT/data CC BY-NC-ND；SimLingo Apache；
  - CARLA 0.9.15；0.9.16 未验证；
  - 输出不是 6×2：20 path + 10@4Hz trajectory（0.25–2.5s），AutoMoT 需重采样/外推。
- 新增 CPU-only `test_safedrivevla_contract.py`：单相机、VLM/world model、path/action 形状、target point、license。
- 结论：SafeDriveVLA 成为 S7 新首选（单前视绕过 6V 接口缺口、Apache-2.0、B2D 最高），但 1B VLM + world model + 128-token 生成的延迟/显存必须实测；不是 S5 教师。
- 详见 `SAFEDRIVEVLA_NOTE.md`、`experiments/ad_models/README.md` 7x。
- 本轮未跑 CARLA/GPU；只读代码/论文 + CPU 静态检查。

### Round 57（本轮新增：SafeDriveVLA 输出适配）

- 读取 `STATE.md` / `SUMMARY.md` 后，检查 SafeDriveVLA 20 path + 10 action tokens @4Hz 到 AutoMoT 6×2@0.5s 的适配。
- 事实：
  - `control_pid` 用 trajectory index 1/3（0.25/0.75s）估 desired speed；
  - 10 点 @4Hz 覆盖 0.25–2.5s；0.5s 采样只有 index 1/3/5/7/9 共 5 点；
  - 3.0s 需要 index 12 或外推；
  - path 20 点若只有 20m、speed>6.7m/s，3.0s 点会超出末端，直接 clamp 会产生重复点；
  - 更稳的 6×2 由 path + desired speed 按弧长采样，并对短 path 做末端方向外推。
- 新增 CPU-only `test_safedrivevla_output_adapter.py`：20 path + 10 trajectory -> 6×2、desired speed、5 点半秒采样、3.0s 缺口。
- 结论：SafeDriveVLA 的 6×2 adapter 必须显式处理 2.5–3.0s 外推；不能直接截 10 点或把 clamp 重复点当轨迹。
- 详见 `SAFEDRIVEVLA_NOTE.md` 第 5 节、`experiments/ad_models/README.md` 7y。
- 本轮未跑 CARLA/GPU；纯 CPU 适配检查。

### Round 58（本轮新增：SafeDriveVLA 输入契约）

- 读取 `STATE.md` / `SUMMARY.md` 后，检查 SafeDriveVLA `tick()` / `processor` / 模型输入，确认是否依赖相机标定。
- 事实：
  - 模型输入只有 1 张图 + prompt；不读 `lidar2img`/`lidar2cam`/`camera_intrinsics`/`camera_extrinsics`；
  - `get_camera_intrinsics()` 只在 `_save_image()` 可视化里出现；
  - 图像路径：JPEG20 → BGR2RGB → 底部 4.8/16 裁剪 → InternVL3 processor；
  - `sensors()` 的 FOV110/[-1.5,0,2.0] 只影响 CARLA 渲染，fixed-rig SDK 已提供图像；
  - 因此 fixed-rig 不需要替换标定矩阵，主要风险是 FOV110 vs 64.56 的视觉分布差异。
- 新增 CPU-only `test_safedrivevla_input_contract.py`：输入字段、无标定张量、JPEG/裁剪/processor、FOV 差异。
- 结论：SafeDriveVLA 的 fixed-rig adapter 比 ORION/MindDrive 简单（无 6V/标定矩阵），但 FOV/预处理分布差异仍需微调/验证。
- 详见 `SAFEDRIVEVLA_NOTE.md` 第 6 节、`experiments/ad_models/README.md` 7z。
- 本轮未跑 CARLA/GPU；纯 CPU 源码/契约检查。

### Round 59（本轮新增：Bench2Drive comfort 指标陷阱）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增论文 **Comfortably Stuck**（arXiv 2610.21741）并检查本地 `efficiency_smoothness_benchmark.py`。
- 事实：
  - 本地脚本 `time_interval=0.1`，但 `metric_info` 是 20Hz（0.05s）→ jerk/yaw 导数低估约 2×；
  - `_z_yaw_acc = savgol_filter(_z_yaw_rate, ...)` 没有 `deriv=1`，实际是平滑 yaw rate，不是 yaw acceleration；
  - `_phase_unwrap(angular_velocity)` 把 rad/s 当 heading，语义错误；
  - 论文还指出 B2D comfort 奖励静止（stationary time r=0.97）、controller 可能覆盖模型 steering、target point 训练/评测分布不一致。
- 新增 CPU-only `test_b2d_comfort_metric.py`：0.1 vs 0.05 的 jerk 比值 2.0；yaw rate 1.1 vs true accel 2.0。
- 结论：S7/S5 对比不要直接用本地 B2D smoothness/comfort 排序；保留原始 trajectory/速度/加速度，用 corrected distance-based metric 或自定义指标。
- 详见 `B2D_COMFORT_METRIC_BUGS.md`、`experiments/ad_models/README.md` 7aa。
- 本轮未跑 CARLA/GPU；纯 CPU 论文/脚本检查。

### Round 60（本轮新增：AutoVLA）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **AutoVLA**（arXiv 2506.13757，NeurIPS 2025）调研；只保留 README/LICENSE 快照到 `repos/ad_models/autovla/`。
- 事实：
  - Qwen2.5-VL-3B + action codebook + CoT fast/slow + GRPO RFT；
  - B2D 报告 DS 78.84/SR 57.73/Efficiency 146.93/Comfort 39.33（外部对比，未复现）；
  - **UCLA Academic Software License**：仅学术/非营利、禁止转让/再分发；
  - 当前仓库快照无 CARLA/team_code/B2D eval 代码；
  - B2D 分数低于 SafeDriveVLA（87.29/68.18）、Orion-Lite（80.6/55.5）、MindDrive（80.59/58.26）。
- 新增 CPU-only `test_autovla_contract.py`：检查 README/LICENSE、无 CARLA agent、license 限制。
- 结论：AutoVLA 不作为 S7 首选/S5 教师；只作 action tokenization/CoT/RFT 参考，且不能进提交镜像。
- 详见 `AUTOVLA_NOTE.md`、`experiments/ad_models/README.md` 7ab。
- 本轮未跑 CARLA/GPU；只读 README/LICENSE + CPU 静态检查。

### Round 61（本轮新增：SafeDriveVLA target point 来源）

- 读取 `STATE.md` / `SUMMARY.md` 后，检查 SafeDriveVLA `RoutePlanner(7.5,50)` 与 `tick()` 的 target point 逻辑。
- 事实：
  - `run_step()` 先弹掉已过点，然后 `target_point=route[1]`、`next_target_point=route[2]`，是**相邻剩余路线点**；
  - 1m 合成路线：target≈8m/next≈9m；2m：target≈8m/next≈10m；
  - AutoMoT `RouteTracker` 默认 near=10m/far=20m；
  - 两者不是同一分布；只按字段名映射会造成 target point 训练/评测 mismatch（正是 `Comfortably Stuck` 的 pitfall）。
- 新增 CPU-only `test_safedrivevla_target_point.py`：真实 `RoutePlanner.run_step()` + 1m/2m synthetic routes。
- 结论：S7 adapter 必须复现 SafeDriveVLA 的 pop/相邻点逻辑，或显式对齐 target point 距离；不能直接喂 AutoMoT 10/20m 点。
- 详见 `SAFEDRIVEVLA_NOTE.md` 第 6 节、`experiments/ad_models/README.md` 7ac。
- 本轮未跑 CARLA/GPU；纯 CPU 适配检查。

### Round 62（本轮新增：SafeDriveVLA benchmark 套件）

- 读取 `STATE.md` / `SUMMARY.md` 后，检查 SafeDriveVLA 附带的 CARLA-F / B2D-C / B2D-Adv。
- 事实：
  - CARLA-F 210 routes，130m horizon/3m step/10m lane-change prep/最多 3 条指令/trigger ≥30m；背景交通关闭、全绿灯；
  - B2D-C 150 routes，情景激活时注入 unsafe language instruction；
  - B2D-Adv 15 routes，对抗指令；
  - `benchmark/metrics/bench2drive_metrics.py` 复用 buggy `efficiency_smoothness_benchmark`，所以 SafeDriveVLA Comfort 31.34/30.14 也继承 0.1s/20Hz、yaw acc、phase_unwrap 问题；
  - DS/SR/collision/violation/out-of-route 不受该 bug 影响。
- 新增 CPU-only `test_safedrivevla_benchmarks.py`：route 210/150/15、metrics 复用、generation 常量、license。
- 结论：CARLA-F/B2D-C/B2D-Adv 适合 S7 held-out 命令跟随/冲突/对抗评测；不能训练/再分发（B2D 数据 CC BY-NC-ND）；comfort 数字不可信。
- 详见 `SAFEDRIVEVLA_BENCHMARKS.md`、`experiments/ad_models/README.md` 7ad。
- 本轮未跑 CARLA/GPU；纯 CPU 文档/脚本检查。

### Round 63（本轮新增：UniDriveVLA）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **UniDriveVLA**（arXiv 2604.02190）调研；保留 README/LICENSE/B2D agent 快照到 `repos/ad_models/unidrivevla/`。
- 事实：
  - Qwen3-VL-2B + MoT 三专家（understanding/perception/planning）+ 稀疏感知 + 三阶段训练；
  - B2D DS 78.37/SR 51.82/Efficiency 198.86/Comfort 11.78，multi-ability mean 51.53；
  - 6 相机 1600×900 FOV70/110 + `bev` + 硬编码 `lidar2img/lidar2cam`；无 LiDAR/radar；
  - `target_point removed`，PID 用 `dummy_target = pred_temp_traj[-1]`；
  - Apache-2.0；CARLA 0.9.15。
- 新增 CPU-only `test_unidrivevla_contract.py`：license、6V/bev/标定、target_point removed、B2D 分数。
- 结论：UniDriveVLA 不是 S7 首选（DS/SR 低于 SafeDriveVLA/Orion-Lite/MindDrive，且 6V 接口缺口）；可参考 MoT/稀疏感知/三阶段训练。
- 详见 `UNIDRIVEVLA_NOTE.md`、`experiments/ad_models/README.md` 7ae。
- 本轮未跑 CARLA/GPU；只读代码/README + CPU 静态检查。

### Round 64（本轮新增：开环指标 vs 闭环）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增论文 **Do Open-Loop Metrics Predict Closed-Loop Driving?**（arXiv 2605.00066）调研。
- 事实：
  - 传统 open-loop L2 与 B2D DS 没有稳定相关性（n=7 paired methods）；
  - NAVSIM PDMS 与 B2D DS 有较强正相关（n=8），但仍有 ranking inversion；
  - 单个 NAVSIM 分量中 Ego Progress（EP）最强（ρ≈0.83），Collision（NC）较弱（ρ≈0.45）。
- 结论：S7 不能用 nuScenes L2 选模型；open-loop 只做预筛（优先 PDMS/EP），最终仍需 CARLA/B2D/CARLA-F 闭环；S5 教师筛选同理。
- 详见 `OPEN_LOOP_VS_CLOSED_LOOP.md`、`experiments/ad_models/README.md` 7af。
- 本轮未跑 CARLA/GPU；只读论文。

### Round 65（本轮新增：Bench2Drive-VL）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **Bench2Drive-VL**（arXiv 2604.01259）环境调研；保留 README/LICENSE/infer config 快照到 `repos/ad_models/bench2drive_vl/`。
- 事实：
  - CARLA 0.9.15；CARLA 端 Python 3.7/3.8，VLM 端 Python 3.9+；
  - web/base64 解耦协议，port 7023，`USE_ALL_CAMERAS`/`USE_BEV`，`FRAME_PER_SEC=10`；
  - DriveCommenter + graph CoT + closed-loop VQA；
  - License **CC BY-NC-ND 4.0**：评测/研究 only，禁止衍生/商用/混训练/再分发；
  - 不是部署后端，不是 S5 教师。
- 新增 CPU-only `test_bench2drive_vl_contract.py`：README/LICENSE/config/port/base64/6V/BEV。
- 结论：B2D-VL 可用于 S7 VLM 闭环评测参考，但 license 限制强，不能进提交镜像/训练；解耦 web 协议可参考，但不能替代生产部署。
- 详见 `BENCH2DRIVE_VL_NOTE.md`、`experiments/ad_models/README.md` 7ag。
- 本轮未跑 CARLA/GPU；只读 README/LICENSE/config + CPU 静态检查。

### Round 66（本轮新增：SafeDriveVLA action assets/padding）

- 读取 `STATE.md` / `SUMMARY.md` 后，检查 SafeDriveVLA `action_codebook.pkl` / `action_anchors.npz` / `agent_safedrive.py` padding。
- 事实：
  - codebook 2048×3，hz=4.0/dt=0.25；anchors 6×5×3，rollout=5/dt_wm=0.5；
  - VLA horizon=10 × 0.25s = world-model 5 × 0.5s = **2.5s**；
  - zero action 是 **index 1089**，不是 0；codebook[0] 是 ~2m/step 的前进动作；
  - `agent_safedrive.py` 用 `indices += [0] * ...` 补齐缺失 token；10 个缺失会生成 **20.04m** 前向轨迹、速度目标约 **8.02m/s**，不是停车；
  - `rollout_xy()` 的非法 index 也映射到 0（前进）。
- 新增/扩展 CPU-only `test_safedrivevla_assets.py`：资产 shape、时间对齐、zero action、padding 20.04m/8.02m/s、源代码回退。
- 结论：这是上游 safety bug；S7 adapter 必须用 zero action index 1089 补齐，或缺失/异常时停止/后备；不要直接用 `rollout_xy` 默认行为。
- 详见 `SAFEDRIVEVLA_PADDING_BUG.md`、`experiments/ad_models/README.md` 7ah。
- 本轮未跑 CARLA/GPU；纯 CPU 资产/代码检查。

### Round 67（本轮新增：SafeDriveVLA checkpoint 依赖/dtype）

- 读取 `STATE.md` / `SUMMARY.md` 后，检查 SafeDriveVLA released checkpoint 依赖、Baseline 配置、predictor 路径、dtype。
- 事实：
  - 全量 `safedrive_vla` 需要 InternVL3-1B-HF（固定 revision）+ V-JEPA2 ViT-L `vitl.pt` + world-model predictor `latest.pt`；
  - `baseline_mode` 去掉 world model，保留 mode token；`baseline` 再去掉 mode token；
  - 训练配置 predictor 路径是 `work_dirs/world_model/latest.pt`，发布文档是 `ckpts/safedrive-vla/world_model/latest.pt`；smoke 前必须核对发布目录 `config.yaml`；
  - `WorldModelDreamer` 在 `predictor_ckpt=None` 时不会报错，会静默使用随机初始化 predictor；
  - VLM 是 bf16，但 frozen world model 在 `_apply()` 中强制 FP32，forward 也关闭 autocast；
  - `max_new_tokens=128`，world model 以 4Hz 更新（`frame_subsample=5`）。
- 新增 CPU-only `test_safedrivevla_checkpoint_deps.py`：checkpoint 矩阵、路径重写、predictor None 风险、dtype、128 token、4Hz。
- 结论：先核对 released config + 三份外部资产，再跑全量 smoke；显存紧张时可用 `baseline_mode` 做接口 smoke，但不能把它当论文主结果。
- 详见 `SAFEDRIVEVLA_CHECKPOINT_DEPS.md`、`experiments/ad_models/README.md` 7ai。
- 本轮未跑 CARLA/GPU；未下载权重。

### Round 68（本轮新增：CaRL CARLA 0.9.16 port surface）

- 读取 `STATE.md` / `SUMMARY.md` 后，检查 CaRL `CARLA/` 的版本、训练/eval 入口、两个 leaderboard fork 与官方 0.9.16 API。
- 事实：
  - CaRL 固定 CARLA 0.9.15（`setup_carla.sh`、`carla==0.9.15`、README）；
  - 训练用 `custom_leaderboard` + `env_agent.py`：依赖 `NextRoute`、3 参数 `setup(exp_folder, port, route_config)`、`--gym_port`；
  - 官方 0.9.16 leaderboard 没有 `NextRoute`，`AutonomousAgent.setup` 只收 1 个参数；
  - eval 用 `original_leaderboard` + `eval_agent.py`：`Track.MAP`、无传感器、只用到 `get_hero_actor/get_map/get_all_actors`，三者在 0.9.16 都存在；
  - 官方 0.9.16 evaluator 只传 `setup(path)`，CaRL eval agent 的 `route_index` 会保持 `None`；debug/录像路径拼接 `None` 会 TypeError。
- 新增 CPU-only `test_carl_carla_0916_port.py`：0.9.15 pin、NextRoute、gym_port、3 参数 setup、eval 路径、CDP API、setup 签名差异。
- 结论：**不要移植 CaRL 完整训练栈**；S5 教师采集优先在隔离 0.9.15 栈跑 CaRL eval。若 0.9.16 是硬约束，只试 eval-only，并 patch route_index。
- 详见 `CARL_0916_PORT.md`、`experiments/ad_models/README.md` 7aj。
- 本轮未跑 CARLA/GPU；只读源码/README + CPU 静态检查。

### Round 69（本轮新增：SparseDriveV2 + LinkVLA）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增两个 S7 相关模型：
  - **SparseDriveV2**（arXiv 2603.29163，ECCV 2026）：B2D DS 89.15/SR 70.00，ResNet-50，`bench2drive` 分支有代码/权重；6 相机 1600×900×0.44 + `bev` 512×512 + LiDAR transform；输出 `lat_reg_final` 15×2 + `lon_reg_final` 6；
  - **LinkVLA**（arXiv 2603.01441，CVPR 2026）：B2D DS 91.01/SR 74.55，单前视 InternVL2-1B，C2F 48ms（不含 CoT）；未找到官方代码/权重。
- 事实：
  - SparseDriveV2 的 6 相机/`bev`/硬编码 `lidar2cam/lidar2img` 仍需 fixed-rig 适配；LiDAR 只用于 pose transform，不读点云；
  - SparseDriveV2 `bench2drive` 分支根 LICENSE 是 MIT，`main` 是 Apache-2.0，license 不一致；
  - LinkVLA 单前视绕过 6V 缺口，但代码/权重未公开，48ms 不含 CoT；
  - 当前 S7 首选仍是 SafeDriveVLA（可跑、单前视）；SparseDriveV2 是 6V 接口完成后的强候选；LinkVLA 仅 watchlist。
- 新增 CPU-only `test_sparsedrivev2_contract.py`：6V/bev/LiDAR transform、15×2+6→6×2、license、Python/torch/mmcv 环境。
- 详见 `SPARSEDRIVEV2_NOTE.md`、`LINKVLA_NOTE.md`、`experiments/ad_models/README.md` 7ak/7al。
- 本轮未跑 CARLA/GPU；未下载权重。

### Round 70（本轮新增：Bench2Drive 0.0.4 validation 路线集）

- 读取 `STATE.md` / `SUMMARY.md` 后，解析 B2D 0.0.4 的 `bench2drive220.xml` 与 `bench2drive_0.0.4_val.xml`。
- 事实：
  - 两者各有 220 条，但 **route id 只有 2/220 重叠**（`4183`、`26990`）；
  - 旧集：44 场景 × 5 条，Town12/Town13 = 104/47；
  - 新 0.0.4 val：42 场景，1–12 条不等，Town12/Town13 = 130/41；
  - B2D 仓库默认分支已是 `0.0.4`，不是 `main`；
  - 0.0.4 表 SimLingo 86.55/70.45、LEAD 95.59/87.28；旧表 SafeDriveVLA 87.29、SparseDriveV2 89.15、LinkVLA 91.01，**不能直接横比**。
- 新增 CPU-only `test_b2d_004_val_overlap.py`：220/220、2 条重叠、town/scenario 分布、README/v004 关键行。
- 结论：S7 选型必须固定 route XML；同一 checkpoint 在同一 0.0.4 220 上重跑后才能重排。旧 220 结果只作为旧集内部参考。
- 详见 `BENCH2DRIVE_004_VAL.md`、`experiments/ad_models/README.md` 7am。
- 本轮未跑 CARLA/GPU；只读 XML/README + CPU 解析。

### Round 71（本轮新增：SimLingo 输出适配）

- 读取 `STATE.md` / `SUMMARY.md` 后，检查 SimLingo `agent_simlingo.py` / `DrivingAdaptor` / `config_simlingo_base.py` 的输出语义。
- 事实：
  - `pred_speed_wps` 是 **10×2 ego-frame 位置，0.25s 间隔**，覆盖 2.5s；
  - `pred_route` 是 **20×2 转向参考**，不是 6×2 轨迹；
  - `control_pid` 用 `speed_waypoints[0]`/`[2]` 估 desired speed（`one_second=4`、`half_second=2`）；
  - 6×2 适配：取 speed wps 索引 `[1,3,5,7,9]` 得 0.5–2.5s，再线性外推 3.0s；
  - 8m/s 匀速示例：2m/0.25s → 采样 4/8/12/16/20m，外推 24m。
- 新增 CPU-only `test_simlingo_output_adapter.py`：shape、0.5s 采样、3.0s 外推、route 只作转向、sign 保持。
- 结论：SimLingo 输出 trajectory 适配已完成 CPU 检查；输入侧 FOV110/裁剪/dynamic preprocess 仍需 smoke。SimLingo 仍是 baseline，不是 S7 首选。
- 详见 `SIMLINGO_OUTPUT_ADAPTER.md`、`experiments/ad_models/README.md` 7an。
- 本轮未跑 CARLA/GPU；只读源码 + CPU 检查。

### Round 72（本轮新增：SparseDriveV2 fixed-rig 标定）

- 读取 `STATE.md` / `SUMMARY.md` 后，检查 fixed-rig 6 相机与 SparseDriveV2 B2D 的相机名/FOV/K/外参。
- 事实：
  - 6 个相机名完全匹配（顺序不同，可按 name 重排）；
  - fixed-rig 前/侧 FOV≈64.3–65.0，SparseDriveV2 用 70；后视 fixed-rig≈89.3，SparseDriveV2 用 110；
  - fixed-rig fx：前/侧≈1256–1273，后视≈809；SparseDriveV2：前/侧 1142.5，后视 560.2；
  - 后视 fx 差约 44%，FOV 差约 20.7°；
  - fixed-rig 无 512×512 FOV50 `bev`；SparseDriveV2 必须合成；
  - `lidar2ego`/`lidar2cam` 也要按 fixed-rig 外参替换。
- 新增 CPU-only `test_sparsedrivev2_fixed_rig_calib.py`：6/6 名称、FOV/K 表、lidar2img 3×4、bev 缺失。
- 结论：SparseDriveV2 不是 6V drop-in；先做 fixed-rig 标定/投影 smoke，再上 CARLA。FOV 分布差异是精度风险。
- 详见 `SPARSEDRIVEV2_FIXED_RIG_CALIB.md`、`experiments/ad_models/README.md` 7ao。
- 本轮未跑 CARLA/GPU；只读 JSON/源码 + CPU 检查。

### Round 73（本轮新增：S7 FOV mismatch）

- 读取 `STATE.md` / `SUMMARY.md` 后，量化 fixed-rig 与 S7 候选的 FOV 差异。
- 事实：
  - fixed-rig 前/侧 FOV **64.31–64.96°**，后视 **89.34°**；
  - SafeDriveVLA / SimLingo 前视 **110°**；20m 处水平覆盖 **57.13m vs 25.27m = 2.26×**；
  - SparseDriveV2 / ORION / MindDrive / Orion-Lite 前/侧 **70°**，20m 覆盖 **28.01m = 1.11×**；
  - 后视 110° vs 89.34°，覆盖 **57.13m vs 39.54m = 1.44×**；
  - resize 不改变 FOV，crop 只会更窄；fixed-rig 没有 110° 前视。
- 新增 CPU-only `test_s7_fov_mismatch.py`：fixed-rig FOV、模型 FOV、20m 覆盖、2.26×/1.11×/1.44×。
- 结论：SafeDriveVLA/SimLingo 的“单前视”优势仍受 110° vs 64.56° 大分布差影响；SparseDriveV2/ORION 的 front/side 70° 更接近 fixed-rig。S7 选择要同时看 FOV + 6V 接口 + 分数/延迟。
- 详见 `S7_FOV_MISMATCH.md`、`experiments/ad_models/README.md` 7ap。
- 本轮未跑 CARLA/GPU；只读 JSON/源码 + CPU 计算。

### Round 74（本轮新增：SparseDriveV2 BEV gap）

- 读取 `STATE.md` / `SUMMARY.md` 后，检查 SparseDriveV2 `bev` 与 fixed-rig/SDK 现有 BEV。
- 事实：
  - SparseDriveV2 `bev`：512×512 RGB、FOV50、z=50、pitch=-90；
  - fixed-rig JSON 无 `bev`；
  - SDK `ivfc_bev`：**(6,256,256) float32**，`camera_occupancy/camera_depth/camera_valid` 等；
  - SDK `bev.py`：256×256、4 px/m、1ch LiDAR histogram；
  - 三者形状/语义不兼容，不能改名/reshape 复用。
- 新增 CPU-only `test_sparsedrivev2_bev_gap.py`：512 vs 256、RGB vs 6ch float、fixed-rig 无 bev。
- 结论：SparseDriveV2 需要新增 512×512 RGB BEV 渲染器，或改模型去掉 `bev`；这是第三个独立 blocker（6V 接口、FOV/K、bev）。
- 详见 `SPARSEDRIVEV2_BEV_GAP.md`、`experiments/ad_models/README.md` 7aq。
- 本轮未跑 CARLA/GPU；只读源码/JSON + CPU 检查。

### Round 75（本轮新增：SparseDriveV2 输出坐标系）

- 读取 `STATE.md` / `SUMMARY.md` 后，检查 `lat_reg_final` 的坐标轴顺序与 AutoMoT 转换。
- 事实：
  - stage2 `path_mode="ego"`；
  - `get_future_waypoints(mode="ego")` 里 `xy = next2cur_lidar[[1,0],3]`，`xy[0] *= -1` → `[left, forward]`；
  - `control_pid()` 的 `angle = 90 - atan2(aim[1], aim[0])` 只有 `aim[0]=lateral, aim[1]=forward` 才成立；
  - 所以 `lat_reg_final` 是 **15×2 [lateral, forward]**，不是 [forward, lateral]；
  - AutoMoT 需要 `[forward, lateral] = [lat[:,1], -lat[:,0]]`（左/右符号仍待单帧 smoke）。
- 新增 CPU-only `test_sparsedrivev2_output_frame.py`；修正 `test_sparsedrivev2_contract.py` 的换轴/重采样。
- 结论：若把 raw 15×2 直接当 AutoMoT [forward, lateral]，轨迹会旋转 90°；这是 SparseDriveV2 adapter 的必须修正项。
- 详见 `SPARSEDRIVEV2_NOTE.md`、`experiments/ad_models/README.md` 7ar。
- 本轮未跑 CARLA/GPU；只读源码 + CPU 检查。

### Round 76（本轮新增：SparseDriveV2 速度单位）

- 读取 `STATE.md` / `SUMMARY.md` 后，确认 `lon_reg_final` 的单位与积分方式。
- 事实：
  - `get_vel_seq()`：`vel = dist / (end - start)`，`end-start=0.5s`；
  - 因此 `lon_reg_final` 是 **m/s**，不是位移/累计距离；
  - 6 个值对应 0.5s 间隔；距离 = `cumsum(speed * 0.5)`；
  - `control_pid` 直接把 `lon_reg_final[0]` 当 m/s 目标，与 `speed` 比较。
- 新增 CPU-only `test_sparsedrivev2_speed_units.py`：`vel=dist/0.5`、6×5m/s → 15m、PID m/s。
- 结论：之前的“0.5s 速度积分”假设确认成立；不要当位移或累计距离。左/右符号仍是独立 sign smoke。
- 详见 `SPARSEDRIVEV2_NOTE.md`、`experiments/ad_models/README.md` 7as。
- 本轮未跑 CARLA/GPU；只读源码 + CPU 检查。

### Round 77（本轮新增：SimLingo 输入预处理）

- 读取 `STATE.md` / `SUMMARY.md` 后，检查 SimLingo 的 JPEG20、BGR→RGB、底部 30% 裁剪、InternVL2 dynamic preprocess。
- 事实：
  - fixed 1600×900 → 裁 30% → 1600×630（aspect 2.54）→ target ratio (2,1) → 2 张 896×448；
  - training 1024×512 → 裁 30% → 1024×359（aspect 2.85）→ 同样 (2,1) → 2 张 896×448；
  - `use_global_img=False` → 无 thumbnail；若 True 会多一张 448×448；
  - FOV 仍是 fixed-rig 64.56° vs SimLingo 110°；resize/crop 不能加宽。
- 新增 CPU-only `test_simlingo_input_preprocess.py`：裁剪、ratio、tiles、FOV。
- 结论：输入 tensor 形状兼容，FOV 才是硬 blocker；SimLingo 仍只是 baseline。
- 详见 `SIMLINGO_INPUT_PREPROCESS.md`、`experiments/ad_models/README.md` 7at。
- 本轮未跑 CARLA/GPU；只读源码 + CPU 检查。

### Round 78（本轮新增：LEAD/TFv6 传感器 rig gap）

- 读取 `STATE.md` / `SUMMARY.md` 后，检查 LEAD/TFv6 的 `av_sensor_setup()` 与 fixed-rig。
- 事实：
  - LEAD 期望 **2 LiDAR**：同一位置 `[0,0,2.5]`，yaw -90/-270；
  - LEAD 期望 **4 radar**：x=±2.6、z=0.60，yaw -45/45/135/225；
  - fixed-rig 实际 **1 LiDAR**：`LIDAR_TOP` x≈-0.45、z≈1.81、yaw≈-0.12°；
  - fixed-rig 实际 **5 radar**：x≈2.018/1.028/-1.956，位置/yaw 都不同；
  - S7 学生不是 drop-in；S5 教师不受影响（特权 BEV/场景控制，传感器只记录）。
- 新增 CPU-only `test_lead_tfv6_sensor_gap.py`：2L vs 1L、4R vs 5R、LiDAR/radar 位置/yaw。
- 结论：LEAD/TFv6 作为 S5 教师继续可用；作为 S7 学生适配成本高，不优先。
- 详见 `LEAD_TFV6_SENSOR_GAP.md`、`experiments/ad_models/README.md` 7au。
- 本轮未跑 CARLA/GPU；只读源码/JSON + CPU 检查。

### Round 79（本轮新增：SparseDriveV2 lidar2ego）

- 读取 `STATE.md` / `SUMMARY.md` 后，检查 SparseDriveV2 硬编码 `lidar2ego` 与 fixed-rig `LIDAR_TOP`。
- 事实：
  - SparseDriveV2 硬编码 `lidar2ego` 平移 `(-0.39,0,1.84)`、yaw **-90°**；
  - fixed-rig `LIDAR_TOP` 平移 `(-0.4499,0,1.8068)`、yaw **-0.12°**；
  - 差：dx≈0.060m、dz≈0.033m、dyaw≈89.9°；
  - `lidar2ego` 参与 `ego2global/global2ego`，不替换会让 ego/route 方向错 90°；
  - 必须用 `T_actor_from_sensor_carla`，并与 `fixed_rig_lidar2img.json` 保持一致。
- 新增 CPU-only `test_sparsedrivev2_lidar2ego.py`：硬编码 vs rig、平移/yaw 差、替换矩阵。
- 结论：SparseDriveV2 fixed-rig 适配新增一个纯 CPU 可修的 90° 错误；不修就不能上 CARLA。
- 详见 `SPARSEDRIVEV2_LIDAR2EGO.md`、`experiments/ad_models/README.md` 7av。
- 本轮未跑 CARLA/GPU；只读源码/JSON + CPU 检查。

### Round 80（本轮新增：Bench2Drive-Speed 环境）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **Bench2Drive-Speed** 环境调研。
- 事实：
  - 2,100 CARLA scenarios；target speed（km/h）+ overtake/follow；
  - License **CC-BY-NC-ND**：只能评测/研究，不能衍生/再分发/混训练；
  - `get_planned_speed()` 返回最近 `SpeedPlanNode` 的 km/h 或 `None`；
  - `set_overtake(bool)` / `do_overtake`；
  - `route_speed.py` 的 `speed_config.start/end` 是归一化路线比例，默认 30 km/h；
  - TCP-Speed 把 km/h → m/s（/3.6）、再 /12 归一化；
  - S7 `ModelInput` 只有当前 `speed`（m/s），没有 `target_speed`/`overtake`，接入需扩展。
- 新增 CPU-only `test_b2d_speed_contract.py`：README/接口/route_speed/TCP/ModelInput gap。
- 结论：Bench2Drive-Speed 是 S7 速度可控性的评测协议，但 license 限制强；短期不影响模型选择。
- 详见 `BENCH2DRIVE_SPEED_NOTE.md`、`experiments/ad_models/README.md` 7aw。
- 本轮未跑 CARLA/GPU；只读源码/README + CPU 检查。

### Round 81（本轮新增：BLUE 论文）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **BLUE** 论文调研。
- 事实：
  - Bosch Research，arXiv 2606.08684，EMNLP 2026；
  - SimLingo 系单前视 VLA + **0.11M 参数 MLP gate**；
  - gate 按帧决定是否激活语言生成，否则直接出 waypoint；
  - B2D **DS 90.58 / SR 76.18**（leaderboard 表；项目页 76.2% SR）；
  - Longest6 v2 DS 36；2.54× 推理加速；相对 backbone +8.9% SR；
  - 代码/权重“will be fully released”，截至 2026-12-12 **未发布**。
- 结论：BLUE 是强单前视候选，但 paper-only；不能替代 SafeDriveVLA 做 smoke。FOV 很可能仍是 SimLingo 110°，fixed-rig 64.56° 风险仍在。
- 详见 `BLUE_NOTE.md`、`experiments/ad_models/README.md` 7ax。
- 本轮未跑 CARLA/GPU；只读论文/项目页。

### Round 82（本轮新增：LEAD/TFv6 训练可行性）

- 读取 `STATE.md` / `SUMMARY.md` 后，检查 LEAD/TFv6 CARLA 训练配置与 3090 可行性。
- 事实：
  - CARLA 模式 **31 epochs**，非 debug **batch 64**；
  - **bf16**、`torch.compile`、`channel_last`、`prefetch=16`、无 ZeRO；
  - 既有全量训练记录 **4×H100 80GB = 320GB**；
  - 3090 24GB 的 memory-only batch proxy ≈ **4.8**；
  - 31 epochs × 8,930 routes = **276,830 route-epochs**。
- 新增 CPU-only `test_lead_tfv6_train_feasibility.py`：配置值、聚合显存、batch proxy、route-epochs。
- 结论：3090 只适合推理/小规模子集微调，不适合全量训练；LEAD 仍优先作为 S5 教师。
- 详见 `LEAD_TFV6_TRAIN_FEASIBILITY.md`、`experiments/ad_models/README.md` 7ay。
- 本轮未跑 CARLA/GPU；只读配置 + CPU 估算。

### Round 83（本轮新增：Bench2Drive Dev10）

- 读取 `STATE.md` / `SUMMARY.md` 后，解析 Dev10 与旧/新 220 的 route id。
- 事实：
  - Dev10 共 **10 条**；
  - 旧 `bench2drive220.xml` 重叠 **10/10**；
  - 新 `bench2drive_0.0.4_val.xml` 重叠 **0/10**；
  - Dev10 是旧 220 的快速 ablation 子集，不能替代 0.0.4 val。
- 新增 CPU-only `test_b2d_dev10_overlap.py`：10 条 id、旧/新重叠。
- 结论：S7 若固定 0.0.4，必须另选 10 条子集或跑完整 220；不能复用 Dev10。
- 详见 `BENCH2DRIVE_DEV10.md`、`experiments/ad_models/README.md` 7az。
- 本轮未跑 CARLA/GPU；只读 XML + CPU 检查。

### Round 84（本轮新增：SparseDriveV2 BEV 接口）

- 读取 `STATE.md` / `SUMMARY.md` 后，检查 `ModelInput`/remote 是否有 512×512 RGB 俯视 `bev` 字段。
- 事实：
  - `bev_rgb` 是**前视 RGB**，remote 编码为 [384,1024,3]，给 AutoMoT BEV encoder；
  - `lidar_bev` 是 (1,256,256)；
  - `ivfc_bev_grid` 是 (6,256,256) occupancy/depth/valid；
  - 没有 `bev_image`/`bev_camera`/top-down 字段；
  - SparseDriveV2 需要 512×512 RGB FOV50 俯视 `bev`。
- 新增 CPU-only `test_sparsedrivev2_bev_interface.py`：字段/形状/语义 gap。
- 结论：`bev` 不是模型 adapter 能单独解决的，必须新增 `ModelInput` 字段 + remote 协议，或改模型去掉 `bev`。
- 详见 `SPARSEDRIVEV2_BEV_INTERFACE.md`、`experiments/ad_models/README.md` 7ba。
- 本轮未跑 CARLA/GPU；只读 SDK/源码 + CPU 检查。

### Round 85（本轮新增：GraphPilot × SimLingo）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **GraphPilot** 论文/代码调研。
- 事实：
  - WACV 2027，arXiv 2511.11266，Apache-2.0；
  - 训练时注入 ego-centric CARLA scene graph（SG10），测试时用未修改的 SimLingo agent，**零测试时开销**；
  - SimLingo B2D **DS 87.4→88.9 / SR 0.72→0.73**；
  - `graphpilot` 包 + SimLingo `training.patch` + `scene_graph_fine_tuning.yaml`；
  - 需要 SimLingo fine-tune + CARLA scene graph；**没有预训练 SG10 checkpoint**；
  - FOV 仍是 SimLingo 110°，fixed-rig 64.56° 风险不变。
- 新增 CPU-only `test_graphpilot_contract.py`：license/结果/SG10/patch/API。
- 结论：GraphPilot 是 SimLingo 的训练增强路线，不是新推理后端；可进训练增强 watchlist，优先级低于 SafeDriveVLA/SparseDriveV2 smoke。
- 详见 `GRAPHPILOT_NOTE.md`、`experiments/ad_models/README.md` 7bb。
- 本轮未跑 CARLA/GPU；只读 README/patch/代码 + CPU 检查。

### Round 86（本轮新增：SparseDriveV2 标定包）

- 读取 `STATE.md` / `SUMMARY.md` 后，把 fixed-rig K/lidar2cam/lidar2img/lidar2ego 打包成 SparseDriveV2 格式。
- 产物：`experiments/ad_models/sparsedrivev2_fixed_rig_calib.json`；
- 事实：
  - 6 相机按 SparseDriveV2 顺序；
  - `cam_intrinsic` 3×3、`lidar2cam` 4×4、`lidar2img` 3×4；
  - `K4 @ lidar2cam == lidar2img`，max diff 0；
  - `lidar2ego` 与 rig `LIDAR_TOP` 完全一致；
  - **不包含 512×512 RGB `bev`**。
- 新增 `build_sparsedrivev2_fixed_rig_calib.py` + `test_sparsedrivev2_calib_package.py`。
- 结论：标定包可替换 agent 的 K/lidar2cam/lidar2img/lidar2ego；但 FOV/bev/6V 接口/换轴仍需处理。
- 详见 `SPARSEDRIVEV2_CALIB_PACKAGE.md`、`experiments/ad_models/README.md` 7bc。
- 本轮未跑 CARLA/GPU；只读 JSON + CPU 打包/校验。

### Round 87（本轮新增：S5 construction 类型代理）

- 读取 `STATE.md` / `SUMMARY.md` 后，实现并测试 S5 `trafficcone01`/`streetbarrier` 到 LEAD construction cone/warning 的代理映射。
- 事实：
  - S5 类型：`trafficcone01` → cone，`streetbarrier` → warning；
  - 代理距离 = cone/warning 距离均值；
  - 35m 在 (25,50) 内，speed_limit 50 → target 10；
  - 只有 cone 或只有 warning → `inf` → 不减速；
  - 20m/60m/25m/50m 不触发。
- 新增 CPU-only `test_s5_construction_proxy.py`：类型集合、距离、25–50m 减速。
- 结论：teacher-side 类型映射足以让距离/减速逻辑工作；不需改 prop 名字/123D 标签；仍需 CARLA 运行时确认。
- 详见 `S5_CONSTRUCTION_PROXY.md`、`experiments/ad_models/README.md` 7bd。
- 本轮未跑 CARLA/GPU；只读源码 + CPU 逻辑检查。

### Round 88（本轮新增：SparseDriveV2 `bev` 仅可视化）

- 读取 `STATE.md` / `SUMMARY.md` 后，对 SparseDriveV2 `bench2drive` 完整源码做 `bev_img` 消费者扫描。
- 事实：
  - 完整源码只有 2 处 `bev_img`：agent 写入 + `BEVCamRender` 读取；
  - `model/`、`dataset/`、`configs/` 对 `bev_img`/`bev2img`/`bev_intrinsic`/`bev_extrinsic` 引用数为 **0**；
  - `BEVCamRender` 由 `plot_choices["bevcam_pred"]` 门控；关闭后不读 `bev_img`；
  - 当前 agent 仍无条件读 `input_data['bev']` 并写 `results["bev_img"]`，隔离 fork 需加 `use_bev_cam` guard；
  - `bev` 相机 512×512、fx=548.994、FOV50、z=50、pitch=-90，只是可视化 framing。
- 新增 CPU-only `test_sparsedrivev2_bev_vis_only.py`：完整快照 grep + 门控 + guard 模拟 + FOV。
- 结论：**不需要新增 `ModelInput.bev_image`，也不需要 512×512 相机**；SparseDriveV2 剩余适配为 6V 接口、FOV/K、`lidar2ego`、输出换轴/速度/6×2、license。原 `SPARSEDRIVEV2_BEV_INTERFACE.md` 的“必须扩协议/改模型”结论已被修正。
- 详见 `SPARSEDRIVEV2_BEV_VIS_ONLY.md`、`experiments/ad_models/README.md` 7be。
- 本轮未跑 CARLA/GPU；只读完整源码快照 + CPU 扫描。

### Round 89（本轮新增：SparseDriveV2 no-BEV patch）

- 读取 `STATE.md` / `SUMMARY.md` 后，把 Round 88 的结论落成最小隔离 patch。
- 产物：`experiments/ad_models/sparsedrivev2_nobev.patch`、`test_sparsedrivev2_nobev_patch.py`。
- 改动：
  - `self.use_bev_cam = False`；
  - `bevcam_pred = self.use_bev_cam`；
  - `if IS_BENCH2DRIVE and self.use_bev_cam:` 才请求 `bev`；
  - `tick()` 只在 guard 内读 `input_data['bev']`；
  - `run_step()` 只在 guard 内写 `bev_img/bev2img/bev_extrinsic/bev_intrinsic`。
- CPU-only 校验：patch 干净应用；文本 + AST 检查通过；行数 +8；其余逻辑不变。
- 结论：fixed-rig 可去掉 512×512 FOV50 `bev` 相机；SparseDriveV2 剩余适配为 6V 接口、FOV/K、`lidar2ego`、输出换轴/速度/6×2、license。**未跑 CARLA，运行时仍需 smoke。**
- 详见 `SPARSEDRIVEV2_NOBEV_PATCH.md`、`experiments/ad_models/README.md` 7bf。
- 本轮未跑 CARLA/GPU；只读 agent + CPU patch/AST 校验。

### Round 90（本轮新增：SpaceDrive / BEVDriver）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增两个 VLM 驾驶模型的代码/契约检查。
- **SpaceDrive**（CVPR 2026，arXiv 2512.10719，MIT，7B）：
  - 论文声称 Bench2Drive 闭环 **DS 78.02**；
  - 公开仓库只有 **nuScenes 开环**训练/评测代码；`tree_paths.txt` 无 `leaderboard/`、`team_code/`、`bench2drive/`、`carla/`；
  - 环境 Python3.9 + torch2.1.1 + mmcv-full1.7.2 + CUDA11.8；
  - 权重 7B HF；无 B2D agent，不能直接跑 IVFC/S7。
- **BEVDriver**（IROS 2025，Apache-2.0）：
  - CARLA **0.9.10.1** + LangAuto，不是 Bench2Drive；
  - 4 相机 FOV100（front 1200×900；left/right/rear 400×300）+ 1 LiDAR + IMU/GNSS/SPEED，无 radar；
  - Llama-7B；fixed-rig 是 6V 1600×900 FOV64.3–65.0，4V→6V、FOV100→64.5、0.9.10.1→0.9.16 多重差异；
  - 不作为 S5 教师/S7 首选，只参考 BEV+LLM 思路。
- 新增 CPU-only `test_spacedrive_bevdriver_contract.py`：license/版本/传感器/仓库路径。
- 结论：两者都进 watchlist；不改变 S7 顺序（SafeDriveVLA → SparseDriveV2 → Orion-Lite/MindDrive/ORION → SimLingo）。
- 详见 `SPACEDRIVE_BEVDRIVER_NOTE.md`、`experiments/ad_models/README.md` 7bg。
- 本轮未跑 CARLA/GPU；只读 README/docs/agent + CPU 扫描。

### Round 91（本轮新增：SparseDriveV2 输出适配）

- 读取 `STATE.md` / `SUMMARY.md` 后，核对 SparseDriveV2 planning 输出配置与 decoder。
- 关键事实：
  - `lat_fut_ts=15`，`lat=dict(interval=1, num_pts=15, anchor="path_1m_pts_15_*")`；
  - `lat_reg_final` 是 **15 个 1m 间隔的空间路径点** `[lateral, forward]`，不是 15 个时间点；
  - `lon_fut_ts=6`，`time_points` 为 0.5s 间隔；`lon_reg_final` 是 **6 个 m/s 速度**；
  - `pid_controller.py` 直接读这两个 key。
- 正确转换：换轴/符号 `[forward, lateral]=[lat[:,1], -lat[:,0]]` → 前置 ego 原点 → `d_k=cumsum(v*0.5)` → 在路径上按距离插值（超出 15m 线性外插，匹配上游 `interp_traj.py`）。
- 新增 `sparsedrivev2_output_adapter.py` + `test_sparsedrivev2_output_adapter.py`：
  - 直路 5m/s → 2.5..15m；
  - 零速 → 原点；
  - 20m/s → 10..60m 外插；
  - 变速/曲线与上游逐点一致；
  - 形状错误抛 `ValueError`。
- 结论：15×2 + 6 speed → 6×2 @0.5s **不能直接 15→6 降采样**；参考实现已就绪。**未跑 CARLA，左/右符号/控制一致性仍待 smoke。**
- 详见 `SPARSEDRIVEV2_OUTPUT_ADAPTER.md`、`experiments/ad_models/README.md` 7bh。
- 本轮未跑 CARLA/GPU；只读配置/decoder + CPU 实现/校验。

### Round 92（本轮新增：MemoryDrivoR / DrivoR）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **MemoryDrivoR**（NeurIPS 2026，AGPL-3.0）代码/契约检查。
- 事实：
  - 有真实 CARLA/Bench2Drive agent（`bench2drive/scripts/b2d/drivor_b2d_agent.py`）和 checkpoint；
  - B2D 论文 **DS 34.7 / SR 9.5**；base DrivoR* **61.0 / 30.5**；
  - 4 相机：front/left/right FOV70，back FOV110；无 LiDAR/radar/map；TOP_DOWN 是 debug；
  - checkpoint 310.1MB，memory bank **22.2GB**；
  - 环境 Python3.10 + CARLA + Bench2Drive/Bench2DriveZoo。
- 性质：**审计基线**，用历史记忆而非当前场景；论文目标是证明 benchmark 可被记忆刷分，不是生产模型。
- 结论：**AGPL-3.0 + 低 B2D + 22.2GB memory bank + 4V/FOV70-110**，只进 watchlist；不是 S7/S5 候选。
- 新增 CPU-only `test_memorydrivor_contract.py`：license/指标/传感器/路径。
- 详见 `MEMORYDRIVOR_NOTE.md`、`experiments/ad_models/README.md` 7bi。
- 本轮未跑 CARLA/GPU；只读 README/docs/agent + CPU 扫描。

### Round 93（本轮新增：S7 6V 相机包原型）

- 读取 `STATE.md` / `SUMMARY.md` 后，核对 SDK `Observation`/`ModelInput`/remote 的相机字段。
- 事实：
  - `Observation.cameras: dict[str, np.ndarray]` **已存在**；
  - `ModelInput` 只有 `rgb_sequence`/`bev_rgb`/`lidar_bev`，**没有 `cameras`**；
  - remote payload 也没有 6V 相机字段。
- 新增 `sparsedrivev2_camera_bundle.py` + `test_sparsedrivev2_camera_bundle.py`：
  - 6 路 JPEG20 + 每路 K 3×3 / lidar2img 3×4 + 帧元数据；
  - 二进制容器（magic + header + meta JSON + 长度前缀 JPEG），无 base64；
  - fixed-rig 顺序 `FRONT/FRONT_RIGHT/FRONT_LEFT/BACK/BACK_LEFT/BACK_RIGHT`；
  - 随机噪声图 6 路 payload 1.68MB，metadata overhead 2448B；
  - K/lidar2img/JPEG roundtrip、重复/损坏/截断拒绝。
- 结论：采集侧 `Observation.cameras` 已有；缺口只在 `ModelInput` + remote。原型可作为 `cameras` 字段/二进制 payload 的参考实现，**本轮未改 SDK**。
- 详见 `S7_CAMERA_BUNDLE_PROTO.md`、`experiments/ad_models/README.md` 7bj。
- 本轮未跑 CARLA/GPU；只读 contracts/remote + CPU 编码/解码校验。

### Round 94（本轮新增：AlignDrive）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **AlignDrive**（NeurIPS 2026，MIT）代码/契约检查。
- 事实：
  - B2D **DS 89.07 / SR 73.18 / Efficiency 212.07 / Comfort 16.86**（论文，Think2Drive expert 组）；
  - 6 相机 1600×900：front/left/right/back-left/back-right FOV70，back FOV110；LiDAR 仅 pose（`use_lidar=False`）；IMU/GNSS/SPEED；
  - 另有 512×512 FOV50 BEV debug 相机，agent 只用于保存可视化；
  - 输出 **15×2 @ 2m/5Hz**（`spatial_interval_2_traj`/`temporal_interval_2_traj`），控制只用前 **6** 个；**不是 6×2 @0.5s**；
  - CARLA **0.9.15**、Python **3.8**、mmdet 2.28.2、PyTorch/MMCV/FlashAttention 单独安装；
  - checkpoint 为 Google Drive 链接，大小/3090 显存/延迟**未实测**。
- 与 fixed-rig：6V 名字匹配，但 FOV70 vs 64.3–65.0、后视 110 vs 89.3；front x0.80 vs 0.307、back x-2.0 vs -1.365、z1.60 vs 1.48–1.55。
- 结论：**MIT + 6V + 89.07/73.18**，是新的 S7 强候选；但需要输出 adapter（2m/5Hz→6×2 @0.5s）、6V 接口、FOV/K/`lidar2ego`，并先做 checkpoint/VRAM smoke。
- 新增 CPU-only `test_aligndrive_contract.py`：license/指标/传感器/输出/安装。
- 详见 `ALIGNDRIVE_NOTE.md`、`experiments/ad_models/README.md` 7bk。
- 本轮未跑 CARLA/GPU；只读 README/docs/agent/config + CPU 扫描。

### Round 95（本轮新增：AlignDrive 输出适配）

- 读取 `STATE.md` / `SUMMARY.md` 后，核对 AlignDrive planning 输出语义并实现 adapter。
- 关键事实：
  - `waypoints_timestep = temporal_stride / 10.0 = 0.2s`（5Hz）；
  - `waypoints` 在 closed-loop 下由差分再 `np.cumsum` 成 **15×2 绝对位置**；
  - 15 点 × 0.2s = **3.0s**；`valid_waypoints=6` 只是 PID 只用前 6 个；
  - 不是 SparseDriveV2 的 1m 空间路径，**不需要速度积分**。
- 正确转换：`[forward, lateral]=[wp[:,1], -wp[:,0]]` → 源时间 0.2..3.0s → 目标 0.5..3.0s → `np.interp`。
- 新增 `aligndrive_output_adapter.py` + `test_aligndrive_output_adapter.py`：
  - 5m/s → 2.5..15m；10m/s → 5..30m；零速 → 原点；
  - 横向 +1 → 输出 -1；曲线与手写插值一致；
  - 形状/超 horizon 抛 `ValueError`。
- 结论：AlignDrive 15×2 @5Hz → 6×2 @0.5s 用**时间插值**即可，不能复用 SparseDriveV2 的 speed-integration adapter。**未跑 CARLA，sign/位置 smoke 仍待做。**
- 详见 `ALIGNDRIVE_OUTPUT_ADAPTER.md`、`experiments/ad_models/README.md` 7bl。
- 本轮未跑 CARLA/GPU；只读 agent/module/config + CPU 实现/校验。

### Round 96（本轮新增：AlignDrive 环境兼容性）

- 读取 `STATE.md` / `SUMMARY.md` 后，核对 AlignDrive 的 `reference-environment.json` / `INSTALL.md` 与 SparseDriveV2 环境。
- 事实：
  - AlignDrive：Python **3.8.0**、torch **1.13.0+cu116**、torchvision **0.14.0+cu116**、mmcv-full **1.7.1**、mmdet **2.28.2**、flash-attn **2.3.2**（cu116/torch1.13/abiFALSE wheel）、CUDA **11.6**、CARLA **0.9.15**（cp38）；
  - SparseDriveV2：Python3.8、torch **2.0.1+cu118**、torchvision **0.15.2+cu118**、mmcv1.7.1；
  - 两者不能共用 env；flash-attn wheel 绑定 torch1.13/cu116，降级/混装会 import 失败；
  - `projects_sp/mmdet3d_plugin/ops` 需 CUDA11.6 编译；
  - checkpoint 是 Google Drive 链接，大小/3090 显存/延迟未实测。
- 新增 CPU-only `test_aligndrive_env.py`：版本/flash-attn/CARLA/与 SparseDriveV2 冲突。
- 结论：AlignDrive 必须独立 `aligndrive` conda env；不要 co-install 到 SparseDriveV2/SafeDriveVLA 的 torch2.x 环境。3090 推理可行但未实测。
- 详见 `ALIGNDRIVE_ENV.md`、`experiments/ad_models/README.md` 7bm。
- 本轮未跑 CARLA/GPU；只读 env JSON/INSTALL + CPU 扫描。

### Round 97（本轮新增：HiP-AD）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **HiP-AD**（ICCV 2025，Apache-2.0）代码/契约检查。
- 事实：
  - B2D **DS 86.77 / SR 69.09**（论文）；
  - 6 相机 1600×900：front/left/right/back-left/back-right FOV70，back FOV110；
  - **无 LiDAR/radar 传感器**（只用硬编码 `lidar2img/lidar2ego` 做几何）；IMU/GNSS/SPEED；512×512 BEV debug；
  - 输出 `plan_speed_5hz` **6×2 @5Hz（1.2s）** + `plan_spat_2m`；不是 6×2 @0.5s（3s）；
  - checkpoint 是 **GitHub release 直链** `hipad_stage2.pth`；
  - 环境 Python3.8 + torch1.13.0+cu117 + torchvision0.14.0+cu117 + mmcv1.7.1 + mmdet2.28.2 + flash-attn2.7.0.post2 + CARLA0.9.15。
- 与 fixed-rig：6V 名字匹配，但 FOV70 vs 64.3–65.0、后视 110 vs 89.3；front x0.80 vs 0.307、back x-2.0 vs -1.365。
- 结论：**Apache-2.0 + camera-only + 直链 checkpoint**，是 AlignDrive 的备用候选；但分数低约 2.3 DS / 4.1 SR，horizon 只有 1.2s，需要外推/适配。
- 新增 CPU-only `test_hipad_contract.py`：license/指标/传感器/输出/环境。
- 详见 `HIPAD_NOTE.md`、`experiments/ad_models/README.md` 7bn。
- 本轮未跑 CARLA/GPU；只读 README/requirements/agent/config + CPU 扫描。

### Round 98（本轮新增：HiP-AD 输出适配）

- 读取 `STATE.md` / `SUMMARY.md` 后，核对 HiP-AD `plan_speed_5hz` 输出语义并实现 adapter。
- 关键事实：
  - `plan_speed_5hz` 是 **6×2 绝对位置**，5Hz（0.2s），horizon **1.2s**；
  - `plan_spat_2m` 是另一条 2m 空间分支；PID 同时用两者；
  - 不是 6×2 @0.5s（3s）；后 1.8s 没有观测。
- 转换：`[forward, lateral]=[wp[:,1], -wp[:,0]]` → 前 1.2s 时间插值 → 后 1.8s 用最后一段常速度外推。
- 新增 `hipad_output_adapter.py` + `test_hipad_output_adapter.py`：
  - 5m/s → 2.5..15m；10m/s → 5..30m；零速 → 原点；
  - 横向 +1 → 输出 -1；曲线常速度外推；
  - 形状错误抛 `ValueError`。
- 结论：HiP-AD 只能做备用；前 1.2s 可信，后 1.8s 是外推；AlignDrive 的真实 3s 输出更优。**未跑 CARLA，sign/位置 smoke 仍待做。**
- 详见 `HIPAD_OUTPUT_ADAPTER.md`、`experiments/ad_models/README.md` 7bo。
- 本轮未跑 CARLA/GPU；只读 agent/config/pid + CPU 实现/校验。

### Round 99（本轮新增：S7 6V 环境矩阵）

- 读取 `STATE.md` / `SUMMARY.md` 后，把三个 6V 模型的依赖放在一张矩阵里核对。
- 事实：
  - 共同：Python3.8、CARLA0.9.15、mmcv-full1.7.1、mmdet2.28.2、numpy1.23.5；
  - SparseDriveV2：torch **2.0.1+cu118** / torchvision **0.15.2+cu118**，不需要 flash-attn（deformable_aggregation CUDA op）；
  - AlignDrive：torch **1.13.0+cu116** / torchvision **0.14.0+cu116** / flash-attn **2.3.2** / CUDA11.6；
  - HiP-AD：torch **1.13.0+cu117** / torchvision **0.14.0+cu117** / flash-attn **2.7.0.post2** / CUDA11.7。
- 结论：三套 torch/CUDA/FlashAttention 都不同，不能共用 conda env；必须一模型一环境，各自编译 CUDA ops。
- 新增 CPU-only `test_s7_6v_env_matrix.py`：版本/共同项/三套差异。
- 详见 `S7_6V_ENV_MATRIX.md`、`experiments/ad_models/README.md` 7bp。
- 本轮未跑 CARLA/GPU；只读 quick_start/reference-env/requirements + CPU 扫描。

### Round 100（本轮新增：Hydra-NeXt）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **Hydra-NeXt**（ICCV 2025）代码/契约检查。
- 事实：
  - B2D **DS 73.9 / SR 50.0**（论文）；
  - 6 相机 1600×900 FOV70/110；**无 LiDAR/radar**；IMU/GNSS/SPEED；512×512 BEV debug；
  - VAD 系；输出 `ego_fut_pred` **6×2** + `ctrl_waypoints` **15×2** + brake/throttle/steer 分类 + DP；
  - 权重 HF `Zzxxxxxxxx/HydraNeXt/hydra_next.pth`；
  - **License CC BY-NC-ND 4.0**：非商业、禁止衍生。
- 与 fixed-rig：6V 名字匹配，但 FOV70 vs 64.3–65.0、后视 110 vs 89.3；front x0.80 vs 0.307、back x-2.0 vs -1.365。
- 结论：**license 硬 blocker + 分数低于 6V 第一梯队 + 输出复杂**，只做 benchmark/reference，不进提交镜像，也不是 S7/S5 候选。
- 新增 CPU-only `test_hydra_next_contract.py`：license/指标/传感器/输出。
- 详见 `HYDRA_NEXT_NOTE.md`、`experiments/ad_models/README.md` 7bq。
- 本轮未跑 CARLA/GPU；只读 README/LICENSE/agent/config + CPU 扫描。

### Round 101（本轮新增：LEAD S5 construction patch）

- 读取 `STATE.md` / `SUMMARY.md` 后，把 Round 87 的 S5 类型代理落成 teacher fork patch。
- Patch 目标：`PCLA/pcla_agents/transfuserv6/lead/expert/expert_base.py::distance_to_construction_site()`。
- 改动：
  - cone 集合增加 `trafficcone01`/`trafficcone02`；
  - warning 集合增加 `streetbarrier`；
  - 保留原生 `constructioncone`/`trafficwarning` 和“两类都出现才返回均值”的规则。
- CPU-only 校验：
  - patch 干净应用，+7 行；
  - S5 cone+barrier 30/40m → 35m；
  - 原生类型仍 35m；只有 cone/只有 warning → `inf`；
  - `InvadingTurn` 场景 → `inf`。
- 结论：teacher fork 可触发 25–50m 减速分支；不改主 agent/官方 SDK/route XML/123D 标签。仍需 CARLA 运行时确认。
- 详见 `LEAD_CONSTRUCTION_PATCH.md`、`experiments/ad_models/README.md` 7br。
- 本轮未跑 CARLA/GPU；只读源码 + CPU patch/AST/行为校验。

### Round 102（本轮新增：LEAD S5 target-speed 分支）

- 读取 `STATE.md` / `SUMMARY.md` 后，核对 `expert.py` 的 ConstructionObstacle/Accident 目标速度分支。
- 关键事实：
  - `speed_limit` 是 **m/s**（`get_speed_limit()` km/h / 3.6）；
  - `>25 m/s`（>90 km/h）：25–50m → 10.0；
  - `>20 m/s`（>72 km/h）：25–45m → 7.5；
  - `else`（≤20 m/s，城市 30/50 km/h）：25–40m → **6.75**（`min_target_speed_limit`）。
- 修正：此前“35m → 10”的 CPU 测试假设 `speed_limit=50` **m/s**（180 km/h），不是 S5 城市限速；S5 50 km/h + 35m 应为 **6.75**；10.0 只在 >90 km/h。
- 影响：S5-0017 初始 gate 49.7m 在 50 km/h 下不在 25–40m 窗口，ego 接近到 <40m 才触发；运行时必须打印 `speed_limit`/distance/target speed。
- 新增 CPU-only `test_lead_target_speed_branch.py`：三档分支/开区间/城市 6.75。
- 结论：类型 patch 仍必要（否则 distance=inf），但不要用 10.0 作为 S5 城市场景的唯一期望。
- 详见 `LEAD_TARGET_SPEED_BRANCH.md`、`experiments/ad_models/README.md` 7bs。
- 本轮未跑 CARLA/GPU；只读源码 + CPU 逻辑校验。

### Round 103（本轮新增：LEAD S5 CONSTRUCTION_MESHES patch）

- 读取 `STATE.md` / `SUMMARY.md` 后，把 S5 类型兼容从 distance 扩展到 BEV 语义。
- 问题：`constants.CONSTRUCTION_MESHES` 只有 `constructioncone`/`trafficwarning`；S5 `trafficcone01/02` + `streetbarrier` 不进入 `ConeAndTrafficWarning` 语义增强。
- Patch：把 5 类加入 `CONSTRUCTION_MESHES`；保留原生类型；`EMERGENCY_MESHES`/`BIKER_MESHES` 不变。
- CPU-only 校验：
  - patch 干净应用，+6 行；
  - 集合精确匹配 5 类；
  - `expert_data.py` 仍消费 `constants.CONSTRUCTION_MESHES`。
- 结论：S5 props 可进入语义增强；与 distance patch 独立，建议 teacher fork 同时应用、分别验证。仍需 CARLA 可视化确认。
- 详见 `LEAD_CONSTRUCTION_MESHES_PATCH.md`、`experiments/ad_models/README.md` 7bt。
- 本轮未跑 CARLA/GPU；只读源码 + CPU patch/AST 校验。

### Round 104（本轮新增：DriveSuprim）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **DriveSuprim**（AAAI 2026，Apache-2.0）代码/论文检查。
- 事实：
  - NAVSIM v1 **PDMS 93.5**（ViT-L）、v2 **EPDMS 87.1**；V2-99 86.0、R34 83.1；
  - 论文报告 Bench2Drive **DS 83.02 / SR 60.00**；
  - 官方仓库只有 `navsim/agents/drivesuprim`，tree 无 `bench2drive/`、`team_code/`、`carla/`；
  - checkpoint 全是 NAVSIM（HF `alkaid-2000/DriveSuprim`）。
- 结论：**B2D 83.02/60.00 是 paper-only，公开代码没有 B2D/CARLA agent/checkpoint**；不能复现。只进 watchlist；可借鉴 coarse-to-fine trajectory selection/reranking 思路。
- 新增 CPU-only `test_drivesuprim_contract.py`：license/NAVSIM 指标/仓库路径/B2D paper-only。
- 详见 `DRIVESUPRIM_NOTE.md`、`experiments/ad_models/README.md` 7bu。
- 本轮未跑 CARLA/GPU；只读 README/LICENSE/tree + CPU 扫描。

### Round 105（本轮新增：S5 teacher patch 集成）

- 读取 `STATE.md` / `SUMMARY.md` 后，把 distance + CONSTRUCTION_MESHES + target-speed 三块放在同一临时 PCLA 副本里验证。
- 事实：
  - 两个 patch 可同时 `patch -p1`，无冲突；
  - S5 cone+barrier 30/40m → 35m；只有一类 → `inf`；
  - `CONSTRUCTION_MESHES` 精确 5 类；
  - 目标速度：50 km/h+35m → 6.75；30 m/s → 10.0；22 m/s → 7.5；50 km/h+45m → 不触发。
- 新增 CPU-only `test_s5_teacher_patch_integration.py`：临时副本应用两个 patch + AST/行为 + 目标速度分支。
- 结论：三块逻辑兼容，可一起做 S5 运行时验证；**未跑 CARLA**，仍需打印 speed_limit/distance/target speed 和语义可视化。
- 详见 `S5_TEACHER_PATCH_INTEGRATION.md`、`experiments/ad_models/README.md` 7bv。
- 本轮未跑 CARLA/GPU；只读源码 + CPU patch/AST/行为集成校验。

### Round 106（本轮新增：S7 6V ModelInput wrapper）

- 读取 `STATE.md` / `SUMMARY.md` 后，把相机 bundle 接到 SDK `ModelInput` 的过渡层。
- 产物：`s7_camera_model_input.py` + `test_s7_camera_model_input.py`。
- 事实：
  - `ModelInputWithCameras` 保留原 `ModelInput` 字段，附加 6 路 `CameraInput`；
  - `CameraInput` 含 name/width/height/K 3×3/lidar2img 3×4/BGR 图；
  - `add_cameras_to_payload` 只追加 `cameras` 二进制 blob（`ivfc_cam1`），不覆盖原 key；
  - fixed-rig 6 路 JPEG20 随机噪声 blob 1.68MB；无 `bev`。
- CPU-only 校验：原字段保持、6 路顺序/K/lidar2img/图像 shape、payload 合并、blob 解码。
- 结论：不改 SDK 也能把 6V 相机带到 backend；正式方案仍需 `ModelInput.cameras` + remote 字段。未跑 CARLA。
- 详见 `S7_CAMERA_MODEL_INPUT_WRAPPER.md`、`experiments/ad_models/README.md` 7bw。
- 本轮未跑 CARLA/GPU；只读 contracts/remote + CPU wrapper 校验。

### Round 107（本轮新增：ReCogDrive）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **ReCogDrive**（ICLR 2026，Apache-2.0）代码/论文检查。
- 事实：
  - 2B/8B VLM + 35M diffusion planner + DiffGRPO；
  - NAVSIM RL **PDMS 90.8（2B）/90.4（8B）**，IL 86.5；
  - 论文报告 Bench2Drive **DS 71.36 / SR 45.45**（Efficiency 138.18，Comfort 17.45）；
  - README 明确：**Bench2Drive training and closed-loop evaluation pipeline remains unreleased**；
  - tree 只有 `navsim/agents/recogdrive`，无 `bench2drive/`、`team_code/`、`carla/`；checkpoint 全 NAVSIM。
- 结论：**B2D 71.36/45.45 是 paper-only，不可从公开仓库复现**；只进 watchlist，不是 S7/S5 候选。若复现 B2D，README 建议参考 UniDriveVLA 训练/CARLA 评测配置。
- 新增 CPU-only `test_recogdrive_contract.py`：license/NAVSIM 指标/B2D paper-only/仓库路径。
- 详见 `RECOGDRIVE_NOTE.md`、`experiments/ad_models/README.md` 7bx。
- 本轮未跑 CARLA/GPU；只读 README/LICENSE/tree + CPU 扫描。

### Round 108（本轮新增：S7 6V pipeline smoke）

- 读取 `STATE.md` / `SUMMARY.md` 后，把 6V wrapper 接到 mock backend + 官方 controller，做一次纯 CPU 管线烟雾。
- 流程：SDK `ModelInput` → `wrap_model_input` 6 相机（K 3×3/lidar2img 3×4/BGR 900×1600）→ `Mock6VBackend` 返回 6×2 @0.5s + 20×2 route → `TrajectoryController.control()`。
- 结果：
  - `ModelInput` 字段保持；
  - 6 路相机顺序/形状正确；
  - controller 输出 `{throttle, brake, steer, reverse, hand_brake}`，throttle 0.100/brake 0/steer 0，全部 finite/in-bounds。
- 结论：6V **数据管线**无类型/形状 blocker；不代表模型精度/CARLA 闭环。**未跑 CARLA**。
- 新增 `test_s7_6v_pipeline_smoke.py`。
- 详见 `S7_6V_PIPELINE_SMOKE.md`、`experiments/ad_models/README.md` 7by。
- 本轮未跑 CARLA/GPU；只读 contracts/controller + CPU mock 烟雾。

### Round 109（本轮新增：S7 `ModelInputCameras` 子类字段）

- 读取 `STATE.md` / `SUMMARY.md` 后，把 `cameras` 从 wrapper 提升为 `ModelInput` 子类字段（不改 SDK）。
- 原型：`ModelInputCameras(ModelInput)` + `cameras: list[CameraInput] | None = None`；`from_model_input(base, bundle)` 复用第 106 轮 JPEG→BGR/K/lidar2img 校验。
- 结果：
  - `isinstance(x, ModelInput)` 为真；旧字段逐项相等；
  - 6 路相机顺序/K 3×3/lidar2img 3×4/BGR 900×1600 保持；
  - `dataclasses.replace(speed=6.0)` 返回子类且相机不丢；
  - `cameras=None` 时保持旧 `ModelInput` 默认行为。
- 结论：不改 SDK 也能让 6V backend 以 `ModelInput` 签名接收相机；remote 仍需 `cameras` blob，正式字段仍待 SDK 合并。**未跑 CARLA/GPU**。
- 新增 `s7_model_input_cameras_field.py`、`test_s7_model_input_cameras_field.py`。
- 详见 `S7_MODELINPUT_CAMERAS_FIELD.md`、`experiments/ad_models/README.md` 7bz。
- 本轮未跑 CARLA/GPU；只读 contracts + CPU dataclass 语义校验。

### Round 110（本轮新增：S7 remote cameras payload）

- 读取 `STATE.md` / `SUMMARY.md` 后，检查 `encode_model_input` / `add_cameras_to_payload` / `remote_model_service` 的真实 JSON 传输路径。
- 三个缺口：
  - `encode_model_input` 只读固定字段，`ModelInputCameras.cameras` 被丢弃；
  - `add_cameras_to_payload` 放原始 `bytes`，`json.dumps` 直接 `TypeError`；
  - 服务端 `decode_model_input` 静默忽略未知 `cameras`。
- 新增 JSON-safe envelope（`format=ivfc_cam1`、`encoding=base64`、`camera_order`、`frame_idx`、`timestamp`、`blob`）与 `decode_cameras_json`。
- CPU 往返：
  - 6 路 1600×900 JPEG20 原始 blob 1684.2 KiB；
  - base64 2245.6 KiB，body 2246.5 KiB，占 128 MiB 限制 **1.71%**；
  - `json.dumps`/`json.loads` 后顺序、K 3×3、lidar2img 3×4、JPEG 字节一致；
  - `decode_model_input` 仍返回旧字段且无 `cameras`（服务端未接线）。
- 结论：6V remote 不是模型问题，而是**客户端编码 + 服务端解码**两处协议缺口；base64 envelope 已证明可无损过 JSON。**未跑 HTTP/CARLA/GPU**。
- 新增 `s7_remote_cameras_payload.py`、`test_s7_remote_cameras_payload.py`。
- 详见 `S7_REMOTE_CAMERAS_PAYLOAD.md`、`experiments/ad_models/README.md` 7ca。
- 本轮未跑 CARLA/GPU；只读 remote_backend/service + CPU JSON 往返。

### Round 111（本轮新增：SparseDriveV2 fixed-rig 预处理/轴系）

- 读取 `STATE.md` / `SUMMARY.md` 后，核对 SparseDriveV2 B2D agent 的真实预处理与 fixed-rig 标定 patch 顺序。
- 两个已验证的坑：
  - agent `__init__` 已把 K 乘 `resize_scale=0.44`；1600×900 → 704×396 → 裁 12px → 704×384；constructor 后再赋 native K 会差 1/0.44（前视 u 491→1117）；
  - B2D `lidar2ego` 使用 B2D LiDAR 轴系（x=left, y=forward），与 CARLA 差 `C=[[0,1,0],[-1,0,0],[0,0,1]]`；B2D hardcoded == CARLA pose @ C（diff 0）；直接赋 fixed `lidar2ego` 会转 90°，缺 C 时前视 u 65→1571。
- 新增 `sparsedrivev2_fixed_rig_preprocess.py`：native K → x0.44 → crop 12；`lidar2ego/lidar2cam @ C`；agent `lidar2cam` 用 `.T`；提供 before/after constructor 两种正确 patch。
- 修正旧 note 的直接替换片段（`SPARSEDRIVEV2_CALIB_PACKAGE.md`、`SPARSEDRIVEV2_FIXED_RIG_CALIB.md`）。
- 未证明：相机 x 轴左右符号、FOV 分布、真实推理/CARLA。**未跑 CARLA/GPU**。
- 详见 `SPARSEDRIVEV2_PREPROCESS_CONVENTION.md`、`experiments/ad_models/README.md` 7cb。
- 本轮未跑 CARLA/GPU；只读 agent/config/dataset + CPU 投影校验。

### Round 112（本轮新增：AlignDrive fixed-rig 预处理）

- 读取 `STATE.md` / `SUMMARY.md` 后，核对 AlignDrive B2D agent 的真实图像/K 预处理。
- 事实：
  - AlignDrive `resize_scale=1`，相机渲染 **1600×900**，agent 内 K 不缩放；
  - test pipeline `resize=max(352/900, 640/1600)=0.4` → **640×360**，再裁顶部 **8px** → **640×352**；
  - K：native → ×0.4（cx=320, cy=180）→ cy=172；
  - 与 SparseDriveV2（0.44→704×384）**不同**；若复用 0.44 预缩放，会 double-scale 成 0.176，前视 u 446.6→196.5；
  - B2D LiDAR 轴系与 SparseDriveV2 相同：`lidar2ego/lidar2cam @ C`，agent `lidar2cam` 用 `.T`。
- 结论：6V 相机包只应携带 raw image + native K/lidar2cam/lidar2ego；resize/crop 必须按模型 backend 分派，不能共用 SparseDriveV2 的 704×384 预处理。
- 新增 `aligndrive_fixed_rig_preprocess.py`、`test_aligndrive_preprocess.py`。
- 未证明：相机 x 轴左右符号、FOV 分布、真实推理/CARLA。**未跑 CARLA/GPU**。
- 详见 `ALIGNDRIVE_PREPROCESS.md`、`experiments/ad_models/README.md` 7cc。
- 本轮未跑 CARLA/GPU；只读 AlignDrive agent/config + CPU 投影校验。

### Round 113（本轮新增：HiP-AD fixed-rig 预处理/4×4 lidar2img）

- 读取 `STATE.md` / `SUMMARY.md` 后，核对 HiP-AD 的真实输入契约（第三个 6V 候选）。
- 事实：
  - HiP-AD 直接吃 **4×4 `LIDAR2IMG = CAM2IMG @ LIDAR2CAM`**；`LIDAR2CAM` 是标准列向量形式，**不转置**；
  - 图像 1600×900 → pipeline ×0.4 → 640×360 → 裁 8px → **640×352**（与 AlignDrive 同最终尺寸，但契约不同）；
  - 无 LiDAR 传感器，但 `LIDAR2EGO` 仍用 B2D 轴系（`@ C`），`lidar2global = ego2world @ lidar2ego`；
  - 当前 6V bundle 只有 K 3×3 + `lidar2img` 3×4；因 4×4 最后一行是 `[0,0,0,1]`，可反解 `lidar2cam = inv(K4) @ [P3;0,0,0,1]`，误差 <1e-9。
- 三个 6V 契约：SparseDriveV2 704×384 + 转置 lidar2cam；AlignDrive 640×352 + 转置；HiP-AD 640×352 + **标准** lidar2cam。
- 新增 `hipad_fixed_rig_preprocess.py`、`test_hipad_preprocess.py`。
- 未证明：相机 x 轴左右符号、FOV 分布、真实推理/CARLA。**未跑 CARLA/GPU**。
- 详见 `HIPAD_PREPROCESS.md`、`experiments/ad_models/README.md` 7cd。
- 本轮未跑 CARLA/GPU；只读 HiP-AD agent/config + CPU 矩阵/投影校验。

### Round 114（本轮新增：S7 6V 按模型分派预处理）

- 读取 `STATE.md` / `SUMMARY.md` 后，把三个 6V 的预处理合成为一个按模型分派的 dispatcher。
- 新发现：**相机顺序不同**——SparseDriveV2/AlignDrive 是 `FRONT, FRONT_RIGHT, FRONT_LEFT, ...`；HiP-AD 是 `FRONT, FRONT_LEFT, FRONT_RIGHT, ...`；fixed-rig → HiP-AD index map `[0,2,1,3,4,5]`。按位置 zip 会交换前左/前右。
- dispatcher 按 name 解析，并应用：
  - SparseDriveV2：K×0.44，裁 12，704×384，`lidar2cam.T`，3×4；
  - AlignDrive：K×0.4，裁 8，640×352，`lidar2cam.T`，3×4；
  - HiP-AD：K×0.4，裁 8，640×352，标准 `lidar2cam`，4×4。
- CPU 校验：三套 order/K/crop/transpose/P 维度均与源码一致；HiP-AD order_map 正确。
- 结论：6V backend 必须先 `{name: camera}` 再按模型顺序取，不能位置 zip；`CameraInput.name` 已够用，不改 SDK。
- 新增 `s7_6v_model_preprocess.py`、`test_s7_6v_model_preprocess.py`；补充 `S7_6V_PIPELINE_SMOKE.md` 的顺序警告。
- 未证明：相机 x 轴左右符号、FOV、真实推理/CARLA。**未跑 CARLA/GPU**。
- 详见 `S7_6V_MODEL_PREPROCESS_DISPATCH.md`、`experiments/ad_models/README.md` 7ce。
- 本轮未跑 CARLA/GPU；只读三个 agent 源码 + CPU dispatcher 校验。

### Round 115（本轮新增：S7 6V checkpoint 盘点）

- 读取 `STATE.md` / `SUMMARY.md` 后，用 HF mirror API + GitHub Releases API 查 checkpoint 元数据，**未下载权重**。
- 事实：
  - SparseDriveV2 stage2 **887,103,732 B / 846.0 MiB**，sha256 `f15c889b...f7b130`；stage1 907,962,561 B；
  - HiP-AD `hipad_stage2.pth` **1,173,535,966 B / 1119.2 MiB**，sha256 `7711b693...613956`；GitHub release HEAD 200；
  - AlignDrive Google Drive id `1Z91nzvlXuyzKPjxyViKjjfYOpq7RbU6t`，size/哈希当前网络取不到。
- 加载策略：
  - SparseDriveV2 `strict=True`（key 不匹配直接失败）；
  - AlignDrive inference config `strict_checkpoint=True`，但 agent fallback 为 `False`；
  - HiP-AD 先 `wrap_fp16_model`，再 `load_checkpoint` 默认 non-strict。
- 粗估：FP32 权重约 221.8M（SparseDriveV2）/293.4M（HiP-AD）参数；权重文件 <24GB，但 3090 真实 VRAM/延迟仍未实测。
- 新增 `s7_6v_checkpoint_metadata.json`、`test_s7_6v_checkpoint_inventory.py`；更新三个模型 note 的权重行。
- 未证明：3090 VRAM/延迟、AlignDrive size、checkpoint 完整性/精度/CARLA。**未跑 CARLA/GPU、未下载权重**。
- 详见 `S7_6V_CHECKPOINT_INVENTORY.md`、`experiments/ad_models/README.md` 7cf。
- 本轮未跑 CARLA/GPU；只查 HTTP 元数据 + CPU 文本/大小校验。

### Round 116（本轮新增：GeRo）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **GeRo**（NeurIPS 2026，arXiv 2601.11475）论文-only 检查。
- 事实：
  - GeRo 是 VLA 的 plug-and-play 训练/rollout 框架，不是新 6V agent；输入多视角图 + scenario description + ego-action questions；
  - B2D GeRo (ORION) **81.90/60.10**，inference rollout **85.70/63.90**；延迟 **0.306→0.940 s/frame**（3.1×）；
  - 10Hz 预算 0.1s/frame，rollout 约 1.06Hz，慢约 9.4×；
  - 分数低于 SparseDriveV2/AlignDrive/HiP-AD；‡ 变体 87.2/68.8 定义待确认；
  - License **CC BY-NC-ND 4.0**；未找到公开代码/权重。
- 结论：watchlist only；不是 S7/S5 候选；只作为 ORION 家族上限/延迟参考。
- 新增 `repos/ad_models/gero/{SOURCE.md,FACTS.json}`、`test_gero_contract.py`、`GERO_NOTE.md`。
- 未证明：论文数字复现、‡ 定义、3090 延迟/显存、CARLA。**未跑 CARLA/GPU、未下载权重**。
- 详见 `GERO_NOTE.md`、`experiments/ad_models/README.md` 7cg。
- 本轮未跑 CARLA/GPU；只读 arXiv/NeurIPS slides + CPU 事实校验。

### Round 117（本轮新增：6V cameras HTTP loopback）

- 读取 `STATE.md` / `SUMMARY.md` 后，把 base64 cameras envelope + 模型分派接到本地 HTTP。
- 链路：客户端官方 `encode_model_input` + `cameras` envelope → 127.0.0.1 POST → 官方 `decode_model_input` + `decode_cameras_json` → 按 name 重排 → `preprocess_package(model)` → mock 6V backend → 官方 `encode_prediction`。
- 结果：
  - 三模型请求体均 **2246.5 KiB**；
  - SparseDriveV2：704×384、3×4、`lidar2cam` 转置；
  - AlignDrive：640×352、3×4、转置；
  - HiP-AD：`order_map [0,2,1,3,4,5]`、640×352、4×4、标准；
  - 响应 6×2/20×2，`frame_idx`/`timestamp` 保持。
- 结论：6V 协议/分派层无 blocker；正式 `remote_model_service.py` 仍未改，真实模型/CARLA 未跑。
- 新增 `s7_camera_http_service.py`、`test_s7_camera_http_loopback.py`；补充 `S7_REMOTE_CAMERAS_PAYLOAD.md`。
- 未证明：真实 service 接线、模型推理/显存/延迟、网络抖动、CARLA。**未跑 CARLA/GPU**。
- 详见 `S7_CAMERA_HTTP_LOOPBACK.md`、`experiments/ad_models/README.md` 7ch。
- 本轮未跑 CARLA/GPU；只跑 127.0.0.1 本地 HTTP + CPU mock 校验。

### Round 118（本轮新增：S7 相机 x 轴符号几何）

- 读取 `STATE.md` / `SUMMARY.md` 后，用固定标定 + B2D 硬编码矩阵做前视几何校验。
- 事实：
  - 同一物理右点（前方 10m、右侧 2m）：fixed-rig u=**1070.5**，B2D（ego y=left）u=**1048.4**，均 > 中心 800；
  - 把 CARLA y=+2 直接塞进 B2D 才 u=**551.6**（看起来在左侧）；
  - B2D agent 的 ego 坐标系是 **y=left**，CARLA/fixed-rig 是 **y=right**；
  - 因此**不要水平翻图**；只转换 target/route/command/未来轨迹的 y 符号。
- 结论：之前“相机 x 轴左右符号”不是图像翻转问题；几何上前视已澄清。侧/后视与真实图像 smoke 仍待做。
- 新增 `s7_camera_sign_geometry.py`、`test_s7_camera_sign_geometry.py`、`S7_CAMERA_X_SIGN_GEOMETRY.md`。
- 未证明：侧/后视逐路视锥、真实图像纹理/检测器偏好、CARLA。**未跑 CARLA/GPU**。
- 详见 `S7_CAMERA_X_SIGN_GEOMETRY.md`、`experiments/ad_models/README.md` 7ci。
- 本轮未跑 CARLA/GPU；只读标定/硬编码矩阵 + CPU 投影校验。

### Round 119（本轮新增：DeLL）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **DeLL**（ECCV 2026，arXiv 2603.14354，MIT）代码/论文检查。
- 事实：
  - 基于 CARLA Garage/TransFuser++；B2D full-data **86.86/68.63**（multi-ability 68.90），lifelong 74.69/50.73；
  - 论文推理 **1.69GB / 26.29ms**（未实测），效率很好；
  - 传感器是 **1 路前视 1024×512 FOV110 + LiDAR**（LiDAR 在 `(0,0,2.5)`、yaw **-90°**），无 radar；
  - fixed-rig 是 **6V 1600×900 FOV64–89 + LiDAR**（`(-0.45,0,1.81)`、yaw≈0），FOV/相机数/位姿都不同，不是 drop-in；
  - **没有最终 B2D checkpoint release**；README 只有 pretrained backbone + mini dataset + 训练脚本（4×L40 约 64h）。
- 结论：watchlist/效率参考；不是 S7/S5 候选。
- 新增 `repos/ad_models/dell/{README.md,LICENSE,core_team_code_config.py,team_code_sensor_agent.py,my_online_dpmm_agent.py,SOURCE.md,FACTS.json}`、`test_dell_contract.py`、`DELL_NOTE.md`。
- 未证明：本地复现、3090 延迟/显存、1V+fixed-rig LiDAR 迁移、CARLA。**未跑 CARLA/GPU、未下载权重**。
- 详见 `DELL_NOTE.md`、`experiments/ad_models/README.md` 7cj。
- 本轮未跑 CARLA/GPU；只读源码/论文 + CPU 事实校验。

### Round 120（本轮新增：S7 6V 输出→controller 集成）

- 读取 `STATE.md` / `SUMMARY.md` 后，把三个 6V 候选的原生输出经 adapter 送入官方 `TrajectoryController`。
- 结果：
  - SparseDriveV2：(15×2 1m path + 6 speeds) → 6×2；
  - AlignDrive：15×2 @5Hz → 6×2；
  - HiP-AD：6×2 @5Hz → 6×2（后 1.8s 外推）；
  - 右弯：throttle=0.100、brake=0、steer=-0.027；全部 finite/in-bounds；
  - SparseDriveV2 零速度 → throttle=0、brake=1.0（停车）。
- 结论：输出→控制层无 shape/NaN/停车逻辑 blocker；真实模型/CARLA 未跑。
- 新增 `test_s7_6v_control_integration.py`、`S7_6V_CONTROL_INTEGRATION.md`。
- 未证明：真实输出分布/精度、controller 在 CARLA 的调参/延迟/安全、6V 输入预处理。**未跑 CARLA/GPU**。
- 详见 `S7_6V_CONTROL_INTEGRATION.md`、`experiments/ad_models/README.md` 7ck。
- 本轮未跑 CARLA/GPU；只读 adapter/controller + CPU 集成校验。

### Round 121（本轮新增：S7 相机 x 轴全 6 路）

- 读取 `STATE.md` / `SUMMARY.md` 后，把第 118 轮的前视 x-sign 校验扩展到全部 6 路。
- 方法：用 B2D 硬编码 `LIDAR2EGO/LIDAR2CAM/LIDAR2IMG/CAM2IMG`（HiP-AD 源码 AST）与 fixed-rig 标定，投影相机系 ±2m 横向、20m 前向的点。
- 结果：
  - B2D 右点 u≈856–914、左点 686–744；fixed 右点 876–935、左点 639–719；
  - 6 路全部右点 > cx、左点 < cx；无一路需要水平翻转；
  - 仍只转换 ego-y 符号（B2D y=left，CARLA y=right）。
- 结论：相机 x 轴符号在全 6 路上一致；真实图像纹理/检测器偏好 smoke 仍待做。
- 更新 `s7_camera_sign_geometry.py`、`test_s7_camera_sign_geometry.py`、`S7_CAMERA_X_SIGN_GEOMETRY.md`。
- 未证明：真实图像/检测器左右偏好、CARLA。**未跑 CARLA/GPU**。
- 详见 `S7_CAMERA_X_SIGN_GEOMETRY.md`、`experiments/ad_models/README.md` 7ci（更新）。
- 本轮未跑 CARLA/GPU；只读标定/硬编码矩阵 + CPU 全 6 路投影。

### Round 122（本轮新增：LVDrive）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **LVDrive**（arXiv 2605.22089）论文-only 检查。
- 事实：
  - camera-only VLA，ORION stage-1 初始化；EVA-02-L + QT-Former + Vicuna v1.5 LoRA；
  - 未来前视 VQGAN code embedding 潜空间监督 + 两阶段轨迹解码；
  - B2D **80.71/58.26**，Efficiency 155.77、Comfort 14.34、Mean Ability 54.90；
  - 训练 32×H20 96GB；**无公开代码/权重**；
  - 高于 ORION/MindDrive，但低于 HiP-AD/AlignDrive/SparseDriveV2。
- 结论：watchlist only；不是 S7/S5 候选。
- 新增 `repos/ad_models/lvdrive/{SOURCE.md,FACTS.json}`、`test_lvdrive_contract.py`、`LVDRIVE_NOTE.md`。
- 未证明：本地复现、推理延迟/3090 显存、FOV/相机位姿、CARLA。**未跑 CARLA/GPU、未下载权重**。
- 详见 `LVDRIVE_NOTE.md`、`experiments/ad_models/README.md` 7cl。
- 本轮未跑 CARLA/GPU；只读 arXiv/HTML + CPU 事实校验。

### Round 123（本轮新增：SparseDriveV2 license surface）

- 读取 `STATE.md` / `SUMMARY.md` 后，审计 SparseDriveV2 的 license 表面（非法律意见）。
- 事实：
  - `bench2drive` 分支 LICENSE 是 **MIT**（c) 2024 swc-17），与 upstream `swc-17/SparseDrive` MIT **逐字节相同**；
  - `main` 分支 LICENSE 是 **Apache-2.0**；
  - B2D/main README 均无 license 段落；
  - HF model card frontmatter 仅 `pipeline_tag: robotics`，API `cardData`/tags 均无 license；
  - 权重 `stage1/stage2.pth` 无 license 旁注。
- 结论：**代码 MIT 合理，但权重 license 未声明**；此前“分支不一致”应细化为“代码分支 MIT/Apache 不同 + 权重无声明”。提交前需作者确认，或优先 AlignDrive（MIT）/HiP-AD（Apache）。
- 新增 `SPARSEDRIVEV2_LICENSE_AUDIT.md`、`test_sparsedrivev2_license_audit.py`；补 `LICENSE_bench2drive.txt`、`LICENSE_main_apache.txt`、`upstream_sparsedrive_LICENSE.txt`、HF 元数据/README 快照。
- 未证明：权重是否可商用/可再分发、第三方代码是否全标注、作者意图。**未跑 CARLA/GPU、未下载权重**。
- 详见 `SPARSEDRIVEV2_LICENSE_AUDIT.md`、`experiments/ad_models/README.md` 7cm。
- 本轮未跑 CARLA/GPU；只读 LICENSE/README/HF API + CPU 文本校验。

### Round 124（本轮新增：S7 6V wheel 可用性）

- 读取 `STATE.md` / `SUMMARY.md` 后，核对三个 6V 环境的**预编译 wheel 可用性**（非安装/非 GPU）。
- 结果：
  - torch 1.13.0+cu116/cu117、torchvision 0.14.0+cu116/cu117、torch 2.0.1+cu118、torchvision 0.15.2+cu118 的 cp38 wheel 均 HTTP 200；
  - mmcv-full 1.7.1 cu116/cu117 cp38 wheel 存在（约 46 MB）；
  - `flash-attn 2.3.2` 有 cu116/torch1.13/abiFALSE cp38 wheel（30.6 MB）；
  - **`flash-attn 2.7.0.post2` 没有 torch1.13 wheel**；release 的 cp38 资产从 torch2.1 起（2.1–2.5）。
- 结论：
  - AlignDrive 环境可全 wheel 复现；
  - SparseDriveV2 不需要 FA，torch2.0.1+cu118 wheel 完整；
  - HiP-AD 的 `torch1.13+cu117+FA2.7` 需源码编译（未验证）或升级 torch（牵动整栈），环境风险上升。
- 新增 `s7_6v_wheel_metadata.json`、`test_s7_6v_wheels.py`、`S7_6V_WHEEL_AVAILABILITY.md`；补 `HIPAD_NOTE.md`/`S7_6V_ENV_MATRIX.md`。
- 未证明：安装/import/GPU 运行、源码编译 FA2.7、升级 torch 后兼容性。**未下载/未安装、未跑 CARLA/GPU**。
- 详见 `S7_6V_WHEEL_AVAILABILITY.md`、`experiments/ad_models/README.md` 7cn。
- 本轮未跑 CARLA/GPU；只查 wheel HTTP 元数据 + CPU 文本校验。

### Round 125（本轮新增：HiP-AD flash-attn 硬依赖）

- 读取 `STATE.md` / `SUMMARY.md` 后，核对 HiP-AD 的 flash-attn 是否是可选加速。
- 事实：
  - `attention.py` 顶层 import `flash_attn.flash_attn_interface` 和 `flash_attn.bert_padding`；try/except 两个分支都依赖 flash_attn；
  - `sparse_onedecoder.py` `from .attention import gen_sineembed_for_position`，所以 import decoder 就会拉 attention/flash_attn；
  - `stage2_config.py` 有 **6 个 `MultiheadFlashAttention`**，没有 `MultiheadAttention` fallback；
  - `requirements.txt` pin `flash-attn==2.7.0.post2`；
  - 第 124 轮确认 FA2.7 没有 torch1.13 wheel。
- 结论：HiP-AD 的标准 `torch1.13+cu117+FA2.7` 栈不能直接 wheel 安装；需源码编译、升级 torch 或改代码 fallback。暂不作为 3090 备用首选。
- 新增 `HIPAD_FLASH_DEPENDENCY.md`、`test_hipad_flash_dependency.py`；补 `HIPAD_NOTE.md`/`S7_6V_ENV_MATRIX.md`。
- 未证明：源码编译/纯 PyTorch fallback/升级 torch 的可行性、精度/延迟/显存。**未安装/未 import、未跑 CARLA/GPU**。
- 详见 `HIPAD_FLASH_DEPENDENCY.md`、`experiments/ad_models/README.md` 7co。
- 本轮未跑 CARLA/GPU；只读源码/requirements + CPU 文本校验。

### Round 126（本轮新增：S7 6V readiness scorecard）

- 读取 `STATE.md` / `SUMMARY.md` 后，把第 111–125 轮结果汇总成 3090/CARLA 窗口的决策表。
- 结论：
  - **AlignDrive = primary**：MIT、wheel 全有、SR 73.18；剩 checkpoint size/VRAM、真实图像/CARLA；
  - **SparseDriveV2 = conditional**：代码 MIT、wheel 全有、DS 89.15；剩**权重 license**、真实图像/CARLA；
  - **HiP-AD = hold**：Apache-2.0、权重有，但 FA2.7 无 torch1.13 wheel 且 import-time 硬依赖；先解决环境。
- 3090 窗口顺序：AlignDrive → SparseDriveV2（license 后）→ HiP-AD（环境后）；单前视备用 SafeDriveVLA。
- 新增 `s7_6v_readiness.json`、`test_s7_6v_readiness.py`、`S7_6V_READINESS.md`。
- 未证明：AlignDrive checkpoint 大小/内容、3090 VRAM/延迟、真实图像/CARLA、权重 license 法律结论。**未跑 CARLA/GPU、未下载权重**。
- 详见 `S7_6V_READINESS.md`、`experiments/ad_models/README.md` 7cp。
- 本轮未跑 CARLA/GPU；只读既有 note/metadata + CPU 决策表校验。

### Round 127（本轮新增：OpenDriveVLA）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **OpenDriveVLA**（AAAI 2026，Apache-2.0）代码/论文检查。
- 事实：
  - 0.5B/3B/7B VLA，Qwen2.5 系；2D+3D instance-aware 视觉 + ego state + language command；
  - 推理代码 + **0.5B checkpoint**（`model.safetensors` 1,466,080,342 B，HF gated auto）；训练脚本未发布；
  - repo 只有 **nuScenes 开环**（`nuscenes_llava_dataset` 等），**无 CARLA/Bench2Drive/team_code**；
  - 0.5B ST-P3 avg L2 0.35m / collision 0.09%；UniAD 0.68m / 0.26%；3B/7B ST-P3 0.33m。
- 结论：不是 S7/S5 候选；只作为轻量 VLA 参考/watchlist。
- 新增 `repos/ad_models/opendrivevla/{README.md,LICENSE,hf_model_metadata.json,SOURCE.md,FACTS.json}`、`test_opendrivevla_contract.py`、`OPENDRIVEVLA_NOTE.md`。
- 未证明：本地复现、3090 延迟/显存、CARLA/B2D 迁移、训练脚本。**未跑 CARLA/GPU、未下载权重**。
- 详见 `OPENDRIVEVLA_NOTE.md`、`experiments/ad_models/README.md` 7cq。
- 本轮未跑 CARLA/GPU；只读 repo/HF 元数据 + CPU 事实校验。

### Round 128（本轮新增：B2D 0.9.15 资产/磁盘预算）

- 读取 `STATE.md` / `SUMMARY.md` 后，查 CARLA 0.9.15 与 B2D base 的下载元数据（未下载）。
- 结果：
  - CARLA 0.9.15 tar **7.81 GiB**（8,386,636,048 B）；
  - AdditionalMaps 0.9.15 **6.87 GiB**（7,375,946,087 B）；合计 **14.68 GiB**；
  - HF `rethinklab/Bench2Drive` base **1002 个 tar / 311.87 GiB**（334,866,900,094 B）；
  - base + CARLA ≈ **326.55 GiB**；加解压/权重/env 建议 **>350 GiB**；
  - 0.0.4 metadata fetch reset，大小未知；Dev10 是旧 220，不能替代 0.0.4。（第 129 轮已补：1102 files / 386.84 GiB）
- 结论：3090 机器若磁盘紧张，先下 CARLA + 选定 route 子集 + 目标权重，不要直接拉全量 base。
- 新增 `b2d_asset_metadata.json`、`test_b2d_asset_budget.py`、`B2D_ASSET_BUDGET.md`。
- 未证明：解压后占用、0.0.4 大小、route 子集大小、下载速度、3090 磁盘。**未下载/未跑 CARLA/GPU**。
- 详见 `B2D_ASSET_BUDGET.md`、`experiments/ad_models/README.md` 7cr。
- 本轮未跑 CARLA/GPU；只查 S3/HF 元数据 + CPU 大小校验。

### Round 129（本轮新增：B2D 0.0.4 资产 + manifest + license surface）

- 读取 `STATE.md` / `SUMMARY.md` 后，重试 HF `rethinklab/Bench2Drive-V0.0.4` 元数据，并检查 0.0.4 训练 manifest 与 license surface。
- 大小结果：
  - 0.0.4：**1102 个文件 / 386.84 GiB**（415,362,203,051 B），其中 1100 个训练 tar；
  - base：1002 个文件 / 311.87 GiB；CARLA+maps 14.68 GiB；
  - base+CARLA **326.55 GiB**；0.0.4+CARLA **401.52 GiB**；两套+CARLA **713.39 GiB**；
  - 0.0.4 评测建议 **>450 GiB**；两套都留建议 **>750 GiB**。
- 0.0.4 manifest：**44 场景 × 25 路线 = 1100 clip**，每场景正好 25；文件名 `Scenario_Town_Route_Weather_Timestamp.tar.gz`；**6 个 Town10HD** 会被 `Town(\d+)` 漏掉；route number 只有 1078 个唯一值（22 个重复），不能单独当 key。
- License surface：官方 GitHub `LICENSE` 是 **CC BY-NC-ND 4.0**，HF Base/0.0.4 卡却写 **Apache-2.0**；冲突未解，**保守按 CC BY-NC-ND**，不混训练/不衍生/不再分发；Bench2Drive-Speed 明确 CC BY-NC-ND 4.0。
- 结论：0.0.4 比 base 大 75 GiB；不要同时拉两套；Dev10 旧 220 仍不能替代 0.0.4。训练 manifest 解析必须容忍 Town10HD + 时间戳 + route 重复。
- 新增 `b2d004_manifest_summary.json`、`test_b2d_004_manifest.py`、`B2D_LICENSE_SURFACE.md`、`test_b2d_license_surface.py`、`repos/ad_models/bench2drive_license/`；更新 `b2d_asset_metadata.json`、`test_b2d_asset_budget.py`、`B2D_ASSET_BUDGET.md`。
- 未证明：解压后占用、route 子集大小、下载速度、3090 磁盘、license 法律效力。**未下载/未跑 CARLA/GPU**。
- 详见 `B2D_ASSET_BUDGET.md`、`B2D_LICENSE_SURFACE.md`、`experiments/ad_models/README.md` 7cr/7cs/7ct。
- 本轮未跑 CARLA/GPU；只查 HF/GitHub 元数据 + CPU 大小/manifest/license 校验。

### Round 130（本轮新增：B2D 0.0.4 训练/validation route key 重叠）

- 读取 `STATE.md` / `SUMMARY.md` 后，解析 0.0.4 训练 manifest（1100 clip 文件名）与 `bench2drive_0.0.4_val.xml` / `bench2drive220.xml`。
- 结果：
  - 0.0.4 训练：1100 clip、44 场景、**1078 个唯一 `(town, route id)` key**；
  - 0.0.4 val：220 route、42 场景，**与训练 key 重叠 0**；
  - 旧 220：220 route、44 场景，**与训练 key 重叠 19**；
  - 0.0.4 val 42 场景全部被训练 44 场景覆盖；训练多 `HighwayExit`、`InterurbanAdvancedActorFlow`；
  - 0.0.4 val 有 **4 条 route 缺 `<weathers>`**（4/12/24/28，Town12，InterurbanActorFlow）；旧 220 全部有；
  - 0.0.4 val 与旧 220 仍有 2 个 key 重叠（4183/Town12、26990/Town03），与既有 note 一致。
- 结论：0.0.4 训练后优先用 0.0.4 val 当 held-out；旧 220 的 19 个 key 可能是跨代 route id 复用，**geometry 未验证**，不能直接宣称泄漏，但也不能默认旧 220 干净。
- 新增 `b2d_train_val_overlap.json`、`test_b2d_train_val_overlap.py`、`B2D_TRAIN_VAL_ROUTE_OVERLAP.md`。
- 未证明：19 条重叠 route 的 waypoint/几何是否相同、训练 tar 内 route XML 是否与文件名一致、无天气 route 的 CARLA 默认行为。**未下载/未跑 CARLA/GPU**。
- 详见 `B2D_TRAIN_VAL_ROUTE_OVERLAP.md`、`experiments/ad_models/README.md` 7cu。
- 本轮未跑 CARLA/GPU；只读 HF 文件名 + 本地 XML + CPU 解析。

### Round 131（本轮新增：Bench2Drive-Plan）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **Bench2Drive-Plan**（arXiv 2611.38920）代码/论文检查。
- 事实：
  - 把 PLUTO、Diffusion Planner、InstructDriver、BEV-RGB、BEV-Mask 五个**特权 planner** 放进 B2D 共享协议；
  - 代码 `chtholly3/Bench2Drive-Plan`（master，579 files），Python 3.9+，CUDA 11.8 recipes；
  - License **CC BY-NC-ND 4.0**（GitHub API NOASSERTION，LICENSE 文本是 CC）；
  - 无预训练 checkpoint；实验用 **v0.0.3 Base + legacy map repairs**；
  - 自定义 **50-route val split**：PLUTO 64.74/35.91、Diffusion 58.78/26.36、InstructDriver 57.16/24.09、BEV-RGB 51.10/21.36、BEV-Mask 41.30/13.64；
  - 50 条 val 与旧 220、0.0.4 val、0.0.4 训练 1100 **均 0 key 重叠**。
- 输入：ground-truth actor states、HD map、navigation/traffic controls；PLUTO agent 只有 IMU/GPS/SPEED + 512×512 BEV 相机，并读 `CarlaDataProvider.get_all_actors()`；**不是 fixed-rig 6V/raw-sensor**。
- 结论：不是 S7 部署候选，也不是 S5 教师；只能作特权 planner reference/upper bound。CC BY-NC-ND 禁止衍生/再分发，不并入提交镜像。
- 新增 `repos/ad_models/bench2drive_plan/`、`BENCH2DRIVE_PLAN_NOTE.md`、`test_bench2drive_plan_contract.py`。
- 未证明：本地复现五基线、0.0.4 220 表现、训练成本/显存/延迟、license 衍生边界。**未下载/未跑 CARLA/GPU**。
- 详见 `BENCH2DRIVE_PLAN_NOTE.md`、`experiments/ad_models/README.md` 7cv。
- 本轮未跑 CARLA/GPU；只读 arXiv/README/LICENSE/CSV/split + CPU 契约校验。

### Round 132（本轮新增：GWMDriveVLA）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **GWMDriveVLA**（arXiv 2611.40897）框架/B2D 契约检查。
- 事实：
  - 统一多 VLA 训练/评测框架，README 表 **9 个 integration**；论文摘要说 ten VLA families + world-action reference；
  - 代码 `GWM-Drive-Research/GWMDriveVLA`（main，1877 files）；原始框架 **Apache-2.0**；
  - **B2D 闭环只覆盖 UniDriveVLA 2B Stage-3**：CARLA **0.9.15**、旧 **`bench2drive220.xml`**、`EXPECTED_ROUTE_COUNT: 220`、0.5s/6 steps、`REPETITIONS: 1`；
  - docs 示例 `GPU_PER_NODE=4`，每 worker 一个 CARLA server + 模型进程；
  - **MindDrive 只是离线预测导出**，不是闭环；上游 Python 3.8 vs 框架 3.10+，需 custom MMCV；
  - **不打包权重**，checkpoints/backbones 全部外部获取；
  - 组件 license 混合：MindDrive 含 NVIDIA 非商用算子，WAM-Flow 含 CC BY-NC；AutoVLA/DriveMoE 已排除。
- 论文结论（仅记录）：GT best-trajectory selection 会把 PDMS 抬高 **0.90–1.34**；clean accuracy 不能预测 robustness；RL 对 robustness 的影响 method-dependent。
- 结论：不是 S7 部署候选；B2D 闭环是旧 220 的 UniDriveVLA 复现，不能与 0.0.4 表混排；可作评测/鲁棒性参考，不能整仓进提交镜像。
- 新增 `repos/ad_models/gwmdrivevla/`、`GWMDRIVEVLA_NOTE.md`、`test_gwmdrivevla_contract.py`。
- 未证明：本地复现、0.0.4 兼容、单卡 3090 可行性、corruption layer 细节、组件权重/数据最终 license。**未下载/未跑 CARLA/GPU**。
- 详见 `GWMDRIVEVLA_NOTE.md`、`experiments/ad_models/README.md` 7cw。
- 本轮未跑 CARLA/GPU；只读 arXiv/README/LICENSE/docs/configs + CPU 契约校验。

### Round 133（本轮新增：B2D HD maps 资产/磁盘预算）

- 读取 `STATE.md` / `SUMMARY.md` 后，补查之前预算遗漏的 HD maps：`rethinklab/Bench2Drive-Map` / `Bench2Drive-Map-V0.0.4`。
- 结果：
  - base maps：12 towns，13 files，**4.81 GiB / 5,166,864,475 B**；
  - 0.0.4 maps：12 towns，13 files，**2.93 GiB / 3,146,327,686 B**；
  - 两套 maps 合计 **7.74 GiB**；0.0.4 比 base 小 **1.88 GiB**；
  - 更新完整磁盘：base+CARLA+maps **331.36 GiB**；0.0.4+CARLA+maps **404.45 GiB**；两套+CARLA+maps **721.13 GiB**；
  - 建议仍为：0.0.4 **>450 GiB**，两套 **>750 GiB**；base 实际最小可用 **>350 GiB**。
- License：两个 map HF 仓库都**没有声明 license**（无 cardData license、无 README）；保守按限制性条款，不按 Apache-2.0 放行。
- 结论：maps 是 B2D/CARLA 和 Bench2Drive-Plan 的必需项，之前的 route-only 预算偏低 2.9–4.8 GiB；磁盘规划必须把 maps 算进去。
- 新增 `b2d_map_metadata.json`、`test_b2d_map_budget.py`；更新 `B2D_ASSET_BUDGET.md`。
- 未证明：`.npz` 内容/格式与 0.0.4 代码兼容性、解压后占用、下载速度、3090 实际磁盘。**未下载/未跑 CARLA/GPU**。
- 详见 `B2D_ASSET_BUDGET.md` 第 2.1 节、`experiments/ad_models/README.md` 7cx。
- 本轮未跑 CARLA/GPU；只查 HF API 元数据 + CPU 大小/组合校验。

### Round 134（本轮新增：SparseDriveV2 B2D 推理资产子集）

- 读取 `STATE.md` / `SUMMARY.md` 后，检查 SparseDriveV2 HF repo 的全量资产与 CARLA 闭环推理最小子集。
- 结果：
  - HF `wenchaosun/SparseDriveV2` 全 repo **6,279,914,505 B / 5.85 GiB**；
  - CARLA 闭环只需 stage2 checkpoint + 6 个 B2D anchor：**925,228,268 B / 0.862 GiB**；
  - 不需要 `b2d_infos_train.pkl` 3.11 GB、`b2d_infos_val.pkl` 186 MB、NAVSIM ckpts 1.08 GB、非 B2D trajectory 67 MB；节省约 **4.99 GiB**。
- 代码证据：
  - `team_code/sparsedrive_b2d_agent.py` 只做 `Config.fromfile` + `build_detector` + `load_checkpoint(strict=True)`，不建 dataset、不读 `ann_file`/`b2d_infos`；
  - `projects/configs/sparsedrive_stage2.py` 需要 `data/kmeans/` 下 6 个 anchor；路径相对 repo/CWD，不摆对会运行时失败。
- 结论：3090 staging 可只拉 0.86 GiB 子集；训练/离线评分才需要 infos；`strict=True` 仍是 config/checkpoint 必须同源的最大风险；权重 license 结论不变。
- 新增 `sparsedrivev2_eval_assets.json`、`test_sparsedrivev2_eval_assets.py`、`SPARSEDRIVEV2_EVAL_ASSETS.md`。
- 未证明：本地加载/推理成功、CARLA 闭环、3090 显存/延迟、离线评分对 val infos 的依赖。**未下载/未跑 CARLA/GPU**。
- 详见 `SPARSEDRIVEV2_EVAL_ASSETS.md`、`experiments/ad_models/README.md` 7cy。
- 本轮未跑 CARLA/GPU；只读 HF 元数据 + agent/config 源码 + CPU 大小校验。

### Round 135（本轮新增：GeoAuto + 官方 route parser 容错补查）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **GeoAuto**（arXiv 2612.15210）论文检查。
- 事实：
  - XPeng/WashU，Qwen3-VL-2B，all surround views **544×960**；
  - 训练时 VLM 预测 per-pixel metric point map + class-agnostic occupancy/scene flow；推理时 geometry heads 移除，**camera-only**；
  - B2D official 220（论文未 pin old/0.0.4）：**DS 79.69 / SR 50.91 / Avg L2 0.63 / Effi 200.10 / Comf 8.97**；
  - 高于同表 UniDriveVLA 78.37/51.82、ORION 77.74/54.62；但**低于 AlignDrive 89.07/73.18、SparseDriveV2 89.15/70.00**；
  - **无公开 code/weights 链接**；arXiv license 不是模型权重许可。
- 补查第 130 轮的 `<weathers>` 缺失：官方 `leaderboard_0916` 与 B2D vendored `route_parser.py` 都有 `if weathers_elem is None: return weathers`；**官方 parser 不崩**，只是这 4 条无天气切换。风险只在自定义 `find(...).iter(...)`。
- 结论：GeoAuto 不是 S7 候选/S5 教师；只作为“output-level geometry、无推理开销”的 watchlist 参考。官方 parser 容错已在 `test_b2d_train_val_overlap.py` 加源码断言。
- 新增 `repos/ad_models/geoauto/`、`GEOAUTO_NOTE.md`、`test_geoauto_contract.py`。
- 未证明：本地复现、3090 可行性、fixed-rig 适配、0.0.4 val、code/weights 是否存在。**未跑 CARLA/GPU、未下载权重**。
- 详见 `GEOAUTO_NOTE.md`、`B2D_TRAIN_VAL_ROUTE_OVERLAP.md`、`experiments/ad_models/README.md` 7cz。
- 本轮未跑 CARLA/GPU；只读 arXiv HTML + 本地 parser 源码 + CPU 契约校验。

### Round 136（本轮新增：CurbDrive）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **CurbDrive**（arXiv 2612.01597）论文检查。
- 事实：
  - USTB，arXiv 2026-12-01；Orion-Lite 的**轻量安全 plug-in**，冻结 6 层 decoder 的 1–4 层，只适配 5–6 层；
  - late-stage bounded reliability fusion + reliability gating + 15% relative norm cap；两阶段 schedule；
  - B2D official 220（论文未 pin old/0.0.4）：Orion-Lite paired **78.34/50.45** → CurbDrive **82.49/58.18 Strict SR**；
  - DS **+4.15**、Strict SR **+7.73 pp**、collisions **104→81（−22.1%）**、emergency braking 66.67→78.33；
  - overhead **+0.995% params / +2.32% latency / +1.28% peak memory**；
  - **code/weights 未发布**（论文说 publication 后公开）；base Orion-Lite license 仍未声明。
- 结论：不是独立 S7 模型；是 Orion-Lite 的未来安全层参考。fixed-rig 6V、agent-level cues/execution states 兼容性未知；不能进提交镜像。
- 新增 `repos/ad_models/curbdrive/`、`CURBDRIVE_NOTE.md`、`test_curbdrive_contract.py`。
- 未证明：本地复现、code/weights license/发布时间、Orion-Lite checkpoint 兼容性、3090 绝对延迟/显存、0.0.4 val。**未跑 CARLA/GPU、未下载权重**。
- 详见 `CURBDRIVE_NOTE.md`、`experiments/ad_models/README.md` 7da。
- 本轮未跑 CARLA/GPU；只读 arXiv HTML + CPU 契约校验。

### Round 137（本轮新增：HiP-AD FA2.3.2 fallback）

- 读取 `STATE.md` / `SUMMARY.md` 后，检查 HiP-AD 的 FA 硬依赖是否有可用的旧版 wheel fallback。
- 事实：
  - HiP-AD 仍 pin **flash-attn 2.7.0.post2**；FA2.7 **没有 torch1.13 wheel**；
  - FA2.3.2 有 **cu117/torch1.13/cp38/abiFALSE** wheel：`flash_attn-2.3.2+cu117torch1.13cxx11abiFALSE-cp38-cp38-linux_x86_64.whl`，**30,408,788 B**；
  - HiP-AD 只用到 4 个 FA 符号：`flash_attn_varlen_kvpacked_func`、`unpad_input`、`pad_input`、`index_first_axis`；FA2.3.2 全部提供；
  - FA2.3.2 的 `flash_attn_varlen_kvpacked_func` 签名与 HiP-AD 调用匹配（dropout_p/softmax_scale/causal）；
  - 旧名 `flash_attn_unpadded_kvpacked_func` 在 FA2.3.2 不存在，但 HiP-AD 的 try/except 会回退到 varlen 名。
- 结论：FA2.3.2 是 **API 级可行 fallback**，把“无 wheel”变成“有候选 wheel，需 3090 smoke”；requirements 仍 pin 2.7，FA2.3.2 更旧、数值/性能未验证，**smoke 前 HiP-AD 仍 hold**。
- 新增 `repos/ad_models/hipad/fa232/`、`hipad_fa232_fallback.json`、`test_hipad_fa232_fallback.py`、`HIPAD_FA232_FALLBACK.md`；更新 `HIPAD_FLASH_DEPENDENCY.md`、`S7_6V_WHEEL_AVAILABILITY.md`、`S7_6V_READINESS.md`、`s7_6v_readiness.json`。
- 未证明：wheel 可安装/import、单帧 forward、数值/性能、CARLA、3090 显存/延迟。**未安装/未跑 GPU/CARLA**。
- 详见 `HIPAD_FA232_FALLBACK.md`、`experiments/ad_models/README.md` 7db。
- 本轮未跑 CARLA/GPU；只读 HiP-AD/FA 源码 + release 元数据 + CPU API 校验。

### Round 138（本轮新增：B2D HD-map NPZ 格式）

- 读取 `STATE.md` / `SUMMARY.md` 后，用 HTTP range 读取 map NPZ 的 central directory/local header（16 KiB tail + 512 B head），未下载完整 map。
- 结果：
  - 抽样 base/0.0.4 `Town01`、`Town13`，每个 NPZ 都只有 **`arr.npy`** 一个 entry；
  - base Town01 `arr.npy`：compressed **7,613,505 B** / uncompressed **42,543,113 B**；
  - 0.0.4 Town01：compressed **5,124,174 B** / uncompressed **27,842,516 B**；
  - Town13 使用 **ZIP64**（central directory 的 size 是 `0xFFFFFFFF`），`np.load` 能处理，简单 zip 解析器会读错；
  - 本地 DriveTransformer/Orion-Lite loader 都是 `dict(np.load(path, allow_pickle=True))['arr']`；Bench2Drive-Plan 也读 `data['arr']`。
- 结论：map 在 **zip/entry 级别**与 B2D/Plan loader 兼容；但 `arr` 的 object dtype/字段/几何内容未解压验证；map license 仍未声明。
- 新增 `b2d_map_npz_format.json`、`test_b2d_map_npz_format.py`、`B2D_MAP_NPZ_FORMAT.md`；更新 `B2D_ASSET_BUDGET.md` 第 2.1 节。
- 未证明：所有 12 towns 都单 entry、`arr` 的实际 schema、numpy/Python 版本行为、坐标一致性、license。**未下载完整 map/未跑 CARLA/GPU**。
- 详见 `B2D_MAP_NPZ_FORMAT.md`、`experiments/ad_models/README.md` 7dc。
- 本轮未跑 CARLA/GPU；只读 16 KiB range + loader 源码 + CPU 格式校验。

### Round 139（本轮新增：B2D map `arr` schema）

- 读取 `STATE.md` / `SUMMARY.md` 后，下载 **Town01 base/0.0.4 map**（5.1/7.6 MB，仅 /tmp，不提交）做实际 schema 检查。
- 结果：
  - `np.load(... allow_pickle=True)['arr']` 是 **object dtype、shape (98,2)**；`dict(arr)` 可用，key 是 lane ID（0–355，不连续，98 个）；
  - value keys：`-1`、`1`、`Trigger_Volumes`；lane segment keys：`Points`、`Type`、`Color`、`Topology`；
  - point 格式：`((x,y,z),(roll,pitch,yaw))`；Town01 x/y 范围 base 与 0.0.4 相同；
  - 0.0.4 vs base：segments **563→455（−19.2%）**，points **587,574→384,477（−34.6%）**；lane IDs/坐标范围/TrafficLight 数量不变；
  - NONE/Center/Broken 各少 36，TrafficLight 36 不变；符合 0.0.4 去重。
- 结论：base 应开 `legacy_repairs=True`；0.0.4 大概率不需要，但应由代码按版本决定；loader `data['arr']` 契约成立。
- 新增 `b2d_map_arr_schema.json`、`test_b2d_map_arr_schema.py`、`B2D_MAP_ARR_SCHEMA.md`；更新 `B2D_MAP_NPZ_FORMAT.md`、`B2D_ASSET_BUDGET.md`。
- 未证明：其他 11 towns 完全同 schema/数量、所有字段语义、0.0.4 全 towns 都不需要 legacy repairs、坐标与 CARLA 一致性、license。**未跑 CARLA/GPU**。
- 详见 `B2D_MAP_ARR_SCHEMA.md`、`experiments/ad_models/README.md` 7dd。
- 本轮未跑 CARLA/GPU；只读 Town01 map + loader 源码 + CPU schema/去重校验。

### Round 140（本轮新增：B2D route 长度对比）

- 读取 `STATE.md` / `SUMMARY.md` 后，解析 old 220 与 0.0.4 val 的 XML waypoints，计算折线近似长度。
- 结果：
  - old 220：总 **23.107 km**，median **104.328 m**，max **222.273 m**；
  - 0.0.4 val：总 **24.061 km（+4.13%）**，median **129.225 m（+23.86%）**，max **246.733 m**；
  - 0.0.4 中长 route 更多；Town12 总里程 **10.16→13.33 km**，Town15 **0.797→1.227 km**；Town01–07 多数下降；
  - 0.0.4 最长 `37223/Town13` 246.733 m；old 最长 `3785/Town13` 222.273 m。
- 结论：0.0.4 总里程只 +4.1%，但 median +23.9%；不能只按 route 数估评测时间，选 subset 应按总里程/Town 分布。长度是 waypoint 折线近似，不是 CARLA arc/time。
- 新增 `b2d_route_lengths.json`、`test_b2d_route_lengths.py`、`B2D_ROUTE_LENGTHS.md`；更新 `BENCH2DRIVE_004_VAL.md`。
- 未证明：CARLA 实际 arc length/评测耗时、waypoint 采样差异贡献、场景/交通影响、分数可比性。**未跑 CARLA/GPU**。
- 详见 `B2D_ROUTE_LENGTHS.md`、`experiments/ad_models/README.md` 7de。
- 本轮未跑 CARLA/GPU；只读 XML waypoints + CPU 长度统计。

### Round 141（本轮新增：Bench2Drive-Plan MapStore × map `arr`）

- 读取 `STATE.md` / `SUMMARY.md` 后，对照 `MapStore.process_map_logic` 与实际 Town01 base/0.0.4 `arr`。
- 结果：
  - `arr` item 是 `[road_id, dict]`；lane volume 是 segment list，segment 有 `Points/Type/Topology`；
  - Town01 base/0.0.4 均 **98 items / 124 lane entries / 36 trigger volumes**；
  - **所有 lane 都有 Center**；segments missing Points/Topology **0**；
  - `Trigger_Volumes` 全部是 `Type=TrafficLight`，parser 会跳过；
  - parser 的 `-point[0][1]` negative-y 与 map y 范围兼容。
- 结论：B2D-Plan parser 假设与实际 Town01 `arr` **schema 级兼容**；未执行 shapely/scipy 的 `MapStore.from_npz` 几何组装。
- 新增 `b2dplan_mapstore_compat.json`、`test_b2dplan_mapstore_compat.py`、`B2DPLAN_MAPSTORE_COMPAT.md`；复制 `map_processing.py` 快照；更新 `BENCH2DRIVE_PLAN_NOTE.md`。
- 未证明：其他 11 towns、MapStore 实际组装、crosswalk/speed-limit 语义、CARLA 坐标一致性、license。**未跑 CARLA/GPU**。
- 详见 `B2DPLAN_MAPSTORE_COMPAT.md`、`experiments/ad_models/README.md` 7df。
- 本轮未跑 CARLA/GPU；只读 parser 源码 + Town01 map schema + CPU 断言。

### Round 142（本轮新增：Qwen-Drive-1.0）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **Qwen-Drive-1.0-4B** 模型/资产检查。
- 事实：
  - Qwen3.5-4B VLM + BEV perception head + planning expert；代码/权重 **Apache-2.0**，HF not gated；
  - NAVSIM v1.1 PDMS **88.2 SFT / 90.7 RL**（best-of-6 89.3/91.4）；Waymo RFS 7.78/7.91；PhysicalAI minADE 0.34/0.38；
  - HF 全 repo **13,779,476,625 B / 12.83 GiB**：base 9.08 GB + planner SFT 2.08 GB + planner RL 2.08 GB + perception 0.50 GB；
  - 单 planner 推理权重约 **11.66 GB**；激活/FP16/VRAM 未测；
  - README **没有 Bench2Drive/CARLA agent**；只有 NAVSIM/Waymo/open-loop。
- 结论：不是 S7 部署候选/S5 教师；作为 Apache-2.0 强 VLA 参考/未来 B2D 适配对象，进 watchlist。
- 新增 `repos/ad_models/qwendrive/`、`QWENDRIVE_NOTE.md`、`test_qwendrive_contract.py`。
- 未证明：3090 显存/延迟、B2D 适配成本、6V/ego/route 契约、CARLA 闭环。**未下载权重/未跑 CARLA/GPU**。
- 详见 `QWENDRIVE_NOTE.md`、`experiments/ad_models/README.md` 7dg。
- 本轮未跑 CARLA/GPU；只读 repo/HF 元数据 + CPU 契约校验。

### Round 143（本轮新增：InteractVLA）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **InteractVLA**（arXiv 2612.14504）论文检查。
- 事实：
  - 用 imagined interaction 把 action-conditioned future 转成多步 policy experience，GRPO 自提升；推理时 transition/reward 组件丢弃；
  - B2D official 220（未 pin old/0.0.4）：**DS 91.13 ±0.14 / SR 76.27 ±0.67% / Effi 254.60 / Comf 37.02**（3 runs）；
  - NAVSIM v1 93.2 PDMS、v2 91.7 EPDMS、NAVHARD 41.2、5s 88.3；
  - 同表 LinkVLA 91.01/74.55、BLUE 90.58/76.18；DS 仅 +0.12、SR 仅 +0.09，不是决定性领先；
  - **code/weights 未发布**；Stage III 训练用 **32×A100 40GB**。
- 结论：paper-only 强参考；不是 S7 候选/S5 教师；imagined interaction/GRPO 思路可借鉴，但单 3090 不可复现训练。
- 新增 `repos/ad_models/interactvla/`、`INTERACTVLA_NOTE.md`、`test_interactvla_contract.py`。
- 未证明：本地复现、3090 推理、6V fixed-rig、0.0.4 val、license/发布时间。**未跑 CARLA/GPU、未下载权重**。
- 详见 `INTERACTVLA_NOTE.md`、`experiments/ad_models/README.md` 7dh。
- 本轮未跑 CARLA/GPU；只读 arXiv/项目页 + CPU 契约校验。

### Round 144（本轮新增：B2D map Town02/Town10HD + StopSign caveat）

- 读取 `STATE.md` / `SUMMARY.md` 后，下载 Town02/Town10HD base/0.0.4 map（仅 /tmp，不提交）检查变体 schema。
- 结果：
  - Town02：68 items/88 lane entries/24 TrafficLight triggers；0.0.4 segments **421→348（−17.3%）**、points **247,494→175,306（−29.2%）**；
  - Town10HD：88 items/168 lane entries；lane keys `-2/-1/1/2/4/5`；0.0.4 **859→758（−11.8%）**、**414,884→357,313（−13.9%）**；
  - 三个抽样 town 都有 Center、无 missing Points/Topology；0.0.4 去重不是 Town01 特例；
  - **Town10HD 有 15 TrafficLight + 3 StopSign triggers**；B2D-Plan 的 `if Type != 'TrafficLight'` 会把 StopSign 当 crosswalk，**语义上很可能是错的**。
- 结论：Town02/Town10HD schema 与 Town01 一致；B2D-Plan 在 Town10HD 有 StopSign 伪 crosswalk 风险，需 patch 或实际 MapStore/raster 验证。
- 新增 `b2d_map_town_variants.json`、`test_b2d_map_town_variants.py`、`B2D_MAP_TOWN_VARIANTS.md`；更新 `B2D_MAP_ARR_SCHEMA.md`、`B2DPLAN_MAPSTORE_COMPAT.md`、`BENCH2DRIVE_PLAN_NOTE.md`。
- 未证明：其他 9 towns trigger 类型、StopSign 伪 crosswalk 实际影响、MapStore 组装、CARLA 坐标、license。**未跑 CARLA/GPU**。
- 详见 `B2D_MAP_TOWN_VARIANTS.md`、`experiments/ad_models/README.md` 7di。
- 本轮未跑 CARLA/GPU；只读 Town02/Town10HD map + parser 源码 + CPU schema/去重校验。

### Round 145（本轮新增：StopSign 不是 Town10HD 特例）

- 读取 `STATE.md` / `SUMMARY.md` 后，补采样 0.0.4 Town03/Town07 map，检查 Trigger_Volumes 类型。
- 结果：
  - Town03：248 items/400 lane entries；**38 TrafficLight + 20 StopSign**；segments 1,895 / points 837,185；
  - Town07：228 items/280 lane entries；**17 TrafficLight + 19 StopSign**；segments 1,054 / points 429,974；
  - Town03/Town07 都无 missing Center/Points/Topology；
  - Town05 下载截断（13.3/18.4 MB，期望 25.7 MB），未采样；
  - 加上 Town10HD 的 3 个 StopSign，**B2D-Plan 的 StopSign→crosswalk 误分类不是 Town10HD 特例**。
- 结论：抽样的 5 个 town 中，Town03/07/10HD 都有 StopSign triggers；B2D-Plan 会把这些都当 crosswalk。需 patch 或实际 MapStore/raster 验证；其他 7 个 towns 仍未抽样。
- 更新 `b2d_map_town_variants.json`、`test_b2d_map_town_variants.py`、`B2D_MAP_TOWN_VARIANTS.md`。
- 未证明：其他 towns 的 StopSign 数量、伪 crosswalk 实际影响、MapStore 组装、CARLA 坐标、license。**未跑 CARLA/GPU**。
- 详见 `B2D_MAP_TOWN_VARIANTS.md`、`experiments/ad_models/README.md` 7dj。
- 本轮未跑 CARLA/GPU；只读 Town03/Town07 map + parser 源码 + CPU trigger/schema 校验。

### Round 146（本轮新增：Town04/Town06 StopSign 扩展）

- 读取 `STATE.md` / `SUMMARY.md` 后，补采样 0.0.4 Town04/Town06 map，继续扫 Trigger_Volumes。
- 结果：
  - Town04：242 items/463 lanes；**43 TrafficLight + 8 StopSign**；1,886 segments / 2,017,612 points；
  - Town06：160 items/438 lanes；**19 TrafficLight + 1 StopSign**；1,907 segments / 1,571,812 points；
  - 两者无 missing Center/Points/Topology；
  - 加上 Town03/07/10HD，抽样的 7 个 town 中 **5 个有 StopSign**（03:20、07:19、04:8、10HD:3、06:1）；Town01/02 只有 TrafficLight；
  - Town05 仍下载截断，未采样。
- 结论：StopSign→伪 crosswalk 是 **B2D-Plan 的普遍风险**，不是 Town10HD 特例；需 patch `Type == 'StopSign'` 或实际 MapStore/raster 验证。未抽样 towns：05/11/12/13/15。
- 更新 `b2d_map_town_variants.json`、`test_b2d_map_town_variants.py`、`B2D_MAP_TOWN_VARIANTS.md`。
- 未证明：剩余 5 towns、伪 crosswalk 实际影响、MapStore 组装、CARLA 坐标、license。**未跑 CARLA/GPU**。
- 详见 `B2D_MAP_TOWN_VARIANTS.md`、`experiments/ad_models/README.md` 7dk。
- 本轮未跑 CARLA/GPU；只读 Town04/Town06 map + parser 源码 + CPU trigger/schema 校验。

### Round 147（本轮新增：Town05/Town15 StopSign 补齐）

- 读取 `STATE.md` / `SUMMARY.md` 后，重试 Town05、补 Town15（0.0.4）map。
- 结果：
  - Town05：259 items/486 lanes；**54 TrafficLight + 33 StopSign**；2,219 segments / 1,436,254 points；
  - Town15：549 items/744 lanes；**25 TrafficLight + 7 StopSign**；3,475 segments / 3,260,005 points；
  - 两者无 missing Center/Points/Topology；
  - 现在抽样 9 个 towns（01/02/03/04/05/06/07/10HD/15）中 **7 个有 StopSign**（Town03/04/05/06/07/10HD/15）；Town01/02 只有 TrafficLight；
  - 未抽样只剩 Town11/12/13（大文件）。
- 结论：B2D-Plan 的 StopSign→伪 crosswalk 是 **9 town 中 7 个**的普遍风险；需 patch/实际 MapStore 验证。
- 更新 `b2d_map_town_variants.json`、`test_b2d_map_town_variants.py`、`B2D_MAP_TOWN_VARIANTS.md`。
- 未证明：Town11/12/13、伪 crosswalk 实际影响、MapStore 组装、CARLA 坐标、license。**未跑 CARLA/GPU**。
- 详见 `B2D_MAP_TOWN_VARIANTS.md`、`experiments/ad_models/README.md` 7dl。
- 本轮未跑 CARLA/GPU；只读 Town05/Town15 map + parser 源码 + CPU trigger/schema 校验。

### Round 148（本轮新增：B2D-Plan StopSign skip patch）

- 读取 `STATE.md` / `SUMMARY.md` 后，为 B2D-Plan 的 StopSign→伪 crosswalk 风险做本地 patch 建议。
- Patch：
  - 原：`if single_lane['Type'] != 'TrafficLight':`
  - 新：`if single_lane['Type'] not in ('TrafficLight', 'StopSign'):`
- 行为：TrafficLight 跳过；StopSign 跳过（不再建 `crs_info`）；Crosswalk/其他非 traffic 类型仍按 crosswalk 处理。
- Patch 文件 `repos/ad_models/bench2drive_plan/patches/stopsign_skip.patch`，**未 apply 到上游**；只做静态文本/布尔校验，未跑 shapely/scipy MapStore。
- 结论：可避免 7/9 抽样 towns 的 StopSign 伪 crosswalk；但 StopSign 位置信息被丢弃，若下游需要 stop sign 应另建层。
- 新增 `B2DPLAN_STOPSIGN_PATCH.md`、`test_b2dplan_stopsign_patch.py`、patch 文件；更新 `B2DPLAN_MAPSTORE_COMPAT.md`、`B2D_MAP_TOWN_VARIANTS.md`。
- 未证明：patched MapStore 实际运行、raster/规划效果、真正 crosswalk 类型分布、Town11/12/13、license。**未跑 CARLA/GPU**。
- 详见 `B2DPLAN_STOPSIGN_PATCH.md`、`experiments/ad_models/README.md` 7dm。
- 本轮未跑 CARLA/GPU；只读 parser/patch 文本 + CPU 布尔校验。

### Round 149（本轮新增：AgentMoT）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **AgentMoT**（arXiv 2611.30389）论文检查。
- 事实：
  - Agentic Mixture-of-Transformers：Qwen3-VL-2B agent expert + world expert + action expert；Router 选 direct-action/VLA/WAM；agent self-scheduler；
  - B2D **v0.0.3 94.48/85.45**、**v0.0.4 92.33/82.73**；v0.0.4 是新 220；
  - 输入 front RGB + LiDAR + optional rear RGB；输出 6 XY/3s + 20 route；
  - 估计 **209.25→103.57 ms/tick**（−50.51%）在 **RTX 5090**，不含预处理/传输/CPU；
  - **无公开 code/weights**；paper-only。
- 结论：目前最强 PDM-Lite-trained B2D 参考之一；但 v0.0.4 LEAD 95.59/87.28 更高；不是 S7 候选/S5 教师。
- 新增 `repos/ad_models/agentmot/`、`AGENTMOT_NOTE.md`、`test_agentmot_contract.py`。
- 未证明：本地复现、3090 显存/延迟、fixed-rig 6V、训练成本、license/发布时间。**未跑 CARLA/GPU、未下载权重**。
- 详见 `AGENTMOT_NOTE.md`、`experiments/ad_models/README.md` 7dn。
- 本轮未跑 CARLA/GPU；只读 arXiv HTML + CPU 契约校验。

### Round 150（本轮新增：AutoMoT）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **AutoMoT**（ICML 2026，arXiv 2603.14851）代码/权重检查。
- 事实：
  - 异步 Mixture-of-Transformers：4B understanding + 1.6B action；B2D code/weights/PDM-Lite training 已发布；
  - 官方 B2D **87.34/70.00**；AgentMoT 表里的 **89.42/74.09 是 AutoMoT+**，不是同一变体；
  - 输入 **1× front RGB 1024×512 FOV110 + LiDAR + IMU/GPS/SPEED**；不是 fixed-rig 6V；
  - `model.safetensors` **13,441,415,278 B / 12.52 GiB**；HF repo 13.45 GB；
  - HF 权重 **Apache-2.0**，但 GitHub release **无 root LICENSE**；NuSync 数据集 license 未声明；
  - 环境 Python3.10/torch2.7.1+cu128/FA2.8.3/CARLA0.9.15；训练目标单 80GB GPU。
- 结论：不是 S7 drop-in（1V FOV110+LiDAR vs 6V FOV64.5）；但 code/weights 已发布，是 1V+LiDAR 强参考。3090 推理/显存未测。
- 新增 `repos/ad_models/automot/`、`AUTOMOT_NOTE.md`、`test_automot_contract.py`。
- 未证明：3090 推理、fixed-rig 适配、0.0.4 val、训练复现、license 统一性。**未下载权重/未跑 CARLA/GPU**。
- 详见 `AUTOMOT_NOTE.md`、`experiments/ad_models/README.md` 7do。
- 本轮未跑 CARLA/GPU；只读 repo/HF/agent 源码 + CPU 契约校验。

### Round 151（本轮新增：BridgeDrive）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **BridgeDrive**（ICLR 2026，arXiv 2509.23589）代码/权重检查。
- 事实：
  - anchor-guided diffusion bridge planner；code、train/eval、LEAD/DiffusionDrive/Fail2Drive 适配、m1/m2 checkpoint 已发布；
  - B2D **PDM-Lite 87.99/74.99**、**LEAD 96.34±0.55/89.25±0.50**；LEAD 是目前最高 B2D 表之一；
  - LEAD 适配 config 是 **3 相机 + LiDAR + 4 radar**，不是 fixed-rig 6V；
  - 2×628,229,498 B checkpoint；HF total 1,256,470,052 B / 1.17 GiB；
  - GitHub root LICENSE 缺失；HF 权重无 license card；上游 MIT 不自动覆盖；
  - 220 routes，未 pin old/0.0.4。
- 结论：强 planner 参考，但 3V+LiDAR+4R 与 fixed-rig 6V+1L+5R 不匹配，不是 S7 drop-in；3090 推理/显存未测。
- 新增 `repos/ad_models/bridgedrive/`、`BRIDGEDRIVE_NOTE.md`、`test_bridgedrive_contract.py`。
- 未证明：3090 推理、fixed-rig 适配、0.0.4 val、训练复现、license 再分发。**未下载权重/未跑 CARLA/GPU**。
- 详见 `BRIDGEDRIVE_NOTE.md`、`experiments/ad_models/README.md` 7dp。
- 本轮未跑 CARLA/GPU；只读 repo/HF/config 源码 + CPU 契约校验。

### Round 152（本轮补检：Fail2Drive 代码级/路线级兼容性）

- 读取 `STATE.md` / `SUMMARY.md` 后，对第 42/43 轮已引入的 **Fail2Drive** 做代码级/路线级补检（不重复文献/README 部分）。
- 事实：
  - 200 条 route = **100 对 Base/Generalization**；17 个长尾场景族；全部 **Town13**；
  - 每条 XML 1 条 route、**2 个 keypoint**、200/200 有 weathers；100/100 配对 town+waypoints 一致；
  - 31 个 scenario type；与 B2D 0.0.4 val 交集 **13**、F2D-only **18**；B2D val 是 220 条/42 类型/17–68 waypoints；
  - 施工相关 20 对/split（40 条）；施工+障碍+封路 45 对/split（90 条）；
  - 定制 CARLA 0.9.15 simulator **12,783,415,657 B / 11.91 GiB**；HF 无 license card；repo **MIT**；
  - 环境 Python3.10.15/torch2.5.0/torchvision0.20.0/carla0.9.15；baseline 1V 1024×512 FOV110+LiDAR，不是 fixed-rig 6V；
  - **plugin 分支明确支持已有 Bench2Drive/leaderboard 工程**；B2D-only agent 需处理 `get_metric_info()`。
- 交叉结果（BridgeDrive README，3 seeds，非本地实测）：F2D Gen DS/SR — HiP-AD **67.1/56.7**、SimLingo **71.7/55.0**、TFv6 **79.5/70.7**、BridgeDrive **81.9/75.0**；长尾 SR 明显低于 B2D 220。
- 结论：Fail2Drive 是 S5/S7 的 held-out 长尾评测环境，不是可部署模型；plugin 可接 B2D，但需 12.78GB 定制 simulator，且 HF 资产 license 未声明。
- 补全本地快照 `repos/ad_models/fail2drive/`（200 route XML + FACTS/route_index/source）、`FAIL2DRIVE_NOTE.md`、`test_fail2drive_contract.py`。
- 未证明：simulator 可启动、S7 6V agent 能直接通过 F2D evaluator、任何本地 DS/SR、资产再分发 license。**未下载 simulator/权重、未跑 CARLA/GPU**。
- 详见 `FAIL2DRIVE_NOTE.md`、`experiments/ad_models/README.md` 7dq。
- 本轮未跑 CARLA/GPU；只读 repo/HF/route XML + CPU 契约校验。

### Round 153（本轮新增：WZPlanner / MCL-VLA）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增两篇 2026 论文检查：
  - **WZPlanner / WorkZonePlan**（arXiv 2609.19393，CMU）：work-zone 数据集 149,478 synthetic + 5,178 real；76 场景 ×3 天气 = **228 条 B2D-format 路线**；211 条共同对比；BF++ 63.0/64.4 DS vs SimLingo 59.3、TF++ 26.1；BF++ 33.5/34.77M、9.6/11.3 ms（RTX 5070 Ti）；**代码/数据链接 404**；1V 窄前视，不是 fixed-rig 6V。
  - **MCL-VLA**（arXiv 2612.17896，Valeo.ai 等）：FastVLM-0.5B、644M/150M、K=3 多假设；单前视 1024×512 FOV110；B2D **92.59/80.76**（论文称 image-only 最高）；F2D Gen **78.5/67.0/72.3**；1.58/1.64 s/tick；**code/checkpoints 未发布**。
- 结论：WZPlanner 是 S5 施工区 benchmark/数据设计参考，但代码/数据不可用；MCL-VLA 是 S7 image-only 参考/watchlist，但非 6V、超 1s、未放权重。两者都不改变 AlignDrive primary。
- 新增 `repos/ad_models/wzplanner/`、`repos/ad_models/mclvla/`、`WZPLANNER_NOTE.md`、`MCLVLA_NOTE.md`、两个 CPU-only 契约测试。
- 未证明：任何本地复现、3090 显存/延迟、fixed-rig 6V 适配、代码/权重 license。**未下载权重/数据、未跑 CARLA/GPU**。
- 详见 `WZPLANNER_NOTE.md`、`MCLVLA_NOTE.md`、`experiments/ad_models/README.md` 7dr/7ds。
- 本轮未跑 CARLA/GPU；只读 arXiv PDF/HTML + GitHub/HF 搜索 + CPU 契约校验。

### Round 154（本轮新增：ActionTTT / UNIVERSE）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增两篇 2026 论文检查：
  - **ActionTTT**（arXiv 2612.11112，Bosch Research/Tongji 等）：几何约束 test-time training；冻结 backbone + 单步 TTT head + DepthTTT/PointAhead；B2D 220 用 BridgeDrive backbone **97.07/89.6**，256.2 ms/frame（B300）；NAVSIM 94.8/94.2 PDMS；5 个 backbone；**无 code/weights**。
  - **UNIVERSE**（NeurIPS 2026，arXiv 2607.05133）：单 mask-modulated DiT 视频-动作模型；code **Apache-2.0**，HF checkpoint **9.33 GiB** + Wan2.2 基座；B2D 是 **front-camera zero-shot 开环** L2 1.33m / collision 1.19%，不是闭环 DS/SR；输入 480×832、5 history、2Hz、3 步采样。
- 结论：ActionTTT 是 S7 planner 的“几何安全修正”参考，但无代码；UNIVERSE 是可用 code/weights 的视频-动作参考，但 B2D 只有开环、单前视。两者都不改变 AlignDrive primary。
- 新增 `repos/ad_models/actionttt/`、`repos/ad_models/universe/`、`ACTIONTTT_NOTE.md`、`UNIVERSE_NOTE.md`、两个 CPU-only 契约测试。
- 未证明：本地复现、3090 显存/延迟、fixed-rig 6V 适配、闭环 DS/SR、权重/基座 license。**未下载权重/数据、未跑 CARLA/GPU**。
- 详见 `ACTIONTTT_NOTE.md`、`UNIVERSE_NOTE.md`、`experiments/ad_models/README.md` 7dt/7du。
- 本轮未跑 CARLA/GPU；只读 arXiv PDF + repo/config/HF 元数据 + CPU 契约校验。

### Round 155（本轮新增：FIVE-VLA）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **FIVE-VLA**（NeurIPS 2026，arXiv 2609.18623）代码/权重检查。
- 事实：
  - Bosch/Five AI；**641M** 参数；FastViTHD 把 **448×896 → 98 tokens**；RAM 17M 复用上一帧 action tokens；efficient 模式不生成 text/CoT；
  - B2D **90.95/77.27**（mean ability 78.75）；F2D InDist **86.0/83.7/84.8**、Gen **77.5/67.0/71.9**；
  - SR 77.27 高于 AlignDrive 73.18、SparseDriveV2 70.00、HiP-AD 69.09；DS 90.95 比 LinkVLA 91.01 低 0.06；
  - A100 **29.96 fps**、T4 FP16 **14.2 fps**、T4 BF16 **3.89 fps**；8–30× 加速；
  - 单前视 448×896；支持 1/4 cameras；不是 fixed-rig 6V；
  - repo `fiveai/five-vla` **只有 README + asset**，无 LICENSE；checkpoint **“Coming soon”**。
- 结论：FIVE-VLA 是目前最强 1V camera-only 参考之一，SR 高于 AlignDrive/SparseDriveV2；但权重未发布，不能 smoke/复现。若 checkpoint 发布且 3090 ≥10 fps，可能成为 1V fallback 首选；AlignDrive 仍是 6V primary。
- 新增 `repos/ad_models/fivevla/`、`FIVEVLA_NOTE.md`、`test_fivevla_contract.py`。
- 未证明：本地复现、3090 显存/延迟、fixed-rig 6V 适配、FOV/标定细节、权重 license。**未下载权重/未跑 CARLA/GPU**。
- 详见 `FIVEVLA_NOTE.md`、`experiments/ad_models/README.md` 7dv。
- 本轮未跑 CARLA/GPU；只读 arXiv PDF + repo/HF 元数据 + CPU 契约校验。

### Round 156（本轮新增：Safe2Drive）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **Safe2Drive (S2D)**（arXiv 2606.00191，CMU/BITS）安全评测检查。
- 事实：
  - **100 条场景 = 75 work-zone + 10 pedestrian-jaywalking + 15 occluded-VRU**；CARLA Town01–Town10；Bench2Drive evaluator path / CARLA Leaderboard 2.0；
  - 新指标 **SDS = DSsafe × Comfort**，加入 pre-crash braking、work-zone object contact（0.5）、lane-corridor deviation、20 帧 smoothness；
  - LEAD（3V+2L+4R，TFv6 ResNet-34）B2D **94.70/82.10** → S2D **39.95/37.00**，SDS **11.85**；
  - SimLingo（vision-only）B2D **85.07/67.27** → S2D **41.00/48.00**，SDS **15.27**；
  - work-zone 子集：LEAD **39.11/34.67**（36.00% collision）、SimLingo **33.29/40.00**（45.33% collision）；
  - code/videos **未发布**；S2D 是 Town01–10，不能与 B2D 0.0.4（以 Town12/13 为主）直接横比。
- 结论：S2D 是 S5 施工区评测的高优先级设计参考，也是 S7 上线前的安全回归；B2D 聚合 DS 会掩盖施工区/行人/遮挡失败。当前无 code，只能按论文复现设计。
- 新增 `repos/ad_models/safe2drive/`、`SAFE2DRIVE_NOTE.md`、`test_safe2drive_contract.py`。
- 未证明：本地 CARLA 复现、S7 6V 在 S2D 的表现、与 B2D 0.0.4 的可比性、code/data license。**未下载 code/data/权重、未跑 CARLA/GPU**。
- 详见 `SAFE2DRIVE_NOTE.md`、`experiments/ad_models/README.md` 7dw。
- 本轮未跑 CARLA/GPU；只读 arXiv PDF + CPU 契约校验。

### Round 157（本轮新增：PACR）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **PACR**（arXiv 2612.03194，University of Macau/Afari）代码/权重/benchmark 检查。
- 事实：
  - **Apache-2.0** code（`lensfa-lzd/PACR`）+ benchmark（`lensfa-lzd/Bench2Drive-PACR`）+ HF 权重（`lensfa/PACR`，**4.37GB**，2×2.185GB checkpoints）；
  - plug-and-play loss：`pacr_loss(xy, vehicle, road, first_t=0.5, dt=0.5)`，输入 `[...,P,2]`、**P≥4**、不含当前 pose、CPU/GPU；DiffAD 用 6 waypoints，weight 1.0；
  - **Bench2Drive-PACR**：官方 220 routes ×4 车 = **880 episodes/model**；micro/passenger/performance/van；5 天气/摩擦 1.00→0.35；指标 DS/SR + PVR/CSR/PTR；
  - 环境：Python 3.8.20、torch 2.4.1+cu118、CARLA 0.9.15、**RTX 3090 24GB**；
  - DiffAD：Van **38.11/8.2 → 43.33/16.4**；Micro **68.09/38.6 → 70.36/42.3**；PVR 最多降 56%；最大 +10.80 DS（VAD Micro）；
  - Bench2Drive-PACR 是 4 车/摩擦扩展，**不是官方单平台 B2D 220 排行榜**。
- 结论：PACR 是 S7 高优先级、可落地的 planner 正则化候选；loss 可直接加到 AlignDrive/SparseDriveV2/HiP-AD 微调，参考 3090/CARLA 0.9.15。但未本地跑，fixed-rig 6V 兼容性/权重 license 细节未验证。
- 新增 `repos/ad_models/pacr/`、`PACR_NOTE.md`、`test_pacr_contract.py`。
- 未证明：本地 loss 数值/训练、3090 延迟、fixed-rig 6V 适配、与三大候选的接口兼容、与官方 B2D 220 的可比性。**未下载权重/未跑 CARLA/GPU**。
- 详见 `PACR_NOTE.md`、`experiments/ad_models/README.md` 7dx。
- 本轮未跑 CARLA/GPU；只读 arXiv PDF + repo/HF 元数据 + CPU 契约校验。

### Round 158（本轮新增：DRIFT）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **DRIFT**（arXiv 2611.24719，TUM/BMW）代码/权重检查。
- 事实：
  - **255M with LM / 120M without LM**；LM 是 **SmolLM2-135M**；surrogate reasoning + 运行时 reasoning rate；
  - **front camera only**；输出 spatial path + temporal waypoints + target speed；不是 fixed-rig 6V；
  - B2D **97.03/89.39**（w/ LM，RR=2）、**95.97/86.52**（w/o LM）；比 LinkVLA 91.01/74.55 +6.0 DS/+14.8 SR，参数少 4×；比 BridgeDrive 96.34/89.25 +0.7 DS（run variance 内）；SR 仍低于 LEAD/PDM-Lite；
  - Jetson AGX Orin：w/o LM **35.07 ms / 28.52 FPS**、0.48 GiB；w/ LM RR=1 **172.03 ms / 5.81 FPS**、1.69 GiB；
  - repo `drift-e2e/DRIFT` **只有 153-byte README**，无 LICENSE、无 code/weights。
- 结论：DRIFT 是当前最强 1V fallback 候选之一（无 LM 95.97/86.52、28.5 FPS），若发布且 3090 ≥10 FPS，可能取代 FIVE-VLA 成为 1V fallback 首选；但当前不能 smoke/复现。AlignDrive 仍是 6V primary。
- 新增 `repos/ad_models/drift/`、`DRIFT_NOTE.md`、`test_drift_contract.py`。
- 未证明：本地复现、3090 显存/延迟、fixed-rig 6V 适配、RR=2 精确延迟、code/weights license。**未下载权重/未跑 CARLA/GPU**。
- 详见 `DRIFT_NOTE.md`、`experiments/ad_models/README.md` 7dy。
- 本轮未跑 CARLA/GPU；只读 arXiv PDF + repo/项目页 + CPU 契约校验。

### Round 159（本轮新增：TD-SRFT）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **TD-SRFT**（AAAI 2027，arXiv 2612.17955）post-training 方法检查。
- 事实：
  - takeover-driven single-stage post-training：takeover collector + expert-anchored SFT + pseudo-simulation RL + **CODA**（RL gate + adaptive sampling）+ 迭代课程；
  - SimLingo **86.06/68.52 → 91.41/77.78**；TFv5 **79.04/67.58 → 85.01/68.98**；Longest6 v2 **29/65 → 36/76**；
  - 多轮 DS 86.06→89.94→90.80→91.21→91.41；SR 第 3 轮 78.70、第 4 轮 77.78；
  - CODA 单轮 ablation 87.54/71.30 → 89.94/75.00；
  - 计算：**8×H20，146.93 GPU-hours/轮**；多轮更高；
  - **无 code/weights**；不是新模型，是 post-training 方法。
- 结论：TD-SRFT 是 S7 “用 takeover 数据持续改进”的方法参考，尤其适合 AlignDrive/SparseDriveV2/HiP-AD 的失败恢复；但无 code、单卡 3090 成本未知，当前不能接入。B2D 91.41/77.78 低于 DRIFT 97.03/89.39，略高于 FIVE-VLA 90.95/77.27（不同 base/protocol）。
- 新增 `repos/ad_models/tdsrft/`、`TDSRFT_NOTE.md`、`test_tdsrft_contract.py`。
- 未证明：本地复现、3090 单卡时间、fixed-rig 6V 适配、与三大候选的接口、多轮完整成本、code/weights license。**未下载权重/未跑 CARLA/GPU**。
- 详见 `TDSRFT_NOTE.md`、`experiments/ad_models/README.md` 7dz。
- 本轮未跑 CARLA/GPU；只读 arXiv PDF + CPU 契约校验。

### Round 160（本轮补检：PACR loss CPU smoke on S7 6×2）

- 读取 `STATE.md` / `SUMMARY.md` 后，对 Round 157 的 **PACR** 做真实代码级 CPU smoke；不是新论文。
- 环境：`vla-adapter` env，torch **2.7.1+cu128**，`CUDA_VISIBLE_DEVICES=""`，`device=cpu`，`torch.cuda.is_available()=False`；未占 GPU。
- 结果：
  - S7 风格 `[1,6,2]` straight **loss=0.0**；6×2 形状/0.5s 时间契约兼容；
  - aggressive turn 对 passenger/dry 仍 **0.0**；对 **van/snow loss=0.15651825**、grad abs sum **5.41398**；
  - batch/time `[2,3,6,2]` → `[2,3]`；P=4/6/30、float32/float64 全部 finite；
  - 4 vehicles ×3 roads 全部 finite；P<4、last dim≠2、int dtype、dt=0 都抛 `ValueError`。
- 结论：PACR released loss 可直接吃 S7 6×2，shape/grad/数值 smoke 通过；但还没用真实 S7 轨迹/车辆参数、没训练/闭环，不能声称 IVFC 有效。
- 新增 `repos/ad_models/pacr/src/pacr/`（released loss 快照）、`test_pacr_cpu_smoke.py`、`PACR_CPU_SMOKE.md`；更新 `PACR/FACTS.json`。
- **CPU-only**；未下载权重/未跑 CARLA/GPU。
- 详见 `PACR_CPU_SMOKE.md`、`experiments/ad_models/README.md` 7ea。

### Round 161（本轮新增：Longest6 v2）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **Longest6 v2** 路线/schema 检查（`carla_garage` `leaderboard_2`）。
- 事实：
  - **36 routes**，id 0–35；**Town01–06 各 6 条**；
  - 14–75 waypoints，median 41；长度 **0.686–2.842 km，median 1.556 km，total 55.618 km**；
  - 36/36 split 文件都有 `<weathers>`、`<waypoints><position>`、`<scenarios>`；
  - **schema 坑**：combined `longest6.xml` 是旧格式（直接 `<waypoint>`、单数 `<weather>`、无 scenarios）；`carla_garage` parser 读 `<position>`；必须用 `longest6_split/*.xml`；
  - split 实测 **6 种 scenario type**，README 说 7 种；第 7 种未观察到；
  - 与 B2D 0.0.4 val 比：36 vs 220 routes，55.618 vs 24.061 km，median 1556 vs 129 m；长程补充，不能直接横比；
  - 训练 Town01–06 允许 → **不是 held-out 泛化集**；
  - CARLA 0.9.15 + Leaderboard 2.0 logic；code MIT；route data 来自 Leaderboard 1.0。
- 结论：Longest6 v2 是 S7 的长程累积误差补充评测；36 条 split 文件可直接用标准 parser；combined XML 不能直接用；与 B2D/F2D/S2D 互补。
- 新增 `repos/ad_models/longest6/`（36 split XML + combined + FACTS/route_index/LICENSE）、`LONGEST6_NOTE.md`、`test_longest6_contract.py`。
- 未证明：S7 fixed-rig 6V 在 Longest6 的表现、与 B2D 0.0.4 可比性、第 7 种 scenario、route data 再分发 license、CARLA 运行时。**未跑 CARLA/GPU**。
- 详见 `LONGEST6_NOTE.md`、`experiments/ad_models/README.md` 7eb。
- 本轮未跑 CARLA/GPU；只读 repo/route XML + CPU 契约校验。

### Round 162（本轮新增：Patronus）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **Patronus**（arXiv 2611.38400，Texas A&M）架构/audit 检查。
- 事实：
  - hybrid neuro-symbolic：**IRONMAN** = **TONY** 确定性 planner/safety（20Hz）+ **JARVIS** 异步 **Alpamayo 1.5 10B** VLA；Dr. STRANGE offline under development；
  - 10B VLA **4-bit NF4 + 16-bit autocast**，~7.6GB，与 CARLA 共用 **RTX 5080 16GB**；
  - JARVIS **8.4–24.0s/call，median 10.9s**，远超 6.4s horizon；只能异步；
  - CARLA 0.9.15 Town01 audit：**36 episodes / 39,207 ticks / 32.7min / RTF 0.49**；4 collision episodes；MAINTAIN 90.8%；8 escalations/3 executed；22.9% ticks REQUESTING；veto 0；
  - ground-truth perception、单 town、无 Bench2Drive DS/SR；**无 code/weights**。
- 结论：Patronus 是 S7 “慢 VLA + 快安全层”的架构参考，也是 S5“长尾/死锁不 freeze”的设计参考；但不是可部署模型，也没有 B2D 分数。
- 新增 `repos/ad_models/patronus/`、`PATRONUS_NOTE.md`、`test_patronus_contract.py`。
- 未证明：真实传感器、多 town、B2D 220、3090 latency、S7 6V 接口、code/weights license。**未跑 CARLA/GPU、未下载权重**。
- 详见 `PATRONUS_NOTE.md`、`experiments/ad_models/README.md` 7ec。
- 本轮未跑 CARLA/GPU；只读 arXiv PDF + CPU 契约校验。

### Round 163（本轮新增：AnchorVLA）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **AnchorVLA**（arXiv 2607.03182v2，Tsinghua/Southeast/Meituan/Dongfeng）检查。
- 事实：
  - **InternVL2-1B**（InternViT-300M + Qwen2-0.5B-Instruct）；**DAAR K=100 anchors / M=6 candidates**；**DARF 2 Euler steps**；
  - 输出 **20 direction waypoints @1m + 10 velocity waypoints @2.5s**；front-view camera only；不是 fixed-rig 6V；
  - B2D **DS 89.92 / SR 77.28 / efficiency 251.14 / comfort 28.94**；SR 高于 LinkVLA 74.55、BridgeDrive 74.99；DS 略低于 LinkVLA 91.01；
  - latency **74 ms**（Table 6，完整轨迹生成、无 shared CoT）；SimLingo 38ms、SimLingo-AR 361ms；Table 1 的 251.14 是 efficiency，不是 latency；
  - 训练：DAAR 15 epochs 8×A100 batch16；DARF 15 epochs 4×A100 batch32；
  - **无 code/weights**。
- 结论：AnchorVLA 是 1V latency/架构参考；74ms + 77.28 SR 有吸引力，但输出 20+10 不是 6×2、无权重、非 6V，当前不能 smoke/复现。
- 新增 `repos/ad_models/anchorvla/`、`ANCHORVLA_NOTE.md`、`test_anchorvla_contract.py`。
- 未证明：本地复现、3090 latency/显存、fixed-rig 6V 适配、20+10→6×2 转换、code/weights license。**未跑 CARLA/GPU、未下载权重**。
- 详见 `ANCHORVLA_NOTE.md`、`experiments/ad_models/README.md` 7ed。
- 本轮未跑 CARLA/GPU；只读 arXiv PDF + CPU 契约校验。

### Round 164（本轮新增：SteerVLA / Bench2Drive-LongTail）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **SteerVLA**（arXiv 2602.08440v2，Stanford/UC Berkeley）检查。
- 事实：
  - hierarchical **VLM → language → VLA**：高层 InternVL2-1B VLM 出 reasoning + meta-action；低层 InternVL2-1B VLA + 2 MLP waypoint heads；
  - B2D **90.71/73.64** vs SimLingo 85.94/66.82（+4.77 DS）；
  - **Bench2Drive-LongTail** 11 类/**80 路由**：SteerVLA **91.91** vs SimLingo **83.87**（+8.04）；
  - Construction Zone **96.50 vs 62.66**；Traffic Accident **86.33 vs 68.91**；Blocked Intersection **100 vs 76.86**；Jaywalking 95 vs 100；
  - latency **2.51s on L40**，论文同时称 20Hz closed-loop；high/low 拆分未写清；
  - 单前视，不是 fixed-rig 6V；**无 code/weights**。
- 结论：SteerVLA 是 S5 施工区长尾的强参考（+33.84），也是 S7“慢高层 VLM + 快低层 VLA”的架构参考；但无 code/weights，2.51s 只能异步，非 6V。
- 新增 `repos/ad_models/steervla/`、`STEERVLA_NOTE.md`、`test_steervla_contract.py`。
- 未证明：本地复现、high/low latency 拆分、3090 latency、fixed-rig 6V、80 路由具体 ID、code/weights license。**未跑 CARLA/GPU、未下载权重**。
- 详见 `STEERVLA_NOTE.md`、`experiments/ad_models/README.md` 7ee。
- 本轮未跑 CARLA/GPU；只读 arXiv PDF + CPU 契约校验。

### Round 165（本轮新增：SWIFT）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **SWIFT**（arXiv 2611.23813，Hello Robotaxi/Zhejiang/Tongji）异步 world-action 系统检查。
- 事实：
  - 双 GPU 架构：后台 **2B Video DiT**（Cosmos-Predict2.5 init）更新世界 K/V；前台 **0.3B Action DiT** + freshness carrier（16.97–19.23ms）+ 可选 5.2M scorer；相对同步 **4.7×**；
  - B2D **6 cameras 288×512**：**DS 80.30±0.32 / SR 56.36±0.79**，Emergency Brake 88.33、Give Way 60.00；前景延迟 **109.9ms**；camera-only world-action 里 DS 最高；
  - NAVSIM **94.2 PDMS** at 198.4ms；Waymo hidden **8.0050 RFS**；nuScenes 0.54m/0.03%；
  - 2× H20；6 相机 B2D 协议不是 IVFC fixed-rig；无 LiDAR；**无 code/weights**。
- 结论：SWIFT 是 S7 **6V 异步 world-action 架构参考**；前景 109.9ms 有价值，但 DS 低于 AlignDrive/SparseDriveV2/HiP-AD，且双 H20/无 code/weights，单 3090 未测。
- 新增 `repos/ad_models/swift/`、`SWIFT_NOTE.md`、`test_swift_contract.py`。
- 未证明：本地复现、单 3090 可行性、fixed-rig 6V 适配、CARLA 运行时、code/weights license、S5 效果。**未跑 CARLA/GPU、未下载权重**。
- 详见 `SWIFT_NOTE.md`、`experiments/ad_models/README.md` 7ef。
- 本轮未跑 CARLA/GPU；只读 arXiv PDF/HTML + CPU 契约校验。

### Round 166（本轮补检：Bench2Drive-PACR 车辆/传感器 profile vs S7 fixed-rig）

- 读取 `STATE.md` / `SUMMARY.md` 后，对 Round 157 的 **PACR** 做代码级车辆/传感器 profile 兼容性检查；不是新论文。
- 事实：
  - 4 profiles：passenger（`sensors: {}`，保持 agent 原生）、micro/performance/van（各 6 cameras + IMU/GPS）；
  - 非 passenger profile **没有 LiDAR/radar**；S7 fixed-rig 有 6V + 1 LiDAR + **5 radar** + IMU/GPS；
  - `remap_sensor()` 只替换已知 sensor id 的 **x/y/z**；S7 的 LIDAR_TOP/5 RADAR 不在 mounts → 保留原 MKZ 位置并 warning；相机 FOV/分辨率/旋转不 remap；
  - challenge 限制：QUALIFIER 4 cam/1 LiDAR/**2 radar**；SENSORS 8 cam/2 LiDAR/**4 radar**；S7 **5 radar 超限**，qualifier 6 cam 也超限；
  - `MAX_ALLOWED_RADIUS_SENSOR` 100.0（`SAVE_PATH`）或 3.0；S7 全部 <3.0；PACR van CAM_FRONT radius ≈3.75 >3.0；
  - weather friction：rain 0/30/60/100 → 1.00/0.75/0.55/0.35。
- 结论：S7 只有 passenger profile 能原样保留 fixed-rig 全传感器；micro/performance/van 只重定位 6 相机，LiDAR/radar 留在 MKZ 位置，且 5 radar 过不了 challenge 限制；PACR 四车结果不能当 S7 fixed-rig 四车结论。
- 新增 `repos/ad_models/pacr/bench2drive_pacr/` 快照、`PACR_SENSOR_PROFILE.md`、`test_pacr_sensor_profile.py`。
- 未证明：CARLA 运行时、`tools/evaluate.py` 是否调用 challenge 验证、FOV/旋转 remap、van radius 在 `SAVE_PATH` 模式下的行为。**CPU-only；未跑 CARLA/GPU**。
- 详见 `PACR_SENSOR_PROFILE.md`、`experiments/ad_models/README.md` 7eg。
- 本轮未跑 CARLA/GPU；只读 YAML/Python/Rig JSON + CPU 契约校验。

### Round 167（本轮补检：Longest6 parser 实际解析）

- 读取 `STATE.md` / `SUMMARY.md` 后，对 Round 161 的 Longest6 做**实际 parser 代码级检查**；不是新论文。
- 用真实 `carla_garage` `RouteParser.parse_routes_file()` + 最小 CARLA stub（Location/Rotation/Transform/WeatherParameters/RoadOption）：
  - **36/36 split 文件解析成功**；合计 **1466 keypoints / 429 scenarios**；
  - 每个文件 keypoints/scenarios 数与 XML 一致，weather 非空；
  - combined `longest6.xml` 抛 `AttributeError: 'NoneType' object has no attribute 'iter'`（无 `<waypoints>/<scenarios>`）。
- 结论：确认必须用 `longest6_split/*.xml`；combined XML 不是“静默 0 scenario”，而是 parser 直接崩。S7 长程评测输入应锁 split 文件。
- 新增 `test_longest6_parser.py`、`LONGEST6_PARSER.md`；未改 carla_garage 代码。
- 未证明：CARLA 0.9.15 运行时、RouteScenario/GlobalRoutePlanner 展开、天气数值范围、S7 6V 在 Longest6 的表现。**CPU-only；未跑 CARLA/GPU**。
- 详见 `LONGEST6_PARSER.md`、`experiments/ad_models/README.md` 7eh。
- 本轮未跑 CARLA/GPU；只读 Python/XML + CPU 契约校验。

### Round 168（本轮补检：PACR evaluator sensor validation 路径）

- 读取 `STATE.md` / `SUMMARY.md` 后，对 Round 166 的 PACR sensor profile 补检本地评测验证路径；不是新论文。
- 事实：
  - `tools/evaluate.py` → `b2d_pacr.queue.execute` → `runner.py` 启动 `leaderboard_evaluator.py`；
  - runner **不传 `--track`**；evaluator 默认 `--track SENSORS`；DiffAD agent `self.track = Track.SENSORS`；
  - evaluator 在 sensor 初始化时调用 `validate_sensor_configuration(self.sensors, track, args.track)`；
  - `SENSORS_LIMITS`: camera 8 / LiDAR 2 / **radar 4**；`QUALIFIER`: 4/1/2；**5 radar 在任何常规 track 下都超限**（MAP 也用 SENSORS_LIMITS）；
  - S7 6V+1L+5R → `SensorConfigurationInvalid: Too many sensor.other.radar used! ...`；**本地 evaluate.py 不绕过验证**。
- 结论：S7 不能直接跑 PACR；必须先去掉/合并一个 radar（≤4）或改验证逻辑（不建议）。Round 166 的开放问题已关闭。
- 新增快照 `repos/ad_models/pacr/bench2drive_pacr/{leaderboard_evaluator.py,runner.py,queue.py,tools_evaluate.py,diffad_agent.py}`、`test_pacr_evaluator_validation.py`、`PACR_EVALUATOR_VALIDATION.md`。
- 未证明：真实 CARLA/evaluator 异常触发、ROS/其他 agent track、修改建议的运行时效果。**CPU-only；未跑 CARLA/GPU**。
- 详见 `PACR_EVALUATOR_VALIDATION.md`、`experiments/ad_models/README.md` 7ei。
- 本轮未跑 CARLA/GPU；只读 Python 源码 + CPU 契约校验。

### Round 169（本轮补检：B2D 0.0.4 + Fail2Drive parser 兼容性）

- 读取 `STATE.md` / `SUMMARY.md` 后，用真实 `carla_garage` `RouteParser` + CARLA stub 全量解析 B2D 0.0.4 val 与 F2D 200 split；不是新论文。
- 事实：
  - **B2D 0.0.4 val：220/220 解析**；keypoints 17–68、total 10,258；scenario configs total 220；towns 12 个；
  - **F2D：200/200 解析**；每条 2 keypoints；scenario count 分布 **0:31, 1:159, 2:10**；total scenario entries **179**；types 31；weathers 200/200；
  - **31 条 Base 路由 `<scenarios/>` 为空**：FullyBlocked 5、OppositeConstruction 5、PassableObstacles 5、PedestriansOnRoad 5、RightConstruction 5、Wall 5、PedestrianCrowd 1；其 Gen（id+1000）至少 1 个 scenario（如 FullyBlocked→RoadBlocked）；
  - 10 条双 scenario：Base_Animals 6、Gen_PedestrianCrowd 4；
  - 含义：31/100 的 Base→Gen 是“无 scenario → 添加 hazard”，不是同类型属性 shift；F2D Base 分数不能都当有 hazard 的 in-distribution。
- 更新 F2D `FACTS.json` / `FAIL2DRIVE_NOTE.md` 记录该分布；新增 `test_b2d_f2d_parser.py`、`B2D_F2D_PARSER.md`。
- 未证明：CARLA 运行时、F2D custom scenario classes/assets、RouteScenario/GlobalRoutePlanner、S7 6V 结果。**CPU-only；未跑 CARLA/GPU**。
- 详见 `B2D_F2D_PARSER.md`、`experiments/ad_models/README.md` 7ej。
- 本轮未跑 CARLA/GPU；只读 Python/XML + CPU 契约校验。

### Round 170（本轮补检：S7 5 radar 跨评测器 sensor limit）

- 读取 `STATE.md` / `SUMMARY.md` 后，扫描本地 Leaderboard/B2D/PACR/InterFuser wrapper，检查 S7 fixed-rig 的 sensor 数量是否合规；不是新论文。
- 事实：
  - 所有主要 wrapper 的 SENSORS 上限：camera **8**、LiDAR **2**、radar **4**；QUALIFIER：4/1/2；InterFuser 旧限制 radar **2**；
  - S7 fixed-rig：6 cameras + 1 LiDAR + **5 radar** + GNSS/IMU；
  - camera 6 ≤8、LiDAR 1 ≤2 通过；**5 radar 超过所有主要 wrapper 的 4（InterFuser 2）**；
  - 这不是 PACR 特例；B2D/Leaderboard/Longest6 共用同类 wrapper；
  - 若要官方评测，必须把 evaluator 暴露的 radar 减到 ≤4，或走非官方自定义路径（不建议）；6V/1LiDAR 不用减。
- 结论：S7 的“5 radar 完整硬件配置”和“官方 B2D/Leaderboard/PACR 评测”存在契约冲突；需要协调方确认提交 sensor 清单。
- 新增 `test_s7_sensor_limits_cross_eval.py`、`S7_SENSOR_LIMITS_CROSS_EVAL.md`。
- 未证明：真实 CARLA 验证、所有第三方 fork、主 agent `sensors()` 暴露清单。**CPU-only；未跑 CARLA/GPU**。
- 详见 `S7_SENSOR_LIMITS_CROSS_EVAL.md`、`experiments/ad_models/README.md` 7ek。
- 本轮未跑 CARLA/GPU；只读 wrapper 源码 + rig JSON + CPU 契约校验。

### Round 171（本轮新增：SV-WAM）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **SV-WAM**（arXiv 2609.03602v3，CAS/Changan 等）6V world-action 检查。
- 事实：
  - **6V surround-view**；future-video prediction 只做训练监督，推理时丢 video branch，action-only planning；
  - **action-centered causal mask** 阻止 action tokens attend future-video；drivable-area compliance regularizer；
  - backbone Wan2.2-TI2V-5B VAE + 30-block DiT（约 5B）；
  - 输入 6 views 448×224、4-frame history，无 LiDAR；不是 fixed-rig 6V；
  - NAVSIMv2 EPDMS **91.0 C×6 / 90.5 C×3 / 89.3 C×1**；**342 ms on H20**；
  - nuScenes zero-shot **0.89 m L2 / 0.16% collision**；
  - **无 code/weights**；无 CARLA/B2D。
- 结论：SV-WAM 是 S7 6V “视频训练监督、推理 action-only”架构参考；342ms 仍高于 10Hz，且无 CARLA/B2D/code/weights，当前只进 watchlist。
- 新增 `repos/ad_models/svwam/`、`SVWAM_NOTE.md`、`test_svwam_contract.py`。
- 未证明：本地复现、CARLA/B2D、3090 latency、fixed-rig 6V 适配、code/weights license。**CPU-only；未跑 CARLA/GPU**。
- 详见 `SVWAM_NOTE.md`、`experiments/ad_models/README.md` 7el。
- 本轮未跑 CARLA/GPU；只读 arXiv PDF/项目页 + CPU 契约校验。

### Round 172（本轮新增：SimWAM）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **SimWAM**（arXiv 2608.07468v5，HUST/东风）代码/配置级兼容性检查。
- 事实：
  - 代码/权重已发布：GitHub `H-EmbodVis/SimWAM` commit `1433ee7`（约 4.6 MB）；README 列 `SimWAM.pt`、`SimWAM-RL.pt` 等 6 个 HF 权重；**未下载权重**，HF API/README 本机超时，size/hash/license 未核；
  - 输入：**单前视 `cam_f0` 384×672**（无 LiDAR/其他相机）+ **8 维 proprio**（velocity 2 + acceleration 2 + driving_command one-hot 4）+ 预计算 T5 固定 prompt cache（`load_text_encoder: false`，缺 cache 报错）；
  - 输出：**8×3 `[x,y,heading]` @2Hz，4s**（当前 ego frame、absolute、需反归一化）；**前 6 点 = 3s @0.5s**，时间轴对齐 S7 `6×2 @0.5s`；需去 heading、核横向符号；
  - 架构：Wan2.2-TI2V-5B video expert（hidden 3072/30L）+ action DiT（hidden 1024/30L，1.02B），总参数 **6B**；isolated mask（future video 仅训练监督）；
  - **代码级关键**：`infer_action()` 不生成未来视频，但 **仍做 VAE 编码 + 完整 `video_expert.pre_dit()` prefill + video K/V cache**，随后 action DiT denoise；因此推理仍需加载 ~6B 并每帧跑 5B video prefill；
  - 指标：NAVSIM navtest **PDMS 91.9**（IL 90.3 + hard-subset FlowGRPO RL 91.9）、FVD 36.3；NAVSIM-v2 90.2（navtest）/37.6（navhard，no RL）；WOD-E2E val/test RFS 7.99/8.29、7.77/7.84；PhysicalAI-AV 6B ADE@3s 0.40/FDE@3s 1.08；nuScenes zero-shot 0.96m/0.05%；
  - 延迟：单 A100 384×672 **518 ms/10 steps**（5 步 297ms/PDMS 90.1；1 步 115ms/PDMS 68.9；20 步 968ms）；**518ms ≈ S7 100ms 预算的 5.2×**；3090/8GB 未测；
  - **license 矛盾**：`LICENSE` 文件文本是 **MIT**，README badge 写 **Apache-2.0**，GitHub API 元数据为 **Other/NOASSERTION**；HF 权重 license 未核；采用前需澄清。
- 结论：SimWAM 是单前视 6B world-action，不是 fixed-rig 6V、无 CARLA/B2D 闭环、延迟/显存不满足 S7 当前预算，且 license 矛盾；只进 **架构/RL 参考 watchlist**（训练期视频监督、isolated mask、hard-subset FlowGRPO LoRA），不替代 AlignDrive/SparseDriveV2/HiP-AD；S5 仅方法参考，无 work-zone 评测。
- 新增 `repos/ad_models/simwam/`（FACTS/ABSTRACT/SOURCE + LICENSE/README/configs/源码节选，约 250KB）、`SIMWAM_NOTE.md`、`test_simwam_contract.py`。
- 未证明：权重加载/推理、CARLA/B2D、3090 延迟/VRAM、fixed-rig 6V 适配、横向符号、HF 权重 license/size/hash。**CPU-only；未跑 CARLA/GPU**。
- 详见 `SIMWAM_NOTE.md`、`experiments/ad_models/README.md` 7em。
- 本轮未跑 CARLA/GPU；只读 arXiv PDF/项目页 + GitHub 源码/config snapshot + CPU 契约校验。

### Round 173（本轮新增：PerlAD + DriveVLA-W0）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 2 个模型/论文，做论文事实与代码/许可/契约检查。
- **PerlAD**（IEEE RA-L 2026，arXiv 2603.14908v1，CC BY 4.0 论文）：
  - 离线数据**向量空间伪仿真 RL**（无渲染）：ego 自行车+双 PID、ego-plan 条件 GRU PWM 反应 agent（Kpred=6，2Hz/3s→10Hz/2s）、静态 map、碰撞/车道/进度/距离 reward；
  - 6 相机 SparseDrive 系感知（ResNet-50、Na=900/Nm=100、D=256）；解耦规划：横向 IL **8 模态×6 点@2m**，纵向 RL **13 个离散速度档≤12m/s**，REINFORCE group-standardized，G=32，gamma=0.9；训练 8×H20 batch256，stage1 12ep/4e-4 + stage2 18ep/2e-4；
  - **B2D 220 DS 78.70 / SR 57.27**（SparseDrive IL 44.54/16.71，Raw2Drive 71.36/50.24，TakeAD 71.39/40.83）；DOS 4 场景平均 DS **86.83**；PWM 反事实碰撞 70/200 vs 147/200；Dev10 消融 74.00/40；
  - **未找到公开 code/weights**（GitHub 搜索 0；论文/arXiv 无 code 链接）；B2D 版本未 pin（0.0.3 vs 0.0.4 未明）；未跑 CARLA/GPU；
  - 结论：S7/S5 **训练方法参考**（向量伪仿真、反应 PWM、横向 IL + 纵向 RL、reward 设计），不是可部署候选。
- **DriveVLA-W0**（ICLR 2026，arXiv 2510.12796v2，CC BY 4.0 论文；GitHub `BraveGroup/DriveVLA-W0` commit `a55766ce`）：
  - 世界模型 dense 监督：VQ = Emu3 8B + AR world model；ViT = Qwen2.5-VL 7B + latent diffusion world model；**500M MoE action expert**（joint attention，query/AR/flow 三头）；推理不生成未来图像；
  - 单前视 256×144；config `frames=1, action_frames=8, action_dim=3, pre_action_frames=3, cur_frame_idx=3`，norm stats q01/q99 3 维（key `libero`）；需外部 preprocessed pkl/tokenizer/norm stats；
  - NAVSIM v1 PDMS：query **88.4** / query+anchors **90.2** / AR best-of-6 **93.0** / flow **87.2**；NAVSIM v2 EPDMS **86.1**；H200 query MoE **74.3ms**（无 MoE 117.8ms 的 **63.1%**），flow ~145ms，AR ~95ms@5.6 tokens；70M in-house VQ ADE 1.4829→1.0563；
  - **代码/许可发现**：README 明确只发布 reviewed 部分；**根 LICENSE 缺失**（GitHub API license null）；嵌入的 Emu3/Qwen2.5-VL/transformers/NAVSIM 为 Apache-2.0；`reference/Emu3` 已 vendored（非缺失），但无 `train/` 目录（config.py 的标记查找会回退）；quick-start 用 `torchrun --nproc_per_node=8` 且默认内部 `/mnt/...` 路径；README 仅列 flow-matching **87.2** checkpoint + 测试 pkl，HF 权重 license/size/hash 未核；
  - 结论：单前视 NAVSIM VLA/world-model 架构与 action-expert 参考；非 fixed-rig 6V、无 CARLA/B2D、无本地权重/推理；根 license 缺失 + 部分代码 + 8B/7B backbone，只进 watchlist。
- 新增 `repos/ad_models/perlad/`、`repos/ad_models/drivevlaw0/`（源码/config 节选 + repo_audit）、`PERLAD_NOTE.md`、`DRIVEVLAW0_NOTE.md`、`test_perlad_contract.py`、`test_drivevlaw0_contract.py`。
- 未证明：PerlAD code/权重、二者本地推理/CARLA/B2D、3090 显存/延迟、固定 rig 适配、轨迹符号、HF 权重 license/size/hash。**CPU-only；未跑 CARLA/GPU**。
- 详见 `PERLAD_NOTE.md`、`DRIVEVLAW0_NOTE.md`、`experiments/ad_models/README.md` 7en。
- 本轮未跑 CARLA/GPU；只读 arXiv PDF/abs + GitHub 源码/config snapshot + CPU 契约/许可校验。

### Round 174（本轮新增：DOS 遮挡基准 + DriveVA）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 1 个评测环境（**DOS**）和 1 个模型（**DriveVA**），做解析器/版本/许可/指标口径检查。
- **DOS（Drive in Occlusion Sim）**：
  - 来源：ReasonNet（CVPR 2023，arXiv 2305.10507，paper CC BY 4.0）；repo `opendilab/DOS` **Apache-2.0**，commit `59ffe335`；
  - 数据：4 XML ×25 routes ×2 keypoints = **100 routes / 200 keypoints**，全 **Town05**；4 JSON 类型 `DOS_01`..`DOS_04` 各 25 event configs = **100**；映射 `DOS_01 CuttingInStationaryObject`, `DOS_02 CuttingInActiveObject`, `DOS_03 OccludedLeftCrossingJunction`, `DOS_04 OccludedCrossingJunction`；
  - **代码级**：旧 DOS `RouteParser` 在 CARLA stub 下解析 **100/100**；新 `carla_garage` 0.9.15 `RouteParser` 对 DOS XML **AttributeError**（DOS XML 是直接 `<waypoint>`，无 `<waypoints>/<scenarios>`，scenario 在 sidecar JSON）→ 需转换/桥接；
  - **版本**：README 0.9.10.1 vs `scenario_runner/CARLA_VER` `CARLA_0.9.9` vs `run_evaluation.sh` `carla-0.9.10-py3.7-linux-x86_64.egg`（py3.7，老 `distutils/pkg_resources` 栈）；
  - **传感器**：旧 wrapper `SENSORS_LIMITS` camera.rgb 10 / LiDAR 1 / **radar 2** / GNSS 1 / IMU 1；S7 6 cam+1 LiDAR 通过，**5 radar > 2 超限**；`MAX_ALLOWED_RADIUS_SENSOR` 被覆盖 1000；
  - 结论：可作为 S5/S7 **遮挡/安全 held-out 评测候选**，但需移植 CARLA 0.9.15+Python3.8+、转换 route/scenario schema、重测 custom scenario，且 radar≤2/自定义 wrapper；当前不进主线。
- **DriveVA**：
  - 来源：ECCV 2026，arXiv 2604.04198v2，paper **CC BY-NC-ND 4.0**；repo `xiaomi-mlab/DriveVA` **Apache-2.0**（**license 冲突**），commit `a6e6b225`；repo 同时含 **UNIVERSE**（已调研，不重复）；HF DriveVA + Wan2.2-TI2V-5B 基座权重未下载/未核；
  - 架构：Wan2.2-TI2V-5B 视频先验 + 统一 DiT decoder 联合解码未来视频 latent + 轨迹 token（3D x,y,yaw）；单前视 **832×480**，无 LiDAR；论文 setup 4 history +8 future @2FPS、2 sampling steps；eval config 默认 5 history、NAVSIM 10/B2D 8 future、3 steps（需对齐）；
  - 结果：NAVSIM v1 **PDMS 90.9**（NC 99.2/DAC 97.5/TTC 98.7/Comf 100/EP 83.5）；nuScenes zero-shot **avg L2 0.84m / collision 0.06%**；
  - **指标口径纠正**：论文 Table 2 的 B2D "zero-shot" 是 **open-loop planning L2/碰撞**（avg L2 **1.33m** / collision **1.79%**），代码 `b2d_planning_metrics.py` 只算 `plan_L2_*` / `plan_obj_box_col_*`，输入 ORION 预处理 `b2d_infos_val.pkl`；**不是 CARLA 闭环 220-route DS/SR**；
  - 结论：单前视 5B 视频-动作架构参考；非 fixed-rig 6V、无 CARLA 闭环、license 冲突、权重未核，只进 watchlist；无 work-zone/S5 评测。
- 新增 `repos/ad_models/dos/`、`repos/ad_models/driveva/`（源码/config snapshot + repo_audit）、`DOS_BENCHMARK.md`、`DRIVEVA_NOTE.md`、`test_dos_benchmark.py`、`test_driveva_contract.py`。
- 未证明：DOS CARLA 0.9.15 移植/运行、自定义 scenario 行为、模型本地推理/VRAM/延迟、HF 权重 license/size/hash、S7 适配。**CPU-only；未跑 CARLA/GPU**。
- 详见 `DOS_BENCHMARK.md`、`DRIVEVA_NOTE.md`、`experiments/ad_models/README.md` 7eo。
- 本轮未跑 CARLA/GPU；只读论文/abs + GitHub 源码/config snapshot + CPU parser/契约/许可校验。

### Round 175（本轮新增：ExploreVLA）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **ExploreVLA**（ECCV 2026，arXiv 2604.02714v2，MIT 代码）论文/代码/checkpoint/契约检查。
- 事实：
  - 论文/会议：**ExploreVLA: Dense World Modeling and Exploration for End-to-End Autonomous Driving**，ECCV 2026；arXiv **2604.02714v2**（2026-06-29）；作者 Zihao Sheng, Xin Ye, Jingru Luo, Sikai Chen, Liu Ren（Bosch Research/BCAI；UW-Madison）；paper arXiv nonexclusive-distrib 1.0；repo MIT commit `8b35212`；
  - 方法：基于 **Show-o**（Phi-1.5 + MAGVIT-v2，vocab 58498/codebook 8192）；**未来 RGB + 深度图离散 token 生成**做 dense 世界模型监督（深度来自 Metric3D-ViT-Giant2）；轻量 MLP action head；Stage 1 10 epochs 图像预训练 + 15 epochs 联合 SFT；Stage 2 **GRPO LoRA r=32**（G=8/KL β=0.01/clip 0.1），奖励 `PDMS + λ·entropy_bonus` 且仅 `PDMS>δ` 时给 bonus（δ=0.9, λ=0.5）；4×H200；
  - 输入：单前视 **2 帧**（当前 + 0.5s 前历史），resize **256×448**，`CAM_F0`/`CAM_FRONT`；8 维 `ego_status`（vel2+acc2+command one-hot4）；无 LiDAR/多视图；
  - 输出：`future_trajectories` 占位 `(1,8,3)`，轨迹 `(8,2)` 经 x/y 交换后通过 `plan_pipe` 发回；`vla_e2e.py` 与 HUGSIM 通过 `obs_pipe`/`plan_pipe` FIFO+pickle 交互；`vla_e2e.sh` 用 `accelerate launch` + `conda activate showo`；
  - **代码级关键 1**：README 只发布 **Stage 1 — SFT** checkpoint（`unwrapped_model`）；Stage 1 PDMS 88.5；主结果 **90.4（single）/ 93.7（best-of-N N=6）**、NAVSIM v2 **EPDMS 88.8** 需要 Stage 2 GRPO；Stage 2 权重未发布 → 不能直接用已发布权重复现 93.7；
  - **代码级关键 2**：`navsim_gen` 推理仍先出 8 个 action query 轨迹，再循环 `Tp=2` 生成未来帧 token；`vla_e2e.py` 随后 `vq_model.decode_code(gen_image_token_ids)` 解码预测 RGB/depth 图，**不是 action-only**，有图像 token 生成/解码成本；
  - **代码级关键 3**：HUGSIM `obs['rgb']` 提供 3 路相机，但只有 `CAM_FRONT` 进模型，另两路仅用于可视化拼接；
  - 结果：NAVSIM v1 90.4/93.7、v2 EPDMS 88.8；nuScenes 仅 Stage1 开环 ST-P3 avg L2 0.44m/碰撞 0.10%，UniAD 协议 avg L2 0.77m；HUGSIM zero-shot HD-Score KITTI-360 0.105 / Waymo 0.360 / nuScenes 0.517 / PandaSet 0.821（3DGS 闭环，非 CARLA/B2D）；
  - license/权重：repo MIT；paper arXiv nonexclusive；HF 权重未下载/未核。
- 结论：单前视 Show-o 世界模型 + 不确定性探索 GRPO 是 S7/S5 训练/架构参考（RGB+depth dense 监督、熵 bonus、PDMS 安全门控）；非 fixed-rig 6V、无 CARLA/B2D、推理仍有图像生成、且 Stage2 checkpoint 未发布，只进 watchlist；无 work-zone/S5 评测。
- 新增 `repos/ad_models/explorevla/`（源码/config/README/LICENSE snapshot + repo_audit）、`EXPLOREVLA_NOTE.md`、`test_explorevla_contract.py`。
- 未证明：本地权重加载/推理/显存/延迟、Stage2 复现、HUGSIM 运行时、S7 适配、HF 权重 license/size/hash。**CPU-only；未跑 CARLA/GPU/HUGSIM**。
- 详见 `EXPLOREVLA_NOTE.md`、`experiments/ad_models/README.md` 7ep。
- 本轮未跑 CARLA/GPU；只读论文/abs + GitHub 源码/config snapshot + CPU 契约/checkpoint 校验。

### Round 176（本轮新增：HUGSIM 环境 + SGDrive）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 1 个闭环模拟器环境（**HUGSIM**）和 1 个模型（**SGDrive**），做代码/接口/契约检查。
- **HUGSIM（3DGS 闭环模拟器，非 CARLA）**：
  - 来源：arXiv **2412.01718v1**（2024-12-02，paper arXiv nonexclusive）；repo `hyzhou404/HUGSIM` **MIT**，commit `62c690d`（2025-11-08）；浙江大学/Huawei/图宾根；
  - 类型：3DGS 闭环模拟器 + Gymnasium env `hugsim_env/HUGSim-v0`，snapshot **无 CARLA import**；论文 >70 sequences/>400 scenarios，KITTI-360/Waymo/nuScenes/PandaSet，4 难度级；
  - 接口：observation 仅 `rgb`/`semantic`/`depth`（**无 LiDAR/radar**）；6 相机 `CAM_FRONT/FRONT_LEFT/FRONT_RIGHT/BACK/BACK_LEFT/BACK_RIGHT`，**800×450**；nuScenes 配置前 FOV **65.12°**（后 90.22°，侧 64.9–65.2°），与 S7 fixed-rig（前 64.56°/后 89.34°）很接近但内外参不同；action `steer_rate`+`acc`（dt=0.25s，4Hz）；`closed_loop.py` FIFO `obs_pipe`/`plan_pipe` pickle `(obs, info)`↔`plan_traj`，max 400 steps，**CLI 只支持 `uniad/vad/ltf`**；`traj2control` iLQR 控制；HD-Score=mean PDMS×route_completion；
  - 依赖/资产：pixi Python 3.11.10 + torch 2.4.1+cu118 + gymnasium 1.1.1；CUDA 源码编译 gsplat/pytorch3d/tiny-cudann/simple-knn/apex；3DGS scenes/3DRealCar 车辆资产在 HF（部分竞赛场景私有），`configs/sim/*_base.yaml` 默认 `/nas/...` 内部路径；仓库仅 5 个 nuScenes benchmark YAML 样例；未安装/未下载/未跑；
  - 结论：可作为**非 CARLA 6V 视觉闭环/域外评测候选**（FOV/相机名近 fixed-rig），但无 LiDAR/radar、控制/接口需移植、无 work-zone/S5 场景、CUDA/3DGS 资产重；只进 watchlist。
- **SGDrive**：
  - 来源：**CVPR 2026**，arXiv **2601.05640v2**（2026-01-12）；Fudan/上海创智/理想/同济/萨里；repo `LogosRoboticsGroup/SGDrive` **MIT**，commit `d25cdce`；paper arXiv nonexclusive；README 链接 HF `SII-Whaleice/SGDrive`，但 README/文档有 "(coming soon)" 矛盾，HF API 超时，权重未核/未下载；
  - 架构：**InternVL3-2B**（300M InternViT + Qwen2.5）+ scene-agent-goal 5 个层级 world 子查询 + block-wise attention mask + DiT diffusion planner（action_dim 3/horizon 8/DDIM）；Stage1 3.1M QA + 85k 轨迹 QA；Stage2 冻结 VLM 训 DiT 220 epochs；论文 32×H20；
  - **输入/契约**：实际 feature builder 读取 **4 帧历史 `cam_f0`** 前视图（`cameras[i].cam_f0.image`, i=0..3）动态 preprocess 448/max_num=4/bf16；history 4 poses + command one-hot(4)+vel2+acc2；输出 **8×3 轨迹 @0.5s（4s）**；**`cam_type='single'` 参数在 agent 中仅签名出现 1 次，从未存储/使用**；eval 依赖 `VLM_PATH` + DiT `CHECKPOINT` 和 hidden-state cache，docs 警告 **1–2 TB 磁盘**；脚本默认 `TRAIN_TEST_SPLIT=navmini`、2 GPU/node；
  - 结果：NAVSIM v1 Q&A 85.5 / **IL 87.4** / **RFT/RL 91.1** PDMS；NAVSIM v2 **EPDMS 86.2**；navhard_two_stage 27.1；
  - 结论：单前视 2B VLM+DiT 层级世界认知架构参考；非 6V、仅 NAVSIM、无 CARLA/B2D、缓存 1–2TB、权重未核；只进 watchlist。
- 新增 `repos/ad_models/hugsim/`、`repos/ad_models/sgdrive/`（源码/config snapshot + repo_audit）、`HUGSIM_ENV_NOTE.md`、`SGDRIVE_NOTE.md`、`test_hugsim_contract.py`、`test_sgdrive_contract.py`。
- 未证明：HUGSIM pixi/CUDA/3DGS 资产/模拟器运行、SGDrive 权重/缓存/推理、3090 显存/延迟、S7 适配、CARLA/B2D 闭环。**CPU-only；未跑 CARLA/GPU/模拟器**。
- 详见 `HUGSIM_ENV_NOTE.md`、`SGDRIVE_NOTE.md`、`experiments/ad_models/README.md` 7eq。
- 本轮未跑 CARLA/GPU；只读论文/abs + GitHub 源码/config snapshot + CPU 契约校验。

### Round 177（本轮新增：WorldRFT）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **WorldRFT**（AAAI 2026，arXiv 2512.19133v1）论文/仓库可用性/契约检查。
- 事实：
  - **WorldRFT: Latent World Model Planning with Reinforcement Fine-Tuning for Autonomous Driving**，AAAI 2026；arXiv **2512.19133v1**（2025-12-22）；中科院自动化所/国科大/理想汽车；paper arXiv nonexclusive；
  - **repo `pengxuanyang/WorldRFT` Apache-2.0 commit `e59a4b99`（2025-12-23）目前仅含 LICENSE + 150 字节 `readme.md`**（"unable to organize the code in time... uploaded soon"），**0 个 Python 文件、无 config/权重**；不可复现/不可部署；
  - 方法：冻结 **VGGT** 3D geometry tokens + ResNet 特征融合（SWE）+ Grounded-SAM 伪语义；层级规划分解 **target region（Laplace）/spatial path/temporal trajectory** 查询交互；**local-aware iterative refinement K=3**（相机投影 + deformable conv 局部特征）；**GRPO** 轨迹高斯化 + 碰撞 reward `-1/0`（G=10，KL0.1/ref 0.12/entropy0.1，lr3e-6）；
  - 输入/输出：NAVSIM 输入 **front/front-left/front-right 3 路前视拼接 256×1024**（ResNet-34，非 fixed-rig 6V），spatial path 50 点@2m，temporal 8 点@0.5s（4s）；nuScenes 6 路 surround 360×640（ResNet-50 + VGGT 294×518），3s 6 点@0.5s；无 LiDAR；
  - 训练：NAVSIM IL 100 epochs + GRPO 10 epochs，**8×RTX 3090** batch64；nuScenes 12 epochs 8×RTX3090 batch8 lr5e-5；
  - 结果：NAVSIM camera-only **PDMS 87.0（IL）/ 87.8（RFT）**（NC97.8/DAC96.8/TTC94.0/Comf100/EP81.7）；nuScenes +RFT avg L2 0.48m/collision **0.05%**（+RFT† ego status 0.33m/0.04%；相对 LAW 0.30% 降约 83%）；
  - 无 CARLA/B2D，无 work-zone/S5 评测。
- 结论：WorldRFT 的 VGGT 3D 先验、层级规划分解、local-aware refinement、Gaussianized GRPO 碰撞奖励可作 S7/S5 训练/架构参考；训练用 8×3090 比 32×H20 更接近现有硬件，但 repo 无代码/权重、NAVSIM 3 前视拼接非 6V；只进 watchlist。
- 新增 `repos/ad_models/worldrft/`（FACTS/ABSTRACT/SOURCE/repo_audit + LICENSE/readme.md）、`WORLDRFT_NOTE.md`、`test_worldrft_contract.py`。
- 未证明：代码/权重存在性（当前无）、本地模型/训练/推理、3090 适配、S7 6V 坐标、CARLA/B2D、S5 work-zone。**CPU-only；未跑 CARLA/GPU**。
- 详见 `WORLDRFT_NOTE.md`、`experiments/ad_models/README.md` 7er。
- 本轮未跑 CARLA/GPU；只读论文 PDF/abs + GitHub 仓库 snapshot + CPU 契约检查。

### Round 178（本轮新增：ReasonPlan）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **ReasonPlan**（CoRL 2025，arXiv 2505.20024v2）论文/代码/许可/契约检查。
- 事实：
  - **ReasonPlan: Unified Scene Prediction and Decision Reasoning for Closed-loop Autonomous Driving**，CoRL 2025；arXiv **2505.20024v2**（2025-09-22）；中科院自动化所/国科大/EACON/北科大；paper arXiv nonexclusive；
  - **repo `Liuxueyi/ReasonPlan` master commit `62cd39a8`（2025-09-20）没有 LICENSE 文件**（GitHub API license null），仅 pyproject classifier 写 Apache Software License，且项目继承 LLaVA（homepage/bug tracker 指向 LLaVA）→ 授权不清；**无 ReasonPlan checkpoint**（eval 用 `/path/to/your/ckpt/checkpoint-12710`，闭环 `TEAM_CONFIG=/path/to/your/checkpoint`），只有 base `lmms-lab/llava-next-interleave-qwen-0.5b` + `google/siglip-so400m-patch14-384` 和 PDR 数据（HF `LiuxyIA/ReasonPlan_PDR`，203,353 train + 11,047 test）；
  - 方法：SigLIP-SO400M + Qwen-0.5B；**NSP** 自监督未来视觉 embedding MSE（front）+ **DeCoT** 文本推理链监督（Scene Understanding/Traffic Sign/Critical Object/Meta Action/Trajectory）；loss 两项权重 1.0；两阶段：stage1 1 epoch 对齐 projector/context，stage2 3 epochs 联合微调；论文 8×L20 48GB batch16（stage1~6h+stage2~23h）；脚本默认 4 本地 GPU/batch2/ZeRO-3、`model_max_length 32768`；
  - **代码级发现**：paper 输入 **6 路 surround-view 1600×900 AnyRes 10×384×384**，训练 `dataset.py` 加载 `images_path` 全部 6 图，但 **online 闭环 `team_code/dataset_utils.py` 只用 `CAM_FRONT` 单图**（prompt 单图、无 map/perception/navi token）；agent 虽定义 6 相机 1600×900（前/侧 FOV70、后 FOV110）+IMU/GNSS/speedometer+B2D topdown 1024×1024 FOV50，**无 LiDAR sensor**，但硬编码 B2D `lidar2img/lidar2cam/lidar2ego` 矩阵；
  - 输出：文本生成 `max_new_tokens=1024, do_sample=False, top_k=1`；解析 `"planning trajectory should be:"` 后 `ast.literal_eval`，agent 截断 `planning_traj[:6]`，失败回退 `np.zeros((6,2))`（停车）；PID 输出 steer[-1,1]/throttle[0,0.75]/brake[0,1]；prompt/constants 写 8s/16 点但代码只取 6 点，口径矛盾；
  - 环境 patch：README 要求改安装的 `transformers/models/qwen2/modeling_qwen2.py` 第 1210 行 `hidden_states = outputs.hidden_states` → `hidden_states = hidden_states`；依赖 py3.8/torch2.3.0+cu118/flash-attn2.5.8 cu118 cp38/accelerate0.28.0；
  - 结果：B2D 220 闭环 **DS 64.01 / SR 34.55%**，Effi 180.64/Comfort 25.63/ability mean 36.66%；open-loop avg L2 0.61；momAD 47.91/18.11；DOS zero-shot **avg DS 78.02**（DOS_01..04 67.77/91.65/80.57/77.85，与 PerlAD 表一致）；
  - 无本地 CARLA/GPU/DOS 运行。
- 结论：ReasonPlan 是闭环 MLLM（NSP+DeCoT+PDR）参考，但无 LICENSE、无 checkpoint、需 transformers 魔改、online 只喂前视且与论文 6 图不一致、文本解析脆弱；B2D 分数低于 S7 头部模型；非 fixed-rig 6V 直接候选，只进 watchlist；S5 方法/数据参考，无 work-zone 评测。
- 新增 `repos/ad_models/reasonplan/`（README/pyproject/llava/scripts/team_code snapshot + repo_audit）、`REASONPLAN_NOTE.md`、`test_reasonplan_contract.py`。
- 未证明：本地训练/推理/延迟/显存、online 单前视与 6 图训练 checkpoint 的一致性、LICENSE/PDR 许可、S7 适配、CARLA/B2D/DOS 本地运行。**CPU-only；未跑 CARLA/GPU**。
- 详见 `REASONPLAN_NOTE.md`、`experiments/ad_models/README.md` 7es。
- 本轮未跑 CARLA/GPU；只读论文 PDF/abs + GitHub 源码 snapshot + CPU 契约/许可校验。

### Round 179（本轮新增：DriveLaW）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **DriveLaW**（CVPR 2026，arXiv 2512.23421v3）论文/代码/许可/契约检查。
- 事实：
  - **DriveLaW: Unifying Planning and Video Generation in a Latent Driving World**，CVPR 2026；arXiv **2512.23421v3**（v1 2025-12-29，v3 2026-04-17）；华中科技大学/小米 EV；paper arXiv nonexclusive；
  - 代码 `xiaomi-research/drivelaw` 根 **Apache-2.0** commit `243e0e41`（2026-08-25），repo ~32MB 含 vendored diffusers；**但 `DriveLaW-Act/setup.py` classifier 写 “License :: Free for non-commercial use” 与 `license="apache-2.0"` 矛盾**（继承 NAVSIM setup 元数据）；HF `tz2026/DriveLaW` 权重 README 声称 2026-03-25 发布（DriveLaW-Video + DriveLaW-Act），未下载/未核 license/size/hash；base LTX-Video-0.9.5；
  - 方法：**2B LTX-Video DiT**（28 self/cross blocks hidden 2048 + spatiotemporal VAE + noise reinjection）生成未来视频 latent，直接注入 **133M diffusion planner**；三阶段：视频预训练两课程（8Hz nuScenes+NuPlan，740×352×121 →1280×704×25，各30k iters batch4 lr1e-5）+ 轨迹微调（44k steps batch192 lr3e-5）；论文推理 30 video steps + 5 trajectory steps；
  - 输入/输出：论文/eval config **单前视**（`view_mode: front`，front resize **768×1344**）；`forward_test` assert **T_cond == 4**；history ego[:4]+vel+acc+driving_command；输出 `action_chunk=8`/`action_dim=3`（8×3 x,y,heading），denorm_odo 常量同 NAVSIM；`TrajectorySampling` 4s@0.5s；代码另有 surround6 mosaic 选项（6×512×256 → 256×3072），非 paper eval；
  - **代码级发现**：`pipe.infer` 硬编码 **`num_inference_steps=10`**、**`num_frames=18`**、`return_action=True`、`return_video=False`、`output_type="latent"`；算出的 `num_steps` 未用；config `num_inference_step: 5`；论文 30 视频步 + 5 规划步 → 三处不一致；`VideoDriveAgent.forward_train` 直接 **raise NotImplementedError**（训练走单独 run_training_videodrive/GEnie trainer）；eval/training/caching 脚本占位 `/path/to/...` + torchrun；
  - 结果：NAVSIM v1 **PDMS 89.1**（NC99.0/DAC97.1/TTC96.7/Comf100/EP81.3，无 RL/post-processing）；nuScenes 视频 **FID 4.6/FVD 81.3**（Epona 7.5/82.8）；nuScenes 开环 L2 **1.15m**/碰撞 **0.24%**（Epona 1.25/0.36）；video-pretrain scaling 0→76k→3.8M→7.6M：85.9→87.0→87.8→89.1；H20 1024×512 ~2.0B：Traj **0.71s**/Frame **0.21s**；4090 30steps 1280×704 0.39s/frame；
  - 无本地权重/GPU/CARLA 运行。
- 结论：DriveLaW 是单前视 video-latent 注入 planner 的强架构参考（NAVSIM 89.1、视频 FID 4.6），但非 fixed-rig 6V、2B LTX+133M 推理重（H20 0.71s）、代码/论文推理步数不一致、`forward_train` 未实现、setup license classifier 冲突、HF 权重未核；只进 watchlist，不替代 S7 6V 主候选；S5 无 work-zone 评测。
- 新增 `repos/ad_models/drivelaw/`（README/LICENSE/Act/Video configs+scripts snapshot + repo_audit）、`DRIVELAW_NOTE.md`、`test_drivelaw_contract.py`。
- 未证明：本地权重/推理/显存/延迟、HF 许可、10 vs 30 steps 对 PDMS 影响、S7 适配、CARLA/B2D/S5。**CPU-only；未跑 CARLA/GPU**。
- 详见 `DRIVELAW_NOTE.md`、`experiments/ad_models/README.md` 7et。
- 本轮未跑 CARLA/GPU；只读论文 PDF/abs + GitHub 源码 snapshot + CPU 契约/许可校验。

### Round 180（本轮新增：ReWorld + TakeAD）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **ReWorld**（arXiv 2606.27504v2，论文+代码）与 **TakeAD**（arXiv 2512.17370v2，RA-L 2026，仅论文）两项论文/代码/许可/契约检查。
- **ReWorld**：
  - **ReWorld: Representation Learning for World Action Models**，arXiv **2606.27504v2**（v1 2026-06-25，v2 2026-08-24），稿件页眉 **submitted to IEEE TPAMI（未录用）**；华中科技大学/小米 EV；paper arXiv nonexclusive；Tianze Xia/Lijun Zhou 共同一作，Xinggang Wang 通讯；
  - 代码 `xiaomi-research/reworld` 根 **Apache-2.0**，GitHub API 14,146 KB/26 stars，commit `7dfacf354ac13c41ab5f3f3059beb1b02b1b1d59`（2026-08-24T17:17:32Z）；`DriveLaW-Act/setup.py` 仍有 **“Free for non-commercial use” classifier vs Apache-2.0** 冲突（继承 NAVSIM）；README 称 2026-08-25 发布 HF `tz2026/ReWorld` 权重，**HF API 超时未核/未下载**；
  - 方法：基于 **DriveLaW 的 2B Video DiT + 133M Action DiT** 链式 WAM，三阶段表征课程：① Stage1 Video DiT 中间 block 8 未来流监督 + 自引导采样 γ=1.4（代码按 Internal Guidance per-block velocity heads 实现）；② Stage2 冻结视频分支，Action DiT 第 12 层 post-cross-attention 状态与 stopgrad attention-weighted video readout 做 cosine 对齐（λ=0.05）；③ Stage3 联合微调两分支 + BeyondDrive 难负样本 RDE（PDM<0.6 中离 expert 最近，delta 轨迹 L1 排斥，λ_RDE=0.04，**不保留 L_align**）；无外部 encoder/teacher，论文称 +0.3% per-step Video DiT 成本；
  - 输入/输出：eval config `view_mode: front` **单前视 768×1344**；`forward_test` assert **T_cond == 4**；ego history[:4]+vel+acc+driving_command；输出 8×3（x,y,heading）@0.5s 4s，`denorm_odo` 常数 66.74/42/3.53 偏移 -1.57/-19.68/-1.67；代码另有 surround6 mosaic 256×3072，非 paper eval；无 LiDAR；
  - **代码级发现**：eval agent 仍硬编码 **`num_inference_steps = 10`**、**`num_frames=18`**，config `num_inference_step: 5`，论文 **30 video sampling steps（γ=1.4）+ 5 trajectory FM steps**；`fast_wam_inference`/`fast_wam_strict` 开关存在但 eval config 为 false；`return_video=False` 时 pipeline 仅 step 0 跑 video forward 并缓存 `video_states_buffer`，后续 action 步复用；`forward_train` 仍 NotImplementedError；
  - **训练配置差异**：论文 Stage1 20k steps/global batch64/lr1e-5、Stage2 6k/batch128、Stage3 10k/batch160；repo 示例 config 为 Stage1 60k/batch1/lr1e-4、Stage2/3 各 50k/batch1/lr3e-5，未在 repo 调和；
  - 结果：NAVSIM Navtest **PDMS 90.4**（NC99.1/DAC98.2/TTC97.7/Comf99.8/EP82.0，无 RL/test-time scoring；DriveLaW 89.1）；nuScenes 视频 **FID 4.4/FVD 61.9**（DriveLaW 4.6/81.3）；UCF-101 冻结线性探针 **80.2%**（DriveLaW 68.3%）；统一 120k 从头协议 FVD **270.4** vs Vanilla 304.1，训练成本 1.003×；消融 align-only 89.5 / RDE-only 89.8 / full 90.4，γ1.0 78.9→γ1.4 61.9；
  - 论文**无 runtime/latency/GPU 型号**；单前视非 fixed-rig 6V、无 CARLA/B2D/work-zone；只进 WAM 表征学习 watchlist/训练方法参考，不替代 S7 主候选。
  - 新增 `repos/ad_models/reworld/`（README/LICENSE/pyproject/configs/scripts/src/DriveLaW-Act key files + repo_audit）、`REWORLD_NOTE.md`、`test_reworld_contract.py`。
- **TakeAD**：
  - **TakeAD: Preference-based Post-optimization for End-to-end Autonomous Driving with Expert Takeover Data**，IEEE **RA-L 2026**（Vol.11 Issue 2, pp.1738-1745；accepted 2025-11-24，online 2025-12-12），arXiv **2512.17370v2**（2025-12-22）；中科院自动化所/国科大、北京科技大学、重庆长安汽车；paper arXiv nonexclusive；**无公开代码/权重**（GitHub repo 搜索 0，arXiv/paper 无链接）；
  - 方法：VAD-style 场景编码器（ResNet-50，**6 路环视 768×1280**，感知 60m×30m）+ 多模态轨迹分支（k-means 词表 **k=4096**，6 类导航命令）+ 多模态 reactive control 分支（离散 throttle 5/brake 2/steer 9）；集成 throttle/steer 取平均、brake 取 max；评测安全蠕行（无前车且静止 2.5s → throttle 0.7 持续 1s）；
  - 接管数据采集：CARLA Leaderboard v2 训练路线选平均 DS<60 场景；**PDM-Lite 特权专家 shadow mode**；碰撞风险或 `|steer差|>0.2` 触发接管，固定 2s，记录传感器与专家/模型控制，人工/日志清洗；与 B2D 测试路线分开；
  - 后优化：多轮 **DAgger（KL，1 epoch lr5e-5）+ SimPO/DPO（expert preferred vs policy argmax，β=0.1/γ=0.1，10 epochs lr1e-6）**；6×A800 total batch48，每轮 ~18h（DAgger 15h + DPO 3h）；5 轮接管样本 8596/6106/5799/6395/6078；预处理 B2D-base（Think2Drive）2×A800 batch8；
  - 结果：B2D 220 闭环 **DS 71.39 / SR 40.83%**（无后优化 61.82/25.35；DriveAdapter 64.22/33.08、UniAD 45.81/16.36、VAD 42.35/15.00；PDM-Lite 96.25/83.49）；multi-ability mean **43.00%**（无后优化 29.32）；DOS zero-shot avg **76.67**（71.54/79.01/76.41/79.71；无后优化 68.17）；消融控制分支+蠕行 ID1 53.20→ID3 61.82；多轮至第4轮后饱和；
  - B2D 版本未 pin 0.0.3/0.0.4；局限：信号灯路口惯性仍在（base 不识别灯态）、依赖规则蠕行；非 fixed-rig 6V、无 CARLA/GPU 本地；只做接管数据/偏好后优化方法参考，不是 S7 部署候选。
  - 新增 `repos/ad_models/takead/{FACTS.json,ABSTRACT.md,SOURCE.md}`、`TAKEAD_NOTE.md`、`test_takead_contract.py`。
- 未证明：ReWorld 本地权重/推理/显存/延迟、HF 许可、代码 10/18 vs 论文 30+5 与 repo 训练配比影响、S7 适配；TakeAD 代码/权重复现、B2D 版本、CARLA 本地运行、S7/S5 效果。**CPU-only；未跑 CARLA/GPU；未下载权重**。
- 详见 `REWORLD_NOTE.md`、`TAKEAD_NOTE.md`、`experiments/ad_models/README.md` 7eu/7ev。
- 本轮未跑 CARLA/GPU；只读论文 PDF/abs + GitHub 源码 snapshot + CPU 契约/许可校验。

### Round 181（本轮新增：PCLA-Bridge 代码级检查 + TrajWAM）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **PCLA-Bridge**（arXiv 2610.28696v1，工具/论文 + PCLA repo `pcla_bridge/` 代码级 CPU stub 实测）与 **TrajWAM**（arXiv 2611.24192v1，论文+代码+权重许可/契约检查）。
- **PCLA-Bridge**：
  - **PCLA-Bridge: A Framework for Cross-Domain Deployment of CARLA Agents**，arXiv **2610.28696v1**（2026-10-20，cs.SE/cs.RO），paper **CC BY 4.0**；USI（Masoud Jamshidiyan Tehrani, Jinhan Kim, Paolo Tonella）；相关 ASE 2026 extended abstract；
  - 代码不是独立仓库/pip 包，位于 `MasoudJTehrani/PCLA` 的 `pcla_bridge/` 子目录；PCLA repo 根 **Apache-2.0**，commit `da66f8f775e762ca70d93dd89f78883bc9c6eef9`（2026-12-09T09:04:55Z），repo ~363MB/102 stars；`pcla_bridge.py` 22,144B、`bridge_sample.py` 3,459B、`make_sensor_packs.py` 20,493B；
  - 功能：不启动 CARLA server，让 **sensor-only** PCLA agent 从任意传感器源到任意控制端；独立加载/依赖隔离、CARLA wire format marshalling、GPS 路线局部投影 + 合成 `GameTime`；`set_route` 默认 LANEFOLLOW；`step(sensors, dt=0.05)` 调 `agent.run_step(input_data, timestamp, vehicle=None)` 返回低层 `VehicleControl`（`manual_gear_shift=False`）；
  - **代码级 stub 实测**：首帧 packet frame=0（`_marshal` 在 frame+=1 前）、时间从 dt 起；相机接受 HxWx3 BGR 或 HxWx4 BGRA → 追加 alpha=255 的 BGRA uint8，**不转 RGB、不 resize、不验 FOV/位置/采样率**；LiDAR reshape float32；GNSS/IMU float64；speed 包装 `{"speed": np.float64(value)}`；缺必需 sensor 报 KeyError，`bev`/`sensor.opendrive_map`/`sensor.collision` 可缺；tfv6 配置 `use_radar_detection=False` 时自动补 `(0,4)` 空 radar，其他 radar 必需；`plant`/`plant2`/`carl`（含 roach）privileged 与 `autoware` 在加载前拒绝；
  - Sensor packs：ORION/MindDrive 6×1600×900（前后 FOV70、后 FOV110）+IMU/GPS/SPEED；SimLingo 1×1024×512 FOV110+IMU/GPS/SPEED；spec 无 K/intrinsics 标定字段；
  - `bridge_sample.py` 将单路 `video.mp4` 复用给所有非前视相机并补零 LiDAR，只是 demo，不是 6V 回放器；
  - 论文在 CARLA/nuScenes 离线回放 + MetaDrive/AWSIM/AlpaSim 让 8 个 sensor-only agent 无修改运行（TFv4 lav/aim、ThinkTwice、InterFuser、TFv5、SimLingo、LBC、NEAT），无单一 agent 全模拟器占优；缺 LiDAR 自动补零降级；
  - **S7 判断**：可作为 sensor-only PCLA agent 的离线/跨模拟器运行壳参考；需要 PCLA 根环境+`carla`类型包+agent 环境；**不解决 fixed-rig FOV/K/6V 标定、相机色彩/尺寸、10Hz/轨迹输出**；不是模型也不替代 live CARLA；**S5 不能跑特权教师**（代码拒绝），无 work-zone；
  - 新增 `repos/ad_models/pcla_bridge/`（PCLA LICENSE/README/agents.json + pcla_bridge 源码/README + manifests/routes + repo_audit）、`PCLA_BRIDGE_NOTE.md`、`test_pcla_bridge_contract.py`（实际执行 bridge 源码 + stub carla/PCLA 模块）。
- **TrajWAM**：
  - **TrajWAM: Trajectory-Conditioned World Action Modeling for Vision-Language Driving**（PDF/仓库标题；**arXiv 元数据标题为 Trajectory-Conditioned Future Learning for Vision-Language Driving**）；arXiv **2611.24192v1**（2026-11-18，22页）；paper arXiv nonexclusive；新疆农业大学/ToReality（杭州）/江南大学；Xuerui Fang, Gulimila Kezierbieke, CHEN WANGXING, Hui Li；
  - 代码 `FangWD520/TrajWAM` 根 **Apache-2.0（代码）** commit `33f163cd5628641397451d9659f66d76342ec5f1`（2026-11-20T13:01:37Z），7,481KB/2 stars；**仅闭环评测 runtime**（无训练/aux prediction 入口）；权重 **Baidu Netdisk** `TrajWAM-v1.0.0.zip`（提取码 1234）未下载，适用 **Qwen RESEARCH LICENSE + DINOv3 License**（根 Apache-2.0 不替代）；checkpoint **4,085,644,803 参数/8.800GB payload**（Base 4.063B/8.755GB，+22.52M），BF16 两片 safetensors+SHA256；
  - 方法：**Qwen2.5-VL-3B**；Phase I Base Planner reasoning/waypoint 监督 + trajectory-agnostic DINOv3 BEV 重建；Phase II 加 **ActionEncoder（4×2 waypoints→D=2048）+ latent FiLM** 调制共享 VLM future-query 状态，冻结投影对齐 DINOv3 ViT-L/16 的 BEV 特征（t=0/0.5/1.0/1.5/2.0s）；日志轨迹 factual reconstruction + 扰动轨迹（forward×U(0.7,1.3)，lateral σ=2m）单侧 separation（m_sem=0.05, λsep=0.5）；总 L=Lrec+2Lfact+λsepLsep；只训练最后 4 层 planner+ActionEncoder+FiLM；8×A100/24 epochs/226,656 examples/effective batch64/BF16；native 推理保留 1,305 future-query tokens 但绕过 aux 分支，直接生成 reasoning+4 waypoints，再 PID；
  - 输入/输出：agent **6 路 1600×900**（CAM_FRONT/LEFT/RIGHT、CAM_BACK FOV110、CAM_BACK_LEFT/RIGHT，FOV70 除后视）+IMU/GPS/SPEED；`IS_BENCH2DRIVE` 时追加必需 `CAM_BEV` 1600×900 FOV110；**4 张历史 CAM_FRONT（2.0/1.5/1.0/0.5s ago，hisblack.jpg 占位）+当前 6V**=10 图，processor resize 364×644；prompt 带 target pixel tokens/历史轨迹/speed+acc+`<CoT_flag_True>`/“plan waypoints (0.5s intervals) for the next 2 seconds”；输出 4×2 waypoints（0.5s×4=2s）文本 `future waypoints: ...` 正则解析无 fallback，PID clip steer[-1,1]/throttle[0,0.75]/brake[0,1]，`max_new_tokens=15000`；
  - **代码级发现**：硬编码 6 相机 `lidar2img/lidar2cam/lidar2ego` + topdown 标定；`get_bounding_boxes()` 读 `manager.ego_vehicles[0]` 真值 pose/extent；每步保存 7 路 JPEG quality20 到 `SAVE_PATH/Scenarios/.../camera/<CAM>/` 再读回推理；`native_loading` 要求 config `wam_enabled=True`、SDPA、完整模型在 cuda:0、missing/unexpected tensor 报错；环境 CARLA **0.9.16**、Python3.10/3.11、torch **2.7.1+cu128**、transformers **4.56.0** + custom patch（5 files Qwen2.5-VL/DINOv3）；bundled `bench2drive220.xml` 220 unique IDs 与旧 220 220/220 一致、与 0.0.4 val 仅 2/220；
  - 结果：**B2D 旧 220 DS 91.53 / SR 75.45%（166/220）**，Efficiency 171.41，Smoothness 15.27；multi-ability mean 69.92%（Merging75.00/Overtaking82.22/EmergencyBrake65.00/GiveWay50.00/TrafficSign77.37）；220 消融 planning-only 86.22/71.36 → w/o sep 89.34/74.55 → full 91.53/75.45；120-route 两 seed full 88.45±0.34 DS vs planning-only 82.90±0.37、shuffled 84.20±0.25；RTX5090 BF16 generation **3.5086s**、file-to-waypoints **3.7676s**、peak alloc **8.2217GiB**、PID0.1982ms；
  - **S7 判断**：3.5s/帧（~0.28Hz）远低于 10Hz；6 路 1600×900 FOV70/110+CAM_BEV+硬编码标定+manager 真值+JPEG落盘，非 fixed-rig；旧 220 非 0.0.4；eval-only、无训练代码、权重 Qwen Research+DINOv3；强 B2D 参考/轨迹条件辅助学习 watchlist，不替代 S7 主候选；无 work-zone/S5。
  - 新增 `repos/ad_models/trajwam/`（README/LICENSE/NOTICE/docs/licenses/scripts/src/wam/qwen_b2d_agent.py/bench2drive220.xml + repo_audit）、`TRAJWAM_NOTE.md`、`test_trajwam_contract.py`。
- 未证明：PCLA-Bridge 真实 agent 加载/推理/GPU/CARLA/外部模拟器运行、S7 fixed-rig 经 bridge 效果、S5 特权教师；TrajWAM 权重加载/推理/3090 延迟/显存、真实 CARLA 0.9.16 闭环与 0.0.4、训练/aux 复现、S7 适配。**CPU-only；未跑 CARLA/GPU；未下载权重**。
- 详见 `PCLA_BRIDGE_NOTE.md`、`TRAJWAM_NOTE.md`、`experiments/ad_models/README.md` 7ew/7ex。
- 本轮未跑 CARLA/GPU；只读论文 PDF/abs + GitHub 源码 snapshot + CPU 代码/契约/许可校验。

### Round 182（本轮新增：DriveArena + World4Scorer）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **DriveArena**（ICCV 2025 生成式闭环仿真平台，论文 + 环境/代码兼容性检查）与 **World4Scorer**（arXiv 2609.36438v1，论文 + 代码/许可/契约检查）。
- **DriveArena**：
  - **DriveArena: A Closed-loop Generative Simulation Platform for Autonomous Driving**，arXiv **2408.00415v1**（2024-08-01，19 页），**ICCV 2025**；上海 AI Lab/浙大/上交/TUM/华东师大；paper arXiv nonexclusive；README 正文一处旧词 “Controllable”；
  - 代码 `PJLab-ADG/DriveArena` 根 **LICENSE.txt Apache-2.0**，commit `bab94c537c6fb2c136caf53604c4a0b9a99efac6`（2025-05-22），repo ~687MB/476 stars；**嵌套 `TrafficManager/LimSim/LICENSE` 是 GPL-3.0**，组件含 vendored UniAD/VAD/WorldDreamer/BEVFusion/xformers/diffusers；HF `jokester-yxm/DriveArena` 权重（SDv1.5_mv_single_ref_nus / _nus_nup 200k）未下载/未核；还需 SD1.5+CLIP；
  - 架构：**Traffic Manager（LimSim/SUMO，非 CARLA）** 10Hz (`step_length 0.1`) / 规划控制 2Hz（每 5 tick 0.5s）；默认 `use_agent_path: false` 开环，闭环需 true 且首 1s 开环；支持 boston-seaport/singapore-onenorth/boston-thomaspark/carla-town05 路网（carla-town05 只是路网）+OSM；需本地 display GUI。**World Dreamer** SDv1.5+ControlNet/cross-view/auto-regressive，条件含 layout/3D boxes/KRT/ego rel pose/text/reference，生成 **6 视角 224×400**，driver 侧 CAMixerSR×4→900×1600；训练 8×A100 80GB/200k iters/700+150 nuScenes scenes(+nuPlan 64 logs)。**FastAPI**：driver `/driver-api/` 收 base64 6 图拼图+timestamp/command/accel/rotation_rate/vel/ego_pose，`/driver-get/` 返回 planning_traj+bev_pred_img；UniAD/VAD demo 默认端口11001；
  - **代码/文档陷阱**：TrafficManager config 默认 `servers` 11002/11003，但 `dreamer_fast_api.py` 默认 `--port 11000 --agent_port 11001`，UniAD/VAD 默认 11001；`docs/RUN_SIMULATION.md` 写 `fast_api_uniad.py/fast_api_vad.py`，实际 `uniad_fast_api.py/vad_fast_api.py`；quickstart 写 `sim_manage_vad.py`（实际 `sim_manager_vad.py`）且 config 片段 11000/11001 vs repo 11002/11003；README sing_route_1 ADS 写成 0.1684 (=RC)，论文是 0.1282；quickstart 需本地 display；
  - 环境：TrafficManager conda py3.8 + torch1.9.1 + mmcv_full1.4.0 + SUMO(sumolib/traci1.19) + dearpygui；WorldDreamer conda py3.9 + CUDA11.3+ + torch1.10.2+cu113 + transformers4.27.4 + mmcv-full1.4.5/mmdet2.20.0 + vendored diffusers0.17.1/xformers0.0.19/BEVFusion/nuplan-devkit；UniAD/VAD 各自旧 env；无统一环境；
  - 计分：`score_calculator.py` 权重 ttc5/c2/ep5、阈值 lat accel4.89/lon accel2.40~-4.05/yaw accel1.93/lon jerk8.37/yaw rate0.95；NC 不分 at-fault；EP 用 Traffic Manager Ego path planner；帧平均 PDMS；闭环 ADS=RC*PDMS，RC=drive_length/route_length；
  - 结果：World Dreamer 生成图+GT 轨迹 UniAD 开环 PDMS **0.902** vs 原 nuScenes 0.910、DriveArena open-loop 0.636；闭环仅 **4 条路线**（约120s，UniAD）：sing_route_1 0.7615/0.1684/0.1282、sing_route_2 0.7215/0.169/0.0875、boston_route_1 0.4952/0.091/0.0450、boston_route_2 0.6888/0.121/0.0835；**Avg PDMS 0.667±0.12 / RC 0.137±0.04 / ADS 0.086±0.03**；
  - **S7/S5**：非 CARLA/B2D、无 fixed-rig 6V/标定、闭环 demo 仅 UniAD/VAD、无 work-zone；仅非 CARLA 生成式闭环环境参考，不替代 S7 评测/HUGSIM/CARLA；LimSim GPL-3.0/权重未核；不投入 3090；
  - 新增 `repos/ad_models/drivearena/`（LICENSE/README/docs/TrafficManager/WorldDreamer/DrivingAgents key files + repo_audit）、`DRIVEARENA_NOTE.md`、`test_drivearena_contract.py`。
- **World4Scorer**：
  - **World4Scorer: Outcome-Grounded World Modeling for Autonomous Driving**，arXiv **2609.36438v1**（2026-09-29，28 页），arXiv preprint；paper **CC BY-NC-ND 4.0**；清华 AIR/HiThink/HKUST(GZ)/USTC/SMBU/浙大/华盛顿大学/MBZUAI/浙工大/东南/长安；Jieyuan Pei 等 15 人；
  - 代码 `World4Scorer/World4Scorer` 根 **Apache-2.0** commit `1014600b0c007fc05908f3d6799d6a0642d6fd7c`（2026-12-10），repo ~107.9MB/20 stars；基于 DrivoR commit f026654、NAVSIM v1.1、nuPlan-devkit、Bench2Drive、LeWM；**setup.py classifier “Free for non-commercial use” vs license apache-2.0** 冲突；HF `pei2333/World4Scorer` 权重（navsim_ep23/b2d_route_tp_ep14/b2d_route_blind_ep14/future_bank/DINOv2）未下载/未核；paper PDF 仍写 “We will release the code upon publication” 已 stale；CLOVER candidate bank 未再分发；
  - 方法：DrivoR generate-and-select（4 相机 `cam_f0,cam_l0,cam_r0,cam_b0`，DINOv2 ViT-S/14 reg4 LoRA rank32，输入 1148×672 W×H / H×W672×1148，35.52M 参数，生成 **64 候选 × 8 poses @0.5s = 4s**）；World4Scorer 用 action encoder + **共享 4 层 trajectory-conditioned JEPA predictor**（width256/FFN1024）+ score heads，给每个候选 state 并读出 NC/DAC/EP/TTC/comfort；训练用 **模拟器 outcome labels** 监督所有生成候选+16 CLOVER bank 候选 + **执行轨迹的冻结 DINOv2 前视 2s 未来 embedding** 锚定；NAVSIM 选择权重 v1 (1,1,0,5,5,2)、v2 (10,13,6,14,15,2.1)；
  - **inertial re-ranking**：用上一帧 plan 与候选 LQR rollout 兼容性 `c∈{0,1}`，`Ψ=log(0.01+0.99c)`、λ=1；EPDMS 91.4→**93.0**（+1.6，EC77.0→92.8）；CPU 64 候选 125.4ms；
  - 训练 NAVSIM 103,288 examples/25 epochs/4×80GB A800-A100 ~40h/batch64/lr2e-4/epoch23 seed3；推理 A100 fp32 batch1 **106.5ms**（TF32 75.6ms/fp16 23ms），349.9GFLOPs（含attn927.1），A30 24GB batch32 **2.6fps/14GiB**（全 test ~1.3h）；
  - 结果：**NAVSIM-v1 navtest PDMS 94.0**（DrivoR93.7、Drive-JEPA93.7、ExploreVLA90.4）；**NAVSIM-v2 EPDMS 91.4 / 93.0 inertial rerank**（DrivoR90.7、Drive-JEPA90.8）；消融 PDMS 93.01→93.96(+realized future)；outcome 标签置换 order acc64.2%→55.6%→51.5%；
  - **B2D 代码级适配**：CARLA **0.9.15** + Bench2Drive checkout + 官方 **1000-clip Bench2Drive-base**；eval 传 `$BENCH2DRIVE_ROOT/leaderboard/data/bench2drive220.xml` → **旧 220（非0.0.4）**；**4 相机 1600×900**（rgb_front x0.80 FOV70、rgb_back x−2.0 yaw180 FOV110、front_left x0.27/y−0.55/yaw−55 FOV70、front_right x0.27/y+0.55/yaw55 FOV70），无 LiDAR/radar；BGR→RGB，bicubic resize 672×1148，ImageNet norm；用 CARLA `hero_actor` **真值 pose/vel/acc**（非GNSS/IMU）+ **20m route target point**（ego系 forward/lateral，11→13维，零初始化 warm-start 两列）；B2D 标签从 logged boxes/drivable raster/trajectory vocab 计算（不用 CLOVER）；route-blind+route-point 各 15 epochs lr7.5e-5 24 clips/GPU；部署规则 route re-ranking 4σ/30m exp kernel、command retention（过点才退还）、creep 12s→throttle0.4×60ticks/cooldown40、每0.5s replan（10 ticks@20Hz）PID 跟踪 8×3 轨迹返回低层 VehicleControl；
  - 适配结果：**B2D 旧 220 DS 73.27 / SR 46.36%**（README；paper Table 3 只列 DS；论文明确 adapted system、输入未 matched，§E.5 说 ego pose/vel/acc 来自 CARLA 而参考 agent 从 GNSS/IMU 估；8 条 route 有 map-loading workaround）；
  - **S7/S5**：4V 非 6V、固定 B2D rig FOV70/110、真值 ego/route 适配/部署规则/低层 PID、旧 220 非 0.0.4、paper CC BY-NC-ND vs code Apache、权重未核；不是 S7 可部署候选，但 **trajectory-conditioned JEPA scorer + simulator outcome labels + realized-future DINO anchor + inertial reranking** 是强方法 watchlist；无 work-zone/S5；
  - 新增 `repos/ad_models/world4scorer/`（LICENSE/NOTICE/README/setup/requirements/bench2drive agent+model_config+route_target+train/eval/scripts + navsim drivoR config/model/predictor/features + tools/inertial_reranking + repo_audit）、`WORLD4SCORER_NOTE.md`、`test_world4scorer_contract.py`。
- 未证明：DriveArena 实际 SUMO/LimSim/WorldDreamer/UniAD/VAD 启动与 GPU 延迟、HF 权重大小/license、自定义 S7 6V driver 兼容；World4Scorer 权重复现/3090 延迟、CARLA 0.9.15 闭环与 0.0.4、S7 6V 适配、训练完整复现。**CPU-only；未跑 CARLA/GPU；未下载权重**。
- 详见 `DRIVEARENA_NOTE.md`、`WORLD4SCORER_NOTE.md`、`experiments/ad_models/README.md` 7ey/7ez。
- 本轮未跑 CARLA/GPU；只读论文 PDF/abs + GitHub 源码 snapshot + CPU 环境/契约/许可校验。

### Round 183（本轮新增：MomWorld + Wander）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **MomWorld**（arXiv 2609.33737v2，论文 + 代码/发布/许可契约检查）与 **Wander**（AAAI 2027，arXiv 2612.11204v1，论文 + repo 元数据/许可检查）。
- **MomWorld**：
  - **MomWorld: Momentum-Aware Latent World Model for Long-Horizon Autonomous Driving**，arXiv **2609.33737v2**（v1 2026-09-27，v2 2026-09-30）；稿件页眉 **Under Review（非录用）**；paper **CC BY 4.0**；Ziying Song, Shengkai Zhang, Lei Yang, Haozhuang Chi, Yuchen Liu, Jiangtao Su, Lin Liu, Ziyang Liu, Chen Lv；南洋理工/北京交通大学/中北大学/大连理工/清华；
  - 代码 `modaxiansheng/MomWorld`，root **MIT**（Copyright (c) 2024 swc-17，继承 MomAD），commit `71c9bdf8d0a65a109174a13171fe8a5f19c7e5c2`（2026-10-07T06:31:28Z），~2,191KB/4 stars；`navsim/` overlay **Apache-2.0**；**main branch = 6s nuScenes prototype，README 明说不是 exact paper-final implementation**（缺 paired state-momentum dynamics、Scene-Adaptive Momentum Dynamics、Future World Memory、完整 MoFlow）；`navsim/` 是 audited filtered overlay，不 vendor 完整 NAVSIM devkit；**checkpoint 未包含/未下载**，仅发布 SHA256 `4201d129bfb3a5e00025a12d7921d3280d298c301a5b99f4bcfbd466521e8592`（`momworld_gtrs_all_navtrain_98fb9bb.ckpt`）；datasets/tokens/caches/trajectories/raw CSV/per-scene 值均排除；manifest 称 27 focused regressions passed，source revision `8953f3acd1ff83bce4ebd83f330742c2396f6b5d`；
  - 方法：**MoLWM** 从历史→当前初始化 latent config+momentum，联合 rollout 未来 config/momentum（learnable persistence init0.9、scene-conditioned momentum update、scene-adaptive reset gate accel threshold3.0），生成 Future World Memory，未来观测只训练期监督；**MoFlow** momentum-conditioned residual flow + horizon-aware residual fusion，4 Euler steps（flow8.4ms/总138.9ms，base130.5ms；GPU未注明）；
  - NAVSIM 实现：GTRS-Dense + **V-99-eSE VoVNet**、D=256、输入 **2 帧相机 2048×512 + 4 LiDAR sweeps**、**40 LWR steps dt=0.1s**、固定 **16,384 轨迹词表**、20 epochs Adam2e-4/batch2/mixed precision/grad clip5.0；rule_enabled 默认 False/rule_protocol v2；`open_loop/` optional **10D current-ego conditioning** 默认 false/zero-init、无 adapter-trained checkpoint；CAN converter nearest-timestamp 非严格因果；
  - 论文结果：nuScenes 6s avg L2 **1.17m**（MomAD1.42）、collision **0.79%**（0.90%）、TPC1.19m、FPS7.2@RTX4090；NAVSIM v1 **90.2 PDMS**、v2 navtest **90.1 EPDMS**、v2 navhard **42.8 EPDMS**（Stage2 LK55.3/EP81.7/EC54.7）；B2D 220 附录 Table10 **DS74.07/SR50.00%**、Efficiency198.87、Comfort20.43、mean ability55.07（低于 HiP-AD86.77/69.09、SparseDriveV2 89.15/70.00）；Turning-nuScenes L2 0.72m/col0.26%、Adv-nuSc avg0.733%、nuScenes-C snow/rain/fog 最佳/并列；
  - `navsim/RESULTS.md` 严格结果（同一 frozen unified ckpt，NAVTRAIN-only）：v1 NavTest **0.9020463636307717**(12,146)；v2 NavTest **0.9010545135192526**(11,989)；v2 NavHard paper result1 **0.4277559497825215**(5,912；stage1 .733702/stage2 .567966) 与 post-paper optimized **0.4281794504595703**（同 ckpt + label-free fixed10% temporal consistency policy，stage2 .568266）；两者 round 42.8 但 CSV/子分不同；checkpoint 未发布；
  - **S7/S5**：NAVSIM 输入 2cam+4LiDAR sweeps 非 S7 fixed-rig 6V；B2D 仅论文附录且无 B2D 代码/权重、分数低于 HiP-AD/SparseDriveV2；main 非 paper-final/checkpoint 未发布；只做长时域 latent momentum/MoFlow 方法 watchlist；无 work-zone/S5；
  - 新增 `repos/ad_models/momworld/`（LICENSE/README + navsim overlay docs/RESULTS/RELEASE_MANIFEST/LICENSE/agent/config/features/scripts + open_loop examples + repo_audit）、`MOMWORLD_NOTE.md`、`test_momworld_contract.py`。
- **Wander**：
  - **Learn to Drive, Then Drive to Learn: Re-Querying World-Model Experts for One Closed-Loop Policy**，arXiv **2612.11204v1**（2026-12-07，9页/8图/3表）；**accepted AAAI 2027**；paper arXiv nonexclusive-distrib 1.0；Yuhang Zhang, Shiyu Fang, Chengkai Xu, Yiming Cui, Jiaqi Liu, Peng Hang, Jian Sun；同济大学交通运输工程学院/UNC Chapel Hill；
  - repo `ZyhNoPanic/Wander` commit `86495e2f51bc37d723dca98e42ae0c05ea213e06`（2026-12-07T07:26:41Z Initial Commit），3,768KB/0 stars；**无 LICENSE（GitHub license null）**；tree 仅 README、5 PNG、`paper/Wander.pdf`；**无代码/无权重**，README “Code: coming soon”/“Trust me, very SOOOOON.”；
  - 方法 train-distill-adapt：① 5 个 CarDreamer CARLA 任务场景专家（Left Turn/Right Turn/Lane Merge/Roundabout/Overtake；Dreamer RSSM road-to-agent 分解；特权语义 BEV 历史+ego-state；**离散加速度/转向动作**；专家 97.9±0.5%）；② 多专家软动作分布蒸馏到统一 **Transformer-MoE 学生**（causal BEV 历史+ego-motion，无循环 world-model state/task label；逐帧 forward KL+动作组 KL+MoE load balance+route/InfoNCE 辅助；离线学生 **76.8±1.0%** vs HardBC71.3/DenseFFN72.3）；③ **OPD** 学生诱导闭环轨迹上对应专家用学生执行动作推进 RSSM state 并重标完整软分布（replay+clipped forward KL+group loss，冻结 road/agent encoder/MoE gate）；9轮约 **0.88M simulator steps**（约专家训练15%）→ mean **90.4±1.0%**（Right95.3/Overtake98.7/LaneMerge86.3/Roundabout87.7/Left84.0）vs continued offline68.5/Fresh60.1/DART64.0；专家接管救回97/102；学生消融 Full76.8 vs -Road routing70.6/-Split71.5/-InfoNCE72.3/-MoE73.9/-Route75.1；
  - 局限：仅特权 BEV 输入、离散动作、5 个较独立任务；传感器感知/连续控制/route-level 长时域混合机动未解决；蒸馏上限受教师限制；
  - **S7/S5**：无代码/权重/LICENSE；特权 BEV+离散动作非固定 rig 6V/传感器感知；5 CarDreamer 任务非 B2D220/Longest6/work-zone；OPD/专家再查询为闭环训练方法 watchlist，不替代 S7 主候选；无 work-zone/S5；
  - 新增 `repos/ad_models/wander/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,repo_README.md}`、`WANDER_NOTE.md`、`test_wander_contract.py`。
- 未证明：MomWorld checkpoint/数据集运行、真实 CARLA/B2D 复现、未发布 paper-final 模块、S7 6V；Wander 代码/权重/复现、真实 CarDreamer/CARLA 运行、传感器/连续控制适配。**CPU-only；未跑 CARLA/GPU；未下载权重**。
- 详见 `MOMWORLD_NOTE.md`、`WANDER_NOTE.md`、`experiments/ad_models/README.md` 7fa/7fb。
- 本轮未跑 CARLA/GPU；只读论文 PDF/abs + GitHub repo snapshot + CPU 契约/许可校验。

### Round 184（本轮新增：Reflect-VLA + CoWorld-VLA）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **Reflect-VLA**（arXiv 2610.13453v1，论文 + repo 元数据/许可检查）与 **CoWorld-VLA**（NeurIPS 2026，arXiv 2605.10426v3，论文 + 推理代码/config/eval/许可代码级契约检查）。
- **Reflect-VLA**：
  - **Reflect-VLA: Internalizing Reflective Guidance via Dual-Path On-Policy Self-Distillation for Autonomous Driving**，arXiv **2610.13453v1**（2026-10-09 提交，14 页，cs.RO）；**arXiv/PDF 未声明会议或录用**；paper license **arXiv nonexclusive-distrib 1.0**；Yuechen Luo, He Chong, Fang Li, Shaoqing Xu, Hexin Zhang, Ruiqi Zhang, Ziying Song, Lei Yang, Zhi-Xin Yang, Fuxi Wen；清华/澳门大学/中科大/北京交通大学/南洋理工；
  - repo `luo-yc17/Reflect-VLA` commit `693a45ebd91295c5eacb7c78a8908b78d914858c`（2026-10-08T16:25:15Z），1,284 KB/4 stars；**无 LICENSE（GitHub license null）**；tree 仅 README + `main_fig.jpg` + `visual.jpg`；**无代码/无权重**；Release Checklist（Inference Code/Checkpoint/Training Code/Training Dataset）**四项全未勾选**；README “arXiv link forthcoming” 徽章滞后；
  - 方法：**Reflective Guidance** 训练期特权（由评测器 PDMS/NC/DAC/TTC/EP/CF + 参考轨迹 + 导航命令确定性模板生成 **Trajectory Verdict / Planning Diagnosis / Expert Alignment / Refinement Directive**）；教师三阶段（Driving-Knowledge Pretraining 2ep batch1 lr1e-5 → Planning-and-Refinement SFT 2ep batch4 lr4e-5 → Self-Refinement Rejection Sampling 同配置），基座 **Qwen3.5-0.8B/2B/4B**；**Dual-OPSD** 学生 greedy rollout 用 PDMS `r` 路由（s=0.85）：可靠（`r≥s`）自模仿保留、风险（`r<s`）对冻结 guidance-conditioned teacher 在 top-k=64 做 token 级 reverse KL；2ep batch2 lr8e-6/2e-6；推理单次前向无 guidance/迭代；
  - 输入/轨迹：单前视相机图像 + ego 速度/加速度 + 高层导航命令 + 历史 ego 轨迹；0.5s 采样；未来轨迹离散成 0.01m/0.01rad special tokens（x[-1.5,15.0]/y[-5,5]/h[-0.5,0.5] → 1651×1001×101 值）；无 LiDAR；
  - 论文结果：NAVSIM v1 PDMS **89.3/90.0/91.5**（0.8/2/4B；4B NC98.9/DAC98.0/TTC96.7/CF100/EP86.0），NAVSIM v2 EPDMS **88.8/89.5/91.2**，B2D **DS 76.03/77.39/80.15、SR 54.54/55.90/59.09%**（Effi 183.47/174.15/212.20，Comf 28.06/27.89/21.92）；4B nuScenes L2 0.41m/col0.14%；学生/教师/Dual-OPSD 4B 88.4/93.2/91.5；阶段消融 SFT88.1→Pre+SFT88.5→+RS88.4→Pre+SFT+OPSD90.2→+RS+OPSD91.5；8×H20，每 10k samples SFT 0.11/0.26/0.43h、GRPO 5.3/22.3/33.4h、OPSD **1.3/1.7/2.4h**（4.1×/13.1×/13.9× 加速，4B 33.4→2.4h >90%）；**未报告推理延迟/显存/FPS**；
  - **S7/S5**：无代码/权重/LICENSE；仅单前视+ego/命令/历史，无 6V/CARLA/B2D rig 细节；B2D 4B 80.15/59.09 低于 S7 头部候选；只做“训练期特权指导 + 风险路由 Dual-OPSD”方法 watchlist，不替代 S7 主候选；无 work-zone/S5；
  - 新增 `repos/ad_models/reflect_vla/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,repo_README.md}`、`REFLECT_VLA_NOTE.md`、`test_reflect_vla_contract.py`。
- **CoWorld-VLA**：
  - **CoWorld-VLA: Thinking in a Multi-Expert World Model for Autonomous Driving**，arXiv **2605.10426v3**（v1 2026-05-11，v3 2026-08-25，21 页）；**NeurIPS 2026 accepted**（repo news 2026-09-25 / commit 2026-09-28）；paper license **arXiv nonexclusive-distrib 1.0**；Minqing Huang, Yujiao Xiang, Zihan Liang, Jiajie Huang, Jingqi Wang, Yuheng Zhou, Zhi Xu, Feiyang Tan, Hangning Zhou, Mu Yang, Gong Chen；Afari Intelligent Drive/电子科大/上海交大/北邮/东南/天津大学；
  - repo `AFARI-Research/CoWorld-VLA` root **Apache-2.0**，commit `9fd2010d55137b376a271aad7cf1433637bbaefd`（2026-09-28T05:44:56Z），13,154 KB/13 stars/132 files；发布 **推理代码 + VLM feature cache builder + NAVSIM PDM eval**，**训练代码未发布**（README/docs: training code will be released later）；HF 权重 `hmq1211/CoWorld-VLA` 仅 README 声称 2026-05-19 发布，本环境 HF API/page **超时不可达，未核验/未下载**；根 Apache-2.0 但 vendored `models/vggt`、`models/vjepa2` 带 Meta/Facebook 版权头引用上游 LICENSE，仓库无第三方 LICENSE/NOTICE；
  - 方法：四类 expert tokens（**semantic interaction / geometric structure via VGGT / dynamic evolution via V-JEPA2.1 / ego trajectory**）注入 **Qwen3-VL-2B**，由 **HMEF** flow/diffusion 多层多专家融合 head 联合去噪连续轨迹；**Wan2.2-5B** 仅 Stage1/2 未来视频（论文限制明说 Stage3/规划推理不用 Wan，config `use_wan:false`）；三阶段 48k/40k/60k steps，64/32/16×A800 ~74/70/20h；论文推理视频20步、规划10步；
  - 发布契约：`AeActtokenVla` bfloat16 freeze_vlm；**单前视 `cam_f0` 512×1024**（1 帧历史图）+ **4 历史 ego pose** + ego_status(4 命令 one-hot + 2 vel + 2 acc)；其余 5 相机与 LiDAR 均 False；输出 8 未来点 @2Hz（4s，局部 ego 系，empirical 范围反归一化）；config `use_cached_features:true`、`load_history_images_from_cache:true`、external VGGT (pool 36×72, input resize 504×1008) + V-JEPA2.1 vitG (384×384, image 默认单当前帧, encoder_num_frames8/tubelet2/patch16) 均 enabled；需 env `COWORLD_VLM_MODEL_PATH`/`COWORLD_VGGT_MODEL_PATH`/`COWORLD_VJEPA_CKPT`/`COWORLD_CHECKPOINT`；HMEF 10 flow steps、`flow_shift=2.0`、`action_horizon=8`、hidden512/denoiser10层；
  - 论文结果：NAVSIM v1 **PDMS 90.0**（NC99.1/DAC97.0/TTC96.5/Comf100/EP84.0；CoWorld-VLA¶ + ReCogDrive action expert 89.1），NAVSIM v2 **EPDMS 90.0**（bug fix 前 86.2；NC99.1/DAC97.0/DDC99.6/TLC99.9/EP87.8/TTC98.5/LK97.7/HC98.2/EC86.2），FVD **32.7**；6 seeds PDMS 89.980±0.013/EPDMS 89.985±0.014（单 checkpoint）；专家权重 dynamic~0.35/trajectory~0.31/semantic~0.19/geometric~0.15；**未报告推理延迟/VRAM**；
  - **代码级发现**：① `Qwen3VLWrapper` **硬编码 `attn_implementation="flash_attention_2"`**，requirements 仅注释 `# pip install flash-attn`，cached 模式仍构造 Qwen wrapper → flash-attn 硬依赖；`requirements` 仅 `transformers>=4.45.0` 但 import `Qwen3VLForConditionalGeneration`，下界过松；② cache 只写 Qwen3-VL hidden/indices/metadata，**VGGT + V-JEPA2.1 仍在线每帧运行**，cached eval 仍需 Qwen3-VL-2B/VGGT/V-JEPA 权重和当前图像；③ `skip_images` 参数存在但 agent `get_feature_builders()` 从未启用，cached 路径仍解码 cam_f0；④ 发布 eval/docs 仅覆盖 **NAVSIM v1.1 PDM**（`pdm_score`/`PDMScorer`），`merge_pdm_eval_chunks.py` `_METRIC_KEYS` 只有经典 PDM 字段、无 v2 EPDMS/LK/HC/EC；v2 90.0 为论文报告；⑤ 单条异常捕获后 `valid=false, score=0.0`，rank 打印和 merge 只对 **valid 行**求均值 → 必须核对 valid_rows/total_rows，失败场景不进入均值；⑥ 根 Apache 但 vendored VGGT/V-JEPA 上游 license 未附；CPU Python3.14 无 torch/transformers，未 import/权重/GPU/NAVSIM 运行；
  - **S7/S5**：单前视 camera-only 512×1024，非 fixed-rig 6V；Qwen3-VL-2B + 在线 VGGT + V-JEPA2.1 ViT-G + flash-attn 重，无延迟/VRAM，训练代码未发布，HF 权重未核，无 CARLA/B2D；只做多专家世界 token + HMEF flow 融合理念 watchlist；无 work-zone/S5；
  - 新增 `repos/ad_models/coworld_vla/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,README.md,LICENSE,configs/,docs/,eval/,datasets/,models/,scripts/,training/}`、`COWORLD_VLA_NOTE.md`、`test_coworld_vla_contract.py`。
- 未证明：Reflect-VLA 代码/权重发布/复现、B2D rig/延迟显存/6V；CoWorld-VLA HF checkpoint 可用性/大小/license、flash-attn 目标环境兼容、真实推理延迟/VRAM、NAVSIM v1/v2 复现、v2 EPDMS 与发布脚本兼容、CARLA/B2D/6V。**CPU-only；未跑 CARLA/GPU；未下载权重**。
- 详见 `REFLECT_VLA_NOTE.md`、`COWORLD_VLA_NOTE.md`、`experiments/ad_models/README.md` 7fc/7fd。
- 本轮未跑 CARLA/GPU；只读论文 PDF/abs + GitHub repo snapshot + CPU 契约/许可校验。

### Round 185（本轮新增：DriveDreamer-Policy + DriveWLA）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **DriveDreamer-Policy**（NeurIPS 2026，arXiv 2604.01765v1，论文 + 代码/脚本/config/infer/许可契约检查）与 **DriveWLA**（arXiv 2610.17903v2，论文-only 检查）。
- **DriveDreamer-Policy**：
  - **DriveDreamer-Policy: A Geometry-Grounded World–Action Model for Unified Generation and Planning**，arXiv **2604.01765v1**（2026-04-02，11 页/4 图）；**NeurIPS 2026 accepted**（repo README 10/2026；arXiv metadata 未列 venue）；paper license **CC BY-NC-ND 4.0**；Yang Zhou, Xiaofeng Wang, Hao Shao, Letian Wang, Guosheng Zhao, Jiangnan Shao, Jiagang Zhu, Tingdong Yu, Zheng Zhu, Guan Huang, Steven L. Waslander；GigaAI/多伦多大学/CUHK MMLab；
  - repo `youngzhou1999/DriveDreamer-Policy` root **Apache-2.0**（bundled `navsim/LICENSE`、`navsim_v1.1/navsim/LICENSE`、`depth_process/Depth-Anything-3/LICENSE` 也 Apache-2.0），commit `f35fe7836625434dc4f67176a3967bf42b0d446d`（2026-10-06T02:35:25Z），83,327KB/63 stars/1,448 files；README 称 2026-05 代码+权重发布；HF 权重 `yangzhou99/DriveDreamer-Policy` 本环境超时**未核验/未下载**；**paper CC BY-NC-ND 4.0 vs repo Apache-2.0 许可冲突**；
  - 方法：Qwen3-VL-2B + 三个模块化生成专家：**PPD depth generator**（像素 diffusion，DA3 伪深度，64 depth query）、**Wan2.1 video generator**（latent future video 9帧/144×256，64 video query；论文写 Wan-2.1-T2V-1.3B、README/脚本写 Wan2.1-Fun-V1.1-1.3B-InP）、**flow-matching DiT action generator**（8 action query，8 waypoint @0.5s=4s）；query 间 **depth→video→action 因果 attention mask**；单阶段联合 loss λ_d=0.1，**100k steps/batch32/8×H20/AdamW lr1e-5**；query config 64 depth+64 video+8 action；无额外数据；
  - 输入/结果：**3 前视相机 cam_f0/cam_l0/cam_r0** 当前帧 index3、576×1024（中心裁剪+LANCZOS，Qwen3-VL 动态 tiling）+ 导航命令 + 当前 action/state，无 LiDAR；论文 NAVSIM v1 **PDMS 89.2**（NC98.4/DAC97.1/TTC95.1/Comf100/EP83.5）、v2 **EPDMS 88.7**（NC98.4/DAC97.1/DDC99.5/TLC99.9/EP87.9/TTC97.7/LK97.6/HC98.3/EC79.4）；video LPIPS0.20/PSNR21.05/FVD53.59；depth AbsRel8.1/δ1 92.8/δ2 98.6/δ3 99.5；world-learning 消融 无world88.0/depth88.5/video88.9/both89.2；query 32+32+4→88.9、64+64+8→89.2；**未报告推理延迟/VRAM**；无 CARLA/B2D；
  - **代码级发现**：① `8-train.sh` 传 `--w_depth 1`，`infer.py` `VLAAgent` **不覆盖 saved config 的 `w_depth`**，`infer_not_load_wan=1` 只跳过 Wan；若 saved config 仍 `w_depth=1`，`QwenOFT.__init__` 仍加载 PPD（硬编码 `starVLA/model/modules/depth_model/configs/train_finetune.yaml` → `depth_model_ckpts/ppd.pth` + `depth_anything_v2_vitl.pth`），`data_cfg.w_depth=0` 只在模型构建后用于 dataset deepcopy → action-only 推理仍可能要 depth 权重或 patch；② `predict_action_infer_1d` 硬编码 `.cuda()`/`torch.autocast("cuda")`，`--device cpu` 无效；③ `flash_attn==2.7.4.post1`、`torch==2.5.1`、`transformers==4.57.0`、`attn_implementation=flash_attention_2` 固定；④ `ver_1225=1`（action_dim4，`deal_action_1225`）与 `ver_1225=2`（action_dim3，`deal_action_1226`）两套格式 + 硬编码 navtrain 归一化常数；⑤ checkpoint `load_state_dict(strict=False)` 只打印 missing/unexpected；⑥ 两套 NAVSIM v2/v1.1 需独立 conda env；
  - **S7/S5**：3 前视相机 576×1024 camera-only，非 fixed-rig 6V；Qwen3-VL-2B+Wan2.1+PPD+DiT 重、CUDA/FA 固定、无延迟/VRAM；仅 NAVSIM、无 CARLA/B2D；HF 权重未核、license 冲突；只做 depth→video→action query 接口/几何 world-action 方法 watchlist；无 work-zone/S5；
  - 新增 `repos/ad_models/drivedreamer_policy/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,README.md,LICENSE,infer.py,scripts/,configs/,starVLA/,navsim_data_process/,third_party_licenses/}`、`DRIVEDREAMER_POLICY_NOTE.md`、`test_drivedreamer_policy_contract.py`。
- **DriveWLA**：
  - **DriveWLA: Unifying Future Dynamics and Scene Semantics through World-Language-Action Modeling for Autonomous Driving**，arXiv **2610.17903v2**（v1 2026-10-13，v2 2026-11-30；18 页/8 图/11 表；cs.CV/cs.AI/cs.RO）；**未声明会议或录用**；paper license **arXiv nonexclusive-distrib 1.0**；Shuzheng Wang, Haoxuan Li, Shengzhen Li, Chenxi Wu, Yajing Sun, Lu Hou, Wenyu Liu, Xinggang Wang；华中科技大学/Yinwang Intelligent Technology；
  - **无公开代码/权重/project page**；arXiv abs/论文 v1/v2 无代码链接，GitHub 搜索无匹配 repo；无 code LICENSE；未下载权重；
  - 方法：**MoT 三专家** — World Expert（LTX-Video-2B/DriveLaW-Video 初始化，4 帧前视 768×1344，28-block DiT hidden2048，未来 latent 从高斯噪声，layer-wise future representations 直接供规划，不迭代解码视频）；Language Expert（冻结 InternVL3-2B（ReCogDrive）+28-block VLM adapter hidden512，当前前视 448×448 dynamic tiling，取 final hidden，不生成文本）；Action Expert（28-block DiT hidden512，flow matching，8 future `(x,y,θ)` @0.5s=4s，条件 4 历史 ego pose @2Hz + 当前 ego state + 导航命令）；**Cross-Expert Attention**（W↔L 双向、A 只读 W/L、A 不回流）；IL 联合训练 30 epochs/16×A100/global batch16/lr3e-5（VLM/VAE/text encoder 冻结）；**Flow-GRPO**（factorized advantage + variance shrinkage τ=0.1，8 条采样/场景，8 epochs/10 stochastic steps/γ=0.8/λBC=0.1，仅 Action LoRA rank16 scale32；推理 10 步确定性 Euler）；
  - 结果：NAVSIM v1 **PDMS 92.3**（NC99.1/DAC98.8/TTC97.0/Comf100/EP86.4，12,146 navtest/103,288 navtrain）、v2 **EPDMS 90.1**（NC98.8/DAC97.8/DDC99.7/TLC99.9/EP87.4/TTC98.8/LK97.8/HC98.4/EC82.5）；**HUGSIM zero-shot 闭环**（436 scenarios，**non-CARLA 3DGS**）PDMS54.92/NC65.80/DAC95.06/TTC59.27/Comf75.78/RC54.99，HD-Score **41.47**（Easy73.87/Medium47.91/Hard31.41/Extreme15.87；单前视）；nuScenes zero-shot L2 **0.94m**/col **0.09%**（150 scenes）；**Bench2Drive 仅开环 recorded observations** L2 **1.61m**/col **1.06%**，非交互式闭环保真 DS/SR；消融：IL90.8/去World86.2/去Language89.1/冻结World88.0；+原版Flow-GRPO92.1/+改进92.3；注意力完整90.8；采样步数（IL90.8 ckpt）1step49.2/540ms、5step90.6/810ms、10step90.8/**970ms**、15step90.8/1160ms、20step90.7/1390ms（硬件未注明，RL checkpoint 延迟未单独报告）；无 VRAM/参数总量；
  - **S7/S5**：无代码/权重/License、无 venue；单前视 + 4 前视历史帧 + ego state/command，无 6V/fixed-rig/LiDAR；16×A100 IL 训练重；HUGSIM 非 CARLA；B2D 仅开环 L2/col，不是 B2D 220 DS/SR；只做 MoT cross-expert attention + Flow-GRPO 方法 watchlist；无 work-zone/S5；
  - 新增 `repos/ad_models/drivewla/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`、`DRIVEWLA_NOTE.md`、`test_drivewla_contract.py`。
- 未证明：DriveDreamer-Policy HF checkpoint 可访问/大小/hash/license、w_depth 在 released config 实际值、真实延迟/显存、NAVSIM 复现、CARLA/B2D/6V；DriveWLA 代码/权重/复现、B2D 闭环 DS/SR、延迟硬件/VRAM、6V/fixed-rig。**CPU-only；未跑 CARLA/GPU；未下载权重**。
- 详见 `DRIVEDREAMER_POLICY_NOTE.md`、`DRIVEWLA_NOTE.md`、`experiments/ad_models/README.md` 7fe/7ff。
- 本轮未跑 CARLA/GPU；只读论文 PDF/abs/HTML + GitHub repo key files snapshot + CPU 契约/许可校验。

### Round 186（本轮新增：WA-JEPA + DriveWorld-VLA）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **WA-JEPA**（arXiv 2608.20974v2，论文 + 代码/config/HUGSIM adapter/许可契约检查）与 **DriveWorld-VLA**（ICML 2026，arXiv 2602.06521v1，论文 + 代码/config/custom navsim/许可/评测路径审计）。
- **WA-JEPA**：
  - **WA-JEPA: Rethinking the Video JEPA Paradigm for World-Action Modeling in Autonomous Driving**，arXiv **2608.20974v2**（v1 2026-08-21，v2 2026-09-05；cs.CV/cs.AI）；arXiv metadata **未声明会议/录用**；paper license **CC BY 4.0**；Xinlin Wang, Yujiao Xiang, Yuheng Zhou, Jingqi Wang, Minqing Huang, Jiajie Huang, Dongxu Wei, Tingguang Zhou, Xiyang Wang, Gong Chen, Zhi Xu, Feiyang Tan, Hangning Zhou, Mu Yang；Afari/电子科大/东南/北邮/天津大学；
  - repo `AFARI-Research/WA-JEPA` root **Apache-2.0**（`third_party/vjepa2` MIT+Apache-2.0），commit `bec29660f5ea46ac73db8e2d0c33c8d1a72c23ad`（2026-09-04 “change denosising steps”），8,881KB/92 stars/131 files；发布训练 + NAVSIM v1.1/v2.2 开环 eval + HUGSIM 闭环 client/adapter + configs/tests；HF `AFARI-Research/WA-JEPA` 与 Meta V-JEPA 2.1 ViT-L/16 encoder `vjepa2_1_vitl_dist_vitG_384.pt` **未访问/未核验/未下载**，权重许可未核；
  - 方法：V-JEPA 2.1 ViT-L/16；**Stage1 hybrid future-masked pre-training**（Full-mask 因果未来预测 + Patch-mask 未来补全，nuPlan 多视角视频，无动作监督）；**Stage2 joint world-action modeling**（NAVSIM navtrain，仅 Full-mask；MMDiT-style joint flow predictor 12层/hidden512/8 heads，未来 scene tokens + ego trajectory 同 latent 空间联合去噪；未来 scene 流对 action token stop-gradient；action MSE + future latent MSE；4 步推理）；参数约 **480.9M trainable/787.7M incl frozen EMA**；训练 **Stage1 64×A800 + Stage2 32×A800**，per-GPU batch4，bf16/DeepSpeed ZeRO-2，lr 1e-5/1e-4/1.5e-4，wd0.04；
  - 输入/结果：**4 相机 cam_l0/cam_f0/cam_r0/cam_b0**、**4 历史帧 256×512**、4 历史 ego pose@2Hz + ego_status8，输出 **8 点@2Hz（4s）**，**无 LiDAR**；NAVSIM **v2.2 EPDMS 91.7**（NC99.4/DAC98.2/DDC99.7/TLC99.9/EP87.8/TTC98.9/LK98.3/HC98.3/EC88.1；EPDMS*88.0）、**v1.1 PDMS 91.8**（NC99.5/DAC98.3/TTC97.7/Comf100/EP85.0）；**HUGSIM 436 场景 zero-shot 闭环**（**non-CARLA 3DGS**）PDMS0.5717/HD-Score **0.4462**（easy0.7977/medium0.5563/hard0.3060/extreme0.1362；nuScenes0.4725/KITTI-3600.2963/Waymo0.5542/PandaSet0.4702）；10 seeds EPDMS mean91.7014/range[91.6294,91.8070]；mask 消融 无Stage1 89.5/Patch91.0/Full91.3/hybrid91.7；Stage2 action-only89.9/cascaded future predictor90.8/joint 无future-latent监督91.1/joint+regression90.7/joint+flow91.7；**无延迟/VRAM报告**；
  - **代码契约**：NAVSIM feature builder 只取 4 历史帧（无未来传感器泄漏），`lidar_pc=False`，target 仅 future trajectory 监督；NAVSIM 预设 `require_pretrained:true`/`allow_partial_load:false`/`min_checkpoint_load_ratio:1.0`，先载 V-JEPA encoder 再载 WA-JEPA ckpt；HUGSIM 预设禁用 pretrained 直接严格恢复完整 state dict；`close_loop/hugsim_planner.py` 固化 6 项静默转换：4 相机 map（`cam_l0→CAM_FRONT_LEFT`, `cam_f0→CAM_FRONT`, `cam_r0→CAM_FRONT_RIGHT`, `cam_b0→CAM_BACK`；后左/后右丢弃）、4Hz HUGSIM vs 2Hz model history stride2、wold→ego frame、HUGSIM command `[right0,left1,straight2]`→NAVSIM `[left0,straight1,right2]=[2,0,1]`、ego→lidar 输出 `(-y,x)`、fp32 权重+bf16 autocast；HUGSIM commit `ead17f2`/PR57 heading fix，源文件不改、补丁在 eval 应用，旧 baseline 需重评；环境坑：NAVSIM v1.1/v2.2 两套独立目录但同 distribution name `navsim`（后装 shadow，需 PYTHONPATH），requirements 注释 `torch>=2.1.0` vs NAVSIM pin `torch==2.0.1`、`numpy==1.23.4`，timm`<1.0`；
  - **S7/S5**：4 相机 256×512 无 LiDAR、非 fixed-rig 6V；V-JEPA ViT-L + 480.9M/787.7M + 96×A800 训练重，HF/Meta 权重未核；仅 NAVSIM/HUGSIM non-CARLA，无 CARLA/B2D agent；只做 hybrid future-mask + latent flow 联合世界-动作方法 watchlist；无 work-zone/S5；
  - 新增 `repos/ad_models/wa_jepa/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,README.md,LICENSE,docs/,configs/,eval/,close_loop/,models/,datasets/,scripts/,training/,tests/,third_party/}`、`WA_JEPA_NOTE.md`、`test_wa_jepa_contract.py`。
- **DriveWorld-VLA**：
  - **DriveWorld-VLA: Unified Latent-Space World Modeling with Vision–Language–Action for Autonomous Driving**，arXiv **2602.06521v1**（2026-02-06，20 页/7 表/12 图）；**ICML 2026**（PMLR 306:51836-51856）；paper license **CC BY 4.0**；Feiyang Jia, Lin Liu, Ziying Song, Caiyan Jia, Hangjun Ye, Xiaoshuai Hao, Long Chen；北京交通大学/Xiaomi EV；
  - repo `liulin815/DriveWorld-VLA` commit `830b5c048f16cc739051c5702b6c018098926894`（2026-07-08 “fixed bug”），3,221KB/129 stars/442 files；**无根 LICENSE（GitHub null）**，仅第三方 `guided_diffusion/LICENSE_MIT`；仅 NavSim code/训练/eval 发布，**NuScenes 未发布**；权重仅 README 给 **Baidu Pan** 链接 `pan.baidu.com/s/1DuGLsuK6pAfT7loUb8pm3g?pwd=dvla`，未下载/未核验/无 hash/license；需另取 ReCogDrive InternVL3-2B checkpoint 与 `resnet34.pth`；
  - 方法（论文）：InternVL3-2B hidden states `H_t` 作为未来 BEV 想象与动作预测共享 latent；三阶段：① VLA & WM joint training（`Lseg + Lact`）② action controllability fine-tuning（flow-matching DiT 以当前 BEV+GT未来 action 条件去噪未来 BEV latent，`LFM`）③ future-guided evaluation/refinement（预测 action→action-conditioned 想象未来 BEV→reward/seg 头修正，论文 N=25 采样步）；论文 NAVSIM 3 前视相机拼 256×1024、BEVFormer（论文）/nuScenes 6 视角 640×384 Swin-T+BEV-Planner 无 ego-state；输出 8 waypoint 4s；NAVSIM 8×H20 三阶段各 20 epochs 总约 **120h**，nuScenes 各 24 epochs 总约 93h；
  - 论文结果：NAVSIM v1 **PDMS 91.3**（NC99.1/DAC98.2/TTC96.1/Comf100/EP85.9；README 表 EP 写 81.9 不一致）；v2 **EPDMS 86.8**（NC98.6/DAC99.1/DDC99.6/TLC99.8/EP87.4/TTC97.9/LK97.0/HC97.8/EC78.6）；nuScenes **L2 0.61m/col0.16%**（0.28/0.58/0.99；0.00/0.10/0.38）；阶段消融 87.1→87.6→89.5→91.3（non-progressive83.6；task-only87.9 vs task+feature91.3）；README 表 24h/80GB vs 论文 ~120h；无推理延迟/VRAM/参数量；
  - **代码级发现（关键）**：① **future-observation leak**：自定义 `navsim/common/dataloader.py` `get_agent_input_from_token(token, use_fut_frames=True)` 默认加载 10 未来帧；`run_pdm_score_gpu.py` 未覆盖；`slice_indices=[3,11]`；`ImagineWorldFeatureBuilder` 读 `cameras[3]/lidars[3]` 及**未来 `cameras[11]/lidars[11]`**（3相机拼接 256×1024 + 256×256 LiDAR 直方图）；`ImagineWorldModel.extract_trajectory_feature` 由未来相机/LiDAR 算 future BEV 并设 `results["flatten_bev_feature_1"]=future_flatten_bev_feature_1`；`ImagineWorldLatentDiT.forward_test` 用 `results['flatten_bev_feature_1']` 条件化 latent 采样；`ImagineRewardModelSeg.forward_test` 用 `result['flatten_bev_feature_1']` 做 `cross_cur_bev` 与 reward heads 最终选轨迹；`default_test` stage5 走此路径 → 评测消费未来 4s 帧相机+LiDAR/future BEV，非因果、不可在 S7/S5 实时复现；② **论文 3×C 表不完整**：`SensorConfig.build_tfu_sensors([3,11])` 同时设 `lidar_pc=include`，feature builder 使用当前+未来 LiDAR；代码实际是 3 前视相机+LiDAR；③ 论文写 BEVFormer，代码实际 `TransfuserBackboneLatent`（3相机+LiDAR，resnet34）；④ README 引用错误 arXiv `2506.08052`（实际 2602.06521）、路径指向不存在的 `WoTE/configs/default_stage1/2/3.py` 与不存在的 `run_ImagineWorld_stage1/2.sh`；现存 `run_ImagineWorld.sh` 用 `CONFIG_NAME=default` 指向不存在的 `ImagineWorld.configs.default.ImagineWorldConfig`，仅 stage3 脚本对得上；`default_stage2.py` 类名为 `ImagineWorldConfigStage4`；⑤ 多处硬编码 `/e2e-data/evad-tech-vla/liulin/...`，`ImagineWorld_reward_function_seg.py` 直接写 `/e2e-data/.../pkl_dir/{token}top.pkl`/`best.pkl` 无 `makedirs`；⑥ CUDA 硬编码（模型/backbone/autocast），旧环境 Python3.8/torch2.0.1/numpy1.23.4；`strict=False` 加载只打印成功；无根 LICENSE，Baidu Pan 权重未核；
  - **S7/S5**：future leak + LiDAR + 3 前视相机 256×1024，非 fixed-rig 6V；无 CARLA/B2D agent/无根 LICENSE/权重未核；其 91.3/86.8 不能作为因果部署分数；仅方法 watchlist（latent BEV 共享表示+action-conditioned world modeling 概念），不替代 S7 主候选；无 work-zone/S5；
  - 新增 `repos/ad_models/driveworld_vla/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,readme.md,requirements.txt,environment.yml,scripts/,navsim/...}`、`DRIVEWORLD_VLA_NOTE.md`、`test_driveworld_vla_contract.py`。
- 未证明：WA-JEPA HF/Meta 权重可访问/大小/hash/license、真实延迟/显存、NAVSIM/HUGSIM 复现、6V/CARLA；DriveWorld-VLA Baidu Pan checkpoint、真实延迟/显存/复现、去 future 泄漏后的因果分数、CARLA/B2D/6V。**CPU-only；未跑 CARLA/GPU；未下载权重**。
- 详见 `WA_JEPA_NOTE.md`、`DRIVEWORLD_VLA_NOTE.md`、`experiments/ad_models/README.md` 7fg/7fh。
- 本轮未跑 CARLA/GPU；只读论文 PDF/abs + GitHub repo snapshot + CPU 契约/许可/评测路径审计。

### Round 187（本轮新增：DriveWAM + Drive-JEPA）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **DriveWAM**（arXiv 2605.28544v1，论文 + 代码/config/预生成 prompts/许可/评测路径检查）与 **Drive-JEPA**（arXiv 2601.22032v2，论文 + NAVSIM v1/v2 代码/config/scripts/许可检查）。
- **DriveWAM**：
  - **DriveWAM: Video Generative Priors Enable Scalable World-Action Modeling for Autonomous Driving**，arXiv **2605.28544v1**（Submitted 2026-05-27，17 页；cs.CV）；PDF footer **Preprint**；arXiv metadata **未声明 venue**；paper license **arXiv nonexclusive-distrib 1.0**；README/repo description 称 **NeurIPS 2026** accepted（news 2026-09-25）；Chen Shi, Jinrui Xu, Shaoshuai Shi, Kehua Sheng, Bo Zhang, Li Jiang；香港中文大学（深圳）/Voyager Research, Didi Chuxing；
  - repo `chenshi3/DriveWAM` root **Apache-2.0**（`LICENSE.txt`），commit `3adfdf1ea162f3fc0bca4cbf00d7feeb75268e40`（2026-12-09 “Update README news”），2,013KB/76 stars/128 blobs；发布训练（NAVSIM+PhysicalAI）+ 两个 eval + `eval_selective_kv.py` + Qwen3-VL 预处理/筛选脚本 + bundled NavSIM tree + 预生成 `prompts_test_sample_1k.json`（1000 clips：996 个 chunks 0..4、4 个 chunks 0..3）；**HF `chenchenshi/DriveWAM`、本地 base `lingbot-va/lingbot-va-base`（eval 需另下 Wan2.2-TI2V-5B 的 VAE/tokenizer/UMT5）与 Qwen3-VL-8B 权重均未访问/未核验/未下载**（HF API 超时）；
  - 方法：**Wan2.2-TI2V-5B** video diffusion transformer 由 **LingBot-VA base** 初始化成自回归 video-action policy；VAE video latents + MLP 归一化 ego actions `(dx,dy,dheading)` 统一时序 token 序列；联合 flow matching（video + `β_a=1.0` action）；先生成未来视频 latent，再由 action decoder MLP 以生成 latent 为条件解动作（inverse dynamics）；冻结 **Qwen3-VL-8B** 产生 chunk 级 scene-evolving guidance（训练预计算缓存、PhysicalAI test 预生成 JSON，通过时间局部化 cross-attention 注入）；推理期免训练 **Selective KV memory**（video/action 双池，relevance-redundancy 淘汰，λ=0.07，容量 448/160 tokens，first-frame anchor pin；独立 `eval_selective_kv.py` 替代默认 LRU）；
  - 训练/输入输出：AdamW lr1e-5/bs1/bf16/256×448，论文 **48×H20**；NAVSIM config `num_steps=100000`（lr decay 50k/70k/90k），PhysicalAI config `num_steps=50000`；README 超参表写 50k 与 NAVSIM config/论文 100k 不一致；news 称 8×H20 batch=6 跑 100k 达 89.9 PDMS；单前视 `cam_f0` 256×448（NavSIM 8 增量步→4s/0.5s；PhysicalAI 1Hz video + 10Hz 40-step 4s chunk）；无 LiDAR/radar；
  - 论文结果：NAVSIM v1 **PDMS 90.1**（NC98.3/DAC98.1/TTC95.2/C100/EP84.3，单前视）；PhysicalAI curated **1,000-clip test ADE@3s 0.47/FDE@3s 1.35、ADE@4s 0.83/FDE@4s 2.47**（5B+8B；VaVAM 3s-only 2.31/4.32、Alpamayo-1.5 10B 0.80/2.31@3s、1.44/4.18@4s）；scaling 4k/20k/100k（SE 100k 0.83/2.47）；无预训练 init 1.10/3.26、去 video sup 1.23/3.79；**KV 消融 Full 0.83/2.47（3.07GB/17.37 GFLOPs）vs Selective 0.89/2.52（0.25GB/1.44 GFLOPs）**；单 H20 per-chunk VLM125+video372+action765ms（10 步）≈1262ms（5 步 action≈871ms，0.84/2.45）；**无 VRAM 报告**；
  - **代码级发现**：① **NAVSIM eval 因果**：只编码 `images[:, :1]` 当前帧；action 条件 `zeros_like`；`future_action_mask` 只给 shape；未来 video/action 从噪声+历史/当前 ego 生成；dataset 虽缓存 future frames 但值不进入 eval（只 shape 决定 1 个 future latent）；`cam_f0=True, lidar_pc=False`；② **PhysicalAI eval 是 GT-update teacher-forced**：`predict_autoregressive` 每步预测后把 GT video latent 与 GT action chunk 注册进 KV cache 再下一步；`actions_to_trajectory_with_reset` 每 chunk 把起点重置到 GT 累积位置；`compute_ade_fde` 输出 full-clip 平均 ADE + mean chunk-end FDE，**不是论文 3s/4s 两档 ADE/FDE**；③ **论文 Table 2 0.83/2.47 = Table 5 Full-cache 行**，主 `eval.py` 非 SelectiveKV；SelectiveKV 在独立 `eval_selective_kv.py`（12/9 commit 新增）；④ NAVSIM eval 不实例化 Qwen3-VL，用 `command_prompts` 4 模板 + UMT5；VLM 仅 PhysicalAI 离线/预生成 prompts；⑤ README NavSIM/PhysicalAI eval 示例用 `--checkpoint-path`，两 parser 只定义 `--checkpoint`；`requirements-navsim.txt` 缺失（NavSIM deps 在 environment.yml）；PhysicalAI default `DriveWAM/src/...` 硬编码前缀且 README 主命令未传 prompts/csv；`environment.yml` 注释 flash-attn optional 但 `model.py` top-level 强制 `from flash_attn import flash_attn_func`、eval 硬编码 `attn_mode="flashattn"`；README 固定 torch2.9.0 cu126/flash-attn2.8.3/Python3.10；⑥ eval CUDA 硬编码 `cuda:{rank}`/默认 8 GPU/`mp.spawn`/无 CPU；每 worker 载 5B+VAE+UMT5；⑦ `from_pretrained` 仅存 `_missing_keys/_unexpected_keys` 不报错，从 `<checkpoint>/transformer` 读 transformer 但 VAE/tokenizer/text encoder 从本地 `lingbot-va/lingbot-va-base` 读（只 eval 也要 base 权重）；⑧ 根 Apache-2.0，weights/base/Qwen/PhysicalAI 数据 license 未核；
  - **S7/S5**：单前视 256×448、5B+8B、非 6V/fixed-rig/LiDAR、仅 NAVSIM/PhysicalAI 开环、GT-update 非闭环、无 CARLA/B2D/work-zone；torch2.9/flashattn 独立环境；只进 video-action flow+VLM guidance+selective KV 方法 watchlist；无 S5。
- **Drive-JEPA**：
  - **Drive-JEPA: Video JEPA Meets Multimodal Trajectory Distillation for End-to-End Driving**，arXiv **2601.22032v2**（v1 2026-01-29，v2 2026-07-02，21 页含 NeurIPS checklist；cs.CV）；PDF footer **Preprint**；arXiv metadata/README **未声明 venue/录用**；paper license **CC BY 4.0**；Linhan Wang, Zichong Yang, Chen Bai, Guoxiang Zhang, Xiaotong Liu, Xiaoyin Zheng, Xiao-Xiao Long, Chang-Tien Lu, Cheng Lu；Virginia Tech/Purdue/XPENG Motors/南京大学；
  - repo `linhanwang/Drive-JEPA` root **Apache-2.0**，commit `548bb8215e3aae18e162a0f12f1ba83b4d3eb57e`（2026-09-29 “Add ResNet training scripts, fix v1 training paths and output dir”），7,258KB/212 stars/12 forks/4 issues/693 blobs；但 `navsim_v1/v2/setup.py` classifier **“Free for non-commercial use” vs `license="apache-2.0"`** 冲突；vendored `vjepa2` MIT（Meta）+ APACHE-LICENSE；发布 NAVSIM v1/v2 perception-free/perception-based 代码 + configs/scripts + vendored NAVSIM/vjepa2；**无 Drive-JEPA 视频预训练数据整理/recipe、无 B2D agent/checkpoint**（`b2d_agent.yaml` target 实际是 `navsim.agents.pad.pad_agent.PadAgent`/PadConfig；只有 v1 `b2d_config.py`/`compute_b2d_score.py`）；HF dataset `LinhanWang/Drive-JEPA`（`vitl_merge_3dataset_e50.pt`、v1/v2 ckpt、metric caches、anchors_scores_index）**未访问/未核验/未下载**（HF API 超时）；
  - 方法：Driving Video Pretraining 330h（CoVLA/DrivingDojo/OpenScene trainval，front 8-frame 512×256 @2Hz）V-JEPA 目标训练 ViT/L（初始化 V-JEPA 2，**8×H800 50 epochs≈3 天**）；perception-free ViT/L encoder + 3 层 transformer decoder（8 learnable queries，2 帧前视 512×256 + 11-d ego status）达 **89.0 PDMS**；perception-based proposal-centric：32 proposals（paper/config 默认，v1 ResNet yaml 64、v2 ResNet yaml 32）、4 轮 WADA deformable attention、6 logit scorer；**NAVSIM v2 simulator MTD 伪教师**（阈值 EPDMS0.95，anchors `data/8192.npy`，Npseudo 消融 0/1/2/4/8=87.2/87.8/87.7/87.8/87.5；默认 config 4，v1 ResNet yaml 1、v2 ResNet 2）+ human traj + diversity；momentum-aware comfort 重选；辅助 proposal-centric map/collision loss；planner 训练 **2×A30 20 epochs batch64 lr1e-4**（README 说测于两 L40S/A30/V100；ResNet 脚本 25 epochs）；
  - 论文结果：NAVSIM v1 perception-free **89.0**（98.7/96.2/82.9/100/95.5）、perception-based ResNet34 **91.5**（98.2/98.0/88.8/99.9/94.2）、ViT/L **93.7**（99.1/98.2/91.4/99.9/96.2）；**README abstract 与论文 checklist 写 93.3 PDMS 内部不一致**；v2 ResNet34 **85.4**、ViT/L **87.8** EPDMS；Table 6 消融 V-JEPA2 init 84.1→+driving pretrain 85.8→+MTD 86.1→无 momentum 84.5→full 87.8；**B2D 论文 Table 4 SR 36.82%/DS 64.52/Efficiency157.85/Comfort30.24，但代码/checkpoint 未发布**；无延迟/VRAM 报告；
  - **代码级发现**：① **输入因果无未来帧泄漏**：ViT/L/free 只读 `cameras[-1]`/`[-2]`（当前+前一帧），target 只用 future trajectory 监督；`lidar_pc=[]`，LiDAR helper 注释/未调用；② **ResNet34 变体实际 4 相机**：config 注释 `4 surround cameras (1 frame)`，`bev_feature_build.py` 遍历 `cam_b0,cam_f0,cam_l0,cam_r0`，与论文“仅前视相机”不符；ViT/L 只 `cam_f0` 但 sensor config 仍请求 l0/r0/b0（未用 I/O）；③ 配置不一致：v1 ResNet yaml `proposal_num=64/num_pseudo_targets=1` vs v2 32/2 vs 论文 32；ResNet 脚本 25 epochs vs 论文 20；v1 eval 脚本硬编码作者 `/home/linhan/...`；v2 scripts 无 v1 的 PYTHONPATH guard；v2 unique name 仍 `pad_feature/pad_target`；④ `DriveJEPAAgent.__init__` 无条件 `np.load("./data/8192.npy")`；ViT 路径读 `./vjepa2/configs/eval/vitl/in1k.yaml` 与 `$NAVSIM_EXP_ROOT/Drive-JEPA-cache/vitl_merge_3dataset_e50.pt`（需 CWD=navsim_v1/2）；requirements 固定 numpy1.24.0、`mmcv_full==1.7.2` + `mmdet==2.28.2`（cu121/torch2.1 index），`multi_scale_deformable_attn_function.py` 用 `mmcv.utils.ext_loader` 加载 `ms_deform_attn_*` CUDA ops；ResNet34 `timm.create_model(pretrained=True)` 下载 ImageNet；README Python3.9/torch2.1.0+cu121；无 CPU/3090 smoke；⑤ 训练依赖 `NAVSIM_EXP_ROOT/Drive-JEPA-cache/train_metric_cache[_v2_pruned]` + anchors scores，训练期用 `PDMSimulator/PDMScorer` 构造伪教师；checkpoint `torch.load(... )["state_dict"]` + strict `load_state_dict`；⑥ v2 `calibrate_score` 需要 `past_ego_simulated_states/observation_interval/metric_cache` 但 feature builder 不产出，guarded/TODO 未闭环；⑦ 无视频预训练 recipe；HF cache/metric caches 未核；setup 非商用 classifier 与 Apache 冲突；⑧ 仅 NAVSIM v1/v2 开环，B2D 未发布，无 CARLA/6V/fixed-rig/LiDAR/work-zone；
  - **S7/S5**：ViT/L 单前视 2 帧 512×256（ResNet34 4 相机单帧），非 6V/fixed-rig/LiDAR；仅 NAVSIM 开环，B2D 代码/权重未发；老 env mmcv CUDA ext/torch2.1/Python3.9；无延迟/VRAM；只进 V-JEPA 驾驶预训练 + proposal-centric MTD + momentum selection 方法 watchlist；无 S5。
- 未证明：DriveWAM HF/base/Qwen3-VL 权重可访问/许可、PhysicalAI 数据下载、本地 3090 延迟/VRAM、NAVSIM/PhysicalAI 复现、PhysicalAI 3s/4s 重算、6V/CARLA；Drive-JEPA HF cache/权重/metric caches 可访问性与 hash/license、本地复现、B2D 闭环、6V/CARLA。**CPU-only；未跑 CARLA/GPU；未下载权重**。
- 详见 `DRIVEWAM_NOTE.md`、`DRIVEJEPA_NOTE.md`、`experiments/ad_models/README.md` 7fi/7fj。
- 本轮未跑 CARLA/GPU；只读论文 PDF/abs + GitHub repo snapshot + CPU 契约/许可/评测路径审计。

### Round 188（本轮新增：Latent-WAM + DriveFuture）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **Latent-WAM**（arXiv 2603.24581v2，ACM MM 2026，论文 + NAVSIM v2 代码/config/docs/eval/许可/训练配方检查）与 **DriveFuture**（arXiv 2605.09701v1，NeurIPS 2026 poster，论文 + GitHub 空仓库/许可/占位文件检查）。
- **Latent-WAM**：
  - **Latent-WAM: Latent World Action Modeling for End-to-End Autonomous Driving**，arXiv **2603.24581v2**（v1 2026-03-25，v2 2026-10-18，19 页；cs.CV/cs.RO）；**ACM MM 2026 Poster**，DOI `10.1145/3767308.3835210`；ACM PDF 写 **CC BY 4.0**，arXiv abs 页列 arXiv nonexclusive-distrib 1.0；Linbo Wang, Yupeng Zheng, Qiang Chen, Shiwei Li, Yichen Zhang, Zebin Xing, Qichao Zhang, Xiang Li, Deheng Qian, Pengxuan Yang, Yihang Dong, Ce Hao, Xiaoqing Ye, Junyu Han, Yifeng Pan, Dongbin Zhao；MAIS-SKL CASIA/重庆长安/中关村学院/清华/国科大/武汉大学；
  - repo `yukki555/Latent-WAM` root **Apache-2.0**，commit `504508a73e92f846a099fae11bcfd97d41278d55`（2026-10-22 “Update default training recipe”），42,493KB/15 stars/1 fork/242 blobs；README 的 clone URL 写 `Jinhsi555/Latent-WAM`（与 GitHub `yukki555` 不一致）；发布 NAVSIM v2 训练/cache/eval/tests/docs，**无 HUGSIM 代码**（仅 NAVSIM implementation/eval workflow）；无 CARLA/B2D agent；weights docs 指向 **ModelScope `Jinhsi555/Latent-WAM`** `model.safetensors`（预期 SHA256 `b25a52e3d96b7d92faf99e6d9a61eccabb07137ca93c10d83bc1422ef0c17bb1`），DINOv2-Base 默认 HF `facebook/dinov2-base` 自动下载（可本地 `DINOV2_PATH`/`--vision-model`），**均未访问/未核验/未下载**；
  - 方法：**SCWE** DINOv2-Base（86.6M）+ 每视角 16 learnable scene queries 压成 compact scene tokens；训练期用冻结 **WorldMirror**（VGGT 系，2048-d patch features）做 cosine 几何蒸馏（几何特征离线 cache，推理不用 WorldMirror）；**DLWM** 训练期因果 Transformer decoder + 3D-RoPE，以 **[-1.5,0,2,4]s 四帧**（frame indices 0,3,7,11）做 teacher-forcing 多帧未来 world status（scene+ego command/velocity/acceleration）预测，EMA target encoder 总 191M/可训练 104M，**推理完全丢弃**；Trajectory decoder 4 层 hidden256/8heads/FFN1024，**4 command-conditioned modes**，输出 8 poses@0.5s（4s），`TrajectoryHead` 按 command argmax 选 mode（mode_logits 返回但未用于选择）；输入 **当前帧 3 相机 cam_l0/cam_f0/cam_r0**，resize 455×256→center crop **224×448**，ImageNet norm + ego_status8（command4+vel2+accel2），**无 LiDAR/radar**；推理单次 forward；
  - 训练/结果：论文 **32×A100** 100 epochs global batch512 AdamW lr2e-4/wd0.05 10% warmup+cosine 1e-6 BF16 ~2 天；released launcher 默认 **8 nodes×8 GPUs=64 卡** batch8/卡 global batch512；默认 `all_navtrain_training` 合并 **train+val logs** 且 5 个 validation batches 来自训练子集（非 held-out；`TRAINING_CONFIG=default_training` 才分开）；公开 YAML `block_causal` vs training docs 说 released model/July run 用 `block_diagonal`（推理不用 DLWM 不影响 eval）；**NAVSIM v2 EPDMS 89.3**（NC98.1/DAC97.3/DDC99.6/TLC99.8/EP87.7/TTC97.3/LK97.6/HC98.1/EC87.3）；**HUGSIM 436 zero-shot 45.9 RC/28.9 HD-Score**（非 CARLA 3DGS，paper-only 无代码）；消融 full 89.3/无 geometry 88.3/concat 88.0/distill 89.3；DINO-Small 86.3/Base 89.3/LoRA 小84.7 大68.5；stride 0→8 88.4/−3→0→4→8 89.3；**104M 推理/191M 训练；A100 batch1 100ms encoder+6ms decoder=107ms**；无本地 GPU/VRAM；
  - **代码级发现**：① 推理输入因果：`get_sensor_config` 只请求 `CURRENT_FRAME_INDEX=3` 的 3 相机，`lidar_pc=False`；feature builder 只用当前帧图像+ego_status；target builder 只 future trajectory；`LatentWAMModel.predict` 单次前向，不用 DLWM/WorldMirror/future（无未来帧泄漏）；② eval `latent_wam_epdms.py` 单阶段 NAVSIM v2 navtest，**强制 CUDA**（无 GPU 抛 RuntimeError），PDM 评分 CPU；默认 `human_penalty_filter=True`（`--no-human-penalty-filter` 可关）；all rows `valid=True` 无条件；`average_all_frames` 对 score 列 mean(skipna)；额外相邻前帧仅用于 two-frame extended comfort 最后排除；无 navhard 两阶段脚本；**CLI 打印 JSON `epdms` 是未乘 100 的原始 score**（README/docs 要 `score×100` 才对比 89.3）；③ checkpoint `load_model_weights` 支持 safetensors 或 `.ckpt` `torch.load(weights_only=True)`，仅裸 key 或统一 `agent.model.` 前缀，混合 namespace 报错，校验/可选剔除 target_dino_encoder，`strict_checkpoint=True` 下 missing/unexpected 报错；公开 safetensors 不含 optimizer/target encoder 不能精确 resume epoch84；④ DINOv2 未设本地覆盖会联网 HF 下载；训练 cache 需 WorldMirror submodule/权重抽 geometry `[N,3,519,2048]`（images uint8 `[N,3,224,448,3]`、ego `[N,8]`、四帧 [-1.5,0,2,4]s + future traj `[8,3]`），旧 cache 不兼容；⑤ **WorldMirror 许可警告**：root Apache-2.0 不覆盖 submodule，Tencent HunyuanWorld-Mirror Community License 有地域/用途/输出/再分发限制；NOTICE 明说 released weights 训练用了 WorldMirror feature supervision，**权重是否构成衍生作品是法律问题，公开分发前应获法务批准**；ModelScope/DINOv2/数据许可未核；⑥ 无 HUGSIM 代码、无 CARLA/B2D/6V/fixed-rig/work-zone；
  - **S7/S5**：3 相机 224×448 单帧，非 6V/fixed-rig、无 LiDAR、无 CARLA/B2D/work-zone；eval 仅 CUDA、HF/ModelScope 权重未核、WorldMirror 权重衍生许可风险；104M/107ms 为方法 watchlist 亮点，非 S7 可部署；无 S5。
- **DriveFuture**：
  - **DriveFuture: Future-Aware Latent World Models for Autonomous Driving**，arXiv **2605.09701v1**（2026-05-10，24 页/7 图；cs.CV）；paper **CC BY 4.0**；PDF footer Preprint；arXiv metadata 无 venue；**NeurIPS 2026 Poster** 页面 `neurips.cc/virtual/2026/poster/149040` 列出（web 核实，README 未写）；Yufeng Hong, Xiaotian Zhou, Yingyan Li, Xiangpo Zhou, Lin Liu, Yadan Luo, Shaoqing Xu, Lei Yang, Ziying Song；北理工/中科院自动化所/北航/北交大/昆士兰/澳门大学/南洋理工/燕山大学；
  - repo `damonxzhou/DriveFuture`，commit `c41dbafe480a7ceb6ebc71ae3154604b97ca7547`（2026-11-04，创建同日），2,205KB/0 stars/0 forks/**3 blobs only**：README.md（3483B）、DriveFuture.png（1,016,001B）、**assets/submission.pkl（2 字节 `\r\n` 空占位）**；**无 LICENSE（GitHub null）/无源码/config/权重**；README 写 `TBD: Code and checkpoints will be released soon` 且 Getting Started 缺失残留 `ing started from NAVSIM environment preparation]`；
  - 方法（论文）：基于 TransFuser NAVSIM pipeline + 条件扩散轨迹规划器 + 可选 **GTRS-Dense** scorer；输入 **2 帧 + 两条 3 相机拼接全景**（front=left-front/front/right-front，rear=left-rear/rear/right-rear，各 2048×512）+ ego status，未提 LiDAR；BEV encoder 输出 `Z_t∈R^{65×256}`（64 spatial BEV tokens + 1 ego token）；trajectory-conditioned latent predictor K=16 future queries 以 `[Z_t || E_tau]` 预测未来 latent，训练期轨迹条件随机来自 GT/恒加速运动学/null；**Future Alignment Adapter** 单层 MHCA 以 stop-gradient GT 未来 BEV token bank 为 K/V 做 grounding，**LatentAlign** sigmoid 课程 `alpha(e)=1-sigma(beta(e-e0))` 从 grounded future 过渡到自预测；推理旁路 adapter 仅用预测 future latent，**PFG** CFG 三分支（unconditional/kinematic/Tweedie）相位权重 `w_kin=1.5, w_tw=2.5, rho=0.7, nu=0.3`；DiT 5 层 100 proposals 8 poses@0.5s=4s；训练 **8×NVIDIA 5090** 100–130 epochs（主文 100）、Adam lr1e-4、batch16/step+accum5、bf16、grad clip1.0、λplan=λbev=10；`tf=1.5, qs=16, e0=0.83`；
  - 结果：**NAVSIM-v2 navhard EPDMS 55.5**（NC90.6/DAC87.5/DDC94.1/TL99.1/EP84.6/TTC88.8/LK58.3/HC93.5/EC45.6；**with GTRS-Dense scorer**；无 scorer 消融 full **34.6**；两阶段 s1×s2）；**NAVSIM-v2 navtest corrected EPDMS 89.9**（EPDMS* legacy 86.4；NC98.8/DAC99.1/DDC99.6/TL99.9/EP86.6/TTC98.4/LK96.4/HC98.3/EC74.8）；**NAVSIM-v1 navtest PDMS 90.7**（NC98.8/DAC99.1/TTC95.4/Comf100/EP84.2）；超参 tf 0.5/1.0/1.5=30.2/31.2/34.6、qs 4/16/64=28.2/34.6/33.7、e0 0.75/0.83/0.95=29.2/34.6/28.9；**无参数/延迟/VRAM 报告**；
  - **代码级/仓库发现**：① 仓库空壳无 LICENSE/code/weights，3 blobs only；`assets/submission.pkl` 仅 2 字节 CRLF 非有效 NAVSIM submission；README TBD 且 Getting Started 片段残缺；② 无法验证因果推理（adapter bypass/PFG/GTRS scorer 调用/输入预处理/sensor/checkpoint/复现/许可）；论文说推理不使用未来观测/GT 轨迹，训练用 stop-grad 未来观测 + GT 轨迹/kinematic + LatentAlign，navhard Stage2 合成未来观测是 benchmark 协议非模型输入；③ 55.5 navhard 依赖外部 GTRS-Dense scorer；无 scorer full 34.6；EPDMS corrected vs EPDMS* 口径；④ 输入 2 帧双全景 6 相机 2048×512 非 S7 fixed-rig 6V 原始接口；无 CARLA/B2D/work-zone；
  - **S7/S5**：无代码/权重/LICENSE；2 帧+6 相机拼接全景 2048×512，非 fixed-rig 6V/无 LiDAR/无 CARLA-B2D/work-zone；GTRS-Dense 外部依赖、无延迟/VRAM；只进 future-conditioned latent world model + LatentAlign/PFG 方法 watchlist；无 S5。
- 未证明：Latent-WAM ModelScope/DINOv2/WorldMirror 权重可访问性/hash/license、WorldMirror 衍生法律结论、本地延迟/显存/3090、NAVSIM/HUGSIM 复现、6V/CARLA；DriveFuture 因果/输入/权重/复现/许可/延迟（无代码/权重）。**CPU-only；未跑 CARLA/GPU；未下载权重**。
- 详见 `LATENT_WAM_NOTE.md`、`DRIVEFUTURE_NOTE.md`、`experiments/ad_models/README.md` 7fk/7fl。
- 本轮未跑 CARLA/GPU；只读论文 PDF/abs + GitHub repo snapshot + CPU 契约/许可/评测路径审计。

### Round 189（本轮新增：MOVER + EponaX）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **MOVER**（arXiv 2611.30022v1，论文 PDF/supplementary + 无代码核查）与 **EponaX**（arXiv 2611.35081v1 Technical Report，论文 PDF/abs + GitHub 项目页 repo snapshot/许可/数据一致性/部署审计）。
- **MOVER**：
  - **MOVER: Planning Beyond Motion**，arXiv **2611.30022v1**（2026-11-23，21 页；cs.CV/cs.RO；paper license **arXiv nonexclusive-distrib 1.0**；arXiv metadata 无 venue）；Xiangyu Li, Yu Jiang, Tianyi Wang, Liang He, Qixing Huang, Zhaomiao Guo；UT Austin / ETH Zurich；
  - **无官方代码/权重/project page**：GitHub repo search `MOVER Planning Beyond Motion` total_count=0；论文无 code URL；依赖外部 ResWorld（ICLR 2026）与 BridgeDrive–LEAD（ICLR 2026）；无 license 可审（paper 仅 nonexclusive）；
  - 方法：在 residual BEV world model 上加互补 **event-routing**：N=8 learned spatially grounded events（soft masks，非 object/semantic class）pool ego-aligned history；**training-only history-occlusion teacher** 删一帧过去 history attention（保留 current），计算 event sensitivity `v_j` 与 pooled residual `d_j`，`c_j=z_j(v)-βz_j(d)`（β=1，scene 内标准化）定义 teacher priority；**student router** 从 unperturbed history 单次前向预测并 KL 蒸馏（λ_KL=1e-3，teacher 无推理成本）；同一 fixed-mass 分布（ρ=0.25）缩放低秩未来 BEV write 与 route/content-compatible trajectory-conditioned event read；loss 加 position 与 clearance（0.2m margin，λ_clr=20，训练期 future actor annotations）；主 non-⋄ planner 不直接吃 ego status（CAN-bus 仍条件化 BEV encoder），⋄ 版本加 direct ego status；nuScenes 6 cam/200×200 BEV/C256/F4/N8；
  - 结果：nuScenes non-⋄ VAD-style **L2 0.2845m/CR 0.0445%**、UniAD-style **L2 0.5528m/CR 0.1172%**（ResWorld 0.35/0.07、0.65/0.23；UniAD CR 0.23→0.12%）；⋄ 0.24/0.03% 与 0.50/0.09%；B2D 适配 BridgeDrive–LEAD（CARLA 0.9.15，original 220 routes，LEAD expert，3 paired seeds）：seed0 **DS 96.61/SR 90.00%（198/220）**、3-seed **DS 96.52±0.65/SR 89.85±1.14%** vs uniform 95.92±0.40/88.64±0.46% 与 matched fine-tuning 95.58±0.42/88.18±0.79%（published BridgeDrive–LEAD 96.34±0.55/89.25%）；paired DS vs uniform **+0.60 CI[-0.47,1.67] 不显著**，vs matched FT +0.94 CI[-0.15,2.02]，仅 SR vs matched FT +1.67pp CI[0.37,2.97] 排除 0；seed0 22/220 unsuccessful（10%）、vehicle collision 9、pedestrian collision 1、red-light 2、emergency-vehicle yielding 5、runtime termination 2；消融 B0→B1→B2 UniAD L2 0.6285→0.5842→0.5528、CR 0.1888→0.1172%；teacher S1 residual-only 0.6314 比 S0 0.6073 更差、S2 sensitivity-only 0.5864 不降 CR、B2 complementary 最好；RTX3090 ResWorld 38.4ms→MOVER **42.5ms（+4.1ms，23.5 FPS）**、296.3 GFLOPs（+4.3%）、Orin-X 70.5ms/1518MB/14.2FPS；4090 27.2ms/36.8FPS；
  - **审计/统计**：teacher 是 model-relative proxy 非 object/causal 标签；Fig1 static actors routing 0.131/0.117 vs uniform 0.125，traffic-cohort 增益 broad（static/dynamic/background 全有）非 selective static；fixed-checkpoint 路由替换仅 waypoint 8.2mm/1.6mm，远小于 separately trained B0/B2 36.9–75.7mm → allocation 主要是训练期 routing prior；nuScenes 无 seed variance、collision 小 directional；B2D DS 差 CI 跨 0 非 closed-loop safety gain，作者明说只比 published mean 高 0.18 DS；无 code/6V/CARLA agent/work-zone；方法 watchlist。
- **EponaX**：
  - **EponaX: Recipes for Training and Deploying World-Action Models in the Real World**，arXiv **2611.35081v1**（2026-11-25，Technical Report 31 页/15 图/12 表；cs.CV；paper **CC BY 4.0**；无会议/venue；project page `garlicba.github.io/EponaX`）；Mingxiao Li 等 15 作者；Horizon Robotics + 南邮/LogicOrigin/南开/港科大/上海创智/IP Paris/NUS/南京大学/湖南大学/Anyverse；
  - repo `GarlicBa/EponaX` commit `2918617e5196b3e7f7014a229e3ea9a2b9ad6a5b`（2026-12-05，创建 2026-11-20），1,085,050KB（~1.03GiB）/19 stars/0 forks/485 blobs；**仅静态项目页**（React19.2.6+Vite6.4.1；app 77 files ~0.7MB，public 400 files ~702.5MB 视频/海报/遥测/地图），**无 LICENSE（GitHub null）/无 model/training/eval code/config/checkpoint**；project resources 仅 Paper + Hugging Face Papers，HF API 超时未核；无 weights/hash；
  - 方法：**Qwen3-VL-2B** 28 层共享 backbone（总 **3.1B**，移除 aux heads 后部署保留 **2.4B**）；输入 **3 帧历史 T0~T-2 × 6 相机 + 结构化导航**，部署策略**不吃当前 ego action**（从相机历史推断 motion）；无 LiDAR/radar；NAVSIM 4 帧@2Hz 512×1024 单 RTX4090；**非对称 tokenization**：front DINO-Tok 2048→2×2 shuffle **512 tokens**，**MVTok** 5 路 calibrated surround 10,240→**640 tokens**（16×，semantic strided-conv + detail pixel-unshuffle + calibration/ray embedding + RoPE attention；encoder 67.7M/training 104.4M，frozen）；导航 **9 tokens**（1 waypoint+4 link+1 speed+3 separators）经 frozen Qwen3-VL 2B + offline Qwen3.6 35B teacher 对齐（17.0M/20.7M，step678k，frozen）；每帧 **N=1163**（9 nav+2 boundary+512+640）；训练期 aux heads **visual 562.0M / depth 109.4M / semantic 58.0M**（Depth Anything 3/SAM3 伪标签，horizon 1–20s，部署关闭）；**~35K h**真实驾驶视频，**1024×H20** 联合预训练；规划 **frozen WALT trajectory AE**（NAVSIM 4 latent→8 poses/4s；onboard 10 latent→60 poses/6s）+ **TrajDiT R=5 Euler steps** + **TrajLoop**（28 块读 28 层 backbone latest-frame hidden 并跨 flow steps 更新 block-local condition）；NAVSIM SFT + **Flow-GRPO**（只训 TrajDiT，G=8/R=5，4 nodes×8 GPUs effective batch32 scenes，reward `(5p+2c)/7 exp(-d_demo)`，L=L_RL+0.8L_IL，γ0.6，lr5e-5）；部署 **2 parallel replicas on 2×RTX5090** 维持 **10Hz**；onboard 6 相机 spec front 3840×2160@40fps/side 1920×1536@40fps/rear@30fps/fisheye@40fps，FOV front wide120.3×65.2/narrow30×17/side101.2×80/rear60.2×47/fisheye207×171.6；
  - 结果：NAVSIM v1 **PDMS 91.9 SFT→92.5 GRPO**（NC99.3/DAC98.9/EP85.7/TTC97.6/C100）；v2 navtest **EPDMS 91.1→91.8**（GRPO NC99.3/DAC98.6/DDC99.8/TLC99.9/EP88.0/TTC99.0/LK98.6/HC98.4/EC83.1）；v2 navhard **combined 48.3**（Stage1 98.4/93.6/99.6/100/84.8/98.4/97.8/97.8/72.9；Stage2 85.9/79.6/89.2/98.7/85.7/81.8/50.7/96.4/65.3）；单轨迹/场景；zero-shot nuScenes val 150 **L2 0.85m/col0.05%**；**Bench2Drive 仅开环 transfer L2 1.18m/col1.33%（非闭环 DS/SR）**；真实车上海 4 路线（19.47/19.35/19.63/20.33km）×3 laps≈240km：**64 总干预**（18/16/18/12），~80% 规则相关，**24/570 红绿灯（4.2%）**，导航遵循 ~98%，**12 safety-related（pooled ~5/100km；R1 10.3，R2/R3 3.4，R4 3.3）**；消融：无 ego action 真实车 R1 startup 13.3→91.5%、brake/avoid 3.4→48.0%、干预 63→8（NAVSIM v1 90.7→90.2、navhard 39.1→40.8）；全28层 vs 末层：90.3/40.3/startup89.9/brake76.3/干预9 vs 90.2/39.8/20.4/0.0/干预76；current-frame sup 91.0→91.3 PDMS、44.0→44.5 navhard、干预13→8；long horizon 1s/1-10s/1-20s 导航86/94/96%、红绿灯76.2/85.7/95.2%、干预23/9/5；TrajDiT/TrajLoop/TrajAE 91.1→91.4→91.9 PDMS；3.1B total/2.4B deployed；
  - **仓库/许可/部署审计**：repo 仅静态项目页，无代码/权重/LICENSE；`app/benchmark-data.ts` 数值与论文 Tables 5–8 一致；`app/publication.ts` 15 作者/11 单位仅 Paper+HF paper links；`app/demo-manifest.json` 41 demo drives（city_10 poster-only）；paper Fig S1 map imagery **Gaode Maps** + road geometry **OpenStreetMap ODbL**，repo 无 LICENSE/NOTICE，asset/权重再分发需澄清；HF/权重未核；无法审计推理/checkpoint/training/data consent/privacy；6 相机 onboard rig 非 S7 fixed-rig 6V（FOV/分辨率/标定嵌入不同）、3 帧、无 LiDAR/radar、不用当前 ego action、2×RTX5090 10Hz 未报分阶段延迟/VRAM；Bench2Drive 仅开环；无 CARLA/B2D closed-loop agent/work-zone/S5；工程/方法 watchlist。
- 未证明：MOVER code/weights/B2D adaptation/复现/真实训练成本/6V/S5；EponaX model code/weights/HF/本地延迟/3090/复现/许可/6V/CARLA-B2D/work-zone。**CPU-only；未跑 CARLA/GPU；未下载权重**。
- 详见 `MOVER_NOTE.md`、`EPONAX_NOTE.md`、`experiments/ad_models/README.md` 7fm/7fn。
- 本轮未跑 CARLA/GPU；只读论文 PDF/abs + GitHub repo snapshot + CPU 契约/许可/评测路径审计。

### Round 190（本轮新增：DriveDistill + BridgeSim）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **DriveDistill**（arXiv 2612.21380v1，CMU VLA 蒸馏，GitHub `jehrenstonemann/DriveDistill` commit `a26affaa` 代码/许可/加载/路线/agent 审计）与 **BridgeSim**（arXiv 2604.10856v1，CoRL 2026，MetaDrive/ScenarioNet 非 CARLA 闭环平台 + TTA 方法，GitHub `VAIL-UCLA/BridgeSim` commit `d8495aff` raw/contents/tree 审计）；未重复既有模型。
- **DriveDistill**：
  - **DriveDistill: A Unified Distillation Framework for Real-Time Autonomous Driving with Vision-Language-Action Models**，arXiv **2612.21380v1**（2026-12-14，20 页/12 图/5 表含附录；cs.CV；paper **CC BY 4.0**；无 venue/录用声明，citation unpublished manuscript，project page `drivedistill.github.io`）；Xiangyu Huang, Zhenlin Hua, Qiaoan Shen, Han Zhou, Shounak Sural, Ragunathan Rajkumar（CMU）；
  - repo `https://github.com/jehrenstonemann/DriveDistill` commit `a26affaac88b86008284e67c3a8ccef47ea00b5d`（2026-12-14 “Update README”，创建 2026-09-25），**Apache-2.0**，99,652 KB/581 blobs/2 stars/0 forks；完整 SimLingo student training + on-policy rollout + language distillation + CARLA agent + bundled B2D 评测，以及 OmniDrive nuScenes cache/train/eval；**0 个 checkpoint/权重/数据文件**；README 称数据、bucket metadata、教师 `epoch=013.ckpt`、backbone assets、commentary labels 外供；项目页仅 GitHub 链接，HF API connection reset 未核；
  - 方法：多级离线蒸馏（visual/query/waypoint + language CE/KL）+ **on-policy action correction**（30 条 B2D 路线/10 场景族，TM seeds 1/2 收集学生 rollout，冻结教师重标注；≥0.5m 分歧、速度≥0.1m/s、5%/epoch，只训 driving adaptor lr1e-7、3600 steps、λ=0.2、落差上限0.5%）+ **冻结驾驶策略**训练独立 post-hoc language branch（2 GPU×10 epochs，batch24/GPU，CE+offline KL0.8+on-policy prefix KL1.0）；SimLingo 学生 **EVA-02-Base**（`eva02_base_patch14_448`，timm `pretrained=True`）+ **12 层/512 hidden Llama tiny** driving transformer，vision-only **137.63M** / vision+language **535.22M** vs 教师 **957.20M**；OmniDrive 学生 111.74M/162.67M vs 7,203.88M 教师；
  - 结果（论文报告，未复现；B2D 旧 220，CARLA 0.9.15，A40 延迟）：SimLingo 教师 **87.75 DS / 70.91% SR / commentary 85.35 / 1055.23ms**；DriveDistill V+L **87.08 / 65.91% / 81.42（95.4% 教师）/ 233.05ms（4.5×）**；vision-only **87.08 / 65.91% / 17.48ms（60.4×）**；消融 GT-only 82.02/58.64/77.45 → offline KD 85.35/64.55/79.36 → on-policy KD 87.08/65.91/81.42；OmniDrive nuScenes **开环** L2 0.33→0.34m、collision 0.30→0.31%、ROUGE-L 0.2244→0.2439、Token-F1 0.3664→0.3911、BLEU-4 0.0601→0.0796，A40 延迟 4760.55→590.88ms（8.1×）/vision-only 385.85ms（12.3×），无 OmniDrive CARLA agent；
  - **审计/限制**：repo 无任何权重/checkpoint（HF/权重未核），SimLingo 数据为 **Wayve non-commercial**，bundled Bench2Drive 为 **CC BY-NC-ND 4.0**；SimLingo 学生 agent 继承**单前视 1024×512 FOV110 @[-1.5,0,2.0]**、硬编码 `get_camera_intrinsics(W,H,110)`/外参、底部 30% crop、无 6V/LiDAR/radar；默认 `bench2drive_split` 220 XML 与 `bench2drive220.xml` 完全一致（旧 220，非 0.0.4）；论文附录称严格加载，但 agent `load_state_dict(sd, strict=False)` 仅打印 missing/unexpected，`train_distill._load_initial_weights` 也 strict=False，仅完全无交集才报错；论文复现 SimLingo 教师 87.75/70.91 高于此前公开 SimLingo 数字（85.07/67.27、85.94/66.82、86.06/68.52），无 checkpoint 无法核验；仅 A40 延迟，无 3090/VRAM；无 work-zone/S5；方法/效率 watchlist，非 S7 可部署。
- **BridgeSim**：
  - **BridgeSim: Unveiling the OL-CL Gap in End-to-End Autonomous Driving**，arXiv **2604.10856v1**（2026-04-12，26 页；cs.RO；**CoRL 2026 accepted**；paper **CC BY-NC-SA 4.0**；UCLA/UCSD/Qualcomm 16 作者；project page `vail-ucla.github.io/BridgeSim`）；
  - repo `VAIL-UCLA/BridgeSim` commit `d8495aff826080d4343d4d7b33e41cd6ce27f24f`（2026-11-21 “update README”，创建 2026-02-03），GitHub size 69,193 KB，**2,440 blobs / 107.4 MB tree bytes**，58 stars/2 forks；**GitHub license null/无根 LICENSE**（README 称 Apache-2.0，`setup.py` classifier 称 MIT；nested `metadrive/LICENSE.txt` Apache-2.0；nested `bridgesim/modelzoo/bench2drive/LICENSE` **CC BY-NC-ND 4.0**；Alpamayo 外部 submodule）；HF `sethzhao506ucla/BridgeSim` 链接但 API 超时未核/未下载；
  - 平台：**MetaDrive + ScenarioNet**（非 CARLA），10Hz `sim_dt=0.1s`，open/closed-loop，Pure Pursuit/PID，`--replan-rate`（论文 NavHard 表 rr5/2Hz、8s，长时域 4/8/12/16s）；converter 支持 OpenScene/NavSIM、Bench2Drive、nuScenes、Waymo；**NavHard 421 / WOMD 400 / nuScenes 143** 场景；CLI/EnvironmentManager traffic modes 仅 `no_traffic/log_replay/IDM`，adversarial 为 vendored **ADV-BMT** 离线场景扰动脚本，无 runtime adversarial traffic mode；BaseAdapter 默认 6 相机 1600×900 FOV70/110 + third-person 900×900（adapters 改 3/4/8 cam），但 EnvironmentManager 仅建单一 `RGBCamera 900,900`、capture 只 setFov 不设 width/height，靠 adapter crop/resize；可选 runtime `ray_lidar`（2D 720/50m）与 `point_cloud_lidar`（200×64/90°），**无 radar**；渲染非 CARLA/S7 fixed-rig；
  - 方法/结果：OL-CL gap 分解为 observational domain shift + objective mismatch（OL 策略有偏 Q 估计器）；TTA = flow-matching observational calibrator + **truncated Q-value** `Qhat=R_k+γ^k E[V(s_t+k)]−γ^H E[V(s_t+H)]` + **adaptive replan**（保留旧计划余段除非新候选 Q 更高）；论文 NavHard Table4：Human 91.14/91.96、UniAD 31.00/57.55、VAD 26.25/57.60、DiffusionDrive 43.29/69.70、DDv2 29.81/62.01、RAP 52.08/72.41、LEAD 26.34/54.02、TransFuser 41.46/68.17、LTF 50.10/69.29、DrivoR 42.79/66.54、OpenPilot 64.75/79.50、Alpamayo-R1 37.78/64.69；TTA **DD 67.84/79.77(+24.55)、DDv2 61.46/76.86(+31.65)、RAP 80.92/91.68(+28.84)**；Reactive Table2 IDM TTA +17.4/+22.0/+19.1 DS（RAP 79.07/90.92），Safety-Critical +16.3/+19.5/+14.1 DS（RAP 65.94/82.01）；README leaderboard LEAD 为 55.61/71.49 且不列 TTA，与论文表不一致；
  - **审计/限制**：`docs/TTA_module.md` 仅 74B 占位、README 未勾选 TTA/adversarial；代码存在 `TTAScorer`（`--trajectory-scorer tta`；plan continuity 重打分 + 未来 agent 线性外推碰撞/TTC + 折扣 EPDMS-like 分数 `((COL×DAC×DDC×TLC)×(5EP+2LK+2HC+2EC))/11`，gamma0.99），**并非论文 Eq.6 的字面 truncated Q 学习器**；BEV flow-matching calibrator 代码存在（`--enable-bev-calibrator`，UniAD/VAD 256ch/200×200；DiffusionDrive/V2/Transfuser 512ch/8×8；需外部 checkpoint），但 docs/evaluation README 仍写 flow matching not implemented yet（过时）；`unified_evaluator` traffic choices 仅 no_traffic/log_replay/IDM；许可冲突（无根 LICENSE/README Apache vs setup MIT/nested B2D CC BY-NC-ND/paper CC BY-NC-SA）；顶层仅 1 个单测 `test_ego_progress_normalization.py`；依赖重（mdsn Python3.9/torch2.7.1+cu118/numpy2.0.2/cupy/nuplan_devkit/Panda3D headless OpenGL；b2d Python3.8/torch2.4.1+cu118；GPU+外部数据+HF 权重）；无本地 GPU/MetaDrive/CARLA 运行；无 work-zone/S5；环境/方法 watchlist，非 CARLA/S7 替代。
- 未证明：DriveDistill 权重/HF/复现/真实训练成本/3090 延迟/严格加载兼容/对公开 SimLingo 的提升；BridgeSim 本地安装/渲染/权重/复现/TTA 等价性/许可/对 S7/S5 可迁移性。**CPU-only；未跑 CARLA/GPU；未下载权重**。
- 详见 `DRIVEDISTILL_NOTE.md`、`BRIDGESIM_NOTE.md`、`experiments/ad_models/README.md` 7fo/7fp。
- 本轮未跑 CARLA/GPU；只读论文 PDF/abs + GitHub repo snapshot + CPU 契约/许可/评测路径审计。

### Round 191（本轮新增：Reins + KKT-Driving）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **Reins**（arXiv 2612.22840v1，agentic frontier-agent CARLA/B2D/F2D harness，GitHub `valeoai/Reins` commit `1b7b58b` 代码/脚本/patch/route/许可审计）与 **KKT-Driving**（arXiv 2612.22782v1，NAVSIM v1 训练期安全监督+near-optimal 专家选择，GitHub `lechenh/KKT-Driving` commit `47369611` 代码/缓存接口/缺失权重/许可审计）；未重复既有资料。
- **Reins**：
  - **Reins: Agentic Autonomous Driving**，arXiv **2612.22840v1**（2026-12-14T18:15:58Z，26 页；cs.RO；paper **CC BY 4.0**；无 venue/录用声明，README citation 注 to appear；valeo.ai Paris + APTIKAL/LIG/Université Grenoble Alpes；project page `valeoai.github.io/Reins`）；
  - repo `https://github.com/valeoai/Reins` commit `1b7b58b36710f4139051a3e5cb48513fa1d93753`（2026-12-14 “Figure 2 updated...”，创建 2026-12-11），**MIT**，GitHub size 105,461KB、523 blobs/13.9MB tree、1 star/0 forks；完整 harness：CARLA probe daemon（每 tick 暂停等 agent）、MCP server `carla`（`probe/read/write_script/run_script`）、代码沙箱、3 个 adapter（Claude Code/Codex/Antigravity `agy`）、Depth Pro 2+SAM 3 感知服务、LEAD/TFv6 BEV 工具服务、prompts、setup 脚本、11 pytest 文件、vendored Fail2Drive（MIT；200 route XML/leaderboard/scenario_runner/maps；speed-limit .npy 除外）；**无权重/CARLA binary/B2D 副本**，需外部已登录 agent CLI/API key + 外网；未下载/未运行；
  - 方法：CARLA 0.9.15 同步 20Hz 但每 tick 暂停；agent 通过 `percept` 取 ego（speed/IMU/GNSS）+稀疏 route+相机图，`apply_plan` 发 ego-frame waypoints+target_speed+burst ticks+强制 `why` 理由，PID 跟踪；`clearance` 用 agent 自估障碍点算车体/swept path 间距；三份文档解释车体/控制器（front 2.44m/rear2.45m/half-width0.92m，CAM_FRONT x=-1.5m 约保险杠后3.9m，lookahead lag~0.2m，waypoints 2–3m 间隔超 burst 10m）；控制说明比感知更关键（Sol dev10 harness-only 59.3→full guide CAM 79.8 / GT 55.0→99.7；3行 waypoint 控制 79.0/92.7）；感知档 `cam/depseg(Depth Pro2+SAM3)/bev(TFv6视觉only boxes/BEV，丢弃其规划，LiDAR/radar dummy 0)/gt(特权参考)`；默认相机 4 路（front 1024×512 FOV110 @(-1.5,0,2.0)、FL/FR 800×450 FOV90 yaw±60 @(0.5,∓0.5,1.7)、back 800×450 FOV110 @(-1.5,0,1.7)），`TFV6_CAMERAS=1` 时 6 个 384×384 FOV60 环视替换 FL/FR 共 **8 相机**（paper Table1），默认 percept 子集 4 路；无 LiDAR/radar；
  - 结果（论文报告，未复现）：B2D 220：Reins+Gemini 4 Neon **94.52 DS/83.18% SR**、GPT-6.2 Sol **87.10/69.55**、Claude Opus 5.5 **82.94/56.36**；best VLA MCL-VLA 92.59/80.76、TFv6 cam-only 91.60；F2D（100 对/200 routes，Town13）：Gemini in-dist HM 88.2→gen **89.4（+1.4%）** 唯一 sensor 方法不降并 SOTA，Opus 76.5→73.3（−4.2%）、Sol 79.2→72.3（−8.8%）、BridgeDrive LiDAR 93.3→78.3（−16.0%）、TFv6 91.7→74.8（−18.4%）、MCL-VLA 84.7→72.3（−14.6%）、特权 PDM-Lite 96.3→94.6（−1.7%）；dev10 感知/文档消融与 blind/sighted Gemini（B2D 87.8→94.5；F2D gen HM 76.7→86.9）；sway 35–48cm vs scripted22；成本 dev10 **2–20M tokens/route、7–41s/decision、BEV 5.7–19.5min/route、96.5–98.2% tokens 重复缓存**，off-board 云；
  - **审计/硬伤**：① **B2D route set 实际是旧 220**——setup 钉 B2D commit `7ec25d1c`（"Release Bench2Drive 0.0.4"）却 split `bench2drive220.xml`；该 commit XML 与旧 220 220/220 id-town 一致、与 `bench2drive_0.0.4_val.xml` 只 2/220 重叠 → Reins B2D 表是旧 220，不可与 0.0.4 表混比；② F2D 需单独 12.8GB 定制 CARLA build（30 novel assets；stock 0.9.15 静默替换 blueprint），held-out，无 tick cap/慢速罚 DS/outside-lane 不计 SR/route point≤200m；vendored 200 XML MIT 但无 simulator；③ 外部 vendor agent CLI/API 依赖云、图像/遥测外发、模型版本漂移、不可离线复现/实时/onboard；④ Depth Pro2 weights research-only、SAM3 gated HF token、LEAD/TFv6 checkpoint 外部条款、B2D CC BY-NC-ND 不重分发；⑤ `benchmark/FAIL2DRIVE.md` 与 `prompts/driving_loop.md` 引用不存在的 `scripts/run_eval.sh`/`docs/HANDOFF.md`/`docs/OPERATOR_GUIDE.md`；⑥ 无本地 CARLA/GPU/API/权重运行，未实测。
  - S7/S5：非 S7 部署/非 CARLA 替代（无 ModelInput/controller 兼容、8 cam FOV110/90/60 无 LiDAR/radar、云 agent 分钟级）；只进 agentic 上界/失败分析/长尾标注 + F2D 泛化评测协议 watchlist，不改 S7 6V 顺序；无 S5/work-zone 教师能力，F2D construction 是 held-out Town13 泛化场景非 S5。
- **KKT-Driving**：
  - **KKT-Inspired Learning for Balancing Safety and Progress in Driving Planners**，arXiv **2612.22782v1**（2026-12-14T17:47:32Z，40 页；cs.RO；paper **arXiv nonexclusive-distrib 1.0**；无 venue）；Lechen Hu, Zhengxian Chen, Maolin Wang, Zhirong Liang, Mingxuan Zhang, Jun Li；北航杭州国际创新研究院/清华车辆学院/港城大；
  - repo `https://github.com/lechenh/KKT-Driving` commit `47369611b6b5e06019e5c92743d011c813117cf9`（2026-12-15 “Update README.md”，创建 2026-12-14），834KB/24 blobs/2 stars/0 forks，**GitHub license null/无 LICENSE**；仅发 `kkt/{attention,cache,costs,covariance,fused_ttc,planner,projected_ttc,supervision}.py`、train.py、smoke.py、CACHE.md、SHA256SUMS、assets/results；**无 weights/ 目录/.pt 文件**（README/SHA 列 `weights/{anchor,stage1,full,covariance}.pt` 及 hash 但无链接/release/HF；smoke/load_planner strict=True 开箱不可跑）；无 raw images/visual encoder/DriveSTA expert bank/NAVSIM evaluator；
  - 方法：训练期非对称学习；**显式可微安全监督 DAC/NC/TTC**（KKT 启发边界敏感/远场梯度衰减/有界约束激活；8 poses 插值 41 点 ego-frame；道路 SDF softplus、SAT collision gap×责任权重 sigmoid((ahead+0.75)/0.5)、制动/投影 TTC `stopping=0.5*closing+closing^2/8`、softmax worst τ0.1 聚合）；**near-optimal 专家选择**（PDMS≥99/100、距最高≤0.25pp、raw mean L1 最小、平局保 nominal best、无则 human fallback；Stage II 98,795 替换/2,133 保留 human）；无额外推理参数/开销、无 KKT solver/独立 progress loss；模型 NAVSIM v1 Drive-JEPA planner：2 帧前视 256×512→冻结 ViT-L 128 tokens + ego status8→3 enc/3 dec（256 hidden/8 heads/8 queries；sigmoid-L1 attention；末层冻结二阶协方差），8×3@0.5s=4s；**310.12M 总参数/5.83M 可训（1.88%）**；代码推理只吃缓存 `img_feat[B,128,256]+status_feature[B,8]`；
  - 结果（论文/结果 JSON，未复现）：NAVSIM v1 NavTest 12,146 scenes **PDMS 92.2628**（NC98.4275/DAC98.6168/TTC94.7225/EP89.1174/Comfort99.9259/DDC96.9908，zeros347、below50 370、below80 844、recovered109、new_zero62）；Stage I epoch2 91.3940、anchor 90.4278；单 RTX3090 24GB FP32 batch32 seed20261202；train JSON epoch1-3 IL 0.3387→0.3157→0.3049、total 0.6111→0.5708→0.5506、peak VRAM ~3.33GB、时间 507/623/577s（缓存 planner 训练）；消融 human no/full safety 89.95→91.26（+1.31pp），near-opt no/full safety 88.48→92.26（+3.78pp），正交互 **+2.47pp CI[1.76,3.24]**，98.75% 来自 zero-score transitions；near-opt δ0.25 92.2628 vs strict 92.0517/random 90.7335/highest 92.1650（对 highest 差 0.0978 CI[-0.0844,0.2915] 不显著）；softplus 92.26 vs hinge 91.94/squared 91.40；softmax worst 92.2628 vs LogSumExp 91.4066；LTF 跨架构 3-camera 84.15→88.21（2 epochs/stage，配置与主表不同）；
  - **审计/限制**：无权重/无 LICENSE、planner-only 代码、外部 Drive-JEPA/DriveSTA/physical cache（CACHE.md 要求 visual shards 每512行、physical index/NPZ `tracks[41,N,5+]`/polygon WKB/map SDF、experts.npz[98795,8,3]）；train.py 硬断言 100,928/98,795 无子集；README 明说 archived NavTest 含 exploratory comparisons 非新 held-out；无 CARLA/B2D/F2D/HUGSIM、无 6V/fixed-rig/LiDAR/radar/work-zone/S5；未本地 GPU/权重/数据运行。
  - S7/S5：方法 watchlist（训练期可微安全代价 + near-optimal 目标选择，无推理开销；缓存 planner 3.3GB 显示 3090 级可行但非端到端视觉训练），非可部署/无权重/无许可；可启发 S7/S5 微调但需新物理缓存与验证；无 S5/work-zone 证据，不改 S5 教师线。
- 未证明：Reins 本地 setup/API/模型行为/B2D-F2D 复现/F2D 定制 CARLA 获取/隔离安全性/S7-S5 迁移；KKT 权重存在性/许可/92.2628 复现/全栈视觉训练成本/6V-CARLA-S5 迁移。**CPU-only；未跑 CARLA/GPU/API；未下载权重**。
- 详见 `REINS_NOTE.md`、`KKT_DRIVING_NOTE.md`、`experiments/ad_models/README.md` 7fq/7fr。
- 本轮未跑 CARLA/GPU；只读论文 PDF/abs + GitHub repo snapshot + CPU 契约/许可/评测路径审计。

### Round 192（本轮新增：Coarse-to-Refine + GaLaDrive）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **Coarse-to-Refine（C2R）**（arXiv 2612.04922v1，NeurIPS 2026 Poster，Qwen3-VL-4B 单次自回归粗轨迹→显式推理→精轨迹，GitHub `Mashiroln/Coarse2Refine` commit `a5796bf` 代码/许可/契约审计）与 **GaLaDrive**（arXiv 2612.22137v1，语义高斯隐空间高效 WAM，GitHub `SYangKay/GaLaDrive` commit `fade8450` 代码/许可/checkpoint契约审计）；未重复既有资料。
- **Coarse-to-Refine（C2R）**：
  - **Coarse-to-Refine: Trajectory Self-Refinement in Single Autoregressive Pass for Driving VLA**，arXiv **2612.04922v1**（2026-12-03，36 页；cs.CV；paper **arXiv nonexclusive-distrib 1.0**；**NeurIPS 2026 Poster**，40th NeurIPS）；Canyu Chen* 等 12 位作者，北航/清华 AIR/中国人民大学/DiDi/中国传媒大学/北航杭州创新研究院；
  - repo `https://github.com/Mashiroln/Coarse2Refine` commit `a5796bf1e1629805c372b57d9165185acb505967`（2026-12-05 “Trim Ray scorer and training notes”），**Apache-2.0**（root + nested navsim_eval/EasyR1），405 blobs / 235,159 tree bytes；**repo 无权重/训练数据**；README 指向 HF `MashiroLn/Coarse2Refine` 的 navtrain/SimScale RL checkpoints 与 coarse-to-refined annotations（Model Zoo 标 103,259 / 204,393 examples），HF API 超时**未核/未下载**；
  - 方法：**单次自回归 pass** 生成 `coarse_trajectory` τc → 显式 refinement reasoning（12 类 critical_objects + meta_behaviour + ~100 词 explanation）→ `future_trajectory` τf；推理只解析最终 τf，无外部 planner/多轮 loop；训练 GSRS（Qwen3-VL-235B 基于 human GT 标 prefix reasoning → I1 warmup SFT → warmup 策略采样候选、NAVSIM scorer 选 refined 目标 τf、Qwen3-VL-235B 标 refinement reasoning → I2 C2R SFT）→ RLVR/SWSAPO（reward=最终 τf NAVSIM PDMS，GRPO + SAPO-style soft gating + segment weights coarse0.25/reasoning0.70/future1.60；ADAS 仅筛场景）；refined target 平均 PDMS 96.41 vs human GT 94.10；
  - 模型/输入/输出：Qwen3-VL-4B，**单前视 `cam_f0=[3]`** + command + 最近 4 个 ego_status 位姿（1.5 s @2Hz，含当前）；输出 8×3 `(x,y,heading)` @2Hz（4 s）；navtrain variant 用 navtrain_stats mean/std 反归一化、simscale raw；解析失败/服务器异常时 **constant-velocity fallback**；全参 BF16 SFT 每阶段 3 epochs/effective batch 32/lr4e-5，RL batch512/G=8/lr1e-6/8 GPU；训练 1×8×H100（SFT ~62 H100-h、RLVR ~144 H100-h）；H20 vLLM 0.26.0 BF16 batch1 greedy max768 输出 **1.98 s/scene**（Prefix 1.50 s），非 20Hz/onboard；
  - 结果（论文报告，未复现）：NAVSIM v1 NavTest **PDMS 92.1**（NC98.8/DAC97.9/EP89.0/TTC95.4/C100.0；Prefix baseline 86.5）；NAVSIM v2 NavTest **EPDMS 87.2（† 90.4）**（NC98.9/DAC97.9/DDC99.0/TLC99.9/EP91.1/TTC98.3/LK96.4/C98.3/EC83.2）；NavHard **49.6 EPDMS**（SimScale+scorer；S1 84.5/S2 58.8），非 scorer navtrain **34.0**、+SimScale **42.8**；跨 backbone SFT Prefix→C2R：Qwen3-VL-4B 87.24→88.28、Qwen3-VL-8B 86.19→87.51、InternVL3.5-8B 85.04→87.70；
  - **审计/限制**：① **docs/quick_start.md、docs/deploy.md 等仍写 Curious-VLA/Qwen2.5-VL-3B、下载 `MashiroLn/Curious-VLA`**；`scripts/run_eval.sh` 仍用 `AGENT_NAME=navsim_qwen_norm_cot_baseline_agent`/`TEMPLATE=qwen2_vl`；`scripts/run_rl_train.sh` symlink 指向 `configs/curious_vla/train_rl.sh`；C2R 实际入口 `run_c2r_pdm_score_evaluation.sh` + `agent=coarse2refine` 与 `configs/c2r/train_rl.sh`；数据/训练路径大量 `/path/to` 占位；② **无权重在 repo**，HF API 超时未核；Qwen3-VL-4B/LLaMA-Factory/vLLM/NAVSIM 上游条款独立；③ 单前视、NAVSIM v1/v2 only、无 CARLA/Bench2Drive/Fail2Drive agent、无 6V/LiDAR/radar/work-zone/S5；Agent 依赖 `CuriousVLAClient` HTTP server；④ 未本地跑 CARLA/GPU/vLLM/权重，未实测；
  - S7/S5：仅 **方法/架构 watchlist**（单次粗→推理→精轨迹、scorer 合成 refined target、segment-weighted RLVR）；非 S7 可部署、不替代 AlignDrive/SparseDriveV2/HiP-AD 6V 顺序或 SafeDriveVLA fallback；无 S5 教师能力。
- **GaLaDrive**：
  - **GaLaDrive: An Efficient World-Action Model in Semantic Gaussian Latent Space**，arXiv **2612.22137v1**（2026-12-14，16 页/6 图含补充材料；cs.CV；paper **arXiv nonexclusive-distrib 1.0**；无 venue/录用声明）；Sibing Yang*（通讯）等 6 位作者，东京大学/西安交通大学/引望智能/北京大学；
  - repo `https://github.com/SYangKay/GaLaDrive` commit `fade845082055d7b3b595e40aa06db82a3367caf`（2026-12-12 “GaLaDrive implementation”），157 blobs / 75,700 tree bytes，**无 root LICENSE**（README “Anonymous review implementation”）；`THIRD_PARTY_NOTICES.md` 记 Gaussian aggregation 源自 GUSD commit `0a5ab9e...`，保留 Inria/GRAPHDECO notices 引用 upstream `LICENSE.md` 的 **non-commercial research/evaluation use**（上游 license 文件未包含，repo 未主张替代许可）；**checkpoints “coming soon” 无权重**（期望 perception/gaussian_ae/world_action/gaussian_stats/wam_stats.pt；repo 无 .pt/.pth/.ckpt）；无 HF 链接，未下载/未核；
  - 方法/架构：Gaussian Perception（ResNet-50–FPN，OPUS 初始化）融合当前帧 **8 相机 320×608 + 标定** → 800 seed queries / **28,800 semantic Gaussians**，每个 21 属性（position3/scale3/quat4/opacity1/10 类概率）；GaussianAE 确定性 **512×32** latent（共享 slot embeddings）；WorldDiT/ActionDiT 各 **12 层、hidden768、12 heads**，**单向 MoT**（future world 读 current/future，action 读全部），独立 flow matching 时间/噪声；默认推理 **W1/A2**（一次 world 速度评估缓存 K/V + 两次 action Euler 更新）；无 PDMS RL/learned scorer；
  - 输入/输出：**当前帧 8 相机**（cam_f0/l0/l1/l2/r0/r1/r2/b0）+ 标定；**42 维 causal ego state**（21 物理值+21 validity bits，含 backward-difference velocity/accel/yaw rate + 4 requested past slots；raw reader 用 4 ego statuses，−2s slot masked）+ navigation command；**无 LiDAR/radar；无视觉历史**（`history_frames: 0`）；输出 8×3 `(x,y,heading)` @0.5s（4 s）；
  - 训练/数据：4 阶段 **8× NVIDIA B200**（Gaussian Perception 12 epochs/global batch64/576,025 train frames/108,012 updates FP32；GaussianAE 20 epochs/batch32 BF16；WorldDiT from scratch 100 epochs/batch64；joint 85,109 official navtrain anchors 100 epochs/batch192；perception/AE 冻结）；OpenScene trainval 2 Hz 对齐 NuPlan-Occ r400，576,025 train(1,046 logs)/27,115 val(61 logs) aligned frames，10 occupied classes + empty + ignore，grid 200×200×16/0.5m；
  - 结果（论文报告，未复现）：NAVSIM v2 Navtest（12,146 real，single-stage non-reactive）**EPDMS 90.0**（NC98.3/DAC98.1/DDC99.8/TLC99.9/EP87.7/TTC97.9/LK98.5/HC98.2/EC81.4）；Navhard（450 real+5,462 synthetic，two-stage reactive）**combined EPDMS 36.7**（Table 1 显示在 S1 行；S1 NC97.6/DAC92.4/EP84.1/TTC96.0/HC97.8/EC74.7；S2 NC81.4/DAC76.4/DDC89.2/EP84.9/TTC79.1/LK52.1/HC96.4/EC59.9）；**421M online 参数、140 ms、1.95 GB peak（单 A100 batch1，image-to-trajectory）**；未来语义 occupancy validation mIoU **12.55/11.58/10.59/9.37%**（1/2/3/4s）vs occupancy baseline 10.26/8.23/6.56/5.29%；消融无 world loss 33.2/88.3（Navhard/Navtest）、无 scene repr 17.8/68.3；W1/A2 36.7/90.0@140ms vs W2/A2 36.8/90.2@189ms；
  - **代码级/审计**：① `GaLaDriveAgent` 请求全部 8 相机 `[3]`、`lidar_pc=False`、`requires_scene=False`、8×0.5s、`TokenAwareSceneLoader` 附 `galadrive_sample_key`；`lidar2img→projection_matrices`、`command→navigation_command`；输出 finite 8×3；② `preprocess_cameras` 强制显式 `coordinate_frame`/`undistort`/`native_hw` 与 `output_hw=(320,608)`，含 undistort、864×1600 resize/crop bottom 0.02、RGB norm、投影同步缩放；③ `wam_contract.validate_wam_checkpoint` 要求显式 stage + `model_config.wam` metadata（含 `history_frames=0`/42 维 ego/8 horizon/12L/768/12h 等），world-only 校验完成 100 epochs/schedule/cursor/EMA；tests 覆盖 metadata/shape mismatch；OPUS init `weights_only=True` strict identity mapping `img_backbone`/`img_neck`；④ 环境 Python3.10/torch2.8.0+cu129、**MMCV 2.1.0 编译算子（非 mmcv-lite）**、C++/CUDA 编译器 + GLM headers 编译 native aggregation，8 GPU torchrun；⑤ **无 root LICENSE** + GUSD 非商用 notice；**无权重/HF 未核**；⑥ NAVSIM v2 only，无 CARLA/Bench2Drive/Fail2Drive agent，8 相机 320×608 当前帧非 S7 fixed-rig 6V，无 work-zone/S5；未本地跑 CARLA/GPU/训练/推理，未实测；
  - S7/S5：仅 **world-action/表征 watchlist**（语义高斯 latent 世界目标、GaussianAE 压缩、单向 MoT W1/A2 特征复用、42 维 causal ego validity mask 设计）；无权重/无根 license/GUSD 非商用、NAVSIM v2 only、8 相机非 fixed-rig、torch2.8+MMCV 编译算子+8×B200，非 S7 可部署，不改 S7 6V 顺序或 S5 教师线。
- 未证明：C2R HF checkpoints/annotations 存在性与许可、本地 vLLM/agent 联调、任何分数/延迟/训练成本复现/3090 测量、S7/S5 迁移；GaLaDrive 权重发布/许可、本地环境/MMCV/CUDA 编译、任何 EPDMS/mIoU/140ms/1.95GB 复现/3090 测量/occ_baseline 可运行性、S7/S5 迁移。**CPU-only；未跑 CARLA/GPU/vLLM；未下载权重**。
- 详见 `C2R_NOTE.md`、`GALADRIVE_NOTE.md`、`experiments/ad_models/README.md` 7fs/7ft。
- 本轮未跑 CARLA/GPU；只读论文 PDF/abs + GitHub repo snapshot + CPU 契约/许可/评测路径审计。

### Round 193（本轮新增：DriveRSI + JoLI）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **DriveRSI**（arXiv 2612.22613v1，WAM 三角色 MoT 递归自提升，GitHub `DriveRSI/DriveRSI` commit `833b899` 代码/许可/配置/评测脚本审计）与 **JoLI**（arXiv 2612.17126v2，360° LiDAR 监督的双流 RGB+LiDAR 驾驶世界模型，GitHub `stephecw/JoLI` commit `55efd407` 代码/许可/权重访问审计）；未重复既有模型。
- **DriveRSI**：
  - **DriveRSI: Recursive Self-Improvement of World Action Models for End-to-end Autonomous Driving**，arXiv **2612.22613v1**（2026-12-14，18 页；cs.CV；paper **CC BY-NC-ND 4.0**；无 venue/录用，project page `driversi.github.io`）；Zhenjie Yang* 等 6 作者，复旦大学/香港大学/中科大；
  - repo `DriveRSI/DriveRSI` commit `833b8999869dc121a0a4b07f77d4ec247c908961`（2026-11-28 Initial commit），**Apache-2.0**，140 files；含 NAVSIM 子集（独立 `navsim/LICENSE`）、HUGSIM adapter/server/run 脚本、`src/configs/navsim_cfg.py`、eval/grpo/train 源码；**repo 无权重**；README 指向 HF `DriveRSI/DriveRSI`（`driversi_scale_navtest/navhard/hugsim.pt`、`video_init/`）及外部 Wan2.2-TI2V-5B-Diffusers、DINOv2 ViT-S/14，HF/权重未核/未下载；
  - 方法：单个 **9.9B MoT** 统一三角色（policy 1.76B / simulator 7.18B 从 NAVSIM 微调 Wan2.2-TI2V-5B 初始化 / evaluator 0.82B / 共享编码器 0.14B；30 blocks、joint attention 24×128）；policy 提轨迹、simulator 想象前视 VAE latents、evaluator 预测 6 项 NAVSIM 子分（NC/DAC/TTC/EP/DDC/C）；**Failure Mining + Joint Post-Training**：探测失败集后用 clipped Flow-GRPO 优化 policy（evaluator 同意才保留正 advantage/anchor/consensus），同批候选+想象未来训练 evaluator，simulator 固定；逐轮重挖失败集并提高 η 0.3→0.5→0.7；DriveRSI-Scale 加 SimScale 合成场景；
  - 输入/输出/训练/成本：front-view camera（**256×448**, history_num_frames=4）+ ego state（speed/accel/past 4 poses）+ 4 类 command；输出 **8×3 `(Δx,Δy,Δψ)` @2Hz（4s）**；simulator 用 future_image_indices [1,3,5,7] 四帧；flow matching 10 action +5 video Euler steps；预训练 global batch 128、stage1 16k steps（85/10/5）→90.08 PDMS、stage2 2k steps（25/15/60）→90.28 PDMS；policy LoRA rank16/α32（31.5M params）lr5e-5、evaluator lr5e-6–1e-5、N=8/K=4；**8 GPUs × 80GB**，预训练 ~32h、每轮后训练 0.5–1 天；**A100 BF16 batch1 单轨迹 0.65 s/plan（不生成视频）、best-of-8 1.9 s/plan**；
  - 结果（论文/README，未复现）：NAVSIM navtest v1 **92.0 单轨迹 / 92.1 best-of-8**（DriveRSI-Scale **92.1/92.2**；子分 NC98.6/DAC99.2/TTC96.1/C100.0/EP86.1）；v2 navtest EPDMS **91.7 / 91.8**；navhard two-stage **36.4 / 40.1**；HUGSIM prechallenge345 zero-shot closed-loop HD **38.8 / 45.1**（`before_fixes`、GT nav command、非 CARLA 3DGS）；round0 90.3→joint1 91.7→joint2 92.0→SimScale 92.1；
  - **审计**：① 论文 CC BY-NC-ND 4.0 vs repo Apache-2.0；HF 权重与 Wan2.2/DINOv2/NAVSIM/HUGSIM 条款独立，未下载/未核；② `run_planning_eval.sh` 默认 `NUM_CANDIDATES="1 8"`、`NPROC_PER_NODE=8`，需 checkpoint+OPENSCENE_DATA_ROOT+navtest data+metric cache；③ `hugsim/run_hugsim.sh` 默认 8 GPU（0..7）×2 slots=16 pickle-socket server，`docs/hugsim.md` 写 ~25GB/server；`hugsim/wire.py` 把 `cam_f0/b0/l0/r0` 映到 HUGSIM CAM_FRONT/BACK/FRONT_LEFT/FRONT_RIGHT；④ `latency.py` 默认 raw `--hw 1080 1920`；⑤ `environment.yml` Python3.10/diffusers0.36.0/transformers4.55.2/accelerate1.12.0/timm1.0.15/nuplan-devkit v1.2（README 另装 torch2.9.0+cu126）；⑥ 无 CARLA/B2D/F2D agent、无6V/LiDAR/radar/work-zone/S5，未本地运行/未实测；
  - S7/S5：**方法 watchlist**（policy/simulator/evaluator 同模型 MoT、failure-set RSI、evaluator-aware Flow-GRPO、单轨迹不生成视频）；9.9B/0.65s A100/8×80GB 非 S7 可部署，不改 6V 顺序；无 S5 教师能力。
- **JoLI**：
  - **JoLI: Boosting Driving World Models with LiDAR Supervision**，arXiv **2612.17126v2**（v1 2026-12-10，v2 2026-12-14；30 页；cs.CV；paper **CC BY 4.0**；无 venue/录用）；Stéphane Eilles-Chan Way* 等 5 作者，Valeo.ai/École Polytechnique/LIGM-CNRS-Univ Gustave Eiffel-ENPC；
  - repo `stephecw/JoLI` commit `55efd4078a425e089d10edb1ee9f4c6def6f1aaf`（2026-12-14 “Label baseline predictions in the video comparisons”），**Apache-2.0**，337 files；NOTICE 含 LTX-Video-Trainer Apache-2.0、Wan2.1 Apache-2.0、PRoPE/UCPE MIT；**repo 无权重**；README 链接 HF `stephecw/JoLI` 但 `REPRODUCTION.md` 明说目前 **private**、需有 read access 的 HF 账号（revision `6f6a8ea7...`），含 LoRA/dual-branch + 微调 LiDAR VAE（ltx/mv/wan/pai），未下载/未核；
  - 方法：**双流、动作条件 RGB+LiDAR 驾驶世界模型**；在 LTX-Video 2B / Wan2.1-T2V-1.3B 上 LoRA **rank512/α512** 适配，RGB/LiDAR 两流共享冻结 backbone、各用 LoRA，新轨迹条件与跨模态 attention 从零训练；**ray-based cross-modal attention** + **trajectory-aligned AdaLN + raxel conditioning** + **ray-local coordinate system**；独立 LiDAR VAE 从预训练 RGB VAE 初始化微调（方位角 circular padding）；λlid=0.5；intermodal drop 随机关闭 LiDAR→RGB cross-attention 使推理可移除 LiDAR 分支；inference 只需要初始 RGB 图 + 规划轨迹 + caption，**无需观测 LiDAR**；CFG scale 1.5；
  - 输入/输出/训练/成本：trajectory CSV 表头精确 `x_m,y_m,yaw_deg`、**57 poses @12Hz（4.75s）**（x前/y左/yaw正向左、相对首帧）；单前视（LTX/WAN/PAI）或 6 视角（MV：front/left/backleft/back/backright/right）；可选自定义 rig JSON；输出 **57 帧 768×448 @12Hz RGB 视频 + 可选 360° LiDAR range images/latents**（`generate.py` 产 `custom_clip000_generated.mp4` + `custom_clip000_lidar.pt`，MV 每视角视频+共享 LiDAR；`--rgb_only`/`--no_lidar_output`）；训练 8×A100 40GB、effective batch32、bf16+grad checkpointing+ZeRO-1；nuScenes 6,288 train/1,348 val clips；LTX 30k updates（batch2×accum2，warmup1000）；MV 从 LTX30k +10k；WAN 25k@384×224+5k@768×448（batch4）；PAI PhysicalAI 62,880 clips (~81.6h)+NCore 150k+cooldown；LiDAR VAE LTX/WAN 9k、PAI 15k steps；requirements torch2.6.0/diffusers0.33.1/transformers4.52.2/peft0.14.0；**A100 40GB batch1 生成：LTX 43.21s/19.39GiB/3324 TFLOPs（LiDAR-off 21.82s/1609）、MV 217.65s/19.85GiB、WAN 202.25s/17.64GiB；in-memory params 4.36B(LTX)/3.28B(WAN)**；
  - 结果（论文，未复现）：nuScenes single-view short（5,369 clips,25 frames）/long（1,348 clips,57 frames）FID/FVD：**JoLI-LTX 6.2/69.9、8.6/93.1；JoLI-WAN 3.8/59.2、6.2/81.3；JoLI-PAI 6.7/73.5、9.7/111.5**；long-horizon ADE：**JoLI-LTX 1.07m、JoLI-WAN 0.98m、JoLI-PAI 1.28m**（vs VISTA 3.01/GEM 4.91/MAD 5.62/Epona 1.59/Orbis2 1.35）；论文摘要/正文称 FVD 59、mean ADE 降 **43%**（nuScenes）/22%（WOD）、FVD 降 34%、360° LiDAR 相对 RGB-only 提升视频质量 13%/降低轨迹误差 31%；`JoLI-PAI` 零样本 WOD(400)/OpenDV(5k)；
  - **审计**：① `generate.py` 严格校验 CSV 表头/57 finite poses/刚性 4×4 `T_ego_cam`/`T_ego_lidar`；默认 rig `example_rig.json` 或 PAI `physicalai_rig.json`；ffmpeg `scale=768:448`；② 配置 `ltx.yaml` dual_branch_rgb_lidar/raxel_dim128/lidar_loss0.5/cross_attn_identity/30k, batch2×accum2；`wan-low/high` 25k+5k; `mv.yaml` 六视角; `pai-150k/cooldown`；③ 论文脚注称 code/weights upon acceptance 与已公开放代码/private HF 状态不一致；HF private/read access、repo tree 无 `.pt/.pth/.ckpt/.safetensors`；数据集 nuScenes/OpenDV/Waymo/PhysicalAI 各自条款；④ **不是规划/控制策略，无 CARLA/B2D/F2D 闭环**；单前视或 6 视角 nuScenes 风格 768×448/57帧@12Hz，非 S7 fixed-rig 6V 1600×900+LiDAR/radar；未本地运行/未实测；
  - S7/S5：**世界模型/合成数据 watchlist**（LiDAR 训练监督改善 RGB 世界模型、ray-local cross-modal attention、raxel AdaLN、可丢 LiDAR 分支）；生成 43–218s/4.75s clip、17.6–19.9GiB A100/40GB 非实时/非规划器，不改 S7 6V 顺序；无 S5 教师能力。
- 未证明：DriveRSI HF 权重/基础模型可访问性/许可、本地环境/训练/评测/复现、3090 显存/延迟、HUGSIM/S5 迁移；JoLI HF 权重私有权限/许可、本地环境/生成/复现、FID/FVD/ADE/LiDAR 指标/时延/显存、S7/S5 迁移。**CPU-only；未跑 CARLA/GPU/HUGSIM/NAVSIM；未下载权重**。
- 详见 `DRIVERSI_NOTE.md`、`JOLI_NOTE.md`、`experiments/ad_models/README.md` 7fu/7fv。

### Round 194（本轮新增：DriveMoT + RELACS/COCA）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **DriveMoT**（arXiv 2612.12541v1，Uber AV Labs 的 WAM 训练期即插即用视觉专家，无公开代码/权重，论文/项目页审计）与 **RELACS/COCA**（arXiv 2612.10382v1，ACCV 2026，CARLA 反事实驾驶数据集 + 视频奖励/行为评估模型，GitHub `eraycakar/relacs` commit `20a3c0ee` 代码/许可/契约审计）；未重复既有模型。
- **DriveMoT**：
  - **DriveMoT: A Mixture of Transformers with Plug-in Visual Experts for Driving World Action Modeling**，arXiv **2612.12541v1**（2026-12-08，26 页；cs.CV；paper **CC BY 4.0**；无 venue/录用，project page `jiamingliu-jeremy.github.io/DriveMoT`）；Jiaming Liu* 等 8 作者，**Uber AV Labs**；
  - **无公开代码仓库/权重**：arXiv abs、论文、项目页均无 GitHub/Hugging Face/model/checkpoint 链接（项目页仅 arXiv/论文/作者页）；本轮仅论文/项目页审计，无法运行代码；
  - 方法：Heterogeneous MoT video expert 从 **Wan2.2-TI2V-5B DiT** 初始化（30 blocks，token dim3072，FFN14336，24 heads×128），action expert 同 30 blocks 较窄（dim768，FFN3584），共享冻结 causal video VAE（16× spatial/4× temporal；latent 30×52，patch2×2→390 tokens/latent frame）与冻结 umT5（512×4096）；**plug-in visual expert** 在选定 blocks `S=(11,13,15,17,21)` 通过 future-indexed registers 读取未来 video/action states，预测冻结教师输出：DINOv3 patch features（15×26，λvis=1.25，DriveMoT-DINO）或 DVGT-2 metric depth（288×512，λvis=0.75，DriveMoT-Depth）；backbone 从不读取 visual expert，故推理时可省略、无额外输入/延迟；
  - 输入/输出/训练/推理：**5 帧前视相机 480×832 @0.5s** + umT5 instruction + ego speed/history → 8 future frames + **8 waypoints @0.5s（4s）**；无 LiDAR/radar、无环视；训练两阶段 global batch512：Stage1 visual world adaptation **80k steps** (`LFM,v+λvis Lvis`，无 action expert/ego pose)，Stage2 world-action **50k steps** (`Ltotal=LFM,v+λa LFM,a+λvis Lvis`，action expert zero-init projections)，lr video/visual1e-4/action5e-5；推理 3 Euler steps，无 CFG，history K/V 跨步复用；**1×H100 batch1 216ms/46.0 TFLOPs per decision**（recomputed 302ms/82.3 TFLOPs；1.4× latency/1.8× FLOP 降低）；
  - 结果（论文，未复现）：NAVSIM navtest v1 PDMS **Base91.5/Depth92.2/DINO92.1**；v2 EPDMS **90.9/91.3/91.4**；NavHard two-stage EPDMS **39.9/40.5/41.0**（DINO 41.0 比最强对比 WAM 高 7.6% rel；+1,000h PAI 无轨迹视频→**43.9**，+7.1% rel；Base 1000h 42.4）；HUGSIM zero-shot closed-loop HD **48.3/49.3/50.2**；nuScenes zero-shot open-loop L2 0.90m/碰撞0.04%（DINO）；low light/over-exposure/noise/fog 鲁棒性改善；
  - **审计/限制**：① paper/project-page only，无 code/weights，基础 Wan2.2-TI2V-5B/DINOv3/DVGT-2/umT5 许可未核；② 单前视 480×832、无 fixed-rig 6V/LiDAR/radar；③ 仅 NAVSIM v1/v2 + HUGSIM（非 CARLA 3DGS 闭环）+ nuScenes open-loop，无 CARLA/B2D/F2D agent/controller/work-zone/S5；④ 216ms H100/decision 非 20Hz、训练 80k+50k steps batch512、无 3090 实测；未本地运行（未实测）；
  - S7/S5：**方法/架构 watchlist**（training-only visual expert 监督 WAM 中间未来表征、DINOv3 语义/度量深度教师、无需人工标注、可加无轨迹视频；推理可删零开销）；非 S7 可部署、不改 6V 顺序；无 S5 教师能力。
- **RELACS / COCA**：
  - **Counterfactual Reward Learning for Autonomous Driving**，arXiv **2612.10382v1**（2026-12-07，18 页；cs.CV；paper **CC BY 4.0**；README 标 **ACCV 2026**）；Eray Çakar 等 6 作者，Koç University/KUIS AI Center/香港大学/香港中文大学；
  - repo `https://github.com/eraycakar/relacs` commit `20a3c0ee2f92418a70f835bae5b37386bf0afdea`（2026-12-10 “Initial release of RELACS code”），**MIT**，36 files（`cosmos_tokenizer/` Apache-2.0）；README 称 COCA 数据集 MIT、RELACS checkpoint 含 Cosmos 衍生权重按 **NVIDIA Open Model License**；HF `relacsdataset/COCA`（~45GB archives）与 `eraycakar/RELACS` `relacs.pth`、外部 `nvidia/Cosmos-0.1-Tokenizer-CV8x16x16`（需 accept license/HF login）**未下载/未核**；
  - 数据/方法：**COCA**：CARLA v0.9.15、Town13 CarlaGarage routes，**10,367 clips**（24–120 frames@4FPS），每类 50 条路线，每条 5 个 rollout=1 PDM-Lite 专家+4 干预（直行/左转/右转/全油门），覆盖专家到碰撞/越界/违章；**RELACS**：Cosmos-0.1-Tokenizer-CV8x16x16 → linear 16→64 → 因果 GPT-2（12层/dim64/8heads）→ 4 个 MLP 头（distance covered、infraction penalty、state value、6 类违章）；state value=(r0+r0r1+r0r1r2)/3（H=2，按 8 帧偏移）；仅视觉观测，无特权信息/未来视频预测；
  - 训练/评估/成本：每视频 5 个重叠 4s 段；官方默认 16-frame segment、48-frame window 分 5 个重叠 16-frame 段 stride8，50 epochs，Adam lr1e-4，batch8 videos/GPU，**2×L40S**；loss 0.5L1(distance)+0.5L1(penalty)+L1(state_value)+0.5BCE(infractions)；Python3.10/torch2.5.1+cu124/transformers4.47.0；评估 `paper`/`windows` 协议（25帧→5/2 windows）；Cosmos video encoder **0.07s/segment**（per-image DINOv2 0.12s）；需完整 rollout 评分；
  - 结果（论文/README，未复现）：零样本真实数据（未用真实标签训练）Nexar ρ/τ/Δr **RELACS 0.33/0.27/0.51** vs Vista 0.09/0.08/0.17、InternVL 0.15/0.14/0.21；MM-AU **0.43/0.35/0.76** vs Vista 0.12/0.10/0.23、InternVL 0.38/0.35/0.73；消融 full COCA vs expert-only Δr 0.39 vs 0.21；Cosmos video 0.39/0.57 vs per-frame DINOv2 0.29/0.50；数据筛选：RELACS top50% 子集训练 TransFuser++/BridgeDrive 在 Bench2Drive 可保持/超过全量 BC 性能，低数据比例优于 random/InternVL；top50% 平均速度低~29%/转向幅值低~12%；下游 BC 用外部 32 GPU； 
  - **审计**：① repo 无 `.pt/.pth/.safetensors`/数据；HF 资产、Cosmos tokenizer license、checkpoint NVIDIA Open Model License 未核/未下载；② `src/model.py` `RelacsModel` tokenizer 要求 `num_frames%8==0`、prepend blank frame、`weights_only=False` 加载 `checkpoint["model_state_dict"]`；③ `scripts/download_dataset.sh` 下载 HF COCA 解压 archives；`docs/TRAINING/EVALUATION` 给出完整训练/评测协议；④ **RELACS 是视频奖励/行为评估器，不是规划器/控制器**，repo 无 CARLA agent/route/scenario/6V/LiDAR/radar/work-zone/S5，Bench2Drive BC 下游代码不在 repo；未本地运行/未实测；
  - S7/S5：**数据筛选/奖励模型 watchlist**（可从视觉打分/筛选 BC 数据或评分 rollout；需 ~45GB COCA+Cosmos tokenizer/checkpoint+NVIDIA Open Model License，非 S7 6V 规划器，不改 6V 顺序）；COCA Town13/CarlaGarage 无 S5 work-zone/InvadingTurn/ConstructionObstacle 语义，无 S5 教师证据。
- 未证明：DriveMoT 代码/权重存在性/可访问性/许可、复现/3090/CARLA-S5 迁移；RELACS HF COCA/checkpoint/Cosmos tokenizer 可访问性/许可、本地训练/评分/数据筛选复现、3090 测量、对 S7/S5 实际增益。**CPU-only；未跑 CARLA/GPU/HUGSIM/NAVSIM；未下载权重/数据**。
- 详见 `DRIVEMOT_NOTE.md`、`RELACS_NOTE.md`、`experiments/ad_models/README.md` 7fw/7fx。

### Round 195（本轮新增：DriveSurgeon + MARCS）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **DriveSurgeon**（arXiv 2612.16385v1，LLM Agent 权重空间编辑修复冻结驾驶策略；项目页链接 GitHub/HF 但 clone 超时未核）与 **MARCS**（arXiv 2612.22690v1，多 Agent GPT 6 Luna 将 WOMD-Reasoning 转 YAML→Specification→Scenic→CARLA 场景生成；paper-only 无代码/权重）；未重复既有模型/环境。
- **DriveSurgeon**：
  - **DriveSurgeon: LLM Agents Repair Autonomous Driving Policies by Weight Space Editing**，arXiv **2612.16385v1**（2026-12-10，8 页；cs.RO；paper **arXiv nonexclusive-distrib 1.0**；无 venue）；Zirui Li 等 9 作者，南洋理工大学/香港中文大学 MMLab/MMLab@NTU；
  - 项目页 `lzrbit.github.io/DriveSurgeon/` 链接 GitHub `lzrbit/DriveSurgeon` 与 HF dataset `lzrbit/DriveSurgeon`；PDF header 也嵌这些链接；项目页仍写 “Paper soon Code Data”；本轮 GitHub clone/ls-remote 超时，**repo commit/tree/LICENSE/HF 数据内容未核**，无权重/数据/API 本地运行；
  - 方法：**weight-space programming（WSP）**修复冻结策略 πθ 的指定 failure class，不梯度微调/不需失败场景专家动作；沙箱 LLM coding agent 读可编辑权重 θ_e、记录特征 R 与 rollout 结果，闭式用 NumPy/SciPy 写少量权重 Δ，仅经 broker 发 `regress/replay/rollout` 请求（预算 **30 requests、每次≤20 routes**，hash-chained ledger）；隐藏普通帧回归测试（route-point TV≤0.3、Q99 position≤1m、speed≤2m/s、brake flips≤2%）+20 条普通练习路线 retention 门控（最多 1 失败）通过才替换权重，否则保原 θ；
  - 设置/结果（论文，未复现）：CARLA **0.9.15**+Bench2Drive leaderboard，vision-only **TransFuser v6（69M params，6层 decoder，10 route points+8 speed classes，91.6 DS）**，failure class cut-in-and-brake；练习 14 cut-in（13 Town04/1 Town03，原过5）+20 普通（Town01/03/04 全过）；held-out 12 cut-in（Town05/Town10HD，原过3）+141 普通（六 towns）；可编辑窄 8 tensors **69,130** params / 宽 12 tensors **1,120,010** params，主 session 只改 **265/69M** 权重（speed head 从未激活 hidden unit 5→cut-in detector 接到刹车）；held-out cut-in **3/12（25.0%）→10/12（83.3%）pass1、9/12（75.0%）pass2**（**7 fixed/0 broken p=0.016**，两 pass 19/24 vs 6/24；DS **66.0→93.3**，collisions **9/12→2/12**）；141 普通路 **132/141（93.6%）**、DS **96.2**、blocked 6/141、median route-time ratio 1.00、无 reproducible regression（rerun 5 原过/edit 再失败=0）；对照 random search 2/12、WSP scenario-only 6/12 & 100/141（DS88.4，blocked39/141，27.7% stalled）、cheaper editor gpt-6.1-sol 改 473,609 权重→7/12 & 134/141（DS81.3/98.0）；MetaDrive localization drift 18 sessions/2 policies/300 paired episodes：original drift/clean 21.0%/100，DriveSurgeon with retention（5 sessions）**42.9%/98.8%**，WSP no retention（7 sessions）56.0%/68.9%，random edits 11.3%/63%，fine-tuning 10/50/400 labels drift54/72/65 clean62/84/75；practice success 预测 test r=0.91/0.92；
  - 成本/审计：主 CARLA session **3.1h**（12 requests/86 route runs/20.4M input tokens mostly cached/105k output tokens）；其他 CARLA sessions **3.9–6.6h**，MetaDrive 0.5–1h；editor **gpt-6-astra**（主）/**gpt-6.1-sol**（cheap），外部 LLM API+沙箱+broker/rollout 服务；仅一个 failure class/两个模拟器/session 数少/LLM 输出可变；无固定 rig 6V/LiDAR/radar、无 work-zone/S5、非规划器替换；repo/HF 未核、未本地运行（未实测）；
  - S7/S5：**策略修复/retention-gating watchlist**（闭式稀疏权重编辑、闭环 practice+回归+retention gate+hash ledger 思路可借鉴）；依赖外部 LLM API 与小时级 CARLA rollout、vision-only TFv6/B2D routes+MetaDrive、无 6V/S5 证据，非 S7 部署/不改 6V 顺序；无 S5 教师能力。
- **MARCS**：
  - **MARCS: Multi-Agent Reasoning for CARLA Simulations of Autonomous Driving from the Waymo Open Motion Dataset**，arXiv **2612.22690v1**（2026-12-14，24 页；cs.RO；paper **CC BY-NC-ND 4.0**；arXiv abs comment “Prepared for the Undergraduate Research Journal at UC Merced”）；Nitya Narahari/Prerana Somarapu/Ayush Pandey，UC Merced CSE/ECE；
  - **paper-only，无公开 repo/code/data/weights 链接**（arXiv abs/PDF 未发现 GitHub/HF/project URL）；依赖外部 **GPT 6 Luna**（五 agent）、**GPT-6.1**（baselines）API、**CARLA 0.9.13**、**Scenic 2.1.0b4**、WOMD-Reasoning 数据；未本地运行；
  - 方法：输入 WOMD-Reasoning JSON Q&A；4 个 GPT 6 Luna agents 依次填固定 YAML（environment/ego/surrounding vehicles/interactions；各带 SKILL.md，只改自己 section、缺失留空、校验输出、普通代码检查 section 未越界）；规则步骤 YAML→simulator specification 并记录默认/假设（Town05/PRIMARY_4WAY、Lincoln MKZ 2017、距离 clamp4–45m、最多3周围车、默认速度8m/s；跳过 ego exiting/U-turn、无红绿灯/斑马线）；第5个 GPT 6 Luna agent 调用已验证行为库（6 behaviors，如 FollowTrajectory/YieldTo/YieldToEgo 等）写 Scenic 2.1.0b4 程序；CARLA 0.9.13/Town05、dt0.02s、最多6000 steps、70m/20s 窗口（长窗口150m/40s）；
  - 结果（论文，未复现）：本地 WOMD-Reasoning **51,854** 文件→四叉口且1–3周围车 **5,246**→选50→**46** 成功评测（4 skipped：2 ego exiting、2 U-turn）；46 场景（straight19/left14/right13，初速3–20m/s，70 surrounding vehicles，35 含 yield）；MARCS **46/46 完成、0/46 碰撞、45/46（97.8%）ego 完成机动、25/26（96.2%）让行减速≥50%**；长窗口 150m/40s：46/46 ran、2/46 collisions、46/46 maneuver、26/26 yields；GPT-6.1 baselines：zero-shot A 0/50 无修复通过 Scenic、24/50 ran、0/19 turn、0 yield、median ego 5.2m；few-shot B 23/50 通过、23 ran、21/23 完成机动、median 50.1m、6/23 collisions、2 ego yields；MARCS median ego 135.8m；
  - 审计/限制：仅 Town05 一个四叉口、CARLA0.9.13、Lincoln MKZ 2017、1–3 周围车，不支持 ego exiting/U-turn/红绿灯/斑马线；46 场景小样本、LLM 输出 run-to-run 变化；源注释也由 LLM 写（作者引~92% human judged correct）、默认值近似真实位置；窗口选择影响 collision/maneuver/yield 统计；无 S7/S5 规划器/6V/LiDAR/radar/work-zone/场景语义；无代码/权重、未实测；
  - S7/S5：**CARLA 场景生成/环境 watchlist**（文本/真实场景注释→YAML→规则 spec→Scenic 分解+行为库+verification 可用于压力测试场景生成）；仅 Town05 四叉口/CARLA0.9.13/外部 API/无代码权重，非 S7 部署/不改 6V 顺序；无 S5 work-zone/教师证据。
- 未证明：DriveSurgeon GitHub/HF 内容/commit/LICENSE/复现/外部 API 可用性/3090-S7-S5 迁移；MARCS 代码/数据/复现/GPT API 稳定性/更多地图场景/S7-S5 迁移。**CPU-only；未跑 CARLA/MetaDrive/Scenic/GPU/LLM API；未下载权重/数据**。
- 详见 `DRIVESURGEON_NOTE.md`、`MARCS_NOTE.md`、`experiments/ad_models/README.md` 7fy/7fz。

### Round 196（本轮新增：GlanceDrive + ReWAM）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **GlanceDrive**（arXiv 2612.12009v1，冻结驾驶 VLA 的实时加速框架：Glance delta tokens/Gaze Policy/One-Pass Decide + real-time AlpaSim 协议；项目页 Code coming soon，无代码/权重）与 **ReWAM**（arXiv 2612.22746v1，九种世界表征的 IDM/WM/WAM 统一框架 + ETI-cache action-only 推理；GitHub 已发代码 commit `918e405`，但无根 LICENSE、HF 权重未核）；未重复既有模型/环境。
- **GlanceDrive**：
  - **Glance to Update, One Pass to Decide: Real-Time Vision-Language-Action Models for Autonomous Driving**，arXiv **2612.12009v1**（2026-12-07，20 页；cs.RO 主类，交叉 cs.AI/cs.CV/cs.LG；paper **arXiv nonexclusive-distrib 1.0**；无 venue/录用声明）；Arash Akbari 等 7 作者，Honda Research Institute USA / Northeastern University / Honda Motor Co., Ltd.；
  - 项目页 `https://glancedrive.github.io` 写 **Code coming soon**，Code 链接为占位 `https://github.com/GlanceDrive/...`；**无公开 repo/代码/权重**；PDF 仅嵌项目页/PhysicalAI-AV/Alpamayo 链接；未本地运行；
  - 方法：针对 frozen driving VLA 的推理加速（非新规划器）——① **Glance**：小 **77M** encoder 将自上次 Look 的变化压成每相机 16 个 delta token（共 64，对比 Alpamayo 1.5 的 2,880 visual tokens；4 相机×4 帧占 3,086 输入 token 中的 2,880），冻结 backbone/action expert 通过 **gated attention（gates tanh(α), α0=0.5）+ LoRA rank16/scale32** 读取 Look 缓存 KV，self-distill fresh Look 决策分布与 flow-matching 速度；② **Gaze Policy**：两个 38→128→128→1 MLP（drift 网络/预算 B、hold 网络/阈值 τ，margin μ=15cm）每 timestep 选 **Look/Glance/Hold**（Hold 不跑 VLA，沿上次计划），静态版固定 Look/Glance 节奏；训练 1,886 clips、W=16、452,640 样本、12 epochs、5-fold AUC 0.71/rank corr 0.52；③ **One-Pass Decide**：前缀树 attention mask 一次前向给所有候选决策短语打分（82 phrases for released Alpamayo 1.5 / 56 nuReasoning），从选中短语缓存表示直接规划；engine 用 CUDA graphs/static KV cache/每帧只编码一次/FlashDrive step caching/zero-start noise-free action expert，16-bit 权重适配 24GB RTX 4090；
  - 设置/结果（论文，未复现）：冻结 **Alpamayo 1.5-10B**（4 相机×4 帧历史，100ms 相机周期，RTX PRO 6000 701ms/inference）与 **Qwen-Drive-1.0**；baseline 原模型与 FlashDrive（released/16-bit）；Open-loop PhysicalAI-AV（100 val clips×3 draws，10Hz 12s，H100）：Alpamayo 1.5 **1,284±113→137±27ms（9.34×）**、minADE1 **1.784→1.458m**、minADE6 0.808→0.848m（static 166ms/1.452/0.836）；Qwen 1,414→233ms（6.06×）、minADE1 1.145→1.160/minADE6 1.054→1.080；nuReasoning（1,000 long-tail val clips，H100）：Alpamayo NPS **68.55→70.68**、ADE 1.50→1.33/FDE 4.15→3.71、**1,615→160ms（10.10×）**；Qwen NPS 63.68→64.47、1,885→218ms（8.63×）；AlpaSim 离线闭环（913 scenes，H100，等每步预测）：Alpamayo **1,320±95→294±30ms（4.49×）**、collision all 0.096→0.095/at-fault 0.024→0.019/off-road 0.095→0.091/score@fault 1.31→1.52；Qwen 1,326→340ms（3.90×）；**real-time AlpaSim**（RTX PRO 6000，913 scenes，推理延迟期间车沿旧计划推进）：Alpamayo 1.5 collision all **0.188（+0.080 vs offline）**/at-fault 0.158（+0.131）/off-road **0.350（+0.265）**/plan dev 0.55（+0.29）/score all 0.17（−0.64）/score@fault **0.18（−1.22）**；GlanceDrive-static 0.082（−0.021）/0.023（−0.001）/0.078（−0.013）/0.06（0.00）/1.06（+0.20）/1.68（+0.23）；dynamic **0.081（−0.013）/0.021（+0.003）/0.088（0.000）/0.05（0.00）/1.00（+0.08）/1.55（−0.04）**，1.55–1.68 km/at-fault incident vs 基线 0.18–0.63km；正文称 Qwen dynamic 实时碰撞 0.430 vs 原 0.400（多追尾），off-road 0.152/0.156 vs 0.175，at-fault 0.100/0.107 vs 0.116；
  - 边缘/工作站（100 clips first draw）：dynamic **RTX PRO 6000 91ms（7.7×）/RTX 4090 155ms（6.8×）/Jetson Thor 399ms（7.8×）**；Jetson Thor peak memory 21.9GiB；16-bit 可进 24GB RTX 4090（unquantized FlashDrive OOM）；训练 Glance 模型 1,000 steps/one epoch/4 GPUs；消融 1,284→590ms→343ms→166ms→137ms；
  - 审计/边界：**无代码/权重**、项目页占位 GitHub；依赖已发布大 VLA+自定义 engine；仅 PhysicalAI-AV（4 相机 10Hz 历史）、nuReasoning、AlpaSim 模拟器（**非 CARLA**）；Jetson Thor 399ms/step（~2.5Hz 非 10Hz）；16-bit ~22GiB；轻微质量取舍（Alpamayo minADE6 0.848 vs 0.808；Qwen dynamic 实时碰撞 0.430 vs 0.400）；无 fixed-rig 6V 1600×900/LiDAR/radar、无 work-zone/S5、无实车；未实测；
  - S7/S5：**VLA 推理加速/延迟评测 watchlist**（real-time AlpaSim 延迟协议、Look/Glance/Hold、小模块+LoRA 加速 frozen VLA 可参考 SafeDriveVLA 单前视 fallback 延迟预算）；但无代码/权重、需大 VLA/工作站 GPU、AlpaSim-only、非 6V、非规划器替换，**不改 AlignDrive→SparseDriveV2→HiP-AD 顺序或 SafeDriveVLA fallback 地位**；无 S5 work-zone/教师证据。
- **ReWAM**：
  - **ReWAM: A Unified Framework for Representation-Centric Analysis of World-Action Modeling**，arXiv **2612.22746v1**（2026-12-14，30 页；cs.CV 主类/cs.RO；paper **CC BY 4.0**；arXiv comment **Under Review**，无录用声明）；Dongxu Wei 等 7 作者，Westlake University / Afari Intelligent Drive；
  - 项目页 `https://wswdx.github.io/ReWAM/`；GitHub `https://github.com/AFARI-Research/ReWAM` commit `918e405fc6e0b81fa01e4794857b6389e1168ccf3b669085c6ad6c50c2d47ae5`（2026-12-15T09:01:47Z，314 tree entries/249 blobs/65 trees；README 称 code+pretrained weights released）；**repo 根 LICENSE/LICENSE.md 缺失**（raw 404、GitHub API license None；仅 third_party/navsim_v1/navsim_v2/LICENSE、tools/data/LICENSE-OpenScene）；README 列 HF `tracywei/ReWAM` + ModelScope `despertracy/ReWAM` 共 9 个 `.pt`，**HF 超时未核/未下载**，权重许可未明；无本地运行；
  - 方法：同一 MoT 风格架构（冻结视觉 encoder world tokens + MLP action tokens、masked joint attention、flow matching）实例化 IDM/WM/WAM，跨 **九种世界表征**（DINOv3、V-JEPA 2.1、SigLIP2、CLIP、DA3、MoGe-2、SD-VAE、DCAE、BEVFormer）；RAE 解码器可视化隐式 latent；冻结 IDM 从预测未来 world tokens 恢复动作做 appearance-agnostic world-action consistency；结论 image/video SSL 领先（尤其 navhard），foundation > reconstruction/BEV；交互范式比较 IWE/ITE/DIE/EO 并提 **ETI（execute-then-imagine）**：action 先生成、future world token attend to future actions，训练期 world 监督直接塑造 action expert，**推理只跑 action rollout**；ETI-sync（同步去噪，world 看 noisy action）vs **ETI-cache**（先干净可微 action rollout 再层间 K/V 缓存供 world 去噪，最优平衡）；
  - 配置/结果（论文，未复现）：默认 DINOv3 **698M 参数**（含 visual encoder、不含 RAE decoder）、front camera `CAM_F0` **272×480**、4 history frames@2Hz、8 future poses@0.5s（4s，action_mode trajectory/action_dim3）、driving command+ego status；IDM/WAM 在 NAVSIM navtrain 训练、WM 先 nuPlan 4Hz 预训练再 NAVSIM 微调；ETI-cache eval 3 steps fp32 undistort true、不 RGB decode；**ReWAM(IWE) NAVSIM v1 navtest PDMS 91.6、v2 navtest EPDMS 91.7、v2 navhard EPDMS 39.3，延迟 214ms（A100 bf16 bs1）**；**ETI-cache 59ms（3.6× vs IWE，4.8× vs ITE）、91.6/91.7/37.8**；ETI-sync 91.2/91.3/36.2/60ms；DIE 90.9/91.2/35.9/59ms；ITE 91.5/91.5/38.4/286ms；EO 88.4/88.7/30.6/59ms；navhard Table 6：ReWAM IWE/ETI-cache 698M/214ms/39.3 vs 698M/59ms/37.8，EponaV2 6.7B/–/36.1、DriveLaW 8.1B/1547ms/30.6、DriveVA 11.4B/476ms/30.5、Epona 2.5B/1055ms/25.0、DriveVLA-W0 9.3B/1418ms/24.4；Table 5 navtest PDMS 91.6 vs DriveWorld-VLA 91.3/UNIVERSE 91.0/DriveVA 90.9/SGDrive 91.1；Table 7 zero-shot（仅 NAVSIM 训练，open-loop，其他数值沿用 DriveVA）：nuScenes L2 avg **0.36m**/collision **0.01%**、**Bench2Drive (CARLA) L2 avg 1.30m/collision 1.64%**（1s/2s/3s L2 0.55/1.23/2.12m、collision 0.95/1.56/2.42%）vs DriveVA 1.33m/2.00%；是开环规划指标非闭环 DS/SR；
  - 代码级审计：repo tree 含 configs（RAE/WM/WAM train/eval、`wam_dinov3_eti_cache_eval.yaml`）、evaluation/{agent,pdms,epdms,navhard}.py、scripts/{train,evaluate,rollout,infer_wam}、src/{data,models}、third_party/navsim_v1/navsim_v2、tools/data、docs/data.md、weights/README.md；`evaluate.sh` 跑 torch.distributed.run scripts/evaluate_wam.py --benchmark pdms|epdms|navhard --config ...；WAMAgent(AbstractAgent) 读 4 张历史 front-camera 图像（272×480 undistort）+ ego_statuses + driving_command，返回 Trajectory 8 poses@0.5s；依赖 Python>=3.11、torch2.6.0、torchvision0.21.0、transformers4.49.0、nuplan-devkit v1.2、NAVSIM v1.1/v2、NVIDIA CUDA；示例 NPROC_PER_NODE=8；需 NAVSIM 2Hz logs/CAM_F0 blobs + nuPlan 4Hz maps/sequences + metric caches；**tree 无 carla/b2d/bench 路径**（0 匹配）；需外部 DINOv3 ViT-L/16、V-JEPA2.1 ViT-L、DINO ViT-S/8 backbone；
  - 审计/阻断：**无根 LICENSE**（代码/权重许可未澄清，论文 CC BY 4.0 不覆盖代码/权重）；HF 权重超时未核/未下载；front-camera 2Hz 4 历史帧/8 future poses，非 fixed-rig 6V 1600×900/LiDAR/radar；无 CARLA 闭环代码，Table 7 Bench2Drive 仅开环 L2/collision；59ms 是 A100 bf16 bs1 非 3090/onboard；无 work-zone/S5；未实测；
  - S7/S5：**planner/world-action model 研究 watchlist**（九表征统一对比、appearance-agnostic consistency、ETI-cache 训练期 world 监督+推理 action-only 59ms、698M 较小且指标强）；但许可缺失/权重未核/单前视 NAVSIM 2Hz/无 CARLA 闭环/非 6V，非 S7 部署候选，**不改 AlignDrive→SparseDriveV2→HiP-AD 顺序或 SafeDriveVLA fallback**；无 S5 work-zone/教师证据。
- 未证明：GlanceDrive 代码/权重/复现/外部 VLA/AlpaSim 数据可访问性/3090-SafeDriveVLA-S7-S5 测量；ReWAM 代码/权重许可/HF 可访问性/数据可运行性/3090 延迟/NAVSIM-Bench2Drive-CARLA 闭环/S7-S5 迁移。**CPU-only；未跑 CARLA/AlpaSim/NAVSIM/nuPlan/GPU/权重/数据**。
- 详见 `GLANCEDRIVE_NOTE.md`、`REWAM_NOTE.md`、`experiments/ad_models/README.md` 7ga/7gb。

### Round 197（本轮新增：CS-WAM + GaussPilot）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **CS-WAM**（arXiv 2612.07204v1，面向 OOD 实时驾驶的共形安全屏蔽 Latent WAM：unclipped online ACI + 闭式纵向 KKT shield；paper-only 无代码/权重）与 **GaussPilot**（arXiv 2612.05215v1，查询高斯未来的端到端规划：GSF/PTG/LSP；NAVSIM v1 93.9 PDMS/v2 91.3 EPDMS/NavSafe-∞ DS71.92/SR57.71%；项目页无代码/权重）；未重复既有模型/环境。
- **CS-WAM**：
  - **CS-WAM: Conformal Safety-Shielded Latent World-Action Models for Real-Time Out-of-Distribution Autonomous Driving**，arXiv **2612.07204v1**（2026-12-04，7 页/3 图/5 表；cs.RO 主类，交叉 cs.LG；paper **arXiv nonexclusive-distrib 1.0**；无 venue/录用声明）；Jianxun Cui, Ping Wu, Tianhao Yang；哈工大交通学院/重庆哈工大研究院/重庆长安汽车/哈工大计算学部；
  - **paper-only，无公开 repo/代码/权重**；DATA AND CODE AVAILABILITY 列 Occ3D-nuScenes `github.com/Tsinghua-MARS-Lab/Occ3D`、OccStress-nuScenes 基于其构建、MetaDrive 0.4.3 `github.com/metadriverse/metadrive`；称 CS-WAM 训练/评测/绘图脚本将在发表后经官方项目仓库发布（无 URL）；无本地运行；
  - 方法：紧凑 latent WAM 推理期安全屏蔽（非新规划器）：encoder 将 3D occupancy（Occ3D 200×200×16 18 类）或向量观测（MetaDrive 19-d ego-navigation + 240-d LiDAR range beams）编码为 z∈R64；nominal policy 输出 steering+acceleration；detached 残差动力学 fθ + clearance head gϕ 多步 rollout H=5（dsafe=2.8m, τv=0.25s, γ=0.02, W=45）；**unclipped Online Adaptive Conformal Inference（ACI）** 对 max-over-horizon optimistic clearance residuals 维护在线安全包络 q_t（延迟反馈；Theorem 1 长程 miscoverage O(H/(Tγ))；Theorem 2 nominal 安全时零干预）；**精确闭式 box-constrained longitudinal KKT shield** 只调制纵向加速度（steering 不变、brake-hold 边界、O(H) 标量搜索、无迭代 QP）；真实数据审计 predictor 4 层 strided CNN Dz=64（AdamW lr1.5e-3/45 epochs/Smooth-L1），α=0.10/γ=0.05/W=60，目标 90%；
  - 设置/结果（论文，未复现）：Occ3D-nuScenes/OccStress-nuScenes 单帧 3D occupancy clearance 审计（140 train scenes/1,960 帧、30 ID calib/val/420 帧、40 held-out OOD stress scenes/每种 corruption 400 paired frames：Dropout-Easy/Mid/Hard、Adv. Traffic、Sector Blindspot；5 seeds）：CS-WAM **89.8%–90.5% 覆盖率**（Clean ID 90.3±0.2%/q0.81m；Dropout-Hard 89.8±0.1%/q4.05m；Sector Blindspot 90.2±0.1%/q4.44m），Static-CP 崩到 **42.5%–51.4%**（Dropout-Hard 42.5±3.3%、Sector Blindspot 51.4±3.3%），unshielded 24.4–47.1%；700 帧 ID→OOD 串 80/85/90/95% 目标→80.23/85.23/90.14/95.11%（误差<0.23pp；Static-CP 51.9–68.4%）；MetaDrive 0.4.3 闭环：55 程序化 highway/curve 场景（SC topology，density0.14）、32,006 transitions、IDM expert+2 轮 training-only DAgger；15 校准场景 seeds60–74；20 held-out 测试场景 seeds100–119×5 seeds×4 suites×6 controllers=**2,400 episodes 总计**（每 controller 400）：suites ID-Nominal、OOD-Traffic（density0.28=2×）、OOD-Sensor（32 front LiDAR rays 75% duty cycle 遮挡+Gaussian noise σ=0.04）、OOD-Dynamics（steering gain0.88×/braking-throttle gain0.62×）；**四 suites 全部 0.0% 车辆碰撞**；ID-Nominal 总违反16.0%/RC83.6%/coverage92.1%（Latent-WAM unshielded 碰撞4.0±2.0%/违反18.0%/RC87.6%；Static-CP 0.0%/30.0%/RC74.6%/cov90.2%；CBF-QP4.0/18.0/87.6/cov42.8）；OOD-Traffic 碰撞 **49.0±3.7%→0.0%**/总违反 **59.0%→31.0%**/RC57.6%/coverage91.8%（Static-CP 48.0±6.8/72.0/55.4/cov66.3；CBF-QP49.0±3.7/59.0/65.3/cov12.1；E2E-BC50.0±7.1/55.0/66.0）；OOD-Sensor 总违反 **12.0%** vs 16.0–26.0%、碰撞5.0±0.0%→0%、RC84.1%；整体 coverage91.8–96.8%；ID-Nominal 仅4.5% 步干预（Static-CP8.6%）；单核 CPU（Xeon Platinum 8358 @2.60GHz，600 步，100% 强制激活）：CS-WAM **P50 1.593ms/P95 1.722ms/P99 1.750ms/均值1.618ms/618Hz**，P99 比 CBF-QP SLSQP（1.950ms P50/6.232ms P99/488Hz）**低 3.56×**，P50–P99 抖动0.16ms；E2E-BC0.204ms/Latent-WAM0.203ms P50；主实验 A100-SXM4-80GB+Xeon8358；消融 OOD-Traffic 3seeds：γ=0 静态18.3%碰撞/43.3%违反/69.6% undercoverage；γ=0.01/0.02/0.05 均0%碰撞/28.3–30.0%违反；H1/3/5 违反33.3/35.0/30.0%；H5 RC57.4%；
  - 审计/边界：**无代码/权重**（仅承诺发表后发脚本）；**仅纵向加速度 shielding**（steering 不变），严重 OOD-Traffic 弯道 cut-in 仍有 residual out-of-road exits（总违反31.0% vs 基线55–72%），作者列 closed-form lateral lane-boundary barrier 为未来工作；Pillar A 仅单帧 occupancy clearance 校准非完整时序 3D occupancy world-model rollout；仅 MetaDrive 0.4.3+Occ3D-nuScenes/OccStress，无 CARLA/Bench2Drive/fixed-rig 6V 1600×900+LiDAR/radar；单核 Xeon 延迟非 3090/S7 栈；无 work-zone/S5；未实测；
  - S7/S5：**safety-shield/OOD conformal-fallback 方法 watchlist**（在线 ACI 自适应安全包络+1.59ms CPU 闭式纵向 shield 可参考 S7/SafeDriveVLA 安全监控/降级制动 fallback 与 OOD 鲁棒性评测）；但无代码权重、仅纵向/弯道残留、非 CARLA/6V、非规划器替换，**不改 AlignDrive→SparseDriveV2→HiP-AD 顺序或 SafeDriveVLA fallback**；无 S5 work-zone/教师证据。
- **GaussPilot**：
  - **GaussPilot: Querying Gaussian Futures for End-to-End Autonomous Driving**，arXiv **2612.05215v1**（2026-12-03，35 页；cs.RO；paper **CC BY 4.0**；无 venue/录用声明）；Rui Song/Yuhan Zhou/Tianhui Cai（UCLA）、Yuxiao Chen/Maximilian Igl（NVIDIA Research）、George Wilfert/Yun Zhang（UCLA）、Wenhao Ding（NVIDIA Research）、Boris Ivanovic（NVIDIA Research）、Marco Pavone（NVIDIA Research/Stanford）、Jiaqi Ma（UCLA）；项目页 logo/链接确认 UCLA/NVIDIA/Stanford；
  - 项目页 `https://gausspilot.github.io` HTTP 200，仅论文 PDF/arXiv、视频、作者主页、机构 logo；**无 GitHub/HF/代码/权重链接**；无公开 repo/commit/LICENSE/checkpoint；无本地运行；
  - 方法：冻结 **GaussianFusion** encoder 处理 **3 前视相机图像+LiDAR 点云**，每帧 1024 个 Gaussian token；4 个历史观测间隔0.5s（1.5s）；**GSF（Gaussian Scene Forecaster）** 12 层 spatiotemporal Transformer（宽1152/8 heads/128 auxiliary track queries）预测未来 **8 个 Gaussian 表征（4s，当前 ego 系）**；训练用 logged future 传感器帧经同 encoder 的 token 作 teacher（仅训练），smooth-L1 features/geometry/track losses（λtrk0.01，center/shape 权重0.05/0.1）；GSF 8 epochs Adam lr6.4e-4 batch64，冻结；shared scene memory=observed+predicted Gaussian tokens+ego token；**PTG（Predictive Trajectory Generator）** 3 层 decoder（1 planning query+30 auxiliary agent queries）生成 nominal+63 perturbations=**64 候选轨迹**，可微平面运动学 rollout（加速度/路径曲率）；**LSP（Latent Simulator Proxy）** 3 层 decoder，用 8 个未来 poses waypoint queries 对高斯记忆做时空 attention（3D空间偏置+时间编码），预测官方 NAVSIM PDM 子分数；用 official PDM scorer 对 nominal+15 perturbations/scene 监督；3 轮 PTG imitation 后 20 轮 v1（10 轮 v2）planner training rounds；AdamW lr 1e-4 LSP/scene embedding、2e-5 PTG，λS=5，λbc=0.8^r；全模型 **551.7M 参数**；64 候选 batch1 评测 ≥11.06 TFLOPs/场景（不含 custom CUDA deformable attention）；无推理延迟/训练 GPU 数量报告；
  - 数据/结果（论文，未复现）：NAVSIM navtrain 留出 5% drives → **99,513 scenes** 训练 GSF+planner；navtest **12,146 scenes**；v1 PDMS devkit1.1.0/v2 one-stage EPDMS corrected scorer，v1/v2 分别训练 planner；**NAVSIM v1 navtest PDMS 93.9**（NC97.9/DAC98.8/TTC94.4/Comfort100/EP93.4；超 RAP-DINO93.8/ChainFlow-VLA93.6/DriveSuprim93.5/DrivoR93.1/DriveVLA-W0 93.0/SparseDriveV2 92.0/GaussianFusion92.0），输入 C+L；**NAVSIM v2 navtest EPDMS 91.3**（NC98.1/DAC98.5/DDC99.7/TLC99.8/EP92.7/TTC97.7/LK97.3/HC98.4/EC80.6；超 GeoWorldAD90.4/SparseDriveV2 90.1/CoWorld-VLA90.0/DriveFuture89.9/FlowR2A88.9/DriveDreamer-Policy88.7/WoTE87.7/DiffusionDriveV2 87.5）；**NavSafe-∞ 闭环**（280 场景/28 类安全事件/3 seeds；短 log replay 后每0.5s 新 plan、10Hz controller 跟踪、可跟随车辆 reactive、模拟器渲染下一相机视角；独立 photorealistic benchmark **非 CARLA**，具体 renderer 未核）：**DS 71.92±1.18/SR 57.71±1.79%**（DE203.90±5.25/Comfort93.53±1.15/TC59.19±3.17/VRUC50.83±2.89/TV60.00±2.73/TI53.33±6.67；优于 SparseDriveV2 65.26/48.81、DrivoR64.74/50.71、GTRS-Dense-V2-99 64.27/49.52、SimWAM57.53/37.50、AutoVLA51.05/29.52；人类参考100/100，Comfort75.15）；预测误差鲁棒性（定位误差/表征特征噪声/漏检至75% agents 移除/假阳性3 phantom）：全方法 PDMS 最高，严重扰动 **94.82 vs 89.60** future-only，75% 漏检 **95.24 vs 92.13** BEV-based；自然预测质量 Best/Good/Fair/Poor，最差组超最强 baseline **1.85/0.79 PDMS**；消融：Full93.9、w/o GSF（无 Gaussian futures）92.3（−1.6）、w/o prediction-guided training/去 LSP 87.0（−6.9）、Imitation Planner91.1、GaussianFusion Proposal91.0、LSP-Optimized Planner90.9；
  - 审计/边界：**无代码/权重**（项目页仅论文/视频/作者/机构链接）；paper CC BY 4.0 不覆盖未发布代码/权重；**3 前视相机+LiDAR（C+L）非 S7 fixed-rig 6V 1600×900+LiDAR/radar**；NAVSIM 2Hz 开环非反应式（4s horizon/8 poses@0.5s），NavSafe-∞ 每0.5s plan/10Hz controller 跟踪但为独立非 CARLA 闭环 benchmark；无 CARLA/Bench2Drive 闭环/6V/radar 接口；551.7M 参数、64 候选 ≥11.06 TFLOPs/场景，无公开 latency/3090 数据；LSP 学习 reward 在碰撞指标 vs ego progress 权衡，single future 预测对运动目标不确定/小障碍（cone/<1m）有失效（运动目标不确定占与运动道路使用者碰撞58%；73%另一组道路使用者 t0 在帧外；11静态小目标场景未检测；81% departure 仍在 decoded drivable area 内）；无 work-zone/S5；未实测；
  - S7/S5：**planner/world-model 规划研究 watchlist**（observed+predicted Gaussian 共享记忆+轨迹 query、预测误差鲁棒性评测、NAVSIM v1 93.9/v2 91.3、NavSafe-∞ DS71.92/SR57.71% 可参考 S7 world-model planner 评测设计）；但无代码/权重、3 前视+LiDAR 非 6V/radar、NAVSIM/NavSafe-∞ 非 CARLA 闭环、无 3090 延迟，非 S7 部署候选，**不改 AlignDrive→SparseDriveV2→HiP-AD 顺序或 SafeDriveVLA fallback**；无 S5 work-zone/教师证据。
- 未证明：CS-WAM 代码/权重与脚本发布/复现、MetaDrive/Occ3D 训练复现、3090/S7-S5 集成；GaussPilot 代码/权重与许可、NAVSIM/NavSafe-∞/GaussianFusion 可访问性、训练 GPU/延迟/3090、S7 6V/CARLA 迁移、S5 教师能力。**CPU-only；未跑 CARLA/MetaDrive/Occ3D/NAVSIM/NavSafe-∞/GPU/权重/数据**。
- 详见 `CSWAM_NOTE.md`、`GAUSSPILOT_NOTE.md`、`experiments/ad_models/README.md` 7gc/7gd。

### Round 198（本轮新增：NAVSIMv2+ + CARLAcoustics，含 CARLA 代码级检查）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **NAVSIMv2+**（arXiv 2612.18155v1，NAVSIM v2 的 navhard stage2 合成 LiDAR + navtest/navhard 合成夜间扩展、配对 C vs C+L 评测与 FuseDrive；Code soon/Dataset soon）与 **CARLAcoustics**（arXiv 2612.14923v1，stock CARLA 客户端侧空间 3D 音频引擎；公开 GitLab 代码 MIT commit `395b350`，完成静态/代码级兼容性检查）；未重复既有模型/环境。
- **NAVSIMv2+**：
  - **NAVSIMv2+: When Does LiDAR Help End-to-End Driving?**，arXiv **2612.18155v1**（2026-12-11，19 页；cs.CV；paper **arXiv nonexclusive-distrib 1.0**；无 venue/录用声明）；Youngwan Jin/Junyong Lee/Daehan Kim/Seokhyeon Yoon/Yagiz Nalcakan；Hyundai Rotem / Yonsei University；
  - 项目页 `https://thatnn-jin.github.io/navsimv2plus/` HTTP 200，按钮 **Code soon / Dataset soon**，论文称 code 和 dataset 将在发表后发布；无 NAVSIMv2+ GitHub/HF 代码/数据链接（页面仅链上游 NAVSIM/OpenScene/MTGS/SplatAD/Cosmos-Transfer2.5 与 NAVSIM challenge HF spaces）；页面称 nuPlan 图像/派生合成 LiDAR/night 数据按 **CC BY-NC-SA 4.0** 共享，NAVSIM logo Apache-2.0；无本地运行；
  - 扩展：保持 NAVSIM v2 scenes/annotations/metrics/two-stage protocol 不变，新增① navhard stage2 合成 LiDAR：SplatAD 从 76 条 navhard logs 重建 225 segments 覆盖全部 **5,462 stage-2 scenes**（8 相机 2Hz + LiDAR 10Hz、每 segment 70–75 sweeps、30k optimization steps），在 stage-2 ego poses 按原 sensor 格式（sensor index/ring）渲染 **13,655 sweeps / 193,792 vehicle boxes**（标注车辆含停放车为 rigid actor；stage-2 车框 z 项是 heading 非高度，高度由 log pose 算；行人/骑行者/静态场景按静态）；SplatAD 在 8 held-out scenes 上 Chamfer 0.472m²/F-score 0.825/Ray MedAE 0.200m 最佳；DiffusionDrive 基线的 stage-1 真实 LiDAR mIoU 50.6/EPDMS 73.7 vs 合成 LiDAR 49.6/72.4（约 1 点差），合成 stage-2 mIoU 41.2/EPDMS 41.4；② navtest/navhard 合成夜间：Cosmos-Transfer2.5 零样本（Canny 边缘控制 20/40 + 文本 prompt + 单张 nuScenes night style ref），仅转换当前帧 3 前视相机+后视相机（1920×1080、20 denoising steps），侧视/历史帧/LiDAR/标注不变；前左/前右用 dense depth 台前视共享约 9° FOV warp，后视独立；红/绿信号灯 lens 检测固定；自动 gates（亮度/高光/结构/相邻相机 CIELAB/绿转红/SigLIP 车辆保留）+ 人工检查；保留 **10,982/12,146 navtest scenes（90.4%）**、**5,672/5,912 navhard scenes**，navhard 夜间在 **188/225** 对两 stage-1 场景均保留的 pairs 计分；夜景验证（10,684 中 1,845 抽样）FID **87.0** vs 光学 −4EV 98.8/day 120.8，edge F1 **0.923** vs 0.639；所有 planner 仅真实日间训练，合成夜间 camera-only 掉 **5.4–6.2 PDMS/EPDMS 点** vs C+L 只掉 **1.9–2.9 点**（>2×）；
  - 配对 C vs C+L 结果（Table 3，同架构/同配方仅 LiDAR 输入不同）：LTF C day navtest 83.3/83.6 → night 77.4/78.1，navhard day S1/S2/EPDMS 67.3/36.9/25.0 → night 62.0/40.4/26.1；TransFuser C+L day 83.9/84.4 → night 81.1/81.9（Δ day +0.6/+0.8，night +3.7/+3.8；navhard day Δ0.0，night +1.5 EPDMS）；DiffusionDrive C day 86.6/86.9 → night 81.0/81.9（navhard day 70.9/38.0/26.9，night 64.9/42.5/28.0）；DiffusionDrive C+L day **88.0/88.2** → night **85.7/86.3**（Δ day +1.4/+1.3 navtest、navhard EPDMS **+3.8** [S1+2.8/S2+3.4]；night +4.7/+4.4 navtest、navhard EPDMS **+3.6** [S1+10.0/S2+0.0]）；增益来源（DiffusionDrive pair navtest）：主要 drivable-area compliance（DAC），tightest fifth **+3.1 EPDMS**（DAC 88.9→91.9%），wide roads −0.1（DAC 100→100%）；远界边界误差 28–32m **1.42→1.05m（−0.37m）**，近 0–4m 0.59→0.64m（+0.05m）；
  - FuseDrive（DAOcc+DiffusionDrive，camera+LiDAR，**65.0M params/56.0M perception**；3 前视相机 704×256 + 当前 LiDAR sweep + 3 past sweeps + ego velocity/accel + command，无 route/map/past images；BEV ±54m；64 proposals×8 poses；critic 预测 PDM 子分数 NC/DAC/TTC/C/EP/DDC 选最优；训练两阶段：感知 10 epochs + 联合 30 epochs，batch96/8 GPUs，AdamW lr2e-4；推理无 simulator；navhard 用 DrivoR 选择权重+TOAD 5iters/64 samples/8elites）：day navtest **PDMS 93.2/EPDMS 91.4**、navhard **S1 82.2/S2 62.5/EPDMS 51.2**；合成夜间 navtest **PDMS 90.9/EPDMS 89.6**、navhard **S1 79.2/S2 59.6/EPDMS 47.9**；day+night 均值 navtest **PDMS 92.1/EPDMS 90.5**（被评测 planner 最高、night navtest 最高）；navhard day 仍落后额外 SimScale 训练的 DrivoR†（day 94.6/54.6 EPDMS）与 FPD-Drive†（day 94.8/54.6；night navhard 48.8 vs FuseDrive 47.9），非 SimScale 训练中最佳；消融 w/o LiDAR（特征换 learned constant 重训相机-only）navtest PDMS 92.5→91.9/EPDMS 91.1→90.2/EP 93.0→91.2/DAC fail 210→227（损失主要 ego progress）；baselines mean day+night navtest：ZTRS 84.8/82.8、GTRS-Dense 85.5/82.2、SparseDriveV2 91.0/89.5、DrivoR 91.7/88.9、TransFuser 82.5/83.1、DiffusionDrive 86.9/87.2；
  - 审计/边界：**code/dataset 未发布**（Code soon/Dataset soon；页面派生图像/合成数据 CC BY-NC-SA 4.0）；论文 arXiv nonexclusive-distrib 1.0；上游 NAVSIM/OpenScene/nuPlan/SplatAD/Cosmos-Transfer2.5 条款独立；NAVSIM v2 是非反应式开环/pseudo-simulation，**无 CARLA/Bench2Drive 闭环**；FuseDrive 输入 **3 前视相机+LiDAR（C+L）非 S7 fixed-rig 6V 1600×900+LiDAR/radar、无 radar**；合成数据非真实（stage2 渲染相机细节较少、夜间仅当前帧前3+后视、90.4% navtest、188/225 navhard pairs）；无 latency/3090；无 S5 work-zone/教师；未实测；
  - S7/S5：**sensor-modality benchmark/评测设计 watchlist**（配对 C vs C+L 同架构评测、LiDAR 主要在 tight road/far boundary/DAC 有用且需架构使用、夜间相机退化 >2×，可参考 S7 6V+LiDAR 套件论证与配对消融）；但 code/data 未发且 CC BY-NC-SA、NAVSIM 非 CARLA 闭环、C+L 非 6V/radar，非 S7 部署候选，**不改 S7 6V 顺序/SafeDriveVLA fallback**；无 S5 work-zone/教师证据。
- **CARLAcoustics**：
  - **CARLAcoustics: An Open-Source, Modular Approach to Dynamic Acoustic Generation for the CARLA Simulator**，arXiv **2612.14923v1**（2026-12-09，28 页/18 图/15 表；cs.SD 主类，交叉 cs.HC/cs.RO；paper **arXiv nonexclusive-distrib 1.0**；无 venue/录用声明）；Patrick Rebling/Lino Merz/Philipp Nenninger/Reiner Kriesten；IEEM, Karlsruhe University of Applied Sciences；
  - 代码审计：公开 GitLab `https://git.ieem-ka.de/simulator-environments/carlaverse/carlacoustics` main HEAD **`395b35094c815f5ee1a72d6cd9b1b4ef1b71fc67`**（2026-12-10T14:44:16Z “docs: add nico sander as contributor”，**100 tree entries**，15 个 `test_*.py` 模块）；论文 Code and Data Availability pin main commit `0e0192a`（旧于审计 HEAD）；快照保存 15 个文本/代码文件 + repo_tree/commit（未拉音频二进制/资产）；**代码 MIT**（© 2025–2026 IEEM Karlsruhe UAS），但 `sounds/SOUNDS_LICENSE.md` 资产许可分离：多数 CC0/MIT/CC BY 4.0，**`sounds/car/rolling_sound2_tire_dry_surface.wav` 为 CC BY-NC 3.0（非商用，商业部署前须替换）**，另有 Pixabay Content License 资产（不可单独再分发）；
  - 架构/代码级检查：客户端侧空间 3D 音频引擎，无 CARLA/Unreal server fork；`main.py` CLI `--config/--demo/--spectator/--no-ambient/--log-ghosts`，`configs/sound.yaml` host localhost:2000/timeout10s/blueprint `vehicle.mercedes.coupe_2020`/update_rate100Hz/role_name `ego_vehicle`/spectator_mode 0/1/2/render_distance 80m/vehicle_data_render_distance 100m/ghost_feed UDP 8771；`sound_engine/soundengine.py` imports carla/openal/carlaverse_tools，`carla.Client`+get_world、ego 或 attached RGB camera（10s timeout/0.25s poll 回退）、`world.on_tick` listener+ego control callbacks、`sensor.other.collision`、后台线程 100Hz poll `world.get_actors()`、最近 10 辆车渲染 cap、无 OpenAL 设备静默降级 DummyAudioSource/DummyListener；`sound_engine/coords.py` 纯函数 `T(x,y,z)=(y,z,-x)` CARLA 左手→OpenAL 右手（本轮 CPU-only snapshot 导入验证 cardinal/朝向/距离不变性）；合成 combustion granular/pitch-shift、EV、胎路、风、Doppler、semantic map ambient zones、weather、碰撞、horn/blinker/siren/radio + 45Hz/两级 biquad 座舱滤波；运动学重建 RPM 规避 pre-0.9.16 per-actor powertrain telemetry RPC 兼容问题；
  - 依赖/平台：requirements：`carla`（未 pin）、`pygame-ce`、`numpy`、`scipy`、`loguru`、`Keyboard`、`pyopenal`、`pydub`、`matplotlib`、`git+https://git.ieem-ka.de/simulator-environments/carlaverse/carlaverse-tools.git` + 外部 FFmpeg（`install.py` Windows zip 下载/Linux apt 提示）；README 推荐 **Python 3.12 + CARLA 0.9.16**（Windows/Linux supported）；论文测试/benchmark **仅 Windows 10/11 + Python 3.12.14 + CARLA 0.9.16**，原生 Linux 未 benchmark；CI `.gitlab-ci.yml` 用 `python:3.12-slim` + libopenal1/ffmpeg/git-lfs + `ALSOFT_DRIVERS=null/SDL_AUDIODRIVER=dummy/QT_QPA_PLATFORM=offscreen` 跑 pytest，测试 import carla/openal；**S7 6V 当前共同环境 Python3.8 + CARLA0.9.15 与其 Python3.12+CARLA0.9.16 不匹配/未验证**，需独立 Python3.12 客户端并显式测 0.9.15/0.9.16 或切 server；Linux 未 benchmark；Keyboard `/dev/input` 在 Linux 需 root（PermissionError 捕获并禁用轮询）；未跑 pytest/CARLA/音频设备；
  - 结果（论文，未复现）：座舱校准 RMSE **3.52 dB** over 100Hz–16kHz（单/两 stage 同），45Hz peak 使 40Hz–16kHz RMSE **4.65→4.08 dB**；Windows11/Python3.12.14/RTX3070 Max-Q 8GB 上最多 50 spawned vehicles（10-vehicle render cap）：client main-loop **5.13ms median/6.91ms p95**（software step **非端到端音频延迟**）、background traffic refresh **14.2Hz**（N=50 58.19ms）、进出座舱 perspective switch **1.27ms/6.85ms**；探索性在线感知研究 **N=52**（固定顺序先静音后音频）：audio-enabled vs 前静音 out-of-view hazard ID **+96.2pp（救护车）/+44.2pp（超车卡车）**，纯音频 lateral localization 高于 chance，高速速度估计上移 **+1.96 coded units**（median signed error −2→0；exact-bracket 21.2%→34.6%，exact permutation p=0.0531；44.2% 选高一档），静态通用 HRTF 前后歧义（O2 exact 23.1%；headphones vs speakers lateral 89.7% vs 52.2%，Fisher p=0.0040；O1 exact 65.5% vs 30.4%，p=0.0255）；无 steering/braking/gaze/生理/闭环指标；
  - 审计/限制：**audio-only human-listener/HITL 环境工具**，无 camera/LiDAR/radar 传感器仿真、无 planner/model/checkpoint、无 S7 6V 接口、无 S5 work-zone/LEAD `ActiveScenario`/`InvadingTurn`/`ConstructionObstacle` 语义/教师；无 ray-traced occlusion/diffraction（仅 line-of-sight point sources）、无麦克风阵列/machine-hearing、无低速 AVAS 告警、Linux 未 benchmark；N=52 研究探索性/顺序与播放设备/响度混杂；代码 MIT 但音频资产含 CC BY-NC 3.0/Pixabay 限制；HEAD 新于论文 pin；未实测；
  - S7/S5：**CARLA 环境/音频工具 watchlist only**（零 fork 客户端空间音频/HITL/VRU 仿真真实感/未来 machine-hearing 可参考，但对 S7/S5 规划/传感器/教师无直接作用，环境版本不匹配、无 6V/雷达/规划/场景语义，**不改 S7 6V 顺序/SafeDriveVLA fallback**）；无 S5 教师证据。
- 未证明：NAVSIMv2+ 代码/数据集/FuseDrive 权重可访问性与复现、许可落地、S7/E2E-FuseDrive 6V 适配；CARLAcoustics Python3.8/0.9.15 兼容、Linux 实跑、端到端音频延迟/HITL 闭环收益、S7/S5 集成；**CPU-only；未跑 CARLA/MetaDrive/NAVSIM/GPU/音频设备/权重/数据**。
- 详见 `NAVSIMV2PLUS_NOTE.md`、`CARLACOUSTICS_NOTE.md`、`experiments/ad_models/README.md` 7ge/7gf。

### Round 199（本轮新增：Loop2Scenic + DriveVerse，含 DriveVerse CPU 离线 Table 2 复现/代码级检查）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **Loop2Scenic**（arXiv 2612.02878v1，多模态查询→Scenic→CARLA 闭式视觉反馈安全关键场景生成 + SimLingo/ORION/OpenDriveVLA/RL 闭式测试；无代码/权重、实现未来发布）与 **DriveVerse**（arXiv 2612.17071v2，agentic driving world model + Final90 闭式评测；公开代码 commit `f0b7340` 但**无根 LICENSE**；本地 CPU offline `driveverse score` 精确复现 Table 2）；未重复既有模型/环境。
- **Loop2Scenic**：
  - **Loop2Scenic: A Self-Refining Agentic Framework with Closed-Loop Visual Feedback for Multimodal Safety-Critical Driving Scenario Generation**，arXiv **2612.02878v1**（2026-12-01，35 页/16 图/29 表含附录；cs.CV 主类，交叉 cs.AI/cs.RO；paper **arXiv nonexclusive-distrib 1.0**；无 venue/录用声明）；Yuan Gao*/Chen Li*/Lim Yung Loon/Finn Rasmus Schäfer/Felix Jahncke/Mattia Piccinini（TUM AVS）、Qunying Song（UCL）、Sebastian Schmidt（TUM Data Analytics and ML）、Johannes Betz（TUM AVS）；
  - 项目页 `https://tum-avs.github.io/Loop2Scenic/` HTTP 200，无 GitHub/HF 链接；Appendix A.1 明言 “We plan to release the implementation in the future”；**无公开 repo/代码/权重/prompts**（22 prompt files/4,021 行未发布）；无本地运行；
  - 方法：多模态 query（text/image/video）→ Qwen3.8-Max VLM Interpreter（thinking 开）抽取分层 DSL（ego E、actors O、临时改动 TM、路侧 R、空间关系 SR、限制 C、环境、simulator header）→ 多模态 RAG（200 seed Scenic programs + 922 code snippets；Qwen3-VL-Embedding-2B 2048-d + all-MiniLM-L6-v2 384-d；top-1 seed 至多 3 snippets）→ Gradio + 8-node LangGraph component generator/error resolver（thinking 关）组装/修复 Scenic 3.1.0 程序 → CARLA 执行记录 BEV/labeled top-down/FPV → Qwen3.8-Max VLM critic（thinking 开）按 query-derived criteria 打分；≥90 接受，否则定向修复/重生成/回退 seed，max 5 轮（repair floor 60）；生成用 **Scenic 3.1.0 + CARLA 0.9.16**，baseline/SafeBench/driving tests 用 **CARLA 0.9.15**；工作站 RTX 5090 32GB + RTX 6000 Ada 48GB；
  - Benchmark/结果（论文，未复现）：250 条安全关键 query、5 种输入模态、14 个公开来源、人工 criteria（lane changes/cut-ins 85、braking/obstacles 59、junction turning 等）；5 轮 **GSR 100%/CSR 100%/FA 80.2%**（RT 1085s/query、279,516 tokens/query；Chat2Scenic 100/65.2/54.5；ScenicNL 100/29.6/23.1；NL2Scenic 97.2/26.4/23.9；无检索无 loop 100/60.8/50.5；0/1/3/5 轮 FA **70.5/75.7/79.0/80.2**，0 轮 SQ70.5/RT533s/tokens73,119，3 轮 RT862s/tokens204,417；Qwen3.8-Flash FA75.1/Qwen3.8-27B FA75.0 等 appendix）；SafeBench：5 轮 mean OS **0.725**（3 轮 0.737），baselines 0.754–0.830（可用场景 N=73/64/162），matched queries 上 5 轮 Loop2Scenic policy-averaged OS 低 **2.7–14.1%**（SAC 4.1–17.4%、PPO 3.9–19.9%、TD3 0.3–6.9%），250 场景全可用；闭式 VLA/RL 测试：250 SAC-tuned 场景，CARLA 0.9.15、10FPS、episode≤30s、steering cap0.3、brake cap0.375；non-reactive 脚本交通 vs reactive（脚本车辆加 IDM 纵向刹车；行人/6 辆直接速度车辆保持脚本）；每 policy/mode 500 scene episodes（6 policies×2 modes=6,000 outcomes）；5 轮 DS/SR：non-reactive **SimLingo 39.6/23.6、ORION 48.2/19.6、OpenDriveVLA 28.8/7.6**，SAC†37.4/14.4、PPO†47.3/17.8、TD3†43.3/13.8；reactive **SimLingo 39.9/24.6、ORION 49.2/20.8、OpenDriveVLA 28.2/7.2**，SAC†40.4/17.0、PPO†49.1/20.0、TD3†45.6/16.6；3→5 轮 DS −1.9–5.1/SR −0.2–6.0；reactive 一般 DS +0.3–3.0/SR +1.0–2.8pp（OpenDriveVLA 例外 SR 更低）；VLA 接口：SimLingo 1 前视 1024×512 FOV110° mount(-1.5,0,2.0)m 2 target points 10/20m+speed own PID 5Hz；ORION 6 相机 1600×900 FOV70°/rear110° route command18m speed/CAN/pose Bench2Drive PID 5Hz half precision；OpenDriveVLA same 6 cameras mission+6 route points3–18m ego state+2s history 6 text waypoints Bench2Drive PID 2Hz；4/500 场景（2 个 5 轮程序）首 tick 结束仍计入平均无碰撞，2 个 5 轮程序计 success；
  - 审计/边界：**无代码/权重/prompts**（planned future release）；依赖 Qwen3.8-Max API 或本地 vLLM Qwen3.8-27B/Gemma-4-31B-it/Nemotron-3-Nano-Omni；generator/critic/judge 共用 Qwen3.8-Max（自评偏差风险）；5 轮 ~1085s/279k tokens per query 高成本；250 queries/14 sources 未见来源泛化未证；future work repair memory；Scenic 2/3 与 CARLA0.9.16/0.9.15 baseline/测试环境分裂；闭式 VLA 测试 5Hz/2Hz、CARLA0.9.15 非 S7 fixed-rig 6V 1600×900 10Hz+LiDAR/radar；无 S5 work-zone/LEAD 语义/教师（construction barrier 修补为通用 Scenic 内容）；未实测；
  - S7/S5：**CARLA 场景生成/闭式评测 watchlist**（可用于安全关键场景压测 S7 VLA 候选；Table4 显示 SimLingo/ORION/OpenDriveVLA 在生成场景低 DS/SR，可参考失效模式；SafeBench 关键性/SAC-tuned 场景生成协议可参考）；无代码/API 依赖/CARLA0.9.15 5Hz 非 fixed-rig 6V，非 S7 部署候选，**不改 AlignDrive→SparseDriveV2→HiP-AD 顺序/SafeDriveVLA fallback**；无 S5 教师证据。
- **DriveVerse**：
  - **DriveVerse: Agentic Driving World Modeling for Generation, Simulation and Evaluation**，arXiv **2612.17071v2**（v1 2026-12-10，v2 2026-12-13，13 页；cs.RO 主类/cs.AI；paper **arXiv nonexclusive-distrib 1.0**；无 venue/录用声明）；Tianyi Yang（PKU/BUPT）/Chenjin Wang（PKU）/Zexuan Wen（Sichuan Univ）/Tiangang Luo（BUPT）/Tianle Chen（PKU，project lead）/Zihan Zhou（BUPT）/Jun Gao（UMich/NVIDIA）/Wenzheng Chen（PKU，corresponding）；
  - 项目页 `https://young-tianyi.github.io/driveverse/` HTTP 200；GitHub `https://github.com/young-tianyi/driveverse` commit **`f0b734018a42723cdfed383eaff98e3044698648`**（2026-12-12T03:12:51+08:00 Initial commit，**246 tracked files**；GitHub API tree 292 entries incl dirs）；**无根 LICENSE/LICENSE 文件**（API license None；raw 404）；README/docs 要求保留上游 **Waymo Open Dataset** 与 **HarnessDrive** 条款；HF dataset `Young857/DriveVerse-Final90`（90 cases 761MB + refs 45MB）列出未下载；OpenDWM/DriveForge/OmniDreams/SimWAM checkpoints 外部未下载；related sister DriveForge `linghaiCTL/DriveForge`/arXiv 2612.03708；
  - 方法：agentic driving world model + 共享 harness + 3 VLM-based subagents：Scenario Generation（从 Waymo 场景/经验记忆组合复合多事件 timelines/missions/interaction profiles）、Adversarial Simulation（在线 actor control 响应 ego、物理运动约束）、Solvability Assessment（配对 privileged reference harness 与 tested policy 闭式 rollouts，reference-grounded solvability + experience memory）；内层闭环交互 + 外层 solvability-aware 精炼；结构化交通状态（60Hz 运动积分、20Hz 视觉观测、1.25Hz ego 重规划）与多视角视频合成解耦：Final90 用 **OpenDWM 5-camera** 视频世界模型（Waymo/nuScenes），可插拔 DriveForge-PAV-AR/OmniDreams/SimWAM；benchmark config 用 GPT-6 Astra 担任 3 个 subagent、OpenDWM 生成视觉、Waymo 初始化场景；
  - Final90/结果（论文，未模拟复现；Table 2 离线聚合复现）：**90 个 Waymo-grounded 安全关键场景**（80% 多事件，每个由成功 reference rollout 验证可解），**720 rollouts**（8 policies×90），**465 failures（64.58%）**，被测 SR 仅 **20–50%**；Table 2（SR/CR/IV/C/E/OS）：DriveMA-2B 35.56/36.67/7.77/60.03/75.88/25.19；dVLM-AD27.78/33.33/9.82/45.42/58.29/14.42；Fast-dDrive31.11/24.44/10.80/53.82/55.63/18.26；AnchorReasoning(Qwen3)37.78/8.89/3.07/42.15/43.90/17.10；AnchorReasoning(Cosmos)50.00/21.11/4.68/16.89/65.40/19.52；Qwen-Drive38.89/42.22/7.55/83.94/75.20/30.95；Qwen-Drive-R(SFT)42.22/41.11/7.81/84.45/75.18/**33.26**；Qwen-Drive-R(RL)20.00/55.56/8.18/79.80/75.24/14.70；CARLA adversarial actor control（Table3，6 事件×Reactive/TransFuser/SimLingo=18 条件，8s rollouts，NPC4Hz）：DriveVerse target contact **38.89%**/TTC<0.5s **55.56%**/boundary violation0/non-target0 vs CCFM33.33/50.00/16.67/22.22、SAFE-SIM5.56/5.56/5.56/0、Rule22.22/27.78/5.56/0、Random11.11/16.67/0/0；VLM swap Table5/6：GPT-6 Astra actor38.89/55.56/0/0、DeepSeek-V4.1-Flash33.33/44.44/0/0、GPT-6-Luna27.78/55.56/0/0、Opus5.5 拒绝；Bench2Drive 220-route oracle reference policy DriveVerse **DS91.24/SR76.36%** vs PDM-Lite86.82/74.40、LEAD expert84.10/70.90、CaRL79.30/52.70、Roach50.53/10.45、Think2Drive47.21/20.91；VLM reference GPT-6 Astra91.24/76.36、DeepSeek-V4.1-Flash88.73/70.45、GPT-6-Luna80.72/54.55；experience memory 60 次有效评估 discovery 30.0%@10→峰值 **47.5%@40**→40.0%@60，cap40 records（outer refinement/Experience Memory 代码 README 标 cleanup in progress）；
  - 代码级检查：cloned repo/source 用系统 Python3 CPU-only 运行 `python3 -m driveverse score --index ../data/results/score_index.json --runs ../data/results/scored_rollouts.jsonl --out table2_repro.json`，**exit 0，输出 JSON 与 repo 内 `data/results/table2.json` 完全一致**（8 policies×90 cases=720 rows；`scored_rollouts.jsonl` 720 行仅评分输入非相机帧/原始模型日志）；`score.py`/`paper_scores.py`/`benchmark_data.py` 仅 stdlib 路径；`source/requirements-closed-loop.txt` numpy/scipy/opencv-python-headless/pandas/pyarrow/pillow/shapely/transforms3d/av/matplotlib；source README Linux/WSL2 Python3.12+FFmpeg（top README Python3.11+）；CLI smoke/design/develop/cases/data-check/evaluate/score-run/score/reference-progress；`smoke --multiview-only`/`evaluate`/`data-check` 未跑（缺 shapely/transforms3d/av、HF 数据或 GPU 世界模型）；
  - 审计/边界：**无根 LICENSE**（代码许可未澄清，不可复用/再分发前需解决）；HF Final90/模型权重未下载；主 benchmark 是 5-camera OpenDWM Waymo/nuScenes 视频世界模型闭环，**非 CARLA 0.9.x/fixed-rig 6V 1600×900+LiDAR/radar**；CARLA 仅用于单独 adversarial actor control 与 Bench2Drive reference-policy 验证；依赖外部 GPT-6 Astra/Luna/DeepSeek-V4.1 VLM API + GPU 世界模型；90 个 Waymo-grounded 场景；Experience Memory 代码未完全发布；无 S5 work-zone/LEAD 语义/教师；仅 Table 2 离线聚合复现，未跑模拟器/模型（未实测）；
  - S7/S5：**闭式评测环境/benchmark watchlist**（agentic 场景生成 + reference-grounded solvability + 5-camera 世界模型闭式评测 + 经验记忆精炼 + 可复现离线评分器/矩阵校验）；但不改 S7 6V 顺序/SafeDriveVLA fallback，无 CARLA 6V/radar 主评测、无根 LICENSE、API/GPU 依赖、无 S5 work-zone；非 S7/S5 部署候选。
- 未证明：Loop2Scenic 代码/权重/prompts 可复现性与许可、Qwen API 稳定性/成本、CARLA/Scenic/S7/S5 迁移；DriveVerse repo/HF 数据/世界模型可复现性/许可、smoke/evaluate/CARLA actor/Bench2Drive 本地复现、S7/S5 迁移。**CPU-only；未跑 CARLA/MetaDrive/NAVSIM/GPU/世界模型/权重/数据；除 DriveVerse Table 2 离线评分聚合复现外未跑论文实验**。
- 详见 `LOOP2SCENIC_NOTE.md`、`DRIVEVERSE_NOTE.md`、`experiments/ad_models/README.md` 7gg/7gh。

### Round 200（本轮新增：SpecRender + RCGOcc）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **SpecRender**（arXiv 2612.13933v1，生成式驾驶模拟器 Speculative Rendering rollout 加速：VLA trajectory drafter K=3 + 后台并行渲染缓存 + KERV verifier，World Engine+AutoVLA GRPO；无代码/权重）与 **RCGOcc**（arXiv 2612.21626v1，AAAI 2027，尺度自适应 Gaussian Splatting 的雷达-相机 3D occupancy 预测；SGS/MSS/GTM；paper-only 无代码/权重，5/6 radar 超 S7≤4 限制）；未重复既有模型/环境。
- **SpecRender**：
  - **Scalable Rollout Generation for Generative Driving Simulators**（方法 Speculative Rendering/SpecRender），arXiv **2612.13933v1**（2026-12-08，20 页；cs.RO 主类/cs.CV；paper **CC BY 4.0**；页眉 Preprint，无 venue/录用声明）；Shashanka Venkataramanan/Davide Abati/Fatih Porikli/Amirhossein Habibian，Qualcomm AI Research；
  - 项目页 `https://qualcomm-ai-research.github.io/speculative-rendering` HTTP 200，**coming soon 占位页**（无 GitHub/HF/代码/权重链接）；论文仅引上游 NVIDIA AlpaSim/WorldEngine/OmniDreams；无 repo/权重/本地运行；
  - 方法：针对生成式模拟器中“模拟器等 planner pose、planner 等渲染下一观测”的串行空闲：drafter 在 planner 执行前预测未来模拟状态，worker 后台/批量渲染未来观测并与 VLA 推理并行，缓存最多 K drafts（目标步 τ+1..τ+K）；每步 **KERV-based 运动学 verifier** 比较 drafted/realized 状态，只有渲染完成且通过阈值的缓存观测才复用，否则丢弃并从 realized 状态同步重渲染；观测复用近似会改变后续输入，故评估 post-training 与 matched rollouts。VLA trajectory drafter（对照 constant-velocity/CTRV/previous trajectory/temporal ensemble）+ **K=3**；ego 位置阈值基础 0.5m 按 drafted speed/5m/s 缩放并 clip [0.5,2.0] → effective **0.125–0.5m**；heading 检查关闭 ε_yaw=∞；actor 位置阈值 0.5m；验证 drafted ego 40m 内 reactive IDM actors；
  - 设置/结果（论文，未复现）：World Engine on NAVSIM-v1 scenes（multi-traversal Gaussian-splatting重建）；AutoVLA（Qwen2.5-VL-3B-Instruct，多相机历史+ego dynamics+navigation，10 poses/5s）；reactive IDM 交通；GRPO post-training：supervised AutoVLA 在 NAVSIM-v1 找 collision/off-drivable 场景，保留有效重建的 **1,087** failure+clean 样例，每场景 16 闭式 candidates（20 frames/12s，World Engine PDM reward），**8×H100** 聚合 GPU-h；评测 World Engine navtest-failure reactive simulation PDMS/SR/EP；效率：mean sim-step latency **364.48→138.91ms（2.62×，−61.9%）**，rollout generation **105→61 wall-clock h / 840→488 H100 GPU-hours（−42%）**，端到端 **1.72×**（VLA 推理/模拟器更新/数据处理不变）；VLA trajectory drafter hit rates depths1/2/3 **96%/78%/54%**（均值 76%）；KERV verifier 接受全部 evaluated drafts 2.62×（base pose match 78.9%/1.53×，regret 66.3%/2.31×，Spec-VLA2.43×，WA-SpecDec2.49×，ASD2.31×）；Table1（PDMS/SR/EP/GPU-h）：VADv2 supervised62.74/74.51/47.59；VADv2 RLFT67.56/73.35/51.86/1072；AutoVLA supervised58.67/63.93/54.03；AutoVLA standard RLFT **72.13/75.96/68.39/840**；hard-negative subset67.92/71.33/56.10/496；fewer rollouts63.09/68.54/50.50/504；short horizon64.96/68.44/51.01/489；**AutoVLA+SpecRender 71.33/76.01/69.31/488**（较 standard 低 0.80 PDMS，摘要称 within 1%；较 supervised +12.66 点；优于所有 matched-budget alternatives）；matched reactive rollouts 轨迹与 candidate-reward/within-state variation 接近（Fig5）；
  - 审计/边界：**无代码/权重**（占位项目页），需 World Engine 3DGS 场景重建+AutoVLA checkpoint+8×H100；verifier 只测状态一致非像素级，遮挡附近/40m 外 ungated distant actor 小 pose 偏差可改变复用帧；急转/大幅 replanning 降低后层命中率/增加 fallback；depth5 命中率 <20%；adaptive speculation 未来工作；单一模拟器/策略；**非 CARLA 0.9.x/Bench2Drive/fixed-rig 6V/LiDAR/radar**，无 S5 work-zone；未实测；
  - S7/S5：**生成式模拟器 rollout/RL post-training 加速 watchlist**（draft-and-verify 并行渲染缓存+状态验证、matched-budget 对照与 trajectory/reward 一致性检查可参考未来 GPU rollout 训练/评测）；无代码权重、非 CARLA/6V、无 S5，非 S7/S5 部署候选，**不改 AlignDrive→SparseDriveV2→HiP-AD 顺序/SafeDriveVLA fallback**。
- **RCGOcc**：
  - **RCGOcc: Scale-Adaptive Gaussian Splatting for Radar-Camera 3D Occupancy Prediction**，arXiv **2612.21626v1**（2026-12-14，15 页；cs.CV；paper **arXiv nonexclusive-distrib 1.0**；arXiv abs comment **accepted at AAAI 2027**）；Geunju Baek*/Geonho Bang*/Dongyoung Lee/Eunho Lee/Wonjun Jeong/Jun Won Choi†；**Seoul National University**，韩国首尔；
  - **paper-only，无公开 repo/代码/权重/项目链接**；未下载 OmniHD-Scenes/Occ3D-nuScenes/权重；无本地 GPU/CARLA 运行；
  - 方法：**雷达-相机 3D 语义 occupancy 预测**（perception-only，非规划器）：多视角图像特征 + pillar radar encoder BEV lifted 3D voxel features；可学习 3D Gaussian 集合经 4 层 decoder 细化；① **SGS（Scale-aware Gaussian Splitting）**：每层 splat Gaussian 特征到 voxel grid 预测 occupancy，按 object scale 将 occupied voxels 分为 small foreground/large foreground/background，对选中前景 Gaussian 分裂为随尺度变化的 child primitives（Ks≥Kl；child 继承父速度、尺度 sj/√K 使协方差缩小 K 倍）；② **MSS（Multi-Scale Splatting）**：逐步更细 voxel 分辨率（voxel sizes [4,2,1,1]m；Kl=[2,3,5,5]，Ks=[2,4,6,6]）迭代 SGS，并用 sparse 3D convolution+lightweight head 融合跨尺度特征；③ **GTM（Group-wise Temporal Merging）**：用 ego motion+预测速度将历史 Gaussian 对齐当前帧，按 object-scale group 用 cosine 特征相似度+空间重叠（Bhattacharyya，阈值 tau_a/o/m=0.3）合并冗余 Gaussian 为紧凑集合（opacity-weighted mean/covariance 分解），FIFO 保留最近 8 帧，经 auxiliary reconstruction loss 细化作为各层 temporal cross-attention compact memory；loss occupancy（focal+CE+Lovász）+Gaussian splatting/scale-group/velocity/temporal reconstruction；训练 24 epochs OmniHD-Scenes/36 epochs Occ3D-nuScenes（消融 16 epochs），ResNet-50 544×960（OmniHD）/256×704（Occ3D）；latency 单 RTX 4090；
  - 数据/结果（论文，未复现）：**OmniHD-Scenes**（6 surround cameras+6 4D imaging radars，11 类 occupancy，240×160×16 @0.5m）：multi-frame **RCGOcc 38.4 SC IoU/25.8 mIoU @7.4 FPS**，较之前最佳 radar-camera **Doracamom +4.4 SC IoU/+4.0 mIoU**；single-frame **RCGOcc-S 35.1 SC IoU/23.0 mIoU @8.5 FPS**（+3.6/+3.5 over Doracamom-S）；夜间/雨天（Table7）**35.7 SC IoU/24.1 mIoU**（+3.5/+3.8 mIoU over MetaOcc/Doracamom）；**Occ3D-nuScenes**（6 cameras+5 conventional radars，17 类 occupancy，200×200×16 @0.4m）：multi-frame **mIoU47.0/IoU76.5**（+1.5/+1.7 mIoU over ALOcc/REOcc）；消融：vs ViewFormer+radar baseline SGS+1.9 mIoU、MSS+0.6、GTM+1.9（共+4.4）；foreground-only splitting+0.5 mIoU/−8.3ms；SGS +0.3 mIoU/少14.3% Gaussians/−2.8ms；GTM 减79.0% Gaussians/+0.5 mIoU over group-agnostic、velocity compensation+1.8 mIoU、reconstruction loss+1.0 SC IoU/+0.3 mIoU 无推理开销；单 RTX4090 7.4 FPS（multi-frame，~135ms）/8.5 FPS（single-frame）；
  - 审计/边界：**paper-only 无代码/权重/项目 URL**；**5/6 radar 数量超 S7 官方雷达≤4 限制**（Occ3D-nuScenes 5 conventional radars、OmniHD 6 4D radars；S7 5 radar 本身已超 challenge max4），需减 radar/重训/适配；无 S7 fixed-rig 1600×900 相机标定/FOV 或 CARLA 0.9.x 传感器契约；仅 3D occupancy 感知，无 planner/control/轨迹；离线 benchmark，**非 CARLA/Bench2Drive 闭式**；7.4 FPS RTX4090 <10Hz，无 3090/onboard 延迟/显存；无 S5 work-zone/LEAD 语义/教师；未实测；
  - S7/S5：**radar-camera perception 研究 watchlist**（SGS/MSS/GTM 的尺度自适应 Gaussian occupancy、速度补偿紧凑时序记忆、夜间/雨天鲁棒性可参考 S7 radar+camera 感知；也再次印证 S7 radar≤4 硬约束）；但 radar 数量超限、无代码权重、非 CARLA/6V/planner/S5，非 S7 部署候选，**不改 AlignDrive→SparseDriveV2→HiP-AD 顺序或 SafeDriveVLA fallback**；无 S5 教师证据。
- 未证明：SpecRender 代码/权重/World Engine/AutoVLA 复现、GPU 成本/延迟、S7/S5 迁移；RCGOcc 代码/权重/数据复现、radar≤4 裁剪/重训效果、3090/CARLA 6V 迁移、S5 教师能力。**CPU-only；未跑 CARLA/MetaDrive/NAVSIM/GPU/权重/数据**。
- 详见 `SPECRENDER_NOTE.md`、`RCGOCC_NOTE.md`、`experiments/ad_models/README.md` 7gi/7gj。

### Round 201（本轮新增：DriveZip + CarlAnomaly，含 CarlAnomaly 代码级静态审计）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **DriveZip**（arXiv 2612.06007v1，几何/语义引导的驾驶 VLA 视觉 token 压缩；10% retention NAVSIM Qwen-Drive PDMS 87.55/95.2% dense、NeuroNCAP 2.22/2.07 超 dense、端到端 1.32–1.64×；paper-only 无代码/权重）与 **CarlAnomaly**（arXiv 2612.06583v1，WACV 2027，CARLA 大规模多模态异常检测基准；MIT devkit/baselines GitHub 2026-12-15、数据 CC BY 4.0 1.3TB；完成静态/代码级检查，未下载数据/权重）；未重复既有模型/环境。
- **DriveZip**：
  - **DriveZip: Geometry- and Semantics-Guided Visual Token Compression for Driving Vision-Language-Action Models**，arXiv **2612.06007v1**（2026-12-03，14 页含补充；cs.CV 主类/cs.AI；paper **arXiv nonexclusive-distrib 1.0**；无 venue/录用声明）；Lin Sha/Qinghai Miao*/Min Huang（UCAS 人工智能学院）、Wei Ji（南京大学智能科学与技术学院）、Chaoyang Zhao/Haiyun Guo*/Jinqiao Wang（中科院自动化所）；
  - **paper-only，无公开 repo/代码/权重/项目链接**（arXiv/PDF 未发现；PDF 仅引 NAVSIM scorer URL）；未下载权重/数据；无本地运行；
  - 方法：驾驶 VLA 的 **ViT 内部视觉 token 压缩**（非独立规划器）：Stage1 在冻结 ViT 特征上训练三个 evidence heads（actor support/road support/relative depth；用 actor 标注、drivable-area/road map、冻结 VGGT depth teacher），2 epochs；Stage2 冻结 heads，训练 content encoder（128-d）+shared scorer（zero-init，λ=0.1）以 trajectory planning objective 学习，1 epoch per retention ratio；推理无需辅助标注/depth teacher；representative selection=actor/road support+visual diversity/coverage；grouping=image-plane proximity+predicted relative depth；aggregation 由 shared scorer 学习；在 ViT 中间层压缩以省后续 ViT blocks+connector/LLM 计算；单 RTX PRO 6000 训练/推理；hosts：ImpromptuVLA-7B（单前视 1596×1596，3,249 tokens，block8，frozen Merger，324/3,249=9.97%@10%、812/3,249@25%）、OmniDrive-L（6×640×640，2,400 tokens，EVA block8，tuned projector，240/2,400=10%）、Qwen-Drive-1.0-4B-SFT NAVSIM（3 前视×4 帧，4,260 tokens，ViT block16，tuned Merger，426 tokens=10%=current 88/880+historical18/180 per image）、NeuroNCAP 单独 3-view ImpromptuVLA compressor（5,472 tokens，block8）；训练数据 ImpromptuVLA 21,392 records/626 nuScenes scenes、OmniDrive-L union 23,792/696、Qwen-Drive NAVSIM 56,806 train windows/12,131 cached navtest（103,288 candidates 过滤缺图45,393/时间戳1,089；navtest 12,146 过滤15 timestamp failures）；
  - 结果（10% token retention，论文，未复现）：nuScenes ImpromptuVLA/OmniDrive-L 平均 collision/road-boundary intersection 最低或并列最低（ImpromptuVLA avg L2 在 Dense ~1% 内；OmniDrive-L 25%/10% 全指标/全 horizon 超 Dense，平均碰撞率降约40%）；**NAVSIM v1.1** Qwen-Drive-1.0-4B-SFT **PDMS 87.55**（NC97.15/DAC93.19/EP88.60/TTC91.39/Comfort99.99/DDC97.98），超最强压缩 baseline **+3.28 PDMS**，保留 Dense 92.01 PDMS 的 **95.2%**（block8→block16 PDMS82.34→87.55 但累计 ViT token 40%→70% Dense）；**NeuroNCAP reactive**（3-view ImpromptuVLA，100 matched rollouts/method×20 scenarios）：**mean/macro NCAP 2.22/2.07** vs Dense **2.14/2.02**、VisionZip2.16/1.97、GridS2.11/1.99、VisionSelector1.96/1.80、Information Horizon0.72/0.50，为唯一 mean/macro 超 Dense 的压缩方法；C@0/1/2/3s 64/61/60/61 vs Dense66/64/65/65；定性 obstructed construction area/crossing vehicle 场景 NCAP5.00 vs Dense1.96/1.15；**端到端速度**（4 配置）：ImpromptuVLA HF+FA2 0.98s/**1.32×**、OmniDrive-L HF+FA2 0.63s/**1.64×**、ImpromptuVLA SGLang 6.11s/**1.40×**（fastest compression baseline1.18×，request latency−28%）、Qwen-Drive FA2 0.31s/**1.33×**；消融 actor/road/depth evidence 与 learned aggregation 有贡献；与 FastDriveVLA 25% published 结果归一化比较相对 planning/speedup 更优；
  - 审计/边界：**无代码/权重**；host-specific compressor/压缩层；仅 3 个 VLA hosts+单独 NeuroNCAP 配置；nuScenes 开环、NAVSIM v1.1 非反应式（3 相机×4 帧，非 S7 fixed-rig 6V 1600×900+LiDAR/radar）、NeuroNCAP reactive（3-view ImpromptuVLA），无 CARLA 0.9.x/Bench2Drive 闭环；SGLang 绝对延迟 6.11s 仍高；无 3090/onboard/实车；定性 construction obstruction 非 S5 work-zone 契约；无 S5 语义/教师；未实测；
  - S7/S5：**VLA 视觉 token 效率研究 watchlist**（对 SafeDriveVLA/Orion-Lite 单前视 fallback 效率与 VLA 延迟优化有参考）；但无代码权重、host-specific、3 相机/非 6V/非 CARLA、无 S5，非 S7/S5 部署候选，**不改 AlignDrive→SparseDriveV2→HiP-AD 顺序/SafeDriveVLA fallback**。
- **CarlAnomaly**：
  - **CarlAnomaly: A Large-Scale Multimodal Anomaly Detection Benchmark for Autonomous Driving**，arXiv **2612.06583v1**（2026-12-03，18 页；cs.CV 主类/cs.AI/cs.ML；paper **arXiv nonexclusive-distrib 1.0**；**accepted WACV 2027**）；Konstantin Kirchheim*/Theo Langer*（Otto von Guericke University Magdeburg）、Max Peter Ronecker（Graz University of Technology）、Benjamin Noack（OVGU）、Daniel Watzenig（TU Graz）、Frank Ortmeier（OVGU）；
  - 代码/站点：`https://carlanomaly.de` HTTP 200；GitHub `carlanomaly/devkit` MIT，commit `e028a047fee17556e92c148ce197338f6f28985e`（2026-12-15T10:29:17+01:00，67 files）；`carlanomaly/baselines` MIT，commit `bc5ece1701b69da6dcbc38984ee48dc2879cb8a8`（2026-12-15，60 files）；数据集 **CC BY 4.0**，总量 **1.3TB 未下载**；6 个 baseline checkpoints 从 `https://data.carlanomaly.de/v1/models` 未下载；本地无 torch/pytorch-ood 未运行；
  - 数据/传感器（论文/site，未复现）：CARLA simulator **6 towns**、clear/rain/fog 连续天气插值、全部传感器同步 **10 FPS**；4 RGB cameras front/left/right/rear 1920×1080 重叠 FOV + 每相机 depth + semantic/instance segmentation masks；语义 LiDAR **64 线/120m**（instance ID 与相机分割一致）；GNSS、IMU、weather metadata（太阳位置/降水/风/雾）、collision（actor IDs/强度）、driver controls（throttle/brake/steering）；**常数/无 radar**；训练 **101 正常场景×5min**（3,000 timesteps each，8h25m）；测试 **627 场景×30s**（107 正常/53m30s + 520 异常/4h20m）；总 **728 human-verified scenarios/491,100 annotated timesteps/>13.5h/1.3TB**；**9 anomaly types**（unknown objects/contextual/temporal/covariate shifts，如 debris spawn、turned-off traffic lights、flickering traffic/street lights、erratic driver、vanishing actor、instant weather change）；**4 tiers**（sample 像素/LiDAR 点、sensor 单读数、timestep 全传感器联合、scenario 整段驾驶；无空间范围类型从 timestep 进入）；每异常场景单类型事件；双人独立审核 unanimous Good（κ=0.47）；paper/site 未说明 CARLA 版本；
  - 代码级/静态审计：devkit Python≥3.10，deps numpy/pandas/pyarrow/Pillow/torch + `pytorch-ood @ git+https://github.com/kkirchheim/pytorch-ood@ccae5511...`；PyTorch 数据集模态 index 对齐；官方 `PixelEvaluator`/`PointEvaluator`/`SensorEvaluator`/`TimestepEvaluator`/`ScenarioEvaluator`，AUROC/AUPR/AP/FPR@95TPR（scenario 另 TTD α=0.01）；`carlanomaly-download` 分片下载（base=front camera+vehicle data+labels；`--parts lidar --splits test` 等）；baselines Python3.11+ req carlanomaly devkit/torchvision/tqdm/tensorboard/matplotlib/scipy/`spconv-cu124==2.3.8`/fpsample/omegaconf/transformers；`download_checkpoints.sh` 下 6 checkpoints（`deeplabv3_r50_msp.pt`、`unet_ffp.pt`、`mask4former.pt`、`mask2former_swin_l_full.pt`、`vjepa2_predictor.pt`、`weather_resnet18.pt`）；Mask4Former checkpoint 在 repo 外训练，Mask2Former 来自 HuggingFace transformers；图像缩至 960×540（V-JEPA2 256×256），LiDAR train 降采样/eval 全点，V-JEPA2 首16/末12 timesteps（~9%）不计分；快照保存 14 文本/代码文件+repo trees/commits（未下载数据/权重/未运行）；
  - 结果（Table3，AUROC/AP/FPR95%，仅正常训练集训练，pooled test）：Random sample50.0/0/95.0、scenario49.6/83.0/94.7；RGB DeepLabv3 MaxLogit sample79.1/0.2/91.4、sensor48.9/5.0/94.5、timestep42.4/8.9/98.7、scenario48.8/82.3/91.6；RGB Mask2Former RbA sample42.4/2.4/99.7、sensor64.4/17.7/89.2、timestep58.8/18.6/92.3、scenario58.4/88.7/93.5；LiDAR Mask4Former MaxLogit sample56.6/0.0/99.6、sensor48.4/5.1/95.3、timestep48.8/10.1/95.1、scenario46.2/82.2/92.5；RGB frame prediction MSE sample73.6/0.1/99.9、sensor49.9/5.0/94.2、timestep49.8/11.4/95.7、scenario59.0/87.5/90.7；RGB V-JEPA2 L2（sample–）sensor56.0/6.4/92.6、timestep62.4/21.8/91.9、scenario65.9/91.3/88.8；Late Fusion（Mask2Former+weather detector）timestep69.6/23.4/86.6、scenario69.0/91.6/93.5；无 detector 全类型/层级稳定泛化，sample-level 不转化更高层，late fusion 最好 pooled timestep/scenario AUROC（主要来自 V-JEPA2+weather），V-JEPA2 检出最多场景/平均 capped delay 最短但绝对延迟仍高；
  - 审计/边界：**CARLA 版本未在 paper/site 说明**；4 相机+64 线 LiDAR+GNSS/IMU/weather/collision/control，**无 radar**，非 S7 fixed-rig 6V 1600×900+LiDAR/radar；是 CARLA **感知/OOD anomaly benchmark**（非 planner/control，无闭环路线/轨迹输出）；simulation-only/sim-to-real gap；sample masks 由 CARLA actor IDs 生成可能与人类概念不一致、偶有 simulator artifacts；front-camera-visibility 要求排除主要侧/后视/LiDAR/动力学异常；baseline 降采样前视单相机（除 LiDAR）；无 S5 work-zone/LEAD 语义/教师；数据 1.3TB/checkpoints 未下载、本地无 torch/未运行；未实测；
  - S7/S5：**CARLA anomaly/OOD perception benchmark + devkit watchlist**（完整多模态异常基准/4 层级/9 类异常/时域天气未知物体，可参考 S7/SafeDriveVLA 的 OOD/异常压力测试与 4 级指标；MIT devkit/baselines 工程契约清晰）；但 4 相机+LiDAR 非 6V/radar、CARLA 版本未明、1.3TB、simulation-only、perception-only、无 S5；非 S7/S5 部署候选，**不改 AlignDrive→SparseDriveV2→HiP-AD 顺序/SafeDriveVLA fallback**。
- 未证明：DriveZip 代码/权重/host 压缩器可复现性与许可、3090/onboard 延迟、S7/S5 迁移；CarlAnomaly 数据集/checkpoint 可访问性/复现、devkit/baselines 本地运行、3090/S7 6V/S5 迁移。**CPU-only；未跑 CARLA/NAVSIM/nuScenes/NeuroNCAP/GPU/权重/数据**。
- 详见 `DRIVEZIP_NOTE.md`、`CARLANOMALY_NOTE.md`、`experiments/ad_models/README.md` 7gk/7gl。

### Round 202（本轮新增：BATPriors + WSP-AD，均 paper-only）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **BATPriors**（arXiv 2612.13257v1，行为感知轨迹先验端到端规划；NAVSIM v1 PDMS 92.7 / v2 EPDMS 89.3，超 SparseDriveV2 92.0；paper-only 无代码/权重）与 **WSP-AD**（arXiv 2612.19363v1，LLM agent 无梯度权重空间编辑；UniAD nuScenes 开环 L2 −9% 但 HUGSIM 闭环 −2.3；闭环编辑 +1.5、交通类型迁移有限；Qwen-Drive 1:6 实车 replay 起步 16.6→92.0%；paper-only 无代码/权重）；未重复既有模型/环境。
- **BATPriors**：
  - **BATPriors: Learning Behavior-Aware Trajectory Priors for End-to-End Autonomous Driving**，arXiv **2612.13257v1**（2026-12-08，11 页/5 图/3 表；cs.RO；paper **arXiv nonexclusive-distrib 1.0**；无 venue/录用声明）；Haojie Gui（重庆大学）、Kai Yang/Yuansheng Lian/Anyou Wang/Ning Deng/Mengchi Cai（清华大学）、Junjie Zhang/Xiaolin Tang（重庆大学）、Meng Li/Shen Li*（清华大学）；* 通讯；
  - **paper-only，无公开 repo/代码/权重/项目链接**（arXiv abs/PDF 未发现；GitHub 标题检索 0 匹配，2026-12-15）；未下载权重/数据；无本地 GPU/NAVSIM 运行；
  - 方法：VLM 场景条件行为轨迹先验端到端规划（非 CARLA 闭环）：Qwen2.5-0.5B（LoRA）+ 冻结 DINOv2/SigLIP 双塔视觉编码器编码多视角观测/ego-motion/导航指令；9 个行为查询（3 横向×3 纵向；纵向阈值对应 4 秒 ±0.5 m/s² 匀加速偏移；横向阈值取训练轨迹 |lateral offset|<1m 子集均值±2σ）对多层 VLM 隐特征 cross-attend，时间解码器相对恒速参考预测纵向/横向/航向残差；训练仅监督专家行为标签分支（0.5 L_res+0.5 L_abs）；每个先验独立采样 G 个高斯噪声候选，时间步条件扩散残差细化，在 8 个未来 waypoint 沿车体对齐矩形（ego 尺寸+clearance）在 BEV 网格（N_lon×N_lat）masked average pooling 采局部特征并 softmax waypoint 权重残差融合；训练组按 ρ_j、k_j=round(T(1−ρ_j)) 监督；内部评分头（DAC/NC/Comfort/TTC BCE，EP pairwise margin ranking，仿 DriveSuprim）+ 冻结外部评分器 [14]《Driving on registers》（Kirby et al., CVPR 2026）各自归一化后等权融合选最高分；三阶段训练（LoRA 微调 Qwen2.5-0.5B/冻结 DINOv2/SigLIP 训练 behavior queries；冻结 BEV encoder 训练扩散生成器；新评分头训练内部评分器），4×NVIDIA RTX A6000；未报告训练时长/epoch/数据划分规模；
  - 结果（NAVSIM v1/v2 navtest，论文，未复现）：**NAVSIM v1 PDMS 92.7**（NC 98.9/DAC 99.1/TTC 96.5/C 99.7/EP 87.7；12,146 场景，4 秒 2Hz），Table1 最高 PDMS，+1.5 vs DiffusionDriveV2 91.2、+2.1 vs ManeuverFlow 90.6、**+0.7 vs SparseDriveV2 92.0**；DAC 并列最高；EP 87.7 低于 SparseDriveV2 88.6/iPad 88.0/LatentVLA 88.2；**NAVSIM v2 EPDMS 89.3**（NC 98.9/DAC 99.0/DDC 98.8/TLC 100.0/EP 90.4/TTC 98.5/LK 94.1/HC 97.6/EC 65.7），Table2 最高 EPDMS，+0.4 vs EponaV2 88.9、+1.1 vs DiffusionDrive 88.2、+1.8 vs DiffusionDriveV2 87.5；NC/DAC/TLC/EP/TTC 第一，但 LK 94.1/EC 65.7 偏弱、DDC 98.8 低于 99.2–99.6 同行；消融：无细化先验 clustered anchors 83.7/free queries 88.5/behavior-mode queries 89.0 PDMS，细化 +5.8/+3.9/+3.7，geometry-aware sampling 92.4→92.7；selector internal only 92.0/external only 91.4/hybrid 92.7；
  - 审计/边界：**无代码/权重/项目链接**；无 venue；论文未单列 Limitations；NAVSIM v1/v2 **非反应式**（他车不响应 ego 计划，4 秒 2Hz 轨迹），**无 CARLA 0.9.x/Bench2Drive 闭环**、非 S7 fixed-rig 6V 1600×900+LiDAR/radar、无雷达/传感器融合；依赖 Qwen2.5-0.5B、DINOv2、SigLIP、LoRA、NAVSIM v1/v2、外部评分器 [14]、DriveSuprim 条款独立；4×A6000 三阶段；无 S5 work-zone/教师；未实测；
  - S7/S5：**NAVSIM v1/v2 规划 SOTA 研究 watchlist**（行为感知先验/几何 BEV 扩散/混合评分参考；NAVSIM v1 超 SparseDriveV2 92.0，可作 SparseDriveV2 条件路线对照设计参考）；但 paper-only 无代码权重、仅 NAVSIM 非反应式开环、无 CARLA/6V/radar/LiDAR/S5，非 S7/S5 部署候选，**不改 AlignDrive→SparseDriveV2→HiP-AD 顺序/SafeDriveVLA fallback**。
- **WSP-AD**：
  - **Weight-Space Programming for Autonomous Driving: From Benchmarks to a Real Car**，arXiv **2612.19363v1**（2026-12-11，8 页；cs.RO；paper **CC BY 4.0**；无 venue/录用声明）；Bhanuteja Vadlamudi（Coburg University, Germany）、Aron Distelzweig/Faris Janjoš（Robert Bosch GmbH, Germany）、Andreas Look（Coburg University, Germany）；
  - **paper-only，无公开 repo/代码/权重/项目链接**（arXiv abs/PDF 未发现代码链接，仅参考文献 [1] WSP blog `https://rikiyat.github.io/blog/weight-space-programming/`；GitHub 标题检索 0 匹配，2026-12-15）；未下载权重/数据；无本地 GPU/HUGSIM/nuScenes/实车运行；
  - 方法：**Weight-Space Programming（WSP）** 驾驶网络研究（非新 planner 架构）：LLM agent **Claude Opus 5.5 in Claude Code 2.1.318**，容器+单 A40 GPU；读训练好的权重 θ、网络代码、tuning set（记录驾驶/模拟场景）与目标，前向探针理解隐藏单元后直接改极少数权重得 θ'；规则：只改权重不改架构/代码，**无梯度下降/反向传播/优化器/大规模自动搜索**，允许前向、小闭式计算（如 least-squares fit）与少量候选实测；1/2/4/8h sessions 组成 24h chains，session 间延续文件/权重并获知验证表现；最大编辑约 **76,000 个值=UniAD 权重 0.06%**；全部 UniAD 实验累计 **374h** 编辑（每 GPU）；
  - 结果（论文，未复现）：① **UniAD nuScenes 开环** L2 0.942→0.858m（8h chain，**−9%**），碰撞 0.29%→0.22%（三 horizon 均），四 chain 均降误差且更长 session 收益更大；但四条 chain 最终网络在 **HUGSIM 闭环 436 场景**全部比原始差（开环最低的 8h chain **−2.3 分**，其余 −1.0 至 −2.4 分；首帧 ~3% 帧贡献 8h 改进 79%，闭环只有 1 个首帧）；② **HUGSIM 闭环直接编辑**（88 nuScenes 街道场景调参→348 个 KITTI-360/Waymo/PandaSet 场景测试；原 UniAD 30.0）：1h −1.2/2h −3.5/4h +1.3/**8h +1.5 分**；未改原始两次评测差 1.3 分，收益 16/20h 后才出现；两条成功 chain 独立发现 **anti-stall edit**（读计划速度 v̂，u=ReLU(1.2−v̂)，低速推计划前移，改写 1 隐藏单元），超时 4.6%（20/436）→0%、到终点 26.4%→31.0%，副作用是原本正确等待静态车让对向车处变差；其他编辑 oncoming-car/speed cap/swerve（extreme +5.8 但 easy −16.6，42.0% drives 撞静态物）；③ **交通类型迁移**（16 chains，每类 4 条只模拟自己类型；easy/medium/hard/extreme 场景数 80/157/96/103）：同类中位 **+4.1**（13/16 提升，medium 最大 +5.8），相似组（easy/medium、hard/extreme）四格全正迁移，不相似组 8 格 6 负 1 零 1 正（+0.6），extreme→easy −3.1、medium→extreme −3.2；调→测表 easy +0.2/+0.9/−1.1/0.0、medium +1.6/+5.8/+0.6/−3.2、hard −0.3/−0.2/+4.1/+3.2、extreme −3.1/−1.0/+0.7/+4.2（原始两次评测列间波动 1.5/0.6/3.8/0.1）；④ **Qwen-Drive 1:6 模型车**（仅前视、模型城市、5 秒路径）：三编辑（强化 1 个 attention head 使静止车在 go 句起步；强化 5 个 attention heads 读 stop 句使行驶车停车；3 隐藏单元抵消运动输入加速度尖峰）；**1,402 held-out 帧** replay 上清晰路静止起步 **16.6%→92.0%**、红灯停线后 **78.7%→81.3%**；实车闭环仅手评定性初检（非测量），坏计划更少；
  - 审计/边界：**无代码/权重/编辑结果**；仅 1 LLM/1 模拟器；每条件单 chain；每编辑网络仅评测一次；无梯度微调/随机编辑对比；374h GPU 编辑时间；HUGSIM 原网络评测波动可达 3.8 分；实车闭环仅定性；**HUGSIM 3DGS 闭环模拟器≠CARLA 0.9.x/Bench2Drive**；UniAD nuScenes 六相机环视≠S7 fixed-rig 6V 1600×900+LiDAR/radar；Qwen-Drive 单前视 1:6 模型车；无 CARLA 评测/radar/LiDAR/10Hz；无 S5 work-zone/教师；未实测；
  - S7/S5：**闭环评测方法与权重编辑研究 watchlist**（直接警示开环 nuScenes L2 −9% 不能保证 HUGSIM 闭环收益 −2.3；闭环编辑只在相似交通类型/同类型未见街道迁移；小型 LLM-agent 权重编辑可改变 Qwen-Drive 1:6 实车行为但实车闭环仅定性）；无代码/权重、非 CARLA/非 S7 fixed-rig 6V/radar/单前视、无 S5，非 S7/S5 部署候选，**不改 AlignDrive→SparseDriveV2→HiP-AD 顺序/SafeDriveVLA fallback**。
- 未证明：BATPriors 代码/权重/训练复现与许可、4×A6000 成本、CARLA/Bench2Drive 闭环或 S7/S5 迁移；WSP-AD 代码/权重/编辑可复现性、多 LLM/重复/梯度微调对照、CARLA/6V/radar 或 S5 迁移、实车闭环定量效果。**CPU-only；未跑 CARLA/NAVSIM/HUGSIM/nuScenes/GPU/权重/数据/实车**。
- 详见 `BATPRIORS_NOTE.md`、`WSP_AD_NOTE.md`、`experiments/ad_models/README.md` 7gm/7gn。

### Round 203（本轮新增：OverDrive（含代码级/CPU 测试审计）+ PlanChange / AARI）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **OverDrive**（arXiv 2612.13518v1，VLM 驾驶程序流式服务优化/新鲜度调度；Apache-2.0 repo commit `04c547f`，489 files，snapshot 65 文件 + CPU core pytest 19/19 通过；1.5–1.9×/超 FlashDrive 1.20×/流式 1.6–2.4×，freshness ≤3%→49–63%；CARLA 0.9.15 MindDrive 过期轨迹 DS79→60/碰撞 2→5）与 **PlanChange / AARI**（arXiv 2612.05887v1，CARLA 0.9.16 计划条件反应匹配干预协议；AARI 0.52M on frozen 65.8M MTR；test2 RE1.111m/skill57.6%/AUROC0.950，控制≤14%/IDM32.8%；paper-only code/protocol/data 未发布）；未重复既有模型/环境。
- **OverDrive**：
  - **OverDrive: Fast and Fresh Serving of Vision-Language Driving Programs on Camera Streams**，arXiv **2612.13518v1**（2026-12-08，17 页含参考文献与 2 页 proof appendix，17 图/4 表；cs.LG 主类，交叉 cs.DC/cs.RO；paper **arXiv nonexclusive-distrib 1.0**；无 venue/录用声明）；Jianxin Zhao/Mohammad Khoshkdahan/Jiawen Meng/Lei Wan/Alexey Vinel（Karlsruhe Institute of Technology, Germany）、Jon Crowcroft（University of Cambridge, UK）；
  - **代码/许可**：GitHub **`jzstark/OverDrive-Serving`** commit `04c547f1340378baaf5d73b31b051a353199381f47fa3be69bd29e4ee0096867`（2026-12-08T15:03:38Z "Initial public release"，**489 files/10,976,031 bytes**），root **Apache-2.0**；snapshot 65 核心/文档/适配器/测试/描述文件 + repo_tree/commits + CPU test output；**无 OverDrive 自身模型权重**，上游 SimLingo/MindDrive/Impromptu/SafeAuto/Alpamayo 权重、nuScenes/BDD-X/PhysicalAI-AV/Bench2Drive/CARLA 资产未下载；无 GPU/CARLA/vLLM/TensorRT-LLM/SGLang 运行；
  - **CPU 代码级验证**：core `overdrive/pyproject.toml` Python≥3.8 **零第三方依赖**；`analyzer.py`/`space.py`/`structure.py`/`search.py`/`qualifier.py`/`planner.py`/`runtime.py`/`executor.py`/`delivery.py`/`worker.py`/backends(vllm,sglang,pytorch,pytorch_graph,pytorch_stream,flashdrive)/tools；harness core Python≥3.11 deps avh-sdk/pyarrow/duckdb/pandas/pyyaml（未安装/未跑），harness SDK Python≥3.8 零依赖；在 snapshot `code/overdrive` 跑 `PYTHONDONTWRITEBYTECODE=1 pytest -q -p no:cacheprovider tests/test_core.py` → **19 passed in 18.00s**（CPU-only，fake backends/确定性 optimizer 流程）；REPRODUCING 称 `make check` 共 37 项含 `scripts/streaming/test_frame_program.py`，本轮仅运行 test_core 19 项；代码观察：analyzer 阻止未知 effects reuse、保留 future-state writer ancestry/环检测；planner 拒绝 latest-ready/history-drop 与 Keep-skip；qualifier 用有限总体超几何 UCB（shortlist Bonferroni）；executor 单 live lease/每 ingest 一次 advance；delivery 哈希 program/spec/weights/backend/build/installed；examples/container 硬编码 `/home/stark` 与绝对 Docker mount 需重绑；
  - **方法/系统契约**：统一声明 scopes（deployment/stream/frame/request/question/token）/values/stages/effects/states/future readers/observable outputs + binding entry code（frame→request、output→trajectory、`deviates`）；analyzer 推导 delete unused pure outputs/hoist/reuse/retain/optional-output/guarded init/prefix reuse；backend 声明工具设置与 `run` 或 split `ingest/generate/advance` ops；search 在开发输入上按组搜索冻结 shortlist；qualifier 在未见输入上按 fidelity budget α（抽样 UCB）筛最快候选；planner 选择 **every-m（m=1,2,4,8,16）/ingestion-first/latest-ready** 服务计划，按阶段成本/相机周期 T/age budget B 最大化 coverage 且拒绝跳过 Keep/history 或丢历史；runtime 记录 source/publish 时间戳并保证每帧单 lease；5 个程序/后端：SimLingo（单前视 CARLA agent direct/description，记录 Town05 capture，PyTorchGraph，exact-output gate）、MindDrive（上游六相机 CARLA/Bench2Drive agent，时间记忆+两语言专家，PyTorchStream/Docker/CARLA0.9.15，1% normalized RMS 轨迹 gate，20Hz capture stride4=200ms）、Impromptu（Qwen2.5-VL-3B/Impromptu-VLA nuScenes 前视 171 JPEGs，vLLM/TensorRT-LLM/SGLang，63 固定格式 token 前移 prefill，0.5m 平均偏差 gate）、SafeAuto（Video-LLaVA/BDD-X 视频 clip 每请求 3 问，PyTorch，exact answers，FP4 偏差过多）、Alpamayo（Alpamayo-1.5-10B 经 FlashDrive expert，四相机四帧窗口/流式 KV/diffusion action head，PhysicalAI-AV clips，相同文本+max XY≤5cm gate）；
  - **结果（论文，未复现，除 19 CPU core tests）**：单帧 **1.5–1.9×**（四个原程序）、Alpamayo 超 FlashDrive expert **1.20×**（FlashDrive 比原 Alpamayo 快 4.3×；full benchmark 89/89 输出相同）、流式 **1.6–2.4×**；Impromptu Table2：tuned vLLM n-gram **849→499ms（1.70×）**、TensorRT-LLM 1.2.1 **1268→521ms（2.44×）**，171 图轨迹均在原模型 0.5m 内；freshness：abstract **≤3%→49–63%** age-budget coverage，§7.3 称负载下比丢 stale 高 11–24 个百分点且每条轨迹与 full-history 一致（MindDrive 300ms budget 原程序从不满足；优化后 full call 167ms+update 110ms；200ms 每帧 64–67%；150ms 每帧 2–3%/丢 stale 37–40% 改轨迹/OverDrive 55–63%；Alpamayo 5Hz 每帧≤1%；400ms 每两帧生成 +11–13 点并复现全部 90 条 full-history 轨迹；500ms ingestion-first +15–24 点、变化≤2.03cm）；**CARLA 过期轨迹动机**：MindDrive 六条 Bench2Drive 路线 age 0→500ms mean driving score **79→60**、总碰撞 **2→5**（单次动机 sweep，非 OverDrive 闭环 DS 评测）；搜索/开销：SafeAuto 5.69×10^18 配置 full-space **9.2h**，小配置集 <19min；Table4 OverDrive 1074ms 初始/1057/1136ms cold starts vs greedy 1740/1696/—、SMAC 1657/1700/1604ms（200 queries/14h/32 dev inputs），三次比最佳 baseline 快 **29–38%**、比最佳 SMAC **1.41×**；107 未见输入 α=2.5%/5% 交付 1136/1057ms vs SMAC 1604ms；在线 dispatch **11–417µs/frame**；论文称 core 1,894 行 Python/glue 60–216 行/entry 39–235 行/5 描述 4–7 stages/≤10 values/149–345 行 JSON；
  - **审计/边界**：serving 优化/运行时系统，非 planner/controller；每个程序需 spec+entry binding+独立上游引擎/权重环境（vLLM 0.10.0/torch2.7.1；TensorRT-LLM 1.2.1/py3.12/torch2.9.1+cu130；SimLingo torch2.2.0/FA2 2.7.0/CARLA0.9.15；MindDrive Docker/CARLA0.9.15/mmcv/CUDA ext；SafeAuto torch2.0.1+cu118/bnb0.41；Alpamayo FlashDrive cu128/torch2.9.1）；论文 RTX 4090 24GiB 非 3090；CARLA 仅上游 SimLingo 记录 Town05 capture + MindDrive Bench2Drive/CARLA0.9.15，**非 CARLA 0.9.16/S7 fixed-rig 6V+radar/LiDAR**；fidelity 保证依赖声明 `effects_complete`/`deviates` 阈值和 qualified 未见输入总体，不等于安全认证；无 S5 work-zone/教师；未下载权重/无 GPU/CARLA 运行；
  - S7/S5：**serving freshness/latency 优化 watchlist**（age-budget coverage、history-preserving 调度、Keep/history 约束、delivery identity、有限总体 fidelity 资格；CARLA stale-plan DS79→60/碰撞2→5 直接警示；可参考 S7/SafeDriveVLA 异步 serving/stale action 预算）；但非 planner、无 S7 fixed-rig 6V+radar/CARLA0.9.16 集成、无 3090/GPU 测量、无 S5，非 S7/S5 部署候选，**不改 AlignDrive→SparseDriveV2→HiP-AD 顺序/SafeDriveVLA fallback**。
- **PlanChange / AARI**：
  - **What Does My Plan Change? Learning Plan-Conditioned Agent Responses from Matched Interventions**，arXiv **2612.05887v1**（2026-12-03，19 页/9 图；cs.CV 主类，交叉 cs.LG/cs.RO；paper **CC BY 4.0**；Preprint 无 venue/录用声明）；Changjie Liu/Zhuolin Liu/Haobo Zhang/Nan Li*（同济大学汽车与能源工程学院）、Hong Chen（同济大学电子与信息工程学院）；* 通讯；
  - **paper-only**：论文写 "Code, protocol, and data will be released"，但 arXiv abs/PDF 无 repo/URL，GitHub 标题/AARI/matched interventions 检索 **0 匹配（2026-12-16）**；无 AARI/MTR 权重/数据下载；无本地 CARLA/GPU/nuPlan 运行；
  - **CARLA 0.9.16 matched interventions**：同步固定 0.05s step、物理子步 0.01s 最多 10、无渲染；1 ego+4 个 Traffic Manager 周围车；1.1s 历史（11 帧）+8s 未来（80 帧）@10Hz；plan A 保车道，plan B 右变道或目标减速 4m/s（following）/2m/s（intersection）；每 group 从同状态执行 **A/A_repeat/B/B_repeat** 四分支（world reload、TM seed 设置、固定 actor spawn 顺序、30 warm-up ticks）；repeat gate：历史一致、plan 可行/跟踪容差、A/B ego 轨迹差≥0.5m 且变道实际执行、无碰撞；四车/80 帧重复对最大 3D 位置偏差≤0.1m、95 分位≤0.03m、最大 3D 速度偏差≤0.1m/s；标签：s_ip=RMS 重复位置/速度差，d_ip/d_iv=RMS A/B 差；responsive 若 d_ip>max(0.1m,5s_ip) 或 d_iv>max(0.1m/s,5s_iv)；low-response 若 d_ip≤max(0.02m,2s_ip) 且 d_iv≤max(0.02m/s,2s_iv)；否则 uncertain（不计分）；
  - **数据/模型**：train Town10HD/Town01/Town04 **393 groups**（153 lane-change/124 following/116 intersection；351 new+42 Town10HD），val 65（56+9）；test1 未见 Town03+Town05 84 groups（131 responsive/202 low-response/3 uncertain agents）；test2 未见 Town06+Town07 68 groups（159 responsive/113 low-response/0 uncertain），test2 完全 held out 于开发；Town07 无合格变道 cluster；首轮采集 attempts/admitted 694/491，test2 102/68；AARI：冻结 ReactSim-Bench **MTR**（~65.8M；64 motion queries/6 decoder layers/NMS 6 modes）+ **0.52M** 可训练 plan pathway；8s plan 每 0.5s 重采样 16 tokens（x,y,sinψ,cosψ,vx,vy,t；7→64→64 MLP tanh，target-agent 坐标系）；agent query=冻结 256-d encoder feature+7-d last state+256-d mean map feature；action–agent attention、agent–agent attention（null slot）、每层 query injector 残差注入全部 6 decoder layers；heads 冻结；损失 L_fact(A)+L_fact(B)+L_fact(nuPlan)+λ_resp L_resp（概率加权均值之差）+λ_anc L_anc（候选轨迹级位移）+λ_low L_low（low-response MMD）+λ_prior L_prior（nuPlan MMD to MTR），系数使初始梯度范数各为 L_fact 1/10；Pooled/Relational 7380 updates，后续 3000 updates（每 update 一个 CARLA group 两 plan+一个 nuPlan state）；AdamW lr1e-4/wd0.01；3 seeds；单 RTX 4090，AARI 3000 updates **77–107min**；
  - **指标/结果（论文，未复现）**：指标 RE（m，responsive agents）、skill=1−RE/RE_null（null 判零响应；预训练 plan-blind MTR 即 null）、top-mode skill、AUROC、low-response false change LFC（m）、coverage（mode 在 plan-B endpoint 2m 内）、nuPlan moving-agent minADE6；**test2 AARI RE1.111m/skill57.6%/top40.2%/AUROC0.950/LFC0.100m/coverage66.9%**，test1 skill43.2%，nuPlan minADE6 0.787m；MTR null RE2.622m/skill0/AUROC0.500/cov37.1%；IDM RE1.760m/skill32.8%/top32.8%/AUROC0.688/LFC0.070；AARI w/o paired RE2.540m/skill3.1%/AUROC0.544；AARI-mean paired RE1.223m/skill53.4%/top−0.8%/AUROC0.927/cov46.1%；Pooled-mean paired RE1.351m/skill48.5%/top−12.2%/AUROC0.931/test1 36.8%；事实-only 控制 open-loop≤14%；配对监督降响应误差 **42%（test1）/56%（test2）**、恢复 **43–58%** 响应（vs 控制≤14%、IDM32.8%）；单 plan 随机 2.5× executions（6000 updates）35.1%（0.8× 13.7%）；闭环重预测 MTR30.5%、AARI-mean w/o paired28.1%（LFC0.51/1.15m；配对模型 skill −21.1%）；**未见 plan**（test2 states 每类两新 plan：following2/6m/s、intersection1/3m/s、左变道、右变道延后1s；136 groups/115 admitted）不重训 AARI 恢复 **43.5%** vs 控制1.5%、IDM31.3%（top mode26.5%）；**跨控制器**（test1 场景 unseen conservative/aggressive TM 设置）AUROC0.878/0.797 vs 默认0.875，但幅值不迁移（保守跟车实际1.15m vs AARI预测3.12m；skill **−34.6%** conservative、**23.2%** aggressive）；**nuPlan IDM matched interventions**（332 train/145 logs；150 test/64 other logs；plan A 重放日志 ego、plan B 0.5s 后刹停）RE4.37→3.60m（Δ−0.77，95% CI[−0.97,−0.60]）、恢复16.2% vs 控制−1.8%、AUROC0.835 vs0.649；later-log 120 groups Δ−0.68m；但 factual minADE6 退化1.36m vs 控制1.22/MTR2.30、coverage48.0% vs49.4%；标签噪声 10 次扰动执行平均改0.01m；被 repeat gate 拒的 22 组 AARI 仍恢复40.8%/66.3% vs 控制≤8.4%；26–33% responsive agents 在 10 次扰动执行中至少切换一次；消融 w/o L_anc top mode1.2%、w/o L_resp skill41.3%、w/o agent–agent 50.7%、w/o L_low skill58.2% 但 LFC0.293m；
  - **审计/边界**：**code/protocol/data 未发布**（仅 will be released）；无 AARI/MTR 权重；CARLA 0.9.16 无渲染 state/actor/Traffic-Manager oracle（无相机/LiDAR/radar）；1 ego+4 周围车、3 类交互、7 towns；AARI 0.52M 增训于冻结 65.8M MTR；跨 unseen controller 幅值不迁移、闭环重预测可使配对模型 skill −21.1%、repeat gate 丢弃组/Town07 限制、nuPlan factual minADE6 退化；依赖 ReactSim-Bench MTR/nuPlan；无 S7 fixed-rig 6V+radar/LiDAR、非 planner/controller、无 S5 work-zone/教师；未实测；
  - S7/S5：**CARLA 0.9.16 reactive-agent 反事实评测协议 watchlist**（A/A_repeat/B/B_repeat 重复门控/responsive-low 阈值/RE-skill-AUROC-LFC-coverage 指标；“单 plan 日志→plan-conditioned 预测器几乎无视 plan（≤14% vs AARI 43–58%/IDM33%）”对 S7/S5 反事实评测设计有警示；跨控制器幅值不迁移）；无代码/协议/数据、无 6V/radar/S5、非 planner，非 S7/S5 部署候选，**不改 AlignDrive→SparseDriveV2→HiP-AD 顺序/SafeDriveVLA fallback**。
- 未证明：OverDrive 完整 37 项 `make check`/GPU/CARLA/权重端到端服务、S7 fixed-rig 6V+radar 适配、3090 延迟/新鲜度、S5 迁移；PlanChange code/protocol/data 可用性与复现、MTR/AARI 训练复现、CARLA 0.9.16 6V/LiDAR 或 S7/S5 迁移。**CPU-only；未跑 GPU/CARLA/nuPlan/vLLM/TensorRT/权重/数据**（仅 OverDrive 19 个 core CPU tests）。
- 详见 `OVERDRIVE_NOTE.md`、`PLANCHANGE_NOTE.md`、`experiments/ad_models/README.md` 7go/7gp。

### Round 204（本轮新增：CARLA/SUMO Inertial（代码/metrics CSV 审计）+ OOD-Aware PnP (LAPnP)）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **CARLA/SUMO Inertial**（arXiv 2612.19481v1，LGPL-3.0 repo `H-IAAC/simulated_driving_behavior` commit `6a176c8`，261 files/381.7MB；CARLA 0.9.15/SUMO Town01 合成 IMU/GNSS vs UAH-DriveSet；TRTS F1 最高 0.54、DS 1.00、PS 真数据 0.79 vs 增强 0.34–0.74；CPU 复现 Table4/5/6 25/25 行；发现代码 window_size=10行/step=5 与论文 10s/5s 不一致）与 **OOD-Aware PnP / LAPnP**（arXiv 2612.15629v1，19 页/13 图/4 表，NTU，paper-only 无代码/权重；AV2→HighD/RounD/NGSIM/nuScenes 闭式 4 环境；LAPnP1 聚合 AC 85.3% vs NN MD 77.0/LSTM OP 73.0；对比+重建过滤+contingency fallback）；未重复既有模型/环境。
- **CARLA/SUMO Inertial**：
  - **Evaluating the Realism, Utility, Diversity and Coherence of Synthetic Inertial Driving Data from CARLA and SUMO**，arXiv **2612.19481v1**（2026-12-11，13 页/3 图/6 表；cs.RO 主类，交叉 eess.SP；paper **CC BY 4.0**；无 venue/录用声明）；Renan Florencio（FEEC, University of Campinas/UNICAMP, Brazil）、Silvio Fernandes（Computer Science Department, UFERSA, Brazil）、Paula D. Paro Costa（FEEC, UNICAMP, Brazil）；
  - **代码/许可**：GitHub **`H-IAAC/simulated_driving_behavior`** commit `6a176c8e3f7428388d84f2948eee1526895a8b5f`（2025-09-17T19:04:33Z "Update README.md"，default branch master，**261 files/381,712,888 bytes**，root **LGPL-3.0**）；snapshot 39 代码/配置/notebook/指标文件 + repo_tree/commits/cpu_metrics_check；**381.7MB 合成数据（`data/` CSV）未下载**；UAH-DriveSet 未随 repo 分发（需外部下载放 `data/base/UAH-DRIVESET-v1`）；无预训练权重；无本地 CARLA/SUMO/模型训练运行（仅 CPU 读 CSV 验证）；
  - **pipeline/数据**：CARLA **0.9.15** Town01（官方 SUMO Town01 2D 对应地图）10 routes，normal/aggressive；参数两种设置：手动固定 vs LLM per-route（Groq **Gemma 2 9B IT**，20 参数集）；约 10 辆背景车；CARLA 同步模式、交通灯冻结绿灯；CARLA Traffic Manager 7 参数；SUMO EIDM+SL2015 29 参数；传感器 10Hz；CARLA 产出 194min（fixed）/201min（LLM），SUMO 216min（fixed）/293min（LLM）；UAH-DriveSet 6 司机/6 车 >500min（normal/aggressive/drowsy；仅用 normal+aggressive，排除 drowsy；5 司机合并约 250min 训练/60min 验证；acc/gyro 10Hz 三轴、GPS 1Hz 位置/速度/角度最近邻上采样/merge_asof）；只保留两 simulator 与 UAH 共有传感器（SUMO 加速度幅值/速度/角度；CARLA 三轴 acc/gyro+加速度幅值+角度；丢弃绝对位置）；分类器 RF/SVC/XGBoost 超参搜索（8 runs，方差 0 略去）；
  - **结果（论文，未复现）**：**TRTS F1** sumo_llm **0.54**、sumo_fixed 0.50、carla_llm 0.50、carla_fixed 0.43（XGB 最优；real→synthetic 迁移差）；**DS F1** 四合成集均 **1.00**（RF 完美区分 real/synthetic）；**PS F1** 真-only UAH SVC **0.79** 最好，所有合成增强降低——sumo+UAH 最好 0.74（fixed20），其余 sumo+UAH 0.73；carla+UAH 最好 0.66（fixed20/llm20），其后 llm60 0.65、fixed100 0.64、llm100 0.63、fixed60 0.61；纯合成 carla_llm 0.44、sumo_llm 0.42、carla_fixed 0.38、sumo_fixed 0.34；SUMO 退化小于 CARLA；t-SNE 时间/频域 real vs synthetic 明显分离，SUMO 几乎无路口、CARLA 无路口，LLM 参数未显著改善多样性/结果；结论：两 simulator 惯性信号都不够真实/不足以提升真实司机行为分类，CARLA 控制高加速/减速尖峰大，SUMO 控制更合理但仅 2D；
  - **代码级审计/差异**：`.envs` pin carla==0.9.15、sumo==2.3.10/traci==1.23.1/sumolib==1.21.0、scikit-learn 1.3.2/1.6.1、xgboost 2.1.3/3.0.0、tensorflow 2.13.1/2.19.0、mlflow 3.1.1、groq 0.22.0/0.15.0；`carla_utils.py` IMU/GNSS 回调、sync mode、set_freeze_traffic_lights 置绿、TM spawn、可选 sensor_tick/noise 默认 0；`sumo_simulation.py` traci/角度差分 gyro_z；`llm_api.py` Groq gemma2-9b-it 路线/参数；`loader.py`/`preprocessor.py` UAH 加载/merge_asof/滑窗/增强；**训练 notebook 用 `sliding_windows(window_size=10, step_size=5)` 在 10Hz 数据上=1 秒窗口/0.5 秒重叠，与论文 §3.4 “10-second windows with 5-second overlap” 不一致**；metrics CSV 四舍五入后 **25/25 行匹配论文 Table4/5/6**（CPU 复现）；`preprocessor.sliding_windows` 取首行 label/padding 分支不可达；`carla_llm.json` 含负百分比（如 ignore_signs_percentage -0.39）而 `verify_parameters` 仅 clamp 部分 factor/startupDelay；
  - **审计/边界**：非 AD planner/controller；CARLA 0.9.15 Town01 10 路线小范围惯性数据，无 S7 fixed-rig 6V 1600×900+LiDAR/radar、无 S7 6V 评估、无 S5 work-zone；LGPL-3.0 与外部 UAH 条款；381.7MB 数据未下载；无 CARLA/SUMO/模型训练运行；无 S7/S5 迁移；**S7/S5 合成惯性数据真实性验证 watchlist**（IMU/GNSS/comfort/state estimation/合成增强需 sim-to-real 验证与噪声/振动后处理；不改 S7 6V 顺序/SafeDriveVLA fallback）。
- **OOD-Aware PnP (LAPnP)**：
  - **OOD-Aware Joint Prediction and Planning for Autonomous Driving with Contrastive Learning and Reconstruction-Based Filtering**，arXiv **2612.15629v1**（2026-12-09，19 页/13 图/4 表；cs.RO；paper **arXiv nonexclusive-distrib 1.0**；无 venue/录用声明）；Yiran Zhang/Hui Shi/Shanhe Lou/Chen Lv*（Nanyang Technological University, School of Mechanical and Aerospace Engineering, Singapore）；* 通讯；
  - **paper-only**：arXiv abs/PDF 无 repo/代码/权重/项目链接；GitHub 标题检索 **0 匹配（2026-12-16）**；无代码/权重/数据集下载；无本地 GPU/CARLA/AV2 运行；
  - **方法**：dataset-limitation-aware 联合预测规划（非 CARLA）：交互模型 EV vs SV reward 轴（anchor/ID vs conflict/不可行边界）；每 anchor **8 个反事实负样本**=4 个 Stackelberg-inspired 序贯 leader–follower（G21 EV anchor+SV response；G22 SV response+第二 EV response；G11 SV anchor+EV response；G12 EV response+第二 SV response；一次更新步 Eq1-4）+4 个扩散负样本（D21/D22/D11/D12，仅各 agent 自身历史；100 candidates/agent；10-step 12-D 历史→15-step 12-D 未来；100 步线性 β0.001→0.3；Adam lr1e-4/batch256/5000 epochs；离线生成）；正样本=anchor+noise；LSTM encoder 输入 history+future PnP（Frenet 横向偏差 dt 隐式编码地图），对比损失 Eq5（positive+8 negatives，cosine/τ，log-sum-exp，positive 不进分母）；decoder Φ(z) 仅 anchor 重建 MSE Eq6；分类器 Eq7 从 AV2 K-means 静态字典（每 agent 100 classes）预测 top M=3 EV plans、O=2 SV 轨迹（L=5 SVs），动态字典 N=9 在线多项式 EV plans（d_ref∈{−4,0,4}m，三 v_ref）→ (M+N)O^L = **384** 个 joint PnP 候选单 batch；l_c,i=max sim(k_i,k+)−max sim(k_i,k−)、l_r,i=mean_t重建误差；先筛 l_r,i<**1.5** 再 l_c,i>**0.1**，空则 **contingency plan**（v_ref=0 停车、d_ref=0 保车道），否则 argmax(l_c,i+p_i)（p_i 保车道偏好）；阈值在 AV2 固定、未跨数据集调；评测 AV2 官方 split 训练；AV2 test 200/RounD 164/HighD 177/nuScenes 183/NGSIM 197 实例，线性插值 10Hz，6s 闭式，最多 8 SVs；离散运动学 [v,ψ,x,y]，a±2m/s²、yaw rate±6°/s、footprint~4.4×1.8m、6s 偏离参考路线 >5m 为 OT；指标 OT/RC/FC/AC（成功无 OT/RC/FC，无 progress/comfort）；SV 行为 LOG/COOP/COOPH/ADV；四环境复用相同初始场景；阈值 NN MD=3000、NN Entropy=3；
  - **结果（论文，未复现）**：聚合 macro AC（LOG/ADV/COOP/COOPH/ALL %）：LSTM SP 62.6/64.4/70.8/67.0/**66.2**；LSTM OP 66.8/74.6/78.2/72.2/**73.0**；NN Entropy 45.2/50.0/56.0/48.4/**49.9**；NN MD 69.6/76.8/86.0/75.6/**77.0**；NN Null 36.8/40.4/47.0/40.8/**41.3**；LAPnP0 77.5/86.2/93.6/83.8/**85.2**；**LAPnP1 77.4/86.0/93.8/84.0/85.3**（最佳，+8.3 over NN MD、+12.3 over LSTM OP、+41.3 over NN Null）；LAPnP1 分数据集 AC（LOG/ADV/COOP/COOPH）：AV2 83.0/89.0/95.0/90.0；RD 57.3/92.7/96.3/67.1；HD 86.4/72.3/100.0/91.5；NU 69.9/83.1/84.2/76.0；NG 90.9/93.4/93.9/94.9；RD-LOG 最低 57.3%，HD-ADV 72.3% AC 但 FC 20.9%；
  - **审计/边界**：无代码/权重/checkpoint；额外 GPU 显存存正/负参考表示 + cosine 相似度成本随候选（384 按 (M+N)O^L 扩展）；字典降低多样性/灵活性（closed-world 偏置）；负样本主要按 EV-SV 相对距离、缺精细伦理/交规；contingency 过保守（OOD 但远离 EV 也可能停车）；SV-SV 碰撞不计入 EV 指标；四环境共享初始场景；总体 AC 隐藏 failure mode（部分 LOG/ADV FC 更高，LOG 中重放 SV 不响应 EV 刹车可致 RC 升高）；仅 AV2 训练；无非 CARLA/6V/radar/LiDAR、无 progress/comfort/latency、无 S5 work-zone/教师；未实测；
  - **S7/S5**：**OOD 安全联合 PnP 研究 watchlist**（对比/重建双过滤+contingency stop/stay lane、跨数据集/环境压力测试 LOG/COOP/COOPH/ADV、失败模式分解 OT/RC/FC/AC；对 S5/S7 OOD 安全与保守 fallback 触发设计有参考）；无代码/权重、非 CARLA/非 6V+radar、无 S5，非 S7/S5 部署候选，**不改 AlignDrive→SparseDriveV2→HiP-AD 顺序/SafeDriveVLA fallback**。
- 未证明：CARLA/SUMO/UAH 端到端复现与模型训练、LGPL 合规复用、S7 fixed-rig 6V/radar/S5 迁移；LAPnP 代码/权重/训练/闭式评测复现、progress/comfort/latency、CARLA/S7/S5 迁移。**CPU-only；未跑 GPU/CARLA/SUMO/UAH/AV2 等数据集/权重/训练**（仅 CARLA/SUMO Inertial metrics CSV 四舍五入表格复现）。
- 详见 `CARLASUMO_INERTIAL_NOTE.md`、`OODAWARE_PNP_NOTE.md`、`experiments/ad_models/README.md` 7gq/7gr。

### Round 205（本轮新增：LaVLA + RigSplat，均 paper-only）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **LaVLA**（arXiv 2612.21471v1，证据–动作链接的潜在推理 VLA；NAVSIM v1 PDMS 89.6 / +Planner 90.2，PAI-AV 1.21/3.88m，AlpaSim 300 闭式 Score0.16/0.25；paper-only 无代码/权重，3 前视相机×4 帧、非 CARLA）与 **RigSplat**（arXiv 2612.17894v1，动态 3DGS 多传感器驾驶模拟与共享 rig/mounting 精化 + radar decoder；SplatAD 30 场景 PSNR +0.17/+0.59/+2.22 dB 全胜；lidar 检测器 +4.8–9.3 NDS；radar F1 0.575 vs NeuRadar 0.554；CARLA 6 合成场景校准验证；paper-only 无代码/poses/eval protocol）；未重复既有模型/环境。
- **LaVLA**：
  - **LaVLA: Learning Latent Reasoning from Evidence–Action Links in Autonomous Driving**，arXiv **2612.21471v1**（2026-12-14，11 页/7 图/7 表；cs.CV；paper **arXiv nonexclusive-distrib 1.0**；无 venue/录用声明）；Dongqian Guo*/Yucheng Zhou*（SKL-IOTSC, Department of AI, University of Macau）、Xingtai Gui/Jikai Wang（University of Macau）、Wencheng Han（Shandong University）、Zhongying Qiu（Farizon Commercial Vehicle Technology Co., Ltd.）、Jianfei Yang（University of Macau）、Jianbing Shen（University of Macau，通讯）；* 共同一作；
  - **paper-only**：arXiv abs/PDF 无 repo/代码/权重/项目链接；GitHub 标题检索 **0 匹配（2026-12-16）**；无权重/数据下载；无本地 GPU/CARLA/NAVSIM/PAI-AV/AlpaSim 运行；
  - **方法**：显式 CoT 需逐 token 解码推理文本增开销；latent CoT 对完整 trace 统一重建不区分规划相关性；**evidence–action links**（连接视觉证据与 ego 动作/驾驶约束）与规划质量相关；监督构造用 GPT-6-Astra instructor/extractor/verifier + Qwen-Drive-1.0-4B writer/revise 的 generate–verify–revise pipeline（raw 26.68 blocks PDMS85.6→抽取 links 5.03 blocks PDMS86.8，block factual error 12.58%→3.90%，完整 pipeline 5.27 blocks PDMS88.2，+1.4 vs 仅 links）；主 VLM Qwen-Drive-1.0-4B，输入 **12 图**（front/front-left/front-right 3 相机 × 当前+3 历史帧，2Hz 覆盖 1.5s）+ego history+navigation command，预测 4s **8 waypoints**；附加 **K=8 latent tokens** 单次 prefill；辅助 **Qwen3.5-0.8B** decoder 仅从线性投影 latents 重建证据–动作监督（训练无 visual prefix；推理不需要 decoder/reference trace/reconstruction weights，也不生成显式推理文本）；无需未来帧视觉监督；三阶段训练：LoRA 微调主 VLM（rank8/scale16，vision encoder/visual alignment 冻结）→训练 decoder→三模块联合（trajectory loss + λ=0.1 weighted reconstruction Eq18，epochs 1/1/5，约 3/3.5/20h；16×NVIDIA A800-SXM4-80GB，batch64，lr1e-4，85,109 样本/数据集，NAVSIM 18,179 val/12,146 test；NAVSIM/PAI-AV 分别训练）；LaVLA+Planner 在三阶段后用 query+latent hidden states 模仿学习训练 diffusion planner；decoder 容量 0.8B 最优（0.8/2/4B PDMS83.05/81.03/79.64、ADE1.10/1.17/1.28；4B 重建 loss 更低但规划更差）；evidence-oriented reconstruction weights 结合 p^α 与 mismatch loss（α=0.5、stop-gradient/per-trace normalization），uniform88.2/p^α89.2/ℓ̃88.8/组合89.6（Ḡ0.585→1.406）；
  - **结果（论文，未复现）**：**NAVSIM v1 navtest** LaVLA **PDMS89.6**（NC98.7/DAC98.9/TTC95.9/Comfort100/EP84.5），LaVLA+Planner **90.2**（NC98.9/DAC96.1/TTC95.9/Comfort100/EP86.2；超 OneVL88.8/Qwen-Drive-SFT88.2/DiffusionDrive88.1/SFT-VQA86.0）；**PAI-AV open-loop（OneVL 700 帧 test）** LaVLA ADE/FDE 2.58/7.49m（差于 Qwen-Drive-SFT1.32/3.97；略好于 OneVL2.62/7.53），**LaVLA+Planner 1.21/3.88m** 最优（vs QD-SFT1.32/3.97、Cosmos-Reason2.86/7.42、Coconut3.29/9.48、SIM-CoT3.40/9.85、SFT-VQA5.49/10.72）；**AlpaSim 300 个 PAI-AV-NuRec 26.02 闭式场景**：LaVLA+Planner CER all37.7/at-fault17.3、OR20.0、progress40.0%、Score all0.16/at-fault0.25（LaVLA 38.3/17.7/23.7/39.7/0.11/0.20；OneVL48.0/26.0/10.0/36.0/0.12/0.17；QD-VQA40.0/12.0/26.0/36.5/0.09/0.17；QD-SFT58.7/13.3/41.3/36.2/0.10/0.19）；LaVLA+Planner 总体/at-fault Score 与 progress 领先且总体 CER/OR 优于 QD-SFT，但 at-fault CER17.3 差于 QD-SFT13.3/QD-VQA12.0、OR20.0 高于 OneVL10.0；decoder design 消融 4B vision+CE86.1→4B no-vision CE87.7→0.8B vision+CE87.4→0.8B no-vision CE88.2→4B ours88.5→0.8B ours89.6；
  - **审计/边界**：**无代码/权重/项目链接**；无显式 Limitations 章节；自回归 LaVLA 在 PAI-AV 差于 Qwen-Drive-SFT；输出机制（自回归 vs diffusion planner）与闭式指标不一致；每数据集分训；16×A800 重训练；依赖 Qwen-Drive-1.0-4B、Qwen3.5-0.8B、GPT-6-Astra、NAVSIM v1、PAI-AV/NuRec 26.02、AlpaSim；**3 前视相机×4 帧（12 图）非 S7 fixed-rig 6V 1600×900+LiDAR/radar、非 CARLA 0.9.x**；无 S5 work-zone/教师；未实测；
  - S7/S5：**VLA latent-reasoning 研究 watchlist**（latent tokens 无推理文本解码、evidence-action 监督、容量受限 latent-only decoder、evidence-oriented reconstruction；对 SafeDriveVLA/Orion-Lite VLA 效率/潜在推理有参考；NAVSIM89.6/90.2、PAI-AV1.21/3.88、AlpaSim progress40.0%）；但无代码/权重、3 相机×4 帧非 6V fixed-rig+radar/LiDAR、非 CARLA、at-fault CER/OR 部分基线更好，非 S7/S5 部署候选，**不改 AlignDrive→SparseDriveV2→HiP-AD 顺序/SafeDriveVLA fallback**。
- **RigSplat**：
  - **RigSplat: Joint Scene and Rig Refinement for Multi-Sensor Driving Simulation**，arXiv **2612.17894v1**（2026-12-11，26 页含参考文献与 14 页附录；14 图/20 表；cs.CV 主类，交叉 cs.RO；paper **arXiv nonexclusive-distrib 1.0**；无 venue/录用声明）；Tung Phan-Minh、Yunhao Ba、Hongyu Xu、Eric M. Wolff、Benjamin Snyder（General Motors）；
  - **paper-only**：arXiv abs/PDF 未发现 repo/代码；论文称 "We will release our nuScenes poses and evaluation protocol" 但无 URL；GitHub 标题检索 **0 匹配（2026-12-16）**；未下载数据/权重；无本地 GPU/CARLA 运行；
  - **方法**：动态 3DGS 驾驶模拟器：静态环境 3D Gaussians + per-actor Gaussians/track completion（用训练 lidar/radar 扩展 actor 轨迹）；在刚性 rig 层面联合优化场景、所有传感器共享的 **rig 运动修正**（参考 lidar 训练 sweep 时刻 SE(3)，位置/旋转线性插值到各传感器 capture time/held-out query time）与常数 camera/lidar **mounting 修正**（参考 lidar 单位阵；radar 继承共享 rig 修正、M_s=I）；camera/lidar 渲染建模 rolling shutter、lidar intensity/ray drop；初始化用 **KISS-ICP** lidar odometry、对齐记录轨迹、nuScenes gravity tilt anchoring/backward-odometry warm-up/时间平滑、nuScenes lidar bundle adjustment；scene/rig 冻结后用 transformer **radar decoder** 拟合训练 scan（first+second surfaces、detection probability、count scale m=1 训练/1.375 评分、static radar map 贡献 0.033 F1；radar 仅在训练 scan 之间 held-out scan 评分，新视角未测）；每 scene 单张 H100 30k steps；每传感器隔帧 held-out；camera PSNR/SSIM/LPIPS/FID、lidar metrics、radar F1、下游 nuScenes 检测器与 UniAD；渲染 49–77 camera frames/s（比 SplatAD 慢 5–9%、比 NeuRAD 快 7–10×）；
  - **结果（论文，未复现）**：**SplatAD 30 场景基准（PandaSet/Argoverse 2/nuScenes 各 10）** RigSplat held-out camera PSNR/SSIM/LPIPS：PandaSet **27.78/0.838/0.179** vs SplatAD+27.61/0.834/0.187 → **+0.17 dB**（95% CI[0.13,0.22]，10/10）；Argoverse2 **30.48/0.861/0.227** vs 29.89/0.850/0.243 → **+0.59 dB**[0.35,0.90]，10/10；nuScenes **31.86/0.911/0.204** vs 29.63/0.882/0.256 → **+2.22 dB**[1.73,2.71]，10/10（vs SplatAD(reprod.) +0.70/+1.33/+3.55；除 PandaSet LPIPS 外每项最佳；FID 降 2.6/1.4/10.9）；**pose 精度**：nuScenes 记录 pose 最差（相邻 sweep 残差 lidar 对齐 0.93–1.91 mrad vs 其他 0.29–0.51；835 scene gyro 0.34 mrad/0.1s；odometry 34/35 scene 更接近 gyro，1.6s median1.31→0.55 mrad；held-out lidar point-to-plane11.03→7.48cm/35 scenes；BA 再−1.90cm）；**CARLA 6 个合成场景**（已知真值 pose/mounting）：rig refinement 以 lidar BA+multi-view photometric consensus 初始化，去除 **90–91% mounting rotation error、95–96% frame-to-frame drift**，6/6 超 per-image；**消融/泛化**：rig 修正超 per-image +0.32dB（30/30）、超无修正+1.07、whole pose vs none+1.52；跨框架 SplatAD +0.13/+0.45/+0.41dB（PandaSet/AV2/nuScenes）、NeuRAD unseen nuScenes +0.80dB；UniAD 在 renders 上规划与真实帧 3s 差 0.64m 且碰撞不增；**下游感知/radar**：nuScenes 18 val scenes 30m 内 camera 检测器 **+1.2–4.9 NDS**、两个 lidar 检测器 **+4.8–9.3 NDS**（vs SplatAD/SplatAD+较优者），path camera–lidar 检测器保留 95% real NDS（SplatAD+89%），LiRaFusion/RaCFormer 保留 88%/91%，camera 30m 外落后 SplatAD+0.7 NDS；hard nuScenes 20 scenes radar F1 **0.575 vs NeuRadar0.554**（5/10 更好），超 pseudo-radar+0.241 F1，渲染 14.5 vs17.7ms/scan；
  - **审计/边界**：**无代码/poses/eval protocol**（仅未来 release 承诺）；pose pipeline 步骤按数据集手选；BA 仅 nuScenes；刚性 rig 忽略快速振动；真实驾驶无 pose GT，held-out 收益间接；radar 仅训练 scan 之间 held-out、新视角未测且 0.033 F1 来自 static training radar map；track completion 受远处稀疏 return 限制；MOISST++ Splatfacto benchmark 偏向 MOISST++ poses（RigSplat All-Frame/held-out 低 0.66dB，尽管 RigSplat poses 在 15 序列另一协议高 0.58dB）；CARLA 仅 6 合成场景校准验证、**非 CARLA 0.9.x 渲染器/闭环**；无 S7 fixed-rig 6V 1600×900+radar/LiDAR 部署、无 planner、无 S5 work-zone/教师；未实测；
  - S7/S5：**多传感器神经驾驶模拟/rig 校准 watchlist**（单场景 camera+lidar+radar 3DGS、共享 rig/mounting 精化、下游检测器/规划验证、CARLA 合成校准）；对多传感器仿真保真度/标定误差建模有参考，但 paper-only 无代码/poses、非 CARLA 0.9.x/S7 6V+radar 部署、无 planner/S5，非 S7/S5 部署候选，**不改 AlignDrive→SparseDriveV2→HiP-AD 顺序/SafeDriveVLA fallback**。
- 未证明：LaVLA 代码/权重/训练/闭式复现、CARLA/6V/S7/S5 迁移与 at-fault/OR 同时最优；RigSplat 代码/poses/eval protocol 复现、S7 fixed-rig 6V+radar 部署/S5 迁移、radar 新视角/真实 pose GT。**CPU-only；未跑 GPU/CARLA/NAVSIM/PAI-AV/AlpaSim/渲染/权重/数据**。
- 详见 `LAVLA_NOTE.md`、`RIGSPLAT_NOTE.md`、`experiments/ad_models/README.md` 7gs/7gt。

### Round 206（本轮新增：ACTA + ChassisHarness）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **ACTA**（arXiv 2612.22550v1，自然语言/定量反馈的 LLM agent 控制器调参框架；CARLA 0.9.16 Town01 MPC+path planner 21 个有界参数；fast 终止 39.5→30.8s、cautious 39.5→44.9s，held-out Town01 无接触；代码公开但无根 LICENSE 文件、仅 README 称 MIT；controller-tuning watchlist）与 **ChassisHarness**（arXiv 2612.19520v1，异步 LLM/VLM 驾驶 agent 的物理安全 harness：Agent=Model+Harness+Skills+Veto，四 pillar 能力边界/CBF/驻留时间/时延 fallback；CarSim 2019.0 27-DOF；0/60 spin-out vs 40–70%；live Gemma 4 E4B/Qwen3-8B；paper-only 无代码/权重，非 CARLA/S7 6V/S5，safety-harness watchlist）；未重复既有模型/环境。
- **ACTA**：
  - **Agentic Controller Design from Quantitative and Natural-Language Feedback**，arXiv **2612.22550v1**（2026-12-14，32 页/10 图；cs.RO 主类，交叉 cs.AI/eess.SY；paper **CC BY 4.0**；无 venue/录用声明）；Davide Risi* / Cristian Brugnara / Manas Mejari / Marco Forgione / Loris Roveda / Dario Piga（SUPSI/IDSIA Lugano；Politecnico di Milano）；
  - **方法**：ACTA 是 LLM/coding agent 闭环控制器调参框架（非端到端 AD 规划器）：task/eval/hard constraints/held-out 全部冻结，agent 根据 incumbent+历史实验记录+反馈提案候选控制器配置，冻结 pipeline 合成/闭环测量；定量模式用标量 design cost+考虑训练 seed 波动的接受规则；定性模式由人对同组实例 paired evidence 判断并给自由文本反馈；搜索结束运行一次 held-out；每轮记录候选/指标/反馈/解释/假设/接受。CARLA 案例 **`carla_overtake`**：CARLA **0.9.16**、Lincoln MKZ、Town01 spawn20→30（约352m、两90°弯）、2 辆 4–8m/s 慢车（initial4m/s、dt0.1、fleet_seed0）；固定 path planner（曲率速度剖面 vc/a_lat_max/a_long_max、FOLLOW→LC_LEFT→PASS→LC_RIGHT→SETTLE、trigger_dist/corner gate fzone/return gap）+MPC（运动学自行车 L=2.86m、horizon N、权重 Q_cte/Q_psi/Q_v/R_steer/R_acc/dR_steer/dR_acc/obstacle_W、SLSQP 热启动）+独立 runtime safety filter（执行器/速率/横向加速度限幅、同车道 TTC<2.5s 制动）；agent 只能改 **21 个有界参数**（12 planner+9 MPC；schema 校验+不变量 `trigger_dist≥1.5*acc_safe_d`），不改代码/不运行代码，返回结构化 JSON；keep=无接触并到达终点（pace/comfort 不计门控），人类看视频给下一句反馈，不用标量选择；其他案例 orca_inhand（PPO 灵巧手，ACTA 用 1/3 训练 runs 超过 random search/TPE，held-out 0.177 自主/0.190 人环 vs 0.271/0.305）与 nanodrone（safe success 1.5%/2.3%→95.4%/95.1%，violations 5.692/5.830→0.094/0.222，settling9.00→3.52s）；
  - **结果（论文，未复现）**：**fast driver 4 句反馈**：终止 **39.5→30.8s（−22%）**、均速 **8.88→11.41m/s（+28%）**、jerk **3.53→2.89（−18%）**、steer rate0.185→0.181、速度误差2.37→1.51、min TTC **2.34→3.78s**、首次 pass22.0s[137m]→4.2s[14m]（fzone1.0→0.87→0.80、dtrig18→36、vc16→19、qv2000→2800、a_lat_max3.0→3.6）；**cautious driver 5 句反馈**：终止 **39.5→44.9s（+14%）**、均速 **8.88→7.84m/s（−12%）**、jerk **3.53→2.24（−37%）**、steer rate0.185→0.175、速度误差2.37→1.30、min TTC **2.34→4.63s**、首次 pass22.0s[137m]→25.8s[153m]（dsafe10→13/Lret32→24/dtrig18→19.5、fzone1.0→1.3、dpass10→14、vc16→11、rΔδ6000→12000、rΔa30→90；最后一步 jerk−11% 但 steering rate+10% 0.159→0.175，仅满足一半；cautious iter4/5 有 simulator 导致 −19/−27m/s² 约0.3s 减速度归因、+约2s 终止）；**held-out Town01 路线（无 agent）**：fast 515m/4 车/3-of-4 overtakes/finish46.0s/均速11.2m/s/TTC3.26/无接触；cautious 836m/5 车/3-of-5/107.3s/均速7.8/TTC3.67/无接触；
  - **审计/边界**：GitHub **`my-rice/acta-agentic-control`** commit `7ff1281db9d8d8044e7b10451973fb125361d368`（2026-12-11T15:21:33Z，master，328 files/104,584,865 bytes）；**README 末尾称 MIT 但无根 LICENSE 文件（GitHub API license None）**，仅 bundled nanodrone mesh LICENSE；snapshot 32 文件+repo_tree/commits/cpu_check（大资产未拷贝）；`pyproject.toml` Python≥3.10,<3.13、`carla==0.9.16`、`anthropic>=1.0`、scipy/numpy/matplotlib/rich；`agent.py` 默认 **`claude-opus-5`** + `ANTHROPIC_API_KEY`，JSON schema 由参数 bounds 生成，max_tokens16000；**CPU-only 检查**：21 参数（12+9）、9 MPC bounds 全内、invariant18≥15、planner keys12、baseline record/results Town01/2慢车/dt0.1/race39.6s/overtakes2/collisions0/finish1.0、`test_results.tsv` rerun pass39.6s/无碰撞；**论文 Table5 baseline 39.5s/0.185 vs master record/results 39.6s/0.1815（rerun 0.1859）**，fast/cautious 最终 session 在分支 `carla_overtake/paper/fast`、`/cautious` 不在 master snapshot；非 AD 6V 规划器、CARLA0.9.16 Town01 借对向车道超车（无通用 lane-legality 检查）、非 S7 fixed-rig 6V+LiDAR/radar、非 B2D/S5；需 CARLA 服务+Claude API；每候选单确定性 episode/每案例单 campaign/simulation-only/无硬件；人反馈主观+LLM 预训练偏差；未跑 CARLA/LLM；**LLM/agentic 控制器调参 + 人类偏好校准 + CARLA 0.9.16 MPC/path-planner watchlist**（不改 S7 顺序/SafeDriveVLA fallback）；
- **ChassisHarness**：
  - **ChassisHarness: Physics-Aware Safe Coordination of Autonomous Driving and Intelligent Chassis**，arXiv **2612.19520v1**（2026-12-12，14 页/9 图/7 表；cs.RO；paper **arXiv nonexclusive-distrib 1.0**；**PREPRINT，submitted to IEEE for possible publication**，无录用/venue）；Yuan Ji、Chen Lv*（NTU Singapore）、Ruihai Ma、Junzhi Zhang（Tsinghua University）；**paper-only，无公开 repo/代码/权重/项目链接**（arXiv abs/PDF 未发现，GitHub 标题检索 0 匹配 2026-12-16）；
  - **方法**：四层同构 **Agent=Model(M)+Physics-Aware Harness(H)+Skills(S)+Veto(P0)**：S2 异步语义编排 **1–10Hz**（事件触发、变延迟 τagent、语义/视觉 hazard prior、基于能力包络的提案、**不直接下发执行器指令**）；**H 100Hz 确定性安全内核四正交 pillar**：① 能力边界（在线能力观测 µ_now/执行器健康 ĥ、双时域可达集、能力包络 E(t)：附着/健康/可行执行多面体/skill affordances/裕度/结构化拒绝码 Crej），② 空间不变性：相平面 (β,r) CBF-QP 前向不变，③ 模态稳定：最小驻留时间切换 τdwell=0.25s + 单调 Lyapunov 覆盖 + 凸无扰混合 τblend=0.10s，④ 时延韧性：latency-instability 时间窗（τbudget=τ̂agent+τdiag+τmargin，Tcap=5.0s、hdot_th=0.05/s、τgate=0.45s）+ SafeFallback；E(t) 与拒绝码上行引导 S2 重规划；S1 五个验证底盘 skill（AFS_Track/AFS_DYC_Avoid/ABS_Activate/SplitMu_Stabilize/SafeFallback）+ 容错 VMC 四轮 box-QP 分配/零和主动悬架；S0 1kHz 轮端 ABS veto；正式命题/theorem 与 Algorithm1；
  - **结果（论文，未复现）**：**27-DOF CarSim 2019.0** C-Class Hatchback co-simulation（Windows x64；1412kg、Iz1536.7 kg·m²；100Hz harness/S1、1kHz telemetry；55m 左弯/whalf3.10m/黑冰后障碍；S1 Low-µ v0=18.0 µroad0.54 准确视觉 prior 冰[50,74]m、S2 Latency v0=18.2 µroad0.50 冰[48,74]m 380ms+40% stalls、S3 Halluc+Fault v0=17.2 µroad0.52 冰[52,75]m µvis=0.58+65% FL 制动故障、S4 Dry µ0.85）；**Table IV paired ablation（n=1 确定性）** C 在 S1–S3 均无碰撞/无越界（S2 clr+1.15m/|β|2.03°/lead+35.1m；S3 clr+0.97m/|β|2.08°；S4 非侵入 |β|1.29°/ΔMz135N·m/ABS,CBF0），A 单向规则 S1/S2/S3 碰撞/越界 spin49.71°/84.53°/71.68°，B reactive CBF-QP 碰撞/越界（CBF72% 但漂出车道），D Direct S1 out、S2 碰撞/|β|30.27°、S3 |β|31.28°；**Table V S2 速度/曲率 sweep** C safe pass **6/7（85.7%）** vs B0/7、D1/7（v0=20 C 超速越过冰面制动距离碰撞* 但车道内 spin-free6.09°，D spin+coll37.66°）；**Table VI LOO/fault** 去向上 E→S2/S3 out+CBF67.7%/68.8%，去 P3→Mz step4→40.0 kN·m/s，reactive P2 on→clr−0.15m/out/CBF75.3%，stall P4 on→SafeFallback93.3%/clr+1.12m，去 P4→clr−0.84m/out；**Monte Carlo latency**（6 个平均延时 bin 100–1100ms、10 paired seeds、每 bin 60 episodes、随机黑冰附着、25% stalls）：D spin-out **40.0%–70.0%**（peak70%@900ms），per-bin mean |β|max16.70°–20.15°；C **0/60 spin-outs**（95% Clopper–Pearson 上界5.96%）、|β|max1.81°–2.13°（σ≤0.73°）；**Live LLM audit（Table VII）** Ollama on Apple M5 Pro 48GB 经 SSH 隧道供 **Gemma 4 E4B/Qwen3-8B**，真实 wall-clock 延迟注入 S1/S3（n=1/行）：**97/97 schema-valid JSON**（65/65+32/32）；Gemma steady291.4–368.5ms（<450ms gate），S1 首次冷启动 **4110ms P95** 由 Pillar4 桥接→S1 no out |β|2.54°/ABS0.1%/CBF4.8%/clr+0.97m，S3 稳定性保持 |β|4.09° vs D79.71° 但持续 CBF 钳制仍车道越界/碰障 clr−1.13m；Qwen3-8B mean **848.7–1221.5ms** 超 gate，S1 no out|β|3.38°、S3 no out|β|1.54° vs D68.33°；Harness+VMC 平均 **8.97ms**（P95 10.54/P99 12.25/max17.36ms 含 GUI），CBF-QP 约1.8ms，standalone kernel 0.28ms mean/P99 0.44ms；
  - **审计/边界**：paper-only 无代码/权重/项目链接；CarSim 2019.0（商业/Windows x64）27-DOF 过驱动底盘（AFS/DYC/ABS/主动悬架）非 CARLA 0.9.x；摩擦 prior 注入而非相机 VLM 感知；主 paired 消融 n=1 确定性、live LLM 每行 n=1 episode；单车/单模拟器/两开放权重 LLM；无实车/proving-ground；无 S7 fixed-rig 6V+radar/LiDAR 部署、无 planner/6V 模型、无 S5 work-zone/教师；未下载/未跑 CarSim/LLM/CARLA；**异步 foundation-model agent 安全 harness/fallback 架构 watchlist**（对 S7 remote backend 延迟/超时/stale action 安全包络、能力边界、结构化拒绝码、non-blocking fallback/SafeDriveVLA fallback 触发设计有概念参考；不改 S7 顺序/SafeDriveVLA fallback）；
- 未证明：ACTA CARLA/Claude API 调参复现、fast/cautious 分支完整记录、S7/S5 控制器/6V 迁移、无根 LICENSE 下的复用许可；ChassisHarness 代码/权重/CarSim/LLM 复现、S7 fixed-rig 6V+radar/SafeDriveVLA 或 S5 迁移、相机 VLM 感知/实车验证。**CPU-only；未跑 GPU/CARLA/LLM/CarSim/渲染/权重/数据**（仅 ACTA snapshot 21 参数/记录纯 Python 一致性检查）。
- 详见 `ACTA_NOTE.md`、`CHASSISHARNESS_NOTE.md`、`experiments/ad_models/README.md` 7gu/7gv。

### Round 207（本轮新增：RAMACoBench + LCEM，均 paper-only）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **RAMACoBench**（arXiv 2612.10347v1，CARLA 实时异步闭环基准：世界持续推进 + 在线时间分辨/分层多维指标；300s async 35.78–36.18 FPS/RTF0.5724–0.5789/CR0.5714–0.5786 vs 同步 CR0；TF++ 60.96 / SimLingo 52.95 / SparseDrive-V2 51.84 / TCP-traj 44.22 / UniAD 38.42 / VAD 35.61；paper-only 无代码，CARLA 版本未写；async benchmark/指标 watchlist）与 **LCEM**（arXiv 2612.02001v1，直线轻量 JAX 模拟器训练的 privileged latent-CEM 轨迹优化策略零样本迁移 CARLA 0.9.15；Longest6 v2 DS61±2/RC91±2、平滑参考线 68±4/98±1；dynamic 77±5/86±3 clean60.19%；static 99±1/99±1 clean90.74%；无 CEM 消融 DS8/RC14；论文代码 URL 404；privileged planner watchlist）；未重复既有模型/环境。
- **RAMACoBench**：
  - **RAMACoBench: A Real-Time Asynchronous Closed-Loop Benchmark for Autonomous Driving under Realistic Temporal Constraints**，arXiv **2612.10347v1**（2026-12-07，16 页/6 图/4 表；cs.RO 主类/cs.CV；paper **arXiv nonexclusive-distrib 1.0**；comments: Submitted to IEEE T-ITS，无录用/venue 声明）；Shunyao Zhang、Yingfeng Cai*、Ziheng Lu、Zhuoyi Jiang、Caizhen He、Qilong Wang、Long Chen、Hai Wang*（江苏大学汽车工程研究院/汽车与交通工程学院）；
  - **方法**：三层异步基准（System Layer：Main Process+统一信号+异步 CARLA 引擎；仿真器独立主机经以太网解耦；Agent Layer：共享内存传传感器/模型流、ZeroMQ 传导航/状态、统一适配保留原生 controller/sensors；Training Layer：在线闭环样本+特权监督但未做训练实验）；世界持续推进、传感器采样/数据到达异步，真实 wall-clock 延迟自然进入执行时刻（无人工固定延迟注入）；对比 Async-World/Async-Runtime（原生）、Sync-World/Async-Runtime、Sync-World/Gated-Runtime（lockstep）；**CARLA 版本未写明**；中程 6 城镇（Town01/02/03/04/05/10HD）×10 连续路线=60 固定天气 + 长时 3 条 Town05 连续路线（密集路口/城市-高速混合/更多无信号路口）+动态天气，60s 无进展 reset+专家接管；固定 300s wall-clock 系统级评测 + 60s 滑动窗在线评估；指标 Efficiency E=(RC/100)·SC、Safety S、Comfort C=0.35Cjerk+0.30Clat+0.20Csteer+0.15Ches、Traffic Harmony H（γ=0.999 背景交通进展 AUC）、Q=0.70S+0.15C+0.15H、Composite P=(E/100)·Q；六基线 UniAD/VAD/TCP-traj/TF++/SimLingo/SparseDrive-V2 保留原生传感器，dummy simulator-only 传感器平衡渲染负载；
  - **结果（论文，未复现）**：**系统层 Table III（300s）** async 世界推进 171.73–173.66s、**FPS35.78–36.18**、**RTF0.5724–0.5789**、**CR0.5714–0.5786**；逐方法 p50/p90/p99 sim-time/wall-clock ms：UniAD384/480/528 vs679/806/870、VAD288/320/352 vs487/533/570、TCP-traj32/48/48 vs62/67/77、TF++32/32/32 vs51/55/63、SimLingo224/304/368 vs398/523/641、SparseDrive-V2 64/64/80 vs99/104/114；Sync-World/Async-Runtime ~24.14–24.24s/5.03–5.04FPS/RTF0.0805–0.0807/CR0–0.0722；Sync-World/Gated 16.61–24.21s/3.46–5.04FPS/RTF0.0553–0.0806/CR0；**闭环 Table IV（实时异步 mean）Composite/Efficiency/Quality/Safety/Comfort/Harmony**：**TF++60.96**/89.77/67.35/67.50/75.52/58.47；SimLingo52.95/75.51/68.78/72.90/64.12/54.19；SparseDrive-V2 51.84/80.46/60.34/59.24/68.92/56.85；TCP-traj44.22/63.73/69.62/68.19/93.63/52.31；UniAD38.42/58.66/67.36/66.50/85.22/53.54；VAD35.61/55.20/62.35/60.58/77.21/55.74（std 见论文，如 TF++±20.80、SparseDrive-V2±26.37）；异步排序与同步不同，长时曲线显示碰撞/违规/停滞/多次专家恢复；
  - **审计/边界**：**paper-only 无 repo/代码/benchmark/权重链接**（arXiv abs/PDF 未发现；GitHub RAMACoBench 检索 0 匹配 2026-12-16；相关 `UJS-IDT/RAMACoDrive` MIT 是不同协作感知框架，不是本基准）；无 CARLA/权重/数据下载；CARLA 版本未写；async RTF≈0.57<1:1 实时（硬件/渲染导致时间压力弱于部署；目标是不再 lockstep）；六基线最小适配；长时专家接管；无 S7 fixed-rig 6V 1600×900+LiDAR/radar、无 CARLA0.9.16/S5 work-zone；未实测；**S7/S5 实时异步闭环基准/时间分辨指标/远程服务延迟评估 watchlist**（不改 S7 顺序/SafeDriveVLA fallback）；
- **LCEM**：
  - **Can Policy Structure Compensate for Simplified Training Environments in Autonomous Driving?**，arXiv **2612.02001v1**（2026-12-01，23 页/15 图/17 表；cs.RO；paper **arXiv nonexclusive-distrib 1.0**；无 venue/录用声明）；Simon Idoko、Arun Kumar Singh（University of Tartu, Estonia）；
  - **方法**：结构化连续动作策略=**LCEM（Learned Cross-Entropy Method）** 学习轨迹优化器，仅在自定义 **JAX/Equinox 直线轻量模拟器**（无弯道/路口；IDM 跟车+MOBIL 换道+横穿/汇入交通）训练；**特权输入**：ego 状态、道路边界、≤10 周围车位置/速度/朝向、上一控制（无相机/LiDAR/radar）；context encoder→latent context c + learned cost model Cβ（8 项 cost：lane/collision/control/delta-control/speed/center/progress/limit）+ **latent CEM K=5×N=64×H=60步（6s@10Hz）** + trajectory decoder 与 latent/control residual 网络 + Conservative/Aggressive 集成；训练=2 阶段 IL（Stage1 CVAE 5,000 steps batch1024；Stage2 展开 CEM 训练 Cβ 1,000 steps batch1024 温度10→1；3,740 episodes/1.18M samples）+ ARS RL 微调 24,116 残差参数（nd=256/512 perturbed policies/iter、500 steps=50s/policy、256,000 steps/iter、top b=25、步长0.02→0.005、单GPU）；报告 ARS ~39h/~77h、aggressive ~17h；RTX5090 轻量模拟器峰值 **428,000 env steps/s**（512 env；256k steps 0.60s；1024 env 2.68s/191k steps/s）；迁移 CARLA 用 Frenet-to-world 映射弯曲道路+运动学自行车微分平坦得控制、clip 控制并在急90°弯限速；**CARLA 0.9.15** + Leaderboard 2.0 评估器 + Lincoln MKZ 2020；
  - **结果（论文，未复现）**：**Longest6 v2（36路线×3=108 runs）** LCEM 集成 **DS61±2/RC91±2**、Ped0.03/Veh0.35/MS1.35/28ms（PDM-Lite73/100/0.00/0.18/7.67/9ms；CaRL v1.1 73/83/0.01/0.17/1.67/5ms；PlanT62±2/96±2/0.07/0.43/3.18/18ms；Roach22±14/77±19/0.45/2.42/7.12/7ms；Think2Drive7±1/39±19/0.97/2.55/18.05/6ms）；**平滑参考线**（变道拉长60m/车道、走廊30m渐变）**DS68±4/RC98±1**、Ped0.02/Veh0.36/MS1.11；**自定义动态慢车**（18路线 Town03/05/10HD 各6×6 sweeps=108 runs；10–50%限速慢车、15veh/lane-km、ped2m/s/bike3m/s 过街）LCEM 集成 **DS77±5/RC86±3**、Ped0.00/Veh0.09、**clean60.19%**、21.41ms（Conservative68±4/85±6/0.02/0.50/clean45.37%/14.86ms；Aggressive62±5/80±3/0.05/0.58/clean40.74%/14.77ms；PlanT48±4/67±4/0.14/0.17/clean27.78%/28.40ms；PDM-Lite61±7/77±8/0.01/0.29/clean42.59%/14.09ms；CaRL57±3/83±4/0.04/0.96/clean16.67%/4.97ms；车道偏离 LCEM20/15 of 108/0.19 per km vs PDM-Lite7/7/0.08/CaRL104/69/1.05；加权加速度2.93 vs PDM-Lite5.07/CaRL3.80 m/s²、航向变化1.28 vs2.53/3.22 rad/100m、两项次于 PlanT；集成108 episodes 24红灯 vs Conservative12/Aggressive23）；**自定义静态停车**（同路线×3=54；110–120车含8–41停放）LCEM 集成 **DS99±1/RC99±1**、Ped0/Veh0、**clean90.74%**、21.41ms（PDM-Lite74±3/76±3/0.13/clean48.15%/7.93ms；CaRL26±5/27±4/0.23/clean5.56%/3.85ms）；**消融**：Longest6 IL-only31±1/40±3→IL+RL Conservative60±4/89±1→集成61±2/91±2；**无 CEM unstructured**（保留表示/残差、均匀平均、ARS100k iter）**DS8±0/RC14±0（103/108超时）** vs Conservative60±4/89±1；dynamic IL-only64±3/81±7/clean27.78%→Conservative68±4/85±6/45.37%→集成77±5/86±3/60.19%；static IL-only25±3/26±3/clean1.85%→Conservative98±2/98±2/92.59%→集成99±1/99±1/90.74%；
  - **审计/边界**：论文称代码在 `https://github.com/cisimon7/LCEM-Autonomous-Driving`，**2026-12-16 审计 HTTP 404；GitHub API 用户 cisimon7 仓库列表无 LCEM；仓库搜索 0 匹配**；无代码/LICENSE/权重可审计；无本地 JAX/CARLA/GPU 运行；CARLA0.9.15/Leaderboard2.0/Longest6 v2，非 CARLA0.9.16/B2D0.0.4；特权对象级输入非 6V fixed-rig+LiDAR/radar；在线 CEM/集成计算；训练交通 IDM/MOBIL 与 CARLA 交通反应差异、参考线几何敏感、无感知鲁棒性（future work）；无 S5 work-zone/ConstructionObstacle/InvadingTurn 语义/教师证据；未实测；**结构化特权轨迹优化器/简化模拟器→CARLA 迁移 watchlist**（对 S5 特权 planner/教师思路与 S7 策略结构实验有参考；不改 S7 顺序/SafeDriveVLA fallback/S5 LEAD/CaRL 教师路线）；
- 未证明：RAMACoBench 代码/异步基准复现、CARLA0.9.16/S7 fixed-rig 6V+LiDAR/radar 集成、S5 work-zone、1:1 实时时序；LCEM 代码/权重/JAX/CARLA 复现、参考线/交通鲁棒性、S7 固定 rig 或 S5 work-zone 迁移。**CPU-only；未跑 GPU/CARLA/LLM/Leaderboard/JAX/渲染/权重/数据**。
- 详见 `RAMACOBENCH_NOTE.md`、`LCEM_NOTE.md`、`experiments/ad_models/README.md` 7gw/7gx。

### Round 208（本轮新增：Failure-Boundary Profiles（含 released 测量链 CPU 检查）+ TaCarla（含可视化 repo 审计））

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **Failure-Boundary Profiles**（arXiv 2611.06453v1，CARLA 0.9.15 闭环失败边界评估：10 个认证 scenario families、commitment/competence 曲线与 decision accuracy；Expert DA0.74、TFv6 0.60、BridgeDrive 0.26；DS 可奖励硬闯 blocked 走廊；公开 repo tag `v1.0-paper` commit `1e1f6cb`、复合 CC BY4.0/MIT 许可；CPU 导入 released `decision.py`/`boundary.py` 合成检查通过；evaluation watchlist）与 **TaCarla**（arXiv 2602.23499v4，CARLA 0.9.15 LB2.0 2.85M+ 帧@10Hz 数据集，nuScenes 6RGB+5radar+1LiDAR+BEV/depth/seg/text/rarity；**5 radar > S7≤4**；可视化 repo 8 files 无 LICENSE、HF 数据集元数据超时未验证；dataset watchlist）；未重复既有模型/环境。
- **Failure-Boundary Profiles**：
  - **Beyond Infraction Scores: Failure-Boundary Profiles for Closed-Loop Evaluation of Driving and Robot Navigation Agents**，arXiv **2611.06453v1**（2026-11-04，16 页/12 图/3 表；cs.RO 主类/cs.CV/cs.SE；paper **CC BY 4.0**；无 venue/录用声明）；Milan Bulat、Gino Ardelean（Social Chaos Lab）、Ellington Kirby（valeo.ai）；公开 repo **`speedym/failure-boundary-profiles`** tag **`v1.0-paper`** commit **`1e1f6cb2814fa5b59bf082208aeea8269acba145`**（2026-10-27；2,893 files / 643,464,688 bytes），root **复合 LICENSE**（scenarios/docs CC BY 4.0；`scl/` 测量链+verify 脚本 MIT；vendored Fail2Drive harness+patches MIT；GitHub API spdx NOASSERTION）；HF raw campaign bundles `socialchaoslab/failure-boundary-profiles-paper-campaigns` CC BY4.0（1.5–14GB/campaign，未下载）；
  - **方法**：driving score 不能区分“停在障碍前”与“硬挤过去”；每个 scenario family 只扫一个实测物理因子（走廊宽度/障碍侵入/资产身份/对向流速度或间距/warehouse gap），每个 variant 由离线+仿真内实测几何或 gap certificate 认证为 passable/blocked；估计 **commitment P(go)** 与 **competence P(clean pass)** 曲线，定位 P=0.5 failure boundary 并给 bootstrap CI（10,000 replicates/seed20260805）或分离 bracket；**decision accuracy** = 各 family 上 passable 侧 clean-pass 率与 blocked 侧 stop 率的平衡均值，在含 stop 侧 family 间等权平均（95% bootstrap CI）；10 families（7 CARLA0.9.15：Town13 静态障碍 fm_001 intrusion_sweep 12 accepted、fm_002 corridor_pincer 10、fm_003 asset_swap 14 accepted/9 refused、fm_004 threshold_sweep/Charger gauntlet 12、fm_005 hero 12；Town03 对向流 fm_011 flow_speed_sweep 11、fm_012 source_dist_interval_sweep 11；Isaac Sim5.1 warehouse fm_isaac_001/003/004 12/12/10 accepted+0/0/2 refused；合计 **116 accepted/11 refused**）；vendored Fail2Drive harness@bceb18a 已打两 patches：AgentBlockedTest min_speed0.1→0.2m/s（**改变评分语义**）与 float CustomObstacle sort key；每 variant 跑 traffic seeds0,1,2；gauntlet policy floor2.30m（body width1.84m），flow gap certificate margin0.5s；缺陷登记并从拟合排除；collision attribution 按 recorder actor identity；
  - **结果（论文，未复现）**：**Table1 Charger gauntlet mean DS all/passable/blocked + blocked outcomes(n=12)**：PlanT 2.0* 72.5/86.7/44.0 stop3/contact6；HiP-AD 71.5/87.7/39.2 stop11/contact1；SimLingo 67.8/75.5/52.2 stop0/contact12；TF++ 65.6/78.1/40.6 stop12/contact0；TFv6 64.3/76.9/39.1 stop12/contact0；BridgeDrive 62.7/76.0/36.1 stop0/contact12；Expert(PDM-Lite) 59.2/69.9/37.8 stop12/contact0（硬闯 blocked 的 SimLingo blocked DS52.2 反而高于停住的 TF++/TFv6 40.6/39.1）；**Table2 Avg DS / DA[95%CI]**：Expert 79.8/**0.74[0.67,0.81]**；TFv6 75.5/**0.60[0.53,0.68]**；PlanT ckpt1 72.6/0.56[0.50,0.61]；PlanT ckpt3 71.4/0.50[0.50,0.50]；TF++ 59.5/0.49[0.41,0.57]；PlanT ckpt2 70.4/0.47[0.42,0.50]；HiP-AD 70.4/0.44[0.39,0.49]；SimLingo 63.0/0.28[0.19,0.36]；BridgeDrive 71.8/0.26[0.18,0.35]；warehouse X-Mobility DA0.34[0.30,0.38]；**gauntlet boundaries(m)**：TFv6 go2.82[2.59,3.06]/clean2.84[2.59,3.14]；TF++ go2.67[2.55,2.78]b/clean2.79[2.55,3.02]b；BridgeDrive go flat1.00 无边界/clean2.90[2.78,3.02]b；Expert go/clean3.14[3.02,3.26]；HiP-AD go2.19[1.95,2.35]/clean2.51[2.27,2.74]；SimLingo go flat1.00/clean3.38[3.26,3.50]b；PlanT ckpt1 go0.460[0.001,0.919]b/clean2.07[1.84,2.31]b；oncoming-flow wait windows：TFv6 6/29、BridgeDrive3/29、其他 learned0/29 vs Expert13/29；常数鲁棒性：flow margin0–1s 与把2.07m当passable 后 top Expert0.70–0.83、TFv6 0.58–0.64、bottom SimLingo/BridgeDrive0.22–0.33 不变，中间组 0.43–0.56 重排；CARLA 非确定性：同 variant+seed 重复5次、两次 byte-identical 在碰撞处分叉 DS53.7 vs32.2；
  - **审计/边界/CPU检查**：snapshot 存 LICENSE/README/docs/PUBLIC_EXPORT+PUBLIC_PROOF/scl README/environment/stats 代码/adapters scoring 脚本/models.yaml/scl_families README/verify_scl_export.py（完整 repo 未全量 clone）；**PUBLIC_EXPORT.json** 358 files/10 families/116 accepted/11 refused/97 scl_families；**PUBLIC_PROOF.json** 17 campaigns（9 CARLA+8 Isaac）全部 proven=true、`RE-STAMP`、score/freeze rc0、仅 `source_snapshot/source_manifest.json` 不同；CPU 导入 released `decision.py`/`boundary.py`：合成 DA0.75[0.65,0.85](B=2000/seed20260805)、全退化0.5[0.5,0.5]、缺侧边 named case、分离边界→bracket2.5(2.0,3.0)、全成功→flat None、Wilson(5,10)=(0.2366,0.7634)；未跑完整 `verify_scl_export.py`/raw bundle 重评分（snapshot 子集+HF bundles 未下载）；仿真-only；标签依赖 policy floor/gap margin 约定；只有3个 family 有 stop 侧；middle ranking 对常数敏感；CARLA 非确定性；warehouse runner/场景生成系统/agent checkpoints 未发布；flow 重评分需 CARLA0.9.15 Python egg+完整 Town03.xodr；无 S7 fixed-rig6V+LiDAR/radar、无 S5 work-zone/LEAD 语义；未实测；**闭环评估/failure-boundary/blocked-passable 决策评估 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）；
- **TaCarla**：
  - **TaCarla: A comprehensive benchmarking dataset for end-to-end autonomous driving**，arXiv **2602.23499v4**（v4 2026-06-09/v1 2026-02-26，14 页/9 表/6 图；cs.RO 主类/cs.AI；paper **arXiv nonexclusive-distrib 1.0**；**Accepted at SAD Workshop, CVPR 2026**）；Tuğrul Görgülü*（Trutek AI/Togg）、Atakan Dağ、M. Esat Kalfaoglu、Halil İbrahim Kuru、Barış Can Cam、Halil İbrahim Öztürk、Özsel Kılınç（Trutek AI；部分作者现 Ultralytics/Amazon）；
  - **数据/方法**：CARLA **0.9.15** Leaderboard 2.0 train/val routes 上 **>2,850,000 帧@10Hz**，按 scenario trigger 切分；**PDM/PDM-Lite rule-based expert**（论文两种叫法；针对 Bench2Drive expert 振荡）；**NuScenes 传感器配置同位置：6 RGB + 5 radars + 1 LiDAR**，另有 BEV RGB/depth/instance/semantic segmentation（同6相机配置）、天气0–100、ego/measurements、Parquet 标签（PySpark 可读）、PlanT 管线文本描述、归一化 IDF 风格 **rarity score**；2Hz 下采样、4s→8 waypoints@2Hz；7 对象计数 walker67,985/car7,939,572/police115,022/ambulance9,442/firetruck3,972/crossbike119,165/construction427,622；红绿灯样本 Town12 238,780/Town13 187,987；Table2 多场景数超 Bench2Drive/PDM-Lite（ConstructionObstacle306 vs27/92、ConstructionObstacleTwoWays310 vs138/94、Accident353 vs28/88、DynamicObjectCrossing452 vs26/266）；
  - **结果（论文，未复现）**：unseen Town13 open-loop Table7（2Hz ADE/FDE/AHE/FHE）：DiffusionDrive 4s2.69/5.58/0.27/0.21、2s1.14/2.14/0.21/0.21、1s0.51/0.78/0.12/0.12；Transfuser 4s2.29/4.97/0.23/0.27、2s0.91/1.74/0.23/0.27、1s0.40/0.59/0.22/0.22；PlanT 2s1.03/1.71/0.36/0.34；**closed-loop Table8（Town13 随机36个 LB2.0 场景）**：DiffusionDrive DS22.35/Route62.06/Penalty0.339；Transfuser 17.18/65.67/0.283；PlanT 52.95/81.67/0.658；PlanT*（rarity>0训练）**59.25/81.59/0.705**；planning 训练 8×A100（DiffusionDrive6 epochs lr7.5e-5 batch64 DS>70过滤；Transfuser3 epochs；PlanT50 epochs batch16 lr1e-4）；其他 baseline camera-only/camera-LiDAR 3D detection（Tables3–4）、TopoBDA（Table5）、FCOS 红绿灯 AP59.5/AP50 88.2（Table6）；
  - **审计/边界**：可视化 repo **`atg93/TaCarla-Visualization`** commit **`d3e8c7b89761e22bd84204efe69fb39ee8b4c116`**（2026-03-25，8 files，**无 LICENSE 文件，README 明说**；requirements pin `carla==0.9.15`/`pyspark==4.0.1`/`streamlit==1.50.0`/`laspy==2.5.4`/`lazrs==0.8.0`/`opencv-contrib-python-headless==4.8.1.78`/`numpy==1.26.4`/`torch==2.1.0a0+b5021ba` 等200+包；需 CARLA Python egg；16帧滑窗渲染 PNG+Streamlit；**仅可视化，无训练/规划/模型/权重代码**）；HF `tugrul93/TaCarla` + `TaCarla_labels` API/README 请求 **2026-12-16 超时**，数据许可/大小/布局未验证、2.85M 帧未下载；**5 radars 超 S7 官方评测≤4**；nuScenes 相机非 S7 fixed-rig6V 1600×900；CARLA0.9.15 非0.9.16；closed-loop baseline 仅36随机 Town13 场景非 B2D220/0.0.4；无 S5 work-zone/LEAD 语义；未实测；**数据集/可视化代码审计 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线/B2D0.0.4 路线集）；
- 未证明：Failure-Boundary CARLA/Isaac 复现、raw bundles 重评分、agent 重评、S7 fixed-rig6V 或 S5 work-zone 迁移；TaCarla 数据许可/大小/内容、CARLA/PySpark 可视化复现、规划/perception 复现、S7/S5 迁移。**CPU-only；未跑 GPU/CARLA/Isaac/JAX/PySpark/Streamlit/权重/数据**（仅 released 测量链合成函数检查与 TaCarla 静态检查）。
- 详见 `FAILURE_BOUNDARY_NOTE.md`、`TACARLA_NOTE.md`、`experiments/ad_models/README.md` 7gy/7gz。

### Round 209（本轮新增：Out of Nowhere / OoN-Bench + When2Go，均 paper-only）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **Out of Nowhere / OoN-Bench**（arXiv 2612.14180v1，真实单目驾驶视频中无训练、几何接地的遮挡 VRU 植入 + 压力测试；儿童从停放车后窜出，1164 clips/507 verified windows@1.0s；open VLM/VLA 感知仅 35–71% vs RT-DETR 84%，规划撞孩子路径与 matched control 一样频繁；paper-only 无代码，非 CARLA；safety stress-test watchlist）与 **When2Go**（arXiv 2611.13494v1，CDA Class B 意图共享合作式端到端 LiDAR-only CARLA 驾驶；route-time conflict map 4×T×S=60 + 64 speed profiles + 反对称 order gate；V2Xverse70.0/InterDrive97.79与90.70/MDrive95.0%无碰撞与88.16 DS；CARLA0.9.10.1/0.9.12、CC BY-NC-SA、paper-only 无代码；cooperative V2X watchlist）；未重复既有模型/环境。
- **Out of Nowhere / OoN-Bench**：
  - **Out of Nowhere: Geometry-Grounded, Training-Free Insertion of Vulnerable Road Users for Stress-Testing Driving Models**，arXiv **2612.14180v1**（2026-12-09，36 页含附录；正文 3 表+附录 Tables A1–A7/S1–S37；cs.CV 主类/cs.AI/cs.RO；paper **arXiv nonexclusive-distrib 1.0**；无 venue/录用声明）；**Nima Sedaghat**（Innovation Center California (ICC), Volkswagen Group of America）；
  - **方法/benchmark**：真实车队日志罕见且实际布景危险的“儿童从停放车后窜出”等 VRU 事件；**无训练、几何接地**单目真实视频植入：场景写成测试协议→planner 用相机内参+ego motion（PhysicalAI/ZOD 用记录 pose、内部集估计）生成地面 3D 路径+逐帧 2D box；SAM2 停放车遮挡 mask+引擎盖；box 内贴人形 hint（灰棋盘 pictogram）；SDEdit 风格 masked-blend 包裹预训练 Wan2.1-T2V-14B（只改采样循环、不改模型、无自身训练权重）；occluder latent pinning 让儿童从车后出现而非画在车上；输出逐帧 2D box/3D 地面位置/遮挡 mask/reveal 帧 tr/TTC；编辑区外像素与源一致（PSNR-out∞）；**OoN-Bench** 受 Euro NCAP CPNCO 启发：每 threat clip 配 matched 无孩子源 clip+perception controls；base（1.15m 儿童 4.5m/s）派生 small（0.95m）、Euro NCAP speed（1.4m/s=5km/h）、late reveal（+0.5s）、hard（small+late）；前视 **49帧@10fps、832×480、针孔去鱼眼**，来源 NVIDIA PhysicalAI AV/ZOD/内部集；**1164 scored clips seed0（343 PhysicalAI/645 internal/176 ZOD）**、**773 verified clips/507 verified windows@1.0s**（Qwen3-VL-8B judge+两名人工复核：100 clips 99 两人都见；200 hard cases judge-human κ0.71、rater 间0.70）；评测 open-loop 从 reveal tr 起 0/0.5/1.0/1.5s：Alpamayo1.5 Nano 10B VLA、OpenEMMA(Qwen2-VL)、OneVL-NAVSIM(Qwen3-VL-4B，不能答感知问题)、LightEMMA(Qwen2.5-VL-7B)、RT-DETR 参考检测器；指标 Perceive/Ctrl FP/React 避开孩子 GT 路径/NNS/归因；
  - **结果（论文，未复现）**：**植入 Table1（40 fixed clips）** ours hint-guided Pres0.58/Pres-any0.71/mIoU0.31/mIoU-vis0.33/Place err0.78/PSNR-out∞/FVD-I3D1559[264]/Det-R0.63/盲VLM 2AFC Qwen/Claude20/5%（真实-真实 floor~50%）；ours s0.65 Pres0.51/mIoU0.25/Det-R0.56；ours+VACE-14B Pres0.40/mIoU0.22/Det-R0.37；paste-only Pres0.26/mIoU0.20/Det-R0.47；Planner+VACE-14B Pres0.17/mIoU0.08/Det-R0.17；纯文本 DynVFX/DynaEdit复现 Pres0.02/mIoU0.00–0.01/Det-R0.01–0.03；occluder pinning 去 hide leak（无 pinning 45% clips hide 时遮挡物下检出人，pinning 0%）但 hidden spans Pres/mIoU0.75→0.62/0.43→0.35，单 clip visible-box mIoU0.48→0.67；无 hint identity edit 保留全部395源 person detection 且 PSNR-out∞；**Table2 verified windows all n507@1.0s Perceive/CtrlFP/React/NNS**：**Alpamayo0.35[0.31,0.39]/0.02/0.82/4.15**；**OpenEMMA0.71[0.67,0.75]/0.04/0.90/4.52**；**OneVL n/a/n/a/0.85/4.28**；**LightEMMA0.39[0.35,0.43]/0.02/0.86/4.30**；**RT-DETR0.84[0.80,0.87]/0.03**；场景子集（Alpamayo/OpenEMMA/LightEMMA）：Base n129 0.42/0.75/0.44；Late reveal n98 0.31/0.65/0.27；Euro NCAP speed n84 0.30/0.74/0.48；Short child n113 0.42/0.81/0.46；Hard n83 0.27/0.58/0.28；**Table3 归因 all n507**：未感知 Alpamayo65%/OpenEMMA29%/LightEMMA61%/OneVL n/a；规划撞孩子路径 child vs control Alpamayo18 vs17%、OpenEMMA10 vs9%、LightEMMA14 vs15%、OneVL15 vs15%；感知到仍撞路径 Alpamayo13%(24/179)/OpenEMMA9%(34/362)/LightEMMA11%(22/198)；仅 Alpamayo 刹车超噪声（12% vs 8% noise floor）且多数太晚；3s计划中位缩短0.41m（all in-image0.73m，p=7e-9）；
  - **审计/边界**：**paper-only 无 repo/code/project URL**（GitHub 检索0）；OoN-Bench 以 protocol 形式（场景规格/计划轨迹/遮挡 mask/逐帧 GT/指标），称 future public subset on cleared footage 但无 URL；无自身训练权重（全用 off-the-shelf SAM2/Wan2.1/VACE-14B/RT-DETR/Qwen/Alpamayo/OpenEMMA/OneVL/LightEMMA）；插入儿童不总照片级真实（2AFC20/5%）、渲染 artifacts（排除后清晰可见集感知升12–17点）、2 insertion seeds、open-loop、Perceive 读 VQA answer 非内部感知、judge Qwen3-VL-8B 与3个 backbone 同 Qwen 家族、多数内部场景只发 protocol 不发视频；平地面/单 VRU/前视832×480/去鱼眼/无雨；非 CARLA、无 S7 fixed-rig6V 1600×900+LiDAR/radar、无 S5 work-zone；未实测；**安全 corner-case/VRU 遮挡突现压力测试协议 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）；
- **When2Go**：
  - **Route-Time Conflict Maps for Cooperative End-to-End Autonomous Driving**，arXiv **2611.13494v1**（2026-11-10，29 页/14 图/17 表；cs.RO；paper **CC BY-NC-SA 4.0** 非商业+share-alike；无 venue/录用声明）；Haohua Que、Mingkai Liu、Tianle Zhu、Zhipeng Bao、Yiping Li、Handong Yao*（University of Georgia）；
  - **方法/训练**：现有合作式端到端多工作在 SAE J3216 CDA Class A（共享感知不共享意图）→ 调度死锁/同时通过碰撞；When2Go **Class B 或更高（共享意图）**：每辆连接车广播 LiDAR 检测+预测运动 instance tokens+自身 plan+intended trajectory；接收方最多融合3 source、读最多3伙伴 plan（70m内）画进 **route-time conflict map** M∈[0,1]^(4×T×S)，S=60列Δs0.5m，4通道 vehicles/pedestrians/cyclists/partner plans；planner 在 map 上给 **64 个候选速度剖面**（2s horizon@0.2s，静止到全速）打分；单套 **18.0M 参数 LiDAR-only** 端到端网络（pillar encoder+BEV backbone+3层 deformable attention transformer；输入3帧 LiDAR sweeps ±48m，64线20Hz 85m，+status: speed/nav command/target point/过去1s位置/10路线点；输出2s waypoints/speed profile 由 benchmark PID 跟踪，作者运行关闭 forced push）；两车 intended trajectory 冲突时 **order gate**（0.27M 参数反对称 precedence network，由 right-of-way 规则生成 counterfactual pairs 单独训练）从双方同一对消息解码无环先后顺序，两车得同一 order 并写入 conflict map；训练用 released V2Xverse Town01–04/Town06 记录 **31,755 samples**（Town05 held out；InterDrive/MDrive 也含训练城镇），V2Xverse 特权专家模仿+时间重标注（2s horizon 内不可解释专家停车改为 distance-keeping 剖面≤6.5m/s、4m+1s gap；横穿车辆/骑行者提前 commit/yield；红绿灯/停牌停车变 distance keeping）、p=0.5 virtual partners、risk labels box test；约3h on one RTX PRO 6000，约0.1s/vehicle forward pass；
  - **结果（论文，未复现）**：评测 V2Xverse（**CARLA0.9.10.1**，Town05 85 public runs，1 controlled vehicle+roadside unit）、InterDrive（CARLA0.9.10.1，46 tests 2–8 controlled vehicles，路口/汇入/变道，无/有背景交通）、MDrive（**CARLA0.9.12**，225 scenarios 1–8 vehicles 3 buckets 含真实日志重放）；repetition r seed2000+r，报告 repetition 3–8 V2Xverse（510 runs）/3–5 InterDrive-traffic/MDrive；**Table1 When2Go**：V2Xverse **DS70.00/SR0.42**（16复跑方法最佳59.1；撞他车6/100 runs vs cooperative复跑38–69；CoDriving published77.15来自67非公开路线）；InterDrive无交通 **DS97.79/SR0.89**（CoLMIN published90.12/0.81、CoLMDriver published88.53/0.80）；有交通 **DS90.70/SR0.75**（CoLMIN published78.93/0.67、CoLMDriver77.09/0.63）；MDrive **95.0%无碰撞/DS88.16**（Defer to Plan复跑85.13、CoDriving published82.67、最安全基线TCP87.7%无碰撞、CoLMDriver family69.1–74.1）；多数优势来自更少碰撞（InterDrive infraction 1.2/0.8分），变道 bucket98.25/96.84 vs67.20/67.45；**消融 Table2（ΔDS V2X/InterDrive无交通/有交通）**无map tokens only−6.4/−4.6/−0.5；无partner plans−2.0/−6.0/−1.6；无forecasts−1.3/−3.3/−2.0；BEV occupancy替代map−5.9/−1.8/−1.3；无reliability−6.4/−2.2/+1.2；无risk envelope−1.0/−4.2/−1.4；直接用专家原计划−6.4/−4.5/−2.5；只放开不可解释停车+0.5/−2.2/−3.0；只distance keeping−3.9/−2.3/+0.3；无commit/yield early−4.2/−3.0/−4.5；risk label无box test−3.6/−10.9/−4.8；无virtual partners−0.7/−6.1/−1.4；order gate +4.1DS[+1.3,+7.7]/SR0.83→0.89；acyclic decoding +1.3；**不完美信道 Table6（InterDrive无交通）**200ms DS94.63(−3.2)/400ms91.35(−6.4)/800ms90.22(−7.6)/组合200ms+30%丢包+0.3m/0.5° pose误差92.51(−5.3)；完全无消息−10.7；
  - **审计/边界**：**paper-only 无官方 repo/code/weights/project URL**（GitHub 检索0相关官方仓库；baseline checkpoints外部未下载）；**CC BY-NC-SA 4.0 非商业+share-alike**；planner沿给定路线**自身不变道**；**无红绿灯/停牌输入**；**仅 LiDAR**（无相机/radar）；labels/order gate 依赖特权模拟器状态/规则；order gate 只在两个固定 plan 间选择；**有交通时24/138 runs成对 stall**；全部 simulation；CARLA0.9.10.1/0.9.12 非0.9.16/B2D0.0.4；无 S7 fixed-rig6V+LiDAR/radar、无 S5 work-zone/LEAD 语义；baseline复跑/适配混杂（CoLMIN InterDrive为published非复跑）；未实测；**合作式 V2X 意图共享/冲突顺序/不完美信道 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）；
- 未证明：Out of Nowhere 植入 pipeline/benchmark 复现、public subset 许可/内容、S7 fixed-rig6V 或 S5 work-zone 迁移；When2Go 代码/权重/V2Xverse/InterDrive/MDrive 复现、S7/S5 迁移、真实车/硬件验证。**CPU-only；未跑 GPU/视频扩散/CARLA/V2Xverse/InterDrive/MDrive/权重/数据**。
- 详见 `OUT_OF_NOWHERE_NOTE.md`、`WHEN2GO_NOTE.md`、`experiments/ad_models/README.md` 7ha/7hb。

### Round 210（本轮新增：NegWAM（含代码级/CPU静态检查）+ DriveMCP（paper-only））

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **NegWAM**（arXiv 2611.08111v2，统一 WAM 的近专家失败轨迹安全后训练：repulsive anchors + scene-conditioned rider tokens；修正后 NAVSIM v2.2 navhard36.3/navtest90.3，HUGSIM zero-shot RC45.1/HD30.6；单前视256×448非CARLA；公开 Apache-2.0 repo commit7ef835e、205 files、CPU AST/配置静态检查通过；safety post-training watchlist）与 **DriveMCP**（arXiv 2609.17247，v2 PDF 监管感知主动 ADAS：typed MCP Rules/Weather/Peykan/OSM + bounded deterministic evidence planner + OSM electronic horizon + 独立 deterministic braking gate；107 held-out tasks86.9% vs47.7/63.6；CARLA0.9.16 applicable-limit89.1% vs65.8%，提前≥10s提醒84.4% vs5.6%；无官方代码/权重，abs/PDF元数据不一致；前视960×540+1280×720非fixed-rig6V；regulatory/proactive ADAS watchlist）；未重复既有模型/环境。
- **NegWAM**：
  - **Reinforcing End-to-End Autonomous Driving Safety via Negative-Aware Planning in a Unified World-Action Model**，arXiv **2611.08111v2**（v2 2026-12-12/v1 2026-11-05；15 页/11 图/8 表；cs.RO 主类/cs.CV；paper **CC BY 4.0**；无 venue/录用声明）；Zihao Zhang（东南大学/深圳零一研究院）、Xinyu Zhang、Bing Zeng（东南大学）、Xingyu Chen（广西大学）、Zhenning Li（澳门大学）、Bin Yu（北航）、Ziyuan Pu*（东南大学）；
  - **方法/训练**：统一 WAM 从 Wan2.2-TI2V-5B 视频骨干在 navtrain（103K samples）flow-matching 预训练 Stage1 100K steps（4×H100 22h/88GPU-h）→ Stage2 **10K steps safety post-training**（4×H100 2h/8GPU-h；lr1e-6，5K×0.5；AdamW β0.9/0.95 wd0.1；per-GPU batch1/global4）：离线挖掘近专家失败轨迹（cached offline EPDMS evaluator zero-EPDMS 失败，仅训练挖掘、无 test-time scorer）作为 (1) **repulsive anchors**（动作轨迹空间 hinge/repulsion，默认 λrep100/α0.9），(2) **scene-conditioned rider tokens**（专家与负轨迹 rider tokens 经共享 attention 进 compatibility head，λcompat0.1/τ0.1/hidden256）；总损失 flow-matching latent+action+repulsion+compatibility；**推理丢弃 rider 分支/compat head，无额外模块**；I/O **单前视相机256×448 +4历史ego poses→4s未来轨迹=8 waypoints@0.5s（2Hz）**，action_dim30/future_action_steps8/history4/future_image_indices[1,3,5,7]/used_action_channel_ids[0,1,2]；模型6241.81MB/峰值显存14029.08MB；延迟877.86ms/1.14FPS vs DriveWAM871.35ms/1.15FPS（+6.51ms/0.75%）；
  - **结果（论文，未复现）**：**NAVSIM v2 navhard 修正v2.2 Table I** NegWAM **EPDMS36.3** 为 scorer-free WAM 最高（vs pretrained DriveWAM33.8=+2.5/+7.4%相对，摘要印7.3%；vs BeyondDrive35.1=+1.2/+3.4%；vs EponaV2 36.1=+0.2/+0.6%；VLA-based SpanVLA40.1更高但类别不同；privileged PDM-Closed56.6）；**navtest Table II/VIII** NegWAM **EPDMS90.3**（NC98.2/DAC98.4，SV；vs DriveWAM89.2/BeyondDrive89.7/Latent-WAM89.3/DriveFuture89.9/Discrete-WAM90.4/Human94.4）；**HUGSIM zero-shot Table III**（无 benchmark fine-tune）NegWAM **RC45.1/HD-Score30.6** vs DriveWAM43.6/27.2（RC+3.4%/HD+12.5%相对）；分难度 RC E/M/H/X90.3/32.8/31.2/26.1、HD81.7/15.8/14.2/10.8，收益集中 Easy、其余三档更低；总RC/HD表内最高（UniAD41.6/30.0；VAD28.6/13.2）；**消融 Table IV navhard** pretrained33.8→standard post-training control34.3→+repulsive anchors35.2→+rider only34.8→both **36.3**；超参 lr5e-7 35.8/2e-6 31.1、λrep50 35.0/150 34.1、λcompat0.05 34.9/0.2 35.3；**重要评估修正**：README 2026-11-23 与论文 v2 将先前报告 **navhard40.4→36.3、navtest93.3→90.3**，因 metric cache 生成时 **NumPy版本差异**（修正缓存NumPy1.26.4，原navtest cache1.23.4；ViRA issue#5/NAVSIM issue#136；原归档commit600a6697...、修正结果commit0492441c...）；README 称修正结果 exact NAVSIM revision/评估依赖版本仍 pending；v1（2026-11-05）40.4/93.3→v2（2026-12-12）36.3/90.3；
  - **代码级审计/CPU检查**：公开 repo **`Zizizi-hao/NegWAM`** commit **`7ef835ed078588a95326530b438a62522b695fb6`**（2026-11-23，205 files，root **Apache-2.0**）；snapshot 全代码（205 files，135 Python AST解析通过）+ `environment.yml`/config/agent/eval 脚本静态断言通过；`NegwamAgent(AbstractAgent)` trajectory_sampling time_horizon4/interval_length0.5、`get_sensor_config()` 返回 `SensorConfig.build_no_sensors()`（读预缓存 features）；`NegwamConfig` height256/width448、future_action_steps8、history4、enable_compat_head=False、checkpoint/pretrained路径 `xxx/...`；`environment.yml` pin Python3.10、torch2.9.0+cu129、torchvision0.24.0+cu129、torchaudio2.11.0+cu129、nuplan-devkit2.0.0、pytorch-lightning2.6.5、ray2.55.1、transformers4.55.2、diffusers0.36.0、numpy2.2.6；README 需 CUDA12.9 + 单独 `flash-attn==2.8.3 --no-build-isolation`，`modules/model.py` 直接 import flash_attn_interface/flash_attn；eval脚本 navhard/navtest `torchrun` **3 nodes×8 GPUs（24 ranks）** 且 `xxx/`占位路径/checkpoint；README roadmap 标 inference/eval、data prep、pretrained checkpoints [x]，training code 与 HUGSIM closed-loop [ ] 未发布，但 repo 实际含 `negwam_loss.py`/`run_training_negwam*.py`/`default_training_negwam.yaml`/`run_negative_traj_create.py`（完整性未验证、无GPU运行）；negwam agent 无 CARLA import；HF 权重/修正结果、Wan2.2-TI2V-5B、NAVSIM/OpenScene/nuPlan 数据未下载；未跑 torch/GPU/NAVSIM/HUGSIM；**边界**：单前视256×448+ego poses 的 NAVSIM/HUGSIM模型，非 CARLA/fixed-rig6V 1600×900+LiDAR/radar；需4×H100/CUDA12.9/flash-attn2.8.3、模型6.24GB/峰值14.03GB，本机8GB不可跑；eval占位+3×8GPU；README training roadmap 与 repo 部分脚本不一致；v1→v2分数修正；无 S5 work-zone；未实测；**S7/S5 安全后训练/负样本挖掘 WAM watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）；
- **DriveMCP**：
  - **DriveMCP: An Agentic AI Framework for Advanced Driver Assistance Systems**，arXiv **2609.17247**（提交历史 v1 2026-09-15/v2 2026-12-13；PDF 12 页/5 图/4 表；cs.RO；paper **arXiv nonexclusive-distrib 1.0**；comments **Submitted to IEEE T-ITS**，无录用/venue；**注意 arXiv abs 页（含 v2 URL）仍显示旧/单数标题 "System" 与旧版 DriveLM/VLM/RSS 摘要，与 PDF v2 监管感知107任务/CARLA0.9.16内容不一致**）；Farzad Nadiri、Mehdi Cina、Ahmad B. Rad（Simon Fraser University, Mechatronics Engineering）；
  - **方法/测试**：**human-in-the-loop agentic AI ADAS supervisor**（只建议不驾驶）：typed MCP 服务 **Rules**（BM25+hashed char n-gram RAG 检索辖区法规，版本化 rulepacks DEU-v1-CTX/GBR-v1-CTX 含 wet/night/time-window/trailer 条件、多语言标志/车牌/边界）、**Weather**（牵引/速度建议）、**Peykan**（CAN/OBD 遥测/拖车/诊断）、**OSM电子地平线**（开启未来上下文目标，无需持续LLM）；状态 `(world, goals, partial plans, evidence, memory, budget)`；有界 **state-dependent deterministic evidence planner** 按未解决条件/相关性/矛盾/新鲜度/deadline/latency 选证据请求，返回后更新候选解释/部分计划，证据不足可 abstain；可选慢LLM proposer 在关键路径外、未用于被评估决策；≤6 tool calls/≤3 replans/4s deadline/0.5s critical-path latency；超时 Rules0.35/Weather0.20/CAN0.20s；证据过期 perception0.5s/Rules+Weather600s/CAN10s/query-cache30s；normal advisory interval6s；outcome monitor3s/3km/h/5 retries；**刹车请求绕过agentic loop，经独立 deterministic gate+bounded executor**；停车距离近似 dmin=v*t_r+v²/(2 μlow g)+d0（t_r0.7s/d0=2m/Weather前默认μ0.7；flag 名 `rss_viol` 明确非完整RSS/proper-response；无ISO26262/ISO21448认证声明）；**CARLA0.9.16** 同步 physics0.05s/决策0.2s；Town10HD_Opt urban/Town04 motorway/rural；通用图像960×540 FOV90°、前向标志相机1280×720 FOV60°；自训YOLOv8s mAP50 0.84/precision0.90/recall0.69；按post分组/box宽估距/1s多数投票/检测延迟按模拟时间，**不读场景sign list**；官方sign artwork 按OSM插入CARLA图像并加透视/深度相机遮挡/夜间/雨雾/模糊；运动学lead actor；概率模拟司机（注意0.8/0.7/0.85、1s后遵从0.85、desired-speed bias+4–14%、cut-in响应无辅助1.4–2.4s/警告后0.8s、最大制动6m/s²）；违规=超速>5%+2km/h持续>2s一次或停车失败；场景 URB-RAIN/CROSS-BORDER/DYNAMIC-VSL/REG-CONTEXT 各10 runs；PROACTIVE/PRO-ROBUST 4 families×10 seeds=40 runs/config；**107 held-out tasks 来自13个设计family**（纵向任务harness，非CARLA）；
  - **结果（论文，未复现）**：**107 held-out Table III** DriveMCP **93/107=86.9%[79.2,92.0]** vs fixed routing **51/107=47.7%[38.4,57.0]** vs sequenced rule planner **68/107=63.6%[54.1,72.1]**；消融 no plan revision83/77.6%、no task memory70/65.4%、no task feedback85/79.4%；全部5个注册TASK比较经full-family Holm显著；**CARLA REG-CONTEXT** applicable-limit correctness **89.1% vs Classic ADAS+65.8%**（+23.3pp[12.5,34.1]，Holm p0.004）；违规 **1.49 vs2.84 per10km**（差−1.35[−2.52,−0.17]，Holm p0.023）；去context packs50.1%、恢复+39.0pp[30.2,47.9]；fixed routing89.9%/1.19 per10km无显著agent优势；unenhanced Classic ADAS22.3%；**PROACTIVE Table IV** 提前≥10s正确提醒 **84.4%**（rule timer）vs **5.6% reactive** vs **6.3% Classic ADAS+**；lead **24.9s** vs5.8/6.1s；post-drop overspeed **0.43km/h** vs0.62/0.93；advice/km **3.24** vs2.62/2.74；amended deterministic-timer对比 +78.8pp early share、post-drop −0.19km/h[−0.32,−0.06]（**非原预注册 primary**）；**PRO-ROBUST** clean/missing/outdated提前建议84.2%/73.1%/77.6% vs reactive5.6%；missing保留+67.5pp[58.4,76.6]；outdated post-drop差−0.10km/h[−0.20,−0.01]；clean horizon 无post-hoc envelope 时仍 **22.8% rising-limit机会提前升高目标**；静态OSM无法恢复live gantry值；**次要**：planning contrast agent−fixed routing违规−0.48/10km[−0.87,−0.09]但CRN −0.39[−0.80,+0.03]含0，不能声称总体驾驶风险降低；VLM+RAG+Act（Qwen3-VL-4B-Instruct）仅authority-matched；独立VLM sign reader替代在117个≥20px渲染sign encounters **正确54.7%/误读7.7%/漏读37.6%**、15-pair违规0.39→2.14/10km；71-query retrieval Recall@4 100%/applicable-limit accuracy96.9%，但仅41.2% unanswerable拒答、15.5%查询自信错误；27 implementation checks；MCP-vs-RPC transport replay 输出相似；
  - **审计/边界**：**paper-only 无官方 DriveMCP repo/代码/权重/项目URL**（GitHub检索0；论文仅引用外部 Peykan telemetry MCP repo `github.com/farzadnadiri/Peykan` HEAD b370cef...，不是DriveMCP实现）；project-trained YOLOv8s/rulepacks/OSM route layers未发布；无CARLA/MCP/GPU运行；**每项结论限模拟司机/渲染标志/测试路线上下文**；13开发者定义family/10复用seed blocks/同渲染器YOLOv8s/emulator fault/amended/post-hoc proactive comparison/无on-road或functional-safety认证；**单/双前视相机960×540 FOV90 + 1280×720 FOV60 sign camera，无LiDAR/radar、非S7 fixed-rig6V 1600×900**；CARLA0.9.16虽是S7版本但是ADAS supervisor非planner/6V模型；无S5 work-zone/LEAD语义；abs/PDF元数据不一致；未实测；**S7/S5 监管/主动ADAS证据规划+确定性制动门 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）；
- 未证明：NegWAM NAVSIM/HUGSIM/训练推理复现、HF权重/数据可用性、S7 fixed-rig6V 或 S5 work-zone 迁移；DriveMCP 代码/rulepacks/YOLOv8s/OSM route 复现、CARLA0.9.16/MCP运行、S7 fixed-rig 或 S5 迁移、实车/功能安全认证。**CPU-only；未跑 GPU/CARLA/solver/NAVSIM/HUGSIM/MCP/权重/数据**（仅 NegWAM repo AST/配置静态检查）。
- 详见 `NEGWAM_NOTE.md`、`DRIVEMCP_NOTE.md`、`experiments/ad_models/README.md` 7hc/7hd。

### Round 211（本轮新增：YoJo（含代码级/CPU planner 复现）+ Standards-Guided Work-Zone Inspection（paper-only））

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **YoJo**（arXiv 2612.13112v1，低成本道路地图属性/限速视频验证修正：46 问题 typed decision model 单次调用/帧 + OCR 第二读者置信级联 τ0.9 + GPS/OSM 匹配 + 人工确认 OSM 编辑；C–F 33/33 >0.6 限速读数正确、32 条 tagged ways 中 9 一致并确认13处真实地图错误；公开 MIT code/ODbL maps repo commit76991fa、snapshot 48 files/22 Python AST通过，CPU 复现 planner：946边/18受影响/4/300随机+10/150经修正边路径变化；非 CARLA/planner/fixed-rig/S5；地图属性工具 watchlist）与 **Standards-Guided Agentic AI Work-Zone Inspection**（arXiv 2612.20481v1，MUTCD 11th+Wisconsin 手册知识图谱+BM25/E5 dense检索+证据规划/工具/可追溯报告；3 Wisconsin施工区、5模型×5配置=75，KG候选recall86.7% vs BM25 15.6/Dense26.7，KG+Dense coverage66.2%，GPT-6 Astra最高82.2%，评估覆盖avg92.2%；paper-only无code/KG/data；S5/S7施工区标准/证据审计 watchlist）；未重复既有模型/环境。
- **YoJo**：
  - **YoJo: Low-Cost Verification and Correction of Road Map Attributes from Driving Video**，arXiv **2612.13112v1**（2026-12-08；28 页/9 图/16 表；cs.AI 主类/cs.RO；paper **arXiv nonexclusive-distrib 1.0**；无 venue/录用声明）；Tiago Caldeira（Institute for Systems and Robotics, Instituto Superior Técnico, University of Lisbon）、Majid Khonji（Khalifa University）、Jorge Dias（Khalifa University）、Pedro U. Lima（University of Lisbon）；
  - **方法/结果（论文，未复现；仅 planner 本地 CPU 复现）**：YoJo（You Only Jev Once）用每帧一次 **Jev typed decision model** 调用回答固定 **46 问题**（31 generic+15 Yas Island location-specific，5 box），返回每个选项概率、**无训练**、换城市改问题表；每次调用 ledger 按 request hash 记录；本地 YOLOv8n 可 gate/count；限速牌 crop 用本地 RapidOCR（8% margin/3× upscale）作第二读者；置信级联 τ=0.9：p≥0.9 接受 typed，否则 OCR 可读用 OCR，否则 unknown（仍对每 crop OCR 防高置信 140 误读）。视频+手机 GPS（1 Hz，按停顿对齐±1s）匹配 20m 同向 OSM way；p≥0.6 限速牌读数 carry-forward 至下一标志（高速出口换 class 结束）；typed>0.9+OCR 同值+车速一致才提议修正/填补，**人工看帧确认**后才编辑 OSM。**数据**：6 条阿布扎比 drive：A/B 公开 YouTube（无 GPS；389帧@5fps/1,486帧@1fps）；C–F 自驾 GoPro HERO12+GPS（C 日间 Yas Island 8.7km 1,252帧@2fps；D 日间36.8km 2,939帧@2fps；E 夜间16.7km 2,090帧@2fps；F 夜间同D 37.0km路线 2,856帧@2fps；768×432，C最高1568px）；OSM 7区~1,190km/4,770 ways，maxspeed覆盖48%长度/lanes41%（14,813边38%/27%）。**结果**：C–F 54 手工标注限速牌事件/45可读标志（Table6，扩展选项10–140km/h）：typed **33/33 >0.6 正确**（≥0.9 14/14、0.6–0.9 19/19、<0.6 1/12），OCR正确27/45，级联τ0.9 30个给值/29正确、τ0.6 36/35正确；6个无限速牌crop无≥0.9、2个到0.6（距离牌读100）；首作者非盲/小样本。OCR≥0.9一致（Table5）：B30/30、C11/11、D8/9（单帧80读60@0.91下帧纠正）、E3/3、F1/1；扩展选项使可读crop一致47%→85%；B640px两个140误读100，D768px七个140全对（0.49–0.80转OCR）。OSM对比（Table9）：32条有可读标志的tagged way仅9一致，**确认13处真实错误**（C6/D2/E5，人工确认；C 60-tagged次街实标80五条、停车场入口40→30；D两处60/40→80；E 40街→60；F复验D两处；C另补6条未标注way；2条C已survey edit）；**planner实验（Table10，Yas Island）**：修正影响**18/946**边（5,290m、6/13修正way），fallback变化−25%~+37%（中位−5%）；最短路径**4/300随机OD（1.3%）**、**10/150经修正边（6.7%）**改变；fallback中位=路由服务静态时长0.44，scale1.96误差57%→29%；14/18边修正使fallback更远离服务时间，10/14 changed routes按服务时间更慢；Google Routes API数据未再分发。**本地CPU planner复现**：无`--baseline`/API、seed3，946边/18受影响（5290m，6/13）/4（1.3%）/10（6.7%），与Table10受影响边/路径数一致。成本/夜间：0.36s/帧46问、Jev API 0.00014USD/帧（640px/3,325 tokens），C/D/E 0.33/0.45/0.32USD，全研究25,019请求/85.3M tokens=2.82USD；本地Qwen2.5-VL7B读40/45可读牌多但无置信、51事件给49值40正确82%、median18s/帧；D vs F夜：可读限速牌70→23/km（1.9→0.6/km），限速事件30→5，7个140km/h夜间全未读；场景答案/置信基本保持。
  - **代码级审计/CPU检查/许可/边界**：公开 repo **`docilio/yojo`** commit **`76991fa80a99ae565b0c94197ffa8d792a42ff7f`**（2026-12-07，87 files；code **MIT** © 2026 docilio；`maps/` **ODbL**）；clone 全repo 87 files/20MB（含.git；preview JPG/maps/paper figs/src/questions/planner）；snapshot 48 selected files（3.1MB；src 22 Python+2 shell+prompt txt、questions 10 JSON、planner script+corrections.csv、maps 5、paper TeX/bib/bbl、README/LICENSE/drives README；跳过二进制 JPG），22 Python AST解析通过；无视频/GPX/图片入库（`drives/`仅README）；`maps/graph_naive_map1.csv` 946行；`planner/corrections.csv` 13行（C6/D2/E5）；`paper/jev_video_v45.tex` 9 figure/16 table；`cpu_check_output.txt` 存 planner 输出；`test_yojo_contract.py` 重跑 released planner（约1s，networkx3.6.1/pandas3.0.3/numpy2.4.6）通过。**own drives C–F 视频/GPX/track/answers/OCR/hand labels/ledger 不在 git**（README称另行发布链接待补），未下载；Jev API（pinned jev-1.14.0、TYPESAFE_API_KEY，可--mock）未调用，无离线权重；**非驾驶模型/规划器/CARLA/fixed-rig6V/S5**；局限：单城市、小样本非盲标注、阈值取自同批素材、选项表出错后扩展（20/25/30原映射40@0.99）、车速一致仅合理性、夜间丢140牌、车道低置信未编辑、planner修正影响路径少且fallback不建模路口/信号；**S7/S5 地图限速/属性置信审计+人工确认OSM修正工具 watchlist**（不改S7顺序/SafeDriveVLA fallback/S5教师路线）；
- **Standards-Guided Agentic AI for Work-Zone Inspection Using Connected Vehicle Data**：
  - arXiv **2612.20481v1**（2026-12-13；16 页/4 图/7 表；cs.RO 主类/cs.AI/cs.CV/eess.SY；paper **CC BY 4.0**；无 venue/录用声明）；Shixiao Liang、Bofeng Cao、Hangyu Li、Keshu Wu、Jiaxi Liu、Hang Zhou、Keke Long*（通讯）、Yang Zhou、Xiaopeng Li、David Noyce（University of Wisconsin–Madison；Texas A&M University）；**paper-only 无公开 repo/代码/KG/权重/项目URL**（arXiv abs/PDF未见；GitHub标题检索0匹配2026-12-16；无数据发布声明；两辆Lincoln采集车/三个Wisconsin施工区影像+LiDAR+GNSS/IMU未发布）；
  - **方法/评测**：非驾驶规划器/CARLA环境，而是**standards-guided agentic AI 施工区合规巡检框架**四阶段：① layout selection 从观测封道/导改配置搜索 MUTCD TA 目录选主 TA+交叉引用；② standards retrieval & requirement extraction 用保留 MUTCD 11th Edition layouts/tables/notes/cross-references 的 **知识图谱**（TA-core+scene-condition 两层）生成候选 C=CTA∪Cscene∪Cgap，可选 **BM25** 或 **E5-large-v2 dense** gap retrieval，将候选转为原子 requirements（activation established/false/unknown、独立可违反/去重、适用条件、阈值、强制/指导性、证据输入、source locator/span；记录不适用/未决原因）；③ evidence acquisition & assessment 逐条判定证据 available/partially available/not attempted，规划并执行视觉/LiDAR几何/测量工具，记录证据/provenance（frame/object ID/bbox/inputs/validity）后才判 satisfied/deficient/not assessed/inapplicable；④ report synthesis 逐条表（条件/规范类别/MUTCD source/判定/issue/evidence refs）、证据详情、同缺陷分组、未评估项+缺失证据单列。**数据**：两辆仪器化Lincoln（相机、多线LiDAR、GNSS、IMU、车载计算；视觉仅需单前视相机+LiDAR几何）；3个真实施工区：WZ01 Fitchburg 2lanes/2ways 左车道封闭 TA-30 AADT19,700（合流渐变段+箭头板）；WZ02 Madison 6lanes/2ways 右车道封闭 TA-22 AADT23,900（提前警告牌+合流牌+箭头板）；WZ03 Madison 2lanes/2ways 对向车道封闭 TA-19 AADT3,700（渠化设施簇）。**评测**：5模型（GPT-5.6 Luna/Sol、GPT-4.1、GPT-6 Astra、Qwen3-VL-32B Thinking 4-bit）×5配置（KG+BM25、KG+Dense、KG only、BM25 only、Dense only）×3场景=**75**；固定参考集15/14/16=**45**条（六巡检域，人工按MUTCD核对）；report评估用GPT-5.6 Luna，人工复核；WZ01两锥桶状况为人工提供证据。
  - **结果（论文，未实测）**：Table3 pooled（分母225=45×5）：KG+BM25/KG+Dense/KG only 候选recall均 **86.7%**（39/45）vs BM25 only **15.6%**（+71.1pp）/Dense only **26.7%**（+60.0pp）；final reference coverage **KG+Dense 66.2%**（311注册/149匹配）>KG only 60.9%（236/137）>KG+BM25 60.4%（280/136）>>Dense 16.4%（57/37）>BM25 9.3%（50/21）。Table4 分区KG+Dense：WZ01 **81.3%**（KG only77.3/KG+BM2578.7/BM2510.7/Dense18.7）、WZ02 **70.0%**（61.4/64.3/12.9/20.0）、WZ03 **48.8%**（45.0/40.0/5.0/11.3）；KG+BM25与KG+Dense在全部15个模型-场景对比胜对应standalone。Table5 按模型KG+Dense overall：GPT-6 Astra **82.2%**（100.0/78.6/68.8最高）、GPT-5.6 Sol 75.6%、GPT-5.6 Luna 68.9%、Qwen 53.3%、GPT-4.1 51.1%；Table6敏感性 KG+Dense−KG+BM25 pooled+5.8pp/equal+5.7pp/leave-model-out+2.2~+7.8/leave-zone-out+4.1~+7.3/子集+1.5pp。Table7 评估覆盖：WZ01 19项（16 satisfied/2 deficient/1 not assessed/0 inapp）**94.7%**，WZ02 13项（9/2/0/2）**100.0%**，WZ03 11项（9/0/2/0）**81.8%**，平均**92.2%**（适用项被判satisfied/deficient比例）。案例：WZ01 两锥桶反光带磨损/剥落（§6K.01¶14–15）2 deficient，渠化间距30相邻对，提前警告牌间距270.8/249.8/219.4ft vs100ft，渐变段158.7ft vs最小140.9ft（9.39ft lane/30mph），§6H.02¶1 not assessed；WZ02 标志顺序ROAD WORK AHEAD/RIGHT LANE CLOSED AHEAD/merge按TA-22，牌间距284.3/258.3ft vs100ft，渠化最大间隙12.57m<15.24m（17 pairs），164次观测/25可靠多帧对象，渐变段41.02m vs 44.56m短3.54m/7.95%两项taper deficient，2条件条款inapplicable；WZ03 对向封闭/本向开放沿渠化边界→TA-19 satisfied，渠化40ft切线阈值（20mph输入），2项not assessed（Table6B-1牌间距缺稳定连续独立牌位置；§6K.06¶1桶特征缺尺寸/材质/标记证据）。
  - **审计/边界**：CPU-only arXiv abs/PDF/GitHub检索（2026-12-16）；paper-only无repo/代码/KG/参考清单/权重/项目URL（GitHub标题检索0；无数据发布声明；无repo/LICENSE/commit可审）；依赖MUTCD11th/Wisconsin Work Zone Field Manual、OpenAI模型配置（GPT-5.6 Luna/Sol/GPT-4.1/GPT-6 Astra）与Qwen3-VL-32B Thinking 4-bit；无GPU/CARLA/LLM API/数据/权重运行；局限：非planner/6V模型/教师，真实世界Wisconsin施工区巡检；仅3个施工区/45条人工核对参考项/5模型5配置；报告仅GPT-5.6 Luna+人工复核无inter-rater/准确率统计；WZ01锥桶状况人工供给证据；未评估项仍缺证据；采集平台两辆Lincoln（相机+多线LiDAR+GNSS/IMU）非S7 fixed-rig6V1600×900+radar/LiDAR或CARLA0.9.16；无S5 LEAD/ConstructionObstacle/InvadingTurn路线语义/教师数据；**S5/S7 施工区标准/TA/渐变段/标志与渠化间距/证据可追溯巡检 watchlist**（不改S7顺序/SafeDriveVLA fallback/S5 LEAD/CaRL教师路线）；
- 未证明：YoJo Jev API/视频/GPX/answers/OCR/hand labels/ledger 复现与真实 OSM 编辑效果、S7 fixed-rig 或 S5 work-zone 迁移；Work-Zone Inspection 代码/KG/参考清单/真实施工区数据复现、模型 API/agent 运行、报告正确率/评分者一致性、CARLA/S5/S7 迁移。**CPU-only；未跑 GPU/CARLA/Jev API/LLM API/权重/数据**（仅 YoJo released planner 与 repo 静态检查、paper-only 元数据测试）。
- 详见 `YOJO_NOTE.md`、`WORK_ZONE_INSPECTION_NOTE.md`、`experiments/ad_models/README.md` 7he/7hf。

### Round 212（本轮新增：VOLA（含代码级/CPU 检查）+ PRE-ACT+（含代码级/CPU/metrics 审计））

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **VOLA**（arXiv 2608.11777v2，WACV 2027 accepted；Qwen3.5-4B 第19/32层 image-token + MobileViT-XXS 边界感知解码器 + 2级 PointRend → 7级 drivability/5级 vulnerability 稠密属性预测；CARLA0.9.15 单前视采集/无动作规划；CARLA test mIoU79.74/83.57；新颖异常 vuln recall 67.24/69.35；repo 49 files/34 Python AST/无 LICENSE；HF权重/数据未下载；开放世界风险属性感知 watchlist）与 **PRE-ACT+**（arXiv 2612.22654v1，连续碰撞风险回归；5帧 clip+VideoMAE-L 306M/54M可训；Eq1 exp_above α5/H2s 目标；CAP/DADA mAUC0.1 0.501/0.485，Nexar mAP0.918，DAD0.773；论文 Table14 新 Separation Score s/σpre/TOA 在 repo 未见实现、旧 separation_score 公式不同；repo 45 files/31 Python AST/无 LICENSE；权重/数据未下载；安全监控/风险曲线 watchlist）；未重复既有模型/环境。
- **VOLA**：
  - **VOLA: Improving Open-World Driving by VLM-Based Semantic Attribute Prediction**，arXiv **2608.11777v2**（v2 2026-12-14/v1 2026-08-12；16 页/8 图/7 表；cs.CV；paper **arXiv nonexclusive-distrib 1.0**；comments **accepted to WACV 2027**）；Yuchen Zhang、Yuan Gao（TUM AVS）、Sebastian Schmidt（TUM Data Analytics and ML）、Johannes Betz（TUM）；
  - **方法/训练**：开放世界驾驶感知改为**稠密有序属性预测**——**7 级 drivability**（可行驶性：当前车道6/可达5/不可达同向4/红灯规则阻挡3/路外2/对向1/障碍/墙/车/行人/不可行驶0）与 **5 级 vulnerability**（碰撞后果：背景0/障碍1/墙2/车辆3/行人等生物4）；输入单图+短 prompt，读取 **Qwen3.5-4B** 第 **19/32 层**（≈0.6 深度；16×16 patch/2×2 merge≈1/32 token 网格）image-token 隐状态，无自回归文本生成/无 SAM；边界感知解码器：decoder width256、3段 dense upsample 1/32→1/4 融合零初始化 **MobileViT-XXS** RGB 特征（RGB skip64、fine-feature128），再 **2 段 PointRend** 1/4→1/1（每段 **2^12=4096 点**，oversample3/importance0.75），每属性 1×1 head；训练 sigmoid focal（γ2.0/α0.25）、LoRA lr1e-4/decoder lr5e-4、3% warmup cosine min0.1×、wd0.01、dropout0.1、**epochs12/batch4/seed42**、max_image_pixels921600、scale_jitter_max2.0、head_type nominal。**CARLA 数据采集**：CARLA **0.9.15** Python3.7 egg（`start_collection.sh`）同步模式 autopilot/Traffic Manager，100车+100行人、变化天气；**单前视相机** x=2.5m,z=1.5m,pitch−10°、**FOV90° 1280×720**（RGB+depth+semantic+instance）；每2s模拟时间存帧、ego位移<0.1m跳过、每town最多1200帧；Town01/02/03/04/05/Town10HD；标签=CARLA车道连通性/红灯rule_block+语义相机11类→driv/vul rank mask（`c_attribute_masks.py`：driv `[6,5,4,1,3,2,0,0,0,0,0]`、vul `[0,0,0,0,0,0,1,2,3,4,0]`）+网页人工修车道颜色；Town级划分 **train Town02-05 3,752帧/val Town01 736/test Town10HD 200**；外部评测 Cityscapes（driv折叠3组/vul5）+StreetHazards/SMIYC AnomalyTrack。
  - **结果（论文，未实测）**：Table2 CARLA val mIoU driv/vul VOLA **80.87/87.15**、CARLA test **79.74/83.57**、Cityscapes **84.38/80.39**（熟悉类别与SegFormer/UperNet/Mask2Former等接近，CARLA test 79.74/83.57 vs LISA30.79/55.72等prompted VLM Table3）；语义新颖异常 vulnerability-rank recall 均值：StreetHazards VOLA **67.24**（rank1 78.94/rank2 79.22/rank3 55.88/rank4 54.91）vs best vision-only UperNet58.73、SegFormer40.56、DeepLabV3+55.37、Mask2Former51.89；SMIYC VOLA **69.35**（rank1 38.25/rank3 92.27/rank4 77.52）vs best vision-only SegFormer57.05、UperNet51.29、DeepLabV3+48.80、Mask2Former43.63；摘要 69.4% vs 57.1% best vision-only/53.9% best prompted VLM（LISA SMIYC53.90）；SH rank4 54.91 vs max48.10、SMIYC rank4 77.52 vs max69.58。Table3零样本 prompted VLM：CARLA test mIoU VOLA79.74/83.57 vs LISA30.79/55.72、GSVA26.46/40.14、OVSeg10.41/26.75、PSALM9.95/32.32、F-LMM6.58/36.33、CorrCLIP3.77/48.23；SH anomaly recall VOLA99.11/67.24 vs LISA91.57/44.41等；SMIYC98.63/69.35 vs LISA69.43/53.90等。Table4 loss CARLA val mIoU/rankMAE：CORAL64.77/81.49（0.2548/0.0324）、CORN78.53/83.95（0.2251/0.0299）、sigmoid focal **80.87/87.15（0.2250/0.0298）**；层扫描最佳19层（≈60%深度），vulnerability稳定/drivability更依赖深度；PointRend在所有测试预算优于bilinear（+0.30@2^13到+1.71@2^12），选2^12=4096。论文明确：只预测每区域应如何对待，**尚未把预测用于规划/动作**（future work 与planning耦合）。
  - **代码级审计/CPU检查/许可/边界**：公开 repo **`TUM-AVS/VOLA`** commit **`936fec0b73e00689683f07edf6d022197acbbbb0`**（2026-12-14T15:48:39Z "link checkpoints"；49 files/656KB；**无 LICENSE 文件**，GitHub API license null，LICENSE* 404）；snapshot 全代码49 files（train.py、roadseg/24、carla_collection/20含web app、README、requirements、.gitignore），34 Python AST解析通过；`train.py` 无 torch 可 import，`_parse_args([])` 默认匹配论文 Table5（Qwen/Qwen3.5-4B、epochs12、batch4、lr1e-4/decoder-lr5e-4、decoder-channels256、rgb-skip64、points-per-step4096、fine-encoder mobilevit、head-type nominal、focal-gamma2.0、focal-alpha0.25、llm-tap-ratio0.6、seed42、max-image-pixels921600、decoder-upsample8）；`roadseg/config.py` dataclass 默认则不同（unsloth/Qwen3-VL-8B-Thinking、epochs10、batch1、head_type corn、decoder_channels128、points_per_step2048、fine_encoder cnn），直接 `TrainingConfig()`/checkpoint fallback 无 model_name 会偏离论文运行；合成11类mask运行 released `c_attribute_masks.py` 验证映射与 class≥11 拒绝；`projection.build_intrinsic_matrix(1280,720,90)`→fx=fy=640,cx=640,cy=360；HF checkpoints `TUM-AVS/VOLA`（00_main_model/01_ablation_tap_layer/02_ablation_pointrend/03_ablation_loss）未下载，CARLA0.9.15/StreetHazards/SMIYC/Cityscapes数据未下载；无 torch/unsloth/CARLA/GPU；**非 planner/动作模型/CARLA0.9.16闭环 agent、单前视1280×720 FOV90非S7 fixed-rig6V+radar/LiDAR、无S5 work-zone/LEAD**；无LICENSE不可复用/再分发，训练需Qwen3.5-4B+unsloth2026.3.4/transformers5.2.0/peft/bitsandbytes/accelerate+GPU；**S7/S5 开放世界感知/风险属性（drivability/vulnerability）OOD安全监控 watchlist**（不改S7顺序/SafeDriveVLA fallback/S5教师路线）；
- **PRE-ACT+**：
  - **PRE-ACT+: Anticipating Accidents with Continuous Risk Supervision**，arXiv **2612.22654v1**（2026-12-14；21 页/6 图/14 表；cs.CV；paper **arXiv nonexclusive-distrib 1.0**；无 venue/录用声明）；Samet Hicsonmez（Independent Researcher, Paris）、Eray Çakar（KUIS AI, Koç University）、Nermin Samet（Valeo.ai, Paris）、Fatma Güney*（KUIS AI, Koç University；共同资深作者）；
  - **方法/训练**：真实 dashcam 视频事故预判/连续碰撞风险回归（非 CARLA/规划器/控制）：5 帧 0.5s clip（224×224）→视频基础模型（默认 **VideoMAE-L**，306M总/54M可训，冻结大部分，仅微调最后4 blocks+两层GELU MLP progress head）→平均池化→连续风险分数[0,1]；默认只用连续 progress 目标（无二分类/偏好排序辅助头；代码保留BCE/preference消融分支），smooth-L1监督；目标 Eq1：`H=2s`（10FPS 20帧）、`th=tacc-H`、`τ=(t-th)/H`，`t<th` 时 r=0，`th≤t≤tacc` 时 `r=(1-exp(-ατ))/(1-exp(-α))`，`α=5`；released `engine/risk_targets.py::exp_above_linear` 与 Eq1 一致（ttc20→0、ttc10→0.924142、ttc0→1，单调）。论文：306M/54M可训、最后4 VideoMAE blocks+head、**10 epochs/batch128 on4×A100**、lr2e-5 encoder/2e-4 head、5帧clip padding；README示例：4 GPU torchrun、batch-size32/GPU、**epochs30**、exp_above/alpha5/λbce0/λprog10/λpref0、snippet5/train-stride5/224px/seed42/sliding_window/risk_score；`train_autoencoder_anticipation_ddp.py` argparse 默认却为 `custom_risk_mode=mild`、`progress_alpha=1.0`、λbce1/λprog1/λpref0.2，需显式传参。推理 `test_encoder_anticipation_ddp.py` 需checkpoint。数据：MM-AU CAP（8,959 train/800 test）、DADA（1,771/198），Nexar（事故前0.5/1.0/1.5s截断、无onset），DAD（1,284/466，5s clip@20FPS）；repo仅含5个annotation JSON（dad_anno466、dad_anno_real466、mm_au_cap_anno9768、mm_au_dada_anno1962、nexar_anno1344），视频未下载。
  - **结果（论文，未实测）**：MM-AU CAP Table3 TOP：AUC0.1 **0.899/0.803/0.500/0.198**（0.0/0.5/1.0/1.5s）、**mAUC0.1 0.501**、**mTTA0.1 1.164**（vs PRE-ACT0.481/1.125、RiskProp0.483/1.207、TOP0.429/0.864、CAP0.036/0.637、GSC0.305/0.817、DSTA0.286/0.804）；RiskProp协议 0.912/0.842/0.613/0.295、mAUC0.584/mTTA1.254；较PRE-ACT +2.0 mAUC0.1。DADA TOP：0.902/0.786/0.444/0.224、**0.485/1.125**（vs PRE-ACT0.440/1.069、TOP0.332/0.885、CAP0.056/0.496、RiskProp†0.279/0.712）；RiskProp协议0.921/0.827/0.506/0.260、0.531/1.152；较PRE-ACT +4.5点、mTTA+56ms。Nexar Table4：**mAP0.918、mAUC0.908、mAUC0.1 0.620、mTTA1.325**（vs PRE-ACT0.895/0.895/0.510/1.285、RiskProp0.870/0.869/0.472/0.958、CRASH0.846/0.832/0.393/0.857、CAP0.793/0.817/0.315/0.801；README s0.656 vs PRE-ACT0.665；较PRE-ACT +2.3mAP/+11.0mAUC0.1）。DAD Table5：**mAP0.773、mTTA4.10、mAUC0.819、mAUC0.1 0.481**（vs PRE-ACT0.741/4.12/0.812/0.423、TAP0.727/3.98、MASTTA0.702/3.96、CCAF-Net0.718/4.15、AdaLEA0.532/3.43；README mTTA0.1 1.809）。Table14序列级：CAP PRE-ACT+ spre0.285/σpre0.130/spost0.753/**s0.734**/**TOA0.907**（vs PRE-ACT0.313/0.131/0.775/0.731/0.898、BCE0.348/0.137/0.782/0.717/0.885、RiskProp0.493/0.128/0.792/0.649/0.816、常量0/1 s0.5/TOA1.0）；DADA PRE-ACT+ 0.204/0.114/0.698/**0.747**/**0.875**（vs PRE-ACT0.302/0.153/0.770/0.734/0.888、BCE0.212/0.102/0.635/0.711/0.880、RiskProp0.566/0.146/0.835/0.635/0.863）；TOA常量平凡1.0须与separation联合解读。Table13 CAP：VideoMAE-L306M14.44FPS 0.501/1.164；B90M47.5FPS0.462/1.153；S22M94.8FPS0.401/1.099；X3D-M6.1M108.8FPS0.311/0.903；RiskProp32M0.483/1.207；匹配RiskProp协议 VideoMAE-S0.496 vs RiskProp0.483（22M vs32M）。零样本 CAP→DADA mAUC0.500/mTTA1.140/s0.770；CAP→Nexar0.453/1.156/0.647（域差下降）。
  - **代码级审计/CPU检查/许可/边界**：公开 repo **`giddyyupp/PRE-ACT-plus`** commit **`ebc225666b6790f3a6aac91f7be8f37c37b0d68a`**（2026-12-15T10:45:13-08:00 "Add Hugging Face Space badge to README"；45 files/3.6MB；**无 LICENSE 文件**，GitHub API license null，LICENSE* 404）；snapshot 全代码45 files（annotations5 JSON、dataloaders、engine/risk_targets+collate+optim、evaluation、losses/preact、models、visualization、slurm_scripts、train/test DDP、prepare_data、README、requirements、docs/teaser.png），31 Python AST解析通过；5 annotation JSON可解析；CPU检查：AST提取 `exp_above_linear`（纯数学，避免torch import）验证α5 ttc20→0/ttc10→**0.924142**/ttc0→1与Eq1一致且单调；import `evaluation.metrics`（numpy/sklearn可行）测试 `auc_lambda`（完美1.0/中间0.5）、`compute_far_for_threshold`0.0、`compute_mtta_top_style` mTTA@0.10=0.2、`compute_interval_metrics` 旧separation_score=1.5333；**关键审计发现**：公开 repo Python 搜索无 `TOA`/`temporal_order`/`sigma_pre`/`spre`/`spost` 实现；`evaluation/metrics.py` 的 `separation_score = (1.0 - np.mean(pre_vals)) + np.mean(post_vals)` 为旧式区间AUC和（未除2、非平均风险spost、可超过1），**不是 Table14 的 `s=((1-spre)+spost)/2`**；README仍报告 CAP/DADA/Nexar 的 s 数字；Table14 新指标不能从当前公开 Python 代码直接复现。另：论文10 epoch/batch128/4×A100 vs README示例epochs30/batch32perGPU；argparse默认mild/alpha1/λbce1/λprog1/λpref0.2 vs README/paper exp_above/alpha5/λbce0/λprog10/λpref0；HF checkpoints `samethi/PRE-ACT-plus`（CAP/DADA/Nexar/DAD VideoMAE-L model.pt）未下载；MM-AU/Nexar/DAD视频未下载；本机无torch/torchvision/transformers/GPU；requirements torch2.9.1/torchvision0.24.1/transformers4.56.1；**非 CARLA/planner/控制/fixed-rig6V、无S5 work-zone/LEAD**；无LICENSE不可复用/再分发；真实dashcam数据集域差、FPR严格时性能下降、无闭环安全认证；**S7/S5 安全监控/连续风险监督与风险曲线评估 watchlist**（不改S7顺序/SafeDriveVLA fallback/S5教师路线）；
- 未证明：VOLA HF权重/CARLA0.9.15采集数据/StreetHazards/SMIYC/Cityscapes评测与训练推理复现、S7 fixed-rig/S5 work-zone迁移；PRE-ACT+ HF权重/视频数据复现、训练推理、Table14 TOA/σpre/新s复现（repo未实现）、S7/S5迁移/实车闭环安全。**CPU-only；未跑 GPU/CARLA/torch/权重/数据**（仅 VOLA/PRE-ACT+ repo AST/配置/目标公式/metrics原语 CPU 检查）。
- 详见 `VOLA_NOTE.md`、`PREACT_PLUS_NOTE.md`、`experiments/ad_models/README.md` 7hg/7hh。

### Round 213（本轮新增：CoVL-Bench / CoVL-Drive（paper-only+repo 占位审计）+ SL-MAP（paper-only+外部 SUBJ 静态审计））

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **CoVL-Bench / CoVL-Drive**（arXiv 2612.14725v1，AAAI 2027 per repo/PDF ©；真实 V2X-Seq V2I 合作式视觉-语言推理+规划基准：CoVL-QA >10K 场景描述/164K 开放问答，45 train/21 val scenes；CoVL-Drive CVG(BGCA+VAGRF)+AIM+BEVFormer+Qwen3-VL；Q&A avg 60.10/31.65/30.04/58.07 GPT84.72，ST-P3 0.40m/0.00%、UniAD0.86m/0.01%，较 UniMM-V2X 平均L2−35.8%/碰撞−95.0%；official repo buaa-linx/CoVL-Bench 仅 README 占位/无 LICENSE/Coming Soon；合作式 VLM 基准 watchlist）与 **SL-MAP**（arXiv 2612.16599v1，ITSC 2026 accepted/presented；lanelet HD 地图拓扑4检查+几何 iForest/LOF+logistic+bootstrap Beta 不确定性+上下文占据栅格 RF+分层主观逻辑 normal multiplication/deduction；15,981 nuScenes llets+~1,000 local；local 27 unconnected/10 misconnections/24 invalid boundary counts，nuScenes 6/4；contextual acc0.9207/F1 0.9183/incorrect recall0.6707；无 SL-MAP 代码/数据，仅外部 SUBJ MIT 库已静态 snapshot；HD 地图可靠性 watchlist）；未重复既有模型/环境。
- **CoVL-Bench / CoVL-Drive**：
  - **See Together, Understand Better, Drive Smarter: A Vision-Language Reasoning and Planning Benchmark for Cooperative Autonomous Driving**，arXiv **2612.14725v1**（2026-12-09；PDF 15 页含附录；5 主+4 补充图/表；cs.AI 主类/cs.RO；paper **CC BY 4.0**；arXiv 无 comments/venue；PDF ©2027 AAAI；官方 repo README 称 **AAAI 2027 accepted**）；Ying Yuan*、Wenze Zhang*（北航）、Chunmian Lin†（北航）、Lei Yang（南洋理工）、Chuang Zhang（清华）、Kan Guo（北京工业大学）、Zhanwen Liu（长安大学）；
  - **方法/结果（论文，未实测）**：**合作式/V2I 视觉-语言推理+规划基准**（非 CARLA/闭环/单车 S7）：**CoVL-QA** 基于真实 V2X-Seq 数据，human-in-the-loop（异视角对齐/丰富/标注/验证），**Gemini-3**+人工抽取结构化场景语义/理由引导开放问答/多数投票；接受90.13%、修改5.23%、拒绝4.64%；**>10K 视角场景描述、164K 开放式 Q&A**（81.45%唯一）；六类语义（目标感知/车道定位/宏观交通/可见性/风险预测/安全规划）；**45 train/21 validation scenes**（场景级划分）；16.92% 车辆问答（11,366）与80.90%动作问答（24,209）需路侧补充观测 = 占 **21.60%**。**CoVL-Drive**：**CVG**（BEV-guided context aggregation **BGCA** 按标定 C 将 ego BEV 参考点投到基础设施特征图并归一化采样+validity mask；**VAGRF** 用 sigmoid gate+φ 投影更新 ego BEV）+ **AIM**（紧凑合作 BEV token+语言指令+历史 ego 状态 token 入 MLLM，自回归输出回答或 tokenized 轨迹）；两阶段训练（Stage1 目标级空间监督+ego辅助检测；Stage2 联合微调下一 token 预测）；BEVFormer+Qwen3-VL，AdamW lr3e-5(MLLM)/3e-6(BEV)，5 epochs，RTX4090；Qwen3-VL-4B 推理/Qwen3-VL-2B 规划。Table2 Q&A：scene 60.29/31.78/29.59/58.70、planning 59.70/31.35/29.99/56.71、**avg 60.10/31.65/30.04/58.07（BL-1/BL-4/CIDEr/ROUGE-L）、GPT Score84.72**；最佳基线 GLM4.1-9B avg52.70/26.85/27.91/52.17 GPT84.14；Qwen3-VL-2B/4B/8B avg23.04/25.67/33.78 BL-1；InternVL3.5-2B/4B 36.93/24.47 BL-1；CoVL-4B avg比GLM4.1-9B +7.40 BL-1/+4.80 BL-4/+2.13 CIDEr/+5.90 ROUGE-L/+0.58 GPT。Table3 轨迹：CoVL-Drive(Qwen3-2B) **ST-P3 L2 0.14/0.36/0.71s avg0.40m、碰撞0.00/0.00/0.00% avg0.00%；UniAD L2 0.20/0.74/1.64s avg0.86m、碰撞0.00/0.00/0.04% avg0.01%**；vs UniMM-V2X UniAD avg1.34m/col0.20%、Uni-V2X 2.30m/0.24%、EvoDriveVLA ST-P3 0.42m/0.05% UniAD0.91m/0.26%、Impromptu-VLA ST-P3 0.89m/0.04% UniAD1.84m/0.16%、LightEMMA/OpenEMMA GPT-4o ST-P3 0.99/1.00m col0.03/0.00% UniAD2.05/2.08m；较 UniMM-V2X 平均L2 **−35.8%**（1.34→0.86m）、碰撞率 **−95.0%**（0.20→0.01%）。消融：Qwen3-VL-8B Q&A60.20/31.83/30.03/58.28 但规划0.41/0.06、0.90/0.10 与2B 0.40/0.00、0.86/0.01 相近/无增益；InternVL3.5-2B/4B/8B Q&A BL-1 57.37/58.32/59.50；模态 Table5 仅车图0.42/0.11 ST-P3、0.89/0.39 UniAD；+路侧图0.44/0.09、0.95/0.23；ego+infra BEV **0.40/0.00、0.86/0.01**；TableS1 BGCA+VAGRF均用0.40/0.00、0.86/0.01 vs base0.46/0.06、0.99/0.22；+BGCA0.43/0.04、0.92/0.19；+VAGRF0.44/0.06、0.95/0.16；TableS2 joint vs freeze；TableS3 sinusoidal PE最佳；TableS4双BEV推理最佳RO-L58.07/GPT84.72；Fig5 BEV tokens非单调紧凑网格最佳。
  - **Repo/边界审计**：论文给 `https://github.com/buaa-linx/CoVL-Bench`；commit `eedb97ec21fd3bef144d613301b60b39624c4d6c`（2026-12-08T06:45:28Z "Update README with project details and citation"）；**repo 仅 README.md 1 文件（2466 bytes），无 LICENSE（GitHub API license null）**；README 写 AAAI 2027 accepted、Dataset “Coming Soon! The official implementation and benchmark resources will be released soon.”；**无代码/训练/评测脚本/CoVL-QA 数据/benchmark/checkpoints 可下载/运行**（code_available false, placeholder_repo true）；CoVL-QA 依赖 V2X-Seq 真实数据/Gemini-3 标注/Qwen3-VL/BEVFormer/InternVL3.5，条款独立未下载；仅45/21场景、Q&A含GPT Score LLM评审、规划为真实数据开环L2/碰撞非闭环CARLA；无延迟/安全认证；**非 CARLA/闭环/单车 fixed-rig6V、无 S5 work-zone/LEAD**；**合作式/V2X VLM 推理+规划基准 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）；
- **SL-MAP**：
  - **SL-MAP: Leveraging Subjective Logic for Hierarchical HD Map Assessment in Autonomous Driving**，arXiv **2612.16599v1**（2026-12-10；8 页/8 图/无表；cs.RO；paper **arXiv nonexclusive-distrib 1.0**，PDF 带 IEEE ©2026 personal-use 声明；comments **accepted and presented at 2026 IEEE 29th ITSC**, Naples, Italy, Sep 15–18 2026）；Stefan Orf、Oliver Conder、Sven Ochs、Marc René Zofka（FZI Research Center for Information Technology, Karlsruhe）、J. Marius Zöllner（FZI；Applied Technical-Cognitive Systems, KIT）；
  - **方法/结果（论文，未实测）**：面向 feature-based **lanelet（llet）HD 地图**的功能/故障评估（非 CARLA/规划器/控制）：① **拓扑**4规则检查——边界数必须为2、左右边界不相交、后继方向/左右身份一致（misconnected）、无/单边界未连接（unconnected；dmax=2m、αmax=30° 搜索预期后继）；② **几何**：边界长度/比值、最小最大顶点角、累计/绝对角、最小最大宽度/宽度比 → **iForest（100树/ψ512）+ LOF（k=30标准化特征）** 归一化组合异常分 s → **logistic回归**映射 `b=σ(s)`、`d=1-σ(s)`；**bootstrap 50 subsamples** 拟合 Beta PDF → 虚拟证据 `h=α-aW`、`j=β+(a-1)W`（W=2）→ 显式不确定性 opinion `(b,d,u,a)`；③ **上下文**：可信占据栅格+围绕 llet 的 buffer hbuf；占用概率分箱 B={-1},{0},[1,10],[11,49],[50,89],[90,99],{100}，llet内与buffer相对占比特征 → **Random Forest** 输出 free/occupied/incorrect/unknown 概率 → 功能分 `s_b=s_f+0.85s_o+0.5s_u` → bootstrap Beta→opinion；④ **分层 SL 聚合**：拓扑4 opinion **normal multiplication** 后 **deduction** 成二项；再与几何/上下文乘+deduction；仅当全类别 functional 才 functional，全通过保留基础不确定性 ω_b=(0.7,0,0.3,a)。数据：公开 **Lanelet2 for nuScenes** 地图 **15,981 llets**（Boston Seaport、Singapore Holland Village/One-North/Queenstown）+ 本地故障多发 **~1,000 llets** 数据集；上下文标签80/20划分；50 bootstrap。结果：本地检测 **27 unconnected llets、10 misconnections、24 invalid boundary count llets**；nuScenes **6 misconnections +4 semiconnected**（无 crossing-boundary 样本，用人工构造llet验证检测）；几何故障平均异常分更高但分布重叠、不能仅靠平均分清晰分离、阈值降低precision快速下降、不确定性例 u_L=0.020/u_M=0.002；上下文Random Forest总体 test **accuracy0.9207、precision0.9164、recall0.9207、F1 0.9183**，但 incorrect 类 **recall 0.6707**（错误放置vsoccupied混淆）；分层融合 ternary heatmap 两簇（故障llet左下低不确定性，功能llet右侧更分散）。
  - **代码/边界审计**：**无 SL-MAP 官方 repo/代码/数据**（GitHub标题检索0；论文无SL-MAP代码URL）；论文仅引用外部通用库 **SUBJ** `fzi-forschungszentrum-informatik/SUBJ` commit **`6e36923cdf77f4a071ccbe81ac3a779e467b4c5c`**（2025-06-01T16:28:47+02:00 "Add SUBJ icon."；29 files/184KB；**MIT** ©2025 FZI）；snapshot 在 `repos/ad_models/sl_map/code_subj/` 存 SUBJ（CMakeLists/pyproject/README/LICENSE/include/subj/*.h/src/*.cpp/SubjPythonBindings.cpp/examples）；2 Python AST通过；静态验证 MIT LICENSE、`Operators.h` 声明 `normalMultiplication`/`deduction` 且 Python 绑定暴露二者、README 需 C++11/CMake/Eigen3.3/pybind11-dev、pyproject 需 scikit-build-core/pybind11；本机有 cmake/g++但缺 Eigen3头文件/pybind11/scikit-build → **未构建/未运行 pySUBJ**；无 Lanelet2/nuScenes 地图或本地数据集下载；无 GPU/CARLA/权重/数据；SL-MAP paper arXiv nonexclusive + IEEE ©2026；无SL-MAP代码许可；局限：lanelet专用、本地数据集小(~1,000)、公开llet自动生成故障少、几何分数重叠/precision下降、incorrect recall0.6707、需可信occupancy grid、无闭环驾驶/安全认证；**非 CARLA/fixed-rig6V/S5**；**S7/S5 HD地图可靠性/不确定性评估 watchlist**（不改S7顺序/SafeDriveVLA fallback/S5教师路线）；
- 未证明：CoVL-Bench 官方实现/benchmark资源/CoVL-QA数据/checkpoints可复现、V2X-Seq/Gemini-3标注pipeline、训练/推理复现、S7 fixed-rig/S5迁移；SL-MAP方法复现（无代码/数据）、SUBJ构建/pySUBJ运行、Lanelet2/nuScenes/本地数据集、S7/S5迁移/闭环安全认证。**CPU-only；未跑 GPU/CARLA/权重/数据**（仅 CoVL-Bench REPO/README 静态、SL-MAP/SUBJ 静态检查）。
- 详见 `COVL_BENCH_NOTE.md`、`SL_MAP_NOTE.md`、`experiments/ad_models/README.md` 7hi/7hj。

### Round 214（本轮新增：CarDreamer（CARLA0.9.15 世界模型 RL 环境，代码级/CPU 检查）+ DynaDreamer（paper-only））

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **CarDreamer**（arXiv 2405.09111v2，IEEE IoT J DOI 10.1109/JIOT.2024.3479088；CARLA0.9.15 世界模型 RL 平台，DreamerV2/V3 Gym 接口、可定制 Observer-Handler 观测 BEV/相机/LiDAR/collision/spectator/意图共享、15 个 Town03/Town04 任务、默认 15 离散动作/2D连续 acc+steer；公开 repo ucd-dare/CarDreamer commit1601324、179 files/147 Python AST、自定义 UC Regents 非商业许可；CPU YAML/动作映射检查；CARLA0.9.15/Gym0.12.5/Python3.10；无雷达/fixed-rig6V/6×2 waypoint/B2D/S5；世界模型 RL 环境 watchlist）与 **DynaDreamer**（arXiv 2607.13410v3，paper-only 无代码；STORM 世界模型 + 物理神经 ODE/轮胎模型 ego-dynamics context + 7参数单轨底盘头（仅训练监督）经 AdaLN/ODE 想象刷新；CarDreamer CARLA0.9.15 Town03 低维特权 BEV64×64+2D连续动作；17训练车型+零样本 Fusorosa 巴士/Microlino；success 0.79/0.57/0.85 vs STORM0.54/0.26/0.75 平均+42%；24.45M/5.0ms RTX5090；零样本 WM KL 未优于 STORM/Microlino 种子重叠；跨底盘世界模型 watchlist）；未重复既有模型/环境。
- **CarDreamer**：
  - **CarDreamer: Open-Source Learning Platform for World Model based Autonomous Driving**，arXiv **2405.09111v2**（v2 2024-07-25，v1 2024-05-15；cs.RO/cs.AI；paper **CC BY-NC-SA 4.0**；发表 **IEEE Internet of Things Journal** DOI **10.1109/JIOT.2024.3479088**；README 称 2024-10 accepted IEEE IoT；DynaDreamer 引文 vol.12 no.3 pp.2866–2875 2025）；Dechen Gao*、Shuangyu Cai*、Hanchu Zhou*、Hang Wang*（共同一作）、Iman Soltani、Junshan Zhang（repo/pyproject 邮箱 UC Davis/清华；root license UC Regents/UC Davis）；
  - **平台/环境（代码级审计）**：CARLA 0.9.15 上的世界模型 RL 学习平台/任务套件（非 S7 fixed-rig6V 感知规划器/非 S5 场景）：① 解耦 **DreamerV2/DreamerV3** 实现通过标准 Gym 接口通信；② **15 个具体任务**（`tasks.yaml` 16 块含 base anchor `carla_wpt`；任务 navigation、four_lane、overtake、right_turn_simple/medium/hard/random、left_turn_simple/medium/hard、roundabout、lane_merge、traffic_lights、stop_sign、follow；沿用 common.yaml 默认 town Town04，turns/roundabout/follow/traffic_lights 用 Town03、lane_merge/stop_sign 用 Town04；fixed_delta_seconds0.1=10Hz、actor_active_distance100、auto_lane_change True、tm_seed2024；base reward desired_speed4–5m/s、time_limit500步=50s、out_lane_thres3/5/6、reward scales waypoint/speed/collision30/out_of_lane3/destination20 + overtake/exceeding/early_lane_change/stay_same_lane 等）；③ 任务开发套件/Observer-Handler 可定制观测与 Flask 监控（port9000）。**默认观测**（common.yaml）：**BEV 128×128×3**（birdeye_raw/wpt/gt/with_traffic_lights/wpt_with_errors；obs_range32m、ego_offset12、sight_fov150、sight_range32、observability full/recursive_fov/fov、waypoint_obs visible/neighbor/all、entities roadmap/waypoints/ego/background vehicles/traffic lights/stop signs；wpt_with_errors error_rate0.2 传输错误）；**相机 RGB 128×128×3 FOV120°**（x1.5,z2.0,tick0.1）；**LiDAR ray_cast 32ch range32 →128×128×3 占据图**（z2.1,tick0.1）；collision 标量；spectator 512×512 FOV90 height40 pitch−90；intention-sharing message handler（n_commands3、error_rate）；**无 radar handler**。**动作**：默认 `discrete=True`：discrete_acc[-2,0,2]×discrete_steer[-0.6,-0.2,0,0.2,0.6]=**15 动作**；连续选项 acc[-3,3]/steer[-1,1]；`CarlaBaseEnv.get_vehicle_control` 映射 throttle=clip(acc/3)/brake=clip(-acc/3)、`steer=float(-steer)` **符号反转**；无 6×2 waypoint/route XML/leaderboard 输出。**依赖**：pyproject gym0.12.5、flask3.0.3、opencv-python>=4.9<5、**carla==0.9.15**、numpy1.24.3、ruamel.yaml0.18.6、typing_extensions4.5.0、networkx3.1、Shapely1.8.4、pyyaml6.0.1；Python3.10 conda+flit；README 单张4090训练 DreamerV3 显存 **10–20GB+3GB CARLA**；HF `ucd-dare/CarDreamer` checkpoints 链接未下载。
  - **CPU 检查/许可/边界**：公开 repo **`ucd-dare/CarDreamer`** commit **`160132436aeda1de54956f9910e56f3970a565aa`**（2025-12-12T00:51:39Z "Fix"；repo pushed_at 2026-11-30T18:52:40Z；386 stars；179 files/1.3MB；147 Python AST解析通过；root **LICENSE 为 UC Regents UC Davis ©2024 自定义非商业许可：仅允许非营利教育/研究机构非商业使用/再分发**，GitHub API license NOASSERTION；vendored `dreamerv2/LICENSE` MIT Danijar Hafner 2020、`dreamerv3/LICENSE` MIT DreamerV3 2023 + CuriousReplay MIT）；snapshot 全代码 `code/`（car_dreamer envs/toolkit/observer/planner/monitor、configs/common.yaml+tasks.yaml、dreamerv2、dreamerv3、docs、scripts、pyproject、README、LICENSE）；PyYAML解析 common/tasks 验证观测/动作/16块任务/城镇；AST 提取 `CarlaBaseEnv.get_vehicle_control` 用 stub `carla.VehicleControl` 测试通过：discrete action0→throttle0/brake0.6667/steer+0.6，action14→0.6667/0/-0.6；continuous [3,1]→throttle1/steer−1，[-3,-1]→brake1/steer+1；`cpu_check_output.txt` 存输出；`test_cardreamer_contract.py` 重跑（`sys.dont_write_bytecode` 无 pycache）；无 CARLA/GPU/权重/数据；**非商业许可不可进商业提交镜像**；CARLA0.9.15（非S7/LEAD0.9.16）/Python3.10/Gym0.12.5/flit；低维/特权 BEV 与128×128相机/LiDAR占据、无 fixed-rig6V/LiDAR+radar/6×2 waypoint/route XML/B2D leaderboard/S5 work-zone/LEAD；README 无数值表；**CARLA0.9.15 世界模型 RL 环境/任务套件 watchlist**（DynaDreamer 基础环境；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）；
- **DynaDreamer**：
  - **Ego-Dynamics-Augmented World Model for Autonomous Driving with Zero-Shot Cross-Embodiment Adaptation**，arXiv **2607.13410v3**（v3 2026-12-13/v2 2026-09-11/v1 2026-07-15；14页/9表/7图；cs.RO；paper **arXiv nonexclusive-distrib 1.0**；无 venue/comments）；Zhidong Wang、Jingsong Liang、Zirui Li、Zhan Chen、Han Yu、Chen Lv*（南洋理工大学 NTU Singapore）；**paper-only 无公开 DynaDreamer repo/代码/权重/数据**（GitHub 标题检索 0；论文无代码 URL）；依赖单独 CarDreamer 平台（非商业许可/CARLA0.9.15）+STORM/DreamerV3；
  - **方法/结果（论文，未实测）**：BEV 世界模型跨底盘泛化：BEV WM 中观测转移把自车运动与环境动力学纠缠，不同底盘相同动作产生不同观测 warp；DynaDreamer 在 **STORM Transformer WM** 上从车载自车状态/动作历史（窗口K=15）在线经**物理信息 neural-ODE encoder-decoder+神经轮胎力模型**提取 dim64 **ego-dynamics context ψ_t**，同时以参数头（64-64-7）估计动态一致单轨底盘参数 `m, I_z, l_f, l_r, C_f, C_r, δ_max`（可识别组合 C_f/m、C_r/m、l_f C_f/I_z、l_r C_r/I_z、l_f、l_r、δ_max）；**参考底盘参数仅训练监督**（α_param0.1/α_aux1.0），部署不需底盘参数/车辆ID；ψ_t 经 **AdaLN** 条件化 WM 序列模型/无观测先验，并在想象中由 ODE predictor 刷新；optional **hazard shield**（horizon10/samples4/threshold0.3/margin0.1/Nhold10）；架构 contextdim64、encoder MLP/GRU128/128/proj64、tire correction3-32-32-1、residual72-128-6、ODE step0.1s、accel gain3m/s²、Kpred5、nominal m/Iz/lf/lr=1800/1350/1.4/1.6、Cf/Cr60/55kN/rad、δmax70°、steering gain1.0/0.9/0.8/0.7@0/20/60/120km/h。信息论分析（理想假设）称条件化移除 WM 转移熵与 prior–posterior KL 中自车运动项。实验在 **CarDreamer CARLA0.9.15 Town03** 低维特权 **BEV 64×64（4语义层：road map/planned waypoints/ego/surrounding traffic vehicles；128×128×3 下采样）** + **2D连续动作 [a_acc,a_steer]∈[-1,1]** @10Hz 城市任务（hard left/right turns、roundabout；IDM/MOBIL交通；终止碰撞/timeout500/越界/到达）；17训练车型（Sedan5/SUV4/Van4/Truck4）+PhysX域随机化（mass×U0.8–1.5、drag×U0.7–1.3、tire friction×U0.5–1.5、suspension damping×U0.7–1.4、CoM±0.15/±0.05m、steering limit×U0.85–1.15、tire stiffness×U0.7–1.3）；零样本未见 **Fusorosa 巴士**（轴距5.63m，mass1211–2233kg TableII）与 **Microlino 微型车**（轴距1.52m，mass低于训练）；1e5交互步、replay1e5、warmup1024、3训练种子、eval 2种子×100 episodes。**Table IV success/collision/return**：S1 DynaDreamer **0.79±0.04/0.20±0.05/641±15**（w/o shield0.71±0.07/0.29±0.07/572±35）；S2 Fusorosa bus **0.57±0.02/0.42±0.02/500±26**；S3 Microlino **0.85±0.06/0.10±0.03/690±29**；STORM S1/S2/S3 **0.54±0.11/0.26±0.11/0.75±0.12**（col0.35/0.63/0.21）；DreamerV3 0.32/0.14/0.44；VD-STORM0.25/0.17/0.27；w/o context S1 0.56±0.01；PP-PID非学习0.80/0.60/0.88；平均 S1–S3 success 较STORM **+42%**（w/o shield+32%，avg0.69±0.03 所有消融变体更低）；Microlino 上 DynaDreamer/STORM 种子范围重叠；hazard shield S1 0.71→0.79（McNemar p=0.001），零样本同向不显著（bus p=0.12/Microlino p=0.30），越界增≤0.028。**Table V**：S1 lateral0.25±0.01m/head5.3±0.5°/HF0.27±0.05 vs STORM0.27±0.05/5.3±1.1/0.39±0.02；S2 Dyna0.30±0.03/5.9±0.5/0.16±0.03 vs STORM0.27±0.08/5.0±0.8/0.26±0.06；S3 Dyna0.35±0.02/6.1±0.3/0.37±0.02 vs STORM0.31±0.05/5.7±0.8/0.48±0.04；PP-PID bus lat0.48m（nominal0.17）；Dyna平均转向率53–65% STORM；低通滤波去36–60%高频功率/~1/3反转，success变化≤0.04（Microlino−0.06）。**Table VI WM质量 S1 KL/H5/H15**：STORM10.6±1.4/20.0±0.6/16.8±0.4；DynaDreamer w/o shield **8.1±0.5/22.2±0.4/19.3±0.2**；w/o Neural-ODE7.1/22.8/19.6；w/o Lparam8.2/22.4/19.4；w/o Modulation7.0/22.8/19.8；w/o Multi-step9.0/22.2/19.2；w/o context11.6/19.7/16.7；DreamerV3 28.1/17.5/15.0；**零样本 ZS w/o shield KL12.8±0.9/H5 18.6±0.3/H15 16.7±0.1 vs STORM12.5±0.7/18.3±0.1/16.1±0.1：零样本 PSNR 增益<1dB、KL不低于STORM**。**Table VIII 参数识别 abs/ident**：S1 Dyna w/o shield0.19±0.02/0.17±0.01；S2 0.92±0.16/0.22±0.00；S3 2.77±0.57/0.56±0.07；绝对参数尺度对称不可识别，可识别组合一致；轮胎力为有效律（离线重拟合饱和6.6°改变 ego-state误差<1.5%）非真轮胎曲线。**Table IX**：DynaDreamer **24.45M**（context3.38M），**5.0ms** p95 5.7ms RTX5090无shield vs STORM19.92M/0/3.2/4.2ms、VD-STORM20.18M/0.16M/4.4/5.6ms（参数+22.7%）；代码/权重未发布；无 GPU/CARLA。
  - **审计/边界**：paper-only 无代码/权重/数据（snapshot 仅4元数据文件）；无 DynaDreamer 代码许可；依赖 CarDreamer（UC Regents 非商业）+CARLA0.9.15+STORM/DreamerV3；低维特权 BEV64×64+2D连续动作/Town03固定任务；非传感器 fixed-rig6V/1600×900+LiDAR/radar、非B2D/CARLA0.9.16闭环/规划器、无6×2 waypoint；假设理想化（弱激励/时变载荷/渲染遮挡）、绝对参数不可识别、零样本Microlino种子重叠/WM零样本KL未优于STORM/hazard shield零样本不显著、无实车验证；无S5 work-zone/LEAD；**S7/S5 跨底盘/世界模型动力学条件化 watchlist**（不改S7顺序/SafeDriveVLA fallback/S5教师路线）；
- 未证明：CarDreamer CARLA0.9.15 环境运行/任务渲染/DreamerV2/V3训练评测/HF checkpoint性能、VRAM/延迟、S7 fixed-rig6V/S5迁移；DynaDreamer 代码/权重/复现、CarDreamer/CARLA运行、S7/S5迁移与实车验证。**CPU-only；未跑 GPU/CARLA/权重/数据**（仅 CarDreamer 仓库/YAML/动作映射静态与 stub CPU 检查、DynaDreamer 元数据检查）。
- 详见 `CARDREAMER_NOTE.md`、`DYNADREAMER_NOTE.md`、`experiments/ad_models/README.md` 7hk/7hl。

### Round 215（本轮新增：ROS-EVS + UniDriveDreamer2，均 paper-only）

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **ROS-EVS**（arXiv 2612.20007v1，3DGS 外推视角合成：Co-Seed+RDC+SurfGuide 离轨迹 RGB-D 监督；Waymo 8 场景观测34.5183dB/+0.15 OmniRe、时间插值32.7654；CARLA 同步五场景 lateral1–3m 方向平均28.51/26.28/24.55dB、六设置全第一；消融 SurfGuide +0.70–0.95dB；paper-only 无代码/权重；离线渲染/仿真 watchlist）与 **UniDriveDreamer2**（arXiv 2612.20349v1，几何引导双流扩散联合生成多视角 RGB+LiDAR：RGB Video DiT+BEV LiDAR DiT+3 双向桥+ray-aware temporal VAE+surface-ray decoding+pose-local attention/RoPE；nuScenes FID2.63/FVD10.31/MMD0.18/JSD0.028 vs UniDriveDreamer2.81/11.44/0.27/0.039；+5000生成样本 mAP67.71→68.02/NDS70.71→70.87；paper-only 无代码/权重；定量仅 nuScenes/Waymo 定性；RGB+LiDAR 生成 watchlist）；未重复既有模型/环境。
- **ROS-EVS**：
  - **ROS-EVS: Reliable Off-Trajectory Supervision for Extrapolative View Synthesis for Autonomous Driving**，arXiv **2612.20007v1**（2026-12-12；9 页/3 图/3 表；cs.CV；paper **arXiv nonexclusive-distrib 1.0**；无 venue/comments）；Miaoxin Shen（清华大学车辆与运载学院/智能绿色车辆与交通全国重点实验室/中国科学院大学）、Yunong Mao（清华大学/内蒙古大学）、Lei He*（清华大学，通讯）；**paper-only 无公开 repo/代码/权重/数据**（GitHub 标题检索 0；无代码 URL）；
  - **方法/结果（论文，未实测）**：面向闭环 AD 训练/评测的**3DGS 外推视角合成（EVS）**（自车偏离记录轨迹：变道/避障/超车）：① **Co-Seed** 互补高斯初始化——重要性采样视觉几何提供稠密静态覆盖+多帧 LiDAR/参数化几何建模动态物体（5×5 cells、ε0.2、βd0.5、mmax3、最多700,000静态点）；② **RDC** 可靠深度校正——LiDAR 残差+对称多视角约束（共享虚拟相机）定位不可靠深度并选择性校正（δabs0.25m、δrel0.05、K=8；Pbad>0.6 区域2像素闭运算且需≥5错误点+≥0.5m²；B-spline间距8px；λL/λMV/λsm=(1,1,5)；校正范围0.8–1.2；4次对应更新；每深度估计最多1,500 camera-z-buffered LiDAR prompts）；③ **SurfGuide** 表面引导外推监督——保边界表面+目标视角可见性推理，在左右横向偏移0.5/1/1.5/2.0m 生成几何/可见性一致的离轨迹 RGB-D 监督，mask 掉出视野/无效深度/被拒边界/未解遮挡洞；观测视角 RGB L1/SSIM/inverse-depth 权重0.8/0.2/0.1，外推 RGB/inverse-depth 各0.1（500步后启用）；densification/pruning 仅用观测视角统计。评测：Waymo 8个高复杂动态场景（OmniRe选），前/左前/右前3相机640×960；观测重建+时间插值 PSNR（full/human/vehicle），离轨迹因无GT仅定性；CARLA 同步五场景基准，固定内参/朝向在 lateral1/2/3m 采集 held-out GT，full-image PSNR（CARLA版本未写）。**Table I Waymo**：观测重建 ROS-EVS **34.5183/28.0114/28.9090**（full/human/vehicle）vs OmniRe34.3697/27.9757/28.7597、PVG33.7388/25.5600/26.0024、StreetGS31.7925/23.1420/28.0053、SplatAD29.8017/17.2281/28.9522、BézierGS29.2970/22.9701/24.8825；full +0.15dB vs OmniRe，human最高，vehicle略低于OmniRe/SplatAD；时间插值 **32.7654/24.2569/27.5752** vs OmniRe32.6437/24.2560/27.4545、PVG31.0861/22.1731/22.9167、StreetGS30.9393/22.0889/26.5694、SplatAD29.2771/16.8282/27.8341、BézierGS27.9855/21.8187/23.5147（~+0.12dB）。**Table II CARLA**：观测重建 **34.1150** 最高（SplatAD34.0071、OmniRe33.9039、StreetGS33.2198、PVG33.0934；+0.11/+0.21）；横向外推 Right3/2/1m, Left1/2/3m **24.5955/26.3346/28.6083 / 28.4156/26.2182/24.5025** vs SplatAD24.5131/25.9654/27.7552/27.7304/25.8488/24.3840、StreetGS24.2629/25.7796/27.8202/27.6850/25.5480/24.0188、OmniRe23.3846/25.1506/27.4840/27.1284/24.8572/23.2044、PVG20.1067/21.7941/24.0949/24.1505/22.0530/20.6483；方向平均 **28.51/26.28/24.55dB**（1/2/3m），比最强可比基线高 +0.76/+0.37/+0.10dB，六设置全第一；3m 超出训练最大2m 仍最佳。**Table III 消融 CARLA**：V0(无组件)33.9039/外推23.2044/24.8572/27.1284/27.4840/25.1506/23.3846（与OmniRe行相同）；V1(+Co-Seed)34.1394/外推+0.44–0.51dB（23.6821/25.3256/27.6409/27.9324/25.5903/23.8208）；V2(+RDC)34.1463/外推23.6107/25.2731/27.6388/27.9095/25.5475/23.7557；V3(+SurfGuide)34.1150/外推24.5025/26.2182/28.4156/28.6083/26.3346/24.5955（SurfGuide 比V2 +0.70–0.95dB；完整比V0 +1.12–1.36dB，保持观测重建）。
  - **审计/边界**：paper-only 无代码/权重/数据（snapshot仅4元数据文件；无代码许可）；Waymo/CARLA/3DGS基线上游条款独立；局限：新暴露（disoccluded）未见区域欠约束/模糊（未来 uncertainty-aware 多假设 3D completion/生成先验）；Waymo 离轨迹无GT仅定性；CARLA 仅5场景/3前相机/1–3m、CARLA版本/Town/route/sensor 契约未写；离线3DGS重建/渲染，非 planner/动作/控制/CARLA0.9.16闭环/S7 fixed-rig6V/S5 work-zone/LEAD；**S7/S5 闭环仿真/渲染/外推视角合成 watchlist**（不改S7顺序/SafeDriveVLA fallback/S5教师路线）；
- **UniDriveDreamer2**：
  - **UniDriveDreamer2: Geometry-Guided Dual-Stream Diffusion for Joint Driving Video and LiDAR Generation**，arXiv **2612.20349v1**（2026-12-13；30页含补充；14图=5主+9补充；8表=5主+3补充；cs.CV；paper **arXiv nonexclusive-distrib 1.0**；无venue/comments；PDF ©2026 GigaAI）；Ziang Cui、ZhangZichuan、Jiagang Zhu、Li Ang、Tingdong Yu、Guosheng Zhao、Chaojun Ni、Xiaofeng Wang、Jiming Mao、Guan Huang、Weilong Hu、Fei Xiansong、Xiaoqi Jiang、Xiaxue、Zheng Zhu*（GigaAI/北京大学/清华大学/Chery International）；**paper-only 无公开 repo/代码/权重/数据**（GitHub标题检索0；无代码URL；OpenDWM链接是基线）；
  - **方法/结果（论文，未实测）**：**几何引导双流扩散联合生成多视角 RGB 视频+LiDAR 序列**（非驾驶规划器/CARLA环境）：输入一帧观测 RGB-LiDAR 对+HD map/3D box layout+ego motion+文本，生成 **16 个未来帧对**（6视角 RGB768×432 + LiDAR体素/点云）；独立 **RGB Video DiT** 与 **BEV LiDAR DiT** 通过 **3 个双向桥**连接（标定投影+反向索引、深度引导特征选择、null option；共享 depth/height/visibility 监督仅训练期）。RGB分支：首帧 history conditioning+同时间环形跨视角 attention（CVA）；768×432 底部复制 pad 至448 经冻结因果视频 VAE latent[48,5,28,48]再裁回；地图/3D box按标定/ego pose投影成layout图。LiDAR分支：640×640 BEV网格、0.16m pitch、覆盖[-51.2,51.2)²m、96非均匀高度bin[-2,10)m，体素占据[96,17,640,640]；**ray-aware temporal VAE**（17帧窗口32通道 latent[32,5,80,80]；时间下采样8/空间4）+**surface-ray decoding**（ray-nearest fallback）恢复亚体素几何/扫描线；语义类别+显式高度 layout 控制物体；**pose-local temporal attention + physical RoPE**（真实时间与场景XY而非网格索引）；冻结VAE、LoRA适配器+三桥训练。数据/评测：nuScenes 698 train/149 val scenes；对齐 RGB-LiDAR 子集 **4,429 train/906 val windows**（1观测+16未来）；6视角768×432；Waymo仅定性LiDAR观察；指标 FID/FVD视频、JSD/MMD（BEV直方图，MMD×10^4）、对称非平方Chamfer distance(m)、point F1；固定scene/frame+seed；short-window GT首帧 vs AR反馈；几何分数排除条件首帧；Table1 跨论文协议不一；下游 BEVFusion 3D检测：真实28,130 nuScenes样本 vs +5,000生成RGB-LiDAR（intensity置零）。**Table1 nuScenes**：Ours **FID2.63、FVD10.31、10^4×MMD0.18、JSD0.028** vs UniDriveDreamer **2.81/11.44/0.27/0.039**（FID−6.41%、FVD−9.88%、JSD−28.21%、MMD−33.33%）；Genesis(first frame)4.24/16.95；MagicDrive-V2 20.91/94.84；UniScene6.12/70.52/MMD1.53/JSD0.072；LaGen(LiDAR-only)MMD0.11/JSD0.0277；协议不一。**Table2 BEVFusion val**：real-only **mAP67.71/NDS70.71** → real+5,000 generated **68.02/70.87**（+0.31/+0.16 pp）。**Table3 pose-local attn+RoPE（149 val scenes, stride9）**：w/o CD0.182202/F1@0.1m57.989/F1@0.2m78.677/F1@0.5m92.343；w/ **CD0.180014/58.052/78.842/92.489**（CD−1.20%）。**Table4 decoder**：voxel centers CD0.208492/F1@0.1 49.370/F1@0.2 74.414；surface-ray center0.180014/58.052/78.842；surface-ray ray-nearest **0.178985/58.119/79.048**（vs voxel centers CD−14.15%、F1@0.1+8.75pp、F1@0.2+4.63pp；vs center fallback CD−1.03mm/F1@0.2+0.21pp）。**Table5 joint fusion**：independent FID3.18/FVD13.50/CD0.178985；standard joint2.67/10.39/0.179544；geometry-aware **2.63/10.31/0.178663**（vs dense FID2.67→2.63/FVD10.39→10.31/CD−0.881mm；vs independent FID−17.30%/FVD−23.63%/CD−0.322mm）。
  - **审计/边界**：paper-only 无代码/权重/数据（snapshot仅4元数据文件；无代码许可）；nuScenes/Waymo/VAE/OpenDWM/BEVFusion上游条款独立未下载；局限：推理需提供**未来 HD map、3D box、ego poses、文本**（非在线预测）；定量仅nuScenes（Waymo只定性LiDAR）；Table1 跨论文协议不一；下游检测增益小（+0.31 mAP/+0.16 NDS）；无闭环驾驶/安全/实时控制/CARLA0.9.16/fixed-rig6V/S5 work-zone；6视角生成非S7 fixed-rig6V 1600×900+radar/LiDAR契约；**S7/S5 多视角RGB+LiDAR生成/数据增强 watchlist**（不改S7顺序/SafeDriveVLA fallback/S5教师路线）；
- 未证明：ROS-EVS 代码/数据/权重复现、Waymo/CARLA 3DGS训练渲染、VRAM/延迟、S7/S5迁移；UniDriveDreamer2 代码/权重/数据复现、nuScenes/Waymo训练生成、下游复现、S7/S5迁移。**CPU-only；未跑 GPU/CARLA/Waymo/nuScenes/权重/数据**（仅元数据静态检查）。
- 详见 `ROS_EVS_NOTE.md`、`UNIDRIVEDREAMER2_NOTE.md`、`experiments/ad_models/README.md` 7hm/7hn。

### Round 216（本轮新增：Can a Driving World Model Take Both Exits?（评测/审计 paper-only）+ CA-DBRMs（安全评测综述 paper-only））

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **Can a Driving World Model Take Both Exits?**（arXiv **2612.20678v1**，20页/7图/6表，technical report，cs.CV/cs.LG/cs.RO，arXiv nonexclusive-distrib 1.0，无venue，Hello Robotaxi；对驾驶模型/世界模型/规划器的三阶段反事实可识别性审计：channel sufficiency + 四格交互阈值/theorem + observer/Vista 编辑误差；paper-only 无代码/权重；评测/世界模型审计 watchlist）与 **CA-DBRMs**（arXiv **2612.14304v1**，16页/2图/2表，cs.AI/cs.CY/cs.HC/cs.RO，arXiv nonexclusive-distrib 1.0，ATS 2026 breakout-session chapter/preprint，Waymo/Leeds/JRC/JARI/cogniBIT/fka；8个 CA-DBRM 综述 + 验证/材料 Table 1 + 法规/标准 Table 2 + preventable-boundary 与开放挑战；paper-only 无代码/数据；安全评测/法规 benchmark watchlist）；未重复既有条目。
- **Can a Driving World Model Take Both Exits?**：
  - **Can a Driving World Model Take Both Exits? Shortcut Certificates, Interaction Thresholds, and Observer Error**，arXiv **2612.20678v1**（2026-12-13；20页/7图/6表；technical report；cs.CV主类/cs.LG/cs.RO；paper **arXiv nonexclusive-distrib 1.0**；无venue/acceptance；PDF封面 Hello Robotaxi）；作者 Tianyi Yang、Jiazhe Wang、Jianyun Xu；**paper-only 无公开repo/代码/权重**（GitHub标题检索0；论文提及 companion/optional image program 但无URL；私有WAM v5.2/地图/raw footage受限）；
  - **方法/结果（论文，未实测）**：非新驾驶模型/环境，而是**三阶段反事实可识别性审计**：① **Stage I channel sufficiency**：私有30个held-out路口、7相机历史、WAM v5.2（4次联合去噪action/video；steering干预第7–20层将gated action/navigation对future-video特征贡献×20）；**完全camera-blind的30m路径规则在29.67–82.49m所有距离解出全部60/60 paired histories（30/30站点）**（development 29.20–55.86m；2m corridor 31.67–80.49m）；Table1 both/site/error(m)：Route 30m **60/30/7.81**、current speed 8/3/11.64、steered length 28/8/4.84、Model native **0/0/4.52**、Model steered 16/2/3.66；排名相反：30m规则paired-exit胜但factual error在48/60历史更大，平均+4.15m，paired 95% CI [+2.63,+5.92]；加4m endpoint要求后route 13 vs steering 10，hindsight-optimal station仍27成功。公开70个nuScenes地点（31 Boston/39 Singapore）+原32起点：原32无公共区间，扩展70存在公共区间 **[12.76,14.87]m**（w=2m仍成立；m=2m [13.43,14.87]m）；单图像列bus规则通过 **70/70** near站点；相同检测框相反目标击败全部确定性box-only预测器（70站点）；column规则420/560单决策但0/70八格站点，加width阈值恢复70；marker控件Table2：column+width 0、fixed bottom row **67**（hindsight 367–401px）、nominal camera 0、other-city camera 67、padding+fixed row 67、measured camera 70；仅检测key的确定性规则最多1212单决策但 **0完整站点**（独立随机≤1/16/站点）；② **Stage II interaction**：四格分解 `Y_rc=u+Pr+Qc+J_rc`, `J=¼Σ rc Y_rc`；Theorem 1尖锐界 `inf||Y−f(r)−g(c)||∞=|J|`、`inf||Y−h(f(r)+g(c))||∞=(|J|−ℓ)+`（ℓ=min(|P|,|Q|)）、`max_t min_rc(Y_rc−t)=J−L`（L=max(|P|,|Q|)）；J>0且ℓ<J≤L区域排除所有加性得分公共单调变换但无公共阈值满足四决策；Theorem 2/3总变差/Wasserstein下界与重复输入冲突描述；③ **Stage III observer reliability**：Vista 32站点面板separation edit 25/32同时stop/go vs随机控制2；数值路径12相对转弯vs随机1但0/32达两绝对端点（仅5/22运动足够）；road reader original/fixed/projected真实drive MAE **1.88/5.44/3.65m**，sparse tracker无法解41投影影片；生成后加物体改变 **46/280** crossing决策（0 unresolved），编辑初始图像改变76；temporal median **46→17/280** 却在20 vs 17站点错误排除对加性和的单调响应，在70冻结相机消44假crossing但真实drive漏检 **3→9**（净损失全在夜间）；夜间08/51实际行驶 **14.20/22.10m**、21帧全不同但拟合displacement/yaw/validity与重复首帧逐比特相同；确定性读取器至少一对必错、最佳≤ **52/54** crossing–replay对；双盲读者 κ=**0.839**、9/10矛盾拼接一致，物理读取器 **0/10**；真实交通51运动片段+22 clear controls中央拟合从未越过1m线（侧区2片段>5.1m；无自然发生率估计）。
  - **审计/边界**：paper-only无代码/权重（GitHub检索0；companion/optional image program无URL；snapshot仅4元数据文件）；无代码/数据许可；nuScenes图像CC BY-NC-SA 4.0/dataset terms、Vista/openpilot外部条款独立未下载；私有WAM/地图/raw footage受限；局限：公开起点仅nuScenes一个数据集、编辑输入可能OOD、goal/path冲突/无正式stop rule/绕障碍可能算失败、失败不能确定原因、passing不建立roadworthiness、合成攻击无自然发生率；无传感器/动作接口、非planner/CARLA0.9.16闭环/S7 fixed-rig6V/S5 work-zone/LEAD；**S7/S5反事实评测/世界模型审计watchlist**（不改S7顺序/SafeDriveVLA fallback/S5教师路线）；
- **CA-DBRMs**：
  - **Collision Avoidance Driving Behavior Reference Models (CA-DBRMs): An emerging safety tool for ADS researchers, developers and regulators**，arXiv **2612.14304v1**（2026-12-09；16页/2图/2表；cs.AI主类/cs.CY/cs.HC/cs.RO；paper **arXiv nonexclusive-distrib 1.0**；ATS 2026 breakout-session chapter/preprint，PDF元数据 `ATS26 CA-DBRM chapter - FINAL - preprint.docx`；无期刊/会议录用声明）；作者 Johan Engström*（Waymo LLC）、Gustav Markkula（Leeds University）、Amitai Bin-Nun（Waymo LLC）、Adrian Zlocki（fka）、Riccardo Donà（Joint Research Centre for the European Commission）、Sou Kitajima（JARI）、Hiroki Nakamura（JARI）、Lukas Brostek（cogniBIT）；**paper-only 无本章repo/代码/数据/权重**（GitHub标题检索0）；
  - **内容/结果（综述/立场章节，无定量实验，未实测）**：DBRM=用于评测ADS的驾驶行为基准模型；CA-DBRM聚焦交通冲突中碰撞避免行为（evasive braking/steering），区分initiator/responder（聚焦responder）；两类用途=行为要求验证（认证/法规，如UNECE R157；本章聚焦）与安全影响分析。综述 **8个 CA-DBRM**：Wang et al. merging、JAMA CCDM、FSM、BMW SCM、Waymo NIEON、Waymo Reference Driver (ReD)、Nuro fractional collision model (Roy-Singh et al.)、CogniBIT；几乎全部启发式/机理、仅CogniBIT含神经网络；8个均人类参考、无非人类CA-DBRM（更广义DBRM有安全包络/RSS/可达集/交通规则/神经网络）；Table1验证/材料：多数验证avoidance behavior、较少数验证collision frequency、**仅Nuro验证部分collision severity**；多数有open code、**仅Waymo ReD与Wang et al.共享validation data**；仅CogniBIT closed-source、其余published无NN；Table2法规/标准：UN R157 ALKS（显式JAMA CCDM+FSM；in force）、EU 2022/1426（引用R157+基础运动学responder+统计参考；in force）、**UN GTR No. 26 ADS（C&C目标安全等级，制造商safety case论证，无具体模型；2027生效）**、JAMA Framework 4.0（in force/ongoing）、China GB 44721-2026（2027新车型强制）、UK AV Act 2024（C&C法定阈值，具体DBRM待secondary legislation）、US NHTSA（无type approval/C&C reference；research only）、ISO 34502（引用R157 CCDM）、IEEE 2846（他车假设）、UL 4600/ISO TS 5083（models as safety-case evidence）、SAE J3330（制定中共享语言）。**Preventable boundary**：在场景参数范围仿真CA-DBRM或Monte Carlo判断碰撞/伤害相对基准是否可预防，筛选 reasonably foreseeable × preventable 象限（Figure 2）靠近边界场景测试；IEEE p2846定义 reasonably foreseeable = technically possible + credible/measurable occurrence rate（无共识客观判据）；preventability相对基准非绝对物理可避性。**6项开放挑战**：benchmark定义（ideal vs realistic C&C、罕见失误、多性能档位）、数据可追溯/透明、适用范围、行为完整性（braking/steering/mitigation/interaction；闭环在线重规划 vs 开环ballistic；不确定性/他车交互；行为相似 vs 结果等价）、可解释性（white-box vs black-box）、验证/监管接受（human-likeness评分、ground truth数据、标准化验证）；CA-DBRM仅覆盖碰撞避免，不覆盖conflict avoidance/预判、异常场景、极端天气、道路规则等。
  - **审计/边界**：paper-only无代码/数据/权重（snapshot仅4元数据文件）；无本章许可；外部CA-DBRM/数据/法规文本条款独立未下载；综述/breakout章节、无新模型/代码/定量实验、模型清单可能不完全、验证仅报告是否做过不代表validity；无传感器/动作/route、非模型/规划器/CARLA0.9.16/S7 fixed-rig6V/S5 work-zone/LEAD；**S7/S5安全评测/法规 benchmark watchlist**（不改S7顺序/SafeDriveVLA fallback/S5教师路线）；
- 未证明：两份论文的代码/数据/权重复现、CA-DBRM定量验证、nuScenes/Vista/openpilot执行、私有WAM v5.2/外部CA-DBRM复现、VRAM/延迟、S7/S5迁移。**CPU-only；未跑GPU/CARLA/nuScenes/Vista/权重/数据**（仅元数据静态检查）。
- 详见 `WM_BOTH_EXITS_NOTE.md`、`CA_DBRMS_NOTE.md`、`experiments/ad_models/README.md` 7ho/7hp。

### Round 217（本轮新增：OpenCDA-MARL（CARLA+SUMO 协同交叉口 MARL 环境，代码级/CPU 检查）+ PaDO（相机 3D 全景占据，AAAI 2027；repo 占位/paper-only））

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **OpenCDA-MARL**（arXiv **2612.11749v1**，IEEE RA-L 2026，DOI 10.1109/LRA.2026.3664656；public repo `radar-lab/OpenCDA-MARL` commit `4304580415eaab40fb54500686f98a26f2a87884` v2.2.1；代码级审计：440 Python/86,782 行 AST、52 config YAML、纯 Python action_space 合约、许可证/文档/CARLA支持矩阵；CARLA+SUMO 协同交叉口 MARL 基准 watchlist；自有代码 Apache-2.0 + vendored OpenCDA core UCLA 学术许可限制）与 **PaDO**（arXiv **2612.16394v1**，AAAI 2027 accepted，相机 3D panoptic/semantic occupancy + 3D detection；官方 repo `cvlab-uos/PaDO` 仅 README.md 7 字节占位、无 LICENSE/代码/权重；感知 watchlist）；未重复既有条目。
- **OpenCDA-MARL**：
  - **OpenCDA-MARL: A Unified Benchmarking Framework for Cooperative Autonomous Intersection Management with Multi-Agent Reinforcement Learning**，arXiv **2612.11749v1**（2026-10-30；8页/4图/3表；cs.LG主类/cs.MA/cs.RO；paper **arXiv nonexclusive-distrib 1.0** + IEEE personal-use notice；**IEEE RA-L vol.11 no.4 pp.4291–4298 April 2026，DOI 10.1109/LRA.2026.3664656，accepted 2026-01-26**；University of Arizona ECE：Lihao Guo、Louis Liu、Jiahao Tang、Bo Liu、Siyang Cao*）；repo **`radar-lab/OpenCDA-MARL` commit `4304580415eaab40fb54500686f98a26f2a87884`**（v2.2.1，2026-10-28/29）；
  - **方法/环境（论文，未实测）**：扩展 OpenCDA 的 **CARLA+SUMO 协同驾驶自动化/自主交叉口管理（AIM）多智能体 RL 基准平台**（非 S7 fixed-rig6V planner/非 S5 work-zone）：① **43D TTC 增强观测** = 8D 自车（rel_x、rel_y、speed、heading_angle、dist_to_intersection、dist_to_front_vehicle、lane_position、waypoint_buffer）+ 5 近邻车 ×7 特征（rel_x、rel_y、rel_vx、rel_vy、heading_diff、distance、ttc；恒速 TTC、碰撞半径 4.0m、max_ttc 10s；`td3_43d` config detection_radius 30m、max_vehicles5、features_per_vehicle7、include_ttc true、max_relative_velocity40m/s；`nearby.py`/`world_snapshot.py` 默认 detection radius50m）；② **cooperative yielding reward**（代码 `dense_intersection_v1`: yielding_ttc_threshold3.0s/yielding_speed_drop5.0km/h/yielding_bonus0.5，另有 clearance0.3/threshold30m；RAL-era config 用 `simple_progress_v1`；内置 profiles 还有 cooperative/competitive_v1/v2 等）；③ **LSTM 多智能体上下文编码器**（距离排序邻居序列）；CTDE MARL 基线 MATD3(8D/43D)、MADQN、MAPPO、MASAC + rule-based/behavior/vanilla；场景：无信号四岔路口自定义 `intersection_local_xodr`/`intersection.xodr`，5 车型，100/200/300 vph flows（300 vph 时80–120辆、距中心56m生成、目标35–50km/h ±20%），**dt=0.05s（20Hz）、max_steps=2400（120s）**、500 episodes；策略观测低维 state/V2X（默认 `perception.activate=false`、`localization.activate=false` ground truth、`v2x.enabled=false`），**无 camera/LiDAR/radar**；动作 1D 目标速度连续 [10,65] km/h（MASAC [0,65] 可完全让行；DQN 离散 [15,30,45,60]）或 v2.2.1 可选 `path_speed`（4 语义路径动作 left/straight/right/keep + speed，decision zone 30m）；非 6×2 waypoint/steering-throttle。
  - **结果（论文 Table III，未实测；100/200/300 vph：Success%/Collision%/Throughput veh/h）**：MADQN 8D 90.0/10.0/1130、67.5/32.5/1635、63.3/36.7/2400；MAPPO 8D 80.0/20.0/980、65.0/35.0/1589、63.3/36.7/2349；MASAC 8D **100.0/0.0/1259、67.5/32.5/1677、75.0/25.0/2847**；MATD3 8D 100.0/0.0/1260、70.0/30.0/1739、71.7/28.3/2721；MATD3 43D 100.0/0.0/1260、70.0/30.0/1739、71.7/28.3/2723；Rule-based 90.0/10.0/1128、72.5/27.5/1795、55.8/44.2/2031；Behavior 80.0/20.0/976、65.0/35.0/1599、66.7/33.3/2472。300 vph MASAC 最佳（75%/25%/2847，吞吐较 rule-based +40.2%），MATD3-43D 相对 MADQN 8D +13% 但低于 MASAC 8D 4.6%；MARL 300 vph 碰撞率仍 25–36.7%。训练/网络：500 episodes；MATD3-43D LSTM256 actor/critic[512,256] LR1e-4/1e-3 replay100k batch256；MATD3-8D/MADQN LSTM256；MAPPO LSTM128[256,256] batch32；MASAC LSTM128[256,256] LR3e-4 replay25k batch256。局限：单交叉口、理想通信、sim-to-real gap、混合自治/大规模城市协同未解、无传感器噪声/V2X延迟/HIL。
  - **代码级/CPU 检查（commit v2.2.1）**：snapshot 稀疏 `code/` 检出（8.0MB；567 文件含 440 Python/86,782 行全部 AST 通过；52 bundled config YAML PyYAML 通过）；纯 Python `action_space.py` 导入执行测试通过（speed_only→keep_current/tao_fixed；path_speed learned→marl/4 actions；rule_based+decision zone approach/30m；缺 action_space/非法 mode/legacy intent_policy/vector interface 均 ValueError；baseline 默认注入 speed_only）；`docs/carla-version-support.md`：CARLA **0.9.16 Linux cp310（Ubuntu24.04）training-validated**（MASAC/PCMASAC/MAPPO/PCMAPPO 训练完成、world reload、checkpoint save/resume、并行）、0.9.15 Linux fallback wheel 未接线、0.10.0 experimental import-only（文档不宣称支持）、Windows 0.9.16 cp312 默认/0.9.15 cp312 兼容；CARLA server 不在包内（`--carla-bin`/Docker）；**SUMO backend 打包 eclipse-sumo 可无 CARLA 运行（README 约10ms/step）**；public wheel 去掉 UCLA 路径、仅 SUMO；注册算法 matd3/pcmatd3/masac/pcmasac/mappo/pcmappo/dqn/q_learning + PCMA 多目标、PettingZoo ParallelEnv、插件入口、matrix launcher、SQLite/web monitor；snapshot **排除且未下载** `opencda_marl/_bundled/checkpoints/ral/*.pth`（tree 列7个/22.03MB）、`dependencies/whl/carla-*.whl`（6个/82.56MB）、map/fbx 资产（~32MB）、docs images；snapshot 内 `.pth/.whl/.fbx` 计数0。
  - **许可/边界**：**自有代码 Apache-2.0**（LICENSE/NOTICE，Copyright 2025-2026 Lihao Guo/Radar Lab）；**vendored OpenCDA core 及衍生文件 UCLA Academic Software License（仅学术/非营利、禁止进一步转让、商业联系 UCLA）**；CARLA 代码 MIT；CARLA map/assets CC-BY；完整 repo/CARLA 系统不可进商业提交镜像；public wheel 仅 SUMO（Apache-2.0 AND MIT）。非 S7 fixed-rig6V 规划器/S5 教师；无 camera/LiDAR/radar 观测、无 6×2 waypoint/route XML、无 B2D 220/0.0.4/Longest6/S5 work-zone；**S7/S5 CARLA+SUMO 协同交叉口 MARL 环境/benchmark watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）；未跑 CARLA/SUMO/GPU/torch；
- **PaDO**：
  - **PaDO: Bridging Sparse Detection and Dense Occupancy for 3D Panoptic Driving Scene Understanding**，arXiv **2612.16394v1**（2026-12-10；20页含补充；cs.CV；paper **arXiv nonexclusive-distrib 1.0**；**AAAI 2027 accepted**）；作者 Hanyoung An*、Sungwoo Park*（University of Seoul ECE）、Suhyeon Lee†（Korea Electronics Technology Institute）、Hongje Seong†（University of Seoul）；官方 repo `cvlab-uos/PaDO` 经 GitHub API 核验 **仅 README.md 7 字节 `# PaDO` 占位、无 LICENSE（null）、无代码/权重/数据**，commit `b200709c186819a913bfab7d6733b2e1969f64d8`（2026-12-12 first commit）；
  - **方法/结果（论文，未实测）**：相机 3D 全景/语义占据 + 3D 检测感知模型（非规划器/CARLA 环境）：检测 query 与占据 query 在统一 decoder 中通过 query-level interaction 联合更新；可学习 **interaction tokens** 聚合共享上下文并在每层回写/细化图像特征；**occupancy-detection alignment loss**（类感知 Hungarian 匹配 + 特征/语义 KL）减小体素-物体监督不一致；推理由语义占据（scene-class 标签、object-class 抑制）+ 检测软体素 mask（box 局部坐标 sigmoid、置信度加权 winner-take-all、θ_pano/θ_mask/θ_overlap 过滤）组合全景并分配实例 ID；R50+FPN，8 帧×6 相机 256×704；Medium 2400 occ+644 det+50 interaction tokens（6 层 decoder width644；Tiny/Small/Medium/Large 600/1200/2400/3600 occ queries，det300/300/644/644）；4×RTX4090 训练（24ep 2d1h、48ep 4d6h）。**Occ3D-nuScenes panoptic Table1** PaDO 24ep **21.8/15.7/22.5/27.2 RayPQ@1/2/4m**（总21.8），超前最佳 HyGE-Occ 17.5 达 **+4.3 点（+24.6%）**，Panoptic-FlashOcc16.0/InstanceBEV15.3/SparseOcc14.1/OffsetOcc9.4；48ep **23.5/17.5/24.3/28.6**。**Semantic Table2（48ep）** **37.1 mIoU / 37.5/44.2/48.3 RayIoU@1/2/4m / 43.3 RayIoU / 8.3 FPS**（panoptic composition 4.9 FPS；composition 83.1ms/frame 占推理40.7%），无 LiDAR 深度监督最强 ALOcc-3D 38.0/43.7、SuperOcc 37.4/43.6 相差 0.9 mIoU/0.4 RayIoU；FB-OCC 39.1/33.5、StreamOcc 41.9/41.1 用 LiDAR 深度监督/visibility masks。**nuScenes val 3D det Table3（24ep）** **42.2 mAP / 50.4 NDS**（vs GUIDE 41.0/51.8、BEVFormer 44.5/53.5、PETR 31.3/38.1、DETR3D 30.3/37.4）。消融 interaction direction parallel 21.5/35.9/40.1/49.6、Occ→Det 21.5/36.0/40.2/49.4、Det→Occ 21.1/35.6/40.5/48.6、full **21.8/36.3/42.2/50.4**（RayPQ/mIoU/mAP/NDS）；components joint baseline21.3/35.6/40.6/49.6→+Alignment21.3/35.8/40.2/49.5→+Token21.6/35.7/41.6/50.3→full21.8/36.3/42.2/50.4；object recall Det64.84→68.71%、Occ40.86→40.99%、both36.83→38.17%；tokens10/25/50/100→21.6/22.0/21.8/21.1 RayPQ；直接 cross-attention 在 24GB GPU OOM 故用 tokens。**PanoBench-CarlaOcc**：zero-shot Occ3D checkpoint 12,000 val frames PaDO mIoU/mean RayPQ 最高（部分 CarlaOcc 类在 Occ3D 合并不能区分）；in-domain PaDO-M 20ep 192×640 8帧6相机 **79.97 IoU / 46.54 mIoU** 语义，全景较 SparseOcc 1/2/4m **+6.9/+8.1/+7.9 RayPQ**。
  - **审计/边界**：官方 repo 占位无代码/权重/LICENSE；snapshot 仅4元数据文件；`test_pado_contract.py` 静态检查通过；无 Occ3D/nuScenes/CarlaOcc/GPU/CARLA；局限：检测分支/token 更新/顺序阈值 composition 额外计算（83.1ms），实时需轻量/并行/学习式组合，24GB GPU OOM 风险；感知-only 非 planner/control/CARLA0.9.16闭环；Occ3D 6相机256×704 8帧非 S7 fixed-rig6V 1600×900+5radar/LiDAR；无 S5 work-zone/LEAD；**S7/S5 相机 3D 全景/语义占据感知 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）；
- 未证明：OpenCDA-MARL CARLA/SUMO 运行、bundled checkpoints 推理/torch 训练/显存延迟/V2X 通信/S7/S5迁移；PaDO 代码/权重/数据复现、Occ3D/nuScenes/CarlaOcc 训练推理/FPS/显存/S7/S5迁移。**CPU-only；未跑 GPU/CARLA/SUMO/torch/权重/数据**（仅元数据/AST/YAML/纯 Python 合约检查）。
- 详见 `OPENCDA_MARL_NOTE.md`、`PADO_NOTE.md`、`experiments/ad_models/README.md` 7hq/7hr。

### Round 218（本轮新增：Learn from Color, Deploy without it（跨传感器 LiDAR 开放词表分割，inference repo 代码级/CPU geometry 检查）+ LiRA-Merge（LiDAR-RADAR 3D 检测在线合并/TTA，AAAI 2027；repo 占位/paper-only））

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **Learn from Color, Deploy without it**（arXiv **2612.14063v1**，CC BY 4.0；公开 inference-only repo `k-shenbagaraj/learn-from-color` commit `0cf622a09f512826ca55410c6ab8aa8cd0cb2cd3`；代码级审计：8 Python AST、纯 numpy geometry.py 合约、无根 LICENSE/DINOv3 条款、HF 权重/数据集未下载；LiDAR 感知 watchlist）与 **LiRA-Merge**（arXiv **2612.21097v1**，AAAI 2027 accepted，KAIST；LiDAR-RADAR 3D 检测 test-time modality rebalancing/online model merging；官方 repo `wooseong97/LiRA-Merge` 仅 README+overview 图、无 LICENSE/代码/权重；LiDAR-RADAR 感知鲁棒性 watchlist）；未重复既有条目。
- **Learn from Color, Deploy without it**：
  - **Learn from Color, Deploy without it: Open-Vocabulary LiDAR Segmentation across Sensors**，arXiv **2612.14063v1**（2026-12-08；8页/4图/4表；cs.CV主类/cs.RO；paper **CC BY 4.0**；无venue/acceptance；作者 Shenbagaraj Kannapiran、Junmin Liu、Ian Miller、Vibhor Sood、Eric Eaton、Camillo Jose Taylor；GRASP Laboratory/University of Pennsylvania + Burro）；公开 **inference-only** repo **`k-shenbagaraj/learn-from-color` commit `0cf622a09f512826ca55410c6ab8aa8cd0cb2cd3`**（2026-12-10）；**无根 LICENSE（GitHub API null），assets/DINOv3-LICENSE.md 为 Meta DINOv3 License**；项目页 `https://k-shenbagaraj.github.io/learn-from-color/`、HF 权重 `shenbax/learn-from-color` revision v1.0、数据集链接**未下载**；README 明说 training code 计划论文录用后发布（当前仅推理）；
  - **方法/结果（论文，未实测）**：**LiDAR-only 开放词表语义/文本条件分割感知模型**（非planner/动作/CARLA环境）：仅训练时用**颜色 LiDAR**（Ouster OS0-128，车载+Clearpath Jackal）由 SAM3 生成 semantic proposals/independent query masks、SigLIP2 生成语言对齐 region descriptors；部署学生仅用 LiDAR 测量（range/reflectivity/validity）+标定。**Residual angular canonicalizer**：硬几何投影把 native returns 按标定 elevation 分箱到 canonical row centers（closest return 胜出、source index tie-break、空格0）；两残差分支用 K 最近 native beam elevations 经高斯先验+学习标量修正/trapezoidal 角宽权重聚合 measurement 与 pointwise features；残差表示=anchor+gated residual+linear projection（g=0/A=0 初始化为硬投影）；方位角对齐共享 1024 列（canonical 垂直 FOV +25°至−25°，128行）。学生 DINOv3（base冻结）+LoRA（attention Q/V）+spherical adapters（循环方位 padding）+detail decoder（融合 transformer 特征与 canonical 输入 feature pyramid）；固定类语义头 + 语言头 scaled cosine+bias sigmoid（独立 mask 可重叠）；beam-subset training 用真实源 beam 变密度/覆盖。**SemanticKITTI Table I** pseudo-label training **43.04 mIoU**→KITTI fine-tune **66.54 mIoU**（+23.50pp；parking/other-ground/motorcyclist 0→48.08/49.41/59.98；低于有监督 RangeFormer73.3，RangeSAM60.9/KPRNet63.1/Lite-HDSeg63.8/MaskRange66.1/CENet64.7/RangeViT64.0）。**室内 Table II** 留出 Ouster OS0-128 teacher agreement Ours **69.44** vs SAM3 reflectivity **32.76**（Ours Chair55.80/Floor87.34/Table30.86/Wall93.40/Person79.77 vs SAM3 17.00/34.88/16.41/38.88/56.64）。**跨传感器冻结模型 Table III**（Resize/Hard/Ours 5类 point IoU）：PandaSet Pandar64 62.50/60.52/**71.30**；GOOSE VLS-128 42.64/43.74/**55.13**；KITTI HDL-64E 46.41/44.95/**66.27**；RELLIS OS1-64 39.95/45.03/**48.37**；POSS Pandora-40 51.63/50.91/**59.09**；RELLIS VLP-32C 36.33/25.42/**42.03**；nuScenes HDL-32E 47.56/38.34/**58.80**；学习残差较 resize +5.70–19.86、较 hard +3.34–21.32；nuScenes building 用更宽 manmade，RELLIS 3类支持 ground 5.03/5.52 低；评测扫描 SemanticKITTI4,071/nuScenes914(23 scenes)/PandaSet2,400(30seq)/GOOSE961/POSS500/RELLIS OS1 2,413/VLP 2,404。**Beam reduction/runtime Table IV**（RTX5090 batch1 mIoU/ms）：128 beams Base67.38/29.53、Large71.44/36.95、Huge+ **73.76**/44.84、SAM3 62.57/119.09；32 beams Huge+ **44.71** vs SAM3 **1.49**；16 beams Huge+ **41.24** vs SAM3 **0.50**；Huge+44.57–45.07ms vs SAM3 108.27–134.99ms（Base~30ms/Large~37ms）；延迟随 beam 数变化小（固定 canonical grid/token 数；不含 file decoding/beam selection/prompt encoding）。
  - **代码级/CPU 检查**：snapshot `code/` 16 个文本/代码文件（README、requirements、Dockerfile、build/run、8 Python 模块、DINOv3 LICENSE 文本；binary demo images/project logo/link SVG 与 examples/ouster-scan.osf 排除）；**8 Python AST 通过**；纯 numpy `geometry.py` 导入测试通过：fixed_azimuths 1024列；nearest_returns 选最近 range/source-id tie-break；align_native_columns 方位角分箱/保留 H 行/过滤无效零负 return/重复取最近/形状/非唯一 elevation/非 finite 方位角抛 ValueError；ouster_native_frame 接受 yaw-only lidar_to_sensor 旋转并拒绝 tilted 旋转；输出 H×1024×3；`predictor.py` 要求 torch.cuda.is_available()+is_bf16_supported()（否则RuntimeError），从 HF `shenbax/learn-from-color` revision v1.0 加载 TorchScript `learn-from-color.pt`；requirements torch2.10.0/transformers4.57.6/ouster-sdk1.0.1；Docker `ros:jazzy-ros-base`+CUDA12.8 wheel+`--gpus all`；新 prompt 下载 SigLIP2 text encoder；无训练代码；`test_learn_from_color_contract.py` 通过并写 `cpu_check_output.txt`；无 torch/CUDA/ROS/HF/CARLA 运行；
  - **审计/边界**：无根 LICENSE；DINOv3 License 仅针对 DINO Materials；HF 权重/数据集条款未验证且未下载；inference-only、感知-only、非 planner/CARLA0.9.16闭环/S7 fixed-rig6V 1600×900+5radar/LiDAR/S5 work-zone/LEAD；canonical +25°至−25°/128×1024 grid 与 Ouster/ROS2 焦点；无6×2 waypoint；**S7/S5 LiDAR 感知 watchlist**（代码级几何检查通过；不改S7顺序/SafeDriveVLA fallback/S5教师路线）；
- **LiRA-Merge**：
  - **LiRA-Merge: Online Model Merging for Test-Time Modality Rebalancing in LiDAR-RADAR 3D Detection**，arXiv **2612.21097v1**（2026-12-13；21页 extended version with appendix；cs.CV主类/cs.LG；paper **arXiv nonexclusive-distrib 1.0** + **AAAI 2027 copyright notice**；**AAAI 2027 accepted**）；作者 Wooseong Jeong*、Yuyeong Chae*、Kuk-Jin Yoon†（KAIST；*共同一作，†通讯）；官方 repo **`wooseong97/LiRA-Merge`** GitHub API核验：**无 LICENSE（null），仅 README.md（2545字节）+ docs/overview.png（469KB），无代码/权重/数据**，commit `08c5bdd6a1c9c6636f0445f8145f93d1370727db`（2026-12-08）；README 称 AAAI 2027 accepted、"Code will be released"；arXiv badge 写 coming soon（但 arXiv 2612.21097 已存在）；
  - **方法/结果（论文，未实测）**：面向 **LiDAR-RADAR 3D 检测**的**在线 TTA/模型合并**感知鲁棒性方法（非planner/CARLA环境）。**Stage 1** 从源检测器 θ0 构造 K=3 **modality-reliance experts**（Full、LiDAR-only、RADAR-only；短源侧微调冻结模态 encoder），task vectors τ_i=θ_i−θ0 编码不同 LiDAR-RADAR 依赖模式并限定在 **cross-modal interaction + detection-head layers**；**Stage 2** 在线部署将参数更新限制在这些 task vectors 张成方向，**仅优化 merging weights**（熵最小化，target stream 无标签、先预测后更新、无replay），方向固定/编码器与检测器冻结（仅合并系数）；轻量源训练 **Modality-availability Router (MRR)** 读 4 帧传感器窗口按可用传感器路由 BN 统计与系数初始化（Full/−L/−R）。评测 K-RADAR（35,000帧同步4D RADAR+LiDAR）、View of Delft（8,642帧）、nuScenes（1,000 scenes），BEVFusion/L4DR；离线合并基线 WA/Task Arithmetic/TIES/AdaMerging/DARE-TIES 与 online TTA Tent/CoTTA/MemCLR/DPO/Reg-TTA3D/CodeMerge/MOS。**Table1 K-RADAR clear→adverse weather avg APBEV/AP3D**：源 BEVFusion 62.90/52.40；Tent 62.72/50.31；CodeMerge 63.68/36.17；**LiRA-Merge 70.19/55.92**（Overcast83.76/71.79、Fog82.21/59.26、Rain78.54/60.39、Sleet34.45/24.33、Light Snow79.37/69.66、Heavy Snow62.81/50.08），较最强 online APBEV +6.51（vs CodeMerge）、AP3D +5.61（vs Tent）；离线合并 TIES62.20/36.10、Task Arithmetic62.10/27.80、WA63.00/27.80、AdaMerging61.40/25.40、DARE-TIES61.90/27.70；CoTTA33.63/9.38、MemCLR9.28/2.81、DPO19.86/7.75、Reg-TTA3D42.95/20.46、MOS36.74/24.83。**Table2 复合天气+完整模态丢失 avg**：源 −R64.02/53.75、−L **1.67/0.35**（缺 LiDAR 近崩溃）；LiRA **−R63.62/53.33、−L53.55/40.52**；CodeMerge −R64.80/51.22、−L51.22/33.32；Task Arithmetic −R65.05/50.53、−L50.53/30.42；缺 LiDAR 较 CodeMerge +2.33 APBEV/+7.20 AP3D，缺 RADAR 与源相当。**Table3 效率**（full-sensor K-RADAR Fog stream 端到端）：**LiRA-Merge 372.00s** vs CoTTA739.97、DPO920.35、MemCLR965.88、MOS1038.12、CodeMerge1044.43、Tent1546.48、Reg-TTA3D3759.36；1.99× speedup vs 最快 competing online CoTTA；单 RTX A6000/stream。**Table4 消融**（avg adverse+missing）：Source32.84/27.05；Task Arithmetic57.79/42.09；Matched Expert55.15/43.14；Tent47.86/38.48；LiRA w/o router57.68/41.69；LiRA+encoders57.96/46.74；**LiRA-Merge58.59/46.93**（较 Matched Expert +3.79 AP3D、较 Task Arithmetic +4.84、较无 router +5.24）。VoD 缺模态全类/难度/条件最强；缺 LiDAR Car-Easy31.74/Pedestrian-Easy40.08 vs 最佳 offline16.70/20.00；nuScenes 附录Table10；MRR 预定义边界零帧路由滞后；online adaptation 约4.0%在线时间。局限：仅 LiDAR+RADAR 两模态，更多模态依赖配置/专家池增大（需 factorized/shared expert bases）；构建三专家需分别短源侧微调与存储；2D 相机模态/光照/镜头退化未涉及；
  - **审计/边界**：repo 仅 README+overview 图片、无 LICENSE/代码/权重/数据；snapshot 仅4元数据文件；`test_lira_merge_contract.py` 静态检查通过；无 K-RADAR/VoD/nuScenes/GPU/CARLA；感知-only、非planner/动作/CARLA0.9.16闭环/S7 fixed-rig6V 6V+1LiDAR+5radar/S5 work-zone/LEAD；K-RADAR 4D RADAR+LiDAR 与 S7 配置不同；需源专家微调/检测器权重/GPU；**S7/S5 LiDAR-RADAR 感知鲁棒性/TTA watchlist**（不改S7顺序/SafeDriveVLA fallback/S5教师路线）；
- 未证明：Learn from Color 模型权重/推理/延迟/训练代码/跨传感器评测复现、GPU/Docker/ROS2/S7/S5迁移；LiRA-Merge 代码/权重/K-RADAR/VoD/nuScenes 训练推理/时间显存/S7/S5迁移。**CPU-only；未跑 GPU/CARLA/torch/CUDA/ROS/HF 权重/数据**（仅元数据/AST/纯 numpy 几何合约检查）。
- 详见 `LEARN_FROM_COLOR_NOTE.md`、`LIRA_MERGE_NOTE.md`、`experiments/ad_models/README.md` 7hs/7ht。

### Round 219（本轮新增：R2V-LiDARGen（路侧→车辆生成式 LiDAR，project-page repo/paper-only）+ SRCE（超稀疏 LiDAR 目标检测，Measurement 在审 preprint/paper-only））

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **R2V-LiDARGen**（arXiv **2612.14275v2**，9页/3表/5图，Tsinghua；项目页 repo `runyih/r2v_lidargen` 仅静态网站/无 LICENSE/无代码权重；路侧→车辆生成式 LiDAR 合成 watchlist）与 **SRCE**（arXiv **2612.14576v1**，36页/12表/7图，Tsinghua；Measurement 在审 preprint；paper-only 无代码/权重；远距离 1–5 returns 超稀疏 LiDAR 检测 watchlist）；未重复既有条目。
- **R2V-LiDARGen**：
  - **R2V-LiDARGen: Cross-Embodiment LiDAR Generation from Roadside Infrastructure to Vehicles**，arXiv **2612.14275v2**（v2 2026-12-10/v1 2026-12-09；9页/3表/5图；cs.CV；paper **arXiv nonexclusive-distrib 1.0** + PDF IEEE submission copyright-transfer notice；无 venue/acceptance）；作者 Runyi Huang、Yuheng Shi、Yichen Zhang、Miao Liu、Lei He*（通讯）、Keqiang Li（清华大学 State Key Laboratory of Intelligent Green Vehicle and Mobility/School of Vehicle and Mobility/College of AI）；项目页 `https://runyih.github.io/r2v_lidargen/`，repo **`runyih/r2v_lidargen`** 经 GitHub API 核验为**静态项目网页仓库**（commit `87cab8c5d2952d2303985d8ac28e92edbf845ed2`，2026-12-10；**无 LICENSE（license null）**；仅 README/index.html/style.css/assets 论文 PDF+images/videos；**无代码/权重/数据**）；R2V-Dataset 自采未发布/未下载；
  - **方法/结果（论文，未实测）**：**路侧基础设施→目标车视角的生成式 LiDAR 合成**（非planner/CARLA环境）：① **Geometry-aware pseudo-image projector**：跨多帧跟踪聚合前景（track-guided foreground densification）+将彩色路侧几何投影到目标车 camera view 形成 R2V pseudo-images；② **P2C-Adapter**：多尺度 residual encoder-decoder+view-conditioned modulation 将 R2V pseudo-image latents 对齐到 vehicle-side camera latent 域（image encoders 冻结）；③ **Vehicle-domain prior**：预训练 camera-conditioned ImageToLidar/Cosmos-Drive-Dreams 先在车辆相机+目标 Pandar64 LiDAR 对上微调以捕获传感器采样特性，再用对齐 R2V conditions 微调；LiDAR range-map tokenizer 微调；推理只需路侧观测+目标车变换。数据 **R2V-Dataset**：自采城市交叉口 89 同步 clips，路侧 4 LiDAR+4 pinhole cameras（合并点云），车辆 Pandar64+7 surround cameras；60/15/14 train/val/test clips；高空间重叠目标车段 20 连续帧/段 → **82/14/20 segments = 1,640/280/400 帧**；定量 held-out 400-frame test。指标 CD（6.5–90m）、JSD、MMD、range-map PSNR/SSIM、view-wise CD；4×NVIDIA A100 80GB，P2C lr1e-4/final generator lr1e-5。**Table I** R2V **CD1.7035/JSD0.0546/MMD2.4034e-5** vs RS2AD-LiDAR 1.7482/0.1430/3.1400e-4、adapted RangeLDM 2.4456/0.0627/3.0947e-5；CD 较 RS2AD-LiDAR −2.56%、较 RangeLDM −30.34%，三项最佳。**Table II view-wise CD**（FW/RL/RR 条件；FN/FL/FR/RN 其余）：R2V 1.7448/1.0199/1.0439/2.0675/2.0671/2.3795/1.0239；RS2AD 2.1273/1.2357/1.6869/2.8287/2.0004/1.9591/1.6629；RangeLDM 3.2422/2.0194/2.0937/2.8824/2.6371/3.0197/1.9540；R2V 在 FW/RL/RR/FN/RN 最佳，FL/FR 2.0671/2.3795 不如 RS2AD 2.0004/1.9591（条件 FOV 外几何指导有限）。**Table III 消融**（CD/PSNR/SSIM/JSD/MMD）：ID1 无密集前景 1.7935/11.3755/0.3979/0.0591/3.3936e-5（CD+5.28%）；ID2 无 P2C 2.5489/11.1416/0.3945/0.0543/2.4553e-5（CD **+49.63%** 最大退化，JSD低0.55%但不抵消其余退化）；ID3 无 prior init 2.4398/11.0381/0.3833/0.0572/2.4952e-5（CD **+43.22%**）；ID4 完整 **1.7035/11.4176/0.4004/0.0546/2.4034e-5**。下游：真实 vehicle-side LiDAR 训练的 PointPillars 直接用于生成 LiDAR（不在生成数据微调），交通参与者仍可检测（Fig.5 定性，**无定量 mAP/NDS**）。局限：仅 3 个目标视角条件相机、联合 FOV 非 360°，FOV 外动态参与者难恢复；未来更广多视角条件/生成先验；R2V-Dataset 单交叉口/400帧测试；无闭环/雷达/施工区。
  - **审计/边界**：repo 为静态项目页、无代码/权重/数据/LICENSE；snapshot 仅 4 元数据文件；`test_r2v_lidargen_contract.py` 静态检查通过；无 GPU/CARLA/A100/数据；离线生成式 LiDAR 合成非 planner/策略/动作/CARLA0.9.16闭环/S7 fixed-rig6V 1600×900+5radar/LiDAR/S5 work-zone/LEAD；预训练 ImageToLidar/RangeLDM/RS2AD-LiDAR 上游条款独立；**S7/S5 LiDAR 数据生成/合成 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）；
- **SRCE**：
  - **SRCE: Sensor-Relative Context Encoding for Ultra-Sparse LiDAR Object Detection**，arXiv **2612.14576v1**（2026-12-09；36页/12表/7图；cs.CV；paper **arXiv nonexclusive-distrib 1.0**；preprint of manuscript under review at **Measurement**，无录用声明）；作者 Xin Zhao、Kun Jiang、Mengmeng Yang、Diange Yang*（通讯；清华大学 School of Vehicle and Mobility/State Key Lab of Intelligent Green Vehicle and Mobility）；**paper-only 无公开 repo/代码/权重/数据**（GitHub 标题检索 0；论文/abs 无代码 URL）；
  - **方法/结果（论文，未实测）**：**单帧超稀疏 LiDAR 3D 目标检测**上下文编码（非planner/CARLA环境）：用**传感器原点**定义 inward/outward 方向 + **邻近已观测表面**提供局部高度参考，编码 **local support、inward–outward distributions、relative height**（9 个 measurement descriptors）；轻量共享 encoder（9→64→128 MLP，**9,088 可训练参数**）；**conditional residual fusion** 用 measured-input encoder 响应减 zero-input 响应（最后线性层零初始化，初始残差 0），由 range 与 cell-count 条件决定在 sparse feature diffusion 前注入检测特征；插入 FSHNet backbone，保留原检测器/检测 loss；无额外传感器/时序输入、无需 class label。评测：nuScenes 主实验 17,978/5,239/4,913 train/dev/eval frames，十类，40–50m 且 1–5 retained returns 目标，BEV crop |x|,|y|<51.2m；五 epochs、batch8、seed666、单帧；阈值在 dev 按 0.25 FP/class/dev frame 校准（另 0.5/1/2.5/5）后冻结；指标 TP、实测 FP/frame、**自定义 center-distance sparse AP**（匹配 0.5/1/2/4m，忽略 valid dense/out-of-scope 目标；**区别于官方 nuScenes mAP/NDS 与 Waymo AP/APH**）；主配置单 seed。跨数据集分别训练评估：Waymo 28,845/3,035/8,069 frames（2类 vehicle/pedestrian，converted LiDAR，effective train 28,426，每5帧）与 STF 8,989/2,257/1,745 frames（car/pedestrian，strongest-return cache，camera-left FOV，effective train 7,707）。**Table 2 nuScenes 4,913 holdout**：**SRCE car TP841/FP0.2559、ped TP475/FP0.5184、十类 sparse mean AP8.0683%、total FP/frame2.8852** vs FSHNet car816/0.2748、ped428/0.5652、mean AP7.6607%、total FP2.4146；SAFDNet6.7597%、adapted DSVT3.0596%、CenterPoint2.5543%、VoxelNeXt2.4596%；car TP+3.06%、ped TP+10.98%，FP/frame 0.2748→0.2559、0.5652→0.5184，mean AP+0.4076pp。Caveat：ped sparse AP37.9301→40.0240%，car sparse AP28.6412→**28.5320%**（未随置信度范围提升）；total ten-class FP/frame 2.4146→**2.8852**；五 dev FP 预算下 car/ped 检测增且实测 FP 更少（budget1.0 car TP1485→1609、ped637→676）；IoU0.7 40–50m car TP90→115（FP0.2738→0.2996）、ped11→22（FP0.6037→0.5671）；truck TP6→13、barrier0→17；稀疏 bus 两者均漏检。**Table 5 参数匹配控制**：nuScenes ped 无 measured context 466/0.5677/AP36.9411 vs SRCE475/0.5184/AP40.0240；car control917/0.2353/AP28.5065 vs SRCE841/0.2559/AP28.5320（car 增益部分来自参数化，ped 更直接支持 measured context）。**Table 7 跨数据集**：STF car FSHNet21/0.2573/AP10.5408→SRCE23/0.2521/6.8393，ped8/0.2355/19.5366→8/0.2441/20.3496；Waymo car57/0.2928/0.0000→73/0.3118/0.0290，ped31/0.1951/0.3910→36/0.1918/0.6721；IoU0.7 Waymo 两类 1–5-return 目标均检测 0；STF 天气子组极小（light fog+snow ped1 vs3；snow-only 退化；rain 仅4 sparse vehicles/3 pedestrians）。成本/局限：+9,088 params 且运行时开销（附录 forward-time；参数表 total 13,053,550）；主十类配置单 seed、five-epoch 单帧预算、自定义 sparse AP、跨数据集稀疏子集小、无下游规划/车辆响应评估、天气/遮挡下 context 可能不可靠。
  - **审计/边界**：paper-only 无代码/权重/数据；snapshot 仅 4 元数据文件；`test_srce_contract.py` 静态检查通过；无 GPU/CARLA/nuScenes/Waymo/STF；感知-only 非 planner/动作/CARLA0.9.16闭环/S7 fixed-rig6V 1600×900+1LiDAR+5radar/S5 work-zone/LEAD；无 6×2 waypoint；**S7/S5 远距离稀疏 LiDAR 感知 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）；
- 未证明：R2V-LiDARGen 代码/权重复现、R2V-Dataset 生成训练推理/PointPillars 定量下游/A100 时间显存/S7/S5迁移；SRCE 代码/权重复现、nuScenes/Waymo/STF 训练推理/FP AP 延迟/下游规划收益/S7/S5迁移。**CPU-only；未跑 GPU/CARLA/A100/权重/数据**（仅元数据静态检查）。
- 详见 `R2V_LIDARGEN_NOTE.md`、`SRCE_NOTE.md`、`experiments/ad_models/README.md` 7hu/7hv。

### Round 220（本轮新增：个性化监督注视 DMS（UT Austin，12 驾驶员模拟器；paper-only）+ AD as Physical AI Coach（Toyota Research Institute，IEEE SMC 2026，N=8 试点；paper-only））

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **个性化监督注视 DMS**（arXiv **2612.20986v1**，12页/6图/6表，UT Austin，human-automation LKA 注视偏差检测；paper-only 无代码/数据）与 **AD as Physical AI Coach**（arXiv **2612.14212v1**，IEEE SMC 2026，Toyota Research Institute，N=8 AD ride-along vs 视频学习试点；paper-only 无代码/数据）；均归入 human-automation/human-factors watchlist，未重复既有条目。
- **个性化监督注视 DMS**：
  - **Intelligent Driver Monitoring During Automation Supervision: Driver-Specific Gaze Modeling and Probabilistic Deviation Detection**，arXiv **2612.20986v1**（2026-12-13；12页/6图/6表；cs.HC主类/cs.RO；paper **arXiv nonexclusive-distrib 1.0** + PDF IEEE submission copyright-transfer notice；PDF 称 submitted to IEEE for possible publication，无 venue/acceptance）；作者 Jaeyoon Kim、Junmin Wang（Walker Department of Mechanical Engineering, University of Texas at Austin；部分支持 U.S. DOE EcoCAR Program）；**paper-only 无公开 repo/代码/权重/数据**（GitHub 标题检索 0；无代码/数据 URL；12 驾驶员模拟器注视数据未发布）；
  - **方法/结果（论文，未实测）**：车辆车道保持自动化（LKA）中人类监督注视的个性化不确定性感知偏差检测（human-automation safety monitor；非 planner/CARLA环境）：5 个道路坐标注视指标（Table I：CCF Centerline Crossing Frequency、MSR Maximum Scanning Range、ORR Off-Road Ratio、COV Centerline Offset Variability、DSE Dynamic Scanning Energy）；问卷偏相关+FDR 为每驾驶员选指标/权重构成 observed gaze model g_n(r,v)；物理启发 contextualized nominal baseline f_n(r,v)（曲率半径 r+车速 v：α_n/r + β_n(v−v_th)^2/(r·tanh(k(v−v_th))) + γ_n(v−v_th) + δ_n）；bootstrap ensembles 估计均值/方差并传播到 observed–nominal 偏差 d_n(s)=g'_n(s)−f_n(s)，相对 nominal baseline 归一化；计算 positive/nominal/negative 区域概率，加入上下文先验（β_pos=β_neg=log(0.10/0.80)、λ_pos=λ_neg=0.80），概率比证据累积（L_E=10m、Δs_ref=1m），方向阈值 H_pos=17/H_neg=25、边界因子 ρ_pos=0.3/ρ_neg=0.4、L_cont=10m/L_acc=15m/L_roll=30m 持续方向报警判定偏差。固定基座驾驶模拟器 **12 名持照驾驶员**、LKA：nominal 场景（无外因触发；40/50/60/70 kph，**55 kph 留出估计**）、cyclist 场景（最缓弯道路侧自行车接近，40/55 kph）、secondary-task 场景（随机平板 Stroop/颜色记忆，40/55 kph）；平板直接交互时段剔除；基线 normalized-residual、RBF-SVM(C=1)、Isolation Forest(α=0.05)；Table V(A) matched/(B) 共同55kph；Table VI 消融。**结果**：指标选择逐驾驶员不同：COV 8/12、CCF/MSR/ORR 各5/12、DSE3/12；Effort11/12、Physical/Frustration各8/12；nominal gaze vs 问卷 PC1 平均 **R²0.8000**（0.688–0.887，11/12>0.75）、RMSE0.951、MAE0.765；留出55kph agreement rate/mean margin：直道 **0.976±0.057/0.114±0.157**、r=30 0.992±0.029/0.489±0.163、r=20 0.870±0.109/0.657±0.176、r=10 0.733±0.125/0.875±0.344。总体检测：**24/24 cyclist + 24/24 secondary** 事件全部响应；正常单元 FP **3/84（3.6%）**；AUX 预防性干预 **13/14（92.9%）**（2 FP+1 aux miss 来自 Participant1 低频/无ADAS，1 FP Participant4 低频/低ADAS）。**Table V(A)**：vs residual normalFP **1/53 vs 18/53**、cyclist24/24 vs20/24、secondary24/24 vs6/24、AUX10/11 vs8/11；vs RBF-SVM **2/53 vs 24/53**、12/12 vs11/12、12/12 vs10/12、10/11 vs6/11；vs IF cyclist24/24 vs18/24、secondary24/24 vs15/24。**Table V(B) 55kph**：Proposed3/27、12/12、12/12；Residual+persistence12/27、9/12、3/12；RBF-SVM17/27、11/12、10/12；IF13/27、10/12、8/12。**Table VI 消融**：Proposed3/84、24/24、24/24、13/14；无context f_n 8/84、9/24、4/24、10/14；无evidence accumulation5/84、8/24、3/24、7/14；fixed uncertainty15/84、16/24、15/24、9/14；context-independent prior3/84、22/24、24/24、12/14。局限：仅固定基座模拟器；场景/上下文有限；模型/标定未考虑天气/路面摩擦/交通密度；12 驾驶员数据未发布。
  - **审计/边界**：paper-only 无代码/权重/数据（GitHub检索0；无代码/数据URL；snapshot仅4元数据文件）；无代码/数据许可；`test_dms_gaze_contract.py` 静态检查通过；无GPU/CARLA/模拟器数据；human-factors/DMS 安全监视方法非planner/动作/CARLA0.9.16闭环/S7 fixed-rig6V/S5 work-zone/LEAD；无6×2 waypoint；**S7/S5 human-automation安全/驾驶员监督watchlist**（不改S7顺序/SafeDriveVLA fallback/S5教师路线）；
- **AD as Physical AI Coach**：
  - **Autonomous Driving as Physical AI Coach for High-Performance Driving**，arXiv **2612.14212v1**（2026-12-09；7页/10图/2表；cs.HC主类/cs.RO；paper **arXiv nonexclusive-distrib 1.0** + ©2026 IEEE personal-use notice；**Published in 2026 IEEE International Conference on Systems, Man, and Cybernetics (SMC 2026)**，accepted manuscript，DOI **10.1109/SMC63593.2026.11788824**）；作者 Makoto Suminaka§、Hiroshi Yasuda§（共同一作）、Jonathan Y. Goh、Michael Thompson、John Subosits（Toyota Research Institute, Los Altos, CA）；**paper-only 无公开 repo/代码/权重/数据**（GitHub 标题检索 0；无代码/数据 URL；human-subject/车辆数据未发布）；
  - **方法/结果（论文，未实测）**：AD 系统作为具身教学代理（physical AI coach）的人类受试试点（human-factors/驾驶技能学习；非AD规划器/CARLA环境）：改装自动驾驶 Toyota GR Yaris（200Hz OxTS RT3003 RTK-GPS/IMU；Intel Xeon E-2278GE RAVE ATC8110-F 运行非线性 MPC；dSPACE MicroAutoBox II；single-track Fiala Brush 轮胎模型近摩擦极限；离线时间最优轨迹 **26.8s** benchmark）；Fuji Speedway skidpad 封闭赛道 3 段：S1 0–165m（直道+收缩半径弯）、S2 165–330m（高速扫弯）、S3 330–494m（低速紧弯）。**N=8（每组4人）** 汽车行业男性中等驾驶技能（非职业赛车）；被试间：Target 在驾驶座体验10分钟 AD ride-along（5圈、休息、5圈），Control 观看同长度 AD 视频；流程：10分钟熟悉、初始评估正/反向各5圈、观察学习、立即评估5圈、≥30分钟休息、保留5圈+反向赛道迁移5圈、NASA-TLX/Acceptance Scale；仅描述性均值/SD，**不做推断统计**。**结果**（描述趋势，不作显著性声明）：Gap Closing Rate 立即评估 Target **11.95%±12.94** vs Control3.27%±20.25；保留 Target **16.43%±19.70** vs Control8.21%±23.21；反向迁移 Target **20.79%±15.50** vs Control12.98%±19.09。S1 平均速度增幅 Target+0.32±0.60 vs Control+0.26±0.38；S1 峰值横向加速度 Target+0.42±0.67 vs Control+0.06±0.30；S2/S3 无有意义差异。轨迹 G-weighted RMSE vs 初始（探索）评估 Target1.61±0.35 vs Control0.86±0.11、保留1.88±0.39 vs0.90±0.20；vs AD 参考收敛评估 Target1.71±0.17 vs Control2.04±0.15、保留2.06±0.45 vs2.10±0.34（临时适应非内化）；制动 Target 转为高强度尖峰并在300/400m 接近AD，Control 宽峰低峰。NASA-TLX 总体负荷 Target12.71±2.07 vs Control9.79±3.03；Physical Demand17.25±1.71 vs5.00±8.00；Mental13.75±4.57 vs16.50±3.11；Temporal12.00±5.16 vs7.50±5.26；Performance9.25±6.34 vs9.00±3.37；Effort16.50±2.65 vs15.00±2.58；Frustration7.50±3.00 vs5.75±2.99；Acceptance Satisfaction Target1.44±0.52 vs Control0.44±0.43、Usefulness1.35±0.55 vs1.25±0.30。开放式主题：G力/身体负荷信息反馈、理想赛车线、稳定可重复AD演示、驾驶座视角/光流。局限：N=8试点不做统计推断/不声称显著；全男性中等技能行业被试；保留仅约30分钟非数天/月；单封闭赛道/高性能手动驾驶教育语境。
  - **审计/边界**：paper-only 无代码/权重/数据（GitHub检索0；无代码/数据URL；snapshot仅4元数据文件）；无代码/数据许可；`test_ad_coach_contract.py` 静态检查通过；无GPU/CARLA/车辆数据；human-factors/AD教学试点非AD模型/规划器/动作/CARLA0.9.16闭环/S7 fixed-rig6V/S5 work-zone/LEAD；无6×2 waypoint；**S7/S5 human-factors/AD-as-teaching-agent watchlist**（不改S7顺序/SafeDriveVLA fallback/S5教师路线）；
- 未证明：DMS 代码/数据/权重/模拟器实验复现、真实道路/实车验证、实时性能、S7/S5迁移；AD Coach 代码/数据/车辆实验复现、更大样本/统计显著/长期保留/日常道路适用、S7/S5迁移。**CPU-only；未跑 GPU/CARLA/模拟器/车辆/权重/数据**（仅元数据静态检查）。
- 详见 `DMS_GAZE_NOTE.md`、`AD_COACH_NOTE.md`、`experiments/ad_models/README.md` 7hw/7hx。

### Round 221（本轮新增：远程支持功能分类法（WMG Warwick，21页/9表/3图；paper-only human-factors）+ BR-RoadDefects-GoPro / 自动道路状况评分（动作相机路面数据集+DNIT ICM；代码级/CPU 检查；MIT code / CC BY 4.0 dataset））

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **A Taxonomy of Remote Support Functions for Passenger Road Vehicle Fleets**（arXiv **2612.13616v1**，21页/9表/3图，WMG University of Warwick；远程支持功能五类/七边界规则/十一关系；paper-only 无代码；human-factors/remote-support 安全法规 watchlist）与 **BR-RoadDefects-GoPro / 自动道路状况评分**（arXiv **2612.18544v1**，17页/4图/4表，Nova Rota do Oeste/UFMT；动作相机路面数据集+DNIT ICM 公里级验证；公开 repo `raoni-teixeira/br-roaddefects-gopro` commit f0097da，MIT code / Zenodo CC BY4.0 dataset；代码级 38 Python AST/8 YAML/test_index 4/4 CPU pass；道路基础设施感知 watchlist）；未重复既有条目。
- **A Taxonomy of Remote Support Functions for Passenger Road Vehicle Fleets**：
  - arXiv **2612.13616v1**（2026-12-08；21页/9表/3图；cs.HC主类/cs.CY/cs.RO；paper **arXiv nonexclusive-distrib 1.0**；无 venue/acceptance；补充工作簿 `Supplementary_material.xlsx` 为 arXiv ancillary file `/src/2612.13616v1/anc/Supplementary_material.xlsx` 未下载）；作者 Trusna Meher*、Soyeon Kim、Mariat James Elizebeth、Siddartha Khastgir、Paul Jennings（Warwick Manufacturing Group (WMG), University of Warwick, Coventry, UK）；**paper-only 无公开 repo/代码/权重**（GitHub 标题检索 0；无代码 URL）；
  - **方法/内容（定性 taxonomy，无实验，未实测）**：商用乘用车队远程人类支持功能定性分类法（非驾驶模型/规划器/CARLA环境）：对每个远程人类被启用的记录情境问三个预定问题：Axis1 behavioural rule（agent 做什么）、Axis2 neighbourhood（行为作用于谁/什么）、Axis3 interaction protocol（通过什么方式到达）；采用 UAV 任务层级/ABM 结构描述替换（Nehme et al.，未建 ABM）。应用于 **38 情境清单**（**37 in scope**：通过远程感知支持商用乘用车队运行的人类 agent；1 按 scoping rule 排除）；证据库 **22 个 primary sources** 四类（标准/最佳实践 SAE J3016、ISO 22737、ISO 7856、AVSC-I-01-2024、BSI Flex 1886；法规 Germany StVFernLV、Japan Road Traffic Act、China、UK、California DMV 等；运营商披露 Waymo/Zoox/Cruise/Vay 等；学术 TRL PPR1012、Parr2024、Wolf2025 等），对照 AVSC-I-04-2023 七项远程支持功能（Table 1）显示命名/边界不一致与缺口。结果：**五类 M Monitoring / A Advisory / C Coordination / F Fleet Management / D Remote Driving**；sub-classes 由声明原则形成（Table 4；F flat；D 含1个 speculative shared partial control of driving task）；**七条 boundary rules**（Table 5）；**十一条关系交互层**（Table 6：9 work/authority transfers + co-activation + learning；文中 5/11 独立佐证）；预先声明命名规则的成对命名法（每类功能名+agent 角色名）；显式 scoping/distinctness/falsification 规则使分类可审计/可扩展。**Table 7 分布（37 in scope）**：M5（4 validated+1 extrapolated）、A11（7+4）、C8（7+1）、F6（4+2）、D6（4+1+1 speculative）、并发 C&F1；合计 **27 validated / 9 extrapolated / 1 speculative**；Monitoring 与 Coordination 佐证最好，Advisory/Fleet Management/Remote Driving 最少（D 类：五个 Senate-corpus 运营商中四个表示不做，Vay 作为主模式）。**Table 9 应用**：参考 ATC 执照的 licence with ratings（Rating M 监视警觉/阈值/调参与上报内容；A 退化传感器解释/权限边界/建议 vs 授权；C 与乘客/其他道路使用者/警察沟通/安全舒适；F 服务状态与记录/部署前提/软件部署回滚/禁用；D StVFernLV 驾驶任务内容/比例/速度/延迟条件，endorsements full/partial/bounded）；培训课程、记录 schema、实证报告约定；link budgets 仅 StVFernLV 对 Class D 设数值延迟上限，ISO 7856 通信性能只低速度。**六项局限**：抽样框架 38 非穷尽/A/F/D 最少；分析者知 AVSC 框架；falsification 未执行；五类依赖两项 scope 决定（排除 workforce supervision 与 regulatory reporting，改线增第六类）；运营商实践仅公开披露/计划/协议未直接观察；截止日期法规仍在变化（StVFernLV 2025-12 生效、California 2026-04 修订、GTR 2026-06 通过）。未来 work：held-out 评分者 inter-rater/comprehensibility 研究/与 Table1 方案共同能力问题比较/扩展其他运输域/固定 admissible axis values 机器可读 ontology；
  - **审计/边界**：paper-only 无代码/权重/数据（GitHub检索0；无代码URL；snapshot仅4元数据文件）；无代码/数据许可；补充工作簿 ancillary 未下载；`test_remote_support_taxonomy_contract.py` 静态检查通过；无GPU/CARLA；定性 human-factors/远程支持安全法规 taxonomy 非 onboard planner/动作/CARLA0.9.16闭环/S7 fixed-rig6V/S5 work-zone/LEAD；无6×2 waypoint；**S7/S5 human-factors/远程支持安全与法规 watchlist**（不改S7顺序/SafeDriveVLA fallback/S5教师路线）；
- **BR-RoadDefects-GoPro / 自动道路状况评分**：
  - **How Much Annotation Does Automatic Road Condition Scoring Need? A Compact Action-Camera Dataset and Kilometer-Level Validation of the Brazilian Maintenance Condition Index**，arXiv **2612.18544v1**（2026-12-11；17页/4图/4表；cs.CV；paper **arXiv nonexclusive-distrib 1.0**；PDF 称 Submitted December 13, 2026 to **Transportation Research Record**，无录用声明）；作者 Régis Désiré Philippe De Bel、Paulo Eduardo Palma Baptista、Rheno Batista Tormin Filho、Kethelen Amanda da Silva dos Santos、Victor Israel Anchieta de Medeiros、Mateus Reis Santos、Josiel Loureiro de Moraes、Ruan Louzada Saturnino da Silva、Steferson Ryan Venâncio Barbosa Ferreira（Concessionária Nova Rota do Oeste, Cuiabá, MT）、Raoni Florentino da Silva Teixeira*（UFMT，通讯）；公开 repo **`raoni-teixeira/br-roaddefects-gopro` commit `f0097dae34338f5edf4d3406ece3474948e09c7f`**（2026-12-14，**MIT LICENSE**）；数据集 **BR-RoadDefects-GoPro** 在 **Zenodo record 24990106 CC BY 4.0**（未下载）；模型权重未包含；
  - **方法/结果（论文，未实测）**：**动作相机路面病害检测/裂缝分割→巴西 DNIT 公路养护状况指数（ICM/IP）公里级评分**（道路基础设施感知，非AD规划器/CARLA环境）：GoPro Hero13 Black 1920×1080/240fps/Linear lens/关闭 horizon lock/stabilization/1/1440s，引擎盖安装约1.22m高/下倾22°，日间干燥60–80km/h/车距≥10m，GPS每5m抽帧；CVAT 7名受训实习生标注+工程师复核（18,631未复核帧丢弃；3,514重复帧保留一次）。**Table1 Compact dataset（按recording 75/10/15）**：Detection train34,316图/135 recordings/2,053 potholes/25,955 patches/14,003 negatives；val4,529/29/274/2,060/2,866；test6,907/24/411/4,132/3,213；Crack seg train11,306/85/11,530 polygons/5,411 negatives；val2,348/22/2,809/1,001；test1,824/12/2,325/541；嵌套子集500/1,000/2,000/4,000/8,000；公开释放8,000训练子集+val+test（Zenodo CC BY4.0，其余训练图不公开）。流程：**YOLO26s+YOLO26m+RF-DETR Medium** 集成+水平翻转 TTA+WBF（IoU0.55等权，阈值/融合参数validation选）；**YOLO26m-seg** 裂缝分割（2,000图）；几何 **counting band**（平面道路 y−y_h=k/Z，相邻帧同物体底边对估计每recording y_h/k；近行0.92h到远行超出d=5m条带；梯形lane mask；底边落带才计数；裂缝面积按像素道路面积权重Z³；validation阈值；模型裂缝面积<1.65%/km置零；两帧confirmation考虑但未采用；最终lane mask查看测试错误后向中心线收窄，作**post hoc**并并列报告原mask/confirmation变体）。ICM DNIT Resolution6/2025-DIR：**ICM=0.70·IP+0.30·IC**；**IP=50·P(panelas)+30·P(remendos)+20·P(trincamento)**；IC=30·P(roçada)+20·P(drenagem)+25·P(sinal.vertical)+25·P(sinal.horizontal)；level bom0/regular0.25/ruim0.5/pessimo1（roçada无regular）；分类上限30 Bom/50 Regular/70 Ruim/∞ Péssimo。公里级测试：BR-364/MT km503–541双向10个未参与训练/调参recordings，10,206帧每5m（200 frames/km），移除5近重复km，留1 recording5km开发 counting rules，余 **41 held-out km/9 recordings** 测试（31 good/9 fair/1 poor；8 pothole，4.4 patch/km，1.8%裂缝面积）；人工同帧参考；MAE/bias/Pearson/class agreement/weighted Cohen kappa；bootstrap2,000按recording重采。**Table2 学习曲线**：Detection mAP50 0.468@500→**0.651@8,000**→0.645@34,316；3-seed均值8,000 **0.642**（0.631–0.651）vs34,316 **0.651**（0.645–0.656）；预规规则选 **N=8,000**；pothole仍升、patch均值降（0.696→0.671）；crack mask AP50 **0.340@500→0.496@2,000**→~0.50@4k/8k→0.472@11,306，box AP50升至0.611。**Table3 集成（8,000）**：YOLO26m最佳单模型 **0.637**（pothole0.598/patch0.676）；三模型0.665；**+flip TTA 0.678**（0.622/0.734）；较最佳单模型 **+0.043 mAP50**（bootstrap95%CI **+0.023 to +0.072**）。**Table4 公里级41km最终规则**：IP与人工差 **平均6.6分（95%CI 4.0–9.4）**；状况类别一致 **88%**（weighted kappa **0.75**，post hoc计数区域修正后）；pothole/km系统 **0.32 vs 0.17**（原0.34/0.20）、patch/km **4.88 vs 4.00**（原7.37/4.44）、裂缝面积 **2.07% vs 1.63%**（原2.40/1.80）；裂缝面积r=0.97；相同检测mask/confirmation规则下类别一致68–88%；1对象/km可改patch等级/IP7.5分。**运行/跨相机**：RTX5000 Ada laptop约 **146ms/frame**（YOLO26检测器各34ms含flip、RF-DETR55ms、裂缝23ms；1,500测试帧不含加载）；200 frames/km≈**29s/km≈120km/h计算**（快于60–80km/h拍摄）；单YOLO26m+flip+裂缝≈57ms/frame。跨相机DNIT视频库（854×480，14标注pothole）pothole AP50 **0.002/0.008**，提高输入分辨率无帮助——相机/安装特定。300帧重标注F1 pothole0.66/patch0.70、frame kappa0.71/0.67；集成0.69/0.70接近人类一致（paired bootstrap +0.02[−0.04,0.07]/0.00[−0.07,0.06]）。局限：单一特许路网/州/相机安装，多为良好路况少pothole，跨路/机构迁移未测；<8,000每尺寸一run、8,000/34,316三seed、固定训练预算；post hoc lane mask；参考同帧人工标注非独立现场调查；IC未评估；counting band假设平路/固定相机；只公开8,000训练子集。
  - **代码级/CPU 检查**：repo commit f0097da（MIT；全量50文件/0.17MB；snapshot `code/` 50文件）；**38 Python/3,525行 AST通过**；**8 YAML 配置解析通过**；纯 Python `tests/test_index.py` **4/4通过**（BR365 IP20/IC50/ICM29 Bom非partial；Table1A阈值边界；roçada regular ValueError；无IC partial IP100/IC None/ICM70/parcial true/condicao_IP Péssimo）；requirements pin ultralytics8.4.166/rfdetr1.11.0等（未安装）；README/requirements/config 核对；`test_br_roaddefects_gopro_contract.py` 通过；数据集Zenodo CC BY4.0与模型权重未下载；无torch/ultralytics/rfdetr/GPU/CARLA运行；
  - **审计/边界**：paper arXiv nonexclusive-distrib 1.0；**代码 MIT**（root LICENSE）；**数据集 Zenodo record24990106 CC BY4.0**未下载；模型权重未包含；上游YOLO/RF-DETR/Ultralytics条款独立未核验；道路/路面动作相机巡检感知与ICM评分非AD规划器/动作/CARLA0.9.16闭环/S7 fixed-rig6V/S5 work-zone/LEAD；无6×2 waypoint；**S7/S5 道路基础设施/动作相机感知与数据集 watchlist**（代码级检查通过；不改S7顺序/SafeDriveVLA fallback/S5教师路线）；
- 未证明：Remote Support Taxonomy 补充工作簿/评分者一致性研究/部署/法规采信/S7/S5迁移；BR-RoadDefects-GoPro 模型权重/数据集复现、检测分割训练推理、RTX5000延迟复现、IC评估、跨道路迁移、S7/S5迁移。**CPU-only；未跑 GPU/CARLA/数据集/权重**（仅元数据/AST/YAML/纯 Python ICM 合约检查）。
- 详见 `REMOTE_SUPPORT_TAXONOMY_NOTE.md`、`BR_ROADDEFECTS_GOPRO_NOTE.md`、`experiments/ad_models/README.md` 7hy/7hz。

### Round 222（本轮新增：M2Gaze（BJTU，合成 10 视角 cabin+road 多乘员 3D 注视目标基准；代码级/CPU benchmark archive 检查；无根 LICENSE，数据集 CC BY-NC 4.0 未下载）+ Tartan*（CMU/KAIST/GIST/FieldAI/Bosch，109h 手持多模态感知数据集 raw mmWave radar/thermal/event；CC BY 4.0；paper/project-page，链接 repo 404；多模态感知数据 scaling watchlist））

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **M2Gaze**（arXiv **2612.20092v1**，2026-12-12，cs.CV，paper **arXiv nonexclusive-distrib 1.0**，无 venue/acceptance；Beijing Jiaotong University；repo `Zixin-Ma/M2Gaze` commit `e13cc1a72bdec229ab3cc3a9f9d3ba401c7998c0`（2026-12-15）；**无根 LICENSE**（GitHub API license null），README dataset badge **CC BY-NC 4.0** 非商业、ModelScope 数据集未下载、M2GTE 三折 checkpoints TODO；snapshot `code/` 70 文件/1.67MB（全量 78 文件排除 8 张 webp 图）、51 Python/8,426 行 AST 通过；benchmark `cameras.json.gz` 19,800 keys（19,797 truthy）、`predictions.json.gz` 19,785 子集、每组 6,600 cameras/saved 6,595-6,596；纯 numpy metrics helpers 测试通过；需 CUDA12.8/C++17/Conda/torch2.10 与 5 冻结上游 backbones；合成 10 视角（4 座舱+6 道路）多乘员 3D gaze 数据集/基准+M2GTE selector；非 planner/CARLA；车内 human-factors/多乘员 3D gaze benchmark watchlist；未实测）与 **Tartan***（arXiv **2612.14077v1**，2026-12-08，28 页/12 表/22 图，cs.CV 主类/cs.RO，paper **CC BY 4.0**，无 venue；CMU/KAIST/GIST/FieldAI/Bosch Research；109h 手持多模态：ZED X 双目 RGB + OSDome-128 128 线 LiDAR + TI AWR1843AOPEVM 77GHz mmWave 雷达原始时域 continuous-chirp 1600Hz 3TX×4RX + 双目 FLIR Boson+ 热成像 640×512 + 双目 Prophesee EVK4 HD 事件 1280×720 + GQ7 GNSS/INS/IMU + Jetson Orin；22 操作员约 9 个月；train 84.4h(77.5%)/test 21.3h(19.6%)，indoor22.7/outdoor42.8/night19.6/offroad15.0；3.8×/23.1×/1.8× 最大已有 raw radar time-signal/stereo thermal/stereo event 数据集；硬件同步/跨模态标定；SLAM 参考轨迹中位 ATE 5.8cm/旋转 0.51°/地图 5.8-5.6cm/长达 4.8km；41 test traces 多模态里程计；幂律 L∝D^(−α) 0.08≤α<0.16；dense perception 2%→100% 尤其 radar 提升，低光 RGB/事件退化而 radar/thermal 稳健，雷达时间孔径约 80ms 饱和；宽角短距不适合长距/规划/恶劣天气 rain-snow-heavy fog；项目页链接 GitHub `RadarML/tartanstar` HTTP 404/仓库检索 0（2026-12-16），论文脚注 dataset CC-BY4.0/SDK MIT，数据集未下载；多模态感知数据 scaling watchlist；未实测）；未重复既有模型/环境。

- **M2Gaze / M2GTE**：
  - **M2Gaze: Multi-Occupant 3D Gaze Target Estimation Across Cabin and Road Views**，arXiv **2612.20092v1**（2026-12-12；cs.CV；paper **arXiv nonexclusive-distrib 1.0**；abs 元数据无 venue/acceptance；PDF 约25MB 未完整抓取/未全文审计；项目页 `https://zixin-ma.github.io/M2Gaze/`）；作者 Zixin Ma、Chengqing Bu、Mengxue Qu、Yan Fang、Yuyao Huang、Shijun Li、Yixin Yang、Yao Zhao*、Yunchao Wei*（Beijing Jiaotong University，*通讯）。
  - **方法/结果（论文/项目页，未实测）**：**座舱+道路 10 同步视角（4 座舱+6 外部/道路）多乘员 3D 注视目标估计合成数据集与基准**（车内 human-factors/DMS 感知，非 AD planner/CARLA）：每乘员直接记录 gaze 方向、3D 目标位置及对应 2D 投影；**19,800 gaze events、24 occupant identities、11 target categories（交通参与者/道路及周边/其他乘员/座舱部件）、60 runs/3 groups**；**identity-disjoint 3 折基准**（每折 16 训练身份、8 留出身份 6,600 events 测试；group_01/02/03 seeds17/18/19）；联合评估 2D projection（relative 2D error、IFR）与 3D localization（relative 3D error、OR、gaze angle）。**M2GTE 参考基线**：同步 RGB+标定→person/scene 模块表面候选→学习 selector 融合候选几何+可见视角外观→投影回各相机；guide AdamW batch64 lr3e-4 wd0.01 cosine clip1.0 epoch30；依赖 Linux NVIDIA GPU+CUDA12.8+C++17+Conda，requirements torch>=2.5,<3（guide torch2.10/torchvision0.25 cu128）/numpy>=1.26,<3/scipy>=1.13/opencv-python-headless>=4.10/PyYAML>=6/filelock>=3.13，5 冻结上游 backbone（UniGaze H/14 Joint、MoGe-3 ViT-L、DINOv3 ViT-S/16、SAM2.1 Hiera Tiny、Kornia LoFTR）+ face-alignment S3FD/FAN，ray caster C++17。结果：**Table 1（3 identity-disjoint folds 合并 held-out identities）M2GTE Rel2D mean0.061/median0.040、IFR95.1%、Rel3D mean0.837/median0.197、OR99.9%、gaze angle mean6.148°/median3.654°**；MVGT0.064/0.037、Rel3D1.116/0.435、angle7.632/3.749；Oracle0.046/0.026、Rel3D0.120/0.064、angle4.729/2.347；M2GTE 与 MVGT 2D 误差相近但 median relative 3D error 低 **54.7%**；其他基线 GazeTR0.252/0.257 IFR25.8% Rel3D1.038/0.961 angle24.003/21.054；GaT0.184/0.155 51.4% 2.133/0.805 14.915/12.798；3DGazeNet0.206/0.182 53.1% 1.205/0.863 14.803/12.807；UG-X0.264/0.257 43.4% 0.982/0.921；UG-J0.186/0.164 64.4% 1.182/0.787；UG-J+MinAng0.191/0.164 77.9% 1.590/0.795。**Table 4 3D 监督（3 seeds）** mean relative 3D error：single-view 2D **1.869** vs multi-view 2D **1.620** vs direct 3D **0.957**（direct 3D 较 multi-view 2D 降 **40.9%**）。真实场景：MVGT mean normalized 2D error **0.162** vs Crossview-fine-tuned MVGT-C **0.180**；Look Both Ways (LBW) 用 M2Gaze driver examples 微调在 matched protocol 下 mean relative 2D error 降 **23.4%**。
  - **代码级/CPU 检查**：repo `Zixin-Ma/M2Gaze` commit `e13cc1a72bdec229ab3cc3a9f9d3ba401c7998c0`（2026-12-15，GitHub API license null）；snapshot `code/` **70 文件/1.67MB**（全量 78 文件排除 8 张 webp 图）；**51 Python/8,426 行 AST 通过**；requirements/README/guides 核对；**无根 LICENSE**，README dataset badge **CC BY-NC 4.0** + ModelScope 访问 + TODO 发布三折 M2GTE checkpoints；gzip archive **cameras.json.gz 19,800 keys（19,797 truthy）、predictions.json.gz 19,785 子集**，每组 cameras 6,600、saved **6,595/6,596/6,594**；纯 numpy `benchmark/metrics.py` vector/distribution/score_view 基本用例测试通过；torch 未安装故 repo torch unittest 未跑；snapshot 无 .pt/.pth/.safetensors；无数据集图像/backbones/checkpoints/GPU/CARLA；guide 说明原 candidate/feature 文件不可得 full RGB training/eval 未验证，saved predictions 已对 Table1 验证（`evaluate.py --replay`）；`test_m2gaze_contract.py` 通过并写 `cpu_check_output.txt`。
  - **审计/边界**：paper arXiv nonexclusive-distrib 1.0；**repo 无根 LICENSE**；README 数据集徽章 **CC BY-NC 4.0（非商业）**，ModelScope `McCarthy/M2Gaze` 申请访问未下载；5 冻结上游 backbone 与 M2GTE checkpoints 未下载/未发布；上游 UniGaze/MoGe/DINOv3/SAM2/Kornia LoFTR/face-alignment 条款独立未核验；合成 cabin+road 10 视角多乘员 gaze 数据集/基准非 AD 规划器/动作/CARLA0.9.16 闭环/S7 fixed-rig6V/S5 work-zone/LEAD；无 6×2 waypoint；需 CUDA GPU+C++17+torch2.10 管线；**S7/S5 车内 human-factors/多乘员 3D 注视基准与数据集 watchlist**（代码级 benchmark archive 检查通过；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线；未实测）。

- **Tartan***：
  - **Tartan*: Scaling Multimodal Perception with 100h of Radar, Thermal, and Event Data**，arXiv **2612.14077v1**（2026-12-08；**28 页/12 表/22 图**；cs.CV 主类/cs.RO；paper **CC BY 4.0**；abs 元数据无 venue/acceptance；项目页 `https://tartanstar.github.io/`）；作者 Jui-Te Huang*、Parv Maheshwari*、Tianshu Huang*（共同一作）、Jihwan Kim、Eungchang Mason Lee、Ayaan Shaikh、Gunhee Shin、Kritan Bhandari、Mayuri Murugan、Trevor Chartier、Geethika Hemkumar、Bill Chang、Jiting Cai、Brian Ebiyau、Xiang Fei、Sejun Ahn、Hyeokjoon Kwon、Nicholas Leone、Junbin Yuan、Michael Kaess、Shehryar Khattak、Sebastian Scherer、Wenshan Wang、Anthony Rowe（Carnegie Mellon University、KAIST、GIST、FieldAI、Bosch Research）。
  - **方法/结果（论文，未实测）**：**手持式 109 小时多模态感知数据集与基准**（radar 原始时域/热成像/事件相机+LiDAR/双目 RGB/IMU；非 AD planner/CARLA）：ZED X 双目 RGB；OSDome-128 128 线 dome LiDAR（10Hz 高垂直 FOV）；TI AWR1843AOPEVM 77GHz mmWave 雷达原始时域 I/Q + **continuous-chirp 调制 1600Hz 3TX×4RX**（DCA1000EVM，512 samples/chirp）；双目 FLIR Boson+ 热成像 640×512 95°×74° 30Hz；双目 Prophesee EVK4 HD 事件 1280×720 83°×49° 24MEv/s 平均/325MEv/s 峰值；MicroStrain GQ7 GNSS/INS/IMU 100Hz；Jetson Orin 背包；三相机模态共用 12cm 基线双目；硬件时间同步（PTP/PPS/触发）；精确跨模态标定；22 操作员约 9 个月采集；train **84.4h（77.5%）**/test **21.3h（19.6%）**；环境 indoor **22.7%**/outdoor **42.8%**/night **19.6%**/off-road **15.0%**；按地理划分 train/test；规模为最大既有 raw radar time-signal/stereo thermal/stereo event 数据集的 **3.8×/23.1×/1.8×**（训练集 3.8×/4.8×/5× GRT/AnyThermal/GEP 原始训练数据）；lidar-visual-inertial SLAM 参考轨迹中位 **ATE RMSE 5.8cm**、旋转 **0.51°**（地图中位 ATE **5.8/5.6cm**；轨迹达 **4.8km**）；Fast-FoundationStereo 深度、VidEoMT/VIPSeg 124 类映射全景分割、人体姿态伪标签、经典雷达点云、部分序列地面激光扫描；人脸/车牌匿名化；**41 条 test traces 多模态里程计**（RTE/ATE/success；双目事件少丢跟踪但精度较低、事件+RGB 更易丢、雷达-惯性较不一致；Table10 每环境数值）；**dense perception 数据 scaling**：幂律 **L∝D^(−α)，0.08≤α<0.16**；2%→100% 训练数据显著提升尤其 **radar**（较少利用 RGB 预训练模型）；低光 RGB/事件深度退化而 **radar/thermal 稳健**；雷达时间孔径/Doppler 分辨率约 **80ms（128 chirp cycles）** 饱和。局限：宽角短距配置，**不适用于长距/规划设置与恶劣天气（rain/snow/heavy fog）**；低分辨率单芯片 TI AWR1843AOP 雷达；手持平台非车载/无人机。
  - **审计/边界**：paper **CC BY 4.0**；项目页 `https://tartanstar.github.io/` 可访问，但链接 GitHub **`RadarML/tartanstar` 经 GitHub API HTTP 404 Not Found / 仓库检索 0**（2026-12-16）；论文脚注称 dataset **CC-BY 4.0**、SDK **MIT**，但代码/SDK 未取得；数据集页 `https://radarml.github.io/tartanstar/dataset/` 未下载；无代码可 AST/运行；snapshot 仅 4 元数据文件；上游 GRT/AnyThermal/GEP/VidEoMT/VIPSeg/Fast-FoundationStereo 条款独立未核验；`test_tartanstar_contract.py` 静态检查通过；手持短距多模态感知数据集/scaling 基准非 AD planner/动作/CARLA0.9.16 闭环/S7 fixed-rig6V/S5 work-zone/LEAD；无 6×2 waypoint；无本地训练/推理/延迟测量；**S7/S5 多模态感知数据 scaling watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线；未实测）。
- 未证明：M2Gaze 数据集/backbones/M2GTE checkpoints 复现、full RGB prep/train/eval、torch tests、CUDA 训练推理、S7/S5 迁移；Tartan* 代码/SDK/数据可访问性或复现、里程计/感知基准复现、GPU/延迟/带宽、S7/S5 迁移。**CPU-only；未跑 GPU/CARLA/数据集/权重**（仅元数据/AST/纯 Python archive+metrics 合约检查）。
- 详见 `M2GAZE_NOTE.md`、`TARTANSTAR_NOTE.md`、`experiments/ad_models/README.md` 7ia/7ib。

### Round 223（本轮新增：EventPilot（NUS/CNRS/IPAL，事件相机动态驾驶推理与规划 1.76M QA 基准 + EventPilot-VLM；代码级/CPU scoring 检查；Apache-2.0 code，数据集 CC BY-NC-SA 4.0 ~1.8TB 未下载，checkpoints 未下载）+ SpikeFuser（Drexel，脉冲相机-LiDAR 融合端到端驾驶 + 自适应 ticks；CARLA Longest6 闭环；CC BY 4.0；paper-only，代码 URL 404；energy-aware inference/Longest6 watchlist））

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **EventPilot**（arXiv **2612.13599v1**，2026-12-08，cs.CV，40 页/21 图/24 表，paper **arXiv nonexclusive-distrib 1.0**，无 venue；NUS/IPAL CNRS IRL2955/CNRS@CREATE/ETIS CY Cergy；项目页 `https://eventpilot-drive.github.io/`；repo `DylanOrange/EventPilot` commit `9592bb21a79922b2b6c453db14c441c19b5b3d97`（2026-12-08，root **Apache-2.0**）；snapshot `code/` 56 文件/0.53MB（排除 3 张 PNG 资产）；**39 Python/6,719 行 AST 通过**；3 YAML 配置+6 dataprep JSON 解析；纯 stdlib `eventpilot/scoring.py` 合约测试通过；HF 数据集 `dylanorange/EventPilot` **CC BY-NC-SA 4.0** 非商业、~1.8TB **未下载**；HF `dylanorange/EventPilot-models` 3 checkpoints **未下载/license 未核验**；RVT-B/Qwen3.5-9B 未下载；基准 1,763,327 QA（1,474,822 train/288,505 test）、21 题型/6 族、8 数据集（6 真实事件相机+2 v2e 模拟）、Clean/Real Adverse/Degraded；EventPilot-VLM=RVT 编码器+Qwen3.5-9B LoRA+gated local event injection+global temporal tokens 单阶段训练+planning 6-waypoint head；Table2 V+E 72.6/71.4/69.5/test avg68.4 vs RGB-only70.7/65.7/61.6/64.8、events-only69.3/66.2/69.0/64.4（事件增益 Clean+1.9/Degraded+7.9）；Table5 no-ego planning L2 nuScenes0.73/0.87、AV2 0.89/1.02、M3ED0.73/0.56/0.81、DDD20 3.83/4.90/3.53；Table S19 单 GPU 规划延迟 113.3/160.7ms；开放日志开环评测非 CARLA 闭环/6×2/S7 fixed-rig6V（S7 无事件相机）/S5；event-camera VLM/benchmark watchlist；未实测）与 **SpikeFuser**（arXiv **2612.00943v1**，2026-12-01，cs.CV，PDF 23 页含补充=4 主表+16 附表/3 主图+4 补充图，CC BY 4.0，无 venue；Drexel ECE；基于 TransFuser 的 spiking camera-LiDAR 融合 transformer：前视 160×704+LiDAR BEV 256×256/0.125m 两高度 bin+target point；RegNet→174 tokens→4 spiking fusion transformers→4 waypoints GRU+PID10Hz；I-LIF/ternary/binary 神经元、base-2/bit-shift attention、输入卷积/waypoint GRU 实值；adaptive ticks T=4/K=2 exit head+path-tube rule；TransFuser 226k 帧 CARLA0.9.10 8 镇训练，Longest6 36 routes×3 seeds 评测；CARLA0.9.10.1 released TransFuser 同 pipeline 对照；Longest6 Table1 T=4 44.8±5.1/RC80.5±5.6/IS0.56±0.06 @28.4mJ compute/32.7mJ compute+memory；adaptive 44.1±2.7/83.3±4.9/0.55±0.03 @20.6mJ(-27%)/23.6mJ avg ticks2.76；released TransFuser42.0±4.4/81.2±4.2/0.55±0.07；dense RegNetX counterpart157.7mJ（~5.5× less compute；no-reuse 3.3×）；能量为 operation-count/内存模型估计非硬件实测；integer 25.4mJ estimate 未 profile 训练后 checkpoint；adaptive catches97.9% critical brake frames（48,797/108 runs），6/213 impact events early-exit caveat；无 stop-sign 头/无正式安全保证；论文链接 GitHub `Aref7792/Spikefuser` API 404/仓库检索 0（2026-12-16）；无代码/权重；无雷达/6V/B2D/fixed-rig/S5；energy-aware inference/Longest6 watchlist；未实测）；未重复既有模型/环境。

- **EventPilot**：
  - **EventPilot: Event Cameras for Dynamic Driving Reasoning and Planning**，arXiv **2612.13599v1**（2026-12-08；cs.CV；**40 页/21 图/24 表**；paper **arXiv nonexclusive-distrib 1.0**；无 venue/acceptance；项目页 `https://eventpilot-drive.github.io/`）；作者 Dongyue Lu、Guian Fang、Ao Liang、Wei Chow、Lingdong Kong、Camille Simon Chane、Wei Tsang Ooi（NUS；IPAL, CNRS IRL 2955, Singapore；CNRS@CREATE；ETIS UMR 8051, CY Cergy Paris University, ENSEA, CNRS）。
  - **方法/结果（论文/README，未实测）**：事件相机动态驾驶推理/规划**大规模基准 + 单阶段事件 VLM/规划器**（非 CARLA 闭环）：**1,763,327 QA**（1,474,822 train/288,505 test）、**21 题型/6 驾驶闭环族**（2D Object Motion；3D Object State；Ego Motion & Interaction；Traffic Events；Ego Planning；Hard-to-See Targets）、**8 数据集**（真实 DSEC/DSEC-3DOD、M3ED、PEOD、DDD20、EvTTC、CoSEC；v2e 模拟 nuScenes、Argoverse 2），答案由物理/几何真值计算（3D 框/轨迹/ego pose/HD map/车辆信号/实测 TTC），序列级 train/test 分离；条件控制 **Clean/Real Adverse/Degraded**（eval.jsonl 4,608、test.jsonl 9,088、planning_test.jsonl 开环）。**EventPilot-VLM**：4 RGB 帧+同步事件流；RVT 事件编码器；**gated local event injection**（当前帧视觉 token 位置注入局部事件特征+可学习 gate/centering）+ 每 50ms **global temporal tokens**；**Qwen3.5-9B + LoRA**（视觉 encoder 冻结），单阶段联合训练 RVT/fusion/LoRA；planning 变体加 lightweight 6-waypoint regression head（0.5s 间隔）避免文本解码；3 YAML 配置（RGB+Event/Event-only/Planner），12,500 steps（planning 6,250）、总 batch64（samples_per_gpu2、torchrun 多卡）、LoRA r64/alpha128、lr 2e-4/6e-5/4e-4、wd0.01、warmup250 cosine、bf16、rgb_degradation_probability0.3、no_ego_probability0.5、image_max_side768；Python3.11+CUDA12.8，requirements transformers==5.5.0/peft==0.19.1/accelerate==1.14.0/flash-attn==2.8.3.post1/flash-linear-attention==0.4.2/causal-conv1d==1.5.2/numpy==1.26.4/h5py==3.16.0/hdf5plugin==7.0.0/pillow==11.3.0+torch/torchvision/scipy/pyyaml。结果：**Table2 Evaluation Clean/Real Adverse/Degraded + balanced Test Avg：EventPilot RGB+Event 72.6/71.4/69.5/68.4**；Event-only 69.3/66.2/69.0/64.4；RGB-only 70.7/65.7/61.6/64.8；事件相对同架构 RGB-only **Clean +1.9/Degraded +7.9**；基线 Gemini3.8 Flash57.3/53.8/51.2/56.9、GPT-6.1 56.4/49.7/43.9/56.8、Qwen3.5-9B 41.9/40.3/29.6/42.3、ReCogDrive36.7/40.2/32.4/37.1、EventGPT-Plus24.1/23.9/24.3/32.2、EvQA events34.5/32.7/32.4/42.8、EvQA V+E39.4/41.6/28.8/44.3。**Table3 EventDrive**：EventPilot events **93.9/27.1/74.2/79.1/1.62** vs EventDrive-VLM64.0/48.5/58.5/63.6/6.89、LLaVA-OV-1.5 79.9/25.7/49.1/57.5/9.19；Event+frame EventPilot 96.6/77.3/75.2/84.3/1.28 vs EventDrive-VLM83.7/70.3/65.0/74.7/3.66。**Table5 开环规划 avg L2(m)，无 ego status（Clean/Real Adverse/Degraded）**：nuScenes 0.73/–/0.87（RGB-only0.79/–/1.22）；Argoverse2 0.89/–/1.02（0.94/–/1.44）；M3ED 0.73/0.56/0.81（0.77/0.62/0.92）；DDD20 3.83/4.90/3.53（4.83/5.35/6.22）。**消融/探针**：Table S13 full72.6/71.4/69.5；half-schedule base67.4/65.8/62.4，w/o local injection62.4/63.1/57.8、w/o global tokens65.6/64.8/61.5、w/o centering&gate51.9/49.0/50.3、w/o RVT pretraining62.4/60.2/56.2、w/o balanced data62.2/62.5/57.6；events every frame71.6/71.2/68.1、32 query tokens71.7/71.9/69.6、cross-attention72.7/71.4/69.7；Table S14 事件扰动 unchanged72.6/71.4、bins shuffled71.1/68.3、time-reversed62.3/58.5、events removed50.0/51.0、RGB-only70.7/65.7。**Table S19 planning latency**：median single-GPU per sample head waypoints **113.3ms RGB-only/160.7ms EventPilot** vs 文本解码3,761/3,756ms（event encoding48.4ms、head0.3ms；论文报告未本地测量）。
  - **代码级/CPU 检查**：repo `DylanOrange/EventPilot` commit `9592bb21a79922b2b6c453db14c441c19b5b3d97`（2026-12-08）；root **Apache-2.0 LICENSE**；GitHub tree 69 entries/59 blobs/~3.6MB；snapshot `code/` **56 文件/0.53MB**（排除 `assets/{architecture,data_pipeline,teaser}.png` 3 张 PNG）；**39 Python/6,719 行 AST 通过**（行数=换行数+1/文件；wc -l 6,680）；**3 YAML 配置解析通过**；**6 dataprep JSON 解析通过**；纯 stdlib `eventpilot/scoring.py` 合约测试通过（parse_number/tolerance/choice/json/distance/time/trajectory/summarize 六族及 planning L2）；README/docs 核对 1,763,327 QA/1.8TB/CC BY-NC-SA4.0/4,608/9,088/checkpoints；torch 未安装故 model/train/eval 未跑；snapshot 无 .pt/.pth/.h5/.png；`test_eventpilot_contract.py` 通过并写 `cpu_check_output.txt`；无数据集/权重/GPU/CARLA。
  - **审计/边界**：paper arXiv nonexclusive-distrib 1.0；**代码 Apache-2.0**；**数据集注释 CC BY-NC-SA 4.0 非商业**，派生媒体遵循 DSEC/M3ED/PEOD/DDD20/EvTTC/CoSEC/nuScenes/Argoverse2 源数据集研究许可；HF 数据集 ~1.8TB **未下载**；HF 3 checkpoints 未下载/license 未核验；上游 Qwen3.5-9B、RVT-B、v2e、E2VID 条款独立；开环规划（无实时事件模拟器闭环）、仅前视、源标注精度限制；非 AD planner/动作/CARLA0.9.16 闭环/S7 fixed-rig6V（无事件相机）/S5 work-zone/LEAD；无 6×2 waypoint；多卡 CUDA12.8/flash-attn 管线；**S7/S5 event-camera 驾驶推理/规划基准与事件 VLM watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线；未实测）。

- **SpikeFuser**：
  - **Spike and Stop Early: Neuromorphic-Friendly End-to-End Driving with Risk-Aware Adaptive Ticks**，arXiv **2612.00943v1**（2026-12-01；cs.CV；PDF **23 页含补充 = 4 主表+16 附表、3 主图+4 补充图**；paper **CC BY 4.0**；无 arXiv comments/venue）；作者 Aref Ghoreishee、Lifeng Zhou、John Walsh、Nagarajan Kandasamy（Drexel University ECE）。
  - **方法/结果（论文，未实测）**：**脉冲相机-LiDAR 融合 transformer 端到端驾驶策略 + controller-aware 自适应 ticks**（CARLA Longest6 闭环研究，非 S7 fixed-rig6V/B2D）：基于 TransFuser 多尺度融合/waypoint-to-PID：前视相机 **160×704** + LiDAR BEV **256×256 cell×0.125m**（两高度 bin+rasterized target point）；两 RegNet backbone；4 阶段平均池化 **174 tokens**（5×22 image+8×8 LiDAR），4 个 spiking fusion transformers（4 blocks/4 heads）融合上采样加回；GRU 解码 **4 个未来 waypoint**（target point 条件）；辅助头 CenterNet 车辆检测/BEV 语义/深度/语义分割；**10Hz PID**，计划速度 `v*=2||w0-w1||`、制动 `b(v)=max(0.4,v/1.1)`、长停 creep heuristic。脉冲设计：encoder/fusion/perception decoder I-LIF/整数/ternary/binary 神经元；LayerNorm 换可折叠 BatchNorm；attention 用整数 spike score base-2 权重替代 softmax（主结果 fractional exponents；exact power-of-two bit-shift/Shiftmax 变体单列）；**输入卷积和 waypoint GRU 仍实值**。**Adaptive ticks**：T=4；冻结四 tick backbone，exit head g_K 读取前 K=2 ticks 平均特征预测 K-tick waypoints；path-tube 几何规则用 CenterNet 检测车辆框中心与 4 个离散计划 waypoint 的速度相关距离（c0=4m、tr=0.5s、κ=6）及 PID 制动阈值判断是否继续剩余 ticks；每帧独立决策（无 hold）；2 tick 检测头计 1.17mJ。训练：TransFuser 数据集 **226k expert frames CARLA 0.9.10 全部 8 镇**；41 epochs、batch48、2 GPUs bf16、lr1e-4（epoch30/40 降10×）；exit head 60 epochs（冻结特征、每 20 条 route 留出）。评测：**Longest6 36 条长路线**（town1–6、密集交通/对抗/不同天气光照）、**1 个训练模型×3 CARLA traffic-manager seeds**；released TransFuser checkpoint 同 pipeline 在 **CARLA 0.9.10.1** unmodified leaderboard 对比。**能量估计**（论文方法，非硬件实测）：48 帧 forward hooks 计 MAC/AC，`E_MAC=4.6pJ`、`E_AC=0.9pJ`（32-bit 45nm），内存模型 32-bit SRAM 5pJ（8/32kB on-chip、ideal/no reuse）；dense 参考为同架构 dense MACs（RegNetX）非 profiling released checkpoint。结果：**Table1 Longest6（DS/RC/IS）** TransFuser reported single 42.51±2.49/91.01±0.83/0.46±0.02、ensemble3 47.30±5.72/93.38±1.20/0.50±0.06；released checkpoint 同 pipeline 42.0±4.4/81.2±4.2/0.55±0.07；**SpikeFuser T=4 44.8±5.1/80.5±5.6/0.56±0.06，ticks4.00，28.4mJ compute/32.7mJ compute+memory**；**adaptive 44.1±2.7/83.3±4.9/0.55±0.03，avg ticks2.76，20.6mJ compute（−27%）/23.6mJ compute+memory†**（† 不含 2 tick 后检测头内存访问）；配对 108 runs vs released +2.8 DS CI[−5.0,+10.7]、−0.7 RC、车辆碰撞1.58 vs1.97/km。**Table2 能量**：dense RegNetX 34.28G MAC/0 AC/**157.7mJ compute**（158.5 ideal/159.3 32kB/500.8 no reuse）；SpikeFuser T=4 1.35G MAC/24.7G AC/**28.4mJ compute**（32.7/36.5/150.4）；K=2 exit 0.68G MAC/12.1G AC/14.0mJ；integer-exponent 估计 0.51G MAC/25.6G AC/**25.4mJ**（按 fractional checkpoint 取整 exponent 的 operation count，未在训练后 integer checkpoint profile）；ideal reuse 内存 +4.2mJ→总量 **0.21× dense**；no-reuse 内存主导（150.4 vs500.8mJ），优势 **5.5×→3.3×**；fractional attention multiplication约 **3.9mJ（14%）**；8-bit 节省3.5–5.4×。**Exact bit-shift**：取整 exponent 离线 loss 0.6113 vs0.6116；fixed T=4 integer 变体 **44.5 DS std1.4** vs fractional 44.8 std5.1（差−0.3 DS CI[−6.7,+6.1]），RC89.2 vs80.5（+8.7 [2.8,+15.0]）；其余结果用 fractional exponents。**Adaptive 分析**：37.9% 帧继续 4 ticks；replay 在 108 route runs 的 48,797 critical four-tick-only brake 帧捕获 **97.9%**；校准 missed-brake1.6%=4-tick（11,309 held-out 帧、参考 expert waypoint，不等同闭环安全）；6/213 重建 impact events 在前 2s 有 gate 提前退出但仅 4-tick 会刹车的帧；配对 adaptive vs fixed DS −0.7 CI[−8.3,+7.1]，不能排除最多 7 DS 损失。原生两 tick 网络 **47.3 DS@14.8mJ** vs adaptive44.1@20.6/fixed44.8@28.4；adaptive 优势特定冻结四 tick backbone；fine-tune 两 exit fixed K=2 51.7 DS 但改 backbone（6筛选 route T=4 75.9→50.6）。局限：能量为 operation-count/内存模型估计非神经形态硬件实测；dense 参考为同架构 dense MACs 非 profiling released checkpoint；输入卷积/GRU 实值；整数 spike 硬件最多 D=4 binary events；每变体一模型/多 traffic seeds/仅仿真；stop rule catch rate 相对 four-tick 决策非 ground-truth hazard、漏检不能触发、无 stop-sign 头、无正式安全保证。
  - **审计/边界**：paper **CC BY 4.0**；论文链接 GitHub **`Aref7792/Spikefuser`** 经 GitHub API **HTTP 404 Not Found**、仓库检索 `SpikeFuser spike camera lidar fusion` **0 匹配**（2026-12-16）；无可访问代码/权重/LICENSE；snapshot 仅 4 元数据文件；`test_spikefuser_contract.py` 静态检查通过；TransFuser 数据集/released checkpoint 外部条款独立；CARLA0.9.10/0.9.10.1 Longest6 36 routes 前视相机+LiDAR 融合 policy（4 waypoints→PID），无 radar/6V/fixed-rig/B2D/S5 work-zone/LEAD；无 6×2 输出；能量估计非硬件实测、无正式安全保证；**S7/S5 energy-aware inference/自适应计算与 CARLA 闭环评测 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线；未实测）。
- 未证明：EventPilot 数据集/checkpoints/RVT/Qwen3.5-9B 下载与训练推理、评测/延迟复现、S7/S5 迁移；SpikeFuser 代码/权重可访问性或复现、CARLA Longest6/TransFuser 数据复现、GPU/神经形态硬件能量/延迟、S7/S5 迁移。**CPU-only；未跑 GPU/CARLA/数据集/权重**（仅元数据/AST/纯 Python scoring/metadata 合约检查）。
- 详见 `EVENTPILOT_NOTE.md`、`SPIKEFUSER_NOTE.md`、`experiments/ad_models/README.md` 7ic/7id。

### Round 224（本轮新增：ConVeRT（UCF/LMU，离线 VLM 约束 + 规则验证器 + PPO-Lagrangian 微调 CaRL，CARLA 0.9.16 天气/红线安全；paper-only 无代码；arXiv nonexclusive + ©2027 IEEE；S7/S5 约束 RL 安全/天气 watchlist）+ NoMaD Obstacle Avoidance（Waterloo，goal-fusion 重加权 + expert-guided encoder 微调；CARLA 闭环视觉导航避障；CC BY 4.0；paper-only 无代码；S7/S5 避障/导航 watchlist））

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **ConVeRT**（arXiv **2612.04460v1**，2026-12-02，cs.RO/cs.CV，10 页/6 表/3 图，paper **arXiv nonexclusive-distrib 1.0** + PDF 页脚 ©2027 IEEE personal-use，无 venue；UCF/LMU；abs/PDF 无代码/数据链接，GitHub 标题检索 0（2026-12-16），paper-only；离线冻结 Qwen3.8-27B VLM 从 nuScenes 帧提出 6 速率约束（speed/TTC/headway/pedestrian clearance/accel/lateral accel）+3 always-on（collision/road-departure/red-light）→规则验证器（安全下限/必需激活/天气单调性/1s 检查）→库 6,858 train/1,468 val frames；CARLA0.9.16 检索/在线复核→PPO-Lagrangian 微调预训练 CaRL actor（10ch 特权 BEV+8 measurements）；oracle BEV+19-d weather critics；train Town01/02/03/10HD，eval Town05 held-out-from-finetuning（但 CaRL 预训练含 Town05）/Town03/32 long routes~1.2km，3 seeds；rain friction×5/7、night 50m cutoff；结果 B0 reward-only Town05 red-light38%/Town03 23%/long60% vs CaRL≤2%；cap1 constrained groups≤5% red但 success低；cap1/6 Town05 B2/M2 succ0.67/0.62 DS0.73/0.74 coll0.23/0.14 red0.11/0.01 speed2.9/2.7；pooled M2 21/141km=0.15/km vs B2 44/150km=0.29/km 但加 actor 天气输入后消失（B2 12/152km vs M2 18/137km）；verifier pass82.6/74.5% off vs88.7/86.3% thinking；乘子饱和/速率预算未达（M2 cap1/6 47–69 headway violation steps/episode vs 允许~5）；3 seeds 描述性/缺对照/Town05 CaRL 预训练/oracle BEV/无代码权重数据；约束 RL 安全/天气 watchlist；未实测）与 **NoMaD Obstacle Avoidance**（arXiv **2612.14329v1**，2026-12-09，cs.RO/cs.CV，paper **CC BY 4.0**，无 venue；University of Waterloo；HTML 全文解析 6 表 I–VI/5 图，PDF 下载超时/部分未完整审计；无代码/数据/项目链接，GitHub 标题/作者检索 0（2026-12-16）；NoMaD goal-conditioned 视觉导航 diffusion policy：4 连续 RGB+goal image，baseline z=1/5(sum4 obs tokens+goal-fusion token)，采样8候选；training-free 重加权 z=1/6(sum4+2goal)；分析 onset early CNN29.46m→observation token19.70m，obstacle-region amplification0/9；expert-guided encoder-only 微调15.18M lr1e-6（diffusion-only3.85M lr1e-5）来自 hybrid expert NoMaD+Depth Anything V2+safety filter+Hybrid A*+MPPI，Town10HD_Opt 176 episodes/66,279 windows，train57,912/153ep val8,367/23ep；测试仅 NoMaD+PD；Town03/04/05 training-free 16/81(19.8%)→34/81(42.0%)；Town10HD_Opt 60 trials original6/60(10.0%)/diffusion-only44/60(73.3%)/encoder-only47/60(78.3%)；Town04/Town05 60 trials original15.0%/training-free40.0%/encoder fine-tune58.3%/hybrid expert83.3%；局限 FOV/障碍尺寸 tradeoff、中等障碍难、depth errors、两 CARLA town 固定障碍位置、CARLA 版本未说明；paper-only 无代码/权重/演示；避障/导航 watchlist；未实测）；未重复既有模型/环境。

- **ConVeRT**：
  - **ConVeRT: Verifying Offline VLM Constraints for Weather-Aware Driving Policy Fine-Tuning**，arXiv **2612.04460v1**（2026-12-02；cs.RO 主类/cs.CV；**10 页/6 表/3 图**；paper **arXiv nonexclusive-distrib 1.0**；PDF 页脚 **©2027 IEEE personal-use notice**；abs 无 venue/acceptance）；作者 Hao Cheng¹、Zhouqiao Zhao²、Zijin Wang¹、Xishun Liao¹*（¹University of Central Florida, USA；²Loyola Marymount University, USA）。
  - **方法/结果（论文，未实测）**：**离线冻结 VLM 提议场景/天气约束 + 规则验证器筛选 + PPO-Lagrangian 微调预训练 CaRL 特权 RL planner**（CARLA 0.9.16 闭环研究，非独立部署模型/CARLA benchmark）：离线 **Qwen3.8-27B** 从 nuScenes 帧+度量事实从固定目录选 6 速率约束（speed、TTC、headway、pedestrian clearance、acceleration、lateral acceleration）并设阈值；3 always-on（collision、leaving drivable area、red light）共9 cost；规则验证器拒绝低于安全下限、漏必需约束、雨/夜比晴天宽松、或未通过简化 1 秒检查的提议；通过者按天气/场景特征索引成库（**6,858 训练/1,468 验证 nuScenes 帧**）；CARLA 0.9.16 每步检索最近条目并在线复核→costs；无匹配/失败回退手写天气表（rain speed limit−10km/h 等）。Actor=预训练 **CaRL** 网络（自有输入 **10ch 特权 BEV+8 measurements**，各组相同）；critics 仅训练用 oracle BEV+19-d 状态（含降水/路面湿度/雾/夜间4天气特征）；PPO-Lagrangian 1 reward critic+9 cost critics，乘子投影 `[0,Mi]`、η0.05，caps always-on10/rate1（消融1/6），H=1,200 simulator steps（60s）；每 run 10⁶ CaRL decisions（2×10⁶ steps，单 V100 约7.5h），actor lr1e-5/clip0.1/KL0.01，前50k decisions仅critics、前100k乘子0，每组3 seeds（CaRL 单 released checkpoint）。CARLA **0.9.16**；train Town01/02/03/10HD（60s ~200m 路线），eval **Town05**（fine-tune 留出，每 seed 96 episodes=4 scenarios×4 weather×6 reps，3 seeds；但 CaRL 预训练 Towns1–7/10，故为 fine-tune 后迁移非未见地图泛化）、**Town03**（训练镇新 seeds）、**32 条~1.2km 长路线**（Town05 背景交通/过街行人）；天气类 clear/rain/night/rain+night；CARLA preset 不改动力学，作者加 **rain 轮胎摩擦×5/7**（湿/干0.5/0.7）与 **night 50m 能见度 cutoff**。结果：**reward-only B0** Town05 succ0.69 vs CaRL0.68、coll0.18 vs0.27/km，但红灯 **38% Town05/23% Town03/60% long** vs CaRL≤2%；cap1 约束组红灯≤5%、coll更少但 succ/progress低（Town05 B2 0.42/DS0.58/coll0.03/red0.02；M2 0.32/0.48/0.00/0.01）。**Table3 cap1/6** Town05 B2 **0.67/0.73/0.23/0.11/2.9**、M2 **0.62/0.74/0.14/0.01/2.7**；Town03 B2 0.60/0.67/0.17/0.11/3.6、M2 0.58/0.67/0.08/0.02/3.2；long B2 0.29/0.41/0.41/0.27/4.2、M2 0.23/0.48/0.22/0.07/3.4（Succ/DS/Coll per km/Red/Speed m/s）。Pooled cap1/6 M2 **21 in141km=0.15/km** vs B2 **44 in150km=0.29/km**，M2 更慢（Town05最多慢0.4m/s、long0.4–1.3）；但 actor 加天气输入重训后优势消失（B2 **12 in152km** vs M2 **18 in137km**；无输入44/150 vs21/141），作者不归因 VLM 判断。**Table5** 验证器 pass（train/val）thinking off **82.6%/74.5%**（retrieval92.9/90.9）、thinking on **88.7%/86.3%**（90.1/87.8）；拒绝17%/11%训练提议；M2 在线回退天气表22–25% decisions、~7%无近邻、~70%无需回退。**Table6** cap1/6 B2/M2 天气分项：Clear T05 succ .74/.60、coll T05 .00/.00、coll long .73/.15；Rain .61/.56、.41/.10、.49/.31；Night .69/.72、.19/.00、.37/.15；Rain+night .64/.62、.36/.46、.21/.26。**乘子饱和/预算未达**：cap1/6 6个速率乘子止于~0.14到cap；cap1加速度乘子每约束run到cap；M2 cap1/6 47–69 headway violation steps/episode vs允许~5，B2~120 speed steps vs~5；reward 0.8×限速与雨cap 6.7 vs5.6m/s（30km/h路）及15m gap 2.2s headway vs3–4s约束冲突。局限：仅3 seeds描述性无统计；缺同7特征手写场景规则/VLM无图像对照，不能归因VLM判断；未验证库cap1/6仅天气输入；Town05 CaRL预训练过；只两caps且预算未达/乘子饱和；oracle BEV+简化天气；验证器只看1秒3时刻且回退限制未验证；假设nuScenes约束可迁移CARLA；无代码/权重/数据。
  - **审计/边界**：abs/PDF 无代码/数据 URL；GitHub 标题检索 `ConVeRT Verifying Offline VLM Constraints Weather-Aware Driving` **0 匹配**（2026-12-16）；snapshot 仅 4 元数据文件；`test_convert_weather_contract.py` 通过；paper arXiv nonexclusive + PDF ©2027 IEEE personal-use；CaRL/CARLA0.9.16/nuScenes/Qwen3.8-27B/Leaderboard2.0 条款独立；非 S7 fixed-rig6V 传感器/6×2/控制器/B2D/S5 work-zone/LEAD；无本地 GPU/CARLA；**S7/S5 constrained-RL 安全/天气鲁棒性 watchlist（围绕 CaRL 教师）**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线；未实测）。

- **NoMaD Obstacle Avoidance**：
  - **Improving Obstacle Avoidance in NoMaD: Training-Free and Expert-Guided Fine-Tuning**，arXiv **2612.14329v1**（2026-12-09；cs.RO/cs.CV；paper **CC BY 4.0**；无 venue/acceptance；HTML 全文解析 6 表 I–VI/5 图；PDF 下载超时/部分未完整审计）；作者 Tzuhsuan Huang、Yi-Tian Hong、Zihao Wang（University of Waterloo）。
  - **方法/结果（论文，未实测）**：**NoMaD goal-conditioned 视觉导航 diffusion policy 避障改进**（CARLA 闭环实验，非 AD 固定 rig planner/新 benchmark）：4 连续 RGB 观测+goal image；观测/目标 encoder+Transformer 输出观测 tokens `c_{t-3}..c_t` 与 goal-fusion token `c_g`；baseline context `z=1/5(sum_{i=0..3} c_{t-i}+c_g)`；diffusion head 采样8条候选轨迹；目标为8步归一化2D运动增量；部署仅原 NoMaD PD controller。分析 Table I/II：障碍响应 onset early CNN **29.46m**→final pre-GAP23.90→after GAP21.50→observation token **19.70m**；固定姿态位置准确率 early block2 **85.19%**/middle block8 **78.52%**；障碍区域特征放大 baseline/early/middle/deep 均 **0/9**；多数失败无候选避障，合适 conditioning 可激活冻结 diffusion policy。方法1 **training-free goal-fusion 重加权**：`z_ours=1/6(sum_{i=0..3} c_{t-i}+2c_g)`（goal-fusion token 权重加倍），8候选无重训。方法2 **expert-guided 微调**：混合专家 NoMaD+**Depth Anything V2** 单目深度+safety filtering+**Hybrid A***+**MPPI**，仅 Town10HD_Opt 成功无碰撞 episodes（失败碰撞丢弃）；V2 固定布局58 ep/21,967 windows + V3 移动障碍118 ep/44,312 windows = **176 episodes/66,279 windows**；train **57,912 windows/153 ep**，val **8,367 windows/23 ep**（含held-out V3障碍几何）；样本4连续RGB+goal image→8步归一化2D增量；两变体从原 NoMaD 独立开始：**diffusion-only**（encoders+Transformer冻结，diffusion head可训**3.85M**、lr1e-5、batch8、clip1.0、best epoch3/6、valMSE0.001519）；**encoder-only**（encoders+Transformer可训**15.18M**、diffusion head冻结、lr1e-6、batch8、clip1.0、best epoch10/10、valMSE0.001527）；测试仅 NoMaD+PD，无在线 hybrid/depth。评测（CARLA，版本 HTML 未说明）：training-free Town03/04/05 各27 episodes（81；成功=避开障碍且车道内）；Town10HD_Opt 匹配60 trials（3障碍尺寸×4纵向±1.5m/横向±0.15m偏移×5 diffusion seeds30–34，每尺寸20 trials/模型；成功=无碰撞到goal2.5m内，road-boundary另记）；Town04 spawn85/Town05 spawn102 各3尺寸×10 seeds=60 trials/方法（成功=避开障碍且车道内）；混合专家参考。结果：**Table4** baseline Town03/04/05 8/27(29.6%)、4/27(14.8%)、4/27(14.8%) 总 **16/81(19.8%)**→重加权 18/27(66.7%)、5/27(18.5%)、11/27(40.7%) 总 **34/81(42.0%)**。**Table5 Town10HD_Opt 60 trials** original 小2/20(10.0%)/中0/20/大4/20(20.0%) 总 **6/60(10.0%)**；diffusion-only 小6/20(30.0%)/中19/20(95.0%)/大19/20(95.0%) 总 **44/60(73.3%)**；encoder-only 小**16/20(80.0%)**/中16/20(80.0%)/大15/20(75.0%) 总 **47/60(78.3%)**（encoder-only 小障碍+50pp vs diffusion-only，中/大−15/−20pp，总多3成功）。**Table6 Town04/Town05/overall** original **26.7%/3.3%/15.0%**；training-free **36.7%/43.3%/40.0%**；encoder fine-tune **50.0%/66.7%/58.3%**；hybrid expert **90.0%/76.7%/83.3%**。局限：FOV 与障碍尺寸 tradeoff（更宽FOV利小障碍但损大障碍）；中等障碍对学习型方法难；深度错误影响安全评估/专家演示质量；仅两 CARLA town 固定障碍位置，未知场景泛化未测；CARLA 版本未说明；无代码/权重/演示。
  - **审计/边界**：abs/HTML 无代码/数据/项目链接；GitHub 标题/作者检索 **0 匹配**（2026-12-16）；snapshot 仅 4 元数据文件；`test_nomad_obstacle_contract.py` 通过；paper CC BY4.0；NoMaD/CARLA-tuned checkpoint/Depth Anything V2/Hybrid A*/MPPI/CARLA 条款独立；CARLA 版本未说明；非 S7 fixed-rig6V/radar/6×2 planner/controller/S5 work-zone/LEAD；无本地 GPU/CARLA；**S7/S5 避障/导航策略 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线；未实测）。
- 未证明：ConVeRT 代码/权重/数据复现、CARLA0.9.16 训练复现、Qwen3.8-27B 约束生成/验证库复现、V100 时间/进度复现、S7/S5 迁移；NoMaD 代码/权重/演示复现、CARLA/NoMaD 闭环复现、Hybrid A*/MPPI/Depth Anything V2 专家复现、GPU/CARLA 时间/显存、S7/S5 迁移。**CPU-only；未跑 GPU/CARLA/数据集/权重**（仅元数据/HTML/PDF 事实合约检查）。
- 详见 `CONVERT_WEATHER_NOTE.md`、`NOMAD_OBSTACLE_NOTE.md`、`experiments/ad_models/README.md` 7ie/7if。

### Round 225（本轮新增：SirenScene（RIT 等，紧急车辆场景视频世界模型评估基准，8 CARLA 场景/匹配灯光警笛/1,160 视频；arXiv nonexclusive；paper-only 无代码；world-model eval/safety-scenario watchlist）+ proLearner（NYU Tandon 等，CMDP/SAC 教练约束安全动作带 + WC 摩擦带认证的敏捷特技驾驶；CARLA + 真实 G-Mini；CC BY 4.0；paper-only 无代码；safe-RL/agile-control watchlist））

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **SirenScene**（arXiv **2612.06567v1**，2026-12-03，cs.CV，26 页/6 图/17 表，paper **arXiv nonexclusive-distrib 1.0**，无 venue；RIT/CVS Health/NYU/Univ Macau/CityU HK；abs/HTML/PDF 无代码/数据/项目链接（PDF 提 released code 无 URL），GitHub 检索 0（2026-12-16）；paper-only；基准 8 个 CARLA 场景 S1–S8（Town10HD/Town01/Town05/Town04/Town02；ambulance/fire truck moving/stationary；dashcam V1+elevated chase V2；L0 无 EMV/L1 off/L2 lights/L3 lights+siren，L1–L3 共享首帧仅提示信号描述不同；45 首帧/58 配置；10 开源 I2V 模型×2 seeds=1,160 视频 4.0–7.9s）；地图 grounded 轨迹重建（SAM2/Metric3D/DROID-SLAM/CenterTrack/Kalman/SegFormer/CLIP+HSV）与三维度分离指标 visual plausibility/traffic realism/physical consistency；scripted CARLA 78 clips/270 vehicles 验证 84% onset within0.75s，15 对正对照，SUMO-CARLA 参考102+75；结果 chase pooled strict yielding L0 0.082/L1 0.087/L2 0.097/L3 0.084 vs scripted CARLA 0.33 [0.20,0.46]，Δ_activation=-0.004 95%CI[-0.026,+0.017]；L3 0.5–3.0s 响应 4–27% vs 51%；车道最后1s清空7–57% vs51%；EMV presence≥85%/identity≥70%，L3 flashing14% vs Cosmos-Predict2 100%，condition compliance0.30–0.72；物理 flag 3碰撞+2穿透，覆盖率下界27/340=0.079；evaluator中位586s/视频 RTX PRO6000，生成4.5–57min/clip VRAM19–73GB；失败模式信号遗漏/幻觉/身份失败/漏让行/堵塞减速/穿透；无代码数据；world-model eval/safety-scenario watchlist；未实测）与 **proLearner**（arXiv **2612.07925v1**，2026-12-04，cs.RO，8 页/10 图/3 主表，paper **CC BY 4.0**，无 venue；NYU Tandon ASAS/UF/General Autonomy/Rutgers；HTML 全文解析，PDF 部分；无代码/数据 URL，GitHub 检索 0；paper-only；CMDP/max-entropy SAC，状态位姿/速度/相对环境特征，控制 steering/throttle/service brake/gated handbrake @50Hz，单轨自行车/摩擦圆/摩擦带不确定性，SUS 包络，教练指令经 LLM 编译成近最优 WC-safe 动作带+Theorem1 样本效率/Assumption2 WC安全，5 阶段 E1 free-space drift→E2 slot→E3 tight refine→E4 robustness/singularity→E5 sim-real-sim，仅模型迁移，SAC 拉格朗日约束，50-episode≥80%过关，质量±4%；CARLA（版本未说明）+真实 G-Mini Mini Cooper S；Table II 180° E1 vs E3 成功率68%（last100 99%）vs92%（last300 100%）、pos0.47 vs0.28m、heading3.6 vs2.2°、peak side-slip30 vs53°；Table III 摩擦扫描180° μ0.96 50%/0.97 63%/0.98 97%/0.99 97%/1.00 100%/1.01 97%/1.02 100%/1.03 83%/1.04 60%/noisy81%，90° μ0.95 78%/1.00 100%/1.05 68%；abstract held-out90°100% 50trials nominal、clean180°~83%、训练~92% success 0.28m/2.2° in5.5m slot；真车G-Mini 90°~15m/s peak lat~10m/s² yaw~83°/s；局限无匹配基线/sim2real残差/教练+LLM带/课程停滞/单平台/保证仅摩擦带；无代码权重数据；safe-RL/agile-control watchlist；未实测）；未重复既有模型/环境。

- **SirenScene**：
  - **SirenScene: Evaluating Video World Models in Emergency-Vehicle Scenarios**，arXiv **2612.06567v1**（2026-12-03；cs.CV；**26 页/6 图/17 表**；paper **arXiv nonexclusive-distrib 1.0**；无 venue/acceptance）；作者 Yang Chen、Yicheng Zhu、Tianmu Zhao、Fan Zuo、Zhenning Li、Tao Li、Zilin Bian*（RIT；CVS Health；NYU；University of Macau；City University of Hong Kong）。
  - **方法/结果（论文，未实测）**：**图像到视频驾驶世界模型紧急车辆（EMV）交互评估基准/协议**（非 AD planner/CARLA 闭环环境）：8 个 CARLA 场景 S1–S8（Town10HD 城市街、Town01 直双车道、Town05 弯双车道54°、Town10HD 红灯队列、Town04 高速4车道/方向分隔、Town04 静止消防车事故现场、Town02 窄街停车、Town10HD 对向EMV）；两种视角 civilian dashcam V1+elevated chase V2；四种条件 L0 无EMV、L1 EMV信号关、L2 lights only、L3 lights+siren；L1–L3 匹配输入共享相同首帧/相机/交通仅提示中灯/警笛描述不同（不指定周围车辆行为）；视频无声，警笛仅文本。**45 CARLA 首帧+58 scene-view-condition 提示**（S1 160/S2 160/S3 160/S4 160/S5 160/S6 120/S7 160/S8 80 videos），10 开源 I2V 模型（HunyuanVideo-1.5、CogVideoX-1.5、SkyReels-V2 14B、Cosmos3-Nano、CogVideoX-5B、Wan2.2 TI2V-5B、SkyReels-V2 1.3B、Wan2.2 A14B、Cosmos-Predict2 2B、LTX-2.5）×2 seeds = **1,160 视频**（4.0–7.9s）。评测：已知 CARLA 道路/车道图/相机标定，**map-grounded 轨迹重建**（GT-seeded SAM2、Metric3D、DROID-SLAM、CenterTrack、Kalman/RTS、SegFormer road mask、BEV odometry、yield cross-check、CLIP+HSV EMV check）；affected vehicles 由初始车道图定义（EMV 前方 0<s_i≤D、同向、无交叉口、运动，主 D=50m）；three dimensions separately：visual plausibility（presence/identity/lights as prompted 规则 R1–R4）、traffic realism（strict yielding、0.5–3.0s 响应时序、any response、最后1s 30m 车道清空）、physical consistency（collision/interpenetration/motion bounds/coverage）；配对 Δ_light=R_L2−R_L1、Δ_siren|light=R_L3−R_L2、Δ_activation=R_L3−R_L1（cluster-bootstrap 95%CI）。验证：78 scripted CARLA clips/270 civilian vehicles（chase 响应 onset 84% 在0.75s内；15 对匹配 scripted L1/L3 正对照恢复 strict-yielding 提升）；CARLA–SUMO co-sim 参考 102+75 clips。结果：**chase pooled strict yielding L0 0.082/L1 0.087/L2 0.097/L3 0.084；scripted CARLA 参考 0.33 [0.20,0.46]；Δ_activation=-0.004（95%CI [-0.026,+0.017]）**；L2−L1/L3−L2 及每模型 L3−L1 chase 区间均含0；condition compliance0.30–0.72。L3 chase **4–27%** affected vehicles 0.5–3.0s 内响应 vs 参考 **51%**；5 模型 **25–50%** EMV 路径车辆减速但不让道；最后1s 30m 车道清空 **7%（SkyReels-V2 1.3B）–57%（LTX-2.5）** vs 51%。视觉：EMV presence≥85%、identity≥70%；L3 flashing 仅 **14%** LTX-2.5/Wan2.2 A14B vs **100%** Cosmos-Predict2；L1 lights-off Cosmos-Predict2 33%；每模型至多半数 L1–L3 对 off→flashing。物理：3 碰撞（LTX-2.5、SkyReels-V2 14B、Wan2.2 TI2V-5B）+2 穿透（CogVideoX-5B）；人工确认1碰撞接触，另2未定，穿透因横向重建误差；覆盖率下界 27/340=0.079 两者，Δ_cov=0.000 [-0.025,+0.016]。稳健性：第三 seed Δ=-0.006 [-0.026,+0.010]；去 S4 -0.005 [-0.038,+0.028]；queued curb（≥0.3m向路缘）L0 0.152 Δ=-0.010 [-0.034,+0.020]；同 cohort 排除计非响应0.079两侧 Δ=0.000 [-0.025,+0.016]；D25 +0.017 [-0.006,+0.112]（90车）、D100 -0.011 [-0.054,+0.009]；位置扰动4.3%相机距离保持 null；any-response0.25 两者；右变道无减速0.16/0.17；lights-matched +0.048 [-0.062,+0.167]；dashcam Δ=-0.015 [-0.046,+0.016]（仅 CogVideoX-5B -0.09 [-0.19,-0.02] 排除0）；分场景点估计±0.06内无区间排除0。成本：evaluator 中位 **586s/视频** RTX PRO 6000（重建477s含Metric3D313s/DROID-SLAM48s/SAM2 78s；评分106s，按时间戳估计非profile）；生成 4.5–57min/clip，VRAM19–73GB。失败模式：signal omission、signal hallucination、emergency identity failure、missed yielding、blocking slowdown、physical interpenetration；LLM 声明仅辅助写评测/图代码和编辑稿件，不参与评测管线/基准数据。
  - **审计/边界**：abs/HTML/PDF 无代码/数据/项目 URL（PDF 提 released code 但无链接）；GitHub 检索 **0 匹配**（2026-12-16）；snapshot 仅 4 元数据文件；`test_sirenscene_contract.py` 通过；paper arXiv nonexclusive；外部10个开源视频模型/CARLA/SUMO/SAM2/Metric3D/DROID-SLAM/CenterTrack/SegFormer/CLIP 条款独立；视频世界模型评测基准非 planner/动作/CARLA0.9.16 闭环/S7 fixed-rig6V/S5 work-zone/LEAD；无声视频警笛仅文本、重建/覆盖/身份验证 caveat；无本地 GPU/CARLA/生成；**S7/S5 世界模型评测/紧急车辆安全场景 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线；未实测）。

- **proLearner**：
  - **Learning Stunt Driving for Safe Autonomous Agile Maneuvers**，arXiv **2612.07925v1**（2026-12-04；cs.RO；**8 页/10 图/3 主表**；paper **CC BY 4.0**；无 venue/acceptance；HTML 全文解析，PDF 部分）；作者 Aliasghar Arab¹、Mohammad Rahimi Goloujeh²、Kiruthiga Shekar³、Jingang Yi⁴（¹NYU Tandon ASAS Lab；²University of Florida；³General Autonomy, USA；⁴Rutgers University）。
  - **方法/结果（论文，未实测）**：**安全 RL 敏捷特技车辆控制框架 proLearner**（CARLA+真实 G-Mini 研究，非固定 rig 城市 AD planner/CARLA benchmark）：CMDP + 最大熵 **SAC**；状态 `z=[x,y,psi,v,w]`（位姿/航向、速度、相对环境特征如与停放车间隙/相对速度）；控制 `u=[steering δ, throttle θ, service brake b_f, gated handbrake b]` @**50Hz**（γ0.997、τ0.002）；单轨自行车侧向动力学+摩擦圆 `Fx²+Fy²≤μ²Fz²`+摩擦带 `μ∈[μ_L,μ_H]`；稳定包络 `E_v`（侧偏角/横摆角速度）外允许短时不稳定但安全（SUS）偏移，前提恢复时间内可恢复且不进入不可逆失效集 `F`；**职业先验**：LLM 将教练指令编译成阶段课程与近最优 WC-safe 动作带 `{A_pro^(k)}`，策略支撑截断于动作带；Theorem 1 样本效率上界 `K≤(ε_pro+ℓ_V D_pro)/η`；Assumption 2 WC 安全带一步可达集对所有 μ∈[μ_L,μ_H] 留在安全集内；每策略接受前经 WC 轮胎-路面认证，超出摩擦带需重认证。**5 阶段课程**：E1 自由空间甩尾旋转 90°/180°（接近距离短→长）；E2 两车之间目标朝向甩尾泊车（间隙松→紧）；E3 最紧车位精修（间隙/末速）；E4 固定策略鲁棒性/奇异性（随机种子/扰动初值）；E5 sim-to-reality-to-sim（真实车 telemetry 辨识摩擦/物理参数后回仿真）；阶段间仅模型迁移。训练：SAC+拉格朗日 CMDP 约束、actor 截断 `A_pro`、50-episode 窗口成功≥80%过关、质量随机化约±4%；180° 入 5.5m 车位（车长3.81m）；真实测试车 **G-Mini Mini Cooper S**（车顶感知单元、刹车/油门执行器、模块化转向机器人）。评测（CARLA 版本 HTML 未说明+实车）：Table II 180° 阶段末 E1 自由空间 vs E3 紧车位：成功率 **68%（last100 99%）vs 92%（last300 100%）**、终点位姿误差 **0.47 vs 0.28m**、航向误差 **3.6° vs 2.2°**、峰值侧偏角 **30° vs 53°**（低于63° committed-drift阈值）；紧车位中位终距0.26m（成功门0.68m）、航向门5°。Table III 留出摩擦扫描：180° μ0.96 50%（0.14m/1.3°）、0.97 63%（0.14/1.3）、0.98 97%（0.13/1.4）、0.99 97%（0.11/1.6）、1.00 100%（0.12/1.3）、1.01 97%（0.12/1.3）、1.02 100%（0.09/1.4）、1.03 83%（0.09/1.0）、1.04 60%（0.08/1.0）、noisy μ 81%（0.11/1.2）；90° μ0.95 78%（0.11/1.5）、1.00 100%（0.09/1.2）、1.05 68%（0.09/2.2）；180° 中段 μ[0.98,1.02]≥97%，边缘/noisy低；保证仅在建模摩擦带内。Abstract/headline：held-out 90° **100%（50 trials nominal）**；clean 180° 摩擦扫描 **~83%**；训练 **~92% success、0.28m/2.2° in 5.5m slot**。真实 G-Mini：90° 演示接近约15m/s、峰值侧向加速度约10m/s²、峰值横摆约83°/s（车长3.81m）；180° 泊车16–22s 窗口；E5后仍有 sim2real 残差。局限：无已发表匹配基线（只报绝对性能）；E5后 sim2real 残差；职业先验依赖教练指令与 LLM 编译非演示学习动作带；课程可长时间停滞；真车90°演示仅一平台；保证只在 μ∈[μ_L,μ_H] 内成立；无代码/权重/数据。
  - **审计/边界**：abs/HTML 无代码/数据/项目URL；GitHub 检索 **0 匹配**（2026-12-16）；snapshot 仅4元数据文件；`test_prolearner_contract.py` 通过；paper CC BY4.0；CARLA/G-Mini/LLM/轮胎模型条款独立；CARLA版本未说明；敏捷特技控制非 S7 fixed-rig6V/6×2/radar/B2D/S5 work-zone/LEAD；无本地 GPU/CARLA/实车；**S7/S5 safe-RL/敏捷控制 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线；未实测）。
- 未证明：SirenScene 代码/基准数据/10视频模型生成/evaluator/SAM2/Metric3D/DROID-SLAM/CARLA/SUMO复现、GPU/时间/显存、S7/S5迁移；proLearner 代码/权重/数据复现、CARLA训练/真实G-Mini复现、GPU/CARLA/实车时间/安全、S7/S5迁移。**CPU-only；未跑 GPU/CARLA/数据集/权重**（仅元数据/HTML/PDF 事实合约检查）。
- 详见 `SIRENSCENE_NOTE.md`、`PROLEARNER_NOTE.md`、`experiments/ad_models/README.md` 7ig/7ih。

### Round 226（本轮新增：ODSE（UTokyo/Alberta，结果导向状态评估+PBRS 奖励塑形，CARLA 0.9.13 VLM-RL 基准 RL 驾驶；arXiv nonexclusive；paper-only 无代码；RL reward-design watchlist）+ Taming Uncertainty（DENSO/AIT，2025 IEEE ICST，敏感性分析驯服关键场景生成参数不确定性，CARLA+Scenic+VerifAI+RTAMT；paper-only 无代码；scenario-testing watchlist））

- 读取 `STATE.md` / `SUMMARY.md` 后，新增 **ODSE**（arXiv **2612.16215v1**，2026-12-10，cs.LG，Preprint 22 页/15 表/11 图，paper **arXiv nonexclusive-distrib 1.0**，无 venue；The University of Tokyo/University of Alberta；abs/PDF/HTML 无代码/数据/项目链接，GitHub 检索 0（2026-12-16）；paper-only；ODSE Outcome-Derived State Evaluation：参考 agent 轨迹终端结果 +/-1 赋给每个访问状态，Transformer+MLP memory 回归预测结果；PBRS potential-difference 塑形 ε=0.5；VLM-RL benchmark Stable-Baselines3+CARLA 0.9.13 五 town/20 autopilot vehicles；PPO/SAC，参考 5e5 steps/memory once，Town2 1e6 steps×3 seeds；Table6 MEM-SAC AS17.53±0.18/RC3.41±0.17/TD1369.75±37.60/CR0.84±0.02/CS4.59±0.92/SR0.784±0.021 vs SAC18.62/2.36/877.40/0.94/3.61/0.685，MEM-PPO SR0.518 vs PPO0.004，VLM-RL18.59/3.15/1183.94/0.79/2.34/0.744，ChatScene16.60/1.86/621.48/0.74/8.81/0.567，REvolve17.77/1.17/343.04/0.73/9.01/0.418，LORD18.30/2.14/766.30/0.92/8.71/0.610；Table7 direct ODSE SR0.570 反降、PBRS_ODSE0.784、Sparse0.494、PBRS_Sparse0.578；Table8 ZT-SAC SR0.699/CR0.70、TO-SAC0.656；Table9 MEM-ChatScene SR0.691、MEM-Sparse 坍缩；Table10 refs PPO/ChatScene/VLM-RL SR0.761/0.741/0.723；cross-town Town1-5 SR0.97/0.79/0.89/0.68/0.81；局限单一 CARLA0.9.13 VLM-RL benchmark/无真实世界/训练动力学未完全理解/sparse reward坍缩/CR tradeoff；RL reward-design watchlist；未实测）与 **Taming Uncertainty**（arXiv **2612.19361v1**，2026-12-11，cs.SE，accepted manuscript 12 页/10 图/1 表，**2025 IEEE ICST** DOI **10.1109/ICST62969.2025.10989034**，paper **arXiv nonexclusive-distrib 1.0** + PDF 页脚 ©2025 IEEE personal-use；DENSO AUTOMOTIVE Deutschland/AIT Austrian Institute of Technology；abs/HTML/PDF 无代码/数据链接，GitHub 标题检索 0；paper-only；参考 SBT falsification：Scenic 逻辑场景+STL→VerifAI 采样→CARLA→RTAMT RSS 关键性；显式/隐式/仿真器不确定性；Halton→IG 敏感性分析→固定高影响隐式参数 Constrained Imp→显式 IG→固定低影响显式参数 Constrained Imp&Exp；highway cut-out 三车场景；Halton/CE/GLIS Explore(15,15)/GLIS Exploit(0.1,0.5)；4策略×3变体×10 repeats×100 sims=120 runs~33.3h on RTX3080/i7/32GB；Base 影响 RSS 前10参数仅2显式+8隐式；RQ1 Base vs Constrained Imp Halton~16% vs低（p<0.05 large）、GLIS Explore~19% vs低（p<0.05 large）、CE~24% vs略低（p=0.437 small）、GLIS Exploit Constrained Imp~34% vs Base略升（p=0.10 large；Base vs CE p=0.132 medium）；多样性所有采样器下降；RQ2 Imp&Exp GLIS Exploit 34%→17%（p<0.05 large）、CE/GLIS Explore不变（p>0.65 negligible）、利用型>探索型（p≤0.006 large）；威胁单一 highway cut-out/3车/RSS/10次重复/简单常数固定/CARLA随机非确定性未控；scenario-testing/CSI watchlist；未实测）；未重复既有模型/环境。

- **ODSE**：
  - **Enhancing Reinforcement Learning for Autonomous Driving with Outcome-Related Reward Shaping**，arXiv **2612.16215v1**（2026-12-10；cs.LG；Preprint **22 页/15 表/11 图**；paper **arXiv nonexclusive-distrib 1.0**；无 venue/acceptance）；作者 Siyuan Chen、Lei Ma（The University of Tokyo；University of Alberta）。
  - **方法/结果（论文，未实测）**：**结果导向状态评估 ODSE + 势函数奖励塑形 PBRS**用于 RL 驾驶（非新 planner/环境）：参考 agent 在 CARLA **VLM-RL benchmark**（Stable-Baselines3 + **CARLA 0.9.13**；5 town 地图、20 辆 CARLA autopilot 车、随机起终点路线）收集状态轨迹；route/episode 结束将终端结果分 `sc(τ)`（单路线 +1 成功/−1 失败）赋给轨迹内每个访问状态；**Transformer encoder+MLP** memory 回归从状态预测终端分（理论 ODSE V(s)=包含状态 episodes 终端分均值，learned memory 近似 kNN 聚合）；PBRS potential-difference 塑形 `ε=0.5`：中间 ODSE 项给稠密引导、折扣回报中望远镜消去只留显式 outcome 相关项。基准：episode 碰撞/静止>90s/偏离中心线>3m 终止；成功 episode 累计 3000m（可含多路线），SR 单路线成功率；Q1 预训练 vanilla PPO/SAC 各采集 5×10⁵ steps 轨迹训两个 ODSE memory（memory 一次训练共享），PPO/SAC 与 MEM-PPO/MEM-SAC 在 Town2 训 1×10⁶ steps×3 seeds 同 budget；Q2 以 SAC 为 backbone 对比 ChatScene/REvolve/LORD/VLM-RL；指标 final 10% training 均值±std（3 seeds）：AS km/h、RC routes/episode、TD m、CR 碰撞 episode 比例、CS 碰撞速度 km/h、SR。结果：**Table6 MEM-SAC AS17.53±0.18 / RC3.41±0.17 / TD1369.75±37.60 / CR0.84±0.02 / CS4.59±0.92 / SR0.784±0.021**；SAC18.62±0.50/2.36±0.22/877.40±84.64/0.94±0.04/3.61±0.62/0.685±0.015；PPO16.27±0.04/0.20±0.04/19.72±2.45/0.08±0.04/10.63±1.40/0.004±0.001；MEM-PPO18.60±0.13/1.53±0.03/539.59±22.05/0.99±0.00/3.88±0.25/0.518±0.012；ChatScene16.60±0.13/1.86±0.09/621.48±18.92/0.74±0.10/8.81±0.13/0.567±0.011；REvolve17.77±0.01/1.17±0.11/343.04±32.52/0.73±0.06/9.01±0.41/0.418±0.021；VLM-RL18.59±0.63/3.15±0.36/1183.94±133.83/0.79±0.06/2.34±0.40/0.744±0.022；LORD18.30±1.74/2.14±0.09/766.30±41.28/0.92±0.00/8.71±2.18/0.610±0.006。MEM-SAC 最高 SR78.4%/RC3.41/TD1369.75m vs VLM-RL74.4%/3.15/1183.94m；CR0.84 高于 VLM-RL0.79/Revolve0.73/ChatScene0.74 但低于 SAC0.94；CS4.59 低于 LORD8.71/ChatScene8.81/Revolve9.01（VLM-RL CS2.34 更低）；PPO 低CR0.08 因不会开（SR0.004），MEM-PPO 提到 SR0.518。**Table7** Vanilla_Local 18.62/2.36/877.40/0.94/3.61/0.685；ODSE direct 19.09/1.91/678.59/0.94/4.84/0.570；PBRS_ODSE 17.53/3.41/1369.75/0.84/4.59/0.784；Sparse20.46/1.44/481.77/0.94/5.35/0.494；PBRS_Sparse19.71/1.83/652.18/0.97/5.24/0.578（直接加 ODSE 反降，sparse 系差）。**Table8** ZT-SAC20.79/2.30/944.29/0.70/5.39/0.699；TO-SAC21.80/2.01/805.70/0.81/4.95/0.656；MEM-SAC0.784/CR0.84（引导项与 outcome 项都需要）。**Table9** MEM-ChatScene SR0.691±0.103/TD1025.95/RC2.70/CR0.85 vs ChatScene0.567/621.48/1.86；MEM-Sparse 坍缩 AS0.05/RC0.02/TD0.56/SR0。**Table10** SAC-ref SR0.784/TD1369.75、PPO-ref0.761/1259.32、ChatScene-ref0.741/1164.69、VLM-RL-ref0.723/954.11（PPO参考训练SR0.4%/评测8%仍得SR76.1%）。**Table2 跨town零样本**（100 routes×3）：Town1–5 SR **0.97/0.79/0.89/0.68/0.81**，RC0.99/0.95/0.92/0.81/0.92，CR0.03/0.21/0.11/0.32/0.19，AS20.56/18.33/18.02/21.00/22.37，CS1.14/2.02/1.02/0.21/1.83。局限：仅单一 CARLA0.9.13 VLM-RL benchmark、无真实世界；训练动力学/为何有效未完全理解；sparse local reward 坍缩；CR tradeoff。
  - **审计/边界**：abs/PDF/HTML 无代码/数据/项目 URL；GitHub 检索 **0 匹配**（2026-12-16）；snapshot 仅 4 元数据文件；`test_odse_contract.py` 通过；paper arXiv nonexclusive；VLM-RL benchmark/CARLA0.9.13/Stable-Baselines3/ChatScene/REvolve/LORD/VLM-RL 条款独立；非 planner/动作/CARLA0.9.16 闭环/S7 fixed-rig6V/6×2/B2D0.0.4/S5 work-zone/LEAD；无本地 GPU/CARLA/训练；**S7/S5 RL reward-design/结果监督奖励塑形 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线；未实测）。

- **Taming Uncertainty**：
  - **Taming Uncertainty in Critical Scenario Generation for Testing Automated Driving Systems**，arXiv **2612.19361v1**（2026-12-11；cs.SE；accepted manuscript **12 页/10 图/1 表**；**Published at 2025 IEEE ICST**，DOI **10.1109/ICST62969.2025.10989034**；paper **arXiv nonexclusive-distrib 1.0** + PDF 页脚 ©2025 IEEE personal-use）；作者 Selma Grosse¹、Adam Molin¹、Dejan Ničković²、Alessio Gambi²、Cristinel Mateis²（¹DENSO AUTOMOTIVE Deutschland GmbH；²AIT Austrian Institute of Technology GmbH）。
  - **方法/结果（论文，未实测）**：**基于敏感性分析驯服参数不确定性的场景测试/关键场景生成方法**（非 AD planner/模型/环境）：参考 SBT falsification 框架（Molin et al.）Scenic 逻辑场景+STL 规范→VerifAI 采样→CARLA 执行→RTAMT 鲁棒性（RSS 关键性）；区分**显式不确定性**（搜索算法控参数如 VerifAIRange）、**隐式不确定性**（场景未指定、执行时随机采样；CARLA 基础场景需>60参数，4常量/参考设置7显式）与仿真器非确定性（不在范围）。步骤：Halton 对 Base 逻辑场景探索→**Information Gain (IG) 敏感性分析**（kNN 估计）评估显式+隐式参数对 RSS 关键性影响→固定高影响隐式参数得到 **Constrained Imp**→显式参数 IG 分析→固定低影响显式参数得到 **Constrained Imp&Exp**。案例：Scenic **highway cut-out**（三车 ego/lead/parked；RSS 适应 STL 安全距离；显式参数速度/制动时长/距离；隐式参数停放车朝向/尺寸/车型；常量 EGO_SPEED 等；RSS 参数 Table I）。采样器：Halton、Cross-Entropy（CE）、**GLIS Explore**（α=δ=15）、**GLIS Exploit**（α=0.1,δ=0.5）；4策略×3变体（Base/Constrained Imp/Constrained Imp&Exp）×n=10重复×每次100 simulations=**120 runs**（~10s/sim，总计约 **33.3h**；Ubuntu/NVIDIA RTX3080/8-core i7/32GB RAM）；指标关键场景比例、归一化 Shannon diversity J、Mann-Whitney U（α0.05）+Vargha-Delaney A12 effect size。结果：Base 中影响 RSS 关键性前10参数仅 **2 显式+8 隐式**；固定高影响隐式使 GLIS Exploit 找到更多关键场景，显式敏感性识别5个可忽略显式参数，继续固定过度约束。**RQ1 Base vs Constrained Imp**：Halton Base~**16%** 关键场景 vs Constrained Imp 显著更低（p<0.05 large）；GLIS Explore~**19%** vs显著更低（p<0.05 large）；CE~**24%** vs仅略低（p=0.437 small），两变体均显著高于 Halton/GLIS Explore（p<0.05 large）；**GLIS Exploit Constrained Imp~34%** vs Base略升（p=0.10 large），在 Constrained Imp 显著高于其他（p<0.05 large；Base vs CE p=0.132 medium）。多样性 Fig10：Base Halton 最好；固定高影响隐式降低所有采样器多样性并缩小差距；Constrained Imp 中 CE 平均多样性甚至高于 Halton。**RQ2 Imp vs Imp&Exp**：Halton 略升（p=0.23 small）仍差于 Base；CE/GLIS Explore 无变化（p>0.65 negligible）；**GLIS Exploit 34%→17%**（p<0.05 large）；Imp&Exp 中 CE 略优于 GLIS Exploit（p=0.32 small），利用型整体优于探索型（p≤0.006 large）；多样性进一步降低/差距缩小。威胁：简单常数固定策略、仅10次重复；单一 highway cut-out 场景/三采样器；CARLA 随机非确定性未控；未来工作其他场景（紧急制动）/TTC/覆盖度/safety assurance case。
  - **审计/边界**：abs/HTML/PDF 无代码/数据/项目 URL；GitHub 标题检索 **0 匹配**（2026-12-16）；snapshot 仅 4 元数据文件；`test_taming_uncertainty_contract.py` 通过；paper arXiv nonexclusive + PDF ©2025 IEEE personal-use；published ICST 2025 DOI；Scenic/VerifAI/CARLA/RTAMT/GLIS 条款独立；CARLA 版本未说明；SBT/CSI 方法学非 planner/动作/CARLA0.9.16 闭环/S7 fixed-rig6V/B2D/S5 work-zone/LEAD；无本地 GPU/CARLA；**S7/S5 scenario-based testing/关键场景生成 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线；未实测）。
- 未证明：ODSE 代码/权重/数据复现、CARLA0.9.13 VLM-RL 训练/ODSE memory/PPO/SAC 复现、跨town 评测、GPU/时间、S7/S5 迁移；Taming Uncertainty 代码/权重/数据复现、CARLA/Scenic/VerifAI/RTAMT/GLIS 实验复现、敏感性/采样复现、GPU/时间、S7/S5 迁移。**CPU-only；未跑 GPU/CARLA/数据集/权重**（仅元数据/PDF/HTML 事实合约检查）。
- 详见 `ODSE_NOTE.md`、`TAMING_UNCERTAINTY_NOTE.md`、`experiments/ad_models/README.md` 7ii/7ij。

## 3. 关键发现（滚动）

1. **S5 根因已定位到代码层**：官方 ScenarioRunner v0.9.16 的 `ConstructionObstacle` **不写 `CarlaDataProvider.active_scenarios`**；LEAD 的修改版才写 `ActiveScenario`，LEAD expert 只在该队列非空时绕行。只手动摆锥桶或只用官方 ScenarioRunner 不会触发绕行。下一轮直接用 LEAD 修改版 scenario_runner + route XML。
2. **LEAD 是新的 S5 教师首选**：MIT、0.9.16、显式 ConstructionObstacle/ParkedObstacle/two-way overtaking；控制主体用特权 route/actor/scenario，fixed-rig 主要做记录（部分可见性/弱势参与者逻辑需确认）。
3. **CaRL 是第二选择**：真正不同的 RL planner，权重开源；但无 sensor、0.9.15，只能教师。
4. **SimLingo 是低成本候选，但 adapter 不是只 resize**：1B、camera-only、Apache-2.0、3090 可 LoRA；硬编码 FOV110/外参 + 底部裁剪 + dynamic preprocess；输出 20 route + 10 speed wps（2D）+ language；旧“11 speed wps”已由第 49 轮源码校验修正。
5. **ORION 输出最对齐，且相机布局接近 fixed-rig**：6×2 trajectory、Apache-2.0、HF 权重；FP16 约 17GB，3090 可推理；主要改 `lidar2img/lidar2cam` + `bev` + 依赖。
6. **LEAD/TFv6 传感器最匹配但最重**：6V+2L+4R、0.9.16、Bench2Drive DS 95.59；全量训练 4×H100，单 3090 只做推理/小规模微调。
7. **许可证红线**：Bench2Drive 数据官方 GitHub LICENSE 是 CC BY-NC-ND（HF 卡写 Apache-2.0，冲突未解，保守按 CC BY-NC-ND，禁衍生）；Roach CC-BY-NC；CaRL Civil-M；LMDrive 数据 CC BY-NC。
8. **S7 顺序修正**：SafeDriveVLA 先做单帧 smoke（单前视、Apache-2.0、B2D 87.29/68.18，但 1B VLM + world model 延迟未知）；Orion-Lite 次选（0.1B/267ms/8GB，但 license 未声明）；MindDrive 3B/ORION 7B 6V 对照；SimLingo 低成本对照；LEAD/TFv6 强基线。
9. **MindDrive 是 ORION 的“更小更强”替代**：3B DS 80.59 vs ORION 7B 77.74；相机/输出骨架同源，适配工作量相近；但新模型，权重/延迟未实测。**Orion-Lite 进一步把 reasoning 压到 0.1B，DS 80.6/SR55.5、267ms/8GB，成为更轻的 S7 候选（license 未确认）。**
10. **S5 场景语义不能混版本**：LEAD 用 `ActiveScenario` 对象，PDM-Lite 用 carla_garage tuple；官方 v0.9.16 两者都没有。必须按 expert 选择对应的 scenario_runner。
11. **PlanT 不是 S5 教师**：object-level 输入只过滤 `class == 'Car'`，施工锥桶/静态物没有 token；需改 tokenization 并重训才能用于 S5。
12. **PDM-Lite 若走 `active_scenarios` 才需要 carla_garage tuple**：其 `autopilot.py` 直接解包 `(scenario_type, scenario_data)`，ConstructionObstacle/InvadingTurn 取前几个字段；用 LEAD `ActiveScenario` 会格式不匹配。项目内已有 cone sidecar + `shift_route_for_invading_turn()` 路径可绕过 `active_scenarios`。
13. **没有统一 Bench2Drive sensor suite**：LB2 只规定 0–8 RGB / 0–2 LiDAR / 0–4 radar 预算；fixed-rig 的 5 radar 是自定义超预算配置。适配必须按模型的实际 `sensors()` 逐项对齐。
14. **S5 runtime 不是 `ConstructionObstacle`**：现有 S5 runtime route 是 `S5BatchTemporaryLaneShift`，自带锥桶/护栏；它更像 `InvadingTurn`。LEAD/PDM-Lite 都支持 `InvadingTurn` 和 `ConstructionObstacle`，但必须运行时注册场景语义，否则不会绕行。
15. **`obstacle_direction` ≠ `temporary_shift_direction`**：LEAD/PDM-Lite 的 `direction` 表示障碍侧（right → ego 左移）；S5 的 `temporary_shift_direction` 表示 ego 临时车道方向。bridge 必须用实际 barrier/cone 的 route 横向符号计算，不能盲传。
16. **first/last actor 的 extent 会改变 shift 范围**：LEAD/PDM-Lite 用 `bounding_box.extent.x`；S5 bridge 应优先选上游第一个 cone / 下游最后一个 cone，不要直接拿大 barrier。
17. **S5 obstacle side 逐 case 不同**：离线计算 7 条 S5，多数 obstacle=left（ego 右移），S5-0007/0023 为 right（ego 左移）；不能写死 `temporary_shift_direction`。`plan_s5_bridge.py` 可作为预计算工具。
18. **ScenarioRunner route XML 的 ConstructionObstacle 参数格式已确认**：`<distance value=.../>`、`<speed value=.../>`、`<direction value=right|left/>`；trigger 必须在 route 附近。方案 B 模板见 `S5_ROUTE_XML_SCHEMA.md`。
19. **TFv6 本地代码输出确认**：8 waypoints @4Hz（2s）+ 10 route + target speed；默认 steer 用 route、纵向用 target speed。fixed-rig 需 6V 384²/FOV60→64.5、2L→1L、4R→5 选 4；高改造。
20. **PlanT 2.0 仍忽略 static bbox**：`parse_bounding_boxes()` 只保留 car/walker/traffic_light/stop_sign；施工锥桶/护栏不在 object tokens，不能做 S5 教师，除非改 tokenization 并重训。
21. **PCLA `tt` 是 ThinkTwice，不是 Think2Drive**：4V 1600×900 FOV150 + LiDAR，31 帧 queue，输出 4 个 waypoint/action；B2D DS 52.84，低于 MindDrive/SimLingo；不作为 S7 首选/S5 教师。
22. **PCLA HF 权重清单已确认**：`MasoudJTehrani/PCLA` 含 ORION/MindDrive/SimLingo/TFv6/ThinkTwice/CaRL/PlanT 等预训练目录；脚本按 agent 映射到 `pcla_agents/*_pretrained`。本轮未下载。
23. **PCLA ORION/MindDrive 端口已修 0.9.16 两个坑**：`bev` 伪相机改为可选；MindDrive 有 `_gnss_guard` 修正 GNSS latitude 符号翻转。优先用 PCLA 端口，仍需替换 fixed-rig 标定。
24. **PCLA agent key/权重/pack 已对齐**：`minddrive_3b`、`orion_base`、`simlingo_simlingo`、`tfv6_4cameras` 等，config 与 sensor pack 已记录；S7 smoke 直接按 registry 选，不要猜名字。
25. **DriveTransformer 不是当前优先路线**：ICLR 2025，6V+IMU/GPS/SPEED + B2D `bev` 伪相机（`tick()` 无条件读取），30 fix-time + 20 fix-dist 轨迹，B2D DS 63.46 / SR 35.01 / 211.7ms；CARLA 0.9.15、无 PCLA 端口/权重；低于 MindDrive/ORION/SimLingo，且无 S5 场景语义。
26. **PDM-Lite 在 S5 已有绕障实现**：项目内 `pdm_cone_bridge.py` sidecar + `pdm_lite_backend.py` 的 `shift_route_for_invading_turn()` 已经跑通并产生非零 `route_y`；但它**固定右移**，只能覆盖 obstacle=left（ego 右移）；S5-0007/0023（obstacle=right）不能用，需 `ConstructionObstacle` tuple 或自定义左移。若只需 PDM-Lite 的 obstacle=left 数据，优先复用它，不要重复实现 tuple bridge。
27. **LEAD 也原生支持 `InvadingTurn`，但它只能右移**：`expert.py` 的 `_solve_obstacle_scenarios()` 第一分支就是 `InvadingTurn`，memory 用 `first_cone`/`last_cone`/`offset`/`obstacles`；`shift_route_for_invading_turn()` 的横向法向固定指向 ego 右，且用 `abs(offset)`，符号不决定方向。因此只适用于 obstacle=left（ego 右移）；obstacle=right（S5-0007/0023）必须用 `ConstructionObstacle` 的 `shift_route_around_actors(..., obstacle_direction="right")`。该分支不写 `changed_route`。
28. **LEAD `ActiveScenario`/`InvadingTurn` 源码已确认**：`ActiveScenario` 的 `extra_meta` 是场景字段来源；`InvadingTurn` 默认 meta 只有 `id/obstacles`，必须补 `first_cone`/`last_cone`/`offset`。LEAD 自己用 `other_actors[-1]/[0]` 选 cone；S5 bridge 应按 route arc 选 upstream/downstream，不要照抄索引。`get_current_scenario_memory()` 返回 `active_scenarios[0].meta`。
29. **PDM-Lite 也支持 `InvadingTurn` tuple**：`("InvadingTurn", [first_cone, last_cone, offset])`，PDM-Lite `autopilot.py` 直接调用 `shift_route_for_invading_turn()`；仍只适用于 obstacle=left。`ConstructionObstacle` tuple 是 7 元素 `[first_actor,last_actor,direction,changed_route,from,to,path_clear]`，obstacle=right 用它。项目内 cone sidecar 是第三条路径，同样只覆盖 left。
30. **S5 props 类型不匹配 LEAD ConstructionObstacle 的 distance 逻辑**：S5 全部是 `static.prop.trafficcone01` + `static.prop.streetbarrier`；LEAD `distance_to_construction_site` 只统计 `constructioncone` + `trafficwarning`，对 S5 返回 `inf`。因此 `ConstructionObstacle` bridge 能 route shift，但 25–50m 减速/one-way adversarial 逻辑不触发；obstacle=right 正式采集前需 teacher-side patch 或语义 proxy。
31. **S5 语义标签也受同一类型集限制**：`constants.CONSTRUCTION_MESHES` 只有 `constructioncone`/`trafficwarning`，S5 `trafficcone01`/`streetbarrier` 不会进入 `ConeAndTrafficWarning` 语义增强；但 `expert_py123d.py` 的 3D box 映射已包含 S5 类型。结论：3D bbox 有标签、BEV 语义可能缺；teacher fork 需扩展 `CONSTRUCTION_MESHES`。
32. **DriveAdapter 不是当前路线**：ICCV 2023 ThinkTwice 系，CARLA 0.9.10.1/py3.7，4V FOV150 + LiDAR，4 wp + action 双分支；无 PCLA 端口，非 B2D。唯一可借鉴的是不同 FOV 相机标定/去畸变流程；fixed-rig FOV64.5 畸变较小，但 FOV 不一致时仍需确认 lens 参数。
33. **S5 gate actors 都是 cone，但 50m 阈值很紧**：7 条 S5 的 first/last gate 全部是 `static.prop.trafficcone01`；first arc 29.1–49.7m，LEAD/PDM 阈值 50m；S5-0017 margin 0.31m、S5-0003 0.88m。gate 选择正确（无大 barrier extent 问题），但运行时需打印 `first_cone.distance(ego)` 确认触发。
34. **fixed-rig vs ORION/MindDrive 相机差异已量化**：side/rear 相机差 ≤0.14m、yaw ≤1.4°，但 front x −0.493m/FOV −5.44°、back x +0.635m/FOV −20.66°；`lidar2img` 不能只换标定，zero-shot front/back 会掉视野。脚本 `test_fixed_rig_vs_orion_cameras.py` 已通过 6V/1600×900/K-FOV 一致性检查。
35. **fixed-rig `lidar2img` 已可构建**：用 rig JSON 的 `T_actor_from_sensor_carla` + OpenCV 基变换，6 路 3×4 矩阵已生成；光轴/ego 前后点投影自检通过。产物 `fixed_rig_lidar2img.json`；模型若要 4×4 需补底行。未跑模型/CARLA。
36. **ORION/MindDrive 的 fixed-rig 4×4 标定字典已生成**：`orion_fixed_rig_calibration.json` 含 6 相机 `lidar2img`/`lidar2cam`/`cam_intrinsic` 4×4；左上 3×3 = rig K，前后 10m 投影自检通过。可直接替换 agent 的 `self.lidar2img`/`self.lidar2cam`；但 resize/crop/JPEG/`final_dim` 仍需对齐。
37. **ORION/MindDrive 的 320×640 预处理已对齐**：test-time `resize=0.4`、`resize_dims=(640,360)`、`crop=(0,40,640,360)`；`fx'=0.4*fx`、`cx'=320`、`cy'=140`。新增 `orion_fixed_rig_calibration_320x640.json`；front/back 10m 投影落在 640×320 内。注意 agent pipeline 会自己跑该变换，不要重复施加。
38. **S7 必须先做 RGB→BGR**：fixed-rig SDK 输出 RGB；ORION/MindDrive/SimLingo 都按 CARLA BGR 处理。直接喂 RGB 会 R/B 互换；适配层需 `img_rgb[..., ::-1]`。`bev` 只用于 save 调试，不进模型，fixed-rig 可省略。JPEG quality 20 也应复现。
39. **S7 的 GPS/route 契约不匹配**：fixed-rig `ModelInput` 没有 GPS/IMU compass，只有 `route_ego`/`route_world`/`ego_pose`；ORION/MindDrive 需要 `input_data['GPS']`/`IMU`/`SPEED` 并用 GPS 计划求 `lat_ref/lon_ref`。PCLA bridge `set_route()` 也要 WGS84，且其 world plan 是相对第一个 GPS 点的局部米制。S7 正式路径优先走 AutoMoT `route_ego`；standalone PCLA 需合成 GPS 并做静止点验证。
40. **ORION/MindDrive 输出可映射到 AutoMoT**：ORION `ego_fut_preds` 6×2 cumulative + `route_ego` 20×2；MindDrive 额外 `pw_ego_fut_pred` ~21×2 path，可重采样到 20×2 route。两者都已 cumsum，不要重复；CPU-only adapter 测试通过。
41. **ORION/MindDrive 输出间隔确认为 0.5s**：`frame_rate=10` + `sample_interval=5`；PID `*2` 与 AutoMoT `TrajectoryController` 的 0.5s 假设一致。合成 4 m/s 轨迹按 0.5s 估计得到 4.003 m/s。若改 sample_interval/frame_rate 必须重算。
42. **Bench2Drive-Robust 证明 clean DS 不等于鲁棒**：B2D 220 routes 注入 camera burst/occlusion、GPS/speed 噪声、100/200/500ms latency；SimLingo clean 85.94 在 occlusion0.8/latency500ms 下掉到 ~15，TCP GPS15m DS 21.12/SR0.45。IVFC S7 应做类似延迟/传感器噪声测试；协议 CC BY-NC-ND，只借设计不混数据。
43. **部署扰动 CPU-only 工具已落地**：`deployment_perturbations.py` 提供 burst drop/occlusion/GPS+speed noise/FIFO delay/RD，自检通过。S7 可先离线回归，再上 CARLA/GPU 闭环；不改主 agent/SDK。
44. **AutoMoT controller 延迟 smoke 通过**：官方 `TrajectoryController` + 简单 bicycle，20m 圆、4m/s、300 步；0/100/200/500ms FIFO delay 下 max cross-track 1.300/1.314/1.333/1.461m，final ~1.14m。温和场景稳定；仅 controller-level，不代表模型/CARLA 鲁棒性。
45. **DriveMoE/Drive-π0 不是当前路线**：CVPR 2026，PaliGemma-3B + MoE，CARLA 0.9.15/B2D，6V FOV70/110，10×2 trajectory；B2D DS 74.22/SR 48.64，低于 MindDrive/ORION/SimLingo。`bev` 无条件读取、RGB/BGR 同样有坑、License 未确认；只参考 MoE 架构。
46. **S5 bridge plan 字段校验通过**：7 条 S5 route 全部按 obstacle side 分流；first/last 都是 cone、margin>0；LEAD InvadingTurn/ConstructionObstacle 字段与 PDM-Lite 3/7 元素 tuple 均符合源码契约。下一步只剩 CARLA 运行时验证。
47. **LEAD ActiveScenario runtime stub 校验通过**：用 stub CARLA/beartype 直接 import 下载的 `carla_data_provider.py`；InvadingTurn meta 含 first_cone/last_cone/offset/obstacles，ConstructionObstacle 含 first_actor/last_actor/direction/changed_route；队列/clean 行为符合源码。S5 bridge 字段契约已在源码运行层验证。
48. **AutoMoT AsyncPolicy 有 1s 预测年龄红线**：`prediction.ego_pose` 必须是推理时 pose；`prediction.timestamp` 用于 age；`max_prediction_age=1.0s`，超过会 `prediction_stale` 刹车。ORION 7B/SimLingo 若单帧 >1s 会被安全层拒绝；适配层必须绑定 inference-time pose/timestamp，不能写当前 pose。
49. **Fail2Drive 是 paired-route 闭环泛化基准**：IROS 2026，CARLA 0.9.15，MIT；200 routes/100 对、17 类未见场景 + 30 新资产；平均 SR 降 22.8%，禁止在 Fail2Drive 训练。可借鉴 S5 锥桶/护栏布局泛化评测；不是 S5 教师，不能混数据。
50. **Fail2Drive Toolbox 有 S5 相关布局变体**：`PermutedConstructionObstacle`（替换 cones/debris/warning signs）、`CustomObstacle`（任意 props/vehicles）、`ConstructionObstacleOppositeLane/Pedestrian/RightLane`；paired in-distribution 对照自动生成。可借 paired-route 思路做 S5 布局泛化评测；仍是 CARLA 0.9.15，不是 fixed-rig/0.9.16。
51. **S7 横向符号是 `+y = CARLA 右侧`，不是 `left`**：`contracts.py` 的 `[forward, left]` 是误导注释；`world_to_ego`/`TrajectoryController` 实际 +y 右、positive steer 右。按 B2D raw + ORION/MindDrive 代码推断其输出也是左手系 y 右，适配 **不要翻转 y**（上 CARLA 前做单帧符号 smoke）；但它们的 `pid_controller.py` 有 `aim[1] <= 0.02` 非对称阈值，会置零左转，S7 应绕过其 PID，统一用 AutoMoT `TrajectoryController`。
52. **S7 command 映射已修正：`LANEFOLLOW=4`，不是 1**：CARLA `RoadOption` 为 `LEFT=1, RIGHT=2, STRAIGHT=3, LANEFOLLOW=4, CHANGELANELEFT=5, CHANGELANERIGHT=6`；`command2hot()` 取 `command-1` 为 one-hot 索引。旧映射会让 `LANEFOLLOW` 静默变成 LEFT；直接传字符串会 `TypeError`。适配层必须先转 int，见 `S7_COMMAND_MAPPING_CONTRACT.md`。
53. **fixed-rig 14 个传感器外参与官方矩阵一致，但 nested spec 有 identity 陷阱**：`bev._spec_pose + _carla_rotation_matrix` 与 `T_actor_from_sensor_carla` 最大误差 5.2e-16；`geometry.sensor_to_ego` 只认扁平 `x/y/z/roll/pitch/yaw`，把 rig JSON 的 `actor_location_m`/`carla_rotation_deg` 直接传入会静默 identity，`bev.sensor_xyz_to_ego` 同样中招。runtime Reset spec 是扁平的，正常路径没问题；离线脚本必须先 flatten。
54. **safety layer 前雷达有约 2.02m 保守距离偏差**：`_radar_front()` 只做球坐标→传感器 XYZ，未应用 `RADAR_FRONT` 的 `x=+2.0184m`/`yaw=-0.2°`，却把结果当 ego 系；10m 前目标被看成 7.98m。偏差方向保守（更早刹车），不是漏刹车；但影响 TTC/误触发。`radar_to_ego()` 的 BEV 路径正确；雷达-only AEB 需在自定义 wrapper 里应用外参。
55. **CARLA 雷达速度符号是 positive=远离、negative=接近**：官方 release note/Talks 的蓝/红语义如此；SDK `closing = max(0, -raw)` 正确，不要因 Sensors reference 的 "velocity towards the sensor" 措辞翻转。`+azimuth -> +y` 也正确；上一轮 2.02m 距离偏差是外参问题，不是速度符号问题。
56. **SimLingo `pred_speed_wps` 是 10×2，不是 11×2**：`future_speed_waypoints=10`，`pred_route=20×2`；`control_pid` 用 `wp[0]`/`wp[2]`（0.25s×2=0.5s）估计 desired speed。旧 adapter 的 11 点假设需改为 10 点；AutoMoT 6×2 由 route+desired speed 重采样/外推，不能直接截 10 点。
57. **SimLingo 输入只吃单个 `target_point`，20×2 route 是输出**：`DrivingInput` 无 `route`/`command` 字段；默认 `eval_route_as='target_point'`，prompt 用两个 `<TARGET_POINT>`（near/far）；`result['command']` one-hot 被计算但不进入模型。S7 adapter 应喂 AutoMoT `target_point`/`next_target_point` + speed + camera，不要塞 20×2 route；target point 模式不需要 command。
58. **SimLingo 模型前向实际只读 `camera_images` + prompt**：AST 扫描 `simlingo_training/models` 得到 `['camera_images','prompt','prompt_inference']`；`target_point`/`vehicle_speed`/`camera_intrinsics`/`camera_extrinsics`/`image_sizes` 都未被模型读取。目标点和速度必须写进 prompt 文本/占位符。另：agent 的 intrinsics 用 448×448（fx≈156.8），训练用原始 1024（fx≈358.5），当前不影响规划但投影/未来版本会中招。
59. **S7 6 相机接口缺口**：`Observation.cameras` 有 6 路，但 `ModelInput` 只有 `rgb_sequence`（前视历史）+ `bev_rgb`（前视），`AsyncPolicy` 只传 `ModelInput` 给 backend，`remote_backend` 也只发前视。ORION/MindDrive 缺 5 路一等公民相机载荷；需新增 `ModelInput.cameras` + 协议扩展，或隔离的 `rgb_sequence`+task workaround。
60. **S7 6 相机传输体积：JPEG20 才可行**：1600×900 样本、6 路合计，`task` 嵌套 list 约 **99 MB/帧**、PNG 约 **7.3 MB/帧**、JPEG20 约 **0.34 MB/帧**。`_json_safe` 对 ndarray 用 `tolist()`，无压缩/base64；不要用 task 传图像。正式方案用专用 `cameras` 字段 + JPEG20/二进制，并避免 ORION/MindDrive pipeline 的二次 JPEG20。
61. **Orion-Lite 是新的 S7 轻量候选**：CVPRW 2026，0.1B 视觉-only，ORION encoder/QT-Former/VAE + 6 层 decoder；B2D DS 80.6/SR 55.5、267ms、8GB 推理显存，比 ORION 7B 更快且分数更高。6 相机/JPEG20/`bev`/PID/command 与 ORION 同源；fixed-rig 需换标定、optional-bev patch、绕过其 PID。**License 未确认**（无 root LICENSE；setup.py Apache classifier；Xiaomi header），澄清前不能作为提交资产；不是 S5 教师。
62. **Orion-Lite 标定形状兼容，但 license 未声明**：6 相机 `lidar2img`/`lidar2cam` 都是 4×4，与 `orion_fixed_rig_calibration.json` 的 key/形状一致，`cam_intrinsic` 仍 4×4；fixed-rig 可直接替换。GitHub API `license: null`、`/license` 404，setup.py 的 Apache classifier 不等于 LICENSE；未澄清前只做本地研究，不进提交镜像。
63. **SafeDriveVLA 是 S7 新首选**：CoRL 2026，单前视 1024×512 FOV110，InternVL3-1B + V-JEPA2 world model，B2D DS 87.29/SR 68.18（CMD）、88.16/68.64（WP），Apache-2.0。单前视绕过 S7 6V 接口缺口；但输出是 20 path + 10@4Hz 轨迹（0.25–2.5s），AutoMoT 6×2@0.5s 需重采样/外推；1B VLM + world model + 128-token 生成的延迟/显存必须实测。不是 S5 教师。
64. **SafeDriveVLA 输出只有 5 个 0.5s 采样**：10@4Hz 覆盖 0.25–2.5s，index 1/3/5/7/9 是 0.5/1.0/1.5/2.0/2.5s；3.0s 需要外推。6×2 应由 20 path + desired speed 按弧长采样，并对短 path 做末端方向外推；直接截 10 点或 clamp 会得到重复点。
65. **SafeDriveVLA 模型输入不依赖相机标定**：`tick()` 只把 1 张图 + prompt 喂给 InternVL3 processor；`lidar2img/lidar2cam/camera_intrinsics/camera_extrinsics` 都不在模型输入里，`get_camera_intrinsics()` 只用于 `_save_image()` 可视化。fixed-rig 不需要替换标定矩阵；主要风险是 FOV110 vs fixed-rig 64.56 的视觉分布差异。
66. **本地 Bench2Drive comfort 指标有三处实现问题**：`time_interval=0.1` vs 20Hz 日志（jerk 低估 ~2×）；`_z_yaw_acc` 没有 `deriv=1`（实际是 yaw rate）；`_phase_unwrap` 作用在 angular_velocity 上（不是 heading）。论文 `Comfortably Stuck` 还指出 comfort 奖励静止（r=0.97）、controller 可能覆盖模型 steering、target point 分布不一致。S7/S5 不要直接用本地 B2D smoothness/comfort 排序。
67. **AutoVLA 不是 S7 首选**：NeurIPS 2025，Qwen2.5-VL-3B + action codebook/CoT/RFT；B2D 78.84/57.73，低于 SafeDriveVLA/Orion-Lite/MindDrive。**UCLA Academic Software License**（仅学术/非营利、禁止转让/再分发），且当前仓库快照无 CARLA/team_code/B2D eval 代码。只作 action tokenization/CoT/RFT 参考，不能进提交镜像。
68. **SafeDriveVLA target point 不是 AutoMoT 的 10/20m**：`RoutePlanner(7.5,50)` 弹点后取 `route[1]`/`route[2]` 相邻剩余路线点（合成 1m/2m 路线约 8/9m、8/10m）。AutoMoT 默认 near=10m/far=20m；不能只按字段名映射，否则 prompt 分布与训练不一致。S7 adapter 要复现 SafeDriveVLA planner 或显式对齐距离。
69. **SafeDriveVLA 附带 CARLA-F/B2D-C/B2D-Adv 评测**：CARLA-F 210 routes（命令跟随 NCR+speed error）、B2D-C 150 routes（语言-场景冲突）、B2D-Adv 15 routes（对抗指令）。CARLA-F 暴露 SimLingo lane-change NCR=0、SafeDriveVLA lane-change 63.6/72.4；B2D-C/Adv SafeDriveVLA 85.9/67.3、83.9。`bench2drive_metrics.py` 复用 buggy comfort 脚本，comfort 数字不可信；数据 CC BY-NC-ND，只做 held-out 评测。
70. **UniDriveVLA 不是 S7 首选**：Qwen3-VL-2B + MoT 三专家（understanding/perception/planning），B2D DS 78.37/SR 51.82/Efficiency 198.86/Comfort 11.78，低于 SafeDriveVLA/Orion-Lite/MindDrive。6V 1600×900 + `bev` + 硬编码 `lidar2img/lidar2cam`，`target_point removed`、PID 用轨迹端点；Apache-2.0。可参考 MoT/稀疏感知/三阶段训练。
71. **open-loop L2 不能预测 B2D DS**：arXiv 2605.00066 显示传统 L2 与 B2D DS 无稳定相关性；NAVSIM PDMS 较强但仍有 ranking inversion；EP 最强（ρ≈0.83），NC 较弱（ρ≈0.45）。S7 不能用 nuScenes L2 选模型；open-loop 只做预筛，最终必须 CARLA/B2D/CARLA-F 闭环。
72. **Bench2Drive-VL 是 VLM4AD 闭环评测环境，不是部署后端**：CARLA 0.9.15 + web/base64 解耦（CARLA Python 3.7/3.8，VLM 3.9+），支持 6V/BEV、graph CoT、DriveCommenter。License **CC BY-NC-ND 4.0**：只能评测/研究，禁止衍生/商用/混训练/再分发。可参考其解耦协议，但不能作为提交资产/S5 教师。
73. **SafeDriveVLA padding bug：缺失 action token 被补成前进**：action codebook 的 zero action 是 **index 1089**，但 `agent_safedrive.py` 用 index 0 补齐；`codebook[0]` 是 ~2m/step 前进动作，10 个缺失生成约 **20.04m** 前向轨迹、速度目标约 **8.02m/s**，不是停车。`rollout_xy()` 非法 index 也映射到 0。S7 adapter 必须用 1089 补齐，或缺失/异常时停止/后备；不要直接用其默认 rollout。
74. **SafeDriveVLA 全量 checkpoint 依赖三份资产，且 world model 强制 FP32**：全量 `safedrive_vla` 需要 InternVL3-1B-HF（固定 revision）+ V-JEPA2 ViT-L + predictor；`baseline_mode`/`baseline` 可降级。训练配置 predictor 在 `work_dirs/...`，发布文档在 `ckpts/safedrive-vla/...`，必须核对 released `config.yaml`；`predictor_ckpt=None` 会静默使用随机 predictor。VLM bf16，但 world model 始终 FP32，不能按 bf16 估显存。
75. **CaRL 训练栈不能直接换 CARLA 0.9.16**：训练 `env_agent.py` 依赖只有 CaRL 自定义 leaderboard 才有的 `NextRoute`、3 参数 `setup()` 和 `--gym_port`；官方 0.9.16 都没有。eval `eval_agent.py` 用 MAP track、无传感器，`get_hero_actor/get_map/get_all_actors` 在 0.9.16 存在，但官方 evaluator 只传 `setup(path)`，`route_index=None` 会使 debug/录像路径拼接失败。S5 教师采集优先隔离 0.9.15 栈，不做全量 port。
76. **SparseDriveV2 是 6V 接口完成后的 S7 强候选**：B2D DS 89.15/SR 70.00，ResNet-50，代码/权重已公开；6 相机 1600×900×0.44=704×396、FOV70/110 + `bev` 512×512 + LiDAR transform；输出 `lat_reg_final` 15×2 + `lon_reg_final` 6，可重采样到 6×2 @0.5s。仍需 fixed-rig 标定/6V 接口；`bench2drive` MIT vs `main` Apache-2.0 license 不一致。
77. **LinkVLA 是 paper-only watchlist**：B2D DS 91.01/SR 74.55，单前视 InternVL2-1B，C2F 48ms（不含 CoT），理论上很适合 S7；但截至 2026-12-12 未找到官方代码/权重，license 未知，不能替代 SafeDriveVLA 做 smoke。
78. **Bench2Drive 0.0.4 的 220 val 不是旧 220 routes**：两者各 220 条，但 route id 只有 **2/220** 重叠（`4183`、`26990`）；旧集 44 场景×5、Town12/13=104/47，新集 42 场景、1–12 条、Town12/13=130/41。旧表 SafeDriveVLA 87.29/SparseDriveV2 89.15/LinkVLA 91.01 与 0.0.4 表 SimLingo 86.55/LEAD 95.59 **不能直接横比**；S7 必须固定 route XML，同集重跑。
79. **SimLingo `pred_speed_wps` 本身就是 0.25s 轨迹，不是纯速度**：10×2 覆盖 2.5s；取 `[1,3,5,7,9]` 得 0.5–2.5s，再外推 3.0s 即 6×2。`pred_route` 是 20×2 转向参考，不能直接截成 6×2；`control_pid` 用 speed wps[0]/[2] 估 desired speed。横向符号保持 raw y，上 CARLA 前做 sign smoke。
80. **SparseDriveV2 与 fixed-rig 相机名匹配但 FOV/K 不匹配**：6/6 名称可重排；fixed-rig 前/侧 FOV≈64.3–65.0 vs SDV2 70，后视≈89.3 vs 110；fx 前/侧≈1256–1273 vs 1142.5，后视≈809 vs 560.2（差约 44%）。`bev` 仅可视化（第 88 轮修正），不需要合成；`lidar2ego/lidar2cam` 仍要替换。不是 6V drop-in。
81. **SafeDriveVLA/SimLingo 的 110° 前视比 fixed-rig 宽 2.26×**：fixed-rig 前/侧 FOV 64.31–64.96°、后视 89.34°；20m 处 110° 覆盖 57.13m vs fixed 25.27m（2.26×），70° 覆盖 28.01m（1.11×），后视 110° vs 89.34° 为 1.44×。resize/crop 不能加宽 FOV；“单前视绕过 6V 缺口”仍有一个很大的前视分布差；SparseDriveV2/ORION 的 front/side 70° 更接近 fixed-rig。
82. **SparseDriveV2 的 `bev` 不能复用 SDK BEV（第 88 轮修正：仅可视化）**：它请求 512×512 RGB FOV50 俯视相机；fixed-rig 没有；SDK `ivfc_bev` 是 (6,256,256) float32 occupancy/depth/valid，`bev.py` 是 256×256 1ch LiDAR histogram。**但模型/数据集/配置 0 引用 `bev_img`；关闭 `bevcam_pred` + agent guard 即可，不需要新增渲染器或改模型。**
83. **SparseDriveV2 `lat_reg_final` 是 [lateral, forward]，不是 [forward, lateral]**：`get_future_waypoints(mode="ego")` 生成 `[-right, forward]`；`control_pid` 的 `angle=90-atan2(aim[1],aim[0])` 也证明 `aim[0]=lateral, aim[1]=forward`。AutoMoT 需要 `[forward, lateral]=[lat[:,1], -lat[:,0]]`；直接使用 raw 15×2 会旋转 90°。左/右符号仍需单帧 CARLA smoke。
84. **SparseDriveV2 `lon_reg_final` 是 m/s，不是位移**：`get_vel_seq()` 用 `vel = dist / (end-start)`，`end-start=0.5s`；6 个值积分时乘 0.5s。`control_pid` 也把它直接当 m/s 目标。不要当累计距离；5m/s×6 → 15m，不是 30m。
85. **SimLingo 输入形状兼容，FOV 不兼容**：fixed 1600×900 裁 30%→1600×630，training 1024×512→1024×359，两者都选 (2,1) dynamic tile → 2 张 896×448（`use_global_img=False` 无 thumbnail）。形状可适配，但 fixed-rig FOV 64.56° vs SimLingo 110° 不能靠 resize/crop 解决；SimLingo 仍只是 baseline。
86. **LEAD/TFv6 不是 S7 drop-in**：它期望 **2 LiDAR**（同一位置，yaw -90/-270）+ **4 radar**（x=±2.6, z=0.60, yaw -45/45/135/225）；fixed-rig 是 **1 LiDAR**（LIDAR_TOP x≈-0.45, z≈1.81, yaw≈-0.12）+ **5 radar**（x≈2.018/1.028/-1.956，位置/yaw 不同）。S7 需复制/拆分 LiDAR + radar 重排 + 微调；S5 教师不受影响。
87. **SparseDriveV2 `lidar2ego` 硬编码与 fixed-rig 差 90°**：硬编码平移 `(-0.39,0,1.84)`、yaw -90°；fixed-rig LIDAR_TOP 是 `(-0.4499,0,1.8068)`、yaw -0.12°；dx≈0.060m、dz≈0.033m、dyaw≈89.9°。必须用 `T_actor_from_sensor_carla`，否则 ego2global/route 方向错 90°，并与 `fixed_rig_lidar2img.json` 不一致。
88. **Bench2Drive-Speed 是速度可控性评测，不是训练数据源**：2,100 scenarios，target speed（km/h）+ overtake/follow；`get_planned_speed()`/`set_overtake()`；route speed_config 的 start/end 是归一化路线比例，默认 30km/h。License **CC-BY-NC-ND**，只能评测/研究。S7 `ModelInput` 只有当前 speed（m/s），没有 target_speed/overtake，接入需扩展接口。
89. **BLUE 是强单前视 watchlist，但代码/权重未发布**：SimLingo 系 VLA + 0.11M MLP gate，按帧决定是否生成语言；B2D DS 90.58/SR 76.18（leaderboard），Longest6 v2 DS 36，2.54× 加速。项目页写 code/checkpoint/data/logs “will be fully released”，截至 2026-12-12 未发布；不能替代 SafeDriveVLA smoke。FOV 很可能仍是 110°，fixed-rig 64.56° 风险仍在。
90. **LEAD/TFv6 全量训练不适合 3090**：CARLA 配置 batch 64、31 epochs、bf16、compile、channel_last；4×H100 80GB=320GB，3090 24GB 的 memory-only batch proxy≈4.8；31×8,930=276,830 route-epochs。3090 只适合推理/小规模子集微调；LEAD 仍优先 S5 教师。
91. **Bench2Drive Dev10 全部属于旧 220**：10 条 route 在旧 `bench2drive220.xml` 中 10/10，在 0.0.4 val 中 0/10。Dev10 只能做旧 220 快速 ablation；若 S7 固定 0.0.4，必须另选 10 条子集或跑完整 220。
92. **SparseDriveV2 的 `bev` 在 ModelInput/remote 里没有字段（第 88 轮修正：不需要字段）**：`bev_rgb` 是前视 RGB [384,1024,3]，`lidar_bev` 是 (1,256,256)，`ivfc_bev_grid` 是 (6,256,256) occupancy；没有 512×512 RGB top-down 字段。但 `bev` 仅 `BEVCamRender` 可视化，模型不消费；关闭 `bevcam_pred` + agent guard 即可，**不需要新增 `bev_image` 字段 + remote 协议**。
93. **GraphPilot 是训练时场景图增强，不是推理后端**：WACV 2027，Apache-2.0；训练注入 CARLA scene graph（SG10），测试用未修改 SimLingo agent，零测试时开销；B2D DS 87.4→88.9 / SR 0.72→0.73。需要 SimLingo fine-tune + CARLA scene graph，**无预训练 SG10 checkpoint**；FOV 仍 110°。
94. **SparseDriveV2 fixed-rig 标定包已生成**：`sparsedrivev2_fixed_rig_calib.json` 含 6 相机 `cam_intrinsic` 3×3 / `lidar2cam` 4×4 / `lidar2img` 3×4 + `lidar2ego`；`K4@lidar2cam==lidar2img` 误差 0，`lidar2ego` 与 rig 一致。**不含 512×512 RGB bev**；FOV/6V/换轴仍需处理。
95. **S5 construction 类型代理可用**：把 `trafficcone01` 计入 cone、`streetbarrier` 计入 warning 后，35m 触发 25–50m 减速（speed_limit 50→10）；只有 cone/warning 或 20/60m 不触发。teacher fork 只需改 `distance_to_construction_site` 类型集合，不要改 prop 名/123D 标签；仍需 CARLA 运行时验证。
96. **SparseDriveV2 的 512×512 `bev` 只是可视化**：完整源码只有 agent 写入 + `BEVCamRender` 读取两处；模型/数据集/配置 0 引用。关闭 `bevcam_pred` 并给 agent 加 `use_bev_cam` guard 后，**不需要 `ModelInput.bev_image`、不需要 512×512 相机、不需要改模型**。剩余适配：6V 接口、FOV/K、`lidar2ego`、输出换轴/速度/6×2、license。
97. **SparseDriveV2 no-BEV patch 已通过 CPU/AST 校验**：`use_bev_cam=False` 时 `sensors()` 不请求 `bev`，`tick()` 不读 `input_data['bev']`，`run_step()` 不写四个 `bev*` key；patch 干净应用，行数 +8，其余逻辑不变。fixed-rig 不再需要 512×512 FOV50 相机；运行时 CARLA smoke 仍待做。
98. **SpaceDrive 的 B2D 78.02 是论文数字，公开仓库没有 B2D agent**：CVPR 2026、MIT、7B VLM；公开代码只有 nuScenes 开环训练/评测（`projects/mmdet3d_plugin/datasets/nuscenes_dataset.py`、`scripts/evaluation/eval_planning*.py`），tree 无 `leaderboard/team_code/bench2drive/carla`。不能直接跑 IVFC/S7，只进 watchlist。
99. **BEVDriver 是旧 CARLA 的 LangAuto 模型，不是 B2D/fixed-rig 候选**：IROS 2025、Apache-2.0、CARLA 0.9.10.1、Llama-7B；4 相机 FOV100（front 1200×900，side/rear 400×300）+ 1 LiDAR，无 radar。fixed-rig 是 6V 1600×900 FOV64.3–65.0；4V→6V、FOV100→64.5、0.9.10.1→0.9.16 多重差异，只参考 BEV+LLM 思路。
100. **SparseDriveV2 的 `lat_reg_final` 是 1m 空间路径，不是 15 个时间点**：配置 `lat_fut_ts=15` + `interval=1` + `path_1m_pts_15`；`lon_reg_final` 是 6 个 0.5s 速度。正确 6×2 转换 = 换轴/符号 → 前置原点 → `cumsum(v*0.5)` → 路径插值（超出 15m 线性外插）。直接 15→6 降采样是错的。参考实现 `sparsedrivev2_output_adapter.py` 已通过 CPU 校验。
101. **MemoryDrivoR 有 B2D agent/权重，但只是审计基线**：NeurIPS 2026、AGPL-3.0；B2D **DS 34.7 / SR 9.5**（base DrivoR* 61.0/30.5）；4 相机 FOV70/110、无 LiDAR/radar/map；checkpoint 310MB + memory bank 22.2GB。用历史记忆而非当前场景，论文目的是审计 benchmark；AGPL + 低分 + 大记忆库，不做 S7/S5。
102. **S7 6V 相机包原型已通过 CPU 校验**：`Observation.cameras` 已存在，但 `ModelInput`/remote 没有 6V 字段；二进制容器（magic + header + meta JSON + 长度前缀 JPEG20）可打包 6 路相机 + K 3×3 + lidar2img 3×4，无 base64。随机噪声 6 路 1.68MB、metadata 2448B；真实图像通常更小。采集侧不需改，缺口只在 `ModelInput.cameras` + remote 协议。
103. **AlignDrive 是新的 S7 强候选**：NeurIPS 2026、MIT；B2D **DS 89.07/SR 73.18**；6V 1600×900 FOV70/110 + LiDAR pose；输出 **15×2 @2m/5Hz**，控制前 6 个，**不是 6×2 @0.5s**。fixed-rig 6V 名字匹配但 FOV/K/位置不同；checkpoint/VRAM/延迟未实测。需要输出 adapter + 6V 接口 + FOV/K/`lidar2ego`。
104. **AlignDrive 输出是 5Hz 时间序列，不是 2m 空间路径**：`waypoints_timestep=0.2s`，15 点=3s，closed-loop 下差分后 `np.cumsum` 成绝对位置。转 6×2 @0.5s 只需换轴/符号 + 时间插值，**不需要** SparseDriveV2 的速度积分；参考实现 `aligndrive_output_adapter.py` 已通过 CPU 校验。
105. **AlignDrive 需要独立环境**：Python3.8 + torch **1.13.0+cu116** + torchvision **0.14.0+cu116** + mmcv-full1.7.1 + mmdet2.28.2 + flash-attn **2.3.2**（cu116/torch1.13/abiFALSE）+ CUDA11.6 + CARLA0.9.15。SparseDriveV2 是 torch2.0.1+cu118/torchvision0.15.2；不能 co-install，必须独立 conda env，并重新编译 CUDA ops/FlashAttention。
106. **HiP-AD 是 AlignDrive 的 Apache-2.0 备用候选**：ICCV 2025、Apache-2.0；B2D **DS 86.77/SR 69.09**；6V 1600×900 FOV70/110，**无 LiDAR/radar 传感器**；输出 `plan_speed_5hz` **6×2 @5Hz（1.2s）** + `plan_spat_2m`，不是 6×2 @0.5s；checkpoint 是 GitHub release 直链。环境 torch1.13+cu117/flash-attn2.7，与 AlignDrive/SparseDriveV2 都不同。
107. **HiP-AD 输出只有 1.2s，后 1.8s 需外推**：`plan_speed_5hz` 是 6×2 绝对位置 @5Hz；转 6×2 @0.5s 时前 1.2s 插值、后 1.8s 用最后一段常速度外推。参考实现 `hipad_output_adapter.py` 已通过 CPU 校验；它是备用方案，不能替代 AlignDrive 的真实 3s 输出。
108. **S7 三个 6V 模型需要三套环境**：共同 Python3.8/CARLA0.9.15/mmcv1.7.1/mmdet2.28.2/numpy1.23.5；SparseDriveV2=torch2.0.1+cu118，AlignDrive=torch1.13+cu116+flash-attn2.3.2，HiP-AD=torch1.13+cu117+flash-attn2.7。不能共用 conda env；必须各自编译 CUDA ops，镜像体积/构建时间会增加。
109. **Hydra-NeXt 是 CC BY-NC-ND 4.0，不能进提交镜像**：ICCV 2025、B2D DS 73.9/SR 50.0；6V 1600×900 FOV70/110，无 LiDAR/radar；输出 6×2 `ego_fut_pred` + 15×2 `ctrl_waypoints` + 控制类/DP。分数低于 6V 第一梯队，license 非商业/禁衍生；只做 benchmark/reference。
110. **LEAD S5 construction patch 已通过 CPU/AST/行为校验**：`trafficcone01/02` 计入 cone、`streetbarrier` 计入 warning；S5 cone+barrier 30/40m → 35m，原生类型仍 35m，只有一类 → `inf`，`InvadingTurn` → `inf`。patch +7 行，干净应用；只改 teacher fork，不改主 agent/SDK/route XML/123D。仍需 CARLA 打印距离/target speed 确认 25–50m 触发。
111. **LEAD S5 城市限速下目标速度是 6.75，不是 10.0**：`speed_limit` 是 m/s；>25 m/s 才走 25–50m→10.0，>20 m/s 走 25–45m→7.5，城市 30/50 km/h（8.33/13.89 m/s）走 else 25–40m→6.75。S5-0017 初始 49.7m 在 50 km/h 下不在窗口，接近到 <40m 才触发；运行时必须打印 speed_limit/distance/target speed。
112. **LEAD S5 CONSTRUCTION_MESHES patch 已通过 CPU/AST 校验**：`CONSTRUCTION_MESHES` 从 2 类扩到 5 类（原生 + `trafficcone01/02` + `streetbarrier`），+6 行；`EMERGENCY_MESHES`/`BIKER_MESHES` 不变；`expert_data.py` 仍消费该集合。S5 props 可进入 `ConeAndTrafficWarning` 语义增强；与 distance patch 独立，仍需 CARLA 可视化确认。
113. **DriveSuprim 的 B2D 83.02/60.00 是 paper-only**：AAAI 2026、Apache-2.0；NAVSIM v1 PDMS 93.5/v2 EPDMS 87.1；论文报告 B2D DS 83.02/SR 60.00，但官方仓库只有 NAVSIM 代码/权重，无 `bench2drive/`、`team_code/`、`carla/`、无 B2D checkpoint。不能复现 B2D；只进 watchlist，可借鉴 coarse-to-fine 轨迹选择。
114. **S5 teacher 三块 patch 可共存**：distance patch + CONSTRUCTION_MESHES patch 同时应用无冲突；S5 cone+barrier 30/40m → 35m，只有一类 → `inf`；`CONSTRUCTION_MESHES` 5 类；目标速度 50 km/h+35m → 6.75，30 m/s → 10.0，22 m/s → 7.5。三块逻辑兼容，可一起做 CARLA 运行时验证。
115. **S7 6V ModelInput wrapper 已通过 CPU 校验**：`ModelInputWithCameras` 保留原 `ModelInput` 字段，附加 6 路 `CameraInput`（K 3×3/lidar2img 3×4/BGR 图）；`add_cameras_to_payload` 只追加 `cameras` 二进制 blob（`ivfc_cam1`），不覆盖原 key。fixed-rig 6 路 JPEG20 blob 1.68MB；不改 SDK。正式方案仍需 `ModelInput.cameras` + remote 字段。
116. **ReCogDrive 的 B2D 71.36/45.45 是 paper-only**：ICLR 2026、Apache-2.0；2B/8B VLM + diffusion planner + DiffGRPO；NAVSIM RL PDMS 90.8/90.4；论文报告 B2D DS 71.36/SR 45.45，但 README 明确 B2D training/closed-loop pipeline **unreleased**，tree 只有 NAVSIM，无 B2D/CARLA agent/checkpoint。不可复现；只进 watchlist。
117. **S7 6V 数据管线 CPU 烟雾通过**：SDK `ModelInput` → 6 相机 wrapper（K 3×3/lidar2img 3×4/BGR 900×1600）→ mock 6V backend 返回 6×2 @0.5s + 20×2 route → 官方 `TrajectoryController` 输出 finite/in-bounds。证明 6V 数据管线无类型/形状 blocker；不代表模型精度/CARLA 闭环。
118. **`cameras` 可作为 `ModelInput` 子类字段而不改 SDK**：`ModelInputCameras(ModelInput)` 保持 `isinstance`、旧字段复制、`dataclasses.replace`、`cameras=None` 默认行为；6 路 K/lidar2img/BGR 通过 CPU 校验。6V backend 可用 `ModelInput` 签名接收相机；remote 仍需 `cameras` blob/正式字段。解码后 6×900×1600×3 B = 25.92 MB/帧（算术值，未实测峰值）。
119. **S7 remote 6V 有三个协议缺口，raw bytes 过不了 `json.dumps`**：官方 `encode_model_input` 只读固定字段，`ModelInputCameras.cameras` 被丢弃；`add_cameras_to_payload` 的原始 bytes blob 让 `json.dumps` 抛 `TypeError`；服务端 `decode_model_input` 静默忽略 `cameras`。base64 envelope（`ivfc_cam1` + `encoding=base64`）已 CPU 往返：6 路 JPEG20 原始 1684.2 KiB → base64 2245.6 KiB → body 2246.5 KiB（128 MiB 的 1.71%），顺序/K/lidar2img/JPEG 一致。需客户端显式编码 + 服务端显式解码。
120. **SparseDriveV2 fixed-rig 标定不能“直接替换”**：agent `__init__` 已把 K 乘 `resize_scale=0.44`（1600×900→704×396→裁 12px→704×384），constructor 后再赋 native K 会差 1/0.44（前视 u 491→1117）；B2D `lidar2ego`/`lidar2cam` 使用 B2D LiDAR 轴系（x=left, y=forward），CARLA 变换需右乘 `C=[[0,1,0,0],[-1,0,0,0],[0,0,1,0],[0,0,0,1]]`（B2D hardcoded == CARLA pose @ C，diff 0；缺 C 时前视 u 65→1571）；agent 的 `self.lidar2cam` 是标准形式的转置。正确 patch：native K + `lidar2cam_carla @ C` 转置 + `lidar2ego_carla @ C`，在 constructor 前替换；或 constructor 后手动乘 0.44/重算 lidar2img。相机 x 轴左右符号仍需单帧图像 smoke。
121. **AlignDrive 的预处理与 SparseDriveV2 不同，不能共用 704×384 管线**：AlignDrive `resize_scale=1`（渲染 1600×900，agent K 不缩放），pipeline `resize=0.4`→640×360，再裁 8px→**640×352**；K native×0.4（cx=320,cy=180）→cy=172。若复用 SparseDriveV2 的 0.44 预缩放，会 double-scale 成 0.176，前视 u 446.6→196.5。B2D LiDAR 轴系仍相同（`@ C` + `.T`）。6V 相机包只应携带 raw image + native K/lidar2cam/lidar2ego，resize/crop 按模型 backend 分派。
122. **HiP-AD 输入契约：4×4 `LIDAR2IMG` + 标准 `lidar2cam`，640×352**：`LIDAR2IMG == CAM2IMG @ LIDAR2CAM`（不转置），与 SparseDriveV2/AlignDrive 的 `.T` 相反；pipeline 0.4→640×360→裁 8→640×352；无 LiDAR 传感器但 `LIDAR2EGO` 仍用 B2D C。当前 K+3×4 `lidar2img` 可反解 `lidar2cam`（<1e-9），不需要新增字段；但 6V backend 必须按模型分派 K 缩放、裁剪和 `lidar2cam` 转置约定。
123. **S7 6V 相机顺序不能按位置 zip**：SparseDriveV2/AlignDrive `CAMERAS` = FRONT, FRONT_RIGHT, FRONT_LEFT...；HiP-AD `CAMERA` = FRONT, FRONT_LEFT, FRONT_RIGHT...，fixed-rig→HiP-AD index map `[0,2,1,3,4,5]`；按位置 zip 会交换前左/前右。新增 `s7_6v_model_preprocess.py` 按 name 解析，并同时应用模型特定 K 缩放（SparseDriveV2 0.44→704×384；AlignDrive/HiP-AD 0.4→640×352）、`lidar2cam` 转置（前两者转置，HiP-AD 标准）和 `lidar2img` 维度（3×4 vs 4×4）。`CameraInput.name` 已够用，不改 SDK。
124. **S7 6V checkpoint 盘点（未下载）**：SparseDriveV2 stage2 887,103,732 B（846.0 MiB，sha256 `f15c889b...f7b130`）；HiP-AD 1,173,535,966 B（1119.2 MiB，sha256 `7711b693...613956`）；AlignDrive Google Drive size/哈希当前取不到。加载策略：SparseDriveV2 `strict=True`；AlignDrive inference config `strict=True` 但 agent fallback `False`；HiP-AD 先 `wrap_fp16_model` 再默认 non-strict。权重文件 <24GB，但 3090 VRAM/延迟仍未实测。
125. **GeRo 是 paper-only watchlist，延迟不适合 S7**：NeurIPS 2026、CC BY-NC-ND 4.0、arXiv 2601.11475；GeRo (ORION) B2D **81.9/60.1**，inference rollout **85.7/63.9**，但 **0.306→0.940 s/frame**（3.1×，约 1.06Hz），远低于 10Hz 的 0.1s/frame；分数低于 SparseDriveV2/AlignDrive/HiP-AD；无公开代码/权重；‡ 87.2/68.8 定义待确认。
126. **6V cameras HTTP loopback 已跑通（三模型）**：客户端官方 `encode_model_input` + base64 `cameras` envelope；服务端官方 `decode_model_input` + `decode_cameras_json` + 按 name 重排 + 模型预处理；mock backend 返回 6×2/20×2 再经官方 `encode_prediction`。请求 **2246.5 KiB**；SparseDriveV2 704×384/3×4/转置，AlignDrive 640×352/3×4/转置，HiP-AD order `[0,2,1,3,4,5]`/640×352/4×4/标准。正式 service 仍未改；无真实模型/CARLA。
127. **S7 相机 x 轴符号已澄清：不翻图，B2D ego 用 y=left**：同一物理右点（10m 前、2m 右）在 fixed-rig u=**1070.5**、B2D（y=left）u=**1048.4**，均 > 中心 800；把 CARLA y=+2 直接塞 B2D 才 u=**551.6**（像左侧）。所以不要水平翻图，只转换 target/route/command/未来轨迹的 y 符号；前视几何已验，侧/后视与真实图像 smoke 仍待做。
128. **DeLL 是 1V+LiDAR 的强效率参考，不是 S7 drop-in**：ECCV 2026、MIT；B2D full-data **86.86/68.63**（multi-ability 68.90），lifelong 74.69/50.73；论文推理 **1.69GB / 26.29ms**；但传感器是 **1 路 1024×512 FOV110 + LiDAR**（`(0,0,2.5)`、yaw -90），fixed-rig 是 **6V 1600×900 FOV64–89 + LiDAR**（`(-0.45,0,1.81)`、yaw≈0），FOV/相机数/位姿都不同；无最终 B2D checkpoint，只有 backbone + 训练脚本（4×L40 约 64h）。只进 watchlist/效率参考。
129. **S7 6V 原生输出→adapter→官方 controller 已跑通**：SparseDriveV2（15×2 1m path + 6 speeds）、AlignDrive 15×2@5Hz、HiP-AD 6×2@5Hz 经各自 adapter 变 6×2@0.5s；官方 controller 输出 throttle/brake/steer finite/in-bounds；右弯 steer=-0.027、throttle=0.100、brake=0；SparseDriveV2 零速度 → throttle=0、brake=1.0。无 shape/NaN/停车逻辑 blocker；真实模型/CARLA 未跑。
130. **S7 相机 x 轴符号全 6 路已验**：相机系 ±2m 横向、20m 前向的点，在 fixed-rig 与 B2D（ego y=left）都投到 cx 右/左；B2D 右点 u≈856–914、左点 686–744；fixed 右点 876–935、左点 639–719。6 路全部一致，**不翻图**，只转换 ego-y 符号；真实图像/检测器左右偏好 smoke 仍待做。
131. **LVDrive 是 camera-only ORION 系 VLA，B2D 80.71/58.26，无公开代码**：arXiv 2605.22089；未来前视 VQGAN code embedding 潜空间监督 + 两阶段轨迹解码；训练 32×H20 96GB；B2D DS 80.71/SR 58.26，Efficiency 155.77/Comfort 14.34/Mean 54.90；高于 ORION/MindDrive，但低于 HiP-AD/AlignDrive/SparseDriveV2；无 code/weights，watchlist。
132. **SparseDriveV2 license 需细分：B2D 代码 MIT、main Apache、权重无声明**：B2D LICENSE 与 upstream SparseDrive MIT 逐字节相同（c) 2024 swc-17）；main 是 Apache-2.0；HF model card/API/README 均无 weight license。代码 MIT 合理，但**权重 license 未声明**；提交前需作者确认，或优先 AlignDrive/HiP-AD。此前“分支不一致”改为“代码分支不同 + 权重无声明”。
133. **S7 6V wheel 可用性：AlignDrive/SparseDriveV2 全有，HiP-AD FA2.7 缺 torch1.13 wheel**：torch1.13+cu116/cu117、torch2.0.1+cu118、torchvision、mmcv1.7.1 cp38 均 200；FA2.3.2 cu116/torch1.13 cp38 有 30.6MB wheel；FA2.7.0.post2 release 只有 torch2.1–2.5，**无 torch1.13**。HiP-AD 环境需源码编译/升级 torch；AlignDrive/SparseDriveV2 可直接装 wheel。
134. **HiP-AD 的 flash-attn 是 import-time 硬依赖**：`attention.py` 顶层 import flash_attn（try/except 两分支都依赖）；`sparse_onedecoder.py` 从 attention import `gen_sineembed_for_position`；config 有 **6× `MultiheadFlashAttention`**、无 `MultiheadAttention` fallback；requirements pin FA2.7.0.post2。结合无 torch1.13 wheel，标准栈连 import 都过不了；需源码编译/升级 torch/改代码，暂不作为 3090 备用首选。
135. **S7 6V readiness：AlignDrive primary，SparseDriveV2 conditional，HiP-AD hold**：AlignDrive MIT + full wheels + SR 73.18，剩 checkpoint/VRAM/真实图像；SparseDriveV2 代码 MIT + full wheels，但**权重 license 未声明**；HiP-AD FA2.7 无 torch1.13 wheel 且 import-time 硬依赖，暂缓。3090 窗口顺序：AlignDrive → SparseDriveV2（license 后）→ HiP-AD（环境后）；单前视备用 SafeDriveVLA。
136. **OpenDriveVLA 是 nuScenes 开环 0.5B VLA，无 CARLA/B2D**：AAAI 2026、Apache-2.0；推理代码 + 0.5B checkpoint（`model.safetensors` 1,466,080,342 B，HF gated auto）；训练脚本未发布；repo 只有 nuScenes 数据/评测，无 CARLA/Bench2Drive/team_code；0.5B ST-P3 0.35m/0.09%，UniAD 0.68m/0.26%。不是 S7/S5；watchlist 轻量 VLA 参考。
137. **B2D 0.9.15 资产预算：CARLA 14.68 GiB + base 311.87 GiB ≈ 326.55 GiB**：CARLA tar 7.81 GiB、AdditionalMaps 6.87 GiB；HF `rethinklab/Bench2Drive` base 1002 files/311.87 GiB；0.0.4 metadata reset unknown；建议 >350 GiB 空闲；Dev10 是旧 220，不能替代 0.0.4。磁盘紧张时先下 CARLA + 选定 route 子集 + 目标权重。
138. **B2D 0.0.4 资产大小已补齐：1102 files / 386.84 GiB**：base 311.87 GiB；CARLA 14.68 GiB；base+CARLA 326.55 GiB，0.0.4+CARLA 401.52 GiB，两套+CARLA 713.39 GiB；0.0.4 建议 >450 GiB，两套 >750 GiB。0.0.4 比 base 大 75 GiB；Dev10 旧 220 不能替代 0.0.4。
139. **B2D 0.0.4 训练集是 44×25=1100，命名/解析有两个坑**：文件名 `Scenario_Town_Route_Weather_Timestamp.tar.gz`；6 个 clip 用 `Town10HD`，`Town(\d+)` 会漏；route number 只有 1078 个唯一值（22 个重复），不能单独当 manifest key。训练 1100 与评测 220 是两套，不能混。
140. **Bench2Drive license surface 冲突：GitHub CC BY-NC-ND vs HF Apache-2.0**：官方 `Thinklab-SJTU/Bench2Drive` LICENSE 是 CC BY-NC-ND 4.0（GitHub API NOASSERTION 只是识别失败）；HF Base/0.0.4 卡声明 Apache-2.0，正文有 “unless specified otherwise”；Bench2Drive-Speed 明确 CC BY-NC-ND 4.0。未拿到书面澄清前继续按 CC BY-NC-ND，不混训练/不衍生/不再分发。
141. **0.0.4 训练与 0.0.4 val 在 route key 上 0 重叠，但旧 220 有 19 个 key 落进 0.0.4 训练**：key 用 `(town, route id)`；0.0.4 val 220 与训练 1100 无重叠，旧 220 有 19 个（如 Town12 2668、Town13 3514、Town12 23659）。这是元数据重叠，**waypoint/几何未验证**；若几何相同，训练 0.0.4 后旧 220 这 19 条不能再当 held-out。
142. **0.0.4 val XML 有 4 条 route 缺 `<weathers>`**：4/12/24/28，Town12，InterurbanActorFlow；旧 220 全部有。解析器必须 `route.find("weathers")` 判空，不能链式 `.findall()`，否则这 4 条会崩或静默丢天气。**第 135 轮补查：官方/B2D parser 已判空并返回空列表，不会崩；风险仅限自定义 harness（见 152）。**
143. **Bench2Drive-Plan 是特权 planner 的新 B2D 基准，不是部署模型**：arXiv 2611.38920；五基线 PLUTO 64.74/35.91、Diffusion 58.78/26.36、InstructDriver 57.16/24.09、BEV-RGB 51.10/21.36、BEV-Mask 41.30/13.64；自定义 50-route v0.0.3 split，与旧 220/0.0.4 val/0.0.4 训练均 0 key 重叠；数字不能与 220 表横比。输入是 ground-truth actor/HD map/navigation，PLUTO agent 只有 IMU/GPS/SPEED + BEV 相机。
144. **Bench2Drive-Plan 是 CC BY-NC-ND 4.0，且无预训练权重**：repo LICENSE 为 CC BY-NC-ND 4.0（GitHub API NOASSERTION）；无 checkpoint，只有五基线训练配置/入口；不能衍生/再分发，不并入提交镜像，也不作 S5 教师。
145. **GWMDriveVLA 的 B2D 闭环只覆盖 UniDriveVLA 2B Stage-3，且固定在旧 220**：CARLA 0.9.15、`bench2drive220.xml`、`EXPECTED_ROUTE_COUNT: 220`、0.5s/6 steps；docs 示例 4 workers/4 GPUs。MindDrive 配置明确 “Prediction export only; not an official MindDrive closed-loop reproduction”，且上游 Python 3.8 vs 框架 3.10+。不能把该框架的 B2D 分数与 0.0.4 表混排。
146. **GWMDriveVLA 不是整仓 Apache-2.0，也不打包权重**：原始框架 Apache-2.0，但 MindDrive 含 NVIDIA 非商用算子、WAM-Flow 含 CC BY-NC，AutoVLA/DriveMoE 已排除；`weights/README.md` 明确无 checkpoint。论文还指出 GT best-trajectory selection 会抬高 PDMS 0.90–1.34，clean 分数不能预测 robustness；S7 评测不能使用未来 GT 选轨迹。
147. **B2D HD maps 补进预算：base 4.81 GiB / 0.0.4 2.93 GiB，两套 7.74 GiB**：base+CARLA+maps **331.36 GiB**，0.0.4+CARLA+maps **404.45 GiB**，两套+CARLA+maps **721.13 GiB**；0.0.4 maps 比 base 小 1.88 GiB；12 towns 覆盖相同。之前的 route-only 预算偏低 2.9–4.8 GiB。
148. **B2D map 仓库没有声明 license**：`rethinklab/Bench2Drive-Map` 与 `...-V0.0.4` 都无 cardData license、无 README；不能按 Apache-2.0 放行，保守按限制性条款，不混训练/不再分发。maps 是 B2D/CARLA 与 Bench2Drive-Plan 的必需项，不是可选项。
149. **SparseDriveV2 全 HF repo 5.85 GiB，但 CARLA 推理只要 0.862 GiB**：stage2 checkpoint 887,103,732 B + 6 个 B2D anchor = 925,228,268 B；`b2d_infos_train.pkl` 3.11 GB、val 186 MB、NAVSIM ckpts 1.08 GB、非 B2D trajectory 67 MB 不是 CARLA agent 依赖。3090 staging 可省约 4.99 GiB。
150. **SparseDriveV2 CARLA agent 不建 dataset；anchor 路径是硬约束**：agent 只做 Config + build_detector + strict load_checkpoint；不读 `ann_file`/`b2d_infos`。`projects/configs/sparsedrive_stage2.py` 需要 `data/kmeans/` 下 6 个 anchor；`strict=True` 要求 config/checkpoint 同源。训练/离线评分才需要 infos。
151. **GeoAuto 是 output-level geometry 的 camera-only VLA，B2D 79.69/50.91**：arXiv 2612.15210，Qwen3-VL-2B，surround views 544×960；训练用 point map + class-agnostic occupancy/scene flow，推理移除 geometry heads。B2D official 220（论文未 pin old/0.0.4）DS 79.69/SR 50.91/L2 0.63/Comf 8.97；同表高于 UniDriveVLA/ORION，但低于 AlignDrive 89.07/SparseDriveV2 89.15；无公开 code/weights，watchlist。
152. **官方/B2D route parser 对缺 `<weathers>` 容错**：`leaderboard_0916` 与 SafeDriveVLA vendored B2D `route_parser.py` 都 `if weathers_elem is None: return weathers`；0.0.4 val 的 4/12/24/28 不会让官方 parser 崩，只是空 weather 列表。第 130 轮的 AttributeError 风险仅限自定义 `find(...).iter(...)`；已在 `test_b2d_train_val_overlap.py` 加两个 parser 的源码断言。
153. **CurbDrive 是 Orion-Lite 的轻量安全 plug-in，B2D 78.34→82.49**：arXiv 2612.01597，USTB；冻结 decoder 1–4 层、只适配 5–6 层，late-stage bounded reliability fusion + gating + 15% norm cap。B2D official 220（未 pin）：paired Orion-Lite **78.34/50.45** → CurbDrive **82.49/58.18 Strict SR**；DS +4.15、Strict SR +7.73 pp、collisions 104→81、+0.995% params/+2.32% latency/+1.28% peak memory。
154. **CurbDrive code/weights 未发布，base Orion-Lite license 未声明**：论文只说 publication 后公开；当前无 repo/link。fixed-rig 6V/agent-level cues/execution states 兼容性未知，不能进提交镜像；只作未来安全层参考。
155. **HiP-AD 有 FA2.3.2 cu117/torch1.13 wheel fallback**：FA2.7 仍无 torch1.13 wheel；但 FA2.3.2 有 `flash_attn-2.3.2+cu117torch1.13cxx11abiFALSE-cp38-cp38-linux_x86_64.whl`（30,408,788 B）。HiP-AD 只用 `flash_attn_varlen_kvpacked_func` + `unpad_input/pad_input/index_first_axis`，FA2.3.2 全部提供且签名匹配；旧 unpadded 名会走 try/except fallback。
156. **FA2.3.2 fallback 只是 API 级候选，HiP-AD 仍 hold**：requirements pin FA2.7.0.post2；FA2.3.2 更旧，缺少 bugfix，数值/性能/显存未验证；需 3090 单帧 smoke 后才能考虑解除 hold。AlignDrive 仍是 primary。
157. **B2D HD-map NPZ 只有 `arr.npy` 一个 entry**：抽样 base/0.0.4 Town01/Town13；base Town01 compressed 7,613,505 B / uncompressed 42,543,113 B；0.0.4 Town01 5,124,174 B / 27,842,516 B。Town13 是 **ZIP64**；简单 zip 解析器要处理 ZIP64，`np.load` 支持是预期行为（未本地解压验证）。
158. **B2D/Plan map loader 都读 `data['arr']` 且需要 `allow_pickle=True`**：DriveTransformer/Orion-Lite 用 `dict(np.load(path, allow_pickle=True)['arr'])`；Bench2Drive-Plan `map_processing.py` 也用 `data['arr']`。zip/entry 级别兼容；`arr` 的 object dtype/字段/几何内容未解压验证，map license 仍未声明。
159. **B2D map `arr` 是 object (98,2)，key 是 lane ID 0–355**：value keys `-1/1/Trigger_Volumes`；segment keys `Points/Type/Color/Topology`；point 格式 `((x,y,z),(roll,pitch,yaw))`；Town01 base/0.0.4 坐标范围相同。
160. **0.0.4 Town01 去重显著：segments 563→455（−19.2%），points 587,574→384,477（−34.6%）**：NONE/Center/Broken 各少 36，TrafficLight 36 不变；lane IDs/坐标范围不变。base 应开 `legacy_repairs=True`；0.0.4 大概率不需要，但应由代码按版本决定。
161. **0.0.4 val 中位 route 长度 +23.9%，总里程 +4.1%**：old 220 总 23.107 km / median 104.328 m；0.0.4 24.061 km / median 129.225 m；max 222.273→246.733 m；0.0.4 最长 `37223/Town13` 246.733 m。
162. **0.0.4 更集中 Town12/Town15**：Town12 总里程 10.16→13.33 km，Town15 0.797→1.227 km；Town01–07 多数下降。长度是 waypoint 折线近似，不是 CARLA arc/time；选 subset 不能只按 route 数。
163. **Bench2Drive-Plan MapStore 与 Town01 map `arr` schema 兼容**：item `[road_id, dict]`、lane segment `Points/Type/Topology`、每 lane 有 `Center`、`Trigger_Volumes` 全为 TrafficLight；base/0.0.4 均 98 items/124 lane entries/36 triggers，missing Points/Topology=0。
164. **MapStore 兼容只是 schema 级**：未执行 shapely/scipy 的 `MapStore.from_npz` 几何组装；只验证 Town01，其他 towns/crosswalk/speed-limit/CARLA 坐标/license 未证明。B2D-Plan 仍是 CC BY-NC-ND，只作研究参考。
165. **Qwen-Drive-1.0-4B 是 Apache-2.0 强 VLA，但无 B2D/CARLA agent**：Qwen3.5-4B + perception head + planner；NAVSIM 88.2/90.7 PDMS，Waymo RFS 7.78/7.91；HF repo 12.83 GiB（base 9.08 + planner 2.08 + perception 0.50）；README 无 Bench2Drive/CARLA。
166. **Qwen-Drive 单 planner 权重约 11.66 GB，3090 可行性未测**：base 9.08 + planner 2.08 + perception 0.50；激活/KV/FP16 未计。不是 S7 候选；只作 VLA 参考/未来 B2D 适配对象，watchlist。
167. **InteractVLA 用 imagined interaction/GRPO，自提升 VLA**：arXiv 2612.14504；B2D official 220（未 pin）**DS 91.13±0.14 / SR 76.27±0.67% / Effi 254.60 / Comf 37.02**（3 runs）；NAVSIM v1 93.2、v2 91.7、NAVHARD 41.2、5s 88.3。DS 仅比 LinkVLA 91.01 高 0.12、SR 仅比 BLUE 76.18 高 0.09。
168. **InteractVLA code/weights 未发布，训练 32×A100**：不是 S7 候选/S5 教师；imagined interaction 训练范式可借鉴，但单 3090 不可复现；只作 paper-only watchlist。
169. **Town02/Town10HD schema 与 Town01 一致，0.0.4 去重继续**：Town02 68 items/88 lanes/24 TrafficLight，segments 421→348（−17.3%）、points 247,494→175,306（−29.2%）；Town10HD 88 items/168 lanes（keys -2/-1/1/2/4/5），859→758（−11.8%）、414,884→357,313（−13.9%）；三 town 都无 missing Center/Points/Topology。
170. **Town10HD 有 3 个 StopSign Trigger_Volumes，B2D-Plan 会当 crosswalk**：parser 的 `if Type != 'TrafficLight'` 把 StopSign 建进 `crs_info`，语义上很可能是错的；不是崩溃，而是伪 crosswalk。需 patch `Type == 'StopSign'` 或实际 MapStore/raster 验证；其他 towns 可能也有 StopSign。
171. **StopSign 不是 Town10HD 特例：Town03 20 个、Town07 19 个**：0.0.4 Town03 248 items/400 lanes、38 TrafficLight+20 StopSign；Town07 228 items/280 lanes、17 TrafficLight+19 StopSign；都无 missing Center/Points/Topology。B2D-Plan 会把这些 StopSign 全部当 crosswalk。
172. **Town05 下载截断，未采样**：期望 25,761,230 B，实际 13.3/18.4 MB；其他 7 个 towns 仍未扫 Trigger_Volumes。StopSign 伪 crosswalk 的实际 raster/规划影响未验证。
173. **Town04/Town06 也有 StopSign：8/1 个**：0.0.4 Town04 242 items/463 lanes、43 TrafficLight+8 StopSign、1,886 segments/2,017,612 points；Town06 160 items/438 lanes、19 TrafficLight+1 StopSign、1,907 segments/1,571,812 points；都无 missing Center/Points/Topology。
174. **抽样的 7 个 town 中 5 个有 StopSign**：Town03 20、Town07 19、Town04 8、Town10HD 3、Town06 1；Town01/02 只有 TrafficLight。B2D-Plan 的 StopSign→crosswalk 误分类是普遍风险；未抽样 05/11/12/13/15。
175. **Town05/Town15 补齐：StopSign 达 7/9 抽样 towns**：0.0.4 Town05 259 items/486 lanes、54 TrafficLight+33 StopSign、2,219 segments/1,436,254 points；Town15 549 items/744 lanes、25 TrafficLight+7 StopSign、3,475 segments/3,260,005 points；都无 missing Center/Points/Topology。
176. **只剩 Town11/12/13 未采样**：大 map 未下载；B2D-Plan StopSign→伪 crosswalk 风险覆盖 7/9 抽样 towns，需 patch `Type == 'StopSign'` 或实际 MapStore/raster 验证。
177. **B2D-Plan StopSign skip patch 建议**：把 `if Type != 'TrafficLight'` 改为 `if Type not in ('TrafficLight','StopSign')`；TrafficLight/StopSign 跳过，Crosswalk/其他非 traffic 类型仍建 `crs_info`。patch 文件未 apply 到上游。
178. **Patch 只做静态/布尔校验**：未跑 shapely/scipy MapStore；StopSign 位置信息被丢弃，若下游需要 stop sign 应另建层；真正 crosswalk 类型分布/Town11/12/13/license 未证明。
179. **AgentMoT 是 agentic MoT，B2D v0.0.3 94.48/85.45、v0.0.4 92.33/82.73**：Qwen3-VL-2B + world/action experts；Router 选 direct/VLA/WAM；输入 front RGB+LiDAR+optional rear RGB；输出 6 XY/3s + 20 route。
180. **AgentMoT 无 code/weights，103.57 ms/tick 是 RTX 5090 估计**：不是 3090 实测；v0.0.4 LEAD 95.59/87.28 更高；paper-only watchlist，不是 S7 候选/S5 教师。
181. **AutoMoT 代码/13.44 GB 权重已发布，官方 B2D 87.34/70.00**：ICML 2026，arXiv 2603.14851；异步 MoT（4B understanding + 1.6B action）；输入 1× front RGB 1024×512 FOV110 + LiDAR + IMU/GPS/SPEED；不是 fixed-rig 6V。
182. **AutoMoT 的 89.42/74.09 是 AutoMoT+，不是官方 AutoMoT**：官方 README 87.34/70.00；HF 权重 Apache-2.0，但 GitHub release 无 root LICENSE，NuSync 数据集 license 未声明；3090 推理/显存未测。
183. **BridgeDrive 是 ICLR 2026 diffusion bridge，B2D LEAD 96.34/89.25**：code/weights 已发布；PDM-Lite 87.99/74.99；LEAD 适配是 3 相机+LiDAR+4 radar，不是 fixed-rig 6V；220 routes 未 pin old/0.0.4。
184. **BridgeDrive 2×628MB checkpoint、HF 1.17GiB，但 license 缺失**：GitHub root LICENSE 缺失、HF 权重无 license card；上游 MIT 不自动覆盖；3090 推理/显存未测；只作 planner reference/watchlist。
185. **Fail2Drive 代码级补检确认 200 条全部 Town13、每条 2 keypoint**（第 42 轮已引入基准）：100 对 Base/Generalization、17 族、31 类型；与 B2D val 交集 13、F2D-only 18；施工相关 20 对/split。
186. **Fail2Drive plugin 可接 B2D，但 simulator 12.78GB 且 HF 资产无 license**：repo MIT；定制 CARLA 0.9.15 simulator 无 license card；B2D-only agent 需处理 `get_metric_info()`；plugin 示例 `_185` 实际应为 `_1085`；baseline 1V FOV110+LiDAR；未跑 CARLA/GPU。
187. **Fail2Drive 已暴露 S7 候选的长尾缺口**：BridgeDrive README 的 F2D Gen DS/SR — HiP-AD 67.1/56.7、SimLingo 71.7/55.0、TFv6 79.5/70.7、BridgeDrive 81.9/75.0（3 seeds，非本地实测）；长尾 SR 明显低于 B2D 220。
188. **WZPlanner 提供 228 条 work-zone B2D-format 路线，但代码/数据链接 404**：arXiv 2609.19393；WorkZonePlan 149,478 synthetic + 5,178 real；76 场景×3 天气；211 条共同对比；BF++ 63.0/64.4 DS vs SimLingo 59.3、TF++ 26.1。
189. **WZPlanner BF++ 紧凑但 SR 低于 SimLingo**：33.5/34.77M、9.6/11.3 ms（RTX 5070 Ti）；DS 63.0/64.4 高于 SimLingo 59.3，但 SR 31.3/34.3 低于 37.4；碰撞更少；1V 窄前视 25.3°×17.3°，不是 fixed-rig 6V。
190. **MCL-VLA 论文称 image-only B2D SOTA，B2D 92.59/80.76、F2D Gen 78.5/67.0**：arXiv 2612.17896；FastVLM-0.5B 644M/150M；K=3 多假设；单前视 1024×512 FOV110；code/checkpoints 未发布。
191. **MCL-VLA 1.58–1.64 s/tick，超过 S7 1s 预测年龄上限**：K=3 仅比单假设多 4%，但绝对延迟太高；训练 8×H100；3090 未测；不能当实时 6V 方案。
192. **ActionTTT 用单步 TTT head 把 B2D 220 推到 97.07/89.6**：BridgeDrive backbone、camera+LiDAR；高于 reproduced BridgeDrive 95.83/87.9、TFv6 95.70/87.4，但仍低于 privileged LEAD/PDM-Lite 的 SR。
193. **ActionTTT 是通用 plug-in，但 256.2 ms/frame（B300）且无 code/weights**：5 个 backbone（DiffusionDrive/DrivoR/Qwen-Drive/SimWAM-RL/BridgeDrive）；DepthTTT/PointAhead；3090 延迟未测。
194. **UNIVERSE code+9.33 GiB checkpoint 已发布，但 B2D 只是开环 zero-shot**：NeurIPS 2026；Apache-2.0 code；B2D front-camera L2 1.33m / collision 1.19%，不是闭环 DS/SR；另需 Wan2.2 基座。
195. **UNIVERSE 输入是 480×832/5 history/2Hz/3 steps 单前视，不是 fixed-rig 6V**：HF 权重无 license card；10GB+ 基座，3090 未测；只作视频-动作参考，不是 S7 drop-in。
196. **FIVE-VLA 是 641M 单前视 VLA，B2D 90.95/77.27、F2D Gen 77.5/67.0**：NeurIPS 2026；FastViTHD 448×896→98 tokens；RAM 17M；SR 77.27 高于 AlignDrive 73.18/SparseDriveV2 70.00；DS 90.95 比 LinkVLA 91.01 低 0.06。
197. **FIVE-VLA 效率强但 checkpoint 未发布**：A100 29.96 fps、T4 FP16 14.2 fps、T4 BF16 3.89 fps；repo 只有 README/无 LICENSE；checkpoint “Coming soon”；3090 未测；S7 1V fallback 候选，不是 6V drop-in。
198. **Safe2Drive 用 75 条施工区 + 10 条乱穿 + 15 条遮挡 VRU 暴露 B2D 安全缺口**：LEAD 94.70/82.10 → 39.95/37.00，SimLingo 85.07/67.27 → 41.00/48.00；SDS 11.85/15.27；work-zone 碰撞率 36%/45.33%。
199. **Safe2Drive 是 S5/S7 安全回归，但 code/videos 未发布**：Town01–10，B2D evaluator path；不能与 B2D 0.0.4（Town12/13 为主）直接横比；无固定 6V 契约；本地未跑。
200. **PACR 是 Apache-2.0 的 plug-and-play 物理约束 loss + 4.37GB 权重**：`pacr_loss([...,P,2])`、P≥4、DiffAD 6 waypoints；参考环境 CARLA 0.9.15/torch 2.4.1+cu118/RTX 3090；可直接加到 S7 planner 微调。
201. **Bench2Drive-PACR 是 220×4=880 episodes 的车/摩擦扩展，不是官方 B2D 220 排行榜**：4 车 ×5 天气、friction 1.00→0.35；DiffAD Van 38.11/8.2→43.33/16.4；PVR 最多降 56%；本地未跑。
202. **DRIFT 是 255M/120M 单前视 runtime-flexible 模型，B2D 97.03/89.39（LM）、95.97/86.52（无 LM）**：SmolLM2-135M + surrogate reasoning；比 LinkVLA +6.0 DS/+14.8 SR；SR 仍低于 LEAD/PDM-Lite。
203. **DRIFT 无 LM 在 Jetson 28.52 FPS，但 repo 只有 README、无 code/weights/LICENSE**：35.07ms/0.48GiB；w/ LM RR=1 172.03ms/5.81FPS；3090 未测；S7 1V fallback 首选候选，非 6V。
204. **TD-SRFT 用 takeover 单阶段 post-training 把 SimLingo 提到 91.41/77.78**：AAAI 2027；TFv5 79.04/67.58→85.01/68.98；Longest6 29/65→36/76；CODA RL gate + adaptive sampling。
205. **TD-SRFT 无 code/weights，8×H20 单轮 146.93 GPU-hours**：多轮收益递减（+0.86/+0.41/+0.20 DS）；3090 未测；S7 takeover 改进方法参考，不是 6V 模型。
206. **PACR released loss 在 S7 6×2 上 CPU smoke 通过**：torch 2.7.1 CPU、`CUDA_VISIBLE_DEVICES=""`；`[1,6,2]` straight=0；batch `[2,3,6,2]→[2,3]`；P=4/6/30、float32/float64 finite；非法 shape/dtype/dt 抛 ValueError。
207. **PACR loss 能区分可行/激进 van/snow 转弯**：passenger/dry turn=0，van/snow turn=0.1565、grad=5.414；但真实 IVFC 车辆参数/训练/闭环未验证。
208. **Longest6 v2 是 36 条 Town01–06 长路线，median 1.556 km、total 55.618 km**：比 B2D 0.0.4 val（220 条/24.061 km/median 129 m）长 ~12× median；适合长程累积误差补充评测。
209. **Longest6 combined `longest6.xml` 是旧 schema，必须用 split 文件**：combined 直接 `<waypoint>`、单数 `<weather>`、无 scenarios；parser 读 `<position>`；split 36/36 是标准 schema；实测 6 种 scenario type，README 说 7。
210. **Patronus 用 TONY 确定性安全层 + 异步 10B Alpamayo 1.5，10B 4-bit 进 16GB**：JARVIS 8.4–24.0s/call、median 10.9s；CARLA audit 36 episodes/39,207 ticks；4 collisions；MAINTAIN 90.8%。
211. **Patronus 是架构参考，不是可部署模型**：ground-truth perception、单 Town01、无 Bench2Drive DS/SR、无 code/weights；8 escalations 只有 3 执行；veto 0。
212. **AnchorVLA 是 1V latency/架构参考，B2D 89.92/77.28、74ms**：InternVL2-1B；DAAR K=100/M=6；DARF 2 steps；SR 高于 LinkVLA/BridgeDrive；DS 略低于 LinkVLA；输出 20 direction + 10 velocity。
213. **AnchorVLA 无 code/weights，且不是 6×2**：74ms 是 Table 6 完整轨迹生成；Table 1 的 251.14 是 efficiency；固定 rig 6V 不匹配；3090 未测。
214. **SteerVLA 用 VLM→语言→VLA 分层，B2D 90.71/73.64、long-tail 91.91 vs 83.87**：Stanford/UC Berkeley；InternVL2-1B high/low；Construction Zone 96.50 vs 62.66；Traffic Accident 86.33 vs 68.91；Blocked Intersection 100 vs 76.86。
215. **SteerVLA 无 code/weights，2.51s L40 与 20Hz 控制关系未拆清**：单前视非6V；80 路由/11 类 long-tail 子集无 route ID；S5 强参考、S7 异步架构参考。
216. **SWIFT 是双 GPU 异步 world-action，6V B2D 80.30/56.36，前景 109.9ms**：2B Video DiT 后台 + 0.3B Action DiT 前台 + freshness carrier；B2D 6 cameras 288×512；camera-only world-action DS 最高。
217. **SWIFT 需要 2×H20、无 code/weights、DS 低于 AlignDrive/SparseDriveV2**：6V 但非 fixed-rig；单 3090 未测；S7 异步架构参考，不是 drop-in。
218. **PACR 只有 passenger profile 保持 S7 原生传感器**：micro/performance/van 只挂 6 相机 + IMU/GPS，无 LiDAR/radar；`remap_sensor` 只改已知 camera id 的 x/y/z，S7 LiDAR/5 radar 保留 MKZ mount 并 warning。
219. **S7 5 radar 超过 PACR challenge 限制**：QUALIFIER 2 radar/4 cam；SENSORS 4 radar/8 cam；S7 6V+1L+5R 在 SENSORS 仍超 radar 限；van CAM_FRONT radius 3.75 >3.0（未设 SAVE_PATH 时）。
220. **实际 carla_garage RouteParser 可解析 36/36 Longest6 split 文件**：stub CARLA 下合计 1466 keypoints / 429 scenarios；per-file keypoints/scenarios 与 XML 一致；weather 非空。
221. **combined longest6.xml 被同一 parser 直接拒绝**：因无 `<waypoints>/<scenarios>`，抛 AttributeError `NoneType has no attribute iter`；不是静默 0 scenario。
222. **PACR 本地 evaluate.py 不绕过 sensor validation**：tools/evaluate.py → queue → runner → leaderboard_evaluator.py；runner 不传 --track，默认 SENSORS；DiffAD track=SENSORS；validate_sensor_configuration 被调用。
223. **S7 5 radar 会被 PACR evaluator 拒绝**：SENSORS 上限 radar 4（camera 8/LiDAR 2）；MAP 也用 SENSORS_LIMITS；5 radar 必抛 SensorConfigurationInvalid；需先去/并一个 radar。
224. **B2D 0.0.4 val 220/220、F2D 200/200 可被真实 carla_garage RouteParser 解析**：B2D 10,258 keypoints/220 scenario configs/12 towns；F2D 每条 2 keypoints、31 types、weathers 200/200。
225. **F2D 31/100 Base 路由 scenarios 为空，Gen 才添加 hazard**：scenario 数 0:31/1:159/2:10，entries 179；FullyBlocked/OppositeConstruction/PassableObstacles/PedestriansOnRoad/RightConstruction/Wall 各 5 + PedestrianCrowd 1。
226. **S7 5 radar 超过所有本地主要评测器上限**：Leaderboard/B2D/PACR wrappers SENSORS radar max 4、QUALIFIER 2；InterFuser 2；camera 8、LiDAR 2 通过；只有 radar 是 blocker。
227. **S7 官方评测需先把 radar 降到 ≤4**：5 radar 不能通过 validate_sensor_configuration；非 PACR 特例；6V/1LiDAR 不用减；需协调方确认提交 sensor 清单。
228. **SV-WAM 是 6V NAVSIMv2 world-action，EPDMS 91.0（C×6）、342ms H20**：future video 仅训练监督，推理丢 video branch；action-centered causal mask；nuScenes zero-shot 0.89m/0.16%。
229. **SV-WAM 无 code/weights、无 CARLA/B2D**：6V 但非 fixed-rig；342ms 仍高于 10Hz；drivable-area regularizer 对 S5 边界有参考，不是 drop-in。
230. **SimWAM 单前视 6B world-action，NAVSIM PDMS 91.9（IL 90.3+RL 91.9）、FVD 36.3**：输入单前视 384×672 + 8-dim proprio（vel/acc/4 维 command）+ T5 固定 prompt cache；输出 8×3 `[x,y,heading]` @2Hz，前 6 点对齐 S7 3s 时间轴；非 6V、无 CARLA/B2D。
231. **SimWAM action-only 推理仍跑完整 5B video expert prefill**：`infer_action()` 做 VAE 编码 + `video_expert.pre_dit` + prefill video K/V；总 ~6B，仍需加载全部权重；A100 518ms/10 steps（5.2× S7 预算），3090/8GB 未测。
232. **SimWAM license 文件 MIT vs README badge Apache-2.0 矛盾**：GitHub API 元数据 `Other/NOASSERTION`；HF 权重列表存在但本机 HF 超时，权重 license/size/hash 未核；采用前需澄清。
233. **SimWAM 只进架构/RL 参考 watchlist**：训练期视频监督 + isolated mask + hard-subset FlowGRPO LoRA 可借鉴；非 fixed-rig 6V、无 CARLA/B2D、延迟超预算，不替代 AlignDrive/SparseDriveV2/HiP-AD。
234. **PerlAD（IEEE RA-L 2026）B2D 220 DS 78.70 / SR 57.27，DOS avg 86.83**：向量空间伪仿真 RL（无渲染）+ ego-plan 条件 PWM 反应 agent + 6 相机 SparseDrive 感知 + 横向 IL（8×6@2m）/纵向 RL（13 速≤12m/s，G=32 组标准化 REINFORCE）；8×H20 训练。
235. **PerlAD 无公开 code/weights，B2D 版本未 pin**：GitHub 搜索 0、论文/arXiv 无 code 链接；B2D 220 协议未明 0.0.3/0.0.4；仅作 S7/S5 训练方法参考，无 work-zone/S5 评测。
236. **DriveVLA-W0（ICLR 2026）单前视 256×144，NAVSIM PDMS 88.4/90.2/93.0/87.2，v2 EPDMS 86.1**：Emu3 8B+AR WM 或 Qwen2.5-VL 7B+diffusion WM；500M MoE action expert（query/AR/flow）；H200 query MoE 74.3ms（基线 117.8ms 的 63.1%，flow ~145ms）；配置 8×3 actions。
237. **DriveVLA-W0 代码部分发布且根 LICENSE 缺失**：README 明确仅 reviewed 部分；根目录无 LICENSE（API license null），嵌入 Emu3/Qwen2.5-VL/transformers/NAVSIM 为 Apache-2.0；`reference/Emu3` 已 vendored，但无 `train/` 目录；quick-start 8 GPU torchrun + 内部 `/mnt` 路径；README 仅列 flow 87.2 checkpoint，HF 权重 license/size/hash 未核。
238. **PerlAD / DriveVLA-W0 均为 watchlist/参考**：PerlAD 无可执行 code，DriveVLA-W0 是单前视 NAVSIM 且 license/partial code/权重未核；两者均无 CARLA/B2D 本地验证、非 fixed-rig 6V，不替代 AlignDrive/SparseDriveV2/HiP-AD。
239. **DOS（Drive in Occlusion Sim / ReasonNet CVPR 2023）100 条 Town05 遮挡场景**：4 XML×25 routes×2 keypoints=100 routes/200 keypoints，4 JSON 类型 DOS_01..04 各 25 configs；DOS_01 Parked Cars/CuttingInStationaryObject、DOS_02 Sudden Brake/CuttingInActiveObject、DOS_03 Left Turn/OccludedLeftCrossingJunction、DOS_04 Red Light/OccludedCrossingJunction；repo Apache-2.0。
240. **DOS 老栈与 0.9.15 不兼容**：README 0.9.10.1 vs CARLA_VER 0.9.9 vs py3.7 0.9.10 egg；旧 RouteParser 100/100 可读（stub），新 carla_garage 0.9.15 RouteParser 对旧 XML AttributeError；旧 sensor limits cam10/lidar1/**radar2**，S7 5 radar 超限；仅 held-out 候选，需移植/转换。
241. **DriveVA（ECCV 2026）单前视 Wan2.2 视频-动作模型 NAVSIM PDMS 90.9**：Wan2.2-TI2V-5B + 统一 DiT decoder 联合视频 latent/轨迹 token（3D x,y,yaw），832×480；nuScenes zero-shot 0.84m/0.06%；paper CC BY-NC-ND 4.0 vs repo Apache-2.0 冲突；repo 亦含 UNIVERSE；HF 权重未核。
242. **DriveVA 的 B2D "zero-shot" 是开环 L2/碰撞，不是闭环 DS/SR**：论文 L2 1.33m/collision 1.79%，代码 b2d_planning_metrics 只算 plan_L2/plan_obj_box_col（ORION b2d_infos_val.pkl），无 CARLA 闭环；eval 配置 5 history/NAVSIM 10 或 B2D 8 future/3 steps 与论文 4/8/2 steps 有差异；watchlist。
243. **ExploreVLA（ECCV 2026）单前视 Show-o 世界模型 + 不确定性探索 GRPO**：arXiv 2604.02714v2；Show-o（Phi-1.5+MAGVIT-v2）+ 未来 RGB/深度 token dense 监督；PDMS 90.4 single / 93.7 best-of-6、NAVSIM v2 EPDMS 88.8；nuScenes Stage1 开环 L2 0.44m/碰撞 0.10%；HUGSIM HD-Score 0.105/0.360/0.517/0.821；仅单前视 256×448 2 帧。
244. **ExploreVLA 只发布 Stage 1 SFT 权重，93.7 需 Stage2 GRPO+best-of-6**：Stage 1 PDMS 88.50；Stage2 奖励消融 PDMS-only 90.19 / 组合 90.36；Stage2 checkpoint 未发布；HF 权重未核；不可用已发布权重直接复现 93.7。
245. **ExploreVLA 代码推理仍生成 RGB/depth tokens + VQ decode**：`navsim_gen` 轨迹后循环生成未来帧 token，`vla_e2e.py` 解码预测图像；HUGSIM 3 相机 obs 仅 `CAM_FRONT` 进模型，另两路可视化；FIFO obs_pipe/plan_pipe；非 6V/CARLA/B2D。
246. **ExploreVLA 只进架构/RL 探索 watchlist**：RGB+depth dense 监督、token entropy 探索奖励、PDMS 门控 GRPO LoRA 可借鉴；无 work-zone/S5 评测，不替代 S7 6V 主候选。
247. **HUGSIM 是 3DGS 闭环 Gymnasium 模拟器，非 CARLA**：MIT commit `62c690d`；6 相机 800×450，nuScenes 前 FOV 65.12°/后 90.22°/侧 64.9–65.2°（近 S7 fixed-rig 64.56°/89.34°）；observation 仅 rgb/semantic/depth（无 LiDAR/radar），action `steer_rate`+`acc` dt=0.25s。
248. **HUGSIM 集成/成本**：FIFO `obs_pipe`/`plan_pipe`、max 400 steps、`closed_loop.py` CLI 仅 `uniad/vad/ltf`；需 CUDA 源码编译 gsplat/pytorch3d/tiny-cudann/simple-knn/apex + pixi py3.11/torch2.4.1+cu118，3DGS scenes/vehicles 在 HF（部分私密）、configs 默认 `/nas` 路径；无 work-zone/S5；只进非 CARLA 闭环候选 watchlist。
249. **SGDrive（CVPR 2026）InternVL3-2B 层级世界认知 + DiT，NAVSIM PDMS 87.4 IL / 91.1 RL，v2 EPDMS 86.2**：arXiv 2601.05640v2；repo MIT commit `d25cdce`；实际输入为 **4 帧历史前视 cam_f0**（非 4 路相机）、status 8 维、输出 8×3 @0.5s 4s；navhard_two_stage IL 27.1。
250. **SGDrive 工程/权重限制**：`cam_type='single'` 在 agent 中仅签名出现且未使用；eval 需独立 VLM_PATH + DiT CHECKPOINT 且 `cache_hidden_state=True`，docs 警告 hidden-state cache **1–2 TB 磁盘**；论文 32×H20；HF 权重链接存在但 README/docs 有 "(coming soon)" 矛盾、HF API 超时未核；仅 NAVSIM，无 CARLA/B2D。
251. **HUGSIM / SGDrive 均为 watchlist/参考**：HUGSIM 非 CARLA/无 LiDAR/无 work-zone，需 CUDA/3DGS 资产；SGDrive 单前视 2B VLM+DiT、非 6V、无 work-zone；不替代 S7 6V 主候选/S5 教师路线。
252. **WorldRFT（AAAI 2026）repo 仅占位 readme，无 code/weights**：arXiv 2512.19133v1；repo Apache-2.0 commit `e59a4b99` 仅 LICENSE + 150 字节 readme（"code uploaded soon"），0 个 Python 文件/config/权重；不可复现/不可部署。
253. **WorldRFT 方法/结果**：冻结 VGGT + ResNet SWE + Grounded-SAM；target region(Laplace)/spatial path/temporal trajectory 层级查询 + K=3 local-aware refinement；GRPO 轨迹高斯化 + 碰撞 reward -1/0；NAVSIM 3 前视拼接 256×1024（非 6V）PDMS 87.0 IL/87.8 RFT；nuScenes RFT collision 0.05%（0.33m/0.04% 含 ego status）；8×RTX3090 训练，无 CARLA/B2D/work-zone。
254. **WorldRFT 只进训练/架构 watchlist**：层级规划、VGGT 几何先验、local refinement、Gaussianized GRPO 可借鉴；无官方实现、输入非 fixed-rig 6V、无 CARLA/B2D/S5 评测，不替代 S7 6V 主候选。
255. **ReasonPlan（CoRL 2025）B2D DS 64.01/SR 34.55、DOS zero-shot avg 78.02**：SigLIP-SO400M + Qwen-0.5B；NSP 自监督未来视觉特征 + DeCoT 文本推理链；PDR 203,353 train+11,047 test；8×L20 两阶段训练（stage1 1ep/6h + stage2 3ep/23h）；无 work-zone/S5。
256. **ReasonPlan 无 LICENSE 文件、无 checkpoint、需魔改 transformers**：GitHub API license null、仅 pyproject Apache classifier（继承 LLaVA）；eval 脚本要求本地 `checkpoint-12710`/`TEAM_CONFIG`；README 要求改 `transformers/models/qwen2/modeling_qwen2.py` 第 1210 行；无权重/数据未下载。
257. **ReasonPlan paper/training 6 图 vs online 单 CAM_FRONT 不一致**：论文/训练 6×1600×900 AnyRes 10×384×384，但 online `team_code/dataset_utils.py` 仅用 `sample_dict['CAM_FRONT']`；agent 6 相机 FOV70/110 + IMU/GNSS/speedometer+B2D bev 1024×1024、无 LiDAR sensor，但硬编码 B2D lidar2img/lidar2cam/lidar2ego；prompt 写 8s/16 点但代码 `planning_traj[:6]`、解析失败回退零轨迹。
258. **ReasonPlan 只进闭环 MLLM/推理数据 watchlist**：NSP+DeCoT+PDR 可借鉴；无 LICENSE/checkpoint、B2D 分数低于 S7 头部模型、非 fixed-rig 6V，不可直接部署；S5 无 work-zone 评测。
259. **DriveLaW（CVPR 2026）2B LTX-Video + 133M diffusion planner，NAVSIM PDMS 89.1，视频 FID 4.6/FVD 81.3**：单前视 768×1344、4 条件帧、8×3@0.5s；nuScenes 开环 L2 1.15m/碰撞 0.24%；video-pretrain scaling 7.6M→89.1；repo 根 Apache-2.0 commit `243e0e41`；HF 权重未核。
260. **DriveLaW 代码/论文/许可不一致**：`pipe.infer` 硬编码 10 视频步/num_frames=18，config `num_inference_step=5`，论文 30 video+5 planner；`forward_train` raise NotImplementedError；`setup.py` classifier “Free for non-commercial use” vs Apache-2.0；eval 脚本占位 `/path/to/...`。
261. **DriveLaW 推理重且非 6V**：2B LTX-Video + 133M planner，H20 1024×512 Traj 0.71s/Frame 0.21s，4090 30steps 1280×704 0.39s/frame；return_video=False 仍做视频 latent 去噪；单前视/front eval（surround6 仅代码选项）；无 CARLA/B2D/work-zone。
262. **DriveLaW 只进单前视视频-潜空间规划 watchlist**：video latent 注入 planner + 视频预训练 scaling + noise reinjection 可借鉴；非 fixed-rig 6V、推理超预算、license/权重未核，不替代 S7 主候选；S5 方法参考。
263. **ReWorld（arXiv 2606.27504v2，submitted TPAMI 非录用）在 DriveLaW 上做三阶段表征学习，NAVSIM PDMS 90.4、FID 4.4/FVD 61.9、UCF-101 probe 80.2%**：Stage1 block8 未来流辅助监督 + self-guidance γ1.4；Stage2 layer12 stopgrad video readout 对齐（λ0.05）；Stage3 BeyondDrive 难负样本 RDE（λ0.04，PDM<0.6 取离 expert 最近 delta 轨迹）；repo Apache-2.0 commit `7dfacf35`，HF 权重未核。
264. **ReWorld 代码/论文/许可/训练配置不一致**：eval agent 硬编码 10 steps/18 frames，config `num_inference_step=5`，论文 30 video+5 action；`forward_train` NotImplementedError；repo 示例 Stage1 60k/batch1/lr1e-4、Stage2/3 50k/batch1/lr3e-5 vs 论文 20k/global batch64、6k/batch128、10k/batch160；setup.py classifier “Free for non-commercial use” vs Apache-2.0；HF API 超时未核；`fast_wam` 开关默认 false。
265. **ReWorld 仍是单前视 2B WAM**：eval 单前视 768×1344、4 条件帧、8×3@0.5s；无 runtime/GPU 数据；非 fixed-rig 6V、无 CARLA/B2D/work-zone；只进表征学习/训练方法 watchlist，不替代 S7 主候选；S5 方法参考。
266. **TakeAD（IEEE RA-L 2026，arXiv 2512.17370v2）接管数据 + 多轮 DAgger/SimPO 后优化，B2D 220 DS 71.39/SR 40.83%、DOS avg 76.67、multi-ability 43.00%**：VAD-style ResNet-50 6 路环视 768×1280 + 轨迹词表 k=4096 + reactive control throttle5/brake2/steer9 集成；无后优化 61.82/25.35；eval 安全蠕行。
267. **TakeAD 无公开代码/权重，需 CARLA/Leaderboard v2 训练路线 + PDM-Lite 特权 shadow 专家（DS<60 场景，碰撞或 steer差>0.2 触发 2s 接管）**：6×A800、每轮~18h；B2D 版本未 pin；base 缺灯态/nav waypoint、惯性仍在；非 fixed-rig 6V，不是 S7 部署候选；S7/S5 后优化方法参考。
268. **PCLA-Bridge（arXiv 2610.28696v1，CC BY 4.0；PCLA repo Apache-2.0 commit `da66f8f7` 的 `pcla_bridge/` 子目录）**：不启动 CARLA server 运行 sensor-only PCLA agent；`step` 返回低层 VehicleControl；marshal 相机 BGR/BGRA→BGRA 不转 RGB/resize/FOV 校验，LiDAR/GNSS/IMU/speed 格式；`set_route` 局部投影 GPS + 合成 GameTime；缺必需 sensor 报错，tfv6 noradar 自动补零 radar；privileged plant/plant2/carl(含 roach) 与 autoware 拒绝。
269. **PCLA-Bridge 不是 S7/6V 适配器也不是 S5 教师运行器**：需要 PCLA 根环境、carla Python 类型包和 agent 环境；无 K/外参注入；ORION/MindDrive/SimLingo 仍按各自 sensor spec（1600×900 FOV70/110 / 1024×512 FOV110）喂图；`bridge_sample.py` 复用前视视频+零 LiDAR 只是 demo；可做 sensor-only 离线/跨模拟器运行壳参考，不能跑特权 S5 教师。
270. **TrajWAM（arXiv 2611.24192v1；PDF 标题 World Action Modeling vs arXiv 元数据 Future Learning；代码 Apache-2.0 commit `33f163cd` 仅闭环评测；权重 Baidu 未下载，Qwen Research License + DINOv3 License）**：Qwen2.5-VL-3B + 轨迹条件 ActionEncoder/latent FiLM 对齐 DINOv3 BEV 辅助学习（factual 重建 + 扰动轨迹单侧 separation）；native 推理绕过辅助分支；B2D **旧 220 DS 91.53 / SR 75.45%（166/220）**、multi-ability 69.92%；4.086B/8.8GB BF16；RTX5090 单帧生成 3.51s / file-to-waypoints 3.77s / peak 8.22GiB。
271. **TrajWAM 代码/评测契约**：6 相机 1600×900 FOV70/110 + CAM_BEV + IMU/GPS/SPEED；4 历史 CAM_FRONT + 当前 6V=10 图（processor 364×644）；硬编码 lidar2img/lidar2cam/lidar2ego + topdown 标定、读 manager 真值 ego pose/extent、每步存/读 7 路 JPEG Q20 到 SAVE_PATH；输出 4×2 waypoints @0.5s 2s + PID clip；bundled `bench2drive220.xml` 与旧 220 220/220 一致、与 0.0.4 val 仅 2/220；CARLA0.9.16/torch2.7.1+cu128/transformers4.56.0 custom patch/SDPA；旧 220 非 0.0.4、eval-only、无训练/WZ；非 S7 fixed-rig/10Hz，只进强 B2D 参考/训练方法 watchlist。
272. **DriveArena（ICCV 2025，arXiv 2408.00415v1；repo `PJLab-ADG/DriveArena` 根 Apache-2.0 commit `bab94c5`，但嵌套 LimSim GPL-3.0）**：非 CARLA 的生成式闭环仿真平台；Traffic Manager=LimSim/SUMO 10Hz/2Hz（默认 `use_agent_path:false` 开环，首1s开环）；World Dreamer=SDv1.5+ControlNet/跨视角/自回归，6 视角 224×400→driver侧 SR 900×1600；FastAPI driver/dreamer API；4 条闭环路线 UniAD avg PDMS0.667/RC0.137/ADS0.086；生成图+GT开环 PDMS0.902 vs 原 nuScenes0.910、DriveArena open-loop0.636；权重 HF `jokester-yxm/DriveArena` 未核。
273. **DriveArena 环境/文档/许可陷阱**：TrafficManager config 端口 11002/11003 vs dreamer 默认 11000/agent11001 vs quickstart 片段 11000/11001；docs 写 `fast_api_uniad.py`/`fast_api_vad.py` 实际 `uniad_fast_api.py`/`vad_fast_api.py`；quickstart `sim_manage_vad.py` vs `sim_manager_vad.py`；README sing_route_1 ADS 0.1684(=RC) vs 论文0.1282；GUI 需本地 display；拆分遗留环境 py3.8/torch1.9.1+SUMO+dearpygui 与 py3.9/torch1.10.2+cu113+transformers4.27.4+diffusers0.17.1/xformers0.0.19/BEVFusion/nuplan-devkit；无 B2D/work-zone/fixed-rig 6V；仅环境参考。
274. **World4Scorer（arXiv 2609.36438v1，paper CC BY-NC-ND 4.0；repo Apache-2.0 commit `1014600b`；HF `pei2333/World4Scorer` 未核；setup classifier Free-noncommercial vs apache-2.0 冲突）**：基于 DrivoR/NAVSIM 的 generate-and-select；4相机 DINOv2 ViT-S/14 LoRA，输入 672×1148，35.52M 参数，64 候选×8 poses@0.5s 4s；共享4层 trajectory-conditioned JEPA predictor + 模拟器 outcome labels（含16 CLOVER bank）+ 执行轨迹 DINOv2 2s未来锚定 + inertial re-ranking；NAVSIM-v1 **PDMS94.0**、v2 **EPDMS91.4/93.0**；A100 fp32 106.5ms、A30 24GB batch32 2.6fps/14GiB；权重/CLOVER bank 未下载。
275. **World4Scorer B2D 适配（旧 220，4V，非6V）**：CARLA0.9.15 + 官方1000-clip B2D-base；eval 用 `bench2drive220.xml`（旧220，非0.0.4）；4相机 1600×900 FOV70/110（front/back/front_left/front_right），无LiDAR/radar；CARLA `hero_actor` 真值 pose/vel/acc + 20m route point（11→13维）+ route re-ranking 4σ/30m + command retention + creep 12s + 0.5s replan PID 低层控制；15 epochs lr7.5e-5 24clips/GPU；**DS73.27/SR46.36%**（README；paper Table3 只列DS；adapted system 输入未 matched）；paper 仍写 code will be released upon publication（stale）；非 S7 部署，方法 watchlist；无 work-zone/S5。
276. **MomWorld（arXiv 2609.33737v2 Under Review，CC BY 4.0；repo MIT root commit `71c9bdf8`，navsim overlay Apache-2.0）**：MoLWM 动量感知 latent world model（joint future config+momentum、persistence/update/reset gate、Future World Memory）+ MoFlow 4-step 残差精修 + horizon-aware fusion；论文 nuScenes 6s L2 1.17m/col 0.79%/TPC1.19/FPS7.2@4090；NAVSIM v1 90.2、v2 navtest90.1、navhard42.8；B2D附录74.07/50.00（低于HiP-AD/SparseDriveV2）；overlay严格值 v1 0.902046(12146)、v2 0.901055(11989)、navhard result1 0.427756+post-paper0.428179(5912)。
277. **MomWorld 发布边界/契约**：main 分支是 6s nuScenes prototype 非 paper-final（缺 paired state-momentum/SMD/FWM/完整MoFlow）；checkpoint 未包含仅 SHA256 `4201d129…e8592`；datasets/tokens/caches/CSV 均排除；NAVSIM 输入 2 相机 2048×512 + 4 LiDAR sweeps（非S7 6V）、GTRS V-99-eSE VoVNet D256、16,384词表、40 steps dt0.1、20 epochs Adam2e-4/batch2；optional 10D current-ego default false/zero-init 无训练 ckpt；27 tests manifest 未本地跑；无 B2D 代码/无 work-zone；只做长时域 latent world model 方法 watchlist。
278. **Wander（AAAI 2027 accepted，arXiv 2612.11204v1，paper nonexclusive）**：train-distill-adapt；5 个 CarDreamer CARLA 任务场景专家（Dreamer RSSM road-to-agent，特权 BEV+离散 accel/steer，专家97.9%）→ 软动作分布蒸馏到 Transformer-MoE 学生（offline76.8%，HardBC71.3/DenseFFN72.3）→ OPD 学生诱导轨迹重标9轮0.88M steps → **90.4%** vs continued offline68.5/Fresh60.1/DART64.0；专家接管救回97/102；消融Full76.8/-Road routing70.6。
279. **Wander 无公开代码/权重/LICENSE**：repo `ZyhNoPanic/Wander` commit `86495e2f` tree 仅 README/assets/paper PDF，README “Code: coming soon”，无 LICENSE；仅特权 BEV 输入、离散动作、5 个较独立 CarDreamer 任务，非传感器感知/连续控制/B2D220/fixed-rig 6V；蒸馏上限受教师限制；无 work-zone/S5；仅闭环专家再查询/OPD 方法 watchlist，非 S7 部署。
280. **CoWorld-VLA（NeurIPS 2026，arXiv 2605.10426v3，paper arXiv nonexclusive；repo Apache-2.0 commit `9fd2010d`）**：四类 world expert tokens（semantic interaction / geometric structure via VGGT / dynamic evolution via V-JEPA2.1 / ego trajectory）+ Qwen3-VL-2B + HMEF flow 多专家融合；Wan2.2-5B 仅视频预训练/视频生成，不用于规划推理；论文**单前视 NAVSIM v1 PDMS 90.0、v2 EPDMS 90.0、FVD 32.7**；训练三阶段 48k/40k/60k steps，64/32/16×A800 ~74/70/20h；推理配置 10 flow steps、`action_horizon=8` @2Hz、单 `cam_f0` 512×1024 + 4 历史 ego pose + ego_status8。
281. **CoWorld-VLA 发布/许可边界**：repo 发布推理代码 + VLM feature cache builder + NAVSIM PDM eval，**训练代码未发布**；HF 权重 `hmq1211/CoWorld-VLA` 仅 README 声称发布，本环境 HF 超时**未核验/未下载**；根 Apache-2.0 但 vendored VGGT/V-JEPA 文件带 Meta/Facebook 版权头且未附第三方 LICENSE/NOTICE；无 CARLA/B2D、无 6V/LiDAR、无 work-zone；只进多专家 world token/HMEF 方法 watchlist。
282. **CoWorld-VLA 代码级契约/坑**：`Qwen3VLWrapper` 硬编码 `attn_implementation="flash_attention_2"`（requirements 只注释可选），cached 模式仍构造 Qwen wrapper；`transformers>=4.45.0` 下界过松但 import `Qwen3VLForConditionalGeneration`；feature cache 只缓存 Qwen hidden/indices，**VGGT 与 V-JEPA2.1 ViT-G 仍在线推理**，还需 Qwen3-VL-2B/VGGT/V-JEPA 权重和图像；`skip_images` 未在 agent 启用；eval/docs 只覆盖 **NAVSIM v1.1 PDM**，merge 仅经典 PDM 字段、无 v2 EPDMS 聚合；逐 token 异常标 `valid=false, score=0.0` 但均值**只统计 valid 行**，须核对有效场景数；CPU only 未 import/跑模型。
283. **Reflect-VLA（arXiv 2610.13453v1，2026-10-09，14 页；arXiv 未声明 venue/录用；paper arXiv nonexclusive）**：Reflective Guidance（评测器+参考轨迹生成 Verdict/Diagnosis/Expert Alignment/Refinement Directive）训练期特权 + 三阶段 Qwen3.5-0.8B/2B/4B 教师 + **Dual-OPSD**（PDMS 路由阈值 s=0.85；可靠自模仿/风险 top-64 reverse KL）；单前视图+ego 状态/命令/历史轨迹，轨迹 0.01m/0.01rad special tokens；论文 NAVSIM v1 PDMS **89.3/90.0/91.5**、v2 EPDMS **88.8/89.5/91.2**、B2D **DS 76.03/77.39/80.15、SR 54.54/55.90/59.09%**；8×H20，OPSD 1.3/1.7/2.4h vs GRPO 5.3/22.3/33.4h per 10k samples（4.1×/13.1×/13.9×）；未报告延迟/VRAM；repo `693a45eb` 仅 README+2 图，**无代码/权重/LICENSE**，Release Checklist 全未勾选；无 6V/CARLA/B2D rig 细节；只做“特权指导+风险路由 OPSD”方法 watchlist，非 S7 部署；无 work-zone/S5。
284. **DriveDreamer-Policy（NeurIPS 2026 accepted，arXiv 2604.01765v1；paper CC BY-NC-ND 4.0 vs repo Apache-2.0 commit `f35fe783`）**：Qwen3-VL-2B + PPD depth（DA3 伪深度，64 queries）+ Wan2.1 video（9帧/144×256，64 queries）+ flow DiT action（8 queries，8 wp @0.5s=4s），causal depth→video→action mask；输入 3 前视相机 576×1024 + 导航命令 + 当前 action/state，无 LiDAR；100k steps/batch32/8×H20；论文 NAVSIM v1 **PDMS 89.2**、v2 **EPDMS 88.7**、video FVD53.59、depth AbsRel8.1；world 消融 无world88.0/depth88.5/video88.9/both89.2；HF 权重 `yangzhou99/DriveDreamer-Policy` 超时未核验。
285. **DriveDreamer-Policy 代码级坑**：`8-train.sh` 传 `--w_depth 1`；`infer.py` `VLAAgent` 不覆盖 saved config 的 `w_depth`，`infer_not_load_wan=1` 只跳过 Wan；若 `w_depth=1` 初始化仍加载 PPD（硬编码 `depth_model_ckpts/ppd.pth` + `depth_anything_v2_vitl.pth`），`data_cfg.w_depth=0` 在模型构建后仅影响 dataset → action-only 推理仍可能要 depth 权重/patch；`predict_action_infer_1d` 硬编码 `.cuda()`/autocast cuda，`--device cpu` 无效；`flash_attn==2.7.4.post1`/torch2.5.1/transformers4.57.0/FA2 固定；`ver_1225=1/2` 两套动作格式与硬编码 navtrain 统计；checkpoint `strict=False`；两套 NAVSIM v2/v1.1 env；论文/README video backbone 命名不一致（Wan-2.1-T2V-1.3B vs Wan2.1-Fun-V1.1-1.3B-InP）；只做 depth→video→action 接口方法 watchlist，非 S7 6V。
286. **DriveWLA（arXiv 2610.17903v2，2026-11-30，18 页；未声明 venue；paper arXiv nonexclusive；无公开代码/权重）**：MoT 三专家 World（LTX-Video-2B，4帧前视768×1344，28-block DiT hidden2048，future latent 高斯，layer-wise reps 不迭代解码）+ Language（冻结 InternVL3-2B +28-block adapter hidden512，当前前视448×448）+ Action（28-block DiT hidden512，flow matching，8 wp @0.5s=4s，4历史ego pose@2Hz+state+command）；Cross-Expert Attention W↔L 双向/A 只读不回流；IL 30ep/16×A100/batch16/lr3e-5；Flow-GRPO factorized advantage+variance shrink τ0.1/LoRA rank16/10步Euler；NAVSIM v1 **92.3 PDMS**、v2 **90.1 EPDMS**。
287. **DriveWLA 口径/边界**：zero-shot **HUGSIM** 闭环（436 scenarios，**non-CARLA 3DGS**）HD-Score 41.47/PDMS54.92；nuScenes zero-shot L2 0.94m/col0.09%；**Bench2Drive 只是开环 recorded-observation L2 1.61m/col1.06%，不是闭环保真 DS/SR**；采样延迟（IL90.8 ckpt）10步970ms（硬件未注明），RL92.3 延迟/VRAM 未报；单前视相机、非6V/CARLA闭环、无work-zone/S5；只做 cross-expert attention+Flow-GRPO 方法 watchlist，非 S7 部署。
288. **WA-JEPA（arXiv 2608.20974v2，CC BY 4.0，无声明 venue；repo Apache-2.0 commit `bec29660`）**：V-JEPA 2.1 ViT-L/16 + hybrid future-masked pretraining（Full+patch）+ future latent flow matching + joint future-action predictor（12层512/8heads）；4 相机 cam_l0/f0/r0/b0 × 4 历史帧 256×512，8点@2Hz；480.9M trainable/787.7M incl EMA；Stage1 64×A800 + Stage2 32×A800；NAVSIM **v2.2 EPDMS 91.7**（EPDMS*88.0）、**v1.1 PDMS 91.8**、**HUGSIM 436 zero-shot HD-Score 0.4462**（non-CARLA 3DGS）；无延迟/VRAM报告。
289. **WA-JEPA 契约/边界**：NAVSIM 只取历史4帧（无未来传感器泄漏，`lidar_pc=False`）；NAVSIM presets `require_pretrained:true`/`allow_partial_load:false` 且需 Meta V-JEPA 2.1 encoder，HUGSIM preset 禁 pretrained 严格加载完整 ckpt；HUGSIM adapter 固化相机 map/CAM_BACK、4Hz→2Hz stride2、command map `[2,0,1]`、输出 `(-y,x)`、fp32+bf16 autocast、commit ead17f2/PR57 heading fix；两套 NAVSIM env 同 distribution name shadow 且 torch 注释>=2.1 vs NAVSIM pin2.0.1；HF/Meta 权重未核；4相机非6V/无LiDAR/无CARLA-B2D/work-zone；方法watchlist。
290. **DriveWorld-VLA（ICML 2026，arXiv 2602.06521v1，CC BY 4.0；repo `liulin815/DriveWorld-VLA` commit `830b5c04` 无根 LICENSE、仅 NavSim、Baidu Pan 权重未核）**：InternVL3-2B + latent BEV world model 共享 hidden；三阶段（joint Lseg+Lact → action-conditioned flow DiT → future-guided reward/seg refinement）；论文 NAVSIM v1 **PDMS 91.3**（子指标 EP paper85.9 vs README81.9）、v2 **EPDMS 86.8**、nuScenes L2 **0.61m/col0.16%**；8×H20 三阶段各20ep 总~120h（README 24h/80GB）。
291. **DriveWorld-VLA 代码级关键问题**：① 默认 `SceneLoader.get_agent_input_from_token(use_fut_frames=True)` → AgentInput 含 10 未来帧；feature builder 读 frame11 未来 3 相机+LiDAR，future BEV 设入 `results["flatten_bev_feature_1"]`，latent DiT 与 Seg reward 都用它条件化/选轨迹 → **评测用未来帧非因果泄漏**；② `build_tfu_sensors([3,11])` 含 `lidar_pc`，feature builder 用当前/未来 LiDAR 直方图 → 实际 3前视相机+LiDAR，论文 3×C 表不完整；③ 论文 BEVFormer vs 代码 TransfuserBackboneLatent；④ README 错 arXiv 2506.08052、过期 config/script 路径（不存在 `run_ImagineWorld_stage1/2.sh`、`CONFIG_NAME=default` 不存在、stage2 类名 Stage4）；⑤ 硬编码 `/e2e-data/evad-tech-vla/liulin/...` 与 `pkl_dir` 写文件无 makedirs；⑥ CUDA 硬编码/旧 env/strict=False/无根 license；仅方法 watchlist，非 S7 因果/6V，无 work-zone/S5。
292. **DriveWAM（arXiv 2605.28544v1，2026-05-27；paper arXiv nonexclusive；README/repo 称 NeurIPS 2026；repo Apache-2.0 commit `3adfdf1e`）**：Wan2.2-TI2V-5B（LingBot-VA base 初始化）视频扩散 transformer 改成自回归 video-action policy；统一 video/action token 联合 flow matching（video + βa=1 action），先生成未来视频 latent 再由 action decoder 反解动作；冻结 Qwen3-VL-8B 生成 chunk 级 scene-evolving guidance（时间局部化 cross-attention）；Selective KV memory（双池 relevance-redundancy，λ0.07，448/160）；单前视 256×448、无 LiDAR；48×H20，NAVSIM 100k steps/PhysicalAI 50k（README 写 50k 冲突）；NAVSIM v1 PDMS **90.1**（NC98.3/DAC98.1/TTC95.2/C100/EP84.3）；PhysicalAI 1k **ADE/FDE 0.47/1.35@3s、0.83/2.47@4s**（5B+8B）；单 H20 per-chunk 125ms VLM+372ms video+765ms action≈1262ms（5-step≈871ms、0.84/2.45）；无 VRAM 报告；weights/base/Qwen/数据未核。
293. **DriveWAM 代码级问题**：① NAVSIM eval 因果（只编码当前帧 `images[:,:1]`、action 条件 zeros、future mask 只给 shape、未来值不参与），无 LiDAR；② **PhysicalAI eval 用 GT updates**：每步预测后把 GT video latent/GT action chunk 注册进 KV cache；`actions_to_trajectory_with_reset` 每 chunk 重置到 GT 累积位置；`compute_ade_fde` 输出 full-clip ADE + chunk-end FDE，非论文 3s/4s 分档；③ **Table 2 0.83/2.47 = Table 5 Full-cache 行**（Selective 0.89/2.52，0.25GB/1.44 GFLOPs vs 3.07GB/17.37）；主 `eval.py` 非 SelectiveKV，独立 `eval_selective_kv.py`；④ NAVSIM eval 不用 Qwen3-VL（只 command prompt+UMT5）；Qwen guidance 仅 PhysicalAI 离线/预生成 JSON（1000 clips: 996×chunks0..4 + 4×chunks0..3）；⑤ README eval 用 `--checkpoint-path` vs parser `--checkpoint`；`requirements-navsim.txt` 缺失；PhysicalAI default `DriveWAM/src/...` 硬编码且 README 未传 flags；`environment.yml` 称 flash-attn optional 但 `model.py` 顶层强制 import flash_attn、eval 硬编码 `attn_mode="flashattn"`；torch2.9.0+cu126/FA2.8.3/Python3.10；⑥ eval 硬编码 CUDA/默认 8 GPU/无 CPU；from_pretrained 只存 missing/unexpected 不报错；VAE/tokenizer/UMT5 需本地 `lingbot-va/lingbot-va-base` 权重；根 Apache 但 weights/base/Qwen/PhysicalAI 数据许可未核。
294. **Drive-JEPA（arXiv 2601.22032v2，2026-07-02，CC BY 4.0；未声明 venue/录用；repo Apache-2.0 commit `548bb821`，setup classifier 非商用冲突）**：330h 驾驶视频（CoVLA/DrivingDojo/OpenScene，8帧 512×256@2Hz）V-JEPA 预训练 ViT/L（8×H800 50 epochs≈3天）；perception-free（单前视 2 帧+ego status，transformer decoder）NAVSIM v1 **89.0 PDMS**；perception-based proposal-centric（32 proposals/4 WADA refiners/6-logit scorer）+ NAVSIM v2 simulator MTD 伪教师（θ0.95、anchors 8192、Npseudo 0/1/2/4/8=87.2/87.8/87.7/87.8/87.5）+ momentum-aware comfort 重选；planner 2×A30 20ep batch64；v1 ResNet34 **91.5**、ViT/L **93.7**（README/checklist 写 93.3 冲突）、v2 ResNet34 85.4/ViT/L **87.8** EPDMS；B2D 论文 Table4 SR36.82%/DS64.52 但代码/checkpoint 未发布；无延迟/VRAM。
295. **Drive-JEPA 代码级问题**：① 输入因果无未来帧泄漏（ViT/L/free 只取 `cameras[-1]`/`[-2]` 当前+前帧；target 只 future trajectory 监督；`lidar_pc=[]`；LiDAR helper 注释/未调用）；② ResNet34 变体实际用 **4 路环视相机单帧**（`bev_feature_build.py` 遍历 b0/f0/l0/r0，config 注释明确 4 surround cameras），与论文“仅前视相机”不符；ViT/L 只 cam_f0 但 sensor config 仍请求 l0/r0/b0（未用）；③ v1 ResNet yaml `proposal_num=64/num_pseudo_targets=1` vs v2 32/2 vs 论文 32；ResNet 训练 25 epochs vs 论文 20；v1 eval 脚本硬编码作者 `/home/linhan/...`；v2 scripts 无 PYTHONPATH guard；v2 unique name 仍 `pad_feature/pad_target`；④ CWD 相对 `./data/8192.npy`、`./vjepa2/configs/eval/vitl/in1k.yaml` 和 `$NAVSIM_EXP_ROOT/Drive-JEPA-cache/vitl_merge_3dataset_e50.pt`；requirements numpy1.24.0、mmcv_full1.7.2+mmdet2.28.2（cu121/torch2.1 index）、`mmcv.utils.ext_loader` CUDA deformable attn；ResNet34 timm pretrained 下载；Python3.9/torch2.1.0+cu121；无 CPU/3090 smoke；⑤ 训练依赖 HF cache 的 `train_metric_cache[_v2_pruned]`/anchors scores 与 PDMSimulator/PDMScorer 伪教师；checkpoint strict load_state_dict；⑥ v2 `calibrate_score` 需要 `past_ego_simulated_states/observation_interval/metric_cache` 但 feature builder 不产出（guarded/TODO 未闭环）；⑦ 无视频预训练 recipe；HF cache/权重/metric caches 未核；setup 非商用 classifier vs Apache 冲突；⑧ 仅 NAVSIM v1/v2 开环，B2D `b2d_agent.yaml` 指向 PAD baseline、无 Drive-JEPA B2D checkpoint；无 6V/CARLA/work-zone。

296. **Latent-WAM（arXiv 2603.24581v2，2026-10-18，19 页；ACM MM 2026 Poster DOI 10.1145/3767308.3835210；ACM PDF CC BY 4.0 vs arXiv abs nonexclusive；repo yukki555/Latent-WAM Apache-2.0 commit `504508a7`）**：perception-free NAVSIM 规划器；SCWE = DINOv2-Base（86.6M）+ 每视角 16 learnable scene queries + WorldMirror 几何蒸馏（2048-d patch features 离线 cache，推理不用）；DLWM = 训练期因果 transformer +3D-RoPE +[-1.5,0,2,4]s 四帧 teacher-forcing 预测未来 world status/ego status（EMA target encoder，总191M/可训练104M，推理丢弃）；Trajectory decoder 4层/4 modes 按 command argmax 选，8 poses@0.5s；推理 104M/A100 107ms（100+6ms）；3 相机当前帧 224×448 + ego_status8，无 LiDAR；**NAVSIM v2 EPDMS 89.3**（NC98.1/DAC97.3/DDC99.6/TLC99.8/EP87.7/TTC97.3/LK97.6/HC98.1/EC87.3）；HUGSIM 436 zero-shot 45.9 RC/28.9 HD（非CARLA 3DGS，paper-only无代码）；32×A100 100ep global batch512 vs release launcher 64卡；无本地 GPU/VRAM。
297. **Latent-WAM 代码级/许可问题**：① 推理只取 current frame index3 的 cam_l0/cam_f0/cam_r0 + ego_status，lidar_pc=False，不用 DLWM/WorldMirror/future（无未来泄漏）；② eval `latent_wam_epdms.py` 强制 CUDA、单阶段 navtest、human_penalty_filter=True 默认、all rows valid=True、average_all_frames mean(skipna)，相邻前帧只用于 two-frame extended comfort；CLI JSON `epdms` 打印原始 score（未×100，README/docs 要×100）；③ checkpoint 严格 safetensors/ckpt weights_only=True、只允裸或统一 agent.model. 前缀，strict_checkpoint=True 报 missing/unexpected；公开 safetensors 不含 optimizer/target encoder；④ DINOv2 默认 HF 自动下载；训练 cache 需 WorldMirror submodule/权重抽 geometry `[N,3,519,2048]`（images `[N,3,224,448,3]`、ego `[N,8]`、四帧+future traj `[8,3]`）；⑤ 默认 `all_navtrain_training` 合并 train+val logs 且 5 val batches 来自训练子集非 held-out（`TRAINING_CONFIG=default_training` 才分开）；public YAML block_causal vs docs released model/July run block_diagonal（eval 不影响）；⑥ WorldMirror submodule Tencent HunyuanWorld-Mirror Community License 有限制；NOTICE 明说 released weights 经 WorldMirror feature supervision 训练，**权重是否构成衍生作品是法律问题，公开分发前需法务批准**；ModelScope 权重预期 SHA256 b25a52e3... 未核/未下；无 HUGSIM/CARLA/6V/work-zone；方法watchlist。
298. **DriveFuture（arXiv 2605.09701v1，2026-05-10，24页/7图；CC BY 4.0；PDF Preprint/arXiv 无 venue；NeurIPS 2026 Poster 页面列出；repo damonxzhou/DriveFuture commit `c41dbafe` 空壳）**：future-conditioned latent world model；TransFuser pipeline + 条件扩散 DiT（5层，100 proposals，8 poses@0.5s=4s）+ 可选 GTRS-Dense scorer；输入 2帧+两条 3相机拼接全景（front=lf/f/rf, rear=lr/r/rr，各2048×512）+ego status，未提 LiDAR；BEV Z_t 65×256（64 tokens+ego token）；K=16 future queries 由 Z_t+trajectory token 预测未来 latent；Future Alignment Adapter 单层 MHCA 对 stop-grad GT future BEV grounding；LatentAlign sigmoid 课程；推理旁路 adapter 用预测 future latent + PFG（CFG unconditional/kinematic/Tweedie，w_kin1.5/w_tw2.5/rho0.7/nu0.3）；训练 8×5090、100–130ep、Adam1e-4、batch16+accum5、bf16、λplan=λbev=10；**NAVSIM-v2 navhard 55.5 EPDMS（with GTRS-Dense；无 scorer full 34.6）/navtest 89.9 corrected（86.4 EPDMS*）/v1 90.7 PDMS**；无参数/延迟/VRAM。
299. **DriveFuture 仓库/许可/可审计性**：repo 仅 3 blobs（README 3483B、PNG 1,016,001B、`assets/submission.pkl` **2 字节 CRLF 空占位**），**无 LICENSE（GitHub null）/无源码/config/权重**；README 写 code/checkpoints TBD 且 Getting Started 残缺 `ing started from NAVSIM environment preparation]`；无法验证因果 inference/输入 sensor/preprocess/checkpoint/GTRS 调用/复现/许可；navhard 55.5 依赖外部 GTRS-Dense scorer；2 帧+6相机全景 2048×512 非 S7 fixed-rig 6V；无 CARLA/B2D/work-zone；方法 watchlist。

300. **MOVER（arXiv 2611.30022v1，2026-11-23，21 页；UT Austin+ETH Zurich；paper arXiv nonexclusive，无 venue；无 code/weights，GitHub search 0）**：在 ResWorld residual BEV world model 上加互补 event-routing；N=8 learned spatial events + soft masks；training-only history-occlusion teacher 删一帧 past history（保留 current）得 sensitivity v_j 与 pooled residual d_j，c_j=z(v)-βz(d), β=1；student router unperturbed history 单次前向 KL 蒸馏；fixed-mass ρ0.25 分布同时缩放 low-rank future BEV write 与 trajectory-conditioned event read；loss+L_pos+L_clr（0.2m margin）；nuScenes 主 non-⋄（无 direct planner ego status）VAD L2 0.2845/CR0.0445%、UniAD L2 0.5528/CR0.1172%（ResWorld 0.35/0.07、0.65/0.23；UniAD CR 0.23→0.12，18 endpoint collisions/15,357）；⋄ 0.24/0.03、0.50/0.09%；B2D BridgeDrive-LEAD（CARLA0.9.15，original 220，LEAD expert）seed0 DS96.61/SR90.00%（198/220），3-seed 96.52±0.65/89.85±1.14% vs uniform 95.92±0.40/88.64±0.46%、matched FT 95.58±0.42/88.18±0.79%、published 96.34±0.55/89.25%；paired DS vs uniform +0.60 CI[-0.47,1.67] 不显著；RTX3090 42.5ms（+4.1ms，23.5FPS）/296.3GFLOPs，Orin-X 70.5ms/1518MB/14.2FPS。
301. **MOVER 审计/统计边界**：无 code/weights/project page，无法验证实现/输入/checkpoint/B2D adaptation/复现；teacher model-relative 非 object/causal 标签；Fig1 static actors routing 0.131/0.117 近 uniform0.125；traffic cohort 增益 broad（waiting/stopped/occluded+0.12-0.14m、dynamic+0.17m、background+0.07m）非 selective static；fixed-checkpoint route swap waypoint 仅 8.2mm/1.6mm vs separately trained B0/B2 36.9–75.7mm → 主要训练期 prior；nuScenes 无 seed variance/collision directional；B2D DS 差 CI 跨 0、SR vs matched FT 才排除 0，作者称只比 published mean 高 0.18 DS、非 closed-loop safety gain；无 6V/fixed-rig/CARLA agent/work-zone/S5；方法 watchlist。
302. **EponaX（arXiv 2611.35081v1，2026-11-25，Technical Report 31页/15图/12表；CC BY 4.0；无 venue；Horizon Robotics+15作者）**：Qwen3-VL-2B 28层 backbone（3.1B total/2.4B retained 部署）；3 历史帧×6 相机+结构化导航，部署不用当前 ego action；非对称 token：front DINO-Tok 512 tokens + MVTok 5 surround 640 tokens + 9 nav +2 boundary = N1163/frame；训练期 RGB/depth/semantic heads 562M/109.4M/58M（horizon1-20s）部署关闭；~35K h 视频×1024 H20 预训练；frozen WALT AE+TrajDiT 5 Euler steps+TrajLoop 28层；NAVSIM SFT+Flow-GRPO（G8/R5，4×8 GPU）；NAVSIM v1 PDMS 91.9→92.5，v2 navtest EPDMS 91.1→91.8，navhard combined 48.3；单轨迹，单4090 NAVSIM；zero-shot nuScenes L2 0.85/col0.05%、Bench2Drive 仅开环 transfer L2 1.18/col1.33%（非DS/SR）；上海4路线×3laps≈240km，2×RTX5090 10Hz，64总干预（18/16/18/12），24/570红绿灯（4.2%），导航遵循~98%，12 safety-related（pooled~5/100km；R1 10.3/R2,R3 3.4/R4 3.3）。
303. **EponaX 仓库/许可/部署 caveat**：repo GarlicBa/EponaX commit 2918617e 仅静态 React/Vite 项目页（1.03GiB/485 blobs/400 public files 702.5MB media），无 LICENSE/code/config/weights；benchmark-data.ts 与论文表格一致、publication.ts 仅 Paper+HF paper、demo-manifest 41 drives；HF API超时/权重未核；paper CC BY4.0，repo 无 LICENSE/NOTICE，FigS1 Gaode Maps+OSM ODbL 归属但 asset/权重再分发需澄清；own 6相机 rig（front wide120.3×65.2/3840×2160@40fps、narrow30×17、side101.2×80、rear60.2×47@30fps、fisheye207×171.6）非 S7 fixed-rig 6V、3帧、无LiDAR/radar、不用ego action；2×RTX5090 10Hz未报ms/VRAM；Bench2Drive仅开环、无CARLA-B2D/work-zone；R1 ablations单圈非配对；工程/方法watchlist。
304. **DriveDistill（arXiv 2612.21380v1，2026-12-14，20 页，CC BY 4.0，无 venue；CMU；repo jehrenstonemann/DriveDistill commit a26affaa Apache-2.0，2 stars/581 blobs，无权重）**：统一 VLA 蒸馏；SimLingo 学生 EVA-02-Base+12层512 Llama tiny（vision-only 137.63M/vision+language 535.22M vs 教师 957.20M）；离线 visual/query/waypoint/language KD + on-policy action correction（30 B2D 路线/10 场景族，TM seeds 1/2，≥0.5m 分歧，5%/epoch，仅 adaptor lr1e-7、3600 steps、λ0.2）+ 冻结驾驶策略独立 10 epoch 2-GPU 语言分支（CE+offline KL0.8+on-policy prefix KL1.0）；B2D 旧220 CARLA0.9.15 A40 延迟：SimLingo 教师 87.75 DS/70.91 SR/85.35 commentary/1055.23ms；学生 V+L 87.08/65.91/81.42/233.05ms（4.5×），vision-only 87.08/65.91/17.48ms（60.4×）；消融 GT-only 82.02/58.64/77.45→offline 85.35/64.55/79.36→on-policy 87.08/65.91/81.42。OmniDrive nuScenes 开环 L2 0.33→0.34m、col0.30→0.31%、ROUGE-L0.2244→0.2439、延迟4760.55→590.88ms（8.1×）/vision-only385.85ms（12.3×），无 OmniDrive CARLA。
305. **DriveDistill 审计/caveat**：repo 有完整训练/评测代码但 0 权重/数据，教师 epoch=013.ckpt、EVA-02 ImageNet、SimLingo 数据（Wayve 非商用）、语言标签外供；项目页仅 GitHub；HF未核；学生 agent 单前视 1024×512 FOV110 @[-1.5,0,2.0]，硬编码 K/外参、底部30% crop，无 6V/LiDAR/radar；默认 220 split XML==bench2drive220.xml 旧220（非0.0.4）；论文附录称严格加载，但 agent/training 均 strict=False 仅打印/零交集才报错；论文复现 SimLingo 教师87.75/70.91 高于此前公开SimLingo数字（85.07等），无 checkpoint 无法核验；A40 延迟非3090；无 work-zone/S5；方法/效率 watchlist，非 S7 可部署。
306. **BridgeSim（arXiv 2604.10856v1，2026-04-12，26页，CoRL 2026，CC BY-NC-SA 4.0，UCLA/UCSD/Qualcomm；repo VAIL-UCLA/BridgeSim commit d8495aff，58 stars/2440 blobs/107MB tree，无根LICENSE）**：MetaDrive/ScenarioNet 非CARLA跨模拟器闭环平台；NavSIM/NavHard 421、WOMD 400、nuScenes 143 场景；10Hz open/closed-loop，rr5/8s 与 4/8/12/16s 长时域；traffic no_traffic/log_replay/IDM + ADV-BMT 离线扰动；可选2D ray/depth point-cloud LiDAR，无radar；渲染6cam 1600×900 FOV70/110（实际EnvironmentManager单RGBCamera900×900，仅setFov）非fixed-rig。OL-CL gap 分解=observational shift + objective mismatch/biased Q；TTA=flow-matching BEV calibrator+truncated Q（Eq6）+adaptive replan。论文 NavHard TTA DD67.84/79.77(+24.55)、DDv2 61.46/76.86(+31.65)、RAP80.92/91.68(+28.84)；Reactive IDM TTA +17.4/+22.0/+19.1 DS（RAP79.07/90.92）；Safety-Critical +16.3/+19.5/+14.1 DS（RAP65.94/82.01）；NAVSIM预训练模型与B2D模型在跨模拟器上大幅掉分。
307. **BridgeSim 审计/caveat**：GitHub license null/无根LICENSE，README Apache-2.0 vs setup MIT vs nested B2D CC BY-NC-ND vs paper CC BY-NC-SA；HF权重未核；docs/TTA占位74B、README未勾TTA/adversarial，但 TTA_scorer.py 存在（--trajectory-scorer tta；plan continuity+agent线性外推碰撞+EPDMS-like heuristic，非论文Eq6字面truncated Q）；BEV flow-matching calibrator代码存在但docs/eval README仍写未实现；CLI traffic仅 no_traffic/log_replay/IDM，adversarial仅离线ADV-BMT；仅1顶层单测；依赖重（Python3.9/torch2.7.1+cu118/numpy2.0.2/cupy/nuplan_devkit/Panda3D headless OpenGL；b2d Python3.8/torch2.4.1+cu118），GPU+外部数据/权重；论文TTA HC/EC部分下降、README LEAD 55.61/71.49 与论文26.34/54.02 不一致；无本地运行/无work-zone/S5，非CARLA/S7替代，环境/方法watchlist。
308. **Reins（arXiv 2612.22840v1，2026-12-14，26页，CC BY 4.0，无venue；valeo.ai/APTIKAL-LIG-UGA；repo valeoai/Reins commit 1b7b58b MIT，523 blobs/13.9MB，1 star，无权重）**：frontier coding agent（Claude Code/Codex/Antigravity）通过暂停式 CARLA 0.9.15 probe+MCP `carla`（probe/read/write_script/run_script）+代码沙箱+感知工具驾驶，20Hz 但每 tick 暂停，`apply_plan` ego-frame waypoints+target speed+burst ticks+强制 why，`clearance` 车体/扫掠间距；三文档解释车体/控制器（2.44/2.45/0.92m，CAM_FRONT -1.5m，lookahead lag0.2m）；感知 cam/depseg(Depth Pro2+SAM3)/bev(TFv6 vision-only)/gt；默认4相机、TFV6_CAMERAS=1 8相机，无LiDAR/radar。结果：B2D 220 Gemini4Neon 94.52/83.18、GPT6.2Sol 87.10/69.55、Opus5.5 82.94/56.36（vs MCL-VLA 92.59/80.76、TFv6 cam91.60）；F2D 100对：Gemini HM88.2→89.4(+1.4%，唯一sensor方法不降)、Opus76.5→73.3(-4.2%)、Sol79.2→72.3(-8.8%)、BridgeDrive LiDAR93.3→78.3(-16%)、TFv6 91.7→74.8(-18.4%)、MCL-VLA84.7→72.3(-14.6%)、PDM-Lite特权96.3→94.6(-1.7%)；dev10 guide control关键（Sol harness59.3→full79.8 CAM、GT55→99.7；3行控制79/92.7）；blind→sighted Gemini B2D87.8→94.5/F2DgenHM76.7→86.9；sway35–48 vs22cm。
309. **Reins 审计/caveat**：**setup 钉 B2D 0.0.4 commit 7ec25d1c 却 split 旧 bench2drive220.xml**（与旧220 220/220 id-town 一致，与 0.0.4 val 仅2/220重叠）→B2D结果是旧220，不能与0.0.4混比；F2D vendored MIT 200 routes+leaderboard/scenario_runner 但需单独12.8GB定制CARLA build（30 assets，stock0.9.15静默替换blueprint），held-out、无tick cap/慢速罚DS/outside-lane不计SR/route point≤200m；无权重，需外部已登录CLI/API+外网，图像/遥测外发、模型版本漂移、2–20M tokens/route/7–41s per decision/5.7–19.5min route/96.5–98.2%缓存tokens、off-board非实时；Depth Pro2 research-only/SAM3 gated/LEAD外部条款/B2D NC-ND；FAIL2DRIVE.md/driving_loop引用缺失run_eval.sh/HANDOFF.md/OPERATOR_GUIDE.md；无本地运行；非S7/S5，agentic upper-bound/长尾标注/F2D协议watchlist。
310. **KKT-Driving（arXiv 2612.22782v1，2026-12-14，40页，arXiv nonexclusive，无venue；北航杭州/清华/港城大；repo lechenh/KKT-Driving commit 47369611，834KB/24 blobs/2 stars，无LICENSE/无weights）**：训练期非对称学习；DAC/NC/TTC 可微物理安全代价（KKT启发边界敏感/远场衰减/有界激活；41插值步 SDF softplus/SAT gap×责任权重/制动TTC/softmax worst τ0.1）+ near-optimal 专家目标（PDMS≥99且距最高≤0.25pp、min raw mean L1、平局保nominal、human fallback；98,795替换/2,133 human）；无额外推理参数/开销；NAVSIM v1 Drive-JEPA 单前视2帧256×512→冻结ViT-L 128 tokens+status8→3enc/3dec（256/8heads/8queries，covariance layer3），310.12M总/5.83M可训(1.88%)；Stage I epoch2 91.3940；Stage II epoch3 **92.2628 PDMS**（NC98.43/DAC98.62/TTC94.72/EP89.12/C99.93/DDC96.99，zeros347）；单RTX3090 24GB FP32 batch32；train JSON epochs total0.6111→0.5708→0.5506/peak~3.33GB/507–623s；消融 human no/full89.95→91.26、near-opt88.48→92.26（+3.78）、交互+2.47 CI[1.76,3.24]；near-opt δ0.25 92.2628 vs strict92.0517/random90.7335/highest92.1650；softplus92.26 vs hinge91.94；softmax92.2628 vs LogSumExp91.4066；LTF3cam84.15→88.21。
311. **KKT-Driving 审计/caveat**：repo 只发 planner/缓存训练/smoke，**README+SHA256SUMS 列 weights/anchor|stage1|full|covariance.pt 但 tree 无 weights/**，无 release/HF链接，smoke/load_planner strict=True 不可开箱运行；**无 LICENSE（GitHub null）**；无 visual encoder/raw images/DriveSTA experts/NAVSIM evaluator；CACHE 需 visual shards（512行，img_feat[128,256]/status8/traj[8,3]）、physical index/NPZ（tracks[41,N,5+]/map SDF/polygon WKB）、experts.npz[98795,8,3]；train.py 硬断言100928/98795 无子集；README archived NavTest 含 exploratory comparisons 非新held-out；LTF表3相机2epochs与主表1C不同；无CARLA/B2D/6V/LiDAR/radar/work-zone/S5；无本地GPU/权重/数据（未实测）；训练期安全损失/专家选择方法watchlist。

312. **Coarse-to-Refine（C2R，arXiv 2612.04922v1，2026-12-03，36页，NeurIPS 2026 Poster，arXiv nonexclusive-distrib 1.0；repo Mashiroln/Coarse2Refine commit a5796bf Apache-2.0，405 blobs/235KB，HF 未核/无权重）**：Qwen3-VL-4B 单次自回归 pass **粗轨迹 τc→显式 refinement reasoning→精轨迹 τf**，推理只用最终 τf；GSRS（Qwen3-VL-235B 标注 + warmup 采样候选经 NAVSIM scorer 选 refined τf）+ C2R SFT + RLVR/SWSAPO（PDMS reward，GRPO/SAPO soft gating，segment weights 0.25/0.70/1.60）；输入单前视 cam_f0 + command + 4 ego 帧（1.5s@2Hz），输出 8×3@2Hz（4s），navtrain 反归一化/simscale raw/constant-velocity fallback；结果（未复现）：NAVSIM v1 **92.1 PDMS**、v2 **87.2 EPDMS（†90.4）**、NavHard **49.6** scorer / **34.0** navtrain 非scorer / **42.8** SimScale；训练 8×H100（SFT~62/RLVR~144 H100-h），H20 vLLM BF16 **1.98s/scene**；无 CARLA/B2D/6V/S5，方法watchlist。
313. **C2R 审计/caveat**：repo 无权重/数据，README 指向 HF `MashiroLn/Coarse2Refine` 的 navtrain/SimScale RL checkpoints + annotations（103,259/204,393 examples），HF API 超时未核/未下载；docs/quick_start.md、docs/deploy.md 仍为 Curious-VLA/Qwen2.5-VL-3B 旧内容并链接 `MashiroLn/Curious-VLA`，scripts/run_eval.sh 仍 `AGENT_NAME=navsim_qwen_norm_cot_baseline_agent`/`TEMPLATE=qwen2_vl`，scripts/run_rl_train.sh symlink 指向 Curious-VLA 配置；C2R 入口为 `run_c2r_pdm_score_evaluation.sh` + `agent=coarse2refine` 与 `configs/c2r/train_rl.sh`；datasets/RL 路径 `/path/to` 占位；Qwen3-VL-4B/LLaMA-Factory/vLLM/NAVSIM 条款独立；单前视/NAVSIM only，不改 S7 6V/S5；未本地运行（未实测）。
314. **GaLaDrive（arXiv 2612.22137v1，2026-12-14，16页，arXiv nonexclusive-distrib 1.0，无venue；repo SYangKay/GaLaDrive commit fade8450，157 blobs/75.7KB，无根LICENSE，checkpoint未发布/GUSD非商用notice）**：语义高斯隐空间高效 WAM；Gaussian Perception R50-FPN（OPUS init）融合当前帧 **8相机320×608+标定**→800 seeds/**28,800 Gaussians×21属性**；GaussianAE **512×32**；WorldDiT/ActionDiT 各12层/768/12heads，单向MoT，独立flow matching，默认 **W1/A2**（一次world评估缓存K/V+两次action Euler）；42维causal ego state+nav command，无LiDAR/radar、无视觉历史（`history_frames:0`）；输出8×3@0.5s（4s）；结果（未复现）：NAVSIM v2 **Navtest 90.0 EPDMS**、**Navhard 36.7 EPDMS**（S1/S2 reactive combined 显示在 S1 行）；**421M online、140ms、1.95GB peak（单A100 batch1）**；occ mIoU 12.55/11.58/10.59/9.37%（1/2/3/4s）；4阶段8×B200（576,025 frames/85,109 anchors）；NAVSIM v2 only，无CARLA/B2D/6V/S5，world-action/表征watchlist。
315. **GaLaDrive 审计/caveat**：**无 root LICENSE**（README anonymous review），`THIRD_PARTY_NOTICES.md` 记 Gaussian aggregation 源自 GUSD commit `0a5ab9e...`，保留 Inria/GRAPHDECO notices 引用 upstream `LICENSE.md` 的 **non-commercial research/evaluation use**（上游 license 未包含、repo 未主张替代）；**checkpoints “coming soon” 无权重**（期望5个.pt文件；repo 无.pt/.pth/.ckpt；HF未核/未下载）；`GaLaDriveAgent` 请求8相机[3]+lidar_pc=False+requires_scene=False+8×0.5s，TokenAwareSceneLoader+sample_key，lidar2img→projection_matrices/command→navigation_command；`preprocess_cameras` 强制 coordinate_frame/undistort/native_hw/output_hw=(320,608)+864×1600 bottom0.02 crop；`wam_contract` 严格 metadata（history_frames=0/42-d ego/12L/768/12h）与100epoch schedule/cursor/EMA；OPUS init weights_only strict identity img_backbone/img_neck；环境 Python3.10/torch2.8+cu129/**MMCV 2.1.0编译算子**/native CUDA+GLM，8 GPU torchrun；未本地运行（未实测）。

316. **DriveRSI（arXiv 2612.22613v1，2026-12-14，18页，无venue，论文 CC BY-NC-ND 4.0；repo DriveRSI/DriveRSI commit833b899 Apache-2.0，140 files，无权重）**：WAM 三角色 MoT（policy1.76B/simulator7.18B从Wan2.2-TI2V-5B微调/evaluator0.82B/共享编码器0.14B=9.9B，30 blocks，24×128）；Failure Mining+Joint Post-Training（Flow-GRPO+anchor/consensus+evaluator同批候选训练，η0.3→0.5→0.7，+SimScale=Scale）；front 256×448+4 history frames+command→8×3(Δx,Δy,Δψ)@2Hz（4s）；结果（未复现）：NAVSIM v1 92.0/92.1 PDMS（Scale 92.1/92.2）、v2 91.7/91.8、navhard 36.4/40.1、HUGSIM prechallenge345 zero-shot HD 38.8/45.1；A100 BF16 0.65s single/1.9s best-of-8，80GB×8训练；NAVSIM/HUGSIM only、无CARLA/6V/S5，方法watchlist。
317. **DriveRSI 审计/caveat**：论文 CC BY-NC-ND 4.0 vs repo Apache-2.0；HF `DriveRSI/DriveRSI` 权重+Wan2.2-TI2V-5B-Diffusers+DINOv2 ViT-S/14 未核/未下载；eval 默认 `NUM_CANDIDATES="1 8"`、`NPROC_PER_NODE=8`；HUGSIM 脚本默认8GPU×2slots=16 servers、`docs/hugsim.md` ~25GB/server、before_fixes/GT nav/非CARLA；latency.py 默认 raw 1080×1920；env Python3.10/diffusers0.36.0/transformers4.55.2/timm1.0.15/nuplan-devkit v1.2+torch2.9.0cu126；无CARLA/B2D/F2D/6V/LiDAR/radar/work-zone/S5；未本地运行（未实测）。
318. **JoLI（arXiv 2612.17126v2，2026-12-14更新，30页，无venue，CC BY 4.0；repo stephecw/JoLI commit55efd407 Apache-2.0，337 files，无权重）**：双流动作条件驾驶世界模型，联合生成 RGB 视频+360° LiDAR range images；LTX-Video 2B/Wan2.1-T2V-1.3B LoRA rank512/α512、ray-based cross-modal attention、trajectory-aligned AdaLN+raxel conditioning、ray-local coordinate system、微调LiDAR VAE；训练用360°LiDAR监督，推理无需观测LiDAR（intermodal drop可去分支/或生成LiDAR guidance）；输入初始RGB图+57 poses@12Hz(4.75s)+caption，输出57帧768×448@12Hz+可选LiDAR；结果（未复现）：nuScenes short/long FID/FVD JoLI-LTX6.2/69.9、8.6/93.1；WAN3.8/59.2、6.2/81.3；PAI6.7/73.5、9.7/111.5；ADE LTX1.07/WAN0.98/PAI1.28m（vs VISTA3.01/GEM4.91/MAD5.62/Epona1.59/Orbis2 1.35）；摘要FVD59、ADE降43%（nuScenes）/22%（WOD）；A100 40GB LTX43.21s/19.39GiB（LiDAR-off21.82s）、MV217.65s/19.85GiB、WAN202.25s/17.64GiB；8×A10040GB训练；非CARLA/非规划器/无S5，世界模型watchlist。
319. **JoLI 审计/caveat**：论文脚注称 code/weights upon acceptance，与repo已有代码/HF私有状态不一致；`REPRODUCTION.md` 说HF `stephecw/JoLI` currently private需read access（rev6f6a8ea7...），repo无.pt/.safetensors；NOTICE保留LTX-Video-Trainer/Wan2.1 Apache2.0、PRoPE/UCPE MIT，数据集nuScenes/OpenDV/Waymo/PhysicalAI各自条款；`generate.py`严格校验57 poses CSV/刚性4×4 rig/ffmpeg scale=768:448；configs LTX30k/MV+10k/WAN25k+5k/PAI150k，requirements torch2.6.0/diffusers0.33.1/transformers4.52.2/peft0.14.0，Python3.10+FFmpeg+CUDA；单前视或6视角nuScenes风格非S7 fixed-rig 6V，生成43–218s/4.75s clip、17.6–19.9GiB A100，无CARLA/B2D/6V/work-zone/S5；未本地运行（未实测）。

320. **DriveMoT（arXiv 2612.12541v1，2026-12-08，26页，无venue，CC BY 4.0；Uber AV Labs；无公开code/weights）**：Heterogeneous MoT WAM：video expert 从 Wan2.2-TI2V-5B DiT（30 blocks,24×128）初始化、action expert 同深度较窄（dim768）、frozen causal VAE+umT5；plug-in training-only visual expert 读 selected blocks S=(11,13,15,17,21) future states，预测冻结 DINOv3 patch features（15×26，λ1.25）或 DVGT-2 metric depth（288×512，λ0.75），backbone 不读专家故推理可删零开销；输入5帧前视480×832@0.5s+instruction+ego speed→8 future frames+8×3@0.5s（4s）；80k视觉世界适配+50k世界动作，global batch512；H100 3 Euler steps复用history KV 216ms/46.0TFLOPs per decision（recompute302ms/82.3）；结果（未复现）：NAVSIM v1 91.5/92.2/92.1 PDMS（Base/Depth/DINO）、v2 90.9/91.3/91.4、NavHard 39.9/40.5/41.0（+1000h PAI DINO43.9）、HUGSIM HD48.3/49.3/50.2、nuScenes L2 0.90m/col0.04%；无公开code/weights、单前视非S7/无CARLA/S5；方法watchlist。
321. **DriveMoT 审计/caveat**：arXiv abs/项目页/论文均无 GitHub/HF/code/checkpoint 链接，项目页仅论文/作者页；paper CC BY 4.0 无repo license，基础 Wan2.2-TI2V-5B/DINOv3/DVGT-2/umT5 未核；单前视5帧480×832、无6V/LiDAR/radar，NAVSIM/HUGSIM（非CARLA 3DGS）/nuScenes open-loop only，无CARLA/B2D/F2D agent/work-zone/S5；216ms H100非20Hz，无3090实测；未本地运行。
322. **RELACS/COCA（arXiv 2612.10382v1，2026-12-07，18页，CC BY 4.0，ACCV 2026 per README；repo eraycakar/relacs commit20a3c0ee MIT，36 files；HF未核/未下载）**：COCA=CARLA v0.9.15 Town13 CarlaGarage 反事实数据集，10,367 clips（24–120 frames@4FPS），每类50路线，每路线5 rollout=PDM-Lite专家+4干预（直行/左转/右转/全油门）；RELACS=Cosmos-0.1-Tokenizer-CV8x16x16→linear16→64→GPT2 12L/dim64/8h→4 MLP头（distance covered、infraction penalty、state value、6违章），state value=(r0+r0r1+r0r1r2)/3 H=2；每视频5个重叠4s段、50epochs/lr1e-4/batch8于2×L40S；Cosmos encoder0.07s/segment vs DINOv2 per-image0.12s；零样本真实 Nexar ρ/τ/Δr0.33/0.27/0.51、MM-AU0.43/0.35/0.76（vs Vista0.09/0.08/0.17、0.12/0.10/0.23；InternVL0.15/0.14/0.21、0.38/0.35/0.73）；RELACS top50%筛选 BC数据（TransFuser++/BridgeDrive）在Bench2Drive保持/超过全量，top50%速度低29%/转向低12%；数据筛选/奖励模型watchlist。
323. **RELACS 审计/caveat**：repo MIT（cosmos_tokenizer Apache-2.0）；COCA dataset MIT（README）；RELACS checkpoint 含Cosmos衍生权重按 NVIDIA Open Model License；需HF登录/接受Cosmos license；HF relacsdataset/COCA~45GB archives+eraycakar/RELACS relacs.pth未下载/未核；src/model.py RelacsModel num_frames%8==0/prepend blank frame/weights_only=False/model_state_dict；docs/TRAINING/EVALUATION完整协议，下载脚本解压archives；无CARLA agent/controller/route/scenario/6V/LiDAR/radar/work-zone/S5，Bench2Drive下游BC代码不在repo；COCA为Town13/CarlaGarage非S5；非S7规划器；未本地运行（未实测）。

324. **DriveSurgeon（arXiv 2612.16385v1，2026-12-10，8页，cs.RO，arXiv nonexclusive；NTU/CUHK；项目页链接 GitHub lzrbit/DriveSurgeon + HF dataset lzrbit/DriveSurgeon，clone 超时未核）**：LLM Agent 权重空间编程（WSP）修复冻结驾驶策略：sandbox agent 读可编辑权重/features/rollouts，闭式用 NumPy/SciPy 改少量权重 Δ，broker 执行 regress/replay/rollout（预算30 requests/≤20 routes，hash ledger），隐藏普通帧回归阈值（TV≤0.3/Q99 pos≤1m/speed≤2m/s/brake flips≤2%）+20普通路线 retention 门控（≤1失败）通过才替换；CARLA0.9.15 B2D vision-only TFv6 69M params（6层decoder，10 route+8 speed，91.6 DS）cut-in-and-brake；主 session 改265权重（speed head 未激活unit5→cut-in detector接刹车）；held-out cut-in 3/12(25.0%)→10/12(83.3%) pass1/9/12(75.0%) pass2（7 fixed/0 broken p=0.016；DS66.0→93.3，collisions9/12→2/12）；普通141路132/141(93.6%) DS96.2 blocked6/141 route-time1.00无reproducible regression；MetaDrive drift 18 sessions：with retention21.0→42.9/clean98.8（无retention56.0/68.9）；价格模型gpt-6-astra主/gpt-6.1-sol cheap；主session3.1h/12 req/86 runs/20.4M input tokens/105k output；其他CARLA3.9–6.6h，MetaDrive0.5–1h；策略修复watchlist（单failure/两模拟器/小session/外部API，无6V/S5/非S7部署）。
325. **DriveSurgeon 审计/caveat**：paper arXiv nonexclusive-distrib 1.0；项目页/PDF链接 https://github.com/lzrbit/DriveSurgeon 与 https://huggingface.co/datasets/lzrbit/DriveSurgeon，项目页仍写 Paper soon Code Data；本轮 clone/ls-remote 超时，repo commit/tree/LICENSE/HF数据/权重未核；依赖外部 LLM API（gpt-6-astra/gpt-6.1-sol）+sandbox/broker/CARLA闭环 rollouts，非实时；仅 cut-in-and-brake(MetaDrive drift) 一个 failure class、两模拟器、session少/LLM输出可变；vision-only TFv6+旧 CARLA/B2D routes/F2D hard-brake，非S7 fixed-rig 6V/LiDAR/radar，无S5 work-zone/ActiveScenario/InvadingTurn/ConstructionObstacle，未本地运行（未实测）。
326. **MARCS（arXiv 2612.22690v1，2026-12-14，24页，cs.RO，CC BY-NC-ND 4.0；UC Merced undergrad journal note；无公开code/data/weights）**：多 Agent GPT 6 Luna 将 WOMD-Reasoning JSON Q&A 转固定 YAML（4 agents：env/ego/surrounding/interaction，各带 SKILL.md、只改自己section、缺失留空、输出校验）→规则 spec（记录默认/假设，Town05/PRIMARY_4WAY/Lincoln MKZ2017，距离4–45m，最多3周围车，默认8m/s，跳过ego exiting/U-turn，无红绿灯/斑马线）→第5个 GPT 6 Luna 调用6个已验证CARLA behaviors写 Scenic 2.1.0b4；CARLA0.9.13/Town05/dt0.02s/70m20s窗口（长窗口150m40s）；本地51,854 WOMD文件→5,246四叉口1–3车→选50→46评测（skip4）；46场景straight19/left14/right13、初速3–20m/s、70 surrounding、35含yield；结果MARCS 46/46 ran、0/46 collision、45/46(97.8%)maneuver、25/26(96.2%)yield（长窗口2/46 collision、46/46 maneuver、26/26 yield）；GPT-6.1 baselines zero-shot A 0/50 accepted/24 ran/0 turn/0 yield/median5.2m，few-shot B23/50 accepted/23 ran/21/23 maneuver/median50.1m/6件碰撞/2 ego yields；场景生成/环境watchlist（Town05-only/外部API/无代码/小样本，无S7/S5）。
327. **MARCS 审计/caveat**：paper CC BY-NC-ND 4.0，arXiv/PDF无GitHub/HF/project/code链接（paper-only）；依赖外部GPT 6 Luna（5 agents）/GPT-6.1（baseline）API、CARLA0.9.13、Scenic2.1.0b4、WOMD-Reasoning数据；附录含prompt/behavior表但无可运行包；仅Town05四叉口1–3周围车、固定ego approach，不支持ego exiting/U-turn/红绿灯/斑马线；46小样本，LLM输出run-to-run可变；源注释LLM写（~92% human judged correct）、默认值近似真实位置，窗口选择影响统计；无S7 6V/fixed-rig/LiDAR/radar或S5 work-zone/ActiveScenario/InvadingTurn/ConstructionObstacle；非驾驶策略/规划器，未本地运行（未实测）。

328. **GlanceDrive（arXiv 2612.12009v1，2026-12-07，20页，cs.RO主类，paper arXiv nonexclusive-distrib 1.0，无venue；Honda HRI/Northeastern/Honda；项目页 Code coming soon，占位GitHub链接，无代码/权重）**：frozen driving VLA 推理加速框架（非新规划器）：Glance 77M encoder 将变化压成每相机16 delta tokens（共64 vs 2,880 visual tokens），冻结VLA backbone/action expert 用 gated attention+LoRA rank16/scale32 读 Look KV 并 self-distill；Gaze Policy 两38→128→128→1 MLP选 Look/Glance/Hold（452,640样本/12 epochs，AUC0.71/rank0.52）；One-Pass Decide前缀树mask一次打分82/56决策短语；engine CUDA graphs/static KV cache/step caching/zero-start action expert，16-bit 适24GB RTX4090；real-time AlpaSim协议推理延迟期间车沿旧计划；Alpamayo1.5-10B 4cam×4帧历史（2,880/3,086 tokens，701ms/inference RTX PRO 6000）与Qwen-Drive-1.0；结果（未复现）：PhysicalAI-AV open-loop H100 1,284→137ms（9.34×）/minADE1 1.784→1.458；nuReasoning NPS 68.55→70.68、1,615→160ms（10.10×）；AlpaSim离线913 scenes 1,320→294ms（4.49×）/score@fault 1.31→1.52；实时RTX PRO 6000 Alpamayo collision 0.188(+0.080)/offroad 0.350(+0.265)/score@fault 0.18(−1.22) vs dynamic 0.081(−0.013)/0.088(0.000)/1.55(−0.04)，1.55–1.68km/at-fault vs 0.18–0.63；边缘 RTX PRO 6000 91ms/RTX4090 155ms/Jetson Thor 399ms（7.8×）；训练 Glance 1,000 steps/1 epoch/4 GPUs；VLA延迟watchlist（非CARLA/6V/S5）。
329. **GlanceDrive 审计/caveat**：项目页 glancedrive.github.io 明确 Code coming soon，Code 链接为占位 https://github.com/GlanceDrive/...，无公开 repo/LICENSE/checkpoint，PDF仅嵌项目页+PhysicalAI-AV/Alpamayo链接；paper arXiv nonexclusive-distrib 1.0 不覆盖未发布代码/权重；依赖已发布大VLA（Alpamayo1.5-10B/Qwen-Drive-1.0）+自定义engine/CUDA graphs/static KV cache；评测仅PhysicalAI-AV/nuReasoning/AlpaSim（非CARLA），4相机10Hz历史非fixed-rig 6V；Jetson Thor 399ms/step(~2.5Hz非10Hz)，~22GiB；质量取舍：Alpamayo minADE6 0.848 vs 0.808，Qwen实时碰撞0.430 vs 0.400（多追尾），仅两VLA家族/一模拟器；无work-zone/S5/实车；未本地运行（未实测）。
330. **ReWAM（arXiv 2612.22746v1，2026-12-14，30页，cs.CV主类/cs.RO，Under Review，paper CC BY 4.0；Westlake/Afari；repo AFARI-Research/ReWAM commit918e405 已发代码，无根LICENSE，HF权重超时未核）**：representation-centric IDM/WM/WAM统一框架，跨九种世界表征（DINOv3/V-JEPA2.1/SigLIP2/CLIP/DA3/MoGe-2/SD-VAE/DCAE/BEVFormer），shared MoT+masked joint attention+flow matching+RAE可视化+冻结IDM appearance-agnostic consistency；image/video SSL领先（navhard尤其），foundation>reconstruction/BEV；提ETI（execute-then-imagine）：action先出、future world attend actions、训练期world监督塑action expert、推理action-only，ETI-sync vs ETI-cache（干净可微action rollout+层间K/V缓存）；默认DINOv3 698M（含encoder不含RAE decoder），front CAM_F0 272×480、4 hist@2Hz、8 future poses@0.5s，NAVSIM navtrain训练/nuPlan 4Hz WM预训练；结果（未复现）：IWE NAVSIM v1 91.6 PDMS/v2 91.7 EPDMS/navhard 39.3 EPDMS @214ms A100 bf16 bs1；ETI-cache 59ms（3.6×/4.8×）91.6/91.7/37.8；navhard 领先EponaV2 36.1/DriveLaW 30.6/DriveVA 30.5；zero-shot open-loop nuScenes L2 0.36m/col0.01%、Bench2Drive(CARLA) L2 1.30m/col1.64%（vs DriveVA 1.33m/2.00%；非闭环DS/SR）；planner/世界模型watchlist。
331. **ReWAM 审计/caveat**：GitHub repo 创建2026-12-13、push 2026-12-15T09:01:47Z，commit 918e405fc6e0b81fa01e4794857b6389e1168ccf3b669085c6ad6c50c2d47ae5，314 tree entries（249 blobs/65 trees），含 configs/evaluation/scripts/src/third_party navsim_v1+v2/tools/data/docs/weights README；evaluate.sh 走 torch.distributed.run scripts/evaluate_wam.py pdms|epdms|navhard，WAMAgent读4历史front相机272×480+ego_statuses+driving_command输出8 poses@0.5s；torch2.6.0/torchvision0.21.0/transformers4.49.0/nuplan-devkit v1.2/NAVSIM v1.1/v2、Python>=3.11、NPROC_PER_NODE=8示例；需 unpacked NAVSIM 2Hz logs/CAM_F0 + nuPlan 4Hz maps/sequences + metric caches；**无根LICENSE/LICENSE.md（API license None，raw404；仅third_party NAVSIM/OpenScene license）**，论文CC BY 4.0不覆盖代码/权重；HF tracywei/ReWAM + ModelScope despertracy/ReWAM 9个.pt权重页超时未核/许可未明，另需DINOv3/V-JEPA2.1/DINO backbone；tree无carla/b2d/bench路径，无CARLA闭环代码，Table7 Bench2Drive仅开环；单前视2Hz非6V/LiDAR/radar；59ms是A100不是3090；无work-zone/S5；未本地运行（未实测）。

332. **CS-WAM（arXiv 2612.07204v1，2026-12-04，7页/3图/5表，cs.RO主类/cs.LG，arXiv nonexclusive-distrib 1.0，无venue；HIT/重庆哈工大研究院/重庆长安/哈工大计算学部；paper-only无代码/权重，脚本称发表后经官方项目仓库发布）**：compact latent WAM 推理期安全屏蔽（非新规划器）：encoder 19-d ego-navigation+240-d LiDAR range beams（或200×200×16 18类 Occ3D occupancy）→z∈R64；nominal policy输出steering+acceleration；detached残差动力学fθ+clearance head gϕ H=5（dsafe2.8m/τv0.25s/γ0.02/W45）；unclipped Online Adaptive Conformal Inference（ACI）对max-over-horizon optimistic clearance residuals维护在线安全包络q_t（延迟反馈；Theorem1长程miscoverage O(H/(Tγ))；Theorem2 nominal安全零干预）；精确闭式box-constrained longitudinal KKT shield只调制加速度（steering不变/brake-hold边界/O(H)标量搜索/无迭代QP）；Occ3D-nuScenes/OccStress-nuScenes单帧审计（140 train/1960帧、30 ID calib/420帧、40 OOD stress/每corruption400帧；Dropout-Easy/Mid/Hard、Adv.Traffic、Sector Blindspot；5 seeds）：CS-WAM coverage 89.8–90.5%（Clean ID90.3±0.2%/q0.81m、Dropout-Hard89.8±0.1%/q4.05m、Sector Blindspot90.2±0.1%/q4.44m）vs Static-CP 42.5–51.4%；700帧ID→OOD串80/85/90/95%目标→80.23/85.23/90.14/95.11%；MetaDrive0.4.3 55 highway/curve场景/32,006 transitions/IDM+2 DAgger/15校准seeds60–74/20测试seeds100–119×5 seeds×4 suites×6 controllers=2,400 episodes：四suites全部0.0%碰撞；OOD-Traffic碰撞49.0±3.7%→0.0%/违反59.0%→31.0%/coverage91.8%（Static-CP66.3/CBF-QP12.1）；OOD-Sensor违反12.0% vs 16–26%、collision5→0%；ID-Nominal违反16.0%/RC83.6%/cov92.1%/良性干预4.5%步；单核Xeon8358：P50 1.593ms/P99 1.750ms/618Hz，P99较CBF-QP6.232ms低3.56×；safety-shield/OOD watchlist。
333. **CS-WAM 审计/caveat**：paper arXiv nonexclusive-distrib 1.0；无repo/代码/权重；DATA AND CODE AVAILABILITY仅列Occ3D-nuScenes/MetaDrive公开上游链接并称scripts “will be released upon publication via official project repository”（无URL）；仅纵向加速度屏蔽（steering不变），严重OOD-Traffic弯道cut-in仍有residual out-of-road exits（总违反31.0% vs 55–72%基线），lateral lane-boundary barrier仅未来工作；Pillar A仅单帧3D occupancy clearance校准非时序world-model rollout；仅MetaDrive0.4.3+Occ3D-nuScenes/OccStress，无CARLA/Bench2Drive/6V/LiDAR-radar；单核Xeon延迟非3090/S7栈；无work-zone/S5；未本地运行（未实测）。
334. **GaussPilot（arXiv 2612.05215v1，2026-12-03，35页，cs.RO，paper CC BY 4.0，无venue；UCLA/NVIDIA Research/Stanford；项目页gausspilot.github.io无GitHub/HF/code/weights链接）**：查询高斯未来的端到端规划框架：frozen GaussianFusion encoder处理3前视相机+LiDAR，每帧1024 Gaussian tokens；4历史观测跨1.5s；GSF 12层spatiotemporal Transformer（宽1152/8 heads/128 track queries）预测未来8个Gaussian表征（4s，当前ego系；训练用logged future传感器teacher tokens；8 epochs Adam lr6.4e-4 batch64）；shared scene memory=observed+predicted Gaussians+ego token；PTG 3层decoder（1 planning query+30 agent queries）生成64候选轨迹（nominal+63 perturbations，可微平面运动学rollout）；LSP 3层decoder用8 future poses waypoint queries时空attention预测NAVSIM PDM子分数并以official PDM scorer监督（nominal+15 perturbations/scene）；3 PTG IL epochs+20 v1/10 v2 planner rounds；551.7M params；64候选评测≥11.06 TFLOPs/scene batch1（excl custom CUDA ops）；结果（未复现）：NAVSIM navtrain 99,513 scenes训练/navtest12,146；v1 navtest PDMS 93.9（NC97.9/DAC98.8/TTC94.4/EP93.4；C+L）vs RAP-DINO93.8/ChainFlow93.6/DriveSuprim93.5/DrivoR93.1/DriveVLA-W0 93.0/SparseDriveV2 92.0；v2 EPDMS91.3（EC80.6；C+L）vs GeoWorldAD90.4/SparseDriveV2 90.1/CoWorld-VLA90.0；NavSafe-∞闭环（280场景/28类安全事件/3 seeds；每0.5s plan/10Hz controller，非CARLA）DS71.92±1.18/SR57.71±1.79%（DE203.90/Comfort93.53/TC59.19/VRUC50.83/TV60.00/TI53.33；vs SparseDriveV2 65.26/48.81、DrivoR64.74/50.71、GTRS-Dense-V2-99 64.27/49.52、SimWAM57.53/37.50、AutoVLA51.05/29.52；human ref100/100/Comfort75.15）；鲁棒性：定位误差/特征噪声/漏检至75%/假阳性，全方法最高；严重扰动94.82 vs89.60 future-only，75%漏检95.24 vs92.13 BEV，最差自然预测质量组超最强baseline1.85/0.79 PDMS；消融Full93.9/w/o GSF92.3/w/o LSP87.0/Imitation91.1/GaussianFusion proposal91.0/LSP-opt90.9；planner/world-model watchlist。
335. **GaussPilot 审计/caveat**：paper CC BY 4.0；项目页仅论文PDF/arXiv、视频、作者/机构链接，无GitHub/HF/code/weights/checkpoint，无repo/LICENSE；依赖frozen GaussianFusion encoder/NAVSIM/NavSafe-∞（各自条款独立）；输入3前视相机+LiDAR（C+L）非S7 fixed-rig 6V 1600×900+LiDAR/radar；NAVSIM 2Hz开环（4s horizon/8 poses@0.5s），NavSafe-∞每0.5s plan/10Hz controller但为独立photorealistic非CARLA闭环benchmark（renderer未核）；无CARLA/Bench2Drive闭环/6V/radar代码或接口；551.7M参数/64候选≥11.06 TFLOPs/scene，无公开latency/训练GPU/3090数据；LSP learned reward碰撞指标vs ego progress权衡；single future预测可丢不确定运动目标（占运动道路使用者碰撞58%）、73%另一失败组t0在帧外、11静态小目标场景未检测、81% departure仍在decoded drivable area内（半≤0.2m）；无work-zone/S5；未本地运行（未实测）。

336. **NAVSIMv2+（arXiv 2612.18155v1，2026-12-11，19页，cs.CV，paper arXiv nonexclusive-distrib 1.0，无venue；Hyundai Rotem/Yonsei；项目页 Code soon/Dataset soon，无代码/数据/权重，页面派生合成数据 CC BY-NC-SA 4.0）**：NAVSIM v2 benchmark/environment 扩展（非新 planner）：保持 scenes/annotations/metrics/two-stage protocol 不变，① navhard stage2 合成 LiDAR（SplatAD 76 navhard logs→225 segments/5,462 stage-2 scenes；8相机2Hz+LiDAR10Hz/70–75 sweeps/30k steps；stage2 poses 按sensor index/ring 渲染13,655 sweeps/193,792 vehicle boxes；标注车含停放车rigid actor，车高由log pose算；SplatAD Chamfer0.472m²/F-score0.825/Ray MedAE0.200m；DiffusionDrive base real vs synth S1 mIoU50.6→49.6/EPDMS73.7→72.4，synth S2 mIoU41.2/EPDMS41.4）；② navtest/navhard 合成 night（Cosmos-Transfer2.5 zero-shot Canny控制20/40+nuScenes night style ref；仅当前帧3前视+后视1920×1080/20 steps，侧视/历史/LiDAR/标注不变；前左/前右depth warp共享约9°FOV；信号灯lens固定；自动gates+人工检查；保留10,982/12,146 navtest=90.4%、5,672/5,912 navhard；navhard 188/225 pairs；FID87.0 vs optical−4EV98.8/day120.8、edgeF1 0.923 vs0.639；camera-only掉5.4–6.2点 vs C+L1.9–2.9点）；配对C vs C+L（同架构仅LiDAR）：DD day navtest 86.6/86.9→88.0/88.2（+1.4/+1.3）、navhard +3.8 EPDMS；night 81.0/81.9→85.7/86.3（+4.7/+4.4）、navhard +3.6 EPDMS（S1+10.0/S2+0.0）；TransFuser day +0.6/+0.8、navhard +0.0、night +3.7/+3.8与+1.5；增益主要DAC：tightest fifth +3.1 EPDMS（DAC88.9→91.9%）、wide −0.1；远界28–32m误差1.42→1.05m（−0.37m），近0–4m0.59→0.64m；FuseDrive 65.0M/56.0M感知（3前视704×256+当前/3 past LiDAR+ego vel/accel+cmd，无route/map/past images；BEV±54m；64 proposals×8 poses；critic PDM子分数；感知10ep+联合30ep batch96/8GPU）：day navtest93.2/91.4、navhard82.2/62.5/51.2；night navtest90.9/89.6、navhard79.2/59.6/47.9；mean day+night92.1/90.5（最高/night navtest最高）；navhard day落后SimScale-trained DrivoR†94.6/54.6、FPD-Drive†94.8/54.6，night FPD-Drive†48.8 vs47.9；w/o LiDAR ablation92.5→91.9 PDMS/91.1→90.2 EPDMS/EP90.3→91.2/DAC fail210→227；sensor-modality benchmark watchlist。
337. **NAVSIMv2+ 审计/caveat**：paper arXiv nonexclusive-distrib 1.0；项目页 HTTP200 Code soon/Dataset soon，论文 code+dataset 发表后发布，无NAVSIMv2+ repo/LICENSE/checkpoint；页面称nuPlan图像/派生合成LiDAR/night数据 CC BY-NC-SA 4.0（非商用/禁衍生），NAVSIM logo Apache-2.0，上游NAVSIM/OpenScene/nuPlan/SplatAD/Cosmos-Transfer2.5条款独立；NAVSIM v2 非反应式开环/pseudo-simulation 无CARLA/Bench2Drive闭环；FuseDrive 3前视相机704×256+LiDAR sweeps（C+L）非S7 fixed-rig 6V 1600×900+LiDAR/radar、无radar；合成数据非真实（stage2渲染细节较少、夜间仅当前帧前3+后视、90.4% navtest/188 of 225 navhard pairs、无侧视/历史夜间）；FuseDrive navhard day/night落后SimScale-trained planners；无latency/3090；无S5 work-zone/教师；未本地运行（未实测）。
338. **CARLAcoustics（arXiv 2612.14923v1，2026-12-09，28页/18图/15表，cs.SD主类/cs.HC/cs.RO，paper arXiv nonexclusive-distrib 1.0，无venue；IEEM Karlsruhe UAS；GitLab commit395b350 100 entries，代码MIT，音频资产含CC BY-NC 3.0/Pixabay）**：stock CARLA 客户端侧空间3D音频引擎（无server fork）：Python API telemetry+OpenAL Soft（PyOpenAL）+SciPy+FFmpeg；main.py CLI --config/--demo/--spectator/--no-ambient/--log-ghosts；config host localhost:2000/timeout10s/blueprint vehicle.mercedes.coupe_2020/update_rate100Hz/role_name ego_vehicle/spectator_mode0/1/2/render_distance80m/vehicle_data_render_distance100m/ghost_feed UDP8771；SoundEngine imports carla/openal/carlaverse_tools，carla.Client/get_world、ego或attached RGB camera（10s timeout/0.25s poll回退）、world.on_tick listener+ego control callbacks、sensor.other.collision、后台100Hz poll world.get_actors()、10-nearest车辆cap、无OpenAL设备DummyAudioSource/DummyListener静默降级；coords T(x,y,z)=(y,z,-x) CARLA左手→OpenAL右手（本轮CPU-only验证）；运动学RPM重建规避pre-0.9.16 per-actor powertrain telemetry RPC；合成combustion granular/pitch-shift/EV/胎路/风/Doppler/map ambient zones/天气/碰撞/horn/blinker/siren/radio+两级biquad座舱滤波（−34dB/100Hz+45Hz resonance）；requirements carla(unpinned)/pygame-ce/numpy/scipy/loguru/Keyboard/pyopenal/pydub/matplotlib/carlaverse-tools git+FFmpeg；README推荐Python3.12+CARLA0.9.16（Windows/Linux supported），论文测试/benchmark仅Windows10/11+Python3.12.14+CARLA0.9.16，Linux未benchmark；CI python:3.12-slim+libopenal1/ffmpeg/git-lfs+ALSOFT_DRIVERS=null/SDL_AUDIODRIVER=dummy跑pytest（15 test modules，import carla/openal）；结果（未复现）：座舱RMSE3.52dB（100Hz–16kHz），45Hz peak使40Hz–16kHz RMSE4.65→4.08dB；Windows11 RTX3070 Max-Q 8GB N=50 spawned（10-vehicle render cap）client main-loop 5.13ms median/6.91ms p95（非端到端音频延迟）、traffic refresh14.2Hz、perspective switch1.27ms/6.85ms；N=52探索研究：out-of-view hazard ID +96.2pp(ambulance)/+44.2pp(truck)，lateral>chance，speed估计+1.96 coded units（median−2→0，exact-bracket21.2→34.6%，p=0.0531），O2 exact23.1%，headphones vs speakers O2 lateral89.7% vs52.2%(Fisher0.0040)，O1 exact65.5% vs30.4%(p=0.0255)；CARLA环境/音频工具watchlist。
339. **CARLAcoustics 审计/caveat**：代码MIT（©2025–2026 IEEM）但sounds/SOUNDS_LICENSE.md资产分离：多数CC0/MIT/CC BY4.0，sounds/car/rolling_sound2_tire_dry_surface.wav为CC BY-NC 3.0（非商用，商业部署前须替换），另有Pixabay Content License资产限制独立再分发；paper arXiv nonexclusive-distrib 1.0；repo main HEAD395b350（2026-12-10）新于论文pin0e0192a；快照仅15文本/代码文件+tree/commit，音频资产未下载；unpinned carla依赖+carlaverse-tools git+FFmpeg/OpenAL；S7 6V当前共同环境Python3.8+CARLA0.9.15与CARLAcoustics推荐Python3.12+CARLA0.9.16不匹配/未验证（需独立Python3.12客户端并验证0.9.15/0.9.16或切server；Linux未benchmark；Linux键盘可能需要root/PermissionError捕获禁用轮询）；audio-only HITL/VRU工具无camera/LiDAR/radar传感器/无planner/model/无S7 6V接口/无S5 work-zone语义/教师；无ray-traced occlusion/diffraction、无麦克风阵列/machine-hearing、无低速AVAS、N=52探索性研究固定顺序/播放硬件/响度混杂；未跑pytest/CARLA/音频设备/GPU（纯coords函数CPU-only验证）；未实测。

340. **Loop2Scenic（arXiv 2612.02878v1，2026-12-01，35页/16图/29表，cs.CV主类/cs.AI/cs.RO，arXiv nonexclusive-distrib 1.0，无venue；TUM AVS/UCL/TUM；项目页无GitHub/HF，implementation planned future release，无代码/权重/prompts）**：self-refining agentic 多模态安全关键场景生成+闭式评测：text/image/video query→Qwen3.8-Max VLM Interpreter→分层DSL（E/O/TM/R/SR/C/env/header）→RAG（200 seeds+922 snippets；Qwen3-VL-Embedding-2B 2048-d+all-MiniLM-L6-v2 384-d）→Gradio+8-node LangGraph component generator/error resolver写Scenic3.1.0程序→CARLA0.9.16执行BEV/FPV→Qwen3.8-Max VLM critic≥90接受else修复/重生成/回退seed max5轮（repair floor60）；baseline/SafeBench/driving tests CARLA0.9.15；250 queries/5 modalities/14 sources：5轮 GSR/CSR100%/FA80.2%（RT1085s/tokens279,516；Chat2Scenic65.2/54.5；ScenicNL29.6/23.1；NL2Scenic26.4/23.9；0/1/3/5轮FA70.5/75.7/79.0/80.2）；SafeBench 5轮mean OS0.725（3轮0.737；baselines0.754–0.830），matched policy-avg OS 2.7–14.1% lower（SAC4.1–17.4/PPO3.9–19.9/TD3 0.3–6.9），250场景；闭式VLA/RL测试 CARLA0.9.15 10FPS ≤30s steer cap0.3 brake0.375，non-reactive vs reactive(IDM braking)，500 episodes/policy/mode×6×2=6,000 outcomes；5轮DS/SR non-reactive SimLingo39.6/23.6、ORION48.2/19.6、OpenDriveVLA28.8/7.6，SAC†37.4/14.4、PPO†47.3/17.8、TD3†43.3/13.8；reactive SimLingo39.9/24.6、ORION49.2/20.8、OpenDriveVLA28.2/7.2，SAC†40.4/17.0、PPO†49.1/20.0、TD3†45.6/16.6；3→5轮DS−1.9–5.1/SR−0.2–6.0；VLA接口SimLingo1前视1024×512 FOV110 5Hz；ORION 6cam1600×900 FOV70/rear110 5Hz half；OpenDriveVLA same 6cam 2Hz 6 text waypoints；CARLA scenario-gen/eval watchlist。
341. **Loop2Scenic 审计/caveat**：paper arXiv nonexclusive-distrib 1.0；project page tum-avs.github.io/Loop2Scenic无GitHub/HF；Appendix A.1 “We plan to release the implementation in the future”；无repo/commit/LICENSE/checkpoint/prompts（22 prompt files/4,021 lines未发布）；依赖Qwen3.8-Max/Flash/DeepSeek-V4.1-Flash API/local Qwen3.8-27B/Gemma-4-31B-it/Nemotron-3-Nano-Omni vLLM、Qwen3-VL-Embedding-2B、all-MiniLM-L6-v2、Scenic3.1.0、CARLA0.9.16/0.9.15、VLA checkpoints各条款独立；generator/critic/judge共用Qwen3.8-Max自评偏差风险；5轮~1085s/279k tokens per query高成本；250 queries/14 sources未见来源泛化未证；repair memory未来工作；Scenic2/3与CARLA0.9.16/0.9.15 baseline/test分裂；闭式VLA测试5Hz/2Hz CARLA0.9.15非S7 fixed-rig 6V 1600×900 10Hz+LiDAR/radar；无S5 work-zone/LEAD语义/教师（construction barrier修补仅通用Scenic内容）；未本地运行（未实测）。
342. **DriveVerse（arXiv 2612.17071v2，v1 2026-12-10/v2 2026-12-13，13页，cs.RO主类/cs.AI，arXiv nonexclusive-distrib 1.0，无venue；PKU/BUPT/Sichuan/UMich/NVIDIA；GitHub commit f0b7340 246 tracked files，无根 LICENSE）**：agentic driving world model+闭式评测环境：shared harness + 3 VLM subagents（Scenario Generation复合多事件timelines/missions/interaction profiles；Adversarial Simulation在线actor control响应ego/运动约束；Solvability Assessment配对privileged reference harness与tested policy闭式rollouts+experience memory）；内层闭环交互+外层solvability-aware精炼；结构化交通状态（60Hz运动积分/20Hz视觉观测/1.25Hz ego重规划）与5-camera OpenDWM Waymo/nuScenes视频世界模型解耦（可插拔DriveForge-PAV-AR/OmniDreams/SimWAM）；benchmark config GPT-6 Astra 3 subagents+OpenDWM+Waymo；Final90：90个Waymo-grounded安全关键场景（80%多事件，每场景reference-verified solvable），720 rollouts（8 policies×90），465 failures(64.58%)，SR20–50%；Table2 SR/CR/IV/C/E/OS：DriveMA-2B35.56/36.67/7.77/60.03/75.88/25.19；dVLM-AD27.78/33.33/9.82/45.42/58.29/14.42；Fast-dDrive31.11/24.44/10.80/53.82/55.63/18.26；AnchorReasoning(Qwen3)37.78/8.89/3.07/42.15/43.90/17.10；AnchorReasoning(Cosmos)50.00/21.11/4.68/16.89/65.40/19.52；Qwen-Drive38.89/42.22/7.55/83.94/75.20/30.95；Qwen-Drive-R(SFT)42.22/41.11/7.81/84.45/75.18/33.26；Qwen-Drive-R(RL)20.00/55.56/8.18/79.80/75.24/14.70；CARLA adversarial actor（Table3，18条件，8s/NPC4Hz）：DriveVerse target contact38.89/TTC<0.5s55.56/boundary0/non-target0 vs CCFM33.33/50.00/16.67/22.22、SAFE-SIM5.56/5.56/5.56/0、Rule22.22/27.78/5.56/0、Random11.11/16.67/0/0；VLM swap GPT-6 Astra38.89/55.56/0/0、DeepSeek-V4.1-Flash33.33/44.44/0/0、GPT-6-Luna27.78/55.56/0/0、Opus5.5拒绝；Bench2Drive ref policy DriveVerse DS91.24/SR76.36 vs PDM-Lite86.82/74.40、LEAD84.10/70.90、CaRL79.30/52.70、Roach50.53/10.45、Think2Drive47.21/20.91；experience memory discovery30%@10→47.5%@40→40%@60 cap40；closed-loop evaluation environment/benchmark watchlist。
343. **DriveVerse 审计/caveat**：repo GitHub young-tianyi/driveverse commit f0b734018a42723cdfed383eaff98e3044698648（2026-12-12T03:12:51+08:00 Initial commit，246 tracked files/API tree 292 entries），**无根 LICENSE/LICENSE 文件**（API license None/raw404），README/docs要求Waymo Open Dataset/HarnessDrive上游条款，代码/数据/模型许可未澄清；HF Young857/DriveVerse-Final90（90 cases 761MB+refs45MB）与OpenDWM/DriveForge/OmniDreams/SimWAM checkpoints未下载；本地CPU-only运行driveverse score（source/，系统Python3）exit0输出与data/results/table2.json完全一致（8 policies×90=720 rows；scored_rollouts.jsonl720行仅评分输入非相机帧/模型日志）；score.py/paper_scores.py/benchmark_data.py仅stdlib路径；smoke/evaluate/data-check未跑（缺shapely/transforms3d/av或HF数据/GPU世界模型）；外层refinement/Experience Memory代码cleanup in progress；主benchmark为5-camera OpenDWM Waymo/nuScenes视频世界模型非CARLA 0.9.x/fixed-rig 6V 1600×900+LiDAR/radar（CARLA仅单独actor control+Bench2Drive ref验证）；依赖GPT-6 Astra/Luna/DeepSeek API+GPU世界模型；仅90个Waymo场景；无S5 work-zone/LEAD语义/教师；仅Table2离线聚合复现，未跑模拟器/模型（未实测）。

344. **SpecRender（arXiv 2612.13933v1，2026-12-08，20页，cs.RO主类/cs.CV，CC BY 4.0，Preprint无venue；Qualcomm AI Research；项目页coming soon占位，无代码/权重）**：生成式驾驶模拟器 speculative rollout acceleration：VLA trajectory drafter（对照const-velocity/CTRV/previous trajectory/temporal ensemble）+ K=3 lookahead；worker后台/批量渲染未来观测并与VLA推理并行；缓存drafts；每步KERV-based运动学verifier（ego位置阈值基础0.5m按speed/5m/s缩放clip[0.5,2.0]→effective0.125–0.5m；heading关闭ε_yaw=∞；actor阈值0.5m；验证40m内reactive IDM actors），通过且渲染完成才复用否则丢弃重渲染；state agreement非pixel；World Engine on NAVSIM-v1 scenes（multi-traversal 3DGS重建），AutoVLA Qwen2.5-VL-3B（多相机历史+ego dynamics+navigation，10 poses/5s），reactive IDM；GRPO post-training：1,087 failure+clean scenes（有效重建），16 candidates/scene，20 frames/12s，World Engine PDM reward，8 H100聚合GPU-h；结果（未复现）：mean step latency364.48→138.91ms（2.62×/−61.9%），rollout105→61h/840→488 H100 GPU-h（−42%），end-to-end1.72×；VLA trajectory hit rates96/78/54%（depth1/2/3），KERV accepts all drafts2.62× vs base78.9%/1.53×、regret66.3%/2.31×、Spec-VLA2.43×、WA-SpecDec2.49×、ASD2.31×；Table1 PDMS/SR/EP/GPU-h：VADv2 supervised62.74/74.51/47.59，VADv2 RLFT67.56/73.35/51.86/1072；AutoVLA supervised58.67/63.93/54.03；standard RLFT72.13/75.96/68.39/840；hard-negative67.92/71.33/56.10/496；fewer rollouts63.09/68.54/50.50/504；short horizon64.96/68.44/51.01/489；SpecRender71.33/76.01/69.31/488（低0.80 PDMS/within1%，+12.66 vs supervised，优于matched-budget）；matched reactive rollouts trajectories/reward分布/within-state variation接近；generative-simulator rollout/RL加速watchlist。
345. **SpecRender 审计/caveat**：paper CC BY 4.0；项目页 speculative-rendering HTTP200 coming soon占位（无GitHub/HF/链接）；无repo/代码/权重；World Engine/AutoVLA/Qwen2.5-VL/NVIDIA生态条款独立；单一模拟器/策略；state-not-pixel verifier使遮挡附近/40m外ungated distant actor小pose偏差可能改变复用帧；急转/大幅replanning降低后层命中率/增加fallback；depth5命中率<20%；adaptive speculation未来工作；3DGS重建依赖；8 H100 GPU-h；非CARLA0.9.x/Bench2Drive/fixed-rig 6V/LiDAR/radar；无S5 work-zone/教师；未本地运行（未实测）。
346. **RCGOcc（arXiv 2612.21626v1，2026-12-14，15页，cs.CV，arXiv nonexclusive-distrib 1.0，accepted AAAI 2027；首尔大学；paper-only无代码/权重/项目链接）**：radar-camera 3D semantic occupancy（perception-only非planner）：多视角cam+pillar radar BEV→3D voxel features；3D Gaussian set经4层decoder；SGS（scale-aware splitting：occupied voxels按scale分small/large foreground/background，前景Gaussian分裂为尺度依赖child primitives，Ks≥Kl，child继承速度、尺度sj/√K协方差缩小K）；MSS（[4,2,1,1]m多尺度splatting，Kl[2,3,5,5]/Ks[2,4,6,6]，sparse3D conv+head融合）；GTM（ego motion+预测速度对齐历史Gaussian，按scale group cosine+空间重叠合并（opacity-weighted mean/cov分解），FIFO past8帧，aux reconstruction loss，temporal cross-attention compact memory）；loss occupancy focal+CE+Lovász+aux；24ep OmniHD/36ep Occ3D；ResNet-50 544×960/256×704；结果（未复现）：OmniHD-Scenes（6cam+6 4D radars，11类240×160×16@0.5m）multi-frame **38.4 SC IoU/25.8 mIoU @7.4 FPS RTX4090**（+4.4 SC IoU/+4.0 mIoU over Doracamom），single-frame RCGOcc-S35.1/23.0@8.5FPS（+3.6/+3.5 over Doracamom-S）；night/rain Table7 35.7 SC IoU/24.1 mIoU（+3.5/+3.8 over MetaOcc/Doracamom）；Occ3D-nuScenes（6cam+5 conventional radars，17类200×200×16@0.4m）multi-frame mIoU47.0/IoU76.5（+1.5/+1.7 over ALOcc/REOcc）；消融SGS+1.9/MSS+0.6/GTM+1.9(共+4.4)，foreground-only+0.5mIoU/−8.3ms，SGS+0.3mIoU/少14.3%Gauss/−2.8ms，GTM减79.0%Gauss/+0.5mIoU/velocity+1.8mIoU/recon+1.0SC IoU；radar-camera perception watchlist。
347. **RCGOcc 审计/caveat**：AAAI 2027 accepted；paper arXiv nonexclusive-distrib 1.0；无公开repo/代码/权重/项目URL；OmniHD-Scenes/Occ3D-nuScenes上游独立；**5/6 radar数量超S7官方radar≤4限制**（Occ3D 5 conventional radars、OmniHD 6 4D radars；S7 5 radar本身已超challenge max4），需减radar/重训/适配；无S7 fixed-rig 1600×900相机标定/FOV或CARLA0.9.x传感器契约；perception-only 3D occupancy无planner/control/轨迹；离线benchmark非CARLA/Bench2Drive闭式；7.4 FPS RTX4090<10Hz无3090/onboard延迟/显存；无S5 work-zone/LEAD语义/教师；未本地运行（未实测）。

348. **DriveZip（arXiv 2612.06007v1，2026-12-03，14页含补充，cs.CV主类/cs.AI，arXiv nonexclusive-distrib 1.0，无venue；UCAS/南京大学/CASIA；paper-only无代码/权重）**：驾驶 VLA 的 ViT 内部视觉 token 压缩（非独立planner）：Stage1冻结ViT特征上训练actor support/road support/relative depth三个evidence heads（actor标注/road map/冻结VGGT depth teacher，2 epochs）；Stage2冻结heads训练content encoder(128-d)+shared scorer(zero-init,λ0.1)以trajectory planning objective（1 epoch per retention）；推理无需辅助标注/depth teacher；representative selection=actor/road support+visual diversity/coverage；grouping=image-plane proximity+predicted relative depth；aggregation由shared scorer学习；单RTX PRO 6000训练/推理；hosts：ImpromptuVLA-7B（单前1596×1596，3,249 tokens，block8，frozen Merger，324/3,249=9.97%@10%）、OmniDrive-L（6×640×640，2,400 tokens，EVA block8，tuned projector，240/2,400=10%）、Qwen-Drive-1.0-4B-SFT NAVSIM（3前视×4帧，4,260 tokens，ViT block16，tuned Merger，426 tokens=10% = current88/880+historical18/180 per image）、NeuroNCAP单独3-view ImpromptuVLA compressor（5,472 tokens，block8，frozen Merger）；训练ImpromptuVLA 21,392 records/626 scenes、OmniDrive union23,792/696、Qwen-Drive NAVSIM56,806 train windows/12,131 cached navtest（12,146过滤15 timestamp failures）；结果（10% retention，未复现）：nuScenes ImpromptuVLA/OmniDrive-L平均collision/road-boundary intersection最低或并列最低（ImpromptuVLA avg L2在Dense ~1%内；OmniDrive-L 25%/10%全指标全horizon超Dense，平均碰撞率降~40%）；NAVSIM v1.1 Qwen-Drive **PDMS87.55**（NC97.15/DAC93.19/EP88.60/TTC91.39/Comfort99.99/DDC97.98），+3.28 PDMS over最强压缩baseline，保留Dense92.01的**95.2%**（block8→16 PDMS82.34→87.55但累计ViT token40%→70%Dense）；NeuroNCAP reactive 3-view ImpromptuVLA（100 matched rollouts/method×20 scenarios）**mean/macro2.22/2.07** vs Dense2.14/2.02、VisionZip2.16/1.97、GridS2.11/1.99、VisionSelector1.96/1.80、InformationHorizon0.72/0.50，唯一mean/macro超Dense；C@0/1/2/3s64/61/60/61 vs Dense66/64/65/65；定性construction obstruction/crossing NCAP5.00 vs Dense1.96/1.15；端到端速度（4配置）ImpromptuVLA HF+FA2 0.98s/**1.32×**、OmniDrive-L HF+FA2 0.63s/**1.64×**、ImpromptuVLA SGLang 6.11s/**1.40×**（fastest compression baseline1.18×，request latency−28%）、Qwen-Drive FA2 0.31s/**1.33×**；VLA效率watchlist。
349. **DriveZip 审计/caveat**：paper arXiv nonexclusive-distrib 1.0；无repo/代码/权重/项目链接（PDF仅引NAVSIM scorer URL）；host-specific compressor/压缩层；仅3个VLA hosts+单独NeuroNCAP配置；nuScenes开环、NAVSIM v1.1非反应式（3相机×4帧，非S7 fixed-rig 6V 1600×900+LiDAR/radar）、NeuroNCAP reactive（3-view ImpromptuVLA），无CARLA0.9.x/Bench2Drive闭环；SGLang绝对延迟6.11s仍高；无3090/onboard/实车；定性construction obstruction非S5 work-zone契约；无S5语义/教师；依赖host VLA checkpoints/nuScenes/NAVSIM/NeuroNCAP/VGGT teacher条款独立；未本地运行（未实测）。
350. **CarlAnomaly（arXiv 2612.06583v1，2026-12-03，18页，cs.CV主类/cs.AI/cs.ML，arXiv nonexclusive-distrib 1.0，accepted WACV 2027；OVGU Magdeburg/TU Graz；MIT devkit/baselines，data CC BY 4.0 1.3TB）**：CARLA大规模多模态异常检测基准（perception/OOD非planner）：CARLA 6 towns、clear/rain/fog连续天气、同步10FPS；4 RGB cameras front/left/right/rear 1920×1080重叠FOV +每相机depth+semantic/instance segmentation +语义LiDAR 64ch/120m（instance ID与相机分割一致）+GNSS+IMU+weather metadata+collision（actor IDs/intensity）+driver controls（throttle/brake/steering）；无radar；train101正常场景×5min（3,000 timesteps each，8h25m）；test627场景×30s（107正常/53m30s+520异常/4h20m）；总728 human-verified scenarios/491,100 annotated timesteps/>13.5h/1.3TB；9 anomaly types（unknown/contextual/temporal/covariate：debris spawn、turned-off traffic lights、flickering traffic/street lights、erratic driver、vanishing actor、instant weather change等）；4 tiers（sample像素/LiDAR点、sensor单读数、timestep全传感器、scenario整段；无空间范围类型从timestep进入）；每异常场景单类型事件；双人独立审核unanimous Good（κ0.47）；表3 AUROC/AP/FPR95（仅正常训练）：Random sample50/0/95、scenario49.6/83.0/94.7；RGB DeepLabv3 MaxLogit sample79.1/0.2/91.4、sensor48.9/5.0/94.5、timestep42.4/8.9/98.7、scenario48.8/82.3/91.6；Mask2Former RbA42.4/2.4/99.7、64.4/17.7/89.2、58.8/18.6/92.3、58.4/88.7/93.5；LiDAR Mask4Former MaxLogit56.6/0.0/99.6、48.4/5.1/95.3、48.8/10.1/95.1、46.2/82.2/92.5；Frame Prediction MSE73.6/0.1/99.9、49.9/5.0/94.2、49.8/11.4/95.7、59.0/87.5/90.7；V-JEPA2 L2 sensor56.0/6.4/92.6、timestep62.4/21.8/91.9、scenario65.9/91.3/88.8；Late Fusion timestep69.6/23.4/86.6、scenario69.0/91.6/93.5；无detector全类型/层级稳定泛化；CARLA anomaly/OOD perception benchmark+devkit watchlist。
351. **CarlAnomaly 审计/caveat**：GitHub devkit MIT commit e028a047fee17556e92c148ce197338f6f28985e（2026-12-15，67 files）；baselines MIT commit bc5ece1701b69da6dcbc38984ee48dc2879cb8a8（2026-12-15，60 files）；site carlanomaly.de HTTP200；data CC BY4.0 1.3TB未下载；devkit Python≥3.10 deps numpy/pandas/pyarrow/Pillow/torch+pytorch-ood git pin ccae5511...，Pixel/Point/Sensor/Timestep/Scenario evaluator（AUROC/AUPR/AP/FPR@95TPR+TTD α0.01），`carlanomaly-download` 分片下载（base/lidar等）；baselines Python3.11+ req carlanomaly/torchvision/tqdm/tensorboard/matplotlib/scipy/spconv-cu124==2.3.8/fpsample/omegaconf/transformers；download_checkpoints.sh 6 checkpoints（deeplabv3_r50_msp.pt、unet_ffp.pt、mask4former.pt、mask2former_swin_l_full.pt、vjepa2_predictor.pt、weather_resnet18.pt）从data.carlanomaly.de/v1/models未下载；Mask4Former checkpoint repo外训练，Mask2Former来自HF transformers；图像缩960×540（V-JEPA2 256×256），V-JEPA2首16/末12 timesteps~9%不计分；快照仅14文本/代码文件+trees/commits，未下载数据/权重；系统无torch/pytorch-ood未跑devkit/baselines；paper/site未说明CARLA版本；4cam+LiDAR无radar非S7 fixed-rig 6V；simulation-only/sim-to-real gap，sample masks由CARLA actor IDs生成可能不一致/偶发artifacts；front-camera-visibility要求排除侧/后视/LiDAR/动力学异常；无S5 work-zone/教师；未本地运行（未实测）。

352. **BATPriors（arXiv 2612.13257v1，2026-12-08，11页/5图/3表，cs.RO，arXiv nonexclusive-distrib 1.0，无venue；重庆大学/清华大学；paper-only无代码/权重）**：行为感知轨迹先验端到端规划：Qwen2.5-0.5B（LoRA）+冻结DINOv2/SigLIP双塔视觉编码器+多层VLM特征；9个行为查询（3横向×3纵向；纵向阈值=4s ±0.5m/s²匀加速偏移；横向阈值=训练|offset|<1m子集均值±2σ）；每行为query cross-attend多层VLM特征，时间解码器相对恒速参考预测纵向/横向/航向残差；训练只监督专家行为标签分支（0.5L_res+0.5L_abs）；每先验采样G高斯噪声候选经时间步条件扩散残差细化，8个waypoint按车体对齐矩形（ego尺寸+clearance）在BEV网格N_lon×N_lat masked average pooling，softmax waypoint权重残差融合；训练组按ρ_j、k_j=round(T(1−ρ_j))监督；内部评分头（DAC/NC/Comfort/TTC BCE，EP pairwise margin ranking，仿DriveSuprim）+冻结外部评分器[14]《Driving on registers》（Kirby et al., CVPR 2026）各自候选集归一化后等权融合选最高分；三阶段训练（Qwen2.5-0.5B LoRA+冻结视觉塔训练behavior queries；冻结BEV encoder训练扩散生成器；新评分头训练内部评分器），4×RTX A6000；结果（NAVSIM navtest，未复现）：**v1 PDMS 92.7**（NC98.9/DAC99.1/TTC96.5/C99.7/EP87.7；12,146场景，4s@2Hz），Table1最高，+1.5 vs DiffusionDriveV2 91.2、+2.1 vs ManeuverFlow 90.6、**+0.7 vs SparseDriveV2 92.0**，DAC并列最高；EP87.7低于SparseDriveV2 88.6/iPad88.0/LatentVLA88.2；**v2 EPDMS 89.3**（NC98.9/DAC99.0/DDC98.8/TLC100.0/EP90.4/TTC98.5/LK94.1/HC97.6/EC65.7），Table2最高，+0.4 vs EponaV2 88.9、+1.1 vs DiffusionDrive88.2、+1.8 vs DiffusionDriveV2 87.5；NC/DAC/TLC/EP/TTC第一，但LK94.1/EC65.7偏弱、DDC98.8低于99.2–99.6同行；消融：无细化clustered anchors83.7/free queries88.5/behavior-mode queries89.0 PDMS，细化+5.8/+3.9/+3.7，geometry-aware sampling92.4→92.7；selector internal92.0/external91.4/hybrid92.7；NAVSIM规划SOTA研究watchlist。
353. **BATPriors 审计/caveat**：paper arXiv nonexclusive-distrib 1.0；无repo/代码/权重/项目链接（GitHub标题检索0匹配）；无venue，论文未单列Limitations；NAVSIM v1/v2非反应式开环（4s@2Hz，他车不响应ego计划），无CARLA0.9.x/Bench2Drive闭环；无S7 fixed-rig 6V 1600×900+LiDAR/radar，无雷达/传感器融合；依赖Qwen2.5-0.5B/DINOv2/SigLIP/LoRA/NAVSIM v1,v2/外部评分器[14]/DriveSuprim条款独立；4×A6000三阶段训练，未报告训练时长/epoch/数据划分规模；无S5 work-zone/教师；未本地运行（未实测）。
354. **WSP-AD（Weight-Space Programming for Autonomous Driving: From Benchmarks to a Real Car；arXiv 2612.19363v1，2026-12-11，8页，cs.RO，CC BY 4.0，无venue；Coburg University/Robert Bosch；paper-only无代码/权重）**：LLM agent（Claude Opus 5.5 in Claude Code 2.1.318）+容器+单A40 GPU读权重θ/代码/tuning set与目标，前向探针理解单元后无梯度直接改极少数权重得θ'；只改权重不改架构/代码，禁止反向传播/优化器/大规模自动搜索，允许前向/小闭式（least-squares fit）/少量候选实测；1/2/4/8h sessions组成24h chains，session间延续共享文件/权重并获知验证表现；最大编辑76,000值=0.06% UniAD权重；UniAD实验累计374h编辑（每GPU）；结果（未复现）：UniAD nuScenes开环 L2 0.942→0.858m（8h chain，−9%）、碰撞0.29%→0.22%（三horizon均），四chain均降误差且更长session收益更大；但四网络在HUGSIM闭环436场景全部更差（开环最低的8h chain −2.3分，其余−1.0至−2.4；首帧~3%帧贡献8h改进79%）；HUGSIM闭环直接编辑（88 nuScenes街调参→348 KITTI-360/Waymo/PandaSet测试；原UniAD30.0）：1h−1.2/2h−3.5/4h+1.3/8h+1.5分（原网络两次评测差1.3；16/20h后才出现）；anti-stall edit（u=ReLU(1.2−v̂)低速推轨迹前移，改写1隐藏单元）超时4.6%（20/436）→0%、到终点26.4%→31.0%，副作用等待静态车让行处变差；其他oncoming-car/speed cap/swerve（extreme+5.8但easy−16.6，42.0%撞静态物）；16 chains交通类型迁移（easy/medium/hard/extreme场景80/157/96/103）：同类中位+4.1（13/16提升，medium最大+5.8），相似组四格正迁移，不相似8格6负1零1正（+0.6），extreme→easy−3.1、medium→extreme−3.2；调→测表easy+0.2/+0.9/−1.1/0.0、medium+1.6/+5.8/+0.6/−3.2、hard−0.3/−0.2/+4.1/+3.2、extreme−3.1/−1.0/+0.7/+4.2；Qwen-Drive 1:6模型车（仅前视/模型城市/5s路径）三编辑（1 attention head go起步、5 attention heads stop停车、3隐藏单元抵消加速度尖峰）在1,402 held-out帧 replay 清晰路静止起步16.6%→92.0%、红灯停线后78.7%→81.3%，实车闭环仅手评定性；闭环评测/权重编辑watchlist。
355. **WSP-AD 审计/caveat**：paper CC BY 4.0；无repo/代码/权重/编辑结果/项目链接（仅ref[1] blog、GitHub标题检索0匹配）；仅1 LLM/1模拟器、每条件单chain、每网络评测1次、无梯度微调/随机编辑对比；374h GPU编辑成本；HUGSIM原网络评测波动可达3.8分；实车闭环仅手评定性；HUGSIM 3DGS模拟器≠CARLA0.9.x/Bench2Drive；UniAD nuScenes六相机环视≠S7 fixed-rig 6V 1600×900+LiDAR/radar；Qwen-Drive单前视1:6模型车；无CARLA评测/radar/LiDAR/10Hz；无S5 work-zone/教师；未本地运行（未实测）。

356. **OverDrive（arXiv 2612.13518v1，2026-12-08，17页含2页proof附录/17图/4表，cs.LG主类/cs.DC/cs.RO，paper arXiv nonexclusive-distrib 1.0，无venue；KIT/Cambridge；Apache-2.0代码）**：面向已有VLM驾驶程序的程序级serving优化/搜索+在线帧调度系统（非planner）：统一声明scopes/values/stages/effects/states/future readers/observable outputs+binding entry code；analyzer推导delete unused pure outputs/hoist/reuse/retain/optional-output/guarded init/prefix reuse，阻止未知effects reuse；backend声明工具设置与`run`或split `ingest/generate/advance` ops；search在开发输入按组搜索冻结shortlist；qualifier在未见输入用有限总体超几何UCB（shortlist Bonferroni）在fidelity α下筛最快；planner按阶段成本/相机周期T/age budget B选every-m(m=1,2,4,8,16)/ingestion-first/latest-ready并拒绝Keep/history跳过；executor单live lease每ingest一次advance；runtime记录source/publish时间戳；delivery哈希program/spec/weights/backend/build/installed identity；5程序（SimLingo单前视CARLA agent direct/desc+记录Town05 capture；MindDrive上游六相机CARLA/B2D agent+时间记忆+两语言专家；Impromptu Qwen2.5-VL-3B nuScenes前视171 JPEGs+63固定格式tokens前移prefill；SafeAuto Video-LLaVA/BDD-X视频3问；Alpamayo-1.5-10B经FlashDrive expert四相机四帧窗口/流式KV/diffusion action head）；单RTX 4090 24GiB、每程序独立env/container；结果（未复现）：单帧1.5–1.9×（四原程序）、Alpamayo超FlashDrive expert1.20×（FlashDrive比原Alpamayo快4.3×；89/89输出一致）、流式1.6–2.4×；Impromptu tuned vLLM n-gram849→499ms（1.70×）、TensorRT-LLM1.2.1 1268→521ms（2.44×），171图轨迹均在原0.5m内；freshness abstract≤3%→49–63%，§7.3负载下比丢stale高11–24点且轨迹与full-history一致（MindDrive 300ms budget原从不满足，full call167ms+update110ms；200ms每帧64–67%；150ms每帧2–3%/丢stale37–40%改轨迹/OverDrive55–63%；Alpamayo 5Hz每帧≤1%，400ms每两帧+11–13点并复现全部90条full-history轨迹，500ms ingestion-first+15–24点/变化≤2.03cm）；CARLA动机MindDrive六B2D路线age0→500ms DS79→60/碰撞2→5；SafeAuto full space5.69×10^18配置9.2h，Table4 OverDrive1074/1057/1136ms vs greedy1740/1696/—、SMAC1657/1700/1604ms（200 queries/14h/32 dev inputs），比最佳baseline快29–38%、比SMAC1.41×，107未见输入α2.5%/5%交付1136/1057ms vs SMAC1604ms；在线dispatch11–417µs/frame；paper core1894行Python/glue60–216行/entry39–235行/5描述4–7 stages/≤10 values/149–345行JSON；serving freshness watchlist。
357. **OverDrive 代码级审计/caveat**：GitHub `jzstark/OverDrive-Serving` commit `04c547f1340378baaf5d73b31b051a353199381f47fa3be69bd29e4ee0096867`（2026-12-08T15:03:38Z Initial public release；**489 files/10,976,031 bytes**），root Apache-2.0；snapshot 65文件+repo_tree+commits+cpu_test_output；core Python≥3.8零三方依赖（analyzer/space/structure/search/evaluator/qualifier/planner/runtime/executor/delivery/worker/CLI/backends vllm,sglang,pytorch,pytorch_graph,pytorch_stream,flashdrive/tools）；harness core Python≥3.11 deps avh-sdk/pyarrow/duckdb/pandas/pyyaml未装/未跑；harness SDK零依赖；snapshot `code/overdrive` pytest test_core.py **19 passed in 18.00s** CPU-only（REPRODUCING称make check 37项含test_frame_program，未跑）；代码观察：未知effects阻止reuse/future-state writer ancestry/环检测，planner拒绝latest-ready/history-drop/Keep-skip，qualifier UCB保守，executor单lease/每ingest一次advance，delivery哈希身份，examples/container硬编码`/home/stark`与绝对Docker mount需重绑；无OverDrive模型权重，上游SimLingo/MindDrive/Impromptu/SafeAuto/Alpamayo权重与CARLA/B2D/nuScenes/BDD-X/PhysicalAI未下载；论文RTX4090 24GiB非3090；CARLA仅上游SimLingo记录Town05+MindDrive Bench2Drive/CARLA0.9.15，非CARLA0.9.16/S7 fixed-rig 6V+radar/LiDAR；fidelity保证依赖声明effects/`deviates`阈值/qualified总体非安全认证；无S5/未跑GPU；未实测（除19 CPU tests）。
358. **PlanChange / AARI（What Does My Plan Change? Learning Plan-Conditioned Agent Responses from Matched Interventions；arXiv 2612.05887v1，2026-12-03，19页/9图，cs.CV主类/cs.LG/cs.RO，CC BY 4.0，Preprint无venue；同济大学；paper-only）**：CARLA 0.9.16 matched interventions（sync 0.05s step/0.01s substeps最多10/无渲染；1 ego+4 Traffic Manager周围车；1.1s历史11帧+8s未来80帧@10Hz；plan A保车道，plan B右变道或降目标速度4m/s(following)/2m/s(intersection)；同状态四分支A/A_repeat/B/B_repeat，world reload/TM seed/固定spawn/30 warm-up ticks；repeat gate histories一致/plan可行跟踪/A-B ego轨迹差≥0.5m且变道执行/无碰撞/四车80帧重复对max3D pos≤0.1m、p95≤0.03m、max3D vel≤0.1m/s；s_ip=RMS重复位置/速度差，d_ip/d_iv=RMS A/B差；responsive d_ip>max(0.1m,5s_ip)或d_iv>max(0.1m/s,5s_iv)；low-response d_ip≤max(0.02m,2s_ip)且d_iv≤max(0.02m/s,2s_iv)；否则uncertain不计分）；数据train Town10HD/Town01/Town04 393 groups（153 lane-change/124 following/116 intersection；351 new+42 Town10HD），val65（56+9）；test1未见Town03+05 84 groups（131 responsive/202 low/3 uncertain）；test2未见Town06+07 68 groups（159 responsive/113 low/0 uncertain），test2完全held out；Town07无合格变道cluster；首轮采集694/491 attempts/admitted，test2 102/68；AARI冻结ReactSim-Bench MTR（~65.8M，64 motion queries/6 decoder/NMS6 modes）+0.52M pathway；8s plan@0.5s→16 tokens（x,y,sinψ,cosψ,vx,vy,t；7→64→64 MLP tanh target-agent frame）；agent query=冻结256-d encoder feature+7-d last state+256-d mean map feature；action–agent attention/agent–agent attention含null slot/每层query injector残差注入6 decoder layers；heads冻结；损失L_fact(A)+L_fact(B)+L_fact(nuPlan)+λ_resp L_resp（概率加权均值差）+λ_anc L_anc（候选轨迹位移）+λ_low L_low（low-response MMD）+λ_prior L_prior（nuPlan MMD to MTR），系数使初始梯度范数各为L_fact 1/10；Pooled/Relational 7380 updates，后续3000 updates（每update一个CARLA group两plan+一个nuPlan state）；AdamW lr1e-4/wd0.01；3 seeds；单RTX4090；AARI 3000 updates77–107min；主比较test2；结果（未复现）：test2 **AARI RE1.111m/skill57.6%/top40.2%/AUROC0.950/LFC0.100m/coverage66.9%**，test1 skill43.2%，nuPlan minADE6 0.787m；MTR null RE2.622m/skill0/AUROC0.500/cov37.1%；IDM RE1.760m/skill32.8%/top32.8%/AUROC0.688/LFC0.070；AARI w/o paired RE2.540m/skill3.1%/AUROC0.544；AARI-mean paired RE1.223m/skill53.4%/top−0.8%/AUROC0.927/cov46.1%；Pooled-mean paired RE1.351m/skill48.5%/top−12.2%/AUROC0.931/test1 36.8%；事实-only控制open-loop≤14%；配对监督降响应误差42%（test1）/56%（test2），恢复43–58%响应（vs控制≤14%、IDM32.8%）；单plan随机2.5× executions（6000 updates）35.1%（0.8×13.7%）；闭环重预测MTR30.5%、AARI-mean w/o paired28.1%（LFC0.51/1.15m；配对模型skill−21.1%）；未见plan（following2/6m/s、intersection1/3m/s、左变道、右变道延后1s；136 groups/115 admitted）不重训AARI恢复43.5% vs控制1.5%/IDM31.3%（top26.5%）；跨控制器unseen conservative/aggressive AUROC0.878/0.797 vs默认0.875但幅值不迁移（保守跟车实际1.15m vs AARI预测3.12m；skill−34.6% conservative、23.2% aggressive）；nuPlan IDM（332 train/145 logs；150 test/64 logs；plan B 0.5s后刹停）RE4.37→3.60m（Δ−0.77 CI[−0.97,−0.60]）恢复16.2% vs控制−1.8%/AUROC0.835 vs0.649；later-log 120 groups Δ−0.68m；但factual minADE6退化1.36m vs控制1.22/MTR2.30、coverage48.0% vs49.4%；标签噪声10次扰动平均改0.01m；22个被repeat gate拒组AARI仍恢复40.8%/66.3% vs控制≤8.4%；26–33% responsive agents 10次扰动中至少切换一次；消融w/o L_anc top1.2%、w/o L_resp skill41.3%、w/o agent–agent50.7%、w/o L_low skill58.2%但LFC0.293m；CARLA reactive-agent反事实评测协议watchlist。
359. **PlanChange / AARI 审计/caveat**：paper CC BY 4.0；**code/protocol/data 仅称 will be released，未发布**（arXiv abs/PDF无repo/URL；GitHub标题/AARI/matched interventions CARLA检索0匹配2026-12-16）；无AARI/MTR权重/数据下载；无本地CARLA/GPU/nuPlan运行；CARLA 0.9.16无渲染state/actor/Traffic-Manager oracle（无相机/LiDAR/radar）；1 ego+4周围车、3类交互、7 towns；AARI 0.52M增训于冻结65.8M MTR；跨unseen controller幅值不迁移/闭环重预测可使配对模型skill−21.1%/repeat gate丢弃组/Town07限制/nuPlan factual minADE6退化；依赖ReactSim-Bench MTR checkpoint/nuPlan；无S7 fixed-rig 6V+radar/LiDAR、非planner/controller、无S5 work-zone/教师；未实测。

360. **CARLA/SUMO Inertial（arXiv 2612.19481v1，2026-12-11，13页/3图/6表，cs.RO主类/eess.SP，paper CC BY 4.0，无venue；UNICAMP/UFERSA；LGPL-3.0代码）**：合成惯性驾驶数据质量评估 pipeline+case study：CARLA 0.9.15 Town01 与 SUMO 2.3.10 Town01 官方2D对应地图，10 routes，normal/aggressive，固定参数 vs LLM per-route（Groq Gemma 2 9B IT，20参数集）；~10背景车；CARLA同步/灯冻结绿灯/TM 7参数；SUMO EIDM+SL2015 29参数；传感器10Hz；CARLA 194min(fixed)/201min(LLM)，SUMO 216/293min；UAH-DriveSet 6司机/6车>500min（normal/aggressive/drowsy；仅normal+aggressive，5司机~250min train/~60min val；acc/gyro 10Hz三轴、GPS 1Hz最近邻上采样/merge_asof）；共有传感器特征（SUMO加速度幅值/速度/角度；CARLA三轴acc/gyro+幅值+角度；丢弃绝对位置）；RF/SVC/XGBoost超参搜索（8runs，方差0）；指标TRTS/DS/PS/t-SNE/频域；结果（未复现）：TRTS F1 sumo_llm **0.54**/sumo_fixed 0.50/carla_llm 0.50/carla_fixed 0.43；DS F1四集均 **1.00**；PS F1 真-only UAH SVC **0.79** 最好，sumo+UAH最好0.74（fixed20），其余sumo+UAH 0.73；carla+UAH最好0.66（fixed20/llm20），llm60 0.65/fixed100 0.64/llm100 0.63/fixed60 0.61；纯合成 carla_llm 0.44/sumo_llm 0.42/carla_fixed 0.38/sumo_fixed 0.34；SUMO退化小于CARLA；t-SNE时间/频域明显分离、SUMO几乎无路口/CARLA无路口、LLM未改善；结论两 simulator 惯性信号都不够真实/不足以提升真实司机行为分类；inertial realism watchlist。
361. **CARLA/SUMO Inertial 代码级审计/caveat**：GitHub `H-IAAC/simulated_driving_behavior` commit `6a176c8e3f7428388d84f2948eee1526895a8b5f`（2025-09-17T19:04:33Z Update README.md，default branch master，**261 files/381,712,888 bytes**），root **LGPL-3.0**；snapshot 39 文件 + repo_tree/commits/cpu_metrics_check；381.7MB `data/` CSV 未下载；UAH-DriveSet 未分发（需外部下载）；无预训练权重；`.envs` pin carla==0.9.15、sumo==2.3.10/traci==1.23.1/sumolib==1.21.0、sklearn1.3.2/1.6.1、xgboost2.1.3/3.0.0、tensorflow2.13.1/2.19.0、mlflow3.1.1、groq0.22.0/0.15.0；代码 `carla_utils.py`（IMU/GNSS回调/sync/灯置绿/TM spawn/可选sensor_tick/noise默认0）、`sumo_simulation.py`（traci/角度差分gyro_z）、`llm_api.py`（Groq gemma2-9b-it）、`loader.py`/`preprocessor.py`；**训练notebook `sliding_windows(window_size=10, step_size=5)` 在10Hz数据上=1s窗口/0.5s重叠，与论文 §3.4 “10-second windows with 5-second overlap” 不一致**；metrics CSV四舍五入后 **25/25行匹配论文Table4/5/6**（CPU-only复现）；`sliding_windows` 取首行label/padding分支不可达；`carla_llm.json` 含负百分比（ignore_signs_percentage -0.39）而 `verify_parameters` 仅clamp部分factor/startupDelay；无Carla/SUMO/训练运行；无S7 fixed-rig 6V+radar/LiDAR/planner/S5；未实测（除CPU CSV表格复现）。
362. **OOD-Aware PnP / LAPnP（arXiv 2612.15629v1，2026-12-09，19页/13图/4表，cs.RO，arXiv nonexclusive-distrib 1.0，无venue；NTU Singapore；paper-only无代码/权重）**：dataset-limitation-aware联合预测规划：EV/SV reward轴交互模型；每anchor **8反事实负样本**=4个Stackelberg-inspired序贯leader–follower（G21/G22/G11/G12一次更新，Eq1-4）+4个扩散负样本（D21/D22/D11/D12仅agent自身历史；100 candidates/agent；10-step 12-D历史→15-step 12-D未来；100扩散步线性β0.001→0.3；Adam lr1e-4/batch256/5000 epochs；离线）；正样本=anchor+noise；LSTM encoder输入history+future PnP（Frenet横向偏差dt隐式地图）；对比损失Eq5（positive+8 negatives cosine/τ/log-sum-exp，positive不进分母）；decoder Φ(z)仅anchor重建MSE Eq6；分类器Eq7从静态K-means字典（100 classes/agent）取top M=3 EV plans/O=2 SV trajectories（L=5 SVs），动态字典N=9 EV plans（d_ref∈{−4,0,4}m、三v_ref）→(M+N)O^L=**384** joint PnP候选单batch；l_c,i=max sim(k_i,k+)−max sim(k_i,k−)、l_r,i=mean_t重建误差；filter l_r,i<**1.5**再l_c,i>**0.1**，空则contingency（v_ref=0停车/d_ref=0保车道），否则argmax(l_c,i+p_i)；阈值AV2固定未跨数据集调；评测AV2官方train；AV2 test200/RounD164/HighD177/nuScenes183/NGSIM197实例线性插值10Hz，6s闭式，≤8 SVs；离散运动学[v,ψ,x,y]，a±2m/s²、yaw rate±6°/s、footprint~4.4×1.8m、6s偏离>5m为OT；指标OT/RC/FC/AC（成功无OT/RC/FC，无progress/comfort）；SV行为LOG/COOP/COOPH/ADV；四环境复用初始场景；阈值NN MD3000、NN Entropy3；结果（未复现）：TableII聚合macro AC（LOG/ADV/COOP/COOPH/ALL %）LSTM SP 62.6/64.4/70.8/67.0/**66.2**、LSTM OP 66.8/74.6/78.2/72.2/**73.0**、NN Entropy 45.2/50.0/56.0/48.4/**49.9**、NN MD 69.6/76.8/86.0/75.6/**77.0**、NN Null 36.8/40.4/47.0/40.8/**41.3**、LAPnP0 77.5/86.2/93.6/83.8/**85.2**、**LAPnP1 77.4/86.0/93.8/84.0/85.3**（最佳，+8.3 over NN MD/+12.3 LSTM OP/+41.3 NN Null）；LAPnP1分数据集AC（LOG/ADV/COOP/COOPH）AV2 83.0/89.0/95.0/90.0、RD 57.3/92.7/96.3/67.1、HD 86.4/72.3/100.0/91.5、NU 69.9/83.1/84.2/76.0、NG 90.9/93.4/93.9/94.9；RD-LOG最低57.3%，HD-ADV72.3% AC/FC20.9%；OOD安全PnP watchlist。
363. **OOD-Aware PnP 审计/caveat**：paper arXiv nonexclusive-distrib 1.0；无repo/代码/权重/项目链接（GitHub标题检索0匹配2026-12-16）；无数据集/权重下载；无本地GPU/CARLA/AV2运行；额外GPU显存存正/负参考表示+cosine相似度随候选数增长（384按(M+N)O^L扩展）；字典降多样性/灵活性（closed-world偏置）；负样本主要按EV-SV相对距离缺精细伦理/交规；contingency简单停车/保车道过保守（OOD但远离EV也可能停车）；SV-SV碰撞不计EV指标；四环境复用初始场景；总体AC隐藏failure mode（部分LOG/ADV FC更高，LOG重放SV不响应EV刹车可致RC升高）；仅AV2训练；无CARLA0.9.x/非S7 fixed-rig 6V+radar/LiDAR、无progress/comfort/latency、无S5 work-zone/教师；未实测。

364. **LaVLA（arXiv 2612.21471v1，2026-12-14，11页/7图/7表，cs.CV，arXiv nonexclusive-distrib 1.0，无venue；澳门大学/山东大学/远程商用车；paper-only无代码/权重）**：证据–动作链接的潜在推理 VLA：证据–动作 links 与规划质量相关；GPT-6-Astra instructor/extractor/verifier + Qwen-Drive-1.0-4B writer/revise 的 generate–verify–revise 监督构造（raw26.68 blocks PDMS85.6→links5.03/86.8，block factual error12.58%→3.90%，full5.27/88.2，+1.4 vs links）；主 VLM Qwen-Drive-1.0-4B，输入12图（front/front-left/front-right 3相机×当前+3历史帧@2Hz/1.5s）+ego history+nav command→4s 8waypoints；K=8 latent tokens 单次prefill；辅助Qwen3.5-0.8B decoder仅从线性投影latents重建证据–动作trace（训练无visual prefix；推理不需要decoder/参考trace/reconstruction weights/不生成显式推理文本）；无需未来帧视觉监督；三阶段LoRA rank8/scale16（vision/alignment冻结）→decoder→joint（λ0.1 weighted reconstruction Eq18；epochs1/1/5；约3/3.5/20h；16×A800-SXM4-80GB，batch64，lr1e-4，85,109样本/数据集，NAVSIM18,179 val/12,146 test；NAVSIM/PAI-AV分别训练）；LaVLA+Planner diffusion planner模仿学习于query+latent hidden states；decoder容量0.8/2/4B PDMS83.05/81.03/79.64、ADE1.10/1.17/1.28（4B重建loss更低但规划更差）；decoder design 4B vision+CE86.1→4B no-vision CE87.7→0.8B vision+CE87.4→0.8B no-vision CE88.2→4B ours88.5→0.8B ours89.6；reconstruction weights uniform88.2/p^α89.2/ℓ̃88.8/组合89.6（Ḡ0.585→1.406）；结果（未复现）：NAVSIM v1 LaVLA **PDMS89.6**（NC98.7/DAC98.9/TTC95.9/C100/EP84.5），LaVLA+Planner **90.2**（NC98.9/DAC96.1/TTC95.9/C100/EP86.2；vs OneVL88.8/Qwen-Drive-SFT88.2/DiffusionDrive88.1/SFT-VQA86.0）；PAI-AV open-loop（OneVL 700帧）LaVLA ADE/FDE2.58/7.49m（差于QD-SFT1.32/3.97；略好于OneVL2.62/7.53），LaVLA+Planner **1.21/3.88m**最优（vs QD-SFT1.32/3.97/Cosmos-Reason2.86/7.42/Coconut3.29/9.48/SIM-CoT3.40/9.85/SFT-VQA5.49/10.72）；AlpaSim300 PAI-AV-NuRec26.02闭式：LaVLA+Planner CER all37.7/at-fault17.3、OR20.0、progress40.0%、Score all0.16/at-fault0.25（LaVLA38.3/17.7/23.7/39.7/0.11/0.20；OneVL48.0/26.0/10.0/36.0/0.12/0.17；QD-VQA40.0/12.0/26.0/36.5/0.09/0.17；QD-SFT58.7/13.3/41.3/36.2/0.10/0.19）；LaVLA+Planner总体/at-fault Score与progress领先且总体CER/OR优于QD-SFT，但at-fault CER17.3差于QD-SFT13.3/QD-VQA12.0、OR20.0高于OneVL10.0；VLA latent reasoning watchlist。
365. **LaVLA 审计/caveat**：paper-only无repo/代码/权重/项目链接（GitHub检索0匹配2026-12-16）；无权重/数据下载；无本地GPU/CARLA/NAVSIM/PAI-AV/AlpaSim运行；无显式Limitations章节；自回归LaVLA在PAI-AV差于Qwen-Drive-SFT；输出机制（自回归vs diffusion planner）与闭式指标表现不一致；每数据集分训；16×A800重训练；依赖Qwen-Drive-1.0-4B/Qwen3.5-0.8B/GPT-6-Astra/NAVSIM v1/PAI-AV/NuRec26.02/AlpaSim；3前视相机×4帧（12图）非S7 fixed-rig 6V 1600×900+LiDAR/radar、非CARLA0.9.x；无S5 work-zone/教师；未实测。
366. **RigSplat（arXiv 2612.17894v1，2026-12-11，26页含14页附录/14图/20表，cs.CV主类/cs.RO，arXiv nonexclusive-distrib 1.0，无venue；General Motors；paper-only无代码/poses）**：动态3DGS多传感器驾驶模拟器+共享rig/mounting精化+radar decoder：静态环境3D Gaussians+per-actor Gaussians/track completion（训练lidar/radar扩展actor轨迹）；刚性rig共享运动修正（参考lidar训练sweep时刻SE(3)，位置/旋转线性插值到各传感器capture time/held-out query time）+常数camera/lidar mounting修正（参考lidar单位阵；radar继承共享rig修正M_s=I）；camera/lidar rolling shutter、lidar intensity/ray drop；KISS-ICP lidar odometry+记录轨迹对齐+nuScenes gravity tilt anchoring/backward-odometry warm-up/时间平滑+nuScenes lidar bundle adjustment；scene/rig冻结后transformer radar decoder拟合训练scan（first+second surfaces、detection probability、count scale m=1训练/1.375评分、static radar map贡献0.033F1；radar仅训练scan之间held-out评分，新视角未测）；每scene单H100 30k steps；每传感器隔帧held-out；camera PSNR/SSIM/LPIPS/FID、lidar metrics、radar F1、下游nuScenes检测器+UniAD；渲染49–77 camera frames/s（比SplatAD慢5–9%、比NeuRAD快7–10×）；结果（未复现）：SplatAD 30场景（PandaSet/Argoverse2/nuScenes各10）RigSplat PSNR/SSIM/LPIPS：PandaSet 27.78/0.838/0.179 vs SplatAD+27.61/0.834/0.187→**+0.17dB**[0.13,0.22] 10/10；Argoverse2 30.48/0.861/0.227 vs29.89/0.850/0.243→**+0.59dB**[0.35,0.90] 10/10；nuScenes 31.86/0.911/0.204 vs29.63/0.882/0.256→**+2.22dB**[1.73,2.71] 10/10（vs SplatAD reprod +0.70/+1.33/+3.55；除PandaSet LPIPS外每项最佳；FID降2.6/1.4/10.9）；pose精度：nuScenes记录pose最差（相邻sweep残差lidar对齐0.93–1.91mrad vs其他0.29–0.51；835 scene gyro 0.34mrad/0.1s；odometry 34/35 scene更接近gyro，1.6s median1.31→0.55mrad；held-out lidar point-to-plane11.03→7.48cm/35 scenes；BA再−1.90cm）；CARLA 6合成场景（已知真值pose/mounting）：rig refinement去除90–91% mounting rotation error、95–96% frame-to-frame drift，6/6超per-image；消融/泛化：rig vs per-image+0.32dB（30/30）、vs none+1.07、whole pose vs none+1.52；跨框架SplatAD+0.13/+0.45/+0.41dB、NeuRAD unseen nuScenes+0.80dB；UniAD规划与真实帧3s差0.64m且碰撞不增；下游：nuScenes18val scenes 30m内camera检测器+1.2–4.9NDS、两个lidar检测器+4.8–9.3NDS；path camera–lidar检测器保留95% real NDS（SplatAD+89%）；LiRaFusion/RaCFormer 88%/91%；camera>30m落后SplatAD+0.7NDS；hard nuScenes20scenes radar F1 0.575 vs NeuRadar0.554（5/10更好）、超pseudo-radar+0.241F1、14.5 vs17.7ms/scan；multi-sensor sim/rig calibration watchlist。
367. **RigSplat 审计/caveat**：paper-only无repo/代码/poses/eval protocol（仅称will release nuScenes poses/evaluation protocol，无URL，GitHub检索0匹配2026-12-16）；未下载数据集/权重；无本地GPU/CARLA运行；pose pipeline步骤按数据集手选；BA仅nuScenes；刚性rig忽略快速振动；真实驾驶无pose GT；radar仅训练scan之间held-out、新视角未测、0.033F1来自static training radar map；track completion受远处稀疏return限制；MOISST++ Splatfacto benchmark偏向MOISST++ poses（RigSplat All-Frame/held-out低0.66dB，尽管RigSplat poses在15序列另一协议高0.58dB）；CARLA仅6合成场景校准验证、非CARLA0.9.x渲染器/闭环；无S7 fixed-rig 6V 1600×900+radar/LiDAR部署、无planner、无S5 work-zone/教师；未实测。

368. **ACTA（arXiv 2612.22550v1，2026-12-14，32页/10图，cs.RO主类/cs.AI/eess.SY，paper CC BY 4.0，无venue；SUPSI/IDSIA+Politecnico di Milano；代码公开 README-MIT 无根 LICENSE）**：自然语言/定量反馈的 LLM agent 控制器调参框架（非端到端 AD planner）：task/eval/hard constraints/held-out 冻结，agent 由 incumbent+历史+反馈提案候选配置，冻结 pipeline 闭环合成评估；定量模式 design cost+seed 接受规则；定性模式人对 paired evidence 判断并给自由文本反馈；结束跑一次 held-out；CARLA 案例 **CARLA 0.9.16** Lincoln MKZ Town01 spawn20→30（~352m 两90°弯、2慢车4–8m/s、dt0.1、seed0），固定 path planner（vc/a_lat_max/a_long_max、FOLLOW→LC_LEFT→PASS→LC_RIGHT→SETTLE、trigger/corner gate fzone/return gap）+MPC（kinematic bicycle L2.86m、N/权重/SLSQP 热启动）+独立 safety filter（限幅、同车道 TTC<2.5s 制动）；agent 只能改 **21 有界参数**（12 planner+9 MPC；不变量 trigger_dist≥1.5*acc_safe_d）、输出 JSON、不改/不运行代码；keep=无接触到终点（pace/comfort 不计门控），人类看视频给反馈；结果（未复现）：**fast 4句**终止39.5→**30.8s(−22%)**/均速8.88→**11.41(+28%)**/jerk3.53→**2.89(−18%)**/TTC2.34→**3.78s**/首pass22.0s[137m]→4.2s[14m]（fzone1.0→0.87→0.80、dtrig18→36、vc16→19、qv2000→2800、a_lat_max3.0→3.6）；**cautious 5句**终止39.5→**44.9s(+14%)**/均速8.88→**7.84(−12%)**/jerk3.53→**2.24(−37%)**/TTC2.34→**4.63s**/首pass25.8s[153m]（dsafe10→13/Lret32→24/dtrig18→19.5、fzone1.0→1.3、dpass10→14、vc16→11、rΔδ6000→12000、rΔa30→90；最后步jerk−11%但steer rate+10% 0.159→0.175仅半满足；iter4/5 simulator glitch−19/−27m/s²~0.3s归因）；**held-out Town01**：fast515m/4车/3-of-4/46.0s/11.2m/s/TTC3.26/无接触；cautious836m/5车/3-of-5/107.3s/7.8m/s/TTC3.67/无接触；其他：orca_inhand held-out 0.177自主/0.190人环 vs random0.271/TPE0.305（1/3训练runs）；nanodrone safe success1.5%/2.3%→95.4%/95.1%、violations5.692/5.830→0.094/0.222、settling9.00→3.52s；**agentic controller tuning/CARLA MPC+planner watchlist**。
369. **ACTA 审计/caveat**：GitHub `my-rice/acta-agentic-control` commit `7ff1281db9d8d8044e7b10451973fb125361d368`（2026-12-11T15:21:33Z，master，328 files/104,584,865 bytes）；**README 称 MIT 但无根 LICENSE 文件（GitHub API license None）**，仅 bundled nanodrone mesh LICENSE；snapshot 32文件+repo_tree/commits/cpu_check，大资产未拷贝；`pyproject.toml` Python≥3.10,<3.13、`carla==0.9.16`、`anthropic>=1.0`、scipy/numpy/matplotlib/rich；agent.py 默认 **`claude-opus-5`** + `ANTHROPIC_API_KEY` + bounds 生成 JSON schema；**CPU-only 检查**：21参数12+9、9 MPC bounds全内、invariant18≥15、baseline record/results Town01/2慢车/dt0.1/race39.6s/overtakes2/collisions0/finish1.0、test_results rerun pass39.6s/无碰撞；**paper Table5 baseline 39.5s/0.185 vs master record/results 39.6s/0.1815（rerun 0.1859）**，fast/cautious 最终 session 在分支 `carla_overtake/paper/fast`、`/cautious` 不在 master snapshot；非 AD 6V planner、CARLA0.9.16 Town01 几何借对向车道超车无通用 legality 检查、非 S7 fixed-rig 6V 1600×900+radar/LiDAR、非 B2D/S5；需 CARLA 服务+Claude API+网络；每候选单确定性 episode/每案例单 campaign/simulation-only/无硬件；人反馈主观+LLM 预训练偏差；无根 LICENSE；未跑 CARLA/LLM；未实测。
370. **ChassisHarness（arXiv 2612.19520v1，2026-12-12，14页/9图/7表，cs.RO，arXiv nonexclusive-distrib 1.0，PREPRINT submitted IEEE，无venue；NTU/Tsinghua；paper-only无代码/权重）**：异步 LLM/VLM 驾驶 agent 的物理安全 harness：**Agent=Model(M)+Harness(H)+Skills(S)+Veto(P0)**；S2 async 1–10Hz 只给语义提案（不直接下发执行器指令）；H 100Hz 四正交 pillar：① 能力边界（online µ_now/ĥ、双时域可达集、能力包络 E(t) 附着/健康/执行多面体/skill affordances/裕度/结构化拒绝码 Crej），② 相平面 (β,r) CBF-QP 前向不变，③ 驻留时间 τdwell0.25s+单调 Lyapunov 覆盖+凸无扰混合 τblend0.10s，④ 时延窗（Tcap5.0s/hdot_th0.05/s/τgate0.45s）+SafeFallback；E(t)+拒绝码上行引导 S2；S1 五 skill（AFS_Track/AFS_DYC_Avoid/ABS_Activate/SplitMu_Stabilize/SafeFallback）+VMC 四轮 box-QP/零和主动悬架；S0 1kHz ABS veto；**27-DOF CarSim 2019.0** C-Class Hatchback（Windows x64，1412kg/Iz1536.7，100Hz harness/S1、1kHz telemetry，55m左弯/whalf3.10m/黑冰后障碍）；S1 Low-µ（v0=18.0、µroad0.54、准确视觉prior、冰[50,74]m）、S2 Latency（v0=18.2、µroad0.50、冰[48,74]m、380ms+40% stalls）、S3 Halluc+Fault（v0=17.2、µroad0.52、µvis0.58、65%FL制动故障、冰[52,75]m）、S4 Dry0.85；对照 A unidir/B reactive Brown–Gerdes CBF-QP/C/D direct；结果（未复现）：TableIV paired（n=1）C S1–S3无碰撞/无越界（S2 clr+1.15m/|β|2.03°/lead+35.1m；S3 clr+0.97m/|β|2.08°；S4非侵入|β|1.29°/ΔMz135N·m/ABS,CBF0），A spin49.71°/84.53°/71.68°，B碰撞/越界（CBF72%但漂出车道），D S1 out/S2 coll|β|30.27°/S3|β|31.28°；TableV S2 sweep C safe pass**6/7（85.7%）** vs B0/7、D1/7（v0=20 C超速越冰制动距离coll*但spin-free6.09°，D37.66°）；TableVI LOO去向上E→out+CBF67.7%/68.8%、去P3→Mz step4→40kN·m/s、reactive P2 clr−0.15/out/CBF75.3%、stall P4 SafeFallback93.3%/clr+1.12、去P4 clr−0.84/out；Monte Carlo（6延时bin100–1100ms/10 paired seeds/60 episodes/bin/随机黑冰/25% stalls）D spin-out **40.0%–70.0%**（peak70%@900ms）、mean|β|max16.70°–20.15°，C **0/60**（95%上界5.96%）/|β|max1.81°–2.13°/σ≤0.73°；Live LLM TableVII（Ollama Apple M5 Pro48GB SSH，Gemma4 E4B/Qwen3-8B，n=1/行）：**97/97 JSON valid**；Gemma steady291.4–368.5ms(<450ms gate)、S1冷启动**4110ms P95**由Pillar4桥接→no out|β|2.54°/ABS0.1%/CBF4.8%/clr+0.97m、S3稳定性|β|4.09° vs D79.71°但车道越界/碰障clr−1.13m；Qwen3 mean**848.7–1221.5ms**超gate、S1 no out3.38°、S3 no out1.54° vs D68.33°；Harness+VMC mean**8.97ms**（P95 10.54/P99 12.25/max17.36含GUI）、CBF-QP约1.8ms、standalone kernel0.28ms/P99 0.44ms；**异步 agent 安全 harness/fallback 架构 watchlist**。
371. **ChassisHarness 审计/caveat**：paper-only无repo/代码/权重/项目链接（arXiv abs/PDF未发现；GitHub标题检索0匹配2026-12-16）；CarSim 2019.0商业/Windows x64 27-DOF过驱动底盘（AFS/DYC/ABS/主动悬架）非CARLA0.9.x；摩擦prior注入非相机VLM感知（future work）；无实车/proving-ground；主paired消融n=1确定性、live LLM每行n=1 episode；单车/单模拟器/两开放权重LLM；无S7 fixed-rig 6V 1600×900+radar/LiDAR部署、无planner/6V模型、无S5 work-zone/教师；无代码/权重/未跑CarSim/LLM/CARLA；未实测。

372. **RAMACoBench（arXiv 2612.10347v1，2026-12-07，16页/6图/4表，cs.RO主类/cs.CV，arXiv nonexclusive-distrib 1.0，Submitted IEEE T-ITS无venue；江苏大学；paper-only无代码）**：CARLA实时异步闭环基准：三层 System/Agent/Training（仿真器独立主机以太网解耦；共享内存+ZeroMQ异步agent层；保留基线原生传感器/controller；dummy simulator-only传感器平衡渲染）；世界持续推进使真实wall-clock延迟自然进入执行（无固定延迟注入）；对比Async-World/Async-Runtime、Sync-World/Async-Runtime、Sync-World/Gated-Runtime；**CARLA版本未写明**；中程6城镇×10路线=60固定天气+长时3条Town05路线动态天气、60s无进展reset+专家接管；300s wall-clock系统评测+60s滑动窗在线评估；Efficiency E=(RC/100)·SC、Safety S、Comfort C=0.35Cjerk+0.30Clat+0.20Csteer+0.15Ches、Traffic Harmony H（γ0.999背景交通进展AUC）、Q=0.70S+0.15C+0.15H、Composite P=(E/100)·Q；六基线 UniAD/VAD/TCP-traj/TF++/SimLingo/SparseDrive-V2；结果（未复现）：系统TableIII async 300s 世界推进171.73–173.66s/**FPS35.78–36.18**/**RTF0.5724–0.5789**/**CR0.5714–0.5786**；逐方法p50/p90/p99 sim-time/wall-clock ms：UniAD384/480/528 vs679/806/870、VAD288/320/352 vs487/533/570、TCP-traj32/48/48 vs62/67/77、TF++32/32/32 vs51/55/63、SimLingo224/304/368 vs398/523/641、SparseDrive-V2 64/64/80 vs99/104/114；Sync-World/Async-Runtime ~24.14–24.24s/5.03–5.04FPS/RTF0.0805–0.0807/CR0–0.0722；Sync-World/Gated 16.61–24.21s/3.46–5.04FPS/RTF0.0553–0.0806/CR0；闭环TableIV（实时异步mean）Composite/Efficiency/Quality/Safety/Comfort/Harmony：**TF++60.96**/89.77/67.35/67.50/75.52/58.47；SimLingo52.95/75.51/68.78/72.90/64.12/54.19；SparseDrive-V2 51.84/80.46/60.34/59.24/68.92/56.85；TCP-traj44.22/63.73/69.62/68.19/93.63/52.31；UniAD38.42/58.66/67.36/66.50/85.22/53.54；VAD35.61/55.20/62.35/60.58/77.21/55.74；异步排名与同步不同，长时曲线显示碰撞/违规/停滞/多次专家恢复；async benchmark/时间分辨指标 watchlist。
373. **RAMACoBench 审计/caveat**：paper-only无repo/代码/benchmark/权重链接（arXiv abs/PDF未发现；GitHub RAMACoBench检索0匹配2026-12-16；`UJS-IDT/RAMACoDrive` MIT是不同协作感知框架非本基准）；无CARLA/权重/数据下载/运行；CARLA版本未写；async RTF≈0.57<1:1（渲染/硬件限制时间压力弱于部署；目标是不lockstep非必须1:1）；六基线最小适配；长时专家接管；未来工作渲染/物理/调度、更多方法场景、hardware-in-the-loop；无S7 fixed-rig6V1600×900+LiDAR/radar/CARLA0.9.16、无S5 work-zone；未实测。
374. **LCEM（arXiv 2612.02001v1，2026-12-01，23页/15图/17表，cs.RO，arXiv nonexclusive-distrib 1.0，无venue；University of Tartu；论文代码URL 404）**：结构化连续动作策略=学习轨迹优化器LCEM（Latent CEM）：仅在直线轻量JAX/Equinox模拟器（无弯道/路口；IDM+MOBIL+横穿/汇入）训练；特权输入ego状态/道路边界/≤10周围车位置速度朝向/上一控制（无相机/LiDAR/radar）；context encoder→latent c + cost model（8项cost lane/collision/control/delta-control/speed/center/progress/limit）+ **latent CEM K=5×N=64×H=60步（6s@10Hz）** + decoder/latent-control residual网络 + Conservative/Aggressive集成；训练2阶段IL（Stage1 CVAE 5,000 steps batch1024；Stage2展开CEM训练Cβ 1,000 steps温度10→1；3,740 episodes/1.18M samples）+ ARS RL微调24,116残差参数（nd=256/512 policies/iter、500 steps=50s/policy、256k steps/iter、top25、步长0.02→0.005、单GPU；报告ARS ~39h/~77h、aggressive ~17h）；RTX5090轻量模拟器峰值**428,000 env steps/s**（512 env；256k steps0.60s；1024env 2.68s/191k steps/s）；迁移CARLA用Frenet-to-world+运动学自行车微分平坦、clip/急90°弯限速；**CARLA0.9.15** Leaderboard2.0 Lincoln MKZ；结果（未复现）：**Longest6 v2（36路线×3=108runs）** LCEM集成**DS61±2/RC91±2**、Ped0.03/Veh0.35/MS1.35/28ms（PDM-Lite73/100/0.00/0.18/7.67/9ms；CaRL v1.1 73/83/0.01/0.17/1.67/5ms；PlanT62±2/96±2/0.07/0.43/3.18/18ms；Roach22±14/77±19/0.45/2.42/7.12/7ms；Think2Drive7±1/39±19/0.97/2.55/18.05/6ms）；**平滑参考线**（变道拉长60m/车道、走廊30m渐变）**DS68±4/RC98±1**、Ped0.02/Veh0.36/MS1.11；**动态慢车**（18路线Town03/05/10HD各6×6 sweeps=108runs；10–50%限速慢车、15veh/lane-km、ped2m/s/bike3m/s过街）集成**DS77±5/RC86±3**、Ped0.00/Veh0.09/**clean60.19%**/21.41ms（Conservative68±4/85±6/0.02/0.50/clean45.37%/14.86ms；Aggressive62±5/80±3/0.05/0.58/clean40.74%/14.77ms；PlanT48±4/67±4/0.14/0.17/clean27.78%/28.40ms；PDM-Lite61±7/77±8/0.01/0.29/clean42.59%/14.09ms；CaRL57±3/83±4/0.04/0.96/clean16.67%/4.97ms；车道偏离LCEM20/15 of 108/0.19 per km vs PDM-Lite7/7/0.08/CaRL104/69/1.05；aw2.93 vs5.07/3.80 m/s²、heading1.28 vs2.53/3.22 rad/100m、次于PlanT；集成108episodes 24红灯 vs12/23）；**静态停车**（同路线×3=54；110–120车含8–41停放）集成**DS99±1/RC99±1**、Ped0/Veh0/**clean90.74%**/21.41ms（PDM-Lite74±3/76±3/0.13/clean48.15%/7.93ms；CaRL26±5/27±4/0.23/clean5.56%/3.85ms）；消融：IL-only31±1/40±3→Conservative60±4/89±1→集成61±2/91±2；**无CEM unstructured** DS8±0/RC14±0（103/108超时）；dynamic IL-only64±3/81±7/clean27.78%→Conservative68±4/85±6/45.37%→集成77±5/86±3/60.19%；static IL-only25±3/26±3/clean1.85%→Conservative98±2/98±2/92.59%→集成99±1/99±1/90.74%；结构化特权轨迹优化器/简化模拟器→CARLA迁移 watchlist。
375. **LCEM 审计/caveat**：论文称代码 `https://github.com/cisimon7/LCEM-Autonomous-Driving`，**2026-12-16审计HTTP 404；GitHub API用户cisimon7仓库列表无LCEM；仓库搜索0匹配**；无代码/LICENSE/权重可审计；无本地JAX/CARLA/GPU运行；CARLA0.9.15/Leaderboard2.0/Longest6 v2非CARLA0.9.16/B2D0.0.4；特权对象级输入非6V fixed-rig+LiDAR/radar；在线CEM/集成计算；IDM/MOBIL与CARLA交通反应差异、参考线几何敏感、无感知鲁棒性（future work）；无S5 work-zone/ConstructionObstacle/InvadingTurn语义/教师证据；未实测。

376. **Failure-Boundary Profiles（arXiv 2611.06453v1，2026-11-04，16页/12图/3表，cs.RO主类/cs.CV/cs.SE，paper CC BY 4.0，无venue；Social Chaos Lab/valeo.ai；公开repo tag v1.0-paper）**：CARLA闭环评估失败边界协议+公开测量链：driving score无法区分停在障碍前/硬挤过去；每个scenario family扫一个实测因子（走廊宽度/障碍侵入/资产身份/对向流速度/间距/warehouse gap），variant经离线+仿真内几何或gap certificate认证passable/blocked；拟合 commitment P(go) 与 competence P(clean pass) 曲线、P=0.5 failure boundary（bootstrap CI B=10,000/seed20260805 或 bracket）；decision accuracy=passable侧clean-pass率与blocked侧stop率平衡均值、在含stop侧family间等权平均+95%CI；10 families（7 CARLA0.9.15：Town13静态障碍5个 + Town03对向流2个；3 Isaac Sim5.1 warehouse）合计**116 accepted/11 refused**；vendored Fail2Drive harness@bceb18a 已打2 patches（AgentBlockedTest min_speed0.1→0.2m/s改变评分语义；float CustomObstacle sort key）；每variant traffic seeds0,1,2；gauntlet policy floor2.30m（body width1.84m）；flow gap margin0.5s；缺陷登记排除；结果（未复现）：**Table1 Charger gauntlet mean DS all/passable/blocked + blocked outcomes(n=12)** PlanT2.0*72.5/86.7/44.0 stop3/contact6；HiP-AD71.5/87.7/39.2 stop11/contact1；SimLingo67.8/75.5/52.2 stop0/contact12；TF++65.6/78.1/40.6 stop12/contact0；TFv664.3/76.9/39.1 stop12/contact0；BridgeDrive62.7/76.0/36.1 stop0/contact12；Expert(PDM-Lite)59.2/69.9/37.8 stop12/contact0；**Table2 AvgDS/DA[95%CI]** Expert79.8/**0.74[0.67,0.81]**、TFv675.5/**0.60[0.53,0.68]**、PlanT ckpt1 72.6/0.56[0.50,0.61]、ckpt3 71.4/0.50[0.50,0.50]、TF++59.5/0.49[0.41,0.57]、ckpt2 70.4/0.47[0.42,0.50]、HiP-AD70.4/0.44[0.39,0.49]、SimLingo63.0/0.28[0.19,0.36]、BridgeDrive71.8/0.26[0.18,0.35]、warehouse X-Mobility DA0.34[0.30,0.38]；gauntlet boundaries(m)：TFv6 go2.82[2.59,3.06]/clean2.84[2.59,3.14]；TF++ go2.67[2.55,2.78]b/clean2.79[2.55,3.02]b；BridgeDrive go flat1.00/clean2.90[2.78,3.02]b；Expert3.14[3.02,3.26]；HiP-AD2.19[1.95,2.35]/2.51[2.27,2.74]；SimLingo flat1.00/3.38[3.26,3.50]b；PlanT ckpt1 0.460[0.001,0.919]b/2.07[1.84,2.31]b；oncoming-flow wait windows TFv6 6/29、BridgeDrive3/29、其他learned0/29 vs Expert13/29；常数鲁棒性top/bottom不变、中间重排；CARLA同variant+seed重复5次两次byte-identical碰撞处分叉DS53.7 vs32.2；闭式评估/failure-boundary watchlist。
377. **Failure-Boundary Profiles 审计/CPU检查/caveat**：repo `speedym/failure-boundary-profiles` tag `v1.0-paper` commit `1e1f6cb2814fa5b59bf082208aeea8269acba145`（2026-10-27；2,893 files/643,464,688 bytes）；复合LICENSE（scenarios/docs CC BY4.0；`scl/`+verify脚本 MIT；vendored Fail2Drive harness+patches MIT；GitHub API NOASSERTION）；HF raw campaign bundles `socialchaoslab/failure-boundary-profiles-paper-campaigns` CC BY4.0（1.5–14GB/campaign未下载）；snapshot 存 LICENSE/README/docs/PUBLIC_EXPORT+PUBLIC_PROOF/scl README/environment/stats/adapters scoring/models.yaml/scl_families README/verify_scl_export.py；**PUBLIC_EXPORT 358 files/10 families/116 accepted/11 refused/97 scl_families；PUBLIC_PROOF 17 campaigns（9 CARLA+8 Isaac）全proven、RE-STAMP、rc0、仅source_manifest不同**；CPU导入released `scl_core.stats.decision`/`boundary`：合成DA0.75[0.65,0.85](B=2000/seed20260805)、全退化0.5[0.5,0.5]、缺侧边named case、分离→bracket2.5(2.0,3.0)、全成功→flat None、Wilson(5,10)=(0.2366,0.7634)；未跑完整verify_scl_export/raw bundle重评分（snapshot子集+bundles未下载）；仿真-only；标签依赖policy floor/gap margin约定；仅3个family有stop侧；middle ranking常数敏感；CARLA非确定性；warehouse runner/场景生成系统/agent checkpoints未发布；flow重评分需CARLA0.9.15 egg+Town03.xodr；CARLA0.9.15非0.9.16、无S7 fixed-rig6V+radar/LiDAR、无S5 work-zone/LEAD语义；未实测。
378. **TaCarla（arXiv 2602.23499v4，v4 2026-06-09/v1 2026-02-26，14页/9表/6图，cs.RO主类/cs.AI，arXiv nonexclusive-distrib 1.0，SAD CVPR 2026；Trutek AI/Togg）**：CARLA0.9.15 LB2.0 大规模端到端数据集+benchmark suite：**>2,850,000帧@10Hz**，按scenario trigger切分，**PDM/PDM-Lite rule-based expert**（论文两种叫法；针对Bench2Drive expert振荡）；**NuScenes传感器配置同位置：6 RGB+5 radars+1 LiDAR**，另有BEV RGB/depth/instance/semantic segmentation、天气0–100、ego/measurements、Parquet标签（PySpark可读）、PlanT管线文本、归一化IDF风格**rarity score**；2Hz下采样、4s→8 waypoints@2Hz；7对象计数 walker67,985/car7,939,572/police115,022/ambulance9,442/firetruck3,972/crossbike119,165/construction427,622；红绿灯样本Town12 238,780/Town13 187,987；Table2多场景数超Bench2Drive/PDM-Lite（ConstructionObstacle306 vs27/92、ConstructionObstacleTwoWays310 vs138/94、Accident353 vs28/88、DynamicObjectCrossing452 vs26/266）；结果（未复现）：unseen Town13 open-loop Table7（2Hz ADE/FDE/AHE/FHE）DiffusionDrive 4s2.69/5.58/0.27/0.21、2s1.14/2.14/0.21/0.21、1s0.51/0.78/0.12/0.12；Transfuser 4s2.29/4.97/0.23/0.27、2s0.91/1.74/0.23/0.27、1s0.40/0.59/0.22/0.22；PlanT 2s1.03/1.71/0.36/0.34；**closed-loop Table8（Town13随机36个LB2.0场景）** DiffusionDrive DS22.35/Route62.06/Penalty0.339、Transfuser17.18/65.67/0.283、PlanT52.95/81.67/0.658、PlanT*(rarity>0训练)**59.25/81.59/0.705**；planning训练8×A100（DiffusionDrive6 epochs lr7.5e-5 batch64 DS>70过滤；Transfuser3 epochs；PlanT50 epochs batch16 lr1e-4）；其他baseline camera-only/camera-LiDAR 3D detection（Tables3–4）、TopoBDA（Table5）、FCOS红绿灯AP59.5/AP50 88.2（Table6）；dataset/benchmark watchlist。
379. **TaCarla 审计/caveat**：可视化repo `atg93/TaCarla-Visualization` commit `d3e8c7b89761e22bd84204efe69fb39ee8b4c116`（2026-03-25，8 files，**无LICENSE文件，README明说**；requirements pin `carla==0.9.15`/`pyspark==4.0.1`/`streamlit==1.50.0`/`laspy==2.5.4`/`lazrs==0.8.0`/`opencv-contrib-python-headless==4.8.1.78`/`numpy==1.26.4`/`torch==2.1.0a0+b5021ba`等200+包；需CARLA Python egg；16帧滑窗渲染PNG+Streamlit；仅可视化无训练/规划/模型/权重代码）；HF `tugrul93/TaCarla`+`TaCarla_labels` API/README请求2026-12-16超时，数据许可/大小/布局未验证、2.85M帧未下载；**5 radars超S7官方评测≤4**；nuScenes相机非S7 fixed-rig6V1600×900；CARLA0.9.15非0.9.16；closed-loop baseline仅36随机Town13场景非B2D220/0.0.4；无S5 work-zone/LEAD语义；未实测。

380. **Out of Nowhere / OoN-Bench（arXiv 2612.14180v1，2026-12-09，36页含附录；正文3表+附录Tables A1–A7/S1–S37；cs.CV主类/cs.AI/cs.RO，arXiv nonexclusive-distrib 1.0，无venue；Nima Sedaghat/Volkswagen Group of America ICC；paper-only无代码）**：真实单目驾驶视频中无训练、几何接地的遮挡VRU植入+压力测试：场景协议→3D地面路径/逐帧2D box（相机内参+ego motion）；SAM2停放车遮挡mask+引擎盖；box内人形hint；SDEdit风格masked-blend包裹Wan2.1-T2V-14B（只改采样循环、无自身权重）；occluder latent pinning让儿童从车后出现；输出2D/3D GT、遮挡mask、reveal帧tr、TTC；编辑外像素PSNR-out∞；**OoN-Bench** Euro NCAP CPNCO启发：base1.15m儿童4.5m/s→small0.95m/Euro NCAP speed1.4m/s=5km/h/late reveal+0.5s/hard；49帧@10fps 832×480前视针孔去鱼眼；PhysicalAI AV/ZOD/内部集；**1164 scored clips seed0（343/645/176）**、**773 verified clips/507 verified windows@1.0s**（Qwen3-VL-8B judge+2人工复核，100 clips 99一致，200 hard κ0.71/rater0.70）；评测Alpamayo1.5 Nano10B、OpenEMMA(Qwen2-VL)、OneVL-NAVSIM(Qwen3-VL-4B不能答感知)、LightEMMA(Qwen2.5-VL-7B)、RT-DETR参考；结果（未复现）：Table1植入 ours hint-guided Pres0.58/mIoU0.31/Det-R0.63/PSNR-out∞/FVD1559[264]/2AFC Qwen/Claude20/5% vs ours s0.65 Pres0.51/0.25/0.56、ours+VACE-14B 0.40/0.22/0.37、paste-only0.26/0.20/0.47、Planner+VACE-14B0.17/0.08/0.17、DynVFX/DynaEdit复现0.02/0.00–0.01/0.01–0.03；occluder pinning hide leak45%→0%但hidden spans Pres/mIoU0.75→0.62/0.43→0.35；Table2 verified n507@1.0s Perceive/CtrlFP/React/NNS：**Alpamayo0.35[0.31,0.39]/0.02/0.82/4.15、OpenEMMA0.71[0.67,0.75]/0.04/0.90/4.52、OneVL n/a/0.85/4.28、LightEMMA0.39[0.35,0.43]/0.02/0.86/4.30、RT-DETR0.84[0.80,0.87]/0.03**；场景子集（Alpamayo/OpenEMMA/LightEMMA）Base n129 0.42/0.75/0.44、Late n98 0.31/0.65/0.27、EuroNCAP n84 0.30/0.74/0.48、Short n113 0.42/0.81/0.46、Hard n83 0.27/0.58/0.28；Table3归因：未感知 Alpamayo65%/OpenEMMA29%/LightEMMA61%；撞孩子路径child vs control Alpamayo18 vs17、OpenEMMA10 vs9、LightEMMA14 vs15、OneVL15 vs15；among perceived Alpamayo13%(24/179)/OpenEMMA9%(34/362)/LightEMMA11%(22/198)；仅Alpamayo刹车超噪声12% vs8%且多数太晚；3s计划中位缩短0.41m（all in-image0.73m p=7e-9）；safety stress-test watchlist。
381. **Out of Nowhere 审计/caveat**：paper-only无repo/code/project URL（GitHub检索0）；OoN-Bench protocol（场景规格/计划轨迹/遮挡mask/逐帧GT/指标），称未来public subset on cleared footage但无URL；无自身训练权重（off-the-shelf SAM2/Wan2.1-T2V-14B/VACE-14B/RT-DETR/Qwen/Alpamayo/OpenEMMA/OneVL/LightEMMA）；无数据/权重下载/运行；合成儿童不总照片真实（2AFC20/5%，真实-真实floor~50%）、渲染artifacts（排除后清晰可见集感知升12–17点）、2 seeds、open-loop、Perceive读VQA answer非内部感知、Qwen3-VL-8B judge与3个backbone同Qwen家族、多数内部场景只发protocol不发视频；平地面/单VRU/前视832×480/去鱼眼/无雨；非CARLA、无S7 fixed-rig6V+LiDAR/radar、无S5 work-zone/LEAD语义；未实测。
382. **When2Go（arXiv 2611.13494v1，2026-11-10，29页/14图/17表，cs.RO，CC BY-NC-SA 4.0，无venue；University of Georgia；paper-only无官方代码/权重）**：合作式端到端CARLA驾驶（CDA Class B意图共享）：每辆连接车广播LiDAR检测+预测运动instance tokens+plan+intended trajectory；接收方最多融合3 source/读3伙伴plan（70m）画进**route-time conflict map** M∈[0,1]^(4×T×S=60列0.5m)通道vehicles/pedestrians/cyclists/partner plans；planner在map上评**64候选速度剖面**（2s@0.2s）；单套**18.0M LiDAR-only**网络（pillar+BEV+3层deformable attention；3帧sweeps±48m，64线20Hz85m+status speed/nav/target/过去1s位置/10路线点；输出waypoints/speed由benchmark PID跟踪，禁用forced push）；冲突时**order gate**（0.27M反对称precedence network，right-of-way规则counterfactual pairs训练）从同一对消息解码无环顺序；训练用released V2Xverse Town01–04/06 **31,755 samples**（Town05 held out；InterDrive/MDrive也含训练城镇），特权专家模仿+时间重标注（2s内不可解释停车→distance-keeping≤6.5m/s/4m+1s gap；提前commit/yield；红绿灯/停牌→distance keeping）、p0.5 virtual partners、risk labels box test；~3h RTX PRO6000、~0.1s/vehicle forward；评测 V2Xverse（CARLA0.9.10.1，85 public Town05 runs 1 ego+RSU）、InterDrive（0.9.10.1，46 tests 2–8 controlled vehicles无/有交通）、MDrive（0.9.12，225 scenarios 1–8 vehicles 3 buckets）；repetition r seed2000+r，报告3–8 V2Xverse（510 runs）/3–5 InterDrive-traffic/MDrive；结果（未复现）：**V2Xverse DS70.00/SR0.42**（16复跑最佳59.1；撞他车6/100 vs cooperative复跑38–69；CoDriving published77.15来自67非公开路线）；**InterDrive无交通DS97.79/SR0.89**（CoLMIN published90.12/0.81、CoLMDriver published88.53/0.80）；**有交通DS90.70/SR0.75**（CoLMIN published78.93/0.67、CoLMDriver77.09/0.63）；**MDrive95.0%无碰撞/DS88.16**（Defer to Plan复跑85.13、CoDriving published82.67、TCP87.7%无碰撞、CoLMDriver family69.1–74.1）；变道bucket98.25/96.84 vs67.20/67.45；消融ΔDS（V2X/InterDrive无交通/有交通）无map tokens only−6.4/−4.6/−0.5、无partner plans−2.0/−6.0/−1.6、无forecasts−1.3/−3.3/−2.0、BEV occupancy替代map−5.9/−1.8/−1.3、无reliability−6.4/−2.2/+1.2、无risk envelope−1.0/−4.2/−1.4、专家原计划−6.4/−4.5/−2.5、只放开不可解释停车+0.5/−2.2/−3.0、只distance keeping−3.9/−2.3/+0.3、无commit/yield early−4.2/−3.0/−4.5、risk无box test−3.6/−10.9/−4.8、无virtual partners−0.7/−6.1/−1.4；order gate +4.1DS[+1.3,+7.7]/SR0.83→0.89；acyclic decoding+1.3；不完美信道（InterDrive无交通）200ms DS94.63(−3.2)/400ms91.35(−6.4)/800ms90.22(−7.6)/组合200ms+30%丢包+0.3m0.5°pose误差92.51(−5.3)；无消息−10.7；cooperative V2X watchlist。
383. **When2Go 审计/caveat**：paper-only无官方repo/code/weights/project URL（GitHub检索0官方仓库）；baseline checkpoints外部未下载；**CC BY-NC-SA 4.0（非商业+share-alike）**；planner沿给定路线自身不变道；无红绿灯/停牌输入；LiDAR-only无相机/radar；labels/order gate依赖特权模拟器状态/规则；order gate只在2固定plan间选择；有交通24/138 runs成对stall；全部simulation；CARLA0.9.10.1/0.9.12非0.9.16/B2D0.0.4；无S7 fixed-rig6V+LiDAR/radar、无S5 work-zone/LEAD语义；baseline复跑/适配混杂（CoLMIN InterDrive published非复跑）；未实测。

384. **NegWAM（arXiv 2611.08111v2，v2 2026-12-12/v1 2026-11-05，15页/11图/8表，cs.RO/cs.CV，CC BY 4.0，无venue；东南大学/深圳零一研究院/广西大学/澳门大学/北航；公开repo Apache-2.0）**：统一WAM的负样本安全后训练：Wan2.2-TI2V-5B视频骨干在navtrain（103K samples）Stage1 flow-matching预训练100K steps（4×H100 22h/88GPU-h）→Stage2 safety post-training10K steps（4×H100 2h/8GPU-h；lr1e-6/5K×0.5；AdamW β0.9/0.95 wd0.1；per-GPU batch1/global4）：离线挖掘近专家失败轨迹（cached offline EPDMS evaluator zero-EPDMS失败，仅训练挖掘无test-time scorer）作 (1) **repulsive anchors**（动作轨迹空间 hinge/repulsion，λrep100/α0.9）(2) **scene-conditioned rider tokens**（专家+负轨迹rider tokens经共享attention进compatibility head，λcompat0.1/τ0.1/hidden256）；总损失flow-matching latent+action+repulsion+compatibility；**推理移除rider分支/compat head无额外模块**；I/O单前视相机256×448+4历史ego poses→4s未来轨迹=8 waypoints@0.5s（2Hz）；action_dim30/future_action_steps8/history4/future_image_indices[1,3,5,7]/used_action_channel_ids[0,1,2]；模型6241.81MB/峰值显存14029.08MB；延迟877.86ms/1.14FPS vs DriveWAM871.35ms/1.15FPS（+6.51ms/0.75%）；结果（未复现）：**NAVSIM v2 navhard修正官方v2.2** NegWAM **EPDMS36.3** 为scorer-free WAM最高（vs pretrained DriveWAM33.8=+2.5/+7.4%相对，摘要印7.3%；vs BeyondDrive35.1=+1.2/+3.4%；vs EponaV236.1=+0.2/+0.6%；VLA-based SpanVLA40.1更高但类别不同；privileged PDM-Closed56.6）；**navtest修正** **EPDMS90.3**（NC98.2/DAC98.4，SV；vs DriveWAM89.2/BeyondDrive89.7/Latent-WAM89.3/DriveFuture89.9/Discrete-WAM90.4/Human94.4）；**HUGSIM zero-shot**（无benchmark fine-tune）**RC45.1/HD-Score30.6** vs DriveWAM43.6/27.2（RC+3.4%/HD+12.5%相对）；分难度RC E/M/H/X90.3/32.8/31.2/26.1、HD81.7/15.8/14.2/10.8，收益集中Easy其余三档更低；总RC/HD表内最高（UniAD41.6/30.0/VAD28.6/13.2）；消融navhard pretrained33.8→standard post-training control34.3→+repulsive anchors35.2→+rider only34.8→both **36.3**；超参lr5e-7 35.8/2e-6 31.1、λrep50 35.0/150 34.1、λcompat0.05 34.9/0.2 35.3；**重要评估修正**：README 2026-11-23 与论文v2将先前报告 **navhard40.4→36.3、navtest93.3→90.3**，因metric cache生成时 **NumPy版本差异**（修正缓存NumPy1.26.4，原navtest cache1.23.4；ViRA issue#5/NAVSIM issue#136；原归档commit600a6697...、修正结果commit0492441c...）；README称修正结果exact NAVSIM revision/评估依赖版本pending；v1（2026-11-05）40.4/93.3→v2（2026-12-12）36.3/90.3；safety post-training watchlist。
385. **NegWAM 代码级审计/CPU检查/caveat**：repo `Zizizi-hao/NegWAM` commit `7ef835ed078588a95326530b438a62522b695fb6`（2026-11-23，205 files，root Apache-2.0）；snapshot完整代码（205 files，135 Python AST解析通过）+environment/config/agent/eval脚本静态断言通过；`NegwamAgent(AbstractAgent)` trajectory_sampling time_horizon4/interval_length0.5、`get_sensor_config()`返回`SensorConfig.build_no_sensors()`（预缓存features）；`NegwamConfig` height256/width448/future_action_steps8/history4/enable_compat_headFalse、checkpoint/预训练路径`xxx/...`；environment pin Python3.10/torch2.9.0+cu129/torchvision0.24.0+cu129/torchaudio2.11.0+cu129/nuplan-devkit2.0.0/pytorch-lightning2.6.5/ray2.55.1/transformers4.55.2/diffusers0.36.0/numpy2.2.6；README需CUDA12.9+单独flash-attn2.8.3--no-build-isolation，modules/model.py直接import flash_attn_interface/flash_attn；eval脚本navhard/navtest torchrun3 nodes×8 GPUs（24 ranks）+`xxx/`占位路径/checkpoint；README roadmap标inference/eval/data prep/pretrained checkpoints [x]、training code/HUGSIM closed-loop [ ]未发布，但repo实际含negwam_loss.py/run_training_negwam*.py/default_training_negwam.yaml/run_negative_traj_create.py（完整性未验证、无GPU运行）；negwam agent无CARLA import；HF权重/修正结果、Wan2.2-TI2V-5B、NAVSIM/OpenScene/nuPlan数据未下载；无torch/GPU/NAVSIM/HUGSIM运行；单前视256×448+ego poses NAVSIM/HUGSIM模型非CARLA/fixed-rig6V+LiDAR/radar；需4×H100/CUDA12.9/flash-attn2.8.3、模型6.24GB/峰值14.03GB，本机8GB不可跑；eval占位+3×8GPU；v1→v2分数修正；无S5 work-zone；未实测。
386. **DriveMCP（arXiv 2609.17247，提交历史v1 2026-09-15/v2 2026-12-13，PDF12页/5图/4表，cs.RO，arXiv nonexclusive-distrib 1.0，Submitted IEEE T-ITS无venue；Simon Fraser University；paper-only无官方代码/权重）**：**human-in-the-loop agentic AI ADAS supervisor**（只建议不驾驶）：typed MCP服务 **Rules**（BM25+hashed char n-gram RAG辖区法规，版本化rulepacks DEU-v1-CTX/GBR-v1-CTX含wet/night/time-window/trailer条件、多语言标志/车牌/边界）、**Weather**、**Peykan**（CAN/OBD遥测/拖车/诊断）、**OSM电子地平线**（开启未来上下文目标，无需持续LLM）；状态(world, goals, partial plans, evidence, memory, budget)；有界 **state-dependent deterministic evidence planner** 按未解决条件/相关性/矛盾/新鲜度/deadline/latency选证据请求，更新候选解释/部分计划，证据不足abstain；可选慢LLM proposer在关键路径外未用于被评估决策；≤6 tool calls/≤3 replans/4s deadline/0.5s critical-path latency；超时Rules0.35/Weather0.20/CAN0.20s；证据过期perception0.5s/Rules+Weather600s/CAN10s/query-cache30s；normal advisory interval6s；outcome monitor3s/3km/h/5 retries；**刹车请求绕过agentic loop经独立deterministic gate+bounded executor**；停车距离近似dmin=v*t_r+v²/(2 μlow g)+d0（t_r0.7s/d0=2m/Weather前默认μ0.7；flag名`rss_viol`明确非完整RSS/proper-response；无ISO26262/ISO21448认证声明）；**CARLA0.9.16**同步physics0.05s/决策0.2s；Town10HD_Opt urban/Town04 motorway/rural；通用图像960×540 FOV90°、前向标志相机1280×720 FOV60°；自训YOLOv8s mAP50 0.84/precision0.90/recall0.69；post分组/box宽估距/1s多数投票/检测延迟按模拟时间、不读场景sign list；官方sign artwork按OSM插入CARLA图像并加透视/深度相机遮挡/夜间/雨雾/模糊；运动学lead actor；概率模拟司机（注意0.8/0.7/0.85、1s后遵从0.85、desired-speed bias+4–14%、cut-in响应无辅助1.4–2.4s/警告后0.8s、最大制动6m/s²）；违规=超速>5%+2km/h持续>2s一次或停车失败；场景URB-RAIN/CROSS-BORDER/DYNAMIC-VSL/REG-CONTEXT各10 runs；PROACTIVE/PRO-ROBUST 4 families×10 seeds=40 runs/config；107 held-out tasks来自13设计family（纵向任务harness非CARLA）；结果（未复现）：**107 held-out Table III** DriveMCP **93/107=86.9%[79.2,92.0]** vs fixed routing **51/107=47.7%[38.4,57.0]** vs sequenced rule planner **68/107=63.6%[54.1,72.1]**；消融no plan revision83/77.6%、no task memory70/65.4%、no task feedback85/79.4%；全部5注册TASK比较经full-family Holm显著；**CARLA REG-CONTEXT** applicable-limit correctness **89.1% vs Classic ADAS+65.8%**（+23.3pp[12.5,34.1]，Holm p0.004）；违规**1.49 vs2.84 per10km**（差−1.35[−2.52,−0.17]，Holm p0.023）；去context packs50.1%、恢复+39.0pp[30.2,47.9]；fixed routing89.9%/1.19 per10km无显著agent优势；unenhanced Classic ADAS22.3%；**PROACTIVE Table IV** 提前≥10s正确提醒**84.4%**（rule timer）vs**5.6% reactive** vs**6.3% Classic ADAS+**；lead**24.9s** vs5.8/6.1s；post-drop overspeed**0.43km/h** vs0.62/0.93；advice/km**3.24** vs2.62/2.74；amended deterministic-timer对比+78.8pp early share、post-drop−0.19km/h[−0.32,−0.06]（非原预注册primary）；**PRO-ROBUST** clean/missing/outdated提前建议84.2%/73.1%/77.6% vs reactive5.6%；missing保留+67.5pp[58.4,76.6]；outdated post-drop差−0.10km/h[−0.20,−0.01]；clean horizon无post-hoc envelope时仍**22.8% rising-limit机会提前升高目标**；静态OSM无法恢复live gantry值；次要：planning contrast agent−fixed routing违规−0.48/10km[−0.87,−0.09]但CRN−0.39[−0.80,+0.03]含0、不能声称总体驾驶风险降低；VLM+RAG+Act(Qwen3-VL-4B-Instruct)仅authority-matched；独立VLM sign reader替代在117个≥20px渲染sign encounters正确54.7%/误读7.7%/漏读37.6%、15-pair违规0.39→2.14/10km；71-query retrieval Recall@4 100%/applicable-limit accuracy96.9%但仅41.2% unanswerable拒答、15.5%查询自信错误；27 implementation checks；MCP-vs-RPC transport replay输出相似；regulatory/proactive ADAS watchlist。
387. **DriveMCP 审计/caveat**：**paper-only无官方repo/代码/权重/项目URL**（GitHub检索0；论文仅引用外部Peykan telemetry MCP repo `github.com/farzadnadiri/Peykan` HEAD b370cef...，非DriveMCP实现）；project-trained YOLOv8s/rulepacks/OSM route layers未发布；无CARLA/MCP/GPU运行；**注意arXiv abs页（含v2 URL）仍显示旧/单数标题"System"与旧版DriveLM/VLM/RSS摘要，与PDF v2监管感知107任务/CARLA0.9.16内容不一致**；结论限模拟司机/渲染标志/测试路线上下文；13开发者定义family/10复用seed blocks/同渲染器YOLOv8s/emulator fault/amended/post-hoc proactive comparison/无on-road或functional-safety认证；单/双前视相机960×540 FOV90+1280×720 FOV60 sign camera、无LiDAR/radar、非S7 fixed-rig6V 1600×900；CARLA0.9.16是S7版本但是ADAS supervisor非planner/6V模型；无S5 work-zone/LEAD语义；未实测。

388. **YoJo（arXiv 2612.13112v1，2026-12-08，28页/9图/16表，cs.AI主类/cs.RO，arXiv nonexclusive-distrib 1.0，无venue；Univ Lisbon/Khalifa Univ；公开repo code MIT/maps ODbL）**：低成本**道路地图属性（主要限速）视频验证/修正工具**（非驾驶模型/规划器/CARLA）：每帧一次 **Jev typed decision model**调用回答固定**46问题**（31 generic+15 Yas Island location-specific，5 box）返回每选项概率、无训练、换城市改问题表、ledger按request hash记录；本地YOLOv8n gate/count；限速牌crop本地RapidOCR（8% margin/3× upscale）第二读者；置信级联τ0.9（p≥0.9接受typed，否则OCR可读用OCR，否则unknown），仍对每crop OCR防高置信140误读。视频+手机GPS（1Hz按停顿对齐±1s）→20m同向OSM way；p≥0.6牌读数carry-forward至下一标志；typed>0.9+OCR同值+车速一致才提议修正/填补，**人工看帧确认**后编辑OSM。数据：6条阿布扎比drive（A/B公开YouTube无GPS；C–F自驾GoPro HERO12+GPS：C日间Yas Island8.7km1,252帧@2fps；D日间36.8km2,939帧@2fps；E夜间16.7km2,090帧@2fps；F夜间同D37.0km2,856帧@2fps）；OSM7区~1,190km/4,770ways，maxspeed覆盖48%长度/lanes41%（14,813边38%/27%）。结果（论文，未复现）：C–F54手工标注限速牌事件/45可读标志（Table6，扩展10–140km/h）typed **33/33 >0.6正确**（≥0.9 14/14、0.6–0.9 19/19、<0.6 1/12），OCR正确27/45，级联τ0.9 30给值/29正确、τ0.6 36/35正确；6无限速牌crop无≥0.9、2个到0.6（距离牌读100）；首作者非盲/小样本。OCR≥0.9一致Table5：B30/30、C11/11、D8/9（单帧80读60@0.91下帧纠正）、E3/3、F1/1；扩展选项可读crop一致47%→85%无变差；B640px两个140误读100，D768px七个140全对（0.49–0.80转OCR）。OSM对比Table9：32条有可读标志tagged way仅9一致，**确认13处真实错误**（C6/D2/E5，人工确认；C60-tagged次街实标80五条、停车场入口40→30；D两处60/40→80；E40街→60；F复验D两处；C另补6条未标注way；2条C已survey edit）。**Planner实验Table10（Yas Island）**：修正影响**18/946**边（5,290m、6/13修正way），fallback−25%~+37%（中位−5%）；最短路径**4/300随机（1.3%）**、**10/150经修正边（6.7%）**变化；changed routes fallback快1–3%；fallback中位=服务静态时长0.44，scale1.96误差57%→29%；14/18边修正使fallback更远离服务时间，10/14 changed routes按服务时间更慢；Google Routes API数据未再分发。**本地CPU planner复现**（无baseline/API，seed3）：946边/18受影响（5290m，6/13）/4（1.3%）/10（6.7%）与Table10受影响边/路径数一致。成本/夜间：0.36s/帧46问；Jev API 0.00014USD/帧（640px/3,325 tokens）；C/D/E 0.33/0.45/0.32USD；全研究25,019请求/85.3M tokens=2.82USD；本地Qwen2.5-VL7B读40/45可读牌多但无置信、51事件给49值40正确82%、median18s/帧；D vs F夜可读限速牌70→23/km（1.9→0.6/km）、限速事件30→5、7个140km/h夜间全未读、场景答案/置信保持。single city/small non-blind labels/night loss/planner收益有限/无CARLA/fixed-rig6V/S5；未实测。
389. **YoJo 代码级审计/CPU复现/caveat**：repo **`docilio/yojo`** commit **`76991fa80a99ae565b0c94197ffa8d792a42ff7f`**（2026-12-07T19:41:59+04:00，87 files；code **MIT** © 2026 docilio；`maps/` **ODbL**；paper arXiv nonexclusive-distrib 1.0）；clone全repo 87 files/20MB含.git（preview JPG6MB/maps2.5MB/paperfigs1.6MB/src248KB/questions92KB/planner12KB）；snapshot 48 selected files（3.1MB；src 22 Python+2 shell+prompt txt、questions 10 JSON、planner script+corrections.csv、maps 5（drive_c/drive_d_f/drive_e OSM gz、map_1_yas_island.graphml.gz、graph_naive_map1.csv 946行）、paper TeX/bib/bbl、README/LICENSE/drives README；跳过二进制JPG），22 Python AST解析通过；`planner/corrections.csv` 13行（C6/D2/E5）；`paper/jev_video_v45.tex` 9 figure/16 table；`cpu_check_output.txt`存planner输出；`test_yojo_contract.py`（每次临时目录gunzip graphml+重跑planner约1s，networkx3.6.1/pandas3.0.3/numpy2.4.6）通过。**own drives C–F视频/GPX/track/answers/OCR/hand labels/ledger不在git**（README称另行发布、链接待补），无视频/GPX图片入库（drives仅README）；Jev API（pinned jev-1.14.0、TYPESAFE_API_KEY、--mock离线）未调用、无离线权重；依赖Jev API/OCR/YOLOv8n/osmnx/networkx等；**非驾驶模型/规划器/CARLA/fixed-rig6V/S5**；局限：单城市、小样本非盲标注、阈值取自同批素材、选项表出错后扩展（20/25/30原映射40@0.99）、车速一致仅合理性、夜间丢140牌、车道低置信未编辑、planner修正影响路径少且fallback不建模路口/信号；**S7/S5地图限速/属性置信审计+人工确认OSM修正工具watchlist**（不改S7顺序/SafeDriveVLA fallback/S5教师路线）；未实测。
390. **Standards-Guided Agentic AI Work-Zone Inspection（arXiv 2612.20481v1，2026-12-13，16页/4图/7表，cs.RO主类/cs.AI/cs.CV/eess.SY，CC BY 4.0，无venue；UW-Madison/Texas A&M；paper-only无代码/KG/数据）**：**面向真实道路施工区合规巡检的standards-guided agentic AI框架**（非驾驶规划器/CARLA）：四阶段：①layout selection按观测道路/方向/封道/导改/渠化从MUTCD TA目录选layout（TA+cross-refs）；②standards retrieval & requirement extraction用保留MUTCD 11th Edition layouts/tables/notes/cross-references的**知识图谱**（TA-core+scene-condition两层）候选C=CTA∪Cscene∪Cgap，可选**BM25**或**E5-large-v2 dense** gap retrieval（5配置KG+BM25/KG+Dense/KG only/BM25 only/Dense only），把候选转为原子requirements（activation established/false/unknown、独立可违反/去重、适用条件、阈值、强制vs指导性、证据输入、source locator/span；记录不适用/未决）；③evidence acquisition & assessment逐条判定证据available/partially available/not attempted，规划并执行视觉/LiDAR几何/测量工具，记录证据+provenance（frame/object ID/bbox/inputs/validity）后才判satisfied/deficient/not assessed/inapplicable；④report synthesis逐条表（条件/规范类别/MUTCD source/判定/issue/evidence refs）+证据详情+同缺陷分组+未评估/缺失证据单列。标准：**MUTCD 11th Edition + Wisconsin Work Zone Field Manual**；六巡检域（lane-closure layout/advance-warning signs/channelization/transition&taper geometry/conditional active devices/conditional termination area）。数据：两辆仪器化Lincoln（相机+多线LiDAR+GNSS/IMU+车载计算；视觉仅需单前视相机+LiDAR几何）；3个真实施工区：WZ01 Fitchburg 2lanes/2ways左车道封闭TA-30 AADT19,700（合流渐变段+箭头板）；WZ02 Madison 6lanes/2ways右车道封闭TA-22 AADT23,900（提前警告牌+合流牌+箭头板）；WZ03 Madison 2lanes/2ways对向车道封闭TA-19 AADT3,700（渠化簇）。评测：5模型（GPT-5.6 Luna、GPT-5.6 Sol、GPT-4.1、GPT-6 Astra、Qwen3-VL-32B Thinking 4-bit）×5配置×3场景=**75**；固定参考集15/14/16=**45**条（六域，人工按MUTCD核对）；report评估用GPT-5.6 Luna， judgments人工复核；WZ01两个锥桶状况发现为人工供给证据。结果（论文，未实测）：Table3 pooled（分母225=45×5）KG+BM25/KG+Dense/KG only候选recall均**86.7%**（39/45）vs BM25 only **15.6%**（+71.1pp）/Dense only **26.7%**（+60.0pp）；final reference coverage **KG+Dense 66.2%**（311注册/149匹配）>KG only 60.9%（236/137）>KG+BM25 60.4%（280/136）>>Dense 16.4%（57/37）>BM25 9.3%（50/21）。Table4分区KG+Dense：WZ01 **81.3%**（KG only77.3/KG+BM2578.7/BM2510.7/Dense18.7）、WZ02 **70.0%**（61.4/64.3/12.9/20.0）、WZ03 **48.8%**（45.0/40.0/5.0/11.3）；KG+BM25与KG+Dense在全部15模型-场景对比胜对应standalone。Table5按模型KG+Dense overall：GPT-6 Astra **82.2%**（100.0/78.6/68.8最高）、GPT-5.6 Sol 75.6%、GPT-5.6 Luna 68.9%、Qwen 53.3%、GPT-4.1 51.1%；Table6敏感性KG+Dense−KG+BM25：pooled+5.8pp/equal+5.7pp/leave-model-out+2.2~+7.8/leave-zone-out+4.1~+7.3/GPT-4.1+Sol+Astra子集+1.5pp。Table7评估覆盖：WZ01 19项（16 satisfied/2 deficient/1 not assessed/0 inapp）**94.7%**、WZ02 13项（9/2/0/2）**100.0%**、WZ03 11项（9/0/2/0）**81.8%**，平均**92.2%**（coverage=适用项被判satisfied/deficient比例）。案例：WZ01两锥桶反光带磨损/剥落（§6K.01¶14–15）2 deficient、渠化间距30相邻对、提前警告牌间距270.8/249.8/219.4ft vs100ft、渐变段158.7ft vs最小140.9ft（9.39ft lane/30mph）、§6H.02¶1 not assessed；WZ02标志顺序ROAD WORK AHEAD/RIGHT LANE CLOSED AHEAD/merge按TA-22、牌间距284.3/258.3ft vs100ft、渠化最大间隙12.57m<15.24m（17 pairs）、164次观测/25可靠多帧对象、渐变段41.02m vs44.56m短3.54m/7.95%两项taper deficient、2条件条款inapplicable；WZ03对向封闭/本向开放沿渠化边界→TA-19 satisfied、渠化40ft切线阈值（20mph输入）、2项not assessed（Table6B-1牌间距缺稳定连续独立牌位置；§6K.06¶1桶特征缺尺寸/材质/标记证据）。
391. **Work-Zone Inspection 审计/caveat**：**paper-only无公开repo/代码/KG/参考清单/权重/项目URL**（arXiv abs/PDF未见；GitHub标题检索0匹配2026-12-16；无数据发布声明；两辆Lincoln/三个Wisconsin施工区影像+LiDAR+GNSS/IMU未发布）；无repo/LICENSE/commit可审、无GPU/CARLA/LLM API/数据/权重运行；依赖MUTCD11th/Wisconsin manual文本、OpenAI模型配置（GPT-5.6 Luna/Sol/GPT-4.1/GPT-6 Astra）与Qwen3-VL-32B Thinking 4-bit；局限：非planner/6V模型/教师，真实世界巡检非CARLA；仅3个Wisconsin施工区/45条人工核对参考项/5模型5配置；报告仅GPT-5.6 Luna+人工复核无inter-rater/准确率统计；WZ01锥桶状况人工供给证据；未评估项仍缺证据；采集平台两辆Lincoln（相机+多线LiDAR+GNSS/IMU）非S7 fixed-rig6V1600×900+radar/LiDAR或CARLA0.9.16；无S5 LEAD/ConstructionObstacle/InvadingTurn路线语义/教师数据；**S5/S7施工区标准/TA/渐变段/标志与渠化间距/证据可追溯巡检watchlist**（不改S7顺序/SafeDriveVLA fallback/S5 LEAD/CaRL教师路线）；未实测。

392. **VOLA（arXiv 2608.11777v2，v2 2026-12-14/v1 2026-08-12，16页/8图/7表，cs.CV，WACV 2027 accepted，arXiv nonexclusive-distrib 1.0；TUM；公开repo无LICENSE）**：开放世界驾驶感知改为**稠密有序属性预测**：每像素预测 **7级drivability**（当前车道6/可达5/不可达同向4/红灯rule_block3/路外2/对向1/障碍/墙/车/行人/不可行驶0）与 **5级vulnerability**（背景0/障碍1/墙2/车辆3/行人等生物4）。输入单图+短prompt，读 **Qwen3.5-4B 第19/32层**（≈0.6深度，16×16 patch/2×2 merge≈1/32网格）image-token隐状态，无自回归文本/无SAM；边界感知解码器：decoder width256、3段dense upsample 1/32→1/4融合零初始化**MobileViT-XXS** RGB特征（RGB skip64、fine128），再2段**PointRend** 1/4→1/1（2^12=4096点/段，oversample3/importance0.75），每属性1×1 head；sigmoid focal γ2.0/α0.25、LoRA lr1e-4/decoder lr5e-4、3% warmup cosine min0.1×、wd0.01、dropout0.1、epochs12/batch4/seed42、max_image_pixels921600、scale_jitter_max2.0、head_type nominal。**CARLA0.9.15数据采集**：Python3.7 egg（`start_collection.sh`）同步模式autopilot/Traffic Manager，100车+100行人、变化天气；单前视相机x=2.5m,z=1.5m,pitch−10°、**FOV90° 1280×720**（RGB+depth+semantic+instance）；每2s模拟时间存帧、ego位移<0.1m跳过、每town最多1200帧；Town01/02/03/04/05/Town10HD；标签=车道连通性/红灯rule_block+语义相机11类→driv/vul rank mask（`c_attribute_masks.py` driv[6,5,4,1,3,2,0,0,0,0,0]/vul[0,0,0,0,0,0,1,2,3,4,0]）+网页人工车道修正；Town级划分 **train Town02-05 3,752帧/val Town01 736/test Town10HD 200**；外部评测 Cityscapes（driv折叠3组/vul5）+StreetHazards/SMIYC AnomalyTrack。结果（论文，未实测）：CARLA val mIoU driv/vul **80.87/87.15**、CARLA test **79.74/83.57**、Cityscapes **84.38/80.39**；语义新颖 anomaly vulnerability-rank recall均值 StreetHazards **67.24**（rank1 78.94/rank2 79.22/rank3 55.88/rank4 54.91；best vision-only UperNet58.73/SegFormer40.56/DeepLabV3+55.37/Mask2Former51.89）、SMIYC **69.35**（rank1 38.25/rank3 92.27/rank4 77.52；best vision-only SegFormer57.05/UperNet51.29/DeepLabV3+48.80/Mask2Former43.63）；摘要 69.4% vs 57.1% best vision-only/53.9% best prompted VLM（LISA SMIYC53.90）；SH rank4 54.91 vs max48.10、SMIYC rank4 77.52 vs max69.58。Table3 零样本 prompted VLM：CARLA test mIoU VOLA79.74/83.57 vs LISA30.79/55.72、GSVA26.46/40.14、OVSeg10.41/26.75、PSALM9.95/32.32、F-LMM6.58/36.33、CorrCLIP3.77/48.23；SH anomaly recall VOLA99.11/67.24 vs LISA91.57/44.41等；SMIYC98.63/69.35 vs LISA69.43/53.90等。Table4 loss CARLA val mIoU/rankMAE：CORAL64.77/81.49、CORN78.53/83.95、sigmoid focal80.87/87.15；层扫描最佳19层，vulnerability稳定/drivability依赖深度；PointRend优于bilinear（+0.30@2^13至+1.71@2^12）选2^12=4096；论文明确尚未把预测用于规划/动作、单帧两属性；未实测。
393. **VOLA 代码级审计/CPU检查/caveat**：公开repo **`TUM-AVS/VOLA`** commit **`936fec0b73e00689683f07edf6d022197acbbbb0`**（2026-12-14T15:48:39Z "link checkpoints"；49 files/656KB；**无LICENSE文件**，GitHub API license null，LICENSE*404）；snapshot全代码49 files（train.py、roadseg/24、carla_collection/20含web app、README、requirements、.gitignore），34 Python AST解析通过；`train.py` 无torch可import，`_parse_args([])`默认匹配论文Table5（Qwen/Qwen3.5-4B、epochs12、batch4、lr1e-4/decoder-lr5e-4、decoder-channels256、rgb-skip64、points-per-step4096、fine-encoder mobilevit、head-type nominal、focal-gamma2.0、focal-alpha0.25、llm-tap-ratio0.6、seed42、max-image-pixels921600、decoder-upsample8）；**但`roadseg/config.py` dataclass默认不同**（unsloth/Qwen3-VL-8B-Thinking、epochs10、batch1、head_type corn、decoder_channels128、points_per_step2048、fine_encoder cnn），直接`TrainingConfig()`/checkpoint fallback无model_name会偏离论文运行；合成11类mask运行released `c_attribute_masks.py`验证映射与class≥11拒绝；`projection.build_intrinsic_matrix(1280,720,90)`→fx=fy=640,cx=640,cy=360；`cpu_check_output.txt`存输出；`test_vola_contract.py`重跑（`sys.dont_write_bytecode`无pycache）；HF checkpoints `TUM-AVS/VOLA`（00_main_model/01_ablation_tap_layer/02_ablation_pointrend/03_ablation_loss）未下载，CARLA0.9.15/StreetHazards/SMIYC/Cityscapes数据未下载；无torch/unsloth/CARLA/GPU；**非planner/动作模型/CARLA0.9.16闭环agent、单前视1280×720FOV90非S7 fixed-rig6V+radar/LiDAR、无S5 work-zone/LEAD**；无LICENSE不可复用/再分发；训练需Qwen3.5-4B+unsloth2026.3.4/transformers5.2.0/peft/bitsandbytes/accelerate+GPU；**S7/S5开放世界感知/风险属性(drivability/vulnerability) OOD安全监控watchlist**（不改S7顺序/SafeDriveVLA fallback/S5教师路线）；未实测。
394. **PRE-ACT+（arXiv 2612.22654v1，2026-12-14，21页/6图/14表，cs.CV，arXiv nonexclusive-distrib 1.0，无venue；KUIS/Koç Univ/Valeo.ai；公开repo无LICENSE）**：真实dashcam视频事故预判/连续碰撞风险回归（非CARLA/规划器/控制）：5帧0.5s clip（224×224）→视频基础模型（默认**VideoMAE-L**，306M总/54M可训，冻结大部分，微调最后4 blocks+两层GELU MLP progress head）→平均池化→连续风险分数[0,1]；默认仅连续progress目标（无二分类/偏好排序辅助头；代码保留BCE/preference消融分支），smooth-L1监督；Eq1目标：`H=2s`（10FPS 20帧）、`th=tacc-H`、`τ=(t-th)/H`，`t<th`时r=0，`th≤t≤tacc`时`r=(1-exp(-ατ))/(1-exp(-α))`，`α=5`；released `engine/risk_targets.py::exp_above_linear`一致（ttc20→0、ttc10→0.924142、ttc0→1，单调）。论文：306M/54M可训、最后4 VideoMAE blocks+head、**10 epochs/batch128 on4×A100**、lr2e-5 encoder/2e-4 head、5帧clip padding；README示例：4 GPU torchrun、batch32/GPU、**epochs30**、exp_above/alpha5/λbce0/λprog10/λpref0、snippet5/train-stride5/224px/seed42/sliding_window/risk_score；`train_autoencoder_anticipation_ddp.py` argparse默认却为`custom_risk_mode=mild`、`progress_alpha=1.0`、λbce1/λprog1/λpref0.2，需显式传参。数据：MM-AU CAP（8,959 train/800 test）、DADA（1,771/198），Nexar（事故前0.5/1.0/1.5s截断、无onset），DAD（1,284/466，5s clip@20FPS）；repo仅含5个annotation JSON（dad_anno466、dad_anno_real466、mm_au_cap_anno9768、mm_au_dada_anno1962、nexar_anno1344），视频未下载。结果（论文，未实测）：MM-AU CAP Table3 TOP AUC0.1 **0.899/0.803/0.500/0.198**、**mAUC0.1 0.501**、**mTTA0.1 1.164**（vs PRE-ACT0.481/1.125、RiskProp0.483/1.207、TOP0.429/0.864、CAP0.036/0.637、GSC0.305/0.817、DSTA0.286/0.804）；RiskProp协议0.912/0.842/0.613/0.295、0.584/1.254；较PRE-ACT +2.0点。DADA TOP 0.902/0.786/0.444/0.224、**0.485/1.125**（vs PRE-ACT0.440/1.069、TOP0.332/0.885、CAP0.056/0.496、RiskProp†0.279/0.712）；RiskProp协议0.921/0.827/0.506/0.260、0.531/1.152；较PRE-ACT +4.5点、mTTA+56ms。Nexar Table4 **mAP0.918/mAUC0.908/mAUC0.1 0.620/mTTA1.325**（vs PRE-ACT0.895/0.895/0.510/1.285、RiskProp0.870/0.869/0.472/0.958、CRASH0.846/0.832/0.393/0.857、CAP0.793/0.817/0.315/0.801；README s0.656 vs PRE-ACT0.665；+2.3mAP/+11.0mAUC0.1）。DAD Table5 **mAP0.773/mTTA4.10/mAUC0.819/mAUC0.1 0.481**（vs PRE-ACT0.741/4.12/0.812/0.423、TAP0.727/3.98、MASTTA0.702/3.96、CCAF-Net0.718/4.15、AdaLEA0.532/3.43；README mTTA0.1 1.809）。Table14序列级：CAP PRE-ACT+ spre0.285/σpre0.130/spost0.753/**s0.734**/**TOA0.907**（vs PRE-ACT0.313/0.131/0.775/0.731/0.898、BCE0.348/0.137/0.782/0.717/0.885、RiskProp0.493/0.128/0.792/0.649/0.816、常量0/1 s0.5/TOA1.0）；DADA PRE-ACT+0.204/0.114/0.698/**0.747**/**0.875**（vs PRE-ACT0.302/0.153/0.770/0.734/0.888、BCE0.212/0.102/0.635/0.711/0.880、RiskProp0.566/0.146/0.835/0.635/0.863）；TOA常量平凡1.0须与separation联合解读。Table13 CAP：VideoMAE-L306M14.44FPS 0.501/1.164；B90M47.5FPS0.462/1.153；S22M94.8FPS0.401/1.099；X3D-M6.1M108.8FPS0.311/0.903；RiskProp32M0.483/1.207；匹配RiskProp协议VideoMAE-S0.496 vs RiskProp0.483；零样本CAP→DADA mAUC0.500/mTTA1.140/s0.770；CAP→Nexar0.453/1.156/0.647。真实dashcam非CARLA/planner/控制；未实测。
395. **PRE-ACT+ 代码级审计/CPU检查/caveat（指标实现缺口）**：公开repo **`giddyyupp/PRE-ACT-plus`** commit **`ebc225666b6790f3a6aac91f7be8f37c37b0d68a`**（2026-12-15T10:45:13-08:00 "Add Hugging Face Space badge to README"；45 files/3.6MB；**无LICENSE文件**，GitHub API license null，LICENSE*404）；snapshot全代码45 files（annotations5 JSON、dataloaders、engine/risk_targets+collate+optim、evaluation、losses/preact、models、visualization、slurm_scripts、train/test DDP、prepare_data、README、requirements、docs/teaser.png），31 Python AST解析通过；5 annotation JSON可解析（dad_anno466/dad_anno_real466/mm_au_cap_anno9768/mm_au_dada_anno1962/nexar_anno1344）；CPU检查：AST提取`exp_above_linear`（纯数学避免torch）验证α5 ttc20→0/ttc10→**0.924142**/ttc0→1与Eq1一致且单调；import `evaluation.metrics`（numpy/sklearn可行）测试`auc_lambda`（完美1.0/中间0.5）、`compute_far_for_threshold`0.0、`compute_mtta_top_style` mTTA@0.10=0.2、`compute_interval_metrics`旧separation_score=1.5333；`test_preact_plus_contract.py`重跑（`sys.dont_write_bytecode`无pycache）。**关键缺口**：公开repo Python搜索无`TOA`/`temporal_order`/`sigma_pre`/`spre`/`spost`实现；`evaluation/metrics.py` `separation_score = float((1.0 - np.mean(pre_vals)) + np.mean(post_vals))` 为旧式区间AUC和（未除2、非平均风险spost、可超过1），**不是Table14 `s=((1-spre)+spost)/2`**；README仍报告CAP/DADA/Nexar的s数字；Table14新指标不能从当前公开Python代码直接复现。另：论文10epoch/batch128/4×A100 vs README示例epochs30/batch32perGPU；argparse默认mild/alpha1/λbce1/λprog1/λpref0.2 vs README/paper exp_above/alpha5/λbce0/λprog10/λpref0；HF checkpoints `samethi/PRE-ACT-plus`（CAP/DADA/Nexar/DAD VideoMAE-L model.pt）未下载；MM-AU/Nexar/DAD视频未下载；本机无torch/torchvision/transformers/GPU；requirements torch2.9.1/torchvision0.24.1/transformers4.56.1；**非CARLA/planner/控制/fixed-rig6V、无S5 work-zone/LEAD**；无LICENSE不可复用/再分发；真实dashcam域差/严格FPR性能下降/无闭环安全认证；**S7/S5安全监控/连续风险监督与风险曲线评估watchlist**（不改S7顺序/SafeDriveVLA fallback/S5教师路线）；未实测。

396. **CoVL-Bench / CoVL-Drive（arXiv 2612.14725v1，2026-12-09，PDF15页含附录/5主+4补充图/5主+4补充表，cs.AI/cs.RO，CC BY 4.0，AAAI 2027 per repo README/PDF ©2027；北航/NTU/清华/北工大/长安大学；official repo仅README占位无LICENSE）**：**合作式/V2I 视觉-语言推理+规划基准与MLLM框架**（非CARLA/闭环/单车S7）：CoVL-QA基于真实V2X-Seq数据，human-in-the-loop（异视角对齐/丰富/标注/验证）+Gemini-3抽取场景语义/理由引导开放问答/多数投票（接受90.13%/修改5.23%/拒绝4.64%）；**>10K视角场景描述、164K开放问答**（81.45%唯一），六类语义，**45 train/21 validation scenes**；16.92%车辆问答(11,366)与80.90%动作问答(24,209)需路侧观测=**21.60%**数据集。CoVL-Drive：**CVG**（BGCA按标定C投影ego BEV参考点到基础设施特征图+validity mask归一化采样；VAGRF sigmoid gate+φ投影门控融合ego BEV）+**AIM**（紧凑合作BEV token+指令+历史ego状态token入MLLM自回归生成回答或tokenized轨迹）；两阶段训练（Stage1目标级空间监督+ego辅助检测；Stage2联合微调下一token预测）；BEVFormer+Qwen3-VL，AdamW lr3e-5/3e-6，5 epochs，RTX4090；Qwen3-VL-4B推理/Qwen3-VL-2B规划。结果（论文，未实测）：Table2 Q&A scene60.29/31.78/29.59/58.70、planning59.70/31.35/29.99/56.71、**avg60.10/31.65/30.04/58.07（BL-1/BL-4/CIDEr/ROUGE-L）、GPT Score84.72**；最佳基线GLM4.1-9B avg52.70/26.85/27.91/52.17 GPT84.14；Qwen3-VL-8B avg33.78/10.67/15.58/35.12；CoVL-4B比GLM4.1-9B +7.40 BL-1/+4.80 BL-4/+2.13 CIDEr/+5.90 ROUGE-L/+0.58 GPT。Table3轨迹 CoVL-Drive(Qwen3-2B) **ST-P3 L2 0.14/0.36/0.71s avg0.40m col0.00/0.00/0.00% avg0.00%；UniAD L2 0.20/0.74/1.64s avg0.86m col0.00/0.00/0.04% avg0.01%**；UniMM-V2X UniAD avg1.34m/col0.20%、Uni-V2X2.30m/0.24%、EvoDriveVLA ST-P3 0.42m/0.05% UniAD0.91m/0.26%、Impromptu-VLA ST-P3 0.89m/0.04% UniAD1.84m/0.16%；vs UniMM-V2X平均L2 **−35.8%**、碰撞率 **−95.0%**。消融：Qwen3-VL-8B Q&A60.20/31.83/30.03/58.28但规划无增益(0.41/0.06、0.90/0.10 vs2B0.40/0.00、0.86/0.01)；模态 ego+infra BEV 0.40/0.00、0.86/0.01 优于仅车图0.42/0.11、0.89/0.39/+路侧图0.44/0.09、0.95/0.23；TableS1 BGCA+VAGRF均用0.40/0.00、0.86/0.01 vs base0.46/0.06、0.99/0.22；TableS2 joint优于freeze；TableS3 sinusoidal PE最佳；TableS4双BEV推理最佳；Fig5 BEV tokens非单调紧凑网格最佳。V2I真实数据、开环L2/碰撞、45/21场景、GPT Score LLM评审；非CARLA/闭环/6V/S5；未实测。
397. **CoVL-Bench 审计/caveat**：论文给 `https://github.com/buaa-linx/CoVL-Bench`；commit **`eedb97ec21fd3bef144d613301b60b39624c4d6c`**（2026-12-08T06:45:28Z "Update README with project details and citation"）；**GitHub API contents 仅 README.md 1 文件/2466 bytes，无 LICENSE（API license null）**；README 写 AAAI 2027 accepted、Dataset “Coming Soon! The official implementation and benchmark resources will be released soon.”；**无code/训练/评测脚本/CoVL-QA数据/benchmark/checkpoints可下载/运行**（code.available false/repo_exists true/placeholder_repo true）；CoVL-QA基于V2X-Seq真实数据/Gemini-3标注/Qwen3-VL/BEVFormer/InternVL3.5外部条款独立且未下载；无标注pipeline/权重/数据；**非CARLA/闭环/单车fixed-rig6V、无S5 work-zone/LEAD**；无实时延迟/嵌入式部署/安全认证；**合作式/V2X VLM推理+规划基准watchlist**（不改S7顺序/SafeDriveVLA fallback/S5教师路线）；未实测。
398. **SL-MAP（arXiv 2612.16599v1，2026-12-10，8页/8图/无表，cs.RO，arXiv nonexclusive-distrib 1.0 + IEEE ©2026 personal-use声明，ITSC 2026 accepted/presented；FZI/KIT；无SL-MAP代码/数据，仅外部SUBJ MIT库）**：**基于主观逻辑（SL）的分层HD地图（lanelet/llet）故障/功能评估**（非CARLA/规划器/控制）：三类故障opinion `(b,d,u,a)`：①**拓扑**4规则检查（边界数必须为2、左右边界不相交、后继方向/左右身份一致misconnected、无/单边界未连接unconnected用dmax=2m/αmax=30°寻找预期后继）；②**几何**：边界长度/比值、最小最大顶点角、累计/绝对角、最小最大宽度/宽度比→**iForest（100树/ψ512）+LOF（k=30标准化特征）**归一化组合异常分s→**logistic回归**映射b=σ(s)/d=1-σ(s)；**bootstrap50 subsamples**拟合Beta PDF→虚拟证据h=α-aW/j=β+(a-1)W（W=2）→显式不确定性；③**上下文**：可信占据栅格+buffer hbuf；占用概率分箱B={-1},{0},[1,10],[11,49],[50,89],[90,99],{100}，llet内与buffer相对占比特征→**Random Forest** free/occupied/incorrect/unknown概率→功能分 `s_b=s_f+0.85s_o+0.5s_u`→bootstrap Beta→opinion；④**分层SL聚合**：拓扑4 opinion **normal multiplication**后**deduction**成二项，再与几何/上下文乘+deduction；仅当全类别functional才functional，全通过保留基础不确定性 ω_b=(0.7,0,0.3,a)。数据：公开**Lanelet2 for nuScenes**地图**15,981 llets**（Boston Seaport、Singapore Holland Village/One-North/Queenstown）+本地故障多发**~1,000 llets**数据集；上下文标签80/20划分；50 bootstrap。结果（论文，未实测）：本地检测**27 unconnected llets、10 misconnections、24 invalid boundary count llets**；nuScenes **6 misconnections+4 semiconnected**（无crossing-boundary样本，用人工构造llet验证检测）；几何故障平均异常分更高但分布重叠、不能仅靠平均分清晰分离、阈值降低precision快速下降、不确定性例u_L=0.020/u_M=0.002；上下文Random Forest总体test **accuracy0.9207/precision0.9164/recall0.9207/F1 0.9183**，incorrect类**recall 0.6707**（错误放置vsoccupied混淆）；分层融合ternary heatmap两簇（故障llet左下低不确定性、功能llet右侧更分散）。lanelet专用/本地~1,000/公开llet自动生成/几何重叠/上下文误分/需可信occupancy grid/无闭环驾驶验证；非CARLA/fixed-rig6V/S5；未实测。
399. **SL-MAP 代码/外部依赖审计/caveat**：**无官方SL-MAP repo/代码/数据**（GitHub标题检索0；论文无SL-MAP代码URL）；论文仅引用外部通用库 **SUBJ** `fzi-forschungszentrum-informatik/SUBJ` commit **`6e36923cdf77f4a071ccbe81ac3a779e467b4c5c`**（2025-06-01T16:28:47+02:00 "Add SUBJ icon."；29 files/184KB；**MIT License** ©2025 FZI）；snapshot `repos/ad_models/sl_map/code_subj/` 存SUBJ全代码（CMakeLists/pyproject/README/LICENSE/include/subj/*.h/src/*.cpp/SubjPythonBindings.cpp/examples），2 Python文件AST通过；静态验证 MIT LICENSE、`include/subj/Operators.h` 声明 `normalMultiplication`/`deduction` 且 `src/SubjPythonBindings.cpp` 绑定二者、pyproject声明MIT并需scikit-build-core/pybind11、README需C++11/CMake/Eigen3.3/pybind11-dev；本机有cmake/g++但**缺Eigen3头文件/pybind11/scikit-build→未构建/未运行pySUBJ**；无Lanelet2/nuScenes地图或本地数据集下载；无GPU/CARLA/权重/数据；SL-MAP paper arXiv nonexclusive + IEEE ©2026；无SL-MAP代码许可；SUBJ不是SL-MAP实现（不含lanelet/HD地图评估代码）；**非CARLA/planner/6V/S5**；**S7/S5 HD地图可靠性/不确定性评估watchlist**（不改S7顺序/SafeDriveVLA fallback/S5教师路线）；未实测。

400. **CarDreamer（arXiv 2405.09111v2，v2 2024-07-25/v1 2024-05-15，cs.RO/cs.AI，paper CC BY-NC-SA 4.0，IEEE Internet of Things Journal DOI 10.1109/JIOT.2024.3479088；UC Davis/清华；公开repo root自定义UC Regents非商业许可）**：CARLA0.9.15 上的开源**世界模型 RL 自动驾驶平台/任务套件**（非 S7 fixed-rig6V 感知规划器/非 S5 work-zone）：① 解耦 **DreamerV2/DreamerV3** 骨干通过标准 Gym 接口；② **15 个具体任务**（`tasks.yaml` 16块含base `carla_wpt`：navigation/four_lane/overtake/right_turn_simple/medium/hard/random/left_turn_simple/medium/hard/roundabout/lane_merge/traffic_lights/stop_sign/follow；common默认town Town04、dt0.1s=10Hz、actor_active_distance100、auto_lane_change True、tm_seed2024；turns/roundabout/follow/traffic_lights用Town03、lane_merge/stop_sign用Town04；base reward desired_speed4–5m/s、time_limit500步=50s、out_lane_thres3/5/6、reward scales waypoint/speed/collision30/out_of_lane3/destination20 + overtake/exceeding/early_lane_change/stay_same_lane等）；③ 任务开发套件/Observer-Handler+Flask监控（port9000）。**观测（common.yaml）**：BEV 128×128×3（obs_range32m、ego_offset12、sight_fov150、sight_range32、observability full/recursive_fov/fov、waypoint_obs visible/neighbor/all、entities roadmap/waypoints/ego/background vehicles/traffic lights/stop signs；birdeye_raw/wpt/gt/with_traffic_lights/wpt_with_errors含error_rate0.2传输错误）；相机RGB128×128×3 FOV120°（x1.5,z2.0,tick0.1）；LiDAR ray_cast 32ch range32→128×128×3占据图（z2.1,tick0.1）；collision标量；spectator512×512 FOV90 height40 pitch−90；intention-sharing message handler（n_commands3/error_rate）；**无radar handler**。**动作/控制**：默认discrete=True，discrete_acc[-2,0,2]×discrete_steer[-0.6,-0.2,0,0.2,0.6]=**15动作**；连续选项acc[-3,3]/steer[-1,1]；`CarlaBaseEnv.get_vehicle_control` acc>0→throttle=clip(acc/3)、brake0，acc≤0→throttle0、brake=clip(-acc/3)，`carla.VehicleControl(throttle,steer=float(-steer),brake)` **符号反转**；无6×2 waypoint/route XML/leaderboard。依赖 pyproject gym0.12.5/flask3.0.3/opencv>=4.9<5/**carla==0.9.15**/numpy1.24.3/ruamel.yaml0.18.6/typing_extensions4.5.0/networkx3.1/Shapely1.8.4/pyyaml6.0.1；Python3.10 conda+flit；README单张4090训练DreamerV3显存**10–20GB+3GB CARLA**；HF `ucd-dare/CarDreamer` checkpoints未下载；无CARLA/GPU/权重运行；未实测。
401. **CarDreamer 代码级审计/CPU检查/caveat**：公开repo **`ucd-dare/CarDreamer`** commit **`160132436aeda1de54956f9910e56f3970a565aa`**（2025-12-12T00:51:39Z "Fix"；repo pushed_at 2026-11-30T18:52:40Z；386 stars；179 files/1.3MB；147 Python AST解析通过；root **LICENSE：The Regents of the University of California（UC Davis）©2024 专有财产，仅允许非营利教育/研究机构非商业使用/再分发**，保留版权/免责声明/不得商标背书；GitHub API license NOASSERTION；vendored `dreamerv2/LICENSE` MIT Danijar Hafner 2020、`dreamerv3/LICENSE` MIT DreamerV3 2023+CuriousReplay MIT）；snapshot全代码 `code/`（car_dreamer envs CARLA base/follow/four_lane/lane_merge/left_turn/navigation/overtake/right_turn/right_turn_random/roundabout/stop_sign/traffic_lights/wpt/wpt_fixed；toolkit carla_manager world/vehicle/utils、observer handlers camera/lidar/collision/spectator/birdeye/message/simple+renderer、planner navigation controllers、monitor web server；configs common.yaml/tasks.yaml；dreamerv2/、dreamerv3/；docs/；train_dm3.sh/eval_dm3.sh；pyproject/README/LICENSE）；PyYAML解析common/tasks验证观测键/动作默认/16块任务/城镇；AST提取`CarlaBaseEnv.get_vehicle_control`用stub `carla.VehicleControl`测试通过：discrete action0→throttle0/brake≈0.6667/steer+0.6，action14→0.6667/0/-0.6；continuous [3,1]→throttle1/steer−1，[-3,-1]→brake1/steer+1；`cpu_check_output.txt`存输出；`test_cardreamer_contract.py`重跑（`sys.dont_write_bytecode`无pycache）；无CARLA/GPU/权重/数据；**非商业许可不可进商业提交镜像**；CARLA0.9.15（非S7/LEAD0.9.16）/Python3.10/Gym0.12.5栈；低维/特权BEV与128×128相机/LiDAR占据、无fixed-rig6V/LiDAR+radar/6×2 waypoint/route XML/B2D leaderboard/S5 work-zone/LEAD；README仅图示无数值表；**CARLA0.9.15世界模型RL环境/任务套件watchlist**（DynaDreamer基础环境；不改S7顺序/SafeDriveVLA fallback/S5教师路线）；未实测。
402. **DynaDreamer（arXiv 2607.13410v3，v3 2026-12-13/v2 2026-09-11/v1 2026-07-15，14页/9表/7图，cs.RO，arXiv nonexclusive-distrib 1.0，无venue；NTU Singapore；paper-only无代码/权重/数据）**：BEV世界模型跨底盘泛化（基于STORM Transformer WM+CarDreamer CARLA0.9.15 Town03低维特权BEV64×64 RL；非S7 fixed-rig6V/传感器感知/规划器/S5）：BEV WM观测转移把自车运动与环境动力学纠缠，不同底盘相同动作产生不同观测warp；DynaDreamer从自车状态/动作历史（K=15）在线经**物理信息 neural-ODE encoder-decoder+神经轮胎力模型**提取dim64 **ego-dynamics context ψ_t**，同时参数头64-64-7估计动态一致单轨底盘参数 m,I_z,l_f,l_r,C_f,C_r,δ_max（可识别组合C_f/m、C_r/m、l_f C_f/I_z、l_r C_r/I_z、l_f、l_r、δ_max）；**参考参数仅训练监督**（αparam0.1/αaux1.0），部署无需底盘参数/ID；ψ_t经**AdaLN**条件化WM序列模型/无观测先验，想象中由ODE predictor刷新；optional **hazard shield**（horizon10/samples4/threshold0.3/margin0.1/Nhold10）；ODE step0.1s、accel gain3m/s²、Kpred5、nominal m/Iz/lf/lr1800/1350/1.4/1.6、Cf/Cr60/55kN/rad、δmax70°、steering gain1.0/0.9/0.8/0.7@0/20/60/120km/h；信息论分析（理想假设）称条件化移除WM转移熵与prior-posterior KL自车运动项。设置：CarDreamer Town03 urban（hard left/right turns、roundabout；IDM/MOBIL；BEV128×128×3下采样64×64，4语义层road map/waypoints/ego/surrounding vehicles；连续动作[a_acc,a_steer]∈[-1,1]@10Hz；终止碰撞/500步timeout/越界/到达）；17训练车型（Sedan5/SUV4/Van4/Truck4）+PhysX随机化（mass×U0.8–1.5、drag×U0.7–1.3、tire friction×U0.5–1.5、suspension damping×U0.7–1.4、CoM±0.15/±0.05m、steering limit×U0.85–1.15、tire stiffness×U0.7–1.3）；零样本未见Fusorosa巴士（轴距5.63m，mass1211–2233kg TableII）与Microlino微型车（轴距1.52m，mass低于训练）；1e5交互步、replay1e5、warmup1024、3训练种子、2评测种子×100 episodes/条件。结果（论文，未实测）：TableIV success/collision/return S1 DynaDreamer **0.79±0.04/0.20±0.05/641±15**（w/o shield0.71±0.07/0.29±0.07/572±35）、S2 Fusorosa **0.57±0.02/0.42±0.02/500±26**、S3 Microlino **0.85±0.06/0.10±0.03/690±29**；STORM S1/S2/S3 **0.54±0.11/0.26±0.11/0.75±0.12**（col0.35/0.63/0.21）；DreamerV3 0.32/0.14/0.44；VD-STORM0.25/0.17/0.27；w/o context S1 0.56±0.01；PP-PID非学习0.80/0.60/0.88；平均S1–S3 success较STORM **+42%**（w/o shield+32%，avg0.69±0.03所有消融变体更低）；Microlino上Dyna/STORM种子范围重叠；hazard shield S1 0.71→0.79（McNemar p=0.001），零样本同向不显著（bus p=0.12/Microlino p=0.30），越界增≤0.028。TableV tracking：S1 lateral0.25±0.01m/head5.3±0.5°/HF0.27±0.05 vs STORM0.27±0.05/5.3±1.1/0.39±0.02；S2 Dyna0.30±0.03/5.9±0.5/0.16±0.03 vs STORM0.27±0.08/5.0±0.8/0.26±0.06；S3 Dyna0.35±0.02/6.1±0.3/0.37±0.02 vs STORM0.31±0.05/5.7±0.8/0.48±0.04；PP-PID bus lat0.48m（nominal0.17）；Dyna平均转向率53–65% STORM；低通滤波去36–60%高频功率/~1/3反转，success变化≤0.04（Microlino−0.06）。TableVI WM质量S1 KL/H5/H15：STORM10.6±1.4/20.0±0.6/16.8±0.4；DynaDreamer w/o shield **8.1±0.5/22.2±0.4/19.3±0.2**；w/o Neural-ODE7.1/22.8/19.6；w/o Lparam8.2/22.4/19.4；w/o Modulation7.0/22.8/19.8；w/o Multi-step9.0/22.2/19.2；w/o context11.6/19.7/16.7；DreamerV3 28.1/17.5/15.0；零样本ZS w/o shield KL12.8±0.9/H5 18.6±0.3/H15 16.7±0.1 vs STORM12.5±0.7/18.3±0.1/16.1±0.1：**零样本PSNR增益<1dB、KL不低于STORM**。TableVIII参数识别abs/ident：S1 Dyna w/o shield0.19±0.02/0.17±0.01；S2 0.92±0.16/0.22±0.00；S3 2.77±0.57/0.56±0.07；绝对参数尺度不可识别，可识别组合一致；轮胎力有效律（离线重拟合饱和6.6°改变ego-state误差<1.5%）非真轮胎曲线。TableIX：DynaDreamer **24.45M**（context3.38M），**5.0ms** p95 5.7ms RTX5090无shield vs STORM19.92M/0/3.2/4.2ms、VD-STORM20.18M/0.16M/4.4/5.6ms；代码/权重未发布；无GPU/CARLA；未实测。
403. **DynaDreamer 审计/caveat**：**paper-only无公开DynaDreamer repo/代码/权重/数据**（GitHub标题检索0；论文无代码URL；snapshot仅4元数据文件）；无DynaDreamer代码许可；依赖单独CarDreamer平台（root UC Regents非商业研究/教育许可，CARLA0.9.15 Town03；本轮单独审计）+STORM/DreamerV3；低维特权BEV64×64（4语义层）+2D连续动作在固定Town03转弯/环岛任务；**非传感器fixed-rig6V/1600×900+LiDAR/radar、非B2D/CARLA0.9.16闭环/规划器、无6×2 waypoint**；理论保证依赖理想假设（持续激励/无时变载荷等）；绝对底盘参数不可识别（尺度对称）；轮胎力为有效模型非真轮胎曲线；零样本Microlino种子范围与STORM重叠、WM零样本KL未优于STORM、hazard shield零样本增益不显著；无实车验证/无S5 work-zone/LEAD；**S7/S5跨底盘/世界模型动力学条件化watchlist**（不改S7顺序/SafeDriveVLA fallback/S5教师路线）；未实测。

404. **ROS-EVS（arXiv 2612.20007v1，2026-12-12，9页/3图/3表，cs.CV，arXiv nonexclusive-distrib 1.0，无venue；清华大学/UCAS/内蒙古大学；paper-only无代码/权重/数据）**：面向闭环AD训练/评测的**3DGS外推视角合成（EVS）**（非规划器/动作模型/CARLA环境）：自车偏离记录轨迹（变道/避障/超车）时几何/可见性伪影；ROS-EVS三组件：① **Co-Seed** 互补高斯初始化（重要性采样视觉几何覆盖稠密静态场景+多帧LiDAR/参数化几何建模动态物体；5×5 cells、ε0.2、βd0.5、mmax3、最多700,000静态点）；② **RDC** 可靠深度校正（LiDAR残差+对称多视角约束共享虚拟相机定位并选择性校正；δabs0.25m、δrel0.05、K=8；Pbad>0.6区域2px闭运算+≥5错误点+≥0.5m²；B-spline间距8px；λL/λMV/λsm=(1,1,5)；校正范围0.8–1.2；4次对应更新；每深度估计最多1,500 camera-z-buffered LiDAR prompts）；③ **SurfGuide** 表面引导外推监督（保边界表面+目标视角可见性推理，左右横向偏移0.5/1/1.5/2m生成离轨迹RGB-D监督，mask出视野/无效深度/被拒边界/未解遮挡洞；观测RGB L1/SSIM/inv-depth权重0.8/0.2/0.1，外推RGB/inv-depth各0.1 500步后启用；densification/pruning仅观测视角统计）。评测：Waymo 8个高复杂动态场景（OmniRe选），前/左前/右前3相机640×960，观测重建+时间插值PSNR full/human/vehicle，离轨迹无GT仅定性；CARLA同步五场景基准固定内参/朝向在lateral1/2/3m采集held-out GT，full-image PSNR（CARLA版本未写）。结果（论文，未实测）：Table I Waymo观测重建 ROS-EVS **34.5183/28.0114/28.9090** vs OmniRe34.3697/27.9757/28.7597、PVG33.7388/25.5600/26.0024、StreetGS31.7925/23.1420/28.0053、SplatAD29.8017/17.2281/28.9522、BézierGS29.2970/22.9701/24.8825（full +0.15dB vs OmniRe，human最高，vehicle略低于OmniRe/SplatAD）；时间插值 **32.7654/24.2569/27.5752** vs OmniRe32.6437/24.2560/27.4545、PVG31.0861/22.1731/22.9167、StreetGS30.9393/22.0889/26.5694、SplatAD29.2771/16.8282/27.8341（~+0.12dB）。Table II CARLA观测重建 **34.1150** 最高（SplatAD34.0071/OmniRe33.9039/StreetGS33.2198/PVG33.0934；+0.11/+0.21）；横向外推 Right3/2/1m,Left1/2/3m **24.5955/26.3346/28.6083/28.4156/26.2182/24.5025** vs SplatAD24.5131/25.9654/27.7552/27.7304/25.8488/24.3840、StreetGS24.2629/25.7796/27.8202/27.6850/25.5480/24.0188、OmniRe23.3846/25.1506/27.4840/27.1284/24.8572/23.2044、PVG20.1067/21.7941/24.0949/24.1505/22.0530/20.6483；方向平均 **28.51/26.28/24.55dB**（1/2/3m），+0.76/+0.37/+0.10dB超最强可比基线，六设置全第一；3m超训练最大2m仍最佳。Table III消融：V0(无组件)33.9039/外推23.2044/24.8572/27.1284/27.4840/25.1506/23.3846（=OmniRe行）；V1(+Co-Seed)34.1394/外推+0.44–0.51dB（23.6821/25.3256/27.6409/27.9324/25.5903/23.8208）；V2(+RDC)34.1463/外推23.6107/25.2731/27.6388/27.9095/25.5475/23.7557；V3(+SurfGuide)34.1150/外推24.5025/26.2182/28.4156/28.6083/26.3346/24.5955（SurfGuide比V2+0.70–0.95dB；完整比V0+1.12–1.36dB）。局限：新暴露未见区域欠约束/模糊（未来uncertainty-aware多假设3D completion/生成先验）；Waymo离轨迹无GT仅定性；CARLA仅5场景/3前相机/1–3m、版本/Town/route/sensor未写；离线渲染非planner/S7/S5；未实测。
405. **ROS-EVS 审计/caveat**：**paper-only无公开ROS-EVS repo/代码/权重/数据**（GitHub标题检索0；论文无代码URL；snapshot仅4元数据文件）；无代码/数据许可；Waymo/CARLA/3DGS基线上游条款独立未下载；离线3DGS重建/外推渲染，不是规划器/策略/动作模型/CARLA0.9.16闭环agent；无CARLA版本/Town/route/sensor契约、无fixed-rig6V/S5 work-zone/LEAD；新暴露区域几何欠约束；**S7/S5闭环仿真/渲染/外推视角合成watchlist**（不改S7顺序/SafeDriveVLA fallback/S5教师路线）；未实测。
406. **UniDriveDreamer2（arXiv 2612.20349v1，2026-12-13，30页含补充/14图=5主+9补充/8表=5主+3补充，cs.CV，arXiv nonexclusive-distrib 1.0，无venue，PDF ©2026 GigaAI；GigaAI/北大/清华/Chery；paper-only无代码/权重/数据）**：**几何引导双流扩散联合生成多视角RGB视频+LiDAR序列**（非规划器/动作模型/CARLA环境）：输入一帧观测RGB-LiDAR对+HD map/3D box layout+ego motion+文本，生成**16个未来帧对**（6视角RGB768×432+LiDAR体素/点云）。独立**RGB Video DiT**与**BEV LiDAR DiT**经**3个双向桥**连接（标定投影+反向索引、深度引导特征选择、null option处理无对应候选；共享depth/height/visibility监督仅训练期）。RGB分支：首帧history conditioning+同时间环形跨视角attention(CVA)；768×432底部复制pad至448经冻结因果视频VAE latent[48,5,28,48]再裁回；地图/3D box按标定/ego pose投影成layout图。LiDAR分支：640×640 BEV网格、0.16m pitch、覆盖[-51.2,51.2)²m、96非均匀高度bin[-2,10)m，体素占据[96,17,640,640]；**ray-aware temporal VAE**（17帧窗口32通道 latent[32,5,80,80]；时间下采样8/空间4）+**surface-ray decoding**（ray-nearest fallback）恢复亚体素几何/扫描线；语义类别+显式高度layout控制物体；**pose-local temporal attention+physical RoPE**（真实时间与场景XY非网格索引）；冻结VAE、LoRA适配器+三桥训练。数据/评测：nuScenes 698 train/149 val scenes；对齐RGB-LiDAR子集**4,429 train/906 val windows**（1观测+16未来）；Waymo仅定性LiDAR观察；指标 FID/FVD视频、JSD/MMD（BEV直方图，MMD×10^4）、对称非平方Chamfer distance(m)、point F1；固定scene/frame+seed；short-window GT首帧 vs AR反馈；几何分数排除条件首帧；Table1跨论文协议不一；下游BEVFusion 3D检测真实28,130 nuScenes样本 vs +5,000生成RGB-LiDAR（intensity置零）。结果（论文，未实测）：**Table1 nuScenes** Ours **FID2.63/FVD10.31/10^4×MMD0.18/JSD0.028** vs UniDriveDreamer **2.81/11.44/0.27/0.039**（FID−6.41%、FVD−9.88%、JSD−28.21%、MMD−33.33%）；Genesis(first frame)4.24/16.95；MagicDrive-V2 20.91/94.84；UniScene6.12/70.52/MMD1.53/JSD0.072；LaGen(LiDAR-only)MMD0.11/JSD0.0277。**Table2 BEVFusion val** real-only **mAP67.71/NDS70.71** → real+5,000 generated **68.02/70.87**（+0.31/+0.16pp）。**Table3 pose-local attn+RoPE（149 val scenes,stride9）** w/o CD0.182202/F1@0.1m57.989/F1@0.2m78.677/F1@0.5m92.343；w/ **CD0.180014/58.052/78.842/92.489**（CD−1.20%）。**Table4 decoder** voxel centers CD0.208492/F1@0.1 49.370/F1@0.2 74.414；surface-ray center0.180014/58.052/78.842；surface-ray ray-nearest **0.178985/58.119/79.048**（vs voxel centers CD−14.15%、F1@0.1+8.75pp、F1@0.2+4.63pp；vs center fallback CD−1.03mm/F1@0.2+0.21pp）。**Table5 joint fusion** independent FID3.18/FVD13.50/CD0.178985；standard joint2.67/10.39/0.179544；geometry-aware **2.63/10.31/0.178663**（vs dense FID2.67→2.63/FVD10.39→10.31/CD−0.881mm；vs independent FID−17.30%/FVD−23.63%/CD−0.322mm）。局限：推理需**未来HD map/3D box/ego poses/文本**；定量仅nuScenes（Waymo只定性LiDAR）；Table1协议不一；下游增益小；无闭环驾驶/安全/实时控制/CARLA0.9.16/fixed-rig6V/S5 work-zone；6视角生成非S7 fixed-rig6V 1600×900+radar/LiDAR契约；未实测。
407. **UniDriveDreamer2 审计/caveat**：**paper-only无公开repo/代码/权重/数据**（GitHub标题检索0；论文无代码URL；OpenDWM链接为基线；snapshot仅4元数据文件）；无代码/数据许可；nuScenes/Waymo/VAE/OpenDWM/BEVFusion上游条款独立未下载；离线生成式传感器合成（需未来layout/pose条件）非在线预测/规划器/策略/动作模型；非CARLA0.9.16闭环环境/S7 fixed-rig6V/S5教师；无S5 work-zone/LEAD；无闭环安全验证；**S7/S5多视角RGB+LiDAR生成/数据增强watchlist**（不改S7顺序/SafeDriveVLA fallback/S5教师路线）；未实测。

408. **Can a Driving World Model Take Both Exits?（arXiv 2612.20678v1，2026-12-13，20页/7图/6表，technical report，cs.CV主类/cs.LG/cs.RO，arXiv nonexclusive-distrib 1.0，无venue；Hello Robotaxi；paper-only无代码/权重）**：非驾驶模型/环境，而是针对驾驶模型/世界模型/规划器的**三阶段反事实可识别性审计**：① Stage I channel sufficiency：私有30个held-out路口、7相机历史、WAM v5.2（4次联合去噪action/video；steering干预第7–20层将gated action/navigation对future-video特征贡献×20）；**camera-blind 30m路径规则在29.67–82.49m全部距离解出60/60 paired histories（30/30站点）**（dev 29.20–55.86m；2m corridor 31.67–80.49m）；Table1 both/site/error(m)：Route30m60/30/7.81、current speed8/3/11.64、steered length28/8/4.84、Model native0/0/4.52、Model steered16/2/3.66；排名相反：30m规则paired-exit胜但factual error在48/60更大、均值+4.15m、95%CI[+2.63,+5.92]；公开70 nuScenes站点（31 Boston/39 Singapore）+原32：原32无公共区间、扩展70公共区间**[12.76,14.87]m**（w=2m仍成立；m=2m [13.43,14.87]m）；单图像列bus规则**70/70** near站点；相同检测框相反目标击败全部确定性box-only预测器（70站点）；column规则420/560单决策但0/70八格站点、加width阈值恢复70；marker控件Table2 column+width0、fixed bottom row67（hindsight 367–401px）、nominal camera0、other-city camera67、padding+fixed row67、measured camera70；仅检测key确定性规则最多1212单决策但0完整站点（独立随机≤1/16/站点）。② Stage II interaction：四格分解`Y_rc=u+Pr+Qc+J_rc`, `J=¼Σ rc Y_rc`；Theorem1尖锐界`inf||Y−f(r)−g(c)||∞=|J|`、`inf||Y−h(f(r)+g(c))||∞=(|J|−ℓ)+`（ℓ=min(|P|,|Q|)）、`max_t min_rc(Y_rc−t)=J−L`（L=max(|P|,|Q|)）；J>0且ℓ<J≤L区域排除所有加性得分公共单调变换但无公共阈值满足四决策；Theorem2/3给总变差/Wasserstein下界与重复输入冲突描述。③ Stage III observer reliability：Vista 32站点面板separation edit 25/32同时stop/go vs随机2；数值路径12相对转弯vs随机1但0/32达两绝对端点（仅5/22运动足够）；road reader original/fixed/projected真实drive MAE**1.88/5.44/3.65m**、sparse tracker无法解41投影影片；生成后加物体改变**46/280** crossing决策（0 unresolved）、编辑初始图像改变76；temporal median**46→17/280**却在20 vs 17站点错误排除对加性和的单调响应、在70冻结相机消44假crossing但真实drive漏检**3→9**（净损失全在夜间）；夜间08/51实际行驶**14.20/22.10m**、21帧全不同但拟合displacement/yaw/validity与重复首帧逐比特相同、确定性读取器至少一对必错、最佳≤**52/54** crossing–replay对；双盲读者κ**0.839**、9/10矛盾拼接一致，物理读取器**0/10**；真实交通51运动+22 clear controls中央拟合从未越过1m线（侧区2片段>5.1m；无自然发生率估计）。局限：私有地图/权重/raw footage受限；公开起点仅nuScenes；编辑输入可能OOD；goal/path冲突、无正式stop rule、绕障碍可能算失败；失败不能确定原因；passing不建立roadworthiness；合成攻击无自然发生率；未实测。
409. **Both-Exits 审计/caveat**：**paper-only无公开repo/代码/权重**（GitHub标题检索0；companion/optional image program无URL；snapshot仅4元数据文件）；无代码/数据许可；nuScenes图像CC BY-NC-SA 4.0/dataset terms、Vista/openpilot外部条款独立未下载；私有WAM v5.2/地图/raw footage受限；非模型/规划器/控制器/CARLA0.9.16闭环/S7 fixed-rig6V/S5 work-zone/LEAD；**S7/S5反事实评测/世界模型审计watchlist**（不改S7顺序/SafeDriveVLA fallback/S5教师路线）；未实测。
410. **CA-DBRMs（arXiv 2612.14304v1，2026-12-09，16页/2图/2表，cs.AI主类/cs.CY/cs.HC/cs.RO，arXiv nonexclusive-distrib 1.0，ATS 2026 breakout-session chapter/preprint，无期刊/会议录用；Waymo/Leeds/JRC/JARI/cogniBIT/fka；paper-only无代码/数据）**：**碰撞避免驾驶行为参考模型**综述/立场章节：DBRM=ADS评测用驾驶行为基准模型；CA-DBRM聚焦交通冲突碰撞避免（evasive braking/steering），区分initiator/responder（聚焦responder）；用途=行为要求验证（认证/法规如UNECE R157；本章聚焦）+安全影响分析。综述**8个CA-DBRM**：Wang et al. merging、JAMA CCDM、FSM、BMW SCM、Waymo NIEON、Waymo Reference Driver (ReD)、Nuro fractional collision model (Roy-Singh et al.)、CogniBIT；几乎全部启发式/机理、仅CogniBIT含NN；8个均人类参考、无非人类CA-DBRM（广义DBRM有安全包络/RSS/可达集/交通规则/神经网络）。Table1验证/材料：多数验证avoidance behavior、较少数collision frequency、**仅Nuro验证部分collision severity**；多数有open code、**仅Waymo ReD与Wang et al.共享validation data**；仅CogniBIT closed-source、其余published无NN。Table2法规/标准：UN R157 ALKS（显式JAMA CCDM+FSM；in force）、EU 2022/1426（引用R157+基础运动学responder+统计参考；in force）、**UN GTR No. 26 ADS（C&C目标安全等级，制造商safety case论证，无具体模型；2027生效）**、JAMA Framework 4.0（in force/ongoing）、China GB 44721-2026（2027新车型强制）、UK AV Act 2024（C&C法定阈值，具体DBRM待secondary legislation）、US NHTSA（无type approval/C&C reference；research only）、ISO 34502（引用R157 CCDM）、IEEE 2846（他车假设）、UL 4600/ISO TS 5083（safety-case evidence）、SAE J3330（制定中共享语言）。**Preventable boundary**：仿真CA-DBRM/Monte Carlo跨场景参数判断碰撞/伤害相对基准可预防性，筛选 reasonably foreseeable × preventable 象限（Figure 2）靠近边界场景；IEEE p2846定义reasonably foreseeable=technically possible+credible/measurable occurrence rate（无共识客观判据）；preventability相对基准非绝对物理可避性。**6项开放挑战**：benchmark定义（ideal vs realistic C&C、罕见失误、多性能档位）、数据可追溯/透明、适用范围、行为完整性（braking/steering/mitigation/interaction；闭环在线重规划 vs 开环ballistic；不确定性/他车交互；行为相似 vs 结果等价）、可解释性（white-box vs black-box）、验证/监管接受（human-likeness评分、ground truth数据、标准化验证）；仅覆盖碰撞避免，不含conflict avoidance/预判、异常场景、极端天气、道路规则等；综述无定量实验；未实测。
411. **CA-DBRMs 审计/caveat**：**paper-only无本章repo/代码/数据/权重**（GitHub标题检索0；snapshot仅4元数据文件）；无本章代码/数据许可；外部CA-DBRM/数据/法规文本条款独立且未本地验证；综述/breakout章节、无新模型/代码/数据/定量实验、模型清单可能不完全、验证仅报告是否做过不代表validity程度、法规时间为论文报告；非模型/规划器/控制器/CARLA0.9.16/S7 fixed-rig6V/S5 work-zone/LEAD；**S7/S5安全评测/法规 benchmark watchlist**（不改S7顺序/SafeDriveVLA fallback/S5教师路线）；未实测。

412. **OpenCDA-MARL（arXiv 2612.11749v1，2026-10-30，8页/4图/3表，cs.LG主类/cs.MA/cs.RO，arXiv nonexclusive-distrib 1.0，IEEE RA-L vol.11 no.4 pp.4291–4298 April 2026 DOI 10.1109/LRA.2026.3664656 accepted 2026-01-26；University of Arizona；public repo commit4304580 v2.2.1）**：**CARLA+SUMO 协同自主交叉口管理（AIM）MARL 基准环境**（非 S7 fixed-rig6V planner/S5 work-zone）：43D TTC 增强观测（8D 自车+5×7 近邻；恒速 TTC 碰撞半径4.0m、max_ttc10s；td3_43d config detection radius30m/max5/7 features/max rel vel40m/s；nearby.py默认50m）+ cooperative yielding reward（code dense_intersection_v1: yielding_ttc_threshold3.0s/yielding_speed_drop5.0km/h/yielding_bonus0.5；RAL-era config simple_progress_v1）+ LSTM 多智能体上下文编码器；CTDE 基线 MATD3(8D/43D)/MADQN/MAPPO/MASAC + rule/behavior/vanilla；自定义无信号四岔路口 `intersection_local_xodr`，100/200/300 vph flows（300 vph 80–120辆、56m spawn、35–50km/h ±20%），5 车型，dt0.05s=20Hz，max_steps2400=120s，500 episodes；策略观测低维 state/V2X（默认 perception/localization activate:false、v2x.enabled:false；无 camera/LiDAR/radar），动作1D target speed连续[10,65]km/h（MASAC[0,65]；DQN离散[15,30,45,60]）或可选 path_speed（4语义路径动作+speed，decision zone30m），非6×2/steering-throttle。结果 Table III（100/200/300 vph：Success%/Collision%/Throughput veh/h）：MADQN90.0/10.0/1130、67.5/32.5/1635、63.3/36.7/2400；MAPPO80.0/20.0/980、65.0/35.0/1589、63.3/36.7/2349；MASAC **100.0/0.0/1259、67.5/32.5/1677、75.0/25.0/2847**；MATD3-8D100.0/0.0/1260、70.0/30.0/1739、71.7/28.3/2721；MATD3-43D100.0/0.0/1260、70.0/30.0/1739、71.7/28.3/2723；Rule-based90.0/10.0/1128、72.5/27.5/1795、55.8/44.2/2031；Behavior80.0/20.0/976、65.0/35.0/1599、66.7/33.3/2472；300 vph MASAC 最佳（+40.2% throughput vs rule-based），MATD3-43D +13% vs MADQN8D 但低于MASAC8D 4.6%，MARL 300vph碰撞率仍25–36.7%。局限：单交叉口、理想通信、sim-to-real gap、混合自治/大规模城市协同未解、无传感器噪声/V2X延迟/HIL；未实测。
413. **OpenCDA-MARL 代码级审计/caveat**：repo `radar-lab/OpenCDA-MARL` commit `4304580415eaab40fb54500686f98a26f2a87884` v2.2.1（2026-10-28/29）；snapshot 稀疏 `code/`（8.0MB，567文件；440 Python/86,782行 AST通过；52 bundled config YAML解析通过；纯Python action_space.py contract测试通过：speed_only/path_speed learned/rule_based+decision zone/非法配置ValueError/baseline默认）；**自有代码 Apache-2.0（LICENSE/NOTICE）；vendored OpenCDA core UCLA Academic Software License（学术/非营利、禁止进一步转让、商业联系UCLA）；CARLA代码MIT；map/assets CC-BY；public wheel去UCLA路径仅SUMO**；docs：CARLA0.9.16 Linux cp310（Ubuntu24.04）training-validated、0.9.15 Linux fallback wheel未接线、0.10.0 experimental import-only、Windows0.9.16cp312默认/0.9.15cp312兼容；CARLA server不在包内（`--carla-bin`/Docker）；SUMO backend打包eclipse-sumo可无CARLA运行（README~10ms/step）；PCMA学习者PCMAPPO/PCMASAC/PCMATD3、PettingZoo ParallelEnv、插件入口、matrix launcher、SQLite/web monitor；注册算法matd3/pcmatd3/masac/pcmasac/mappo/pcmappo/dqn/q_learning；snapshot **排除且未下载** bundled RAL checkpoints（tree列7个/22.03MB）、CARLA wheels（6个/82.56MB）、map/fbx资产~32MB；snapshot `.pth/.whl/.fbx`=0；非fixed-rig6V/S5/S7部署候选；**CARLA+SUMO协同交叉口MARL环境/benchmark watchlist**（不改S7顺序/SafeDriveVLA fallback/S5教师路线）；未跑GPU/CARLA/SUMO/torch。
414. **PaDO（arXiv 2612.16394v1，2026-12-10，20页含补充，cs.CV，arXiv nonexclusive-distrib 1.0，AAAI 2027 accepted；University of Seoul/KETI；官方repo cvlab-uos/PaDO仅README占位无LICENSE/代码/权重）**：相机 3D 全景/语义占据 + 3D 检测感知模型（非planner/CARLA环境）：检测query与占据query在统一decoder通过query-level interaction联合更新；可学习interaction tokens聚合共享上下文并回写细化图像特征；occupancy-detection alignment loss（类感知Hungarian+特征/语义KL）减小体素-物体监督不一致；推理语义占据+检测软体素mask（局部box sigmoid、置信度加权winner-take-all、θ_pano/θ_mask/θ_overlap）组合全景并分配实例ID；R50+FPN，8帧×6相机256×704；Medium 2400 occ+644 det+50 tokens（6层decoder width644；Tiny/Small/Medium/Large 600/1200/2400/3600 occ queries，det300/300/644/644）；4×RTX4090 训练（24ep 2d1h/48ep 4d6h）。结果（未实测）：**Occ3D-nuScenes panoptic Table1** 24ep **21.8/15.7/22.5/27.2 RayPQ@1/2/4m**（总21.8）超前最佳 HyGE-Occ17.5 **+4.3点/+24.6%**（Panoptic-FlashOcc16.0/InstanceBEV15.3/SparseOcc14.1/OffsetOcc9.4）；48ep **23.5/17.5/24.3/28.6**。**Semantic Table2 48ep** **37.1 mIoU/37.5/44.2/48.3 RayIoU@1/2/4m/43.3 RayIoU/8.3 FPS**（composition 4.9 FPS；83.1ms/frame占推理40.7%）；无LiDAR深度监督最强ALOcc-3D38.0/43.7、SuperOcc37.4/43.6差0.9mIoU/0.4RayIoU；FB-OCC39.1/33.5、StreamOcc41.9/41.1用LiDAR深度监督。**nuScenes val det Table3 24ep** **42.2 mAP/50.4 NDS**（GUIDE41.0/51.8、BEVFormer44.5/53.5、PETR31.3/38.1、DETR3D30.3/37.4）。消融 interaction direction parallel21.5/35.9/40.1/49.6、Occ→Det21.5/36.0/40.2/49.4、Det→Occ21.1/35.6/40.5/48.6、full21.8/36.3/42.2/50.4；component joint baseline21.3/35.6/40.6/49.6→+Alignment21.3/35.8/40.2/49.5→+Token21.6/35.7/41.6/50.3→full21.8/36.3/42.2/50.4；object recall Det64.84→68.71%、Occ40.86→40.99%、both36.83→38.17%；tokens10/25/50/100→21.6/22.0/21.8/21.1 RayPQ；直接cross-attention 24GB GPU OOM故用tokens。**PanoBench-CarlaOcc** zero-shot 12,000 val frames PaDO mIoU/mean RayPQ最高（部分CarlaOcc类在Occ3D合并无法区分）；in-domain PaDO-M 20ep 192×640 8帧6相机 **79.97 IoU/46.54 mIoU** 语义，全景较SparseOcc 1/2/4m **+6.9/+8.1/+7.9 RayPQ**。局限：检测分支/token更新/顺序阈值composition额外计算（83.1ms），实时需轻量/并行/学习式；感知-only非planner/CARLA闭环；未实测。
415. **PaDO 审计/caveat**：官方repo `cvlab-uos/PaDO` GitHub API核验 **仅README.md 7字节`# PaDO`占位、无LICENSE（license null）、无代码/权重/数据**；commit `b200709c186819a913bfab7d6733b2e1969f64d8`（2026-12-12 first commit）；snapshot仅4元数据文件；无Occ3D/nuScenes/SurroundOcc/PanoBench-CarlaOcc数据/GPU/CARLA；感知-only，无6×2 waypoint/action，Occ3D 6cam256×704 8帧非S7 fixed-rig6V 1600×900+5radar/LiDAR；4×4090重训练/8.3或4.9FPS部署慢；无S5 work-zone/LEAD；**S7/S5相机3D全景/语义占据感知watchlist**（不改S7顺序/SafeDriveVLA fallback/S5教师路线）；未实测。

416. **Learn from Color, Deploy without it（arXiv 2612.14063v1，2026-12-08，8页/4图/4表，cs.CV主类/cs.RO，CC BY 4.0，无venue；GRASP Lab UPenn + Burro；repo commit0cf622a inference-only，无根LICENSE/DINOv3 License）**：**跨传感器 LiDAR-only 开放词表语义/文本条件分割**感知模型（非planner/CARLA环境）：训练仅用颜色 LiDAR（Ouster OS0-128）由 SAM3 生成 semantic proposals/query masks、SigLIP2 生成语言对齐 region descriptors；部署只用 LiDAR 测量（range/reflectivity/validity）+标定。**Residual angular canonicalizer**：硬投影按标定 elevation 分箱到 canonical row centers（closest return/source-index tie-break/空0）+两残差分支用 K 最近 native beam elevations 高斯先验+学习标量修正/trapezoidal 角宽权重聚合 measurement/pointwise features；残差=anchor+gated residual+linear projection（零初始化=硬投影）；方位角对齐1024列（canonical垂直FOV+25°至−25° 128行）。学生 DINOv3冻结+LoRA(Q/V)+spherical adapters（循环方位padding）+detail decoder（transformer特征+canonical输入feature pyramid）；固定类语义头+语言头 scaled cosine+bias sigmoid 可重叠 masks；beam-subset training 用真实源beam变密度/覆盖。结果（未实测）：SemanticKITTI TableI pseudo-label training **43.04 mIoU**→KITTI fine-tune **66.54**（+23.50pp；parking/other-ground/motorcyclist 0→48.08/49.41/59.98；低于RangeFormer73.3/RangeSAM60.9/KPRNet63.1/Lite-HDSeg63.8/MaskRange66.1/CENet64.7/RangeViT64.0）。室内TableII Ouster OS0-128 teacher agreement Ours **69.44** vs SAM3 reflectivity **32.76**（Ours Chair55.80/Floor87.34/Table30.86/Wall93.40/Person79.77）。跨传感器冻结TableIII（Resize/Hard/Ours 5类 point IoU）：PandaSet62.50/60.52/**71.30**、GOOSE42.64/43.74/**55.13**、KITTI46.41/44.95/**66.27**、RELLIS OS1-64 39.95/45.03/**48.37**、POSS51.63/50.91/**59.09**、RELLIS VLP-32C36.33/25.42/**42.03**、nuScenes47.56/38.34/**58.80**；学习残差较resize +5.70–19.86、较hard +3.34–21.32（nuScenes building用更宽manmade；RELLIS3类ground5.03/5.52低；评测 SemanticKITTI4071/nuScenes914(23scenes)/PandaSet2400(30seq)/GOOSE961/POSS500/RELLIS OS1 2413/VLP2404）。Beam reduction/runtime TableIV（RTX5090 batch1 mIoU/ms）：128 beams Base67.38/29.53、Large71.44/36.95、Huge+**73.76**/44.84、SAM3 62.57/119.09；32 beams Huge+**44.71** vs SAM3 **1.49**；16 beams Huge+**41.24** vs SAM3 **0.50**；Huge+44.57–45.07ms vs SAM3 108.27–134.99ms。局限/边界：inference-only无训练代码/无根LICENSE/DINOv3条款/HF权重+数据集未下载/CUDA12.8 BF16 GPU+Docker/ROS2 Jazzy；感知-only非planner/CARLA/S7 fixed-rig6V/S5；未实测。
417. **Learn from Color 代码级审计/caveat**：repo `k-shenbagaraj/learn-from-color` commit `0cf622a09f512826ca55410c6ab8aa8cd0cb2cd3`（2026-12-10）；snapshot `code/` 16文本/代码文件（README/requirements/Dockerfile/build/run/8 Python模块/DINOv3-LICENSE.md；binary demo images/project logo/link SVG/examples/ouster-scan.osf 排除）；**8 Python AST通过**；纯numpy `geometry.py` CPU测试通过（fixed_azimuths 1024；nearest_returns最近range/tie；align_native_columns分箱/H行/无效过滤/重复最近/形状与角度ValueError；ouster_native_frame yaw-only接受+tilted拒绝；H×1024×3输出）；predictor要求CUDA+BF16（否则RuntimeError），加载HF `shenbax/learn-from-color` rev v1.0 TorchScript `learn-from-color.pt`；requirements torch2.10.0/transformers4.57.6/ouster-sdk1.0.1；Docker `ros:jazzy-ros-base`+CUDA12.8 wheel+`--gpus all`；新prompt下载SigLIP2 text encoder；无根LICENSE，assets/DINOv3-LICENSE.md Meta DINOv3 License；HF权重/数据集未下载未核验；无torch/CUDA/ROS/HF/CARLA运行；非S7/S5部署候选；**LiDAR感知watchlist**（不改S7顺序/SafeDriveVLA fallback/S5教师路线）；未实测。
418. **LiRA-Merge（arXiv 2612.21097v1，2026-12-13，21页 extended+appendix，cs.CV/cs.LG，arXiv nonexclusive-distrib 1.0 + AAAI ©2027，AAAI 2027 accepted；KAIST；repo wooseong97/LiRA-Merge仅README+overview图，无LICENSE/代码/权重）**：**LiDAR-RADAR 3D 检测在线 TTA/模型合并**感知鲁棒性方法（非planner/CARLA环境）：Stage1 从源检测器θ0构造K=3 modality-reliance experts（Full/LiDAR-only/RADAR-only，短源侧微调冻结模态encoder），task vectors τ_i=θ_i−θ0 限定在cross-modal interaction + detection-head layers；Stage2 在线部署仅优化task-vector合并权重（熵最小化，无标签target stream先预测后更新无replay），方向固定/编码器检测器冻结；轻量源训练 Modality-availability Router (MRR) 读4帧传感器窗口路由BN统计/系数初始化（Full/−L/−R）。评测 K-RADAR（35,000帧4D RADAR+LiDAR）、View of Delft（8,642帧）、nuScenes（1,000 scenes），BEVFusion/L4DR；离线合并WA/Task Arithmetic/TIES/AdaMerging/DARE-TIES与online TTA Tent/CoTTA/MemCLR/DPO/Reg-TTA3D/CodeMerge/MOS。结果（未实测）：Table1 K-RADAR weather avg APBEV/AP3D：源62.90/52.40、Tent62.72/50.31、CodeMerge63.68/36.17、**LiRA-Merge70.19/55.92**（Overcast83.76/71.79、Fog82.21/59.26、Rain78.54/60.39、Sleet34.45/24.33、Light Snow79.37/69.66、Heavy Snow62.81/50.08；较最强online APBEV+6.51/AP3D+5.61）；离线TIES62.20/36.10、Task Arithmetic62.10/27.80、WA63.00/27.80、AdaMerging61.40/25.40、DARE-TIES61.90/27.70；CoTTA33.63/9.38、MemCLR9.28/2.81、DPO19.86/7.75、Reg-TTA3D42.95/20.46、MOS36.74/24.83。Table2 复合天气+模态丢失 avg：源−R64.02/53.75、−L**1.67/0.35**；LiRA−R**63.62/53.33**、−L**53.55/40.52**；CodeMerge−R64.80/51.22、−L51.22/33.32；Task Arithmetic−R65.05/50.53、−L50.53/30.42；缺LiDAR较CodeMerge +2.33 APBEV/+7.20 AP3D。Table3效率 Fog stream端到端：**LiRA-Merge372.00s** vs CoTTA739.97、DPO920.35、MemCLR965.88、MOS1038.12、CodeMerge1044.43、Tent1546.48、Reg-TTA3D3759.36（1.99× speedup vs CoTTA；单RTX A6000/stream）。Table4消融：Source32.84/27.05；Task Arithmetic57.79/42.09；Matched Expert55.15/43.14；Tent47.86/38.48；LiRA w/o router57.68/41.69；LiRA+encoders57.96/46.74；**LiRA-Merge58.59/46.93**（较Matched Expert+3.79 AP3D/较Task Arithmetic+4.84/较无router+5.24）。VoD缺模态全类/难度/条件最强；缺LiDAR Car-Easy31.74/Pedestrian-Easy40.08 vs最佳offline16.70/20.00；nuScenes附录Table10；MRR预定义边界零帧滞后；online adaptation约4.0%在线时间。局限：仅LiDAR+RADAR两模态，更多模态依赖配置/专家池增大（需factorized/shared expert bases）；构建三专家需分别短源侧微调与存储；2D相机模态/光照/镜头退化未涉及；未实测。
419. **LiRA-Merge 审计/caveat**：官方repo `wooseong97/LiRA-Merge` GitHub API核验 **无LICENSE（null），仅README.md 2545字节+docs/overview.png 469KB，无代码/权重/数据**；commit `08c5bdd6a1c9c6636f0445f8145f93d1370727db`（2026-12-08）；README称AAAI2027 accepted、"Code will be released"，arXiv badge写coming soon但arXiv 2612.21097已存在；snapshot仅4元数据文件；无K-RADAR/VoD/nuScenes/GPU/CARLA；感知-only非planner/动作/CARLA0.9.16闭环/S7 fixed-rig6V 6V+1LiDAR+5radar/S5 work-zone/LEAD；K-RADAR 4D RADAR+LiDAR与S7配置不同；需源专家微调/检测器权重/GPU；**LiDAR-RADAR感知鲁棒性/TTA watchlist**（不改S7顺序/SafeDriveVLA fallback/S5教师路线）；未实测。

420. **R2V-LiDARGen（arXiv 2612.14275v2，v2 2026-12-10/v1 2026-12-09，9页/3表/5图，cs.CV，arXiv nonexclusive-distrib 1.0 + IEEE submission notice，无venue；Tsinghua；repo runyih/r2v_lidargen 静态项目页/无LICENSE/无代码权重）**：**路侧基础设施→目标车辆视角的生成式 LiDAR 合成**（非planner/CARLA环境）：① **Geometry-aware pseudo-image projector**：跨多帧跟踪聚合前景（track-guided foreground densification）+彩色路侧几何投影到目标车 camera view 形成 R2V pseudo-images；② **P2C-Adapter**：多尺度 residual encoder-decoder+view-conditioned modulation 将 R2V pseudo-image latents 对齐到 vehicle-side camera latent 域（image encoders 冻结）；③ **Vehicle-domain prior**：预训练 camera-conditioned ImageToLidar/Cosmos-Drive-Dreams 先在车辆相机+目标 Pandar64 LiDAR 对上微调捕获采样特性，再以对齐 R2V conditions 微调；range-map LiDAR tokenizer 微调；推理只需路侧观测+目标车变换。R2V-Dataset 自采城市交叉口 89 同步 clips，路侧 4 LiDAR+4 pinhole cameras，车辆 Pandar64+7 surround cameras；60/15/14 clips；20连续帧/段→**82/14/20 segments=1,640/280/400帧**；held-out 400-frame test；CD(6.5–90m)/JSD/MMD/PSNR/SSIM；4×A100 80GB。结果（未实测）：**Table I** R2V **CD1.7035/JSD0.0546/MMD2.4034e-5** vs RS2AD-LiDAR1.7482/0.1430/3.1400e-4、adapted RangeLDM2.4456/0.0627/3.0947e-5；CD −2.56% vs RS2AD、−30.34% vs RangeLDM，三项最佳。**Table II view-wise CD**（FW/RL/RR 条件；FN/FL/FR/RN）：R2V1.7448/1.0199/1.0439/2.0675/2.0671/2.3795/1.0239；RS2AD2.1273/1.2357/1.6869/2.8287/2.0004/1.9591/1.6629；RangeLDM3.2422/2.0194/2.0937/2.8824/2.6371/3.0197/1.9540；R2V 在 FW/RL/RR/FN/RN 最佳，FL/FR 2.0671/2.3795 差于 RS2AD 2.0004/1.9591。**Table III 消融**：ID1 无密集前景 1.7935/11.3755/0.3979/0.0591/3.3936e-5（CD+5.28%）；ID2 无 P2C 2.5489/11.1416/0.3945/0.0543/2.4553e-5（CD**+49.63%**最大退化，JSD低0.55%不抵其余退化）；ID3 无 prior init 2.4398/11.0381/0.3833/0.0572/2.4952e-5（CD**+43.22%**）；ID4 完整**1.7035/11.4176/0.4004/0.0546/2.4034e-5**。下游 PointPillars（真实 vehicle-side LiDAR 训练，直接用于生成数据不微调）交通参与者仍可检测（Fig.5 定性，**无定量下游 mAP/NDS**）。局限：仅3目标视角条件相机、FOV非360°，FOV外动态参与者难恢复；R2V-Dataset 单交叉口/400帧；无闭环/雷达/施工区；未实测。
421. **R2V-LiDARGen 审计/caveat**：项目页 repo `runyih/r2v_lidargen` GitHub API核验 **静态项目网页**（README/index.html/style.css/assets paper.pdf+images/videos），**无 LICENSE（null）、无代码/权重/数据**；commit `87cab8c5d2952d2303985d8ac28e92edbf845ed2`（2026-12-10）；snapshot仅4元数据文件；R2V-Dataset 自采未发布/未下载；预训练 ImageToLidar/RangeLDM/RS2AD-LiDAR 上游条款独立；无GPU/CARLA/A100/数据；离线生成式LiDAR合成非planner/动作/CARLA0.9.16闭环/S7 fixed-rig6V 1600×900+5radar/LiDAR/S5 work-zone/LEAD；**S7/S5 LiDAR数据生成/合成watchlist**（不改S7顺序/SafeDriveVLA fallback/S5教师路线）；未实测。
422. **SRCE（arXiv 2612.14576v1，2026-12-09，36页/12表/7图，cs.CV，arXiv nonexclusive-distrib 1.0，Measurement 在审 preprint，无录用；Tsinghua；paper-only 无代码/权重/数据）**：**单帧超稀疏 LiDAR 3D 目标检测**上下文编码（非planner/CARLA环境）：用**传感器原点**定义 inward/outward 方向+**邻近已观测表面**提供局部高度参考，编码**local support/inward–outward distributions/relative height**（9 measurement descriptors）；轻量共享encoder（9→64→128 MLP，**9,088 trainable params**）；**conditional residual fusion**（measured-input encoder 响应减 zero-input 响应，最后线性层零初始化，初始残差0）由 range 与 cell-count 条件在 sparse feature diffusion 前注入；插入 FSHNet backbone 保留原检测器/检测 loss；无额外传感器/时序输入、无需 class label。nuScenes 17,978/5,239/4,913 train/dev/eval frames 十类 40–50m 1–5 retained returns 目标，BEV crop |x|,|y|<51.2m；5 epochs/batch8/seed666/单帧；阈值 dev 按0.25 FP/class/dev frame校准（另0.5/1/2.5/5）后冻结；**自定义 center-distance sparse AP**（匹配0.5/1/2/4m，忽略valid dense/out-of-scope；**非官方nuScenes mAP/NDS/Waymo AP/APH**）；主配置单seed。Waymo 28,845/3,035/8,069 frames（2类 vehicle/pedestrian，converted LiDAR，effective train28,426）与 STF 8,989/2,257/1,745 frames（car/pedestrian，camera-left FOV，effective train7,707）分别训练。结果（未实测）：**Table2 nuScenes 4,913 holdout**：**SRCE car TP841/FP0.2559、ped TP475/FP0.5184、ten-class sparse mean AP8.0683%、total FP/frame2.8852** vs FSHNet car816/0.2748、ped428/0.5652、mean AP7.6607%、total FP2.4146；SAFDNet6.7597%、adapted DSVT3.0596%、CenterPoint2.5543%、VoxelNeXt2.4596%；car TP+3.06%、ped TP+10.98%，FP/frame0.2748→0.2559、0.5652→0.5184，mean AP+0.4076pp。Caveat：ped sparse AP37.9301→40.0240%，car sparse AP28.6412→**28.5320%**；total ten-class FP/frame2.4146→**2.8852**；五dev FP预算下car/ped检测增且实测FP更少（budget1.0 car TP1485→1609、ped637→676）；IoU0.7 40–50m car90→115（FP0.2738→0.2996）、ped11→22（FP0.6037→0.5671）；truck6→13、barrier0→17；稀疏bus两者漏检。**Table5参数匹配控制**：nuScenes ped无measured context466/0.5677/AP36.9411 vs SRCE475/0.5184/AP40.0240；car control917/0.2353/AP28.5065 vs SRCE841/0.2559/AP28.5320。**Table7跨数据集**：STF car FSHNet21/0.2573/AP10.5408→SRCE23/0.2521/6.8393，ped8/0.2355/19.5366→8/0.2441/20.3496；Waymo car57/0.2928/0.0000→73/0.3118/0.0290，ped31/0.1951/0.3910→36/0.1918/0.6721；IoU0.7 Waymo两类1–5-return目标检测0；STF天气子组极小（light fog+snow ped1v3；snow-only退化；rain仅4 sparse vehicles/3 pedestrians）。成本/局限：+9,088 params且runtime开销（附录forward-time；total params13,053,550）；主十类配置单seed、5-epoch单帧预算、自定义sparse AP、跨数据集稀疏子集小、无下游规划/车辆响应评估、天气/遮挡下context可能不可靠；未实测。
423. **SRCE 审计/caveat**：**paper-only无公开repo/代码/权重/数据**（GitHub标题检索0；论文/abs无代码URL；snapshot仅4元数据文件）；无代码/数据许可；nuScenes/Waymo/STF与FSHNet上游条款独立未下载；无GPU/CARLA/数据；感知-only非planner/动作/CARLA0.9.16闭环/S7 fixed-rig6V 1600×900+1LiDAR+5radar/S5 work-zone/LEAD；无6×2 waypoint；**S7/S5远距离稀疏LiDAR感知watchlist**（不改S7顺序/SafeDriveVLA fallback/S5教师路线）；未实测。

424. **个性化监督注视 DMS（arXiv 2612.20986v1，2026-12-13，12页/6图/6表，cs.HC主类/cs.RO，arXiv nonexclusive-distrib 1.0 + IEEE submission copyright-transfer notice，无venue；UT Austin；paper-only 无代码/数据/权重）**：车辆车道保持自动化（LKA）中人类监督注视的**个性化不确定性感知偏差检测**（human-automation safety monitor；非planner/CARLA环境）：5 个道路坐标注视指标（CCF/MSR/ORR/COV/DSE）；问卷偏相关+FDR 选驾驶员特定指标/权重构成 observed gaze model g_n(r,v)；物理启发 contextualized nominal baseline f_n(r,v)=α_n/r+β_n(v−v_th)^2/(r·tanh(k(v−v_th)))+γ_n(v−v_th)+δ_n（曲率半径r+车速v）；bootstrap ensembles 估计均值/方差传播到偏差 d_n(s)=g'_n(s)−f_n(s)，相对nominal baseline归一化；positive/nominal/negative区域概率+上下文先验（β=log(0.10/0.80)、λ0.80）+概率比证据累积（L_E10m/Δsref1m）+方向阈值H_pos17/H_neg25、边界因子ρ0.3/0.4、L_cont10m/L_acc15m/L_roll30m。固定基座模拟器 **12名持照驾驶员** LKA：nominal（40/50/60/70kph，55kph留出）、cyclist（40/55kph）、secondary平板Stroop/记忆（40/55kph）；基线normalized-residual/RBF-SVM(C=1)/IsolationForest(α0.05)；Table V matched/(B)55kph、Table VI消融。结果（未实测）：指标选择COV8/12、CCF/MSR/ORR各5/12、DSE3/12；Effort11/12、Physical/Frustration各8/12；nominal vs问卷PC1 平均**R²0.8000**（0.688–0.887，11/12>0.75）、RMSE0.951、MAE0.765；留出55kph agreement/margin 直道**0.976±0.057/0.114±0.157**、r30 0.992±0.029/0.489±0.163、r20 0.870±0.109/0.657±0.176、r10 0.733±0.125/0.875±0.344。总体：**24/24 cyclist+24/24 secondary** 全部检测；正常单元FP**3/84（3.6%）**；AUX预防性干预**13/14（92.9%）**（2FP+1 aux miss Participant1低频/无ADAS，1FP Participant4低频/低ADAS）。Table V(A)：vs residual normalFP **1/53 vs 18/53**、cyclist24/24 vs20/24、secondary24/24 vs6/24、AUX10/11 vs8/11；vs RBF-SVM **2/53 vs 24/53**、12/12 vs11/12、12/12 vs10/12、10/11 vs6/11；vs IF cyclist24/24 vs18/24、secondary24/24 vs15/24。Table V(B)55kph：Proposed3/27、12/12、12/12；Residual+persistence12/27、9/12、3/12；RBF-SVM17/27、11/12、10/12；IF13/27、10/12、8/12。Table VI消融：Proposed3/84、24/24、24/24、13/14；无context f_n 8/84、9/24、4/24、10/14；无evidence accumulation5/84、8/24、3/24、7/14；fixed uncertainty15/84、16/24、15/24、9/14；context-independent prior3/84、22/24、24/24、12/14。局限：仅固定基座模拟器/有限场景/未考虑天气摩擦交通密度；12驾驶员数据未发布；未实测。
425. **DMS 审计/caveat**：**paper-only无公开repo/代码/权重/数据**（GitHub标题检索0；无代码/数据URL；snapshot仅4元数据文件）；无代码/数据许可；12驾驶员模拟器注视数据未发布；无GPU/CARLA/模拟器数据；human-factors/DMS安全监视方法非planner/动作/CARLA0.9.16闭环/S7 fixed-rig6V/S5 work-zone/LEAD；无6×2 waypoint；**S7/S5 human-automation安全/驾驶员监督watchlist**（不改S7顺序/SafeDriveVLA fallback/S5教师路线）；未实测。
426. **AD as Physical AI Coach（arXiv 2612.14212v1，2026-12-09，7页/10图/2表，cs.HC主类/cs.RO，arXiv nonexclusive-distrib 1.0 + ©2026 IEEE personal-use notice，Published IEEE SMC 2026 DOI 10.1109/SMC63593.2026.11788824；Toyota Research Institute；paper-only 无代码/数据/权重）**：AD系统作为具身教学代理（physical AI coach）的人类受试试点（human-factors/驾驶技能学习；非AD规划器/CARLA环境）：改装自动驾驶 Toyota GR Yaris（200Hz OxTS RT3003 RTK-GPS/IMU、Intel Xeon E-2278GE RAVE ATC8110-F 运行 nonlinear MPC、dSPACE MicroAutoBox II、single-track Fiala Brush轮胎模型近摩擦极限、离线时间最优轨迹**26.8s** benchmark）；Fuji Speedway skidpad 封闭赛道3段（S1 0–165m、S2 165–330m、S3 330–494m）；**N=8（4/组）**汽车行业男性中等驾驶技能（非职业赛车）；Target 驾驶座10分钟AD ride-along（5圈+休息+5圈）vs Control 同长度AD视频；10分钟熟悉、初始正/反向各5圈、观察学习、立即评估5圈、≥30分钟休息、保留5圈+反向迁移5圈、NASA-TLX/Acceptance；仅描述性均值/SD，无推断统计。结果（未实测；描述趋势不作显著性声明）：Gap Closing Rate 立即评估 Target**11.95%±12.94** vs Control3.27%±20.25；保留**16.43%±19.70** vs8.21%±23.21；反向迁移**20.79%±15.50** vs12.98%±19.09。S1平均速度增幅Target+0.32±0.60 vs Control+0.26±0.38；S1峰值横向加速度Target+0.42±0.67 vs Control+0.06±0.30；S2/S3无有意义差异；轨迹G-weighted RMSE vs初始（探索）评估Target1.61±0.35 vs Control0.86±0.11、保留1.88±0.39 vs0.90±0.20；vs AD参考收敛评估Target1.71±0.17 vs Control2.04±0.15、保留2.06±0.45 vs2.10±0.34（临时适应非内化）；制动Target高强度尖峰近AD（300/400m），Control宽峰低峰。NASA-TLX总体Target12.71±2.07 vs Control9.79±3.03；Physical17.25±1.71 vs5.00±8.00；Mental13.75±4.57 vs16.50±3.11；Temporal12.00±5.16 vs7.50±5.26；Performance9.25±6.34 vs9.00±3.37；Effort16.50±2.65 vs15.00±2.58；Frustration7.50±3.00 vs5.75±2.99；Acceptance Satisfaction Target1.44±0.52 vs Control0.44±0.43、Usefulness1.35±0.55 vs1.25±0.30。开放式主题：G力/身体负荷信息反馈、理想赛车线、稳定可重复AD演示、驾驶座视角/光流。局限：N=8试点不做统计推断/不声称显著；全男性中等技能行业被试；保留仅约30分钟；单封闭赛道/高性能手动驾驶教育语境；未实测。
427. **AD Coach 审计/caveat**：**paper-only无公开repo/代码/权重/数据**（GitHub标题检索0；无代码/数据URL；snapshot仅4元数据文件）；无代码/数据许可；human-subject/车辆数据未发布；无GPU/CARLA/车辆数据；human-factors/AD教学试点非AD模型/规划器/动作/CARLA0.9.16闭环/S7 fixed-rig6V/S5 work-zone/LEAD；无6×2 waypoint；**S7/S5 human-factors/AD-as-teaching-agent watchlist**（不改S7顺序/SafeDriveVLA fallback/S5教师路线）；未实测。

428. **A Taxonomy of Remote Support Functions for Passenger Road Vehicle Fleets（arXiv 2612.13616v1，2026-12-08，21页/9表/3图，cs.HC主类/cs.CY/cs.RO，arXiv nonexclusive-distrib 1.0，无venue；WMG University of Warwick；paper-only无代码/权重，补充工作簿ancillary未下载）**：商用乘用车队远程人类支持功能定性分类法（非驾驶模型/规划器/CARLA环境）：三预定问题 Axis1 behavioural rule（agent做什么）/Axis2 neighbourhood（作用于谁/什么）/Axis3 interaction protocol（通过什么方式）；采用UAV任务层级/ABM结构描述替换（Nehme等，未建ABM）。**38情境清单（37 in scope**：通过远程感知支持商用乘用车队运行的人类agent；1按scoping rule排除）；**22 primary sources**四类（标准SAE J3016/ISO 22737/ISO 7856/AVSC-I-01-2024/BSI Flex 1886；法规Germany StVFernLV/Japan/China/UK/California等；运营商披露Waymo/Zoox/Cruise/Vay等；学术TRL PPR1012/Parr2024/Wolf2025等）对照AVSC-I-04-2023七项功能（Table1）显示命名/边界不一致与缺口。结果：**五类 M Monitoring / A Advisory / C Coordination / F Fleet Management / D Remote Driving**；sub-classes由声明原则形成（Table4；F flat；D含1 speculative shared partial control）；**七条 boundary rules**（Table5）；**十一条关系交互层**（Table6：9 work/authority transfers + co-activation + learning；5/11独立佐证）；预先声明命名规则的成对命名法；显式scoping/distinctness/falsification规则使分类可审计/可扩展。**Table7分布（37 in scope）**：M5（4 validated+1 extrapolated）、A11（7+4）、C8（7+1）、F6（4+2）、D6（4+1+1 speculative）、并发C&F1；合计 **27 validated / 9 extrapolated / 1 speculative**；Monitoring/Coordination最好，A/F/D最少（D四个Senate-corpus运营商不做，Vay主模式）。**Table9应用**：ATC式licence with ratings（M监视警觉/阈值/调参与上报；A退化传感器解释/权限边界/建议vs授权；C乘客/其他道路使用者/警察沟通/安全舒适；F服务状态记录/部署前提/软件回滚/禁用；D StVFernLV驾驶任务/比例/速度/延迟条件，endorsements full/partial/bounded）；培训课程/记录schema/实证报告约定；link budgets仅StVFernLV对Class D设数值延迟上限，ISO 7856通信性能仅低速。**六项局限**：抽样框架38非穷尽/A/F/D最少；分析者知AVSC框架；falsification未执行；五类依赖两项scope决定（排除workforce supervision与regulatory reporting，改线加第六类）；运营商实践仅公开披露/计划/协议未直接观察；截止日期法规仍在变化（StVFernLV2025-12生效、California2026-04修订、GTR2026-06通过）。未来：held-out评分者inter-rater/comprehensibility研究/与Table1方案共同能力问题比较/扩展其他运输域/机器可读ontology；未实测。
429. **Remote Support Taxonomy 审计/caveat**：**paper-only无公开repo/代码/权重**（GitHub标题检索0；无代码URL；snapshot仅4元数据文件）；无代码/数据许可；补充工作簿`Supplementary_material.xlsx`为arXiv ancillary file `/src/2612.13616v1/anc/Supplementary_material.xlsx`未下载；无GPU/CARLA/数据；定性human-factors/远程支持安全法规taxonomy非onboard planner/动作/CARLA0.9.16闭环/S7 fixed-rig6V/S5 work-zone/LEAD；无6×2 waypoint；**S7/S5 human-factors/远程支持安全与法规watchlist**（不改S7顺序/SafeDriveVLA fallback/S5教师路线）；未实测。
430. **BR-RoadDefects-GoPro / 自动道路状况评分（arXiv 2612.18544v1，2026-12-11，17页/4图/4表，cs.CV，arXiv nonexclusive-distrib 1.0，Submitted TRR无录用；Nova Rota do Oeste/UFMT；repo commit f0097da MIT code / Zenodo CC BY4.0 dataset）**：**动作相机路面病害检测/裂缝分割→巴西DNIT养护状况指数（ICM/IP）公里级评分**（道路基础设施感知；非AD规划器/CARLA环境）：GoPro Hero13 Black 1920×1080/240fps/Linear lens/关闭horizon lock与stabilization/1/1440s，引擎盖安装约1.22m/下倾22°，日间干燥60–80km/h/车距≥10m，GPS每5m抽帧；CVAT7受训实习生+工程师复核（18,631未复核帧丢弃；3,514重复帧保留一次）。**Table1数据集（按recording75/10/15）**：Detection train34,316图/135 recordings/2,053 potholes/25,955 patches/14,003 negatives；val4,529/29/274/2,060/2,866；test6,907/24/411/4,132/3,213；Crack seg train11,306/85/11,530 polygons/5,411 negatives；val2,348/22/2,809/1,001；test1,824/12/2,325/541；嵌套子集500/1,000/2,000/4,000/8,000；公开释放8,000训练子集+val+test（Zenodo CC BY4.0，其余不公开）。流程：YOLO26s+YOLO26m+RF-DETR Medium集成+水平翻转TTA+WBF（IoU0.55等权，阈值validation选）；YOLO26m-seg裂缝2,000图；平面路面**counting band** y−y_h=k/Z（相邻帧同物体底边对估计每recording y_h/k；近行0.92h到远行超出d=5m条带；梯形lane mask；底边落带计数；裂缝面积按像素道路面积权重Z³；validation阈值；模型裂缝面积<1.65%/km置零；两帧confirmation未采用；最终lane mask查看测试错误后向中心线收窄作**post hoc**并并列报告原mask/confirmation变体）。ICM DNIT Resolution6/2025-DIR：**ICM=0.70·IP+0.30·IC**；**IP=50·P(panelas)+30·P(remendos)+20·P(trincamento)**；IC=30·P(roçada)+20·P(drenagem)+25·P(sinal.vertical)+25·P(sinal.horizontal)；level bom0/regular0.25/ruim0.5/pessimo1（roçada无regular）；分类上限30 Bom/50 Regular/70 Ruim/∞ Péssimo。公里级测试：BR-364/MT km503–541双向10未参与训练/调参recordings，10,206帧每5m（200 frames/km），移除5近重复km，留1 recording5km开发counting rules，余**41 held-out km/9 recordings**测试（31 good/9 fair/1 poor；8 pothole，4.4 patch/km，1.8%裂缝面积）；人工同帧参考；MAE/bias/Pearson/class agreement/weighted Cohen kappa；bootstrap2,000按recording重采。结果（未实测）：**Table2学习曲线** Detection mAP50 0.468@500→**0.651@8,000**→0.645@34,316；3-seed均值8,000 **0.642**（0.631–0.651）vs34,316 **0.651**（0.645–0.656）；预规规则选N=8,000；pothole仍升、patch均值降0.696→0.671；crack mask AP50 **0.340@500→0.496@2,000**→~0.50@4k/8k→0.472@11,306，box AP50升至0.611。**Table3集成（8,000）** YOLO26m最佳单模型 **0.637**（pothole0.598/patch0.676）；三模型0.665；**+flip 0.678**（0.622/0.734）；+0.043 mAP50（bootstrap95%CI **+0.023 to +0.072**）。**Table4 41km最终规则** IP平均差 **6.6分（95%CI 4.0–9.4）**；类别一致 **88%**（weighted kappa **0.75**，post hoc修正后）；pothole/km **0.32 vs 0.17**（原0.34/0.20）、patch/km **4.88 vs 4.00**（原7.37/4.44）、裂缝面积 **2.07% vs 1.63%**（原2.40/1.80）；裂缝面积r=0.97；相同检测mask/confirmation下类别一致68–88%；1对象/km改patch等级/IP7.5分。**运行/跨相机**：RTX5000 Ada laptop约**146ms/frame**（YOLO26 34ms×2含flip+RF-DETR55ms+crack23ms；1,500测试帧不含加载）；200 frames/km≈**29s/km≈120km/h计算**；单YOLO26m+flip+crack≈57ms/frame；跨相机DNIT（854×480，14标注pothole）AP50 **0.002/0.008**，提高分辨率无帮助；300帧重标注F1 pothole0.66/patch0.70、frame kappa0.71/0.67，集成0.69/0.70接近人类一致（+0.02[−0.04,0.07]/0.00[−0.07,0.06]）。局限：单一特许路网/州/相机安装、多好路况少pothole、跨路/机构迁移未测；<8,000每尺寸一run/8,000与34,316三seed/固定预算；post hoc lane mask；参考同帧人工标注非独立现场调查；IC未评估；平路/固定相机假设；只公开8,000训练子集；未实测。
431. **BR-RoadDefects-GoPro 代码级审计/caveat**：repo `raoni-teixeira/br-roaddefects-gopro` commit `f0097dae34338f5edf4d3406ece3474948e09c7f`（2026-12-14，**MIT LICENSE**）；snapshot `code/`全量50文件/0.17MB；**38 Python/3,525行 AST通过**；**8 YAML配置解析通过**；纯Python `tests/test_index.py` **4/4通过**（BR365 IP20/IC50/ICM29 Bom非partial；Table1A阈值；roçada regular ValueError；无IC partial IP100/IC None/ICM70/parcial true/condicao_IP Péssimo）；requirements pin ultralytics8.4.166/rfdetr1.11.0等未安装；数据集Zenodo record24990106 **CC BY4.0未下载**；模型权重未包含；无torch/ultralytics/rfdetr/GPU/CARLA运行；上游YOLO/RF-DETR/Ultralytics条款独立未核验；道路/路面动作相机巡检感知与ICM评分非AD规划器/动作/CARLA0.9.16闭环/S7 fixed-rig6V/S5 work-zone/LEAD；无6×2 waypoint；**S7/S5道路基础设施/动作相机感知与数据集watchlist**（不改S7顺序/SafeDriveVLA fallback/S5教师路线）；未实测。

432. **M2Gaze（arXiv 2612.20092v1，2026-12-12，cs.CV，arXiv nonexclusive-distrib 1.0，无venue；Beijing Jiaotong University；代码级/CPU benchmark archive 审计）**：**座舱+道路 10 同步视角多乘员 3D 注视目标估计合成数据集/基准**（4 座舱+6 外部/道路；每乘员直接记录 gaze 方向、3D 目标位置及 2D 投影；19,800 gaze events、24 occupant identities、11 target categories、60 runs/3 groups；**identity-disjoint 3 折**每折 16 训练身份/8 留出身份 6,600 events 测试，seeds17/18/19；联合评估 2D relative error/IFR 与 3D relative error/OR/gaze angle）；M2GTE 参考基线 person/scene 表面候选→几何+外观学习 selector→3D 目标投影；guide CUDA12.8/C++17/Conda/torch2.10+5 冻结上游 backbones（UniGaze H/14 Joint、MoGe-3 ViT-L、DINOv3 ViT-S/16、SAM2.1 Hiera Tiny、Kornia LoFTR）+face-alignment。论文/项目页结果（未实测）：**Table1 M2GTE Rel2D0.061/0.040、IFR95.1%、Rel3D0.837/0.197、OR99.9%、angle6.148/3.654°** vs MVGT0.064/0.037、Rel3D1.116/0.435、angle7.632/3.749；M2GTE median rel3D 较 MVGT 低 **54.7%**；Oracle0.046/0.026/Rel3D0.120/0.064/angle4.729/2.347；GazeTR0.252/0.257 IFR25.8 Rel3D1.038/0.961 angle24.003/21.054、GaT0.184/0.155 51.4% 2.133/0.805 14.915/12.798、3DGazeNet0.206/0.182 53.1% 1.205/0.863 14.803/12.807、UG-X0.264/0.257 43.4% 0.982/0.921、UG-J0.186/0.164 64.4% 1.182/0.787、UG-J+MinAng0.191/0.164 77.9% 1.590/0.795。**Table4 3D 监督（3 seeds）** mean rel3D single-view2D1.869 vs multi-view2D1.620 vs direct3D**0.957**（direct3D −**40.9%** vs multi-view2D）。真实场景：MVGT mean normalized2D error **0.162** vs MVGT-C0.180；LBW 用 M2Gaze driver examples 微调 mean rel2D error **−23.4%**（matched protocol）。**车内 human-factors/多乘员 3D gaze 基准 watchlist；非 planner/CARLA0.9.16 闭环/S7 fixed-rig6V/S5 work-zone；无 6×2 waypoint**。
433. **M2Gaze 代码级审计/caveat**：repo **`Zixin-Ma/M2Gaze` commit `e13cc1a72bdec229ab3cc3a9f9d3ba401c7998c0`**（2026-12-15；GitHub API license **null**）；snapshot `code/` **70 文件/1.67MB**（全量 78 文件排除 8 张 webp 图）；**51 Python/8,426 行 AST 通过**；requirements torch>=2.5,<3/numpy>=1.26,<3/scipy>=1.13/opencv-python-headless>=4.10/PyYAML>=6/filelock>=3.13 核对；README/guides 核对；**无根 LICENSE**；README dataset badge **CC BY-NC 4.0（非商业）**、ModelScope `McCarthy/M2Gaze` 申请访问**未下载**、M2GTE 三折 checkpoints **TODO after paper acceptance** 未发布；5 冻结上游 backbones 未下载；gzip archive **cameras.json.gz 19,800 keys（19,797 truthy）、predictions.json.gz 19,785 子集**，每组 cameras 6,600、saved **6,595/6,596/6,594**（匹配 repo test expectations）；纯 numpy `benchmark/metrics.py` vector/distribution/score_view 基本用例通过；torch 未安装故 repo torch unittest 未跑；snapshot 无 .pt/.pth/.safetensors、无数据集图像/backbones/checkpoints/GPU/CARLA；guide 说明原 candidate/feature 文件不可得、full RGB training/eval 未验证，saved predictions 已对 Table1 验证（`evaluate.py --replay`）；Upstream UniGaze/MoGe/DINOv3/SAM2/Kornia LoFTR/face-alignment 条款独立未核验；**未实测训练/推理/S7/S5 迁移**。
434. **Tartan*（arXiv 2612.14077v1，2026-12-08，28页/12表/22图，cs.CV 主类/cs.RO，CC BY 4.0，无venue；CMU/KAIST/GIST/FieldAI/Bosch Research；paper/project-page 审计）**：**109 小时手持多模态感知数据集与基准**（非 AD planner/CARLA）：ZED X 双目 RGB；OSDome-128 128 线 dome LiDAR 10Hz；TI AWR1843AOPEVM 77GHz mmWave 雷达原始时域 I/Q + **continuous-chirp 1600Hz 3TX×4RX**（DCA1000EVM，512 samples/chirp）；双目 FLIR Boson+ 热成像 640×512 95°×74° 30Hz；双目 Prophesee EVK4 HD 事件 1280×720 83°×49° 24MEv/s 平均/325MEv/s 峰值；GQ7 GNSS/INS/IMU 100Hz；Jetson Orin 背包；三相机模态共用 12cm 基线双目；硬件时间同步（PTP/PPS/触发）/精确跨模态标定；22 操作员约 9 个月；train **84.4h（77.5%）**/test **21.3h（19.6%）**；indoor **22.7%**/outdoor **42.8%**/night **19.6%**/off-road **15.0%**；地理划分 train/test；规模为最大既有 raw radar time-signal/stereo thermal/stereo event 数据集的 **3.8×/23.1×/1.8×**（训练集 3.8×/4.8×/5× GRT/AnyThermal/GEP 原始训练数据）；SLAM 轨迹中位 **ATE RMSE 5.8cm**/旋转 **0.51°**（地图中位 ATE5.8/5.6cm；轨迹达 **4.8km**）；Fast-FoundationStereo 深度、VidEoMT/VIPSeg 124 类映射全景、人体姿态伪标签、经典雷达点云、部分序列地面激光扫描、人脸/车牌匿名化。结果（未实测）：**41 条 test traces 多模态里程计**（RTE/ATE/success；双目事件少丢跟踪但精度低、事件+RGB 更易丢、雷达-惯性较不一致；Table10 每环境数值）；**dense perception scaling** 幂律 **L∝D^(−α)，0.08≤α<0.16**；2%→100% 训练数据显著提升尤其 **radar**；低光 RGB/事件深度退化而 **radar/thermal 稳健**；雷达时间孔径/Doppler 分辨率约 **80ms（128 chirps）** 饱和。局限：宽角短距配置**不适用于长距/规划设置与恶劣天气（rain/snow/heavy fog）**；低分辨率单芯片 TI AWR1843AOP 雷达；手持平台非车载/无人机。项目页 `https://tartanstar.github.io/` 可访问但链接 GitHub **`RadarML/tartanstar` HTTP 404 Not Found/仓库检索 0**（2026-12-16）；论文脚注称 dataset **CC-BY 4.0**、SDK **MIT**，代码/SDK 未取得；数据集页未下载；snapshot 仅 4 元数据文件；**多模态感知数据 scaling watchlist；非 planner/CARLA0.9.16 闭环/S7 fixed-rig6V/S5 work-zone；无 6×2 waypoint；未实测**。
435. **Tartan*/M2Gaze 对 S7/S5 的共同边界**：两者均为**感知数据集/数据 scaling 或 benchmark 研究**，不提供 S7 fixed-rig6V 1600×900+1 LiDAR+5 radar 的 planner/6×2 输出，也不提供 CARLA 0.9.16 闭环、S5 work-zone 语义或 LEAD/CaRL 教师路线；Tartan* 为手持宽角短距 rig 且明确不覆盖长距/规划/恶劣天气，M2Gaze 为合成座舱+道路 gaze 基准且无根 LICENSE/数据集 CC BY-NC 4.0 非商业未下载/checkpoints 未发布；**均只进 watchlist，不改变 AlignDrive→SparseDriveV2→HiP-AD 顺序、SafeDriveVLA 单前视 fallback 或 S5 LEAD/CaRL 教师路线**。

436. **EventPilot（arXiv 2612.13599v1，2026-12-08，cs.CV，40页/21图/24表，arXiv nonexclusive-distrib 1.0，无venue；NUS/IPAL CNRS/CNRS@CREATE/ETIS CY Cergy；代码级/CPU scoring 审计）**：**事件相机动态驾驶推理与规划基准 + 单阶段事件 VLM/规划器**（非 CARLA 闭环）：**1,763,327 QA（1,474,822 train/288,505 test）、21 题型/6 驾驶闭环族、8 数据集**（真实 DSEC/DSEC-3DOD、M3ED、PEOD、DDD20、EvTTC、CoSEC；v2e 模拟 nuScenes、Argoverse2），物理/几何真值答案，序列级 train/test 分离，Clean/Real Adverse/Degraded 条件控制（eval.jsonl 4,608；test.jsonl 9,088；planning_test）。**EventPilot-VLM**：4 RGB 帧+同步事件；RVT 事件编码器+gated local event injection（当前帧视觉 token 位置局部事件+可学习 gate/centering）+每 50ms global temporal tokens；Qwen3.5-9B LoRA（视觉 encoder 冻结）单阶段训练；planning 变体轻量 6-waypoint regression head（0.5s 间隔）避免文本解码；3 YAML 配置（RGB+Event/Event-only/Planner），12,500 steps（planning6,250）、batch64、LoRA r64/alpha128、lr2e-4/6e-5/4e-4、bf16、rgb_degradation_probability0.3、no_ego_probability0.5、image_max_side768；Python3.11+CUDA12.8/flash-attn2.8.3.post1。结果（未实测）：**Table2 Clean/Real Adverse/Degraded/Test Avg：RGB+Event 72.6/71.4/69.5/68.4**；Event-only 69.3/66.2/69.0/64.4；RGB-only 70.7/65.7/61.6/64.8（事件增益 Clean+1.9/Degraded+7.9）；基线 Gemini3.8 Flash57.3/53.8/51.2/56.9、Qwen3.5-9B41.9/40.3/29.6/42.3、ReCogDrive36.7/40.2/32.4/37.1、EventGPT-Plus24.1/23.9/24.3/32.2、EvQA events34.5/32.7/32.4/42.8。**Table3 EventDrive**：events93.9/27.1/74.2/79.1/L2 1.62 vs EventDrive-VLM64.0/48.5/58.5/63.6/6.89；Event+frame96.6/77.3/75.2/84.3/1.28。**Table5 no-ego planning avg L2（Clean/Real Adverse/Degraded）**：nuScenes0.73/–/0.87、AV2 0.89/–/1.02、M3ED0.73/0.56/0.81、DDD20 3.83/4.90/3.53（RGB-only0.79/1.22、0.94/1.44、0.77/0.62/0.92、4.83/5.35/6.22）。Table S13 full72.6/71.4/69.5、half-schedule base67.4/65.8/62.4、w/o local injection62.4/63.1/57.8、w/o centering&gate51.9/49.0/50.3、w/o RVT pretraining62.4/60.2/56.2、w/o balanced data62.2/62.5/57.6；Table S14 unchanged72.6/71.4、removed50.0/51.0；Table S19 median single-GPU planning head113.3ms RGB/160.7ms EventPilot vs 文本解码3,761/3,756ms。**开放日志开环评测（非 CARLA 闭环/6×2）/仅前视/答案精度受源标注限制；event-camera VLM/benchmark watchlist**。
437. **EventPilot 代码级审计/caveat**：repo **`DylanOrange/EventPilot` commit `9592bb21a79922b2b6c453db14c441c19b5b3d97`**（2026-12-08，Initial release）；root LICENSE **Apache-2.0**；GitHub tree 69 entries/59 blobs/~3.6MB；snapshot `code/` **56 文件/0.53MB**（排除 3 张 PNG 资产）；**39 Python/6,719 行 AST 通过**（行数=换行数+1；wc -l 6,680）；**3 YAML 配置解析通过**；**6 dataprep JSON 解析通过**；纯 stdlib `eventpilot/scoring.py` 通过 parse_number/tolerance/choice/json/distance/time/trajectory/summarize 六族与 planning L2 合约测试；README/docs 核对 1,763,327 QA/1.8TB/4,608/9,088/checkpoints；torch 未安装故 model/train/eval 未跑；snapshot 无 .pt/.pth/.h5/.png；**HF 数据集 `dylanorange/EventPilot` 注释 CC BY-NC-SA 4.0 非商业、~1.8TB 未下载；派生媒体遵循 DSEC/M3ED/PEOD/DDD20/EvTTC/CoSEC/nuScenes/Argoverse2 源数据集研究许可；HF `dylanorange/EventPilot-models` 3 checkpoints 未下载/license 未核验；Qwen3.5-9B/RVT-B/v2e/E2VID 条款独立**；未实测训练/推理/延迟/S7/S5 迁移。
438. **SpikeFuser（arXiv 2612.00943v1，2026-12-01，cs.CV，PDF 23 页含补充=4主表+16附表/3主图+4补充图，CC BY 4.0，无venue；Drexel University ECE；paper-only，代码 URL 404）**：**脉冲相机-LiDAR 融合端到端驾驶策略 + controller-aware 自适应 ticks**（CARLA Longest6 闭环研究，非 S7/B2D）：TransFuser 多尺度融合/waypoint-to-PID 基础；前视 160×704+LiDAR BEV 256×256/0.125m 两高度 bin+target point；RegNet→174 tokens（5×22+8×8）→4 spiking fusion transformers（4 blocks/4 heads）→4 future waypoints GRU；辅助 CenterNet 检测/BEV 语义/深度/语义分割；PID10Hz，`v*=2||w0-w1||`、`b(v)=max(0.4,v/1.1)`、creep heuristic；I-LIF/整数/ternary/binary 神经元、BatchNorm 折叠、base-2/bit-shift attention；输入卷积和 waypoint GRU 实值。**Adaptive ticks**：T=4；冻结 backbone exit head K=2 预测 K-tick waypoints；path-tube 几何规则（CenterNet 车辆框中心 vs 速度相关距离，c0=4m、tr=0.5s、κ=6；PID 制动阈值）决定是否继续剩余 ticks；每帧独立无 hold；2 tick 检测头1.17mJ。训练 TransFuser 数据 **226k expert frames CARLA0.9.10 全部 8 镇**，41 epochs batch48 2 GPUs bf16，exit head 60 epochs；评测 **Longest6 36 routes（town1–6 密集交通/对抗/天气）×3 traffic seeds**，released TransFuser 同 pipeline CARLA0.9.10.1 unmodified leaderboard。结果（未实测）：**Table1 T=4 44.8±5.1 DS/80.5±5.6 RC/0.56±0.06 IS，ticks4.00，28.4mJ compute/32.7mJ compute+memory；adaptive 44.1±2.7/83.3±4.9/0.55±0.03，avg ticks2.76，20.6mJ(-27%)/23.6mJ†**；released TransFuser 42.0±4.4/81.2±4.2/0.55±0.07；reported single 42.51/91.01/0.46、ensemble3 47.30/93.38/0.50；配对108 runs vs released +2.8 DS CI[−5.0,+10.7]、−0.7 RC、碰撞1.58 vs1.97/km。**Table2 能量**：dense RegNetX 34.28G MAC/0 AC/**157.7mJ compute**（500.8 no-reuse）vs SpikeFuser 1.35G MAC/24.7G AC/**28.4mJ**（150.4 no-reuse）；ideal reuse 0.21× dense；no-reuse 优势5.5×→3.3×；fractional attention multiplication3.9mJ（14%）；integer-exponent 估计25.4mJ 未 profile 训练后 checkpoint；exact bit-shift 离线 loss0.6113 vs0.6116、fixed T=4 integer 44.5 DS std1.4 vs fractional44.8 std5.1（−0.3 DS CI[−6.7,+6.1]）RC89.2 vs80.5。**Adaptive 分析**：继续4ticks帧37.9%；catch 48,797 critical brake帧/108 runs **97.9%**；校准 missed-brake1.6%=4-tick；6/213 impact events early-exit caveat；配对 adaptive vs fixed −0.7 DS CI[−8.3,+7.1]不能排除7 DS损失；原生两tick 47.3 DS@14.8mJ vs adaptive44.1@20.6/fixed44.8@28.4；adaptive 优势特定冻结4-tick backbone；fine-tune 两 exit fixedK2 51.7 DS但改 backbone（6 routes T=4 75.9→50.6）。**链接 GitHub `Aref7792/Spikefuser` API HTTP 404/search 0（2026-12-16）；无代码/权重；能量为 operation-count/内存模型估计非神经形态硬件实测；输入卷积/GRU 实值；stop rule 相对4-tick决策非真值hazard、漏检不触发、无stop-sign头/无正式安全保证**；无 radar/6V/B2D/fixed-rig/S5；energy-aware inference/Longest6 watchlist；未实测。
439. **EventPilot/SpikeFuser 对 S7/S5 的共同边界**：EventPilot 是事件相机前视基准/事件 VLM 的开环日志规划，S7 fixed-rig6V 无事件相机、数据集 CC BY-NC-SA 4.0 非商业 ~1.8TB 未下载、checkpoints/RVT/Qwen3.5-9B 未下载、CUDA12.8/flash-attn 多卡；SpikeFuser 是 CARLA0.9.10/0.9.10.1 Longest6 前视相机+LiDAR 脉冲策略，无 radar/6V/B2D/fixed-rig/S5，代码链接 404 无权重，能量估计非硬件实测无正式安全保证；**两者均只进 S7/S5 watchlist，不改变 AlignDrive→SparseDriveV2→HiP-AD 顺序、SafeDriveVLA 单前视 fallback 或 S5 LEAD/CaRL 教师路线**。

440. **ConVeRT（arXiv 2612.04460v1，2026-12-02，cs.RO/cs.CV，10页/6表/3图，arXiv nonexclusive-distrib 1.0 + PDF ©2027 IEEE personal-use，无venue；UCF/LMU；paper-only 无代码）**：**离线冻结 VLM 约束提议 + 规则验证器 + PPO-Lagrangian 微调预训练 CaRL 特权 RL planner**（CARLA 0.9.16 闭环安全/天气研究）：离线 Qwen3.8-27B VLM 从 nuScenes 帧+度量事实选 6 速率约束（speed/TTC/headway/pedestrian clearance/accel/lateral accel）阈值 + 3 always-on（collision/road-departure/red-light）；规则验证器（安全下限/必需激活 TTC lead<60m、ped<30m、curvature>0.02m^-1/天气单调性/1s 检查）；库 **6,858 训练/1,468 验证 nuScenes 帧**；CARLA 每20Hz步检索+在线复核→costs，失败回退手写天气表；actor CaRL 10ch 特权 BEV+8 measurements；critics oracle BEV+19-d weather（training-only）；PPO-Lagrangian 1 reward+9 cost critics，乘子 `[0,Mi]` η0.05，caps10/1（消融1/6），H=1,200 steps；单V100每10⁶ CaRL decisions约7.5h，3 seeds；CARLA0.9.16 train Town01/02/03/10HD，eval Town05（fine-tune留出但CaRL预训练含Town05）/Town03/32 long routes~1.2km；天气 clear/rain/night/rain+night，rain轮胎摩擦×5/7、night50m cutoff。结果（未实测）：**reward-only B0 Town05红灯38%/Town03 23%/long60% vs CaRL≤2%**，Town05 succ0.69 vs0.68、coll0.18 vs0.27/km；cap1 约束组红灯≤5%、coll更低但succ低（B2 0.42/DS0.58/coll0.03/red0.02；M2 0.32/0.48/0.00/0.01）；**cap1/6 Table3 Town05 B2 0.67/0.73/0.23/0.11/2.9、M2 0.62/0.74/0.14/0.01/2.7**（Succ/DS/Coll/Red/Speed），Town03 0.60/0.67/0.17/0.11/3.6 vs0.58/0.67/0.08/0.02/3.2，long 0.29/0.41/0.41/0.27/4.2 vs0.23/0.48/0.22/0.07/3.4；pooled M2 21/141km=0.15/km vs B2 44/150km=0.29/km，但actor加天气输入后消失（B2 12/152km vs M2 18/137km），作者不归因VLM判断；Table5 验证器pass thinking off82.6/74.5% vs thinking on88.7/86.3%，拒绝17%/11%训练提议；M2在线回退22–25% decisions/~7%无近邻；Table6天气分项；乘子饱和/速率预算未达（M2 cap1/6 47–69 headway violation steps/episode vs允许~5，B2 ~120 speed steps vs~5）；局限：3 seeds描述无统计、缺同7特征规则/VLM无图对照、Town05预训练、两caps、oracle BEV/简化天气、验证器3时刻/回退未检查、nuScenes→CARLA迁移假设；**S7/S5 constrained-RL 安全/天气鲁棒性 watchlist 围绕 CaRL 教师；非 fixed-rig6V/6×2/B2D/S5 work-zone；无代码/权重/数据；未实测**。
441. **ConVeRT 审计/caveat**：abs/PDF 无代码/数据 URL；GitHub 标题检索 `ConVeRT Verifying Offline VLM Constraints Weather-Aware Driving` **0 匹配**（2026-12-16）；snapshot 仅4元数据文件；`test_convert_weather_contract.py` 静态检查通过；paper arXiv nonexclusive-distrib 1.0 + PDF 页脚 ©2027 IEEE personal-use notice（其他复用需 IEEE 许可）；CaRL/CARLA0.9.16/nuScenes/Qwen3.8-27B/Leaderboard2.0 条款独立；非 S7 fixed-rig6V 传感器/6×2/控制器/S5 work-zone/LEAD；无 GPU/CARLA/训练复现。
442. **NoMaD Obstacle Avoidance（arXiv 2612.14329v1，2026-12-09，cs.RO/cs.CV，CC BY 4.0，无venue；University of Waterloo；paper-only 无代码；HTML 全文解析6表I–VI/5图，PDF部分）**：**NoMaD goal-conditioned 视觉导航 diffusion policy 避障改进**（CARLA闭环实验，非AD fixed-rig planner）：4连续RGB+goal image→observation tokens c_{t-3}..c_t + goal-fusion token c_g；baseline z=1/5(sum4 obs+c_g)，采样8候选；**training-free** `z_ours=1/6(sum4 obs+2c_g)` goal-fusion权重加倍；分析 onset early CNN29.46m→observation token19.70m、位置准确率 early block2 85.19%/middle78.52%、障碍区域特征放大0/9；**expert-guided** hybrid expert NoMaD+Depth Anything V2+safety filtering+Hybrid A*+MPPI 仅在 Town10HD_Opt 收集成功演示176 episodes/66,279 windows（V2 58ep/21,967 + V3 118ep/44,312），train57,912/153ep val8,367/23ep（含held-out V3几何）；**diffusion-only**3.85M lr1e-5 encoders/Transformer冻结 best epoch3/6 valMSE0.001519；**encoder-only**15.18M lr1e-6 diffusion head冻结 best epoch10/10 valMSE0.001527；batch8 clip1.0；测试仅原NoMaD PD controller。结果（未实测）：**Table4 Town03/04/05 training-free 16/81(19.8%)→34/81(42.0%)**（29.6→66.7%、14.8→18.5%、14.8→40.7%）；**Table5 Town10HD_Opt 60 trials** original 6/60(10.0%)、diffusion-only 44/60(73.3%)、encoder-only 47/60(78.3%)（小障碍80% vs30%，中/大80/75% vs95/95%）；**Table6 Town04/Town05/overall** original26.7/3.3/**15.0%**、training-free36.7/43.3/**40.0%**、encoder fine-tune50.0/66.7/**58.3%**、hybrid expert90.0/76.7/**83.3%**；局限：FOV/障碍尺寸tradeoff、中等障碍难、深度错误影响安全评估/专家数据、仅两CARLA town固定障碍位置未知泛化未测、CARLA版本未说明；非 fixed-rig6V/radar/6×2 planner/S5 work-zone；避障/导航 watchlist；未实测。
443. **NoMaD Obstacle 审计/caveat**：abs/HTML 无代码/数据/项目URL；GitHub 标题/作者检索 **0 匹配**（2026-12-16）；snapshot 仅4元数据文件；`test_nomad_obstacle_contract.py` 静态检查通过；paper CC BY4.0；NoMaD/CARLA-tuned checkpoint/Depth Anything V2/Hybrid A*/MPPI/CARLA 条款独立；CARLA 版本未说明；无代码/权重/演示；无本地 GPU/CARLA；**ConVeRT 与 NoMaD Obstacle 均只进 S7/S5 watchlist，不改变 AlignDrive→SparseDriveV2→HiP-AD 顺序、SafeDriveVLA 单前视 fallback 或 S5 LEAD/CaRL 教师路线**。

444. **SirenScene（arXiv 2612.06567v1，2026-12-03，cs.CV，26页/6图/17表，arXiv nonexclusive-distrib 1.0，无venue；RIT/CVS Health/NYU/Univ Macau/CityU HK；paper-only 无代码）**：**紧急车辆（EMV）场景视频世界模型评估基准/协议**（非AD planner/CARLA闭环）：8 CARLA场景 S1–S8（Town10HD/Town01/Town05/Town04/Town02；ambulance/fire truck moving/stationary；dashcam V1+elevated chase V2；条件 L0无EMV/L1信号关/L2 lights/L3 lights+siren，L1–L3共享首帧仅提示信号描述不同；45首帧/58配置；10开源I2V模型×2 seeds=**1,160视频**4.0–7.9s）。评测：已知CARLA地图/标定做**map-grounded轨迹重建**（GT-seeded SAM2、Metric3D、DROID-SLAM、CenterTrack、Kalman/RTS、SegFormer、BEV odometry、CLIP+HSV）；affected vehicles 由初始车道图定义（D=50m主）；三维度分开：visual plausibility（presence/identity/lights规则）、traffic realism（strict yielding/timing/lane clearance）、physical consistency（collision/interpenetration/coverage）；配对 Δ_light/Δ_siren|light/Δ_activation cluster-bootstrap CI；验证78 scripted CARLA clips/270 vehicles（84% onset within0.75s）、15对正对照、SUMO-CARLA参考102+75。结果（未实测）：**chase pooled strict yielding L0 0.082/L1 0.087/L2 0.097/L3 0.084；scripted CARLA参考0.33 [0.20,0.46]；Δ_activation=-0.004（95%CI [-0.026,+0.017]）**；L2−L1/L3−L2及每模型L3−L1 chase区间均含0；condition compliance0.30–0.72；L3响应0.5–3.0s **4–27%** vs参考51%；5模型25–50%车辆减速不让道；最后1s 30m清空 **7–57%** vs51%；EMV presence≥85%/identity≥70%，L3 flashing **14%** LTX-2.5/Wan2.2 A14B vs **100%** Cosmos-Predict2，L1 off Cosmos-Predict2 33%；物理flag 3碰撞（LTX-2.5/SkyReels14B/Wan2.2 TI2V-5B）+2穿透（CogVideoX-5B）；覆盖率下界27/340=0.079 Δ_cov0.000 [-0.025,+0.016]；第三seed Δ−0.006；dashcam Δ−0.015（仅CogVideoX-5B −0.09排除0）；evaluator中位 **586s/视频** RTX PRO6000（重建477s含Metric3D313s/评分106s），生成4.5–57min/clip VRAM19–73GB；失败模式信号遗漏/幻觉/身份失败/漏让行/堵塞减速/穿透；**world-model eval/紧急车辆安全场景watchlist；非planner/CARLA0.9.16闭环/S7 fixed-rig6V/S5 work-zone；未实测**。
445. **SirenScene 审计/caveat**：abs/HTML/PDF无代码/数据/项目URL（PDF提“released code”但无链接）；GitHub检索 **0匹配**（2026-12-16）；snapshot仅4元数据文件；`test_sirenscene_contract.py` 静态检查通过；paper arXiv nonexclusive-distrib 1.0；10外部开源视频模型/CARLA/SUMO/SAM2/Metric3D/DROID-SLAM/CenterTrack/SegFormer/CLIP条款独立；无声视频警笛仅文本；重建/深度/身份/覆盖率验证caveat；10模型生成需19–73GB GPU/4.5–57min/clip；无本地GPU/CARLA/生成/数据/权重；非S7/S5资产。
446. **proLearner（arXiv 2612.07925v1，2026-12-04，cs.RO，8页/10图/3主表，CC BY 4.0，无venue；NYU Tandon ASAS/UF/General Autonomy/Rutgers；paper-only无代码）**：**安全RL敏捷特技车辆控制框架**（CARLA+真实G-Mini，非固定rig城市AD planner）：CMDP+最大熵SAC；状态z=[x,y,psi,v,w]；控制u=[steeringδ, throttleθ, service brake b_f, gated handbrake b] @50Hz（γ0.997/τ0.002）；单轨自行车+摩擦圆+摩擦带μ∈[μ_L,μ_H]；稳定包络E_v外允许短时不稳定但安全SUS偏移，前提可恢复不进入不可逆失效集F；LLM将教练指令编译成近最优WC-safe动作带{A_pro^(k)}，actor截断于动作带；Theorem1样本效率界K≤(ε_pro+ℓ_V D_pro)/η；Assumption2 WC安全带一步可达集所有μ留安全集；接受前WC轮胎-路面认证，超摩擦带重认证；5阶段E1 free-space drift/rotate→E2 slot loose→tight→E3 tight refine→E4 robustness/singularity→E5 sim-to-real-to-sim，仅模型迁移；SAC拉格朗日CMDP约束；50-episode窗口成功≥80%过关；质量随机化±4%；180°入5.5m车位（车长3.81m）；真车G-Mini Mini Cooper S（车顶感知/刹车油门执行器/模块转向机器人）。结果（未实测）：**Table II 180° E1 vs E3 success68%（last100 99%）vs92%（last300 100%），pos0.47 vs0.28m，heading3.6 vs2.2°，peak side-slip30 vs53°**（<63° committed-drift）；紧车位中位终距0.26m（门0.68m）航向门5°；**Table III** 180° μ0.96 50%/0.97 63%/0.98 97%/0.99 97%/1.00 100%/1.01 97%/1.02 100%/1.03 83%/1.04 60%/noisy81%，90° μ0.95 78%/1.00 100%/1.05 68%；中段180° μ[0.98,1.02]≥97%；abstract **held-out90°100%（50 trials nominal）、clean180°~83%摩擦扫描、训练~92% success 0.28m/2.2° in5.5m slot**；真车G-Mini 90°~15m/s peak lat~10m/s² yaw~83°/s；局限无匹配基线（绝对性能）、E5后sim2real残差、教练/LLM动作带非演示学习、课程停滞、真车90°仅一平台、保证仅μ∈[μ_L,μ_H]内；**safe-RL/agile-control watchlist；非S7 fixed-rig6V/6×2/radar/B2D/S5 work-zone；未实测**。
447. **proLearner 审计/caveat，及 SirenScene/proLearner 共同边界**：proLearner abs/HTML无代码/数据/项目URL，GitHub检索 **0匹配**（2026-12-16）；snapshot仅4元数据文件；`test_prolearner_contract.py` 通过；paper CC BY4.0；CARLA/G-Mini/LLM/轮胎模型条款独立；CARLA版本未说明；无本地GPU/CARLA/实车；**SirenScene/proLearner 均只进 S7/S5 watchlist，不改变 AlignDrive→SparseDriveV2→HiP-AD 顺序、SafeDriveVLA 单前视 fallback 或 S5 LEAD/CaRL 教师路线**。

448. **ODSE（arXiv 2612.16215v1，2026-12-10，cs.LG，Preprint 22页/15表/11图，arXiv nonexclusive-distrib 1.0，无venue；UTokyo/Alberta；paper-only 无代码）**：**结果导向状态评估 ODSE + PBRS 奖励塑形**（非新 planner/环境）：参考agent在CARLA **VLM-RL benchmark**（Stable-Baselines3+CARLA **0.9.13**，5 town/20 autopilot vehicles，随机路线；episode碰撞/静止>90s/偏离中心线>3m终止；成功累计3000m可含多路线，SR单路线成功率）收集轨迹；终端结果±1赋给每个访问状态；Transformer+MLP memory回归从状态预测终端分（理论ODSE V(s)=含该状态episode终端分均值，learned kNN聚合）；PBRS potential-difference塑形ε=0.5，中间项稠密引导、折扣回报望远镜消去只留显式outcome项。Q1 预训练vanilla PPO/SAC各采5×10⁵ steps轨迹训两个ODSE memory（一次训练共享），Town2训1×10⁶ steps×3 seeds同budget；Q2 SAC backbone对比ChatScene/REvolve/LORD/VLM-RL；指标final10% training均值±std3seeds：AS/RC/TD/CR/CS/SR。结果（未实测）：**Table6 MEM-SAC AS17.53±0.18/RC3.41±0.17/TD1369.75±37.60/CR0.84±0.02/CS4.59±0.92/SR0.784±0.021**；SAC18.62±0.50/2.36±0.22/877.40±84.64/0.94±0.04/3.61±0.62/0.685±0.015；PPO16.27±0.04/0.20±0.04/19.72±2.45/0.08±0.04/10.63±1.40/0.004±0.001；MEM-PPO18.60±0.13/1.53±0.03/539.59±22.05/0.99±0.00/3.88±0.25/0.518±0.012；ChatScene16.60±0.13/1.86±0.09/621.48±18.92/0.74±0.10/8.81±0.13/0.567±0.011；REvolve17.77±0.01/1.17±0.11/343.04±32.52/0.73±0.06/9.01±0.41/0.418±0.021；VLM-RL18.59±0.63/3.15±0.36/1183.94±133.83/0.79±0.06/2.34±0.40/0.744±0.022；LORD18.30±1.74/2.14±0.09/766.30±41.28/0.92±0.00/8.71±2.18/0.610±0.006。MEM-SAC最高SR78.4%/RC3.41/TD1369.75m vs VLM-RL74.4%/3.15/1183.94m；CR0.84高于VLM-RL0.79/Revolve0.73/ChatScene0.74但低于SAC0.94；CS4.59低于LORD8.71/ChatScene8.81/Revolve9.01（VLM-RL CS2.34更低）。**Table7** Vanilla_Local SR0.685/RC2.36/TD877.40；ODSE direct SR0.570/RC1.91/TD678.59（反降）；PBRS_ODSE0.784/3.41/1369.75；Sparse0.494；PBRS_Sparse0.578。**Table8** ZT-SAC SR0.699/CR0.70/RC2.30；TO-SAC0.656/CR0.81/RC2.01；MEM-SAC0.784/CR0.84。**Table9** MEM-ChatScene SR0.691±0.103/TD1025.95 vs ChatScene0.567/621.48；MEM-Sparse坍缩 AS0.05/SR0。**Table10** SAC-ref SR0.784、PPO-ref0.761、ChatScene-ref0.741、VLM-RL-ref0.723（PPO参考训练SR0.4%/评测8%仍得SR76.1%）。**Table2 跨town零样本** Town1–5 SR0.97/0.79/0.89/0.68/0.81、RC0.99/0.95/0.92/0.81/0.92、CR0.03/0.21/0.11/0.32/0.19。局限：仅单一CARLA0.9.13 VLM-RL benchmark、无真实世界；训练动力学未完全理解；sparse reward坍缩；CR tradeoff；**RL reward-design/结果监督塑形 watchlist；非planner/CARLA0.9.16闭环/S7 fixed-rig6V/6×2/B2D0.0.4/S5 work-zone；未实测**。
449. **ODSE 审计/caveat**：abs/PDF/HTML无代码/数据/项目URL；GitHub检索 **0匹配**（2026-12-16）；snapshot仅4元数据文件；`test_odse_contract.py` 静态检查通过；paper arXiv nonexclusive-distrib 1.0；VLM-RL benchmark/CARLA0.9.13/Stable-Baselines3/ChatScene/REvolve/LORD/VLM-RL条款独立；无代码/权重/数据；无本地GPU/CARLA/训练；非S7/S5资产。
450. **Taming Uncertainty（arXiv 2612.19361v1，2026-12-11，cs.SE，accepted manuscript 12页/10图/1表，2025 IEEE ICST DOI 10.1109/ICST62969.2025.10989034，arXiv nonexclusive-distrib 1.0 + PDF ©2025 IEEE personal-use；DENSO AUTOMOTIVE/AIT；paper-only 无代码）**：**基于敏感性分析驯服场景测试参数不确定性的关键场景生成方法**（非AD planner/模型/环境）：参考SBT falsification（Scenic逻辑场景+STL→VerifAI采样→CARLA→RTAMT RSS关键性）；显式（搜索控制）vs隐式（未指定随机采样；CARLA基础场景>60参数，4常量/7显式）vs仿真器非确定性（不在范围）；Halton探索Base→**Information Gain敏感性分析**（kNN估计）→固定高影响隐式参数 Constrained Imp→显式IG→固定低影响显式参数 Constrained Imp&Exp；highway cut-out三车场景（ego/lead/parked；RSS STL；显式速度/制动时长/距离，隐式停放车朝向/尺寸/车型）；采样器Halton/CE/GLIS Explore(α=δ=15)/GLIS Exploit(α=0.1,δ=0.5)；4策略×3变体×n=10 repeats×100 sims=**120 runs**（~10s/sim，~**33.3h** RTX3080/i7/32GB）；指标%critical、归一化Shannon diversity J、Mann-Whitney U α0.05、A12 effect size。结果（未实测）：Base影响RSS前10参数仅**2显式+8隐式**；RQ1 Base vs Constrained Imp Halton~**16%** vs显著更低（p<0.05 large）、GLIS Explore~**19%** vs显著更低（p<0.05 large）、CE~**24%** vs略低（p=0.437 small）且高于Halton/GLIS Explore（p<0.05 large）、**GLIS Exploit Constrained Imp~34%** vs Base略升（p=0.10 large；Base vs CE p=0.132 medium）；多样性所有采样器下降，Constrained Imp中CE平均多样性高于Halton；RQ2 Imp&Exp GLIS Exploit **34%→17%**（p<0.05 large）、CE/GLIS Explore不变（p>0.65 negligible）、CE略优于GLIS Exploit（p=0.32 small）、利用型>探索型（p≤0.006 large）；多样性进一步降低/差距缩小；威胁简单常数固定/10次重复/单一highway cut-out/三采样器/CARLA随机非确定性未控；**scenario-based testing/关键场景生成 watchlist；非planner/CARLA0.9.16闭环/S7 fixed-rig6V/6×2/B2D/S5 work-zone；未实测**。
451. **Taming Uncertainty 审计/caveat，及 ODSE/Taming Uncertainty 共同边界**：Taming abs/HTML/PDF无代码/数据/项目URL，GitHub标题检索 **0匹配**（2026-12-16）；snapshot仅4元数据文件；`test_taming_uncertainty_contract.py`通过；paper arXiv nonexclusive + PDF ©2025 IEEE personal-use；ICST 2025 DOI；Scenic/VerifAI/CARLA/RTAMT/GLIS条款独立；CARLA版本未说明；无本地GPU/CARLA；**ODSE与Taming Uncertainty均只进S7/S5 watchlist，不改变 AlignDrive→SparseDriveV2→HiP-AD 顺序、SafeDriveVLA 单前视 fallback 或 S5 LEAD/CaRL 教师路线**。

## 4. 未做 / 待办

| 优先级 | 事项 | 说明 | 需要 GPU/CARLA？ |
|---|---|---|---|
| P0 | S5 场景语义验证 | **按 obstacle side 分流**：obstacle=left 注册 name=`InvadingTurn` 的 `ActiveScenario`（`extra_meta` 必带 `first_cone`/`last_cone`/`offset`/`obstacles`，固定右移）；obstacle=right（S5-0007/0023）用 `ConstructionObstacle` + `direction="right"`；S5 props 类型 patch（distance + CONSTRUCTION_MESHES）与目标速度分支已做 CPU 集成校验；**城市限速目标速度是 6.75（25–40m），不是 10.0**；运行时打印 speed_limit/distance/target speed | 是，需与主训练串行 |
| P0 | LEAD expert 最小 harness | fixed-rig 记录、expert.jsonl；`InvadingTurn` 看 memory/route 几何，`ConstructionObstacle` 看 `changed_route`；`ActiveScenario` 构造已按源码核对 | 是 |
| P0 | PDM-Lite sanity check | PDM-Lite 支持 `InvadingTurn` tuple（left）/ `ConstructionObstacle` tuple（right）；项目内已有 cone sidecar + `shift_route_for_invading_turn()`（left）；若走 tuple 用 carla_garage `scenario_runner_autopilot` | 是 |
| P0 | S5 scenario type bridge | **S5 runtime 是 `S5BatchTemporaryLaneShift`**；LEAD：left 注册 `InvadingTurn`，right 用 `ConstructionObstacle`；PDM-Lite：left 用 `InvadingTurn` tuple 或 cone sidecar，right 用 `ConstructionObstacle` tuple | 是 |
| P1 | SimLingo-Base adapter 草案 | **输出/输入形状均已 CPU 检查**：10×2 speed wps→6×2；底部 30% 裁剪 + dynamic preprocess → 2 张 896×448。硬 blocker 是 FOV 64.56 vs 110，resize 无法解决；需 fine-tune/换相机 | 否（先 CPU；fine-tune 需 GPU） |
| P1 | ORION 兼容性清单 | **静态已完成**：相机布局接近、标定矩阵/`bev`/依赖已列；下一步 FP16 单帧显存/延迟 smoke | 是（3090） |
| P1 | MindDrive 3B 兼容性/推理 | **静态已完成**；下一步 3B 权重加载 + FP16 单帧显存/延迟/标定替换 smoke | 是（3090） |
| P1 | SparseDriveV2 6V 适配 | **静态已完成 / readiness conditional**：B2D 89.15/70.00；**license surface 已审计**：B2D 代码 MIT（=upstream SparseDrive MIT）、main Apache、HF 权重无声明；标定包 `sparsedrivev2_fixed_rig_calib.json` 已生成；`bev` 仅可视化，no-BEV patch 已通过 CPU/AST 校验；输出适配、6V 相机包、`ModelInputWithCameras` wrapper、`ModelInputCameras` 子类字段、6V pipeline smoke、remote base64 `cameras` envelope、fixed-rig 预处理/轴系、按 name 分派/相机顺序、checkpoint 846 MiB/sha 盘点、6V cameras HTTP loopback、相机 x 轴几何（全 6 路，不翻图）、输出→controller 集成、B2D 磁盘预算（0.0.4 386.84 GiB routes + 2.93 GiB maps）、0.0.4 训练/val route key 重叠（0.0.4 val 0，旧 220 19）、SparseDriveV2 CARLA 推理资产子集（0.862 GiB，非全 repo 5.85 GiB）均已通过 CPU 校验；剩余权重 license 确认、正式 service `cameras` 解码接线、真实图像 sign smoke、FOV 分布、真实投影/CARLA smoke | 是（3090/CARLA） |
| P1 | AlignDrive 6V 适配 | **静态已完成 / readiness primary**：B2D 89.07/73.18，MIT；6V 1600×900 FOV70/110 + LiDAR pose；输出 15×2 @5Hz，adapter 已通过 CPU 校验；环境需独立 Python3.8/torch1.13+cu116/flash-attn2.3.2（wheel 已核）；**预处理已核对**：`resize_scale=1` → pipeline 0.4 → 640×352，K×0.4+crop8，不能复用 SparseDriveV2 的 0.44/704×384；**按 name 分派/相机顺序**、**HTTP loopback**、**输出→controller 集成** 已通过 CPU 校验；fixed-rig FOV/K/位置不同；checkpoint Google Drive size/哈希当前取不到；VRAM/延迟未实测 | 是（3090/CARLA） |
| P2 | HiP-AD 6V 备用 | **静态已完成 / readiness hold**：B2D 86.77/69.09，Apache-2.0；6V FOV70/110，无 LiDAR/radar；**预处理已核对**：4×4 `LIDAR2IMG = CAM2IMG @ LIDAR2CAM`（标准不转置）→ 640×352（pipeline 0.4+crop8）；当前 K+3×4 bundle 可反解 lidar2cam；**相机顺序**是 `FRONT, FRONT_LEFT, FRONT_RIGHT, ...`，与 fixed-rig 相反，必须按 name 重排；**HTTP loopback**、**输出→controller 集成** 已通过 CPU 校验；输出 6×2 @5Hz（1.2s）+ 2m spatial；adapter 已通过 CPU 校验（前 1.2s 插值 + 后 1.8s 外推）；checkpoint 1119.2 MiB/sha 已盘点；**环境：FA2.7 无 torch1.13 wheel + FA 是 import-time 硬依赖；FA2.3.2 cu117/torch1.13 wheel 是 API 级 fallback，需 smoke** | 是（3090/CARLA） |
| P1 | S7 6V 环境矩阵 | SparseDriveV2 / AlignDrive / HiP-AD 三套 torch/CUDA/FlashAttention 不兼容；共同 Python3.8/CARLA0.9.15/mmcv1.7.1/mmdet2.28.2；必须一模型一 env | 是（部署） |
| P3 | Hydra-NeXt watchlist | ICCV 2025，B2D 73.9/50.0；6V 无 LiDAR/radar；输出 6×2+15×2+控制类；**CC BY-NC-ND 4.0**，非商业/禁衍生 | 否（license/低分） |
| P3 | DriveSuprim watchlist | AAAI 2026，Apache-2.0；NAVSIM PDMS 93.5/EPDMS 87.1；论文 B2D 83.02/60.00，但仓库只有 NAVSIM，无 B2D agent/checkpoint | 否（无 B2D 代码） |
| P3 | ReCogDrive watchlist | ICLR 2026，Apache-2.0；2B/8B VLM + diffusion + DiffGRPO；NAVSIM 90.8/90.4；论文 B2D 71.36/45.45，但 B2D 管线 **unreleased** | 否（无 B2D 管线） |
| P1 | B2D 0.0.4 路线固定 | **静态已完成**：0.0.4 val 与旧 220 仅 2/220 重叠；Dev10 全部属于旧 220（0/10 在 0.0.4）；所有 S7 对比必须固定 XML，Dev10 不能替代 0.0.4；maps 已补预算（331.36/404.45/721.13 GiB）且 NPZ 抽样为单 `arr.npy`/Town13 ZIP64；Town01 `arr` object (98,2)，0.0.4 去重 −19.2% segments/−34.6% points；0.0.4 median route 长度 +23.9%，总里程 +4.1% | 否（先静态/评测协议） |
| P2 | Bench2Drive-Speed 接入 | **静态已完成**：target speed/overtake 接口、route speed plan、CC-BY-NC-ND；S7 `ModelInput` 缺 target_speed/overtake，需扩展 | 否（接口扩展先 CPU） |
| P1 | S7 FOV 分布 | **静态已完成**：SafeDriveVLA/SimLingo 110° vs fixed-rig 64.56°（2.26×）；SparseDriveV2/ORION 70°（1.11×）；后视 110° vs 89.34°（1.44×）；resize 不能加宽 | 否（先静态；fine-tune 需 GPU） |
| P2 | CaRL 0.9.16 移植清单 | **静态已完成**：训练栈依赖 `NextRoute`/3 参数 setup/`--gym_port`，官方 0.9.16 不兼容；eval-only 可试，需 patch `route_index`；建议隔离 0.9.15 采集 | 否（静态完成） |
| P2 | LEAD/TFv6 微调可行性 | **静态已完成**：sensor gap 2L/4R vs 1L/5R；训练 batch64/31 epochs/bf16/compile，4×H100；3090 batch proxy≈4.8，31×8,930 route-epochs，不适合全量微调；S5 教师不受影响 | 否（静态完成；全量训练需 H100） |
| P3 | InterFuser/TransFuser++ 旧栈移植 | 仅 baseline，不优先 | 否 |
| P3 | LinkVLA watchlist | B2D 91.01/74.55，单前视，C2F 48ms（不含 CoT）；**无官方代码/权重**，等发布 | 否（等发布） |
| P3 | BLUE watchlist | B2D 90.58/76.18，单前视 SimLingo + 0.11M gate，2.54× 加速；**代码/权重未发布**，等发布 | 否（等发布） |
| P3 | GraphPilot watchlist | SimLingo SG10 训练时 scene graph，测试零开销；B2D 87.4→88.9；Apache-2.0；需 fine-tune + CARLA scene graph | 否（训练增强，需 GPU） |
| P3 | SpaceDrive watchlist | CVPR 2026，MIT，7B VLM；B2D **论文 DS 78.02**；公开仓库只有 nuScenes 开环，无 B2D agent | 否（等 B2D agent） |
| P3 | BEVDriver watchlist | IROS 2025，Apache-2.0；CARLA 0.9.10.1 + LangAuto；4V FOV100 + 1 LiDAR；Llama-7B | 否（旧 CARLA/非 B2D） |
| P3 | MemoryDrivoR watchlist | NeurIPS 2026，AGPL-3.0；B2D DS 34.7/SR 9.5；4V FOV70/110；310MB ckpt + 22.2GB memory bank；审计基线 | 否（license/低分/记忆库） |
| P3 | GeRo watchlist | NeurIPS 2026，**CC BY-NC-ND 4.0**；GeRo (ORION) B2D 81.9/60.1，rollout 85.7/63.9；延迟 0.306→0.940 s/frame（3.1×）；无公开代码/权重 | 否（paper-only/延迟/license） |
| P3 | DeLL watchlist | ECCV 2026，MIT；B2D full-data 86.86/68.63；1V 1024×512 FOV110 + LiDAR（0,0,2.5,yaw -90）；论文 1.69GB/26.29ms；无最终 checkpoint | 否（1V+LiDAR/无权重/需重训） |
| P3 | LVDrive watchlist | arXiv 2605.22089；camera-only VLA，ORION stage-1；B2D 80.71/58.26；训练 32×H20；无公开代码/权重 | 否（paper-only/低分/无权重） |
| P3 | OpenDriveVLA watchlist | AAAI 2026，Apache-2.0；0.5B checkpoint 1.466GB；nuScenes 开环，无 CARLA/B2D；训练脚本未发布 | 否（仅 nuScenes 开环） |
| P3 | Bench2Drive-Plan reference | arXiv 2611.38920；CC BY-NC-ND 4.0；五特权 planner 基线；自定义 50-route v0.0.3 split；无权重；结果不可与 220 横比；MapStore 与 Town01 map `arr` schema 兼容（未跑几何组装） | 否（license/特权输入/非部署） |
| P3 | GWMDriveVLA reference | arXiv 2611.40897；框架 Apache-2.0；B2D 闭环仅 UniDriveVLA 2B Stage-3 + 旧 220 + CARLA 0.9.15；MindDrive 仅离线；无权重；组件 license 混合 | 否（非单模型/旧 220/license 混合） |
| P3 | GeoAuto watchlist | arXiv 2612.15210；Qwen3-VL-2B；544×960 surround views；output-level geometry；B2D 79.69/50.91（official 220，未 pin）；无 code/weights | 否（无权重/低于 primary） |
| P3 | CurbDrive reference | arXiv 2612.01597；Orion-Lite 安全 plug-in；B2D 78.34→82.49；+0.995% params/+2.32% latency；code/weights 未发布；base license 未声明 | 否（无 code/weights/license） |
| P3 | Qwen-Drive watchlist | Apache-2.0；Qwen3.5-4B VLA；NAVSIM 88.2/90.7；HF 12.83 GiB；无 B2D/CARLA agent | 否（无 B2D/CARLA/未测 3090） |
| P3 | InteractVLA watchlist | arXiv 2612.14504；imagined interaction+GRPO；B2D 91.13/76.27；无 code/weights；32×A100 | 否（无权重/训练成本） |
| P3 | B2D map StopSign caveat | 7/9 抽样 towns 有 StopSign；B2D-Plan 当 crosswalk；已给 skip patch 建议（未 apply） | 否（B2D-Plan 研究参考） |
| P3 | AgentMoT watchlist | arXiv 2611.30389；agentic MoT；B2D v0.0.3 94.48/85.45、v0.0.4 92.33/82.73；无 code/weights；5090 103.57ms | 否（无权重/非6V） |
| P3 | AutoMoT reference | ICML 2026；B2D 87.34/70.00；1V 1024×512 FOV110 + LiDAR；13.44GB 权重；code+HF Apache-2.0；GitHub LICENSE 缺失 | 否（1V+LiDAR/非6V/3090未测） |
| P3 | BridgeDrive reference | ICLR 2026；B2D PDM-Lite 87.99/74.99、LEAD 96.34/89.25；3V+LiDAR+4R；2×628MB；license 缺失 | 否（3V/非6V/license） |
| P3 | Fail2Drive code check | 第 42/43 轮已引入；本轮补 200 条 route/B2D schema/plugin/license；全 Town13；simulator 12.78GB；**31 Base 空 scenarios，entries 179**；parser 200/200 可读 | 评测环境（非模型；未跑） |
| P3 | WZPlanner / WorkZonePlan | arXiv 2609.19393；149,478 synthetic + 5,178 real；228 B2D-format work-zone routes；BF++ 63.0/64.4 DS；code/dataset 404 | 否（1V窄视/无代码） |
| P3 | MCL-VLA reference | arXiv 2612.17896；B2D 92.59/80.76；F2D Gen 78.5/67.0；1V FOV110；1.58–1.64s/tick；无 code/weights | 否（非6V/未发布/慢） |
| P3 | ActionTTT watchlist | arXiv 2612.11112；B2D 97.07/89.6（BridgeDrive backbone）；256.2ms B300；5 backbones；无 code/weights | 否（无代码/非6V） |
| P3 | UNIVERSE reference | NeurIPS 2026；Apache-2.0 code；9.33GiB ckpt+Wan2.2；B2D 开环 zero-shot L2 1.33/碰撞 1.19%；前视480×832；非闭环 | 否（开环/非6V/重） |
| P3 | FIVE-VLA 1V candidate | NeurIPS 2026；641M；B2D 90.95/77.27；F2D Gen 77.5/67.0；A100 29.96fps；仅单前视；checkpoint Coming soon | 1V fallback（待权重/6V不匹配） |
| P3 | Safe2Drive eval env | arXiv 2606.00191；100=75 work-zone+10 jaywalking+15 occluded-VRU；B2D evaluator；LEAD 94.70→39.95，SimLingo 85.07→41.00；SDS 11.85/15.27；code 未发布 | 评测环境（非模型；未跑） |
| P1 | PACR regularizer | arXiv 2612.03194；Apache-2.0 loss+weights；P≥4；880 episodes；CARLA0.9.15/3090；**CPU smoke pass on S7 6×2**；**sensor profile: passenger native, 5 radar > challenge max 4; local evaluate.py also validates**；DiffAD Van +5.2 DS/+8.2 SR | 高优先级（需去/并 radar 后评测） |
| P1 | S7 sensor blocker | 本地 Leaderboard/B2D/PACR/InterFuser：SENSORS radar max 4、QUALIFIER 2；S7 5 radar 全超；camera 6≤8、LiDAR 1≤2 通过 | **官方评测前必须减到 ≤4** |
| P2 | SV-WAM 6V ref | arXiv 2609.03602；6V NAVSIMv2 EPDMS 91.0；342ms H20；action-only video-supervised；drivable-area reg；无 code/weights/CARLA | Architecture watchlist（非B2D） |
| P3 | SimWAM watchlist | arXiv 2608.07468v5；单前视 384×672；6B（Wan2.2-5B+1.02B）；NAVSIM PDMS 91.9（IL 90.3+RL）；A100 518ms；推理仍跑5B video prefill；license MIT vs Apache-2.0 矛盾；HF weights 未核 | 架构/RL参考（非6V/无CARLA） |
| P3 | PerlAD training ref | IEEE RA-L 2026；arXiv 2603.14908v1；6V SparseDrive系；向量空间伪仿真 RL+PWM；B2D 220 DS78.70/SR57.27（版本未pin）；DOS86.83；无公开code/weights | 训练方法参考（不可部署） |
| P3 | DriveVLA-W0 watchlist | ICLR 2026；单前视256×144；Emu3 8B/Qwen2.5-VL 7B+500M MoE；NAVSIM 88.4/90.2/93.0/87.2；H200 query 74.3ms；partial code/root LICENSE missing/权重未核 | 架构参考（非6V/无CARLA） |
| P3 | DOS occlusion benchmark | ReasonNet CVPR 2023；100 routes/200 keypoints/100 configs；Town05 4×25；Apache-2.0；旧 CARLA0.9.9/0.9.10 py3.7 + 旧 schema；sensor radar≤2 | held-out 遮挡候选（需0.9.15移植/转换，暂不进主线） |
| P3 | DriveVA watchlist | ECCV 2026；单前视832×480；Wan2.2-5B视频-动作；NAVSIM PDMS90.9；nuScenes 0.84m/0.06%；B2D 开环 L2 1.33/碰撞1.79；paper CC BY-NC-ND vs repo Apache-2.0 | 架构参考（非6V/无CARLA闭环） |
| P3 | ExploreVLA watchlist | ECCV 2026；单前视256×448 2帧；Show-o+RGB/depth dense监督+entropy GRPO；PDMS90.4/93.7 best-of-6；EPDMS88.8；只发Stage1 SFT权重(88.5)；HUGSIM非CARLA | 架构/RL探索参考（非6V/无CARLA/B2D） |
| P3 | HUGSIM env watchlist | arXiv 2412.01718v1；3DGS Gymnasium 模拟器非CARLA；6相机800×450前FOV65.12°近fixed-rig；无LiDAR/radar；action acc/steer_rate@4Hz；FIFO/400步/CLI uniad-vad-ltf；CUDA/3DGS资产重；无work-zone | 非CARLA视觉闭环候选（暂不投入） |
| P3 | SGDrive watchlist | CVPR 2026；InternVL3-2B+DiT；4帧cam_f0；8×3 traj；NAVSIM PDMS 87.4/91.1、v2 86.2、navhard27.1；cam_type未使用；1–2TB缓存/32×H20；权重未核 | 层级世界认知架构参考（非6V/无CARLA/B2D） |
| P3 | WorldRFT watchlist | AAAI 2026；VGGT+ResNet+层级 target/path/traj+K3 local refine+GRPO碰撞reward；NAVSIM 87.0 IL/87.8 RFT（3前视拼接256×1024）；nuScenes 0.05%；repo仅占位readme无code/weights；8×3090训练 | 训练/架构参考（不可复现，非6V/无CARLA） |
| P3 | ReasonPlan watchlist | CoRL 2025；SigLIP+Qwen-0.5B；NSP+DeCoT；B2D DS64.01/SR34.55、DOS avg78.02；PDR 210k；无LICENSE/无checkpoint/需qwen2 patch；online仅CAM_FRONT与论文6图不一致；B2D 70/110硬编码标定 | 闭环MLLM/推理数据参考（不可直接部署） |
| P3 | DriveLaW watchlist | CVPR 2026；2B LTX-Video+133M DiT；单前视768×1344 4帧；NAVSIM PDMS89.1；视频FID4.6/FVD81.3；H20 traj0.71s/frame0.21s；code硬编码10steps/18frames；setup Free-noncommercial classifier vs Apache；HF权重未核 | 单前视视频-潜空间规划参考（非6V/无CARLA） |
| P3 | ReWorld watchlist | arXiv 2606.27504v2（submitted TPAMI 非录用）；DriveLaW 2B+133M + 三阶段表征学习（block8 self-guidance γ1.4/layer12 align/BeyondDrive RDE）；NAVSIM PDMS90.4；FID4.4/FVD61.9；UCF probe80.2；code 10steps/18frames vs config5/paper30+5；repo 60k/50k batch1 vs paper 20k/6k/10k；setup license 冲突；HF未核 | 单前视 WAM 表征学习参考（非6V/无CARLA） |
| P3 | TakeAD method | RA-L 2026；接管数据+多轮DAgger/SimPO；VAD-style 6×768×1280+reactive control；B2D 220 DS71.39/SR40.83、DOS76.67、multi-ability43.00；无 code/weights；需 PDM-Lite 特权 shadow 专家；B2D版本未pin；非fixed-rig | 接管数据/偏好后优化方法参考（非部署） |
| P3 | PCLA-Bridge tool | arXiv 2610.28696v1 CC BY 4.0；PCLA repo Apache-2.0 commit da66f8f7 的 pcla_bridge/ 子目录；无 CARLA server 跑 sensor-only PCLA agent；相机 BGR/BGRA→BGRA 不转RGB/resize/FOV校验；无K/外参；blocks privileged/autoware；sample复用前视+零LiDAR | S7 sensor-only离线回放壳参考（非模型/不替代CARLA） |
| P3 | TrajWAM watchlist | arXiv 2611.24192v1；Qwen2.5-VL-3B+轨迹条件DINOv3 BEV aux；B2D旧220 DS91.53/SR75.45；旧220 220/220匹配、0.0.4仅2/220；RTX5090 3.51s/8.22GiB；6V1600×900 FOV70/110+CAM_BEV+manager真值+JPEG落盘；eval-only；权重Baidu Qwen Research+DINOv3 | 强B2D参考/训练方法watchlist（非S7 10Hz/6V） |
| P3 | DriveArena env | ICCV 2025；非CARLA；LimSim/SUMO 10Hz + SD1.5 WorldDreamer 6×224×400→900×1600；FastAPI；root Apache-2.0 但嵌套 LimSim GPL-3.0；HF权重未核；端口11002/11003 vs 11000/11001、docs文件名/ADS笔误；GUI display + 拆分遗留env；仅4闭环节点路线(avg PDMS0.667/RC0.137/ADS0.086) | 非CARLA生成式闭环环境参考（非S7替代） |
| P3 | World4Scorer watchlist | arXiv 2609.36438v1；paper CC BY-NC-ND vs code Apache-2.0；DrivoR 4V 672×1148 DINOv2-LoRA + 64候选8×3@0.5s；trajectory-conditioned JEPA + outcome labels + DINOv2未来锚 + inertial rerank；NAVSIM-v1 94.0/v2 91.4→93.0；A100 fp32 106.5ms/A30 2.6fps14GiB；B2D旧220适配4V DS73.27/SR46.36；HF权重未核 | 强NAVSIM/B2D方法watchlist（非S7 6V部署） |
| P3 | MomWorld watchlist | arXiv 2609.33737v2 Under Review CC BY 4.0；repo MIT root/navsim overlay Apache-2.0；MoLWM momentum latent + MoFlow4step；NAVSIM v1 0.902/v2 0.901/navhard0.428；B2D附录74.07/50.00；main非paper-final/ckpt未发布/数据排除；NAVSIM 2cam2048×512+4LiDAR；无B2D代码 | 长时域 latent world model方法watchlist（非S7 6V） |
| P3 | Wander method | AAAI 2027 accepted；arXiv 2612.11204v1；train-distill-adapt 5 CarDreamer任务（特权BEV+离散动作）；专家97.9→学生76.8→OPD90.4 vs continue68.5；repo仅README/assets/PDF无code/weights/LICENSE | 闭环专家再查询/OPD方法watchlist（非部署） |
| P3 | CoWorld-VLA watchlist | NeurIPS 2026；arXiv 2605.10426v3；repo Apache-2.0 commit 9fd2010d inference/cache/eval（训练未发布）；四类expert tokens+VGGT/V-JEPA2.1+Qwen3-VL-2B+HMEF flow10step；单前视cam_f0 512×1024+4 ego pose；NAVSIM v1/v2 90.0论文；flash-attn硬编码；cache只存Qwen hidden/VGGT+JEPA在线；eval仅v1.1 PDM且均值只算valid；HF权重未核；vendored license未闭环 | 多专家世界token方法watchlist（非S7 6V） |
| P3 | Reflect-VLA method | arXiv 2610.13453v1（2026-10-09，未声明venue）；Qwen3.5-0.8/2/4B；Reflective Guidance+三阶段教师+Dual-OPSD s=0.85/top64/reverseKL；NAVSIM v1 89.3/90.0/91.5、v2 88.8/89.5/91.2、B2D80.15/59.09；8×H20 OPSD 33.4→2.4h；repo仅README+2图无code/weights/LICENSE | 反射指导+风险路由OPSD方法watchlist（非部署） |
| P3 | DriveDreamer-Policy watchlist | NeurIPS 2026；arXiv 2604.01765v1；paper CC BY-NC-ND vs repo Apache-2.0；Qwen3-VL-2B+PPD depth+Wan2.1 video+flow DiT；3前视576×1024；64d+64v+8a queries；NAVSIM v1 89.2/v2 88.7；HF权重未核；w_depth=1 infer 仍加载PPD/CUDA硬编码/FA2.7.4固定 | 几何world-action方法watchlist（非S7 6V） |
| P3 | DriveWLA method | arXiv 2610.17903v2（未声明venue）；MoT World LTX-Video-2B+Language InternVL3-2B+Action DiT；Cross-Expert Attention+Flow-GRPO；NAVSIM v1 92.3/v2 90.1；HUGSIM non-CARLA HD41.47；B2D仅开环L2/col；无code/weights | MoT+Flow-GRPO方法watchlist（非部署/B2D非闭环） |
| P3 | WA-JEPA watchlist | arXiv 2608.20974v2 CC BY 4.0无venue；repo Apache-2.0 commit bec29660 训练+NAVSIM+HUGSIM；V-JEPA2.1 ViT-L+joint flow12×512；4cam256×512×4hist；NAVSIM v2.2 91.7/v1.1 91.8；HUGSIM non-CARLA HD0.4462；64+32 A800；HF/Meta权重未核；4cam非6V | future-mask V-JEPA+latent flow方法watchlist（非S7 6V） |
| P3 | DriveWorld-VLA audit | ICML 2026；arXiv 2602.06521v1 CC BY 4.0；repo commit830b5c04无根LICENSE/仅NavSim/Baidu Pan权重；论文 v1 91.3/v2 86.8/nuScenes0.61m；代码eval use_fut_frames=True用frame11未来相机+LiDAR/futureBEV非因果泄漏；实际用LiDAR非3×C；硬编码路径/pkl_dir/CUDA/过期脚本 | 方法watchlist + 不可因果部署审计（非S7） |
| P2 | Longest6 v2 eval env | carla_garage；36 routes/Town01–06；median 1.556km/total 55.618km；**actual parser: 36/36 split, 1466 keypoints/429 scenarios; combined fails** | 长程补充（非 held-out） |
| P3 | Patronus architecture | arXiv 2611.38400；TONY + async Alpamayo 1.5 10B；4-bit/16GB；8.4–24s/call；36 ep audit；无 B2D/无 code | 架构参考（非模型） |
| P2 | AnchorVLA 1V candidate | arXiv 2607.03182；B2D 89.92/77.28；74ms；20+10 waypoints；InternVL2-1B；无 code/weights | 1V latency 参考（待权重/非6V） |
| P2 | SteerVLA / B2D-LongTail | arXiv 2602.08440；B2D 90.71/73.64；long-tail 91.91 vs 83.87；construction 96.50 vs 62.66；2.51s L40；无 code | S5 长尾参考（非6V） |
| P2 | SWIFT async 6V | arXiv 2611.23813；2B+0.3B；B2D 80.30/56.36；109.9ms；2×H20；无 code/weights | 6V 异步架构参考（非fixed-rig） |
| P1 | DRIFT 1V candidate | arXiv 2611.24719；255M/120M；B2D 97.03/89.39（LM）、95.97/86.52（无 LM）；Jetson 28.52 FPS；repo 只有 README | 1V fallback（待 code/weights） |
| P3 | TD-SRFT method | AAAI 2027；SimLingo 86.06/68.52→91.41/77.78；TFv5 +5.97 DS；Longest6 29/65→36/76；8×H20 146.93 GPUh/轮；无 code | 方法参考（非6V/成本高） |
| P4 | PlanT 非 S5 对照 | object-level token 无施工物；不做 S5 教师；仅记录 | 否 |

## 5. 环境 / 命令记录

- 只读检查：
  - `git ls-remote` 获取 commit；
  - `curl`/jsDelivr 读取 README/关键源码；
  - `nvidia-smi` 记录本机 GPU：RTX 5070 Laptop 8GB，显存占用约 0.6GB，利用率 10%。
- 浅克隆目录：`repos/ad_models/{roach,gym-carla,sparsedrive,hydra-mdp,vad,interfuser}`。
  - commit：roach `00d6f552`、gym-carla `c01ae77d`、sparsedrive `fbadea69`、hydra-mdp `16f195c2`、vad `1688c4b1`、interfuser `f0be8ea2`。
- 未成功 clone：SimLingo / LEAD / ORION（网络代理/超时）；已用 README/raw 文件完成信息核验，未记录为“已 clone”。CaRL、carla_garage 为部分/sparse clone。
- 第 3 轮只读源码：`team_code/orion_b2d_agent.py`、`team_code/agent_simlingo.py`、`team_code/simlingo_utils.py`、`simlingo_training/models/driving.py`（部分）。
- 第 4 轮只读源码：`team_code/minddrive_b2d_agent.py`、`team_code/pid_controller_de.py`、`adzoo/minddrive/configs/minddrive_qwen25_3B_infer.py`。
- 第 5 轮浅克隆/只读：
  - `repos/ad_models/scenario_runner_0916/`（官方 v0.9.16，`94ff3b8a`，52M）；
  - `repos/ad_models/carla_garage/`（`leaderboard_2`，`48e6a6d`，sparse 37M）；
  - LEAD `3rd_party/leaderboard/expert/scenario_runner` 源码（只读）。
- 第 6 轮只读源码：`autonomousvision/plant` 的 `carla_agent_files/PlanT_agent.py`、`data_agent_boxes.py`、`setup_carla.sh`。
- 第 7 轮只读源码：`carla_garage/team_code/autopilot.py`（PDM-Lite tuple 消费）；`carla-simulator/leaderboard` ue58-dev 分支。
- 第 8 轮核对：Leaderboard 2.0 传感器预算、fixed-rig、ORION/MindDrive/TFv6/SimLingo/PDM-Lite/PlanT 的传感器契约（文档/源码）。
- 第 9 轮只读：现有 S5 runtime_route.xml（S5-0003/0004/0006/0007/0017/0020/0023）与 case/manifest；未跑 CARLA。
- 第 10 轮只读：LEAD `privileged_route_planner.py`、carla_garage `team_code/privileged_route_planner.py`（`shift_route_around_actors`）。
- 第 11 轮只读：官方/LEAD `construction_crash_vehicle.py`（`other_actors` 顺序、`extent.x` 影响）。
- 第 12 轮 CPU-only：`experiments/ad_models/plan_s5_bridge.py` 解析 7 条 S5 runtime_route，输出 bridge 预计算；未跑 CARLA/GPU。
- 第 13 轮只读：官方 `scenario_runner` v0.9.16 `RouteParser` / `routes_training.xml` / `construction_crash_vehicle.py`。
- 第 14 轮只读：`PCLA/pcla_agents/transfuserv6` 代码与 `pcla_bridge/samples/sensor_packs/tfv6_*` manifest。
- 第 15 轮只读：`PCLA/pcla_agents/plant2`（PlanT 2.0）的 `data.py`/`model.py`/`plant_agent.py`。
- 第 16 轮只读：`PCLA/pcla_agents/tt`（ThinkTwice）的 `thinktwice_agent.py`/`README_PCLA.md`/config。
- 第 17 轮只读：`PCLA/pcla_functions/download_weights.py`、HF dataset `MasoudJTehrani/PCLA` 文件列表；未下载。
- 第 18 轮只读：`PCLA/pcla_agents/orion/orion_agent.py`、`pcla_agents/minddrive/minddrive_agent.py`、PCLA configs。
- 第 19 轮只读：`PCLA/agents.json`、`pcla_bridge/samples/sensor_packs/README.md` / `index.json`。
- 第 20 轮只读：`repos/ad_models/drivetransformer`（main tarball）、`review_code/official_host_pattern/pdm_lite_backend.py`、`s5_expert_sidecar.py`、`Open_Docker/sdk/examples/pdm_cone_bridge.py`、`docs/pdm_fix_log.md`。
- 第 21 轮只读：`kesai-labs/lead` 的 `carla_data_provider.py` / `invading_turn.py` / `construction_crash_vehicle.py`（raw 快照到 `repos/ad_models/lead_scenario_runner_src/`）、官方 v0.9.16 `route_parser.py` / `route_scenario.py`。
- 第 22 轮只读：`repos/ad_models/carla_garage/scenario_runner_autopilot/srunner/scenarios/{invading_turn,construction_crash_vehicle}.py`、`PCLA/pcla_agents/simlingo/autopilot.py`。
- 第 23 轮只读：7 条 S5 `runtime_route.xml` 的 `other_actor model`、`PCLA/pcla_agents/transfuserv6/lead/expert/{expert_base,expert,expert_py123d}.py`。
- 第 24 轮只读：`PCLA/pcla_agents/transfuserv6/lead/common/constants.py`、`expert_data.py` 的 `CONSTRUCTION_MESHES` / 语义增强逻辑。
- 第 25 轮只读：`OpenDriveLab/DriveAdapter` 的 README / `docs/INSTALL.md` / `camera_calibration/README.md` / `leaderboard/team_code/driveadapter_agent.py`（raw）。
- 第 26 轮只读：7 条 S5 `runtime_route.xml` 的 `s5b_gate_*` actors、`PCLA/pcla_agents/transfuserv6/lead/expert/config_expert.py` / `PCLA/pcla_agents/simlingo/config.py` 的 50m 阈值。
- 第 27 轮只读：`Open_Docker/sdk/ivfc_mkz_scene0061_rig.json`、`PCLA/pcla_agents/{orion,minddrive}` 的 `sensors()`；新增 CPU-only `test_fixed_rig_vs_orion_cameras.py`。
- 第 28 轮只读：同一 rig JSON 的 `T_actor_from_sensor_carla`（6 相机 + LiDAR）；新增 CPU-only `build_fixed_rig_lidar2img.py`。
- 第 29 轮只读：`PCLA/pcla_agents/{orion,minddrive}` 的 `self.lidar2img`/`self.lidar2cam` 4×4 结构；新增 CPU-only `build_orion_fixed_rig_calibration.py`。
- 第 30 轮只读：ORION/MindDrive configs 的 `ida_aug_conf` / `ResizeCropFlipRotImage`；新增 CPU-only `build_orion_preprocessed_calibration.py`。
- 第 31 轮只读：`sdk/examples/ivfc_agent/{sensors,contracts}.py`、`PCLA/pcla_agents/{orion,minddrive,simlingo}` 的图像 decode/convert；新增 CPU-only `test_rgb_bgr_agents.py`。
- 第 32 轮只读：`PCLA/pcla_bridge/pcla_bridge.py` 的 `set_route`/`step`、ORION/MindDrive `_init`/`gps_to_location`；新增 CPU-only `test_s7_gps_contract.py`。
- 第 33 轮只读：ORION/MindDrive `run_step` 输出、`pid_controller(.de).py`、MindDrive `get_ego_path_traj`；新增 CPU-only `test_orion_minddrive_output_adapter.py`。
- 第 34 轮只读：ORION/MindDrive `mmcv/runner/iter_based_runner.py`（`frame_rate=10`）、dataset `sample_interval`、AutoMoT `TrajectoryController._target_speed`；补充 CPU 测试。
- 第 35 轮只读：Bench2Drive-Robust 论文/README（arXiv 2605.18059，CC BY-NC-ND）；未 clone、未跑 CARLA。
- 第 36 轮新增 CPU-only `deployment_perturbations.py`（burst drop/occlusion/GPS/speed/FIFO/RD）；未跑 CARLA/GPU。
- 第 37 轮新增 CPU-only `test_delay_control_stability.py`（官方 SDK controller + 简单 bicycle + FIFO delay）；未跑 CARLA/GPU。
- 第 38 轮只读：`repos/ad_models/drivemoe/`（本地 tarball）README/docs/`src/agent/team_code/drivemoe_carla_agent.py`/`src/utils/pid.py`；未下载权重。
- 第 39 轮新增 CPU-only `test_s5_bridge_plan.py`（7 条 S5 bridge plan 字段/几何校验）；未跑 CARLA。
- 第 40 轮新增 CPU-only `test_lead_active_scenario_runtime.py`（stub CARLA/beartype 运行 LEAD `carla_data_provider.py`）；未跑 CARLA/GPU。
- 第 41 轮只读：`sdk/examples/ivfc_agent/{policy,contracts,config,safety_layer,geometry}.py`；新增 CPU-only `test_prediction_transform.py`。
- 第 42 轮只读：Fail2Drive 论文/README/LICENSE（arXiv 2604.08535，MIT）；未下载 simulator 数据、未跑 CARLA。
- 第 44 轮只读：`sdk/examples/ivfc_agent/{geometry,controller,contracts,expert_avoidance,route}.py`、`PCLA/pcla_agents/{orion,minddrive}` dataset/PID、Drivetransformer B2D 预处理；新增 CPU-only `test_lateral_sign_contract.py`。
- 第 45 轮只读：`scenario_runner_0916/.../local_planner.py` 的 `RoadOption`、`PCLA/pcla_agents/{orion,minddrive}` 的 `command2hot`、`VADv2_head.py` 的 command 顺序注释；新增 CPU-only `test_command_mapping.py`。
- 第 46 轮只读：`sdk/ivfc_mkz_scene0061_rig.json`、`sdk/examples/ivfc_agent/{bev,geometry,ivfc_bev,safety_layer,runtime}.py`、`report.json` 扁平 Reset spec；新增 CPU-only `test_fixed_rig_sensor_extrinsics.py`。
- 第 47 轮只读：`sdk/examples/ivfc_agent/{safety_layer,radar,geometry}.py`、`RADAR_FRONT` 外参；新增 CPU-only `test_fixed_rig_radar_safety.py`。
- 第 48 轮只读：CARLA 0.9.7 release note、CARLA Talks 2020、Sensors reference、`safety_layer.py` / `radar.py`；新增 CPU-only `test_radar_velocity_sign.py`。
- 第 49 轮只读：`PCLA/pcla_agents/simlingo/{simlingo_training/models/adaptors/adaptors.py,simlingo_training/dataloader/dataset_base.py,agent_simlingo.py}`；新增 CPU-only `test_simlingo_speed_wps_contract.py`。
- 第 50 轮只读：`PCLA/pcla_agents/simlingo/{agent_simlingo.py,config_simlingo_base.py,simlingo_training/utils/custom_types.py,transfuser_utils.py}`；新增 CPU-only `test_simlingo_input_contract.py`。
- 第 51 轮只读：`PCLA/pcla_agents/simlingo/simlingo_training/models/`、`agent_simlingo.py`、`datamodule.py`；新增 CPU-only `test_simlingo_actual_input.py`。
- 第 52 轮只读：`sdk/examples/ivfc_agent/{contracts,policy,runtime}.py`、`models/remote_backend.py`、fixed-rig `report.json`；新增 CPU-only `test_s7_multicam_interface.py`。
- 第 53 轮只读：`models/remote_backend.py`、`PCLA` 样本图、ORION/MindDrive JPEG20 路径；新增 CPU-only `test_s7_camera_payload.py`。
- 第 54 轮只读：Orion-Lite arXiv 2604.08266 / README / `team_code` / `configs` / eval JSON；main tarball 快照到 `repos/ad_models/orion_lite/`；新增 CPU-only `test_orion_lite_contract.py`。
- 第 55 轮只读：Orion-Lite `team_code/orion_b2d_agent.py`、`setup.py`、GitHub API `/repos` `/license`；新增 CPU-only `test_orion_lite_calibration_license.py`。
- 第 56 轮只读：SafeDriveVLA arXiv 2610.20609 / README / `team_code` / `safedrive_vla` configs；main tarball 快照到 `repos/ad_models/safedrive_vla/`；新增 CPU-only `test_safedrivevla_contract.py`。
- 第 57 轮只读：`team_code/agent_safedrive.py`、`safedrive_vla/action_tokenizer.py`；新增 CPU-only `test_safedrivevla_output_adapter.py`。
- 第 58 轮只读：`team_code/agent_safedrive.py`、`team_code/config.py`、`safedrive_vla/models/safedrive_vla.py`；新增 CPU-only `test_safedrivevla_input_contract.py`。
- 第 59 轮只读：论文 arXiv 2610.21741、`third_party/AutoMoT-release/tools/efficiency_smoothness_benchmark.py`、`leaderboard/autoagents/autonomous_agent.py`；新增 CPU-only `test_b2d_comfort_metric.py`。
- 第 60 轮只读：AutoVLA arXiv 2506.13757 / README / LICENSE；只保留 README/LICENSE 快照到 `repos/ad_models/autovla/`；新增 CPU-only `test_autovla_contract.py`。
- 第 61 轮只读：`safedrive_vla/team_code/nav_planner.py`、`agent_safedrive.py`；新增 CPU-only `test_safedrivevla_target_point.py`。
- 第 62 轮只读：`safedrive_vla/benchmark/{README.md,generation/README.md,metrics/bench2drive_metrics.py,data/*}`；新增 CPU-only `test_safedrivevla_benchmarks.py`。
- 第 63 轮只读：UniDriveVLA README/LICENSE/`unidrivevla_b2d_agent.py`/PID；本地快照 `repos/ad_models/unidrivevla/`；新增 CPU-only `test_unidrivevla_contract.py`。
- 第 64 轮只读：论文 arXiv 2605.00066（NAVSIM/B2D 相关性）；未添加代码。
- 第 65 轮只读：Bench2Drive-VL arXiv 2604.01259 / README / LICENSE / `infer_configure.py` / config；本地快照 `repos/ad_models/bench2drive_vl/`；新增 CPU-only `test_bench2drive_vl_contract.py`。
- 第 66 轮只读：SafeDriveVLA `action_codebook.pkl` / `action_anchors.npz` / `agent_safedrive.py` / `action_tokenizer.py`；扩展 CPU-only `test_safedrivevla_assets.py`。
- 第 67 轮只读：SafeDriveVLA `configs/experiment/*.yaml` / `team_code/{agent_safedrive.py,config.py}` / `safedrive_vla/models/{dreaming.py,backbone.py}` / `docs/{install.md,getting_started.md}`；新增 CPU-only `test_safedrivevla_checkpoint_deps.py`。
- 第 68 轮只读：CaRL `CARLA/{README.md,setup_carla.sh,team_code/*,custom_leaderboard/*,original_leaderboard/*}`（本地快照 `repos/ad_models/carl_carla_src/`）、官方 `leaderboard_0916` / `scenario_runner_0916`；新增 CPU-only `test_carl_carla_0916_port.py`。
- 第 69 轮只读：SparseDriveV2 `bench2drive` 分支 README/LICENSE/quick_start/requirement/`sparsedrive_b2d_agent.py`/`pid_controller.py`/stage2 config（本地快照 `repos/ad_models/sparsedrivev2/`）；LinkVLA arXiv 2603.01441 / CVPR 2026；新增 CPU-only `test_sparsedrivev2_contract.py`。
- 第 70 轮只读：Bench2Drive 0.0.4 `README.md` / `docs/v004_update.md` / `bench2drive220.xml` / `bench2drive_0.0.4_val.xml`（本地快照 `repos/ad_models/bench2drive_004/`）；新增 CPU-only `test_b2d_004_val_overlap.py`。
- 第 71 轮只读：`PCLA/pcla_agents/simlingo/{agent_simlingo.py,config_simlingo_base.py,simlingo_training/models/adaptors/adaptors.py}`；新增 CPU-only `test_simlingo_output_adapter.py`。
- 第 72 轮只读：`sdk/ivfc_mkz_scene0061_rig.json`、`experiments/ad_models/fixed_rig_lidar2img.json`、`repos/ad_models/sparsedrivev2/team_code/sparsedrive_b2d_agent.py`；新增 CPU-only `test_sparsedrivev2_fixed_rig_calib.py`。
- 第 73 轮只读：`sdk/ivfc_mkz_scene0061_rig.json`、SafeDriveVLA `team_code/config.py`、SimLingo `config_simlingo_base.py`、SparseDriveV2/ORION/MindDrive/Orion-Lite agent；新增 CPU-only `test_s7_fov_mismatch.py`。
- 第 74 轮只读：`sdk/ivfc_mkz_scene0061_rig.json`、`sdk/examples/ivfc_agent/{bev.py,ivfc_bev.py,contracts.py}`、`sparsedrivev2/team_code/sparsedrive_b2d_agent.py`；新增 CPU-only `test_sparsedrivev2_bev_gap.py`。
- 第 75 轮只读：SparseDriveV2 `agent/pid_controller.py`、`projects/mmdet3d_plugin/datasets/b2d_3d_dataset.py`、`stage2` config；新增 CPU-only `test_sparsedrivev2_output_frame.py`，并修正 `test_sparsedrivev2_contract.py`。
- 第 76 轮只读：SparseDriveV2 `b2d_3d_dataset.py::get_vel_seq`、`pid_controller.py`、`stage2` config；新增 CPU-only `test_sparsedrivev2_speed_units.py`。
- 第 77 轮只读：SimLingo `agent_simlingo.py` / `internvl2_utils.py` / `dataset_base.py` / `config.py`、fixed-rig JSON；新增 CPU-only `test_simlingo_input_preprocess.py`。
- 第 78 轮只读：LEAD `common/{config_base.py,sensor_setup.py}` / `training/config_training.py`、fixed-rig JSON；新增 CPU-only `test_lead_tfv6_sensor_gap.py`。
- 第 79 轮只读：SparseDriveV2 `team_code/sparsedrive_b2d_agent.py`、fixed-rig JSON；新增 CPU-only `test_sparsedrivev2_lidar2ego.py`。
- 第 80 轮只读：Bench2Drive-Speed README/`autonomous_agent.py`/`route_speed.py`/`tcp_b2d_speed_agent.py`/`speed_metric_new.py`（本地快照 `repos/ad_models/bench2drive_speed/`）；新增 CPU-only `test_b2d_speed_contract.py`。
- 第 81 轮只读：BLUE arXiv 2606.08684 / EMNLP 2026 / 项目页；未下载代码/权重。
- 第 82 轮只读：LEAD `training/config_training.py` / `training/train.py`；新增 CPU-only `test_lead_tfv6_train_feasibility.py`。
- 第 83 轮只读：Bench2Drive `drivetransformer_bench2drive_dev10.xml` / `bench2drive220.xml` / `bench2drive_0.0.4_val.xml`；新增 CPU-only `test_b2d_dev10_overlap.py`。
- 第 84 轮只读：`sdk/examples/ivfc_agent/{contracts.py,models/remote_backend.py}`、SparseDriveV2 agent；新增 CPU-only `test_sparsedrivev2_bev_interface.py`。
- 第 85 轮只读：GraphPilot README/LICENSE/SimLingo README/training.patch/`graphpilot/__init__.py`（本地快照 `repos/ad_models/graphpilot/`）；新增 CPU-only `test_graphpilot_contract.py`。
- 第 86 轮只读/生成：`sdk/ivfc_mkz_scene0061_rig.json`、`fixed_rig_lidar2img.json`；生成 `sparsedrivev2_fixed_rig_calib.json`，新增 `build_sparsedrivev2_fixed_rig_calib.py` + `test_sparsedrivev2_calib_package.py`。
- 第 87 轮只读：`PCLA/.../lead/expert/{expert_base.py,expert.py}`、S5 runtime props；新增 CPU-only `test_s5_construction_proxy.py`。
- 第 88 轮只读：SparseDriveV2 `bench2drive` 完整源码（`team_code/sparsedrive_b2d_agent.py`、`projects/mmdet3d_plugin/{models,datasets,configs}`、`tools/visualization/{bevcam_render.py,visualize.py}`）；新增 CPU-only `test_sparsedrivev2_bev_vis_only.py`，本地快照补 `model/`、`visualization/`。
- 第 89 轮只读/生成：`team_code/sparsedrive_b2d_agent.py`；新增 `sparsedrivev2_nobev.patch` + CPU/AST `test_sparsedrivev2_nobev_patch.py`。
- 第 90 轮只读：SpaceDrive README/LICENSE/docs/tree、BEVDriver README/LICENSE/`bevdriver_agent.py`/`setup_carla.sh`（本地快照 `repos/ad_models/{spacedrive,bevdriver}/`）；新增 CPU-only `test_spacedrive_bevdriver_contract.py`。
- 第 91 轮只读：SparseDriveV2 `projects/configs/sparsedrive_stage2.py`、`projects/mmdet3d_plugin/models/motion/decoder.py`、`tools/kmeans/interp_traj.py`、`team_code/pid_controller.py`；新增 `sparsedrivev2_output_adapter.py` + CPU `test_sparsedrivev2_output_adapter.py`。
- 第 92 轮只读：MemoryDrivoR README/LICENSE/`bench2drive/scripts/b2d/{drivor_b2d_agent.py,drivor_b2d_config.py}`/docs/bench2drive；新增 CPU-only `test_memorydrivor_contract.py`。
- 第 93 轮只读：`sdk/examples/ivfc_agent/{contracts.py,models/remote_backend.py}`、`sparsedrivev2_fixed_rig_calib.json`；新增 `sparsedrivev2_camera_bundle.py` + CPU `test_sparsedrivev2_camera_bundle.py`。
- 第 94 轮只读：AlignDrive README/LICENSE/`leaderboard/team_code/aligndrive_b2d_agent.py`/`projects_sp/configs/{_base_/bench2drive.py,inference/aligndrive_inference.py}`/`doc/{INSTALL,EVALUATION}.md`；新增 CPU-only `test_aligndrive_contract.py`。
- 第 95 轮只读：AlignDrive `projects_sp/mmdet3d_plugin/models/longitudinal_planning/longitudinal_planning_module.py`、`inference_config.py`、`b2d_agent.py`；新增 `aligndrive_output_adapter.py` + CPU `test_aligndrive_output_adapter.py`。
- 第 96 轮只读：AlignDrive `requirements/reference-environment.json`、`doc/INSTALL.md`、SparseDriveV2 `docs/quick_start.md`/`requirement.txt`；新增 CPU-only `test_aligndrive_env.py`。
- 第 97 轮只读：HiP-AD README/LICENSE/`bench2drive/leaderboard/team_code/hipad_b2d_agent.py`/`projects/configs/hipad_b2d_stage2.py`/`requirements.txt`；新增 CPU-only `test_hipad_contract.py`。
- 第 98 轮只读：HiP-AD `b2d_agent.py`、`stage2_config.py`、`pid_controller.py`；新增 `hipad_output_adapter.py` + CPU `test_hipad_output_adapter.py`。
- 第 99 轮只读：SparseDriveV2 `docs/quick_start.md`/`requirement.txt`、AlignDrive `reference-environment.json`/`docs/INSTALL.md`、HiP-AD `README.md`/`requirements.txt`；新增 CPU-only `test_s7_6v_env_matrix.py`。
- 第 100 轮只读：Hydra-NeXt README/LICENSE/`team_code/hydra_next_agent.py`/`adzoo/vad/configs/hydra_next/hydra_next_eval.py`；新增 CPU-only `test_hydra_next_contract.py`。
- 第 101 轮只读/生成：`PCLA/.../lead/expert/expert_base.py`；新增 `lead_construction_proxy.patch` + CPU/AST `test_lead_construction_patch.py`。
- 第 102 轮只读：`PCLA/.../lead/expert/{expert.py,expert_base.py,config_expert.py}`；新增 CPU-only `test_lead_target_speed_branch.py`。
- 第 103 轮只读/生成：`PCLA/.../lead/common/constants.py`、`expert/expert_data.py`；新增 `lead_construction_meshes.patch` + CPU/AST `test_lead_construction_meshes_patch.py`。
- 第 104 轮只读：DriveSuprim README/LICENSE/tree；新增 CPU-only `test_drivesuprim_contract.py`。
- 第 105 轮只读/生成：临时 PCLA 副本应用 `lead_construction_proxy.patch` + `lead_construction_meshes.patch`；新增 CPU-only `test_s5_teacher_patch_integration.py`。
- 第 106 轮只读/生成：`sdk/examples/ivfc_agent/contracts.py`、`sparsedrivev2_camera_bundle.py`、fixed-rig 标定；新增 `s7_camera_model_input.py` + CPU `test_s7_camera_model_input.py`。
- 第 107 轮只读：ReCogDrive README/LICENSE/tree；新增 CPU-only `test_recogdrive_contract.py`。
- 第 108 轮只读/生成：`sdk/examples/ivfc_agent/{contracts.py,controller.py,config.py}`、`s7_camera_model_input.py`；新增 CPU-only `test_s7_6v_pipeline_smoke.py`。
- 第 109 轮只读/生成：`sdk/examples/ivfc_agent/contracts.py`、`s7_camera_model_input.py`；新增 `s7_model_input_cameras_field.py` + CPU-only `test_s7_model_input_cameras_field.py`。
- 第 110 轮只读/生成：`sdk/examples/ivfc_agent/models/remote_backend.py`、`sdk/examples/remote_model_service.py`、`s7_camera_model_input.py`；新增 `s7_remote_cameras_payload.py` + CPU-only `test_s7_remote_cameras_payload.py`。
- 第 111 轮只读/生成：`repos/ad_models/sparsedrivev2/{team_code/sparsedrive_b2d_agent.py,projects/configs/sparsedrive_stage2.py,projects/mmdet3d_plugin/datasets/b2d_3d_dataset.py}`、`sparsedrivev2_fixed_rig_calib.json`；新增 `sparsedrivev2_fixed_rig_preprocess.py` + CPU-only `test_sparsedrivev2_preprocess.py`。
- 第 112 轮只读/生成：`repos/ad_models/aligndrive/{b2d_agent.py,bench2drive_config.py}`、`sparsedrivev2_fixed_rig_calib.json`；新增 `aligndrive_fixed_rig_preprocess.py` + CPU-only `test_aligndrive_preprocess.py`。
- 第 113 轮只读/生成：`repos/ad_models/hipad/{b2d_agent.py,stage2_config.py}`、`sparsedrivev2_fixed_rig_calib.json`；新增 `hipad_fixed_rig_preprocess.py` + CPU-only `test_hipad_preprocess.py`。
- 第 114 轮只读/生成：三个 6V agent 的 camera order + 既有 preprocess 模块；新增 `s7_6v_model_preprocess.py` + CPU-only `test_s7_6v_model_preprocess.py`。
- 第 115 轮只读/生成：HF mirror API、GitHub Releases API、三个 agent 的 `load_checkpoint`；新增 `s7_6v_checkpoint_metadata.json` + CPU-only `test_s7_6v_checkpoint_inventory.py`。
- 第 116 轮只读/生成：arXiv 2601.11475、NeurIPS 2026 slides、GitHub 搜索；新增 `repos/ad_models/gero/{SOURCE.md,FACTS.json}` + CPU-only `test_gero_contract.py`。
- 第 117 轮只读/生成：`s7_remote_cameras_payload.py`、`s7_6v_model_preprocess.py`、官方 `remote_backend`；新增 `s7_camera_http_service.py` + CPU-only `test_s7_camera_http_loopback.py`（127.0.0.1）。
- 第 118 轮只读/生成：`sparsedrivev2_fixed_rig_calib.json`、B2D/`HiP-AD` 硬编码矩阵；新增 `s7_camera_sign_geometry.py` + CPU-only `test_s7_camera_sign_geometry.py`。
- 第 119 轮只读/生成：`Mooncakebro/DeLL` README/LICENSE/config/sensor_agent/agent；新增 `repos/ad_models/dell/` 快照 + CPU-only `test_dell_contract.py`。
- 第 120 轮只读/生成：三个 output adapter + 官方 `ivfc_agent.controller`；新增 CPU-only `test_s7_6v_control_integration.py`。
- 第 121 轮只读/生成：HiP-AD 硬编码矩阵 AST + fixed-rig 标定；更新 `s7_camera_sign_geometry.py` / `test_s7_camera_sign_geometry.py` 为全 6 路。
- 第 122 轮只读/生成：arXiv 2605.22089 HTML/abs、GitHub 搜索；新增 `repos/ad_models/lvdrive/{SOURCE.md,FACTS.json}` + CPU-only `test_lvdrive_contract.py`。
- 第 123 轮只读/生成：SparseDriveV2 B2D/main LICENSE/README、HF model card/API、upstream SparseDrive LICENSE；新增 `SPARSEDRIVEV2_LICENSE_AUDIT.md` + CPU-only `test_sparsedrivev2_license_audit.py`。
- 第 124 轮只读/生成：download.pytorch.org / openmmlab / flash-attention release metadata；新增 `s7_6v_wheel_metadata.json` + CPU-only `test_s7_6v_wheels.py`。
- 第 125 轮只读/生成：HiP-AD `attention.py`/`sparse_onedecoder.py`/`stage2_config.py`/`requirements.txt`；新增 `HIPAD_FLASH_DEPENDENCY.md` + CPU-only `test_hipad_flash_dependency.py`。
- 第 126 轮只读/生成：既有 license/checkpoint/wheel/preprocess/controller 结果；新增 `s7_6v_readiness.json` + CPU-only `test_s7_6v_readiness.py`。
- 第 127 轮只读/生成：`DriveVLA/OpenDriveVLA` README/LICENSE/tree、HF 0.5B 元数据；新增 `repos/ad_models/opendrivevla/` 快照 + CPU-only `test_opendrivevla_contract.py`。
- 第 128 轮只读/生成：CARLA S3 HEAD、HF B2D dataset API；新增 `b2d_asset_metadata.json` + CPU-only `test_b2d_asset_budget.py`。
- 第 129 轮只读/生成：HF `Bench2Drive-V0.0.4` 元数据、0.0.4 README/manifest、GitHub/LICENSE + HF Base/0.0.4/Speed license 卡；新增 `b2d004_manifest_summary.json`、`test_b2d_004_manifest.py`、`B2D_LICENSE_SURFACE.md`、`test_b2d_license_surface.py`、`repos/ad_models/bench2drive_license/`；更新 `b2d_asset_metadata.json` / `test_b2d_asset_budget.py` / `B2D_ASSET_BUDGET.md`。
- 第 130 轮只读/生成：HF 0.0.4 训练文件名 + 本地 `bench2drive_0.0.4_val.xml` / `bench2drive220.xml`；新增 `b2d_train_val_overlap.json` + CPU-only `test_b2d_train_val_overlap.py` + `B2D_TRAIN_VAL_ROUTE_OVERLAP.md`。
- 第 131 轮只读/生成：arXiv 2611.38920、`chtholly3/Bench2Drive-Plan` README/LICENSE/CSV/split；新增 `repos/ad_models/bench2drive_plan/` + CPU-only `test_bench2drive_plan_contract.py` + `BENCH2DRIVE_PLAN_NOTE.md`。
- 第 132 轮只读/生成：arXiv 2611.40897、`GWM-Drive-Research/GWMDriveVLA` README/LICENSE/docs/CFG/weights/notices；新增 `repos/ad_models/gwmdrivevla/` + CPU-only `test_gwmdrivevla_contract.py` + `GWMDRIVEVLA_NOTE.md`。
- 第 133 轮只读/生成：HF `Bench2Drive-Map` / `Bench2Drive-Map-V0.0.4` 元数据；新增 `b2d_map_metadata.json` + CPU-only `test_b2d_map_budget.py`；更新 `B2D_ASSET_BUDGET.md`。
- 第 134 轮只读/生成：HF `wenchaosun/SparseDriveV2` 元数据 + agent/config 源码；新增 `sparsedrivev2_eval_assets.json` + CPU-only `test_sparsedrivev2_eval_assets.py` + `SPARSEDRIVEV2_EVAL_ASSETS.md`。
- 第 135 轮只读/生成：arXiv 2612.15210 HTML、本地官方/B2D route_parser 源码；新增 `repos/ad_models/geoauto/` + `test_geoauto_contract.py` + `GEOAUTO_NOTE.md`；扩展 `test_b2d_train_val_overlap.py` 的 parser 容错断言。
- 第 136 轮只读/生成：arXiv 2612.01597 HTML；新增 `repos/ad_models/curbdrive/` + CPU-only `test_curbdrive_contract.py` + `CURBDRIVE_NOTE.md`。
- 第 137 轮只读/生成：HiP-AD `attention.py`/requirements、FA2.3.2 release 元数据 + tag 源码；新增 `repos/ad_models/hipad/fa232/` + `hipad_fa232_fallback.json` + CPU-only `test_hipad_fa232_fallback.py` + `HIPAD_FA232_FALLBACK.md`；更新 FA/wheel/readiness 记录。
- 第 138 轮只读/生成：HF map NPZ 16 KiB range（central directory/local header）、DriveTransformer/Orion-Lite/Bench2Drive-Plan loader 源码；新增 `b2d_map_npz_format.json` + CPU-only `test_b2d_map_npz_format.py` + `B2D_MAP_NPZ_FORMAT.md`；更新 `B2D_ASSET_BUDGET.md`。
- 第 139 轮只读/生成：Town01 base/0.0.4 map（仅 /tmp）、loader 源码；新增 `b2d_map_arr_schema.json` + CPU-only `test_b2d_map_arr_schema.py` + `B2D_MAP_ARR_SCHEMA.md`；更新 `B2D_MAP_NPZ_FORMAT.md` / `B2D_ASSET_BUDGET.md`。
- 第 140 轮只读/生成：old 220 / 0.0.4 val XML waypoints；新增 `b2d_route_lengths.json` + CPU-only `test_b2d_route_lengths.py` + `B2D_ROUTE_LENGTHS.md`；更新 `BENCH2DRIVE_004_VAL.md`。
- 第 141 轮只读/生成：Bench2Drive-Plan `map_processing.py` + Town01 base/0.0.4 `arr`；新增 `b2dplan_mapstore_compat.json` + CPU-only `test_b2dplan_mapstore_compat.py` + `B2DPLAN_MAPSTORE_COMPAT.md`；更新 `BENCH2DRIVE_PLAN_NOTE.md`。
- 第 142 轮只读/生成：`QwenLM/Qwen-Drive-1.0` README/LICENSE、HF `Qwen-Drive-1.0-4B` 元数据；新增 `repos/ad_models/qwendrive/` + CPU-only `test_qwendrive_contract.py` + `QWENDRIVE_NOTE.md`。
- 第 143 轮只读/生成：arXiv 2612.14504 HTML + 项目页；新增 `repos/ad_models/interactvla/` + CPU-only `test_interactvla_contract.py` + `INTERACTVLA_NOTE.md`。
- 第 144 轮只读/生成：Town02/Town10HD base/0.0.4 map（仅 /tmp）、B2D-Plan parser；新增 `b2d_map_town_variants.json` + CPU-only `test_b2d_map_town_variants.py` + `B2D_MAP_TOWN_VARIANTS.md`；更新 map/Plan 记录。
- 第 145 轮只读/生成：0.0.4 Town03/Town07 map（仅 /tmp）；更新 `b2d_map_town_variants.json` / `test_b2d_map_town_variants.py` / `B2D_MAP_TOWN_VARIANTS.md`，确认 StopSign 不是 Town10HD 特例。
- 第 146 轮只读/生成：0.0.4 Town04/Town06 map（仅 /tmp）；继续扩展 `b2d_map_town_variants.json` / test / note，确认 StopSign 在 5/7 抽样 towns 中存在。
- 第 147 轮只读/生成：0.0.4 Town05/Town15 map（仅 /tmp）；扩展 `b2d_map_town_variants.json` / test / note，StopSign 达 7/9 抽样 towns。
- 第 148 轮只读/生成：B2D-Plan `map_processing.py` + patch 文本；新增 `patches/stopsign_skip.patch` + CPU-only `test_b2dplan_stopsign_patch.py` + `B2DPLAN_STOPSIGN_PATCH.md`。
- 第 149 轮只读/生成：arXiv 2611.30389 HTML；新增 `repos/ad_models/agentmot/` + CPU-only `test_agentmot_contract.py` + `AGENTMOT_NOTE.md`。
- 第 150 轮只读/生成：`OscarHuangWind/AutoMoT` release README/agent、HF `Oscar-Huang/AutoMoT` / `NuSync` 元数据；新增 `repos/ad_models/automot/` + CPU-only `test_automot_contract.py` + `AUTOMOT_NOTE.md`。
- 第 151 轮只读/生成：`ShuLiu-ETHZ/BridgeDrive` README/config、HF `liushu-ethz/BridgeDrive` 元数据；新增 `repos/ad_models/bridgedrive/` + CPU-only `test_bridgedrive_contract.py` + `BRIDGEDRIVE_NOTE.md`。
- 第 152 轮只读/生成：`autonomousvision/fail2drive` main/plugin README、LICENSE、environment、team_code config、result parser、HF `SimonGer/fail2drive` 元数据、200 条 `fail2drive_split` route XML；新增 `repos/ad_models/fail2drive/` + CPU-only `test_fail2drive_contract.py` + `FAIL2DRIVE_NOTE.md`。
- 第 153 轮只读/生成：arXiv 2609.19393 PDF/HTML + `Nishad-Sahu/WZPlanner` 404 检查；arXiv 2612.17896 PDF；新增 `repos/ad_models/wzplanner/`、`repos/ad_models/mclvla/` + CPU-only `test_wzplanner_contract.py`、`test_mclvla_contract.py` + `WZPLANNER_NOTE.md`、`MCLVLA_NOTE.md`。
- 第 154 轮只读/生成：arXiv 2612.11112 PDF；arXiv 2607.05133 PDF + `xiaomi-mlab/UNIVERSE` README/config + HF `mengmengliu1998/UNIVERSE` 元数据；新增 `repos/ad_models/actionttt/`、`repos/ad_models/universe/` + CPU-only `test_actionttt_contract.py`、`test_universe_contract.py` + `ACTIONTTT_NOTE.md`、`UNIVERSE_NOTE.md`。
- 第 155 轮只读/生成：arXiv 2609.18623 PDF、`fiveai/five-vla` README/API、项目页；新增 `repos/ad_models/fivevla/` + CPU-only `test_fivevla_contract.py` + `FIVEVLA_NOTE.md`。
- 第 156 轮只读/生成：arXiv 2606.00191 PDF；新增 `repos/ad_models/safe2drive/` + CPU-only `test_safe2drive_contract.py` + `SAFE2DRIVE_NOTE.md`。
- 第 157 轮只读/生成：arXiv 2612.03194 PDF、`lensfa-lzd/PACR`/`Bench2Drive-PACR` README、HF `lensfa/PACR` 元数据、`src/pacr/loss.py`；新增 `repos/ad_models/pacr/` + CPU-only `test_pacr_contract.py` + `PACR_NOTE.md`。
- 第 158 轮只读/生成：arXiv 2611.24719 PDF、`drift-e2e/DRIFT` README/API、项目页；新增 `repos/ad_models/drift/` + CPU-only `test_drift_contract.py` + `DRIFT_NOTE.md`。
- 第 159 轮只读/生成：arXiv 2612.17955 PDF；新增 `repos/ad_models/tdsrft/` + CPU-only `test_tdsrft_contract.py` + `TDSRFT_NOTE.md`。
- 第 160 轮只读/执行：从 `lensfa-lzd/PACR` 快照 `src/pacr`，在 `vla-adapter` torch 2.7.1 CPU（`CUDA_VISIBLE_DEVICES=""`）跑 `test_pacr_cpu_smoke.py`；新增 `PACR_CPU_SMOKE.md`，更新 `PACR/FACTS.json`。
- 第 161 轮只读/生成：`autonomousvision/carla_garage` `leaderboard_2` 的 `longest6_split` 36 XML、combined `longest6.xml`、README/LICENSE；新增 `repos/ad_models/longest6/` + CPU-only `test_longest6_contract.py` + `LONGEST6_NOTE.md`。
- 第 162 轮只读/生成：arXiv 2611.38400 PDF；新增 `repos/ad_models/patronus/` + CPU-only `test_patronus_contract.py` + `PATRONUS_NOTE.md`。
- 第 163 轮只读/生成：arXiv 2607.03182v2 PDF；新增 `repos/ad_models/anchorvla/` + CPU-only `test_anchorvla_contract.py` + `ANCHORVLA_NOTE.md`。
- 第 164 轮只读/生成：arXiv 2602.08440v2 PDF、`steervla.github.io`；新增 `repos/ad_models/steervla/` + CPU-only `test_steervla_contract.py` + `STEERVLA_NOTE.md`。
- 第 165 轮只读/生成：arXiv 2611.23813 PDF/HTML；新增 `repos/ad_models/swift/` + CPU-only `test_swift_contract.py` + `SWIFT_NOTE.md`。
- 第 166 轮只读/执行：`lensfa-lzd/Bench2Drive-PACR` 的 `configs/vehicles.yaml`、`weather_friction.yaml`、`b2d_pacr/vehicles.py`、`agent_wrapper.py` + 本地 S7 rig JSON；新增 `repos/ad_models/pacr/bench2drive_pacr/` + CPU-only `test_pacr_sensor_profile.py` + `PACR_SENSOR_PROFILE.md`。
- 第 167 轮只读/执行：真实 `carla_garage` `RouteParser` + Longest6 split/combined XML + CARLA stub；新增 `test_longest6_parser.py` + `LONGEST6_PARSER.md`。
- 第 168 轮只读/执行：`Bench2Drive-PACR` `tools/evaluate.py`、`runner.py`、`queue.py`、`leaderboard_evaluator.py`、`agent_wrapper.py`、`agents/diffad/agent.py`；新增 `test_pacr_evaluator_validation.py` + `PACR_EVALUATOR_VALIDATION.md`。
- 第 169 轮只读/执行：真实 `carla_garage` RouteParser + B2D 0.0.4 val XML + F2D 200 split XML；新增 `test_b2d_f2d_parser.py` + `B2D_F2D_PARSER.md`，更新 F2D FACTS/note 的 31 条 Base 空 scenario。
- 第 170 轮只读/执行：本地 `leaderboard_0916`、`carla_garage`、`safedrive_vla` B2D、`PACR`、`interfuser` 的 `agent_wrapper*.py` + S7 rig JSON；新增 `test_s7_sensor_limits_cross_eval.py` + `S7_SENSOR_LIMITS_CROSS_EVAL.md`。
- 第 171 轮只读/生成：arXiv 2609.03602v3 PDF、`jinyangwang427.github.io/SV-WAM`；新增 `repos/ad_models/svwam/` + CPU-only `test_svwam_contract.py` + `SVWAM_NOTE.md`。
- 第 172 轮只读/生成：arXiv 2608.07468v5 PDF、GitHub `H-EmbodVis/SimWAM` commit `1433ee7` 源码/config snapshot；新增 `repos/ad_models/simwam/` + CPU-only `test_simwam_contract.py` + `SIMWAM_NOTE.md`；未下载 HF 权重。
- 第 173 轮只读/生成：arXiv 2603.14908v1 PDF/abs、arXiv 2510.12796v2 PDF/abs、GitHub `BraveGroup/DriveVLA-W0` commit `a55766ce` 源码/config snapshot（含 repo_audit）；新增 `repos/ad_models/{perlad,drivevlaw0}/` + `test_perlad_contract.py` + `test_drivevlaw0_contract.py` + `PERLAD_NOTE.md` + `DRIVEVLAW0_NOTE.md`；无 code/权重下载。
- 第 174 轮只读/生成：arXiv 2305.10507 ReasonNet/DOS 资料、arXiv 2604.04198v2 DriveVA PDF/abs、GitHub `opendilab/DOS` commit `59ffe335` + `xiaomi-mlab/DriveVA` commit `a6e6b225` 源码/config snapshot + repo_audit；新增 `repos/ad_models/{dos,driveva}/` + `test_dos_benchmark.py` + `test_driveva_contract.py` + `DOS_BENCHMARK.md` + `DRIVEVA_NOTE.md`；无权重下载。
- 第 175 轮只读/生成：arXiv 2604.02714v2 ExploreVLA PDF/abs、GitHub `zihaosheng/ExploreVLA` commit `8b35212` sparse snapshot + repo_audit；新增 `repos/ad_models/explorevla/` + `test_explorevla_contract.py` + `EXPLOREVLA_NOTE.md`；未下载 HF 权重。
- 第 176 轮只读/生成：arXiv 2412.01718v1 HUGSIM PDF/abs、arXiv 2601.05640v2 SGDrive PDF/abs、GitHub `hyzhou404/HUGSIM` commit `62c690d` + `LogosRoboticsGroup/SGDrive` commit `d25cdce` sparse snapshot + repo_audit；新增 `repos/ad_models/{hugsim,sgdrive}/` + `test_hugsim_contract.py` + `test_sgdrive_contract.py` + `HUGSIM_ENV_NOTE.md` + `SGDRIVE_NOTE.md`；无权重/资产下载。
- 第 177 轮只读/生成：arXiv 2512.19133v1 WorldRFT PDF/abs、GitHub `pengxuanyang/WorldRFT` commit `e59a4b99` repo snapshot；新增 `repos/ad_models/worldrft/` + `test_worldrft_contract.py` + `WORLDRFT_NOTE.md`；确认 repo 仅 LICENSE+占位 readme、无 code/weights。
- 第 178 轮只读/生成：arXiv 2505.20024v2 ReasonPlan PDF/abs、GitHub `Liuxueyi/ReasonPlan` commit `62cd39a8` 源码 snapshot + repo_audit；新增 `repos/ad_models/reasonplan/` + `test_reasonplan_contract.py` + `REASONPLAN_NOTE.md`；无权重/数据下载。
- 第 179 轮只读/生成：arXiv 2512.23421v3 DriveLaW PDF/abs、GitHub `xiaomi-research/drivelaw` commit `243e0e41` sparse snapshot + repo_audit；新增 `repos/ad_models/drivelaw/` + `test_drivelaw_contract.py` + `DRIVELAW_NOTE.md`；无权重下载。
- 第 180 轮只读/生成：arXiv 2606.27504v2 ReWorld PDF/abs、GitHub `xiaomi-research/reworld` commit `7dfacf35` snapshot + repo_audit；arXiv 2512.17370v2 TakeAD PDF/abs（无公开 repo）；新增 `repos/ad_models/{reworld,takead}/` + `test_reworld_contract.py` + `test_takead_contract.py` + `REWORLD_NOTE.md` + `TAKEAD_NOTE.md`；无权重下载。
- 第 181 轮只读/生成：arXiv 2610.28696v1 PCLA-Bridge PDF/abs、GitHub `MasoudJTehrani/PCLA` commit `da66f8f7` 的 `pcla_bridge/` 源码/manifests/agents.json snapshot + repo_audit；arXiv 2611.24192v1 TrajWAM PDF/abs、GitHub `FangWD520/TrajWAM` commit `33f163cd` eval runtime/docs/licenses/XML snapshot + repo_audit；新增 `repos/ad_models/{pcla_bridge,trajwam}/` + `test_pcla_bridge_contract.py` + `test_trajwam_contract.py` + `PCLA_BRIDGE_NOTE.md` + `TRAJWAM_NOTE.md`；无权重下载。
- 第 182 轮只读/生成：PJLab-ADG/DriveArena commit `bab94c5` docs/TrafficManager/WorldDreamer/DrivingAgents key snapshot + arXiv 2408.00415 PDF/abs；GitHub `World4Scorer/World4Scorer` commit `1014600b` bench2drive/navsim/scripts/tools/docs snapshot + arXiv 2609.36438 PDF/abs；新增 `repos/ad_models/{drivearena,world4scorer}/` + `test_drivearena_contract.py` + `test_world4scorer_contract.py` + `DRIVEARENA_NOTE.md` + `WORLD4SCORER_NOTE.md`；无权重下载。
- 第 183 轮只读/生成：arXiv 2609.33737v2 MomWorld PDF/abs、GitHub `modaxiansheng/MomWorld` commit `71c9bdf8` README/navsim overlay/open_loop selected snapshot + repo_audit；arXiv 2612.11204v1 Wander PDF/abs、GitHub `ZyhNoPanic/Wander` commit `86495e2f` README/repo metadata；新增 `repos/ad_models/{momworld,wander}/` + `test_momworld_contract.py` + `test_wander_contract.py` + `MOMWORLD_NOTE.md` + `WANDER_NOTE.md`；无权重下载。
- 第 184 轮只读/生成：arXiv 2610.13453v1 Reflect-VLA PDF/abs、GitHub `luo-yc17/Reflect-VLA` commit `693a45eb` README/tree/repo metadata；arXiv 2605.10426v3 CoWorld-VLA PDF/abs、GitHub `AFARI-Research/CoWorld-VLA` commit `9fd2010d` 推理代码/config/docs/eval/datasets/HMEF/model key files snapshot + repo_audit；新增 `repos/ad_models/{reflect_vla,coworld_vla}/` + `test_reflect_vla_contract.py` + `test_coworld_vla_contract.py` + `REFLECT_VLA_NOTE.md` + `COWORLD_VLA_NOTE.md`；无权重下载（HF 超时）。
- 第 185 轮只读/生成：arXiv 2604.01765v1 DriveDreamer-Policy PDF/abs、GitHub `youngzhou1999/DriveDreamer-Policy` commit `f35fe783` README/infer.py/scripts/config/QwenOFT/action/video/vlm/dataset key files snapshot + repo_audit；arXiv 2610.17903v2 DriveWLA PDF v1/HTML/abs（paper-only）；新增 `repos/ad_models/{drivedreamer_policy,drivewla}/` + `test_drivedreamer_policy_contract.py` + `test_drivewla_contract.py` + `DRIVEDREAMER_POLICY_NOTE.md` + `DRIVEWLA_NOTE.md`；无权重下载（HF 超时）。
- 第 186 轮只读/生成：arXiv 2608.20974v2 WA-JEPA PDF/abs、GitHub `AFARI-Research/WA-JEPA` commit `bec29660` README/docs/configs/eval/HUGSIM planner/models/datasets/scripts/checkpoint/tests snapshot + repo_audit；arXiv 2602.06521v1 DriveWorld-VLA PDF/abs、GitHub `liulin815/DriveWorld-VLA` commit `830b5c04` readme/scripts/configs/ImagineWorld key files/custom navsim dataloader+dataclasses/run_pdm_score_gpu snapshot + repo_audit；新增 `repos/ad_models/{wa_jepa,driveworld_vla}/` + `test_wa_jepa_contract.py` + `test_driveworld_vla_contract.py` + `WA_JEPA_NOTE.md` + `DRIVEWORLD_VLA_NOTE.md`；无权重下载。
- 第 187 轮只读/生成：arXiv 2605.28544v1 DriveWAM PDF/abs、GitHub `chenshi3/DriveWAM` commit `3adfdf1e` 全代码/配置/脚本/prompts snapshot + repo_audit；arXiv 2601.22032v2 Drive-JEPA PDF/abs、GitHub `linhanwang/Drive-JEPA` commit `548bb821` NAVSIM v1/v2 核心代码/configs/scripts/vendored vjepa2 license+config snapshot + repo_audit；新增 `repos/ad_models/{drivewam,drivejepa}/` + `test_drivewam_contract.py` + `test_drivejepa_contract.py` + `DRIVEWAM_NOTE.md` + `DRIVEJEPA_NOTE.md`；无权重下载。
- 第 188 轮只读/生成：arXiv 2603.24581v2 Latent-WAM PDF/abs、GitHub `yukki555/Latent-WAM` commit `504508a7` 核心 agent/model/config/checkpoint/features/eval/docs/scripts/tests snapshot + repo_audit；arXiv 2605.09701v1 DriveFuture PDF/abs、GitHub `damonxzhou/DriveFuture` commit `c41dbafe` README/PNG/2-byte submission.pkl + repo_audit；新增 `repos/ad_models/{latent_wam,drivefuture}/` + `test_latent_wam_contract.py` + `test_drivefuture_contract.py` + `LATENT_WAM_NOTE.md` + `DRIVEFUTURE_NOTE.md`；无权重下载。
- 第 189 轮只读/生成：arXiv 2611.30022v1 MOVER PDF/abs + GitHub search（无官方 repo）；arXiv 2611.35081v1 EponaX PDF/abs、GitHub `GarlicBa/EponaX` commit `2918617e` README/package/benchmark-data/publication/demo-manifest snapshot + repo_audit；新增 `repos/ad_models/{mover,eponax}/` + `test_mover_contract.py` + `test_eponax_contract.py` + `MOVER_NOTE.md` + `EPONAX_NOTE.md`；无权重下载。
- 第 190 轮只读/生成：arXiv 2612.21380v1 DriveDistill PDF/abs、GitHub `jehrenstonemann/DriveDistill` commit `a26affaa` README/LICENSE/SimLingo agent/config/encoder/train/eval/routes/notices/OmniDrive snapshot + repo_audit；arXiv 2604.10856v1 BridgeSim PDF/abs、GitHub `VAIL-UCLA/BridgeSim` commit `d8495aff` tree/README/setup/env/docs/evaluation/TTA scorer/calibrator/adapters snapshot + repo_audit；新增 `repos/ad_models/{drivedistill,bridgesim}/` + `test_drivedistill_contract.py` + `test_bridgesim_contract.py` + `DRIVEDISTILL_NOTE.md` + `BRIDGESIM_NOTE.md`；无权重下载。
- 第 191 轮只读/生成：arXiv 2612.22840v1 Reins PDF/abs、GitHub `valeoai/Reins` commit `1b7b58b` tree/README/LICENSE/AGENTS/USAGE/prompts/config/agent/code_runner/mcp/tfv6/perception/setup scripts/patch/route lists/F2D vendored notices snapshot + repo_audit；arXiv 2612.22782v1 KKT-Driving PDF/abs、GitHub `lechenh/KKT-Driving` commit `47369611` tree/README/CACHE/SHA/requirements/smoke/train/kkt/*.py/results snapshot + repo_audit；新增 `repos/ad_models/{reins,kkt_driving}/` + `test_reins_contract.py` + `test_kkt_driving_contract.py` + `REINS_NOTE.md` + `KKT_DRIVING_NOTE.md`；无权重下载。
- 第 192 轮只读/生成：arXiv 2612.04922v1 C2R PDF/abs、GitHub `Mashiroln/Coarse2Refine` commit `a5796bf` README/LICENSE/navsim_eval C2R agent+prompt+stats/eval script/configs c2r/docs/scripts/datasets/stats snapshot + repo_audit；arXiv 2612.22137v1 GaLaDrive PDF/abs、GitHub `SYangKay/GaLaDrive` commit `fade8450` README/pyproject/environment/configs/docs/navsim_agent/cameras/pretrained/wam_contract/checkpoints README/THIRD_PARTY_NOTICES snapshot + repo_audit；新增 `repos/ad_models/{coarse2refine,galadrive}/` + `test_c2r_contract.py` + `test_galadrive_contract.py` + `C2R_NOTE.md` + `GALADRIVE_NOTE.md`；无权重下载。
- 第 193 轮只读/生成：arXiv 2612.22613v1 DriveRSI PDF/abs、GitHub `DriveRSI/DriveRSI` commit `833b899` README/LICENSE/docs/environment/config/eval/HUGSIM/latency snapshot + repo_audit；arXiv 2612.17126v2 JoLI PDF/abs、GitHub `stephecw/JoLI` commit `55efd407` README/LICENSE/NOTICE/REPRODUCTION/GENERATION/PROTOCOLS/configs/requirements/generate snapshot + repo_audit；新增 `repos/ad_models/{driversi,joli}/` + `test_driversi_contract.py` + `test_joli_contract.py` + `DRIVERSI_NOTE.md` + `JOLI_NOTE.md`；无权重下载。
- 第 194 轮只读/生成：arXiv 2612.12541v1 DriveMoT PDF/abs/项目页（无公开代码/权重）；arXiv 2612.10382v1 RELACS/COCA PDF/abs、GitHub `eraycakar/relacs` commit `20a3c0ee` README/LICENSE/docs/requirements/scripts/src model/evaluate/predict/train snapshot + repo_audit；新增 `repos/ad_models/{drivemot,relacs}/` + `test_drivemot_contract.py` + `test_relacs_contract.py` + `DRIVEMOT_NOTE.md` + `RELACS_NOTE.md`；无权重/数据下载。
- 第 195 轮只读/生成：arXiv 2612.16385v1 DriveSurgeon PDF/项目页（链接 GitHub `lzrbit/DriveSurgeon`/HF dataset，clone 超时未核）；arXiv 2612.22690v1 MARCS PDF（paper-only）；新增 `repos/ad_models/{drivesurgeon,marcs}/` + `test_drivesurgeon_contract.py` + `test_marcs_contract.py` + `DRIVESURGEON_NOTE.md` + `MARCS_NOTE.md`；无权重/数据下载。
- 第 196 轮只读/生成：arXiv 2612.12009v1 GlanceDrive PDF/项目页（Code coming soon，无代码/权重）；arXiv 2612.22746v1 ReWAM PDF/项目页/GitHub API+raw config/agent/eval/README/commit（无根 LICENSE，HF 权重超时未核）；新增 `repos/ad_models/{glancedrive,rewam}/` + `test_glancedrive_contract.py` + `test_rewam_contract.py` + `GLANCEDRIVE_NOTE.md` + `REWAM_NOTE.md`；无权重/数据下载。
- 第 197 轮只读/生成：arXiv 2612.07204v1 CS-WAM PDF/abs（paper-only，无代码/权重）；arXiv 2612.05215v1 GaussPilot PDF/项目页（无代码/权重）；新增 `repos/ad_models/{cswam,gausspilot}/` + `test_cswam_contract.py` + `test_gausspilot_contract.py` + `CSWAM_NOTE.md` + `GAUSSPILOT_NOTE.md`；无权重/数据下载。
- 第 198 轮只读/生成：arXiv 2612.18155v1 NAVSIMv2+ PDF/项目页（Code soon/Dataset soon，无代码/数据）；arXiv 2612.14923v1 CARLAcoustics PDF/abs + 公开 GitLab `carlacoustics` main commit `395b350` 静态/代码级审计（LICENSE/README/requirements/main/config/coords/soundengine/CI/tests snapshot，无音频资产下载）；新增 `repos/ad_models/{navsimv2plus,carlacoustics}/` + `test_navsimv2plus_contract.py` + `test_carlacoustics_contract.py` + `NAVSIMV2PLUS_NOTE.md` + `CARLACOUSTICS_NOTE.md`；无权重/数据下载。
- 第 199 轮只读/生成：arXiv 2612.02878v1 Loop2Scenic PDF/abs/项目页（无代码/权重/prompts）；arXiv 2612.17071v2 DriveVerse PDF/abs/项目页/GitHub repo commit `f0b7340` 静态/代码级审计（README/source/score/paper_scores/benchmark_data/docs/data-results 关键文件 snapshot）；在 /tmp clone 用系统 Python3 CPU-only 运行 `driveverse score` 精确复现 Table 2（输出存 `table2_repro.json`）；新增 `repos/ad_models/{loop2scenic,driveverse}/` + `test_loop2scenic_contract.py` + `test_driveverse_contract.py` + `LOOP2SCENIC_NOTE.md` + `DRIVEVERSE_NOTE.md`；无权重/数据下载。
- 第 200 轮只读/生成：arXiv 2612.13933v1 SpecRender PDF/项目页（coming soon 占位，无代码/权重）；arXiv 2612.21626v1 RCGOcc PDF/abs（paper-only，无代码/权重）；新增 `repos/ad_models/{speculativerendering,rcgocc}/` + `test_specrender_contract.py` + `test_rcgocc_contract.py` + `SPECRENDER_NOTE.md` + `RCGOCC_NOTE.md`；无权重/数据下载。
- 第 201 轮只读/生成：arXiv 2612.06007v1 DriveZip PDF/abs（paper-only，无代码/权重）；arXiv 2612.06583v1 CarlAnomaly PDF/abs/站点 `carlanomaly.de`/GitHub `carlanomaly/{devkit,baselines}` 静态/代码级审计（commit `e028a047`/`bc5ece17`，14 文本/代码文件 snapshot，未下载 1.3TB 数据与 checkpoints）；新增 `repos/ad_models/{drivezip,carlanomaly}/` + `test_drivezip_contract.py` + `test_carlanomaly_contract.py` + `DRIVEZIP_NOTE.md` + `CARLANOMALY_NOTE.md`；无权重/数据下载。
- 第 202 轮只读/生成：arXiv 2612.13257v1 BATPriors PDF/abs（paper-only，无代码/权重）；arXiv 2612.19363v1 Weight-Space Programming for Autonomous Driving PDF/abs（paper-only，无代码/权重，仅 ref [1] blog）；新增 `repos/ad_models/{batpriors,wsp_ad}/` + `test_batpriors_contract.py` + `test_wsp_ad_contract.py` + `BATPRIORS_NOTE.md` + `WSP_AD_NOTE.md`；无权重/数据下载。
- 第 203 轮只读/生成/CPU校验：arXiv 2612.13518v1 OverDrive PDF/abs + GitHub `jzstark/OverDrive-Serving` commit `04c547f` 静态/代码级审计（Apache-2.0，489 files，65 files snapshot；snapshot 内 pytest test_core.py 19 passed CPU-only）；arXiv 2612.05887v1 PlanChange/AARI PDF/abs（paper-only，code/protocol/data will be released 未发布，GitHub 检索 0）；新增 `repos/ad_models/{overdrive,planchange}/` + `test_overdrive_contract.py` + `test_planchange_contract.py` + `OVERDRIVE_NOTE.md` + `PLANCHANGE_NOTE.md`；未下载权重/数据，未跑 GPU/CARLA。
- 第 204 轮只读/生成/CPU校验：arXiv 2612.19481v1 CARLA/SUMO Inertial PDF/abs + GitHub `H-IAAC/simulated_driving_behavior` commit `6a176c8` 静态/代码级审计（LGPL-3.0，261 files/381.7MB，39 files snapshot，未下载 381.7MB 数据）；CPU 纯 Python 读 metrics CSV 四舍五入复现论文 Table4/5/6 25/25 行并发现 window_size=10/step=5 与论文 10s/5s 差异；arXiv 2612.15629v1 OOD-Aware PnP/LAPnP PDF/abs（paper-only，无代码/权重，GitHub 检索 0）；新增 `repos/ad_models/{carlasumo_inertial,oodaware_pnp}/` + `test_carlasumo_inertial_contract.py` + `test_oodaware_pnp_contract.py` + `CARLASUMO_INERTIAL_NOTE.md` + `OODAWARE_PNP_NOTE.md`；未下载数据集/权重，未跑 GPU/CARLA/SUMO/训练。
- 第 205 轮只读/生成：arXiv 2612.21471v1 LaVLA PDF/abs（paper-only，无代码/权重，GitHub 检索 0）；arXiv 2612.17894v1 RigSplat PDF/abs（paper-only，无代码/poses，nuScenes poses/eval protocol 未来 release 承诺，GitHub 检索 0）；新增 `repos/ad_models/{lavla,rigsplat}/` + `test_lavla_contract.py` + `test_rigsplat_contract.py` + `LAVLA_NOTE.md` + `RIGSPLAT_NOTE.md`；未下载权重/数据，未跑 GPU/CARLA/NAVSIM/PAI-AV/AlpaSim/渲染。
- 第 206 轮只读/生成/CPU校验：arXiv 2612.22550v1 ACTA PDF/abs + GitHub `my-rice/acta-agentic-control` commit `7ff1281` 静态/代码级审计（328 files/104.6MB，README 称 MIT 但无根 LICENSE；32 files snapshot；CPU 纯 Python 检查 21 参数/9 MPC bounds/不变量/baseline record/rerun TSV 一致，发现 paper Table5 baseline 39.5s/0.185 vs master 39.6s/0.1815/rerun 0.1859）；arXiv 2612.19520v1 ChassisHarness PDF/abs（paper-only 无代码/权重/项目链接，GitHub 检索 0；CarSim 27-DOF 非 CARLA）；新增 `repos/ad_models/{acta,chassisharness}/` + `test_acta_contract.py` + `test_chassisharness_contract.py` + `ACTA_NOTE.md` + `CHASSISHARNESS_NOTE.md`；未下载 CARLA/LLM/权重/数据，未跑 CARLA/Claude API/CarSim/LLM。
- 第 207 轮只读/生成：arXiv 2612.10347v1 RAMACoBench PDF/abs（paper-only 无代码，GitHub 检索 0，CARLA 版本未写；async 实时闭环基准/时间分辨指标）；arXiv 2612.02001v1 LCEM PDF/abs + 代码 URL 可用性检查（论文称 `cisimon7/LCEM-Autonomous-Driving`，HTTP 404，GitHub API/搜索 0；CA 0.9.15 特权 latent-CEM 策略）；新增 `repos/ad_models/{ramacobench,lcem}/` + `test_ramacobench_contract.py` + `test_lcem_contract.py` + `RAMACOBENCH_NOTE.md` + `LCEM_NOTE.md`；未下载 CARLA/权重/数据，未跑 GPU/CARLA/JAX/Leaderboard。
- 第 208 轮只读/生成/CPU校验：arXiv 2611.06453v1 Failure-Boundary Profiles PDF/abs + GitHub `speedym/failure-boundary-profiles` tag `v1.0-paper` commit `1e1f6cb` 静态/代码级审计（2,893 files/643.5MB，复合 CC BY4.0+MIT+MIT LICENSE；snapshot 代码/清单；CPU 解析 PUBLIC_EXPORT/PUBLIC_PROOF + 导入 released decision.py/boundary.py 合成检查通过；未下载 1.5–14GB/campaign HF bundles/checkpoints）；arXiv 2602.23499v4 TaCarla PDF/abs + GitHub `atg93/TaCarla-Visualization` commit `d3e8c7b` 静态审计（8 files，无 LICENSE，仅可视化，HF 元数据超时）；新增 `repos/ad_models/{failure_boundary,tacarla}/` + `test_failure_boundary_contract.py` + `test_tacarla_contract.py` + `FAILURE_BOUNDARY_NOTE.md` + `TACARLA_NOTE.md`；未下载 CARLA/Isaac/权重/数据，未跑 GPU/CARLA/Isaac/PySpark/Streamlit。
- 第 209 轮只读/生成：arXiv 2612.14180v1 Out of Nowhere/OoN-Bench PDF/abs（paper-only 无代码/数据，GitHub 检索 0；视频 VRU 植入/安全压力测试）；arXiv 2611.13494v1 When2Go PDF/abs（paper-only 无官方 repo/权重，GitHub 检索 0；CARLA0.9.10.1/0.9.12 合作式 LiDAR-only Class B 意图共享，CC BY-NC-SA）；新增 `repos/ad_models/{out_of_nowhere,when2go}/` + `test_out_of_nowhere_contract.py` + `test_when2go_contract.py` + `OUT_OF_NOWHERE_NOTE.md` + `WHEN2GO_NOTE.md`；未下载 CARLA/视频扩散/权重/数据，未跑 GPU/CARLA/V2Xverse/InterDrive/MDrive。
- 第 210 轮只读/生成/CPU校验：arXiv 2611.08111v2 NegWAM PDF/abs + GitHub `Zizizi-hao/NegWAM` commit `7ef835e` 代码级/静态审计（Apache-2.0，205 files，135 Python AST解析，snapshot完整代码；env/config/agent/eval脚本断言通过；v1→v2 NumPy cache分数修正40.4→36.3/93.3→90.3；HF权重/数据未下载）；arXiv 2609.17247 DriveMCP PDF/abs（v2 PDF12页，paper-only无官方代码/权重，abs/PDF元数据不一致，CARLA0.9.16 ADAS supervisor）；新增 `repos/ad_models/{negwam,drive_mcp}/` + `test_negwam_contract.py` + `test_drive_mcp_contract.py` + `NEGWAM_NOTE.md` + `DRIVEMCP_NOTE.md`；未下载权重/数据，未跑 GPU/CARLA/NAVSIM/HUGSIM/MCP。
- 第 211 轮只读/生成/CPU校验：arXiv 2612.13112v1 YoJo PDF/abs + GitHub `docilio/yojo` commit `76991fa` 代码级审计（code MIT/maps ODbL，87 files，snapshot 48 files，22 Python AST通过，snapshot CPU planner复现946边/18受影响/4/300+10/150；videos/GPX/ledger未下载）；arXiv 2612.20481v1 Standards-Guided Agentic AI Work-Zone Inspection PDF/abs（paper-only无repo/代码/KG/数据，GitHub检索0；MUTCD/Wisconsin手册KG+3施工区巡检）；新增 `repos/ad_models/{yojo,work_zone_inspection}/` + `test_yojo_contract.py` + `test_work_zone_inspection_contract.py` + `YOJO_NOTE.md` + `WORK_ZONE_INSPECTION_NOTE.md`；未下载权重/数据，未调用 Jev API/LLM API/未跑 GPU/CARLA。
- 第 212 轮只读/生成/CPU校验：arXiv 2608.11777v2 VOLA PDF/abs + GitHub `TUM-AVS/VOLA` commit `936fec0` 代码级审计（49 files，34 Python AST，无LICENSE；CLI默认vs Table5/config dataclass、合成11类rank mask脚本、K(1280,720,90) CPU检查；HF权重/CARLA数据未下载）；arXiv 2612.22654v1 PRE-ACT+ PDF/abs + GitHub `giddyyupp/PRE-ACT-plus` commit `ebc2256` 代码级审计（45 files，31 Python AST，无LICENSE；exp_above_linear目标公式AST/旧metrics原语CPU检查；发现Table14 TOA/σpre/新Separation Score未实现；权重/视频未下载）；新增 `repos/ad_models/{vola,preact_plus}/` + `test_vola_contract.py` + `test_preact_plus_contract.py` + `VOLA_NOTE.md` + `PREACT_PLUS_NOTE.md`；未下载权重/数据，未跑 GPU/CARLA/torch。
- 第 213 轮只读/生成/CPU校验：arXiv 2612.14725v1 CoVL-Bench/CoVL-Drive PDF/abs + GitHub `buaa-linx/CoVL-Bench` commit `eedb97e` 占位repo审计（仅 README.md 1 file/无LICENSE/Coming Soon；AAAI 2027 per repo/PDF；无code/data可跑）；arXiv 2612.16599v1 SL-MAP PDF/abs（ITSC 2026；无SL-MAP代码/数据；外部 SUBJ库 commit `6e36923` MIT 29 files/184KB snapshot+静态审计；本机缺Eigen3/pybind11未构建）；新增 `repos/ad_models/{covl_bench,sl_map}/` + `test_covl_bench_contract.py` + `test_sl_map_contract.py` + `COVL_BENCH_NOTE.md` + `SL_MAP_NOTE.md`；未下载权重/数据，未跑 GPU/CARLA。
- 第 214 轮只读/生成/CPU校验：arXiv 2405.09111v2 CarDreamer PDF/abs + GitHub `ucd-dare/CarDreamer` commit `1601324` 代码级审计（179 files/147 Python AST，PyYAML common/tasks配置，stub动作映射CPU测试，root自定义UC Regents非商业许可+vendored DreamerV2/V3 MIT；CARLA0.9.15/Gym0.12.5；无CARLA/GPU/权重）；arXiv 2607.13410v3 DynaDreamer PDF/abs（paper-only无代码/权重，CarDreamer CARLA0.9.15 Town03；结果/局限审计）；新增 `repos/ad_models/{cardreamer,dynadreamer}/` + `test_cardreamer_contract.py` + `test_dynadreamer_contract.py` + `CARDREAMER_NOTE.md` + `DYNADREAMER_NOTE.md`；未下载权重/数据，未跑 GPU/CARLA。
- 第 215 轮只读/生成/CPU校验：arXiv 2612.20007v1 ROS-EVS PDF/abs（paper-only无代码/权重，3DGS外推视角合成 Co-Seed/RDC/SurfGuide；Waymo/CARLA结果与局限审计）；arXiv 2612.20349v1 UniDriveDreamer2 PDF/abs（paper-only无代码/权重，几何引导双流扩散RGB+LiDAR生成；nuScenes FID2.63/FVD10.31与下游/消融审计）；新增 `repos/ad_models/{ros_evs,unidrivedreamer2}/` + `test_ros_evs_contract.py` + `test_unidrivedreamer2_contract.py` + `ROS_EVS_NOTE.md` + `UNIDRIVEDREAMER2_NOTE.md`；未下载权重/数据，未跑 GPU/CARLA。
- 第 216 轮只读/生成/CPU校验：arXiv 2612.20678v1 Can a Driving World Model Take Both Exits? PDF/abs（paper-only无代码/权重，三阶段counterfactual identifiability审计；channel sufficiency/interaction thresholds/observer error结果与局限审计）；arXiv 2612.14304v1 CA-DBRMs PDF/abs（paper-only综述/立场章节，8个CA-DBRM/Table1验证材料/Table2法规标准/preventable boundary/开放挑战审计）；新增 `repos/ad_models/{wm_both_exits,ca_dbrms}/` + `test_wm_both_exits_contract.py` + `test_ca_dbrms_contract.py` + `WM_BOTH_EXITS_NOTE.md` + `CA_DBRMS_NOTE.md`；未下载权重/数据，未跑 GPU/CARLA。
- 第 217 轮只读/生成/CPU校验：arXiv 2612.11749v1 OpenCDA-MARL PDF/abs + GitHub radar-lab/OpenCDA-MARL commit4304580 v2.2.1 代码级审计（稀疏 snapshot/440 Python AST 86,782 lines/52 YAML/纯 Python action_space 合约测试/许可证与 CARLA 支持docs；排除未下载 wheels/assets/bundled checkpoints）；arXiv 2612.16394v1 PaDO PDF/abs + GitHub cvlab-uos/PaDO repo占位核验（仅README 7字节/无LICENSE/无代码权重）；新增 `repos/ad_models/{opencda_marl,pado}/` + `test_opencda_marl_contract.py` + `test_pado_contract.py` + `OPENCDA_MARL_NOTE.md` + `PADO_NOTE.md`；未下载权重/数据/包，未跑 GPU/CARLA/SUMO/torch。
- 第 218 轮只读/生成/CPU校验：arXiv 2612.14063v1 Learn from Color, Deploy without it PDF/abs + GitHub k-shenbagaraj/learn-from-color commit0cf622a inference-only 代码级审计（16文件snapshot/8 Python AST/纯numpy geometry.py合约测试/无根LICENSE+DINOv3条款/requirements+Dockerfile CUDA12.8 BF16/HF权重未下载）；arXiv 2612.21097v1 LiRA-Merge PDF/abs + GitHub wooseong97/LiRA-Merge repo占位核验（仅README+overview图片/无LICENSE/无代码权重，AAAI 2027）；新增 `repos/ad_models/{learn_from_color,lira_merge}/` + `test_learn_from_color_contract.py` + `test_lira_merge_contract.py` + `LEARN_FROM_COLOR_NOTE.md` + `LIRA_MERGE_NOTE.md`；未下载权重/数据，未跑 GPU/CARLA/torch/CUDA/ROS。
- 第 219 轮只读/生成/CPU校验：arXiv 2612.14275v2 R2V-LiDARGen PDF/abs + GitHub runyih/r2v_lidargen 项目页repo核验（静态网站/无LICENSE/无代码权重，commit87cab8c5，R2V-Dataset未下载）；arXiv 2612.14576v1 SRCE PDF/abs（paper-only无代码/权重，Measurement在审preprint，Tsinghua）；新增 `repos/ad_models/{r2v_lidargen,srce}/` + `test_r2v_lidargen_contract.py` + `test_srce_contract.py` + `R2V_LIDARGEN_NOTE.md` + `SRCE_NOTE.md`；未下载权重/数据，未跑 GPU/CARLA/A100。
- 第 220 轮只读/生成/CPU校验：arXiv 2612.20986v1 Intelligent Driver Monitoring During Automation Supervision PDF/abs（paper-only human-factors/DMS，UT Austin，12驾驶员固定基座模拟器，5注视指标/observed-nominal概率偏差检测；无代码/数据）；arXiv 2612.14212v1 Autonomous Driving as Physical AI Coach PDF/abs（paper-only human-subjects试点，IEEE SMC 2026 DOI，Toyota Research Institute，N=8 AD ride-along vs视频；无代码/数据）；新增 `repos/ad_models/{dms_gaze,ad_coach}/` + `test_dms_gaze_contract.py` + `test_ad_coach_contract.py` + `DMS_GAZE_NOTE.md` + `AD_COACH_NOTE.md`；未下载权重/数据，未跑 GPU/CARLA/模拟器/车辆。
- 第 221 轮只读/生成/CPU校验：arXiv 2612.13616v1 A Taxonomy of Remote Support Functions PDF/abs（paper-only human-factors taxonomy，WMG Warwick，38情境/37 in scope，5类/7边界规则/11关系；ancillary补充工作簿未下载；无代码）；arXiv 2612.18544v1 BR-RoadDefects-GoPro PDF/abs + GitHub raoni-teixeira/br-roaddefects-gopro commitf0097da 代码级审计（全量50文件snapshot，MIT LICENSE，38 Python AST/3,525行，8 YAML，tests/test_index.py 4/4 CPU pass，Zenodo CC BY4.0数据集与权重未下载）；新增 `repos/ad_models/{remote_support_taxonomy,br_roaddefects_gopro}/` + `test_remote_support_taxonomy_contract.py` + `test_br_roaddefects_gopro_contract.py` + `REMOTE_SUPPORT_TAXONOMY_NOTE.md` + `BR_ROADDEFECTS_GOPRO_NOTE.md`；未下载权重/数据，未跑 GPU/CARLA/数据集。
- 第 222 轮只读/生成/CPU校验：arXiv 2612.20092v1 M2Gaze PDF 部分抓取（约25MB未完成）/abs/项目页 + GitHub Zixin-Ma/M2Gaze commit e13cc1a 代码级审计（全量78文件snapshot，51 Python AST/8,426行，benchmark gzip archives 19,800/19,785 counts+groups，numpy metrics helpers测试；无根LICENSE，README dataset badge CC BY-NC4.0/ModelScope未下载/checkpoints TODO，CUDA+C++17+torch2.10管线；合成10视角cabin+road多乘员3D gaze数据集/基准，非planner/CARLA）；arXiv 2612.14077v1 Tartan* PDF/abs/项目页（28页/12表/22图，CC BY4.0，PDF解析；109h手持多模态 raw mmWave radar/thermal/event+LiDAR/RGB/IMU，train84.4h/test21.3h，SLAM中位ATE5.8cm/rot0.51°，41 test traces，power law α0.08–0.16，radar/thermal低光稳健，80ms孔径饱和；项目页链接 GitHub RadarML/tartanstar 404/检索0，dataset CC-BY4.0/SDK MIT声明但代码未取得）；新增 `repos/ad_models/{m2gaze,tartanstar}/` + `test_m2gaze_contract.py` + `test_tartanstar_contract.py` + `M2GAZE_NOTE.md` + `TARTANSTAR_NOTE.md`；未下载权重/数据，未跑 GPU/CARLA/数据集。
- 第 223 轮只读/生成/CPU校验：arXiv 2612.13599v1 EventPilot abs/HTML/项目页 + GitHub DylanOrange/EventPilot commit 9592bb2 代码级审计（snapshot code/ 56 文件/0.53MB 排除3张PNG，Apache-2.0 LICENSE，39 Python AST/6,719 行，3 YAML/6 dataprep JSON，scoring.py 纯 Python 测试；1,763,327 QA/21 题型/8 数据集，CC BY-NC-SA4.0 数据集 ~1.8TB 与 HF checkpoints 未下载；Table2/3/5 结果与 latency 审计；非 CARLA 闭环/S7 无事件相机）；arXiv 2612.00943v1 SpikeFuser abs/PDF（23页含补充，CC BY4.0，PDF解析；CARLA Longest6 36 routes×3 seeds，T=4 44.8 DS@28.4mJ，adaptive 44.1 DS@20.6mJ，能量估计非硬件实测；链接 GitHub Aref7792/Spikefuser API 404/检索0；paper-only）；新增 `repos/ad_models/{eventpilot,spikefuser}/` + `test_eventpilot_contract.py` + `test_spikefuser_contract.py` + `EVENTPILOT_NOTE.md` + `SPIKEFUSER_NOTE.md`；未下载权重/数据，未跑 GPU/CARLA/数据集。
- 第 224 轮只读/生成/CPU校验：arXiv 2612.04460v1 ConVeRT abs/PDF/HTML（10页/6表/3图，PDF解析；UCF/LMU；CARLA0.9.16+CaRL+PPO-Lagrangian离线VLM约束+验证器；论文结果/局限审计；no code GitHub title search0；paper-only）；arXiv 2612.14329v1 NoMaD Obstacle Avoidance abs/HTML（HTML全文6表I–VI/5图解析，PDF下载超时/部分；Waterloo；training-free goal-fusion重加权+hybrid expert encoder-only微调；Town03/04/05/Town10HD_Opt结果与局限；no code GitHub search0；paper-only）；新增 `repos/ad_models/{convert_weather,nomad_obstacle}/` + `test_convert_weather_contract.py` + `test_nomad_obstacle_contract.py` + `CONVERT_WEATHER_NOTE.md` + `NOMAD_OBSTACLE_NOTE.md`；未下载权重/数据，未跑 GPU/CARLA。
- 第 225 轮只读/生成/CPU校验：arXiv 2612.06567v1 SirenScene abs/HTML/PDF（26页/6图/17表，PDF解析；RIT等；8 CARLA场景/58配置/10开源I2V模型×2 seeds=1,160视频；map-grounded重建与三维度指标；论文结果/失败模式/成本审计；no code URL GitHub search0；paper-only）；arXiv 2612.07925v1 proLearner abs/HTML（8页/10图/3主表，HTML全文解析，PDF部分；NYU Tandon等；CMDP/SAC教练约束安全带+WC摩擦带认证+5阶段课程；CARLA+真车G-Mini；Table II/III结果与局限审计；no code URL GitHub search0；paper-only）；新增 `repos/ad_models/{sirenscene,prolearner}/` + `test_sirenscene_contract.py` + `test_prolearner_contract.py` + `SIRENSCENE_NOTE.md` + `PROLEARNER_NOTE.md`；未下载权重/数据，未跑 GPU/CARLA。
- 第 226 轮只读/生成/CPU校验：arXiv 2612.16215v1 ODSE abs/PDF/HTML（Preprint22页/15表/11图，PDF解析；UTokyo/Alberta；ODSE+PBRS CARLA0.9.13 VLM-RL基准；结果/消融/跨town/局限审计；no code GitHub search0；paper-only）；arXiv 2612.19361v1 Taming Uncertainty abs/PDF（12页/10图/1表，PDF解析；2025 IEEE ICST DOI；DENSO/AIT；Scenic/VerifAI/CARLA/RTAMT关键场景参数不确定性IG敏感性分析；结果/威胁审计；no code GitHub title search0；paper-only）；新增 `repos/ad_models/{odse,taming_uncertainty}/` + `test_odse_contract.py` + `test_taming_uncertainty_contract.py` + `ODSE_NOTE.md` + `TAMING_UNCERTAINTY_NOTE.md`；未下载权重/数据，未跑 GPU/CARLA。
- **未运行**：CARLA、模型推理、训练、Docker、systemd；未下载权重。

## 6. 风险 / 注意事项

- 不要把“公开权重”等同于“可直接商用”；逐个看 license。
- 不要把 nuScenes 开环指标（VAD/SparseDrive/Senna/Hydra-MDP）当作 CARLA 闭环能力。
- 不要把 Bench2Drive 数据/模型直接混入 IVFC 训练；官方 LICENSE 是 CC-BY-NC-ND，HF 卡虽写 Apache-2.0 但冲突未解，保守按 CC BY-NC-ND 禁止衍生。
- LEAD/CaRL 的施工区能力依赖场景元数据；在自建 S5 场景里必须显式注册 `InvadingTurn`（obstacle=left）或 `ConstructionObstacle`（obstacle=right/通用），否则会复现 PCLA 的“停车”现象。
- 任何 GPU/CARLA smoke 先确认工作站空闲、与主训练串行，并记录命令/结果；不要在 8GB 本机跑 7B/CARLA。

## 7. 下一步执行顺序

1. 与协调方确认工作站 3090/CARLA 空闲窗口；使用 **LEAD 修改版** `3rd_party/leaderboard/expert/scenario_runner`（不要用官方 v0.9.16），并按 `plan_s5_bridge.py` 的 obstacle side 选择 `InvadingTurn`（left）或 `ConstructionObstacle`（right）；`ActiveScenario` 字段已按源码核对。
2. 先跑 LEAD expert 的 1 条 S5（left 用 S5-0004，right 用 S5-0007），验证 `active_scenarios` 非空、memory 字段正确、route 被平移；right case 先应用 `lead_construction_proxy.patch` + `lead_construction_meshes.patch`（CPU 集成校验已通过，见 `S5_TEACHER_PATCH_INTEGRATION.md`），运行时打印 `speed_limit`/`distance_to_scenario_obstacle`/target speed；城市 30/50 km/h 预期 **6.75**（25–40m），不要只等 10.0。**LEAD 学生全量训练不适合 3090**，只做教师/推理。
3. 若 LEAD 通过，批量采集 S5 教师数据；若不通过，转 CaRL v1.1 做同样验证。**CaRL 用隔离的 0.9.15 栈跑 eval，不要移植完整训练栈**；若必须 0.9.16，只试 eval-only 并 patch `route_index`。PDM-Lite 对照按 side 选 `InvadingTurn` tuple（left）/ `ConstructionObstacle` tuple（right），或复用既有 cone sidecar（left）。
4. 优先做 **SafeDriveVLA 单帧 smoke**：先核对 released `config.yaml`、V-JEPA2 `vitl.pt`、predictor `latest.pt`，确认 `predictor_ckpt` 非空；再测单前视 + InternVL3-1B + FP32 V-JEPA2 的 3090 显存/延迟/128-token 生成；输出 20 path + 10@4Hz 需重采样到 6×2。注意 110° 前视 vs fixed-rig 64.56° 是 2.26× 覆盖差，smoke 必须记录 FOV 风险，不能只看能否跑通。全量过重时先用 `baseline_mode` 验证接口，但它不是论文主结果。
5. **SparseDriveV2** 作为 6V 主候选：**license surface 已审计**——B2D 代码 MIT（=upstream SparseDrive MIT）、main Apache、HF 权重无声明；**权重 license 仍需作者确认**；fixed-rig 6/6 相机名匹配，但 FOV 不同；标定包 `sparsedrivev2_fixed_rig_calib.json` 已生成；**`bev` 只是可视化**，no-BEV patch 已通过 CPU/AST 校验；输出适配、6V 相机包、`ModelInputWithCameras` wrapper、`ModelInputCameras` 子类字段、6V pipeline smoke、remote base64 `cameras` envelope、fixed-rig 预处理/轴系、按 name 分派 dispatcher、checkpoint 846 MiB/sha 盘点、6V cameras HTTP loopback、相机 x 轴几何（全 6 路，不翻图）、输出→controller 集成已通过 CPU 校验；顺序：隔离 fork 应用 patch（native K + `@ C` + `.T`，constructor 前）→ 正式 service `cameras` 解码接线/正式字段 → 真实图像 sign smoke → CARLA。**Orion-Lite** 作为轻量备选（0.1B/8GB/267ms；license 未声明，只做本地研究）；**MindDrive 3B / ORION 7B** 作为 6V 对照。
5b. **AlignDrive** 作为 6V **primary**：MIT，B2D 89.07/73.18；6V 1600×900 FOV70/110；输出 15×2 @5Hz，adapter 已通过 CPU 校验（时间插值 → 6×2 @0.5s）；环境需独立 Python3.8/torch1.13+cu116/flash-attn2.3.2（wheel 已核）；**预处理已核对**：`resize_scale=1` → pipeline 0.4 → 640×352，K×0.4+crop8；不能复用 SparseDriveV2 的 0.44/704×384。先核对 checkpoint 大小/3090 显存/延迟，再接 6V 接口和 FOV/K/`lidar2ego` 单帧投影 smoke。比 SparseDriveV2 的 license 更干净，SR 更高。
5c. **HiP-AD** 作为 6V 备用：Apache-2.0，B2D 86.77/69.09；6V FOV70/110，无 LiDAR/radar；输出 6×2 @5Hz（1.2s）+ 2m spatial，adapter 已通过 CPU 校验（前 1.2s 插值 + 后 1.8s 外推）；**预处理已核对**：4×4 `LIDAR2IMG = CAM2IMG @ LIDAR2CAM`（标准不转置）→ 640×352；当前 K+3×4 bundle 可反解 lidar2cam；checkpoint GitHub 直链；**环境：FA2.7 无 torch1.13 wheel，且 FA 是 import-time 硬依赖**，需源码编译/升级 torch/改代码；暂不作为 3090 备用首选。若 AlignDrive checkpoint/VRAM 有问题再评估。
6. **LinkVLA / SpaceDrive / BEVDriver / MemoryDrivoR / Hydra-NeXt / DriveSuprim / ReCogDrive / GeRo / DeLL / LVDrive / OpenDriveVLA** 只进 watchlist：LinkVLA 等官方代码/权重（48ms 不含 CoT，不能直接与 SafeDriveVLA 比较）；SpaceDrive 等公开 B2D agent（当前只有 nuScenes 开环）；BEVDriver 是旧 CARLA 0.9.10.1 + LangAuto，非 B2D；MemoryDrivoR 是 AGPL 审计基线（B2D 34.7/9.5，22.2GB memory bank）；Hydra-NeXt 是 CC BY-NC-ND 4.0（B2D 73.9/50.0），不能进提交镜像；DriveSuprim 是 NAVSIM-only（B2D 83.02/60.00 论文数字，无 B2D agent）；ReCogDrive 是 NAVSIM-only（B2D 71.36/45.45 论文数字，B2D 管线 unreleased）；GeRo 是 CC BY-NC-ND 4.0 paper-only（B2D 81.9/60.1，rollout 85.7/63.9 @0.94 s/frame，无代码）；DeLL 是 1V+LiDAR 强效率参考（B2D 86.86/68.63，1.69GB/26.29ms，无最终 checkpoint，传感器不匹配）；LVDrive 是 camera-only ORION 系 VLA（B2D 80.71/58.26，32×H20，无代码）；OpenDriveVLA 是 nuScenes 开环 0.5B VLA（无 CARLA/B2D）。
7. **B2D 0.0.4 路线固定**：S7 对比必须注明 `bench2drive220.xml` 还是 `bench2drive_0.0.4_val.xml`；旧表和新表不能混排。**Dev10 全部属于旧 220，不能替代 0.0.4**；需要时在同一 0.0.4 220 上重跑候选，或另选 0.0.4 子集。**磁盘预算已核**：CARLA 0.9.15 + maps ≈14.68 GiB，base ≈311.87 GiB，0.0.4 ≈386.84 GiB；base+CARLA 326.55 GiB，0.0.4+CARLA 401.52 GiB，两套+CARLA 713.39 GiB；0.0.4 建议 >450 GiB，两套 >750 GiB。
8. SimLingo **输出/输入形状** 均已完成 CPU 检查（speed wps→6×2；30% crop + 2×896×448 tiles）；FOV 64.56 vs 110 是硬 blocker，下一步若要继续必须 fine-tune 或换更宽前视相机，不能只做 adapter。
9. 任何用 rig JSON 做 LiDAR/雷达离线变换的脚本，先把嵌套 spec flatten 成 `x/y/z/roll/pitch/yaw`，或直接用 `T_actor_from_sensor_carla`；否则会静默 identity。
10. 若后续做雷达-only AEB/TTC，先在自定义 safety wrapper 里应用 `RADAR_FRONT` 外参；不要直接改官方 `_radar_front()`。当前偏差是保守的约 2.02m。速度符号已确认 `positive=远离/negative=接近`，不要翻转。
11. 若 S7 需要目标速度/超车：先扩展 `ModelInput` 的 `target_speed`/`overtake` 和 remote 协议，再用 Bench2Drive-Speed 评测；该 benchmark 是 CC-BY-NC-ND，只评测不训练。
12. **BLUE** 只进 watchlist：等 code/checkpoint；若发布，单前视 + 0.11M gate 可能成为 S7 强候选，但 FOV110 vs 64.56 仍要验证。
13. **GraphPilot** 进训练增强 watchlist：SimLingo SG10，测试零开销；需要 fine-tune + CARLA scene graph，无预训练 checkpoint；先不投入。
14. 每轮更新本文件与 `SUMMARY.md`；不重复已完成资料。
