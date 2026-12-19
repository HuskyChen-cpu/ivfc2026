# VectorReLoc: Reliable Vectorized SD Map Visual Re-localization with Contrastive Feature Alignment（arXiv 2612.12930v1；ECCV 2026；Bosch Research Shanghai/Bosch XC/Beijing Institute of Technology；Ziming Liu/Quanjie Xiang/Yun Wang/Yiting Wang/Wen Chao/Zhuanjian Xu/Leichen Wang/Hao Sun/Guangyu Gao；稀疏 vectorized SD map visual re-localization：frozen online map construction + vectorized map encoder（weight-tied SD/visual）+ bidirectional InfoNCE/push contrastive alignment + MLP 3-DoF 位姿偏移回归 + reliability prediction；新建 VectorReLoc dataset 6,534 scenes/170,533 frames 1Hz；nuScenes PR@1/2/5/10m 65.79/83.77/95.02/98.77、Epos1.36m/Eori.62°；Argoverse2 58.05/81.80/95.47/99.12、Epos1.42/Eori1.06；J6M head 5ms Int16/2ms Int8；HTML 11 编号表/4 编号图，paper CC BY-NC-ND 4.0；无公开 repo/code/data/weights；snapshot root 4 metadata files only；S7/S5 map-based localization/re-localization watchlist；未实测）

更新：2026-12-19  
来源：arXiv **2612.12930v1**（提交 2026-12-08T11:01:20Z；cs.CV；comments **This paper has been published at ECCV2026**；journal_ref **Liu, Ziming, et al. "VectorReLoc: Reliable Vectorized SD Map Visual Re-localization with Contrastive Feature Alignment." ECCV. Springer, 2026**；HTML **11 编号表/4 编号图**（Tables 1–11；Figs. 1–4，24 个 figure 标签含面板）；PDF 未下载、页数未本地核验；paper **CC BY-NC-ND 4.0**（HTML 页脚 License: CC BY-NC-ND 4.0））；9 作者 Ziming Liu、Quanjie Xiang、Yun Wang、Yiting Wang、Wen Chao、Zhuanjian Xu、Leichen Wang、Hao Sun、Guangyu Gao（Bosch Research Shanghai / Bosch Cross-domain Computing Solutions (XC) Shanghai / Beijing Institute of Technology；通讯 Ziming Liu `liuziming.email@gmail.com`、Guangyu Gao `guangyugao@bit.edu.cn`）；**无公开 repo/project page/code/data/weights**（HTML 无链接；GitHub VectorReLoc 搜索 total_count 0 on 2026-12-19）；**snapshot root 4 metadata files only**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`；无 `code/`、`commits.txt`、`cpu_check_output.txt`）。

结论先行：VectorReLoc 研究低成本 GNSS 下 **ego-centric SD map 的视觉重定位**：低精度 GNSS 造成 meter-level、高方差 3-DoF 位姿偏移，使局部 SD map 与真实道路几何错位、误导规划控制；已有稠密 BEV raster 方法计算重且被建筑/植被等非道路内容干扰。方法采用**稀疏 vectorized map**：① **Online map construction**：冻结的现成 BEV detection transformer（MapTR/MapQR/LaneSegNet）从多相机特征解码 lane centerlines/boundaries/crossings，得到 ego-centric vectorized visual map `M_vis`（L1+CE 预训练，VectorReLoc 训练时冻结）；② **Map encoder**：SD map 按 lane 数与固定 3m lane width 增广成 lane-level vectors，vectorized map 表示为 N 个元素（points+type），经 L 层 MHSA + learnable global query cross-attention 得固定全局特征；SD 分支对 RTK map 与 GNSS map 共享 weight-tied encoder（f_rtk/f_gnss 可比），visual map 独立 encoder；d=256/8 heads/10 layers/Np=20 points/sinusoidal pos dim32，感知范围 200×100m；③ **Contrastive feature alignment**：正对 (f_vis, f_rtk)，负样本包括 batch 内跨模态和所有 GNSS 特征（hard negatives），双向 **InfoNCE**（τ=.07）+ push loss，使 f_vis/f_rtk 接近而 f_gnss 远离；④ **3-DoF pose offset regression**：z=[f_vis;f_gnss] 经轻量 MLP 回归 (Δx,Δy,Δθ)，smooth-L1 loss；⑤ **Reliability prediction**：对每维 (x,y,θ) 由 cross-attention 读取 [f_vis; f_sd]（训练 f_rtk/f_gnss、推理 f_warp）并经 MLP+sigmoid 输出 [0,1]^3 reliability score，用 GT offset magnitude 归一化的 pseudo-label 训练，供下游选择性接受/拒绝各维修正。训练 100 epochs，AdamW lr1e-4/wd.01/cosine warmup500/min1e-7/clip norm35。数据：新建 **VectorReLoc Dataset** 6,534 scenes/**170,533 frames@1Hz**（135,735 train/5,228 scenes；34,798 val/1,306 scenes；Shanghai/Jiangsu/Anhui；8 surround-view 1024×768；u-blox A9 GNSS+SMI980 IMU+dual RTK；2D offset mean 3.45m，50/90/95/99%=2.00/5.21/7.07/13.80m；yaw mean .04°，90/95/99%=.33/.51/1.40°）；nuScenes/Argoverse2 用 ±30m x/y、±30° yaw 模拟偏移。结果（HTML v1，**未实测**）：**Table 3 nuScenes** Ours（SDmap+Cam）PR@1/2/5/10m **65.79/83.77/95.02/98.77%**、OR@1/2/5/10° **87.64/93.55/97.84/99.20%**、**Epos 1.36m/Eori 0.62°** vs HOLO 30.40/54.36/82.11/92.46、OR 69.76/88.33/98.14/99.18、Epos3.76/Eori1.06；MapLocNet-paper 20.10/45.54/77.70/91.89；SegLocNet cam+Lidar 35.63/57.98/74.55/80.09、Epos8.15/Eori19.68；U-BEV 16.89/41.60/71.33/83.46。**Table 4 Argoverse2** Ours **58.05/81.80/95.47/99.12%**、OR **75.08/89.19/95.93/98.71%**、**Epos 1.42m/Eori 1.06°** vs MapLocNet 23.26/47.24/79.13/94.33；SegLocNet-SD 40.72/67.99/76.98/80.86、Epos8.66/Eori34.03；HOLO 29.38/51.89/77.26、OR 65.61/86.33/95.86。**Table 5 预训练增益**：Argoverse2 from scratch 49.86/76.83/93.26/97.87（PR）与 64.52/83.11/95.14/98.37（OR），Epos1.76/Eori1.35 → pretrained 58.05/81.80/95.47/99.12 与 75.08/89.19/95.93/98.71，Epos1.42/Eori1.06；nuScenes from scratch 39.09/65.48/90.85/98.09 与 82.69/91.78/97.59/99.29，Epos2.15/Eori.77 → 65.79/83.77/95.02/98.77 与 87.64/93.55/97.84/99.20，Epos1.36/Eori.62。**Table 6** synthetic Student-t vs real offsets：S→S vs R→S、S→R vs R→R 差 ≤0.01m Epos / ≤0.07pp 5m recall；独立 Student-t 轴（x,y,θ）GNSS Offset Distribution Hypothesis。**Table 8 CL 消融**（real GNSS）：regression-only→CL joint training 位置误差 3.06→1.37m（−55.1%）、1m recall 22.96→57.09%（+34.1pp）。**Table 9 reliability**：baseline 23,278 frames（100% coverage）1m recall 30.39/2m54.62/5m84.85/10m97.62、OR1°94.62；τ=.9 保留 22,528/96.8%，1m 31.13/2m55.70/5m85.79、OR1°96.27，E_xy −3.1%、E_yaw −25.1%（.3620°→.2712°）。**Table 10 延迟**：45.42M params/1197.71 GFLOPs；L20 92.44ms/10.8FPS、A100 65.45ms/15.3FPS、A800 65.35ms/15.3FPS vs HOLO 54.64M/1635.32G/132.81ms/7.5FPS、MapLocNet 53.99M/1397.16G/106.28ms/9.4FPS。**Table 11 Horizon J6M**：重定位 head 5ms Int16（lossless）/2ms Int8（1m recall −8.9pp、half-lane recall within 4.7pp、yaw <0.50°）叠加 ~44ms shared online mapping。局限：无 dedicated Limitations 节；conclusion 仅未来 richer semantics/更多机器人场景；评测仅 nuScenes/Argoverse2 模拟偏移 + 自有 VectorReLoc 真实 GNSS 偏移；需 RTK-GNSS 配对训练数据/高精地图、8 路 1024×768 相机+GNSS/IMU+在线建图 backbone；无公开 code/dataset/weights；paper CC BY-NC-ND 4.0；**S7/S5 map-based localization/re-localization watchlist；非策略/教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线；未实测**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **VectorReLoc: Reliable Vectorized SD Map Visual Re-localization with Contrastive Feature Alignment** |
| arXiv/状态 | **2612.12930v1**（2026-12-08T11:01:20Z；cs.CV；comments This paper has been published at ECCV2026；journal_ref ECCV Springer 2026；HTML 11 编号表/4 编号图；paper CC BY-NC-ND 4.0） |
| 作者/单位 | Ziming Liu、Quanjie Xiang、Yun Wang、Yiting Wang、Wen Chao、Zhuanjian Xu、Leichen Wang、Hao Sun、Guangyu Gao；Bosch Research Shanghai/Bosch XC Shanghai/BIT；通讯 Ziming Liu/Guangyu Gao |
| 项目/代码/许可 | 无公开 repo/project page/code/data/weights（GitHub VectorReLoc 搜索 0）；paper **CC BY-NC-ND 4.0**；snapshot root 4 metadata files only |
| 方法/结果 | vectorized SD/visual map encoders + InfoNCE/push alignment + MLP 3-DoF offset + reliability；nuScenes 1m recall 65.79/Epos 1.36m、Argoverse2 58.05/1.42m；J6M head 5ms Int16/2ms Int8；**未实测** |

---

## 2. 方法/结果（论文 HTML v1，未实测）

- **Method**：frozen MapTR/MapQR/LaneSegNet visual vector map + weight-tied SD map encoder（d256/8 heads/10 layers/Np20/200×100m）；bidirectional InfoNCE+push loss（τ.07）；MLP 回归 Δx/Δy/Δθ smooth-L1；reliability predictor（3 scores pseudo-label from GT offset）；100 epochs AdamW lr1e-4/wd.01/cosine。
- **Results**：Table 3 nuScenes 65.79/83.77/95.02/98.77 PR、Epos1.36/Eori.62; Table 4 Argoverse2 58.05/81.80/95.47/99.12、Epos1.42/Eori1.06；Table 5 pretraining gains；Table 6 Student-t hypothesis；Table 8 CL error −55.1%；Table 9 reliability τ=.9 96.8% coverage；Table 10 latency 65.45ms A100；Table 11 J6M 5ms Int16/2ms Int8。
- **局限**：无 dedicated Limitations；仅 nuScenes/Argoverse2/VectorReLoc 数据集；需 RTK 配对/专有地图/8 相机+IMU+GNSS；无公开 code/权重/数据；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：**无公开 repo/code/data/weights**（GitHub VectorReLoc 搜索 total_count 0）；paper-only snapshot root **4 metadata files only**（无 `code/`、`commits.txt`、`cpu_check_output.txt`）。
2. **CPU-only 审计（2026-12-19）**：HTML 元数据/11 编号表/4 编号图解析；无可执行代码；无 GPU/CUDA/CARLA/数据/权重；无 caches；`test_vectorreloc_sd_map_contract.py` 通过。
3. **许可**：paper **CC BY-NC-ND 4.0**；无 repo/LICENSE；外部 nuScenes/Argoverse2/MapTR/MapQR/LaneSegNet 条款独立。
4. **边界**：SD map 重定位/定位支持，非 AD policy/CARLA 闭环；无 fixed-rig6V/S5/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：map-based localization / SD-map visual re-localization watchlist；不是策略/教师。**
- 可借鉴：稀疏 vectorized SD/visual map 表示；weight-tied SD map encoder；双向 InfoNCE + push alignment；轻量 MLP 3-DoF offset；per-dimension reliability prediction；GNSS offset Student-t 分布假设；edge/J6M latency。
- 不可直接用于 S7/S5：需 8 相机 1024×768+GNSS/IMU/RTK 配对数据与专有 SD 地图；无公开 code/dataset/weights；仅 2D SD-map 偏移回归，无 CARLA 闭环/规划控制/S7 fixed-rig6V；CC BY-NC-ND 4.0；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_vectorreloc_sd_map_contract.py` 已运行通过（CPU-only；无 GPU/权重/数据/CARLA）：
- snapshot **root 4 metadata files only**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`；无 `code/`、`commits.txt`、`cpu_check_output.txt`）。
- 关键事实、Tables 1–11 数字、无公开 repo/code、paper CC BY-NC-ND 4.0、未实测、路线断言通过。
