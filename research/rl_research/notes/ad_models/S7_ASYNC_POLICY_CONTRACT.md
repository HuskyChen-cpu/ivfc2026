# S7 AsyncPolicy / `TrajectoryPrediction` 契约

更新：2026-12-11  
来源：`Open_Docker/sdk/examples/ivfc_agent/{policy.py,contracts.py,config.py,safety_layer.py,geometry.py}`。只读，未跑 CARLA/GPU。  
结论先行：AutoMoT 的 `AsyncPolicy` 会缓存模型预测，并用 **`prediction.ego_pose`** 把 `route/traj` 变换到当前 ego 位姿；`prediction.timestamp` 用于年龄检查，`SafetySettings.max_prediction_age=1.0s`，**推理延迟 >1s 会被判 stale 并刹车**。ORION/MindDrive/SimLingo 适配时必须填对 inference-time pose/timestamp，否则轨迹会错位或被安全层拒绝。

---

## 1. AsyncPolicy 的节奏

`policy.py`：

- `model_period_steps` 默认 **2**（20Hz 下 0.1s 一次推理）；
- 预测缓存在 `self._prediction`，每个控制 step 都用缓存；
- 控制前：

```python
cur_pose = (ego.x, ego.y, ego.yaw)
route_cur = transform_points(prediction.route, prediction.ego_pose, cur_pose)
traj_cur = transform_points(prediction.traj, prediction.ego_pose, cur_pose)
aligned = replace(prediction, route=route_cur, traj=traj_cur)
```

含义：

- `prediction.ego_pose` 必须是**推理时**的 ego pose，不是应用控制时的 pose；
- `prediction.route`/`traj` 是相对该 inference pose 的 ego 系；
- 如果适配层把 `ego_pose` 设为 `(0,0,0)` 或当前 pose，跨帧对齐会错。

CPU-only 校验 `test_prediction_transform.py`：

- prediction 在 `(10,0,0)`、当前 `(12,0,0)`，+1m/+2m 点变成 `-1m/0m`；
- prediction yaw90、当前 yaw0，+1m 点变成 `(0,1)`；
- round-trip 通过。

---

## 2. 时间/年龄与 safety

`config.py`：

```python
max_prediction_age: float = 1.00  # SafetySettings
```

`safety_layer.py` 在 `prediction_age > max_prediction_age` 时返回 `prediction_stale` 并刹车。

因此：

- ORION 7B / SimLingo 如果单帧推理 >1s，即使轨迹正确，也会被 safety 判 stale；
- `model_period_steps=2` 只是调用节奏，不代表推理能在 0.1s 内完成；
- 适配层必须把 `prediction.timestamp` 设为 **model_input.timestamp**（推理用的那一帧），而不是 apply 时刻；
- 如果推理异步/多线程，要确保 `ego_pose` 与 `timestamp` 是同一帧。

---

## 3. `TrajectoryPrediction` 字段

`contracts.py`：

```python
traj: (6,2) cumulative [forward, lateral], 0.5s spacing  # +y = CARLA right, not left
route: (20,2) [forward, lateral]                          # +y = CARLA right, not left
decision: str
ego_pose: (x,y,yaw)  # inference-time
source: str
frame_idx: int
timestamp: float     # model_input timestamp
latency_s: float
meta: dict
```

`policy.py` 的 telemetry：

- `source`、`latency_s`、`prediction_age_s` 直接写；
- `meta['target_speed']` / `meta['traj_speed']` 可选；
- **`meta['expert_arrays']`** 才用于事件日志里的 `route_ego` / `future_3s_waypoints`（collect_sft 用）；
- `decision` 只记录，不参与控制。

ORION/MindDrive 适配建议：

```python
TrajectoryPrediction(
    traj=ego_fut_preds,          # 6x2, 0.5s, cumulative
    route=route_ego_or_resampled_path,
    decision=command_str,
    ego_pose=model_input.ego_pose,
    source='orion' / 'minddrive',
    frame_idx=model_input.frame_idx,
    timestamp=model_input.timestamp,
    latency_s=inference_latency,
    meta={'target_speed': ...} if available,
)
```

如果要做 SFT 数据记录，再补 `meta['expert_arrays'] = {'route': ..., 'traj': ...}`；只做评测可以省略。

---

## 4. 对 S7 的影响

1. **延迟红线 1s**：ORION 7B/SimLingo 必须实测单帧延迟；>1s 会触发 `prediction_stale` 刹车。
2. **跨帧对齐**：`ego_pose`/`timestamp` 必须绑定推理帧；不能图省事写当前 pose。
3. **0.5s traj**：ORION/MindDrive 输出已是 0.5s；不要重复 cumsum/重采样时间。
4. **route**：ORION 用 `route_ego` 20×2；MindDrive 把 `pw_ego_fut_pred` 重采样到 20×2。
5. **安全层**：`max_prediction_age` 可通过环境变量覆盖，但正式评测不应随意放宽；先测真实延迟。

---

## 5. 参考

- `Open_Docker/sdk/examples/ivfc_agent/policy.py`
- `Open_Docker/sdk/examples/ivfc_agent/contracts.py`
- `Open_Docker/sdk/examples/ivfc_agent/config.py`（`SafetySettings.max_prediction_age`）
- `Open_Docker/sdk/examples/ivfc_agent/safety_layer.py`
- `experiments/ad_models/test_prediction_transform.py`
- `S7_OUTPUT_ADAPTER.md`
