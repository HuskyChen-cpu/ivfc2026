# PACR evaluator validation：本地 evaluate.py 也会拒绝 S7 的 5 radar

更新：2026-12-15  
来源：`lensfa-lzd/Bench2Drive-PACR` 的 `tools/evaluate.py`、`b2d_pacr/queue.py`、`b2d_pacr/runner.py`、`Bench2Drive/.../leaderboard_evaluator.py`、`agent_wrapper.py`、`agents/diffad/agent.py`。CPU-only；未跑 CARLA/GPU。  
结论先行：Round 166 留下的“本地 evaluate.py 是否绕过 sensor validation”现在有答案：**不绕过**。`tools/evaluate.py` 调 `b2d_pacr.queue.execute`，queue/runner 启动 `leaderboard_evaluator.py`；runner **不传 `--track`**，evaluator 默认 **`--track SENSORS`**，DiffAD agent `track = Track.SENSORS`；evaluator 在初始化 sensors 时调用 **`validate_sensor_configuration()`**。SENSORS 上限是 **8 camera / 2 LiDAR / 4 radar**，S7 fixed-rig 是 **6V + 1L + 5R** → **5 radar > 4**，会抛 `SensorConfigurationInvalid: Too many sensor.other.radar used! ...`。所以 S7 不能直接跑 PACR；必须先去掉/合并一个 radar，或改 agent/evaluator 的验证逻辑（不建议）。

---

## 1. 代码路径

| 层 | 证据 |
|---|---|
| `tools/evaluate.py` | `from b2d_pacr.queue import execute`；`--vehicle` 选择 profile |
| `b2d_pacr/runner.py` | `EVALUATOR = B2D / ".../leaderboard_evaluator.py"`；command 只有 `--routes/--agent/--agent-config/--checkpoint/--debug-checkpoint/--port/--traffic-manager-port/--gpu-rank`，**没有 `--track`** |
| `leaderboard_evaluator.py` | `from leaderboard.autoagents.agent_wrapper import ... validate_sensor_configuration`；`validate_sensor_configuration(self.sensors, track, args.track)`；argparse `--track` default **`SENSORS`** |
| `agents/diffad/agent.py` | `self.track = Track.SENSORS` |
| `agent_wrapper.py` | `validate_sensor_configuration` 按 track 选择 `QUALIFIER_SENSORS_LIMITS` 或 `SENSORS_LIMITS`；超限抛 `SensorConfigurationInvalid("Too many {} used! ...")` |

环境变量：

```python
env.update(
    ...
    CHALLENGE_TRACK_CODENAME="SENSORS",
    ...
)
```

## 2. 限制

| 类型 | QUALIFIER 上限 | SENSORS 上限 | S7 fixed-rig |
|---|---:|---:|---:|
| sensor.camera.rgb | 4 | 8 | **6** |
| sensor.lidar.ray_cast | 1 | 2 | **1** |
| sensor.other.radar | 2 | 4 | **5** |
| sensor.other.gnss | 1 | 1 | 1 |
| sensor.other.imu | 1 | 1 | 1 |

- `tools/evaluate.py` 默认 `--vehicle passenger`，但没有 `--track MAP`；runner 仍不传 track，默认 SENSORS；
- 即使传 MAP（`Track.MAP`），`agent_track == Track.MAP` 且 `selected_track == 'MAP'` 时，`sensor_limits = SENSORS_LIMITS`（只有 qualifier tracks 才用更严的 QUALIFIER 限制）；
- 因此 **5 radar 在任何常规 track 下都超 4**；
- S7 的 6 camera 在 SENSORS 下 OK，但在 QUALIFIER 下也超 4。

## 3. 对 S7 的结论

- **不能直接拿 S7 fixed-rig 6V+1L+5R 跑 PACR**；evaluator 会在 sensor 初始化时拒绝；
- 需要：
  1. 去掉/合并一个 radar（≤4），并相应更新 agent sensor 列表；
  2. 或自定义 evaluator/agent（不建议，偏离官方规则）；
  3. 或只报告本地绕过验证的结果，并明确标注“非官方 challenge 配置”；
- 即使 sensor 数量通过，micro/performance/van 仍只 remap 6 相机 x/y/z；LiDAR/radar 保留 MKZ mount，FOV/旋转不 remap；
- 因此 PACR 四车结果不能直接当 S7 fixed-rig 四车结论。

## 4. 对 S5 的判断

- PACR 不是施工区专用评测；
- 该检查只影响 S7 在 PACR 上的传感器合规性；
- 对 S5 施工区评测没有直接影响。

## 5. CPU-only 校验

```text
OK: PACR evaluator sensor-validation path (CPU only).
  tools/evaluate.py -> queue -> runner -> leaderboard_evaluator.py
  runner does not pass --track; evaluator default is SENSORS
  DiffAD track = Track.SENSORS; SENSORS max radar=4
  S7 6V+1L+5R -> 5 radar > 4 => SensorConfigurationInvalid
  no CARLA/GPU
```

测试：`experiments/ad_models/test_pacr_evaluator_validation.py`。  
快照：`repos/ad_models/pacr/bench2drive_pacr/{leaderboard_evaluator.py,runner.py,queue.py,tools_evaluate.py,diffad_agent.py}`。

## 6. 限制

- 静态代码路径检查，未实际启动 CARLA/leaderboard；
- 未实际触发 `SensorConfigurationInvalid` 异常（需要 CARLA agent 初始化）；
- 未检查 ROS/其他 agent 的 `track` 字段；
- 未修改 PACR 代码。

## 7. 参考

- <https://github.com/lensfa-lzd/Bench2Drive-PACR>
- `PACR_SENSOR_PROFILE.md`
- `repos/ad_models/pacr/bench2drive_pacr/`
- `experiments/ad_models/test_pacr_evaluator_validation.py`
