# HiP-AD 输出适配：6×2 @5Hz 只有 1.2s，后 1.8s 需外推

更新：2026-12-13  
来源：`repos/ad_models/hipad/{b2d_agent.py,stage2_config.py}`、`bench2drive/leaderboard/team_code/pid_controller.py`。只读/CPU 实现与校验；未跑 CARLA/GPU。  
结论先行：HiP-AD 的 `plan_speed_5hz` 是 **6×2 绝对位置，5Hz（0.2s），horizon 1.2s**。转 AutoMoT 6×2 @0.5s（3s）时，前 1.2s 可插值，后 1.8s 只能用**常速度外推**；这是备用方案，不能替代 AlignDrive 的真实 3s 输出。

---

## 1. 事实

`b2d_agent.py`：

```python
plan_temp_name = 'plan_speed_5hz'
plan_spat_name = 'plan_spat_2m'
pred_temp_traj = outputs[0]['img_bbox'][plan_temp_name]  # (6,2) @5Hz
pred_spat_traj = outputs[0]['img_bbox'][plan_spat_name]
pidcontroller.control_pid(pred_temp_traj, pred_spat_traj, ...)
```

- `fut_ts=6`、`ego_fut_ts=6`；
- `waypoint_time=0.2`；
- 6×0.2s = **1.2s**；
- PID 把 waypoints 当绝对位置（用 `norm((wp[i+1]+wp[i])/2)` 做转向）；
- 输出帧约定与 SparseDriveV2/AlignDrive 相同：`[lateral, forward]`。

---

## 2. 转换

```python
# [lateral, forward] -> [forward, lateral]
path = np.stack([wp[:, 1], -wp[:, 0]], axis=-1)

src_t = np.arange(1, 7) * 0.2   # 0.2..1.2s
out_t = np.arange(1, 7) * 0.5   # 0.5..3.0s

x = np.interp(out_t, src_t, path[:, 0])
y = np.interp(out_t, src_t, path[:, 1])

# 超出 1.2s：用最后一段的常速度外推
vel = (path[-1] - path[-2]) / 0.2
extra = out_t > 1.2
x[extra] = path[-1, 0] + vel[0] * (out_t[extra] - 1.2)
y[extra] = path[-1, 1] + vel[1] * (out_t[extra] - 1.2)
```

- 前 1.2s：时间插值；
- 后 1.8s：常速度/常方向外推；
- 没有使用 `plan_spat_2m`；如果后续要用空间路径，需要单独融合。

---

## 3. 参考实现

`experiments/ad_models/hipad_output_adapter.py`：

```python
from hipad_output_adapter import hipad_to_automot_6x2

traj = hipad_to_automot_6x2(output["plan_speed_5hz"])  # (6,2) -> (6,2)
```

---

## 4. CPU-only 校验

```text
OK: HiP-AD planning-output adapter (CPU only).
  plan_speed_5hz: (6,2) absolute @5Hz (0.2s), 1.2s horizon
  [lateral, forward] -> [forward, lateral] = [wp[:,1], -wp[:,0]]
  first 1.2s interpolated; later constant-velocity extrapolation
  5m/s -> 2.5..15m; 10m/s -> 5..30m; zero -> origin
  => fallback only; AlignDrive has a real 3s horizon
```

测试覆盖：

- 5m/s 直路 → 2.5..15m；
- 10m/s → 5..30m；
- 零速 → 原点；
- 横向 +1 → 输出 lateral -1；
- 曲线常速度外推；
- 形状错误抛 `ValueError`。

---

## 5. 与 AlignDrive 的区别

| 项 | HiP-AD | AlignDrive |
|---|---|---|
| 输出 | `plan_speed_5hz` 6×2 @5Hz（1.2s） | 15×2 @5Hz（3s） |
| 转 6×2 | 前 1.2s 插值 + 后 1.8s 外推 | 全程 3s 插值 |
| 信息量 | 只有 1.2s 观测 | 3s 观测 |
| 定位 | 备用 | 6V 首选 |

---

## 6. 限制

- 外推没有新信息，3s 末端可能偏离真实轨迹；
- `plan_spat_2m` 未融合；
- 左/右符号和位置仍需 CARLA 单帧 smoke；
- FOV/K/相机位置仍需 fixed-rig 替换；
- checkpoint/VRAM/延迟未实测；
- 未跑 CARLA/GPU。

---

## 7. 参考

- `experiments/ad_models/hipad_output_adapter.py`
- `experiments/ad_models/test_hipad_output_adapter.py`
- `repos/ad_models/hipad/b2d_agent.py`
- `HIPAD_NOTE.md`、`ALIGNDRIVE_OUTPUT_ADAPTER.md`
