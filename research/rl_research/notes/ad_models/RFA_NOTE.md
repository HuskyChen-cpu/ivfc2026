# RFA（arXiv 2612.15134v2；北京化工大学；Scorer-Constrained Residual Feature Adaptation for LiDAR OOD Detection：冻结 backbone/语义头/OOD scorer，仅用零初始化特征残差（Context Adapter：1×1×1 pointwise + 3 条 dilated sparse conv + zero-init projection）与 Debiased OE（range-aware placement/distance scaling/reflectance resampling）适配 NDP/LIDO；+0.27–0.35M 参数、ΔmIoU=0.00；STU test FPR@95 NDP 3.30→1.85%（−43.9%）/LIDO 34.29→22.87%（−33.3%）；SemanticKITTI-OOD 改善；11 表/8 图，paper CC BY 4.0；无代码/权重/数据 URL，GitHub 搜索 0，snapshot 4 metadata files only；S7/S5 LiDAR OOD 未知危险检测/语义保持适配 watchlist）

更新：2026-12-18  
来源：arXiv **2612.15134v2**（v1 2026-12-09、v2 2026-12-10；cs.LG；comments **18 pages, 8 figure;**；无 journal ref；HTML **11 表/8 图**（Tables 1–7 + C.1–C.4；Figures 1–4 + C.1 + D.1–D.3）；PDF 未下载、页数未本地核验；paper **CC BY 4.0**）；2 作者 Yuxing Liu、Yong Liu（Beijing University of Chemical Technology, Beijing, China；HTML 未打印邮箱）；无自有项目页/代码/权重/数据 URL；2026-12-18 GitHub 精确标题/`Scorer-Constrained Residual Feature Adaptation`/`Residual Feature Adaptation LiDAR OOD`/`RFA LiDAR OOD` 搜索 **total_count 0**；snapshot **4 元数据文件**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`；无 `code/`、`cpu_check_output.txt`、`commits.txt`）；无代码/权重/数据/PDF 下载。

结论先行：point-wise 3D LiDAR OOD 检测识别未知危险，但提升预训练检测器容易**损坏语义分割**或**重复特征提取**。**RFA** 冻结 backbone、语义头与 OOD scorer，仅通过 scorer 输入的**零初始化特征残差**适配：**Context Adapter**（1×1×1 pointwise + 三条 3×3×3 dilated sparse conv（dilations {1,2,4}，32ch）+ zero-init 1×1×1 projection；NDP K=4：96-d backbone→128-d point-head features（Extended Energy scoring 前）；LIDO K=5：128-d skip→96-d decoder features（MAV-similarity/contrastive scoring 前）+ per-scan mean-pooled global branch）+ **Debiased OE**（road-surface deformation + range-aware placement + distance-dependent scaling + reflectance intensity resampling，抑制空间/属性 shortcut）。训练：0.05m voxelization、25 epochs、每 scan ≤1,024 ID +512 synthetic OOD voxels；NDP AdamW lr7.5e-5/wd1e-4；LIDO Adam lr1e-3；loss ID consistency 1.0/λ_ood .05/λ_res .01；Debiased OE 仅训练期使用。评测：STU（val/test；19 sequences/19 SemanticKITTI classes）、SemanticKITTI-OOD（Single/Multi）、官方 NDP/LIDO checkpoints；AUROC/FPR@95/AP/ΔmIoU；RTX4090 全部 1,960 STU val scans 单帧延迟（3 passes after 50 warm-up）。结果（论文 HTML v2，**未实测**）：**Table 1 STU** val/test（AUROC/FPR@95/AP）：NDP val 99.53/1.43/74.24→+RFA 99.46/0.98/76.41；test 99.26/3.30/61.31→99.30/1.85/58.70（FPR@95 相对 −31.5% val/−43.9% test；test AP 降 2.61pp caveat）；LIDO val 95.05/34.86/27.54→+RFA 98.70/4.53/33.81；test 93.67/34.29/14.99→95.84/22.87/16.07（FPR@95 −33.3% test）；REL test 96.26/21.69/10.17；Max Logit 84.53/81.49/0.95；Deep Ensemble 86.74/58.05/5.17。**Table 2 SemanticKITTI-OOD** Single/Multi：NDP 98.72/4.46/19.52→+RFA 98.80/3.46/29.00；98.27/6.27/28.77→98.50/3.18/36.22；LIDO 93.36/31.19/10.60→96.86/13.61/14.25；89.89/39.04/9.42→94.26/21.81/11.13。**Table 3** Shared FT FPR1.18 但 ΔmIoU −0.64（geo-only −0.70）；OOD head FT 1.22/Δ0；spatial independent head1.05/Δ0；spatial score residual1.08/Δ0；Context Adapter 0.98/76.41/Δ0。**Table 4** Range+Intensity 99.46/0.98/76.41；adapter pointwise1.22/single-context1.13/no-zero-init1.06/full0.98。**Table 5** 距离 <20m .86→.70/AP82.60→83.42、20–40m 1.47→1.03/72.84→75.06、≥40m 2.31→1.48/58.91→63.72；**Table 6** FPR@90/95/97/99% recall .48→.41/1.43→.98/2.81→2.19/6.85→10.50（99% tail worse），fixed threshold recall93.80→92.90/FPR1.28→.84；**Table 7** LIDO 21.73M/29.85ms/0.53GB→22.08M/30.31ms/1.17GB；NDP 39.70M/49.95ms/0.69GB→39.97M/68.62ms/0.77GB（+0.27–0.35M params，<100ms 10Hz）。Appendix C：≤20点 AP52.43→57.81/FPR2.56→1.63；NDP per-seq 15/19 降、LIDO 17/19 降；语义 mIoU35.14% Δ0.00；sensitivity .98–1.08%。局限：Debiased OE 仅 road points，缺悬空/非地面未知物（解释 test AP降/FPR99% recall升）；多分支 sparse conv 开销（NDP 49.95→68.62ms、LIDO memory .53→1.17GB）；冻结 scorer 容量上限；无代码/权重/数据；无 STU/SemanticKITTI-OOD/NDP/LIDO/RTX4090/GPU/CARLA 运行；**未实测**。**S7/S5 LiDAR OOD/未知危险检测/语义保持 residual adaptation/Debiased OE 评测 watchlist；非策略/教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Scorer-Constrained Residual Feature Adaptation for LiDAR Out-of-Distribution Detection**（RFA） |
| arXiv/状态 | **2612.15134v2**（v1 2026-12-09/v2 2026-12-10；cs.LG；comments 18 pages/8 figure;；无 journal ref；HTML **11 表/8 图**；PDF 未下载；paper **CC BY 4.0**） |
| 作者/单位 | Yuxing Liu、Yong Liu — Beijing University of Chemical Technology, Beijing, China；HTML 未打印邮箱 |
| 项目/代码/许可 | 无自有项目页/代码/权重/数据 URL；GitHub 搜索 0；snapshot 4 metadata files only；paper CC BY 4.0；外部 STU/SemanticKITTI-OOD/NDP/LIDO/REL/Void/Deep Ensemble/Max Logit/RbA/MC Dropout 等各自条款未下载 |
| 方法/评测 | 冻结 backbone/语义头/OOD scorer；Context Adapter（1×1×1 pointwise + 3×3×3 dilated sparse conv×3 + zero-init 1×1×1 projection）+ Debiased OE（range-aware placement/distance scaling/reflectance resampling）；NDP/LIDO；STU + SemanticKITTI-OOD Single/Multi；RTX4090 单帧延迟；**未实测** |

---

## 2. 方法/结果（论文 HTML v2，**未实测**）

- **RFA 约束/动机**：point-wise LiDAR OOD 检测未知危险；冻结 backbone、semantic head、OOD scorer 保持语义（ΔmIoU=0）且不重复特征提取；只改 scorer 输入前特征残差。
- **Context Adapter**：1×1×1 pointwise + 三条 3×3×3 dilated sparse conv（dilations {1,2,4}、32ch each）+ zero-init 1×1×1 projection；ReLU no normalization；NDP K=4（96-d backbone→128-d point-head features，Extended Energy scoring 前）；LIDO K=5（128-d skip→96-d decoder features，MAV-similarity/contrastive scoring 前 + per-scan mean-pooled global branch）；+0.27–0.35M params。
- **Debiased OE/训练**：road-surface deformation + range-aware placement + distance-dependent scaling + reflectance intensity resampling；0.05m voxelization、25 epochs、≤1,024 ID +512 synthetic OOD voxels/scan；NDP AdamW lr7.5e-5/wd1e-4；LIDO Adam lr1e-3；ID consistency 1.0、λ_ood .05、λ_res .01；Debiased OE 仅训练用、推理丢弃。
- **评测**：STU（19 sequences/19 classes）、SemanticKITTI-OOD Single/Multi；官方 NDP/LIDO ckpt；AUROC/FPR@95/AP/ΔmIoU；RTX4090 1960 STU val scans 计时（3 passes after 50 warm-up）。
- **Table 1 STU**：NDP val 99.53/1.43/74.24→+RFA 99.46/0.98/76.41；test 99.26/3.30/61.31→99.30/1.85/58.70；LIDO val 95.05/34.86/27.54→98.70/4.53/33.81；test 93.67/34.29/14.99→95.84/22.87/16.07；REL val 97.85/9.60/10.68/test 96.26/21.69/10.17；Max Logit 87.27/68.76/2.02 & 84.53/81.49/0.95；Deep Ensemble 90.93/37.34/6.94 & 86.74/58.05/5.17；RbA 73.00/100/1.64 & 66.38/100/0.81；Void Classifier 89.77/79.50/2.62 & 85.99/78.60/3.92；MC Dropout 65.76/79.82/0.17 & 61.51/82.37/0.11。
- **Table 2**：Single NDP 98.72/4.46/19.52→+RFA 98.80/3.46/29.00；Multi 98.27/6.27/28.77→98.50/3.18/36.22；LIDO Single 93.36/31.19/10.60→96.86/13.61/14.25；Multi 89.89/39.04/9.42→94.26/21.81/11.13。
- **Tables 3–7**：Table3 Frozen NDP 99.53/1.43/74.24/Δ0；Shared FT geo 99.40/1.32/74.91/−0.70；Shared FT Debiased 99.42/1.18/75.62/−0.64；OOD head FT 99.41/1.22/75.26/0；Spatial independent head 99.45/1.05/76.08/0；Spatial score residual 99.44/1.08/75.92/0；Context Adapter geo 99.44/1.11/75.10/0；Context Adapter Debiased 99.46/0.98/76.41/0。Table4 Range/Intensity：geo 99.44/1.11/75.10→Range 99.45/1.04/75.72→Intensity 99.43/1.07/75.61→both 99.46/0.98/76.41；adapter pointwise1.22/single-context1.13/full no zero1.06/full0.98。Table5 d<20m .86→.70 & AP82.60→83.42；20–40m 1.47→1.03 &72.84→75.06；≥40m 2.31→1.48 &58.91→63.72；w/o L_ID1.21/w/o L_res1.09/full.98。Table6 FPR@90/95/97/99% recall .48→.41/1.43→.98/2.81→2.19/6.85→10.50；fixed recall93.80→92.90/FPR1.28→.84。Table7 LIDO21.73M/29.85ms/0.53GB→22.08M/30.31ms/1.17GB；NDP39.70M/49.95ms/0.69GB→39.97M/68.62ms/0.77GB。
- **Appendix C/E**：≤20点 AP52.43→57.81/FPR2.56→1.63；NDP per-seq 15/19 降、LIDO17/19 降；semantic mIoU35.14% Δ0.00；sensitivity FPR .98–1.08%。局限：Debiased OE 仅 road point，缺 overhanging/non-ground（test AP 61.31→58.70、FPR@99% recall6.85→10.50）；多分支 sparse conv 开销（NDP+18.67ms、LIDO memory .53→1.17GB）；冻结 scorer 容量上限（LIDO 更受限）；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：无自有项目页/代码/权重/数据 URL；GitHub 精确标题/phrase 搜索 total_count 0；snapshot 4 metadata files only。
2. **许可**：paper **CC BY 4.0**；无代码/权重 LICENSE；外部 STU/SemanticKITTI-OOD/NDP/LIDO 等各自条款未下载。
3. **CPU-only 审计（2026-12-18）**：arXiv v2 abs/HTML（11 表/8 图；comments 18 页/8 图）+ GitHub 搜索 0；snapshot 4 metadata files only；无代码可执行；无 STU/SemanticKITTI-OOD/NDP/LIDO/RTX4090/GPU/CARLA 运行；无 caches；`test_rfa_contract.py` 通过。
4. **边界**：STU/SemanticKITTI-OOD 静态 LiDAR OOD 研究；无 CARLA/闭环/相机/雷达/规划/S7 fixed-rig 6V/S5/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：LiDAR point-wise OOD/未知危险检测的 scorer-constrained residual adaptation、Debiased OE、语义保持适配与跨 benchmark 评测 watchlist；不是部署策略/教师。**
- 可借鉴：冻结 backbone/语义头/OOD scorer 保证 ΔmIoU=0；zero-init 特征残差（多尺度 dilated sparse conv Context Adapter）+ Debiased OE（range-aware placement/distance scaling/reflectance resampling）；STU 与 SemanticKITTI-OOD Single/Multi 双基准 + 距离/点数分层/操作点/效率报告；0.27–0.35M 参数、<100ms 10Hz。
- 不可直接用于 S7/S5：仅静态 LiDAR OOD 离线研究，依赖 NDP/LIDO checkpoint 与 STU/SemanticKITTI-OOD；无 CARLA 闭环/城市/固定 rig/S5 施工区/LEAD；非地面/悬空未知物覆盖弱、NDP test AP 降、99% recall tail 更差、LIDO memory .53→1.17GB、NDP 延迟增至 68.62ms；无代码/权重/数据；无本地 GPU 复现；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_rfa_contract.py` 已运行通过（CPU-only；无 GPU/CUDA/权重/数据/CARLA）：
- snapshot 仅 4 个元数据文件（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`）；无 `code/`、`cpu_check_output.txt`、`commits.txt`、`__pycache__`、`.pyc`、`.pytest_cache`。
- 关键事实、数值、未实测、S7/S5 路线断言通过。
