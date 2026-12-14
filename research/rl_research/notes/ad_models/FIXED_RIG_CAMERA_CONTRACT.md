# Fixed-rig-v1 ↔ ORION/MindDrive 相机契约核对（CPU only）

更新：2026-12-11  
来源：`Open_Docker/sdk/ivfc_mkz_scene0061_rig.json`（official fixed-rig，CARLA 0.9.16）+ `PCLA/pcla_agents/{orion,minddrive}` 的 `sensors()`。  
脚本：`experiments/ad_models/test_fixed_rig_vs_orion_cameras.py`（纯 JSON/numpy，无 CARLA/GPU）。  
结论先行：6 相机数量/命名/侧后视位置接近，但 **front/back 的 x/z 和 FOV 差异明显**；ORION/MindDrive 的硬编码 `lidar2img` 不能直接复用，必须换成 fixed-rig 标定。

---

## 1. fixed-rig 相机（rig JSON）

来自 `ivfc_mkz_scene0061_rig.json`，`camera.fov_only.effective_k` 为 1600×900 有效内参：

| camera | fx | fov (from K) | x (m) | y (m) | z (m) | yaw (°) |
|---|---:|---:|---:|---:|---:|---:|
| CAM_FRONT | 1266.4 | 64.6 | 0.307 | -0.016 | 1.477 | -0.33 |
| CAM_FRONT_LEFT | 1272.6 | 64.3 | 0.130 | -0.495 | 1.476 | -55.16 |
| CAM_FRONT_RIGHT | 1260.8 | 64.8 | 0.157 | +0.493 | 1.462 | +56.40 |
| CAM_BACK | 809.2 | 89.3 | -1.365 | -0.003 | 1.546 | -179.86 |
| CAM_BACK_LEFT | 1256.7 | 65.0 | -0.358 | -0.485 | 1.557 | -108.60 |
| CAM_BACK_RIGHT | 1259.5 | 64.8 | -0.379 | +0.481 | 1.529 | +110.79 |

- K 均为 3×3，`cx=800`、`cy=450`；front/side FOV≈64.3–65.0°，back FOV≈89.3°。
- rig 里还有 `T_actor_from_sensor_carla` 4×4，可直接用于 `T_cam_from_lidar = inv(T_actor_from_cam) @ T_actor_from_lidar`。

---

## 2. 与 ORION/MindDrive 的差异

ORION/MindDrive 的 `sensors()`（两者相同）：

| camera | x | y | z | yaw | fov |
|---|---:|---:|---:|---:|---:|
| CAM_FRONT | 0.80 | 0.00 | 1.60 | 0° | 70° |
| CAM_FRONT_LEFT | 0.27 | -0.55 | 1.60 | -55° | 70° |
| CAM_FRONT_RIGHT | 0.27 | +0.55 | 1.60 | +55° | 70° |
| CAM_BACK | -2.00 | 0.00 | 1.60 | 180° | 110° |
| CAM_BACK_LEFT | -0.32 | -0.55 | 1.60 | -110° | 70° |
| CAM_BACK_RIGHT | -0.32 | +0.55 | 1.60 | +110° | 70° |

差值（fixed-rig − ORION）：

| camera | dx | dy | dz | dyaw | dfov |
|---|---:|---:|---:|---:|---:|
| CAM_FRONT | -0.493 | -0.016 | -0.123 | -0.33 | -5.44 |
| CAM_FRONT_LEFT | -0.140 | +0.055 | -0.124 | -0.16 | -5.69 |
| CAM_FRONT_RIGHT | -0.113 | -0.057 | -0.138 | +1.40 | -5.21 |
| CAM_BACK | **+0.635** | -0.003 | -0.054 | +0.14 | **-20.66** |
| CAM_BACK_LEFT | -0.038 | +0.065 | -0.043 | +1.40 | -5.04 |
| CAM_BACK_RIGHT | -0.059 | -0.069 | -0.071 | +0.79 | -5.16 |

解读：

- **侧后视**（front_left/right、back_left/right）：位置差 ≤0.14m，yaw ≤1.4°，FOV 差约 5°，比较接近；
- **前视**：x 差 0.493m（fixed-rig 更靠后/靠内），z 低 0.123m，FOV 窄 5.44°；
- **后视**：x 差 0.635m（fixed-rig 更靠近车体），FOV 窄 **20.66°**（89.3° vs 110°）；
- 因此 **不能只替换 `lidar2img` 就当作 ORION/MindDrive 原相机**；图像内容本身来自不同位置/FOV，zero-shot 会有几何/视野差异，微调或虚拟相机重投影更稳。

---

## 3. fixed-rig `lidar2img` 构建（CPU only）

新增 `experiments/ad_models/build_fixed_rig_lidar2img.py`：

- 读取 `T_actor_from_sensor_carla`；
- `T_camrig_from_lidar = inv(T_actor_from_cam) @ T_actor_from_lidar`；
- rig 相机系（+X 光轴/+Y 右/+Z 上）转 OpenCV 相机系（+X 右/+Y 下/+Z 前）：
  ```python
  B_CV_FROM_CAMRIG = [[0, 1, 0],
                      [0, 0, -1],
                      [1, 0, 0]]
  ```
- `lidar2img = K @ T_cv_from_lidar[:3, :]`（3×4）。

已运行验证：

- 每路相机沿光轴 10m 的点都投到 `(cx, cy) = (800, 450)`，误差 <1e-3；
- ego 前方 10m 点投到 CAM_FRONT ≈ `(809.3, 439.9)`，在图像内；
- ego 后方 10m 点投到 CAM_BACK ≈ `(797.7, 467.8)`，在图像内；
- 侧视相机对 ego 正前/正后点投到图像外，符合视野预期；
- 输出 `experiments/ad_models/fixed_rig_lidar2img.json`。

注意：

- 这里是 **3×4** 矩阵；ORION/MindDrive 代码若按 4×4 读取，需要补底行 `[0,0,0,1]`。
- 未做模型推理；只验证 K/T/投影链自洽，不代表 ORION/MindDrive 的实际 preprocessing 一致。
- 与 ORION 的硬编码 `lidar2img` 不可直接比较（相机位置/FOV 不同）；S7 smoke 应直接用这份 fixed-rig 矩阵。

---

## 4. ORION/MindDrive 兼容的 4×4 标定字典（CPU only）

ORION/MindDrive 的 `orion_agent.py` / `minddrive_agent.py` 里：

```python
self.lidar2img = {'CAM_FRONT': np.array([...4x4...]), ...}
self.lidar2cam = {'CAM_FRONT': np.array([...4x4...]), ...}
...
results['lidar2img'].append(self.lidar2img[cam])
results['lidar2cam'].append(self.lidar2cam[cam])
results['cam_intrinsic'].append(np.matmul(self.lidar2img[cam], np.linalg.inv(self.lidar2cam[cam])))
results['lidar2img'] = np.stack(results['lidar2img'], axis=0)  # 6x4x4
```

新增 `experiments/ad_models/build_orion_fixed_rig_calibration.py`：

- 把 `fixed_rig_lidar2img.json` 的 3×4 补成 4×4（底行 `[0,0,0,1]`）；
- 用 rig 的 `T_cv_from_lidar` 作为 4×4 `lidar2cam`；
- `cam_intrinsic = lidar2img @ inv(lidar2cam)`，得到 4×4（左上 3×3 就是 fixed-rig K）；
- 输出 `orion_fixed_rig_calibration.json`：6 相机 key + `lidar2img`/`lidar2cam`/`cam_intrinsic` 4×4。

自检：

- `cam_intrinsic[:3,:3]` 与 rig K 一致（atol 1e-9）；
- `lidar2img`/`lidar2cam` 底行 `[0,0,0,1]`；
- ego 前 10m → CAM_FRONT `(809.29, 439.92)`、depth 9.69；
- ego 后 10m → CAM_BACK `(797.73, 467.84)`、depth 8.63；
- 6 相机均为 4×4。

使用方式：在 ORION/MindDrive agent 里把 `self.lidar2img` / `self.lidar2cam` 两个 dict 替换为 JSON 中的 6 个 4×4 矩阵即可；`cam_intrinsic` 会自动变成 fixed-rig K。

注意：

- 这替换的是**几何标定**，不改变图像 resize/crop、JPEG quality、`final_dim`；这些仍需按模型 preprocessing 对齐。
- 未跑模型/CARLA；只验证矩阵/投影自洽。

---

## 5. ORION/MindDrive 320×640 预处理后的标定

ORION/MindDrive 的 `ResizeCropFlipRotImage(training=False)`：

```python
H, W = 900, 1600
fH, fW = final_dim = (320, 640)
resize = max(320/900, 640/1600) = 0.4
resize_dims = (640, 360)
crop = (0, 40, 640, 360)   # 底部 40px 裁掉
```

因此 `cam_intrinsic` 会被 `ida_mat = [[0.4,0,0],[0,0.4,-40],[0,0,1]]` 左乘：

- `fx' = 0.4 * fx`（front 约 506.6；side 约 503–509；back 约 323.7）；
- `cx' = 320`；
- `cy' = 0.4 * 450 - 40 = 140`。

新增 `experiments/ad_models/build_orion_preprocessed_calibration.py`：

- 对 `orion_fixed_rig_calibration.json` 施加同一 `ida_mat`；
- 输出 `orion_fixed_rig_calibration_320x640.json`（6 相机 `K`/`lidar2cam`/`lidar2img`）；
- 自检：front ego 前 10m → `(323.71,135.97)`，back ego 后 10m → `(319.09,147.14)`，均在 640×320 内。

注意：

- 这个 JSON 是 **图像已经 resize 到 640×360 并裁掉底部 40px** 后的标定；
- 如果 agent 的 `test_pipeline` 还会再跑 `ResizeCropFlipRotImage`，不要重复施加；直接把 `orion_fixed_rig_calibration.json` 替换进 agent，让 pipeline 自己更新 `cam_intrinsic` 即可；
- `orion_fixed_rig_calibration_320x640.json` 适合“已经预处理完图像、只喂模型 tensor”的离线/自定义推理路径。

---

## 6. 对 S7 的结论

1. **ORION/MindDrive 的硬编码 `lidar2img`/`lidar2cam` 必须替换**为 fixed-rig 的 K/T；不能沿用 B2D 标定。
2. fixed-rig 的 front/back 与 ORION 差异大于侧后视；如果只做单帧 smoke，优先检查 front/back 的投影和裁切，不要只看形状。
3. 若要 zero-shot 部署，预期 front/back 视野/位置差异会带来性能损失；正式 S7 微调应使用 fixed-rig 数据。
4. `test_fixed_rig_vs_orion_cameras.py` 可作为 CI/回归：检查 6 相机、1600×900、K/FOV 一致，并打印 deltas。

---

## 7. 参考

- `Open_Docker/sdk/ivfc_mkz_scene0061_rig.json`（rig JSON；只读）
- `experiments/ad_models/test_fixed_rig_vs_orion_cameras.py`
- `PCLA/pcla_agents/orion/orion_agent.py` / `minddrive/minddrive_agent.py` 的 `sensors()`
- `ORION_SIMLINGO_COMPAT.md` 1.3
