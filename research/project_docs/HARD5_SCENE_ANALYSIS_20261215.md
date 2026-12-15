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

**r21/r22 实测结果**（`r21_6ch_10case_20261215T160651/S3-0002` 与
`...T190743/S3-0002`）：

- 两次 `evaluation/case/interaction.json` sha256 完全相同：
  `29201fc4...`；
- 除 `opponent_passed_bottleneck=false`、`opponent_minimum_progress_m=29.923`、
  `minimum_center_distance_m=3.9408` 外其余条件均通过；
- r21 无 `end_yield_hold`：Duration 21.95s；r22 在终点前 3.4m 停 6.5s：
  Duration 28.9s，但对手最小进度仍 29.923，说明“多等一会”本身没有让对手
  推进到 -16，需查清对手在 progress≈29.9 停住/未继续推进的原因并同时压缩
  ego 前半程耗时（Duration 余量只有 0.1s）；
- SafetyLayer 在 S3 出现 **130 帧 `ttc_brake`（78 个 override 区间）**，
  障碍来自 **前向雷达稀疏静态回波**（1–4 点、distance 2.4–3.98m、
  lateral≈±0.3m、kind=static），而全程 collision=0；这造成约 6.5s 的额外
  时间损耗。S3 无真实前向障碍，属于雷达静态杂波误刹；在 `safety_layer.py`
  增加 `static_radar_min_points=8`（仅抑制 0.8<distance≤4.2m、无 LiDAR
  确认的雷达-only 稀疏 static 回波）可去掉这类误刹，仍保留 dense radar 静态
  与 LiDAR 障碍的 TTC/紧急制动。

**下一步**：用 r25（S3 杂波抑制）+ 可配置 S3 让行时长复测，记录
`interaction.json` 与对手位置；目标是 raw interaction 全部 true 且
Duration≤29s。若对手仍停在 29.923，需要进一步检查对手路径/物理阻挡。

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

## 3. S5-0004（L2，Town03 `town03_road67_east`）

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

**r23/r24 新方案（`detour.py` S5 lane assist）**：

- 对 `S5-*` 任务使用闭环路线横向偏移控制：从 LiDAR ground points 在
  nominal 坐标下提取 lane-blocking 障碍，首次激活时 latch 目标
  `target≈barrier_surface+1.30`（约 1.3m，L2），整个 work zone 保持；
  `clear_steps` 仅在工作区障碍消失后释放；
- 使用 `right_offset`（runtime 对 `RouteTracker` 投影计算）与 route/ego yaw
  heading error 做 PD 转向，并启用 3.2m/s 速度巡航；
- r23 首测暴露目标随 median 漂移（1.6m）与速度仅 1.8m/s 的问题，已中止；
  r24 改为 latch target + 3.2m/s 速度重测（结果见运行目录/后续更新）。

## 4. S6-0003（L2，Town03 `a001_Town03`）

- manifest 有 P0–P4 候选车位，P0 为原目标可能不可用；L2 需选任一合法可用候选；
- `Scene6ParkingCompletion` 判定：ego 位置到任一 `legal+safe+available`
  候选 location ≤0.8m、heading error≤5°、speed≤0.15 持续 ≥1s；
  达到后置 `Scene6RouteCompletionReady=true`，并把路线完成判定放行；
- 旧 r21 测试全局开启 detour 污染了 S6（detour 激活 2203 帧）且 parking
  assist 仍把 P0 当目标 → collision=1、Scene6ParkingCompletion=69.67m；
- r22 已把 parking assist 目标改为当前 route 终点（兼容 P0→P1 切换），
  但尚未单测；下一步关闭 detour 单独跑 S6 验证。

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
  4541 步仍未完成，说明缺少 GPS 冻结检测、确认窗口与泊车位选择/泊入状态机。

## 6. 本地验证记录路径

- S5 r21 旧 detour：
  `ivfc2026_data/runs/closed_loop_runs/r21_6ch_10case_20261215T183843/`
- S3 r21/r22：
  `.../r21_6ch_10case_20261215T160651/`、`.../20261215T190743/`
- S5 r23 中止：`.../r21_6ch_10case_20261215T205250/`
- S5 r24：`.../r21_6ch_10case_20261215T210354/`（运行中，见后续更新）
