# IVFC 2026 驾驶 Agent（当前运行版）

> 入口：`agent_remote.py` → `sdk.server` → `ivfc_agent.runtime.DrivingAgent`  
> 当前部署：r16 adapter + heads，**1ch**（前视 RGB + `lidar_occupancy` BEV），remote AutoMoT，单层 `SafetyLayer`  
> 单测：`143 passed`

本文只描述**当前实际运行**的 Agent。历史实验镜像/分支（safetycone、parkingfix、globalsteer、sfix-globalsteer 等）不在本包内。

---

## 1. 框架定位

- **协议层**：官方 IVFC SDK（`sdk.server`，gRPC `competition.v2.Agent`）。
- **算法层**：本目录 `ivfc_agent/`，只做感知解码、状态估计、BEV、模型调用、控制和安全。
- **模型层**：工作站常驻 `remote_model_service.py`；Agent 只发 `ModelInput`、收 `TrajectoryPrediction`。
- **控制输出**：恰好 5 字段 `throttle / brake / steer / reverse / hand_brake`。
- **环境/Agent 隔离**：环境主动调用 Agent；Agent 禁止直连 CARLA。

当前不是 BasicAgent / pure_pursuit / PDM-Lite / teleop；这些仅存在于历史采集或研究代码。

---

## 2. 架构

```text
Reset / Step / Close (gRPC)
        │
        ▼
sensors.decode_observation
  BGRA→RGB、shape/valid/timestamp 校验、history 缓冲
        │
        ▼
ego_state.EgoStateEstimator
  GPS/IMU/UKF + route 投影 → ego 位姿/速度/route_s
        │
        ├── route.RouteTracker      dense route / target point
        ├── bev.LidarBEVBuilder     1×256×256 LiDAR occupancy
        └── ego_encoder.EgoFeatureBuilder
        │
        ▼
runtime._make_model_input
  rgb_sequence + bev_rgb + lidar_bev + route_ego + target/speed
        │
        ▼
policy.AsyncPolicy
  每 N 步 remote 推理；缓存轨迹跨帧对齐；异常降级 rule
        │
        ├── models/remote_backend.py       HTTP /infer
        └── 服务端 models/automot_agent_backend.py
              AutoMoT forward + control_pid + 35km/h
        │
        ▼
controller.TrajectoryController（无 direct_control 时）
        │
        ▼
ParkingEscape → SafetyLayer → sanitize_control
        │
        ▼
5 字段 + telemetry/safety_trace
```

---

## 3. Reset / Step / Close 调用链

### Reset

```text
sdk/server.py::reset
└─ validate_fixed_task(request)
   └─ DrivingAgent.reset(request)                       runtime.py
      ├─ _reset_runtime_state()
      ├─ _init_perception(request)
      │  ├─ SensorRegistry / RouteTracker / EgoStateEstimator
      │  ├─ ObservationBuffer / LidarBEVBuilder / RadarBEVBuilder
      │  ├─ EgoFeatureBuilder / TrajectoryController
      │  ├─ SafetyLayer / SafetyTraceLogger
      │  └─ IVFC6BEVBuilder（仅 6ch）
      ├─ _init_backend()
      │  ├─ models.factory.create_backend()
      │  ├─ backend.load()
      │  └─ AsyncPolicy(backend, controller, safety, ...)
      └─ _log_reset()
```

### Step

```text
sdk/server.py::step
└─ DrivingAgent.run_step(request)                       runtime.py
   ├─ _maybe_replan_on_task_change()
   ├─ decode_observation()                              sensors.py
   ├─ _update_history()                                 runtime.py
   ├─ EgoStateEstimator.update()                        ego_state.py
   ├─ _build_bev()                                      runtime.py
   │  ├─ LidarBEVBuilder.to_ego/build()                 bev.py
   │  └─ fuse_lidar() / RadarFusion（可选）
   ├─ _resolve_ivfc_bev()（仅 6ch）                       runtime.py
   ├─ _make_model_input()                               runtime.py
   │  ├─ RouteTracker.ego_route/target_points()         route.py
   │  ├─ ObservationBuffer.rgb_sequence()               sensors.py
   │  ├─ EgoFeatureBuilder.build()                      ego_encoder.py
   │  └─ ModelInput()                                   contracts.py
   ├─ AsyncPolicy.step()                                policy.py
   │  ├─ _infer()
   │  │  └─ RemoteBackend.infer()                       models/remote_backend.py
   │  │     ├─ encode_model_input()
   │  │     ├─ POST /infer
   │  │     │  └─ ModelServiceHandler.do_POST()         sdk/examples/remote_model_service.py
   │  │     │     ├─ decode_model_input()
   │  │     │     ├─ AutomotAgentBackend.infer()         models/automot_agent_backend.py
   │  │     │     │  ├─ tick()
   │  │     │     │  ├─ AutoMoT forward
   │  │     │     │  ├─ control_pid()
   │  │     │     │  └─ apply_official_speed_limit()
   │  │     │     └─ encode_prediction()
   │  │     └─ decode_prediction()
   │  ├─ transform_points()                             geometry.py
   │  └─ direct_control ? sanitize_control()
   │     : TrajectoryController.control()               controller.py
   ├─ ParkingEscape.*                                   parking_escape.py
   ├─ SafetyLayer.__call__()                            safety_layer.py
   │  ├─ _front_obstacle_ex()
   │  │  ├─ _ego_points()
   │  │  └─ _radar_front()
   │  ├─ TTC / emergency / corridor / parking yield
   │  └─ SafetyTraceLogger.write()                      safety_trace.py
   ├─ _record_step()
   └─ _log_step() / _print_step()
```

### Close

```text
sdk/server.py::close
└─ DrivingAgent.close()
   ├─ logger.close()
   ├─ safety_trace.close()
   └─ _reset_runtime_state()   # backend 保留给下一回合
```

---

## 4. 模块

| 文件/目录 | 职责 |
| --- | --- |
| `runtime.py` | `DrivingAgent`：Reset/Step/Close 编排、BEV/ModelInput、日志 |
| `sensors.py` | `SensorRegistry`、`decode_observation`、`ObservationBuffer` |
| `ego_state.py` / `ukf.py` | ego 状态估计、UKF（可选） |
| `route.py` / `geometry.py` | dense route 投影、target point、坐标变换 |
| `bev.py` | LiDAR → ego 系、1ch BEV 直方图 |
| `lidar_fusion.py` / `radar.py` | 时序点云融合、雷达 BEV/融合（可选） |
| `ivfc_bev.py` | 可选 6ch BEV（需要 6ch adapter） |
| `ego_encoder.py` | 17 维 ego 特征 |
| `contracts.py` / `config.py` | 数据结构、`IVFC_*` 配置 |
| `policy.py` | `AsyncPolicy`：推理节拍、缓存对齐、rule fallback |
| `controller.py` | `TrajectoryController`、`make_stop_control`、`sanitize_control` |
| `models/remote_backend.py` | remote JSON 编解码 + HTTP `/infer` |
| `models/automot_agent_backend.py` | AutoMoT 前向 + 官方 `control_pid` + 35km/h |
| `models/automot_backend.py` / `automot_loader.py` | AutoMoT 本地权重加载（服务端使用） |
| `models/rule_backend.py` | 推理失败时的规则兜底 |
| `models/factory.py` | `rule` / `remote` / `automot` / `automot_agent` 后端工厂 |
| `safety_layer.py` | 单层安全：GPS/预测有效性、TTC/AEB、前向走廊、停车让位 |
| `safety_trace.py` | 非侵入 `safety_trace.jsonl` |
| `parking_escape.py` | 官方 ParkingEscape / force_move 端口 |
| `telemetry.py` | `agent_events.jsonl` |
| `tests/` | 合成单测（无需 CARLA/GPU） |
| `tools/` | 数据/可视化/诊断工具，**不是运行时依赖** |

---

## 5. 当前保留 / 已删除 / 遗留

### 保留

- Official `control_pid`（`AutomotAgentBackend`）+ 35km/h 限速。
- `ParkingEscape` / `force_move`（`use_parking_escape=True`）。
- 单层 `SafetyLayer`：GPS/预测有效性、TTC/AEB、前向走廊、停车让位。
- 自车足迹门限：`min_forward_distance=2.465m`，距离按“保险杠前 gap”计算。
- `safety_trace.jsonl`：逐帧 decision/shadow，不参与控制。
- `agent_events.jsonl` 的 `type=decision`：所有模块判定日志（`source` 为
  `policy` / `controller` / `safety_layer` / `parking_escape` /
  `construction_detour` / `parking_assist` / `runtime`），均带
  `frame_id`、`simulation_time`、`decision`、`reason` 等字段，并同步打印
  `[decision] frame=... source=... decision=...` 控制台摘要。
  例如卡死/蠕动：`frame 3328 stuck_detected` → `frame 3329 creep_start` →
  `frame 3343 creep_end`。
- `IVFC_STUCK_REQUIRE_BLOCKAGE=1`（默认）：只有前方无前向障碍、安全层未
  刹车、且控制确有油门请求（`throttle>0.1`）时才允许卡死蠕动；红灯/停车
  让行等纯刹车等待，以及贴死静态障碍（实测 S4/S5/S6/S9 的旧蠕行 100% 顶在
  5m 内静态障碍上）都会被记录为 `stuck_detected`/`creep_suppressed` 并抑制。
  蠕动油门固定为 `creep_throttle=0.4`，结束后重置卡死计数，避免每 2 帧重复
  顶上障碍。设为 `0` 可回退旧的纯速度判定。
- `IVFC_STEER_ROUTE_MODE=global`：横向参考官方 dense route。

### 已删除

- 旧 `SafetyMonitor` / `safety.py` 两层栈（已合并为单层）。
- 红灯刹车（fixed-rig 无 traffic light API）。
- creep / stuck reverse / 12m/s 硬限速。
- `expert_avoidance.py`：S5 采集专用，已移到 `Open_Docker/archive/20261213_legacy_agent/`。
- `pdm_lite` 后端分支（文件已不存在）。

### 遗留/非当前路径

- `BasicAgent` / `pure_pursuit` / PDM-Lite / teleop：只在历史采集或研究目录；当前 driving 不使用。
- `safetycone` / `parkingfix` / `globalsteer` / `sfix-globalsteer`：历史镜像/实验配置，不在本包源码。
- `tools/collect_sft.py` 里提到的 PDM-Lite 只是**外部专家标签来源**，不是 Agent 后端。

---

## 6. 关键环境变量

| 变量 | 默认 | 说明 |
| --- | --- | --- |
| `IVFC_BACKEND` | `remote`（`agent_remote.py` 强制） | `remote` / `rule` / `automot` / `automot_agent` |
| `IVFC_MODEL_ENDPOINT` | 部署指定 | 例 `http://127.0.0.1:50052/infer` |
| `IVFC_MODEL_TIMEOUT` | 60 | HTTP 推理超时（秒） |
| `IVFC_MODEL_PERIOD_STEPS` | 2/4 | 每 N 步推理一次 |
| `IVFC_CAMERA_IDS` | `front` | 当前 1ch 只用前视 |
| `IVFC_BEV_MODE` | `1ch` | `1ch` 当前基线；`6ch` 需 BEV adapter |
| `IVFC_HISTORY_STRIDE` | 10 | 历史帧间隔（20Hz 下 0.5s） |
| `IVFC_SAFETY_LAYER` | 1 | 0 关闭整层直通（A/B） |
| `IVFC_MIN_FORWARD_DISTANCE` | 2.465 | 自车前保险杠在 ego 系 x，自车点门限 |
| `IVFC_EMERGENCY_BRAKE_DISTANCE` | 2.0 | 保险杠前 gap 的紧急制动阈值 |
| `IVFC_FRONT_OBSTACLE_DISTANCE` | 2.5 | 前向走廊阈值 |
| `IVFC_OFFICIAL_SPEED_LIMIT` | 1 | 官方 35km/h 限速；0 仅用于 A/B |
| `IVFC_STEER_ROUTE_MODE` | model | `global` 用官方 dense route 横向参考 |
| `IVFC_STUCK_REQUIRE_BLOCKAGE` | 1 | 1=无静态障碍/无油门请求时不蠕动（防红灯误判）；0=旧行为 |
| `IVFC_AUTOPILOT_COLLECT` | 环境侧 | `0` 走官方 `RemoteAgent` 评测，`1` 为采集 |
| `IVFC_BEV_ENCODER_DIR` | 空 | 6ch 时 `ivfc_bev_adapter.py` 目录 |

---

## 7. 构建 / 运行 / 测试

当前 Agent 镜像：

- husky：`myteam/model:remote-v4-egohull`
- 工作站本地：`myteam/model:remote-v4-egohull-ws`

模型服务端：

```bash
cd /home/root1/桌面/autocar/Open_Docker
bash tools/r17_service.sh \
  sft_out_r16_official_mixed/final \
  sft_out_r16_official_mixed/final/head_params.safetensors \
  /tmp/opencode/r16_service.log
```

单测（无需 CARLA/GPU）：

```bash
cd Open_Docker/sdk/examples
python3 -m pytest ivfc_agent/tests -q
# 143 passed
```

L2 单 case（1ch）：

```bash
IVFC_MODEL_ENDPOINT=http://<model-host>:50052/infer \
IVFC_BEV_MODE=1ch \
IVFC_CAMERA_IDS=front \
IVFC_SAFETY_LAYER=1 \
IVFC_MODEL_PERIOD_STEPS=4 \
AGENT_IMAGE=myteam/model:remote-v4-egohull \
ENVIRONMENT_IMAGE=autopilot-eval-lean-v1:latest \
bash autopilot_collect/run_closed_loop.sh S1-0031 none
```

---

## 8. 6ch / 6V 说明

- **当前是 1ch**：前视 RGB + `lidar_occupancy` (1×256×256)。
- r16 的 `sft_args.json` 明确：`bev_channels=1`、`export_bev_adapter=false`、`bev_exported=false`。
- 因此 **r16 没有 6ch BEV adapter**；开 `IVFC_BEV_MODE=6ch` 只会走 fallback/通道不匹配，不是有效 6ch 结果。
- 6ch 需要 `IVFC_BEV_ADAPTER_PATH` 指向训练导出的 `bev_adapter.safetensors`。
- 6V 相机（SparseDriveV2/AlignDrive）是 S7 研究线，当前 `ModelInput` 只带前视；正式支持需要 `ModelInput.cameras` + remote 协议，不在本包当前路径。

---

## 9. 相关文档

- `research/project_docs/agent_workflow.html`：完整工作流/数据流/函数映射（可视化）。
- `research/project_docs/r17_l2_suite_findings.md`：L2 结果与根因。
- `Open_Docker/docs/REMOTE_NETWORK_TEST.md`：远程 SSH/网络实测。
- `Open_Docker/sdk/examples/ivfc_agent/OFFICIAL_CONTRACT.md`：官方协议对照。
