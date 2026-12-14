# IVFC 兼容性审计 · 问题跟踪表（工程化）

> 原则：只记录**有证据链**的发现；假设必须标注为 `HYPOTHESIS` 并列出待验证项；
> 禁止把推测写成结论。每个条目含证据来源、推理步骤、状态、验证方法、修复方案。

## 状态定义
- `OBSERVED`：直接观测到的事实（代码行 / 日志数据 / 判据输出）
- `HYPOTHESIS`：基于观测的推断，尚未实验验证
- `CONFIRMED`：经 A/B 或数据跟踪证实
- `REJECTED`：经验证否定
- `FIXED` / `REGRESSION`：已修复 / 修复后回归

## 维度与进度

| 维度 | 名称 | 状态 | 本轮结论摘要 |
|---|---|---|---|
| a | 输入对齐 | 审计中 | ego 位姿来源待严格验证（见 ISSUE-001） |
| b | 导向 | 审计中 | prompt 字符串逐字符对齐官方；目标点值待验证 |
| c | 输出映射 | 待审 | — |
| d | 部署链路 | OBSERVED→FIXED | 16/17 一致；1 个滞后已同步，见 ISSUE-004 更新 |
| e | 时序 | 待审 | — |
| f | 判据对应 | 审计中 | 判据代码已读，见 ISSUE-002 |
| g | 官方对照 | 待审 | — |

## ISSUE 列表

### ISSUE-001（HYPOTHESIS）：ego 位姿可能被吸附到路线折线
- 观测：`route.py:170` 的 `world_pt = self.world[seg] + t*(...)`（路线插值点）；`ego_state.py:113` 用 `proj.x, proj.y`
- 推理：若该值作为 ego 真实位姿，则 GPS 漂移被抹除 → 控制器看不到横向偏差
- **待验证**：① runtime 实际传给 policy 的 ego 位姿是否等于该值；② 场景中 GPS 漂移注入后 ego 位姿是否变化；③ 若变化，漂移是否被 UKF/控制器消费
- 状态：`HYPOTHESIS`，**不得写为结论**
- 验证方法：固定参数 A/B + 逐帧跟踪 `obs.gps` / `ego.x,y` / `target_point` 三者关系

### ISSUE-002（OBSERVED）：S7 判据测真实物理位置横向偏移
- 证据：环境镜像 `scene7_localization_drift.py:803-837`：`Scene7LaneRetentionCriterion.update()` 用 `self.actor.get_location()` 算 lateral；超标或换道即 FAILURE
- 数据：`Scene7LocalLaneRetention≈2.6~3.6`（米）
- 状态：`OBSERVED`

### ISSUE-003（OBSERVED）：场景注入 GPS 漂移
- 证据：同文件 `:95-160`：`global_estimate.x/y = true_pose + forward*long_error + right*lat_error`，`yaw_deg = true_yaw + yaw_error`
- 状态：`OBSERVED`
- 意义：S7 中"车相对车道线漂移"可能是 GPS 上报漂移而非真实物理漂移；需区分二者

### ISSUE-004（OBSERVED）：部署链路历史不一致（已修，需复查）
- 证据：曾发现本地/工作站 md5 不一致、COPY 列表漏文件、telemetry `depth>4` 把 route_ego 写成 `<max-depth>`
- 状态：`FIXED`，本轮做数据跟踪复查

## 变更日志
- 2026-12-09：初始化仓库 d9e87cc；建立本跟踪表；维度 d 数据跟踪开始

### 维度 d 数据跟踪结果（2026-12-09，严格 md5）
- 本地 vs 工作站 17 个核心文件 md5 对比：16 一致，1 不一致
- 不一致：`models/automot_agent_backend.py`（本地含 A/B 开关+PCHIP，工作站为旧版）
- 差异内容：本地新增 `_official_interpolate_route()` + `IVFC_OFFICIAL_CONTROL` 分支（行 26-52, 207, 251）
- 处置：已 scp 同步工作站，复核 md5 双方均为 `5627dbc1869e57b1015fddf7daf900ab`
- 状态：`FIXED`（这是部署同步问题，不是算法问题）
- **注意**：本条仅说明源码同步状态，**不证明**派生镜像内代码一致；镜像侧需在下一轮用 `docker run` 读取 md5 验证

### ISSUE-005（OBSERVED）：agent 日志缺原始 GPS 值，无法做输入-位姿对照
- 证据：`events2.jsonl` 中 `sensors.gps` 只有 `{valid, frame_id, timestamp, dtype, shape}`，无原始 lat/lon/xyz
- 后果：无法逐帧对照"GPS 上报漂移"与"ego 位姿估计"，ISSUE-001 无法证实/否定
- 状态：`OBSERVED`，待授权在自有 telemetry 中记录原始 obs.gps

### ISSUE-006（OBSERVED）：S7 场景有响应机制，agent 未读取
- 证据：`scene7_localization_drift.py:173-206` 广播 `global_estimate`；`:640-680` 监控 `reference_response.target_right_offset_m` 与真实物理偏移
- 我们的日志：drift/localization/reference_response/task/navigation 字段全部 NOT FOUND
- 状态：`OBSERVED`，意义待评估（可能是场景内部监控，不要求 agent 读取）

### ISSUE-007（OBSERVED）：S7-0033 场景漂移参数（环境配置，定量）
- 来源：`/opt/benchmark/cases/S7/Town03/a032_Town03/L3/clear/seed_0000/route.xml`（case.json path 定位）
- `drift_rate_mps=0.12`、`drift_max_m=2.0`、`drift_direction=lateral`、`right`
- `lane_retention_tolerance_m=1.6`、`ego_lane_offset_m=-0.9`
- `reference_max_right_offset_m=0.35`、`reference_correction_start_ratio=0.6`
- 推算：GPS 上报横向漂移在 t=16.7s 达上限 2.0m；判据实测物理偏移 2.5961m > 1.6m → FAILURE
- 意义：agent 自报 ego.y 漂移仅 0.165m，与 GPS 上报应有 2.0m 差 12 倍，**支持 ISSUE-001 但缺原始 GPS 值直接对照，仍为 HYPOTHESIS**

### ISSUE-016（OBSERVED）：澄清 — agent 有完整 GPS 输入链路（非"没有 GPS"）
- 契约：`contracts.py:45` Observation.gps (lat/lon/alt)、`:48` gps_valid
- 识别：`sensors.py:100-101` `sensor.other.gnss` → gps_id；真实 case sensors.json 含 `{"id":"gps","type":"sensor.other.gnss","sensor_tick":0.05}`
- 解码：`sensors.py:296-303` obs.gps + gps_valid（age ≤ max_gps_age）
- 日志：agent_events gps sensor valid=True shape=[3]，ego.valid=True（每帧）
- 消费：`ego_state.py:110-117` route.project_gps(obs.gps) → ego 位姿
- 结论：`OBSERVED` — agent **有** GPS 输入且被消费；"agent 没有 GPS 输入"不成立
- 与 ISSUE-015 的区别：ISSUE-015 指场景漂移副本（Blackboard external_state）未被消费；SDK 原始 GPS 正常输入。两者是不同信号，勿混淆

### ISSUE-015（OBSERVED）：S7 漂移信号未传给 agent（external_state 无消费者）
- 证据：场景 `scene7_localization_drift.py:340-397` 把漂移后的 `external_state` 写入 Blackboard `EXTERNAL_STATE_KEY`；`S7_AGENT_INTERFACE` 默认 `external_sanitized`
- 全镜像 grep：`EXTERNAL_STATE_KEY` / `external_localization_state` 除场景文件外**无任何消费者**（SDK 不读取）
- 推理：漂移的 `global_localization.pose` 未进入 agent 的传感器输入；agent 收到的 GPS 是原始未漂移值
- 对 ISSUE-001 的影响：**重大** —— 若 agent 从未收到漂移，则"ego 吸附抹掉漂移"的前提不成立（无漂移可抹）；之前把 ISSUE-001 升级为"失败根因"论证不充分
- 边界：无法解释"真实物理偏移 2.6m"的来源（车起始ego_lane_offset=-0.9但baseline实测≈0）；需进一步数据
- 状态：`OBSERVED`；**ISSUE-001 保持 CONFIRMED（吸附事实），但其作为失败根因的因果性需重新评估**
- 下一步：查 SDK 的 GPS sensor 实现，确认它是否真的不消费 external_state（grep 可能有遗漏，如通过 HTTP/配置文件传递）

### ISSUE-014（OBSERVED）：纠正 ISSUE-011 的 tolerance 说法 + level 梯度
- 权威数据：route.xml（S7/Town03/a032）各 level
  - lane_retention_tolerance_m = **1.6（所有 level 相同）**，非"L3 收紧"
  - drift_max：L1=0.5、L2=1.0、L3=2.0、L4=4.0、L5=8.0m
  - ego_lane_offset_m=-0.9（所有 level）
- 纠正：ISSUE-011 中"L3 tolerance 收紧"是错的；真实差异是 **drift_max 逐级增大**
- 数据对照：L1 phys_peak≈0.507≈drift_max(0.5) → 0.507<1.6 通过；L3 phys_peak=2.6~3.7 > 1.6 失败
- 推理：物理偏移随 drift_max 增长（≈drift 的 1.0~1.85 倍），车确实被漂移带动；tolerance 固定 1.6m，故 drift_max>~1m（L2+）必然失败
- 边界：物理偏移来源（控制跟随漂移 vs 环境物理响应）仍未定论；不能把"漂移带动"写成单一机制
- 状态：`OBSERVED`；ISSUE-011 中 tolerance 表述作废

### ISSUE-013（OBSERVED → REJECTED 分支）：S7 无隐藏响应判据
- 假设：S7 可能有"要求车跟随漂移上报做响应"的隐藏判据，我们的 steer≈0 因此失败
- 验证：读 S7-0033 失败 case 的全部 criteria（RouteScenario_*.json）
- 结果：
  - 成功项：RouteCompletion=100、Collision=0、RedLight=0、Stop=0、InRoute=0、Scene7LocalizationDrift=2.0(success)、Scene7EgoCollision=0、所有背景车碰撞判据=0
  - **失败项仅 2 个**：`Scene7LocalLaneRetention=2.5961`（expected tolerance 1.6）、`Duration=28.2`（expected 26）
- 结论：`OBSERVED` —— 无隐藏响应判据；假设被 REJECTED。失败 = 车道保持 + 时长超标 2.2s
- 意义：修复焦点仍是车道保持（真实偏移 2.6m）；Duration 是次要项（速度问题）

### ISSUE-012（OBSERVED）：吸附为全场景普遍行为（跨 S2~S9）
- 数据源：各场景最近失败 case 的 agent_events.jsonl，统计 ego.y 跨度
- 直线路线 case：S2-0283 y_span=0.000、S6-0151 y_span=0.080、S8-0188 y_span=0.136、S7-0033 y_span=0.165 —— 均贴合路线（吸附）
- 弯道路线 case：S3-0218 y_span=32.2、S4-0198 y_span=12.2、S5-0218 y_span=42.9、S9-0241 y_span=48.7 —— y 随路线变化，吸附到路线中心仍随路线 y 变，不能据此判断吸附失效
- 结论：`OBSERVED` —— 吸附是端到端普遍机制（符合 `ego_state.py:113` 代码），非 S7 特有
- 意义：修复吸附影响所有场景的 ego 位姿口径；需 A/B 确认对 L3 各场景的净效果，不能假设单向改善

### ISSUE-011（OBSERVED）：L1 通过 case 同样有吸附，说明吸附非充分失败条件
- 对照：S7-0196（L1 PASSED）vs S7-0033（L3 FAILED）
  - S7-0196：drift_max=0.5m、phys_peak=0.507m、retention=1.2545（SUCCESS，L1 tolerance 宽松）
  - S7-0033：drift_max=2.0m、phys_peak=2.6~3.7m、retention=2.6~3.7（FAILURE，L3 tolerance=1.6m）
- 两者同样存在 ego 吸附（贴路线中心），但 L1 通过、L3 失败
- 推理：吸附是普遍机制，但**失败的直接条件是 L3 漂移量大（2.0m）+ tolerance 收紧（1.6m）**；吸附导致不修正，在 L1 漂移小时不致命
- 对修复的影响：修复吸附对 L1 无影响（已通过），对 L3 是否有效**必须 A/B 验证**，不能假设
- 状态：`OBSERVED`；为 ISSUE-001 修复方案增加边界说明

### ISSUE-001 时刻对照（2026-12-09，最决定性）
- 数据源：interaction.json last_sample（t=27.15s，true_world.y=190.8316，global_estimate.y=188.8316）+ agent_events.jsonl（t=27.13s，ego.y=196.864，ego.x=66.964）
- agent vs 真实物理位置：+6.03m
- agent vs GPS 上报位置：+8.03m
- agent 自报 ego.y=196.864 精确贴在路线中心（route.xml trigger y=196.762436 一路到 end y=196.930099）
- **推理**：agent ego 位姿既非真实物理位置、也非 GPS 上报位置，而是路线折线吸附值；彻底排除"agent 跟随 GPS 漂移"的解释
- 注意：x 也不一致（agent 66.96 vs env true 41.44），说明两者位置/时间基准不同，进一步佐证 ego 非实测
- 状态：`OBSERVED`，ISSUE-001 CONFIRMED 的最强单点证据

### ISSUE-001 修复方案（2026-12-09，已设计，待授权）
- 根因（CONFIRMED）：`ego_state.py:110-117` 用 `route.project_gps()` 的折线插值点 `proj.x/y` 作为 ego 位姿
- 证据：`route.py:170` `world_pt = world[seg] + t*(world[seg+1]-world[seg])`（折线插值）；543 帧 ego 偏差恒 0
- 官方对照：`mot_b2d_agent.py:474` `convert_gps_to_carla(gps_full)` → 真实世界坐标；`:619` 用该坐标查询 route_planner
- 最小改动（2 文件 ~5 行）：
  1. `route.py:175` RouteProjection 增 `raw_x/raw_y` = `self.world[0] + local`（第165行 local 已是真实 GPS 相对量）
  2. `ego_state.py:113` `x,y = proj.raw_x, proj.raw_y`（真实坐标）；`proj.closest` 仅用于 s/index/command/tangent_yaw
- 不动官方 SDK/评分；不改 route.py 的 s/index 逻辑；保持向后兼容（raw 缺省=closest）
- 验证计划：同步工作站 → 固定参数跑 S7-0033 → 对比 Scene7LocalLaneRetention（期望 2.6~3.7 → <1.6）
- 风险：真实 GPS 坐标含噪声/漂移，转向可能抖动；需 A/B 数据确认，不能直接全量启用
- 状态：`DESIGNED`，**未实施，等用户授权**

### ISSUE-001 → CONFIRMED（2026-12-09，ego 吸附直接证据）
- 数据：S7-0033 `events2.jsonl` 543 帧，逐帧计算 `ego.y - route_center_y(x)`（route_center 斜率由 published_navigation 两端点定）
- 结果：横向偏差 min=0.0000、max=0.0000、mean=0.0000 —— **全程精确为 0**
- 对照：同期 GPS 注入漂移 0→2.0m（ISSUE-007），环境报告真实物理偏移 2.6~3.7m（ISSUE-008），steer≈0（ISSUE-010）
- **结论**：`OBSERVED` —— agent 内部 ego 位姿被**精确吸附**到路线折线，GPS 漂移信息完全未进入位姿估计；且控制不修正（steer≈0）
- 升级：ISSUE-001 从 `HYPOTHESIS` → **`CONFIRMED`**（这是直接数据观测，不依赖原始 GPS 值；原始 GPS 值仅用于解释"为何设计成吸附"，不影响吸附事实成立）
- 边界：吸附的**后果**（是否导致判据失败）由 ISSUE-008/010 的 phys_peak=3.7m + steer≈0 支持，但严格因果仍需 A/B 修复验证

### ISSUE-010（OBSERVED → REJECTED 分支）：steer 序列否定"控制放大漂移"
- 数据源：S7-0033 case agent_events.jsonl，905 帧 control.steer
- 数据：steer mean=+0.005、std=0.012、min=-0.037、max=+0.039（几乎为零，无大幅转向），但 phys_peak=3.6989m
- 推理：若"控制律放大漂移"（ISSUE-009 候选①），steer 应持续大幅朝漂移方向打；实测 steer≈0 → **该候选被否定**
- 收窄：真实偏移 3.7m 不是转向造成；车基本直行，偏移来自初始位置/环境物理响应且未被修正
- 对 ISSUE-001 的意义：agent 认为车在中心（ego.y 贴合路线）+ steer≈0 不修正 → 支持"ego 吸附导致不修正"
- **边界**：仍缺原始 GPS 值逐帧对照，ISSUE-001 维持 `HYPOTHESIS`
- 状态：`OBSERVED`；ISSUE-009 的"控制放大"推断标为 `REJECTED`

### ISSUE-009（OBSERVED）：S7 放大机制数据分析（32 case）
- 数据源：interaction.json 的 physical_ego_response / last_sample.reference_response
- 关键模式：
  1. 所有 case `phase=corrected`（GPS 漂移已回归），`ref_max=0.1~0.7m`（场景期望响应小）
  2. `baseline_lane_offset` 实测≈0（route.xml 配置的 -0.9 未体现在物理 baseline）
  3. `correction_observed=True` 的 case 物理偏移 1.7~3.7m；False 的 case 偏移 0~0.5m
  4. 残差 phys_peak - peak_drift：21/32 为正，最大 +1.699m
- 机制澄清（`:672-688`）：`correction_observed` 只要求"偏移曾>0.02m 且回落到峰值60%以下"，**不要求 < tolerance**；故与判据失败不矛盾
- 推理：场景期望小响应 0.35m，实际偏移 2.6~3.7m（放大 ~7~10 倍）——控制放大漂移是高置信度方向
- **边界**：放大机制（GPS 吸附不修正 vs 控制律方向/增益 vs 场景物理响应）仍未定论，需原始 GPS 值逐帧对照
- 状态：`OBSERVED`；ISSUE-001 维持 `HYPOTHESIS`

### ISSUE-008（OBSERVED）：32 个 S7 case 漂移三方对照（决定性数据）
- 数据源：各 case `evaluation/case/interaction.json`（`opensce.scene7.localization_report.v2`，含 peak_observed_drift_m / physical_ego_response.peak_right_displacement_m）+ agent_events.jsonl（ego.y）+ RouteScenario（Scene7LocalLaneRetention）
- 关键样本（L3 直线路线 case S7-0033，route y span 0.2m）：
  - peak_drift=2.0m（GPS 注入满额）
  - agent ego_y_span=0.165m（自报位姿贴合直线路线中心）
  - phys_peak=2.6337 / 3.5103 / 2.6496 / 2.5961 / 2.6308 / 3.1752 / 3.6989 / 3.5688m（多次运行）
  - retention=2.6~3.7（=phys_peak，判据失败）
- 关键比值：phys_peak / peak_drift ≈ 1.3~1.85（S7-0033），S7-0091 达 3.7 倍
- 推理：agent 自报位姿贴合路线中心（未反映漂移），但真实物理偏移**大于**注入漂移——控制输出可能**放大**了漂移而非抵消
- **注意**：L1 case 的 ego_y_span 几十米是路线本身弯道 y 变化，不可与 S7-0033 直线路线直接比较
- 状态：`OBSERVED`；ISSUE-001 证据强度进一步提升，但因仍缺原始 GPS 值逐帧对照，维持 `HYPOTHESIS`
- 待验证：phys_peak > peak_drift 的放大机制（控制方向/增益 vs 场景 reference_response）

### ISSUE-001 数据跟踪（2026-12-09，第二轮：路线-y 对照）
- 证据 A：published_navigation.json 70 点投影世界 y 范围 196.76~196.93（直线）
- 证据 B：agent 自报 ego.y 范围 196.762~196.927 —— **逐帧贴合路线中心**
- 证据 C：ISSUE-007 起始物理偏移 -0.9m + GPS 漂移上限 2.0m → 真实偏移可达 2.9m > tolerance 1.6m
- 推理：agent 自报位姿贴合路线中心，未反映起始 -0.9m 偏移与 2.0m 漂移；若 agent 正确跟随漂移上报，ego.y 应偏离中心约 2m，但实测没有
- **结论**：证据强度高，支持 ISSUE-001；但因缺原始 gps 值（ISSUE-005）仍标 `HYPOTHESIS`，未达 `CONFIRMED`
- 边界：不能排除"GPS 上报本身未注入漂移"的解释（需环境侧漂移日志，case 输出中未发现）

### ISSUE-001 逐帧数据跟踪（2026-12-09）
- agent 自报 ego.y 范围 196.762~196.927（总 0.165m，543 帧）
- 环境判据真实 max_offset=2.5961m（15 倍差异）
- 场景注入 GPS 漂移（`global_estimate = true_pose + right*lateral_error`），真实车位姿不变
- **结论**：数据不足以判定 H1/H2；ISSUE-001 维持 `HYPOTHESIS`
- 下一步：需原始 GPS 上报值（ISSUE-005）才能验证

### 维度 d 镜像内 md5 验证（2026-12-09，严格数据）
- base 镜像 `automot-agent-port` 内 12 文件 md5 与本地**全部不同**（预期：base 是旧代码，仅作 COPY 起点，非运行镜像）
- 历史派生镜像 `ab-ukf-0` / `rl-search-*` 内 11/12 一致，`automot_agent_backend.py` 为旧版 `38f330...`（构建时间早于源码同步，**非 bug**）
- **新构建验证镜像 `verify-md5`**（用当前本地代码 + 与 run_trial 相同的 COPY 列表）：12/12 与本地 md5 **完全一致**
- 结论：`OBSERVED` — 部署链路（源码→工作站→派生镜像）**无缺陷**；之前所有镜像差异均为构建时序造成
- 状态：`CONFIRMED`（数据跟踪验证完成）

### ISSUE-017（CONFIRMED/FIXED）：A/B 派生镜像 COPY 列表漏了 `route.py`
- 证据：`ab_official_control.py`、`ab_ukf.py`、`rl_policy_search.py` 的 COPY 列表均含 `ego_state.py`，但**不含 `route.py`**
- 后果：修复后的 `ego_state.py` 在镜像内找不到 `RouteProjection.raw_x/raw_y`，走 `getattr` 回退到旧 `proj.x/proj.y`；端到端 A/B 实际仍跑旧吸附逻辑
- 识别：镜像内 `route.py` md5=`5fb9da...`（旧），本地=`1c3fe6...`（修复版）
- 修复：三个工具 COPY 列表加入 `route.py`；`ab_official_control.py` 构建后逐文件校验镜像内 md5；稳定 tag、去掉 `--no-cache`（COPY 按内容校验，无需全量重建）
- 状态：`FIXED`；修复后镜像校验 18/18 文件 md5 一致

### ISSUE-018（OBSERVED，A/B 验证中）：控制器预瞄距离与模型 route 近端几何不匹配
- 事实：AutoMoT 官方 `LateralPIDController` 在 0.1m 点列下预瞄 `idx=24`（约 2.4m）；模型 route 首点在 **2.45m** 左右
- 证据（S7-0033，修复 ISSUE-017 后）：t=20.6s 时 `target_point=(9.64,-3.8)`（路线在左 3.8m），但模型 route 首点横向仅 `+0.016`，2.4m 预瞄落在首点附近 → steer=`+0.022`（向右）；直到 t=37.6s 目标点只剩 3m 才 `-0.111`
- 推理：模型 route 近端有 ±0.02m 噪声，官方 2.4m 预瞄看不到后面 -4~-12m 的左弯，导致修正过晚、车持续右漂并跨车道
- 修复方案：`ControlSettings.automot_lookahead_m` + `IVFC_AUTOMOT_LOOKAHEAD_M`（默认 0 保持官方公式）；`_LateralPIDController.step` 支持按米预瞄
- 状态：`OBSERVED`；A/B 10m 预瞄运行中，需对比 `Scene7LocalLaneRetention` 与 S7-0196(L1) 回归

### ISSUE-018 A/B 结果（2026-12-09）：10m 预瞄通过但左侧过冲
- 运行：`ab_0_20261209-205302_S7-0033`，`IVFC_AUTOMOT_LOOKAHEAD_M=10`
- `Scene7LocalLaneRetention=1.5943`（阈值 1.6，**通过**）；`Duration=22.1`（expected 26，**通过**）
- `physical_ego_response`: peak_right=0.0471，final_right=**-1.5943**（左侧过冲），correction_observed=true
- agent `ego.y` span=0.708m，steer mean=-0.0008/std=0.0099（比 2.4m 预瞄的 std=0.0238 更平滑）
- 机制：10m 预瞄让控制器完整跟随 GPS 漂移（2m），把车拉到 GPS 报告的位置（真实车道左侧 ~1.6m）；L3 恰好卡在阈值内
- 风险：L5 漂移 8m（横向 6.4m），全信 GPS 会严重左偏；需要更小的预瞄或对漂移横向偏移做限幅/混合
- 状态：`OBSERVED`；6m 预瞄 A/B 运行中，目标是把 final_right 拉回 0 附近而非贴阈值

### ISSUE-001 修复后端到端结果（2026-12-09，镜像内确认含 `route.py`）
- 运行：`ab_0_20261209-203238_S7-0033`，固定 history[187] 参数
- `ego.y` 范围 190.24~196.76（span **6.525m**），逐帧跟随 GPS 漂移（修复前 span 0.165m）
- `Scene7LocalLaneRetention=1.7498`（修复前同参数 2.5961/2.6308/2.6496），仍 >1.6
- `interaction.json`：peak_right_displacement=1.7498，final=1.1603，真实车位姿在相邻车道内
- 结论：GPS 位姿修复 `CONFIRMED/FIXED` 且**真实生效**；但仅修复位姿不足以过 S7，剩余瓶颈是控制器对模型 route 的预瞄/响应（ISSUE-018）
- 状态：ISSUE-001 `FIXED`；S7 判据仍 `FAIL`，由 ISSUE-018 解释

### ISSUE-018 后续：目标点姿态混合（2026-12-09）
- `IVFC_TARGET_POSE_ALPHA`：1.0=原始 GPS，0.0=路线吸附点，0.5=折中；只影响 target_point，ego 位姿仍用原始 GPS
- S7-0033 A/B（10m 预瞄，history[187] 固定参数）：

| alpha | retention | Duration | peak_right | final_right | 结果 |
|---|---|---|---|---|---|
| 1.0 | 1.5943 | 22.1 | 0.0471 | -1.5943 | 通过但贴阈值 |
| 0.0 | 1.7489 | 26.75 | 1.7471 | -1.306 | 失败 |
| 0.5 | **0.9287** | **22.0** | **0.1583** | **-0.9286** | **稳健通过** |

- 结论：`alpha=0.5 + 10m` 是当前 L3 最稳配置；全信/全不信 GPS 都不对，部分采信最优
- 风险：L5 漂移 6.4m 横向，固定 alpha=0.5 仍会左偏 3.2m，需要限幅或偏置估计

### ISSUE-019（OBSERVED）：官方 4D UKF 单独不能压住 S7 漂移
- 运行：`ab_0_20261209-212714_S7-0033`，`IVFC_USE_UKF=1`
- `Scene7LocalLaneRetention=1.7519`，`Duration=27.6`，失败
- agent `ego.y` span=6.605m（与原始 GPS 的 6.525m 几乎一样），说明移植版 UKF 位置增益偏大、未有效平滑慢漂移
- 原因假设：官方 UKF 的自行车模型/噪声参数与实际控制、车辆动力学不匹配，P 增长导致增益变大；官方 `target_point` 用滤波位姿，但滤波位姿仍跟随漂移
- 结论：官方 4D UKF 是“平滑器”不是“漂移抑制器”，单独不够；需要地图/车道绝对约束或偏置状态

### ISSUE-020（IMPLEMENTED，A/B 运行中）：6D UKF + GPS 偏置 + 地图匹配
- 状态向量：`[x, y, yaw, speed, b_x, b_y]`，`b_x/b_y` 为 GPS 位置偏置
- 观测：GPS `h=[x+b_x, y+b_y, yaw, speed]`；地图 `h=路线横向偏移≈0`（LANEFOLLOW 且偏移≤`map_gate_m`）
- 自适应：GPS 新息卡方门限 `IVFC_GPS_GATE_CHI2`，超限膨胀 R；地图观测也有门限
- 模式选择 `IVFC_DRIFT_MODE`：`raw` / `ukf` / `ukf_map` / `ukf_bias` / `ukf_bias_map` / `blend`
- debug：`agent_events.jsonl` 的 `ego.drift` 含 `gps_xy/fused_xy/bias_xy/gps_mahalanobis/gps_gated/map_used/map_offset/map_mahalanobis`
- 合成测试：直线路线 + 2m 慢漂移 + 地图观测，融合 y=0.04m，偏置估计 0.81（真实 1.2，滞后但在收敛）
- 单步耗时（本地微基准）：4D UKF 0.107ms；6D+地图 0.457ms；20Hz 下约 0.91% 单核；500 帧约 0.23s，远小于模型推理
- 状态：`IMPLEMENTED`；`IVFC_DRIFT_MODE=ukf_bias_map + 10m` 闭环 A/B 运行中

### ISSUE-020 A/B 结果（2026-12-09）：6D+地图通过但余量窄
- 运行：`ab_0_20261209-213617_S7-0033`，`ukf_bias_map + 10m`
- `Scene7LocalLaneRetention=1.4477`（通过，余量 0.15）；`Duration=25.95`（通过，余量 0.05）
- `ego.y` span=0.196m：融合位姿被地图观测牢牢拉在路线中心
- `bias_y` 从 -0.03 涨到 **-3.2m**（>GPS 漂移 2.0m）：地图约束把 GPS 漂移 + 车真实右偏一起吸进偏置
- `map_used=497/498`；`gps_mahalanobis` 末端 139.5，但 `gps_gated=0`（门限默认关闭）
- 物理车仍右偏 `peak=final=1.4477`：地图只“遮住”了物理偏移，没有把车拉回
- 结论：6D+地图是有效的**状态估计器**，但单独作 S7 控制修复余量窄；`alpha=0.5 + 10m` 仍是 L3 最稳方案
- 下一步：L5 用 `alpha=0.5 + target_lateral_clamp`（±1.2m）防止 6.4m 漂移左偏过冲；同时验证 L1 不回归

### ISSUE-021（IMPLEMENTED）：目标点横向漂移限幅
- `IVFC_TARGET_LATERAL_CLAMP_M`：只限制“当前位姿目标点 vs 路线吸附目标点”的横向差，保留路线自身曲率
- 背景：L5 横向漂移 6.4m，`alpha=0.5` 后目标左偏 3.2m，会过冲；限幅 1.2m 把修正量压到车道容差内
- 实现：`runtime._make_model_input` 同时算 `pose_alpha` 目标与 `pose_alpha=0` 目标，对横向差做 `clip(±clamp)`
- L5 S7-0035 A/B 运行中（`alpha=0.5 + 10m + clamp=1.2`）；L1 S7-0196 随后回归

### ISSUE-022（AUDIT）：模型输入/输出数据流错位清单
- 触发：L5 失败后复核，PID/预瞄调参无法解释模型 route 近端滞后/转向噪声
- **高置信度输入错位**
  1. `next_target_point` 语义：官方 `RoutePlanner(min_distance=7.5)` 的 `target` 约 8.5m，`next` 是再下一个路线点（约 9.5m）；移植版 `near_m=10, far_m=20`，把 next 放远约 10.5m。模型 prompt/tensor 的 “current and next target” 语义被改掉。
  2. RGB history stride：官方 `_build_obs_dict` 每 5 步取一帧（0.25s）；移植版默认 10、搜索用 11（0.5/0.55s）。
  3. BEV encoder LiDAR：官方每一步只有半帧 LiDAR，必须把上一帧对齐拼进来；移植版 `use_lidar_fusion=False`，只喂单帧，点云密度约为官方一半。
  4. BEV encoder RGB：官方 BGR→JPEG→BGR→RGB（训练时 JPEG artifacts）；移植版直接 RGB 裁剪，缺 JPEG round-trip。
- **输出消费错位**
  1. route→控制：官方 `interpolate_waypoints` PCHIP 0.1m；移植版默认 `interpolate_route` 线性 0.1m。
  2. traj→速度：官方 `|traj[1]-traj[0]|*2`；移植版 `estimate_traj_speed` 增加中位数兜底，首点抖动时会跳到中位数。
  3. 刹车：官方无 deadband/`speed>0.1` 门槛；移植版有 `speed_deadband`/`brake_ratio`/`speed>0.10`，搜索参数会放大硬刹。
- **对齐项**
  - RGB 通道/缩放/crop、target_point 坐标变换、prompt 字符串、v_target_point 顺序、traj/route 形状与 cumsum、BEV encoder feature 1512×8×8、frame_idx/KV cache、相机 ID/分辨率、LiDAR BEV 参数（±32m/4ppm/hist5/split0.2/height100）。
- **非模型输入（不构成缺失）**
  - `route_ego`/`route_world`/`command`/`task`/`ego_features`/`GPS`/`IMU` 的 `tick_data` 占位：官方 inferencer 只消费 image/text/v_target_point/bev_encoder_feature；ego 状态通过 target_point/prompt 间接进入。
- 部署补充：A/B 镜像 COPY 列表补齐 `bev.py/geometry.py/ego_encoder.py/expert_avoidance.py/models/{automot_loader,factory,rule_backend}.py`，否则两帧 LiDAR 修复进不了镜像。
- 状态：`OBSERVED`；官方对齐 A/B（official control + stride 5 + lidar fusion）运行中；target distance 8.5/9.5 A/B 随后

### ISSUE-022 官方对齐基线结果（2026-12-09）
- 运行：`ab_1_20261209-221629_S7-0033`，official control + `IVFC_HISTORY_STRIDE=5` + `IVFC_USE_LIDAR_FUSION=1`（target 仍 10/20，JPEG 未开）
- `Scene7LocalLaneRetention=1.755`，`Duration=28.25`，仍失败，和旧值 1.7498/28.3 几乎一样
- t=20.6s 模型行为：target=`(9.64,-3.92)`，模型 route 10m 处横向 `-2.06`，首点 `+0.031`，steer=`+0.037`（向右）
- 结论：**history stride 5 + 两帧 LiDAR + 官方控制单独不能修正模型 route 不跟全局目标点的问题**；模型 route 近端仍≈0，10m 处仍落后 target 约 1.8m
- 说明：输入对齐是必要的（BEV/时序分布），但 S7 的主杠杆仍是 target_point/alpha 或全局路线横向控制，不是 PID/预瞄
- 下一步：target 8.5/9.5 A/B；若仍失败，转入“全局路线横向控制器 + target_point 直接控横向误差”，不再调 PID

### ISSUE-022 target distance A/B 结果（2026-12-09）
- 运行：`ab_1_20261209-222537_S7-0033`，official control + stride5 + lidar fusion + `IVFC_TARGET_NEAR_M=8.5` + `IVFC_TARGET_FAR_M=9.5`（JPEG off）
- `Scene7LocalLaneRetention=1.756`（与 10/20 的 1.755 几乎一样），`Duration=33.4`（更差）
- 结论：`next_target_point` 20m→9.5m **不是主因**；更近的 next 反而让模型 traj 变慢，Duration 恶化
- 说明：模型 route 不跟全局目标点不是 target 距离造成的；需要直接控全局路线横向误差
- 下一步：`IVFC_STEER_ROUTE_MODE=global + IVFC_TARGET_POSE_ALPHA=0 + 10m` A/B（已启动）

### 数据采集备注（2026-12-10）：BasicAgent 采集避开 S5
- S5 是**临时借道/施工区**，不是 S7 的 GNSS 漂移车道保持；BasicAgent 不会主动绕施工区。
- 实测：
  - S5-0001（L1）：`t≈41.9s` 顶住水马，`speed=0.0`、`steer=+0.132`，最终 `task_failed`。
  - S5-0004（L2）：`t≈83.6s` 速度 `0.0`、`steer=+0.800`（满舵）、`throttle=0.75`，卡死 2500+ 帧。
- 规则：`collect_high_quality.sh` 对 `scene=S5` + `backend=basic_agent` **默认 SKIP**（`s5_basic_agent_forbidden`）；仅显式 `ALLOW_S5_BASIC_AGENT=1` 才允许。
- S5 正式采集改用 **teleop** 或 **PDM-Lite** 专家；S7 继续用 BasicAgent 做漂移下的车道保持。
- 证据视频：`Open_Docker/tools/review_videos/s7_s5_pilot/s5_all.mp4`。

### 数据采集备注（2026-12-10）：官方 1ch 输入 + 轮采规则
- **模型输入收敛为官方 AutoMoT**：前视 RGB（4 帧历史）+ 1ch LiDAR BEV `lidar_occupancy`；**不采 radar、不采多余相机**。`remote_agent` raw 只落盘 `lidar`，前视相机走 JPEG。
- 采集镜像：`autocar-environment:autopilot-lean-v2`（由 `autopilot-basic-v3` 复制新 `remote_agent.py` + `IVFC_AUTOPILOT_DUMP_SENSORS=lidar`）。
- 预处理：`precompute_automot_features.py --bev-mode official1ch`，输出 `bev_grid (1,256,256)` + `history_rgb (4,3,256,512)`；每 case（stride=10，约 38 窗）约 67MB。
- 轮采队列：`autopilot_collect/rotate_lean_candidates.tsv`，场景 S1→S2→S3→S4→S6→S7→S8→S9→news8，各 4 个未采集 L1；**S5 不采**。
- 卡死处理：`watch_case.py` 监测“throttle>0.2 + speed<0.15 + brake<0.1”持续 ≥30s sim / 60s wall，或 sim_time 150s 不前进；保留前视帧后杀进程。
- 连续 4 个真正卡死（`stuck_speed` / `no_progress`）→ 该场景写入 `autopilot_collect/state/skipped_scenes.txt`，本批后续和以后批次都跳过；`no_expert` 属环境启动问题，不计入。
- 修复：`_collect_manifest` 的 `settings` 曾含 `set` 导致 `json.dumps` 失败、lean 镜像在 `_collect_setup` 直接 `infrastructure_error`；已改为 list。
- 本地/工作站双采：本地 `AGENT_MEMORY=6g`、`IVFC_RAW_COMPRESS_WORKERS=2`、可用内存门限 8g；工作站 `AGENT_MEMORY=12g`、workers=4。所有 case 先 hardlink 前视帧到 `review_frames/`，失败清理后仍可合成视频。


