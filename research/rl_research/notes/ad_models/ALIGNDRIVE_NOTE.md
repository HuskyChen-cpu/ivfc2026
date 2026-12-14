# AlignDrive：MIT、6V、B2D 89.07/73.18，新的 S7 强候选

更新：2026-12-13  
来源：`YanhaoWu/AlignDrive`（main，commit `52f3a30a`）、arXiv **2601.01762**、README/INSTALL/EVALUATION。只读/CPU 扫描；未跑 CARLA/GPU、未下载权重。  
结论先行：AlignDrive（NeurIPS 2026，**MIT**）在 Bench2Drive 报告 **DS 89.07 / SR 73.18**，6 相机 1600×900 FOV70/110，输出 15×2（2m/5Hz，前 6 个用于控制）。它是比 SparseDriveV2 更值得排进 S7 的新候选：**MIT、SR 更高、6V 名字匹配**；但输出不是 6×2 @0.5s，FOV/K/相机位置与 fixed-rig 不同，checkpoint/VRAM/延迟未实测。  
> **第 112 轮修正**：1600×900 是相机渲染分辨率；test pipeline 会 resize 0.4 → 640×360，再裁 8px → **640×352**。AlignDrive 的 `resize_scale=1`，K 在 agent 内不缩放，pipeline 负责 ×0.4；不能复用 SparseDriveV2 的 0.44/704×384。见 `ALIGNDRIVE_PREPROCESS.md`。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | AlignDrive: Aligned Lateral-Longitudinal Planning for End-to-End Autonomous Driving |
| 会议 | **NeurIPS 2026** |
| arXiv | **2601.01762** |
| 代码 | `YanhaoWu/AlignDrive`，commit `52f3a30a` |
| License | **MIT**（SparseDrive-derived 部分也是 MIT） |
| CARLA | **0.9.15** |
| Python | **3.8** |
| 依赖 | mmdet 2.28.2、PyTorch/MMCV/FlashAttention 单独安装 |
| 权重 | Google Drive 链接（README）；id `1Z91nzvlXuyzKPjxyViKjjfYOpq7RbU6t`；size/哈希未核实（本轮网络取不到） |
| B2D | **DS 89.07 / SR 73.18 / Efficiency 212.07 / Comfort 16.86**（Think2Drive expert 组，论文报告） |

---

## 2. 传感器契约

`b2d_agent.py::sensors()`：

| 传感器 | 数量 | 参数 |
|---|---:|---|
| RGB | 6 | 1600×900；front/left/right/back-left/back-right FOV70；back FOV110 |
| LiDAR | 1 | `LIDAR_TOP`，仅 pose/`lidar2global`；配置 `use_lidar=False` |
| IMU/GNSS/SPEED | 1 each | — |
| BEV debug | 1 | 512×512 FOV50，z=50，pitch=-90；agent 只用于保存可视化；模型代码未见消费 |

相机位置（B2D 布局）：

```text
front      x 0.80, z 1.60, yaw 0
front left x 0.27, y -0.55, z 1.60, yaw -55
front right x 0.27, y 0.55, z 1.60, yaw 55
back       x -2.00, z 1.60, yaw 180, FOV110
back left  x -0.32, y -0.55, z 1.60, yaw -110
back right x -0.32, y 0.55, z 1.60, yaw 110
```

---

## 3. 输出契约

`inference_config.py`：

```python
control_setting = {
    'spatial': 'spatial_interval_2_traj',
    'temporal': 'temporal_interval_2_traj',
    'valid_waypoints': 6
}
require_longitudinal_output = True
```

数据转换器：

```text
spatial_intervals_m = [2, 5]
temporal_strides = [2, 5]
assumed_fps = 10
NUM_POINTS = 15
```

即：

- 模型输出 **15×2**；
- `interval_2` = **2m 空间间隔 / 5Hz（0.2s）**；
- 控制只用前 **6** 个；
- **不是** AutoMoT 的 6×2 @0.5s（3s）。

需要类似 SparseDriveV2 的输出适配：把 2m/5Hz 的 15 点路径按速度/时间重采样到 6×2 @0.5s；不能直接截前 6 个。

---

## 4. 与 fixed-rig 的差距

| 项 | AlignDrive | fixed-rig |
|---|---|---|
| 相机数/名字 | 6，名字匹配 | 6 |
| 分辨率 | 1600×900 | 1600×900 |
| 前/侧 FOV | 70 | 64.31–64.96 |
| 后视 FOV | 110 | 89.34 |
| front x/z | 0.80 / 1.60 | 0.307 / 1.477 |
| back x/z | -2.00 / 1.60 | -1.365 / 1.546 |
| LiDAR | pose only | 1，yaw -0.12 |
| BEV debug | 512×512 FOV50 | 无（仅可视化，不需要） |

结论：**6V 名字匹配**，但 FOV/K/相机位置差异明显；必须替换 `cam_lidar2img`/`lidar2ego`，FOV 分布差是精度风险。

---

## 5. 对 S7 的影响

### 优点

- **MIT**（比 SparseDriveV2 的 license 分支不一致更干净）；
- B2D **89.07/73.18**，SR 高于 SparseDriveV2 70.00；
- 6V 相机名与 fixed-rig 完全匹配；
- 输出 15×2，已有 2m/5Hz 语义，适配到 6×2 的路径明确；
- 代码含 CARLA/B2D agent、训练/评测/转换脚本。

### 风险

- 输出 **2m/5Hz**，不是 0.5s；需要新的输出 adapter；
- FOV 70/110 vs fixed-rig 64.3/89.3；相机 x/z 不同；
- checkpoint 大小、3090 显存、延迟**未实测**；
- 依赖 Python3.8 + mmdet2.28 + FlashAttention + CUDA 扩展；
- BEV debug 相机同 SparseDriveV2 模式（agent 只保存可视化），需要 agent fork 关闭/guard。

### 排序建议

- 与 SparseDriveV2 并列 S7 6V 第一梯队；若 license 优先，AlignDrive 更干净；
- 先做 checkpoint/显存/延迟 smoke，再做 6V 接口 + 输出 adapter；
- 仍排在 SafeDriveVLA 单前视 smoke 之后（单前视接口成本更低）。

---

## 6. CPU-only 校验

```text
OK: AlignDrive contract (CPU only).
  NeurIPS 2026, MIT, B2D DS 89.07 / SR 73.18 (paper)
  6 cameras 1600x900 FOV70/110 + LiDAR pose + IMU/GNSS/SPEED
  output 15x2 at 2m/5Hz, first 6 used -> not 6x2 @0.5s
  fixed-rig 6V names match, but FOV70 vs 64.3-65.0, back 110 vs 89.3
  front x 0.80 vs 0.307, back x -2.0 vs -1.365 -> K/lidar2ego + FOV risk
  => strong S7 candidate; needs output adapter + checkpoint/VRAM smoke
```

测试：`experiments/ad_models/test_aligndrive_contract.py`。

---

## 7. 参考

- <https://github.com/YanhaoWu/AlignDrive>
- <https://arxiv.org/abs/2601.01762>
- 本地快照：`repos/ad_models/aligndrive/`
- `SPARSEDRIVEV2_OUTPUT_ADAPTER.md`、`SPARSEDRIVEV2_CALIB_PACKAGE.md`
- `S7_FOV_MISMATCH.md`、`S7_CAMERA_BUNDLE_PROTO.md`
