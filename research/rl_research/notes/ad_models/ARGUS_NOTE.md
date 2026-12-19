# Argus：从栅格化相机自博弈到真实相机驾驶（valeo.ai/Sorbonne/CNRS/ISIR；Argus-Raster 栅格视图自博弈 RL 5M 小时 + 图像编码器对齐到真实/重建相机视图；AlpaSim PAI 84.2/Argus+ 87.3、nuPlan 95.9/96.1、HUGSIM 53.6；Apache-2.0 推理/hub 代码；simulation-to-camera RL/alignment watchlist）

更新：2026-12-17  
来源：arXiv **2611.37876v1**（2026-11-27；cs.CV 主类+cs.LG+cs.RO；无 comments/journal reference；HTML 全文 **17 编号表/9 图**；PDF 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**；无 venue/journal ref；项目页 `https://valeoai.github.io/Argus`）；作者 Yuan Yin、Elias Ramzi、Tuan-Hung Vu、Marc Lafon、Yihong Xu、Éloi Zablocki、Alexandre Boulch、Andrei Bursuc、Matthieu Cord（valeo.ai, Paris；Sorbonne Université, CNRS, ISIR）；代码 GitHub **`valeoai/Argus`** main commit **`b85aed614e9731565ae64a8fe02f80a39b9bbb5b`**（2026-12-10T10:18:13Z；Apache-2.0 LICENSE Copyright 2026 Valeo；tree **42 entries/33 blobs/159,877B raw**；snapshot 6 根文件 + `code/` **33 文件/159,877B**（16 Python/2,381 行、1 YAML、docs/tests/requirements/hubconf/LICENSE/NOTICE）；无权重/数据/图片；README 声明 GitHub release 权重 `argus_dinov2_vits14.pth` 77MB / `argus_dinov2_vitb14.pth` 93MB + DINOv2 HF/timm 88MB/346MB 未下载/未验证）；未下载权重/数据/PDF，未跑 GPU/模型/CARLA（**未实测**）。  
结论先行：模拟自博弈 RL 可让驾驶随算力扩展，但真实渲染昂贵；**栅格化相机视图**以低成本呈现道路/车道/道路使用者/红绿灯，且通过预训练图像编码器（如 DINOv3）真实相机图像与栅格图相似。**Argus**：① **Argus-Raster** 在栅格视图上做**自博弈 RL**（5M 小时驾驶算力）学驾驶（单一策略驾驶车辆/骑行者/行人；栅格 encoder E + 共享 driving head H 输出动作/value/轨迹），后段与单智能体 PPO 在日志场景交替训练；轨迹头通过**在线自蒸馏**训练（冻结 action head 驾驶 3.9s 后 trajectory head 接管 2.1s、3s handover；256M 步，约 8×H100 4h=32 H100 GPU-h）。② **Argus** 继承 Argus-Raster 全部驾驶技能，只对齐图像编码器：将预训练 DINOv3/DINOv2 编码器加 LoRA + 适配器 A，在由感知标签生成场景的**栅格孪生图**上匹配 E 的场景摘要以及 H 的动作/value；对齐数据仅 **2.2h/25h 重建 NuRec 相机视图**（或日志帧）。推理支持 5 相机 PAI（PhysicalAI-AV）或 4 相机 nuPlan（front/back/left/right，也用于 HUGSIM），输入 `(B,N,3,672,1148)` + ego/conditioning，输出 `(B,10,3)` box-center 位姿 x,y,yaw（间隔 0.3s，ego frame）；Argus+ 使用更大 DINOv2 ViT-B/14 backbone。评测：**AlpaSim** PAI（441 val scenes）与 nuPlan track、**HUGSIM** 436 scenes（nuScenes/PandaSet/KITTI-360/Waymo，HD-Score/realized）、**NavSafe-∞** 280 scenarios（DS/SR）、**Odyssey** 100 scenes（non-reactive/reactive route driving score）；表 7/12 消融对齐数据/backbone 成本。结果（论文 HTML/README，未实测）：**Table 2 AlpaSim** Argus 31.7M PAI **84.2**（progress 90.6，km/inf 1.90）/ nuPlan **95.9**（94.9，1.72）；Argus+ 98.5M PAI **87.3**（91.9，2.84）/ nuPlan **96.1**（95.0，2.00）；最佳相机规划器 TransFuser-K1 78.4/90.3、DrivoR 50.4/91.0、GTRS-Dense 52.9/88.5、DiffusionDrive 40.3/87.8、LTF diamond 38.8/88.4、LTFv6 26.5、LTFv6+OPTED 41.8、Alpamayo1 56.0、Alpamayo1.5 55.3、Qwen-Drive1.0 25.4；论文称 25h 对齐在 AlpaSim/HUGSIM 超越所有对比相机策略（+5.8 PAI/+4.9 nuPlan）。**Table 3 HUGSIM** Argus HD-Score **53.6** / Realized **57.4**（nuSc 52.9/Panda 57.0/KITTI 33.4/Waymo 71.2；realized 60.9/60.3/36.6/73.0）；Argus+ 52.2/55.6；基线 TOAD 36.1/41.8、LTFv6 34.9/41.3、GTRS-Dense 34.4/41.1、DrivoR 33.5/40.1、UniAD 29.8/39.4、VaVAM-B 13.4/29.3。**Table 4 self-play → Argus-Raster**（PAI/nuPlan/HUGSIM realized）：最佳相机规划器 78.4/91.0/51.3；self-play w/ action 61.1/83.9/75.7；+logged traffic 89.3/96.2/71.2；+traj head **88.8/95.8/71.8**。**Table 12 对齐成本**：DINOv3 ViT-S/16 21.6M/86 A100-h；ViT-B/16 85.7M/~200；DINOv2 ViT-S/14 22.1M/125；ViT-B/14 86.6M/328；Depth Anything V2-S 22.1M/125；EUPE-T/16 5.5M/51；PE-T/16 5.7M/51；ViT-T/16 5.5M/51；SigLIP2 B/16 93.5M/233；SAM B/16 89.7M/652；README 发布权重分数 Argus+ PAI 87.8/nuPlan 96.0/NavSafe DS79.3 SR73.6/Odyssey NR49.4 R53.6（论文 87.3/96.1/78.9/72.9/49.0/53.4）。审计/边界/局限：代码 **Apache-2.0**（LICENSE 11,336B/NOTICE 562B，Copyright 2026 Valeo；repo 仅推理/torch.hub/benchmark drivers，无自博弈训练管线/权重）；**模型权重 Apache-2.0 GitHub release**（77MB/93MB，另 DINOv2 HF/timm 88MB/346MB 运行时下载+SHA-256），但训练使用 NVIDIA PhysicalAI-Autonomous-Vehicles/NuRec 与 nuPlan（Motional）数据，条款可能限制使用；CUDA 库限制生命关键系统；明确 **not for vehicle use**；`test_argus_contract.py` 通过；CPU-only：16 Python/2,381 行 AST、1 YAML safe_load、hub/torch.hub/下载 SHA-256/geometry/drivers/README/LICENSE/NOTICE 静态检查通过；pytest `tests/test_hosts.py` / `tests/test_release.py` 因 import torch 缺失败（未跑）；无 GPU/权重/数据/CARLA。局限：栅格孪生图需少量 3D boxes/maps/traffic-light 状态且可能噪声；相机视图为 NuRec 重建，日志帧对齐也可驾驶，但**部署相机数据评估仍开放**；Argus+ 提升 PAI 但 HUGSIM 略降（53.6→52.2）；模拟行人/骑行者感知简化；无 LiDAR/radar/fusion；无 CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD。**S7/S5：simulation-to-camera RL/alignment watchlist**（可借鉴栅格自博弈低成本扩展+仅对齐图像编码器减少相机数据；不是 S7 6V 部署候选或 S5 教师；不改 AlignDrive→SparseDriveV2→HiP-AD 顺序、SafeDriveVLA 单前视 fallback 或 S5 LEAD/CaRL 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Argus: From Rasterized-Camera Self-Play to Real-Camera Driving** |
| arXiv/状态 | **2611.37876v1**（2026-11-27；cs.CV/cs.LG/cs.RO；无 comments/journal ref；HTML 17 编号表/9 图；PDF 未下载；paper arXiv nonexclusive-distrib 1.0） |
| 作者/单位 | Yuan Yin、Elias Ramzi、Tuan-Hung Vu、Marc Lafon、Yihong Xu、Éloi Zablocki、Alexandre Boulch、Andrei Bursuc、Matthieu Cord（valeo.ai；Sorbonne Université/CNRS/ISIR） |
| 代码/许可 | GitHub `valeoai/Argus` main commit `b85aed614e9731565ae64a8fe02f80a39b9bbb5b`（2026-12-10；Apache-2.0 Copyright 2026 Valeo；tree 42 entries/33 blobs/159,877B raw；snapshot code/ 33 文件/159,877B（16 Python/2,381 行）+6 根文件；无权重/数据；GitHub release weights 77MB/93MB + DINOv2 HF/timm 未下载；数据 NVIDIA PhysicalAI/NuRec/nuPlan 条款；not for vehicle use） |
| 方法/评测 | Argus-Raster 栅格自博弈 RL 5M 小时+PPP logged scenes；在线自蒸馏轨迹头；Argus 仅对齐图像编码器到栅格孪生图（2.2/25h NuRec）；5 PAI/4 nuPlan 相机→10×3@0.3s；AlpaSim/HUGSIM/NavSafe-∞/Odyssey |

---

## 2. 方法/结果（论文 HTML/README，未实测）

- **方法**：见上（两阶段：栅格自博弈 RL → 图像编码器对齐；backbone/数据/输出/评测设置）。
- **关键结果**：

| 结果（未实测） | 数值/内容 | 说明 |
|---|---|---|
| Table 2 AlpaSim | Argus PAI **84.2**/nuPlan **95.9**；Argus+ **87.3**/96.1；TransFuser-K1 78.4/90.3、DrivoR 50.4/91.0、GTRS-Dense 52.9/88.5、Qwen-Drive1.0 25.4 | +5.8 PAI/+4.9 nuPlan vs best camera planner |
| Table 3 HUGSIM | Argus HD **53.6**/realized **57.4**（nuSc52.9/Panda57.0/KITTI33.4/Waymo71.2）；Argus+ 52.2/55.6；TOAD 36.1/41.8、LTFv6 34.9/41.3 | Argus 最高 HUGSIM HD-Score |
| Table 4/12 | best planner 78.4/91.0/51.3；self-play 61.1/83.9/75.7；+logged 89.3/96.2/71.2；Argus-Raster 88.8/95.8/71.8；对齐成本 DINOv3 ViT-S/16 86 A100-h、DINOv2 ViT-B/14 328 | 自博弈+轨迹头；对齐成本按 backbone |
| 局限/许可 | 栅格孪生需3D box/map/灯态可噪声；NuRec重建、部署相机评估开放；Argus+ HUGSIM 略降；简化 actor；repo仅推理无训练/权重未下载；权重数据条款限制/not for vehicle use；无 LiDAR/radar/CARLA/B2D/S7/S5 | 未实测 |

---

## 3. 代码级审计/许可/边界

1. **可用性/许可**：GitHub `valeoai/Argus` main commit `b85aed614e9731565ae64a8fe02f80a39b9bbb5b`（2026-12-10T10:18:13Z；前 commit `8d43cdc5...` 2026-12-05；**Apache-2.0** LICENSE 11,336B Copyright 2026 Valeo + NOTICE 562B；repo API size 45,868KB；tree 42 entries/33 blobs/159,877B raw）；snapshot 6 根文件+code/ 33 文件/159,877B（16 Python/2,381 行；`argus/{model,models,hub,geometry,inputs}.py`、`hubconf.py`、`alpasim/argus_alpasim/`、`hugsim/`、`navsafe/`、`odyssey/`+`argus.yaml`、tests、tools、README/requirements/LICENSE/NOTICE）；无权重/数据/图片；`test_argus_contract.py` 通过；paper arXiv nonexclusive-distrib 1.0；权重 release 77MB/93MB + DINOv2 HF/timm 未下载；数据 NVIDIA PhysicalAI-AV/NuRec/nuPlan 第三方条款独立；not for vehicle use；无本地 GPU/数据/CARLA。
2. **代码级检查**：16 Python/2,381 行 AST 通过；1 YAML（odyssey/argus.yaml）safe_load 通过（model argus、camera_times_s CAM_F0/B0/L0/R0、history [-1.5,-1,-0.5,0]、output plan_dt 0.3 shape [10,3]）；静态检查 hubconf torch.hub entrypoints `argus_dinov2_vits14`/`argus_dinov2_vitb14`、argus/hub.py 下载/SHA-256、geometry command_route/rear_axle_plan、AlpaSim/HUGSIM/NavSafe/Odyssey drivers、README/LICENSE/NOTICE；pytest tests/test_hosts.py & test_release.py 于 import torch 失败（host torch 缺；未运行）；无权重/GPU/数据/CARLA。
3. **边界**：模拟→真实相机驾驶策略（5 PAI/4 nuPlan 相机；非 LiDAR/radar/6V fixed-rig CARLA0.9.16/B2D/S5/LEAD）；repo 仅推理/评测驱动，无自博弈训练代码/checkpoints；外部 benchmarks/datasets 条款独立。

---

## 4. 对 S7/S5 的判断

**S7/S5：simulation-to-camera RL/alignment watchlist，不是部署候选/教师。**
- 可借鉴：① 用廉价栅格视图自博弈 RL 学习驾驶技能（Argus-Raster），再利用少量重建相机视图（2.2–25h）仅对齐图像编码器（DINOv3/DINOv2+LoRA+adapter）把技能迁移到真实相机；② 轨迹头在线自蒸馏（action head 3.9s→trajectory head 2.1s）与单智能体 PPO 日志场景补强；③ 多基准闭环评测（AlpaSim PAI/nuPlan、HUGSIM、NavSafe-∞、Odyssey）与对齐成本/backbone 消融，可作为 S7/S5 模拟训练/低相机数据对齐与评估协议参考；④ Argus+ 87.3 PAI 显示更大 backbone 增益但 HUGSIM 略降，说明跨基准差异。
- 不可直接用于 S7/S5：4/5 相机 rig 非 S7 6V+LiDAR/5radar；无 CARLA0.9.16/B2D0.0.4/S5 work-zone/LEAD；repo 仅推理/hub/drivers，无自博弈训练管线/权重文件（权重 release 未下载且有 NVIDIA PhysicalAI/NuRec/nuPlan 数据条款限制/not for vehicle use）；host torch/timm 缺、2 tests 失败；重建视图部署评估开放；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线。

---

## 5. CPU-only 校验

`experiments/ad_models/test_argus_contract.py` 已运行通过（CPU-only 读 snapshot/论文 HTML/GitHub 代码元数据与静态检查，无 GPU/权重/数据/CARLA）：

```text
OK: Argus paper/HTML/GitHub code contract check (CPU only).
  arXiv 2611.37876v1 (2026-11-27, cs.CV/cs.LG/cs.RO, no comments/journal ref; HTML 17 numbered tables/9 figures; PDF not downloaded; paper arXiv nonexclusive-distrib 1.0; valeo.ai/Sorbonne/CNRS/ISIR; 9 authors)
  repo valeoai/Argus main commit b85aed614e9731565ae64a8fe02f80a39b9bbb5b (2026-12-10T10:18:13Z; Apache-2.0 LICENSE Copyright 2026 Valeo; tree 42 entries/33 blobs/159,877B raw; snapshot code/ 33 files/159,877B (16 Python/2,381 lines) + 6 root files; no weights/data/images; weights GitHub release 77MB/93MB + DINOv2 HF/timm not downloaded)
  method: Argus-Raster self-play RL on rasterized camera views (5M hours compute) + single-agent PPO logged scenes; raster encoder E + shared head H actions/value/trajectory; online self-distillation trajectory head; Argus replaces image encoder with DINOv3/DINOv2+LoRA+adapter aligned to E summary/H actions+value on raster twins from 2.2/25h reconstructed NuRec camera views; inference 5 PAI or 4 nuPlan cameras -> (B,10,3) plan 0.3s ego frame
  results (paper HTML/README, 未实测): Table2 AlpaSim Argus PAI84.2/nuPlan95.9, Argus+87.3/96.1 vs best camera planner TransFuser-K1 78.4/90.3, DrivoR 50.4/91.0; Table3 HUGSIM HD/realized Argus53.6/57.4, Argus+52.2/55.6 vs TOAD36.1/41.8, LTFv6 34.9/41.3; Table4 self-play to Argus-Raster best planner78.4/91.0/51.3, self-play w/action61.1/83.9/75.7, +logged traffic89.3/96.2/71.2, +traj head88.8/95.8/71.8; Table12 A100-h DINOv3 ViT-S/16 86h, DINOv2 ViT-B/14 328h; README released Argus+ PAI87.8/nuPlan96.0/NavSafe79.3/73.6/Odyssey49.4/53.6
  CPU checks: 16 Python/2,381 lines AST-pass; 1 YAML safe_load pass; static hub/torch.hub/download SHA-256/geometry/drivers/README/LICENSE/NOTICE checks pass; pytest tests/test_hosts.py & test_release.py failed collection on import torch (torch missing; not run); no GPU/weights/data/CARLA
  caveats: raster twins noisy 3D boxes/maps/traffic lights; reconstructed NuRec views/deployed cameras open; Argus+ improves PAI not HUGSIM; simplified actors; repo inference/torch.hub/drivers only no training code/weights; weights trained on NVIDIA PhysicalAI/NuRec/nuPlan data with possible restrictions, not for vehicle use; no LiDAR/radar/fusion; no CARLA0.9.16/B2D0.0.4/S7 fixed-rig6V/S5/LEAD; simulation-to-camera RL/alignment watchlist; not S7/S5; 未实测
```

事实文件：`repos/ad_models/argus/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,commits.txt,cpu_check_output.txt}` + `code/`（33 文件/159,877B）。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2611.37876v1、cs.CV/cs.LG/cs.RO、2026-11-27、HTML 17 表/9 图、PDF 未下载、paper arXiv nonexclusive-distrib 1.0、valeo.ai/Sorbonne/CNRS/ISIR；
- GitHub valeoai/Argus commit b85aed6...、Apache-2.0 Copyright 2026 Valeo、tree 42/33/159,877B、snapshot 33 文件/159,877B（16 Python/2,381 行）、无权重文件、release 权重 77/93MB 未下载；
- 方法/Table 2/3/4/12 关键结果/局限；AST/YAML/静态检查通过；未实测。

### 没证明

- GPU 推理/闭环复现、AlpaSim/HUGSIM/NavSafe/Odyssey 表 1–17 复现、权重/DINOv2/数据、部署相机评估、2 个 torch pytest 文件、S7/S5 迁移。**未实测**。
