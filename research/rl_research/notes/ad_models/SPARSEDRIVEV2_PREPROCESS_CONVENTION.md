# SparseDriveV2 fixed-rig 预处理：先乘 0.44，再做 LiDAR 轴系 C 变换

更新：2026-12-13  
来源：`repos/ad_models/sparsedrivev2/team_code/sparsedrive_b2d_agent.py`、`projects/configs/sparsedrive_stage2.py`、`projects/mmdet3d_plugin/datasets/b2d_3d_dataset.py`、`sparsedrivev2_fixed_rig_calib.json`。只读/CPU 校验；未跑 CARLA/GPU、未下载权重、未改 SDK。  
结论先行：`sparsedrivev2_fixed_rig_calib.json` 本身的标定值没问题，但**上一轮 note 里的“直接替换 self.cam_intrinsic/self.lidar2img/self.lidar2ego”片段不能照抄**。B2D agent 在 `__init__` 内已经把 K 乘了 `resize_scale=0.44`，并且它的 `lidar2ego`/`lidar2cam` 使用 B2D LiDAR 轴系（与 CARLA 差一个 +90° 的 `C`）。直接赋值 native K 会差 1/0.44；直接赋值 CARLA `lidar2ego` 会把场景转 90°。

---

## 1. Agent 实际预处理链

`team_code/sparsedrive_b2d_agent.py`：

```python
resize_scale = 0.44
# sensors(): width = 1600*0.44 = 704, height = 900*0.44 = 396
# __init__():
transform_matrix = np.eye(3)
transform_matrix[:2, :2] *= resize_scale
intrinsic = transform_matrix @ value      # 1600x900 K -> 704x396 K
viewpad[:3, :3] = intrinsic
self.lidar2img[key] = viewpad @ lidar2cam.T
```

`projects/configs/sparsedrive_stage2.py`：

```python
input_shape = (704, 384)
data_aug_conf = {
  "final_dim": input_shape[::-1],   # (384, 704)
  "bot_pct_lim": (0.0, 0.0),
  ...
}
```

`get_augmentation()`：

```text
H=900*0.44=396, W=1600*0.44=704
final_dim=(384,704)
resize = max(384/396, 704/704) = 1.0
crop_h = 396 - 384 = 12
crop = (0, 12, 704, 396)
```

所以模型真正吃的是：

```text
1600x900 --x0.44--> 704x396 --裁掉顶部 12px--> 704x384
K: native --x0.44--> (fx~557, cx=352, cy=198) --cy-12--> (cx=352, cy=186)
```

**不是** 1600×900，也不是 704×396。

---

## 2. B2D LiDAR 轴系不是 CARLA 轴系

Agent 硬编码：

```python
self.lidar2ego = np.array([
    [ 0.,  1.,  0., -0.39],
    [-1.,  0.,  0.,  0.  ],
    [ 0.,  0.,  1.,  1.84],
    [ 0.,  0.,  0.,  1.  ],
])
```

B2D LiDAR 在 ego 下的安装是 `(-0.39, 0, 1.84)`，yaw=0。若它真是 CARLA 轴系，矩阵应是：

```python
[[1, 0, 0, -0.39],
 [0, 1, 0,  0.  ],
 [0, 0, 1,  1.84],
 [0, 0, 0,  1.  ]]
```

两者差一个轴变换：

```python
C = np.array([
    [ 0., 1., 0., 0.],
    [-1., 0., 0., 0.],
    [ 0., 0., 1., 0.],
    [ 0., 0., 0., 1.],
])
```

CPU 校验：

```text
B2D_lidar2ego == CARLA_lidar2ego @ C    # max diff 0.0
```

即 B2D agent 期望的 LiDAR 轴系是 `x=left, y=forward, z=up`；CARLA 是 `x=forward, y=right, z=up`。`C` 把 B2D 点变到 CARLA 点：

```text
p_carla = C @ p_b2d
```

因此 fixed-rig 的 CARLA 变换要右乘 `C`：

```python
lidar2ego_b2d = lidar2ego_carla @ C
lidar2cam_b2d = lidar2cam_carla @ C
```

并且 agent 的 `self.lidar2cam` 存的是**标准 lidar2cam 的转置**（`viewpad @ lidar2cam.T`；dataset 侧也先 `.T`），而 JSON 里是标准列向量形式：

```python
self.lidar2cam[cam] = (lidar2cam_carla @ C).T
```

`self.lidar2ego` 则直接是 `lidar2ego_carla @ C`（agent 用 `inv(self.lidar2ego)` 反推 ego）。

---

## 3. 正确 patch 顺序

### 3a. 在 constructor 之前替换（推荐）

在 `__init__` 的 `for key, value in self.cam_intrinsic.items():` 之前把硬编码字典换成 fixed-rig native 值：

```python
C = np.array([[0,1,0,0],[-1,0,0,0],[0,0,1,0],[0,0,0,1]], float)
pkg = json.load(open("sparsedrivev2_fixed_rig_calib.json"))
for cam in pkg["camera_order"]:
    self.cam_intrinsic[cam] = np.array(pkg["cameras"][cam]["cam_intrinsic"])   # 1600x900
    self.lidar2cam[cam] = (np.array(pkg["cameras"][cam]["lidar2cam"]) @ C).T
self.lidar2ego = np.array(pkg["lidar2ego"]) @ C
# 不要赋值 self.lidar2img：constructor 会用 scaled K + lidar2cam.T 重算
```

### 3b. 在 constructor 之后替换（不推荐，但可行）

这时 `self.cam_intrinsic` 已是 704×396，需要手动缩放，并且重算 `lidar2img`：

```python
K = np.array(pkg["cameras"][cam]["cam_intrinsic"])
K[:2, :] *= 0.44
self.cam_intrinsic[cam] = K
L = np.array(pkg["cameras"][cam]["lidar2cam"]) @ C
self.lidar2cam[cam] = L.T
P = np.eye(4); P[:3, :3] = K
self.lidar2img[cam] = (P @ L)[:3, :]
self.lidar2ego = np.array(pkg["lidar2ego"]) @ C
```

### 3c. 不要做的事

- 不要把 native 1600×900 K 直接赋给 constructor 后的 `self.cam_intrinsic`；
- 不要把 native `lidar2img` 直接赋给 `self.lidar2img`；
- 不要把 CARLA `lidar2ego`/`lidar2cam` 直接赋给 agent（缺 `C`）；
- 不要把 JSON 的标准 `lidar2cam` 直接赋给 agent（缺 `.T`）。

---

## 4. CPU-only 校验

```text
OK: SparseDriveV2 fixed-rig preprocessing (CPU only).
  B2D lidar2ego == CARLA pose @ C (max diff 0.0e+00)
  fixed lidar2ego @ C: rotation ~C, t=(-0.4499, 0.0000, 1.8068)
  raw fixed lidar2ego is near identity -> 90 deg wrong for the agent
  K: 1600x900 -> x0.44 704x396 -> crop 12 -> 704x384 (cx=352, cy=186)
  CAM_FRONT fx*0.44: fixed 557.22 vs B2D 502.71 (+10.8%)
  CAM_BACK  fx*0.44: fixed 356.06 vs B2D 246.47 (+44.5%)
  correct front projection (10L,20F): u=65.3; skip-C u=1570.5
  native-K-after-scale: u=1116.6 vs correct 491.3
  => patch native K/lidar2cam/lidar2ego BEFORE the 0.44 scale; don't use native lidar2img
```

关键数字：

- `B2D_lidar2ego` 与 `CARLA @ C` **完全一致**（diff 0）；
- fixed `lidar2ego @ C` 的旋转≈C，平移仍是 `(-0.4499, 0, 1.8068)`；
- 前视 `fx×0.44`：fixed **557.22** vs B2D **502.71**（+10.8%，FOV 64.56 vs 70）；
- 后视 `fx×0.44`：fixed **356.06** vs B2D **246.47**（+44.5%，FOV 89.34 vs 110）；
- 少乘 `C` 时，前视 `(10m 左, 20m 前)` 的 u 从 **65.3** 变成 **1570.5**；
- constructor 后再赋 native K，前视 u 从 **491.3** 变成 **1116.6**（约 625px 误差）。

测试：`experiments/ad_models/test_sparsedrivev2_preprocess.py`。  
实现：`experiments/ad_models/sparsedrivev2_fixed_rig_preprocess.py`。

---

## 5. 证明了什么 / 没证明什么

### 证明

- agent 的 `cam_intrinsic` 在 constructor 内已乘 0.44；
- 模型输入最终是 704×384，底部裁 12px；
- B2D `lidar2ego` 相对 CARLA 多一个 `C` 轴变换，且可用 hardcoded 值精确验证；
- 直接套用 native K/lidar2ego/lidar2cam 会造成数量级投影/朝向错误。

### 没证明

- 相机 x 轴左右符号：fixed `lidar2cam @ C` 与 B2D hardcoded 前视的第一行符号仍不同，需要真实图像/单帧 sign smoke 定标；
- FOV 64.3–65.0 vs 70、89.34 vs 110 的视觉分布影响；
- 真实模型推理/精度/显存/延迟；
- CARLA 闭环；
- `ResizeCropFlipImage` 的全部内部实现（本地快照未包含该 transform 源码）；本结论基于 agent 的 `get_augmentation`、K 缩放和 dataset 的 `.T` 约定。

---

## 6. 限制

- 只做 CPU 数值/一致性校验，没有真实图像投影；
- 相机轴符号仍需单帧图像/CARLA smoke；
- 未加载 SparseDriveV2 checkpoint；
- 未修改 agent 源码，只给出 patch 顺序。

---

## 7. 参考

- `experiments/ad_models/sparsedrivev2_fixed_rig_preprocess.py`
- `experiments/ad_models/test_sparsedrivev2_preprocess.py`
- `repos/ad_models/sparsedrivev2/team_code/sparsedrive_b2d_agent.py`
- `repos/ad_models/sparsedrivev2/projects/configs/sparsedrive_stage2.py`
- `repos/ad_models/sparsedrivev2/projects/mmdet3d_plugin/datasets/b2d_3d_dataset.py`
- `sparsedrivev2_fixed_rig_calib.json`
- `SPARSEDRIVEV2_CALIB_PACKAGE.md`、`SPARSEDRIVEV2_FIXED_RIG_CALIB.md`、`SPARSEDRIVEV2_LIDAR2EGO.md`
