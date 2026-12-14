# S7 6V 相机包原型：`Observation.cameras` 已有，`ModelInput`/remote 仍缺

更新：2026-12-13  
来源：`sdk/examples/ivfc_agent/{contracts.py,models/remote_backend.py}`、`experiments/ad_models/sparsedrivev2_fixed_rig_calib.json`。只读 + CPU 原型；未改 SDK、未跑 CARLA/GPU。  
结论先行：SDK 的 `Observation` 已经有 `cameras: dict[str, np.ndarray]`，但 `ModelInput` 和 remote payload 只带前视。本轮做了一个**不改 SDK 的 6V 相机包参考实现**：6 路 JPEG20 + 每路 K 3×3 / lidar2img 3×4 + 帧元数据，二进制容器，无 base64 开销。CPU 校验通过，作为后续 `ModelInput.cameras` / remote 协议的设计依据。

---

## 1. 现有缺口

`contracts.py::Observation`：

```python
cameras: dict[str, np.ndarray] = field(default_factory=dict)
```

但 `ModelInput` 只有：

```python
rgb_sequence: list[np.ndarray]
bev_rgb: np.ndarray | None
lidar_bev: np.ndarray | None
...
```

没有 `cameras` 字段；`remote_backend.py` payload 也只有 `bev_rgb`/`lidar_bev`/`ivfc_bev_grid`。因此 ORION/MindDrive/SparseDriveV2 的 5 路侧后视无法进入模型。

---

## 2. 原型格式

`experiments/ad_models/sparsedrivev2_camera_bundle.py`：

```text
magic "IVFCAM1\n"
frame_idx (int64)
timestamp (float64)
n_cameras (uint32)
meta_len (uint32)
meta_json (name/width/height/K/lidar2img/timestamp per camera)
for each camera:
    jpeg_len (uint32)
    jpeg bytes (JPEG quality 20)
```

- 相机顺序：`CAM_FRONT, CAM_FRONT_RIGHT, CAM_FRONT_LEFT, CAM_BACK, CAM_BACK_LEFT, CAM_BACK_RIGHT`；
- `K` 3×3、`lidar2img` 3×4，直接来自 `sparsedrivev2_fixed_rig_calib.json`；
- JPEG20 与 SparseDriveV2/ORION agent 的编码一致；
- 无 base64；metadata 只占约 2.4KB。

---

## 3. CPU-only 校验

```text
OK: S7 6-camera bundle prototype (CPU only).
  cameras=6 order=['CAM_FRONT', 'CAM_FRONT_RIGHT', 'CAM_FRONT_LEFT', 'CAM_BACK', 'CAM_BACK_LEFT', 'CAM_BACK_RIGHT']
  K=3x3, lidar2img=3x4, JPEG20 roundtrip preserved
  payload=1684.2 KiB, JPEG=1681.8 KiB, overhead=2448 B
  no bev camera; duplicate/corrupt/truncated inputs rejected
  => reference for ModelInput.cameras + remote binary payload (SDK unchanged)
```

说明：测试用随机噪声图，JPEG20 体积偏大（1.68MB/6 路）；真实 CARLA 图像通常更小。这个数字不是运行时带宽结论。

---

## 4. 集成建议

### 4.1 `ModelInput`

未来在隔离分支/实验代码里增加：

```python
@dataclass
class CameraInput:
    name: str
    width: int
    height: int
    K: np.ndarray          # (3,3)
    lidar2img: np.ndarray  # (3,4)
    image: np.ndarray      # HxWx3 uint8, RGB or BGR per backend

cameras: list[CameraInput] | None = None
```

或复用本原型的 `CameraFrame`，但不要把 `jpeg` 和 `image` 混在同一字段。

### 4.2 remote

- 优先：`cameras` 作为**二进制 blob**（本原型格式），避免 JSON 嵌套 list/base64；
- 兼容：保留 `bev_rgb` 前视路径；`cameras=None` 时后端走旧分支；
- 不建议：把 6 路塞进 `task`（无类型、无压缩、~99MB/帧）。

### 4.3 采集侧

`Observation.cameras` 已有，不需要改传感器层；只需要在 `ModelInput` 构造处把 `Observation.cameras` 按固定顺序打包。

---

## 5. 限制

- 未改主 agent/官方 SDK；这是参考实现；
- 未跑 CARLA/GPU，未验证 JPEG20 对 6V 模型精度的影响；
- 未接 remote server；协议字段名/版本号待定；
- 6 路 K/lidar2img 来自 fixed-rig 标定包，FOV/K 差异仍在；
- 二进制容器需要版本号/向后兼容策略。

---

## 6. 参考

- `experiments/ad_models/sparsedrivev2_camera_bundle.py`
- `experiments/ad_models/test_sparsedrivev2_camera_bundle.py`
- `experiments/ad_models/sparsedrivev2_fixed_rig_calib.json`
- `S7_MULTICAM_INTERFACE_GAP.md`、`S7_CAMERA_TRANSPORT.md`
- `SPARSEDRIVEV2_CALIB_PACKAGE.md`、`SPARSEDRIVEV2_NOBEV_PATCH.md`
