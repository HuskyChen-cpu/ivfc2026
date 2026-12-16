# 舒适度优化记录（2026-12-16）

> 目标：在保持 hard5（S3/S4/S5/S6/S9）与 easy5 通过率不降级的前提下，
> 尽量提升官方 `bench2drive2026.comfort.v1` 分数。官方镜像/评分逻辑只读，
> 仅在本地 agent 代码实现舒适化控制。

## 1. 官方协议与 r21 官方结果分析

- 官方协议 `bench2drive2026.comfort.v1`：
  - 10 帧/段，7 点二阶 Savitzky-Golay 滤波，`filter_delta_s=0.1`；
  - 六项全部在界内该段才记为 smooth：
    `lon_acc ∈ [-4.05, 2.40]`、`|lat_acc| ≤ 4.89`、
    `|yaw_rate| ≤ 0.95`、`|yaw_acc| ≤ 1.93`、
    `|lon_jerk| ≤ 4.13`、`|jerk_mag| ≤ 8.37`；
  - `score = 100 * smooth / total_segments`。
- 用户上传的官方 r21 明细 zip（`summary_31154f28-...zip`）：
  - 33 cases = 26 passed / 6 task_failed / 1 infrastructure_error；
  - passed comfort 均值仅 **5.19/100**（最高 12.5）；
  - passed 中位 p95：`lon_acc=3.99`、`lon_jerk=19.25`、
    `jerk_mag=15.60`，而 `lat_acc=0.18`、`yaw_rate=0.0076`、
    `yaw_acc=0.040`，说明违规几乎全部来自纵向控制；
  - 33 条日志共 3738 次 `safety_layer` override（其中 3270 次
    `ttc_brake`）；非 smooth 段平均 1.78 次 vs smooth 段 0.53 次，
    多处 50s 内 70+ 次静态 `ttc` 硬刹脉冲。

## 2. 本地日志根因定位（r42/r49/r54 本地闭环）

- 本地用与官方口径一致的 7 点 SG/分段规则（`/tmp/opencode/comfort_local.py`，
  输入 `ego.accel`/`yaw_rate` 近似）复算基线：

  | 场景 | 基线 comfort | 主要 bad 帧来源 |
  |---|---:|---|
  | S1-0032 | 91.7 | 起步加速；6 帧 radar static ttc |
  | S2-0012 | 95.1 | 起步；12 帧 radar static ttc |
  | S3-0002 | 84.2 | 起步/让行后起步；4 帧 radar static ttc |
  | S7-0057 | 13.9 | 48 帧 radar static ttc + 31 帧 dynamic emergency；base 硬加速/减速 |
  | S8-0032 | 88.9 | 起步；5 帧 radar static ttc |
  | news8-0006 | — | 13 帧 radar static + 5 帧 dynamic |
  | S6-0169 | 3.3 | 50 帧 radar static；`parking_assist` 385 帧 bang-bang |
  | S9-0006 | 14.9 | `s9_parking` approach/parking/exiting 低速油门/刹车抖动 |

- 关键证据：
  - S1/S2/S6/S7/S8/S9/S3/news8 的 `ttc_brake` 全部是 radar-only
    `static`（1–100+ 点、2.4–4.3m），LiDAR 在线但未确认；S7 还有
    密集 51–102 点静态回波（LiDAR 无对应障碍）。
  - 旧 `TrajectoryController` 起步将 throttle 顶到 0.75，实测
    `lon_acc` 4–6 m/s²；`target_speed<=0.05` 直接 full brake，
    实测 `decel -10~-23 m/s²`。
  - 旧 S9 `_speed_control`/`PathFollower` 在目标速度附近逐帧
    throttle/brake 切换，小 brake 0.15–0.25 也会产生大冲击。
  - 旧 S6 `ParkingAssist` route_approach 用 0.75 throttle 与
    0.15–0.8 brake 的 P 律，反复过冲。
  - 旧 S4 traffic governor 在红灯/倒车等待处直接 `brake=1.0`，
    r54 S4 日志出现 `-5.9/-9.6/-23.2 m/s²` 硬刹脉冲；follower
    到达 goal 无减速 taper，完成后锁存 brake=1。

## 3. 已实施改造（commit `cdef241`）

1. **SafetyLayer**（`safety_layer.py`）
   - LiDAR 在线时，未经 LiDAR 确认的 radar-only static 不再触发
     TTC/AEB（保留返回 distance 供极近 emergency 兜底）；LiDAR
     缺失时保留点数阈值回退（`static_radar_min_points=32`、4.8m）。
   - 增补单测覆盖 100 点雷达 static + LiDAR ground 抑制及 40 点
     无 LiDAR 回退。
2. **基础纵向控制器**（`controller.py` / `config.py` / `policy.py`）
   - 新增 `comfort_enabled` 纵向闭环：目标加速度 ±(`1.8`/`2.8`)
     m/s²、jerk 限幅 `2.5 m/s³`、巡航上限 `4.8 m/s`，采用实测
     throttle→accel 前馈拟合 + 小幅闭环反馈；移除 stop_target
     立即 0.22+ 硬刹，停车按舒适曲线渐进减速。
   - `policy.py` 将 `ego.accel` 传入控制器；S3 场景保留旧纵向时序
     （29s Duration + 11s 让行等待 + 对手通过窄窗口），避免舒适起步
     导致 Duration 或对手通过判定回归。
   - 增补 `test_comfort_control.py` 覆盖起步加速度/jerk、渐进停车、
     巡航限速、legacy 开关。
3. **S9 / PathFollower**（`s9_controller.py`）
   - `_speed_control` 与 `PathFollower` follow 分支加入速度迟滞、
     一阶执行器平滑、油门/刹车互斥缓慢交接；停车/换向分支保持
     原有精确停稳判定；S9 制动目标上限下调至舒适区。
   - 离线 S9 运动学 mission 测试继续通过（无碰撞/全包围盒约束/
     hold 精度）。
4. **S6 ParkingAssist**（`parking_assist.py`）
   - route_approach/direct approach 改为迟滞 + 平滑的低速速度控制，
     `dt` 由 runtime 传入；保留 parked 精确停止与动态障碍让行。
5. **S4 follower / recovery / traffic**（`s4_follow.py` /
   `s4_recovery.py` / `s4_traffic.py`）
   - S4RouteFollower：速度迟滞 + 执行器平滑 + goal 前减速 taper；
   - S4Recovery braking 改渐进制动；
   - S4Traffic hold 改按目标距离的运动学制动 + 执行器斜坡，提前
     制动区并按距离计算制动量，保留停止线/倒车等待逻辑；
   - 更新 S4 traffic 测试为比例制动动力学模型。
6. 全量 agent 单测 **215 passed**。

## 4. 闭环验证计划与结果

- 本地镜像：`myteam/model:remote-v4-6ch-r55-comfort`
  （SHA256 `854369f3c52a...`, 258MB）。
- 串行验证顺序：
  1. S4-0002 长跑（`WALL_TIMEOUT=10800`，含交通灯/倒车/replan/
     follower/latch/comfort），输出
     `runs/closed_loop_runs/r21_6ch_10case_20261216T103115/`；
  2. S6-0169 / S9-0006 / S3-0002 回归，确保 hard5 通过不降级；
  3. easy5（S1/S2/S7/S8/news8）回归与 comfort 复算。
- 结果待填。
