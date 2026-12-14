# SimLingo 输出契约修正：`pred_speed_wps` 是 10×2，不是 11×2

更新：2026-12-12  
来源：`PCLA/pcla_agents/simlingo/simlingo_training/models/adaptors/adaptors.py`、`dataset_base.py`、`agent_simlingo.py`。只读，未加载权重、未跑 CARLA/GPU。  
结论先行：`pred_route` 是 **20×2**；`pred_speed_wps` 是 **10×2** 的 2D waypoint 序列，不是 11×2，也不是标量速度。`control_pid` 用 `wp[0]` 和 `wp[2]` 估计 desired speed（0.25s 间隔 × 2 步 = 0.5s）。旧笔记写“11 speed wps”是错的，adapter 不能按 11 点分配/索引。

---

## 1. 源码证据

`DrivingAdaptor.__init__()`：

```python
if predict_route_as_wps:
    self.future_waypoints = 20          # route head: 20x2
...
self.future_speed_waypoints = 10        # speed head: 10x2
self.query_embeds_speed = nn.Parameter(
    torch.randn((1, self.future_speed_waypoints, hidden_size)))
self.speed_wps_head = ...
self.sizes['speed_wps'] = self.future_speed_waypoints
```

所以：

- `route` head：**20 点**；
- `speed_wps` head：**10 点**，`speed_wps_mode='2d'` 时输出 `(B, 10, 2)`。

数据集侧：

```python
# dataset_base.py
data['waypoints'] = np.array(waypoints[1:-1])
```

`pred_len=11`、`hist_len=1` 时，加载 12 帧，去掉首尾 → **10 个 future waypoints**，与 head 的 10 一致。

`agent_simlingo.py::control_pid()`：

```python
one_second = int(self.config.carla_fps // (self.config.wp_dilation * self.config.data_save_freq))
# carla_fps=20, wp_dilation=1, data_save_freq=5 -> one_second=4
half_second = one_second // 2  # 2

desired_speed = np.linalg.norm(
    speed_waypoints[half_second - 2] - speed_waypoints[one_second - 2]) * 2.0
# = norm(wp[0] - wp[2]) * 2
```

`wp[0]` 到 `wp[2]` 间隔 2 步，每步 `data_save_freq/carla_fps = 5/20 = 0.25s`，合计 **0.5s**；`*2` 得到 m/s。

---

## 2. 旧笔记错在哪

旧结论：

> 输出是 20 route + **11 speed wps** + language。

实际：

> 输出是 20 route + **10 speed wps (2D waypoints)** + language。

`pred_len=11` 是时间步配置（包含当前帧的窗口），不是 speed head 的输出长度。`waypoints[1:-1]` 去掉当前帧和最后一帧后是 10。

影响：

1. adapter 若按 11×2 分配 buffer，会多一个点；若再索引 `wp[10]` 会越界。
2. `speed_wps` 不是标量速度，不能直接当 `desired_speed` 数组；要用 2D 位置差分。
3. `speed_wps` 只覆盖 10 个 0.25s 步（约 2.5s），AutoMoT `traj` 需要 6 个 0.5s 点（3s）；不能直接每 2 个取一个后就得到 6 个点（10 点每 2 个取一个约 5 点），需要：
   - 用 `pred_route` + `desired_speed` 按弧长/时间采样 6×2（现有 `test_simlingo_actual_contract.py` 的思路），或
   - 对 `speed_wps` 做时间重采样 + 末端外推。

---

## 3. 正确的适配建议

```python
# SimLingo model output
pred_route      # (1, 20, 2) or (20, 2)
pred_speed_wps  # (1, 10, 2) or (10, 2)

# desired speed, same as control_pid
desired_speed = np.linalg.norm(pred_speed_wps[2] - pred_speed_wps[0]) * 2.0

# AutoMoT traj: use route + desired_speed for 6 points at 0.5s
times = np.arange(1, 7) * 0.5
distances = desired_speed * times
traj = sample_route_by_arc(pred_route, distances)
```

注意：

- `pred_route` 是 20×2 等间距 route，`pred_speed_wps` 是 10×2 future waypoints；两者不是同一时间轴。
- `pred_speed_wps` 的横向分量也可用于短暂的横向轨迹，但 AutoMoT 6×2 更稳妥的是沿 `pred_route` 按 desired speed 采样。
- 如果直接用 `pred_speed_wps` 构造 6×2，必须显式处理 2.5s 到 3.0s 的外推，并确认坐标系（ego，x 前/y 右）。

---

## 4. CPU-only 校验

`experiments/ad_models/test_simlingo_speed_wps_contract.py` 用 `ast` 读取本地源码：

```text
OK: SimLingo speed-waypoint contract (CPU only).
  future_speed_waypoints: 10 (10x2, not 11x2)
  future_route_points: 20
  dataset waypoints[1:-1]: present
  control_pid uses wp[0] and wp[2] -> 8.0 m/s
  time spacing: 0.25 s; AutoMoT 6x2 @0.5 s needs resampling/extrapolation
```

这不是模型输出实测；是源码契约校验。

---

## 5. 参考

- `PCLA/pcla_agents/simlingo/simlingo_training/models/adaptors/adaptors.py`（`future_speed_waypoints=10` / `future_waypoints=20`）
- `PCLA/pcla_agents/simlingo/simlingo_training/dataloader/dataset_base.py`（`waypoints[1:-1]`）
- `PCLA/pcla_agents/simlingo/agent_simlingo.py`（`control_pid` / `interpolate_waypoints`）
- `experiments/ad_models/test_simlingo_speed_wps_contract.py`
- `experiments/ad_models/test_simlingo_actual_contract.py`
- `ORION_SIMLINGO_COMPAT.md`
