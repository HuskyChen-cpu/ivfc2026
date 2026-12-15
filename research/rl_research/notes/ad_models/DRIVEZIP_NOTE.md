# DriveZip：几何/语义引导的驾驶 VLA 视觉 token 压缩（10% retention：NAVSIM Qwen-Drive PDMS 87.55=95.2% dense，NeuroNCAP 2.22/2.07 超过 dense，端到端 1.32–1.64×）；无代码/权重、非 CARLA/6V/S5，VLA 效率 watchlist

更新：2026-12-15  
来源：arXiv **2612.06007v1**（2026-12-03，14 页含补充；cs.CV 主类，交叉 cs.AI；paper **arXiv nonexclusive-distrib 1.0**；无 venue/录用声明）、论文 PDF/abs 审计。**paper-only，无公开 repo/代码/权重/项目链接**（PDF 仅引上游 NAVSIM scorer URL）；未下载权重/数据；无本地 GPU/CARLA 运行，结果均为论文报告（**未实测**）。  
结论先行：DriveZip 是**驾驶 VLA 的 ViT 内部视觉 token 压缩框架**（efficiency 方法，非独立规划器）：针对高分辨率、多视角、多帧视觉输入主导 VLA 推理成本，且压缩需保留交通参与者与可行驶空间，提出两阶段训练：Stage 1 在冻结 ViT 特征上训练三个 **evidence heads**（actor support、road support、relative depth；使用 actor 标注、drivable-area/road maps、冻结 VGGT depth teacher），Stage 2 冻结 heads 训练 **content encoder（128-d）+ shared scorer（zero-init，λ=0.1）**，以 trajectory planning objective 学习；推理时无需辅助标注/depth teacher：**representative selection** 结合 actor/road support 与 visual diversity/coverage 选驾驶相关 token；**grouping** 结合 image-plane proximity + predicted relative depth；**aggregation** 权重由 shared scorer 学习；在 ViT 中间层压缩 token 以同时减少后续 ViT blocks 与 host connector/LLM 计算。Hosts（单张 RTX PRO 6000 训练/推理）：ImpromptuVLA-7B 单前视 1596×1596、3,249 dense tokens、ViT block8 压缩、frozen Merger（10% retention 324/3,249=9.97%；25% 812/3,249）；OmniDrive-L 6 视角 640×640、2,400 tokens、EVA block8、tuned projector（10% 240/2,400）；Qwen-Drive-1.0-4B-SFT NAVSIM 3 前视×4 帧=4,260 dense tokens、ViT block16、tuned Merger（每图 current 88/880 + historical 18/180 → 共 426 tokens=10%）；NeuroNCAP 单独 3-view ImpromptuVLA compressor（5,472 tokens、block8）。结果（10% post-compression token retention，论文，未复现）：nuScenes ImpromptuVLA/OmniDrive-L 在评估的压缩方法中平均 collision/road-boundary intersection 最低或并列最低（ImpromptuVLA avg L2 约在 Dense 的 1% 内；OmniDrive-L 25%/10% 均全指标超 Dense，10% token 下平均碰撞率降约 40%）；**NAVSIM v1.1** Qwen-Drive-1.0-4B-SFT **PDMS 87.55**（NC 97.15/DAC 93.19/EP 88.60/TTC 91.39/Comfort 99.99/DDC 97.98），超最强压缩 baseline **+3.28 PDMS**，保留未压缩 Dense 92.01 PDMS 的 **95.2%**（block8→block16 使 PDMS 82.34→87.55，但累计 ViT token 从 Dense 40%→70%）；**NeuroNCAP reactive closed-loop**（3-view ImpromptuVLA，100 matched rollouts/method ×20 scenarios）：**mean/macro NCAP 2.22/2.07** vs Dense **2.14/2.02**、VisionZip 2.16/1.97、GridS 2.11/1.99、VisionSelector 1.96/1.80、Information Horizon 0.72/0.50，是唯一 mean/macro 超 Dense 的压缩方法；C@0/1/2/3s 64/61/60/61 vs Dense 66/64/65/65；定性 obstructed construction area 与 crossing vehicle 场景 NCAP 5.00 vs Dense 1.96/1.15；**端到端速度**（10% retention，4 配置）：ImpromptuVLA HF+FA2 0.98s/**1.32×**、OmniDrive-L HF+FA2 0.63s/**1.64×**、ImpromptuVLA SGLang 6.11s/**1.40×**（fastest compression baseline 1.18×，request latency −28%）、Qwen-Drive FA2 0.31s/**1.33×**；消融：actor/road/depth evidence 与 learned aggregation 在各 host/retention 有贡献；与已发表 FastDriveVLA 25% 结果（不同协议归一化到各自 Dense）相比相对 planning/speedup 更优（Fig3）。**审计/边界**：**无代码/权重**；host-specific compressor/压缩层；仅 3 个 VLA hosts + 单独 NeuroNCAP 配置；评测为 nuScenes 开环、NAVSIM v1.1 非反应式（Qwen-Drive 3 相机×4 帧，非 S7 6V 1600×900）、NeuroNCAP reactive（3-view ImpromptuVLA），**无 CARLA 0.9.x/Bench2Drive 闭环**；SGLang 绝对延迟 6.11s 仍高；无 3090/onboard/实车测量；定性 construction obstruction 场景非 S5 work-zone 契约；无 S5 语义/教师；**VLA 视觉 token 效率研究 watchlist**（对 SafeDriveVLA/Orion-Lite 单前视 fallback 效率与 VLA 延迟优化有参考，但无代码权重、host-specific 压缩、3 相机/非 6V/非 CARLA/未达 6V+S5，非 S7/S5 部署候选，不改 S7 6V 顺序或 SafeDriveVLA fallback）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **DriveZip: Geometry- and Semantics-Guided Visual Token Compression for Driving Vision-Language-Action Models** |
| arXiv/状态 | **2612.06007v1**（2026-12-03；14 页含补充；cs.CV 主类，cs.AI）；paper **arXiv nonexclusive-distrib 1.0**；无 venue/录用声明 |
| 作者/单位 | Lin Sha（UCAS 人工智能学院）、Qinghai Miao*（UCAS）、Min Huang（UCAS）、Wei Ji（南京大学智能科学与技术学院）、Chaoyang Zhao（中科院自动化所）、Haiyun Guo*（中科院自动化所）、Jinqiao Wang（中科院自动化所）；* 通讯 |
| 代码/权重 | **paper-only，无公开 repo/代码/权重/项目链接**（arXiv abs/PDF 未发现；仅引上游 NAVSIM scorer URL）；无 commit/tree/LICENSE/checkpoint；无本地运行/下载 |
| 许可 | 论文 arXiv nonexclusive-distrib 1.0；无代码/权重许可可审计；ImpromptuVLA-7B/OmniDrive-L/Qwen-Drive-1.0-4B-SFT、nuScenes/NAVSIM/NeuroNCAP、VGGT teacher 等上游条款独立 |

---

## 2. 方法/实验/结果

- **两阶段训练**（单 RTX PRO 6000）：Stage1 冻结 ViT 特征上训练 actor support/road support/relative depth 三个 evidence heads（actor 标注、drivable-area/road map、冻结 VGGT depth teacher），2 epochs；Stage2 冻结 heads，训练 content encoder（128-d embedding）+ shared scorer（输出 zero-init，λ=0.1），trajectory planning objective，1 epoch per retention ratio；AdamW wd0.01/lr1e-4；推理不需要辅助标注/depth teacher。
- **压缩/宿主**：representative selection = actor/road support + visual diversity/coverage；grouping = image-plane proximity + predicted relative depth；aggregation 权重由 shared scorer 学习；ImpromptuVLA-7B（单前 1596×1596，3,249 tokens，block8，frozen Merger，324/3,249=9.97% @10%、812/3,249 @25%）；OmniDrive-L（6×640×640，2,400 tokens，EVA block8，tuned projector，240/2,400=10%）；Qwen-Drive-1.0-4B-SFT NAVSIM（3 前视×4 帧，4,260 tokens，ViT block16，tuned Merger，426 tokens=10% = 每图 current 88/880 + historical 18/180）；NeuroNCAP 单独 3-view ImpromptuVLA compressor（5,472 tokens，block8，frozen Merger）；训练数据 ImpromptuVLA 21,392 records/626 nuScenes scenes；OmniDrive-L union 23,792/696；Qwen-Drive NAVSIM 56,806 train windows/12,131 cached navtest windows（103,288 candidates 过滤缺图 45,393/时间戳 1,089；navtest 12,146 过滤 15 timestamp failures）。
- **结果（论文，未复现）**：

| 设置（10% token retention） | DriveZip | 对照 |
|---|---:|---|
| NAVSIM v1.1 Qwen-Drive-1.0-4B-SFT PDMS | **87.55**（NC97.15/DAC93.19/EP88.60/TTC91.39/Comfort99.99/DDC97.98） | +3.28 PDMS over 最强压缩 baseline；Dense 92.01 PDMS 的 **95.2%**；block8→block16 PDMS 82.34→87.55，累计 ViT token 40%→70% Dense |
| NeuroNCAP reactive closed-loop 3-view ImpromptuVLA mean/macro NCAP | **2.22 / 2.07** | Dense 2.14/2.02、VisionZip 2.16/1.97、GridS 2.11/1.99、VisionSelector 1.96/1.80、Information Horizon 0.72/0.50；唯一高于 Dense 的压缩方法；C@0/1/2/3s 64/61/60/61 vs Dense 66/64/65/65 |
| 延迟/加速（ImpromptuVLA HF+FA2 / OmniDrive-L HF+FA2 / ImpromptuVLA SGLang / Qwen-Drive FA2） | 0.98s / 0.63s / 6.11s / 0.31s | **1.32× / 1.64× / 1.40× / 1.33×**；SGLang 1.40× vs fastest compression baseline 1.18×，request latency 降 28% |
| nuScenes ImpromptuVLA / OmniDrive-L | 评估压缩方法中平均 collision/road-boundary intersection 最低或并列最低（25%/10%） | ImpromptuVLA avg L2 在 Dense ~1% 内；OmniDrive-L 25%/10% 全指标/全 horizon 超 Dense，平均碰撞率约降 40% |

- 消融：actor/road/depth evidence 与 learned aggregation 有贡献；去掉 actor/road support 通常增加碰撞/越界；与已发表 FastDriveVLA 25% 结果（归一化到各自 Dense，协议不同）相比相对 planning/speedup 更优（Fig3）；未来工作更多 reactive 场景/独立 seed。

---

## 3. 代码/许可/审计

1. **paper-only**：无代码/权重/项目链接；无 repo/commit/LICENSE/checkpoint；无本地运行/数据下载。
2. **依赖/许可**：论文 arXiv nonexclusive-distrib 1.0；无 DriveZip 代码/权重许可；host VLA checkpoints、nuScenes/NAVSIM/NeuroNCAP 数据、VGGT、FastDriveVLA 等条款独立；未下载。
3. **S7/S5 边界**：仅 3 个 VLA hosts + 单独 NeuroNCAP 配置；nuScenes 开环、NAVSIM v1.1 非反应式（3 相机×4 帧，非 S7 fixed-rig 6V 1600×900+LiDAR/radar）、NeuroNCAP reactive（3-view ImpromptuVLA），无 CARLA 9.x/Bench2Drive 闭环；高绝对 SGLang 延迟 6.11s；无 3090/onboard/实车测量；定性 construction obstruction/crossing 为通用 NeuroNCAP 场景非 S5 work-zone 契约；无 S5 语义/教师；未实测。

---

## 4. 对 S7/S5 的判断

**S7：VLA 视觉 token 效率研究 watchlist，不是部署候选/非独立 planner。**
- 可借鉴：geometry/semantics-guided token 压缩保留 actor/road/depth evidence；将压缩层从 LLM/connector 前移到 ViT 中间层同时节省后续视觉 blocks 与 LLM；对 SafeDriveVLA/Orion-Lite 单前视 fallback 与未来 VLA 延迟优化有参考（NAVSIM 87.55=95.2% dense、NeuroNCAP 2.22/2.07 超 dense、1.32–1.64× 端到端加速）。
- 不可直接用于 S7：无代码/权重、每 host 需单独训练 compressor/选 cut layer、仅 3 相机×4 帧 NAVSIM（非 6V fixed-rig/radar/LiDAR）与 3-view ImpromptuVLA NeuroNCAP、无 CARLA 闭环/3090/onboard 测量、无 S5；**不改 AlignDrive→SparseDriveV2→HiP-AD 顺序或 SafeDriveVLA fallback**。
- **S5**：无 S5 work-zone/LEAD 场景语义/教师证据。

---

## 5. CPU-only 校验

`experiments/ad_models/test_drivezip_contract.py` 已运行通过（读 snapshot/论文事实，CPU only，无 GPU/CARLA/NAVSIM/权重）：

```text
OK: DriveZip paper/license/contract check (CPU only).
  arXiv 2612.06007v1 (2026-12-03, 14 pages incl supp, cs.CV; arXiv nonexclusive-distrib 1.0; no venue; UCAS/Nanjing Univ/CASIA)
  paper-only: no code/weights/project URL found; single RTX PRO 6000 training/inference; VGGT depth teacher; hosts ImpromptuVLA/OmniDrive-L/Qwen-Drive
  ViT visual token compression: actor/road/depth evidence heads Stage1 -> content encoder+scorer Stage2 planning objective; block8/block16; no aux annotations at inference
  10% retention: NAVSIM Qwen-Drive PDMS 87.55/NC97.15/DAC93.19 (+3.28 over strongest baseline, 95.2% of dense 92.01)
  NeuroNCAP 3-view ImpromptuVLA mean/macro 2.22/2.07 vs dense2.14/2.02 (only compressor above dense); C@0-3s 64/61/60/61 vs 66/64/65/65
  speedups 1.32x/1.64x/1.40x/1.33x (ImpromptuVLA HF/OmniDrive HF/ImpromptuVLA SGLang/Qwen-Drive FA2); no CARLA/6V/S5; VLA efficiency watchlist
```

事实文件：`repos/ad_models/drivezip/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.06007v1、14 页含补充、7 作者/UCAS/南京大学/CASIA、无 venue、paper arXiv nonexclusive-distrib 1.0；
- paper-only 无代码/权重/项目链接；
- 两阶段 evidence heads/content encoder+scorer、4 host/配置压缩位置、NAVSIM/NeuroNCAP/nuScenes 结果、4 配置速度与消融；
- 无 CARLA/6V/radar/S5、无代码权重、无本地运行的边界。

### 没证明

- 代码/权重/数据可复现性与许可；3 个 host 与 NeuroNCAP 压缩器训练复现；3090/onboard 延迟；S7 6V fixed-rig/SafeDriveVLA 或 S5 迁移；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.06007>
- <https://arxiv.org/pdf/2612.06007>
- `repos/ad_models/drivezip/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_drivezip_contract.py`
