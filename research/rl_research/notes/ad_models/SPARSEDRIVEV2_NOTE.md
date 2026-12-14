# SparseDriveV2：B2D 89.15/70.00 的 6V + BEV 评分规划器

更新：2026-12-12  
来源：论文 **SparseDriveV2: Scoring is All You Need for End-to-End Autonomous Driving**（arXiv **2603.29163**，ECCV 2026）、`swc-17/SparseDriveV2` 的 `bench2drive` 分支（commit `e42ea59d`）。只读；未下载权重、未跑 CARLA/GPU。  
结论先行：SparseDriveV2 是新的 **S7 强候选**：B2D **DS 89.15 / SR 70.00**，高于 SafeDriveVLA（87.29/68.18）和 ORION/MindDrive；模型是 **ResNet-50**，远小于 1B VLA，代码和权重已公开。代价是 **6 相机 + LiDAR 变换 + 硬编码 B2D 标定**，仍受 S7 6V 接口缺口影响；且 `bench2drive` 分支 MIT / `main` Apache-2.0 的 license 不一致，提交前必须澄清。**第 88 轮确认 `bev` 仅可视化，不是模型输入**。若 6V 接口扩展完成，它可能取代 SafeDriveVLA 成为 S7 首选；当前仍以 SafeDriveVLA 的单前视路径为先。

---

## 1. 基本信息

- 论文：SparseDriveV2: Scoring is All You Need for End-to-End Autonomous Driving。
- arXiv：**2603.29163**（2026）；ECCV 2026。
- 机构：清华大学、Horizon Continental Technology、Horizon。
- 代码：<https://github.com/swc-17/SparseDriveV2>。
- B2D 分支：`bench2drive`，commit `e42ea59d`（2026-05-07 发布）。
- 权重：HF `wenchaosun/SparseDriveV2`（NAVSIMv1/v2 + B2D stage1/2）。
- 本地快照：`repos/ad_models/sparsedrivev2/`。
- License：**B2D 分支 MIT**（c) 2024 swc-17，与 upstream SparseDrive MIT 逐字节相同）；`main` 分支 Apache-2.0；**HF 权重无 license 元数据**。代码 MIT 合理，但权重 license 未声明；提交前需作者确认，或优先 AlignDrive/HiP-AD。见 `SPARSEDRIVEV2_LICENSE_AUDIT.md`。

---

## 2. B2D 结果

| Method | DS | SR (%) | Efficiency | Comfort | Multi-ability |
|---|---:|---:|---:|---:|---:|
| SafeDriveVLA CMD | 87.29 | 68.18 | 263.51 | 31.34 | — |
| **SparseDriveV2** | **89.15** | **70.00** | 199.84 | 18.32 | 67.67 |
| SimLingo | 85.07 | 67.27 | 259.23 | 33.67 | 67.28 |
| ORION | 77.74 | 54.62 | 151.48 | 17.38 | 54.72 |

注意：论文/README 报告值，**未在本机复现**；B2D 数据 CC BY-NC-ND，只做 held-out 评测。Comfort 18.32 低于 SafeDriveVLA/SimLingo，但本地 B2D comfort 指标本身有 bug，不能直接排序。

---

## 3. 输入契约

`leaderboard/team_code/sparsedrive_b2d_agent.py`：

```python
CAMERAS = ['CAM_FRONT', 'CAM_FRONT_RIGHT', 'CAM_FRONT_LEFT',
           'CAM_BACK', 'CAM_BACK_LEFT', 'CAM_BACK_RIGHT']
frame_rate = 10
resize_scale = 0.44
```

6 相机：

- 原始 1600×900，渲染后 `W=1600*0.44=704`、`H=900*0.44=396`；
- 前/前左/前右/后左/后右 FOV70，后视 FOV110；
- JPEG20 编码；
- 模型 `final_dim=(704,384)`，会裁掉 12px 高度；
- 另有 **`bev` 伪相机**：512×512、FOV50、z=50、pitch=-90（仅 `IS_BENCH2DRIVE` 时添加；**第 88 轮确认仅可视化，模型不消费**）；
- LiDAR：`LIDAR_TOP` 64 线；但 agent **不读取点云**，只用 LiDAR 的 transform 计算 `lidar2global/ego2global`；
- IMU/GNSS/SPEED；
- 硬编码 `lidar2cam` / `lidar2ego` / `bev_extrinsic` / `bev_intrinsic`，按 B2D 相机布局；
- route planner：`RoutePlanner(4.0, 50.0)`，near/far target points。

### 与 fixed-rig 的差距

- 6 相机命名/位置与 fixed-rig 接近，但前后 FOV、x/z 有差异；
- `lidar2cam/lidar2img` 必须用 fixed-rig 标定重算；
- `bev` 512×512 FOV50 **仅可视化**（第 88 轮确认）；agent fork 关闭 `bevcam_pred` + guard 即可，不需要渲染或离线生成；
- LiDAR transform 需要替换为 fixed-rig 的 `LIDAR_TOP` 外参；
- S7 `ModelInput`/remote 只带前视，仍需 `cameras` 扩展或隔离 workaround；
- RGB/BGR、JPEG20、裁剪与 ORION/SimLingo 类似。

---

## 4. 输出契约

模型输出：

- `lat_reg_final`：**15×2** 路径，1m 间隔；坐标系是 **[lateral, forward]**（约 x=left, y=forward），不是 [forward, lateral]；
- `lon_reg_final`：**6** 个速度，对应 0.5s 间隔；
- `time_points = [(0,0.5), (0.5,1), ..., (2.5,3)]`；
- `control_pid` 用 `lon_reg_final[0]` 做纵向目标，用 `lat_reg_final` 做横向 aim。

到 AutoMoT 6×2 的适配：

1. **先换轴**：`[forward, lateral] = [lat_reg_final[:,1], -lat_reg_final[:,0]]`（假设第 0 列是 left；仍需单帧 sign smoke）；
2. 前面补 ego origin `(0,0)`；
3. 按弧长累计；
4. 用 `lon_reg_final` 的 0.5s 速度积分出目标距离：**已确认是 m/s**，直接 `distance = cumsum(speed * 0.5)`；不是位移/累计距离；
5. 在路径上插值，得到 6×2 @0.5s。

证据：

- `get_future_waypoints(..., mode="ego")`：`xy = next2cur_lidar[[1,0],3]`，然后 `xy[0] *= -1`，即 `[-right, forward] = [left, forward]`；
- `control_pid()`：`angle = 90 - atan2(aim[1], aim[0])`，只有 `aim[0]=lateral, aim[1]=forward` 才成立；若按 [forward, lateral] 会得到错误转向；
- `get_vel_seq()`：`vel = dist / (end - start)`，`end-start=0.5s`，所以 `lon_reg_final` 是 **m/s**，不是位移。

CPU-only 示例（`test_sparsedrivev2_contract.py` + `test_sparsedrivev2_output_frame.py` + `test_sparsedrivev2_speed_units.py`）：

```text
lat_reg_final 15x2 [lateral, forward] -> [forward, lateral] -> 6x2 @0.5s
lon_reg_final 6 x m/s -> cumsum(speed * 0.5) = distance
```

注意：轴顺序已确认是 [lateral, forward]；**左/右符号仍需单帧 CARLA smoke**。不要直接把 raw 15×2 当 AutoMoT [forward, lateral]，否则轨迹会旋转 90°。不要直接复用其 PID。

---

## 5. 运行环境

`docs/quick_start.md` / `requirement.txt`：

- Python **3.8**；
- torch **2.0.1+cu118**、torchvision 0.15.2；
- `mmcv_full==1.7.1`、`mmdet==2.28.2`；
- 需要编译 `projects/mmdet3d_plugin/ops` 的 CUDA `deformable_aggregation`；
- 需要 B2D 数据、`b2d_infos_train/val.pkl`、K-means anchors；
- 权重：`sparsedrive_small_b2d_stage1.pth`（907,962,561 B / 866.0 MiB）/ `stage2.pth`（887,103,732 B / 846.0 MiB）；HF sha256 见 `S7_6V_CHECKPOINT_INVENTORY.md`。

这与 S7 现有 Python/torch 栈可能不同，需要独立环境；不要在 8GB 本机跑完整 CARLA/B2D。

---

## 6. 对 S7 排序的影响

**如果 6V 接口扩展完成**：

- SparseDriveV2 的 DS/SR 高于 SafeDriveVLA；
- ResNet-50，显存/延迟应远低于 1B VLA（未实测）；
- 输出 15×2 + 6 speed，天然接近 6×2 @0.5s；
- 可能是比 SafeDriveVLA 更稳的 S7 首选。

**当前仍以 SafeDriveVLA 为先**：

- SafeDriveVLA 单前视，不需要 6V 扩展；
- SparseDriveV2 需要 6V + 固定标定 + 新环境（`bev` 仅可视化，不需要）；
- license 不一致，提交前必须澄清；
- 未实测显存/延迟。

建议顺序：

1. SafeDriveVLA 单帧 smoke（单前视、无 6V 缺口）
2. **SparseDriveV2** 作为 6V 主候选（若 6V 扩展完成）
3. Orion-Lite 轻量备选
4. MindDrive 3B / ORION 7B 6V 对照

---

## 7. CPU-only 校验

`experiments/ad_models/test_sparsedrivev2_contract.py`：

```text
OK: SparseDriveV2 Bench2Drive contract (CPU only).
  B2D 89.15/70.00; ResNet-50; 6 cameras 1600x900*0.44=704x396, FOV70/110
  extra bev 512x512 FOV50 (visualization only; model does not consume)
  output: lat_reg_final 15x2 + lon_reg_final 6 -> 6x2 @0.5s
  hardcoded lidar2cam/lidar2img need fixed-rig replacement
  license inconsistent: bench2drive MIT vs main Apache-2.0
  needs Python3.8 + torch2.0.1 + mmcv1.7.1 + CUDA deformable_aggregation
```

不是模型推理/CARLA 结果，是源码/配置契约检查。

---

## 8. 参考

- 论文：<https://arxiv.org/abs/2603.29163>
- 代码：<https://github.com/swc-17/SparseDriveV2/tree/bench2drive>
- 权重：<https://huggingface.co/wenchaosun/SparseDriveV2>
- 本地快照：`repos/ad_models/sparsedrivev2/`
- `S7_MULTICAM_INTERFACE_GAP.md`、`S7_CAMERA_PAYLOAD.md`
- `ORION_LITE_NOTE.md`、`SAFEDRIVEVLA_NOTE.md`
