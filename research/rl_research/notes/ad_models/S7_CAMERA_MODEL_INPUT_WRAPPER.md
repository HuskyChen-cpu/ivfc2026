# S7 6V ModelInput wrapper：保留现有字段，附加 6 相机 + 二进制 payload

更新：2026-12-13  
来源：`sdk/examples/ivfc_agent/contracts.py`、`sdk/examples/ivfc_agent/models/remote_backend.py`、`sparsedrivev2_fixed_rig_calib.json`。只读/CPU 原型；未改 SDK、未跑 CARLA/GPU。  
结论先行：新增加一个**不改 SDK**的 wrapper：`ModelInputWithCameras` 保留原 `ModelInput` 的所有字段，同时携带 6 路 `CameraInput`（K 3×3、lidar2img 3×4、JPEG 解码后的 BGR 图）。remote payload 只在原 dict 上追加 `cameras` 二进制 blob（`ivfc_cam1`），不覆盖原有 key。CPU 校验通过。

---

## 1. 现状

- `Observation.cameras` 已有 6 路；
- `ModelInput` 只有 `rgb_sequence`/`bev_rgb`/`lidar_bev` 等前视字段；
- `remote_backend` payload 没有 6V 相机字段。

因此需要一个过渡层，既不改 SDK，又能把 6 路相机带到 backend。

---

## 2. Wrapper

`experiments/ad_models/s7_camera_model_input.py`：

```python
@dataclass(frozen=True)
class CameraInput:
    name: str
    width: int
    height: int
    K: np.ndarray          # (3,3)
    lidar2img: np.ndarray  # (3,4)
    image: np.ndarray      # HxWx3 uint8, BGR

@dataclass
class ModelInputWithCameras:
    base: ModelInput
    cameras: list[CameraInput]

def wrap_model_input(base, bundle) -> ModelInputWithCameras: ...
def add_cameras_to_payload(payload, bundle) -> dict: ...
```

- `base` 保持原对象，不改字段；
- 6 路顺序：`CAM_FRONT, CAM_FRONT_RIGHT, CAM_FRONT_LEFT, CAM_BACK, CAM_BACK_LEFT, CAM_BACK_RIGHT`；
- JPEG 解码用 `cv2.imdecode(..., IMREAD_COLOR)` → BGR，与 SparseDriveV2/ORION agent 的编码约定一致；
- `add_cameras_to_payload` 复制原 payload，只追加：

```python
"cameras": {
    "format": "ivfc_cam1",
    "camera_order": [...],
    "blob": <binary>,
}
```

---

## 3. CPU-only 校验

```text
OK: S7 6-camera ModelInput wrapper (CPU only).
  SDK ModelInput fields preserved: frame_idx/timestamp/speed/command/target/route
  6 cameras attached: K 3x3, lidar2img 3x4, JPEG -> 900x1600x3 BGR
  remote payload keeps existing keys + binary cameras blob (ivfc_cam1)
  no bev camera; SDK unchanged (wrapper only)
  cameras blob=1684.2 KiB
```

测试覆盖：

- `ModelInput` 的 `frame_idx/timestamp/speed/command/target_point/route_ego/ego_pose` 保持；
- 6 路相机顺序、K/lidar2img、图像 shape；
- 原 payload 的 key 不被覆盖；
- blob 可解码回 6 路相机；
- 无 `bev` 相机。

测试：`experiments/ad_models/test_s7_camera_model_input.py`。

---

## 4. 集成路径

1. **短期**：S7 adapter 构造 `ModelInput` 后，用 `wrap_model_input` 附加 `Observation.cameras`；backend 接受 wrapper 或读取 `cameras` 字段；
2. **remote**：`add_cameras_to_payload` 在原 payload 上追加 `cameras` blob；server 端解码后交给 6V backend；
3. **长期**：SDK 增加 `ModelInput.cameras: list[CameraInput] | None`，remote 协议正式支持 `cameras`；`cameras=None` 时走旧前视路径；
4. 不建议把 6 路塞进 `task`（无类型、无压缩、~99MB/帧）。

---

## 5. 限制

- 未改主 agent/官方 SDK；wrapper 只是实验参考；
- 未跑 CARLA/GPU，JPEG20/BGR 对模型精度的影响未验证；
- 未接 remote server，字段名/版本号待定；
- `CameraInput.image` 是 BGR；若 backend 要 RGB，需要显式转换；
- FOV/K/相机位置差异仍在（fixed-rig 64.3–65.0 vs 模型 70/110）；
- 左/右符号 smoke 仍未做。

---

## 6. 参考

- `experiments/ad_models/s7_camera_model_input.py`
- `experiments/ad_models/test_s7_camera_model_input.py`
- `experiments/ad_models/sparsedrivev2_camera_bundle.py`
- `S7_CAMERA_BUNDLE_PROTO.md`、`S7_MULTICAM_INTERFACE_GAP.md`
