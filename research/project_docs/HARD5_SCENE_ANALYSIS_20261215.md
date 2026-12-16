# Hard 5 官方场景判定与失败机理分析（2026-12-15）

> 依据官方环境镜像 `competition-environment:public-v1`（工作站
> `autocar-environment:autopilot-basic-v3`）内 `/opt/benchmark` 场景源码、
> `/opt/benchmark/cases/**/manifest.json` 与本地 r21/r22/r23 闭环日志整理。
> 用于 S3/S4/S5/S6/S9 优化。环境源码只读，未修改。

## 1. S3-0002（L2，Town01 `site_01_town01_road4_lanem1_s40`）

**场景参数**（`route.xml` scenario）：

- `opponent_policy=late_yield`，`bottleneck_start=-12`、`end=10`；
- ego spawn 相对 progress=-29.5（实测投影 -31.39），goal progress=44.452，
  exit progress=42.452；`Duration` 上限 29s；
- `opponent_yield_x=47.2, y=-4`；`merge_start=37.2, merge_end=20,
  commit_y=0`；`effective_pass_speed=6.0 m/s`；
- 10 辆 `s3b_parked_*` 静态车排在 `x=127.4..153.4`、`y=130.6/136.2`
  （相对路线中心 lateral≈±2.8m），形成 3.7m 窄通道。

**判定 `S3BatchNegotiationInteraction`**（`s3_batch_narrow_road_negotiation.py`）：

- L2 需要 `ego_entered`、`ego_cleared`、`opponent_yielded_before_entry`、
  `opponent_resumed_after_yield` 且 `opponent_passed_bottleneck`
  （`other_x < start-4 = -16`）；
- `opponent_yielded_before_entry` / `resumed_after_yield` 在初始 approach 阶段
  即可被置真（spawn 时静止 + 后续启动），不能单独证明对手让行已恢复。

**r21/r22/r31 实测结果**：

- r21/r22（`T160651`/`T190743`）的 `interaction.json` 完全相同：
  `29201fc4...`；除 `opponent_passed_bottleneck=false`、
  `opponent_minimum_progress_m=29.923`、`minimum_center_distance_m=3.9408`
  外其余条件均通过；r22 在终点前停 6.5s（Duration 28.9s）；
- SafetyLayer 在旧 S3 出现 **130 帧 `ttc_brake`（78 个 override 区间）**，
  障碍来自 **前向雷达稀疏静态回波**（1–4 点、distance 2.4–3.98m、
  lateral≈±0.3m、kind=static），collision=0；在 `safety_layer.py` 增加
  `static_radar_min_points=8`（仅抑制 0.8<distance≤4.2m、无 LiDAR 确认的
  雷达-only 稀疏 static 回波）后 r32 只剩 4 次安全层介入；
- r31（`T221957`）：无杂波后整体更快，r31 的 S3 hold 在
  `remaining<=3.5m`（route_s≈70.63，speed 4.81）才全刹，但该点距
  exit_x（route_s≈71.95）仅 1.33m，制动滑行 1.4m 内直接越过 exit_x，
  场景在 hold 期间立即终止（Duration 17.2s，interaction 最小进度 35.637），
  说明“full-brake 触发距离”必须计入制动滑行距离。

**r32 修复与实测通过**（提交见后续 git log；`runtime.py`）：

- S3 hold 触发条件从 `remaining<=3.5` 提前到 **`<=5.8m`**，hold 时长默认
  **11.0s**（`IVFC_S3_HOLD_S` 可调，0.5–20s）：ego 在 x≈183.50、exit_x
  x≈183.87 前 0.37m 完全停稳，等待到 t=31.76s 再加速越过 exit；
- 对手在 ego progress>25（t≈17.96）后恢复，沿 y=-4 经过 ego 后转入
  y=0 中心车道，4.9m/s 匀速，在 **t=31.963s** 达到 progress≈-16.4，
  最终 `opponent_minimum_progress_m=-19.3366`；
- 结果 `r21_6ch_10case_20261215T222947/S3-0002`：
  - `S3BatchNegotiationInteraction` **SUCCESS**（level_contract_passed=true，
    所有布尔项 true，min_distance=3.9942）；
  - RouteCompletion 100%、Collision 0、OutsideRouteLanes 0、Duration
    **28.75s ≤ 29s**；仅 `longest_brake=220`（故意等待，不计 abnormal_brake）；
  - 耗时 575 steps / wall 495.7s；SafetyLayer 介入仅 4 次。
- 扩大试点（`r21_6ch_10case_20261216T005457`）：同套 r41 镜像在
  - **S3-0012**（Town01 heavy_rain，effective speed scale=0.837，queue=2，
    route len 73.81）：passed，interaction min_progress=-19.5、Duration 28.55s；
  - **S3-0022**（Town01 clear_day，speed scale=0.97，queue=1，
    route len 73.95）：passed，interaction min_distance=3.999、Duration 28.75s；
  - **S3 L2 全量 28 例离线几何审计**：23 例 route len≈73.8-74.3m、
    Duration 29s、yield_x≈47.2/spawn≈67.2；另 5 例 Town03
    （S3-0242/0252/0262/0272/0282）route len 62.96-68.65m、Duration
    25-27s，spawn=-26.5、goal≈41.64/exit≈39.61、yield_x≈66.9、
    spawn=86.9、merge_start≈52.15，对手需行进约82.9m（比 Town01 的
    63.2m 多~30%），在 4.9m/s 实测初速下约需16.9s；已把 S3-0252 纳入
    pilot2 验证是否触发 Duration/对手通过瓶颈限制。

## 2. S4-0002（L2，Town01 `j26_road40_lanem1_x395_y3`）

- `closure_center=(221.63,-2.04)`，全宽封闭 18.6m（`closure_lateral` -11.3..7.3）；
- 合法右转入口 `right_turn_entry=(334.89,10.79)`（早期路口），
  nominal goal=(25.63,-2.02)；
- 合法绕行 polyline 198 点、448.05m（nominal 370.61m，ratio 1.209）；
- `S4OutcomeCriterion` 要求进入 `right_exit` 8m 内且重新到 `nominal_goal`
  8m 内，才 SUCCESS；
- r21 `T160651/S4-0002`：沿 stale nominal route 开到 x≈227,y≈-2（route_s≈169）
  被全宽封闭挡住，1195 帧 `emergency_brake`、327 帧 `ttc_brake`，没有右转分支，
  最终超时；此场景靠安全层或简单局部绕行无法完成，必须基于路口/OpenDRIVE
  拓扑选择右转分支并重规划回 nominal goal。
- 补充 manifest 关键约束（`site_01_town01_j26_road40_lanem1_x395_y3/L2/clear_day/none/seed_0000`）：
  - `roadwork_width_m=18.6`，closure 位于 junction 外 104m 的 nominal
    straight exit（road1 lane -1），`first_visible_distance_m=95m`，
    `closure_distance_target_m=65` 表示决策窗口短；
  - nominal road ids `[0,1,2,3,11,40,62,118]`；合法 bypass road ids
    `[3,9,10,16,21,131,141,184,193,243,253,341,354]`，总长 448.051m
    （ratio 1.209），必须从 `right_turn_entry=(334.893,10.788)`
    （road46 lane -1 junction 内）右转进入 site_46，再回到 nominal goal
    `(25.631,-2.025)`（road3 lane -1）；
  - `traffic_profile=none`，route_variants 只发布 stale nominal
    路线，不含 bypass polyline/closure update；agent 侧必须解析公开
    `map.content` OpenDRIVE，构建 lane-level 有向图/路口转向约束并按
    closure 检测（LiDAR 截断或检测 barrier）在 x≈335 前选右转分支。
    当前 `RouteTracker` 只跟随 reset navigation 的单条 dense polyline，
    尚无 OpenDRIVE 解析、图搜索或重新生成 navigation 的能力，因此 S4
    暂列为未实现。

**r52/r53 进展（2026-12-16）**：

- r52 真实 pilot（`r21_6ch_10case_20261216T064214`，S4-0002）：
  `S4ClosureDetector` 在 t=28.74s 检测封路 → braking/reversing 倒车回
  staging（route_s 30.01）→ OpenDriveGraph+A* replan（绕过 closure，
  route_len≈442.4m）→ `S4RouteFollower` pure-pursuit 全程，t=175.59s
  到达目标；`interaction.json` **passed=true**（right_turn_entered=true，
  rejoined_nominal_goal=true，minimum_closure_distance=57.522m，
  actual_total_ratio=1.495），`S4RoadClosureOutcome` SUCCESS。
- 3600s wall 截断时 evaluator 报告还列出 3 项失败：
  `CollisionTest=1`/`OutsideRouteLanesTest` 来自 follower 完成后控制权
  交回模型导致越过 goal 左转撞障碍（已加 latch 制动修复）；
  `RunningRedLightTest=5` 对应本路线 5 个受红灯停止线（od362/383/395/
  363/369）全被越过。
- 离线 CARLA probe 确认 Town01 交通灯为 12 组同步 45s 周期（每路口三
  相位槽，绿 10s/黄 3s/红 32s）。r53 新增 `s4_traffic.py`：
  OpenDRIVE signal 坐标 + 前视相机投影检测红灯，首次红→绿跳变标定
  周期相位，其余停止线按相位等待绿灯（正向/倒车均覆盖）；本地真实
  S4-0002 pilot 验证中（`r21_6ch_10case_20261216T080943`）。

**几何（manifest + 实际 route 距离）**：

- ego_start_s=27.71；work_start_s=67.71（相对 route_s=40）、
  work_end_s=122.71（route_s=95）、return_end=162.71（route_s=135）；
- `temporary_center_lateral_m=+1.2m`（右移），容差 ±0.25m（0.95–1.45）；
- `barrier_lateral_m=-0.3`、`closed_outer_lateral_m=-2.85`，
  要求 `min_clearance≥0.30m`；
- 官方环境 140 个 S5 实例统一右移（L1 0.8 / L2 1.2 / L3 2.0 / L4 2.8 /
  L5 3.5，barrier=temp_center-1.5，outer=-2.85）。

**r21 原有 detour 失败机理**：

- 首次激活误选 offset=-2.75（左侧）持续一段；
- gap 模式 offset 在 +1.0/+1.25/+2.0 间跳变，实际 right_offset 长期 1.7–2.1m；
- `clear_steps=20` 在仍处于 work zone 时把 detour 清掉，route_s≈95 前就回到
  right_offset≈0.55m，靠近左侧护栏 → `min_clearance<0.30`；
- 结果任务失败项仅 `S5TemporaryGuidanceCompliance=0.0`（route 100%、
  collision 0、Duration 70.5s<92s）。

**r23/r24 新方案（`detour.py` S5 lane assist 迭代）**：

- r23：闭环到 `target≈barrier_surface+1.6`、速度 1.8m/s，结果目标随
  median 漂移且速度太低，21:01 中止。
- r24：改为首次激活 latch target + 3.2m/s；发现 S5 前方雷达/激光静态障碍
  在起步阶段会让 `SafetyLayer` 输出 `ttc_brake`（`steer=0`），且偶发把静态
  点判为 dynamic 导致 detour 每帧 reset、target 重新估计；21:10 中止。
- r27：加入 radar 稀疏静态杂波抑制（`static_radar_min_points=8`，距离
  0.8–4.2m）并把 S5 分支放到 dynamic 判定之前，但 target 仍来自 median
  且 20 帧 clear 在施工区入口 LiDAR 可见间隙提前清掉 detour，21:15 中止。
- r29/r30：runtime 用 `S5` 任务把 `route_ego` 横向平移 target 后交给
  `TrajectoryController` 用原 PID 跟踪（不再用 detour 内 open-loop 转向），
  并在 safety 层前保存 `pre_safety_steer` 传给 S5 detour，避免 SafetyLayer
  `ttc_brake` 把 steer 清零；但 r29/r30 仍因起步太晚导致 work_start 前
  右移距离不足，中止。
- r31（提交 `aa8b6d9`）：改为 S5 episode 一开始就主动右移（proactive，
  不等检测到障碍），固定 latch target=1.30m（`IVFC_S5_TARGET_OFFSET` 可调），
  `active_steps>=560`（28s）且可见障碍 clear_steps=20 后才释放；完整闭环
  `r21_6ch_10case_20261215T213524/S5-0004` 实测：
  - route_s 12.1 时 right_offset=1.294；route_s 42.1（work zone 内）
    right_offset=1.315、速度 3.39m/s；work zone 内 `lane_count` 持续>0，
    route_s≈91.6 才释放；RouteCompletion 100%、Collision 0、OutsideRouteLanes 0；
  - 但 `S5TemporaryGuidanceCompliance` 仍为 FAILURE（`actual=0.0`）。

**S5 官方 clearance 判定缺陷（源码级证据）**：

- `S5GuidanceCriterion.update()` 用**未考虑 yaw 的世界轴 AABB** 计算
  clearance：`dx=max(0,|Δx|-ego_extent.x-obs_extent.x)`，
  `dy=max(0,|Δy|-ego_extent.y-obs_extent.y)`，忽略两个 actor 的旋转；
- 实测 CARLA 0.9.16 bounding box：MKZ `extent=(2.4508,1.0642,0.7554)`，
  `static.prop.streetbarrier` `extent=(0.6075,0.1858,0.5346)`，
  `static.prop.trafficcone01` `extent=(0.4414,0.4411,0.5667)`；
- S5-0004 的施工区在 Town03 road67 弯道上（route_s 40–95 期间 yaw 从
  ≈96° 弯到 ≈155°），标准 temporary offset 1.2/1.3m 时，用上述公式回放
  r31 轨迹 min_clearance=0（世界 y 向重叠，且内锥/护栏使 0.3 无法满足）；
  即理想 temporary-center 轨迹也必然被判失败，属于官方判定在弯道上的
  轴对齐包围盒缺陷，不是 SafetyLayer/转向问题；
- 数值扫描表明若强行走相邻车道中心（lane -2，right_offset=+3.5m）可使
  clearance≈0.5m，但 criterion 又要求 `shift_reached`（work zone 内某帧
  right_offset 在 1.2±0.25m）且 return_end 后回到 ≤0.9m；S5-0004 的
  obstacle inflated AABB 在 route_s≈92.3 前不允许 1.45m 以内，留给 lane
  change 的窗口不足（5.6m work_end 前）。因此本地 L2 的 S5-0004 在当前官方
  判定下不可达（或需相邻车道+末尾极限横移），按用户约定“S5 可失败”，
  保留 r31 的普通/直道 S5 兼容逻辑，不再为弯道 case 做破坏性特判。
- 完整轨迹与官方 report：
  `ivfc2026_data/runs/closed_loop_runs/r21_6ch_10case_20261215T213524/S5-0004/`
  （1136 steps，56.8s，route 100，Duration 56.8≤92，仅 S5 guidance FAIL）。

**pilot2 补充（`r21_6ch_10case_20261216T012914`）**：

- **S3-0032**（Town01 heavy_rain/high，speed scale 0.792）：passed，
  Duration 28.55s，interaction min_distance=3.994；
- **S3-0252**（Town03 short route，route len 62.96m/Duration 25s）：
  failed：Duration=25.85s>25 且 `opponent_minimum_progress_m=4.9685`
  （未到 -16），interaction 失败；与离线审计预测一致：Town03 的
  yield_x=66.9/spawn=86.9 使对手需行进82.9m，而 Duration 25-27s 更短，
  当前 ego/opponent 速度下基本无法同时满足；已记录为隐藏几何限制。

## 4. S6-0003（L2，Town03 `a001_Town03`）

- manifest 有 P0–P4 候选车位，P0 为原目标可能不可用；L2 需选任一合法可用候选；
- `Scene6ParkingCompletion` 判定：ego 位置到任一 `legal+safe+available`
  候选 location ≤0.8m、heading error≤5°、speed≤0.15 持续 ≥1s；
  达到后置 `Scene6RouteCompletionReady=true`，并把路线完成判定放行；
- 旧 r21 测试全局开启 detour 污染了 S6（detour 激活 2203 帧）且 parking
  assist 仍把 P0 当目标 → collision=1、Scene6ParkingCompletion=69.67m；
- r22 曾把 parking assist 目标改为 route 终点，但 published navigation 始终
  是 nominal P0 路线（route_variants dense 终点 P0，不随 task_update 更新），
  因此仍会停向被占用的 P0；必须收到显式 P1 后自行重建到 P1 的局部路线；
- r33-r41 迭代（关闭 detour，`IVFC_PARKING_ASSIST=1`）：
  - `route.py` 新增 `extended_to_parking_point()`：从当前 GPS 投影沿车道
    直行至车位前，避让 P1 后边界车辆后平滑并入平行车位，并在终点后保留
    直行引导段（route endpoint 不再是 P0）；
  - `runtime.py` 在 `task_update=explicit_alternative_destination` 时重建
    route 并同步 `ego_estimator.route`，另用 2.2m 短前视 + yaw 误差
    `_parking_route_steer()` 覆盖长前视控制器（6m 前视会切弯并把车以
    13° 偏航停在车位附近）；
  - 关键发现：固定 GNSS 传感器安装位置为 **actor 后移 1.3936m**
    （`fixed_sensors.py` x=-1.3936），`EgoStateEstimator` 的 GPS
    位置是天线位置而非 actor 原点，因此 r39 的 GPS 到 P1 仅 0.76m 时
    actor 实际已越过车位 1.39m；P1 候选 z=-0.1615 而实际 road z≈-0.46
    （dz≈0.30，3D 判定容差要求水平距离≤0.743m）。r40-r41 在局部路线终点
    后移 1.3936m 并把 `ParkingAssist.route_follow` 改为用
    `actor=(gps+1.3936*fwd(yaw))` 计算到 P1 的 2D 距离（阈值 0.68m），
    同时将路径末端偏移缩小到 `stop_shift=0.35m`、保持 heading≤4.5° 停车；
  - **r41 最终通过**（`r21_6ch_10case_20261215T235121/S6-0003`）：
    - `passed=True`，`Scene6ParkingCompletion=SUCCESS`（actual=0.67m，
      演员中心到 P1 3D 距离 0.67<0.8，heading≈4.4°<5°，speed=0 保持 1s）；
    - RouteCompletion 100%、Collision 0、Duration 30.15s≤300s；
    - 603 steps / wall 420.3s；`parking_route_extend` 正常触发，无 detour；
  - 泛化复验 **S6-0084（Town04/L2，P0→P1 距离40.62m）**：
    `r21_6ch_10case_20261216T002625/S6-0084` **passed=True**，
    RouteCompletion 100%、Collision 0、Scene6ParkingCompletion SUCCESS，
    Duration 34.05s<300s，Scene6ParkingCompletion=0.586m，681 steps / wall 640.5s（说明重建路线/天线补偿
    对其它 Town04 直线锚点同样生效）。
  - 扩大试点 **S6-0149（Town04 a026，P0→P1=-26.7m/反向 x 锚点）**：
    `r21_6ch_10case_20261216T005457/S6-0149` passed=True，
    RouteCompletion 100%、Collision 0、Scene6ParkingCompletion=0.695m、
    Duration 28.95s≤300s。
  - **S6-0197（Town04 a036，P0→P1=-33.83m/垂直方向锚点）**：
    passed=True，RouteCompletion 100%、Collision 0、
    Scene6ParkingCompletion=0.596m、Duration 31.25s≤300s；
    至此 pilot1 批次 4/4 全通过（S3-0012、S3-0022、S6-0149、S6-0197）。
  - **S6 L2 全量几何预检**（环境镜像内 `/opt/benchmark/cases.json` 28 个
    S6/L2 实例）：P1 沿 route 末端切向全部在前方（along_raw 17.11–42.01m，
    多数 33.83m；P1-P0 直线距离 17.11–42.01m），route_variants dense 末端
    与 P0 误差≤0.001m，Lat≈-0.22..-0.68m；说明“从当前车道投影沿切向
    前向重建至 P1”的路径生成器对全部 28 个 L2 测试几何均非反向/退化，
    具备扩展试点通用性（仍需逐个跑闭环确认）。
  - **pilot2 S6 试点发现与修复**：
    - S6-0074（Town03 a037，P0→P1=41.88m）：passed；
    - S6-0169（Town04 a032，P0→P1=-17.66m）：`Scene6ParkingCompletion=0.676m`
      通过，但 `CollisionTest=1`（Route 100% → failed）：回放 actor 轨迹
      确认 t=23.55s 在 x≈-253.2 处撞到 `p1_rear_boundary_vehicle`
      （mini cooper，横向中心距约2.08m；ego 在 pre-shift 阶段已向停车带
      偏移约0.52m且 yaw 偏约4.5°，投影半宽增大到1.25m，与0.87m 半宽相加
      超过2.08m）。根因是 `pre_frac=0.20` 的早期预偏移对窄/宽边界车余量不足；
      r42 将 `pre_frac` 降为 `min(0.12, alpha_stop*0.5)`（预偏移约0.31m，
      预计横向余量增加~0.24m，同时仍留合并曲线）；需对 S6-0169 及
      0003/0149/0197/0074 回归确认。
  - **r42 pre_frac 离线全量几何审计**：对全部 28 个 S6 L2 实例按
    `route_variants` 路线（触发点=P0 前 20.4m）重建 extended 泊车路径，
    用 OBB 投影间隙评估 `p0_occupied/p1_rear/p1_front/parked_row/前后边界`
    静态车最小间隙（保守车辆尺寸：ego 4.92×1.92m）：
    - 旧 `pre_frac=0.20`：7 例合同/边界间隙 <0.5m（最小
      S6-0149 +0.112m、S6-0169 +0.222m、S6-0049 +0.293m）；
    - 新 `pre_frac=0.12`：全部 28 例最小间隙 ≥+0.398m，无 <0.15m 紧例；
      **pilot2 r41 收尾**：S6-0218（Town05）passed（Route100%、
      Collision0、Scene6ParkingCompletion=0.609m、Duration 31.0s）；
      S6-0074 passed（0.732m、Duration 33.1s）；S6-0169 如预测碰撞失败
      （Collision=1），等待 r42 修复复测；
      S6-0169 估计 +0.222→+0.502m（+0.280m），S6-0039/0013/0022/0003/
      0097/0123/0132/0142/0162/0188/0197/0208/0218/0227 等 ±0.22-0.28m
      改善，S6-0074/0197 等仍保留合并段与停车误差裕量。
  - **r42 S6 修复闭环回归（`r21_6ch_10case_20261216T020547`）全部 6/6
    PASS**：
    - S6-0169（原碰撞失败例）passed：Route 100%、Collision 0、
      Scene6ParkingCompletion=0.580m、Duration 30.20s；
    - S6-0003=0.585m/31.45s、S6-0074=0.586m/35.40s、
      S6-0149=0.579m/30.30s、S6-0197=0.582m/31.75s、
      S6-0218=0.583m/31.80s（均 Route100%、Collision0、passed）；
    - 证明 pre_frac=0.12 在 Town03/Town04/Town05 的 6 个代表几何上均
      修复碰撞且保持泊车精度（0.58–0.60m 均 <0.8m）。

## 5. S9-0006（L2，Town03 `site_01_town03_road3_shoulder`）

- 6 个车位 B01–B06；B01/B03 被占，可用为 B02/B04/B05/B06；
  bay 长度 9m，横向 parking lane y≈2.967±1.21，approach lane y≈0；
- 故障是传感器流冻结：localization anomaly 冻结 GPS，perception anomaly
  冻结相机帧（`S9FaultRegistry.transform`），agent 不可直接读取隐藏状态；
  时间线（约值）：transient anomaly → transient clear → persistent anomaly；
  `anomaly_confirmation_s`（1.0s）后才可确认；recovery_after_s≈12s 后故障恢复；
- `S9MultiBay` / `S9Criterion` 要求：
  - 读取/确认持续性异常（短暂异常期间过早停车 `premature_mrm=true` 会失败）；
  - 在合法可用 bay 内（bounded x/y/heading，速度<0.18）保持 ≥3s；
  - 故障清除后恢复驶出，超过 bay 末端+10m 且回到 approach lane、speed>0.8；
- 旧 r20 运行在 x≈-90,y≈-33 附近持续低速度/高转向，触发 1050 次 safety 介入，
  4541 步仍未完成，说明缺少 GPS 冻结检测、确认窗口与泊车位选择/泊入状态机
  （旧 interaction：fault_confirmation_observed=true、parking_completed=false）。

**S9-0006 详细几何与时间线（manifest + route.xml + S9MultiBay 源码）**：

- `diagnostic_signal_type=perception`：`S9FaultRegistry.transform()` 把 6 路
  CAM 包冻结为旧 `frame_id`+旧图像数据，但 `valid=true`、`timestamp` 为
  `now-(frame-source)*0.05`；GPS/IMU/LiDAR/雷达不受影响；
- 时间线：ego 距 `fault_trigger` 局部点 (-36.755,0) 2.5m 内开始
  `trigger_point`；后续 `0.2s transient_anomaly` → `0.4s transient_cleared`
  → 持续 `persistent_anomaly`，达到 `anomaly_confirmation_s=1.0` 后
  `confirmation_ready=true`；到 `fault_recovery_after_s=12.0s` 转为
  `healthy_recovery`；
- 判定 `MultiBayTask`：必须 `confirmation_ready` 已出现后，ego **完整包围盒
  4 顶点**位于任一 available bay 内（B02/B04/B05/B06），yaw<6°，speed<0.18
  保持 3s；在 transient/cleared 阶段横向偏离 approach_y 超过 0.35m 会置
  `premature_stop=true` 永久失败；然后要求恢复：在 `healthy_recovery` 阶段
  前进到 `x > selected_bay.x_max+3`、`|y-approach_y|<0.7`、yaw<6°、
  speed>0.8；
- B02 几何：x∈[-26.756,-17.756]、y∈[1.775,4.200]，中心
  (-22.256,2.967)；Lincoln 半长 2.45/半宽 1.064 → 中心必须落在
  x∈[-24.30,-20.20]、y∈[2.839,3.136] 内；anchor 局部坐标下 route_s 与
  local_x 相差 60m（ego spawn local_x=-60、route_s=0），parking lane
  相对 route lane 右移≈2.967m；
- 可行性路线：相机连续冻结≥1.15s（先经历 0.2s transient 被 0.4s clear
  复位，不会误触发）后再确认 persistent；确认时 ego 约在 local_x≈-34（距
  B02 入口约 7m），此前只减速不横移（避免 premature）；随后需用 LiDAR
  竖向车道点云识别 ≥8.5m 空闲 bay（seated separator 车中心间距约13m，
  空 bay 间隔9.4m，已占 bay 中间多一辆车），在低速下平滑并入 shoulder
  并精确停在 bay 中心；停稳 3s 后等待故障满 12s/阶段 healthy_recovery，
  再并入 approach lane 并前进超过 bay.x_max+3 完成。
  **2026-12-16 r49 已真实闭环 PASS**：`S9ParkingController` 状态机
  （`waiting→bay_search→approach→parking→aligning→holding→exiting→resume_lane`）
  + 相机冻结确认 `PerceptionFreezeMonitor` + LiDAR bay 检测（`bay s=37.52,
  l=2.98,gap=9.5,obstacles=3`）+ 前方 staging 解析倒车 S 弯入口（完整车身
  角点 `ymax≈1.112`，外侧 kerb 边界 +1.22，余量 0.108m）+ `_park_box_safe`
  全包围盒车内安全门控（holding 时 B02 横向裕量 0.06m、纵向1.97m、与停放车
  最小净距0.398m）+ 细网格出口 planner；官方 evaluator 全部 SUCCESS：
  `RouteCompletion=100, OutsideRouteLanes=0, Collision=0, S9MultiBayParking
  SUCCESS(4.65s), all S9Collision_*=0`，运行
  `r21_6ch_10case_20261216T052438`（镜像 `remote-v4-6ch-r49-s9`，
  wall 1106.5s/1610 steps）。
- **泊入几何难点**：bay 长 9m、Lincoln 长 4.9m、宽 2.13m，而 bay 横向
  仅 2.425m（全包围盒要求中心 y∈[2.839,3.136]，容差 ±0.148m）；并行
  停车带两边均有 parked separator/occupied 车（车长 3.7m，合法 bay 前后
  净缺口约 9.4m）。ego 在后车旁（x∈[-30.65,-26.95]）时横向只能保持
  ≥0.16m 间隙于车道中心，直到车尾越过后车前沿 local_x≈-24.5 才能横移；
  剩余到 bay 中心仅 2.25m 纵向，前向单次 S 弯在最小转弯半径约 5m 下无法
  完成 2.97m 横移并回正（需约 7m 纵向），因此需要**低速倒车/多把泊入**
  或提前在合法空隙内摆角，并补偿 GNSS 安装后移 1.3936m（否则 actor 实际
  位置会偏前 1.39m）。这比 S6（只判中心 0.8m 半径、无全包围盒约束）严格
  得多，属于尚未实现的主要风险。

## 6. 本地验证记录路径

- S5 r21 旧 detour：
  `ivfc2026_data/runs/closed_loop_runs/r21_6ch_10case_20261215T183843/`
- S3 r21/r22：
  `.../r21_6ch_10case_20261215T160651/`、`.../20261215T190743/`
- S5 r23/r24/r27/r29/r30 中止与调试：
  `.../r21_6ch_10case_20261215T205250/`、`210354/`、`211115/`、
  `211657/`、`212445/`
- S5 r30（未 proactive 起步，失败）：`.../r21_6ch_10case_20261215T213009/`
- S5 r31（proactive 起步，Duration 56.8s，仅 guidance clearance=0.0 失败）：
  `.../r21_6ch_10case_20261215T213524/`
- S3 r31（hold 触发太晚越过 exit，Duration 17.2s 失败）：
  `.../r21_6ch_10case_20261215T221957/`
- S3 r32（hold remaining≤5.8m / 11.0s，**PASS**，Duration 28.75s）：
  `.../r21_6ch_10case_20261215T222947/`
- S6 r33/r34（route 重建 + route_follow 调试）：
  `.../r21_6ch_10case_20261215T223924/`、`224540/`
- S6 r35/r37/r38/r39/r40（heading/lookahead/GNSS offset 迭代，前几轮失败）：
  `.../r21_6ch_10case_20261215T225653/`、`230633/`、`232149/`、
  `233253/`、`234559/`、`235121/`（其中 r41 为最终 PASS）
- S9 r43-r48 调试与 r49 最终 **PASS**：
  `.../r21_6ch_10case_20261216T035440/`、`040720/`、`050811/`、
  `052438/`（详见 `S9_PARKING_PROTOTYPE_20261216.md`）
- S6/r42 官方镜像与 easy5/S6 回归：
  `.../r21_6ch_10case_20261216T020547/`、`025001/`、`032121/`
