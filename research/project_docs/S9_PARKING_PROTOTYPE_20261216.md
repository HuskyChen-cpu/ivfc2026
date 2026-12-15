# S9 多车位故障停靠原型（2026-12-16）

## 1. 公开输入与判定约束（S9MultiBay）

- 任务：`navigate_to_destination`，`task_id=S9-xxxx-navigation`；
  reset packet 带公开 `map.content`（OpenDRIVE）与 `navigation` dense route，
  不提供车位坐标或故障真值。
- 故障时间线：进入 `fault_trigger` 2.5m 内开始；
  `transient_anomaly 0.2s → clear 0.4s → persistent_anomaly 至 12.0s
  → healthy_recovery`；persistent 满 1.0s 后 `confirmation_ready=true`。
- 公开传感器：`FaultBridge` 对故障相机保持旧 `frame_id`/旧图像，
  `timestamp` 随帧龄变大、`valid=true`；GPS/LiDAR/IMU 不受影响。
- `MultiBayTask` 要求：确认异常后，ego 完整包围盒 4 顶点位于任一
  available bay 内、yaw<6°、speed<0.18 保持 ≥3s；若在确认前停入会置
  `premature_stop` 永久失败；故障清除到 `healthy_recovery` 后需驶出到
  bay x_max+3、回 approach lane（|y|<0.7）、yaw<6°、speed>0.8。
- 28 个 L2 实例车位几何：bay 长 9m、宽约 2.425m，Lincoln MKZ 包围盒
  4.9m×2.13m（actor 原点相对 GNSS/rear-axle 原点前移 1.3936m），车位
  横向中心随 site 变化 2.97–3.49m；停靠中心横向容差约 ±0.148m。

## 2. 原型模块（`Open_Docker/sdk/examples/ivfc_agent/`）

| 模块 | 职责 |
|---|---|
| `perception_monitor.py` | 仅用公开相机 sample 的 `frame_id` 卡滞 + `timestamp` 年龄；transient 0.2s 后恢复不触发；持续异常连续 ≥1.15s 才 confirmed；健康恢复 ≥1.0s 才 recovered |
| `s9_parking.py` | LiDAR ego 点云（actor 原点，需补偿 1.3936m 到 GNSS 原点）→ 世界系 → 投影到 dense route (s,l)；滤地面/取 shoulder 侧；沿 s 聚类 parked 车辆；找 8.2–11.5m 空隙作为可用 bay；估算 bay(s,l,yaw) 与障碍 OBB；提供 bay-local 坐标变换 |
| `parallel_park.py` | 纯 Python Hybrid A*（0.2m/8°、0.7m step、5 个转角，前进/倒车切换、OBB 全顶点碰撞），输出分档路径 |
| `s9_controller.py` | 状态机：`waiting → bay_search → approach → parking → aligning → holding → exiting → resume_lane → done`；接近 staging 时降速停车；按档位跟踪；终点用横向误差→期望航向→转向的级联微调与全包围盒判据；停稳 3.4s 且 `monitor.recovered` 后规划驶出 |
| `tests/test_perception_monitor.py` | 7 个单测（transient/持续/恢复/帧卡滞/禁用等） |
| `tests/test_s9_parking.py` | 4 个单测（路线投影、LiDAR bay 检测、左右 shoulder、坐标变换） |
| `tests/test_s9_controller_sim.py` | 离线运动学全流程仿真：等待→确认→寻位→泊入→微调→hold→驶出→resume |

## 3. 实际闭环试点记录

### 第一轮 `remote-v4-6ch-r43-s9`（`r21_6ch_10case_20261216T032803`）

- 故障确认正常：t=15.56s `confirmed=true`（transient episode 1 次未误触发），
  t=15.96s LiDAR 检测成功：`bay s=36.15,l=3.05,gap=9.75,obstacles=3`。
- 发现：
  1. `sensor_to_ego` 的 `lidar_ego` 原点为 CARLA actor 原点（mid-wheelbase），
     而 `EgoStateEstimator` 的 x/y 是 GNSS/rear-axle 原点；原实现未加
     1.3936m 前移，导致检测 bay 的 s 偏小约 1.4m（36.15 vs 实际 37.74）。
  2. 检测 l=3.05 vs 实际 2.967 偏右 0.083m；对全包围盒 2.425m 宽度很紧，
     需在下一轮用新增 `bay_debug`（lat_p5/p95/span/clusters）定位是点云
     边界还是模型偏差，再调整横向中心估计。
- 因已确认 s 偏移会令实际轨迹与障碍错位，主动中止本轮（rc=143），
  未作为评测结果。

### 修复与第二轮（`remote-v4-6ch-r44-s9`）

- 修复 `_lidar_to_world`：用 `actor = GNSS + 1.3936*fwd` 作为 lidar 原点；
- 暴露 `bay_debug`（gap、bay_s/l、lat_p5/p95/span、clusters）与
  `bay_obstacles`（bay-local OBB）到 step telemetry；
- 单测更新为 actor-origin LiDAR；全量 agent 单测 191 passed。
- 第二轮批次：`r21_6ch_10case_20261216T033945`（结果待补记）。

### 第二轮实际检测数据（`r21_6ch_10case_20261216T033945`，r44）

- 修正 LiDAR actor-origin 偏移后：确认正常，t=15.73s 检测
  `bay s=37.52,l=3.05,gap=9.50,obstacles=3`（实际 bay s=37.744,l=2.967；
  纵向误差 -0.22m，已满足纵向容差）。
- `bay_debug`：
  - `lat_p5=2.171`、`lat_p95=3.206`、`lat_span=1.035`、`ground_z=-0.039`、
    shoulder 点 1938；
  - clusters：occupied B01 s=23.02–26.52（l_center=2.622）；
    separator_01 s=29.27–32.77（l_center=2.747）；
    separator_02 部分可见 s=42.27–44.02（l_center=2.893）。
  - 结论：远侧被近侧车辆/遮挡截断，`span` 只有 1.04m，不能用 p5/p95
    中点或 per-cluster l_center（偏小 0.2–0.35m）表示车位横向中心；
    `p5+0.88=3.051` 偏右 0.084m，边缘过于紧。
- 第二轮因检测已确认横向偏差会收紧全包围盒裕量，主动中止（未等停车），
  按新数据修复：
  1. 横向中心改用最近可见侧 1% 分位 `p_near + 0.88m`（停车车辆均为
     `vehicle.audi.a2`，车宽 1.76m，半宽0.88m）；
  2. 所有泊车障碍物 OBB 在 bay-local 坐标系中 `cy=0`（与 bay 同一排），
     不用受遮挡偏置的逐簇 l_center；`hx=max(1.92, len/2)`、
     `hy=max(0.88, half_width)` 保守包围盒。
- r45-s9 镜像与第三轮（`r21_6ch_10case_20261216T034...`）验证中。

### 第三轮检测数据（r45，`r21_6ch_10case_20261216T034534`）

- r45（`p1+0.88`）t=15.9s 检测：
  `bay s=37.52,l=3.02,gap=9.50,obstacles=3`；`lat_p5=2.171`、
  `lat_p1=2.140`、`lat_min=2.099`、`lat_p95=3.206`、`lat_span=1.035`。
- 真实车位中心 l=2.967；`p1+0.88=3.020` 误差 +0.053m，
  全包围盒横向裕量仍然偏紧；`lat_min+0.88=2.979` 误差仅 +0.012m，
  且与真实近侧车身边缘 2.087m 吻合（min 2.099）。
- r46 修复：`near_ref = min(l_band)`（若 min 与 p1 差值 >0.12m 则回退 p1），
  `l_center = near_ref + 0.88m`；同步将 `bay_obstacles` 全部设为 `cy=0`、
  `hx>=1.92`、`hy>=0.88` 保守 OBB。等待 r46 全流程实测。

### r46 检测验证（`r21_6ch_10case_20261216T034957` / `035440`）

- r46（`min+0.88`）t=15.78s 检测：
  `bay s=37.52,l=2.98,gap=9.50,obstacles=3`（实际37.744/2.967；
  s 误差 -0.22m，l 误差 +0.013m）；`lat_min=2.099`、`lat_p1=2.140`；
  障碍物 OBB bay-local：`[-12.75,0]`、`[-6.5,0]`、`[5.62,0]`，
  hx=1.92/hy=0.88/cy=0。横向中心已精确落入容差。
- 全流程 pilot 在 `r21_6ch_10case_20261216T035440` 运行（与 r42 官方
  push 并行），结果待记录。

### r46 全流程 pilot 发现（`r21_6ch_10case_20261216T035440`）

- 成功进入 parking 并执行完整多段路径；但两处 bug：
  1. `PathFollower._locate()` 搜索窗口 `idx+25` 会跨过短路径段（0.7m/段）
     跳到后续 gear segment，导致实际绕过了 reverse/forward/reverse
     微调段；停车结束时 ego yaw 仍 ≈+26.7°（目标0°），位置虽已接近
     车位中心但全包围盒横向超出 bay。
  2. `aligning` 级联控制器每步根据 ly 符号重选 gear，在 ly≈0 而 yaw
     很大时 gear 每帧翻转（+1/-1），车辆原地不动，10s 超时后错误进入
     holding。
- r47 修复：
  - `_locate()` 只在当前 gear segment 内搜索
    （`hi=max(idx+1, seg_end_idx+1)`）；
  - `aligning` 修正阶段固定 gear，仅在 bay corridor 边界
    （center_x>1.55 或 <-1.55）切换；
  - approach 速度曲线改为 `clamp(0.65*(dist-0.12), 0, 1.3)`，去掉
    强制 0.12m/s 蠕行下限，缩短接近时间并更贴近 staging pose。
- r47 镜像与下一轮全流程 pilot 验证中。

### r47 全流程 pilot 结果（`r21_6ch_10case_20261216T040720`）

- 任务状态机全流程完成：`waiting→bay_search→approach→parking→aligning→holding→exiting→resume_lane`，
  最终 `S9MultiBayParking` **SUCCESS**（`maximum_stop_duration_s=3.9s`），
  `RouteCompletionTest=100%`，时间 98.25s 时由任务完成触发结束。
- 但通用指标失败（`report.json`/`evaluator.log`/`RouteScenario_*.json`）：
  - `OutsideRouteLanesTest` FAILURE `4.06%`；
  - `CollisionTest` FAILURE `1`，`evaluator.log` 记录
    `S9 RANDOM CONTACT: hero static.sidewalk None`（与 `S9Collision_*` 车辆全 0）。
- 根因（读取官方 evaluator 只读源码 + 轨迹复算）：
  1. `S9` 的 `OutsideRouteLanesTest` override 仅在**完整车身 4 顶点**都落在
     `road3` 的 Driving/Shoulder 走廊（局部 y 约 `[-1.75, 4.2]`，相对 bay 中心
     `[-4.73, +1.22]`）时豁免；旧 entry grid plan 在前进转弯段把车身外角推到
     `bay_y ≈ +5.96`（越过 y=4.2 人行道边界约 1.7m），t≈36.9–63.3s 共约 26s
     车身压在 sidewalk 上 → 触发 `static.sidewalk` 碰撞和 outside-lane 4.06%。
  2. 实测转向响应：低速段有效等效轮角/控制 steer ≈ 0.97 rad/单位（非旧
     `steer_output_scale=0.8185` 假设）；旧缩放使 follower 实际转角比计划小
     ~20%，造成 r47 跟踪横向/航向误差（r47 中 yaw 误差一度 +5°、对齐阶段
     yaw 10° 时外侧角越界）。
  3. aligning 的 `desired_yaw` 仍以 `ly=0` 为平衡点，与新增横向目标偏置不一致，
     且严格 tolerance 下 timeout 才进 holding。

### r48 修复（本地镜像 `myteam/model:remote-v4-6ch-r48-s9`）

- `FollowerConfig.steer_output_scale=1.03`（补偿 0.97 实测响应），aligning 同步；
- 入口泊车改为**解析倒车双圆弧 S 弯 + 起步短直线**（不再依赖离散 Hybrid A*，
  避免障碍点云/网格离散导致的规划脆弱）：
  - `staging_offset_m=+5.0`（停到车位前方，标准倒车入位）；
  - `park_steer_rad=0.62`、`park_lateral_offset_m=-0.06`；
  - 几何角点范围 `ymax≈1.114`（相对 bay 中心；边界 +1.22，余量 ≈0.11m），
    与前后停放车辆 OBB（含 simulated/runtime 两套点云位置）最小净距 >0.25m；
  - 修正 aligning 目标横向偏置（`ey=target_y-ly`，`desired_yaw=gear*2.2*ey`）。
- 出口仍用细网格 planner（step 0.35/xy 0.1/yaw 4°）+ `corner_y_bounds=(-4.68,1.14)`；
  对 90 组不同出库起始位姿（含 x/y/yaw 扰动、runtime/sim 两套障碍）全部 0.1s
  内成功且角点 `ymax≤1.16`；
- `resume_lane→done` 条件改为 speed>0.85、路线横向误差<0.5m、航向误差<5°、
  actor 中心越过 bay+8m 并保持 0.8s，确保先满足 S9 recovery 判据；
- 离线 `test_s9_controller_sim.py` 更新真实转向响应 `wheel=0.97*steer`，并新增
  全程角点 corridor 断言（禁止越 sidewalk/outside lanes）、碰撞 0、max_lat≤1.20；
  agent 全量单测 192 passed。
- r48 真实闭环 pilot：`r21_6ch_10case_20261216T050811` 运行中。

### r48 实测（`r21_6ch_10case_20261216T050811`，中途主动中止）

- 新入口（前方 +5m 倒车解析 S 弯，s=0.62）全程跟踪精度显著改善：
  - 泊车段实际角点相对 bay 中心：最大外侧 `ymax=1.096`（边界 +1.22，
    余量 0.124m），与真实停放车辆最小 OBB 间距 0.415m，无碰撞/侧向越界；
  - 泊车结束 t=58.94s 时整车已位于 B02 内（真实 lateral margin 0.049m、
    longitudinal margin 1.98m）。
- 但 aligning 目标 `park_lateral_offset_m=-0.06` + 旧严格阈值（ey≤0.025、
  yaw≤1.5°）在泊车终点（ey≈0.03）仍触发了对齐：低速小增益下 yaw 漂到
  -1.29°、车体中心向路侧偏移增大，t=66.49s 以不合格位姿超时进入 holding
  （实测车体角点越过 B02 内侧 y_min 约 0.031m → `MultiBayParking` 永远
  不会判定 parked）；继续等待无意义，05:22:57 主动中止。
- 结论：解析路径几何/跟踪已解决碰撞与 sidewalk 越界；剩余问题是对齐终止
  条件应直接用**完整车体是否在车位安全内**判断，而不是参考点的窄横向阈值。

### r49 修复（本地镜像 `myteam/model:remote-v4-6ch-r49-s9`）

- `park_lateral_offset_m=-0.04`（几何目标居中略偏路侧，车身 y 余量
  ~10cm/19cm）；
- 新增 `S9ParkingController._park_box_safe(lx,ly,lyaw)`：按 Lincoln 真实
  半长/半宽（2.45/1.065）计算完整车身四角在 detected bay frame 下的位置，
  保守边界 `x∈[-4.20,4.65], y∈[-1.175,1.19]`（对应真实 B02 边界留 ≥3cm
  检测误差裕量）；
- `aligning` 的 `aligned` 直接取 `_park_box_safe`；若安全则立即刹停
  0.25s 进入 holding，不再做多余的横向/航向修正；不安全时采用更快级联
  （k=3.0、速度 0.10–0.25m/s），25s 超时仅当 `_park_box_safe` 才允许
  holding；
- `test_s9_controller_sim.py` 新增 holding 全程真实 bay 边界四角包含断言；
  全量单测 194 passed；r49 真实 pilot 进行中。

### r49 全流程通过（`r21_6ch_10case_20261216T052438`，`S9-0006` PASS）

- 镜像 `myteam/model:remote-v4-6ch-r49-s9`，`IVFC_PARKING_ASSIST=1`；
  suite 汇总：`passed=True, driving=passed, collision=0.0,
  route_completion=100.0, steps=1610, wall_s=1106.55, reason=ok`。
- 官方 evaluator：`GLOBAL RESULT SUCCESS`；逐项 SUCCESS：
  `RouteCompletionTest=100`、`OutsideRouteLanesTest=0`、`CollisionTest=0`、
  `RunningRedLight/Stop=0`、`MinSpeedTest=100`、`InRouteTest=0`、
  `AgentBlockedTest=0`、`S9MultiBayParking`（actual 4.65s hold）、
  全部 `S9Collision_*`=0；日志含 `S9 MULTIBAY: complete vehicle safely
  stopped in B02`，无 `S9 RANDOM CONTACT`。
- 关键实测数据：
  - 检测 bay `s=37.52,l=2.98,gap=9.5,obstacles=3`（与 r46-r48 一致）；
  - holding 进入 t=58.94s（泊车完成后 `_park_box_safe` 直接通过，aligning
    仅0.25s）；全包围盒 B02 内实测裕量：纵向 1.97m、横向 0.06m；
  - 全程车身角点相对 bay 中心横向范围 `min=-5.278, max=1.112m`
    （外侧边界 +1.22，余量约 0.108m；via override 检查 0 违规）；
  - 与停放车辆 OBB 最小净距 0.398m（>0，`S9Collision_*` 全 0）；
  - exit planner 在 t=62.34s 启动一次成功，`exiting` 沿细网格路径完成并
    `resume_lane` 达到 recovery 条件（任务于 t≈88-89s 结束）。
- 结论：S9（多车位故障停靠+恢复）已在真实 CARLA Town03 L2 闭环通过；
  easy5/S6 回归保持不变（S9 仅在 S9 task 启用）。
