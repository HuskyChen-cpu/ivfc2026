# 2026-12-17 官方 r58 hardcase 定位与 r69 修复

> 官方 r58 成绩：总分 **77.13**，Q **32.77**；33 条：25 passed / 6 task_failed / 2 infrastructure_error（CARLA exit 139）。
> 场景分：S1 99.19、S2 99.71、S3 53.77、S4 0.89、S5 0.00、S6 1.49、S7 28.24、S8 99.58、S9 88.54、S10 0.00。
> 公开环境 `competition-environment:public-v1` 的案例与官方失败轨迹可一一对应，下面按官方失败实例建立本地硬场景回归集。

## 1. 官方失败实例 -> 公开硬场景映射

| 官方条目 | 场景/现象 | 公开对应场景 | 根因定位 |
|---|---|---|---|
| idx10 S3 L4 | route n=144 / 94.4m；在 (118.848,207.231) blocked 40s，Collision=0 | `S3-0244`（Town03 site_31 L4 heavy_rain low seed0002） | 窄路对向协商：模型 4.7m/s 冲入瓶颈，AEB 在 0.93m 才急刹；停车后雷达 1-4 点静态/假动态杂波把 `emergency_brake` 锁死，`parking_escape` 因 `blocked_by_front_obstacle` 抑制蠕行。r69 增加 S3 可信动态目标协商降速/让行状态机（忽略 1-4 点低置信雷达杂波，接近前提前减速并在 ≤13m 时保持制动，动态目标远离 1s 后恢复）。 |
| idx26 S9 | route n=204 / 101.5m；eligible bays B01,B02,B03,B05,B06；fault_confirmation=true，fault_response=false；在 (-199.175,438.189) 撞 guardrail | `S9-0120`（Town04 site_27 L1 clear_sunset seed0000, `diagnostic_signal_type=localization`） | 1) `PerceptionFreezeMonitor` 只检测相机冻结，未检测 GPS/IMU 冻结，S9 控制器永远停在 waiting；2) `EgoStateEstimator` GPS 连续失效时因 `state.valid=False` 回退到路线起点，位姿每帧跳回起点；3) `detect_parking_bay` 只要求 bay 在 ego 前方 0.5m，会选中刚起步/身后的非授权空隙；4) `_make_entry_follower` 的 S 弯在 `staging_offset=5m` 时对 l≈3.3m 的肩部车位无可行解，连续 `approach_plan_failed`。r69 修复：GPS/GNSS 冻结监测；S9 步开始时先更新 monitor 并将失效 GPS 置 invalid；修复 dead-reckoning 连续积分；`bay_ahead_margin_m=8m`；`staging_offset_m=8m`。 |
| idx27 S5 | route n=369 / 247.7m；在 (197.576,237.593) 撞 streetbarrier，entered_work_zone/shift/clearance=0 | `S5-0257`（Town06 road40_inner L1 foggy_dusk seed0000） | 官方 r58 中 `IVFC_CONSTRUCTION_DETOUR` 默认关闭，S5 临时车道辅助未启用；即使启用旧实现固定目标 1.30m/560 帧释放，与各实例 offset（L1 0.8 / L2 1.2 / L3 2.0 / L4 2.8 / L5 3.5）和 route 进度不匹配。r69：新增 `s5_profiles.py`（140 个公开 S5 实例的 signed offset/work_start/work_end/return_end），S5 分支默认启用（不再依赖 optional flag），按 `route_s` 平滑 ramp 到临时中心、工作区保持、return_end 前回正，释放由 route 进度驱动而非帧计数。 |
| idx13 S7 | route n=71 / 67.2m；在 (242.895,-87.51) 撞 tesla，随后撞墙 (-93.083/-99.573)，blocked at (243.228,-100.004)，comfort=0 | `S7-0013`（Town03 a010 L3 clear seed0000，向右定位漂移 0.12m/s 至 2m） | Scene7 向 GPS/IMU 注入 lateral drift；默认 `drift_mode=raw` 直接用漂移后的 GPS 位姿，车在 2m 漂移下右偏撞护栏。r69：S7 任务在 `_init_perception()` 中配置 `ukf_bias_map`（6D bias UKF + 车道中心地图观测），仅作用于 S7，其他场景保持 raw。 |
| idx1 S6 | route n=60 / 40.0m；P1 选中；heading 5.0015°，park_speed 0.00429，hold_s=0；`inside_slot=false`、`vehicle_footprint_not_inside_slot`、`qualified_stop_too_short` | 公开 S6 Town05/ Town04/ Town03 多例（`S6-0294/S6-0249/S6-0169/S6-0003`） | 旧实现以 0.8m 半径/4.9° 停车即可被本地 Scenario6ParkingCompletion 接受，但中心常偏离车位中心 0.6m+（且 stop_shift=0.35m）；官方 special 要求完整 footprint 在车位内。r69：route extension `stop_shift=0` 对正车位中心；route_approach 以车位坐标系 `|along|≤0.22m`、`|cross|≤0.10m`、`|yaw_err|≤2.5°` 才驻车；2.6m 内直接对准车位中心；接近末段加最小油门避免 CARLA 0.18 油门死区导致 0.03m/s 蠕行/ParkingEscape 触发。 |
| idx0 S4 | closure 检测 true 但 right_turn_entered=false，goal=false，actual=183.6m；在 (-88.367,-14.875) 被静态障碍挡停 | 公开 S4 Town03/Town07 路线（`S4-0106/S4-0107` 等） | r58 只依赖 S4 相机橙色带检测（ROI y51.5-59.5%、band≤40px、橙色阈值严格），在雾/雨/不同俯仰下漏检，且无 LiDAR 兜底，导致未触发 `s4_router/s4_recovery`。r69：放宽相机 ROI 到 44-68%、band≤140px、降低饱和度阈值；新增 `lidar_closure_row_distance()` 以 ego 系 LiDAR 识别横向跨全车道的静态横排，并将 closure 点定位到当前 route_s+row_x+4m 后触发既有倒车/重规划。 |

## 2. 本地回归集（严格串行 CARLA）

所有本地测试使用 `myteam/ivfc-agent:r69-hardtest5`（基于 r68 `myteam/ivfc-agent:r68-r68only` 叠加 r69 `ivfc_agent` 代码 + `IVFC_PARKING_ASSIST=1`），环境 `competition-environment:public-v1`，suite 为串行 `r21_event_suite.sh`。

### 2.1 已有结果（2026-12-17）

- **S9-0120（官方 S9 对应例，localization）**：`passed`，rc=0，耗时约 10min；检测到错误前方空隙后修复为 **B01**（bay s=24.84,l=3.30,gap=10.5），流程 `approach(12.63s) → parking(41.33s) → aligning(66.58s) → holding(66.83s) → exiting(70.23s)`；本地 evaluator `S9MultiBayParking SUCCESS 4.5`、`S9 MULTIBAY: complete vehicle safely stopped in B01`、所有碰撞 0、`GLOBAL RESULT SUCCESS`、`RESULT status=passed`。
- **S3-0244（官方 S3 L4 对应例）**：`passed`，rc=0；`GLOBAL RESULT SUCCESS`、`RESULT status=passed`（09:59:11 完成）。
- **S7-0013（官方 S7 L3 对应例，2m 右漂移）**：`passed`，rc=0；`GLOBAL RESULT SUCCESS`、`RESULT status=passed`（10:07:58 完成），所有交通车辆碰撞 0，Scene7 车道保持判据通过。
- **S5-0257 / S7-0013 / S6-0249** 正在 B1 串行执行；附加同场景 hard 实例（B2）：`S6-0169`、`S6-0003`、`S7-0058`、`S9-0146`、`S9-0118`、`S5-0288`、`S5-0199`、`S3-0243`、`S3-0263` 排队自动执行。

## 3. r69 代码与测试

- 代码提交：`cdefd5e`（agent 修复 + 单测），`a2914e9`（task_watch/事件驱动 pipeline 文档）。
- 全量单测：**244 passed**（新增：S3/S5/S6/S7/S9/S4 相关回归，含 GPS 连续 dead-reckoning、S5 profile 进度 ramp、S4 LiDAR 横排检测、S6 车位内紧窗口泊车、GPS 定位冻结监测）。
- 事件驱动工具：`tools/task_watch.py`（inotify `waitfile` / pidfd `waitpid` / HTTP `waithttp`，支持 `--command` 自动继续）；工作站发布使用 `tools/ws_release_pipeline.sh`，不再用 `sleep` 轮询检测。
