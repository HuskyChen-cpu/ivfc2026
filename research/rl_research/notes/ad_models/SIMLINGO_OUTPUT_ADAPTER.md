# SimLingo 输出适配：10×2 speed wps → 6×2 @0.5s

更新：2026-12-12  
来源：`PCLA/pcla_agents/simlingo/agent_simlingo.py`、`simlingo_training/models/adaptors/adaptors.py`、`config_simlingo_base.py`。只读；未跑 CARLA/GPU。  
结论先行：SimLingo 的 `pred_speed_wps` 是 **10×2 ego-frame 位置，0.25s 间隔**，本身就是一条 2.5s 轨迹；AutoMoT 6×2 应取索引 **[1,3,5,7,9]** 得到 0.5–2.5s，再线性外推 3.0s。`pred_route` 是 **20×2 转向参考**，不是 6×2 轨迹；不要拿 route 直接当 traj。横向符号保持原样，上 CARLA 前做单帧 sign smoke。

---

## 1. 源码事实

`agent_simlingo.py::run_step()`：

```python
pred_speed_wps, pred_route, language = self.model(model_input)
...
steer, throttle, brake = self.control_pid(pred_route, gt_velocity, pred_speed_wps)
```

`control_pid()`：

```python
speed_waypoints = speed_waypoints[0].data.cpu().numpy()
one_second = int(self.config.carla_fps // (self.config.wp_dilation * self.config.data_save_freq))
half_second = one_second // 2
desired_speed = np.linalg.norm(
    speed_waypoints[half_second - 2] - speed_waypoints[one_second - 2]
) * 2.0
...
route_interp = self.interpolate_waypoints(route_waypoints.squeeze())
steer = self.turn_controller.step(route_interp, speed)
```

配置：

```python
self.carla_fps = 20
self.wp_dilation = 1
self.data_save_freq = 5
```

因此：

- `one_second = 20 // (1*5) = 4`；
- `half_second = 2`；
- 速度目标取 `speed_waypoints[0]` 与 `[2]` 的距离 ×2；
- 即 speed wps 的间隔是 **0.25s**，10 个点覆盖 **2.5s**。

`DrivingAdaptor`：

```python
self.future_speed_waypoints = 10
self.sizes['speed_wps'] = self.future_speed_waypoints
```

`pred_route` 的 `future_waypoints = 20`，用于 `interpolate_waypoints()` 的转向参考，不是纵向轨迹。

---

## 2. 6×2 适配

```python
def speed_wps_to_6x2(speed_wps):
    # speed_wps: [10, 2] @ 0.25 s
    base = speed_wps[[1, 3, 5, 7, 9]]      # 0.5, 1.0, 1.5, 2.0, 2.5 s
    extra = base[-1] + (base[-1] - base[-2])  # 3.0 s linear extrapolation
    return np.vstack([base, extra])        # [6, 2] @ 0.5 s
```

CPU 测试（`test_simlingo_output_adapter.py`）：

```text
OK: SimLingo output adapter (CPU only).
  speed_wps 10x2 @0.25s -> 6x2 @0.5s (indices 1,3,5,7,9 + 3.0s extrapolation)
  route 20x2 is for steering, not the 6x2 trajectory
  control_pid uses speed_wps[0]/[2] -> desired speed
  preserve raw y; sign smoke required before CARLA
```

数值例子：8m/s 匀速，0.25s 步长 2m，`speed_wps = [2,4,...,20]`；采样后 `[4,8,12,16,20]`，外推 3.0s = **24m**。

---

## 3. 边界情况

- `pred_speed_wps is None`：不能直接构造 6×2；回退到 `pred_route` + 当前速度/规则速度，或返回安全停车。
- `pred_route is None`：横向回退到 speed wps 的几何路径，或规则后备。
- speed wps 末端速度过低/为 0：3.0s 外推会重复最后点；应检测并返回停止/短轨迹，而不是重复点。
- 横向符号：保持 raw y，不翻转；上 CARLA 前用单帧左/右弯做 sign smoke。
- 不要把 `pred_route` 的 20 个点直接截断成 6×2：route 是 steering 参考，间距/时间语义不同。

---

## 4. 对 S7 的影响

- SimLingo 输出适配的 **trajectory 部分已完成 CPU 检查**；
- 仍需输入侧：FOV110/外参覆盖、底部裁剪、InternVL2 dynamic preprocess；
- 仍需 CARLA 单帧 smoke：确认 `pred_speed_wps` 实际形状/坐标系、route 与 speed wps 是否一致；
- SimLingo 仍是 SafeDriveVLA 的低成本 baseline，不是 S7 首选。

---

## 5. 参考

- `PCLA/pcla_agents/simlingo/agent_simlingo.py`
- `PCLA/pcla_agents/simlingo/simlingo_training/models/adaptors/adaptors.py`
- `PCLA/pcla_agents/simlingo/config_simlingo_base.py`
- `experiments/ad_models/test_simlingo_output_adapter.py`
- `SIMLINGO_INPUT_CONTRACT.md`、`SIMLINGO_SPEED_WPS_CONTRACT.md`、`SAFEDRIVEVLA_NOTE.md`
