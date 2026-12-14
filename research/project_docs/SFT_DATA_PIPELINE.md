# 仿真自动标注 SFT 数据管线（IVFC 2026 + AutoMoT 两阶段）

> 当前本机**没有外部数据集**，只有 CARLA 仿真。本管线用 `ivfc_agent` 的规则后端
> 作为临时规则专家，自动生成 `(传感器, 自车状态, 专家未来 3s 航点)` 监督信号。
> 本仓库只提供代码骨架、合成数据单测与运行说明；**未实际采集、未训练**。

## 1. 设计原则：复用而非重写

已有日志已经包含下列字段，**不要重复实现采集逻辑**：

| 字段 | 来源 |
| --- | --- |
| `frame_id` / `simulation_time` / `episode_id` | `agent_events.jsonl` 的 `step` 事件 |
| `ego`（x/y/z/yaw/speed/accel/yaw_rate/route_s...） | 同上，`EventLogger._log_step` |
| `control`（throttle/brake/steer/reverse/hand_brake） | 同上；`controls.jsonl` 只做交叉校验/缺失回填 |
| `sensors[*]` 的 shape/dtype/valid/timestamp/points | 同上，已是摘要，不内联数组 |
| `prediction`（source/latency/route_points/frame_idx）与 `telemetry.source` / `target_speed` | 同上 |

框架日志**没有落盘**的缺口只有三项，新增代码只做这三件事：

1. `route_ego`（ego 系 20 点）、`target_point` / `next_target_point`；
2. `future_3s_waypoints`（ego 系 6 点 × 0.5 s = 3 s）；
3. 原始 6V+5R+1L 大数组另存 npz，JSONL 只保留路径与元数据。

复用的现有模块：`ivfc_agent.route.RouteTracker`（路线投影 / ego_route /
target_points）、`ivfc_agent.models.rule_backend` 的弧长/插值原语、
`tools.dataflow_report._load`（JSONL 读取）、`runtime._sample_summary`（传感器摘要）、
`AgentConfig.from_env`（全部开关）。

## 2. 新增文件

| 文件 | 作用 |
| --- | --- |
| `sdk/examples/expert_agent.py` | 官方协议薄入口：`class Agent(DrivingAgent)`，默认强制 `IVFC_BACKEND=rule`；可选把算内专家预测写 `sft_labels.jsonl` 与 `raw/*.npz` |
| `sdk/examples/ivfc_agent/tools/collect_sft.py` | 读一次 run 的三份日志，按 frame_id join，切出样本 JSONL |
| `sdk/examples/ivfc_agent/tests/test_collect_sft.py` | 临时假 run 目录的合成单测（unittest，不联网） |
| `docs/SFT_DATA_PIPELINE.md` | 本文档 |

入口仍然是官方的 `python -m sdk.server --agent /app/agent.py`；`expert_agent.py`
与现有 `sdk/examples/agent.py` 是并列的可选入口，**不修改官方 SDK 协议**，也不改
框架代码。`Agent` 构造函数无参数，`reset/run_step/close` 生命周期完全继承。

## 3. 专家选择与采集频率

* **专家**：默认规则后端 `rule_backend`。它沿 dense 路线做纯几何跟踪，输出与
  AutoMoT 同构：`route` 20 点、`traj` 6 点（0.5 s 间隔）。设置
  `IVFC_SFT_EXPERT_BACKEND=automot` 可换成 AutoMoT，但需权重 + GPU（TODO：
  尚未做真机/真实权重验证）。
* **频率**：官方固定传感器 6V+5R+1L、20 Hz，`simulation_dt=0.05`。标签默认逐帧
  落一条（20 Hz）。可用 `--stride 2` 降到 10 Hz，`--stride 4` 降到 5 Hz，减少
  样本相关性；AutoMoT 的 UE/AE 节奏是 5/10 Hz，训练时也可用 10 Hz 子集对齐。
* **过滤**：默认丢弃 `telemetry.source ∈ {warmup, error, no_prediction}` 或
  `degraded=True` 的帧（前 5 步全刹车是预热噪声，降级帧的控制被安全层改写，
  不适合当专家监督）。需要保留时加 `--keep-degraded`。
* **轨迹口径**：`route_ego` 是 ego 系 `[forward, lateral]`，20 点等弧长覆盖约 35 m；
  `future_3s_waypoints` 从该路线按弧长每 `v × 0.5 s` 取一点，`v` 取
  `telemetry.target_speed`（缺省用 ego speed，最低 1.5 m/s，与规则后端一致），
  距终点 < 0.6 m 时给零速轨迹。

## 4. 数据格式

### 4.1 算内标签 `sft_labels.jsonl`（`expert_agent.py` 写）

每行只写框架日志里没有的东西，按 `frame_id` 与 `agent_events.jsonl` join：

```json
{"schema_version":1,"episode_id":"...","frame_id":159,"simulation_time":4.0165,
 "expert_source":"rule","label_source":"in_process_expert_prediction",
 "route_ego":[[0,0],[1.84,0.01],"... 共20点"],
 "future_3s_waypoints":[[0.75,0],[1.5,0],"... 共6点"],"future_dt_s":0.5,
 "target_point":[9.1,0.0],"next_target_point":[19.2,0.0],
 "sensor_meta":{"front":{"shape":[900,1600,4],"dtype":"uint8","valid":true,
                          "timestamp":4.0165,"frame_id":159}},
 "raw_npz":"raw/<episode>/frame_000159.npz","raw_npz_arrays":["cam_front","lidar"],
 "scenario_tag":null}
```

`route_ego` / `future_3s_waypoints` 直接取 `policy._prediction`（已由策略层把
推理时 ego 位姿对齐到当前帧），不重新推一遍模型。`sensor_meta` 即使框架只解码
`front`，也会从原始 Step 请求补齐其余相机/雷达的摘要，保证 6V+5R+1L 口径。

### 4.2 训练样本 `*.jsonl`（`collect_sft.py` 写）

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `frame_id`, `simulation_time`, `episode_id` | int/float/str | 与事件日志同一帧 |
| `case_id`, `route_sha256` | str | 来自 `case.json`，用于场景分层与非重叠划分 |
| `ego` | `{x,y,yaw,speed}` | 直接搬事件日志（世界坐标 m/rad、m/s） |
| `control` | 5 键 dict | `(throttle,brake,steer,reverse,hand_brake)` |
| `control_source` | str | `agent_events` 或 `controls_jsonl` |
| `route_ego` | 20×2 | ego 系 `[forward,lateral]`；`label_source` 标明来源 |
| `target_point`, `next_target_point` | 2 | 10 m / 20 m 处 ego 系目标点 |
| `future_3s_waypoints` | 6×2 | 专家未来 3 s 航点，0.5 s 间隔 |
| `future_dt_s` | float | 0.5 |
| `sensor_meta` | dict | 每路传感器 shape/dtype/valid/timestamp/frame_id/points |
| `expert_source`, `degraded`, `label_source` | str/bool/str | 专家来源与标签可信度标记 |
| `raw_npz`, `raw_npz_arrays` | str/null, list | 原始数组 npz 路径与键名；**大数组不在 JSONL 内联** |

`label_source` 三种取值：

* `expert_agent_dump`：算内专家真实预测（最可信）；
* `rule_reconstructed_from_run_logs`：从 `published_navigation.json` + 事件日志
  用 `RouteTracker` + 规则后端原语几何重建（适用于 rule 专家的历史 run）；
* `rule_approximation_non_rule_expert_TODO`：日志里的专家不是 rule（例如
  `automot`），又没有算内 dump，此时轨迹只是**规则近似**，不要当 AutoMoT 真值训练。

### 4.3 原始大数组另存 npz

`IVFC_SFT_DUMP_DIR/raw/<episode>/frame_000159.npz` 用 `np.savez_compressed`：

* 相机键 `cam_<sensor_id>`（BGRA `uint8[H,W,4]`），默认只存 `front`；
  设 `IVFC_SFT_CAMERA_IDS=all` 可存全部 6 路；
* 雷达键 `radar_<sensor_id>`（官方 ID 已含 `radar_` 前缀时不重复，例如
  `radar_front`）、LiDAR 键 `lidar`（`float32[N,4]`）；
* `meta` 键是 JSON 字节串，记录每个数组的 shape/dtype。

读取方式：

```python
import numpy as np
z = np.load(raw_npz)
front_bgra = z['cam_front']      # 原始 BGRA，自行按需转 RGB / resize
lidar = z['lidar']
```

容量：单帧 6 路 BGRA 900×1600×4 ≈ 34.6 MB + LiDAR ≈ 0.2 MB；20 Hz 全量写入
≈ 0.7 GB/s，**默认关闭数组 dump**。

限流开关（环境变量）：

| 变量 | 默认 | 说明 |
| --- | --- | --- |
| `IVFC_SFT_DUMP_DIR` | 空 | 非空才开启 dump |
| `IVFC_SFT_MAX_FRAMES` | 50 | 每个 episode 最多写多少帧 |
| `IVFC_SFT_DUMP_EVERY_N` | 1 | 每 N 步写一次 |
| `IVFC_SFT_DUMP_ARRAYS` | 0 | `1` 才写 npz（否则只写标签 JSONL） |
| `IVFC_SFT_CAMERA_IDS` | `front` | `all` 或逗号分隔，控制相机数组数量 |
| `IVFC_SFT_MAX_FRAME_BYTES` | 64 MiB | 单帧数组超限则跳过，避免写爆磁盘 |
| `IVFC_SFT_EXPERT_BACKEND` | `rule` | 专家后端 |

`dump_manifest.json` 记录开关、传感器清单、每 episode 写/跳帧数，便于复现。

## 5. 运行方式（本机命令示例；本次任务不实际执行采集）

采集（仿真侧，由有权限的运行流程执行）：

```bash
# 规则专家 + 只写标签（最省磁盘）
IVFC_SFT_DUMP_DIR=/output/sft IVFC_SFT_MAX_FRAMES=200 \
  python -m sdk.server --agent /home/husky/IdeaProjects/ivfc2026/Open_Docker/sdk/examples/expert_agent.py
# 需要原始数组时追加：
# IVFC_SFT_DUMP_ARRAYS=1 IVFC_SFT_CAMERA_IDS=all IVFC_SFT_MAX_FRAMES=20
```

把 run 目录（controller 会话或单个 case）切成训练集：

```bash
# 只有历史 run 日志：几何重建规则专家标签
python sdk/examples/ivfc_agent/tools/collect_sft.py \
  runs/controller-20261129T202017318012-8216c3/0001-S1-0002 \
  --out data/sft/train_raw.jsonl --stride 2

# 有算内 dump：使用真实专家预测并带上 raw npz 索引（推荐）
python sdk/examples/ivfc_agent/tools/collect_sft.py \
  runs/controller-<session>/<case> \
  --out data/sft/train_raw.jsonl \
  --dump-labels /output/sft/sft_labels.jsonl --stride 2
```

`--case <case目录名>` 可在 controller 会话里选指定 case；`--max-samples` 限量；
`--keep-degraded` 保留预热/降级帧（默认丢弃）。

单测：

```bash
python -m py_compile sdk/examples/expert_agent.py \
  sdk/examples/ivfc_agent/tools/collect_sft.py \
  sdk/examples/ivfc_agent/tests/test_collect_sft.py
python -m unittest discover -s sdk/examples/ivfc_agent/tests -v
```

## 6. 场景覆盖（交叉口 / 行人 / 换道）

`case.json` 提供 `scene`、`case_id`、`path`、`route_sha256`。从本机已有 run 看：

* `S1` / `S4`：`path` 含 `junction`，典型交叉口；
* `S2`：`site_*_inc` 等交互场景（对向车/路口交互）；
* `S3`：`path` 含 `lanem1`，换道/车道保持；
* `S9`：`shoulder`、天气/光照变化（GPS 时间戳冻结类场景）。

建议按 `case.json.path` 关键字 + `scene` 做分层抽样，目标配比示例：
交叉口 40%、换道 25%、交互/行人 25%、其他 10%。行人相关 case 在本地样本中
以 `ped*`/`walker*` 路径标识为准（**TODO：自动识别与打标未实现**，目前只透传
`case_id` / `route_sha256`，`scenario_tag` 恒为 null）。同一场景不要只采一个
seed/一段直线，要覆盖不同 `route_sha256` 与天气/时刻。

## 7. 避免专家偏差

1. **只信干净帧**：默认过滤 warmup / degraded / error；`expert_source` 不是
   `rule` 且无算内 dump 的样本标记为近似，不能当真值。
2. **规则专家的能力边界**：它只沿几何路线跟踪，不真正理解行人和动态障碍，
   安全层 override 后的控制会与轨迹不一致。凡 `degraded=True` 或控制被安全层
   改写（可对比 `controls.jsonl` 与事件 `control`）的帧都要剔除。
3. **去相关**：20 Hz 逐帧样本高度相关，用 `--stride 2`（10 Hz）或按时间分桶
   采样；同一 case 内相邻帧不要同时进 train 和 val。
4. **平衡**：按场景/command 分层，避免直线巡航样本淹没交叉口和换道。
5. **交叉校验**：能开 dump 时优先用 `expert_agent_dump` 的真实预测；对比几何
   重建结果，偏差大的帧人工抽查。
6. **闭环修正（TODO）**：未实现 DAgger/人工纠偏；当前只有单专家开环监督。

## 8. 训练 / 验证路线不重叠划分

**不要按帧随机划分**：同一条路线的相邻帧会同时落入 train 和 val，指标虚高。
按路线分组：

1. 主键用 `case.json.route_sha256`（同一路线的不同 seed/天气/等级视为同一组）；
2. 次键用 `path` 的 junction/site 前缀，避免同一交叉口/同一路段跨集合；
3. 用 `sha256(group_key)` 排序后按 80/20 切分，并保留场景分层比例；
4. 切完检查 `set(train.route_sha256) ∩ set(val.route_sha256) == ∅`，交集非空则重切；
5. 训练阶段先 IVFC SFT（ ego+route_ego → 控制/轨迹），再 AutoMoT 两阶段微调；
   两阶段使用**同一划分**，避免验证泄漏。

划分脚本本身尚未实现（TODO）；字段已齐，后续按上述规则实现即可。

## 9. 限制与 TODO（明确未实现）

* 未实际采集、未训练；只有合成数据单测和一次只读的真实 run 格式冒烟检查。
* AutoMoT 真实专家 dump 需要权重 + GPU，尚未验证；无 dump 的非 rule run 只能
  给规则近似标签，已用 `label_source` 显式标记。
* 原始图像只做 npz，未做 JPEG/WebP 编码、去重和随机访问索引；全 6V 数组默认关闭。
* 场景语义标签（`scenario_tag`）未自动识别。
* train/val 分组脚本、DAgger/人工纠偏、数据质量报告（结合 `dataflow_report.py`
  做自动清洗）均未实现。
* 本管线只写新文件；官方 SDK 协议、现有框架代码和其它子代理文件未改动。
