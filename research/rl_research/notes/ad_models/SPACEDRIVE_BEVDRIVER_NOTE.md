# SpaceDrive / BEVDriver：两个新 VLM 驾驶模型，但都不是当前 S7 可跑候选

更新：2026-12-13  
来源：`zhenghao2519/SpaceDrive`（main，commit `6377cf7e`）、`Intelligent-Vehicles-Lab-HM/BEVDriver`（main，commit `73410635`）。只读/CPU 扫描；未跑 CARLA/GPU、未下载权重。  
结论先行：**SpaceDrive**（CVPR 2026，MIT，7B VLM）论文声称 Bench2Drive 闭环 **DS 78.02**，但公开仓库只有 **nuScenes 开环**训练/评测代码，**没有 CARLA/team_code/B2D agent**；**BEVDriver**（IROS 2025，Apache-2.0）是 CARLA 闭环，但跑在 **CARLA 0.9.10.1 + LangAuto**，4 相机 FOV100 + 1 LiDAR，不是 Bench2Drive，也不是 fixed-rig drop-in。两者都只进 watchlist，不作为 S5 教师或 S7 首选。

---

## 1. SpaceDrive

### 基本信息

| 项 | 事实 |
|---|---|
| 论文 | SpaceDrive: Infusing Spatial Awareness into VLM-based Autonomous Driving |
| 会议 | **CVPR 2026** |
| arXiv | **2512.10719** |
| 代码 | `zhenghao2519/SpaceDrive`，MIT |
| 基座 | LLaVA-1.5-7B / Qwen2.5-VL-7B |
| 权重 | Hugging Face：`spacedrive-llava1.5-7b-unidepth`、`spacedrive-qwen2.5vl-7b-unidepth`、`spacedrive_plus-*` |
| 报告 | nuScenes 开环 L2/Collision/Intersection；摘要称 **B2D DS 78.02** |

### 方法

- 把 3D 坐标（多视角深度、历史 ego state、文本 prompt）编码成 **explicit positional encodings**；
- 3D PE 叠加到 2D visual tokens；
- 用坐标 PE 替代 digit-wise 数值 token，直接回归轨迹坐标；
- 声称提升空间关系理解与规划精度。

### 公开仓库实际内容

`tree_paths.txt`（101 个 entry）只有：

```text
projects/mmdet3d_plugin/datasets/nuscenes_dataset.py
scripts/evaluation/eval_planning.py
scripts/evaluation/eval_planning_vad.py
scripts/evaluation/eval_planning_uniad.py
docs/{env_setup,train_test,data_model}.md
projects/configs/spacedrive/*.py
```

**没有**：

```text
leaderboard/
team_code/
bench2drive/
carla/
```

`docs/train_test.md` 只给 nuScenes 训练/评测命令；`docs/data_model.md` 只下载 nuScenes + OmniDrive info。即 **B2D 78.02 是论文数字，公开仓库没有可运行的 B2D agent**。

### 环境

```text
Python 3.9
torch 2.1.1 / torchvision 0.16.1 / torchaudio 2.1.1
CUDA 11.8
mmcv-full 1.7.2
mmdetection3d（submodule）
unidepth（submodule）
```

7B 权重 FP16 约 14GB，3090 24GB 理论可推理但需实测；本机 8GB 不够。**未实测**。

### 对 S7 的影响

- B2D 78.02 低于 SparseDriveV2 89.15、SafeDriveVLA 87.29、SimLingo 86.08；
- 没有 B2D agent/传感器代码，接入 fixed-rig 需要自己写 CARLA team_code；
- 7B VLM 延迟/显存未知；
- **只进 watchlist**：如果后续发布 B2D agent，再评估；当前不作为 S7 候选。

---

## 2. BEVDriver

### 基本信息

| 项 | 事实 |
|---|---|
| 论文 | BEVDriver: Leveraging BEV Maps in LLMs for Robust Closed-Loop Driving |
| 会议 | **IROS 2025** |
| 代码 | `Intelligent-Vehicles-Lab-HM/BEVDriver`（旧 URL `intelligent-vehicles/BEVDriver` 重定向） |
| License | **Apache-2.0**（`BEVDriver/LICENSE`；GitHub API 根 license 为 null） |
| CARLA | **0.9.10.1** |
| 基座 | Llama-7B + BEV encoder |
| 评测 | LangAuto（Tiny/Full 等），**不是 Bench2Drive** |
| 数据 | LMDrive 数据（OpenDILabCommunity/LMDrive） |

### 传感器

`bevdriver_agent.py::sensors()`：

| 传感器 | 数量 | 参数 |
|---|---:|---|
| RGB | 4 | front 1200×900 FOV100；left/right/rear 400×300 FOV100 |
| LiDAR | 1 | `sensor.lidar.ray_cast`，yaw -90 |
| IMU/GNSS/SPEED | 1 each | — |
| Radar | 0 | — |

### 与 fixed-rig 的差距

| 项 | BEVDriver | fixed-rig |
|---|---|---|
| 相机数 | 4 | 6 |
| 前视 | 1200×900 FOV100 | 1600×900 FOV64.31–64.96 |
| 侧后视 | 400×300 FOV100 | 1600×900 FOV64.31–64.96（后视 89.34） |
| LiDAR | 1，yaw -90 | 1，yaw -0.12 |
| CARLA | 0.9.10.1 | 0.9.16（主环境） |
| Benchmark | LangAuto | B2D 0.0.4 / IVFC S5/S7 |

不是 6V 接口问题，而是 **4V→6V、FOV100→64.5、CARLA 0.9.10.1→0.9.16** 的多重差异；需要重训/大量适配。

### 对 S7/S5 的影响

- LangAuto 分数不能与 B2D 横比；
- 4 相机 + FOV100 与 fixed-rig 差异大；
- Llama-7B 较重，3090 可推理但延迟未知；
- **不作为 S5 教师，也不作为 S7 首选**；只保留“BEV + LLM”思路参考。

---

## 3. CPU-only 校验

```text
OK: SpaceDrive / BEVDriver contract (CPU only).
  SpaceDrive: CVPR 2026, MIT, 7B VLM, B2D paper DS 78.02
  SpaceDrive public repo: nuScenes open-loop only; no CARLA/team_code/B2D agent
  SpaceDrive env: Python3.9 + torch2.1.1 + mmcv-full1.7.2 + CUDA11.8
  BEVDriver: IROS 2025, Apache-2.0, CARLA 0.9.10.1, LangAuto, Llama-7B
  BEVDriver sensors: 4 cameras FOV100 (1200x900 front, 400x300 side/rear) + 1 LiDAR
  fixed-rig: 6 cameras 1600x900 FOV64.31-64.96 + 1 LiDAR -> not drop-in
  => both watchlist; neither is an S7 priority without a B2D agent/port
```

测试：`experiments/ad_models/test_spacedrive_bevdriver_contract.py`。

---

## 4. 结论

- **SpaceDrive**：B2D 78.02 是论文数字，公开代码只有 nuScenes 开环；没有 B2D agent，不能直接跑 IVFC/S7。只进 watchlist。
- **BEVDriver**：CARLA 0.9.10.1 + LangAuto + 4V FOV100，不是 B2D，也不是 fixed-rig drop-in。只参考 BEV+LLM 思路。
- 两者都不改变 S7 顺序：**SafeDriveVLA 单帧 smoke → SparseDriveV2 6V → Orion-Lite/MindDrive/ORION 对照 → SimLingo**。
- S5 仍优先 LEAD expert；这两个模型没有 S5 施工场景能力。

---

## 5. 参考

- SpaceDrive：<https://github.com/zhenghao2519/SpaceDrive>、<https://arxiv.org/abs/2512.10719>
- BEVDriver：<https://github.com/Intelligent-Vehicles-Lab-HM/BEVDriver>
- 本地快照：`repos/ad_models/spacedrive/`、`repos/ad_models/bevdriver/`
- `GRAPHPILOT_NOTE.md`、`SUMMARY.md` S7 候选表
