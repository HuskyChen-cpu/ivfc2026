# S7 6V 按模型分派预处理：相机顺序也会坑人

更新：2026-12-13  
来源：`repos/ad_models/{sparsedrivev2,aligndrive,hipad}` 的 agent/config、`sparsedrivev2_fixed_rig_calib.json`。只读/CPU 校验；未跑 CARLA/GPU、未下载权重、未改 SDK。  
结论先行：三个 6V 候选不仅 K 缩放/裁剪不同，**相机顺序也不同**。SparseDriveV2/AlignDrive 是 `FRONT, FRONT_RIGHT, FRONT_LEFT, ...`；HiP-AD 是 `FRONT, FRONT_LEFT, FRONT_RIGHT, ...`。如果按 fixed-rig bundle 的位置顺序直接 zip 给 HiP-AD，前左/前右两路图会互换。必须**按 name 解析**，再套各自的 K 缩放、裁剪、`lidar2cam` 转置/4×4 契约。

---

## 1. 相机顺序对比

fixed-rig / SparseDriveV2 / AlignDrive：

```text
0 CAM_FRONT
1 CAM_FRONT_RIGHT
2 CAM_FRONT_LEFT
3 CAM_BACK
4 CAM_BACK_LEFT
5 CAM_BACK_RIGHT
```

HiP-AD：

```text
0 CAM_FRONT
1 CAM_FRONT_LEFT     <- 与 fixed-rig 的 index 1 不同
2 CAM_FRONT_RIGHT
3 CAM_BACK
4 CAM_BACK_LEFT
5 CAM_BACK_RIGHT
```

源码：

```python
# sparsedrivev2 / aligndrive
CAMERAS = ['CAM_FRONT', 'CAM_FRONT_RIGHT', 'CAM_FRONT_LEFT',
           'CAM_BACK', 'CAM_BACK_LEFT', 'CAM_BACK_RIGHT']

# hipad
CAMERA = ['CAM_FRONT', 'CAM_FRONT_LEFT', 'CAM_FRONT_RIGHT',
          'CAM_BACK', 'CAM_BACK_LEFT', 'CAM_BACK_RIGHT']
```

fixed-rig → HiP-AD 的 index 映射：

```text
[0, 2, 1, 3, 4, 5]
```

---

## 2. 三个模型的完整契约

| 模型 | 相机顺序 | agent K 缩放 | pipeline 缩放 | 裁剪 | 最终 | `lidar2cam` | `lidar2img` |
|---|---|---|---|---|---|---|---|
| SparseDriveV2 | FR, FRR, FLL | **×0.44** | 1.0 | 12px | 704×384 | **转置** | 3×4 |
| AlignDrive | FR, FRR, FLL | ×1.0 | 0.4 | 8px | 640×352 | **转置** | 3×4 |
| HiP-AD | FR, FLL, FRR | ×1.0 | 0.4 | 8px | 640×352 | **标准** | **4×4** |

fixed-rig 全为 FOV64.3–65.0（后视 89.34），训练 FOV 为 70/110；K/FOV 差异仍在。

---

## 3. Dispatcher

`experiments/ad_models/s7_6v_model_preprocess.py`：

```python
out = preprocess_package("hipad", calib_pkg)
out["camera_order"]   # ['CAM_FRONT', 'CAM_FRONT_LEFT', 'CAM_FRONT_RIGHT', ...]
out["order_map"]      # [0, 2, 1, 3, 4, 5]
out["cameras"]["CAM_FRONT"]["cam_intrinsic_final"]
out["cameras"]["CAM_FRONT"]["lidar2cam_agent"]
out["cameras"]["CAM_FRONT"]["lidar2img_final"]
```

内部规则：

1. 按 `spec["camera_order"]` 从 `pkg["cameras"]` 按 **name** 取相机；
2. `K_agent = K_native * agent_k_scale`；
3. `K_final = crop(K_agent * pipeline_scale, crop_h)`；
4. `L_b2d = L_carla @ C`；
5. `L_agent = L_b2d.T`（SparseDriveV2/AlignDrive）或 `L_b2d`（HiP-AD）；
6. `P = K4 @ L`；3×4 或 4×4 按模型。

---

## 4. CPU-only 校验

```text
OK: S7 6V model preprocessing dispatcher (CPU only).
  model            order_map          final     fx      cy    lidar2img  lidar2cam
  sparsedrivev2  [0, 1, 2, 3, 4, 5] 704x384     557.22 186.0  3x4      transposed
  aligndrive     [0, 1, 2, 3, 4, 5] 640x352     506.57 172.0  3x4      transposed
  hipad          [0, 2, 1, 3, 4, 5] 640x352     506.57 172.0  4x4      standard
  fixed-rig source order: CAM_FRONT, CAM_FRONT_RIGHT, CAM_FRONT_LEFT, ...
  HiP-AD order:           CAM_FRONT, CAM_FRONT_LEFT, CAM_FRONT_RIGHT, ...
  => resolve by name, then apply model-specific K/crop/transpose
```

断言覆盖：

- 三个 `MODEL_SPECS` 的相机顺序与 agent 源码 AST 提取结果一致；
- HiP-AD `order_map == [0,2,1,3,4,5]`，另两个是 `[0,1,2,3,4,5]`；
- 每路 K 的 scale/crop 与 spec 一致；
- `lidar2cam_agent` 转置/标准形式互斥；
- `lidar2img_final == K4_final @ L`（3×4 取前三行）；
- 前视数值：SparseDriveV2 `fx=557.22, cy=186`；AlignDrive/HiP-AD `fx=506.57, cy=172`。

测试：`experiments/ad_models/test_s7_6v_model_preprocess.py`。

---

## 5. 对现有 S7 6V wrapper 的影响

- `CameraInput.name` 已经存在，所以不需要改容器格式；
- **不要**用 `for frame, model_cam in zip(bundle.cameras, model_order)` 这种位置配对；
- 正确做法：先建 `by_name = {c.name: c for c in bundle.cameras}`，再 `[by_name[n] for n in model_order]`；
- 如果缺少某路相机，直接报错，不要静默补空/换序；
- `s7_6v_pipeline_smoke` 的 mock backend 只断言 fixed-rig 顺序；HiP-AD backend 必须自己重排，不能复用该断言。

---

## 6. 证明了什么 / 没证明什么

### 证明

- 三个 6V 模型的相机顺序、K 缩放/裁剪、`lidar2cam` 形式、`lidar2img` 维度都不同；
- 按 name 分派可以得到正确的模型输入；
- HiP-AD 的 front-left/right 顺序与 fixed-rig 相反；
- 现有 `CameraInput.name` 足够做重排，不需要改 SDK 容器。

### 没证明

- 相机 x 轴左右符号（仍需真实图像/单帧 sign smoke）；
- FOV 64.3–65.0 vs 70 / 89.34 vs 110 的视觉分布影响；
- 真实模型推理/精度/显存/延迟；
- CARLA 闭环；
- `ResizeCropFlipImage` 的全部内部实现（本地快照未包含 transform 源码）。

---

## 7. 参考

- `experiments/ad_models/s7_6v_model_preprocess.py`
- `experiments/ad_models/test_s7_6v_model_preprocess.py`
- `repos/ad_models/sparsedrivev2/team_code/sparsedrive_b2d_agent.py`
- `repos/ad_models/aligndrive/b2d_agent.py`
- `repos/ad_models/hipad/b2d_agent.py`
- `SPARSEDRIVEV2_PREPROCESS_CONVENTION.md`、`ALIGNDRIVE_PREPROCESS.md`、`HIPAD_PREPROCESS.md`
- `S7_CAMERA_MODEL_INPUT_WRAPPER.md`、`S7_6V_PIPELINE_SMOKE.md`
