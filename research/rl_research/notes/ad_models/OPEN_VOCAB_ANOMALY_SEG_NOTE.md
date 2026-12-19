# Robust Open Vocabulary Anomaly Segmentation Across Domain and Semantic Shifts（arXiv 2612.15289v1；Technical University of Munich/Munich Center for Machine Learning/BMW Group/Google；Klara Reichard/Nikolas Brasch/Nassir Navab/Federico Tombari；CAT-Seg + CLIP ViT-B/16 open-vocabulary anomaly segmentation：class-balanced energy free-energy loss + decoupled gradient routing（CLIP detached）+ COCO-Stuff 171-class inlier/natural void OOD + test-time vocabulary switching/free-energy anomaly score；ADE-OOD AUPR 67.42/FPR95 28.71（无 ADE inlier）；RoadAnomaly19 93.58/2.01（无 Cityscapes inlier）；Mapillary-POC Seen/Unseen AUPRC 89.8/81.7、FPR95 0.8/2.4；ACDC-POC AP 71.20/FPR95 3.00；HTML 21 编号表（4 主+17 附）/4 编号图（3 主+1 附），paper CC BY-SA 4.0；无公开 repo/code/data/weights；snapshot root 4 metadata files only；S7/S5 camera OOD anomaly segmentation under domain/semantic shift watchlist；未实测）

更新：2026-12-19  
来源：arXiv **2612.15289v1**（提交 2026-12-09T16:51:45Z；cs.CV；无 comments/journal ref/DOI；HTML **4 主编号表 + 17 补充表 =21 编号表**（Tables 1–4；Tables S1–S17）；**3 主图 +1 补充图 =4 编号图**（Figures 1–3；Figure S1）；PDF 未下载、页数未本地核验；paper **CC BY-SA 4.0**（HTML 页脚 License: CC BY-SA 4.0））；4 作者 Klara Reichard、Nikolas Brasch、Nassir Navab、Federico Tombari（Technical University of Munich / Munich Center for Machine Learning；Klara Reichard 兼 BMW Group；Federico Tombari 兼 Google）；**无公开 repo/project page/code/data/weights**（HTML 无 GitHub/项目/数据链接；GitHub 精确标题搜索 total_count 0 on 2026-12-19）；**snapshot root 4 metadata files only**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`；无 `code/`、`commits.txt`、`cpu_check_output.txt`）。

结论先行：论文面向 **zero-shot domain adaptation 的 open-vocabulary anomaly segmentation**：现有 OOD 分割模型换域需重训，且难以处理 class-specific subpopulation shifts（如铺装公路→土路）；方法保留 CLIP 的广泛语义空间而不是学习显式 unknown embedding：① 基础架构 **CAT-Seg**（CLIP ViT-B/16、384×384、仅 q/k/v attention 可训练，dense pixel-wise image-text cost volume；避免 mask-proposal objectness 漏掉无定形异常）；② **class-balanced energy optimization**：对每像素在当前词表上的 dense logits 定义 free energy `E(z_i) = -log Σ_c exp(z_i,c)` 作为异常分数（低能量=匹配某类，高能量=OOD）；energy loss 分别对 inlier/outlier 像素取均值并做 hinge：`L_energy = mean_{D_in} max(0,E-τ_id) + λ_ood mean_{D_ood} max(0,τ_ood-E)`，避免稀有异常被全局平均淹没；③ **Decoupled gradient routing**：将 `L_energy` 对 CLIP vision/text encoder 的梯度 stop（CLIP detached），仅更新分割 head，防 class-balanced 梯度破坏 CLIP 全局对齐；总损失 `L_total = L_ce + λ_energy L_energy`。训练数据：COCO-Stuff **171 类作 inlier** + 自然未标注 **void 作 OOD**（用 LVIS 过滤掉含 ADE-OOD 测试类的图像防泄漏；不用人工粘贴/生成数据），AdamW base lr 2e-4、CLIP lr ×0.01、batch4、80,000 iterations cosine，λ_ood=0.27、τ_id=0、τ_ood=1。推理时用户可动态切换 `T_test` 词表，直接以 free energy 作为异常分数。评测：ADE-OOD（111 images/150 classes）、RoadAnomaly19、SMIYC Anomaly/Obstacle、ACDC-POC（恶劣天气）、新建 **Mapillary-POC**（40 张 Mapillary 困难图 + Stable Diffusion inpainting/POC 注入；Seen=COCO 已知物体；Unseen=从训练过滤掉的 ADE-OOD 物体，分离 covariate shift 与 semantic novelty）、KITTI-POC validation。结果（HTML v1，**未实测**）：**Table 1 ADE-OOD** Ours（无 ADE inlier）**AUPR 67.42/FPR95 28.71** vs Clipomaly 60.03/41.22、Diffusion 63.03/36.50、RbA 66.82/82.42、cDNP 62.35/39.20、GMMSeg 47.6/43.5、Maskomaly 28.23/82.68、M2A 18.23/86.53。**Table 2**（无 Cityscapes inlier）：**RoadAnomaly19 AUPR 93.58/FPR95 2.01**（最高 AUPR；UEM 90.9/8.0、GoD 90.17/7.54、UNO 88.5/7.4）；SMIYC Anomaly 86.27/24.13（低于 Cityscapes-trained 91.9–96.1 AUPR/2.27–8.78 FPR95）；SMIYC Obstacle 74.8/0.08（FPR95 最低但 AUPR 低于 Cityscapes-trained）；**Mapillary-POC Seen AUPRC 89.8/FPR95 0.8/AUROC 99.8**（GoD 85.9/1.0/99.7、UNO 82.8/14.8/98.7、UEM 83.4/1.4/99.7、Clipomaly 36.3/19.2/87.4）；**Mapillary-POC Unseen AUPRC 81.7/FPR95 2.4/AUROC 99.5**（比次优 UNO 74.2/16.2/97.5 高 +7.5%p AUPRC；GoD 73.6/5.4/99.0、UEM 71.7/2.0/99.5、Clipomaly 28.6/21.0/85.3）。**Table 3 ACDC-POC**：Ours CLIP **AP 71.20/FPR95 3.00** vs Mask2Anomaly 73.77/3.60、PEBAL 20.67/14.35、Clipomaly 7.40/37.30、DeepLabv3+ baseline 3.92/55.50（AP 略低于 Mask2Anomaly、FPR95 最低）。**Table 4 KITTI-POC val 消融**（AP/FPR95/AUROC）：CAT-Seg baseline 14.8/20.8/95.21；+LSE loss 25.8/12.2/97.00；+Norm. Weighting 55.8/3.7/99.10；+CLIP Detached 62.8/12.4/98.20；+λ_ood=.27 Ours **70.8/4.3/99.10**；训练集 ADE20K void 19.9/28.0/94.90、Cityscapes void 10.1/17.9/94.80、Dynamic COCO Omit 3.7/25.4/89.10；Energy Adapter 37.8/82.9/84.80。**Table S10** 开放词表语义分割 mIoU ADE20K/PC-59/VOC-20：CAT-Seg 31.8/57.5/94.6 vs Ours **31.7/57.6/94.6**（保持）。**Table S11** T4 FP32 batch1 60 张 RoadAnomaly19：Ours 771.8±5.1ms/median 771.8/P95 772.4/total 46.31s/1.30 images/s/峰值 4.64GiB（UNO 1356.0±11.1ms）。局限：无 dedicated Limitations 节；Conclusion/Future Work 仅提未来探索其他 open-vocabulary 架构/基础模型的 out-of-vocabulary segmentation；SMIYC Anomaly/Obstacle AUPR 仍弱于 Cityscapes-trained；依赖 CLIP/CAT-Seg 与合成 POC（Stable Diffusion inpainting）评测；无公开 code/weights/data；无 CARLA/fixed-rig/S5；**S7/S5 camera OOD anomaly segmentation under domain/semantic shift watchlist；非策略/教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线；未实测**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Robust Open Vocabulary Anomaly Segmentation Across Domain and Semantic Shifts** |
| arXiv/状态 | **2612.15289v1**（2026-12-09T16:51:45Z；cs.CV；无 comments/journal ref/DOI；HTML 21 编号表/4 编号图；paper CC BY-SA 4.0） |
| 作者/单位 | Klara Reichard、Nikolas Brasch、Nassir Navab、Federico Tombari；TUM/Munich Center for Machine Learning；BMW Group（Klara Reichard）；Google（Federico Tombari） |
| 项目/代码/许可 | 无公开 repo/project page/code/data/weights（GitHub 搜索 0）；paper **CC BY-SA 4.0**；snapshot root 4 metadata files only |
| 方法/结果 | CAT-Seg + CLIP ViT-B/16；class-balanced free-energy loss + CLIP detached gradient routing；COCO-Stuff 171 inlier + natural void OOD；ADE-OOD 67.42/28.71；RoadAnomaly19 93.58/2.01；Mapillary-POC Seen/Unseen 89.8/0.8/99.8 & 81.7/2.4/99.5；**未实测** |

---

## 2. 方法/结果（论文 HTML v1，未实测）

- **Method**：CAT-Seg dense cost volume + open-vocab CLIP；free energy `E(z_i)=-log Σ exp(z_i,c)` 作为 anomaly score；class-balanced energy hinge loss（分别 mean inlier/outlier，λ_ood=.27，τ_id=0/τ_ood=1）；energy loss CLIP detached 仅训练 head；COCO-Stuff 171 + void，LVIS leakage filter；test-time `T_test` 切换。
- **Results**：Table 1 ADE-OOD 67.42/28.71；Table 2 RoadAnomaly19 93.58/2.01、SMIYC Anomaly 86.27/24.13、Obstacle 74.8/0.08、Mapillary-POC Seen 89.8/0.8/99.8、Unseen 81.7/2.4/99.5；Table 3 ACDC-POC 71.20/3.00；Table 4 ablation 14.8→70.8 AP；Table S10 semantic mIoU 31.7/57.6/94.6；Table S11 771.8ms/4.64GiB T4。
- **局限**：无 dedicated Limitations；SMIYC AUPR 弱于 Cityscapes-trained；合成 POC 依赖；无公开 code/权重/数据；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：**无公开 repo/code/data/weights**（GitHub 搜索 0）；paper-only snapshot root **4 metadata files only**（无 `code/`、`commits.txt`、`cpu_check_output.txt`）。
2. **CPU-only 审计（2026-12-19）**：HTML 元数据/21 编号表/4 编号图解析；无可执行代码；无 GPU/CUDA/CARLA/数据/权重；无 caches；`test_open_vocab_anomaly_seg_contract.py` 通过。
3. **许可**：paper **CC BY-SA 4.0**；无 repo/LICENSE；外部 CAT-Seg/CLIP/COCO-Stuff/Mapillary/KITTI/RoadAnomaly/SMIYC/ACDC-POC terms 独立。
4. **边界**：2D camera OOD anomaly segmentation，非 AD policy/CARLA 闭环；无 fixed-rig6V/S5/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：camera OOD anomaly segmentation under domain/semantic shifts watchlist；不是策略/教师。**
- 可借鉴：open-vocab free-energy anomaly score；class-balanced inlier/outlier energy loss；CLIP detached 梯度路由；test-time vocabulary switching；Mapillary-POC Seen/Unseen 分离 covariate/semantic shift；ADE-OOD/RoadAnomaly/ACDC-POC 多基准。
- 不可直接用于 S7/S5：仅 2D image/camera 异常分割，无 CARLA/时序/雷达/LiDAR/规划控制；SMIYC AUPR 不及 Cityscapes-trained；依赖 CAT-Seg/CLIP 与外部数据；无公开代码/权重；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_open_vocab_anomaly_seg_contract.py` 已运行通过（CPU-only；无 GPU/权重/数据/CARLA）：
- snapshot **root 4 metadata files only**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`；无 `code/`、`commits.txt`、`cpu_check_output.txt`）。
- 关键事实、Tables 1–4/S10/S11 数字、无公开 repo/code、paper CC BY-SA 4.0、未实测、路线断言通过。
