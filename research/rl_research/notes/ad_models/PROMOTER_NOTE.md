# PROMOTER / 跨模态先验引导的无监督 LiDAR 点云配准（arXiv 2612.26093v1；Xiamen University/Tsinghua/GAC；NeurIPS 2026；teacher-student 无监督室外 LiDAR registration：train-only AdaPI 自适应先验整合器（visual input embedding + staged experts 路由）+ PGL 感知-几何伪标签器 + MAT matchability-anchored 训练；KITTI mRR 86.5 / RR@[40,50) 63.3 vs INTEGER 84.0/54.2；nuScenes 72.0/45.5 vs INTEGER 63.2/29.4；KITTI→nuScenes 66.1/34.5；训练 60.6h vs INTEGER 76.0h（−20%）；11 表/9 图，paper CC BY-NC-ND 4.0；无公开代码/权重/数据，snapshot 4 metadata files only；S7/S5 LiDAR registration watchlist；未实测）

更新：2026-12-19  
来源：arXiv **2612.26093v1**（提交 2026-12-16；cs.CV；comments **Accepted to NeurIPS 2026**；无 journal ref；HTML **11 表/9 图**（Tables 1–11；Figures 1–9）；PDF 未下载、页数未本地核验；paper **CC BY-NC-ND 4.0**（非商业、禁衍生））；7 作者 Kezheng Xiong*、Shiyun Xu*（共同一作）、Sheng Ao、Mingming Wang、Siqi Shen、Chenglu Wen（通讯）、Cheng Wang（Fujian Key Laboratory of Urban Intelligent Sensing and Computing / Key Laboratory of Multimedia Trusted Perception and Efficient Computing, Ministry of Education, Xiamen University；School of Vehicle and Mobility, Tsinghua University；Guangzhou Automobile Group Co., Ltd.；HTML emails 见 `xiongkezheng@stu.xmu.edu.cn`、`shiyunxu@stu.xmu.edu.cn`、`wmm24@mails.tsinghua.edu.cn`、`aosh@xmu.edu.cn`、`siqishen@xmu.edu.cn`、`clwen@xmu.edu.cn`、`cwang@xmu.edu.cn`）；**无公开项目页/代码/权重/数据 URL**；paper Broader Impact 称将 release code and training details（无 URL）；2026-12-19 GitHub 精确标题/`PROMOTER unsupervised LiDAR registration`/`PROMOTER LiDAR point cloud registration` 搜索 **total_count 0**（作者 profile 仅见 INTEGER/KITTI-CrossSource，无 PROMOTER）；snapshot **4 元数据文件**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`；无 `code/`、`cpu_check_output.txt`、`commits.txt`）；无权重/数据下载。

结论先行：现有无监督室外 LiDAR 配准在稀疏、低分辨率（如 nuScenes 32-beam）和仅部分相机视野（FoV）下易陷入“death spiral”（弱几何先验→噪声监督→只能训练低容量模型）。**PROMOTER** 用 **VFM（视觉基础模型）跨模态先验**做 teacher-student 训练，且**推理时不增加任何参数或模态**：① **AdaPI（Adaptive Prior Integrator）**：轻量 **train-only** 模块，先从相机可见 LiDAR 点提取 geometry-aware 视觉先验（visual input embedding + 局部几何聚合）并与 teacher 特征交互，再通过**混合 staged experts** 与数据驱动逐点路由将先验注入 teacher（简单区域走浅专家、歧义点分配更深计算；深层继承浅层计算）；以原生 registration loss `L_reg` + load-balancing `L_load`（λ_load=1e-2）训练，推理时丢弃；② **PGL（Perceptual-Geometric Labeler）**：用 spatial compatibility 生成 `K` 个候选变换，将点 warp 后取相机可见点的 VFM 特征计算感知一致性 `s_k^p` 与几何兼容性 `IC(T_k)`，按 `s_k^p·IC(T_k)` 选 `T*` 并 NN 搜索生成伪标签；③ **MAT（Matchability-Anchored Training）**：对噪声伪标签更鲁棒的 student 目标（λ_R=0.2，λ_MAT=0.005）；④ 初始化/渐进：`I=1` 相邻帧阶段 PGL 即可从无训练 teacher 挖伪标签，先 warm-up teacher+AdaPI（不更新 student），此后 teacher 仅由 student EMA 更新（decay 0.4/epoch），AdaPI 继续可训；帧间隔 `I∈[1,I_max]` 线性增长到 `I_end`（`I=1` 简单相邻帧，较大 `I` 为低重叠 ≤40%）。优化：AdaPI AdamW lr `1e-5`、wd `1e-3`、5 epoch warm-up 后 cosine `1e-5→1e-6`、grad clip 2.0；student 用原配优化器（FCGF 为 SGD）；voxel/aug 沿用原模型；**210 epochs**，batch 4（KITTI）/6（nuScenes）。默认单前视相机（KITTI 左校正 `image_2`；nuScenes `CAM_FRONT`），可多视角。评测：**KITTI** 与 **nuScenes** 官方 split，标准无监督室外协议；指标 **RRE**、**RTE**、**RR（RRE<5° ∧ RTE<2m）**、**RR@[5,10)/[10,20)/[20,30)/[30,40)/[40,50) m**、**mRR**、teacher 首 epoch **tIR**、训练/测试时间。结果（论文 HTML v1，**未实测**）：**Table 1** KITTI 无监督 PROMOTER **mRR 86.5 / RR@[40,50) 63.3**（RR@[5,10)/[10,20)/[20,30)/[30,40) = 99.5/97.5/90.6/81.6）vs INTEGER 84.0/54.2、EYOC 83.2/52.3；KITTI 有监督 FCGF 77.4/36.9、FCGF+C 84.6/56.3、Predator 87.9/63.1。nuScenes PROMOTER **72.0/45.5**（98.9/88.4/72.5/54.6）vs INTEGER 63.2/29.4、EYOC 61.7/26.9；有监督 FCGF+C 59.3/20.0、Predator 51.0/14.3。KITTI→nuScenes PROMOTER **66.1/34.5** vs INTEGER 62.5/30.2、EYOC 55.3/19.7。**Table 2** 效率：EYOC 83.2/52.3/44.9h/~0.16s；INTEGER 84.0/54.2/76.0h；PROMOTER **86.5/63.3/60.6h**，较 INTEGER **+2.5% mRR、+9.1% RR@[40,50)、−20% 训练时间**，推理与 FCGF 相同（VFM/AdaPI 推理丢弃）。**Table 3 VFM scaling**：DAMv2-S 24.8M 86.5/63.3（RRE 1.03°/RTE .56m）→ DAMv2-B 97.5M 87.2/65.8（.98/.55）→ VGGT 0.94B **87.5/67.3（.91/.52）**；DINOv2-B* 86.2/62.8；EfficientNet-B7* 不收敛。**Table 4 模型适配**：FCGF 86.5/63.3、D3Feat 87.3/66.3、Predator **84.3/55.8（1.36/.61）** vs EYOC Predator 61.1/31.2、INTEGER Predator 61.6/32.7。**Table 5 消融**：full 86.5/63.3；w/o input emb 85.4/60.8；w/o routing 84.5/58.8；linearly-falling routing 83.4/57.9；w/o MAT 83.9/58.3；w/o PGL 84.9/59.8。**Table 6 FoV**：KITTI both 16.52%、left 16.07%、right 16.10%、Δmax 0.49%。**Table 9 nuScenes 模型**：FCGF 72.0/45.5、D3Feat 76.9/51.4、Predator 69.3/36.8。**Table 10 双视角**：KITTI 86.5/63.3→86.7/63.8；nuScenes 72.0/45.5→**77.1/59.5**。**Table 11 迁移**：PROMOTER 66.1/34.5 仍高于 supervised FCGF 60.1/23.9、FCGF+C 60.3/24.1。局限：Predator 等高容量架构仍差于 FCGF（残余伪标签噪声被大模型放大、早期噪声监督敏感）；未来多阶段伪标签精炼与跨帧时序一致性；依赖 VFM 先验并继承其安全关键局限；默认单相机；代码/训练细节仅承诺未发布；无 KITTI/nuScenes/VFM/GPU/CARLA 运行；**未实测**。**S7/S5 无监督室外 LiDAR 配准/跨模态先验/伪标签质量 watchlist；非策略/教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Cross-Modal Prior-Guided Training with Visual Foundation Models for Unsupervised LiDAR Point Cloud Registration**（PROMOTER） |
| arXiv/状态 | **2612.26093v1**（2026-12-16；cs.CV；comments **Accepted to NeurIPS 2026**；HTML **11 表/9 图**；PDF 未下载；paper **CC BY-NC-ND 4.0**） |
| 作者/单位 | Kezheng Xiong*、Shiyun Xu*（共同一作）、Sheng Ao、Mingming Wang、Siqi Shen、Chenglu Wen（通讯）、Cheng Wang — 厦门大学 Fujian Key Lab of Urban Intelligent Sensing and Computing / Key Lab of Multimedia Trusted Perception and Efficient Computing (MoE) / Tsinghua School of Vehicle and Mobility / Guangzhou Automobile Group |
| 项目/代码/许可 | 无公开项目/代码/权重/数据 URL；Broader Impact 称将发布 code/training details（无 URL）；GitHub 搜索 0（作者 profile 无 PROMOTER）；snapshot 4 metadata files only；paper **CC BY-NC-ND 4.0**；外部 KITTI/nuScenes/VFM/registration baselines 各自条款未下载 |
| 方法/评测 | teacher-student 无监督 LiDAR registration：train-only AdaPI + PGL + MAT；KITTI/nuScenes mRR/RR/RRE/RTE；**未实测** |

---

## 2. 方法/结果（论文 HTML v1，**未实测**）

- **AdaPI**：train-only 轻量先验整合器；visual input embedding（相机可见点局部几何聚合）+ staged experts 数据驱动路由（深层继承浅层计算）；`L_reg + λ_load L_load`（λ_load=1e-2）；推理丢弃、零额外参数/模态。
- **PGL**：spatial compatibility 生成 K 候选变换；warp 后取 VFM 特征计算 `s_k^p·IC(T_k)` 选 `T*`；NN 搜索生成伪标签。
- **MAT**：matchability-anchored student 训练（λ_R=0.2、λ_MAT=0.005）；EMA teacher（decay 0.4/epoch）；渐进帧间隔 `I`；210 epochs、batch 4/6、AdaPI lr 1e-5/wd 1e-3。
- **结果**：见上 Table 1–11；KITTI mRR 86.5/RR@[40,50) 63.3；nuScenes 72.0/45.5；KITTI→nuScenes 66.1/34.5；训练 60.6h vs INTEGER 76.0h（−20%）；VGGT scaling 87.5/67.3；Predator 84.3/55.8；dual-view nuScenes 77.1/59.5。
- **局限**：Predator 等大容量架构仍落后 FCGF（伪标签噪声放大、早期噪声监督敏感）；依赖 VFM 并继承其安全局限；单相机默认；代码仅承诺；无 KITTI/nuScenes/GPU 运行；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：无公开 repo/URL；Broader Impact 承诺 release code/training details；GitHub 搜索 0；snapshot 4 metadata files。
2. **许可**：paper **CC BY-NC-ND 4.0**（非商业/禁衍生）；无 repo/LICENSE；外部数据/模型各自条款未下载。
3. **CPU-only 审计（2026-12-19）**：abs/HTML 11 表/9 图；无代码可执行；无 KITTI/nuScenes/PyTorch/VFM/GPU/CARLA 运行；无 caches；`test_promoter_contract.py` 通过。
4. **边界**：仅 LiDAR 配准感知研究；无 CARLA0.9.15/0.9.16/B2D/fixed-rig6V/S5/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：无监督室外 LiDAR 配准、跨模态 VFM 先验、伪标签质量与模型 scaling watchlist；不是策略/教师。**
- 可借鉴：S7/S5 LiDAR 配准/标定数据质量；用相机可见点 VFM 特征辅助无位姿标签训练；train-only 适配（推理零开销）；staged experts 逐点路由；PGL 外部验证伪标签；MAT 噪声监督鲁棒。
- 不可直接用于 S7/S5：仅 KITTI/nuScenes 离线配准（无规划/CARLA）；需 LiDAR+相机数据与 VFM/registration 训练；无公开代码/权重；paper CC BY-NC-ND 4.0 非商业/禁衍生；单相机默认；Predator 仍有 gap；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_promoter_contract.py` 已运行通过（CPU-only；无 GPU/权重/数据/CARLA）：
- snapshot **4 元数据文件**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`）；无 `code/`、`cpu_check_output.txt`、`commits.txt`；无 `__pycache__`/`.pyc`/`.pytest_cache`。
- 关键事实、数值、无代码审计、CC BY-NC-ND 许可、未实测、S7/S5 路线断言通过。
