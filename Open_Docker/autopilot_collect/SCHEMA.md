# IVFC 环境侧 autopilot 采集补丁 / `SCHEMA.md`

本目录只放**采集专用副本**，不改动官方镜像、`/tmp/opencode/ivfc-env-source/`、
`Open_Docker/sdk/`、`controller.py` 或任何既有文件。

`remote_agent.py` 是从 `/tmp/opencode/ivfc-env-source/_opt_competition_evaluator_remote_agent.py`
逐行复制后叠加一层环境变量门控。未设置 `IVFC_AUTOPILOT_COLLECT=1` 时，RPC、故障注入、
history、生产调度、异常处理路径与原文完全一致（唯一新增的是入口处一次布尔判断）。

## 部署方式（只在环境侧容器里替换文件，不改镜像）

官方 `run_suite.py:98` 的挂点为：

```python
AgentWrapper.__call__ = lambda self: self._agent()
```

因此只要让场景真正加载的 `/opt/competition/evaluator/remote_agent.py` 文件内容等于本副本
（挂载覆盖 / 启动脚本 `cp` / 构建层追加 `COPY` 均可），`scenario_runner` 每帧调用的
`AgentWrapper.__call__()` 就会走进采集分支。不要改 `AgentWrapper` 或 `run_suite.py` 本身。

## 环境变量

| 变量 | 默认 | 作用 |
| --- | --- | --- |
| `IVFC_AUTOPILOT_COLLECT` | 空（关闭） | `1` / `true` / `yes` / `on` 才开启采集；关闭时零行为变化 |
| `IVFC_AUTOPILOT_BACKEND` | `basic_agent` | `basic_agent` = CARLA `BasicAgent` + `set_global_plan`（**默认，沿官方路线**）；`tm` = Traffic Manager `set_autopilot(True, port)`，只能随机漫游，不沿路线 |
| `IVFC_AUTOPILOT_TM_PORT` | `8002` | TM 端口。**刻意避开** `run_suite.py:123` 给场景流量用的 `--trafficManagerPort 8001` |
| `IVFC_AUTOPILOT_TARGET_SPEED` | `0` | 仅 `basic_agent` 分支使用；`0` 表示用构造器默认 20 m/s，>0 时额外 `set_target_speed()` |
| `IVFC_AUTOPILOT_DUMP_RAW` | `0` | `1` 才写 `raw/<frame>.npz`（`np.savez_compressed`，key 为 sensor id） |
| `IVFC_AUTOPILOT_DUMP_CAMERAS` | `0` | `1` 才写 `cameras/<id>/<frame>.jpg`；PIL，BGRA→RGB，`quality=85` |
| `IVFC_AUTOPILOT_CAMERAS` | `front` | `front` / `all` / 逗号分隔 id 列表（如 `front,front_left`） |
| `CARLA_HOST` / `CARLA_PORT` | `simulator` / `2000` | 新建 `carla.Client` 用；TM 是服务端对象，多客户端共享同一端口实例 |

采集模式在 `setup()` 里**完全不创建 gRPC channel**（不调 `channel_ready_future`），
`__call__()` 里**不调 `Reset` / `Step` / `Close`**，因此算法容器不启动也能跑完整场景。
`destroy()` 不会触发 `Close` RPC（`ready` 恒为 False，且无 `channel` 属性）。

## 目录结构（`$RESULT_DIR/autopilot/`）

```
$RESULT_DIR/
├── controls.jsonl          # 官方文件，仍照常写（wall_latency_s=0.0）
├── delivery.jsonl          # 官方文件，仍照常写（history_available=0）
├── sensors.json            # 官方文件，未变
├── sensor_contract.json    # 官方文件，未变
├── published_navigation.json / published_task.json
├── agent_cleanup.json      # 官方文件，未变
└── autopilot/
    ├── expert.jsonl        # 永远写：每帧一行监督标签
    ├── manifest.json       # 永远写：配置 + sensor ids + 总帧数
    ├── collection_error.txt# 仅在 dump 异常时写（不影响场景继续）
    ├── raw/                # 仅 IVFC_AUTOPILOT_DUMP_RAW=1
    │   └── 000000123.npz   #     key = sensor id，值 = decoded numpy 数组
    └── cameras/            # 仅 IVFC_AUTOPILOT_DUMP_CAMERAS=1
        └── front/
            └── 000000123.jpg
```

帧号用 `%09d`（CARLA snapshot frame），与 `controls.jsonl` / `delivery.jsonl` 的 `frame_id` 可直接 join。

## `expert.jsonl` 字段

每行一个 JSON 对象：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `frame_id` | int | CARLA `snapshot.frame` |
| `simulation_time` | float | `snapshot.timestamp.elapsed_seconds` |
| `control` | dict | 5 字段：`throttle`∈[0,1], `brake`∈[0,1], `steer`∈[-1,1], `reverse`:bool, `hand_brake`:bool。TM 分支来自 `vehicle.get_control()`；BasicAgent 分支来自 `run_step()` |
| `ego` | dict | `{x, y, yaw, speed}`：`x/y` 世界系米，`yaw` **弧度**，`speed` 速度模长 m/s（≥0） |
| `traj` | list[list[float]] | 6×2 ego 系 `[forward, lateral]`，0.5 s 间隔、共 3 s |
| `target_point` | list[float] | 1×2，沿路线前方 10 m 处的 ego 系点 |
| `next_target_point` | list[float] | 1×2，沿路线前方 20 m 处的 ego 系点 |
| `source` | str | 固定 `carla_autopilot` |

坐标约定（与本仓库 `sdk/examples/ivfc_agent/geometry.py` 完全一致）：

- 世界系 CARLA 左手：`x` 前、`y` 右、`z` 上；
- ego 系 `[forward, lateral]`：`forward = cos(yaw)·dx + sin(yaw)·dy`，
  `lateral = -sin(yaw)·dx + cos(yaw)·dy`，即 **lateral 正方向 = CARLA +y = 车辆右侧**；
- `traj` 是**累计位移**（相对当前 ego 位姿），不是逐段增量；
- 路线点来自 `self._global_plan_world_coord`，ego 先投影到折线求弧长 `s0`，
  再按 `s0 + max(speed, 1.5) × 0.5 × i`（`i=1..6`）等弧长重采样；不足路线末端时钳到终点。
  `speed` 下限 1.5 m/s 避免静止帧标签全塌成原点（同 `tools/collect_sft.py`）。

采集路径**不调用** `bridge.apply()` / `history.packet()`，因此 jsonl/npz/jpg 里是未经故障注入的
已解码传感器（6V BGRA + 5R + 1L + speed）；故障场景语义需用 `case.json` / `route_variants.json` 离线补标。

## `manifest.json` 示例

```json
{
  "schema_version": 1,
  "source": "carla_autopilot",
  "settings": {"enabled": true, "backend": "basic_agent", "tm_port": 8002,
               "dump_raw": false, "dump_cameras": true, "cameras": "front",
               "camera_ids": ["front"], "future_dt": 0.5, "future_count": 6},
  "sensor_ids": ["front", "rear", "front_left", ..., "lidar", "gps", "imu", "speed"],
  "camera_ids": ["front"],
  "frames": 1234,
  "skipped": 0
}
```

`frames` 每帧刷新（文件很小），并在 `destroy()` 时写最终值。

## 磁盘估算

固定 rig：6 路相机 1600×900 BGRA ≈ 5.76 MB/帧 → 6 路 ≈ 34.6 MB/帧；
LiDAR ≈ 0.2 MB/帧；5 路 radar ≈ 0.03 MB/帧；GNSS/IMU/speed 可忽略。

- 只写 `expert.jsonl`（默认）：单行约 500 B，**< 1 MB / 1000 帧**，可忽略；
- `IVFC_AUTOPILOT_DUMP_RAW=1`：npz 压缩后图像压缩率有限，按 30~35 MB/帧估。
  20 Hz × 60 s ≈ 1200 帧 → **约 36~42 GB / case**；请确认配额；
- `IVFC_AUTOPILOT_DUMP_CAMERAS=1` + `cameras=front`：1600×900 JPEG q85 ≈ 0.2~0.4 MB/帧
  → 1200 帧约 **240~480 MB / case**（推荐默认组合）；
- `cameras=all`：6 路 JPEG ≈ 1.2~2.4 MB/帧 → 1200 帧约 **1.5~3 GB / case**。

建议先跑 `IVFC_AUTOPILOT_DUMP_CAMERAS=1 IVFC_AUTOPILOT_CAMERAS=front` 验证 BasicAgent 是否沿官方路线，
确认轨迹合理后再开 raw 全量落盘。

## TM vs BasicAgent

默认 `basic_agent`：它显式 `set_global_plan()` 官方 waypoint 列表，逐帧 `run_step()` 跟踪，
路线一致性高，是正式采集推荐分支。代价是速度/换道行为更保守。

`tm` 分支只调用 `set_autopilot(True, port)`。**CARLA 的 TrafficManager 没有
`set_destination()` 方法**（那是 `BasicAgent`/`BehaviorAgent` 的方法），所以 TM 无法指定终点，
只会随机漫游、不沿官方路线。它只保留用于冒烟测试，不要用于生产采集。
单测 `test_remote_agent.py` 用 mock 覆盖两个分支。
