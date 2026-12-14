# S7 相机 x 轴符号：不用翻图，B2D 只是 ego y=left

更新：2026-12-14  
来源：`sparsedrivev2_fixed_rig_calib.json`、B2D agent 硬编码 `LIDAR2EGO`/`LIDAR2CAM`/`CAM2IMG`、fixed-rig `lidar2ego`/`lidar2img`。只读/CPU 几何校验；未跑 CARLA/GPU、未下载权重、未改 SDK。  
结论先行：之前一直挂着的“相机 x 轴左右符号”不是图像翻转问题，而是 **ego 坐标系 y 方向不同**：B2D agent 用 **y=left**，CARLA/fixed-rig 用 **y=right**。把同一个物理点转换到各自坐标系后，fixed-rig 和 B2D 都把“右侧”投到图像右侧（u > 800）；只有把 CARLA 的 y=+2 直接塞进 B2D 才会投到左侧。**不要水平翻图**；只转换 target/route/command/轨迹的 y 符号。本轮已把前视 + 5 路侧/后视全部投影验证。

---

## 1. 几何设置

物理点：ego 前 10m、右 2m、地面高度（z=0）。

Fixed-rig（CARLA，y=right）：

```python
p_ego = [10, +2, 0, 1]
p_lidar = inv(fixed_lidar2ego) @ p_ego
u = project(fixed_lidar2img_front, p_lidar)
```

B2D（ego y=left）：

```python
p_ego_b2d = [10, -2, 0, 1]          # 物理右 -> y=-2
p_lidar_b2d = inv(B2D_LIDAR2EGO) @ p_ego_b2d
u = project(B2D_CAM2IMG @ B2D_LIDAR2CAM, p_lidar_b2d)
```

B2D 的错误用法：

```python
p_lidar_wrong = inv(B2D_LIDAR2EGO) @ [10, +2, 0, 1]   # 没翻 y
```

---

## 2. CPU 结果（全 6 路）

```text
OK: S7 camera x-sign geometry (CPU only, all 6 cameras).
  center u=800.0
  fixed front: right u=1070.5, left u=548.3
  B2D front (y=left): right u=1048.4, left u=551.6
  B2D with CARLA y sign (wrong): right u=551.6 -> looks left
  all 6 cameras (B2D right/left | fixed right/left):
    CAM_FRONT          914.3/  685.7 |   931.9/  684.7
    CAM_FRONT_RIGHT    914.3/  685.7 |   890.4/  639.4
    CAM_FRONT_LEFT     914.3/  685.7 |   935.3/  682.4
    CAM_BACK           856.0/  744.0 |   876.3/  719.4
    CAM_BACK_LEFT      914.3/  685.7 |   898.1/  647.2
    CAM_BACK_RIGHT     914.3/  685.7 |   903.0/  651.5
  => no image flip; convert ego-y sign for B2D targets/routes/commands
  => still do a real-image sign smoke before CARLA
```

前视单独对比：

| 输入 | 物理右点 u | 物理左点 u |
|---|---:|---:|
| fixed-rig front | **1070.5** | 548.3 |
| B2D front（y=left，正确） | **1048.4** | 551.6 |
| B2D front（直接塞 CARLA y=+2） | 551.6（错，像左侧） | — |

全 6 路：B2D 右点 u 在 856–914、左点在 686–744；fixed 右点 876–935、左点 639–719；所有相机都是右点 > cx、左点 < cx。  
两种正确投影的 u 差 <50px（FOV/相机位置不同），方向一致。

---

## 3. 对 6V backend 的影响

- **不要**对任何一路相机做水平翻转；
- 送入 B2D 模型的 `target_point` / `route` / `command` / 未来轨迹，如果来自 CARLA ego（y=right），需要做 y 符号转换；
- 第 111/112/113 轮的 LiDAR 轴系 `C` 已经处理 LiDAR 坐标；**不要**再对图像或 K 做额外翻转，避免双重转换；
- SparseDriveV2/AlignDrive/HiP-AD 的输出轨迹如果沿用 B2D 的 y=left，也要在 adapter 里翻回 CARLA y=right（与第 91/95/98 轮的输出适配一致）；
- 这解释了之前 `lidar2cam @ C` 与 B2D hardcoded 第一行符号的差异：不是相机 x 轴反了，而是 ego/lidar 轴系与 y 方向约定不同。

---

## 4. 证明了什么 / 没证明什么

### 证明

- 全 6 路相机在 fixed-rig 与 B2D 中都把物理右侧投到 cx 右侧、左侧投到 cx 左侧；
- B2D 的 y=left 与 CARLA 的 y=right 是唯一需要的符号转换；
- 不翻图也能让左右一致；
- 直接沿用 CARLA y 符号会让右侧看起来在左侧。

### 没证明

- 真实图像纹理/检测器的左右偏好（仍需单帧图像 smoke）；
- 真实模型/CARLA 闭环；
- 输出轨迹的符号（已有 adapter，但需实车 smoke）；
- 侧/后视的完整检测性能（几何方向已验，但 FOV/分辨率差异仍在）。

---

## 5. 限制

- 只用硬编码矩阵/标定包，不含真实图像；
- 全 6 路几何方向已验，但 FOV/分辨率/检测性能差异仍在；
- 未跑 CARLA/GPU。

---

## 6. 参考

- `experiments/ad_models/s7_camera_sign_geometry.py`
- `experiments/ad_models/test_s7_camera_sign_geometry.py`
- `sparsedrivev2_fixed_rig_calib.json`
- `repos/ad_models/hipad/b2d_agent.py`（`LIDAR2EGO`/`LIDAR2CAM`/`CAM2IMG`）
- `SPARSEDRIVEV2_PREPROCESS_CONVENTION.md`、`ALIGNDRIVE_PREPROCESS.md`、`HIPAD_PREPROCESS.md`
