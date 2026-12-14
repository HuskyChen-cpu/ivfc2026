# S7 6 相机接口缺口：`ModelInput`/remote_backend 只带前视

更新：2026-12-12  
来源：`sdk/examples/ivfc_agent/{contracts.py,policy.py,models/remote_backend.py,runtime.py}`、fixed-rig `report.json`。只读，未跑 CARLA/GPU。  
结论先行：`Observation.cameras` 有 6 路 fixed-rig 相机，但 `AsyncPolicy` 只把 **`ModelInput`** 传给 `backend.infer()`；`ModelInput` 只有 `rgb_sequence`（前视历史）和 `bev_rgb`（前视当前帧），**没有 6 相机 dict**。`remote_backend` 的 JSON 协议同样只发送 `rgb_sequence` + `bev_rgb`。ORION/MindDrive 需要 6 路当前视图，当前接口**缺 5 路一等公民相机载荷**。这是 S7 部署的接口 blocker，不是模型兼容性问题。

---

## 1. 两边字段对比

`contracts.py`：

```python
@dataclass
class Observation:
    cameras: dict[str, np.ndarray] = field(default_factory=dict)
    ...

@dataclass
class ModelInput:
    frame_idx: int
    timestamp: float
    rgb_sequence: list[np.ndarray]     # 前视历史，oldest -> newest
    bev_rgb: np.ndarray | None         # 当前前视图
    ...
```

`policy.py`：

```python
prediction = self.backend.infer(model_input)
```

没有把 `obs.cameras` 传给 backend。

`remote_backend.py` 协议请求：

```text
rgb_sequence: [4 帧前视历史]
bev_rgb:      当前前视裁剪图
```

也没有 `front_left` / `front_right` / `rear` / `rear_left` / `rear_right`。

---

## 2. fixed-rig 实际有 6 路相机

`report.json` 的 `interface.sensors`：

```text
front
rear
front_left
front_right
rear_left
rear_right
```

ORION/MindDrive 需要：

```text
CAM_FRONT
CAM_BACK
CAM_FRONT_LEFT
CAM_FRONT_RIGHT
CAM_BACK_LEFT
CAM_BACK_RIGHT
```

即 6 路当前视图。`ModelInput` 只有前视，缺 5 路。

---

## 3. 可选方案

### 方案 A：给 `ModelInput` 增加 `cameras` 字段（推荐，但需协调）

```python
@dataclass
class ModelInput:
    ...
    cameras: dict[str, np.ndarray] = field(default_factory=dict)
```

- runtime 从 `obs.cameras` 复制 6 路；
- `remote_backend.encode_model_input` 增加 `cameras`；
- 服务端 `decode_model_input` 还原；
- 不改变现有 AutoMoT 前端字段，向后兼容。

这是最干净的接口，但需要修改官方 SDK/协议，当前研究线不能直接做。

### 方案 B：复用 `rgb_sequence` 装 6 路 + `task` 标记（不改接口）

```python
model_input.rgb_sequence = [
    obs.cameras['front'], obs.cameras['front_left'],
    obs.cameras['front_right'], obs.cameras['rear'],
    obs.cameras['rear_left'], obs.cameras['rear_right'],
]
model_input.task['camera_layout'] = ['front', ...]
```

问题：

- `rgb_sequence` 语义是“前视历史，oldest→newest”，不是“多相机当前帧”；
- AutoMoT/其他 backend 可能把它当 4 帧历史，形状/语义冲突；
- 远程协议没有 `camera_layout` 标准字段，需自定义 task；
- 只适合隔离的 S7 分支，不能污染主 agent。

### 方案 C：S7 旁路 `DrivingBackend`

在 runtime/policy 外层直接拿 `Observation.cameras` 调 ORION/MindDrive，再把结果包装成 `TrajectoryPrediction`：

- 不改 `ModelInput`；
- 但绕过 `AsyncPolicy` 的缓存/陈旧检查，需要自己实现 `ego_pose`/`timestamp`/latency/安全层接入；
- 不建议作为正式路径，除非只做离线 smoke。

### 方案 D：远程服务扩展 JSON（与 A 配套）

在 `remote_backend` 请求中增加：

```json
"cameras": {
  "front": {"format": "PNG", "shape": [...], "data": "..."},
  ...
}
```

保留 `rgb_sequence`/`bev_rgb` 给 AutoMoT；服务端按 `backend` 类型选择读 6 相机还是前视。这样 3090 远程推理才能拿到 6 路。

---

## 4. 对 S7 路线的影响

- **MindDrive/ORION 不能直接走现有 `remote_backend`**：协议只送前视，模型会缺 5 路。
- **本地 `DrivingBackend` 也不能直接拿到 6 路**：`infer(ModelInput)` 没有 `cameras`。
- 若先用 permissive workaround（方案 B），必须显式标记 `task['camera_layout']`，并确保只在 S7 backend 内消费。
- 正式方案应推动 `ModelInput.cameras` + 远程协议扩展；这属于接口变更，不是模型权重问题。
- SimLingo 只需前视，不受此缺口影响；TFv6/LEAD 需要 6V，同样受影响。

---

## 5. CPU-only 校验

`experiments/ad_models/test_s7_multicam_interface.py`：

```text
OK: S7 6-camera vs ModelInput interface (CPU only).
  Observation.cameras: 6 views
  ModelInput fields: ['frame_idx', 'timestamp', 'rgb_sequence', 'bev_rgb',
                      'lidar_bev', 'ego_features', 'target_point',
                      'next_target_point', 'speed', 'route_ego', 'route_world',
                      'command', 'task', 'ego_pose', 'remaining_distance',
                      'ivfc_bev_grid', 'bev_channel_names']
  first-class camera payloads: rgb_sequence (front history) + bev_rgb (front)
  missing first-class views for ORION/MindDrive: 5
  remote protocol has rgb_sequence/bev_rgb, not per-camera keys
  workaround: pack 6 views into rgb_sequence + task marker, or add a cameras field
```

---

## 6. 参考

- `Open_Docker/sdk/examples/ivfc_agent/contracts.py`（`Observation.cameras` / `ModelInput`）
- `Open_Docker/sdk/examples/ivfc_agent/policy.py`（`backend.infer(model_input)`）
- `Open_Docker/sdk/examples/ivfc_agent/models/remote_backend.py`（JSON 协议）
- `Open_Docker/sdk/examples/ivfc_agent/runtime.py`（`obs.cameras` -> `ModelInput`）
- `Open_Docker/autopilot_collect/runs/pp_test_S6-0017_1/0001-S6-0017/report.json`（6 相机 IDs）
- `experiments/ad_models/test_s7_multicam_interface.py`
- `FIXED_RIG_CAMERA_CONTRACT.md`（相机标定）
