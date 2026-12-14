# HiP-AD fixed-rig 预处理：4×4 `lidar2img` + 标准 `lidar2cam`，640×352

更新：2026-12-13  
来源：`repos/ad_models/hipad/{b2d_agent.py,stage2_config.py}`、`sparsedrivev2_fixed_rig_calib.json`。只读/CPU 校验；未跑 CARLA/GPU、未下载权重、未改 SDK。  
结论先行：HiP-AD 与 SparseDriveV2/AlignDrive 的输入契约不同——它直接吃 **4×4 `LIDAR2IMG = CAM2IMG @ LIDAR2CAM`**，`LIDAR2CAM` 是**标准列向量形式（不转置）**；图像最终是 **640×352**（1600×900 → ×0.4 → 640×360 → 裁 8px），和 AlignDrive 同尺寸但契约不同。当前 6V 相机包只有 K 3×3 + `lidar2img` 3×4，仍可反解 `lidar2cam`（`inv(K4) @ [P3;0,0,0,1]`，误差 <1e-9），所以 HiP-AD 不需要新增字段也能接；但显式带 `lidar2cam` 会更稳。

---

## 1. HiP-AD 的输入契约

`b2d_agent.py` 硬编码：

```python
LIDAR2IMG = { ... }   # 4x4
LIDAR2CAM = { ... }   # 4x4，标准列向量
CAM2IMG   = { ... }   # 4x4，K
LIDAR2EGO = [[0, 1, 0, -0.39],
             [-1, 0, 0,  0.  ],
             [0, 0, 1,  1.84],
             [0, 0, 0,  1.  ]]
```

CPU 校验（全部 6 路）：

```text
LIDAR2IMG == CAM2IMG @ LIDAR2CAM     # max diff 8.5e-06（源码矩阵四舍五入）
```

即：

- `LIDAR2IMG` 是完整 4×4，不是 3×4；
- `LIDAR2CAM` 直接参与 `CAM2IMG @ LIDAR2CAM`，**没有 `.T`**；
- `lidar2img` 的最后一行为 `[0,0,0,1]`，因此 3×4 的前三行 + K 可以反解出 `lidar2cam`。

`stage2_config.py`：

```python
input_shape = (640, 352)
data_aug_conf = {
    "resize_lim": (0.40, 0.47),
    "final_dim": input_shape[::-1],   # (352, 640)
    "bot_pct_lim": (0.0, 0.0),
    ...
}
```

`get_augmentation()`：

```text
H=900, W=1600, final_dim=(352,640)
resize = max(352/900, 640/1600) = 0.4
resize_dims = (640, 360)
crop_h = 360 - 352 = 8
crop = (0, 8, 640, 360)
```

所以模型输入：

```text
1600x900 --x0.4--> 640x360 --裁顶部 8px--> 640x352
K: native --x0.4--> (fx~457, cx=320, cy=180) --cy-8--> (cx=320, cy=172)
```

HiP-AD 没有 `resize_scale`，agent 内不缩放 K；缩放完全在 pipeline。

---

## 2. 三个 6V 模型的契约矩阵

| 模型 | 渲染 | agent K 缩放 | pipeline | 最终 | `lidar2cam` 形式 | LiDAR |
|---|---|---|---|---|---|---|
| SparseDriveV2 | 704×396 | **×0.44（constructor 内）** | 1.0 | 704×384 | **转置**（`viewpad @ L.T`） | 有 |
| AlignDrive | 1600×900 | ×1.0 | 0.4 | **640×352** | **转置** | 仅 pose |
| HiP-AD | 1600×900 | ×1.0 | 0.4 | **640×352** | **标准**（`CAM2IMG @ L`） | 无 |

结论：6V backend 不能只按“最终尺寸”分派；`lidar2cam` 的转置约定也要按模型分派。

---

## 3. fixed-rig 适配

```python
pkg = json.load(open("sparsedrivev2_fixed_rig_calib.json"))
C = np.array([[0,1,0,0],[-1,0,0,0],[0,0,1,0],[0,0,0,1]], float)

for cam in pkg["camera_order"]:
    K = np.array(pkg["cameras"][cam]["cam_intrinsic"])          # 1600x900
    L_b2d = np.array(pkg["cameras"][cam]["lidar2cam"]) @ C      # 标准形式
    K4 = np.eye(4); K4[:3, :3] = K
    self.cam2img[cam] = K4
    self.lidar2cam[cam] = L_b2d                                 # 不要 .T
    self.lidar2img[cam] = K4 @ L_b2d                            # 4x4
self.lidar2ego = np.array(pkg["lidar2ego"]) @ C
```

- 不要用 SparseDriveV2/AlignDrive 的 `lidar2cam.T`；
- 不要只给 3×4 `lidar2img`（HiP-AD 的 `LIDAR2IMG` 是 4×4；虽然可由 K+3×4 反解，但直接给 4×4 更稳）；
- pipeline 会做 0.4 + crop 8，不要预缩放 K。

### 当前 6V bundle 是否够用？

`s7_camera_model_input.CameraInput` 只有 `K 3×3` + `lidar2img 3×4`，没有 `lidar2cam`。HiP-AD 可以反解：

```python
P4 = np.vstack([lidar2img_3x4, [0, 0, 0, 1]])
L_carla = np.linalg.inv(K4) @ P4
L_b2d = L_carla @ C
```

CPU 校验：反解 `L` 与标定 JSON 的 `lidar2cam` max diff **<1e-9**，再 `@ C` 重建 4×4 `lidar2img` 也一致。  
因此**不需要新增相机字段**也能接 HiP-AD；显式携带 `lidar2cam` 可避免反解/精度争议。

---

## 4. CPU-only 校验

```text
OK: HiP-AD fixed-rig preprocessing (CPU only).
  LIDAR2IMG == CAM2IMG @ LIDAR2CAM (standard, no .T; max diff 8.5e-06)
  LIDAR2EGO == CARLA pose @ C (diff 0)
  final 640x352: K native -> x0.4 (cx=320, cy=180) -> crop cy=172
  current 3x4 bundle -> recover lidar2cam: max diff < 1e-9
  CAM_FRONT fx*0.4: fixed 506.57 vs HiP-AD 457.01 (+10.8%)
  CAM_BACK  fx*0.4: fixed 323.69 vs HiP-AD 224.07 (+44.5%)
  front projection (5R,20F): correct u=446.6; skip-C u=-1511.2
  => HiP-AD needs 4x4 lidar2img + standard lidar2cam, 640x352; bundle is sufficient
```

关键数字：

- `LIDAR2IMG` 与 `CAM2IMG @ LIDAR2CAM` 的 max diff **8.5e-06**（源码四舍五入，不是 bug）；
- `LIDAR2EGO` 与 `CARLA pose @ C` diff **0**；
- 前视 `fx×0.4`：fixed **506.57** vs HiP-AD **457.01**（+10.8%，FOV 64.56 vs 70）；
- 后视 `fx×0.4`：fixed **323.69** vs HiP-AD **224.07**（+44.5%，FOV 89.34 vs 110）；
- 少乘 `C` 时，前视 `(5m 右, 20m 前)` 的 u 从 **446.6** 变成 **-1511.2**。

测试：`experiments/ad_models/test_hipad_preprocess.py`。  
实现：`experiments/ad_models/hipad_fixed_rig_preprocess.py`。

---

## 5. 证明了什么 / 没证明什么

### 证明

- HiP-AD 的 `LIDAR2IMG = CAM2IMG @ LIDAR2CAM`，且 `LIDAR2CAM` 不转置；
- `LIDAR2EGO` 使用 B2D LiDAR 轴系（`@ C`）；
- 最终输入 640×352，K 由 pipeline ×0.4 + crop 8；
- 当前 K+3×4 `lidar2img` 可反解 `lidar2cam`，HiP-AD 不需要新增字段；
- 三个 6V 模型的 `lidar2cam`/K/pipeline 契约不同，必须按模型分派。

### 没证明

- 相机 x 轴左右符号（仍需真实图像/单帧 sign smoke）；
- FOV 64.3–65.0 vs 70、89.34 vs 110 的视觉分布影响；
- 真实模型推理/精度/显存/延迟；
- CARLA 闭环；
- `ResizeCropFlipImage` 的全部内部实现（本地快照未包含 transform 源码）；结论基于 agent/config 的 `get_augmentation` 与矩阵关系。

---

## 6. 参考

- `experiments/ad_models/hipad_fixed_rig_preprocess.py`
- `experiments/ad_models/test_hipad_preprocess.py`
- `repos/ad_models/hipad/b2d_agent.py`
- `repos/ad_models/hipad/stage2_config.py`
- `sparsedrivev2_fixed_rig_calib.json`
- `HIPAD_NOTE.md`、`HIPAD_OUTPUT_ADAPTER.md`、`SPARSEDRIVEV2_PREPROCESS_CONVENTION.md`、`ALIGNDRIVE_PREPROCESS.md`
