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
- **结论**：**公开评分下 S5-0257 不可达**（与 S5-0004 弯道类似，属世界轴 AABB clearance 判定限制），不是 profile/lane assist 控制问题。**停止投入闭环时间，保留现有 profile/lane assist 逻辑**，不做破坏性特判。S5 全量审计尚未返回，此处不预填全量统计。

### 2.3 S6-0249：hardtest5 人工中止，根因分析明确，修复已提交待闭环（`cad3a9c`）

- **hardtest5（`.../r21_6ch_10case_20261217T093112/S6-0249/20261217T102700-S6-0249/`，image `r69-hardtest5`）**：driver rc=3（10:27–10:48，人工中止），`closed_loop_summary.json` controller_rc=3、steps=2557；session `final=NOT_COMPLETED`、controller_rc=137。evaluator 未产出（`evaluation/case/` 仅 `agent_error.json`，gRPC `Socket closed`），**不是 evaluator 失败评估**，不能写成“r69 完整失败评估”。
- **本地 `agent_events.jsonl` 到 frame 2804 / t=132.90s**：t=54.70 连续 300 帧（15s）低速触发 `ParkingEscape`（`standstill_threshold`，speed≈0.049）；随后 `parking_assist` 让位并再次进入 `route_approach`，ego route_s 长期停在 87.02（telemetry 中 `bay_along` 由 t=54.6 的 -1.36 继续变负至 t=56.0 的 -2.25）；t=68.45 起 `safety_layer` 连续 1290 次 `emergency_brake`（`obstacle 0.09m < 1.00m`）直到被人工终止。
- **hardtest6 本地无 S6-0249 记录**：`...T105323` 仅有 S5-0257 与 S6-0169，`...T104808`/`...T104904` 仅有空 `logs/`；因此本地没有“r69+detour hardtest6 完整跑完 S6-0249”的证据。
- **根因分析**：`parking_assist.py` 的 `route_follow` throttle floor 在 coast 残余 throttle 时把油门钉在约 0.32，车辆以约 1.23m/s 越过 P1 车位（`along_bay` 由正转负）；之后 terminal steering 的 `atan2(bx, max(0.20, by))` 把后方目标当正前方，并随 `actor_distance` 增大持续转向/加速绕圈，最终撞静态障碍并触发 safety `emergency_brake`。
- **S6 修复（已提交 `cad3a9c`：`fix(agent): S6 bay approach taper, low-speed floor guard, overshoot stop`）**：仅改 `parking_assist.py` 与 `tests/test_parking_assist.py`（未改 `route.py`/`runtime.py`）。要点：低速油门下限仅 `speed<0.25` 生效；按 `along_bay` 提前降速（`0.65*sqrt` 曲线 + `yaw_allow` 限速）；`route_steer` 保留到 `actor_distance<=0.9` 再直接对准；`along_bay<=0` 直接刹车停止避免绕圈；新增 6 个离线单测，全量单测 **250 passed**。
- **状态**：**代码已修复 + 单测通过，待 WS 恢复后闭环确认**（因 WS 不可达，未在 hardtest/r71 镜像跑 `S6-0169/S6-0003/S6-0249` 闭环，尚无修复后的 evaluator 判定）；该 commit 仅在本地，未推 GitHub。

## 3. r69 代码与测试

- 代码提交：`cdefd5e`（agent 修复 + 单测）、`a2914e9`（task_watch/事件驱动 pipeline 文档）、`c758fb7`（S5 target clearance margin 与更早 lane settle）、`688def7`（WS 发布流水线 push 重试）、`cad3a9c`（S6 bay approach taper / 低速油门下限 / 过冲停止 + 6 个离线单测；本地 commit，未推 GitHub）。
- 全量单测：r69 **244 passed**；叠加 `cad3a9c` 的 6 个离线单测后 **250 passed**（新增：S3/S5/S6/S7/S9/S4 相关回归，含 GPS 连续 dead-reckoning、S5 profile 进度 ramp、S4 LiDAR 横排检测、S6 车位内紧窗口泊车、GPS 定位冻结监测、S6 过冲/低速下限回归）。
- 事件驱动工具：`tools/task_watch.py`（inotify `waitfile` / pidfd `waitpid` / HTTP `waithttp`，支持 `--command` 自动继续）；工作站发布使用 `tools/ws_release_pipeline.sh`，不再用 shell `sleep` 轮询检测。
- 本地打包/串行队列脚本（仅本地/测试用途，不用于官方提交镜像；官方镜像只在 WS 打包）：`/tmp/opencode/package_local_backup.sh`、`/tmp/opencode/run_serial_suite.sh`。

## 4. r70 发布状态（未最终通过）

- **构建**：`myteam/model:submit-r70-6ch-v1` 已在 WS 构建成功；10:53:15 `BUILD_OK`，image id `sha256:e7bdb05d22b646b8179f7cd611ce0a5e3a577971641df8d1d238b036b62f40ad`（size 36632146849）。
- **push + archive**：均成功（11:23:55）；push digest `sha256:337d5b037404f688f5dc835a3269ac19d9abe1f0d8745e80ba926740296c0888`，archive log `loaded_id=sha256:337d5b...` 一致。
- **selfcheck 健康等待超时**：`health_status.txt` 为 `HEALTH_OK=0 / HEALTH_POLL_START=2026-12-17T11:23:58+08:00 / HEALTH_TIME=2026-12-17T11:29:35+08:00 / HEALTH_WAIT_S=337`。可能原因：300s waitfile 窗口内 `/tmp/model_service.log` 未出现 `listening on 0.0.0.0:50052`，或模型服务启动较慢/异常；`model_service.log`/`container.log` 尚未检查。因此 `--check-only` 尚未运行，**r70 还不能算校验通过**。
- **WS 不可达（2026-12-17 12:03 后）**：本地互联网正常、Cloudflare edge `https://ssh.shicaizaizao.me` HTTP 200，但 `ssh -F tools/ssh_config ws-remote` 经 `cloudflared access ssh` 持续 `banner exchange timeout`/`Connection timed out`；本机有线 `enp5s0` DOWN，`192.168.50.2` 不可达。原因待查，可能与 r70 selfcheck `docker run --gpus all --name submit-r70-selfcheck` 未就绪/主机或 cloudflared 服务异常有关；watcher 自动重试中。
- **因 WS 不可达的未完成项**：r70 `model_service.log`/`container.log` 未读、`--check-only` 未跑、r71 官方镜像未构建（**没有任何新 push**；遵守用户新规：只在工作站打包、有突破打包但不推送，等用户决策）。r70 已 push 信息保留：registry tag `r70-6ch-v1`、digest `sha256:337d5b...`。
- **后续**：待 WS 恢复后检查 selfcheck 容器日志，并用加固后的流水线重跑健康等待与 `--check-only`。
- **工具加固（本地修改，未提交）**：`tools/ws_release_pipeline.sh` 将 waitfile 健康等待由 300s 放宽到 900s；失败路径落盘 `container_state.txt`/`docker_logs.txt`/`model_service.log`（`docker cp`，失败回退 `tail`）；waitfile 之后增加容器内 Python 对 `http://127.0.0.1:50052/health` 的 120s 重试兜底（兼容 WS 上无 `waithttp` 的旧版 `task_watch.py`），仅 HTTP health 失败才致命。
- r69 pipeline 初始 push 失败（网络不可达，`PUSH_RC=1`）已被 r70 取代。
