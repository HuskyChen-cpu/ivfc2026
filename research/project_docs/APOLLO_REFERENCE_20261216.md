# Apollo 开源自动驾驶平台参考笔记（2026-12-16）

## 0. 快照与边界

- 仓库：`ApolloAuto/apollo`，Apache-2.0，当前 master 快照
  `706a47a971c1a8d6f671fe86c0bb58c4a35d014e`（2026-12-11，v11.0.0_pro 合并后）。
- 本地只做定向稀疏拉取：`modules/planning`（约 93MB）、`modules/control`
  （约 5.9MB）、`modules/routing`（约 0.4MB），路径在仓库外：
  `/home/husky/IdeaProjects/ivfc2026_data/reference/apollo/`。
- Apollo 是完整 C++/CyberRT 平台，依赖 HD Map、RTK/HD 定位、线控底盘和
  专用车参数，**不能直接塞进 IVFC L2 agent**；这里只提取算法结构、状态机、
  几何/安全约束和可迁移的工程做法。若复用代码片段需保留 Apache-2.0 声明。

## 1. 与 hard5 最相关的 Apollo 结构

`routing`（车道 TopoGraph + A*）→ `map/pnc_map`（参考线）→ `planning`
（Scenario Manager 选择场景，Scenario 内 Stage 状态机 + Tasks 流水线）→
`control`（横向 LQR+/MPC、纵向 PID）。

Planning 主干任务（`modules/planning/scenarios/lane_follow/conf/pipeline.pb.txt`）：

1. `LANE_CHANGE_PATH` / `LANE_FOLLOW_PATH` / `LANE_BORROW_PATH`
2. `FALLBACK_PATH`
3. `PATH_DECIDER`（静态障碍物 STOP/NUDGE/IGNORE）
4. `RULE_BASED_STOP_DECIDER`
5. `SPEED_BOUNDS_PRIORI_DECIDER`（ST 可行域）
6. `SPEED_HEURISTIC_OPTIMIZER`（ST 图 DP 粗速度）
7. `SPEED_DECIDER`
8. `SPEED_BOUNDS_FINAL_DECIDER`
9. `PIECEWISE_JERK_SPEED`（jerk 平滑速度 QP）

另有 `traffic_rules`（`destination`、`reference_line_end`、`yield_sign`、
`keepclear`、`crosswalk` 等）负责生成虚拟障碍物/停车墙；`guardian` 与
fallback 负责紧急停车/降级。

关键可参考点：**“场景状态机 + 任务流水线 + 虚拟停车墙 + 显式 fallback”**。
我们 agent 当前的 S3 hold、S6 路线重建/停车门限其实是同一类逻辑的简化版，
后续可以把散落的条件收敛成显式状态机并补齐 FSM 阶段/超时/回退。

## 2. 按 hard5 场景的映射

### 2.1 S3（并流让行/交互协商）

Apollo `yield_sign` 场景：

- Stage 状态机：`YIELD_SIGN_APPROACH`（在停止线前停车避让运动障碍物）→
  `YIELD_SIGN_CREEP`（观察后低速蠕行通过），配置 `start_yield_sign_scenario_distance=10m`、
  `creep_timeout_sec=10s`。
- `stage_approach.cc` 维护 `wait_for_obstacle_id`，只有在冲突障碍物清空
  （或通过停止线）后才置 `yield_sign_done`，并记录已通过的 overlap id；
  不是用固定 hold 盲等。
- 速度规划侧：`SpeedBoundsDecider` 默认 `boundary_buffer=0.25m`；nudge 时
  `static_obs_nudge_speed_ratio=0.6`、`dynamic_obs_nudge_speed_ratio=0.8`；
  `StBoundsDecider` 在 ST 图里对每个障碍物保留 `overtake` / `yield` 决策，
  按动力学可达性剔除并排序，生成 `drivable_s_boundary`。

对我们的启发：

- 当前 S3 `remaining<=5.8m` 触发 11s hold 在 S3-0002/0012/0022/0032 已通过；
  若遇隐藏失败，建议改成 Apollo 式 **conflict gate**：
  `approach → hold(conflict obstacle present) → creep/ resume(barrier cleared)`，
  hold 时间只做兜底超时，不再作为唯一通过条件。
- 用对手投影进度/距离 + 冲突区清空作为“done”判据，配 2–3 帧滞回，避免
  flag 抖动；这样比固定 11s 更容易泛化到不同对手速度/队列。

### 2.2 S4（施工封路/Lane graph 绕行）

Apollo `routing`：

- `modules/routing/core/black_list_range_generator.cc` 支持
  `blacklisted_road` / `blacklisted_lane`，生成禁止通行的 range；
- `TopoGraph` + `sub_topo_graph` + `AStarStrategy`（A* 在 lane/edge 图上搜路），
  `AdjustLaneChangeBackward/Forward` 处理换道节点；
- `NodeSRange::IsEnoughForChangeLane` / 最小换道长度约束；
- `modules/planning/tasks/lane_borrow_path/` 负责“障碍长期阻塞时借相邻车道
  绕过，过后回本车道”，关键条件：
  - 速度 `< lane_borrow_max_speed=5.0m/s`；
  - 同一阻塞障碍连续 `long_term_blocking_obstacle_cycle_threshold=3` 帧；
  - 阻塞物在目的地之前、距信号灯 ≥20m、距路口 ≥15m；
  - 邻车道存在且边界不是实黄/实白线；
  - 路径优化用 `l_weight=1.0`、`dl_weight=20.0`、`ddl_weight=1000.0`、
    `dddl_weight=50000.0`，并做静态障碍碰撞/逆向车道/回本车道早的评估；
  - 在本车道连续 `use_self_lane_ >= 6` 后退出借道状态。

对我们的启发（S4 目前未实现）：

- 直接照 `routing` 思路：解析 OpenDRIVE lane + junction links 建有向图，
  将被施工/封路覆盖的 lane/road 加黑名单 range，A* 搜绕行路线；换道边要求
  足够长度；对候选 path 做（逆向车道惩罚、回本车道时间、距障碍横向间隙）
  评分，正好对应我们文档里已审计的 manifest bypass road ids/448m 绕行。
- `lane_borrow_path` 可作为 S5 的参考状态机，但不要照抄 5m/s 限速等 Apollo
  专用阈值，需按 IVFC 场景参数化；S5 官方 AABB 判定缺陷仍按“可失败”处理。

### 2.3 S5（施工区/临时借道）

- `lane_borrow_path` / `lane_borrow_path_generic` 给出借道决策、边界构造、
  路径优化、有效性评估的完整流程；
- `st_bounds_decider` + `path_time_heuristic`（DP）提供绕障速度/决策统一框架；
  DP 代价含 `obstacle_weight`、`default_obstacle_cost=1e4`、速度/加速度/jerk
  权重、安全距离；速度约束 `max_acceleration=2.0`、`max_deceleration=-4.0`；
- `speed_bounds_decider` 的 nudge 降速比例（静态 0.6 / 动态 0.8）可用于
  临时借道时的保守速度，但当前 S5 case 官方判定缺陷不是控制问题，保持
  现有“不破坏性特判”原则。

### 2.4 S6 / S9（泊车与并行泊车）

Apollo 停车场景：

- `valet_parking_park`（泊入指定车位）和 `precise_parking`：
  `ApproachingParkingSpot → Parking → RetryPark` 三阶段；接近阶段用主路
  路径，泊入阶段切 `OpenSpace` 规划；`parking_spot_range_to_start=20m`，
  `max_valid_stop_distance=1.0m`；`precise_parking` 还支持感知障碍物膨胀
  `perception_obstacle_buffer=0.3m`。
- `OpenSpaceRoiDeciderPark`：按车位/道路边界构造 ROI（默认纵向
  `±20m` + `perception_obstacle_buffer=0.3m`），提取边界顶点/障碍物多边形；
- `HybridAStar`（`planning_open_space/coarse_trajectory_generator`）：
  粗解用 Hybrid A* + Reeds-Shepp；泊车配置典型参数
  `xy_grid_resolution=0.3m`、`phi_grid_resolution=0.1rad`、
  `step_size=0.1m`、`next_node_num=16`、`node_radius=0.2m`、
  `traj_gear_switch_penalty=3.0`、`traj_steer_penalty=3.0`、
  `max_explored_num=10000`、`astar_max_search_time=5s`；
  速度规划 `max_speed_forward=2.0`、`max_speed_reverse=1.0`，
  `max_acceleration_forward=2.0`、`max_acceleration_reverse=1.0`。
- `OpenSpaceTrajectoryPartition`：按轨迹点/下一轨迹点朝向是否跨越 90° 切分
  前进/倒车段（`PartitionTrajectory`），按当前最近点调整相对时间/s
  （`AdjustRelativeTimeAndS`），段间插入换挡停车轨迹
  `InsertGearShiftTrajectory`（`gear_shift_max_t=3.0s`、周期 2.0s），并在
  到达终点时做 `destination_reached`。
- `OpenSpaceTrajectoryProvider::IsVehicleNearDestination` 同时检查：
  速度 `< max_abs_speed_when_stopped`、位置距离 `< near_destination_threshold`
  （默认 0.1–0.15m，valet 配置 0.15m）、朝向误差
  `< is_near_destination_theta_threshold`（0.1rad）。
- `open_space_fallback_util.cc` 碰撞检查：将 ego 按
  `ego_length/2 - back_edge_to_center` 平移后构造完整 OBB，遍历静态障碍物
  多边形与动态预测矩形逐点检测；**注意 Apollo 也用 `back_edge_to_center`/
  `shift_distance` 处理后轴/几何中心偏移**，和我们 GNSS 天线后移 1.3936m 的
  补偿+actor 位置停车判定是同一类问题；
- `use_gear_shift_trajectory` 默认在泊车场景开启，换挡分段控制避免方向
  跳变；`valet_parking_park` 有 `RetryPark` 阶段用于精度不足时二次调整。

对我们的启发：

- **S6**：当前 r42 `extended_to_parking_point` + `pre_frac=0.12` 已使
  S6-0169 复测通过；Apollo 的“接近阶段→泊入阶段→重试阶段”和
  `IsVehicleNearDestination` 三项判据可用来继续加固：在现有停车条件上加
  朝向误差门限（如 ≤0.15rad）与低速停稳确认，并保留 retry/微调能力。
- **S9**（尚未实现）建议直接复用 Apollo 思想，做纯 Python 轻量版：
  1. 相机冻结确认状态机：保持停车等待稳定图像，防误检；
  2. bay 识别 + ROI/障碍物膨胀（0.3m 级别）+ 完整 OBB 顶点碰撞检查，
     注意 actor/rear-axle 补偿；
  3. Hybrid A* 或确定性多把平行泊车几何（前进入深→倒车打满→前进回正，
     按最小转弯半径 + 车位长度决定把数），按朝向跨越 90° 切分档位段，
     每段独立停车/换挡 dwell；
  4. 终点判据同时检查位置/朝向/速度；失败时进入重试/倒车退回阶段。

### 2.5 控制（低速泊车与路径跟踪）

- `lat_based_lqr_plus_controller`：基于 Frenet 横向误差模型
  `[d, d', θe, θe']` 的 LQR + 前馈；配置带**速度调度增益**
  （`lat_err_gain_scheduler`、`heading_err_gain_scheduler`、
  `steer_weight_gain_scheduler`）和 `max_lateral_acceleration=4.0`；
  支持 `trajectory_transform_to_com_reverse`、`reverse_feedforward_ratio`、
  `use_monotonicity_check` 等倒车处理项。
- `mpc_controller`：横纵向联合 MPC（OSQP），状态含位置/朝向/横向误差及
  纵向速度误差，`matrix_q=[40,0,30,0,70,10]`、`matrix_r` 等。
- `lon_based_pid_controller`：速度环 + 位置环两级 PID + 油门/刹车标定表；
  支持接近终点时的专项减速度与“前方长时间行人”减速。

对我们当前 `parking_assist.route_follow`（2.2m 短前视 + actor 距离≤0.68m）：
可评估加 **低速增益调度 / 转向速率限制 / 终点速度-距离停车曲线**，尤其
S9 倒车段需单独处理倒车符号和换挡停车；在没有新失败样本前不急于改动已
通过的 S6 路径。

## 3. 可直接落地的优先级建议

| 优先级 | 事项 | 依据/说明 |
|---|---|---|
| P0 | 保持 r42 S3 hold + S6 route/停车修复，完成 6 例回归与 easy5 | Apollo 验证了“状态机+完整 box 碰撞+低速约束”是工程常态，不要盲目改 |
| P1 | S4：OpenDRIVE lane graph + 黑名单 range + A* 绕行 + 换道长度约束 | 对应 `modules/routing/core/black_list_range_generator.cc`、`graph/topo_node.cc`、`strategy/a_star_strategy.cc` |
| P1 | S9：冻结确认 FSM + bay ROI + OBB 全顶点碰撞 + 多段/换挡平行泊车 + 位置/朝向/速度终点判据 | 对应 `scenarios/valet_parking_park`、`precise_parking`、`open_space_trajectory_partition`、`open_space_fallback_util.cc` |
| P2 | S3 若泛化失败：改为 conflict-gate FSM（approach/hold/creep/resume，11s 仅做超时兜底） | 对应 `scenarios/yield_sign/stage_approach.cc`、`stage_creep.cc`、`StBoundsDecider` |
| P2 | S5：保留“可失败”边界，仅参考 ST DP / nudge 减速做保守速度策略 | 官方 AABB 判定缺陷未解，不做破坏性特判 |
| P3 | 泊车控制器低速增益调度/转向速率限制/换挡停车 dwell | 对应 LQR+ 配置的 gain scheduler、partition/gear shift 参数 |

## 4. 本地查阅入口（仓库外，不提交）

- `/home/husky/IdeaProjects/ivfc2026_data/reference/apollo/modules/planning/`
  - `scenarios/yield_sign/`、`scenarios/valet_parking_park/`、
    `scenarios/precise_parking/`、`scenarios/lane_follow/conf/pipeline.pb.txt`
  - `tasks/lane_borrow_path/`、`tasks/st_bounds_decider/`、
    `tasks/speed_bounds_decider/`、`tasks/path_time_heuristic/`
  - `planning_open_space/coarse_trajectory_generator/hybrid_a_star.cc`、
    `planning_open_space/utils/open_space_fallback_util.cc`
  - `tasks/open_space_trajectory_provider/open_space_trajectory_provider.cc`
  - `tasks/open_space_trajectory_partition/`
- `/home/husky/IdeaProjects/ivfc2026_data/reference/apollo/modules/routing/`
  - `core/black_list_range_generator.cc`、`graph/topo_graph.cc`、
    `graph/topo_node.cc`、`strategy/a_star_strategy.cc`
- `/home/husky/IdeaProjects/ivfc2026_data/reference/apollo/modules/control/`
  - `controllers/lat_based_lqr_plus_controller/`、`mpc_controller/`、
    `lon_based_pid_controller/`
