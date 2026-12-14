# S7 横向符号契约：`[forward, left]` 文档 vs CARLA `+y=right` 实际

更新：2026-12-12  
来源：`Open_Docker/sdk/examples/ivfc_agent/{geometry,controller,contracts,expert_avoidance}.py`、`PCLA/pcla_agents/{orion,minddrive}` 的 dataset/PID 源码，以及 Drivetransformer 的 B2D 预处理。只读，未跑 CARLA/GPU。  
结论先行：**AutoMoT 实际执行层是 `[forward, lateral]`，`+y = CARLA 右侧`；`contracts.py` 里写的 `[forward, left]` 是误导性注释。** 按 B2D 原始数据与 ORION/MindDrive 代码推断，它们的 `ego_fut_preds`/`pw_ego_fut_pred` 也是 **y 右正**，适配到 AutoMoT **不要翻转 y**；但上 CARLA 前仍应做单帧符号 smoke。另需绕过它们自带的 `pid_controller.py`，因为它的 `aim[1] <= 0.02` 会把左转置零。

---

## 1. AutoMoT SDK 的真实符号

`geometry.py::world_to_ego()`：

```python
forward = cos(yaw) * dx + sin(yaw) * dy
lateral = -sin(yaw) * dx + cos(yaw) * dy
```

在 CARLA（x 前、y 右、yaw=0）下：

- 世界点 `(10, +2)` → ego `(10, +2)`，即右侧；
- 世界点 `(10, -2)` → ego `(10, -2)`，即左侧。

`controller.py`：

```python
# lateral 正方向为 CARLA +y（车辆右侧），因此 y>0 表示需要右转
heading_error = atan2(y, x)
steer = steer_kp * heading_error + ...
```

`expert_avoidance.py` 也明确写 `y=右侧`，并用：

```python
side = -1.0 if obs[1] >= 0 else 1.0  # 障碍在右(y>0)则往左绕
```

`rule_backend.py` 同样说明 `lateral` 正方向是 CARLA `+y`。

SDK 自带回归测试也明确断言：

```python
# tests/test_automot_lookahead.py
# 10m 处 y=1m，显式预瞄应产生正（右）转
self.assertGreater(steer, 0.1)
```

**唯一的冲突**是 `contracts.py` 的注释：

```python
traj: (6, 2) cumulative [forward, left], 0.5s spacing
route: (20, 2) [forward, left]
```

这是文档错误/历史遗留，不影响执行：`route.py::ego_route()`、`target_points()` 都用 `world_to_ego()`，因此 `route_ego`、`target_point`、`traj` 实际都是 **+y 右**。

CPU-only 测试 `test_lateral_sign_contract.py` 已通过：

```text
world right -> ego [10.0, 2.0] -> steer 0.05
world left  -> ego [10.0, -2.0] -> steer -0.05
straight -> steer 0.0
```

---

## 2. ORION/MindDrive 的 B2D 原始坐标系

B2D 原始数据是 CARLA 的左手系：x 前、y 右。证据：

- Drivetransformer 的 `preprocess_bench2drive_drivetransformer.py` 显式定义
  `left2right = diag(1, -1, 1, 1)`，并对 `world2lidar`、`lidar2ego`、
  `npc2world` 做翻转；
- ORION/MindDrive 的 `B2D_*_Dataset.py` **没有** `left2right` 转换，直接使用
  `world2lidar`。

它们的未来轨迹由 `get_ego_trajs()` / `get_ego_path_traj()` 生成：

```python
world2lidar_current = current_frame['sensors']['LIDAR_TOP']['world2lidar']
next2current = world2lidar_current @ np.linalg.inv(world2lidar_next)
new_point = next2current[0:2, 3]
```

因此按 raw B2D 读取时，`ego_fut_preds` / `pw_ego_fut_pred` 的 y 也是
**右正**，与 AutoMoT `world_to_ego` 一致。这里仍是代码/数据格式推断，
不是 CARLA 实测；S7 上闭环前应打印单帧 `ego_fut_preds[0]` 并与 route
弯曲方向对照一次。S7 适配时：

```python
traj = ego_fut_preds          # 不翻转 y
route = resample(path, 20)    # 不翻转 y
```

如果哪天换成 nuScenes/VAD 这类 **y 左正** 的模型，才需要在适配层做
`pts[:, 1] *= -1`；ORION/MindDrive 不需要。

---

## 3. ORION/MindDrive PID 的 `aim[1] <= 0.02` 陷阱

`PCLA/pcla_agents/{orion,minddrive}/team_code/pid_controller.py`：

```python
if aim[1] <= 0.02:
    angle = np.array(0.0)
else:
    angle = np.degrees(np.pi / 2 - np.arctan2(aim[1], aim[0])) / 90
```

在 y 右正的 B2D 坐标系下：

- `aim[1] > 0.02`（右转）→ positive angle → positive steer（CARLA 右转）；
- `aim[1] <= 0.02`（左转或直行）→ angle 强制 0，**左转不会被当前 waypoint 驱动**；
- 由于 PID 的积分/微分窗口，左转首帧可能短暂出现负 steer，但稳态会回到 0。

这看起来是上游的非对称阈值（可能本意是 `abs(aim[1]) <= 0.02` 的死区）。无论原因如何，**S7 不应直接复用 ORION/MindDrive 的 PID**；应按既定路线把 `ego_fut_preds` 填进 AutoMoT `TrajectoryPrediction`，由 `TrajectoryController` 统一跟踪。这样也避免了两套 PID 参数/限速逻辑混用。

CPU-only 复现：

```text
ORION/MindDrive PID angle: right 0.6257 left 0.0
```

---

## 4. 对 S7 适配的结论

1. AutoMoT `traj`/`route`/`target_point` 实际是 **+y 右**；不要按 `[forward, left]` 注释去翻转。
2. ORION/MindDrive 的 B2D 输出也是 **+y 右**；直接填 `traj`/`route`，不要翻转。
3. 不要复用 ORION/MindDrive 的 `pid_controller.py`；用 AutoMoT `TrajectoryController`。
4. 如果接入其他模型，先确认其训练坐标系：B2D 原始 = y 右；nuScenes 常见 = y 左；不确定时先在单帧上对比 `ego_fut_preds[0]` 的 y 符号与 route 弯曲方向。
5. `contracts.py` 的 `[forward, left]` 注释不建议在正式 SDK 里直接改（避免污染官方接口）；在适配层和文档里以 `world_to_ego`/`controller` 的可执行行为为准。

---

## 5. 参考

- `Open_Docker/sdk/examples/ivfc_agent/geometry.py`（`world_to_ego`）
- `Open_Docker/sdk/examples/ivfc_agent/controller.py`（`_lateral_control`）
- `Open_Docker/sdk/examples/ivfc_agent/contracts.py`（`[forward, left]` 注释）
- `Open_Docker/sdk/examples/ivfc_agent/expert_avoidance.py`（`y=右侧`）
- `Open_Docker/sdk/examples/ivfc_agent/tests/test_automot_lookahead.py`（`lateral=1.0` → positive/右转）
- `PCLA/pcla_agents/orion/mmcv/datasets/b2d_orion_dataset.py`（`get_ego_trajs`）
- `PCLA/pcla_agents/minddrive/mmcv/datasets/B2D_minddrive_Dataset.py`（`get_ego_path_traj`）
- `PCLA/pcla_agents/{orion,minddrive}/team_code/pid_controller.py`
- `Open_Docker/rl_research/repos/ad_models/drivetransformer/adzoo/drivetransformer/mmdet3d_plugin/datasets/preprocess_bench2drive_drivetransformer.py`（`left2right`）
- `experiments/ad_models/test_lateral_sign_contract.py`
