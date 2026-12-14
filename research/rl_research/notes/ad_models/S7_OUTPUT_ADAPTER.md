# S7 输出契约：ORION/MindDrive → AutoMoT `TrajectoryPrediction`

更新：2026-12-11  
来源：`PCLA/pcla_agents/{orion,minddrive}` 的 `run_step` / PID / 模型 detector。只读，未跑 CARLA/GPU。  
结论先行：ORION 输出 **6×2 cumulative `ego_fut_preds`**；MindDrive 额外输出 **~21×2 `pw_ego_fut_pred` path**。AutoMoT 需要 **6×2 traj + 20×2 route**；路径要按弧长重采样，轨迹已是 cumulative，不要重复 cumsum。

> **坐标修正（第 44 轮）**：`contracts.py` 注释写 `[forward, left]`，但 AutoMoT 可执行代码（`geometry.world_to_ego` / `controller`）实际是 **`[forward, lateral]`，`+y = CARLA 右侧**。按 B2D raw + ORION/MindDrive 代码推断，其输出也是 **y 右正**；适配到 AutoMoT **不要翻转 y**（上 CARLA 前做一次单帧符号 smoke）。另外不要复用它们自带的 `pid_controller.py`（`aim[1] <= 0.02` 会把左转置零），统一走 AutoMoT `TrajectoryController`。详见 `S7_LATERAL_SIGN_CONTRACT.md`。

---

## 1. ORION 输出

`orion_agent.py`：

```python
out_truck = output_data_batch[0]['pts_bbox']['ego_fut_preds'].cpu().numpy()
steer, throttle, brake, meta = self.pidcontroller.control_pid(out_truck, speed, target)
```

- `ego_fut_preds`：模型 detector 里 `ego_fut_preds.cumsum(dim=-2)` 后输出，shape **(6,2)**；
- 不是 delta，是 cumulative `[forward, left]`；
- ORION 没有 path 输出；route 只能用 `ModelInput.route_ego`（20×2）或 PID 的 target point。

## 2. MindDrive 输出

`minddrive_agent.py`：

```python
out_truck = output_data_batch[0]['pts_bbox']['ego_fut_preds'].cpu().numpy()
out_truck_path = output_data_batch[0]['pts_bbox']['pw_ego_fut_pred'].cpu().numpy()
steer, throttle, brake, meta = self.pidcontroller.control_pid(
    out_truck_path, out_truck, speed, target
)
```

- `ego_fut_preds`：**(6,2)** cumulative，主要给纵向 desired speed；
- `pw_ego_fut_pred`：path，数据侧 `get_ego_path_traj(space_num=21)` 生成长度约 **21**（0..20m，1m 间隔），给横向 steering；
- 两者都是 cumulative；`pw_ego_fut_pred` 可以重采样成 AutoMoT 的 20×2 route。

## 3. AutoMoT `TrajectoryPrediction`

`Open_Docker/sdk/examples/ivfc_agent/contracts.py`：

```python
traj: (6,2) cumulative [forward, left], 0.5 s spacing
route: (20,2) [forward, left]
decision: str
ego_pose, source, meta ...
```

适配规则：

| 模型 | traj | route | 备注 |
|---|---|---|---|
| ORION | `ego_fut_preds` 6×2 | `ModelInput.route_ego` 20×2 | 无 path；不要重复 cumsum |
| MindDrive | `ego_fut_preds` 6×2 | `pw_ego_fut_pred` 重采样到 20×2 | path 约 21 点；按弧长重采样 |

注意：

- `ego_fut_preds` 的第一个点通常在 **0.5s 后**，不是 `(0,0)`；AutoMoT 的 `traj` 也是 0.5s 间隔的 cumulative，语义接近，但控制器若假设 `traj[0]≈0` 需要检查。
- **时间间隔已确认**：ORION/MindDrive 的 `mmcv/runner/iter_based_runner.py` 设 `frame_rate = 10`；数据集 `sample_interval=5`、`future_frames=6` → 5/10 = **0.5s**；PID 里 `norm(waypoints[0]) * 2` 也与 0.5s 一致。如果换数据 loader/改 `sample_interval`，要重新换算。
- `pw_ego_fut_pred` 是 1m 间隔路径；重采样到 20 点时不要直接截断/补齐，应按弧长插值（`test_orion_minddrive_output_adapter.py` 的 `resample_polyline`）。
- ORION/MindDrive 内部的 `speed>5 → throttle=0` 只影响它们自己的 PID；如果 S7 只取轨迹，改用 AutoMoT `TrajectoryController`，不要再套一层该规则。
- `pid_metadata['plan']` / `plan` 可保留用于日志；`decision` 可用 `ModelInput.command` 映射（LANEFOLLOW/LEFT/RIGHT）。若要直接把 command 送进 ORION/MindDrive 模型，注意先按 `RoadOption` 转整数：`LEFT=1, RIGHT=2, STRAIGHT=3, LANEFOLLOW=4`，详见 `S7_COMMAND_MAPPING_CONTRACT.md`。

## 4. CPU-only 测试

`experiments/ad_models/test_orion_minddrive_output_adapter.py` 已运行通过：

```text
traj (6, 2) first [2.0, -0.025] last [12.0, -0.9]
route (20, 2) first [0.0, 0.0] last [20.0, -8.0]
decision straight
OK: ORION/MindDrive 6x2 + 21x2 path -> AutoMoT 6x2 traj + 20x2 route.
```

## 5. 参考

- `PCLA/pcla_agents/orion/orion_agent.py`（`ego_fut_preds`）
- `PCLA/pcla_agents/minddrive/minddrive_agent.py`（`ego_fut_preds` + `pw_ego_fut_pred`）
- `PCLA/pcla_agents/minddrive/mmcv/datasets/B2D_minddrive_Dataset.py`（`get_ego_path_traj(space_num=21)`）
- `Open_Docker/sdk/examples/ivfc_agent/contracts.py`（`TrajectoryPrediction`）
- `experiments/ad_models/test_orion_minddrive_output_adapter.py`
