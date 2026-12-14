# AlignDrive 输出适配：15×2 @5Hz，不是 2m 空间路径

更新：2026-12-13  
来源：`repos/ad_models/aligndrive/{inference_config.py,longitudinal_planning_module.py}`、`leaderboard/team_code/aligndrive_b2d_agent.py`。只读/CPU 实现与校验；未跑 CARLA/GPU。  
结论先行：AlignDrive 的 `waypoints` 是 **15 个绝对位置，5Hz（0.2s），3s horizon**，不是 2m 空间路径。转 AutoMoT 6×2 @0.5s 只需**换轴/符号 + 时间插值**，**不需要**像 SparseDriveV2 那样做速度积分。不能直接复用 SparseDriveV2 的 adapter。

---

## 1. 事实

`longitudinal_planning_module.py`：

```python
temporal_stride = int(temporal_grand.split('_')[2])   # interval_2 -> 2
decoded_output['waypoints_timestep'] = ... temporal_stride / 10.0  # 0.2s
```

- `waypoints` 在 closed-loop 下由 `project_stepwise_waypoints_to_drivepath` 后做差分，再在 `process_waypoints()` 里 `np.cumsum` 成绝对位置；
- 15 个点 × 0.2s = **3.0s**；
- `inference_config.py` 的 `valid_waypoints=6` 只是 PID 控制只用前 6 个，不改变 15×2 的输出；
- 数据转换器的 `spatial_intervals_m=[2,5]` 是另一条空间分支，不是 `waypoints` 的时间步长。

---

## 2. 正确转换

```python
# [lateral, forward] -> [forward, lateral]
path = np.stack([wp[:, 1], -wp[:, 0]], axis=-1)

src_t = np.arange(1, 16) * 0.2   # 0.2..3.0s
out_t = np.arange(1, 7) * 0.5    # 0.5..3.0s

x = np.interp(out_t, src_t, path[:, 0])
y = np.interp(out_t, src_t, path[:, 1])
traj_6x2 = np.stack([x, y], axis=-1)
```

- 不需要速度积分；
- 不需要前置 ego 原点（第一个源点是 0.2s，目标 0.5s 在 0.2–3.0s 内）；
- 目标 3.0s 正好等于最后一个源点，`np.interp` 端点安全。

---

## 3. 参考实现

`experiments/ad_models/aligndrive_output_adapter.py`：

```python
from aligndrive_output_adapter import aligndrive_to_automot_6x2

traj = aligndrive_to_automot_6x2(output["waypoints"])  # (15,2) -> (6,2)
```

---

## 4. CPU-only 校验

```text
OK: AlignDrive planning-output adapter (CPU only).
  waypoints: (15,2) absolute @5Hz (0.2s), 3s horizon
  [lateral, forward] -> [forward, lateral] = [wp[:,1], -wp[:,0]]
  target 0.5s: time interpolation, no speed integration
  5m/s -> 2.5..15m; 10m/s -> 5..30m; zero -> origin
  => 15x2 @5Hz -> 6x2 @0.5s; sign/position smoke still needed
```

测试覆盖：

- 5m/s 直路 → 2.5, 5, 7.5, 10, 12.5, 15m；
- 10m/s → 5..30m；
- 零速 → 原点；
- 横向 +1 → 输出 lateral -1；
- 曲线与手写 `np.interp` 一致；
- 形状/超 horizon 抛 `ValueError`。

---

## 5. 与 SparseDriveV2 的区别

| 项 | AlignDrive | SparseDriveV2 |
|---|---|---|
| `waypoints` 语义 | 15×2 **绝对位置** | `lat_reg_final` 15×2 **1m 空间路径** |
| 时间 | **5Hz（0.2s）** | 无时间，需 `lon_reg_final` 6×m/s |
| 转 6×2 | 换轴 + **时间插值** | 换轴 + **速度积分 + 路径插值** |
| 复用 adapter | ❌ 不能 | `sparsedrivev2_output_adapter.py` |

---

## 6. 限制

- 左/右符号和位置仍需 CARLA 单帧 smoke；
- 15×2 的绝对位置是否含 ego 原点未实测（第一点 0.2s，不是原点）；
- FOV/K/相机位置仍需 fixed-rig 替换；
- checkpoint/VRAM/延迟未实测；
- 未跑 CARLA/GPU。

---

## 7. 参考

- `experiments/ad_models/aligndrive_output_adapter.py`
- `experiments/ad_models/test_aligndrive_output_adapter.py`
- `repos/ad_models/aligndrive/longitudinal_planning_module.py`
- `repos/ad_models/aligndrive/inference_config.py`
- `ALIGNDRIVE_NOTE.md`、`SPARSEDRIVEV2_OUTPUT_ADAPTER.md`
