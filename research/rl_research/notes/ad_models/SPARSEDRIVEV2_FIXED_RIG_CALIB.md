# SparseDriveV2 × fixed-rig：6 相机名字匹配，但 FOV/K/bev 不是 drop-in

更新：2026-12-12  
来源：`sdk/ivfc_mkz_scene0061_rig.json`、`experiments/ad_models/fixed_rig_lidar2img.json`、`repos/ad_models/sparsedrivev2/team_code/sparsedrive_b2d_agent.py`。只读；未跑 CARLA/GPU。  
结论先行：fixed-rig 与 SparseDriveV2 的 **6 个相机名字完全匹配**，可以按 name 重排；但 **FOV、K、外参都不同**，尤其后视：fixed-rig FOV≈89.3° / fx≈809，SparseDriveV2 用 FOV110° / fx≈560。直接替换 `lidar2img` 不够；还必须替换 `cam_intrinsic`/`lidar2ego`，并合成 512×512 FOV50 的 `bev`。FOV 分布差异是模型精度风险，不是纯格式问题。

> **第 88 轮修正（2026-12-13）**：`bev` **只用于 `BEVCamRender` 可视化**，模型不消费；不需要合成 512×512 FOV50 `bev`。FOV/K、`cam_intrinsic`、`lidar2ego` 仍必须替换。详见 `SPARSEDRIVEV2_BEV_VIS_ONLY.md`。

---

## 1. 相机名与顺序

SparseDriveV2：

```python
CAMERAS = ['CAM_FRONT', 'CAM_FRONT_RIGHT', 'CAM_FRONT_LEFT',
           'CAM_BACK', 'CAM_BACK_LEFT', 'CAM_BACK_RIGHT']
```

fixed-rig JSON：

```text
CAM_FRONT, CAM_FRONT_RIGHT, CAM_BACK_RIGHT,
CAM_BACK, CAM_BACK_LEFT, CAM_FRONT_LEFT
```

名字 6/6 匹配；顺序不同，但可按 name 映射，不需要改名。

---

## 2. FOV/K 对比

SparseDriveV2 硬编码（1600×900）：

- 前/前左/前右/后左/后右：FOV70，K=1142.51841，cx/cy=800/450；
- 后视：FOV110，K=560.16603，cx/cy=800/450；
- `resize_scale=0.44` → 704×396，再 `final_dim=704×384`。

fixed-rig：

| 相机 | fixed FOV | SDV2 FOV | fixed fx | SDV2 fx | fx×0.44 |
|---|---:|---:|---:|---:|---:|
| CAM_FRONT | 64.56 | 70 | 1266.42 | 1142.52 | 557.22 |
| CAM_FRONT_RIGHT | 64.79 | 70 | 1260.85 | 1142.52 | 554.77 |
| CAM_FRONT_LEFT | 64.31 | 70 | 1272.60 | 1142.52 | 559.94 |
| CAM_BACK | **89.34** | **110** | **809.22** | **560.17** | **356.06** |
| CAM_BACK_LEFT | 64.96 | 70 | 1256.74 | 1142.52 | 552.97 |
| CAM_BACK_RIGHT | 64.84 | 70 | 1259.51 | 1142.52 | 554.19 |

关键差异：

- 前/侧视：fixed-rig FOV 小约 **5°**，fx 大约 **10%**；
- 后视：fixed-rig FOV 小约 **20.7°**，fx 大约 **44%**；
- 因此 fixed-rig 图像视野更窄，尤其后视；SparseDriveV2 训练分布是更宽的 FOV。

CPU-only 校验：

```text
OK: SparseDriveV2 fixed-rig calibration check (CPU only).
  camera names: 6/6 match; order can be remapped by name
  name              fixed FOV   SDV2 FOV   fixed fx   SDV2 fx   fx*0.44
  CAM_FRONT            64.56         70    1266.42   1142.52    557.22
  CAM_FRONT_RIGHT      64.79         70    1260.85   1142.52    554.77
  CAM_FRONT_LEFT       64.31         70    1272.60   1142.52    559.94
  CAM_BACK             89.34        110     809.22    560.17    356.06
  CAM_BACK_LEFT        64.96         70    1256.74   1142.52    552.97
  CAM_BACK_RIGHT       64.84         70    1259.51   1142.52    554.19
  => replace lidar2img/K, accept FOV shift, and synthesize bev; not a drop-in
```

---

## 3. 需要替换的字段

> **第 111 轮修正**：下面的“直接替换”不够精确。B2D agent 在 `__init__` 内把 `cam_intrinsic` 乘了 `resize_scale=0.44`；`lidar2ego`/`lidar2cam` 还使用 B2D LiDAR 轴系（CARLA 变换需右乘 `C`），且 agent 的 `lidar2cam` 是标准形式的转置。正确 patch 顺序/公式见 `SPARSEDRIVEV2_PREPROCESS_CONVENTION.md`；不要把 native K/lidar2img 直接赋给 constructor 后的字段。

`sparsedrive_b2d_agent.py` 中硬编码：

- `self.lidar2cam`：6 路 4×4；
- `self.cam_intrinsic`：6 路 3×3；
- `self.lidar2img`：由 `viewpad @ lidar2cam.T` 生成；
- `self.lidar2ego`：LiDAR→ego 4×4；
- `self.bev_extrinsic` / `self.bev_intrinsic` / `self.bev2img`：合成 BEV。

fixed-rig 适配：

1. 用 `fixed_rig_lidar2img.json` 的 `K` 替换 `cam_intrinsic`；
2. 用 `lidar2img` 3×4 替换 `self.lidar2img`；
3. 用 rig JSON 的 `T_actor_from_sensor_carla` / `LIDAR_TOP` 外参重算 `lidar2cam`/`lidar2ego`；
4. 按 `resize_scale=0.44` 缩放 K；
5. `bev`：**第 88 轮确认仅可视化，不需要**；如保留 BEV 可视化才需 CARLA 渲染或离线合成；
6. `final_dim=704×384` 的裁剪要与 K 缩放一致。

---

## 4. 风险

- **FOV 分布差异**：前/侧约 5°，后视约 21°；只换标定矩阵不能消除视觉分布差。
- **后视信息量**：fixed-rig 后视更窄，可能影响变道/后向来车判断。
- **bev 缺失（第 88 轮修正）**：`bev` 仅 `BEVCamRender` 可视化，不是模型输入；agent fork 关闭 `bevcam_pred` + guard 即可，不需要合成。
- **LiDAR 外参**：SparseDriveV2 只用 LiDAR transform 算 ego/global pose；fixed-rig 的 LiDAR 安装角/高度不同，必须替换 `lidar2ego`。
- **6V 接口**：S7 `ModelInput`/remote 仍只带前视；需要 `cameras` 扩展或隔离 workaround。
- **license**：`bench2drive` MIT vs `main` Apache-2.0 仍未澄清。

---

## 5. 对 S7 的影响

- SparseDriveV2 的 **6 相机 name mapping 是可行的**；
- 但它是 **6V + bev + 固定标定**，不是单前视 drop-in；
- 在 6V 接口完成前，SafeDriveVLA 仍是更快的 S7 smoke 路径；
- 6V 接口完成后，SparseDriveV2 的分数/算力优势才成立；
- 需要先做 CPU 标定/投影 smoke，再上 CARLA 单帧，再谈闭环。

---

## 6. 参考

- `sdk/ivfc_mkz_scene0061_rig.json`
- `experiments/ad_models/fixed_rig_lidar2img.json`
- `repos/ad_models/sparsedrivev2/team_code/sparsedrive_b2d_agent.py`
- `experiments/ad_models/test_sparsedrivev2_fixed_rig_calib.py`
- `S7_MULTICAM_INTERFACE_GAP.md`、`S7_CAMERA_PAYLOAD.md`
- `SPARSEDRIVEV2_NOTE.md`
