# SparseDriveV2 fixed-rig 标定包：6 相机 + lidar2ego 已打包

更新：2026-12-12  
来源：`sdk/ivfc_mkz_scene0061_rig.json`、`experiments/ad_models/fixed_rig_lidar2img.json`。只读/离线生成；未跑 CARLA/GPU。  
结论先行：已生成 `sparsedrivev2_fixed_rig_calib.json`，按 SparseDriveV2 需要的字段打包 **6 相机 `cam_intrinsic` 3×3 / `lidar2cam` 4×4 / `lidar2img` 3×4 + `lidar2ego` 4×4**。`K4 @ lidar2cam == lidar2img` 误差 0，`lidar2ego` 与 rig `LIDAR_TOP` 完全一致。**不包含 512×512 RGB `bev`**（rig 没有），FOV 差异也仍在。  
> **第 111 轮修正**：第 3 节的替换片段不能直接照抄。Agent 的 `cam_intrinsic` 在 `__init__` 内已乘 `resize_scale=0.44`；B2D `lidar2ego`/`lidar2cam` 还使用与 CARLA 不同的 LiDAR 轴系（需右乘 `C`），且 agent 的 `lidar2cam` 是标准形式的转置。正确顺序见 `SPARSEDRIVEV2_PREPROCESS_CONVENTION.md`。

---

## 1. 产物

`experiments/ad_models/sparsedrivev2_fixed_rig_calib.json`：

```text
{
  "camera_order": ["CAM_FRONT", "CAM_FRONT_RIGHT", "CAM_FRONT_LEFT",
                   "CAM_BACK", "CAM_BACK_LEFT", "CAM_BACK_RIGHT"],
  "cameras": {
    "CAM_FRONT": {
      "cam_intrinsic": 3x3,
      "lidar2cam": 4x4,
      "lidar2img": 3x4
    },
    ...
  },
  "lidar2ego": 4x4,
  "notes": [...]
}
```

生成脚本：`build_sparsedrivev2_fixed_rig_calib.py`。

---

## 2. 一致性校验

CPU-only：

```text
OK: SparseDriveV2 fixed-rig calibration package (CPU only).
  cameras=6; cam_intrinsic 3x3, lidar2cam 4x4, lidar2img 3x4
  K4 @ lidar2cam == lidar2img (max diff 0.00e+00)
  lidar2ego == rig LIDAR_TOP T_actor_from_sensor_carla
  no fake bev camera; bev is visualization-only (not needed for planning)
```

- `K4 @ lidar2cam` 取前 3 行 = `lidar2img`；
- `lidar2ego` 直接来自 rig 的 `T_actor_from_sensor_carla`；
- 没有伪造 `bev` 相机。

---

## 3. 在 SparseDriveV2 agent 中的替换

```python
pkg = json.load(open("sparsedrivev2_fixed_rig_calib.json"))
self.lidar2ego = np.array(pkg["lidar2ego"])
for cam in pkg["camera_order"]:
    self.cam_intrinsic[cam] = np.array(pkg["cameras"][cam]["cam_intrinsic"])
    self.lidar2cam[cam] = np.array(pkg["cameras"][cam]["lidar2cam"])
    self.lidar2img[cam] = np.array(pkg["cameras"][cam]["lidar2img"])
```

仍需：

- `resize_scale=0.44` 后的 K 缩放；
- `final_dim=704×384` 裁剪；
- 512×512 RGB `bev`（不在包里）；
- FOV 差异验证；
- 输出换轴/速度单位/6×2。

---

## 4. 限制

- 6 相机名字匹配，但 FOV/K 与 SparseDriveV2 训练不同：前/侧 64.3–65.0 vs 70；后视 89.34 vs 110。
- `bev` 仍缺失，不能只靠这个 JSON 跑模型。
- License 分支不一致：`bench2drive` MIT vs `main` Apache-2.0。
- 未跑 CARLA，未验证实际投影/闭环。

---

## 5. 参考

- `experiments/ad_models/sparsedrivev2_fixed_rig_calib.json`
- `experiments/ad_models/build_sparsedrivev2_fixed_rig_calib.py`
- `experiments/ad_models/test_sparsedrivev2_calib_package.py`
- `SPARSEDRIVEV2_FIXED_RIG_CALIB.md`、`SPARSEDRIVEV2_LIDAR2EGO.md`、`SPARSEDRIVEV2_BEV_INTERFACE.md`
