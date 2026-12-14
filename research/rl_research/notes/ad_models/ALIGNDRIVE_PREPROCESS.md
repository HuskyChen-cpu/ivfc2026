# AlignDrive fixed-rig 预处理：640×352，不是 SparseDriveV2 的 704×384

更新：2026-12-13  
来源：`repos/ad_models/aligndrive/b2d_agent.py`、`bench2drive_config.py`、`sparsedrivev2_fixed_rig_calib.json`。只读/CPU 校验；未跑 CARLA/GPU、未下载权重、未改 SDK。  
结论先行：AlignDrive 的 `resize_scale=1`，相机渲染 1600×900，K 在 agent 内**不缩放**；真正缩放发生在 test pipeline：`max(352/900, 640/1600)=0.4` → **640×360**，再裁顶部 **8px** → **640×352**。因此 fixed-rig 的 native K 可以直接给 AlignDrive（由 pipeline 缩放），但**不能复用 SparseDriveV2 的 0.44 预缩放**；否则会 double-scale 成 0.176。两者对 6V backend 的预处理要求不同，必须按模型分派。

---

## 1. 代码证据

`b2d_agent.py`：

```python
resize_scale = 1
# sensors(): W = 1600*1 = 1600, H = 900*1 = 900
# __init__():
intrinsic = value * resize_scale      # 1.0，等于不缩放
self.lidar2img[key] = viewpad @ lidar2cam.T
```

`bench2drive_config.py`：

```python
data_aug_conf = {
    'resize_lim': (0.4, 0.47),
    'final_dim': (352, 640),
    'bot_pct_lim': (0.0, 0.0),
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

所以模型输入是：

```text
1600x900 --pipeline x0.4--> 640x360 --裁顶部 8px--> 640x352
K: native --x0.4--> (fx~457, cx=320, cy=180) --cy-8--> (cx=320, cy=172)
```

对比 SparseDriveV2：

| 模型 | 渲染 | agent K 缩放 | pipeline resize | 裁剪 | 最终 |
|---|---|---|---|---|---|
| SparseDriveV2 | 704×396 | **×0.44 在 `__init__` 内** | 1.0 | 顶部 12px | 704×384 |
| AlignDrive | 1600×900 | **×1.0（无）** | **0.4** | 顶部 8px | **640×352** |

---

## 2. fixed-rig 适配

### 2a. 可以复用 native K

AlignDrive 的 constructor 不缩放 K，因此 fixed-rig native K（1600×900）可以直接替换；pipeline 会做 0.4 + crop。

```python
pkg = json.load(open("sparsedrivev2_fixed_rig_calib.json"))
C = np.array([[0,1,0,0],[-1,0,0,0],[0,0,1,0],[0,0,0,1]], float)

for cam in pkg["camera_order"]:
    self.cam_intrinsic[cam] = np.array(pkg["cameras"][cam]["cam_intrinsic"])  # native，不预缩放
    self.lidar2cam[cam] = (np.array(pkg["cameras"][cam]["lidar2cam"]) @ C).T
self.lidar2ego = np.array(pkg["lidar2ego"]) @ C
```

### 2b. 不要复用 SparseDriveV2 的预缩放

若把 SparseDriveV2 的 `×0.44` 也套到 AlignDrive，再经 pipeline `×0.4`，总缩放变成 **0.176**，前视 `fx` 从 457 掉到约 201，投影严重内缩。CPU 校验：同一点 `(5m 右, 20m 前)` 的 u 从 **446.6** 变成 **196.5**。

### 2c. 不要直接复用 704×384 的最终图

AlignDrive 期望 `640×352`；SparseDriveV2 是 `704×384`。若 6V backend 直接送 SparseDriveV2 预处理结果，AlignDrive 的 `final_dim` 不匹配，属于硬错误，不是精度问题。

### 2d. 6V 相机包的语义

`s7_camera_model_input` / `sparsedrivev2_camera_bundle` 里的 `K`/`lidar2img` 是 **native 1600×900**。这是正确的“源标定”，但**不是模型就绪张量**：SparseDriveV2 backend 要 0.44+12，AlignDrive backend 要 0.4+8。生产者只应保证 raw image + native K/lidar2cam/lidar2ego；resize/crop 必须放在模型 backend 内，按模型分派。

---

## 3. B2D LiDAR 轴系仍相同

AlignDrive 的 `lidar2ego`/`lidar2cam` 硬编码与 SparseDriveV2 完全相同：

```python
self.lidar2ego = [[0, 1, 0, -0.39],
                  [-1, 0, 0,  0.  ],
                  [0, 0, 1,  1.84],
                  [0, 0, 0,  1.  ]]
```

CPU 校验：`CARLA_lidar2ego @ C == B2D_lidar2ego`，diff 0。  
因此第 111 轮的结论同样适用：

- `lidar2ego_b2d = lidar2ego_carla @ C`；
- `lidar2cam_b2d = lidar2cam_carla @ C`；
- agent 字段 `self.lidar2cam = lidar2cam_b2d.T`；
- 不要直接赋 CARLA 矩阵。

---

## 4. CPU-only 校验

```text
OK: AlignDrive fixed-rig preprocessing (CPU only).
  resize_scale=1 -> render 1600x900; pipeline x0.4 -> 640x360 -> crop 8 -> 640x352
  K: native -> x0.4 (cx=320, cy=180) -> crop cy=172
  CAM_FRONT fx*0.4: fixed 506.57 vs AlignDrive 457.01 (+10.8%)
  CAM_BACK  fx*0.4: fixed 323.69 vs AlignDrive 224.07 (+44.5%)
  correct front u(5R,20F)=446.6; AlignDrive-K u=434.3; double-scale u=196.5
  SparseDriveV2 final 704x384 != AlignDrive 640x352 (model-specific dispatch needed)
  lidar2ego/lidar2cam: same B2D C + .T convention
  => do not reuse SparseDriveV2 0.44/704x384 preprocessing for AlignDrive
```

关键数字：

- AlignDrive 前视 native `fx=1142.51841` → ×0.4 = **457.01**；fixed-rig `fx=1266.42` → **506.57**（+10.8%，FOV 64.56 vs 70）；
- 后视 native `fx=560.166` → **224.07**；fixed-rig `fx=809.22` → **323.69**（+44.5%，FOV 89.34 vs 110）；
- 正确 K 的 u=446.6；用 AlignDrive 训练 K 的 u=434.3（12.3px 差）；double-scale 的 u=196.5（250px 差）。

测试：`experiments/ad_models/test_aligndrive_preprocess.py`。  
实现：`experiments/ad_models/aligndrive_fixed_rig_preprocess.py`。

---

## 5. 证明了什么 / 没证明什么

### 证明

- AlignDrive 的 `resize_scale=1`、`final_dim=(352,640)`、pipeline 0.4 + crop 8；
- K 应在 pipeline 内缩放，不能在 agent 外预乘 0.44；
- 704×384 与 640×352 是硬性形状差异；
- B2D LiDAR 轴系与 SparseDriveV2 相同（`C` + `.T`）；
- native 6V 相机包必须由各模型 backend 做自己的 resize/crop。

### 没证明

- 相机 x 轴左右符号（仍需真实图像/单帧 sign smoke）；
- FOV 64.3–65.0 vs 70、89.34 vs 110 的视觉分布影响；
- 真实模型推理/精度/显存/延迟；
- CARLA 闭环；
- `ResizeCropFlipImage` 的全部内部实现（本地快照未包含 transform 源码）；结论基于 agent/config 的 `get_augmentation` 与 K 语义。

---

## 6. 参考

- `experiments/ad_models/aligndrive_fixed_rig_preprocess.py`
- `experiments/ad_models/test_aligndrive_preprocess.py`
- `repos/ad_models/aligndrive/b2d_agent.py`
- `repos/ad_models/aligndrive/bench2drive_config.py`
- `sparsedrivev2_fixed_rig_calib.json`
- `ALIGNDRIVE_NOTE.md`、`ALIGNDRIVE_OUTPUT_ADAPTER.md`、`SPARSEDRIVEV2_PREPROCESS_CONVENTION.md`
