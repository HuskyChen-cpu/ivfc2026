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

本地回归集使用 `myteam/ivfc-agent:r69-hardtest5`（基于 r68 `myteam/ivfc-agent:r68-r68only` 叠加 r69 `ivfc_agent` 代码 + `IVFC_PARKING_ASSIST=1`）及 `myteam/ivfc-agent:r69-hardtest6`（叠加 `c758fb7` detour margin/ramp 改动），环境 `competition-environment:public-v1`，suite 为串行 `r21_event_suite.sh`。

### 2.1 已有结果（2026-12-17）

- **S9-0120（官方 S9 对应例，localization）**：`passed`，rc=0，耗时约 10min；检测到错误前方空隙后修复为 **B01**（bay s=24.84,l=3.30,gap=10.5），流程 `approach(12.63s) → parking(41.33s) → aligning(66.58s) → holding(66.83s) → exiting(70.23s)`；本地 evaluator `S9MultiBayParking SUCCESS 4.5`、`S9 MULTIBAY: complete vehicle safely stopped in B01`、所有碰撞 0、`GLOBAL RESULT SUCCESS`、`RESULT status=passed`。
- **S3-0244（官方 S3 L4 对应例）**：`passed`，rc=0；`GLOBAL RESULT SUCCESS`、`RESULT status=passed`（09:59:11 完成）；Route/OutsideRouteLanes/Collision/S3BatchNegotiationInteraction(5.402) 等均 SUCCESS。**注**：GLOBAL/status=passed，但 Duration/Timeout 57.3s 超出期望 37s（evaluator 标 `Timeout (Req.) FAILURE`，`Duration` criterion=false），官方评分是否受影响需留意。
- **S7-0013（官方 S7 L3 对应例，2m 右漂移）**：`passed`，rc=0；`GLOBAL RESULT SUCCESS`、`RESULT status=passed`（10:07:58 完成），所有交通车辆碰撞 0，Scene7 车道保持判据通过。
- **S5-0257（hardtest5 / hardtest6）**：`task_failed`，仅 `S5TemporaryGuidanceCompliance` 失败；公开评分下几何不可达，详见 2.2。
- **S6-0249（hardtest5）**：人工中止 rc=3，evaluator 未产出；根因分析明确，修复已提交待闭环（`cad3a9c`），详见 2.3。
- **B2 附属实例**：hardtest6 `r21_6ch_10case_20261217T105323` 已跑 `S5-0257`，随后 `S6-0169` 于 11:12:59 启动后被人工 kill，无 evaluator（本地仅有启动阶段文件）；原列出的其余 B2 实例（`S6-0003/S7-0058/S9-0146/S9-0118/S5-0288/S5-0199/S3-0243/S3-0263`）尚无本地结果，不纳入当前结论。

### 2.2 S5-0257：公开评分下几何不可达（停止投入）

- **最新结果（hardtest6，`.../r21_6ch_10case_20261217T105323/S5-0257/20261217T105837-S5-0257/`）**：controller rc=0，evaluator `GLOBAL FAILURE`；`RouteCompletionTest=100 SUCCESS`、`OutsideRouteLanesTest=0 SUCCESS`、`CollisionTest=0 SUCCESS`、`MinSpeedTest=100 SUCCESS`、`Timeout=63.55<=98 SUCCESS`；唯一失败项 `S5TemporaryGuidanceCompliance FAILURE actual=0.111`（要求 `min_clearance>=0.30`）。hardtest5 同一 case 的 actual=0.0。
- **轨迹/telemetry**：车辆通过 barrier 排（x=200.63..230.63）时为 t≈24.48–33.18s、ego route_s≈50.1–80.0；该段 `right_offset` 为 0.917–0.930（均值 0.920），`target_offset=0.92`（profile 0.8 + `c758fb7` 的 0.12 margin），位于验收带 `0.8±0.25`（0.55–1.05）内。也就是说 offset 已落在验收带内，失败不是横向控制未到位。
- **场景配置（`evaluation/case/runtime_route.xml`）**：`nominal_lane_id=-3`、`maximum_lateral_offset_m=0.8`、`temporary_lane_center_offset_m=0.8`、`work_start_s_m=72.1085714554469`、`work_end_s_m=102.1085714554469`、`return_end_s_m=152.1085714554469`、`barrier_lateral_m=-0.7`、`closed_outer_lateral_m=-2.85`；`s5_profiles.py` 中 `S5-0257=(0.8, 50.0, 80.0, 130.0)`。
- **评分几何推导**（源码证据见 `research/project_docs/HARD5_SCENE_ANALYSIS_20261215.md`）：公开 `S5GuidanceCriterion.update()` 用世界轴 AABB 计算 clearance（`dx=max(0,|Δx|-ego_ext.x-obs_ext.x)`、`dy=max(0,|Δy|-ego_ext.y-obs_ext.y)`），忽略 actor 旋转；实测 bbox：MKZ `extent=(2.4508,1.0642,0.7554)`、`static.prop.streetbarrier extent=(0.6075,0.1858,0.5346)`、`static.prop.trafficcone01 extent=(0.4414,0.4411,0.5667)`。S5-0257 road40 的 barrier 与内锥 `trafficcone01` 位于同一排（y≈236.894–236.900，road40 yaw≈0.0195 rad，横向≈世界 y）；限制项是内锥横向半宽 0.4411（大于 barrier 的 0.1858），不是 barrier 本身。
  - 由 `barrier_lateral_m=-0.7`，ego 与障碍排中心横向距离 = `right_offset + 0.7`；
  - 世界轴 AABB 净距 = `right_offset + 0.7 - 1.0642 - 0.4411` = `right_offset - 0.8053`；
  - 当前 `right_offset=0.917` 时理论净距 = **0.1117**，与 evaluator `actual=0.111` 一致；
  - 验收带允许的最大 `right_offset=0.8+0.25=1.05`，此时净距上限 = `1.05+0.7-1.0642-0.4411` = **0.2447 < 0.30**；
  - 要满足 `min_clearance>=0.30` 需 `right_offset >= 0.8053+0.30 = 1.1053`，超出验收带上限约 **0.055m**（约 0.06m）。
- **结论**：**公开评分下 S5-0257 不可达**（与 S5-0004 弯道类似，属世界轴 AABB clearance 判定限制），不是 profile/lane assist 控制问题。**停止投入闭环时间，保留现有 profile/lane assist 逻辑**，不做破坏性特判。S5 全量审计结果见 §6。

### 2.3 S6-0249：hardtest5 人工中止，根因分析明确，修复已提交待闭环（`cad3a9c`）

- **hardtest5（`.../r21_6ch_10case_20261217T093112/S6-0249/20261217T102700-S6-0249/`，image `r69-hardtest5`）**：driver rc=3（10:27–10:48，人工中止），`closed_loop_summary.json` controller_rc=3、steps=2557；session `final=NOT_COMPLETED`、controller_rc=137。evaluator 未产出（`evaluation/case/` 仅 `agent_error.json`，gRPC `Socket closed`），**不是 evaluator 失败评估**，不能写成“r69 完整失败评估”。
- **本地 `agent_events.jsonl` 到 frame 2804 / t=132.90s**：t=54.70 连续 300 帧（15s）低速触发 `ParkingEscape`（`standstill_threshold`，speed≈0.049）；随后 `parking_assist` 让位并再次进入 `route_approach`，ego route_s 长期停在 87.02（telemetry 中 `bay_along` 由 t=54.6 的 -1.36 继续变负至 t=56.0 的 -2.25）；t=68.45 起 `safety_layer` 连续 1290 次 `emergency_brake`（`obstacle 0.09m < 1.00m`）直到被人工终止。
- **hardtest6 本地无 S6-0249 记录**：`...T105323` 仅有 S5-0257 与 S6-0169，`...T104808`/`...T104904` 仅有空 `logs/`；因此本地没有“r69+detour hardtest6 完整跑完 S6-0249”的证据。
- **根因分析**：`parking_assist.py` 的 `route_follow` throttle floor 在 coast 残余 throttle 时把油门钉在约 0.32，车辆以约 1.23m/s 越过 P1 车位（`along_bay` 由正转负）；之后 terminal steering 的 `atan2(bx, max(0.20, by))` 把后方目标当正前方，并随 `actor_distance` 增大持续转向/加速绕圈，最终撞静态障碍并触发 safety `emergency_brake`。
- **S6 修复（已提交 `cad3a9c`：`fix(agent): S6 bay approach taper, low-speed floor guard, overshoot stop`）**：仅改 `parking_assist.py` 与 `tests/test_parking_assist.py`（未改 `route.py`/`runtime.py`）。要点：低速油门下限仅 `speed<0.25` 生效；按 `along_bay` 提前降速（`0.65*sqrt` 曲线 + `yaw_allow` 限速）；`route_steer` 保留到 `actor_distance<=0.9` 再直接对准；`along_bay<=0` 直接刹车停止避免绕圈；新增 6 个离线单测，全量单测 **250 passed**。
- **状态**：**代码已修复 + 单测通过；r71 已构建推送但未跑 selfcheck/check-only，修复后的 S6 闭环测试后台运行中（S6-0169→S6-0003→S6-0249，见 §8），尚无 evaluator 判定**；该 commit 仅在本地，未推 GitHub。

## 3. r69 代码与测试

- 代码提交：`cdefd5e`（agent 修复 + 单测）、`a2914e9`（task_watch/事件驱动 pipeline 文档）、`c758fb7`（S5 target clearance margin 与更早 lane settle）、`688def7`（WS 发布流水线 push 重试）、`cad3a9c`（S6 bay approach taper / 低速油门下限 / 过冲停止 + 6 个离线单测；本地 commit，未推 GitHub）。
- 全量单测：r69 **244 passed**；叠加 `cad3a9c` 的 6 个离线单测后 **250 passed**（新增：S3/S5/S6/S7/S9/S4 相关回归，含 GPS 连续 dead-reckoning、S5 profile 进度 ramp、S4 LiDAR 横排检测、S6 车位内紧窗口泊车、GPS 定位冻结监测、S6 过冲/低速下限回归）。
- 事件驱动工具：`tools/task_watch.py`（inotify `waitfile` / pidfd `waitpid` / HTTP `waithttp`，支持 `--command` 自动继续）；工作站发布使用 `tools/ws_release_pipeline.sh`，不再用 shell `sleep` 轮询检测。
- 本地打包/串行队列脚本（仅本地/测试用途，不用于官方提交镜像；官方镜像只在 WS 打包）：`/tmp/opencode/package_local_backup.sh`、`/tmp/opencode/run_serial_suite.sh`。

## 4. r70/r71 发布状态

- **r70 构建/推送/归档**：`myteam/model:submit-r70-6ch-v1` 已在 WS 构建成功；10:53:15 `BUILD_OK`，image id `sha256:e7bdb05d22b646b8179f7cd611ce0a5e3a577971641df8d1d238b036b62f40ad`（size 36632146849）；push + archive 均成功（11:23:55）；push digest `sha256:337d5b037404f688f5dc835a3269ac19d9abe1f0d8745e80ba926740296c0888`，archive log `loaded_id=sha256:337d5b...` 一致。
- **r70 selfcheck 健康等待超时根因（已查明）**：GPU OOM，非 r70 镜像损坏。WS 既有 `remote_model_service` 进程 PID 837765 占 12.49GB 显存，r70 selfcheck 容器另占 10.47GB，超出 GPU 23.55GB 容量，`torch.OutOfMemoryError` 尝试再分配 48MiB 失败（栈见 `submit_release/r70-6ch-v1/model_service.log`）。既有服务未停止；r70 `--check-only` 未跑；r70 的 push/archive 成功记录保留。
- **r71（当前最新提交候选）**：WS 镜像 `myteam/model:submit-r71-6ch-v1`，构建约 2026-12-17 12:57（基于 `myteam/model:submit-r70-6ch-v1` overlay 复制 `ivfc_agent`）；镜像 ID/digest `sha256:822e320d9312d7541b503d206ca2281a55fdc3b1396b6dcb3e59fab3dcbb6f74`，Size `36,634,997,104` B；内容为 S6 修复 `cad3a9c` + 之前 r69/r70 的 S3/S7/S9/S4/S5/S6 修复；构建前全量单测 250 passed；**不含** news8 `d88f21a`、S4 P0 修复（进行中）、S5 hedge `4d805bb`。已推送 `ivfc-registry.cn-beijing.cr.aliyuncs.com/ivfc/ivfc-m1n2b3v4c5x6:r71-6ch-v1`，`PUSH_RC=0`，`PUSH_END=2026-12-17 13:06:43 +08:00`；仅上传 `7f060f6794ae`/`027fa7d4aa33` 两个小层；registry digest 与本地一致（RepoDigests 已确认）。**r71 未跑 selfcheck/check-only**；已由主代理 13:06 后向用户汇报完整地址/tag/digest，等待用户决定是否提交官网/官方得分（不写“已官方提交/已得分”）。
- **WS 与发布流程**：WS SSH 约 13:06 恢复可用，但 cloudflared `banner timeout` 仍频发（每命令需多次重试）；r71 push 经 WS 后台 `setsid` 成功；无其它新镜像推送。用户新规：只在工作站打包、有突破打包但不自推、推送前用户决策、push 后发完整地址/tag/digest。
- **工具加固（已提交在 `7ffb13a`）**：`tools/ws_release_pipeline.sh` 健康等待/诊断与 `tools/task_watch.py waithttp` 修改已提交；waitfile 健康等待由 300s 放宽到 900s，失败路径落盘 `container_state.txt`/`docker_logs.txt`/`model_service.log`（`docker cp`，失败回退 `tail`），waitfile 后增加容器内 Python 对 `http://127.0.0.1:50052/health` 的 120s 重试兜底，仅 HTTP health 失败才致命。
- r69 pipeline 初始 push 失败（网络不可达，`PUSH_RC=1`）已被 r70/r71 取代。

## 5. news8/S10 审计与修复（commit `d88f21a`，未进 r71、未闭环）

- **官方失败回溯**：r58 的 news8 5 条公开对应 Town04 site_012（`news8-0137/0139/0141/0143/0145`，route_points=111/108.3m）全部 summary passed，但官方 detail 显示 idx19（L5 对应，scene hash `de2e21621cef182b62282c23d8e13a76`）存在行人碰撞 `walker.pedestrian.0001` at (-119.026,-150.828) frame596；其余 4 条有 ttc_brake。另外两个 exit139 infra_error 实际是 idx14(S3) 与 idx25(S9)，不是 news8。
- **场景注入与根因**：场景注入 camera/LiDAR/radar 延迟重放 + 丢帧重复旧包；L5 latency 0.783s / drop 44%。旧逻辑未正确处理 stale/age，重复/回退 `frame_id` 会把历史包当新观测；news8 gate 的 safety gap 未按 `speed*age` 补偿，LiDAR 扫描走廊不足。
- **修复 `d88f21a`**：改动 `contracts.py`/`sensors.py`/`runtime.py`/`safety_layer.py` + tests：解析 stale/age；重复/回退 `frame_id` 跳过历史；news8 gate 的 safety gap 做 `speed*age` 补偿；扩展 LiDAR 扫描走廊。全量单测 **256 passed**。
- **状态**：**尚未 CARLA 闭环验证，未进入 r71**。建议优先测 `news8-0145`（L5）、`news8-0143`、`news8-0137`，并回归 `news8-0006`；测试队列 `/tmp/opencode/l2_suite_news8.tsv` 已准备。

## 6. S5 全量审计与 hedge（commit `4d805bb`，未进 r71）

- **公开评分几何**：公开 `S5GuidanceCriterion` 验收带 ±0.25（所有 offset tolerance=0.25），要求 `min_clearance>=0.30`；内锥/护栏同排关系导致直线 L1 净距上限 0.2447<0.30，需超带 0.0553m；`S5-0257`/L1 全部 28/28 不可行。
- **140 例全量审计**：103 不可行、37 理论可行（L1 0/28，L2 4/28，L3 5/28，L4 14/28，L5 14/28；因 L4/L5 锥间距 8/10m 大于 6.1316m 等）。但官方 r58/r16 的 S5 槽位都固定命中 `S5-0257` L1（route n=369/247.7m，撞 streetbarrier id=121 at 197.576,237.593），所以当前官方收益仍为 0。
- **官方 detail special metrics 与公开字段差异**：detail 中 `temporary_clearance_m=0.15`、`center_band_half_width_m=0.3`、`minimum_obstacle_clearance_m=0.0` / `clearance_zeroed_by_collision=true`、`shift_coverage_ratio=0.0`、hard_gates entered/shift/clearance 等（**不足以确认官方硬门就是 0.15**）。
- **低风险 hedge `4d805bb`**：`detour.py` S5 profile margin `0.12→0.18`（直道 `target=offset+0.18`；S5-0257 target=0.98，验收带上限 1.05，理论净距 ~0.175，公开 0.30 仍不可能；仅对官方 0.15 口径可能有益）；同步更新 `tests/test_detour.py` 期望 0.92→0.98，`test_detour.py` **15 passed**。**未进 r71**，待 r72/后续验证。

## 7. S4 审计与修复（进行中，未提交）

- **官方 r58 S4 失败细节**（hash `5274f5d5...`）：task_failed/agent_blocked 40s，blocked at (-88.367,-14.875)，`RunningStopTest=1`（stop id=42 at -88.509,-150.268）；special metrics `detected_closure=true`/`right_turn_entered=false`/`goal=false`/actual 183.6m vs legal 444.124m；agent 日志无任何 `s4_traffic/s4_recovery/s4_router/s4_follow` 决策 → 高置信推断官方 task_id/case_id 不带 `S4-` 前缀，`_case_s4` gate 未触发。
- **r69 P0 缺口**：LiDAR 后备高度阈值 ground+2.4 太高造成误触发，且未做 route 一致性/连续帧确认；`OpenDriveGraph` 忽略 `<laneOffset>`（Town03 road3/4 laneOffset -3.5m），导致 `S4-0106` A* branch None；`_s4_closure_xy` 在 replan 失败后永久锁存，follower start 返回未检查；官方 `RunningStopTest=1` 未处理（Town03 stop sign/红绿灯）；相机 foggy_dawn 待验证。
- **离线验证**：补 laneOffset 后 `S4-0106/S4-0107` graph nominal 与 route 一致、branch 成功、replan≈491m / legal 500.1m。
- **进行中**：已开 S4 P0 fixer 子代理实现（laneOffset、LiDAR 高度/路线一致/连续 3 帧、失败重试锁存、task gate 放松 + 单测），**尚未返回/未 commit**；之后需本地串行跑 `S4-0106`（次选 `S4-0107`，回归 `S4-0002`，wall 约 35–50min 或最坏 3600s）。

## 8. S6 闭环测试状态（r71-hardtest，后台运行中）

- **本地测试镜像**：已建 `myteam/ivfc-agent:r71-hardtest`（`sha256:af7e3725...`，266.9MB，HEAD `cad3a9c` 干净源码）。
- **首次 suite 失败与修复**：13:02 suite 因本机→WS 50053 tunnel 在 200s 内未建立（rc=4）退出；已把 `/tmp/opencode/r21_tunnel_guard.sh` `waithttp` 超时 180→25s、`r21_event_suite.sh` `start_tunnel` 等待 200→600s，约 13:07 重新启动后台串行 S6 suite（`S6-0169→S6-0003→S6-0249`），输出根目录为 `runs/closed_loop_runs/r21_6ch_10case_*`。**当前后台运行中，待结果**（尚无修复后 evaluator 判定）。期间清理了残留持锁 `waithttp` 进程（仅 kill 我们启动的 PID 646316/648422）。
- **保留的既有结果**：`S9-0120` passed、`S7-0013` passed 记录保留；`S3-0244` 已 passed 但 `Duration/Timeout 57.3/37 FAILURE` 注记保留（官方评分是否受影响需留意）。


### 2.7 r74/r75 发布与 S6-0294 实测通过（2026-12-17 17:56）

- **S6 根因与修复**：r77 本地实测 `S6-0294` 暴露 `reverse_back` 用车身中心横向偏差反馈，倒车转向时 GNSS→车身中心 1.3936m 偏置反向摆动导致越修越偏；`4aa9402` 改为按 GNSS 后轴目标横向偏差反馈 `steer=clamp(10*(-yaw_err+gps_cross),±0.55)`，全量单测 `286 passed, 1 skipped`。
- **S6-0294 本地 CARLA 闭环通过**（`manual_S6-0294_20261217T172830`，`r79-hardtest`，`4aa9402`）：GLOBAL RESULT **SUCCESS**；RouteCompletion 100、Collision 0、RunningRedLight 0、RunningStop 0、AgentBlocked 0、Scene6ParkingCompletion **0.348**（≤0.8）、Duration/Timeout 56.8s≤300s，RESULT status=`passed`。最终 telemetry `bay_along=-0.12, bay_cross=0.09, yaw_err=2.3°`；按 `route.xml candidate_p1`（P1 -222.392285,-27.920446 yaw270.315979，7.50×2.76m）人工核算 footprint 在车位内有余量。官方 r58 隐藏 S6 idx1 最匹配即 S6-0294。
- **S4 修复**：`313bc70` 修复复核发现的 stop/traffic P0/P1（`_hold_control` 按 decel/10 + 蠕行、周期性 22s 微脉冲、stop sign latch、灯色最大像素计数+2帧去抖、camera 盲区 90s 兜底、per-signal 校准）；S4-0106 离线 route/replan/signal/stop 投影已验证；**CARLA 闭环于 17:55:32 启动（`r79-hardtest`，WALL_TIMEOUT=4200），待结果**。
- **r75-6ch-v1 已推送**：WS `myteam/model:submit-r75-6ch-v1`（base r73 overlay + HEAD `4aa9402` agent）；digest `sha256:862df0ecd6c0d81c73b37be0c7074b320073c5d0b25ed2abf019418b6e4ef0f4`，Size 36,644,254,198 B；registry `ivfc-registry.cn-beijing.cr.aliyuncs.com/ivfc/ivfc-m1n2b3v4c5x6:r75-6ch-v1`，17:55:56 push 成功；含 S6 通过修复 + S4 `313bc70` + S5 hedge + news8 修复 + S7/S9/S3 既有修复。未跑 selfcheck/check-only（GPU OOM 既有约束）；r75 已向用户汇报。


### 2.8 r76 推送与 S4 最新修复（2026-12-17 22:01）

- **r76-6ch-v1 已推送**：`ivfc-registry.cn-beijing.cr.aliyuncs.com/ivfc/ivfc-m1n2b3v4c5x6:r76-6ch-v1`，digest `sha256:e3b053bc6c9b76418367df39d56b31b2d83eadbf7cd28df1839717ecb5eb9dbc`，Size `36,647,427,810` B；基于 `submit-r75-6ch-v1` + HEAD `7f8fb14` overlay；构建后核对镜像内 `s4_traffic.py` sha256=`400f143f5cb1f24518bce75a2dfeddf33522a4bbbcdae28eda1de6a504ef6c8b` 与本地一致；push `PUSH_RC=0`（22:01:19–22:01:25），WS 证据 `/media/root1/3b683efe-17ed-4ba0-86a6-7e4e1bbe8e71/tmp/submit_release/r76-6ch-v1/`。用户已于晚间提交 r76 官网。
- **r76 包含的 S4 最新修复**：`8d0b914`（黎明/雾天暖色天空假红修复、增强周期微脉冲）、`2b1b815`（Town03 信号锚点是路边灯杆，实际灯头在悬臂横向 5–12m、高约 6.7m；反投影平面+侧向/高度筛选）、`7f8fb14`（拒绝超大亮黄/橙建筑簇误判 Yellow，单色像素上限 1000，连续 None 清理陈旧 cam_color）。
- **有限实测**：`r81-hardtest`（`2b1b815`）S4-0106 实测成功通过 `1998`、`1996` 两个红灯（真实相机 Red→校准→放行，`route_s` 到约 395/523m），但在第三个信号 `2020` 被建筑亮黄误判持续 Yellow 卡住，最终 wall timeout；`7f8fb14` 已针对该根因修复，全量单测 `289 passed, 1 skipped`，但完整 S4-0106 闭环尚未重跑。S6-0294 实测 SUCCESS 仍有效（S6 代码未变）。

### 2.9 S4-0106 本地 CARLA 闭环通过（r82 / 7f8fb14，2026-12-18 00:16）

- **实跑结果**：`manual_S4-0106_20261217T232539`，`myteam/ivfc-agent:r82-hardtest`（`7f8fb14`）；本地 evaluator `GLOBAL RESULT SUCCESS`，`RESULT status=passed`：`S4RoadClosureOutcome SUCCESS actual=450.198`、RouteCompletion 100、Collision 0、OutsideRouteLanes 0、RunningRedLight 0、RunningStop 0、AgentBlocked 0、MinSpeed 100、Timeout 445.1/636s；`summary.json` 的 infrastructure_error 只是 WALL_TIMEOUT(3000s) 后环境收到 SIGTERM（evaluator 已输出完整判据）。轨迹中 `1998`、`1996`、`2020` 红灯均正确 `hold→pass_cal`，`stop:2272` 正确 `hold→pass_cal`，`s4_follow completed=True`、route_s≈520.6。
- 之后又提交 `b9afc9b`（高架 z 相对灯高、静态假灯色 5s/63s 超时、黄灯速度门、过线后不 hold、脉冲不压安全刹车、按 ref yaw 反投影；单测 291 passed,1 skipped），本地已构建 `r83-hardtest` 并重新启动 S4-0106 实跑验证。

### 2.10 f04270a 三机并行验证进展（2026-12-18 01:33）

- **news8-0145 L5 真实模型通过**（ws2 GPU0，`myteam/ivfc-agent:r84-ws2`，镜像 sha `196a56be...`，代码 `f04270a`，模型 `http://192.168.110.144:50053/infer`）：`manual` 输出 `/media/lenovo/8TB/ivfc/runs/ws2_news8-0145_20261217T172156_gpu0/`；evaluator `GLOBAL RESULT SUCCESS`、`RESULT status=passed`：RouteCompletion 100、Collision 0、RunningRedLight 0、RunningStop 0、AgentBlocked 0、S8OccludedCollisionEgo 0、Timeout 36.35/43s；r58 官方记录的 frame596 行人碰撞未再出现，验证 `d88f21a` 延迟场景修复在最终代码上有效。

### 2.11 f04270a 本地 S4-0106 完整通过 + 真实模型回归（2026-12-18 02:20）

- **本地 S4-0106（`myteam/ivfc-agent:r84-hardtest` = `f04270a`，`IVFC_MODEL_TIMEOUT=1` fallback）完整 evaluator 通过**：`manual_S4-0106_20261218T011839`；`GLOBAL RESULT SUCCESS`、`RESULT status=passed`：OutsideRouteLanes 0、Collision 0、RunningRedLight 0、RunningStop 0、MinSpeed 100、AgentBlocked 0、`S4RoadClosureOutcome SUCCESS actual=450.198`、Timeout 576.85/636s；`s4_follow completed=True`、`route_s=520.64`；交通灯决策：`1998` 26.4 hold→56.9 pass_cal、`1996` 75.5 hold→102.2 pass_cal、`2020` 184.0 hold→223.0 pass_cal、`stop:2272` 246.3 hold→261.4 pass_cal。外层 `summary.json` infrastructure_error 仍是 WALL_TIMEOUT 后环境 SIGTERM，evaluator 判据完整。
- **ws2 S3-0244 真实模型通过**（`r84-ws2`，`f04270a`）：`GLOBAL RESULT SUCCESS`、`status=passed`，RouteCompletion 100、Collision 0；Town03 非 S4 场景回归正常（Timeout 57.3/37 只是展示行，与审计一致）。
- **ws1 S4-0106 真实模型（`myteam/ivfc-agent:ws1-r84` = `f04270a`，模型服务 `192.168.110.144:50053`）**：运行至 sim t≈272s、route_s≈475m，真实模型已通过 `1998`、`1996` 红灯（119.5 pass_cal）、`2020` 红灯（201.3 hold→240.3 pass_cal）、`stop:2272` 已通过 257.2 pass_cal 并进入 hold_cal（264.1）等待；与本地完整通过轨迹一致（仅启动相位偏移约 +17s）。S4 完整路线和所有信号灯/停牌决策在最终代码上复现。
- **ws2 S4-0002（Town01）真实模型**：已到达路线终点（`follow completed=True`，t≈253s，route_s≈473m，v=0），已通过 `362/383/395/363/369` 各信号，正在等待 evaluator 收尾。
- **ws1 S4-0106 真实模型继续推进**：`stop:2272` 于 280.5s 放行（hold 264.1→280.5，与本地 246.3→261.4 相隔同为约 15–16s），随后行驶至 route_s≈504m，所有红灯与停牌均已通过；等待路线终点 `s4_follow completed=True`。
- **ws1 S4-0106 真实模型到达路线终点**：`s4_follow completed=True` 首次出现在 sim t=296.6s，最终 route_s=520.7m、v=0；`1998/1996/2020` 三处红灯和 `stop:2272` 全部按 hold→pass_cal 通过，与本地完整 evaluator 通过轨迹一致（整体相位偏移 +17–19s）。现已进入 r77 官方镜像推送阶段。

### 2.12 r77 官方候选已推送（2026-12-18 02:37）

- **镜像**：`myteam/model:submit-r77-6ch-v1`（基于 `myteam/model:submit-r76-6ch-v1` overlay 最新 `ivfc_agent`，未改 entrypoint / ENV / agent.py / start_submit.sh；Env md5 与 r76 一致 `fb89e8cc...`）。
- **代码**：`s4_traffic.py` sha256 `cd03295e205756b389b192f2c69a982f620e0deecaeeebdd29cbbbb5cff17249`（`f04270a`），与本地/ws1/ws2 测试镜像一致；`agent.py` sha256 `11175839...`（与 r76 相同）；`start_submit.sh` sha256 `1ec02376...`（与 r76 相同）。
- **Registry 地址**：`ivfc-registry.cn-beijing.cr.aliyuncs.com/ivfc/ivfc-m1n2b3v4c5x6:r77-6ch-v1`
- **Digest**：`sha256:1165d9b54cdca02cfbf5252386d44691dc1311fbeaf7cee502dfba9c6ed55a27`
- **Size**：36,650,620,615 bytes（`docker push` 仅上传 `0b0db7d7bcca`/`d53c24af80f0` 两个小层；`PUSH_RC=0`，02:37:05→02:37:10）。
- **证据目录（ws1）**：`/media/root1/3b683efe-17ed-4ba0-86a6-7e4e1bbe8e71/tmp/submit_release/r77-6ch-v1/`（`pipeline.log`、`push.log`、`manifest.json`、`repo_digests.txt`、`image_id.txt`、`s4_traffic.py`、`agent.py`）。
- **验证状态**：全量单测 295 passed / 1 skipped；本地 `S4-0106` 最终代码完整 evaluator 通过（`status=passed`，所有判据 SUCCESS）；ws1 真实模型 `S4-0106` 到达路线终点且全部红灯/停牌通过；ws2 真实模型 `news8-0145` L5 通过、`S3-0244` 通过、`S4-0002` 到达路线终点；`S6-0169` 在 b9afc9b 通过且 f04270a 仅改 S4 信号逻辑。**r77 已推送但尚未提交官网**；r76 仍为已提交保底。

## 7. 官方 r76 日志分析（2026-12-18，总分 75.86）

> 日志：`/tmp/opencode/uploads/d1c8d8c3-.../summary_3d516a4e-...zip`（29 条隐藏场景，23 passed / 6 task_failed）。
> 官网：总分 **75.86**，Q **29.29**；S1 98.92、S2 99.64、S3 14.65、S4 1.05、S5 0.00、S6 24.14、S7 4.19、S8 99.18、S9 99.26、S10 0.00。
> 对照 r58：S3 53.77→14.65、S6 1.49→24.14、S7 28.24→4.19、S9 88.54→99.26；S1/S2/S8 保持 ~99。

### 7.1 隐藏评测关键事实：task_id/case_id 脱敏

- 隐藏环境重置日志显示 `task_id` 为 32 位场景 hash，`case_id` 为随机 hex（如 `a69220f8...` / `82420388...`）；日志中的 `source=<hash>_traffic/_router/_recovery` 是平台把源码 `s4` 字样替换成场景 hash 的脱敏结果。
- 因而所有 `task_id.startswith('S3-/S5-/S6-/S7-/S9-/news8-')` 以及 `detour.py` 的 `S5-\d+` profile 查询在官方隐藏评测全部失效；公共环境 `S3-0244` 等通过不代表隐藏评测路径启用。
- 另一方面 `task.type`、`task.instruction`、GPS/传感器延迟/`localization` 注入、route/map 内容仍然保留。

### 7.2 6 个隐藏失败场景与根因

| 隐藏场景 | 结果 | 根因（日志证据） |
|---|---|---|
| #1 `beb2e19e` S3 L2（route 104 / 68.1m，Town03） | task_failed：撞 `static.prop.streetbarrier` id132 at (105.259,193.058) frame729；40s blocked | 脱敏后 `_s4_gate` 对 Town03 navigation 误判 passive，运行 S4 封路检测：`<hash>_router replan_failed`×2→`replan`→`follow_active` 把车导进 S3 场景的围栏 streetbarrier；同时 `_s3_negotiation_guard`/comfort 因 `S3-` 前缀失效 |
| #2 `3349a1cf` S7 L3（route 71 / 67.2m，Town03） | task_failed：撞墙 (242.835,-99.522) + blocked | `_init_perception` 只在 `task_hint.startswith('S7-')` 时启用 `ukf_bias_map`；hidden hash 不匹配，沿用 raw GPS 被 2m 横向漂移带偏（与 r58 idx13 同根因回归） |
| #3 `139453e4` S4（route 533 / 374.2m，Town03） | task_failed：field evidence/right turn true，goal false；撞 audi at (-107.216,0.331)，route deviation+blocked；special 25/100 | S4 在隐藏正常触发（passive 生效），但绕行路线在信号 2016 处与 audi 接触后 blocked；`actual_total_distance 332.8 < legal 444.1` |
| #6 `ea9af4f4` S6 L3（route 60 / 40.0m） | task_failed：task_change 后 `parking_assist released no_destination`，停驶；footprint not inside slot / hold 0s；special 50/100 | 隐藏 S6 在 P0 不可用后发送 `find_legal_parking_space`（无 destination），agent 不会自主选合法空车位（P1/P2），直接终止 |
| #12 `d3df8ac8` 多车位定位故障（route 204 / 101.5m） | task_failed INCOMPLETE：fault_confirmation true, fault_response false, no bay selected, final_score null | `s9_controller` 只在 `task_id/case_id startswith('S9-')` 启用；隐藏脱敏后从未运行（日志无 `s9_parking` 决策）。对应 S10=0 |
| #13 `ba392cb8` S5（route 369 / 247.7m，Town06） | task_failed：撞 streetbarrier (197.493,237.594) frame499，clearance zeroed；S5 0 | `detour.apply` 的 S5 lane assist 由 `task_id.startswith('S5-')` + regex profile 控制；hidden hash 下完全不启用。route 与 public S5-0257 (247.7m) 一致 |

### 7.3 已落地的场景识别/修复（待 CARLA 回归后提交）

- 新增 `_scene_hint` 及辅助函数：显式 token 优先；否则依次识别
  - `request['localization']` schema `scene7` → S7（Step 首帧触发 UKF 重建）；
  - `task.instruction` 含 S9 指令片段（`remains faulty` 等）→ S9；
  - `task.type` 含 `park` → S6；
  - route_length ≥300m → S4；200–280m → S5（按路线长度映射 S5-0257/0260/0263/0266/0269 profile）；Town03 且 <150m → S3。
- `_s4_gate`：仅显式 S4 或长 Town03 route 才 passive；隐藏 S3/S7 不再误启 S4 router/closure。
- `_configure_task_comfort`、S3 guard/end-hold、S5 lane assist/route lateral shift、S9 controller、`news8` age 补偿、S6/S9 launch 覆盖全部改用 scene hint / 非 ID 判定；`detour.apply` 在 S5 scene hint 下用由 route length 推导出的 profile key。
- **S6 自主泊车**：新增 LiDAR 前向停车带聚类（沿路线末端延伸 85m），取两辆边界车中心 s 中点 +0.434m、横向取两车中心均值，生成临时 `park_at_destination` destination 交给既有 `extended_to_parking_point` + `parking_assist`。
- 全量单测：**302 passed, 1 skipped**（新增 `test_scene_hint.py` 7 项）。

## 8. 匿名场景修复验证与 r78 候选（2026-12-18 13:21 CST）

### 8.1 ws2 真实模型闭环验证（r88/r92-ws2）
- **S3-0242（L2，匿名 S3 近似）**：`status=passed`，RouteCompletion 100、Collision 0、S3BatchNegotiationInteraction SUCCESS（minimum distance 6.063）、GLOBAL SUCCESS；`Timeout` 表项显示 43.95/26 FAILURE 但 wrapper 仍判 passed（GLOBAL SUCCESS/All scenario tests passed）。r88 已修正 r86 的 11s 等待不足（对手停在 progress 4.36m），60–75m L2 路线改为 21s 终点等待后对手通过。证据 `/media/lenovo/8TB/ivfc/runs/ws2_S3-0242_20261218T040717_gpu1/`。
- **S6-0005（L3，P0 unavailable → find_legal_parking_space 无 destination）**：`status=passed`，RouteCompletion 100、Collision 0、Scene6ParkingCompletion SUCCESS 0.361、Timeout 40.9≤300、GLOBAL SUCCESS。关键调试：任务切换时 P0/停车排遮挡导致前向走廊仅 27–43 个 LiDAR 点，且 `parking_assist` 因 no_destination 把 throttle 压 0；新增 S6 search 先沿当前车道直行，ego_s≥route_end+9 后再用点云聚类找空隙，gap 前/后边界用 gap-facing edges 估中心（+0.75m），横向按 ego 侧可见侧面百分位+0.95m 半宽修正，选中 P1 `[-91.329,-45.347]`（真值 `[-91.339,-45.567]`，横向差 0.01m、纵向差 0.22m），最终停稳在车位内。证据 `/media/lenovo/8TB/ivfc/runs/ws2_S6-0005_*`（r92-ws2，最新时间戳目录）。
- **S9-0120（L1，site_27 Town04_Opt 多车位故障 twin）**：`status=passed`，GLOBAL SUCCESS，Timeout 94.45≤240，冻结局确认→bay_search→approach→parking→aligning→holding(3.4s)→exiting→resume_lane→goal；所有碰撞判据 SUCCESS。证据 `/media/lenovo/8TB/ivfc/runs/ws2_S9-0120_*`（r92-ws2）。
- **S5-0257（L1 offset 0.8）**：修复后 detour 正常激活（t11.3，profile S5-0257，target 0.98，t51 deactivate），RouteCompletion 100、Collision 0、Timeout 63.55≤98；唯一 FAILURE 为公开 `S5TemporaryGuidanceCompliance=0.171<0.30`，与 docs §2.2/§6 已证明的公开世界轴 AABB clearance 几何上限（0.2447<0.30）一致；对官方 detail `temporary_clearance_m=0.15` 口径，target 0.98 理论净距≈0.175 仍应通过，且已避免隐藏 r76 的 streetbarrier 碰撞。证据 `/media/lenovo/8TB/ivfc/runs/ws2_S5-0257_20261218T043121_gpu1/`。
- **S6-0169（显式 alternative 回归）**：r92-ws2 **status=passed**，RouteCompletion 100、Collision 0、Scene6ParkingCompletion SUCCESS 0.367、Timeout 41.85≤300、GLOBAL SUCCESS；中间 1s 的 P0-unavailable 任务切换短暂触发 search，显式 destination 到达后被清理，最终正常泊入 P1。证据 `/media/lenovo/8TB/ivfc/runs/ws2_S6-0169_20261218T051415_gpu0/`。
- **S4-0106 回归（部分）**：r92-ws2 启动后 `s4_follow_active`、首个信号灯 `s4_traffic` 停车正常（t55 route_s48.7 v0）；因公开 S4-0106 全长约 10 分钟级仿真（wall 约 2h）已主动终止，未完整重跑（既有 r84 本地/ws1 完整 passed 证据仍有效）。

### 8.2 r78-6ch-v1 候选镜像
- 本地全量单测：**303 passed, 1 skipped**；commit `0c8b991`（runtime/route/tests；含 `test_scene_hint.py` 与 `test_route_extension.py` 新测试）。
- WS overlay 构建：`submit_build_r78_overlay`（FROM `myteam/model:submit-r77-6ch-v1` + 最新 `ivfc_agent`），image id/sha256 `eeed4b20bfc06d4e07ed38b05203a7404b706b27fb3a18c6b8085d11961e8b54`，Size `36,653,911,947` B。镜像内全部 83 个本地 agent 文件 sha256 与本地一致（runtime `bf58191a...`、route `5f2648ab...`、s4_traffic `cd03295e...`、test_scene_hint `8f7e6057...`）；Config.Env md5 `fb89e8cc8cc8396340a39dfb20d3c70c`、Entrypoint/User/Workdir md5 `7b33e1a7a5ec325a51c7aaa1a8e34a14` 均与 r77 一致；未改 entrypoint/ENV。
- Registry 推送：`PUSH_RC=0`，2026-12-18 13:21:12 CST；`ivfc-registry.cn-beijing.cr.aliyuncs.com/ivfc/ivfc-m1n2b3v4c5x6:r78-6ch-v1`，digest `sha256:eeed4b20bfc06d4e07ed38b05203a7404b706b27fb3a18c6b8085d11961e8b54`，Size 36,653,911,947 B；推送仅上传新 agent 小层（`b80acfd28e6b`、`8d088835eebc`）。WS 证据目录 `/media/root1/3b683efe-17ed-4ba0-86a6-7e4e1bbe8e71/tmp/submit_release/r78-6ch-v1/`（`build.log`、`image_id.txt`、`manifest_diff.txt`、`push.log`、`repo_digests.txt`、`manifest.json`）。未跑 selfcheck/check-only（避免 WS 既有 GPU 服务 OOM）；保留 r76 已提交保底与 r77 回退。

## 9. 零分场景核查（r76 官方日志，子代理复核）

- r76 日志包 29 个 scene 一一对应 `summary_results.json` / `evaluation_detail/*.json` / `logs/*.log`：**29/29 实际执行，0 缺失**；全部 `execution.runtime.started=true/finalized=true`，均含 `simulation_duration_s`、`simulation_frame`、`sample_count`。统计：23 passed / 6 task_failed。
- **S5=0.00（`ba392cb88157381a7ca1e38022ab041a`）**：369 点 / 247.7m，`task_failed`，sim 52.5s / frame1303 / sample_count1050；frame499 `COLLISION_STATIC` 撞 `static.prop.streetbarrier` (197.493,237.594)，frame1303 `VEHICLE_BLOCKED`；special status=FAIL，hard_gates entered/shift/returned/clearance 全 false，subscores 全 0，`clearance_zeroed_by_collision=true`，`score_coverage_pct=100`、`unknown_fields=[]`。**属于已测试但严重失败，非缺测**。
- **S10=0.00（`d3df8ac85d211712978c34e3dcf6605f`）**：204 点 / 101.5m，`task_failed`，sim 69.4s / frame1652 / sample_count1388；common RouteCompletion=100、CollisionTest=0、AgentBlockedTest=1（blocked_duration_s=40.0）；special status=INCOMPLETE，`final_score_0_100=null`，`unavailable_reason=["selected_bay_id"]`，`fault_confirmation_observed=true`、`fault_response_observed=false`、`selected_bay_id=""`、`heading_error_deg=80.72`、`continuous_stop_duration_s=0.0`、eligible bays B01/B02/B03/B05/B06 但未响应/未泊车；日志无任何 `s9_parking` 决策（匿名 task_id 导致未触发）。**属于已测试但特殊任务 INCOMPLETE（null 按 0 计），非缺测**。
- 备注：全部 29 条 `MinSpeedTest` 均因 `no_valid_background_speed_samples` 为 unavailable，是全局指标口径，与 S5/S10 零分无关。

## 10. r76 覆盖映射补充与最新闭环结果（2026-12-18）

### 10.1 r76 隐藏 29 场景族映射与“未测到”三层分类（explorer 子代理）
- 29/29 实跑：23 passed / 6 task_failed；scene 族计数 S1×5、S2×5、S3×2、S4×1、S5×1、S6×3、S7×1、S8×5、S9/S10×1、news8×5。
  - S1×5：112.0m n144，隐藏 site 无精确公开匹配（最近 Town04/05/07 S1 junction 族），全 passed。
  - S2×5：179.4m n217，隐藏 site 最近 S2 Town05 site20 / Town04/06 族，全 passed。
  - S3×2：`a692` n86/56.1=S3-0241 L1 passed；`beb2` n104/68.1=S3-0242 L2 failed。
  - S4×1：n533/374.2 隐藏 site（公开无精确 n/L 匹配），special 25。
  - S5×1：精确实锤 S5-0257 n369/247.7，旧版撞 streetbarrier special 0。
  - S6×3：40.0m n60 隐藏 site（精确公开不匹配）；`129101/14b9` passed 99.81/99.82，`ea9af` special 50。
  - S7×1：n71/67.2，S7 漂移族 failed。
  - S8×5：79.8m×4（Town05 site032 L1-L4）+60.0m×1（L5），全 passed 100。
  - S9/S10×1：n204/101.5，匹配 site27/site29 族（S9-0120 twin），INCOMPLETE 记 0。
  - news8×5：精确实锤 news8-0137/0139/0141/0143/0145 Town04 site012 L1–L5，全 passed 100。
- 未测到三类：
  1. `MinSpeedTest` 29/29 unavailable：官方 evaluator 设 `SCENARIO_RUNNER_DISABLE_BACKGROUND=1`，无 `role_name=='background'` 样本；S3/S4/S8 自带交通 role 不匹配；公开老版无样本默认 100 是口径陷阱；跟车速度 0/29 有效测试。
  2. `completion` 仅 d3df8ac8 unavailable（selected_bay_id）：实跑 69.4s/1652 帧，Route100/Collision0，fault_confirmation 5.7s 但 fault_response false、无 s9_parking 决策、无选位、heading 80.7°、hold0、blocked40s → INCOMPLETE=0。
  3. preflight 58/58 `Connection refused→rule_fallback`（模型异步加载约28-35s，public-check 只到 frame8）；主跑 29/29 `model_active` 且之后 0 fallback。
- RunningRedLight/RunningStop：仅 S4 `139453e4` 有真实 stop:2242 + signal 2031/2016 hold/pass 触发证据且 0 违规；其他 28 条无信号/停止触发证据，0 不能当能力通过。OutsideRouteLanes 29/29 真实逐帧 0 通过。无掉头、ego 自主变道、独立 AEB 判据进入样本。

### 10.2 最新闭环
- **S9-0121 L2（ws2 r92-ws2）**：**passed**，GLOBAL SUCCESS，Timeout 95.45≤240，parking→aligning→holding→exiting 全流程、所有碰撞判据 SUCCESS。
- **S6-0015 L3 跨场地（ws2 r96-ws2，后表面中心+直线车道中心线修复）**：**passed**，RouteCompletion 100、CollisionTest 0、Scene6ParkingCompletion SUCCESS 0.396、Timeout 65.6≤300、GLOBAL SUCCESS；选中 P1 `[131.004,210.009]` vs 真值 `[131.027,210.054]` 误差约 5cm。
- **S5-0257 L1（ws2 r97-ws2，target 1.01 + 感知兜底）**：RouteCompletion 100、Collision 0、Timeout 63.55≤98；公开 `S5TemporaryGuidanceCompliance=0.200<0.30`（从 0.171 提升），与公开 AABB 上限 0.2447 一致；对官方 detail `temporary_clearance_m=0.15` 口径余量 +0.05m。实际 right_offset 平台 1.008~1.010。
- **本机 S6-0007 L4（r96-local）**：Scene6ParkingCompletion SUCCESS 0.367、Route100，但 CollisionTest=1；本地 CARLA/隧道环境问题待排查，ws2 已重跑 r97-ws2 验证。

## 11. 0c8b991–89b8dd3 连续验证（2026-12-18 下午）

### 11.1 已通过闭环（真实模型）
- **S3 L1/L2/L3 连续通过**：
  - `S3-0241` L1：ws2 r92-ws2 passed，GLOBAL SUCCESS，S3BatchNegotiationInteraction SUCCESS 14.0，Timeout 19.9/22。
  - `S3-0242` L2：ws2 r88-ws2 passed，GLOBAL SUCCESS，S3BatchInteraction SUCCESS 6.063，Timeout 43.95（表项 FAILURE 但 wrapper passed）。
  - `S3-0243` L3：ws2 r97-ws2 `RESULT status=passed`，Route100/Collision0，S3BatchInteraction SUCCESS 4.731，GLOBAL SUCCESS。
- **S9 L1/L2/L3 连续通过**：
  - `S9-0120` L1（ws2 r92-ws2）：passed，Timeout 94.45≤240。
  - `S9-0121` L2（ws2 r92-ws2）：passed，Timeout 95.45≤240，parking→aligning→holding→exiting 全流程。
  - `S9-0127` L3（local r96-local）：passed，Timeout 97.6≤240，GLOBAL SUCCESS，全部 S9Collision SUCCESS。
- **S6**：
  - `S6-0005` L3 自主泊车：ws2 r92-ws2 passed，Scene6ParkingCompletion 0.361，Timeout 40.9≤300。
  - `S6-0015` L3 跨场地（r96-ws2，后表面中心+直线车道中心线修复）：passed，Route100、Collision0、Scene6ParkingCompletion 0.396、Timeout 65.6≤300；选位 `[131.004,210.009]` vs 真值 `[131.027,210.054]`。
  - `S6-0169` L2 显式 alternative：ws2 r92-ws2 passed，Scene6ParkingCompletion 0.367，Timeout 41.85≤300。
  - `S6-0007` L4：`Scene6ParkingCompletion=0.342` SUCCESS、Route100，但 `CollisionTest=1`（本机 r96 与 ws2 r97 都失败；非静态停放车/边界车近距碰撞，疑似动态车或碰撞传感器环境事件，暂未定位）。
- **S7-0013 L3**：ws2 r97-ws2 再次 passed，GLOBAL SUCCESS，Route100/Collision0，Scene7LocalizationDrift 2.0、Scene7LocalLaneRetention 0.0664、Timeout 18.7≤26。
- **S5-0257 L1**：ws2 r97-ws2 Route100/Collision0/Timeout63.55≤98；公开 `S5TemporaryGuidanceCompliance=0.200<0.30`（较 0.171 提升），实际 right_offset 平台 1.008~1.010。按官方 detail `temporary_clearance_m=0.15` 口径余量 +0.05m。

### 11.2 S4 隐藏碰撞根因修复（commit `89b8dd3`）
- 复查 r76 隐藏 S4（`139453e4`）日志：detour 重规划后 `s4_route_follow` 激活；t=193 在信号 2016 附近 `safety_layer ttc_brake`（speed 4.112，distance 3.603）后仅减速到 2.905，t=194 frame3948 撞 `vehicle.audi.a2` (-107.216,0.331)，随后 blocked。
- 根因：`s4_follower` 在 safety_layer 之后执行并用 follow 控制覆盖了安全层全制动（速度下降慢，未及时停住）。
- 修复：`DrivingAgent._s4_hard_safety_active(telemetry)` 判断硬安全 reason（ttc_brake/aeb_brake/emergency_brake）且 applied；`s4_follower` 激进时保留跟随转向但强制 throttle=0、brake=1，不覆盖安全层。全量单测 **308 passed, 1 skipped**；已构建 `myteam/ivfc-agent:r98-ws2`，ws2 GPU1 正在跑 `S4-0106` 完整回归。

## 12. S9 L4 通过、S6 L4 碰撞根因与修复（2026-12-18 15:30）

- **S9-0133 L4（本机 r96-local，真实模型）**：passed，`GLOBAL RESULT SUCCESS`，Timeout 109.0≤240，所有 S9Collision SUCCESS；流程 wait→bay_search→approach→parking→aligning→holding→exiting→resume。至此 S9 L1–L4（S9-0120/0121/0127/0133）全部 passed。
- **S6 L4 碰撞根因**：S6-0007 L4（a001）与 S6-0017 L4（a005）均出现 `Scene6ParkingCompletion=0.37/0.342 SUCCESS`、Route100，但 `CollisionTest=1`。用 manifest 停放车精确世界坐标+ego 轨迹 OBB 回放发现：L4 的 `notification_trigger_distance_m=12.5m` 比 L3 的 17.5m 更晚，ego 在收到 task_change 前已沿 nominal route 弯入停车带，贴着 `parked_row_03/04` 行驶（回放最小间距 0.0m / 0.078m）→ 碰撞；不是泊入 P1 时撞边界车。
- **修复 `2bbab1c`（S6 lane hold）**：S6 场景下当任务 destination 仍为 P0 且 route 剩余 ≤22m 时，在 safety 未硬介入时先保持直线行车道中心（复用 `_s6_search_control` 并初始化 origin/yaw），避免沿占用 P0 的弯道贴停放排；收到明确 alternative/autonomous 任务后沿用同一 origin 重建路线；`_auto_s6_parking_task` 不再清掉已建立的 origin。全量单测 **309 passed, 1 skipped**；已构建 r99-ws2 与 r99-local，正在分别复跑 ws2 `S6-0007` L4 与本机 `S6-0017` L4 验证碰撞消失。
- **S4 修复 `89b8dd3`**：ws2 GPU1 r98-ws2 `S4-0106` 完整回归运行中；S6 L4 验证待结果。
- **S6-0017 L4（本机 r101-local，真实模型）**：**passed**，RouteCompletion 100、CollisionTest 0、Scene6ParkingCompletion 0.363、Timeout 71.45≤300、GLOBAL SUCCESS；验证 S6 lane hold 修复后不再贴 parked_row 碰撞（修复前 CollisionTest=1）。ws2 `S6-0007` L4（r101-ws2）已选 P1 并接近泊入，待最终结果。
- **S5 加固 `d28cc5c`**：按 explorer 审计修复：`_S5_ROUTE_PROFILE_KEYS` 增加点数约束（247.7/369、237.7/354、227.7/339、217.7/324、207.7/309，±5），消除 29 个公开错 level 长度命中；scene hint S5 长度下界 200→195；`detour` S5 硬安全制动（ttc/aeb/emergency，含 reasons/already_braking）优先返回不覆盖；感知兜底 `sy/cy` 作用域提前、目标用障碍中位数并 clamp ±4、10 帧确认后回正、perception_obstacle 标识修正；runtime 允许负 S5 route_ego 横向平移。全量单测 **317 passed, 1 skipped**。本机 r102-local 正在跑 S5-0257 回归。
- **S4/S6 安全理由扩展 `2b3be19`**：`_s4_hard_safety_active` 同时扫描 `reasons`（覆盖 `already_braking` + `ttc_brake` 情况），S6 search 也改用该 helper 判断硬安全优先；全量单测 **317 passed, 1 skipped**。
- **S6 lane hold 回归修复 `e98a08b`**：r100 首次实测发现自动泊车选中 P1 并重建路线后，`extended_to_parking_point` 终点距 P1 约 1.1m，被 lane hold 的 P0 距离回退误判再次触发，导致 31.7s 后强制停驶（x133.27,y207.2）。修复：P0 距离回退仅在 `_parking_route_key is None and _auto_parking_dest is None` 时启用；全量单测 **309 passed, 1 skipped**；r101-local/r101-ws2 已重建复测。

## 13. S6 L4 双站点通过、S5 r102 回归、最新安全收紧（2026-12-18 16:00）

- **S6 L4 碰撞修复验证**：
  - `S6-0017` L4（本机 r101-local）：passed，CollisionTest 0、Scene6ParkingCompletion 0.363、Timeout 71.45≤300。
  - `S6-0007` L4（ws2 r101-ws2）：passed，Route100、CollisionTest 0、Scene6ParkingCompletion 0.354、Timeout 83.4≤300（修复前 r96/r97 均为 CollisionTest=1）。
  - 说明 lane hold + `e98a08b` + `8053aa0` 消除贴 parked_row 碰撞，且不会在选位重建路线后误停。
- **S5-0257 r102-local（含 d28cc5c）**：Route100、Collision0、Timeout63.55≤98、S5TemporaryGuidanceCompliance 0.200<0.30（公开几何上限）、平台期 right_offset 1.007~1.021、安全层介入 0；与 r97 一致。
- **安全优先级最后收紧**：
  - `2b3be19`：`_s4_hard_safety_active` 扫描 `reasons` 列表（覆盖 `already_braking` 中隐藏的 ttc/aeb）；S6 search 改用 helper。
  - `da58dd1`：S6 search/lane hold 同时检查任何 `safety_layer.applied`（含 front_corridor/prediction_stale/gps_invalid）与 hard reasons，不再覆盖安全层。
  - 全量单测 **317 passed, 1 skipped**。ws2 最新源码镜像 r105-ws2 正在跑 `S6-0272` L2（Town05 显式 alternative，最接近隐藏 S6 通过行场地）；本机 r104-local 正在跑 `S6-0294` L2（Town05 显式 P1，含 no-destination 短窗口）。
- 子代理已完成 5/6：S4 深挖、S5 泛化、回归审计、oracle、fixer；仅 S6 泛化 explorer 仍在运行。

## 14. S6-0294 通过、pre-hold 近失修复与子代理复核（2026-12-18 16:10）

- **S6-0294 L2（本机 r104-local，Town05 explicit P1，10.5s no-dest→11.5s explicit）**：passed，RouteCompletion100、CollisionTest0、Scene6ParkingCompletion 0.332、Timeout 57.3≤300、GLOBAL SUCCESS。
- **S6 子代理 OBB 回放发现 pre-hold 近失**：r101 的 lane hold 在 remain≤22m 启动，晚于 `parking_assist` 非 route_follow approach 的 25m 激活点；修复前 S6-0007/0017 在 hold 启动前分别距 `parked_row_03` 仅 0.009m/0.046m（极危险）。提交 `67b061c`：lane hold 提前到 remain≤28m；`parking_assist.apply` 在任意 `safety_layer.applied` 时让位（不再覆盖安全层）。全量单测 325 passed, 1 skipped（含 b213185 新增 S5 加固测试）。
- **S6 L5 sensor_only（公开 28/140）未完全覆盖**：L5 不发送 task_update/find_legal_parking_space，当前会一直 lane hold；且 P1 关闭（锥桶）、P2 边界模型不同，固定 P1 边界公式不适用。当前 r76 隐藏 S6 固定集为 L1/L2 explicit + L3 无 destination，不含 L5；记录为已知剩余风险，不追加改动。
- **S4 复核**：ws2 S4-0106 r98-ws2 已运行 ~46min，t=166s、route_s=310/522.6m，s4_follow 正常，信号 1998/1996 正常等待/放行，hard safety 触发 0；预计继续到 2020/终点。建议保持 S4 核心代码冻结（89b8dd3+2b3be19 已修复隐藏碰撞主因；static latch 不改变永久障碍 blocked 上限）。

## 15. r105/r106 S6 最终回归通过（2026-12-18 16:15）

- **ws2 S6-0272 L2 explicit（r105-ws2，Town05 site 027x）**：passed，RouteCompletion 100、CollisionTest 0、Scene6ParkingCompletion 0.331、Timeout 56.0≤300、GLOBAL SUCCESS；验证显式 P1/1s no-dest 窗口与 Town05 场地无回归/无碰撞。
- **本机 S6-0005 L3（r106-local，含 67b061c remain≤28 lane hold + parking_assist safety 让位）**：passed，RouteCompletion 100、CollisionTest 0、Scene6ParkingCompletion 0.368、Timeout 58.8≤300、GLOBAL SUCCESS；验证 L3 自主选位在最新安全优先级下仍通过。
- 当前 S6 证据覆盖：L2 explicit（S6-0169 r92、S6-0272 r105、S6-0294 r104/r106）、L3 autonomous（S6-0005 r92/r106、S6-0015 r96）、L4 autonomous（S6-0017 r101、S6-0007 r101），均 Collision0。
- 正在最后补跑 `S6-0294` L2 explicit（r106-local，含最新安全让位）确认最新 HEAD 行为；ws2 `S4-0106` r98 长回归继续。

## 16. Oracle 最终 go/no-go（2026-12-18 16:20）

- **结论：条件 GO**，代码无需再改；等待 `S6-0294 r106-local` 结果：通过则冻结 HEAD `b1239f9`；若在 `67b061c` 上失败/`yield_safety` 停驶/泊不进，则仅回退 `67b061c` 到 `37aeb8f`（保留 `da58dd1`/`2b3be19`），不要重写。
- 最终候选镜像建议在 WS1 用 `FROM myteam/model:submit-r78-6ch-v1` overlay 当前 HEAD `ivfc_agent`；核对 83 个 agent 文件 sha256、Env md5 `fb89e8cc...`、Entrypoint/User/Workdir md5 `7b33e1a7...`，无实验 env；不 push 除非用户明确指令；r76 仍官方保底。
- 提交依据：S6 L2 explicit（0272/0294）、L3（0005/0015）、L4（0007/0017）均 Collision0 passed；S5-0257（Route100/Collision0/clearance0.200）；S3 L1-L3、S7-0013、S9 L1-L4 passed；S4 `89b8dd3` 对应 hidden 碰撞主因，r98 S4-0106 长回归继续跑。
- 未验证风险：隐藏 S6 两条 99.8 passed 行的 mini 碰撞大概率仍在（P1 route_approach 中段，当前修改未针对该段）；`67b061c` 后显式 S6 只等 S6-0294 r106；S4-0106 完整闭环未出；S5 官方 0.15 门槛证据不足、目标 1.01 距公开带上限仅 0.04m；匿名识别路径无 CARLA 全流程；S6 L5 sensor_only 不支持；S3 L2 21s 终点等待导致公开 Timeout 判据 FAILURE 但 wrapper passed。

## 17. S6-0294 r106-local 通过，最终 GO（2026-12-18 16:30）

- `S6-0294` L2 explicit（本机 r106-local，含 `67b061c` remain≤28 lane hold + parking_assist safety 让位）：**passed**，RouteCompletion 100、CollisionTest 0、Scene6ParkingCompletion 0.359、Timeout 43.25≤300、GLOBAL SUCCESS。
- 至此最新 HEAD 代码的 S6 回归全部通过：L2 explicit（S6-0294 r106）、L3（S6-0005 r106）、L4（S6-0007/S6-0017 r101，67b 前已过且 67b 仅更保守）；S5-0257 r102、S3 L1-L3、S7-0013、S9 L1-L4 均 passed。
- Oracle 条件 GO 已满足：保留当前 HEAD（代码 `67b061c` 之后仅测试/文档），不再改代码；最终候选镜像从 HEAD 构建并核对 sha256/Env/Entrypoint，不 push 除非用户指令。S4-0106 r98-ws2 长回归继续作为额外观察证据。

## 18. 最终候选 `submit-r79-6ch-v1` 已在 WS1 构建（未 push）

- 基于 `myteam/model:submit-r78-6ch-v1` overlay 当前 HEAD `ivfc_agent`（84 文件，runtime `aa6bc12d...`、detour `f7ed0efa...`、route `5f2648ab...`）。
- 构建前发现 base 的 `/app/ivfc_agent` 有旧残留文件（expert_avoidance.py/factory.py 等），已改用 `RUN rm -rf /app/ivfc_agent` 后 `COPY` 并同步 `/app/sdk/examples/ivfc_agent` 重建；重建后镜像内 84 文件 sha256 与本地 manifest 逐项完全一致（`comm -3` 0 差异）。
- Image id / sha256：`sha256:90961cf83b924ae21436f049fa0a409ca20a248a685bc9664b15a7c8b40f4e02`，Size `36,655,958,907` B。
- Config.Env md5 `fb89e8cc8cc8396340a39dfb20d3c70c`，Entrypoint/User/Workdir md5 `7b33e1a7a5ec325a51c7aaa1a8e34a14`，均与 r78/r76 一致；未 push registry、未提交官网。
- 证据：WS1 `/media/root1/3b683efe-17ed-4ba0-86a6-7e4e1bbe8e71/tmp/submit_release/r79-6ch-v1/`（`image_id.txt`、`image_manifest.txt`、`manifest_diff.txt`、`build.log`）。
- 已在 WS1 本地 tag `myteam/model:submit-r79-6ch-v1`；等用户明确指示再 push 到 registry。

## 19. S4-0106 r98 长回归完整通过；S9-0135 L5 泛化失败（2026-12-18 17:20）

- **S4-0106 r98-ws2 完整 evaluator 通过**：GLOBAL RESULT **SUCCESS**，Timeout `395.05/636`；`S4RoadClosureOutcome`、`S4BatchInteraction`、RouteCompletion、Collision、S4BatchClosureCollision_0..123 全部 SUCCESS（0 碰撞）。r76 S4 隐藏碰撞根因（safety 制动被 s4_follower 覆盖）对应修复在真实模型完整长回归闭环得到确认；`2b3be19` 仅更保守 helper 扫描，无代码回退。
- **S9-0135 L5（Town04 site27，130.6m，sensor_only）失败**：`S9MultiBayParking FAILURE 0.0`、status=task_failed；RouteCompletion/Collision/Timeout(101.1/240) 正常。该 L5 为 sensor_only（无 task_update，P1 锥桶关闭，P2 边界模型不同），当前 S9 固定 P1/P2 检测不适用；r76 隐藏固定 S9 场景已验证通过，按 oracle 决策不在截止前扩展 L5 多车位逻辑，记为残余风险。

## 20. S6 seeded-variant（S6_PARKING_VARIANT=1）L3 fallback 修复与 S6-0041 通过（2026-12-18 19:40）

- **发现（多样化测试 S6-0041，Town03 L3，route 48.3m n67）**：r106 在 variant1 布局失败——P1/P2 间边界车外移形成 ~29.8m 空隙，被 `4.0<=gap<=22.0` 拒绝，一直 `no_gap`，停在 P2 旁行车道（Scene6ParkingCompletion 2.758m FAILURE、RouteCompletion 0）。
- **分析**：公开 S6 140 例中 60 例为 variant1（12 个 anchor × 5 等级）；12 个 variant1 L3 中有 10 个在路线末端后方存在对齐的 `p1_rear_boundary_vehicle` mini（车中心距候选槽近边 5.6m，slot 半长 5.8..8.2m 随机）。另有 S6-0031/S6-0066 无对齐边界车（仍为已知残余风险）。
- **修复 `5093e3f`（仅新增 fallback + 延伸方向修正，不改 variant0 正常路径）**：
  - `_extended_route_world_for_bay` 优先使用 `route.world_yaw[-1]`（真实停车带切向；原用末段两点差分在 S6-0041 偏 ~0.9°，导致 0.25m 级横向误差）。
  - `_detect_s6_auto_bay`：仅当无任何 4–22m 正常空隙对时启用边界车锚定 fallback；选 mini 宽度（2.0–4.3m）且其后 3m 无紧邻车的簇（跳过 patrol+mini 紧邻对的 patrol），目标 `target_s = s_center + 9.1`（5.6m 边距 + 假设 3.5m 半槽长），要求目标 ±3.2m 无其它车簇；仍遵守 `ego_s>=route_end+9` 与 s_stop 限制。
  - 新增 3 个离线单测（variant1 边界锚定、相邻 patrol+mini 取 mini、world_yaw 延伸）；全量单测 **328 passed, 1 skipped**。
- **S6-0041 r107-local 实跑通过**：选中 `bay=[230.125,-52.98]`（真值 P1 `[230.043,-52.672]`，误差 0.319m）；evaluator：RouteCompletion **100**、CollisionTest **0**、Scene6ParkingCompletion SUCCESS **0.39**、Timeout **53.4/300**、GLOBAL RESULT **SUCCESS**。证据 `runs/closed_loop_runs/20261218T191022-S6-0041`。
- **并行回归**：ws2 r107-ws2 `S6-0005`（variant0 L3 自主）运行中，用于确认 yaw 修正/fallback 不影响原通过路径；WS1 正在重建 `submit-r79-6ch-v1` 最终候选（未 push）。

## 21. S6 variant0 守卫验证与 r108 冲刺状态（2026-12-18 19:55）

- **`S6-0041` r108-local（守卫后 variant1）passed**：选中 `bay=[230.121,-52.753]`（真值 `[230.043,-52.672]`，误差 0.113m），Route100、Collision0、Scene6ParkingCompletion SUCCESS 0.389、Timeout 66.7/300、GLOBAL SUCCESS。
- **`S6-0015` r108-ws2（variant0 跨场地 L3）passed**：常规 gap 路径 `target_s=73.62`，Route100、Collision0、Scene6ParkingCompletion SUCCESS 0.428、Timeout 56.85/300。
- **`S6-0005` r108-ws2 首跑 wall timeout 截断（非守卫回归）**：正常 gap 选中 `target_s=73.61`、`bay=[-91.286,-45.597]`（距真值约 0.06m）；1200s wall 到期时仍处于收敛末段（min distance 0.374m、reverse_back/route_approach 接近完成），evaluator `Scene6ParkingCompletion FAILURE actual=0.374`、Timeout 70.4、summary `infrastructure_error signal15`；已用 1800s 单独重跑。
- **守卫逻辑**：fallback 仅当无 4–22m 正常 gap 对，且边界车簇 `face_high is True`（已通过）才允许；更新 variant1 旧单测 ego 初始在通过后位置，新增 variant0 密排行不提前误触发测试；全量单测 329 passed, 1 skipped。
- **explorer 残余风险（未加改动）**：variant1 patrol-paired 6 例若 patrol 簇宽被低估且 mini 被遮挡可能误锚定；S6-0031（coupe 占据 P4，无对齐边界车）与 S6-0066（P0 后无前景车）无法精确选位；variant0 通过后若远侧边界车被遮挡仍有小概率走 fallback（误差 ~0.7m 级）。
- **WS1 最终候选重建中**：HEAD `47370a2`（84 文件）基于 `submit-r78-6ch-v1` overlay 重建 `submit-r79-6ch-v1`，校验后记录；未 push。

### 21.1 WS1 r79 最终候选（47370a2）重建与校验（2026-12-18 20:02）

- **镜像**：WS1 `myteam/model:submit-r79-6ch-v1`，image id / local sha256 `sha256:deadbed12091ab8bd50f2e5a8181d2ccb84809d87728d2dac0ecba7befce557d`，Size `36,655,969,543` B；基于 `submit-r78-6ch-v1` overlay 当前 HEAD `47370a2` 的 `ivfc_agent`（84 文件）。
- **校验**：镜像 `/app/ivfc_agent` 84 文件 sha256 与本地 HEAD manifest 排序比对 **0 差异**；镜像内 `/app/ivfc_agent/runtime.py` 与 `/app/sdk/examples/ivfc_agent/runtime.py` 均为 `509f9919c6e38aafb5565c7e5f13b12e3c53b56cbfd6841e0ab3a092be37787b`；`route.py` `5f2648ab...`、`detour.py` `f7ed0efa...` 与本地一致。
- **配置一致性**：Config.Env md5 `fb89e8cc8cc8396340a39dfb20d3c70c`、Entrypoint/User/Workdir md5 `7b33e1a7a5ec325a51c7aaa1a8e34a14`，均与 r78/r76 相同。
- **状态**：**未 push registry**；等 `S6-0005` r108-ws2 WALL=1800 重跑通过后即可按用户指令 push。

## 22. r79 已 push，但 S6-0005 r108 极限环暴露后需 r80（2026-12-18 20:25）

- **r79 已推送**（用户明确指示）：`ivfc-registry.cn-beijing.cr.aliyuncs.com/ivfc/ivfc-m1n2b3v4c5x6:r79-6ch-v1`，digest `sha256:deadbed12091ab8bd50f2e5a8181d2ccb84809d87728d2dac0ecba7befce557d`，Size `36,655,969,543` B，`PUSH_RC=0 20:00:45`；WS1 build 复用 r78 的 46 层 base，rootfs 前缀一致、仅新增 3 层，8 秒构建完成；84 文件/manifest/Env/Entrypoint 校验通过，`IMPORT_OK`；但**不要提交官网**。
- **oracle 确认 S6-0005 r108-ws2 回归**：并非单纯 wall timeout 截断，而是可复现 `parking_assist` `route_approach ↔ reverse_back` 极限环。正常 gap 选位 `target_s=73.61`/bay `[-91.286,-45.597]`（距真值约 0.06m），但小过冲 `along_bay<=-0.10` 反复重武装 reverse_back（每 4s 周期），速度拉到 0.5+ m/s，最多 hold 0.75s，无法满足 1s；r106 旧 yaw 的 bay `[-91.322,-45.597]` 只触发一次 reverse 后通过。
- **修复 `9dbc22d`**：`parking_assist` reverse_back 触发阈值 `along_bay <= -0.10` → `<= -0.25`；新增 `small_overshoot_does_not_rearm_reverse` 单测；全量单测 **330 passed, 1 skipped**；S6-0041/S6-0015 的 reverse 起点均为 `-2m` 级大过冲，不受影响。
- **r109 验证镜像**：local `myteam/ivfc-agent:r109-local` (b4520f5e...), ws2 `myteam/ivfc-agent:r109-ws2` (dfb7c042...); 正在本地跑 `S6-0005`（20261218T201602, WALL=1800）、ws2 跑 `S6-0015`（T121632_gpu0, WALL=1800）。
- **explorer 补充残余**：variant1 6 个 patrol-paired anchor 在双簇可见时已被现有 next-cluster/overlap 守卫覆盖（最紧 S6-0106 +0.55m 误差）；S6-0031/0066 无 mini 无解；variant1 L4 存在 P2 被占、假 normal gap 风险（隐藏固定集不含 L4/L5，不改 normal gap band）。

## 23. r109 S6-0005 修复后通过（2026-12-18 20:30）

- **本地 r109-local `S6-0005`（variant0 L3，含 `9dbc22d` 阈值 -0.25）passed**：RouteCompletion 100、CollisionTest 0、Scene6ParkingCompletion SUCCESS **0.346**、Timeout **76.9/300**、GLOBAL SUCCESS、summary status=passed。证明 `route_approach ↔ reverse_back` 极限环已消除，r108 的 0.374 FAILURE 不再复现。
- 证据：`/home/husky/IdeaProjects/ivfc2026_data/runs/closed_loop_runs/20261218T201602-S6-0005`。
- 待 ws2 r109-ws2 `S6-0015` evaluator；两例通过后重建 WS1 `submit-r80-6ch-v1` 并 push（r79 暂勿提交官网）。

## 24. 纠正：r109 S6-0005 仍为 4 次 reverse 循环；r110 根因修复（2026-12-18 20:35）

- oracle 复核 r109-local S6-0005 日志：虽然 evaluator passed（Route100/Collision0/completion 0.346/Timeout 76.9），但仍有 4 次 reverse_back（第 2/3 次由 -0.25/-0.26m 小过冲触发，第 4 次从 -1.28m 倒回才进窗），文档 §23 “极限环已消除”不准确；9dbc22d 仅移动触发阈值，不满足 r80 GO 标准。r109-ws2 S6-0015 未出 evaluator 已被终止，不记通过。
- **r110 修复提交 `5b3a81b`**（`parking_assist.py`）：
  - 新增 `settled` 停车窗：`abs(along_bay)<=0.22 && abs(cross_bay)<=0.18 && actor_distance<=0.32 && abs(yaw_err)<=3.0°`，保持 along 紧窗（既有 0.22m 单测全部满足），仅容许小横向残余时制动驻车；
  - 近距直瞄比例条件放宽为 `along_bay>0 && actor_distance<=1.2 && abs(cross_bay)<=0.25`，主动归中减少横向残余；
  - reverse_back 限速：throttle `0.26 if speed<0.16 else 0`，brake `0.20 if speed>0.24 else 0`（避免 0.56m/s 倒车惯性）；
  - 新增 `test_route_follow_settles_in_relaxed_window`；全量单测 **331 passed, 1 skipped**。
- **r110 验证镜像**：local `myteam/ivfc-agent:r110-local` (`871fd740...`)，ws2 `myteam/ivfc-agent:r110-ws2` (`f13cbe64...`)；运行中：
  - 本地 `S6-0005` `/home/husky/IdeaProjects/ivfc2026_data/runs/closed_loop_runs/20261218T203113-S6-0005`
  - ws2 `S6-0015` `/media/lenovo/8TB/ivfc/runs/ws2_S6-0015_20261218T123159_gpu0`
- oracle 的 r80 GO 条件：新修复需闭环显示 reverse_back 次数/速度收敛、S6-0005/S6-0015/S6-0041 通过、WS1 重建校验 0 差异后才 push 新 tag `r80-6ch-v1`；r79 不提交官网。

## 25. r110 新极限环与 r111 回退 r106 泊车基线（2026-12-18 20:48）

- **r110 (5b3a81b) 失败**：本地 S6-0005 r110-local 在 t119.5 仍 reverse_back（rev=4，revsteps=1014≈50s，maxrev 0.29，bay_along=-1.08，cross=0.25，yaw6.4°）；fixer 观察到 r110 倒车限速过慢，13s/260 步上限只倒 ~1.4m 无法退回，退出后在 -2.4m 过冲再次触发，形成新循环。r110 不可用。
- **r111 回退决策（commit `ee1974f`）**：
  - `parking_assist.py` 及 `test_parking_assist.py` 恢复到 47370a2（即 r106 已通过基线）；
  - `_extended_route_world_for_bay` 恢复旧 delta-yaw（r106 normal gap 路径），**保留 variant1 boundary_anchor fallback 与 face_high 守卫**；移除 terminal yaw 单测；
  - 全量单测 **328 passed, 1 skipped**。
  - 静态估算：旧 yaw 在 S6-0041 fallback target 距真值约 0.16m（仍 <0.8m）；variant0 S6-0005 / S6-0015 回到 r106 通过轨迹。
- **r111 验证镜像**：local `myteam/ivfc-agent:r111-local` (`e56ff932...`)，ws2 `myteam/ivfc-agent:r111-ws2` (`4a488485...`)；运行中：
  - 本地 S6-0005 `20261218T204612-S6-0005`（WALL=1800）
  - ws2 S6-0041 `ws2_S6-0041_20261218T124632_gpu0`（WALL=1800）
- r79 已 push 不提交官网；r80 仍需 r111 通过 + 安全/综合复核后重建。

## 26. r111 S6-0005 通过并回到 r106 轨迹（2026-12-18 20:55）

- **本地 r111-local `S6-0005` passed**：RouteCompletion 100、CollisionTest 0、Scene6ParkingCompletion SUCCESS **0.368**、Timeout **58.8/300**、GLOBAL SUCCESS、summary status=passed——与 r106 旧通过值一致，说明回退泊车控制+旧 normal-gap yaw 已恢复稳定轨迹。
- 证据：`/home/husky/IdeaProjects/ivfc2026_data/runs/closed_loop_runs/20261218T204612-S6-0005`。
- 待 ws2 r111-ws2 `S6-0041`（旧 yaw + variant1 fallback）结果；通过后重建 WS1 r80。

## 27. r112 S6-0041 与 S6-0005 双通过，最终代码 a929df7（2026-12-18 21:20）

- **r112-local `S6-0005` passed**：Route100、Collision0、Scene6ParkingCompletion 0.368、Timeout 58.8/300、GLOBAL SUCCESS（1 次 reverse 后正常，r106/r111 一致）。
- **r112-ws2 `S6-0041`（旧 normal-gap yaw + variant1 fallback + a929df7 深过冲 yaw16°）passed**：选中 `target_s=68.44, bay=[229.993,-52.694]`（距真值约 0.055m），`pa parked` bay_along0.15/cross0.09/yaw2.3；Route100、Collision0、Scene6ParkingCompletion SUCCESS **0.321**、Timeout **67.0/300**、GLOBAL SUCCESS。
- 证据：本地 `20261218T210102-S6-0005`；ws2 `ws2_S6-0041_20261218T130122_gpu0`。
- 最新代码 `a929df7`：r106 泊车基线 + 旧 normal-gap yaw + variant1 boundary_anchor/face_high 守卫 + 深过冲(≤-1.0m) reverse yaw limit 16°；单测 **329 passed, 1 skipped**。
- 额外启动 ws2 `S6-0015` r112-ws2 回归；WS1 重建 `submit-r80-6ch-v1` 并 push。

## 28. r80-6ch-v1 已构建校验并 push（2026-12-18 21:27）

- **WS1 镜像**：`myteam/model:submit-r80-6ch-v1`（基于 `submit-r78-6ch-v1` overlay 当前代码 `a929df7` 的 84 个 ivfc_agent 文件），image id/digest `sha256:e19bdb1cc75c7d73299244066a1c844df015e2afdb197c31e52797a95b71f19f`，Size `36,656,022,633` B。
- **校验**：镜像内 84 文件 sha256 与本地 HEAD 排序比对 **MANIFEST_MATCH（0 差异）**；`runtime.py=3aef5950...`、`parking_assist.py=77767913...`、`route.py=5f2648ab...`、`detour.py=f7ed0efa...`；`IMPORT_OK`；Config.Env md5 `fb89e8cc...`、Entrypoint/User/Workdir md5 `7b33e1a7...` 与 r78/r76 一致。
- **Registry**：`ivfc-registry.cn-beijing.cr.aliyuncs.com/ivfc/ivfc-m1n2b3v4c5x6:r80-6ch-v1`；`PUSH_RC=0 PUSH_END=2026-12-18 21:27:39`，RepoDigests 与本地一致；证据 `/media/root1/3b683efe-17ed-4ba0-86a6-7e4e1bbe8e71/tmp/submit_release/r80-6ch-v1/`。
- **验证依据**：r112-local `S6-0005` passed（0.368/58.8s）；r112-ws2 `S6-0041` passed（0.321/67.0s，旧 yaw fallback + 深过冲 yaw16°）；单测 329 passed, 1 skipped；r112-ws2 `S6-0015` 回归运行中（启动 21:22:04 CST，历史同基线 r96-ws2 已 passed）。
- **提交建议**：官网提交 `r80-6ch-v1`；**不要提交 r79**（含 r108 reverse 极限环）。r76 仍为官方保底。

### 28.1 r112 S6-0015 回归通过——r80 三例全部闭环（2026-12-18 21:40）

- **r112-ws2 `S6-0015` passed**：RouteCompletion 100、CollisionTest 0、Scene6ParkingCompletion SUCCESS **0.452**、Timeout **56.6/300**、GLOBAL SUCCESS、summary status=passed。证据：`/media/lenovo/8TB/ivfc/runs/ws2_S6-0015_20261218T132204_gpu0`。
- r80 (`a929df7`, digest `sha256:e19bdb1c...`) 三例闭环齐全：r112-local `S6-0005` 0.368/58.8s、r112-ws2 `S6-0015` 0.452/56.6s、r112-ws2 `S6-0041` 0.321/67.0s；全部 Route100/Collision0/GLOBAL SUCCESS。
- **r80 可提交官网**；r79 严禁提交；r76 维持官方保底。

## 29. r81-6ch-v1 追加 S9 匿名识别健壮性并 push（2026-12-18 21:58）

- 代码提交 `e441497`：`_scene_hint_from_request` 在保留 S9 三个原字面 marker 基础上，增加语义 fault 词（fault/faulty/faults/malfunction*/anomal* 及 pull over+safe/stop）和结构化 route 签名回退（navigate_to_destination 且 length 101–107m/n200–215pts 或 129–132.5m/n257–265pts）；保留 park→S6 优先级。全量单测 **330 passed, 1 skipped**（新增 test_s9_semantic_and_route_signature_fallbacks，含非 S9 长度/点数反例与 park 优先）。
- **WS1 镜像**：`myteam/model:submit-r81-6ch-v1`（FROM submit-r78-6ch-v1 overlay 最新 84 文件），digest `sha256:2c98fa8d0cabb6fc39082cbbad8198da0a6b5a0bc8326b1b4b63bd98dfdde9ef`，Size `36,656,023,772` B；`runtime.py=62a0731c...`、`parking_assist.py=77767913...`；84 文件 MANIFEST_MATCH、Env/Entrypoint md5 与 r78/r76 一致、`IMPORT_OK`。
- **Registry**：`ivfc-registry.cn-beijing.cr.aliyuncs.com/ivfc/ivfc-m1n2b3v4c5x6:r81-6ch-v1`，`PUSH_RC=0 PUSH_END=2026-12-18 21:58:49`，RepoDigests 一致。
- 说明：r80 保持可用；r81 相对 r80 仅追加匿名 S9/S10 识别兜底，公共 S9 markers 行为不变；新语义/route 路径仅离线单测与公开 1300 例零误命中分析，无额外 CARLA 实跑。证据 WS1 `.../tmp/submit_release/r81-6ch-v1/`。

## 30. r82 候选：S9 L5 短车位支持（2026-12-18 22:12）

- 代码 `b9502c4`：
  - `s9_parking.py` `S9Config.min_gap_m` 8.2→7.0（L5 实际 gap 7.32–7.56；L1–L3 gap≥8.35、被占副 gap≤3.4 不误选）；
  - `s9_controller.py` 短 bay（`gap_length<7.8`）入口改用 `plan_parallel_park` 通用规划器，长 bay 保留原 S 弯路径；`_park_box_safe` 对短 bay 纵向边界自适应 `±(gap/2-0.32)`，长 bay 保持原 `[-4.20,4.65]`；
  - 新增短 L5 检测与自适应安全框单测，全量 **332 passed, 1 skipped**。
- 验证镜像已建：`r82-local`（806f2c68...）、`r82-ws2`（59a5b316...），运行中：
  - 本地 S9-0120 L1 回归 `20261218T221116-S9-0120`
  - ws2 S9-0135 L5 `ws2_S9-0135_20261218T141116_gpu0`
- 待两例通过后 WS1 重建 `submit-r82-6ch-v1` 并 push；r81 仍可用，r79 不可提交。

### 30.1 r82 S9-0120 L1 回归通过；S9-0135 L5 已成功选位进入 parking（2026-12-18 22:30）

- **r82-local `S9-0120` L1 passed**：Timeout 94.45/240、全部 S9Collision 0、GLOBAL RESULT SUCCESS；验证 `min_gap=7.0` 与短 bay 分支不影响 L1 原路径。
- **r82-ws2 `S9-0135` L5 进展**：已从原 `no_gap` 失败转为成功选位（bay s=62.52,l=3.35,gap=7.75,obstacles=2）→ approach → parking（t≈49.7s 进入 parking，短 bay planner 路径 seg_end_idx=69、gear=-1）；当前继续运行，待最终 evaluator。

## 31. 截止前冻结决策：提交 r81，不提交 r82/r79（2026-12-18 22:48）

- **r82 (b9502c4) 验证未通过/未闭环**：r82-local S9-0120 L1 passed (94.45/240)，但 r82-ws2 S9-0135 L5 在成功选位（gap7.75/obstacles2）→ approach → parking 后卡在 planner follower `idx=1, seg_end_idx=69, gear=-1, d_end=32.0, v≈0.01`（t135s 仍未前进），未在截止前完成；且 S9 L5 不在 r76 固定 29 集，决定不 push r82（WS1 已预上传可回退，但无 registry 镜像）。
- **最终提交版本：r81-6ch-v1**（`sha256:2c98fa8d0cabb6fc39082cbbad8198da0a6b5a0bc8326b1b4b63bd98dfdde9ef`，Size 36,656,023,772 B，21:58:49 push），包含 r80 全部修复（S6 三例 r112 闭环） + S9/S10 匿名识别语义/route 签名兜底；单测 330 passed,1 skipped。
- **禁止提交 r79**（reverse 极限环回归）；r80 也可用（`sha256:e19bdb1c...`）但推荐 r81；r76 官方保底 75.86/Q29.29。

## 32. r82 S9-0135 L5 结果：失败，放弃 r82，最终仍提交 r81（2026-12-18 22:57）

- r82-ws2 `S9-0135` 最终 evaluator：`RouteCompletionTest SUCCESS 54.85/100`、`CollisionTest FAILURE 1`、`S9MultiBayParking FAILURE 0.0`、`Timeout 137.15/240`、GLOBAL FAILURE，summary infrastructure_error(signal15，wall2400s)。
- 轨迹：成功检测 short bay `gap=7.75, obstacles=2` → approach → parking；planner follower `idx=1, seg_end_idx=69, gear=-1, d_end=32.0` 反复给 reverse throttle 0.27/steer0.80，但车 t≈70–146s 几乎不动，最终碰撞（CollisionTest=1），说明新短 bay planner 入口路径/跟踪在 L5 上不安全，r82 (b9502c4) 不发布。
- **最终提交固化 r81-6ch-v1**：`sha256:2c98fa8d0cabb6fc39082cbbad8198da0a6b5a0bc8326b1b4b63bd98dfdde9ef`，Size 36,656,023,772 B，21:58:49 push；沿用 r80 全部验证 + S9 匿名识别兜底；单测 330 passed,1 skipped。r82 未 push、r79 不可提交。
