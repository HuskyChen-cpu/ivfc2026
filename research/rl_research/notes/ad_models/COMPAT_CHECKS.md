# 代码级兼容性检查（只读）

更新：2026-12-11  
说明：只做静态检查/README/源码阅读；**未运行 CARLA、未加载权重、未跑推理**。标注“已核实”的为直接读源码；“待核实”的为 README/论文结论或网络受限未读完。

---

## 1. CaRL（本轮重点）

### 1.1 源码位置

- 仓库：`autonomousvision/CaRL`，commit `2677d147`（`main`）
- 关键文件：
  - `CARLA/team_code/eval_agent.py`（已读）
  - `CARLA/team_code/rl_config.py`（已读）
  - `CARLA/team_code/model.py`（已读）
  - `CARLA/README.md`（已读）
  - `LICENSE`（已读）
- 获取方式：`--filter=blob:none --sparse` 部分 clone（仅 README/LICENSE，`CARLA/` blob 未拉全）+ GitHub raw / jsDelivr 读取关键源码。

### 1.2 已核实事实

| 项 | 结论 | 证据 |
|---|---|---|
| 入口 | `EvalAgent` | `get_entry_point()` |
| Track | `Track.MAP` | `setup()` |
| 传感器 | **无**：`sensors()` 返回 `[]` | `eval_agent.py` |
| 观测 | `bev_semantics` 15ch 192×192 + 8 维 measurements + value measurements | `rl_config.py`，`preprocess_observation()` |
| 动作 | `Box(-1,1,(2,))`；`[steer, accel]`；accel>0 throttle，accel<0 brake | `rl_config.py`，`convert_action_to_control()` |
| 频率 | 训练 10Hz，评测 20Hz；`action_repeat=1` | `rl_config.py` |
| 依赖 | `leaderboard`、`srunner`、`CarlaDataProvider`、`birds_eye_view`、`nav_planner`、reward | `eval_agent.py` imports |
| CARLA | 0.9.15（README） | `CARLA/README.md` |
| 权重 | `CARLA/results/`，Python 2 seeds + C++ 1 seed | `CARLA/README.md` |
| 训练 | PPO 10M timesteps | `rl_config.py` `total_timesteps` |
| License | Civil-M（MIT + 民用条款） | `LICENSE` |

### 1.3 0.9.16 兼容性判断

- **API 层**：`carla.VehicleControl`、`get_velocity()`、`get_speed_limit()`、`get_wheel_steer_angle()` 在 0.9.15→0.9.16 基本稳定，预计无需改。
- **场景/评测层**：CaRL 依赖 Leaderboard 2.0 的 `CarlaDataProvider`、`srunner`、路线/场景字段；0.9.16 的 Leaderboard/ScenarioRunner 分支需要对齐，可能出现字段/接口差异。
- **渲染层**：CaRL 用 `birds_eye_view` 在 CARLA world 里渲染 15ch 特权 BEV；0.9.16 的 rendering/actor API 变化可能影响，但比传感器接口风险低。
- **自定义 CARLA**：CaRL README 提到 v1.1 使用带 bugfix 的 custom CARLA 0.9.15；0.9.16 不一定包含同样修复。
- **额外核实（leaderboard 版本）**：`carla-simulator/leaderboard` 当前默认分支是 **ue58-dev**（commit `8ee0dcb`，UE5 时代重构，使用 `SimulationData` 而不是 `CarlaDataProvider`），**不是 0.9.16 分支**。CaRL README 明确依赖其自带的 `CARLA/original_leaderboard`（0.9.15）。因此 0.9.16 移植不能假设当前 leaderboard master 可用；应基于 CaRL 自带 original_leaderboard 或旧 0.9.16-compatible leaderboard。
- **结论**：**不能直接断言 0.9.16 可用**；需要一条 debug route 的 smoke（先 0.9.15，再 0.9.16）。本轮未跑。

### 1.4 对 IVFC 的用法

- 只做教师：需要 CARLA world/route/场景；fixed-rig 只作为记录传感器。
- 输出 2D 动作，可积分成 future ego trajectory，作为 AutoMoT 的 6×2 监督。
- 不能把 CaRL 的 BEV 当 fixed-rig 输入部署；它没有传感器编码器。

---

## 2. LEAD / TFv6 expert

### 2.1 源码位置

- 仓库：`kesai-labs/lead`，commit `ec2e2533`
- 关键文件（README/源码阅读）：
  - `src/lead/expert/expert_agent.py`
  - `src/lead/expert/driving/path_planning.py`
  - `src/lead/config/expert/sensor_rig_config.py`
  - `src/lead/config/expert/driving_config.py`
- 获取方式：GitHub raw / tree API（未全量 clone）。

### 2.2 已核实事实

| 项 | 结论 |
|---|---|
| 控制入口 | `ExpertAgent.run_step()` → `carla.VehicleControl` |
| 控制依赖 | 特权 route/actor/场景状态；传感器用于 `tick()`/记录 |
| 施工区 | `_solve_obstacle_scenarios()` 读取 `current_active_scenario_type` + `CarlaDataProvider.active_scenarios` / `get_current_scenario_memory()`；`ConstructionObstacle`/`ConstructionObstacleTwoWays`/`ParkedObstacle` 等分支 |
| 传感器 rig | 2 LiDAR + 6 RGB 384² FOV60 + 4 radar |
| CARLA | 0.9.16（采集）/0.9.15（评估） |
| License | MIT |
| 权重 | 专家是代码，无需权重；学生 HF `ln2697/transfuser-carla-123d` |

### 2.3 兼容性判断

- **控制逻辑**不依赖 CARLA 传感器 API，因此把 fixed-rig 作为记录 rig 的风险主要在“记录/数据写入”层，不在控制。
- **场景语义**是硬依赖：没有 active scenario 就不会触发施工区绕行。S5 必须用 ScenarioRunner 或注入 `CarlaDataProvider` 记忆。
- **0.9.16**：与 LEAD 采集版本一致，风险较低；但 LEAD 自带 3rd_party leaderboard/scenario_runner，需确认与 IVFC 0.9.16 环境不冲突。
- **结论**：S5 最值得先验证；先跑 1 条，不训练。

---

## 3. InterFuser

### 3.1 本地 clone

- `repos/ad_models/interfuser`，commit `f0be8ea2`，Apache-2.0。
- 读取文件：
  - `leaderboard/team_code/interfuser_agent.py`
  - `leaderboard/team_code/base_agent.py`
  - `README.md`

### 3.2 已核实

| 项 | 结论 |
|---|---|
| CARLA | 0.9.10.1（README/setup_carla.sh） |
| 传感器 | 前视 800×600 FOV100 + 左/右 400×300 FOV100（yaw ±60°）+ LiDAR |
| 输出 | `pred_waypoints`（10 点）+ speed/traffic meta → PID |
| 控制 | `carla.VehicleControl` steer/throttle/brake |
| 权重 | 作者临时链接（README “Pretrain weights”） |
| Python/依赖 | Python 3.7、旧 timm；有 vendored timm |

### 3.3 兼容性判断

- 0.9.10.1 → 0.9.16：`carla` API 基本兼容，但 leaderboard/scenario_runner、Python 3.7、timm 版本是主要风险。
- fixed-rig 只有前视；模型要 3 相机，需补侧视/重训；LiDAR BEV 1ch 可复用。
- 结论：不优先；只做旧基线对照。

---

## 4. Roach

- 本地 clone：`repos/ad_models/roach`，commit `00d6f552`，CC-BY-NC 4.0。
- 已核实：README 明确 CARLA 0.9.10.1；`carla_gym` 自定义 wrapper；`agents/rl_birdview` PPO + `agents/cilrs` DAgger；权重 W&B。
- 兼容性：旧 API/旧 gym/非商用；不能直接接 0.9.16。只借鉴“特权 RL coach → IL student”。

## 5. gym-carla

- 本地 clone：`repos/ad_models/gym-carla`，commit `c01ae77d`，MIT。
- 已核实：README 要求 CARLA **0.9.6**、Python 3.6；观测 camera/lidar/birdeye/state；reward/termination 可改。
- 兼容性：不能直接接 0.9.16；只借鉴 reward/obs 设计。

## 6. SparseDrive / VAD

- SparseDrive：`repos/ad_models/sparsedrive`，commit `fbadea69`，MIT；源码无 `import carla`（`grep` 无结果）；nuScenes。
- VAD：`repos/ad_models/vad`，commit `1688c4b1`，Apache-2.0；仅 `VADv2/VADv2_head.py` 出现 carla 引用；主模型 nuScenes；Bench2Drive 变体在 `Thinklab-SJTU/Bench2DriveZoo`。
- 兼容性：不能直接接 fixed-rig；VAD B2D 版 DS 42.35，性价比低。

## 7. Hydra-MDP

- 本地 clone：`repos/ad_models/hydra-mdp`，commit `16f195c2`；仓库只有 README + 图片，无 LICENSE、无代码、无权重。
- 兼容性：不可用；只借鉴多教师蒸馏思想。

## 8. SimLingo（实际 agent 源码）

- 仓库：`RenzKa/simlingo`，commit `743b243a`，Apache-2.0。
- 已读：`team_code/agent_simlingo.py`、`team_code/simlingo_utils.py`、`team_code/config_simlingo.py`、`simlingo_training/models/driving.py`（部分）。
- 已核实：
  - CARLA 0.9.15；仅前视 1024×512 FOV110，x=-1.5/z=2.0；`image_history_length=1`；
  - **硬编码** `get_camera_intrinsics(W,H,110)` 与 `get_camera_extrinsics()`（[-1.5,0,2.0]）；
  - 预处理：JPEG → 裁掉底部约 30% → InternVL2 `dynamic_preprocess(448,max_num=2)`；
  - 输出：`pred_route` 20×2 + `pred_speed_wps` **10×2**（2D waypoints，`future_speed_waypoints=10`）+ language；controller 用 route 算 steer、speed wps 算 desired speed；
  - 权重 HF `RenzKa/simlingo`；数据 HF。
- 兼容性：**不能只 resize**；必须覆盖内参/外参、复现裁剪/tiling；由 route+speed 构造 6×2。1B 单 3090 可行（未实测）。
- 详见 `ORION_SIMLINGO_COMPAT.md`。

## 9. ORION（实际 agent 源码）

- 仓库：`xiaomi-mlab/Orion`，commit `657f3cf0`，Apache-2.0。
- 已读：`team_code/orion_b2d_agent.py`、`adzoo/orion/configs/orion_stage3.py`。
- 已核实：
  - Bench2Drive 0.9.15；6 相机 1600×900（front 70°，侧/后 70/110°）+ IMU/GNSS/speed；无 LiDAR/radar；
  - 与 fixed-rig 相机布局**高度接近**；主要差异是前/后 FOV 和 x/z；
  - 硬编码 `lidar2img`/`lidar2cam`/`lidar2ego`，需替换为 fixed-rig 标定；
  - `IS_BENCH2DRIVE` 增加 `bev` 伪相机；`tick()` 无条件访问 `input_data['bev']`，fixed-rig 需补/ patch；
  - 输出 `ego_fut_preds` 6 点 → PID；JPEG quality 20；`speed>5` 时 throttle=0；
  - README：FP32 >32GB，FP16 >17GB。
- 兼容性：适配成本比之前估计下调；FP16 3090 可推理；训练需优化。
- 详见 `ORION_SIMLINGO_COMPAT.md`。

## 9b. MindDrive（实际 agent 源码）

- 仓库：`xiaomi-mlab/MindDrive`，commit `1a4085da`，Apache-2.0；CARLA 0.9.15。
- 已读：`team_code/minddrive_b2d_agent.py`、`team_code/pid_controller_de.py`、`adzoo/minddrive/configs/minddrive_qwen25_3B_infer.py`。
- 已核实：
  - 6 相机 1600×900（front 70°，侧/后 70/110°）+ IMU/GNSS/speed；`bev` 伪相机（B2D）；
  - 与 ORION 骨架高度同源；硬编码 `lidar2img/lidar2cam/lidar2ego`，需替换为 fixed-rig 标定；
  - 输出 `ego_fut_preds` 6×2 + `pw_ego_fut_pred` path → PID；`speed>5` 时 throttle=0；
  - `final_dim=(320,640)`、`future_frames=6`；`use_camera=True`、无 LiDAR/radar；
  - 模型 0.5B/3B，权重 HF `poleyzdk/Minddrive`；B2D DS 78.04/80.59。
- 兼容性：适配工作量与 ORION 相近；3B 更小/更高分，S7 新首选；需实测权重/显存/延迟。
- 详见 `MINDDRIVE_COMPAT.md`。

## 9c. ScenarioRunner / S5（官方 v0.9.16 vs LEAD 修改版）

- 官方 v0.9.16：`ConstructionObstacle` 在 `srunner/scenarios/construction_crash_vehicle.py`，但**不写** `CarlaDataProvider.active_scenarios`；无 `ActiveScenario` / `get_current_scenario_memory()`。
- LEAD 修改版：`3rd_party/leaderboard/expert/scenario_runner`，`carla_data_provider.py` 有 `ActiveScenario` 和 `active_scenarios`；`ConstructionObstacle._initialize_actors()` append `ActiveScenario`，`extra_meta` 含 `first_actor/last_actor/direction/changed_route/...`。
- carla_garage 修改版：`active_scenarios.append((scenario_name, [traffic_warning, last_cone, direction, ...]))`，是 tuple，和 LEAD 对象不兼容。
- 结论：LEAD expert 必须配 LEAD 修改版 scenario_runner；PDM-Lite 配 carla_garage；官方 v0.9.16 只适合“有类、无记忆”的对照。详见 `S5_SCENARIO_HARNESS.md`。

## 9d. PlanT（object-level）

- 仓库：`autonomousvision/plant`，MIT，CARLA 0.9.10；`carla_agent_files/PlanT_agent.py` / `data_agent_boxes.py`。
- 输入：车辆 token（只过滤 `class == 'Car'`）+ route segment；无 RGB/BEV、无 cone/施工物 token。
- 输出：waypoint → PID；不是 6×2。
- 结论：**不能做 S5 教师**；非 S5 轻量/可解释对照。详见 `PLANT_NOTE.md`。

## 9e. PDM-Lite（carla_garage）

- 源码：`carla_garage/team_code/autopilot.py`（leaderboard_2，`48e6a6d`）。
- `_manage_route_obstacle_scenarios()`：
  - `for (_, scenario_data) in CarlaDataProvider.active_scenarios`；
  - `scenario_type, scenario_data = active_scenarios[0]`；
  - `InvadingTurn`：`first_cone, last_cone, offset = scenario_data`，`shift_route_for_invading_turn()`，处理后弹出队首；固定右移，仅 obstacle=left；
  - `ConstructionObstacle`：`first_actor, last_actor, direction = scenario_data[:3]`，`shift_route_around_actors()`，处理后 `active_scenarios = active_scenarios[1:]`。
- 结论：PDM-Lite 需要 carla_garage **tuple**（`InvadingTurn` 3 元素 / `ConstructionObstacle` 7 元素）；LEAD `ActiveScenario` 对象不兼容。S5 sanity check 用 carla_garage `scenario_runner_autopilot` 或既有 cone sidecar。

## 9f. 传感器契约（Leaderboard 2.0 vs fixed-rig）

- LB2 SENSORS 预算：0–8 RGB、0–2 LiDAR、0–4 radar、0–1 GNSS/IMU/speed；无统一 rig。
- fixed-rig：6 相机 1600×900、1 LiDAR 70m、**5 radar**（超 LB2 0–4 预算）、GNSS/IMU/speed。
- 结论：“Bench2Drive 兼容”≠“fixed-rig 兼容”；ORION/MindDrive、TFv6、SimLingo 的 `sensors()` 需逐项对齐。详见 `SENSOR_CONTRACTS.md`。

## 9g. S5 实际 runtime_route

- 现有 S5 产物（S5-0003/0004/0006/0007/0017/0020/0023）的 `runtime_route.xml` 场景类型是 **`S5BatchTemporaryLaneShift`**，不是 `ConstructionObstacle`；场景自带 `other_actor` 锥桶/护栏和 `work_start_s_m`/`temporary_shift_direction`。
- LEAD/PDM-Lite 都支持 `ConstructionObstacle` 和 `InvadingTurn`；S5 锥桶借道更像 `InvadingTurn`。直接用 runtime XML 仍不会触发场景分支。
- 首选 bridge 按 obstacle side 分流：obstacle=left 用 name=`InvadingTurn` 的 `ActiveScenario`（memory: `first_cone`/`last_cone`/`offset`/`obstacles`）；obstacle=right（S5-0007/0023）用 `ConstructionObstacle`（`first_actor/last_actor/direction="right"`/`changed_route`）。PDM-Lite 的 cone sidecar + `shift_route_for_invading_turn()` 同样只覆盖 obstacle=left。
- `shift_route_for_invading_turn()` 的横向法向固定指向 ego 右侧，且用 `abs(offset)`；`offset` 符号不决定左右。`InvadingTurn` 分支不写 `changed_route`。`ConstructionObstacle` 的 `direction` 是障碍侧（right→ego 左移）。S5 `temporary_shift_direction` 是 ego 变道方向，不能盲传。
- `first_actor/last_actor.bounding_box.extent.x` 会扩展 shift 范围；bridge 优先选上游第一个 cone / 下游最后一个 cone，不要直接拿大 barrier。官方 `other_actors` 顺序为 warning_sign[0]、debris[1]、cones[2..]。
- 离线计算 `experiments/ad_models/plan_s5_bridge.py`：7 条 S5 中多数 obstacle=left，S5-0007/0023 为 right；first gate 29–49m、last gate 76–115m；不能写死方向。
- **项目内已有 PDM-Lite S5 路径**：`Open_Docker/sdk/examples/pdm_cone_bridge.py`（写 `/output/pdm_cones.json`）+ `review_code/official_host_pattern/pdm_lite_backend.py`（`_ConeStub` + `shift_route_for_invading_turn()`），日志已有 `shift=2.00`、非零 `route_y`；它不走 `active_scenarios`，方向需按 case 计算（默认 +2.0 只覆盖 ego 右移）。
- carla_garage 真实 tuple 是 `(name, [traffic_warning, last_cone, direction, False, 1e9, 1e9, False])`，name 可能是 `ConstructionObstacleTwoWays`；给 S5 做 tuple bridge 时应用实际上游/下游 cone。

## 9h. DriveTransformer（ICLR 2025）

- 6 相机 1600×900 FOV70/110 + IMU/GPS/SPEED；无 LiDAR/radar 传感器；硬编码 `lidar2img/lidar2cam/lidar2ego`。
- 输出 `ego_fut_preds_fix_time` 30×2 @0.1s + `ego_fut_preds_fix_dist` 20 点 @1m；`selected_mode=0`；`DecouplePIDController` → `VehicleControl`。
- CARLA 0.9.15；B2D DS 63.46 / SR 35.01 / 211.7ms；权重 Google Drive/Baidu，无 PCLA 端口。
- 结论：不是 S5 教师/S7 首选；只做任务并行/streaming query 架构对照。详见 `DRIVETRANSFORMER_NOTE.md`。

## 9i. DriveAdapter（ICCV 2023）

- CARLA 0.9.10.1 / Python 3.7；Apache-2.0；4× RGB 1600×900 FOV150 + LiDAR + IMU/GPS/SPEED；topdown 仅 debug。
- `pred_len=4`，输出 `pred_wp` + future action；`process_action`（control）与 `control_pid`（trajectory）融合 → `VehicleControl`。
- 权重 189K/2M frames；非 B2D，无 PCLA 端口。
- 结论：不是 S5 教师/S7 首选；只借鉴 `camera_calibration` 的不同 FOV 标定/去畸变流程。详见 `DRIVEADAPTER_NOTE.md`。

## 10. 未完成/待核实

| 项 | 状态 | 下一步 |
|---|---|---|
| CaRL 0.9.16 smoke | 未跑 | 先 0.9.15 debug route，再 0.9.16 |
| LEAD expert 0.9.16 S5 | 未跑 | ScenarioRunner ConstructionObstacle |
| SimLingo 实际推理/显存 | 静态源码已完成；运行时未跑 | 下载 1B 权重后 CPU/GPU shape smoke；按 20 route+speed 重写 adapter |
| ORION 实际推理/延迟 | 静态源码已完成；运行时未跑 | 替换标定 + `bev` 后，需 17GB+ 显存做单帧 smoke |
| MindDrive 3B 权重/显存/延迟 | 静态源码已完成；运行时未跑 | 需 3090 24GB；先做 3B FP16 单帧 smoke |
| LEAD/TFv6 权重加载 | 未跑 | 先读 config/checkpoint 结构 |
| InterFuser 0.9.16 移植 | 未做 | 只做 baseline，不优先 |
| DriveTransformer 0.9.16 移植 | 未做 | 仅架构对照，不优先；无 PCLA 端口 |

## 11. 检查命令记录（只读）

```bash
# 本地 clone 的 commit / license
git -C repos/ad_models/interfuser log -1 --format='%H %ci'
git -C repos/ad_models/roach log -1 --format='%H %ci'
git -C repos/ad_models/gym-carla log -1 --format='%H %ci'
git -C repos/ad_models/sparsedrive log -1 --format='%H %ci'
git -C repos/ad_models/vad log -1 --format='%H %ci'
git -C repos/ad_models/hydra-mdp log -1 --format='%H %ci'

# CaRL 源码
curl -sSL https://cdn.jsdelivr.net/gh/autonomousvision/CaRL@main/CARLA/team_code/eval_agent.py
curl -sSL https://cdn.jsdelivr.net/gh/autonomousvision/CaRL@main/CARLA/team_code/rl_config.py

# 未运行 CARLA / 模型
```
