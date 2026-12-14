# ivfc_agent 框架审计与清理（2026-12-14）

范围：`Open_Docker/sdk/examples/ivfc_agent`、`remote_model_service.py`、
`agent.py` / `agent_remote.py`、`autopilot_collect` 与 `tools` 中的引用。
方法：

- 全仓 `grep` 静态 import/字符串引用；
- `ruff check --select F401,F841`；
- `vulture --min-confidence 60`；
- 完整 `pytest ivfc_agent/tests`；
- 对动态 import / 第三方 adapter 调用做人工复核。

## 1. 模块结论

| 模块 | 是否运行路径 | 结论 |
|---|---|---|
| `runtime.py` | 是 | 保留；Agent Reset/Step/Close 主流程 |
| `config.py` / `contracts.py` | 是 | 保留；配置与数据契约 |
| `controller.py` | 是 | 保留；轨迹跟踪/控制 |
| `sensors.py` / `ego_state.py` / `ego_encoder.py` | 是 | 保留；传感器解码与自车状态 |
| `route.py` / `geometry.py` / `ukf.py` | 是 | 保留；路线、坐标、UKF |
| `bev.py` / `lidar_fusion.py` / `radar.py` | 是 | 保留；1ch BEV 与雷达融合 |
| `ivfc_bev.py` | 6ch 路径 | 保留；当前 1ch 不调用，但 6ch 计划需要 |
| `policy.py` | 是 | 保留；异步推理/fallback |
| `safety_layer.py` / `safety_trace.py` | 是 | 保留；单层安全与 trace |
| `telemetry.py` | 是 | 保留；`agent_events.jsonl` |
| `parking_escape.py` | 官方功能 | 保留；stuck/force_move |
| `parking_assist.py` / `detour.py` | A/B，默认关 | 保留；S6/S5 实验 |
| `models/remote_backend.py` | 提交镜像 | 保留；HTTP `/infer` |
| `models/rule_backend.py` | fallback | 保留；模型不可用时兜底 |
| `models/automot_backend.py` / `automot_loader.py` | 本地模型服务 | 保留 |
| `models/factory.py` / `prompt.py` / `base.py` | 是 | 保留；工厂、prompt、兼容 re-export |
| `models/automot_agent_backend.py` | 可选后端 | 保留；`IVFC_BACKEND=automot_agent` 仍受支持，不在提交路径 |
| `collect_sft.py` | 数据采集入口 | 保留；训练数据管线，不是运行路径 |

没有“零引用”的运行模块；直接删除任何整模块都会破坏 fallback、6ch 或数据管线。

## 2. 已删除

### 2.1 `policy.py` 的 `aligned` 死变量

```python
# 删除前
route_cur = transform_points(prediction.route, prediction.ego_pose, cur_pose)
traj_cur = transform_points(prediction.traj, prediction.ego_pose, cur_pose)
aligned = replace(prediction, route=route_cur, traj=traj_cur)
```

- 原功能：生成一个“跨帧对齐后的预测副本”；
- 删除原因：后续 telemetry/控制只读 `route_cur` / `traj_cur`，`aligned`
  从未被使用，纯分配；`dataclasses.replace` 也仅此处使用；
- 影响：无行为变化。

### 2.2 `safety_layer._front_obstacle` 兼容 wrapper

- 原功能：旧 4 元组接口，内部转调 `_front_obstacle_ex`；
- 删除原因：全仓 0 调用，运行时只走 `_front_obstacle_ex`；
- 影响：无行为变化。

### 2.3 `safety_trace.write_reset`

- 原功能：写一条 `type=reset` 的 trace 记录；
- 删除原因：全仓 0 调用，runtime 只写 step 事件；
- 影响：无行为变化。

### 2.4 测试清理

- `tests/test_framework_units.py`：删除未使用的 `SafetySettings`、
  `TrajectoryPrediction`、`make_stop_control` import 与未使用 `traj` 局部变量；
- 仅测试代码，不影响运行时。

## 3. 尝试删除但恢复的

`LidarBEVBuilder.build_from_sensor` 与 `RadarBEVBuilder.build_from_sensors`
一开始被静态扫描判为无引用；删除后
`test_runtime_bev_fill` 立刻失败：

```text
'RadarBEVBuilder' object has no attribute 'build_from_sensors'
```

原因是 AutoMoT 的 `bev_encoder/ivfc_bev_adapter.py` 会**动态调用**这两个
wrapper（不在 `ivfc_agent` 包的静态 import 图里）。已恢复，并保留 6ch 链路。

## 4. 验证

```text
ruff check ivfc_agent --select F401,F841  -> All checks passed
pytest ivfc_agent/tests                   -> 163 passed
```

提交镜像的 1ch 行为不变；6ch 构造、rule fallback、loRA/heads 加载路径均保留。
