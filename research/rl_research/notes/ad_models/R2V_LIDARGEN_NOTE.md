# R2V-LiDARGen：路侧基础设施到车辆视角的跨实体生成式 LiDAR（v2；project-page repo 仅静态网站、无代码/权重/LICENSE；LiDAR 数据生成 watchlist）

更新：2026-12-16  
来源：arXiv **2612.14275v2**（v2 2026-12-10；v1 2026-12-09；9 页/3 表/5 图；cs.CV；paper **arXiv nonexclusive-distrib 1.0** + PDF IEEE submission copyright-transfer notice；无 venue/acceptance）；作者 Runyi Huang、Yuheng Shi、Yichen Zhang、Miao Liu、Lei He*（通讯）、Keqiang Li（清华大学：State Key Laboratory of Intelligent Green Vehicle and Mobility；School of Vehicle and Mobility；College of Artificial Intelligence）；项目页 `https://runyih.github.io/r2v_lidargen/`；repo **`runyih/r2v_lidargen`** 经 GitHub API 核验为 **静态项目网页仓库**（commit `87cab8c5d2952d2303985d8ac28e92edbf845ed2`，2026-12-10；**无 LICENSE（license null）**；仅 README/index.html/style.css/assets 论文 PDF/images/videos，**无代码/权重/数据**）；R2V-Dataset 自采数据集未发布/未下载；无 GPU/CARLA 运行（**未实测**）。  
结论先行：R2V-LiDARGen 是**路侧同步多模态观测→目标车辆视角的生成式 LiDAR 合成**框架（非规划器/CARLA 环境），目标是用路侧高处广覆盖传感器生成多辆目标车视角的 vehicle-side LiDAR，降低采集成本并补足几何方法在弱观测结构/传感器采样特性上的不足。方法三块：① **Geometry-aware pseudo-image projector**：跨多帧跟踪聚合前景物体（track-guided foreground densification）+将彩色路侧几何投影到目标车相机视角形成几何感知 R2V pseudo-images；② **Pseudo-to-Camera Latent Adapter (P2C-Adapter)**：多尺度 residual encoder-decoder + view-conditioned modulation，将 R2V pseudo-image latents 对齐到 vehicle-side camera latent 域（image encoders 冻结）；③ **Vehicle-domain prior**：先用成对车辆相机图像+目标 Pandar64 LiDAR 微调预训练 camera-conditioned ImageToLidar/Cosmos-Drive-Dreams 生成器以捕获目标传感器采样特性，再用对齐后的 R2V condition latents 微调；LiDAR range-map tokenizer 也微调；推理只需路侧观测+目标车变换。数据集：**R2V-Dataset** 自采城市交叉口，89 段同步 clips；路侧平台 4 LiDAR + 4 pinhole cameras（合并点云），车辆平台 Pandar64 + 7 surround cameras；60/15/14 train/val/test clips；高空间重叠目标车段 20 连续帧/段 → 82/14/20 segments = **1,640/280/400 帧**；定量在 400-frame held-out test。结果（未实测）：**Table I** R2V-LiDARGen **CD 1.7035 / JSD 0.0546 / MMD 2.4034×10⁻⁵**；RS2AD-LiDAR 1.7482/0.1430/3.1400×10⁻⁴；adapted RangeLDM 2.4456/0.0627/3.0947×10⁻⁵；CD 较 RS2AD-LiDAR 低 **2.56%**、较 RangeLDM 低 **30.34%**，三项均最佳。**Table II view-wise CD**（FW/RL/RR 为条件相机，FN/FL/FR/RN 其余）：R2V 1.7448/1.0199/1.0439/2.0675/2.0671/2.3795/1.0239；RS2AD 2.1273/1.2357/1.6869/2.8287/2.0004/1.9591/1.6629；RangeLDM 3.2422/2.0194/2.0937/2.8824/2.6371/3.0197/1.9540；R2V 在 FW/RL/RR/FN/RN 最佳，FL/FR（2.0671/2.3795）不如 RS2AD（2.0004/1.9591），因条件相机 FOV 外几何指导有限。**Table III 消融**（CD/PSNR/SSIM/JSD/MMD）：ID1 无密集前景 1.7935/11.3755/0.3979/0.0591/3.3936×10⁻⁵（CD +5.28%）；ID2 无 P2C-Adapter 2.5489/11.1416/0.3945/0.0543/2.4553×10⁻⁵（CD **+49.63%**，最大退化；虽 JSD 低 0.55% 但其余指标全面变差）；ID3 无 vehicle-domain prior init 2.4398/11.0381/0.3833/0.0572/2.4952×10⁻⁵（CD **+43.22%**）；ID4 完整 **1.7035/11.4176/0.4004/0.0546/2.4034×10⁻⁵**。下游：在真实 vehicle-side LiDAR 上训练的 PointPillars 直接用于生成 LiDAR（不在生成数据上微调），交通参与者仍可检测（Fig.5 定性；**未给定量 mAP**）。训练 4×NVIDIA A100 80GB，P2C-Adapter lr1e-4/final generator lr1e-5；指标在 6.5–90 m 范围。局限：仅依赖 3 个目标视角条件相机、联合 FOV 不覆盖 360°，不可见区域缺直接几何/视觉指导，动态交通参与者难可靠恢复；未来更广多视角条件与生成先验。边界：无代码/权重/数据/LICENSE（repo 为静态项目页）；R2V-Dataset 未发布；预训练 ImageToLidar/RangeLDM/RS2AD-LiDAR 上游条款独立；离线生成式 LiDAR 合成、非 planner/策略/动作/CARLA0.9.16 闭环/S7 fixed-rig6V 1600×900+5radar/LiDAR/S5 work-zone/LEAD；无 6×2 waypoint。**S7/S5 LiDAR 数据生成/合成 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **R2V-LiDARGen: Cross-Embodiment LiDAR Generation from Roadside Infrastructure to Vehicles** |
| arXiv/状态 | **2612.14275v2**（v2 2026-12-10/v1 2026-12-09；9页/3表/5图；cs.CV；paper **arXiv nonexclusive-distrib 1.0** + PDF IEEE submission copyright-transfer notice；无 venue/acceptance） |
| 作者/单位 | Runyi Huang、Yuheng Shi、Yichen Zhang、Miao Liu、Lei He*、Keqiang Li（清华大学：State Key Laboratory of Intelligent Green Vehicle and Mobility / School of Vehicle and Mobility / College of Artificial Intelligence） |
| 代码/权重 | 项目页 repo `runyih/r2v_lidargen`（GitHub API 核验：**静态项目网页**，commit `87cab8c5d2952d2303985d8ac28e92edbf845ed2`，2026-12-10；**无 LICENSE（null）**；README/index.html/style.css/assets paper.pdf+images/videos；**无代码/权重/数据**）；R2V-Dataset 自采未发布/未下载；snapshot 仅 4 元数据文件 |
| 依赖 | R2V-Dataset（89 clips，路侧 4 LiDAR+4 相机、车端 Pandar64+7 相机）；预训练 ImageToLidar/Cosmos-Drive-Dreams/RangeLDM/RS2AD-LiDAR 上游组件；4×A100 80GB；无本地 GPU/CARLA |

---

## 2. 方法/结果（论文，未实测）

- **方法/数据/训练**：见上（几何感知 pseudo-image + 跟踪前景 densification + P2C-Adapter + 车辆域 prior 微调 + range-map tokenizer；推理只用路侧观测+目标车变换；R2V-Dataset 82/14/20 segments 1640/280/400 frames）。
- **结果表**：

| 结果（论文，未实测） | 数值 | 说明 |
|---|---|---|
| Table I 主结果（400-frame held-out） | R2V **CD1.7035 / JSD0.0546 / MMD2.4034e-5**；RS2AD-LiDAR 1.7482/0.1430/3.1400e-4；adapted RangeLDM 2.4456/0.0627/3.0947e-5 | CD 较 RS2AD-LiDAR −2.56%、较 RangeLDM −30.34%；三项最佳；CD/MMD/JSD 越低越好，范围 6.5–90 m |
| Table II view-wise CD（FW/RL/RR 条件；FN/FL/FR/RN 其余） | R2V 1.7448/1.0199/1.0439/2.0675/2.0671/2.3795/1.0239；RS2AD 2.1273/1.2357/1.6869/2.8287/2.0004/1.9591/1.6629；RangeLDM 3.2422/2.0194/2.0937/2.8824/2.6371/3.0197/1.9540 | R2V 在 FW/RL/RR/FN/RN 最佳；FL/FR 退化（2.0671/2.3795）差于 RS2AD（2.0004/1.9591），条件 FOV 外指导有限 |
| Table III 消融（CD/PSNR/SSIM/JSD/MMD） | ID1 无密集前景 1.7935/11.3755/0.3979/0.0591/3.3936e-5；ID2 无 P2C 2.5489/11.1416/0.3945/0.0543/2.4553e-5；ID3 无 prior init 2.4398/11.0381/0.3833/0.0572/2.4952e-5；ID4 完整 **1.7035/11.4176/0.4004/0.0546/2.4034e-5** | 去密集前景 CD+5.28%；去 P2C-Adapter CD **+49.63%**（最大退化；ID2 JSD低0.55%但不抵消其余退化）；去车辆域 prior 初始化 CD **+43.22%** 且其余指标全退化 |
| 下游检测 | PointPillars 在真实 vehicle-side LiDAR 训练，直接用于生成 LiDAR（不在生成数据上微调），交通参与者仍可检测（Fig.5 定性） | **无定量下游 mAP/NDS**；仅说明保留部分物体级几何结构 |
| 训练/局限 | 4×A100 80GB；P2C lr1e-4/final generator lr1e-5；依赖 3 目标视角条件相机（非360°），FOV 外动态参与者难恢复 | 未来更广多视角条件/生成先验；R2V-Dataset 单交叉口 89 clips/400 帧测试；无闭环/雷达/施工区评估 |

---

## 3. 代码级审计/许可/边界

1. **可用性**：repo `runyih/r2v_lidargen` 经 GitHub API 核验为静态项目页（README/index.html/style.css/assets paper.pdf+media），无代码/权重/数据/LICENSE；commit `87cab8c5d2952d2303985d8ac28e92edbf845ed2`（2026-12-10）；snapshot 仅 4 元数据文件；`test_r2v_lidargen_contract.py` 静态检查通过；无 GPU/CARLA/数据。
2. **许可**：paper arXiv nonexclusive-distrib 1.0 + IEEE submission notice；**repo 无 LICENSE**；R2V-Dataset 自采未发布；预训练 ImageToLidar/RangeLDM/RS2AD-LiDAR 上游条款独立未下载。
3. **边界**：离线生成式路侧→车辆 LiDAR 合成，非规划器/动作策略/CARLA 环境；依赖固定路侧 4 LiDAR+4 相机基础设施与跨平台标定；3 相机条件 FOV 限制；无 S7 fixed-rig6V/S5 work-zone；无本地 CARLA/GPU 验证。

---

## 4. 对 S7/S5 的判断

**S7/S5：LiDAR 数据生成/合成 watchlist，不是部署候选/教师。**
- 可借鉴：① 路侧基础设施多视角复用生成 vehicle-side LiDAR 的跨实体思路；② 跟踪聚合前景 densification + 几何感知 pseudo-image projection；③ P2C-Adapter 将非车辆相机条件 latent 对齐到车辆相机 latent 域；④ vehicle-domain prior 先微调再条件微调；⑤ 跨视角 CD/JSD/MMD + view-wise CD 消融；⑥ 生成 LiDAR 可直接跑现成 3D 检测器（定性）。
- 不可直接用于 S7/S5：无代码/权重/数据/LICENSE；离线生成式 LiDAR 合成非 planner/策略/动作/CARLA0.9.16闭环；依赖固定路侧 4LiDAR+4相机/跨平台标定与 3 条件相机（非360°，FL/FR 退化）；R2V-Dataset 单交叉口未发布；4×A100 训练；无 radar/6×2 waypoint/S5 work-zone/LEAD；**不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 5. CPU-only 校验

`experiments/ad_models/test_r2v_lidargen_contract.py` 已运行通过（读 snapshot/论文/元数据事实，CPU only，无 GPU/CARLA/A100/权重/数据）：

```text
OK: R2V-LiDARGen paper/project-page repo contract check (CPU only).
  arXiv 2612.14275v2 (v2 2026-12-10/v1 2026-12-09, 9 pages/3 tables/5 figures, cs.CV; arXiv nonexclusive-distrib 1.0 + IEEE submission notice; Tsinghua)
  repo runyih/r2v_lidargen static project page only (README/index/assets paper+media), NO LICENSE, commit 87cab8c5d2952d2303985d8ac28e92edbf845ed2; no code/weights/data; R2V-Dataset not downloaded; no GPU/CARLA
  method roadside-to-vehicle generative LiDAR: geometry-aware pseudo-images + tracked foreground densification + P2C-Adapter latent alignment + vehicle-domain ImageToLidar prior fine-tuning; inference only roadside+target transform
  results TableI CD1.7035/JSD0.0546/MMD2.4034e-5 vs RS2AD-LiDAR1.7482/0.1430/3.14e-4 and adapted RangeLDM2.4456/0.0627/3.0947e-5; CD -2.56%/-30.34%; TableIII ablation no fg +5.28% CD, no P2C +49.63%, no prior +43.22%; PointPillars qualitative; 4xA100 80GB
  caveats static project-page repo no code/weights/LICENSE; 3-camera conditioning FOV not 360/FL-FR degrade vs RS2AD; R2V-Dataset self-collected not released; synthetic LiDAR data-generation watchlist; not planner/CARLA/S7 fixed-rig6V/S5; 未实测
```

事实文件：`repos/ad_models/r2v_lidargen/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.14275v2/v1、9页/3表/5图、arXiv nonexclusive-distrib 1.0 + IEEE submission notice、作者/单位/无 venue；
- repo `runyih/r2v_lidargen` 静态项目页/无 LICENSE/无代码权重数据、commit 87cab8c5；
- 方法/数据集/Table I–III/消融/定性下游/4×A100/局限与无 CARLA/S7/S5 边界。

### 没证明

- R2V-LiDARGen 代码/权重复现、R2V-Dataset 生成训练推理、PointPillars 定量下游检测、A100 时间/显存、S7/S5 迁移；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.14275>
- <https://runyih.github.io/r2v_lidargen/>
- <https://github.com/runyih/r2v_lidargen>
- `repos/ad_models/r2v_lidargen/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_r2v_lidargen_contract.py`
