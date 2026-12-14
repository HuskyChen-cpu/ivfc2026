# S7 `ModelInputCameras`：把 6 相机做成 `ModelInput` 子类字段

更新：2026-12-13  
来源：`sdk/examples/ivfc_agent/contracts.py`、`s7_camera_model_input.py`、`sparsedrivev2_camera_bundle.py`、fixed-rig 标定。只读/CPU 原型；未跑 CARLA/GPU、未下载权重、未改 SDK。  
结论先行：在**不改官方 SDK** 的前提下，可以把 `cameras` 作为 `ModelInput` 的**子类字段**加入，并保持 `isinstance(x, ModelInput)`、`dataclasses.replace`、旧字段/旧默认值全部成立。这解决了“wrapper 不是 `ModelInput`”的类型问题；但 remote payload 仍需显式携带 `cameras` blob，正式字段仍要等 SDK 侧合并。

---

## 1. 为什么还要这一步

第 106 轮的 `ModelInputWithCameras` 是：

```python
@dataclass
class ModelInputWithCameras:
    base: ModelInput
    cameras: list[CameraInput]
```

它保留了原字段，但 `isinstance(wrapper, ModelInput)` 为 **False**；任何 `def infer(self, x: ModelInput)` 的 backend 都要额外解包。  
本轮改成子类：

```python
@dataclass
class ModelInputCameras(ModelInput):
    cameras: list[CameraInput] | None = None
```

这样：

- 旧 backend 仍可把它当 `ModelInput` 用（多出的 `cameras` 被忽略）；
- 6V backend 直接读 `x.cameras`；
- `dataclasses.replace(x, speed=...)` 不会丢相机；
- `cameras=None` 时行为与旧 `ModelInput` 一致。

---

## 2. 字段与构造

```python
@dataclass(frozen=True)
class CameraInput:
    name: str
    width: int
    height: int
    K: np.ndarray          # (3,3)
    lidar2img: np.ndarray  # (3,4)
    image: np.ndarray      # HxWx3 uint8, BGR (JPEG decode)


@dataclass
class ModelInputCameras(ModelInput):
    cameras: list[CameraInput] | None = None

    @classmethod
    def from_model_input(cls, base: ModelInput, bundle: CameraBundle) -> "ModelInputCameras":
        kwargs = {f.name: getattr(base, f.name) for f in fields(ModelInput)}
        wrapped = wrap_model_input(base, bundle)
        return cls(cameras=wrapped.cameras, **kwargs)
```

`from_model_input` 复用第 106 轮的 JPEG→BGR 解码与 K/lidar2img 校验，不复制逻辑。

字段顺序：`ModelInputCameras` 的 dataclass 字段 = 原 `ModelInput` 全部字段 + 末尾 `cameras`。因为新字段有默认值，旧的**关键字构造**和“只传前几个位置参数”的构造都不受影响。

---

## 3. CPU-only 校验

```text
OK: S7 ModelInputCameras field prototype (CPU only).
  isinstance(ModelInputCameras, ModelInput) == True
  cameras=6 order=['CAM_FRONT', 'CAM_FRONT_RIGHT', 'CAM_FRONT_LEFT', 'CAM_BACK', 'CAM_BACK_LEFT', 'CAM_BACK_RIGHT']
  K 3x3 / lidar2img 3x4 / BGR 900x1600 all preserved
  replace(speed=6.0) keeps subclass + cameras + route
  cameras=None keeps legacy ModelInput behavior
  => `cameras` can be added as a subclass field; SDK unchanged
```

断言覆盖：

- `isinstance(x, ModelInput)` 与 `isinstance(x, ModelInputCameras)` 同时为真；
- 原 `ModelInput` 的每个字段逐项相等（含 `route_ego`、`ego_pose`、`remaining_distance`、`task`）；
- 6 路相机顺序 = fixed-rig 顺序；K 3×3、lidar2img 3×4、BGR 900×1600×3、uint8；
- `base` 对象没有被加上 `cameras` 属性；
- `replace(x, speed=6.0, command="RIGHT")` 返回 `ModelInputCameras`，相机列表保持同一对象，route 不变；
- `ModelInputCameras(frame_idx=1, timestamp=2.0)` 的 `cameras is None`，旧默认值不变；
- dataclass 字段名 = 原字段 + `["cameras"]`。

测试：`experiments/ad_models/test_s7_model_input_cameras_field.py`。  
实现：`experiments/ad_models/s7_model_input_cameras_field.py`。

---

## 4. 证明了什么 / 没证明什么

### 证明

- `cameras` 可以作为 `ModelInput` 子类字段，且不破坏类型关系；
- 旧字段复制、`replace`、默认值语义都与 dataclass 预期一致；
- 6V 相机仍走同一套 K/lidar2img 校验；
- 不需要改官方 SDK 就能让 backend 以 `ModelInput` 签名接收 6V 数据。

### 没证明

- 官方 `ModelInput` 直接加字段的兼容性（本原型是子类，不是 SDK 修改）；
- remote server 会序列化新字段（当前 remote 只传前视；`add_cameras_to_payload` 仍是独立 blob）；
- 真实模型推理/精度/显存/延迟；
- FOV 64.3–65.0 vs 70/110 的视觉分布风险；
- 左/右符号与 CARLA 执行层一致性；
- CARLA 闭环。

---

## 5. 正式 SDK 化路径

两条路：

1. **保守（推荐先做）**：业务侧继续用 `ModelInputCameras` 子类；remote 打包时调用 `add_cameras_to_payload`，服务端按 `cameras.format == "ivfc_cam1"` 解包。SDK 零改动。
2. **正式**：在 `ModelInput` 末尾加 `cameras: list[CameraInput] | None = None`，并让 remote 协议显式序列化该字段。因为新字段有默认值，旧构造调用不应受影响；但要跑全量 `tests/` 并检查所有 `asdict`/`replace`/手写序列化路径。

无论哪条，**6 路解码后的 BGR 开销是 6 × 900 × 1600 × 3 B = 25.92 MB/帧**（算术值；未实测分配峰值），传输仍建议用 JPEG20 blob（第 93 轮：随机噪声 1.68MB）。

---

## 6. 限制

- 只测 CPU/合成 JPEG；
- 未接 remote server；
- 未跑 CARLA/GPU；
- 未验证真实 6V checkpoint 对该字段的消费；
- 25.92 MB/帧是算术占用，不是实测内存峰值。

---

## 7. 参考

- `experiments/ad_models/s7_model_input_cameras_field.py`
- `experiments/ad_models/test_s7_model_input_cameras_field.py`
- `experiments/ad_models/s7_camera_model_input.py`
- `experiments/ad_models/sparsedrivev2_camera_bundle.py`
- `sdk/examples/ivfc_agent/contracts.py`
- `S7_CAMERA_MODEL_INPUT_WRAPPER.md`、`S7_6V_PIPELINE_SMOKE.md`、`S7_CAMERA_BUNDLE_PROTO.md`
