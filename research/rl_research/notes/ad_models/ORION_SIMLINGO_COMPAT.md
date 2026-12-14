# ORION / SimLingo 代码级兼容性检查

更新：2026-12-11  
范围：实际 `team_code` agent 源码（不是 README 推断）。只读；未加载权重、未跑 CARLA/GPU。  
结论先行：**ORION 的 6 相机布局比之前估计更接近 fixed-rig；SimLingo 的 adapter 比之前估计更麻烦——它硬编码了 FOV 110 和相机外参，不能只做 resize。**

---

## 1. ORION

### 1.1 源码位置

- 仓库：`xiaomi-mlab/Orion`，commit `657f3cf0`，Apache-2.0
- 关键文件：
  - `team_code/orion_b2d_agent.py`（已读）
  - `adzoo/orion/configs/orion_stage3.py`（已读）
- 获取方式：raw/本地缓存；未完整 clone。

### 1.2 实际传感器（`sensors()`）

| ORION id | 位置 (x,y,z) | yaw | 分辨率 | FOV |
|---|---|---|---|---|
| CAM_FRONT | (0.80, 0.0, 1.60) | 0° | 1600×900 | 70° |
| CAM_FRONT_LEFT | (0.27, -0.55, 1.60) | -55° | 1600×900 | 70° |
| CAM_FRONT_RIGHT | (0.27, +0.55, 1.60) | +55° | 1600×900 | 70° |
| CAM_BACK | (-2.0, 0.0, 1.60) | 180° | 1600×900 | 110° |
| CAM_BACK_LEFT | (-0.32, -0.55, 1.60) | -110° | 1600×900 | 70° |
| CAM_BACK_RIGHT | (-0.32, +0.55, 1.60) | +110° | 1600×900 | 70° |
| IMU | (-1.4, 0, 0) | — | — | — |
| GPS | (-1.4, 0, 0) | — | — | — |
| SPEED | — | — | — | — |
| `bev`（仅 `IS_BENCH2DRIVE`） | (0,0,50) | pitch -90° | 512×512 | 50° |

### 1.3 与 fixed-rig-v1 的对比

| 相机 | ORION | fixed-rig | 差异 |
|---|---|---|---|
| front | 0.80/0/1.60, 70° | 0.307/-0.016/1.477, 64.56° | x/z 偏 0.5m；FOV 大 5.4° |
| front_left | 0.27/-0.55/1.60, -55°, 70° | 0.130/-0.495/1.476, -55.16°, 64.31° | **非常接近**（FOV 大 5.7°） |
| front_right | 0.27/+0.55/1.60, +55°, 70° | 0.157/+0.493/1.462, +56.40°, 64.79° | **非常接近** |
| back | -2.0/0/1.60, 180°, 110° | -1.365/-0.003/1.546, -179.86°, 89.34° | z/x 偏 0.6m；FOV 大 20.7° |
| back_left | -0.32/-0.55/1.60, -110°, 70° | -0.358/-0.485/1.557, -108.60°, 64.96° | **非常接近** |
| back_right | -0.32/+0.55/1.60, +110°, 70° | -0.379/+0.481/1.529, +110.79°, 64.84° | **非常接近** |

结论：ORION 的相机命名、数量、**侧后视位置**与 fixed-rig 接近；但 **front 的 x 差 0.493m/FOV 差 5.44°，back 的 x 差 0.635m/FOV 差 20.66°**，不能只说“高度接近”。硬编码 `lidar2img` 必须换 fixed-rig 标定；zero-shot 时 front/back 视野差异会带来性能损失。精确差值见 `FIXED_RIG_CAMERA_CONTRACT.md` 和 `experiments/ad_models/test_fixed_rig_vs_orion_cameras.py`。

### 1.4 实际输入/输出

- `self.track = Track.SENSORS`（但实际只吃相机 + ego，不用 LiDAR/radar）。
- 6 路相机在 `tick()` 中先 JPEG quality 20 重编码/解码（模拟训练数据压缩）；固定 rig 若跳过会影响分布。
- 硬编码 `lidar2img` / `lidar2cam` / `lidar2ego`：
  - 以 ORION 的 1600×900、FOV70/110、相机位置为基准；
  - 接 fixed-rig 时必须替换为 fixed-rig 标定，不能直接喂图；fixed-rig 的 3×4 `lidar2img` 已生成在 `experiments/ad_models/fixed_rig_lidar2img.json`，ORION/MindDrive 兼容的 4×4 `lidar2img`/`lidar2cam`/`cam_intrinsic` 在 `orion_fixed_rig_calibration.json`，320×640 预处理版在 `orion_fixed_rig_calibration_320x640.json`（见 `FIXED_RIG_CAMERA_CONTRACT.md` 第 3–5 节）。
- `bev` 伪相机：仅 `IS_BENCH2DRIVE` 时添加；但 `tick()` 无条件访问 `input_data['bev']` 并写入 `result['bev']`（主要给可视化/日志）。fixed-rig 没有这个传感器，需要：
  - 加一个 top-down 伪相机（512×512，FOV50，z=50，pitch -90），或
  - patch `tick()` 使 `bev` 可选。
- 输出：`output_data_batch[0]['pts_bbox']['ego_fut_preds']` → **6 个未来点（6×2）**；PID 转控制。
- 控制细节：
  - `throttle` clamp 到 [0, 0.75]；
  - `if speed > 5: throttle=0`（会限制高速段，部署时需确认是否保留）；
  - `brake`/`throttle` 互斥阈值 0.05。
- 显存：README FP16 >17GB；单 3090 24GB 可推理。
- 依赖：`mmcv`/`mmdet3d`/`Bench2DriveZoo`/`Config.fromfile`/`load_checkpoint`，比 SimLingo 重。

### 1.4b RGB/BGR 通道顺序（S7 必须处理）

fixed-rig SDK 输出 **RGB**（`sensors.py` 的 `Image.frombuffer('RGB', ..., 'BGRX')`），但 ORION `tick()` 按 CARLA 的 **BGR** 处理：`cv2.imencode/imdecode` 后交 `NormalizeMultiviewImage(to_rgb=True)`。如果直接把 fixed-rig RGB 喂进来，R/B 会被 `to_rgb=True` 再翻一次，模型看到错误颜色。

适配层必须先：

```python
img_bgr = np.ascontiguousarray(img_rgb[..., ::-1])
```

详见 `S7_RGB_BGR_CONTRACT.md` 和 `experiments/ad_models/test_rgb_bgr_agents.py`。

### 1.4c route/GPS 契约

fixed-rig SDK 只给 `route_ego` / `route_world` / `ego_pose`，**没有 GPS 经纬度/IMU compass**；ORION `tick()` 需要 `input_data['GPS']`/`IMU`/`SPEED`，`_init()` 用 GPS 全局计划求 `lat_ref/lon_ref`。PCLA bridge 的 `set_route()` 也要 WGS84 waypoint，且其 world plan 是相对第一个 GPS 点的局部米制，不能直接混用 fixed-rig `route_world`。详见 `S7_ROUTE_GPS_CONTRACT.md`；S7 正式路径优先走 AutoMoT 的 `route_ego`。

### 1.4d 输出契约

ORION 输出 `ego_fut_preds` **6×2 cumulative**，没有 path；AutoMoT 适配时 `traj=ego_fut_preds`，`route=ModelInput.route_ego`，不要重复 cumsum。详见 `S7_OUTPUT_ADAPTER.md`。

### 1.5 适配结论（更新）

- **比之前估计更适合做 S7 的 6 相机候选**：相机布局接近，主要改 `lidar2img/lidar2cam` + `bev` + 依赖；不需要重新设计 6 相机安装。
- 仍需微调：FOV/安装差异、JPEG 压缩、fixed-rig 图像尺寸；不要期待零样本。
- 7B 级延迟/显存仍是主要风险；先做单帧 FP16 smoke，再决定。

---

## 2. SimLingo

### 2.1 源码位置

- 仓库：`RenzKa/simlingo`，commit `743b243a`，Apache-2.0
- 关键文件：
  - `team_code/agent_simlingo.py`（已读）
  - `team_code/config_simlingo.py`（已读）
  - `team_code/simlingo_utils.py`（已读）
  - `simlingo_training/models/driving.py`（部分读）
- 获取方式：jsDelivr/raw；未完整 clone。

### 2.2 实际传感器

`config_simlingo.py`：

- `num_cameras = [0]` → **仅前视**。
- `camera_pos_0 = [-1.5, 0.0, 2.0]`
- `camera_width_0=1024`, `height_0=512`, `fov_0=110`
- IMU/GNSS/speedometer；无 LiDAR（配置里仍有 LiDAR 参数，但 agent 不建 LiDAR sensor）。

`agent_simlingo.py`：

- **RGB/BGR**：fixed-rig SDK 输出 RGB；SimLingo 用 `cv2.imencode/imdecode + COLOR_BGR2RGB`，按 CARLA BGR 处理。直接喂 fixed-rig RGB 会 R/B 互换；适配层需先 `img[..., ::-1]`。详见 `S7_RGB_BGR_CONTRACT.md`。
- `image_history_length = 1`；`image_buffer` maxlen 5 但 `rgbs = rgb` 只用当前帧。
- 每帧对相机图做 JPEG 编解码（模拟训练 JPEG artifacts），再 `rgb_pos[:int(h - h*4.8/16), :, :]`——**裁掉底部约 30%**（`4.8/16=0.3`）。
- 然后 `dynamic_preprocess(image_size=448, max_num=2)`（InternVL2），不是简单的 1024×512 resize。
- `camera_intrinsics = get_camera_intrinsics(W, H, 110)`：**硬编码 FOV 110**。
- `camera_extrinsics = get_camera_extrinsics()`：**硬编码平移 [-1.5, 0.0, 2.0]**，旋转单位阵。
- 因而：**fixed-rig 前视 FOV64.56、安装 x=0.307/z=1.477 不能直接复用**；必须覆盖这两个函数，或在数据侧把 fixed-rig 图像重投影到 SimLingo 虚拟相机（需要深度/LiDAR，成本高）。

### 2.3 实际输出/控制

- `speed_wps, route, language = self.model(model_input)`
- `route`：训练/评测中 `num_route_points=20`，`equal_spacing_route` 后是 **20×2** 等间距路线点。
- `speed_wps`：**10×2** 的 future waypoint 分支输出（`future_speed_waypoints=10`），不是 11×2，也不是标量速度；`control_pid` 用 `wp[0]`/`wp[2]` 估计 desired speed（0.5s 间隔）。
- `control_pid(pred_route, gt_velocity, pred_speed_wps)`：
  - `steer`：`LateralPIDController` 跟踪 `pred_route`；
  - `throttle/brake`：由 `pred_speed_wps` 估计 desired speed，PID + brake 阈值；
  - `brake = desired_speed < 0.4 or speed/desired_speed > 1.1`；
  - `throttle` clamp [0,1]（config `clip_throttle=1`）。
- 输出还有 `language`（VQA/commentary），闭环驾驶可忽略。
- 结论：**它不是“11 waypoints + speed”直接输出 6×2**；而是 **20 点 route + 10 点 speed waypoints（2D）+ language**。之前的 adapter 设计需要修正。第 49 轮已用源码 `ast` 校验：`future_speed_waypoints=10`，`speed_wps_head` 输出 10×2。

### 2.4 与 fixed-rig 的差异（更新）

| 项 | SimLingo | fixed-rig | 影响 |
|---|---|---|---|
| 相机 | 1× 1024×512 FOV110，x=-1.5/z=2.0 | 1× 1600×900 FOV64.56，x=0.307/z=1.477 | **FOV/安装差异大**；不能只 resize |
| 裁剪 | 底部 30% 裁掉 | 无 | 需复现裁剪或改配置 |
| 预处理 | InternVL2 dynamic 448 tiles | 无 | 需复现 `dynamic_preprocess` |
| 内参/外参 | 硬编码 FOV110 / [-1.5,0,2.0] | 标定 K / 安装 | **必须覆盖** |
| 历史 | 1 帧 | AutoMoT 4 帧 | SimLingo 只用当前帧 |
| 输出 | 20 route + 10 speed wps (2D) + language | 6×2 traj + 20 route | 需从 route+desired speed 构造 6×2 |
| 频率 | 20Hz 控制；data_save_freq=5 | 20Hz | 控制周期可对齐 |

### 2.5 适配结论（更新）

- 仍是最低算力/最低训练成本的候选，但**不是“零改 adapter”**：
  1. 必须替换/参数化 `get_camera_intrinsics` 与 `get_camera_extrinsics`；
  2. 必须复现底部裁剪 + InternVL2 dynamic preprocess（或改模型输入层）；
  3. 输出侧要把 `pred_route` 映射到 20×2，把 `pred_speed_wps`（10×2）+ route 映射到 6×2（按时间/弧长），而不是直接截 11 点；
  4. FOV 差异最好用微调吸收；零样本预期低。
- 之前的 CPU shape smoke 只验证了“11→6×2”的通用几何，**不代表 SimLingo 实际输出契约**；下一步应改成 20 route + speed→6×2 的测试。

---

## 2.6 PCLA 0.9.16 端口（ORION）

PCLA `pcla_agents/orion/orion_agent.py` 已把 `bev` 改成可选：

```python
bev = input_data['bev'][1][:, :, :3] if 'bev' in input_data else None
```

- fixed-rig 没有 top-down `bev` 时不会 KeyError；`save()` 也只在 `bev` 存在时写图。
- PCLA config `orion_stage3_agent_fp16_pcla.py` 使用 `./pcla_agents/orion_pretrained/pretrain_qformer/`。
- 仍需替换 `lidar2img/lidar2cam` 为 fixed-rig 标定；详见 `PCLA_0916_PORTS.md`。

## 3. 对 S7 / AutoMoT 的影响

| 模型 | 之前判断 | 代码级修正 |
|---|---|---|
| ORION | 6 相机“重映射+微调”，成本中高 | 相机布局接近 fixed-rig；主要改标定矩阵/`bev`/依赖；**适配成本下调** |
| SimLingo | 前视 resize + 20 route/10 speed wps→6×2，成本低-中 | 硬编码 FOV110/外参 + 底部裁剪 + dynamic preprocess；**适配成本上调** |
| 两者共同 | 输出可接 6×2 | ORION 直接 6×2；SimLingo 需从 20 route + speed 构造 |

**建议顺序（更新）：**
1. ORION 先做 FP16 单帧 smoke（标定替换 + `bev` 处理），确认 3090 显存/延迟；若可接受，S7 优先 ORION。
2. SimLingo 仍可做低成本 baseline，但先改 `simlingo_utils` 的相机参数 + 预处理，不要直接 resize 上线。
3. 两者都不要在 fixed-rig 上零样本评估后下结论；必须先对齐标定/预处理并微调。

---

## 4. 参考链接

- ORION：<https://github.com/xiaomi-mlab/Orion> · `team_code/orion_b2d_agent.py`
- SimLingo：<https://github.com/RenzKa/simlingo> · `team_code/agent_simlingo.py` · `team_code/simlingo_utils.py`
- fixed-rig：`sdk/ivfc_mkz_scene0061_rig.json`、`sdk/fixed_sensors.py`
- 上一轮 adapter 设计：`AUTOMOT_ALIGNMENT.md`
