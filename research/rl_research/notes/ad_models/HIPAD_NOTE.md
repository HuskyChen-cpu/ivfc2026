# HiP-AD：Apache-2.0、6V、B2D 86.77/69.09，AlignDrive 的备用候选

更新：2026-12-13  
来源：`nullmax-vision/HiP-AD`（main，commit `9610ed83`）、arXiv **2503.08612**、README/requirements。只读/CPU 扫描；未跑 CARLA/GPU、未下载权重。  
结论先行：HiP-AD（ICCV 2025，**Apache-2.0**）在 Bench2Drive 报告 **DS 86.77 / SR 69.09**，6 相机 1600×900 FOV70/110，**无 LiDAR/radar 传感器**，checkpoint 是 **GitHub release 直链**。它是 AlignDrive 的备用候选：license 干净、权重好拿、camera-only；但分数低约 2.3 DS / 4.1 SR，输出只有 **6×2 @5Hz（1.2s）**，不是 3s，需要外推/适配。  
> **第 113 轮修正**：1600×900 是渲染分辨率；pipeline 0.4 → 640×360 → 裁 8px → **640×352**。HiP-AD 使用 **4×4 `LIDAR2IMG = CAM2IMG @ LIDAR2CAM`**，`LIDAR2CAM` 是标准形式（不转置），与 SparseDriveV2/AlignDrive 不同。见 `HIPAD_PREPROCESS.md`。  
> **第 124 轮补充**：`flash-attn==2.7.0.post2` 的 GitHub release **没有 torch1.13 预编译 wheel**（cp38 资产从 torch2.1 起）；HiP-AD 的 `torch1.13+cu117+FA2.7` 组合需源码编译或升级 torch。见 `S7_6V_WHEEL_AVAILABILITY.md`。  
> **第 125 轮补充**：FA 是 **import-time 硬依赖**：`attention.py` 顶层 import flash_attn，`sparse_onedecoder.py` 又从 attention import，配置还有 6 个 `MultiheadFlashAttention`；没有 FA 连 import 都过不了。见 `HIPAD_FLASH_DEPENDENCY.md`。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | HiP-AD: Hierarchical and Multi-Granularity Planning with Deformable Attention for Autonomous Driving in a Single Decoder |
| 会议 | **ICCV 2025** |
| arXiv | **2503.08612** |
| 代码 | `nullmax-vision/HiP-AD`，commit `9610ed83` |
| License | **Apache-2.0** |
| B2D | **DS 86.77 / SR 69.09**（论文） |
| 权重 | **GitHub release 直链**：`hipad_stage2.pth`（1,173,535,966 B / 1119.2 MiB；sha256 `7711b69...613956`） |
| CARLA | 0.9.15 |
| Python | 3.8 |
| 环境 | torch 1.13.0+cu117 / torchvision 0.14.0+cu117 / mmcv-full 1.7.1 / mmdet 2.28.2 / flash-attn 2.7.0.post2 |

---

## 2. 传感器契约

`b2d_agent.py::sensors()`：

| 传感器 | 数量 | 参数 |
|---|---:|---|
| RGB | 6 | 1600×900；front/left/right/back-left/back-right FOV70；back FOV110 |
| LiDAR | 0 | **不请求**；只用硬编码 `lidar2img/lidar2ego` 做几何 |
| Radar | 0 | — |
| IMU/GNSS/SPEED | 1 each | — |
| BEV debug | 1 | 512×512 FOV50；仅可视化 |

**camera-only** 是相对 SparseDriveV2/AlignDrive 的一个优势：fixed-rig 不需要复制/拆分 LiDAR。

---

## 3. 输出契约

`b2d_agent.py`：

```python
plan_temp_name = 'plan_speed_5hz'
plan_spat_name = 'plan_spat_2m'
...
pred_temp_traj = outputs[0]['img_bbox'][plan_temp_name]  # (6,2) @5Hz
pred_spat_traj = outputs[0]['img_bbox'][plan_spat_name]  # (6,2) @2m?
pidcontroller.control_pid(pred_temp_traj, pred_spat_traj, ...)
```

- `fut_ts=6`、`ego_fut_ts=6`；
- `waypoint_time=0.2`（5Hz）；
- 时间轨迹 **6×2，horizon 1.2s**；
- 不是 AutoMoT 的 6×2 @0.5s（3s）；
- 需要把 1.2s 轨迹外推/插值到 3s，或只用短 horizon + 控制器补足。

---

## 4. 与 fixed-rig 的差距

| 项 | HiP-AD | fixed-rig |
|---|---|---|
| 相机数/名字 | 6，名字匹配 | 6 |
| 前/侧 FOV | 70 | 64.31–64.96 |
| 后视 FOV | 110 | 89.34 |
| front x/z | 0.80 / 1.60 | 0.307 / 1.477 |
| back x/z | -2.00 / 1.60 | -1.365 / 1.546 |
| LiDAR | 无 | 1（HiP-AD 不用） |
| BEV debug | 512×512 FOV50 | 无（仅可视化） |

6V 名字匹配，但 FOV/K/位置不同；camera-only 省掉 LiDAR 复制，但仍需替换 `lidar2img/lidar2ego` 和 FOV 验证。

---

## 5. 与 AlignDrive 对比

| 项 | HiP-AD | AlignDrive |
|---|---|---|
| 会议 | ICCV 2025 | NeurIPS 2026 |
| License | **Apache-2.0** | **MIT** |
| B2D DS/SR | 86.77 / 69.09 | **89.07 / 73.18** |
| 传感器 | 6V，**无 LiDAR** | 6V + LiDAR pose |
| 输出 | **6×2 @5Hz（1.2s）** | **15×2 @5Hz（3s）** |
| 权重 | **GitHub release 直链** | Google Drive |
| 环境 | torch1.13+cu117 / flash-attn2.7 | torch1.13+cu116 / flash-attn2.3.2 |

**结论**：AlignDrive 分数更高、horizon 更长，仍是 6V 首选；HiP-AD 是 license/权重更稳的备用，尤其如果 AlignDrive 的 Google Drive checkpoint 或显存有问题。

---

## 6. CPU-only 校验

```text
OK: HiP-AD contract (CPU only).
  ICCV 2025, Apache-2.0, B2D DS 86.77 / SR 69.09 (paper)
  6 cameras 1600x900 FOV70/110 + IMU/GNSS/SPEED; no LiDAR/radar
  output plan_speed_5hz (6x2 @5Hz = 1.2s) + plan_spat_2m
  env torch1.13+cu117 / flash-attn2.7 / CARLA0.9.15 / Python3.8
  fixed-rig FOV70 vs 64.3-65.0, back 110 vs 89.3 -> K/FOV risk
  => Apache-2.0 camera-only fallback; shorter horizon than AlignDrive
```

测试：`experiments/ad_models/test_hipad_contract.py`。

---

## 7. 限制

- 输出 horizon 1.2s < 3s；外推/插值未验证；
- checkpoint 大小/3090 显存/延迟未实测；
- FOV/K/相机位置不同；
- 环境与 AlignDrive/SparseDriveV2 都不同（cu117/flash-attn2.7）；
- 未跑 CARLA/GPU。

---

## 8. 参考

- <https://github.com/nullmax-vision/HiP-AD>
- <https://arxiv.org/abs/2503.08612>
- 本地快照：`repos/ad_models/hipad/`
- `ALIGNDRIVE_NOTE.md`、`ALIGNDRIVE_ENV.md`、`ALIGNDRIVE_OUTPUT_ADAPTER.md`
