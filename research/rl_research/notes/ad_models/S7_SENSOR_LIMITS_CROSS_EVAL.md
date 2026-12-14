# S7 sensor limits 跨评测器：5 radar 超过所有本地 Leaderboard/B2D/PACR wrapper

更新：2026-12-15  
来源：本地 `leaderboard_0916`、`carla_garage`、`safedrive_vla` 第三方 B2D、`PACR`、`interfuser` 的 `agent_wrapper*.py`；S7 rig JSON。CPU-only；未跑 CARLA/GPU。  
结论先行：**5 radar 不是 PACR 特例**。所有本地主要评测器的 `SENSORS_LIMITS` 都把 `sensor.other.radar` 上限设为 **4**（`QUALIFIER` 为 **2**）；InterFuser 更旧，直接上限 **2**。S7 fixed-rig 是 **6 cameras + 1 LiDAR + 5 radar**：6 camera ≤ 8、1 LiDAR ≤ 2 都通过，**只有 5 radar 超所有主要 wrapper 的上限**。因此 S7 在任何官方 B2D/Leaderboard/PACR/Longest6 评测前，必须把暴露给 evaluator 的 radar 数量降到 **≤4**（或改 evaluator/走非官方路径，但不建议）。

---

## 1. 本地 wrapper 限制

| 评测器 / wrapper | camera rgb | LiDAR | radar |
|---|---|---:|---:|
| `leaderboard_0916` | 4 / 8 | 1 / 2 | **2 / 4** |
| `carla_garage` | 4 / 8 | 1 / 2 | **2 / 4** |
| `carla_garage_local` | 4 / 8 | 1 / 2 | **2 / 4** |
| `safedrive_vla` 第三方 B2D | 4 / 8 | 1 / 2 | **2 / 4** |
| `PACR` | 4 / 8 | 1 / 2 | **2 / 4** |
| `interfuser` | 10 | 1 | **2** |

格式为 `QUALIFIER / SENSORS`；InterFuser 只有一个旧上限。

---

## 2. S7 fixed-rig

| 类型 | S7 | 主要 wrapper 上限 | 结果 |
|---|---:|---:|---|
| camera | 6 | 8 | 通过 |
| LiDAR | 1 | 2 | 通过 |
| radar | **5** | **4** | **超限** |
| GNSS | 1 | 1 | 通过 |
| IMU | 1 | 1 | 通过 |

- S7 rig JSON：6 相机 + 1 LiDAR + **5 radar**（FRONT / FL / FR / BL / BR）+ IMU/GPS；
- 任何本地主评测器（B2D/Leaderboard/PACR/Longest6 所用 wrapper）在 `validate_sensor_configuration()` 下都会把 5 radar 判为超限；
- Round 168 已在 PACR 本地 `tools/evaluate.py` 路径确认：不绕过验证。

---

## 3. 对 S7 的影响

- **B2D 0.0.4 / Bench2Drive、PACR、Longest6、carla_garage** 评测都需要 ≤4 radar；
- 6 相机 + 1 LiDAR 不需要减；
- 可选方案：
  1. 去掉一个 radar（例如后左/后右之一），或把两个后雷达合并为 1 个；
  2. agent 的 `sensors()` 只暴露 4 个 radar，内部不再依赖第 5 个；
  3. 改 evaluator/走自定义非官方评测（不建议，结果不可与官方横比）；
- 在解决前，S7 的“官方评测”与“5 radar 硬件完整配置”之间存在契约冲突；需要协调方确认 S7 最终提交的传感器清单；
- S7 模型本身的 6V 输入/输出不受影响，问题在 evaluator 的 sensor limit。

---

## 4. 对 S5 的影响

- S5 教师/数据采集不是 B2D/Leaderboard challenge 的 sensor validation 路径；
- 但若 S5 数据采集/评测复用同一 leaderboard wrapper，也会受 5 radar 限制；
- S5 自身施工区逻辑不受影响。

---

## 5. CPU-only 校验

```text
OK: S7 sensor limits across local evaluators (CPU only).
  leaderboard_0916   camera=[4, 8] lidar=[1, 2] radar=[2, 4]
  carla_garage       camera=[4, 8] lidar=[1, 2] radar=[2, 4]
  carla_garage_local camera=[4, 8] lidar=[1, 2] radar=[2, 4]
  safedrive_b2d      camera=[4, 8] lidar=[1, 2] radar=[2, 4]
  pacr               camera=[4, 8] lidar=[1, 2] radar=[2, 4]
  interfuser         camera=[10] lidar=[1] radar=[2]
  S7 fixed-rig: 6 cameras / 1 LiDAR / 5 radar
  blocker: 5 radar > every major wrapper's max 4 (InterFuser max 2)
  no CARLA/GPU
```

测试：`experiments/ad_models/test_s7_sensor_limits_cross_eval.py`。

---

## 6. 限制

- 静态扫描本地 wrapper 源码，未实际启动 CARLA/evaluator；
- 未覆盖所有第三方 fork；
- 未检查 S7 主 agent 的 `sensors()` 暴露清单（本调研不改主 agent）；
- 未修改任何 evaluator/agent。

---

## 7. 参考

- `leaderboard_0916/leaderboard/autoagents/agent_wrapper.py`
- `carla_garage/leaderboard_autopilot/leaderboard/autoagents/agent_wrapper.py`
- `safedrive_vla/third_party/bench2drive/leaderboard/leaderboard/autoagents/agent_wrapper.py`
- `pacr/bench2drive_pacr/agent_wrapper.py`
- `interfuser/leaderboard/leaderboard/autoagents/agent_wrapper.py`
- `sdk/ivfc_mkz_scene0061_rig.json`
- `experiments/ad_models/test_s7_sensor_limits_cross_eval.py`
