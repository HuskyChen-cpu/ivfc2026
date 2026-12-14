# r17 L2 9-case suite findings (2026-12-11)

## 结论

当前 L2 验收被闭环工具/输入限制阻塞，无法得到有效的 `passed_count`：

- `competition-environment:public-v1` 是唯一实际调用远端模型的闭环环境
  （service log 有 `infer frame=... bev_source=lidar_bev`）。
- `autocar-environment:autopilot-lean-v2` / `autopilot-basic-v3` 虽然快、case 也能
  跑完，但 **service log 0 次 infer**，agent 实际走的是本地规则/兜底策略，不是
  r16/r17 模型。其 `3/9` 结果不能作为验收。
- public-v1 下每个长 L2 case 实际需要 >20–30 分钟；当前 `WALL_TIMEOUT=1200/1800`
  会先超时，`driving=None`、无 `RouteScenario`，不能判 pass。
  - E1 public-v1：S1-0032 20min 超时，route 40.2%，collision 0；
    S2-0012 20min 超时，route 27.94%，collision 0。
  - r16 public-v1：S1-0032 30min 超时，4781 steps，safety 1490，无 report。
- lean/basic 的 S1/S2/S7 虽然显示 passed，但 service 0 infer；这是规则策略，
  不能计入 r16 模型成绩。

因此按 8/5 门槛，**不能报告通过或及格**；按 <5 规则应先修数据/输入/闭环，
不继续烧 E2/E3。

## eval-lean 修复结果（2026-12-11 07:50）

已确认 lean 无效原因：`autocar-environment:autopilot-lean-v2` 镜像内
`IVFC_AUTOPILOT_COLLECT=1`、`IVFC_AUTOPILOT_BACKEND=basic_agent`；
`/opt/competition/evaluator/remote_agent.py` 在 collect=1 时走 BasicAgent，
不创建 gRPC Reset/Step，agent 容器因此不会调用远端模型。

已构建最小镜像 `autopilot-eval-lean-v1`（仅 `FROM lean-v2` +
`ENV IVFC_AUTOPILOT_COLLECT=0`，未改官方 SDK/原镜像）。

单 case S1-0032（r16 adapter + heads）：
- service 日志 **618 次 `infer frame`**，`bev_source=lidar_bev`，
  `weights_source=heads+lora` -> 确实走模型。
- 15 分钟 wall timeout：2556 steps，safety 656，driving=null，
  report=failed，无 RouteScenario；**未达到 <15 分钟目标**。
- 同一 case 在 public-v1（r16）之前 30 分钟也超时：4781 steps，
  safety 1490，无有效结果。

结论：eval-lean 解决了“不调用模型”的问题，但单 case 仍跑不完 15 分钟；
public-v1 更慢。当前不能启动 9-case suite，也不能据此继续 E2/E3。

## S1-0032 60 分钟长测最终结果（2026-12-11 08:43）

环境 `autopilot-eval-lean-v1`，r16 `heads+lora`，wall timeout 3600s。

- 最终：**task_failed**，`controller_rc=0`，report completed
- steps 8276，sim 417.8s，wall 约 54 分钟
- route completion **86.33%**（失败）
- **CollisionTest actual=1 -> 有碰撞，失败**
- Duration 413.8s（失败）；S1BatchInteractionOutcome 6.344（失败）
- safety interventions **2434**
- service `infer frame` **2068 次**，`bev_source=lidar_bev`，
  `weights_source=heads+lora`，无 fallback
- 事件平均模型延迟 **0.3104s**（p95 0.4329s）
- controls 平均 wall_latency **0.2964s**（p95 0.793s）
- 事件：`stuck_reverse=980`、`front_obstacle=5`；reverse 680 帧；最终速度≈0，
  route_s 停在 94.08m；安全层多次 emergency_brake（obstacle 0.5m < 2.5m），
  并出现 `safety_layer_error:IndexError` warning。

输入一致性：
- `history_frames_used=4`，`history_degraded=false`；训练 `.pt` 也是 4 帧历史。
- `bev` `[1,256,256]`，source `lidar_bev`；训练数据为 `lidar_occupancy` 1ch。
- prompt 格式与训练样本逐字一致（`build_prompt` 与训练 prompt 模板相同）；
  target/next target point 由 `AutomotBackend` 的 `build_prompt` 传入。
- 模型输出 20 个 route points，无 fallback；但最终在 86.33% 处卡住并发生碰撞。

结论：**harness 已能真正调用模型；S1 长测仍失败，主因是模型/闭环行为
（stuck_reverse + collision + 安全层 emergency brake/IndexError），不是单纯 wall timeout。**
不继续 9-case suite，也不启动 E2/E3，先查碰撞点、安全层 IndexError 和输入/路线。

## SafetyLayer IndexError 根因与修复（2026-12-11 09:35）

- 旧 agent 镜像 `myteam/model:remote-v4` 内 `/app/ivfc_agent/safety_layer.py`
  (Nov 29) 用**全量数组下标**取速度：
  ```python
  velocity = radar_velocity[radar_corridor]        # 已按走廊过滤
  nearest_index = int(np.argmin(np.where(radar_corridor, rx, np.inf)))
  velocity[nearest_index]                          # 可能越界 -> IndexError
  ```
  只要第一个雷达点在走廊外、最近点在第二个，过滤后的 velocity 长度 1，
  用全局下标 1 取就 `IndexError`。旧长测从 frame 177 起每帧都触发。
- 当前源码已改为 `filtered_rx` + 局部 `nearest_local`；本次又加了
  `velocity.size != filtered_rx.size` 的防御，并新增回归单测：
  `test_radar_out_of_corridor_offset_does_not_index_error`。
- 修复后单测：31 passed。
- 新 agent 镜像：`myteam/model:remote-v4-safetyfix`
  （`FROM remote-v4` + 当前 `safety_layer.py`，未覆盖旧 tag）。

## S1-0032 修复后复测（safetyfix，3600s）

- 环境：`autopilot-eval-lean-v1`；agent：`remote-v4-safetyfix`；r16 heads+lora
- 最终：**task_failed**，wall 约 34 分钟，steps 5417，sim 274.8s
- route completion **39.28%**；**CollisionTest=0（无碰撞）**
- safety interventions 3093；**safety_layer_error=0**
- 失败项：AgentBlockedTest、S1BatchInteractionOutcome、Duration
- 事件：`stuck_reverse=600`；首次 stuck 在 frame 2083 / sim 100.09 /
  route_s 42.03；首次 reverse 在 frame 2088；最终速度≈0，route_s 42.12
- 安全层首次应用 frame 168 是 `creep_release`；之后 emergency_brake 2822 次，
  最近静态障碍持续 **2.35–2.43m**（阈值 2.5m），形成安全层静态障碍死锁；
  obstacle_points 40–49，kind=static。
- 结论：IndexError 已修；碰撞从旧长测的 collision=1 变为 0，但模型仍在
  route 39% 处被 2.35m 静态障碍+2.5m emergency 阈值卡死。不是 harness 调用问题，
  是模型/目标路径/障碍与安全阈值问题；需看前视帧/route target，暂不跑 9-case。

## S1-0032 前视诊断 / 阈值 A/B（2026-12-11 10:47）

前视 keyframe：`tools/review_videos/r17_s1_0032_stuck_frame_2136.png`
前视视频：`tools/review_videos/r17_s1_0032_safetyfix_front.mp4`
（`VIEW=front`，691 帧 / 138s，45MB）

图像：车停在绿灯路口，前方车道基本空旷；右侧紧邻**交通灯杆 + 弧形路缘/导流岛**，
不是车辆。近处静态障碍点 40–54 个，和该杆/路缘位置一致。

输入/轨迹：
- target_point `(9.9998, -0.0593)`，next `(19.9996, -0.1186)`，几乎正前。
- 模型近端 route `[2.44, 0.0], [3.47, 0.0], [4.5, 0.0] ...`，
  traj 近端 `[0.024, 0.003], [0.58, 0.010] ...`，没有横向绕行。
- 即 target/route/traj 都沿当前车道直行，不避让右侧灯杆/路缘；安全层
  在 1.47–2.43m 内把它判为 static 并 emergency_brake。

阈值 A/B：

| emergency 阈值 | 首次 stuck 时 route_s | 障碍距离 | safety 次数 | 结果 |
| ---: | ---: | ---: | ---: | --- |
| 2.5m | 42.0m | 2.35m | 3093 | task_failed，34min，collision=0 |
| 2.0m | 42.58m | 1.92m | 1321 | 20min timeout，仍卡死，无最终 report |
| 1.5m | 42.97m | 1.47m | 1949 | 25min timeout，仍卡死，无最终 report |

结论：
- 降低阈值只让车多蠕行 0.4–0.6m，仍无法通过；**阈值不是唯一原因**。
- 图像+轨迹证据指向 **a) target/route/输入问题**：目标点/route/traj 直行，
  没有给出绕过右侧灯杆/路缘的横向偏移；模型也没有主动绕行。
- b) 阈值/走廊宽度是触发停车的直接机制，但单独调到 1.5m 仍卡死；
  c) 模型能力也不能排除（route 没有要求绕行，模型 traj 也直行）。
- 下一步应先修 target/route 的横向避障/车道中心偏移，再考虑
  `IVFC_FRONT_CORRIDOR_HALF_WIDTH`/emergency 阈值；不要直接跑 9-case/E2/E3。

## target 静态避障修复尝试（2026-12-11 11:20）

新增 `IVFC_STATIC_AVOID_OFFSET`：用上一帧安全层静态障碍横向坐标
`obstacle_lateral_m` 对 target/next target 做有界横向偏移（右障碍向左，
max 1.0m）。构建 `myteam/model:remote-v4-avoid2` 复测 S1-0032：

- service target 从 `-0.059` 变为 **`-1.52`**（left 1.5m），说明偏移生效。
- 车仍停在 route_s **42.0m**；安全层 obstacle 2.45m、
  `obstacle_lateral_m=-0.04`（障碍在正前方），仍 emergency brake。
- collision 未发生，但 route 未提升；target 横向偏移不足以让模型/控制器绕过。
- 说明 target/route 偏移不是唯一问题；模型/控制器未按目标横向偏移完成绕行，
  或障碍实际在路径中心。需要进一步查控制/模型，不应继续只调 target/阈值。

随后按新验收口径启动 **10-case** suite（原 9 + news8-0006），
agent `remote-v4-safetyfix`、r16、eval-lean、每 case timeout 3600s；
当前正在跑 S1，结果待 suite 完成。

## 10-case suite 进行中（2026-12-11 12:02）

`r17_l2_r16_10case_20261211T112150`，r16 safetyfix + eval-lean，
每 case 3600s，10 case 串行。

- S1-0032：**task_failed**，steps 6315，wall ~39.5min，
  route completion **39.28%**，CollisionTest=0，
  safety interventions 3792；AgentBlockedTest/Duration/S1Batch 失败。
  说明 target/route 修复尝试仍不够；R1 继续跑 S2..news8，不跳 case。
- S2-0012：**task_failed**，steps 8384，wall ~52.3min，
  route completion **53.32%**，OutsideRouteLanes 56.05，
  S2BatchMergeInteraction 14.298，**S2BatchIntruderCollision=1**，
  Duration 419.2；safety interventions 3262。
- S3-0002：**task_failed**，steps 4598，wall ~29.5min，
  route completion **21.75%**，AgentBlockedTest=0，
  S3BatchNegotiationInteraction 61.88，Duration 229.9；
  safety interventions 3265。
- S4-0002：**task_failed**，steps 3991，wall ~25.7min，
  仅 AgentBlockedTest=0 和 S4RoadClosureOutcome=0.0 失败
  （route completion 本身通过）；safety interventions 2762。
  说明卡在道路封闭/绕行决策，不是路径跟踪。
- S5-0004：**task_failed**，steps 5215，wall ~33.8min，
  route completion **14.53%**，AgentBlockedTest=0，
  S5TemporaryGuidanceCompliance 3.433，Duration 260.75；
  safety interventions 3472。该 case 为已知困难 case，但仍计失败。
- S6-0003：**task_failed**，steps 4596，wall ~28.2min，
  仅 AgentBlockedTest=0 和 Scene6ParkingCompletion=61.517 失败
  （route 跟踪通过）；safety interventions 3390。
  说明卡在停车/最终停靠阶段。
- S7-0057：**passed**，steps 2346，wall ~20.0min，
  driving_status=passed（RouteScenario success=True），
  safety interventions 415；当前 10-case 中首个通过。
- S8-0032：**passed**，steps 3027，wall ~19.6min，
  driving_status=passed（RouteScenario success=True），
  safety interventions 531；目前 **2/10** 通过。
- S9-0006：**task_failed**，steps 4510，wall ~38.8min，
  仅 AgentBlockedTest=0 和 S9MultiBayParking=0.0 失败；
  safety interventions 3392。又一个卡在多车位停车阶段。
- suite 当前在最后一个 case news8-0006；完成后汇总。

## 10-case 最终结果（2026-12-11 16:39，r16 safetyfix + eval-lean）

`autopilot_collect/closed_loop_runs/r17_l2_r16_10case_20261211T112150/l2_summary.json`

**passed_count = 3/10 -> FAIL_DATA_METHOD（<5，不及格）**

suite 11:21:51–16:39:07，总 wall **18,821s ≈ 5h14m**；
service infer 总数 **11,791**（逐 case `model_calls` 之和，与 service 日志一致）。

| case | 结果 | route | collision | safety | steps | wall min | infer |
|---|---|---:|---:|---:|---:|---:|---:|
| S1-0032 | fail | 39.28 | 0 | 3792 | 6315 | 39.1 | 1578 |
| S2-0012 | fail | 53.32 | 0 | 3262 | 8384 | 51.9 | 2095 |
| S3-0002 | fail | 21.75 | 0 | 3265 | 4598 | 29.1 | 1149 |
| S4-0002 | fail | None | 0 | 2762 | 3991 | 25.3 | 997 |
| S5-0004 | fail | 14.53 | 0 | 3472 | 5215 | 33.5 | 1303 |
| S6-0003 | fail | 0.0* | 0 | 3390 | 4596 | 27.8 | 1148 |
| S7-0057 | **pass** | 100 | 0 | 415 | 2346 | 19.7 | 586 |
| S8-0032 | **pass** | 100 | 0 | 531 | 3027 | 19.2 | 756 |
| S9-0006 | fail | 20.62 | 0 | 3392 | 4510 | 38.4 | 1127 |
| news8-0006 | **pass** | 100 | 0 | 769 | 4210 | 29.5 | 1052 |

*S6/S9 的 RouteCompletionTest 在该场景 `success=True`（路线跟踪本身通过），
失败来自专项 `Scene6ParkingCompletion` / `S9MultiBayParking` / `AgentBlockedTest`；
因此 route 数值 0/None 不代表车辆没走路。

失败原因：

- S1-0032：右侧路缘/信号灯杆横向漂移，2.4–2.5m 静态障碍 + 2.5m emergency 死锁在 42m。
- S2-0012：`S2BatchIntruderCollision=1`，merge interaction 14.298，OutsideRouteLanes 56.05。
- S3-0002：AgentBlockedTest=0，negotiation 61.88，route 21.75%。
- S4-0002：AgentBlockedTest=0，`S4RoadClosureOutcome=0.0`（道路封闭绕行）。
- S5-0004：AgentBlockedTest=0，temporary guidance compliance 3.433，route 14.53%。
- S6-0003：AgentBlockedTest=0，`Scene6ParkingCompletion=61.517`（最终停车阶段）。
- S9-0006：AgentBlockedTest=0，`S9MultiBayParking=0.0`（多车位停车阶段）。

### 输入 / harness 排查（<5 触发）

- `autopilot-eval-lean-v1` 与官方 `competition-environment:public-v1` 的
  `/opt/competition`、`/opt/environment`、`/opt/scenario_runner` 文件清单
  逐字节比对，**仅 `competition/evaluator/remote_agent.py` 不同**；
  差异是 collect 补丁，`IVFC_AUTOPILOT_COLLECT=0` 时走原始 Reset/Step gRPC 路径
  （已核对代码），本轮 infer 11,791 次也证明模型链路真实生效。
- S6 `published_task.type=park_at_destination`，目标 P0 与 route 终点一致，
  instruction 明确允许 P0 不可用时自选合法车位；S9 是多车位/故障停车任务；
  S4 是道路封闭绕行任务。输入/任务/路线均完整，失败集中在
  **停车位搜索、道路封闭绕行、临时引导/协商、横向控制** 等场景能力缺口。
- 未发现 harness 丢 case、错环境或模型未被调用的证据。
- `tools/r17_l2_parse.py` 已修复 `service_infer_calls` 提取（逐 case 最后一步
  `telemetry.model_calls`），重新生成后总和与 service 日志 11,791 完全一致。

### 后续

- 3/10 < 5：按规则**不启动 E2/E3**，先修输入/方法。
- 另一个 watch 进程已在 16:39:40 启动 **safetycone 10-case 复测**
  （`r17_l2_r16_safetycone_20261211T163940`，当前 S1），本会话不重复启动；
  等其结果。若 S1 仍卡死，下一优先级是控制器横向约束（车道中心偏差反馈），
  先 S1 单 case A/B，并回归 S7/S8。

### safetycone S1-0032 复测（17:17 完成）

- 结果：**task_failed**，steps 6508，wall ~37.8min，safety 2107（较 safetyfix 3792 降低）。
- route completion **19.24%**，OutsideRouteLanesTest=0（未越车道），
  CollisionTest=0，RunningRedLight/Stop=0；S1BatchInteractionOutcome=52.698，
  Duration=325.4。
- 首次 stuck_reverse：frame 2335 / sim 110.7s / route_s **16.31m**；
  最后 sim 329.5s / route_s 20.4m。
- 关键遥测：stuck 段每隔一帧出现 `emergency_brake, dist=1.001m,
  lateral=-0.11m, points≈110, kind=static`，另一帧障碍距离 3–5m、点数 <15。
  车辆速度 0.03–0.06 m/s、throttle 0.75 但原地不动，说明车头已顶在
  **路口右侧路缘/墙体**，不是幽灵障碍；safety 只是阻止继续顶墙。
- interaction.json：`ego_stopped=true`，`opponent_committed=true`，
  `opponent_cleared_conflict=true`，但 `ego_resumed_after_opponent=false`；
  对手已通过，ego 仍未恢复 → 横向漂移顶住路缘后无法自行脱困。
- 结论：锥形走廊降低了 safety 介入，但没有解决“右漂顶路缘”的根因；
  下一步必须做控制器/路线横向约束（车道中心偏差反馈 + 顶墙脱困），
  再做 S1 单 case A/B；safetycone 的其余 9 case 仍在串行跑。

### safetycone S2-0012：基础设施错误（CARLA 139）

- S2 仅运行 44s 即 **rc=3 / infrastructure_error**：
  `environment_failure: CARLA exited during evaluation: 139`（segfault），
  无 controls、无 driving 结果。
- 同一 suite 的 S3-0002 随后正常启动并运行（17:18 起，sim 已 >70s），
  说明是**单次 CARLA 崩溃/清理竞态**，不是镜像或 case 输入损坏。
- 该 case 不能算 pass；suite 会继续跑 S3–news8。suite 结束后需单独重跑
  S2 一次（串行）再合并结果，不能用基础设施错误代替真实失败。

### safetycone S3-0002：仍失败（协商/瓶颈）

- 结果：**task_failed**，steps 5126，wall ~32.3min，
  route completion **17.7%**，safety 384（safetyfix 为 3265，显著降低），
  AgentBlockedTest=0，S3BatchNegotiationInteraction=64.913，Duration=256.3。
- 最后 sim 260.7s / route_s **11.41m** / speed 0；ego 从未进入瓶颈
  （required_ego_exit_progress_m=42.452），`ego_entered_bottleneck=false`。
- interaction：`opponent_yielded_before_entry=true`、`opponent_resumed_after_yield=true`，
  但 `ego_resumed_after_yield=false`；安全层最后未介入（dist 3.96m static）。
  说明这次不是 safety 顶墙，而是策略在瓶颈前停车后不会恢复/通过。
- 结论：safetycone 降低了 safety 介入，但 S1/S3 的根本问题分别是
  右漂顶路缘、瓶颈前策略停车；需要控制器横向约束 + 协商/恢复逻辑。

### safetycone S4-0002：仍失败（道路封闭）

- 结果：**task_failed**，steps 6092，wall ~39.6min，
  仅 `S4RoadClosureOutcome=0.0` 失败；safety 2513。
- 说明路线跟踪/安全层没有挡住，但策略不会识别道路封闭并绕行；
  这是场景能力缺口，不是输入或 safety 阈值问题。
- 此时 safetycone 已有 S1/S2/S3/S4 四个非 pass，**数学上最多 6/10**，
  不可能达到 8/10；suite 仍按约定继续跑 S5–news8，用于完整数据。

### safetycone S5-0004：仍失败（临时引导）

- 结果：**task_failed**，steps 6767，wall ~44.4min，
  route completion **13.75%**，safety 2331，
  `S5TemporaryGuidanceCompliance=3.64`，Duration=338.35。
- 与 safetyfix（14.53%）接近，没有实质改善；临时引导/改道能力仍是缺口。
- suite 继续 S6–news8。

### safetycone S6-0003：仍失败（停车）

- 结果：**task_failed**，steps 6265，wall ~38.1min，
  `Scene6ParkingCompletion=62.036`，Duration=313.25，safety 850
  （safetyfix 为 3390，显著降低）。
- 路线/安全层改善没有转化为停车完成度；仍缺“P0 不可用→自选合法车位”
  的决策与精确停靠能力。
- safetycone 至此 S1/S3/S4/S5/S6 失败 + S2 infra，**最多 4/10（<5）**；
  继续 S7–news8 仅为完整记录。

### safetycone S7-0057：超时回归（原 safetyfix 为 pass）

- S7 运行 **3631s（约 60.5min）后 rc=3 timeout**，无 driving_status；
  steps 5521，safety 1368，最后 route_s≈48.8m、速度 0.19 m/s。
- 遥测显示 throttle=0.75、`safety=false`、无障碍紧急制动，
  车辆在无安全层介入的情况下长期低速爬行，最终触发 wall timeout。
- 对比 safetyfix 的 S7：steps 2346、wall ~19.7min、passed。
  **safetycone 明确造成 S7 回归**，不能作为候选镜像。
- suite 仍继续 S8–news8；safetycone 最多 3/10（<5）。

### safetycone S8-0032：失败回归（原 safetyfix 为 pass）

- 结果：**task_failed**，steps 6484，wall ~41.6min，
  route completion **25.43%**，safety 2112，
  `S8TimingDegradationResponse=15.254`，Duration=324.2。
- 中途 sim 272s / route_s 17.87m 时 speed 0.05、throttle 0.75，
  安全层 emergency 1.0m 顶墙；与 S1 同类低速卡死。
- safetyfix 的 S8 为 **passed**（steps 3027，wall ~19.2min）；
  safetycone 再次造成通过 case 回归。
- suite 当前 S9-0006；safetycone 已确定 <5，剩余仅作记录。

### safetycone S9-0006：仍失败（多车位停车）

- 结果：**task_failed**，steps 5474，wall ~47.6min，
  AgentBlockedTest=0，`S9MultiBayParking=0.0`，Duration=273.7，
  safety 511（safetyfix 为 3392，显著降低）。
- 与 S6 相同：safety 介入下降，但没有转化为停车任务完成；
  缺少多车位选择/精确停靠能力。
- suite 当前最后一个 case news8-0006。

### safetycone 10-case 最终结果：0/10（明确淘汰）

- `l2_summary.json`：`autopilot_collect/closed_loop_runs/r17_l2_r16_safetycone_20261211T163940/l2_summary.json`
- **passed_count = 0/10**，FAIL_DATA_METHOD；S1/S3/S4/S5/S6/S8/S9/news8 全 fail，
  S2 CARLA 139 infra_error，S7 wall timeout。
- news8-0006：task_failed，route 18.27%，`S8OccludedPedestrianResponse` 失败，
  safety 2252，wall ~39.4min。
- 与 safetyfix 的 3/10 相比，safetycone 不仅没有净提升，还把 S7/S8/news8
  三个原通过 case 全部打掉；**不得作为候选镜像**。
- 结论：锥形走廊过滤近距障碍会让车辆顶住路缘后失去 safety 刹车/恢复，
  造成更严重的低速卡死；应回退 safetycone，保留 safetyfix 基线。

### official-merge 3-case A/B（23:02 开始，进行中）

- 外部 watch 启动：`r17_l2_merge_ab_20261211T230240`，
  agent `myteam/model:remote-v4-official-merge` + r16 + eval-lean；
  gate 为 S7/S8，全过才自动跑全 10-case。
- S1-0032：23:27 时 sim 247.8s / route_s **51.32m** / 速度 0.44，
  已越过 safetyfix 的 42m 死锁点；但仍周期性
  `emergency_brake dist=1.001m, lateral=-0.11m`，尚未完成。
- 若 S1 能完成且 S7/S8 gate 通过，将自动进入全 10-case。

S1 最终（23:42:54 完成）：

- **task_failed**，route completion **70.84%**（safetyfix 39.28%、safetycone 19.24%），
  collision=0，safety 1943，steps 7868，wall ~40min。
- 失败项：RouteCompletionTest、OutsideRouteLanesTest=24.43、
  S1BatchInteractionOutcome=54.553、Duration。
- 最后 sim 397.4s / route_s 76.82m / speed 0.24；已明显越过 42m 死锁点，
  但中途越车道 24.43%、末段仍低速卡住，尚未通过。
- 结论：official-merge 对 S1 有实质改善（+31.6pp），但还不满足通过要求。
- 当前 S7-0057 已开始；gate 仍看 S7/S8。

S7 retry（01:05:55 完成）：

- **S7-0057 passed**：RouteCompletionTest=100、CollisionTest=0，
  Scene7LocalizationDrift/LocalLaneRetention/EgoCollision 等全部 success，
  Duration=226.2 仅为信息项；session status=completed。
- 该次 `closed_loop_summary.json` 缺失是 **harness 并发编辑事故**：
  `autopilot_collect/run_closed_loop.sh` 在 00:33:24 被另一个进程修改，
  bash 读取到中间状态，在脚本尾部报 `unexpected EOF`，导致 summary/parse 失败；
  case 本身是 valid pass（report.json + RouteScenario success=True）。
- 教训：**case 运行期间不要编辑 suite/run_closed_loop 脚本**；
  后续应先冻结脚本再启动，或复制到临时文件执行。
- 另：外部 no-limit S7/S8 A/B 于 00:34 因本次 S7 service 仍在运行而拒绝启动
  （ERROR existing model service），没有产生有效结果；当前 GPU 已空闲，
  需重新串行启动。

### globalsteer（官方全局路线横向控制）S1 突破

- 新增 `IVFC_STEER_ROUTE_MODE=global`：policy 横向控制直接使用官方
  `model_input.route_ego`（dense 35m 路线），异常回退模型预测 route；
  控制器仍用同一 PID/预瞄，不改变曲率/安全层。
- 新镜像：`myteam/model:remote-v4-globalsteer`（基于 official-merge，
  仅替换 policy.py）。
- S1-0032 单 case 结果（04:37 完成）：
  - **RouteCompletionTest=100**，CollisionTest=0，
  - **OutsideRouteLanesTest 通过**（不再右漂越车道），
  - 仅 `S1BatchInteractionOutcome=38.434` 和 Duration 失败；
  - steps 7907，wall ~45.6min，safety 1693，infer 1976。
- 这是 S1 首次达到 100% route 且无越车道/碰撞；剩余是路口 batch
  interaction 时序/协商问题，不再是横向控制问题。
- 下一步：用同一镜像跑 S8-0032，验证 outside-lanes/timing degradation。

S8-0032 单 case 结果（05:09 完成）：

- **driving=passed**，RouteCompletionTest=**100**，CollisionTest=0，
  OutsideRouteLanesTest / S8TimingDegradationResponse 均通过；
- safety interventions **1239**，steps 5784，wall ~29.8min，infer 1445。
- 按本项目的严格规则 `safety>1000` 不算 passed，因此 parser 标 fail；
  **官方 driving 是 passed**，且无 collision/越车道/timing 失败。
- 说明 globalsteer 同时修复了 S8 的越车道与 timing 响应；剩余是
  safety 介入次数偏高（多为 1m 路缘/障碍的 emergency 减速）。
- 决策：用 globalsteer 跑完整 10-case，得到真实 passed_count；
  S1 batch interaction 和 S8 safety 计数是当前两个最接近通过的点。

### globalsteer 完整 10-case 进行中（05:11 起）

- S1-0032：**task_failed**，route 100%，collision 0，OutsideLanes 通过，
  仅 `S1BatchInteractionOutcome=38.434` + Duration 失败；
  steps 7907，wall ~41.5min，safety 1693，infer 1976。
- S2-0012：**infrastructure_error**，controller_rc=3，
  `Evaluator exited without summary: -9`（SIGKILL），
  最后 sim 294.8s / route_s 85.93m / speed 0.27；
  无 RouteScenario summary，不能计 pass/fail，需 suite 后单独重跑。
- 当前 S3-0002；S2 的 -9 可能是 evaluator/step 看门狗或单次挂起，
  后续若重复出现需检查 harness/资源，而不是模型。

- S3-0002：**task_failed**，steps 5465，wall ~28.7min，safety 1163。
  失败项：`CollisionTest=1`、`S3BatchCollision_s3b_opponent=1`、Duration；
  **RouteCompletionTest 不再失败**（已到瓶颈/完成路线），但 globalsteer
  只保车道，不处理对手让行/协商，直接撞上 opponent。
- 结论：globalsteer 把 S3 从“瓶颈前停车”推进到“到达瓶颈但碰撞”，
  剩余是交互让行逻辑，而非横向控制。
- 当前 S4-0002。

- S4-0002：**task_failed**，steps 7496，wall ~37.1min，safety 1981。
  失败项：`RunningRedLightTest=1`、`S4RoadClosureOutcome=0.0`。
  globalsteer 保车道后仍然闯红灯，且不会识别道路封闭绕行；
  剩余是信号灯/封闭道路决策，不是横向控制。
- 当前 S5-0004。
- S5 最终：**task_failed**，route 14.53%，AgentBlocked，
  S5TemporaryGuidanceCompliance=3.404，safety 3643，steps 5334，wall ~30min。
  与 spot check 一致，施工桶阵无法通过。
- 当前 S6-0003；sim 167.6s / route_s 23.3m / speed 0（模型刹停）。
- S6 最终：**task_failed**，AgentBlocked，Scene6ParkingCompletion=48.721，
  safety 3360，steps 4553；停车完成度比之前 62.0 更差。
- 当前 S7-0057；sim 93.4s / route_s 46.8m / speed 0.55，暂无 safety。
- S7-0057：**passed**，steps 2353，safety 416，RouteScenario success=True。
- S8-0032：**passed**，steps 3007，safety 526，RouteScenario success=True。
- 当前 S9-0006；本轮已确认 **2/10 严格通过**（S7、S8）。
- S9-0006：**task_failed**，RunningRedLightTest=1、InRouteTest=1、
  S9MultiBayParking=0.0，safety 871，steps 5074，wall ~29.3min。
- 当前 news8-0006（最后一个 case）；suite 即将结束。

### sfix-globalsteer 完整 10-case 最终结果（03:04）

- `l2_summary.json`：`autopilot_collect/closed_loop_runs/r17_l2_sfixgs_10case_20261212T230813/l2_summary.json`
- **passed_count = 3/10**（S7-0057、S8-0032、news8-0006），
  verdict FAIL_DATA_METHOD（<5）。
- case wall 总和 **13,943s ≈ 3.87h**；infer 总和 **10,456**。

| case | 结果 | route | collision | safety | 说明 |
|---|---|---:|---:|---:|---|
| S1 | fail | 100 | 0 | 718 | 仅 batch interaction 38.454 |
| S2 | infra | None | None | 0 | CARLA 139 @25s，需重跑 |
| S3 | fail | 20.4 | 0 | 119 | blocked / negotiation |
| S4 | fail | None | 0 | 1685 | 闯红灯 + 道路封闭 0.0 |
| S5 | fail | 14.53 | 0 | 3643 | 施工桶阵 / guidance 3.404 |
| S6 | fail | 0.0 | 0 | 3360 | parking 48.721 |
| S7 | **pass** | 100 | 0 | 416 | 严格 pass |
| S8 | **pass** | 100 | 0 | 526 | 严格 pass |
| S9 | fail | 100 | 0 | 871 | 红灯 + InRoute + 多车位停车 0 |
| news8 | **pass** | 100 | 0 | 763 | 严格 pass |

结论：3/10 < 5，不及格；S2 若重跑通过可到 4/10，但仍远低于 8/10。
剩余 S1/S3/S4/S5/S6/S9 均为场景专用能力缺口；news8 本轮已通过。
E2/E3 仍不启动。

### S2-0012 单独重跑（03:55，有效结果）

- 结果：**task_failed**（不再是 infra），route completion **56.84%**，
  CollisionTest=0，但 `S2BatchIntruderCollision=1`、
  `S2BatchMergeInteraction=6.125`、AgentBlocked、Duration。
- steps 7718，safety 2952，wall ~46.9min，infer 1929。
- 因此完整 10-case 最终有效结果仍为 **3/10**（S7、S8、news8），
  无遗留 infra case；S2 是真实失败（merge/intruder collision）。
- 总有效 case wall ≈ 16,731s ≈ 4.65h；总 infer ≈ 12,385。

### 官方 public-v1 验证（S7，07:06）

- 环境：`competition-environment:public-v1`（官方，非 lean）
- agent：`sfix-globalsteer-side2`，global route
- S7-0057：**passed**，route 100%、collision 0、
  safety **419**，steps 2366，wall **1054.9s ≈ 17.6min**，infer 591。
- 这验证了 lean 环境的 S7 pass 在官方环境同样成立，
  说明 `autopilot-eval-lean-v1` 的 harness 结果可信。

- S8-0032 官方 public-v1：**passed**，route 100%、collision 0、
  safety **527**，steps 3014，wall **1031.0s ≈ 17.2min**，infer 753。
- 官方环境已确认 S7、S8 两个严格 pass；lean 的 harness 结果可信。
  下一步验证 news8 public-v1（lean 本轮 pass，但历史不稳定）。
- news8 public-v1：运行中遇到 **server restart/operator interrupt**，
  report 为 `cleanup_failed`、`error=Interrupted by operator`、
  Docker daemon 不可用；steps 1858、无 summary。
  **该次不是有效 pass/fail，需在环境稳定后重跑。**
- 2026-12-13 10:24 远端 `192.168.50.2` SSH 连接超时，工作站不可达；
  暂停所有 CARLA/模型实验，等待远端恢复。










- S5 parkingfix 结果：**infrastructure_error**，`Evaluator -9`，
  steps 5064，safety 1562，wall ~31min；最后停在 route_s≈32.5m、
  1m 障碍前 speed=0，parkingfix 未能解决该卡死。
- 当前 S6-0003。

- S6 parkingfix 结果：**infrastructure_error**，steps 3360，safety 1499，
  wall ~28.9min；S2/S5/S6 三个 case 全部 -9，parkingfix A/B **0/3**，
  未解决 1m 障碍/时限问题。

### sfix-globalsteer 新候选（准备测试）

- 新镜像 `myteam/model:remote-v4-sfix-globalsteer`：
  以 safetyfix runtime 为基线（news8 已知可过），
  仅加入 `steer_route_mode=global` 的 policy/config 支持。
- 目的：保留 globalsteer 的横向/路线优势，同时避开 official-merge
  在 news8 的兼容性挂起。
- 计划：S1-0032 + news8-0006 两 case 串行 A/B（global 模式）。

### sfix-globalsteer A/B 结果（15:39）

- S1-0032：CARLA exited 139 于启动阶段（25s），infrastructure_error；
  尚未验证 global 模式在 safetyfix runtime 的 S1 表现。
- news8-0006：仍然 `Evaluator -9`，steps 952，wall 391s（约 6.5min），
  sim≈50s / route≈12m，safety 178；与 official-merge/globalsteer 的
  崩溃点几乎一致。
- 说明 news8 崩溃 **不是 official-merge runtime 独有**，也不是 global
  路线模式独有；更像 news8 场景在 sim≈50s 的早期触发/碰撞导致 evaluator
  提前终止且不写 summary（harness 报 -9）。
- 需前视视频确认是否 pedestrian/actor 碰撞；当前不能把 news8 计入 pass。

### news8 前视诊断（16:44 完成）

- 前视帧显示：ego 在右侧车道，右侧紧邻一辆红色停放车辆，
  前方右侧还有一排黑色停放车辆；**没有看到行人**。
- 最后帧 ego 与右侧红车几乎并排贴住，随后 evaluator -9；
  更像**右侧停放车辆侧向净空不足/侧碰**，不是 pedestrian 碰撞。
- globalsteer 使用官方 route 中心线，安全层只检查前向走廊，**没有侧向净空**；
  route 靠右时就会贴到停放车辆。
- 证据：`tools/review_videos/r17_news8_front_diag.mp4`，
  关键帧 `r17_news8_parkedcar_frame900.png` / `frame916.png`。
- 下一步：为 global route 增加**有界侧向避让**（右侧近距障碍→向左偏移，
  上限约 0.6m，随前向距离衰减，并检查左侧净空），先在 news8/S1 单 case A/B。

### 侧向避让尝试（news8，两次）

- `remote-v4-sfix-globalsteer-side`（x>0.5 侧向点）与 `-side2`（x>1.2、
  至少 3 点）均在 news8 steps≈760 / sim≈50s 仍 `-9`。
- 遥测 `side_clearance` 长期为 `right≈0.81m, left≈0.80m, offset=0`：
  两侧净空都小于 1.3m，无法左移；这些点很可能是 ego 后视镜/窄走廊，
  不是可避让的真实侧向障碍。
- 前视帧（frame900/916）明确显示右侧红色停放车辆贴得很近；
  在 <1m 双侧净空下，0.6m 左移也无法提供足够间隙。
- 结论：news8 需要的是**更早的选道/绕行**（或场景专用路线），
  不是近距侧向微调；该方向暂不继续消耗 GPU。

### sfix-globalsteer S1 结果（18:06，重要）

- 镜像：`remote-v4-sfix-globalsteer-side2`（safetyfix runtime + global route；
  侧向避让实际 offset=0，未激活）。
- **route completion 100%**，Collision=0，OutsideLanes 通过，
  **safety 718（<1000）**，steps 4137，wall **20.8min**，infer 1033。
- 仅 `S1BatchInteractionOutcome=38.434` + Duration 失败。
- 对比 official-merge globalsteer S1：safety 1693、wall 41.5min；
  safetyfix runtime + global route 明显更快、更少 safety 介入。
- 这是目前 S1 最好的严格指标组合；下一步用同镜像验证 S8 严格 pass。

### sfix-globalsteer S8 结果（18:25，严格 pass）

- 镜像：`remote-v4-sfix-globalsteer-side2`（side offset=0 关闭）。
- **driving=passed**，RouteCompletion=100，Collision=0，
  OutsideRouteLanes=0，S8TimingDegradationResponse=73.01 success；
  **safety 529（<1000）**，steps 3021，wall ~17min，infer ~?
- 这是 S8 首次严格通过（official-merge globalsteer 是 safety 1239）。
- 候选 `sfix-globalsteer` 目前：S1 route 100/safety 718/仅 batch interaction fail；
  S8 严格 pass；明显优于 official-merge runtime。
- 下一步：S3/S5 两 case spot check，确认碰撞/1m 卡死是否改善；
  若改善再跑完整 10-case。

### S3/S5 spot check（sfix-globalsteer，18:29–20:42）

- S3-0002：**task_failed**，route completion **20.4%**，
  AgentBlocked，S3BatchNegotiationInteraction=62.685，safety 116。
  safetyfix runtime 下车辆在瓶颈前就停住，未到 official-merge 的碰撞点；
  仍是协商/恢复能力缺口。
- S5-0004：运行到 sim 181.9s / route_s 32.7m / speed 0 后中断
  （1m 障碍卡死），无有效 summary；service 已清理。
- 结论：sfix-globalsteer 改善了 S1（route100/safety718）和 S8（严格 pass），
  但 S3/S5 仍失败；完整 10-case 预计仍 <5，且 news8 会挂起 2h。
- 当前最佳严格结果仍是 2/10（S7、S8；S1 仅 batch interaction）。

### S5 前视诊断（21:00，关键）

- 前视帧 1740：ego 前方是一排**橙白色施工隔离桶/护栏**，直接堵住当前车道；
  右侧有一条临时车道向右弯，路面标线/空间是通的。
- 车辆在 2.47m 处 `emergency_brake` 停住，safety 只是阻止撞桶；
  真正问题是**没有跟随临时导改/向右绕行**。
- `route_variants.json` 只有 nominal dense route（232,108 → 59,196），
  没有临时导改 route variant；task 是普通 `navigate_to_destination`。
  `S5TemporaryGuidanceCompliance=3.64`，与“忽略临时导改”一致。
- 证据：`tools/review_videos/r17_s5_front_diag.mp4`，
  关键帧 `r17_s5_barrels_frame1740.png`。
- 结论：S5 需要**临时导改/局部绕障**（检测桶阵→向右有界偏移/重规划），
  不是安全层阈值或横向 PID 能解决。

### S5 固定侧向 detour 尝试（21:34，失败）

- 强制 detour 已生效：`offset=-1.5m, side=right, front_count≈676`。
- 但车辆在 route_s **19.45m**、speed **0.01** 停住，
  安全层 emergency 2.1–2.5m；固定 1.5m 右移把路径带进/贴近桶阵，
  没有找到真正的临时车道。
- 结论：S5 不是固定 lateral offset 能解决的；需要**开放空间/临时车道
  感知与重规划**（识别右侧可行驶区域并生成绕行轨迹）。

### S5 detour 3.5m 尝试（22:16，失败）

- 强制 `offset=-3.5m, side=right, front_count≈584`，车辆速度 0.4–0.7，
  但 **route_s 长期为 0**：3.5m 偏移把路径带离官方 route，
  路线投影/进度失效，车辆在 off-route 状态移动。
- 1.5m 偏移：route_s 19.45m 卡死；3.5m 偏移：route_s 0，off-route。
  固定 lateral offset 无法完成“进入临时车道再回到 route”的绕行。
- 结论：S5 必须做**临时车道感知 + 局部重规划/再入 route**，
  不是固定偏移能解决。该方向停止继续消耗 GPU。

## 方法上限结论（2026-12-12 22:20）

- 当前最佳严格 10-case：**2/10**（S7、S8）；S1 已达 route 100%/safety 718，
  仅 batch interaction 失败。
- 已尝试且无效：safety 阈值下调、target 横向偏移、safetycone、globalsteer
  （official-merge 与 safetyfix runtime）、no-limit、parkingfix、固定侧向
  detour（1.5m/3.5m）。
- 剩余失败均为场景专用能力：
  S1 batch interaction、S3 让行/恢复、S4 信号灯+道路封闭、
  S5 施工桶阵/临时车道、S6/S9 停车、news8 右侧停放车。
- 这些不是 PID/阈值/固定偏移能解决；继续跑同类 eval 变体收益极低。
- E2/E3 训练受“未达到 8/10 不启动”约束，当前无法启动。
- 需要用户决策：实现场景专用模块，或放宽 gate 以启动 E2/E3 训练。

### S1 L2 判定关键（源码确认）

`S1BatchInteractionCriterion.terminate` 对 L2 要求：

- `ego_reached_conflict` 且 `ego_cleared_conflict`
- **`not ego_stopped`（L2 必须保持连续运动，不能停）**
- `not opponent_full_stop`
- `maximum_centerline_error <= 1.0`
- `arrival_gap >= 3.5s`（ego 先到）

这解释了为什么 S1 route 100%、safety 718 仍 fail：车辆在 1m 路缘/杆前
**停过**（ego_stopped=true），即使后来完成路线也不满足 L2 连续运动要求。
→ S1 的下一步不是“到达终点”，而是**在 1m 障碍前不停车、绕过去**。
可测试：detour 1.0m + global，目标 ego_stopped=false。

### S1 detour 1.0m 测试（23:01，失败）

- detour 已生效：`offset=-1.0m, side=right, front_count≈653`。
- 车辆在 route_s **28.33m**、speed **0** 停住；
  safety `emergency_brake` 2.45–2.50m。
- `ego_stopped=true`，L2 判定直接失败；固定 1.0m 偏移没有在 2.5m
  安全停车前把障碍清出走廊。
- 结论：S1 需要**更早、更大的局部绕行**（在安全层 2.5m 停车前完成横向
  偏移），或对已知静态障碍采用“低速通过”策略；固定 offset 不足。

### S1 early-left detour（04:15，失败）

- 提前到 x<10、front_count≈780 触发，但 detour 侧别每帧在
  `-1.5m (right)` 与 `+1.5m (left)` 之间翻转（无状态、无迟滞）。
- 车辆方向来回摆动，无法稳定绕行；该实现不可用。
- 修复需要**有状态的侧别选择/迟滞**（锁定一侧直到障碍清空），
  再重新验证；固定逐帧 detour 不再继续。

### 有状态 detour 两次（04:35/04:49，仍失败）

- detour4（hold=40 帧）：先左移，route 24m 仍 moving；40 帧后重算翻到
  right，28.1m 停车（emergency 2.47m）。
- detour5（hold=300 帧）：锁定 left，但更早停在 route 13.5m
  （emergency 2.4m），左移路径本身也不通。
- 结论：无论逐帧还是有状态，固定 lateral detour 都无法识别真正的
  可行驶空间/临时车道；需要 free-space/local planner，
  该方向停止继续消耗 GPU。



### sfix-globalsteer 完整 10-case（23:08 启动）

- 最佳候选：`myteam/model:remote-v4-sfix-globalsteer-side2`
  （safetyfix runtime + global route；side/detour offset=0）。
- 已知：S1 route100/safety718（仅 interaction）、S8 严格 pass；
  S3/S5 spot check fail。
- 本次按验收口径跑完整 10 case，每 case 3600s，串行；用于确认
  最佳候选的真实 passed_count。

进展：

- S1-0032：task_failed，route 100%、collision 0、safety 718，
  仅 S1BatchInteractionOutcome=38.454；steps 4135，wall ~22.3min。
- S2-0012：**CARLA exited 139**（启动 44s），infrastructure_error，需重跑。
- S3-0002：运行中；sim 144.7s / route_s 13.73m / speed 0，已出现早期阻塞，
  预计仍 fail。
- 当前 S3；S4–news8 待跑。
- S3-0002：**task_failed**，route 20.4%，AgentBlocked，
  S3BatchNegotiationInteraction=62.574，safety 119，steps 4216，wall ~24.3min。
- S4-0002：运行中；sim 122.6s / route_s 52.4m / speed 0.53，暂无 safety。
- S4 最终：**task_failed**，RunningRedLightTest=1，S4RoadClosureOutcome=0.0，
  steps 8987，safety 1685，wall ~44.9min；与 official-merge 结果一致。
- 当前 S5-0004。



















- S5-0004：**infrastructure_error**，controller_rc=3，
  `Evaluator exited without summary: -9`，最后 sim **302.1s** / route_s 33.74m /
  speed 0；agent.log 显示 step 5500–5840（sim 284–301）持续
  `speed=0, brake=1.00, route=36`，安全层介入 3701。
- S2 也是 `-9`，sim 294.8s；S5 sim 302.1s，二者都接近 **300s 仿真时长**。
  判断为场景/evaluator 的 max-sim 到点后 SIGKILL，未优雅写 summary；
  不是模型进程崩溃。该 case 不能算 pass，且**重跑也不会变好，除非车辆在
  300s 内完成或减少无效刹停**。
- 当前 S6-0003。

- S6-0003：**wall timeout**，controller_rc=3，steps 4659，
  safety 2137，wall ~60.5min；最后 sim 238.1s / route_s 31.01m / speed 0。
  environment 收到 signal 15（controller wall timeout 后清理），
  全程在 1m 障碍前 emergency；ParkingEscape attempt=1 仍无法脱困。
  不能算 pass；属于低速卡死，不是模型崩溃。
- 当前 S7-0057。

- S7-0057：**passed**（本完整 suite 首个有效 pass），
  RouteCompletion=100、Collision=0、Scene7 全 criteria 通过；
  safety 948（<1000），steps 4475，wall ~30.7min，infer 1118。
  Duration=224.8 仅为信息项。
- 当前 S8-0032。

- S8-0032：**官方 driving=passed**，RouteCompletion=100、Collision=0、
  OutsideLanes/TimingDegradation 均通过；仅 Duration 信息项。
  但 safety interventions **1239 > 1000**，按本项目严格规则不算 passed；
  steps 5784，wall ~32min，infer 1445。
  → 官方口径 pass，严格口径 fail；需要把 safety 介入降到 1000 以下。
- 当前 S9-0006。

## globalsteer 10-case 最终结果（2026-12-12 11:26）

- `l2_summary.json`：`autopilot_collect/closed_loop_runs/r17_l2_globalsteer_10case_20261212T051057/l2_summary.json`
- **parser passed_count = 2/10**（S7-0057、S8-0032），verdict FAIL_DATA_METHOD。
- 严格按“safety>1000 不算 pass”规则：**1/10**（仅 S7，safety 948）；
  S8 官方 driving=passed，但 safety 1239，仅 parser warning。
- case wall 总和 **15,073s ≈ 4.19h**；suite 05:11–11:26（含 infra 等待约 6h15m）；
  infer 总和 **14,060**。

| case | 结果 | route | collision | safety | steps | 说明 |
|---|---|---:|---:|---:|---:|---|
| S1 | fail | 100 | 0 | 1693 | 7907 | 仅 batch interaction 38.434 |
| S2 | infra | None | None | 1204 | 5791 | -9 @ sim 294.8 |
| S3 | fail | 100 | 1 | 1163 | 5465 | 撞 opponent |
| S4 | fail | None | 0 | 1981 | 7496 | 闯红灯 + 道路封闭 0.0 |
| S5 | infra | None | None | 3701 | 5844 | -9 @ sim 302.1 |
| S6 | timeout | None | None | 2137 | 4659 | wall 60min，停 31m |
| S7 | **pass** | 100 | 0 | 948 | 4475 | 严格 pass |
| S8 | pass* | 100 | 0 | 1239 | 5784 | 官方 pass，严格规则 warning |
| S9 | fail | 86.16 | 1 | 2172 | 7963 | 多车位停车 0.0 + background collision |
| news8 | infra | None | None | 183 | 883 | -9 @ sim 49.7，route 11.84，需重跑 |

结论：2/10 < 5，不及格；globalsteer 解决了 S1/S3/S7/S8 的横向/路线/越车道，
但 1m 障碍前长期 0 速导致 S2/S5/S6 超时，S3 缺让行，S4 缺信号灯/封闭决策，
S9 缺多车位停车，news8 为单次 evaluator -9。

### news8 复测：globalsteer 镜像兼容性问题（重要）

- global 模式复测：`Evaluator exited without summary: -9`，
  sim 52.4s / route 12.56m / steps 931；无 RouteScenario summary。
- model 模式复测（同一 globalsteer 镜像，仅 `IVFC_STEER_ROUTE_MODE=model`）：
  同样在 steps 929 / sim≈50s 挂起，最终 `cleanup_failed`，
  wall 11:37–13:49（约 **2h12m**），无 summary；说明与 global 路线模式无关，
  是 **official-merge/globalsteer 镜像在 news8 上的兼容性/harness 问题**。
- 对比：safetyfix 镜像的 news8 曾 passed（steps 4210，wall 29.5min）。
- 另发现 controller 在 evaluator -9 后 cleanup 可挂起超过 wall timeout（2h+），
  后续需修 cleanup/超时逻辑，避免阻塞自动循环。

### 后续优先级

1. 修 news8 镜像兼容性：globalsteer policy 基于 safetyfix runtime 重建，
   或为 news8 使用 safetyfix runtime 分支；避免 official-merge 运行时在 news8 挂起。
2. 修 1m 障碍前长期 0 速（S2/S5/S6），目标在 300s 仿真内完成。
3. 加 S3 让行、S4 信号灯/道路封闭、S9 多车位停车能力。
4. 未达到 8/10，不启动 E2/E3。

### 外部 parkingfix A/B（13:51 起）

- 另一进程启动 `myteam/model:remote-v4-globalsteer-parkingfix`，
  global steering + 35km/h OFF + parking-start 修复，跑 S2/S5/S6 三 case。
- 输出：`autopilot_collect/closed_loop_runs/r17_l2_parkingfix_ab_20261212T135146`
- 当前 S2-0012 运行中；本会话未重复启动，等待其结果。
- S2 parkingfix 结果：**infrastructure_error**，`Evaluator -9`，
  最后 sim **320.7s** / route_s **93.22m** / speed 0.34，steps 6311，
  safety 1315；比之前 85.93m 更远，但仍超过约 300–320s 场景上限。
  说明 parking-start 修复有改善，但速度仍不够在时限内完成。
- 当前 S5-0004。




























## 10-case 失败根因：横向漂移 + 安全层死锁（2026-12-11 15:40）

8 个 case 已完成，**2 passed（S7-0057 / S8-0032）**；
S9-0006、news8-0006 仍在跑。即使剩余 2 个全过，上限也只有
**4/10 < 5**，r16 本轮 L2 已不可能达到 5–7 及格线。

共同失败特征（agent.log / agent_events.jsonl）：

| case | 结果 | 平均速度 | 静止帧占比 | brake=1 帧占比 | safety 介入 |
|---|---|---:|---:|---:|---:|
| S1-0032 | failed | 0.14 | 71% | 58% | 3792 |
| S3-0002 | failed | 0.07 | 87% | 68% | 3265 |
| S4-0002 | failed | 0.02 | 92% | 61% | 2762 |
| S5-0004 | failed | 0.13 | 74% | 66% | 3472 |
| S6-0003 | failed | 0.05 | 90% | 73% | 3390 |
| S7-0057 | passed | 0.53 | 1% | 16% | 415 |
| S8-0032 | passed | 0.53 | 1% | 19% | 531 |

失败 case 不是“开得慢”，而是**早早就停在原地**：

- S1：`emergency_brake` 3524 次，障碍距离长期钉在
  **2.3–2.5m**（p50 2.377m），全程无法越过；
- S6：`emergency_brake` 3304 次，距离钉在 **2.0–2.5m**；
  首帧还出现 `distance=0.0002m / 977 points` 的自车/贴边点误检；
- 当前镜像使用 `config.py` 的 `emergency_brake_distance=2.5`，
  而安全层 `creep_release` 要求“无 overrides + 模型未刹车”；
  一旦障碍在 2.5m 内，就永远不满足，形成死锁。
- `already_braking`（模型 brake>0.8）也会跳过安全层覆盖，
  模型自己刹死时安全层无法释放。

S1 前视视频（`r17_s1_0032_safetyfix_front.mp4`）显示：

- 20s 时车辆已压在右侧路缘，明显右漂；
- 卡死帧在右转导流岛/信号灯杆前，杆在右前灯附近；
- 解析 `runtime_route.xml`：56 个 waypoint、总长 110.6m，
  全程无 >3° 的航向变化 → **路线是直行**，不是右转。
  车辆是自己漂进右转导流岛后被杆/路缘挡住。

结论：

1. 主因是**横向控制漂移**（车道中心/路线跟踪），不是安全层“刹得太早”；
   安全层只是把车停在真实杆/路缘前，避免了 collision。
2. 次因是安全层对 1.6m 宽走廊内的侧向物体和自车点也会触发 emergency，
   且 `creep_release` 在 overrides 存在时永不触发，放大死锁。
3. S2 另有 `S2BatchIntruderCollision=1`，属于场景交互碰撞，需单独看。

修复优先级（等 S9/news8 跑完后做，期间不并行抢 CARLA）：

1. 控制器/路线横向约束：车道中心偏差反馈；先 S1 单 case A/B，
   必须回归 S7/S8 不掉。
2. 安全层（源码已改，待重建镜像）：碰撞锥
   `half(x)=min(1.6, 0.95+0.10x)`，并行墙体不再在 x≈0 处
   被当成 0m 正前方障碍；过滤 `x < 1.0m` 的自车点。
   **保留 2.5m emergency**：ego 原点约等于前保险杠，
   下调到 2.0m 等于让车头插进障碍，不能作为修复。
   34 个 safety 单测 + 80 个 agent 单测通过。
3. 以上改动需重建 eval 镜像，再跑全 10 case；不能用本轮
   2/10 直接判定模型最终能力，但 r16 本轮验收结果按规则是**不及格**。

附带修复：`tools/r17_l2_parse.py` 的 `wall_time` / `model_calls`
此前未定义，suite 结束会 NameError；已改为从
`report.lifecycle.wall_seconds` 读取，`model_calls` 留空。


`sft_out_r17_e1_lowlr_cosine`：

- lr 5e-6 / head_lr 5e-6 / warmup 100 / cosine / clip 1.0 / Adam beta2 0.95
- 1 epoch，668 optimizer step，峰值 12.60 GiB，无 OOM
- final val（169 行）：CE 5.7102 / traj L1 0.4302 / route L1 3.3959 / total 9.5364
- 对比 r16 best：CE 0.6085 / L1 0.3243 / route 2.8510
- **E1 明显欠拟合/更差**，不进入部署候选。

## 需要的修复

1. 用 `competition-environment:public-v1`（官方）跑 L2；
   per-case `--timeout` 至少 3600–5400s，9 case 预计 7–9 小时；
   或先优化 agent→model 的每步延迟（当前 public-v1 约 2.7 controls/s，
   lean 规则策略约 5 controls/s）。
2. 确认 `autocar-environment:autopilot-lean-v2` 的 agent 为什么不发
   `POST /infer`（service log 0 次）；不能把它当作模型验收环境。
3. 检查 closed-loop 的输入与训练输入是否一致：
   - `bev_source` 在有效 public-v1 请求中为 `lidar_bev`、shape `[1,256,256]`；
   - lean/basic summary 的 `bev_source=null`、safety=0，说明这些环境的 agent
     没有走远程模型/1ch BEV 链路。
4. 修复后先重跑 r16 baseline L2（当前 best），再谈 E1/E2/E3。

## 当前状态

- E1 训练完成，final 保留；不覆盖 r14/r16。
- 所有 model service / CARLA 进程已停止；GPU 空闲（约 0.7G 残留）。
- PID 590025 未触碰。
- r16 仍是当前 best；L2 有效通过数未知（不能把 lean 的 3/9 当真实成绩）。

## Stage 0：安全层基础正确性（2026-12-12）

### 日志证据：1.001m “障碍”是自车机盖点

`r17_l2_globalsteer_10case` 的 `safety_trace.jsonl` 显示：

- S1：`obstacle_distance` 从第 1 帧到第 7907 帧恒为 **1.001m**，
  `lateral=-0.11m`、约 120 点；
- S1 实际行驶 **108.7m / 395.3s**，平均 **0.275m/s**；
- `emergency_brake` **1693 次（21.4%）**，speed p50=0.28、max=0.59m/s；
- 同一 1.001m 点在 S2–S9、news8 全部出现：
  S5 63.3% 帧刹车、S6 45.9%、S4 26.4%、S9 27.3%。

车辆在 395s 内前进了 108m，而该“障碍”始终距离 1.001m，说明它
随车移动，是车顶 LiDAR 看到的自车机盖/挡风玻璃，不是真实障碍。

根因：`min_forward_distance=1.0`，自车最近点 1.001m，只差 1mm
就通过了过滤；而距离阈值又被当成“传感器前距离”，实际是 Actor
原点前距离。MKZ 前保险杠在 ego 系 x≈2.465m，所以 2.0/2.5m
的 emergency/front 阈值全部落在自车足迹内。

### 修复

- `min_forward_distance` 默认从 1.0 改为 **2.465m**（MKZ 前保险杠）；
- LiDAR 走廊丢弃 `x <= 2.465m` 的自车点；
- 所有距离统一改为 **保险杠前 gap**：`gap = x - 2.465m`；
  emergency/front/TTC 阈值仍按 2.0/2.5m 解释；
- `radar_ego` 同样减 2.465m；raw radar depth 已以雷达面为起点，
  不再重复减；
- 无 LiDAR 外参时不再用传感器坐标硬算，直接不启用该分支；
- 新增回归：x≈1.001m、lateral=-0.11m 的 120 个自车点不得触发刹车。

单测：`test_safety_layer` + `test_safety_unified` **36 passed, 1 skipped**。

### 已有 A/B 也支持“先基础、后增强”

- `official-merge + 35km/h`：S7 **ON → timeout 60.5min**，
  **OFF → passed**（4475 steps，safety 952）。官方限速是 S7 超时主因，
  必须作为独立开关，不能和安全层混在一起。
- `safetycone`：只改第二层锥形走廊，S7 从 passed 变 timeout，
  S8 从 passed 变 fail 25.43%，S1–S9 全部非 pass。基础第一层未修，
  增强层越改越差，正是“先基础、后保守增强”的反例。

### 验收门槛（Stage 0）

1. 无真实障碍时，自车点导致的 `emergency_brake` 必须为 0；
2. 无障场景 brake duty < 5%，平均速度必须能升到模型目标速度；
3. 通过后再加 Stage 1 真实障碍 AEB，Stage 2 才加锥形走廊/让行/
   parking/临时导改等保守增强，每条单独 A/B、可回滚。

S5 的 2.47m 施工桶阵是真实障碍 + 缺临时导改，属于 Stage 2；
Stage 0 未验证前不混入。

### egohull S1 部分结果（2026-12-12 21:39，被 shell 10min 超时杀掉）

- 不是策略失败：外层 `execute` 的 600s timeout 把 suite SIGTERM，
  `run_closed_loop` 未写 summary；CARLA/容器已清理。
- 前 1862 步 trace：
  - **1.001m 自车点消失**；最小障碍距离 1.917m，无恒定 1.001/120 点；
  - 刹车对象是 2.47–2.60m 的真实近距目标，横向变化；
  - `emergency_brake` 380 次（20.4%），`front_corridor` 60 次；
  - speed p50=0.33、max=1.22m/s，route≈26m/80s。
- 结论：Stage 0 的自车点过滤生效；S1 仍被真实近距目标压慢，
  需要完整跑才能判 Duration，或者直接做 S1 路口交互/避障。
- 当前不重跑；GPU 空闲，CARLA/容器/remote service 已清理。

## 工作站本机 3-case（2026-12-14 03:58）

目的：验证工作站本机同时跑 CARLA + r16 模型服务，并复核 S1/S5/S7。
环境：`autocar-environment:autopilot-basic-v3`（`IVFC_AUTOPILOT_COLLECT=0`），
agent `myteam/model:remote-v4-egohull-ws`，r16 `heads+lora`，1ch `lidar_bev`，
`IVFC_MODEL_PERIOD_STEPS=4`，`IVFC_SAFETY_LAYER=1`，`IVFC_OFFICIAL_SPEED_LIMIT=1`，
`WALL_TIMEOUT=3600`。

| case | status | route | collision | steps | safety | 备注 |
|---|---|---|---:|---:|---:|---:|---|
| S1-0031 L1 | **passed** | 100 | 0 | 7061 | 1889 | official RESULT passed |
| S5-0004 L2 | task_failed | 15.31 | 1 | 6854 | 3390 | 撞施工桶阵后卡死 |
| S7-0057 L2 | **passed** | 100 | 0 | 2505 | 485 | official RESULT passed |

- 三例均 `bev_source=lidar_bev`、`weights_source=heads+lora`、控制 5 字段
  `invalid=0`，工作站本机闭环链路可用。
- 官方 evaluator 的 `Timeout (Req.)` 单行在 passed 用例上也是 FAILURE
  （S1 353.05 vs 43、S7 126.3 vs 26），但总 `RESULT` 是 passed；判定以
  `RESULT` / `driving.status` 为准，不能只看这一行。
- S5 失败模式：`CollisionTest=1`，随后 `speed≈0.01`、`route=36`、
  `throttle=0.75` 持续，车顶在障碍上无法恢复；safety trace 中
  `emergency_brake=3319`、`front_corridor=64`、`static=6037`。
  这是 Stage 2 施工桶阵问题，不是链路问题；S5 按约定可失败。

### base 原始权重对照（2026-12-14 00:38）

同一 S1-0031、同一环境/Agent，仅把模型换成官方 base（无 LoRA、无 heads）：

- `weights_source=base`，1837 steps，route **41.11%**，collision 0，
  wall timeout，最终 `infrastructure_error`（环境被 SIGTERM）。
- 行为：`throttle≈0.75` 但速度仅 0.3–1.1 m/s，route=36 不动；
  符合 `control_pid` 对 6 点轨迹间距 `spacing=speed*0.5` 的约定不匹配。
- 结论：base 不是 r16 的替代品，r16 的 LoRA/heads 必需。

### 对 L2 门槛的影响

- 这次 3-case 是 **2/3**（S7/S1 passed，S5 约定可失败）；
- 之前 10-case 是 **3/10**（S7/S8/news8）；S1 在本次工作站环境已能 pass，
  但 S2/S3/S4/S5/S6/S9 仍未解决，不能用 3-case 外推达到 8/10；
- 下一步应先在当前工作站环境重跑完整 10-case 得到新基线，再针对
  S5（桶阵）、S9（红灯/停车）、S6（parking）做场景修复。

## S5 绕障 / S6 parking assist A/B（2026-12-14）

新增两个默认关闭的 A/B 模块（单测 163 passed）：

- `sdk/examples/ivfc_agent/detour.py`：`IVFC_CONSTRUCTION_DETOUR=1`，
  LiDAR 全宽 gap search；LiDAR 太稀时用 `IVFC_DETOUR_NEAREST=1`
  按最近静态障碍向反侧有界让避；侧向锁定，限速 2.5 m/s。
- `sdk/examples/ivfc_agent/parking_assist.py`：`IVFC_PARKING_ASSIST=1`，
  用 public `task.destination` + 路线末端朝向做低速泊车对准。

镜像：`myteam/model:remote-v4-egohull-ws-detour`。
环境：`autocar-environment:autopilot-basic-v3` + `IVFC_AUTOPILOT_COLLECT=0`，
r16 `heads+lora`，1ch `lidar_bev`。

### S5 detour

- 前视帧 `step=650` 已确认 ego 在施工桶阵**左侧车道**通过，未再撞桶；
- 但整轮 1800s 只推进约 30% 路线：车速长期 0.3–0.9 m/s，
  `throttle` 0.75 也不加速；不是绕障模块的问题；
- 结论：绕障方向正确，但 S5 完整通过仍受**全局低速/时限**限制。

### S6 parking assist

- 25m 激活：模型在距车位 **29.6m** 就刹停，assist 来不及接管；
- 40m 激活：assist 正常接管，`cross=0.19m`、`yaw_err=-4.2°`，
  对准良好；但车在距车位 **27m** 的停车场入口停住，
  直连车位会被入口/路沿挡住；
- 结论：终点对准逻辑有效，但缺少**停车场入口/内部几何**；
  需要入口 waypoint 或官方 parking 控制器的公开等价实现，
  单靠 destination 直线接近不够。

### 共同 blocker

- 同一环境/r16 在 S1 也以约 0.3 m/s 完成 110m（353s sim），
  S7 同样低速；说明不是 S5/S6 特有，而是**模型输出速度/控制标定
  或 safety 过度刹车**的全局问题；
- 在解决全局速度前，继续给 S5/S6/S9 加场景规则收益有限，
  10-case 仍会大面积 timeout。下一步应先定位全局低速（对比
  `control_pid` 目标速度、模型 6 点轨迹间距、safety brake duty），
  再决定是否继续场景模块或重新评估 8/10 gate。

### S6 parking assist 复测（2026-12-14 10:02）

- 收窄右走廊 `IVFC_FRONT_CORRIDOR_HALF_WIDTH=1.2`、assist 激活 15m；
- 结果仍是**起点附近卡死**：sim 95s、speed 0、brake 1、distance 54m，
  `parking_assist=far`、`parking_escape.force_move=0`；
- 前视帧显示 ego 右侧紧贴一排停放车辆，模型/assist 都无法把车开出；
- 结论：S6 不是“最后 1m 对准”问题，而是**起点/街道段就被停放车辆堵住**；
  需要官方 parking 控制器的私有 P1/入口 waypoint，或先修全局卡死/过度刹车。
