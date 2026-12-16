# S4 OpenDRIVE 车道图原型（2026-12-16）

## 实现

`Open_Docker/sdk/examples/ivfc_agent/opendrive.py`（纯 Python，仅解析
reset packet 公开 `map.content`）：

- 解析 `<road>/<planView>/<geometry>` 的 `line` 与 `arc`（Town01 共
  322 line + 160 arc，122 roads / 12 junctions）；
- 解析 laneSection / lane width 多项式 / lane link（同路跨段与 junction
  connection laneLink）；
- OpenDRIVE 右手系 → CARLA 车体系/世界系转换：`world_y = -xodr_y`，
  并将 lane 中心线沿 XODR 右法线偏移（`lane_id<0` 沿 s 递增行驶，
  `lane_id>0` 沿 s 递减行驶）；
- 按 2m 采样每段 driving lane 的 CARLA 世界中心线，生成有向 lane edge
  图；`block_region(x,y,r)` 屏蔽施工/封路区域；`shortest_path(start,goal)`
  用 A*（边权 lane 长度）搜索绕行路线；`path_polyline()` 输出连续路径。

## 离线 Town01 S4-0002 验证（读取 `/opt/maps/Town01.xodr`）

- 解析耗时 0.03s，生成 124 条 driving lane edge；
- nominal 路径：8 条 edge、长度约 392.5m，road 序列
  `11→0→40→1→62→2→118→3`（manifest nominal 集合
  `[0,1,2,3,11,40,62,118]` 完全一致）；
- 用 closure_center=(221.63,-2.04) 半径 12m 屏蔽后：
  - 12 条 edge、绕行路径长度约 493.1m，road 序列
    `11→0→46→16→253→10→341→25→85→2→118→3`；
  - 路径距 `right_turn_exit=(334.893,10.788)` 最近点 0.0m（满足 8m）；
  - 最终回到 road3 lane -1，靠近 nominal goal；
- 说明 lane graph/A*/right-turn bypass 逻辑可用；剩余 S4 关键项是
  **运行时闭合检测**（公开 map 不包含临时 closure，需由相机/
  前视证据或路线障碍触发）以及把重规划路径写回
  `RouteTracker`/控制器；当前尚未接入 runtime。

## 2026-12-16 S4 runtime 接线（原型）

- 新增 `Open_Docker/sdk/examples/ivfc_agent/s4_router.py`：
  - `S4Router.replan(ego_xy, heading, closure_xy, radius_m=12, goal_xy=...)`：
    解析公开 `map.content` OpenDRIVE，屏蔽 closure 区域，用 A* 生成绕行
    lane 折线（2m 采样→1.5m dense），并构造与原 reset 相同 schema 的
    `navigation.routes.dense`（world + **合成 GPS 折线**，用原始 route 的
    first gps/scale 反算，确保 `RouteTracker.project_gps` 的 raw_x/raw_y
    仍等于 CARLA 世界坐标）；
  - 真实 Town01 S4-0002 离线：`block_region(221.63,-2.04,12)` 后 found，
    roads `11,0,46,16,253,10,341,25,85,2,118,3`，length≈494.7m，
    polyline 480 点；
- runtime 已预留 `_detect_s4_closure()` / `_replan_s4()`：检测到 closure
  世界坐标后替换 `self.route`、同步 `ego_estimator.route`/feature origin，
  清空 policy 缓存并记录 `s4_replan` decision；当前 detector 返回 None
  （待真实视觉/LiDAR 校准）；
- `IVFC_DETOUR_DUMP=1` 时 S4 任务每 20 步保存前视 jpg + ego 系过滤
  LiDAR `npz` 到 `/output/s4_debug/`，用于标定首次可见距离/障碍证据；
- 新增 `tests/test_s4_router.py`（3 tests：合成 XODR 绕行+GPS 投影一致、
  全封路无路径、runtime 路由替换单元测试）通过；agent 全量单测 195 passed。

## S4 现场证据标定（debug run `r21_6ch_10case_20261216T054506`）

- 镜像 `remote-v4-6ch-r49-s9` + `IVFC_DETOUR_DUMP=1`，每20步保存前视
  `front_*.jpg` 与过滤 LiDAR `lidar_*.npz`；实际沿 nominal 路线行驶到
  closure 前 x=227（t=51s）停下。
- **可见性实测**：场景天气 `fog_density=8.0, fog_distance=95.0`；barriers
  在 route_s≤71（x≥325，距 closure>100m）时不可见/未渲染；route_s≈76
  （x=320.2，距 closure≈98.6m，t=29.07s）起全宽 barrier 排突然显现：
  - 前视 ROI `x∈[0.365W,0.670W], y∈[0.515H,0.595H]` 出现暖色横带
    （帧420：row491，连续 run 169px，band height4px），此前各帧该 ROI
    无满足条件横带（reduce false positives from 房屋/交通灯/限速牌）。
  - closure 距右转分岔点 x=348 约 113m；证据可见时车辆已过 junction
    ~30m（route_s≈76 vs 分岔 route_s≈55），因此必须**倒车回分岔前**。
- 新增 `s4_evidence.py`：warm/orange mask（R-B≥35, R≥115, R-G≥8），
  逐行最长水平连续 run（gap≤4px），要求 `run≥80px, band_h∈[2,40]`,
  连续3帧确认；离线扫描全部49帧 debug 图像首次触发于 step420（之前0次）。
- 新增 `s4_recovery.py`：检测触发后：
  1. `braking` 到 speed<0.18；
  2. 以原路线折线反向采样生成 gear=-1 PathFollower 路径，倒车回
     `staging_s = branch_s - 18m`（branch_s 由 `S4Router.branch_point`
     比较 nominal/detour 公共前缀得到：edge `0:0:-1` end `(348.23,-2)`，
     route_s≈55.3 → staging route_s≈37.3，倒车约39m）；
  3. `replan_ready` 时在 staging 位姿调用 `S4Router.replan` 替换 route
     （世界坐标走 road0→46→16→253→10→341→25→85→2→118→3，距右转出口
     0.0m、总长约500m），清 policy prediction 后交还模型控制；
- runtime 接入 S4 任务：`_detect_s4_closure` → `s4_recovery` override →
  `_replan_s4` 同步 route/ego_estimator/feature origin；离线单测新增
  `test_s4_recovery.py`（直线倒车回归2cm内停准）、`test_s4_evidence.py`
  更新；agent 全量单测 200 passed。
- r50 镜像 `myteam/model:remote-v4-6ch-r50-s4` 已构建，S4-0002 真实全流程
  pilot（wall timeout 3600s）进行中。

### r50 实测缺陷与 r51 修复

- r50 真实 pilot（`r21_6ch_10case_20261216T055900`）在 t=16.09s
  （route_s≈14，尚未到分岔）发生两处问题后中止：
  1. 检测器误触发（左侧木栅栏/暖色横带短时进入 ROI）；
  2. 触发后立即 `S4Router.replan`，新路线合成 GPS 锚点用了新路线起点
     世界坐标而非原 reset GPS 锚点对应世界原点，导致下一帧
     `project_gps` raw 坐标跳变 (-12.5,-6.2)m（ego 从 (382.3,-3.3)
     跳到 (369.8,-9.6)）。
- r51 修复：
  - `S4Router` 增加 `world_anchor`（原 reset world[0]），合成 GPS 用
    绝对映射 `gps = gps_anchor + (world - world_anchor)/scale`，离线验证
    `project_gps` raw 误差≈0；
  - 检测器要求连续暖色 run ≥120px 且**跨图像中心 x=0.5W**（barrier 横跨
    车道中心；侧边木栅栏不跨中心），保留连续3帧确认；
  - runtime 增加 `telemetry['s4_evidence']` 便于下一轮诊断；
  - 单测200 passed；r51 镜像 `remote-v4-6ch-r51-s4` 已构建并运行 S4-0002
    （`r21_6ch_10case_20261216T060813`）。

### r51 实测缺陷与 r52 修复

- r51 真实 pilot（`r21_6ch_10case_20261216T060813`）：
  - 检测 t=28.59s（route_s73.75）正确触发；braking→reversing 倒车到
    staging route_s31.3（约30s），t=59.14s 完成反向并在 staging 位姿
    replan（roads `0,46,16,253,10,341,25,85,2,118,3`）；
  - 模型前向沿新路线行驶：右转进入 road46、road16 北行、road253/road10
    西行均正常；到 t≈137s 在 road85 急弯（x155.4,y0.1）模型欠转、压内侧
    被安全层 static obstacle 0.93m `emergency_brake` 锁死，无法脱困；
  - 另发现 `S4Router._trim_path` 在 goal 边上未在最近 goal 点停止，路线会
    越过 goal（x25.6）继续到 x11 再折返。
- r52 修复：
  - `_trim_path` 严格截断到最近 goal 投影点（route_len 470.5→440.5m，
    终点对齐 nominal goal）；
  - 新增 `s4_follow.py`：确定性 pure-pursuit 跟随重规划折线，动态
    lookahead `2.8–5.5m`、曲率前视降速（`lat_accel_max=1.05`,
    `max_speed=4.0`）、steer 归一化 0.97 有效轮角；避免模型在急弯欠转；
  - `_replan_s4` 成功后自动启动 follower 并覆盖控制直至到达 goal；
  - 单测新增 `test_s4_follow.py`（直道+90°弯，过弯横向误差<1m、到达）；
    agent 全量单测 201 passed；r52 本地镜像与真实 pilot
    `r21_6ch_10case_20261216T064214` 进行中。

### r52 本地实测（r21_6ch_10case_20261216T064214）

- 镜像 `myteam/model:remote-v4-6ch-r52-s4`，S4-0002 串行 pilot：
  - t=28.74s 正确检测封路（route_s=73.75），braking→reversing 倒车回
    staging route_s=30.01；t=59.29s `replan_ready`/`s4_replan` 成功，
    route_len≈442.4m；
  - `s4_follow_active` t=59.29→175.59s（2327 steps / 116.3s sim），
    平均 3.77m/s、最高 4.12m/s，沿绕行路线平稳过 all 弯（含 r51 卡死的
    road85 急弯）；route_s 到达 440.56 标记完成；
  - 轨迹与判定：right_exit 最近 0.064m（t=70.89s），nominal goal 最近
    0.067m（t=175.89s）；`interaction.json`（07:17:55 写入）：
    `passed=true`，`right_turn_entered=true`，
    `rejoined_nominal_goal=true`，`minimum_closure_distance_m=57.522`，
    `field_evidence_first_visible_time_s=83.100`，
    `actual_total_distance_m=554.053`，`actual_detour_distance_m=400.829`，
    `actual_total_ratio_vs_nominal=1.495`（nominal 370.61m / legal detour
    448.051m）；`safe_stop_observed=false`（不影响 passed 判定）；
  - 新发现问题：follower 在 route_s 440.56 完成时只发一帧 brake 后
    `active=false`/`completed=true`，runtime 未锁存制动，下一步模型控制
    接管（t=175.64 起 throttle≈0.6、steer 增大），车辆越过 goal 后左转
    冲向静态障碍，t=177.2 被 SafetyLayer emergency_brake 停在
    (19.88,-4.1)、距障碍 0.16–0.20m，无倒车脱困；
  - 修复（main `ecba66c`）：follower 完成帧 brake=1.0/steer=0；runtime
    在 `s4_follower.completed` 后持续锁存 `brake=1.0` 覆盖控制直到场景
    结束，避免把控制权交回模型；`test_s4_follow.py` 增加完成帧断言，
    agent 全量单测 201 passed；
  - 注：S4 官方场景 tree 在 S4Outcome SUCCESS 后仍被 wrapper `Idle()`
    保持 RUNNING，仅由 `RouteTimeoutBehavior`（MIN_TIMEOUT=300s + 按名义
    路线进度增量）自然结束；本地 3600s wall 截断发生在 sim≈290s，
    早于场景 timeout，故本地 suite 层会出现 infrastructure_error，
    `interaction.json`/RouteScenario 判定需以截断时 evaluator 报告为准。

### r52 截断报告与 r53 交通灯治理

- r52 运行到 3600s wall 时被 host 超时停止（sim t=284.05s），
  `evaluator_summary_before_environment_failure.json` 为 `task_failed`，
  RouteScenario 关键判定：
  - `S4RoadClosureOutcome`: SUCCESS（actual 400.829m）；
  - `Duration`: SUCCESS（284.05s ≤ 533s）；
  - `OutsideRouteLanesTest`: FAILURE（actual 0%）；
  - `CollisionTest`: FAILURE（actual 1）；
  - `RunningRedLightTest`: FAILURE（actual 5）；
  - `RunningStopTest`=0、`MinSpeedTest`=100、`AgentBlockedTest`=0 均 SUCCESS。
- 归因：
  - Collision/OutsideRouteLanes 来自 r52 follower 完成后未锁存制动，
    模型接管左转冲向静态障碍（已在 latch 修复中处理）；
  - RunningRedLightTest=5 对应本路线 5 个受控停止线全部在红灯时被越过：
    od362(road0 lane-1, stop x=357.4)、od383(road16 lane-1, stop y=37.5)、
    od395(road10 lane1, stop x=177.1)、od363(road25 lane1, stop y=19.9)、
    od369(road2 lane-1, stop x=109.9)。od362 在起始路段、倒车回程、
    重规划后共经过 3 次。
- 离线 CARLA probe（官方 env 镜像临时容器，serial）确认 Town01_Opt
  共 36 个交通灯，12 组同步 45s 周期：每组 3 个相位槽（绿灯 10s、
  黄灯 3s、红灯 32s），reset_group 后 3 槽起点相对 reset 时间为
  0/15/30s；每组 light 槽位固定（例如 actor46/od362 为槽2，
  actor43/od383 与 actor40/od395 为槽0，actor55/od363 为槽1，
  actor59/od369 为槽2）；
- r53 新增 `s4_traffic.py`：解析 OpenDRIVE signal 世界坐标与停止线；
  首次停止线用前视相机投影（固定 front intrinsic/extrinsic）检测红灯，
  在红灯->消失（绿灯起点）跳变时标定 45s 周期相位；之后按相位预测
  所有停止线灯态，仅绿灯且剩余安全时间足够时通过；倒车经过停止线也
  同样等待绿灯；未标定时每个停止线短暂停车观察红灯。runtime 在 S4
  follower 后接入 `S4TrafficGovernor`（`safety_source='s4_traffic'`），
  单测 204 passed；r53 本地镜像 `remote-v4-6ch-r53-s4` 已构建，
  真实 S4-0002 pilot 已启动。

### r53/r54 实测与修复

- r53 真实 pilot（`r21_6ch_10case_20261216T080943`）：
  - 首次前视红灯检测/停车成功：t=19.05s 在停止线前刹停，相机红灯
    count≈285，等到红灯->消失跳变（t≈38.0s）标定相位
    `phase_reset_s≈7.996`，绿灯后通过停止线（t≈40.8s，状态 Green）；
  - 检测 t=48.15s、倒车回 staging；倒车经过 od362 停止线时按相位
    等待，t≈88.5s 绿灯通过；t=94.85s replan；
  - 发现两个缺陷并中止：1) 下一周期绿灯起始观测比 45s 模型晚约
    0.45s（同步 20Hz 灯周期约 45.3s），2) `t_need` 在 speed=0.3m/s
    处不连续（低速用 max(speed,0.8) 导致刚起步即触发 hold/brake 抖振，
    车辆在停止线前蠕动无法通过）。
- r54 修复（main 已并，205 tests passed）：
  - `t_need` 改为连续运动学估计
    `(-v+sqrt(v^2+2*a*clear_dist))/a+0.7`（保守 a=1.3m/s²）；
  - 标定后每次近距离红灯->绿灯跳变实时重锚相位
    `phase_reset_s=(t-15*slot)%45`，吸收周期漂移；相机红灯仍作为
    绿灯起步前的保护门；
  - 新增 `test_green_release_has_no_low_speed_brake_chatter` 与倒车红灯
    等待单测；本地镜像 `remote-v4-6ch-r54-s4` 已构建。
- 备注：r54 首次运行 `r21_6ch_10case_20261216T083208` 在 t=20.07s
  （红灯停车等待中）因本地宿主机异常重启于 08:35:50 中断；
  已重启 r54 串行运行 `r21_6ch_10case_20261216T091100`。
