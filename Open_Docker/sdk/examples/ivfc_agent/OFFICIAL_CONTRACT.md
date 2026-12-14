# 官方 Agent 范式合规对照

本文逐条对照 `参赛者手册v2.0`、`sdk/server.py`、`sdk/public_contract.py` 与
`sdk/check_client.py`，说明本框架如何满足官方要求。

## 1. 入口与镜像

| 官方要求 | 本框架 |
| --- | --- |
| 算法文件提供可无参数构造的 `Agent` 类 | `sdk/examples/agent.py` 中 `class Agent(DrivingAgent)`，构造函数无参数 |
| 入口保持 `python -m sdk.server --agent /app/agent.py` | `sdk/examples/Dockerfile` 的 `ENTRYPOINT` 完全一致 |
| 工作目录 `/app`，用户 `1000:1000` | Dockerfile 使用 `WORKDIR /app`、`USER 1000:1000` |
| 镜像平台 `linux/amd64` | 构建脚本与文档统一加 `--platform linux/amd64` |
| 根文件系统只读 | 代码只写 `/output`，失败时回退 `/tmp`；Dockerfile 设置 `PYTHONDONTWRITEBYTECODE=1` |
| 镜像内自带模型与依赖 | `Dockerfile`/`Dockerfile.automot` 均在构建阶段安装并复制 |

## 2. 生命周期

官方顺序：`Reset → 多次 Step → Close`，同一进程支持多个回合。

| 方法 | 本框架实现 |
| --- | --- |
| `reset(request)` | `DrivingAgent.reset` → `_reset_runtime_state` / `_init_perception` / `_init_backend` / `_log_reset` |
| `run_step(request)` | `DrivingAgent.run_step` → 解码、BEV、策略、控制、安全、遥测 |
| `close()` | 写 close 事件并关闭 logger，随后 `_reset_runtime_state()` 清空回合级状态（history / 位姿 / 安全层等）；**backend 刻意保留**以避开官方 Reset 的 120 s 超时，进程退出时由 OS 回收显存；之后可再次 `reset` |

生命周期测试：`tests/test_runtime_fake.py::test_reset_twice_reuses_agent` 与
`test_close_then_reset` 覆盖连续 Reset、Close 后再 Reset。

## 3. Reset 请求

`DrivingAgent.reset` 读取并使用：

- `episode_id`、`simulation_dt`
- `sensors`（固定 rig 规格列表）→ `SensorRegistry`
- `navigation.routes.dense`（world + GPS 双折线）→ `RouteTracker`
- `map.content`（只统计长度，不解析 OpenDRIVE）
- `task`（可为 `None`，原样写入遥测）
- `history` 配置（实际历史帧从 Step 的 `history` 列表读取）

## 4. Step 请求

| 官方字段 | 本框架处理 |
| --- | --- |
| `episode_id` / `frame_id` | 不修改；日志使用请求帧号 |
| `simulation_time` | 作为预测/安全判据的时间基准 |
| `sensors[*].data/valid/timestamp/frame_id` | `sensors.decode_observation` 统一校验，过期标记 `stale` |
| `history`（最多 2 帧，oldest→newest） | `decode_history_rgb` 解码 front 并播种 `ObservationBuffer`；只读请求字段，不修改 Reset/Step 请求 |

历史帧范式：缓存按 `IVFC_HISTORY_STRIDE=10`（20Hz 下 0.5s）取 4 帧，与训练侧
`precompute_automot_features.py --stride 10` 一致。前约 15 步官方只给 2 帧
history，凑不齐训练窗口时保留最新可用真实帧，并在最旧一侧用最旧真实帧重复填充
到 4 帧（例如 2 帧 → `[f0, f0, f0, f1]`），保证 Base 模型输入恒为 4 帧；一次
warning + step 遥测 `history_degraded=true` / `history_indices` 记录降级。
`IVFC_HISTORY_STRIDE=5` 可回退旧的 0.25s 行为。
| `task` | 可为 `None`；放入 `Observation.task` 与 `ModelInput.task` |

传感器处理：

- 相机 BGRA `uint8[900,1600,4]` → RGB；`front` 保留全分辨率供 BEV encoder。
- LiDAR `float32[N,4]` → ego 系 → 1×256×256 直方图 BEV。
- Radar `float32[N,4]`（depth/altitude/azimuth/velocity）→ 可选 2 通道 BEV；默认不融合。
- GPS/IMU/speed 按官方 dtype 读取，GPS 失效时进入有限时间航位推算。

## 5. 控制返回

`sdk/public_contract.py::validate_control` 要求：

```python
set(control) == {'throttle','brake','steer','reverse','hand_brake'}
type(throttle/brake/steer) in (int, float)  # 普通 Python 标量
0 <= throttle <= 1
0 <= brake <= 1
-1 <= steer <= 1
type(reverse) is bool
type(hand_brake) is bool
```

本框架统一通过 `controller.sanitize_control` 返回：

```python
{
    'throttle': float,
    'brake': float,
    'steer': float,
    'reverse': bool,
    'hand_brake': bool,
}
```

`tests/test_runtime_fake.py` 对五个字段逐项断言 Python 原生类型与范围。
任何异常路径都返回 `make_stop_control()`，不会让 Step 抛出。

## 6. 时序与资源

| 官方要求 | 本框架 |
| --- | --- |
| 20 Hz，`simulation_dt=0.05` | 从 Reset 读取，默认 0.05 |
| Step 默认墙钟超时 30s | 实测单步约 8.7ms（rule），AutoMoT 另计 |
| `/output` 可写 | `EventLogger` 写 `agent_events.jsonl`；不可写回退 `/tmp` |
| 算法 CPU/内存限制 | 轻量镜像约 251MB，单步内存稳定 |

## 7. 官方自检命令

```bash
python controller.py \
  --agent-image myteam/model:framework-v8 \
  --agent-gpu none --agent-cpus 2 \
  --check-only --view none
```

结果：`exit=0`，`sdk_check` passed。自检内部使用官方
`validate_control`，两个回合、每回合 Reset + 6 Step + Close。

## 8. 仍然需要真实权重验证的部分

AutoMoT 重后端的接口、prompt、BEV 输入与官方实现逐行对齐，但仓库未附带
权重，需从 `Oscar-Huang/AutoMoT` 下载后做一次真实推理与显存/延迟压测。
