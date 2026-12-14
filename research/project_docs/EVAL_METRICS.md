# IVFC 评估指标与数据源说明

本文件说明 `tools/evaluate_ivfc.py` 计算/透传的指标、它们的数据源，以及
RL 训练阶段哪些指标可以内部计算、哪些必须由主办方/官方评测器给出。

工具只读取本机 `runs/` 下已有产物，不修改 run、不连接仿真/网络。

---

## 1. 指标定义与数据源

| 字段 | 含义 | 数据源 | 本机可算？ |
| --- | --- | --- | --- |
| `case_id` | 场景 ID，如 `S1-0001` | `summary.case_id` → `report.driving.case_id` → `report.case` → `case.json.case_id` → `0001-<case>` 目录名 | 是（内部推导） |
| `status` | controller 侧运行状态：`completed` / `cancelled` / `failed` / `validation_failed` / `running` 等 | `report.json:status`，缺失时取 `session.json:cases[].status` | 是（透传） |
| `driving_status` | 官方驾驶判定：`passed` / `task_failed` / `agent_error` / `infrastructure_error` / `not_run` | `report.json:driving.status`，缺失时取 `evaluation/case/summary.json:status` | 是（透传，不自行判定） |
| `success` | 本工具派生：`driving_status == passed` → `true`；`task_failed` / `agent_error` / `infrastructure_error` → `false`；缺失/`not_run` → `null` | 由 `driving_status` 派生 | 是（内部派生，非官方 SR） |
| `failure_category` | 失败归因：`model` / `infrastructure` / `timeout` / `cancelled` / `incomplete` / `undetermined` | `driving_status`、`summary.source`、`report.error` 中的 timeout 关键字 | 是（内部派生，仅用于诊断） |
| `steps` | 实际执行的控制步数 | `evaluation/case/controls.jsonl` 行数；回退 `delivery.jsonl`、`agent_events.jsonl` 的 `type=step` 事件数 | 是（内部派生） |
| `fps` | **仿真步频**（Hz），由 `simulation_time` 正差分求倒数均值；不是墙钟吞吐 | `controls.jsonl` / `delivery.jsonl` 的 `simulation_time` | 是（内部派生） |
| `jerk_mean` / `jerk_p95` / `jerk_max` / `jerk_n` | 控制空间 jerk 代理（见 §3） | `controls.jsonl:requested_control`，回退 `delivery.jsonl:applied_control` / `agent_events step.control` | 是（内部派生，非物理 jerk） |
| `ds` | Driving Score（官方驾驶分数） | 官方 `summary.json` / `report.driving` 的 `ds` / `DS` / `driving_score` | **否**，需评测器提供 |
| `rc` | Route Completion（路线完成度） | 官方 `rc` / `RC` / `route_completion` / `route_completion_pct` | **否**，需评测器提供 |
| `is` | Infraction Score（违规分） | 官方 `is` / `IS` / `infraction_score` | **否**，需评测器提供 |
| `sr` | Success Rate（成功率） | 官方 `sr` / `SR` / `success_rate` | **否**，需评测器提供 |
| `route_completion` | 官方路线完成百分比 | 同 `rc` 的 `route_completion*` 字段；若官方只给 `rc`，则 `route_completion = rc`（同一口径） | **否**，需评测器提供 |
| `collisions` | 碰撞次数 | 官方 `collisions` / `collision_count` / `num_collisions` | **否**，run 产物无碰撞事件 |
| `lane_departures` | 车道偏离次数 | 官方 `lane_departures` / `lane_departure_count` / `off_lane_count` | **否**，run 产物无车道线判定 |

所有官方字段缺失时一律写 `null`，并在 `warnings` 中写明
“**需要主办方/评测器提供**”。工具不会用启发式规则伪造 DS/RC/IS/SR、
碰撞或车道偏离数值。

### 补充：可复用的数据流检查（不是官方评测）

`sdk/examples/ivfc_agent/tools/dataflow_report.py` 已实现帧号连续性、传感器
shape、BEV 非零率、控制范围、位移/ego 有效性、backend 来源与推理延迟检查。
`check_env.py` 是运行环境（numpy/torch/GPU/模型文件）诊断，两者都不是官方
评分来源。本工具直接 import `dataflow_report` 的 `_load` / `_finite` 来读取
jsonl 和做有限数转换，不重复实现其检查逻辑；需要数据流完整性时单独运行：

```bash
python sdk/examples/ivfc_agent/tools/dataflow_report.py <run_dir>
python sdk/examples/ivfc_agent/tools/check_env.py --require rule
```

---

## 2. 如何判断“官方通过”

**唯一可信依据**是 `report.json` 的 `driving.status == "passed"`
（缺失时退回 `evaluation/case/summary.json:status`）。注意：

* 实测样本中即使 `driving.status == "passed"`，`report.driving.runner_return`
  仍可能是 `false`；**不要用 `runner_return` 判断通过**。
* `report.status == "completed"` 只表示 controller 流程结束，不等于驾驶通过。
* `driving.status == "task_failed"` / `"agent_error"` 归为模型失败；
  `"infrastructure_error"`、`summary.source == "environment_supervisor"`、
  `error` 中的 timeout/CARLA readiness timeout 属于环境/基础设施问题，
  **不能判定为模型失败**。此时 `success=false`（若状态明确为基础设施错误）
  或 `success=null`（若 `driving_status` 缺失），并由 `failure_category` 区分。
* `status == "cancelled"`（用户主动停止）或 `status == "running"`（未完成）时，
  `driving_status` 通常为 null，`success=null`，`failure_category` 为
  `cancelled` / `incomplete`。

---

## 3. jerk 的具体定义（控制空间代理指标）

run 产物没有官方物理 jerk（m/s³）。本工具按任务要求从 `controls.jsonl` 的
连续控制差分计算一个**控制空间 jerk 代理**：

1. 每个控制轴 `c ∈ {throttle, brake, steer}`：
   `rate_prev = (c[i] - c[i-1]) / dt_prev`，
   `rate_next = (c[i+1] - c[i]) / dt_next`；
2. `jerk_axis[i] = (rate_next - rate_prev) / dt_mid`，其中
   `dt_mid = (dt_prev + dt_next) / 2`；
3. 每步包络 `jerk[i] = sqrt(Σ jerk_axis²)`（三轴 L2 范数）；
4. `jerk_mean` 为全部中间步的算术平均，`jerk_p95` 为线性插值 95 百分位，
   `jerk_max` 为最大值，`jerk_n` 为样本数（= 控制步数 - 2）。

`dt` 取 `simulation_time` 差分；缺失或非正时回退 `0.05s`（20Hz，与
`report.interface.simulation_dt` / `run_manifest.simulation_dt` 一致），
并在 warnings 中注明。若控制样本少于 3 个，`jerk_*` 全部为 `null`。

> 该指标单位为控制量/s²，**不是**物理 m/s³ jerk，不能当作官方舒适性评分。
> `agent_events.jsonl` 的 `ego.accel` / `ego.yaw_rate` 可另作物理 jerk 的
> 粗略来源，但本工具不混用，以免被误认为官方指标。

---

## 4. RL 阶段：内部可算 vs 必须外部评

### 4.1 可内部计算（适合做 reward / 筛选 / 回归测试）

* `status`、`driving_status` 的解析与成功/失败归因（`success`、`failure_category`）；
* `steps`、`fps`（仿真步频）；
* 控制 jerk 代理（平滑性 reward 的粗糙代理）；
* `dataflow_report.py` 提供的全部数据完整性指标：帧号连续、传感器 shape、
  BEV 非零率、ego 有限性、控制范围、backend 来源与延迟；
* 失败/超时/取消的区分，避免把环境问题当模型问题惩罚。

### 4.2 必须由主办方/官方评测器提供（不要内部估算）

* **DS / RC / IS / SR** 四个官方分数；
* 官方 `route_completion`（`ego.route_s / route_length_m` 只能作内部进度参考，
  与官方路线完成度口径不同）；
* `collisions`、`lane_departures` 及任何违规/合法性判定；
* 官方口径的物理 jerk / 舒适性惩罚（如有）；
* 官方通过与否的最终裁定（以 `driving.status` 为准，且需评测器签署）。

`build_report()` 的 `summary.success_rate_internal` 只是基于
`driving_status` 可判定场景的内部成功率，**不是官方 SR**，不可用于对外报告。

---

## 5. 使用命令

```bash
cd /home/husky/IdeaProjects/ivfc2026/Open_Docker

# 单个 run 目录（表格）
python tools/evaluate_ivfc.py runs/controller-20261129T003038246020-c6530f

# 多个 run / session.json / 整个 runs 父目录（自动批量、去重）
python tools/evaluate_ivfc.py runs/controller-.../session.json runs/controller-... --show-warnings
python tools/evaluate_ivfc.py runs --format json -o batch-eval.json

# CSV（便于 pandas 汇总）
python tools/evaluate_ivfc.py runs --format csv -o batch-eval.csv

# 内置自检
python tools/evaluate_ivfc.py --selftest

# 单元测试
python -m unittest discover -s tools/tests -v
```

表格中 `null` 表示该字段在本机 run 产物中不可得；完整原因见每行
`warnings` 列（或用 `--show-warnings` 展开、JSON 输出的 `cases[].warnings`）。
