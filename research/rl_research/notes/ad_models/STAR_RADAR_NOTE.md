# STaR / Learning Radar Semantic Occupancy with Spatially Grounded Temporal Aggregation（arXiv 2612.27906v1；CSIRO Robotics/QUT；ACRA 2026；ego-motion-aligned recurrent BEV radar temporal aggregation（N_h=3/1.5s at 2Hz、SE(2) warp+learned gated update）+ optional DINOv2 ViT-L/14 rank-8 LoRA final-4-block camera depth lifting（LiDAR training-only depth supervision）；nuScenes Occupancy val radar-only 23.72 SC IoU/10.37 mIoU、R+C 29.07/19.56；OmniHD Scene radar-only 30.57/18.62、R+C 36.16/25.74、rain/night 35.38/24.74；missing radar p=.1/.3/.5 9.01/8.07/6.44 mIoU；Jetson Thor radar stream 75ms/13.3 FPS、R+C 304ms/3.3 FPS；8 表/3 图，paper arXiv nonexclusive-distrib 1.0；无公开代码/权重/数据，snapshot 4 metadata files only；S7/S5 雷达占用/缺测鲁棒性 watchlist）

更新：2026-12-19  
来源：arXiv **2612.27906v1**（提交 2026-12-17；cs.CV 主类 + cs.RO；comments **Published in the 2026 Australasian Conference on Robotics and Automation (ACRA 2026), Canberra, Australia, 30 November-2 December 2026**；journal ref **Proceedings of the Australasian Conference on Robotics and Automation (ACRA), Canberra, Australia, 2026**；HTML **8 表/3 图**（Tables 1–8；Figures 1–3）；PDF 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**）；3 作者 Sagun Singh Shrestha、Saimunur Rahman、Peyman Moghadam（CSIRO Robotics, Australia；Moghadam 兼 Queensland University of Technology；HTML 邮箱为通用 `firstname.lastname@csiro.au`/`@qut.edu.au` 形式）；**无公开项目页/代码/权重/数据 URL**；HTML 外链仅参考文献/DOI；2026-12-19 GitHub 精确标题/`STaR radar semantic occupancy`/`Spatially Grounded Temporal Aggregation` 搜索 **total_count 0**；snapshot **4 元数据文件**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`；无 `code/`、`cpu_check_output.txt`、`commits.txt`）；无权重/数据下载。

结论先行：雷达语义占用可在恶劣光照/天气下提供密集 3D 场景理解，但稀疏雷达观测覆盖面不完整。**STaR** 在雷达 BEV 特征上做**空间对齐的时序聚合**：维护 ego-motion 对齐的循环 BEV 状态，用相对平面位姿 SE(2)（双线性重采样；无历史覆盖处用学习特征 `u`）对齐历史状态，再通过**学习门控残差更新**逐步融合当前观测；离线使用 `N_h=3`（2 Hz 下 1.5 s）。可选相机通路用 **DINOv2 ViT-L/14 + 末 4 层 rank-8 LoRA**，通过每 patch 学习深度分布投影到 BEV，与雷达/语义/几何多尺度融合；**LiDAR 仅在训练期提供深度监督**（雷达-only 推理不用相机）。训练目标：加权占用交叉熵 + scene-class affinity + 多尺度语义/二值 completion 辅助 CE/Lovasz + 可选深度损失（`λ_ssc=1`, `λ_depth=1` C+R / `0` radar-only）；PyTorch 24 epochs、AdamW、4×H100（每卡 4 样本）、lr `2e-4`(nuScenes)/`8e-4`(OmniHD)、wd .01、cosine 500 warm-up、grad clip 35；nuScenes 8 累积 radar sweeps、OmniHD 3 sweeps；streaming 雷达-only 额外微调 4 epochs，状态跨帧传递并在每次对齐前归一化到 unit RMS，只编码当前帧。评测：**nuScenes Occupancy** 验证集（5 个无俯仰车雷达、16 类、102m×102m @0.2m、6,019 帧）与 **OmniHD Scenes**（6 相机 + 6 个有俯仰 4D 雷达、11 类 @0.5m、8,321 train/3,600 test/1,860 rain-or-night）。结果（论文 HTML v1，**未实测**）：**Table 1 nuScenes** radar-only STaR **23.72 SC IoU / 10.37 mIoU**（较 R-LiCROcc 21.3/8.5 +2.42/+1.87；PointOcc 21.9/7.4、R-SSC-RS 20.8/7.5、R-CONet 17.0/5.9）；radar+camera **29.07/19.56**（RC-LiCROcc 26.0/17.1、RC-Fusion 25.2/15.6、Co-Occ 24.2/16.6、RC-CONet 19.0/14.8）。**Table 2 OmniHD** radar-only **30.57/18.62**（超最佳 camera-only 参考 BEVFormer-T* 29.74/17.49 0.83/1.13）；radar+camera **36.16/25.74**（4DR360 35.05/24.71，+1.11/+1.03；MetaOcc 32.75/21.73、Doracamom 33.96/21.81、TEOcc 32.28/17.71）；rain-or-night C+R **35.38/24.74**（MetaOcc 31.43/20.62，+3.95/+4.12）。**Table 3 缺失当前雷达**（p=.1/.3/.5）STaR 无 fallback **9.01/8.07/6.44** mIoU；hold-last 14.58/14.22/13.36；单帧 hold-last 13.66/13.44/12.96；单帧无 fallback 0。**Table 4 退化**（单帧→STaR mIoU）：无退化 17.01→18.62；点丢失 25% 16.76→18.33、50% 16.21→17.70；无速度 14.22→16.44；反向速度 14.71→16.60；位置抖动 0.5m 9.88→10.27、1.0m 6.42→6.52（大幅位置误差下优势缩小）。**Table 5 视觉空间 grounding**：无训练 lift 33.98/22.41（depth MAE 17.63m、≤1m 1.7%）；训练无 depth 目标 34.38/22.68（28.62m、1.1%）；**含 LiDAR depth 36.16/25.74**（2.93m、51.0%）。**Table 6 Jetson 边缘**（batch1 MAXN）：Thor R stream **75ms/13.3 FPS**（window 102ms/9.8；R-LiCROcc 67ms/14.9）、Orin R stream 174ms/5.7（window 213/4.7）；C+R ViT-L/14 Thor **304ms/3.3 FPS**、Orin 392×700 460ms/2.2；满足 2Hz（500ms）benchmark 间隔。**Table 7 backbone**：DINOv2 ViT-L/14（323.7M 总/20.46M 可训）最高 36.16/25.74；ViT-B 35.82/24.89、ViT-S 35.47/24.07、ResNet-50 35.22/24.31；LoRA 块 1/2/4/8/12 mIoU 25.41/25.09/25.74/25.19/23.35。**Table 8 时序**：nuScenes R N_h=0 9.06→N_h=3 10.37 mIoU；OmniHD R N_h=0 17.01→1 17.88→2 18.13→3 18.62（rain/night 30.00/18.35）；无 ego-motion warp 17.27、无 gate 18.19；C+R N_h=0 22.47→N_h=3 25.74；80% nuScenes val 帧优于单帧；静态 voxel 类变化率 41.7% vs 单帧 50.3% vs GT 31.7%。边界：对显著雷达位置误差敏感；未显式补偿独立运动物体；相机持续不可用时 radar-camera 降级；未来 motion-aware 对齐/多模态融合；无代码/权重/数据；无 CARLA0.9.15/0.9.16/B2D/fixed-rig6V/S5/LEAD；无 PyTorch/GPU/Jetson/数据集运行；**未实测**。**S7/S5 雷达语义占用/时序 BEV 聚合/缺测退化鲁棒性/边缘时延 watchlist；非策略/教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **STaR: Learning Radar Semantic Occupancy with Spatially Grounded Temporal Aggregation** |
| arXiv/状态 | **2612.27906v1**（2026-12-17；cs.CV 主类+cs.RO；comments ACRA 2026；journal ref Proceedings of ACRA 2026；HTML **8 表/3 图**；PDF 未下载；paper **arXiv nonexclusive-distrib 1.0**） |
| 作者/单位 | Sagun Singh Shrestha、Saimunur Rahman、Peyman Moghadam — CSIRO Robotics, Australia；Moghadam 兼 Queensland University of Technology；HTML 邮箱为通用 `firstname.lastname@csiro.au` / `@qut.edu.au` 形式 |
| 项目/代码/许可 | 无项目页/代码/权重/数据 URL；2026-12-19 GitHub 搜索 0；snapshot 4 metadata files only；paper arXiv nonexclusive-distrib 1.0；外部 nuScenes/OmniHD/DINOv2/baselines 各自条款未下载 |
| 方法/评测 | 雷达语义占用：ego-motion-aligned recurrent BEV + learned gated update（N_h=3）+ 可选 DINOv2 ViT-L/14 LoRA 相机 depth lifting；nuScenes Occupancy val + OmniHD Scenes test/R-N；**未实测** |

---

## 2. 方法/结果（论文 HTML v1，**未实测**）

- **Radar pathway**：稀疏点/体素编码器（随 R-LiCROcc）→ BEV 特征 + 二值 occupancy；多尺度语义/几何特征供 decoder。
- **Temporal aggregation**：`Sbar_j = S_{j-1} ∘ T_{j-1←j}`（SE(2) 双线性重采样；未覆盖 cell 用 learned `u`）；learned gated residual update；offline N_h=3（1.5s@2Hz）；window 内反传；streaming 额外 4 epochs + unit-RMS 归一化。
- **Camera pathway**：DINOv2 ViT-L/14 + rank-8 LoRA 末 4 blocks；K_d depth bins；LiDAR 训练期 depth supervision（推理无 LiDAR）；`λ_ssc=λ_depth=1`。
- **Results**：见上 Table 1/2/3/4/5/6/7/8 数值；核心：nuScenes R 23.72/10.37、C+R 29.07/19.56；OmniHD R 30.57/18.62、C+R 36.16/25.74、R/N 35.38/24.74；缺失雷达 p=.1/.3/.5 R 9.01/8.07/6.44；Thor R stream 75ms/13.3 FPS、C+R 304ms/3.3 FPS。
- **局限**：显著雷达位置误差敏感；未显式补偿独立运动物体；相机持续不可用降级；无代码/权重/数据；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：无公开 repo；HTML/abs 无自有 URL；GitHub 搜索 0；snapshot **4 metadata files**（无 `code/`）。
2. **许可**：paper **arXiv nonexclusive-distrib 1.0**；无 repo/LICENSE；外部 nuScenes/OmniHD/DINOv2/baselines 各自条款未下载。
3. **CPU-only 审计（2026-12-19）**：abs/HTML 审计 8 表/3 图；无代码可执行；无 nuScenes/OmniHD/PyTorch/GPU/Jetson/CARLA 运行；无 caches；`test_star_radar_contract.py` 通过。
4. **边界**：仅雷达/相机语义占用感知研究；无 CARLA0.9.15/0.9.16/B2D/fixed-rig6V/S5/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：雷达语义占用、ego-motion 对齐时序 BEV 聚合、缺失/退化雷达鲁棒性与 Jetson 边缘时延 watchlist；不是策略/教师。**
- 可借鉴：S7/S5 5 雷达缺测/退化下的时序聚合与 learned gate；训练期 LiDAR 深度监督相机语义投影；missing-radar hold-last fallback；边缘 2Hz 延迟预算；rain/night 评测口径。
- 不可直接用于 S7/S5：仅 nuScenes/OmniHD 离线感知（无规划/闭环）；需 5 车雷达或 6 相机+6 4D 雷达数据与 4×H100 训练；无公开代码/权重；nuScenes 0.2m/OmniHD 0.5m 与 S7 fixed-rig/工作区不同；对显著位置误差敏感；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_star_radar_contract.py` 已运行通过（CPU-only；无 GPU/权重/数据/CARLA）：
- snapshot **4 元数据文件**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`）；无 `code/`、`cpu_check_output.txt`、`commits.txt`；无 `__pycache__`/`.pyc`/`.pytest_cache`。
- 关键事实、数值、无代码审计、未实测、S7/S5 路线断言通过。
