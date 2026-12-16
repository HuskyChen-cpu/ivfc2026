# LOGIC+：LiDAR-only 几何-强度置信网格可行驶区域估计（IEEE OJITS 2026；CC BY 4.0；paper-only 无代码；LiDAR drivable-area/occupancy watchlist）

更新：2026-12-16  
来源：arXiv **2612.24727v1**（2026-12-15；cs.RO 主类 + cs.CV；PDF 19 页/6 表/32 图；paper **CC BY 4.0**；**已发表 IEEE Open Journal of Intelligent Transportation Systems, vol. 7, pp. 728–745, 2026，DOI `10.1109/OJITS.2026.3670457`**，published 4 March 2026，accepted 28 Feb 2026，arXiv 版仅格式差异）；作者 Juan Luis Hortelano、Víctor Jiménez-Bermejo、Jorge Villagra（Universidad Politécnica de Madrid – CSIC, Centre for Automation and Robotics (CAR), Arganda del Rey, Madrid, Spain）；**paper-only**：arXiv abs/HTML/PDF 无代码/数据/项目 URL；GitHub 检索 LOGIC+/title/Hortelano/DDOG **0 匹配**（2026-12-16）；论文称实现为单线程 C++11 但未发布；无权重/数据集下载；无 C++/Waymo/nuScenes/GPU/CARLA 本地运行（**未实测**）。  
结论先行：LOGIC+ 是**LiDAR-only、无需训练/不逐场景调参的可行驶区域估计 + 动态可行驶占据网格（Dynamic Drivable Occupancy Grid, DDOG）感知方法**，不是驾驶规划器/CARLA 环境。流程：对原始 3D 点云做粗粒度 channel-based 地面分割；构造四类 drivability 估计——**Channel**（相邻通道/局部几何坡度）、**Layer**（ring/layer 曲率，非可行驶提案）、**Angular**（非局部极坐标角向几何，空间滤波/插值补洞）、**Intensity**（非参数动态强度分析）——每种输出可行驶概率与 confidence map（距离/密度/偏差/几何逻辑关系）；用 **Linear Opinion Pool** 加权融合；LiDAR occupancy 与融合 drivability 通过 **Dempster-Shafer Theory (DST)** 合成 **DDOG** 质量网格，假说为 Occupied / Free-Drivable / Free-Non-Drivable / Unknown；粒子 **Dynamic Occupancy Grid (DOG)** 时序预测-更新处理运动障碍；局部 50×50m 网格（0.1m 分辨率），假设自车始终在道路上；Table 1 固定参数（s=30°、g=0.3m、ε=5m、β=0.5、γ=5、φ=0.5、k=0.25、λ=0.4/0.9、ρ=0.4/0.6、a=0/6°、σ_occ=0.35、δ_driv=0.6、h=0.3/0.7m）。评测：**Waymo Perception Open Dataset** validation 子集 **202 sequences × 200 frames = 40,400 LiDAR frames**，地图 polyline 作为道路边界 GT；主实验用全部 5 个 LiDAR（另有仅顶部 LiDAR 计时）；每帧平均 Precision/Recall/F1/Balanced Accuracy，分全网格与 observed cells（有直接 LiDAR 命中）；对比 **LOGIC**（前作 LiDAR-only）与 **Rangenet++**（Waymo training subset 798 seq × 40 = 31,920 标注帧、80/20 split 训练，再栅格化到 occupancy grid + 时序过滤）；参数敏感性 1,000 组截断正态采样（50 场景，AUC spread ~3%，precision/recall knee ~0.8）；单线程 C++11、Intel Core i9-14900 CPU 64GB RAM 无 GPU、4,000,000 particles。结果（论文，未实测）：**Table 2 全网格 PRE/REC/F1/B-ACC** Rangenet++ 0.767/0.768/0.749/0.795、LOGIC 0.893/0.708/0.777/0.817、**LOGIC+ 0.851/0.762/0.794/0.829**（F1/B-ACC 最高，PRE/REC 单项略低于各自领先者）；**Table 3 observed cells** Rangenet++ 0.763/0.807/0.771/0.771、LOGIC 0.901/0.785/0.832/0.834、**LOGIC+ 0.881/0.833/0.851/0.845**；**Table 4 隔离消融** CHAN 0.791/0.772/0.766/0.802、CHAN+LAYER 0.822/0.742/0.766/0.806、ANG 0.825/0.712/0.747/0.783、INT 0.772/0.756/0.750/0.793、LOGIC+ 0.851/0.762/0.794/0.829；**Table 5 逐项去除** w/o CHAN 0.759/0.800/0.767/0.803、w/o LAYER 0.756/0.827/0.777/0.811、w/o ANG 0.730/0.842/0.768/0.804、w/o INT 0.820/0.781/0.788/0.822、LOGIC+ 0.851/0.762/0.794/0.829（缺 Channel 降幅最大，缺 Intensity 最小）；**Table 6 CPU 时间/F1**（R/Ls/GS/DC/DDOG/All ms/F1）：0.1m/5 LiDAR 2.066/43.582/454.730/**500.380**/.794；0.2m/5 2.075/26.907/422.050/451.030/.777；0.1m/1 top 1.861/38.910/370.300/411.080/.770；0.2m/1 1.874/25.421/353.221/380.511/.760（DDOG 占 353–455ms 主导，未实时）；定性 Waymo 雨/上下坡/遮挡/运动车尾迹与 nuScenes 单 32 层 LiDAR 3 场景（仅定性，低密度导致更多 unknown）。局限：假设自车总在道路上；非学习固定参数；50×50m 局部网格；单线程 C++11 380–500ms/帧（未实时无 GPU）；**无公开代码/权重/数据**；Waymo 仅定量验证、nuScenes 定性；未来工作相机/低精地图/向量化/实时/实车。**S7/S5 LiDAR 可行驶区域/自由空间占据感知 watchlist**（非 planner/CARLA0.9.16 闭环/S7 fixed-rig 6V+70m LiDAR+5 radar/S5 教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。  

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **LOGIC+: LiDAR-Only Geometric-Intensity Confidence Grids for Drivable Area Estimation** |
| arXiv/发表 | **2612.24727v1**（2026-12-15；cs.RO/cs.CV；19 页/6 表/32 图；paper **CC BY 4.0**）；**IEEE Open Journal of Intelligent Transportation Systems, vol. 7, pp. 728–745, 2026**，DOI **10.1109/OJITS.2026.3670457**（published 4 March 2026；arXiv 仅格式差异） |
| 作者/单位 | Juan Luis Hortelano、Víctor Jiménez-Bermejo、Jorge Villagra（Universidad Politécnica de Madrid – CSIC, Centre for Automation and Robotics (CAR), Arganda del Rey, Madrid, Spain） |
| 代码/数据 | **paper-only**：无代码/数据/项目 URL；GitHub 检索 0 匹配（2026-12-16）；论文称单线程 C++11 实现但未发布；无权重；Waymo/nuScenes 未下载；snapshot 4 元数据文件 |
| 依赖/评测 | 单线程 C++11、i9-14900 CPU 64GB RAM 无 GPU、4,000,000 particles；Waymo Perception Open Dataset validation 202 seq × 200 = 40,400 LiDAR frames；Waymo training 798 seq × 40 = 31,920 帧用于 Rangenet++ 基线；nuScenes 定性；无本地运行 |

---

## 2. 方法/结果（论文，未实测）

- **方法/协议**：见上（粗粒度 channel ground segmentation；Channel/Layer/Angular/Intensity 四类 drivability+confidence；Linear Opinion Pool；occupancy+drivability 经 DST 合成 DDOG 四假说；DOG 粒子时序滤波；固定 Table 1 参数；Waymo 40,400 帧全网格/observed 两视角；LOGIC/Rangenet++ 基线；1,000 组参数敏感性；隔离/去除消融；CPU timing；nuScenes 定性）。
- **结果表**：

| 结果（论文，未实测） | 数值/内容 | 说明 |
|---|---|---|
| Table 2 全网格 PRE/REC/F1/B-ACC | Rangenet++ 0.767/0.768/0.749/0.795；LOGIC 0.893/0.708/0.777/0.817；**LOGIC+ 0.851/0.762/0.794/0.829** | LOGIC+ F1/B-ACC 最高；PRE/REC 单项略低于领先者 |
| Table 3 observed cells | Rangenet++ 0.763/0.807/0.771/0.771；LOGIC 0.901/0.785/0.832/0.834；**LOGIC+ 0.881/0.833/0.851/0.845** | 仅直接 LiDAR 命中格，不累积 |
| Table 4 隔离消融 | CHAN 0.791/0.772/0.766/0.802；CHAN+LAYER 0.822/0.742/0.766/0.806；ANG 0.825/0.712/0.747/0.783；INT 0.772/0.756/0.750/0.793；LOGIC+ 0.851/0.762/0.794/0.829 | 四类融合最佳 |
| Table 5 去除消融 | w/o CHAN .759/.800/.767/.803；w/o LAYER .756/.827/.777/.811；w/o ANG .730/.842/.768/.804；w/o INT .820/.781/.788/.822；LOGIC+ .851/.762/.794/.829 | 缺 Channel 最差，缺 Intensity 影响最小 |
| Table 6 CPU timing/F1 | 0.1m/5：GS 2.066、DC 43.582、DDOG 454.730、All 500.380ms、F1 .794；0.2m/5：451.030ms/.777；0.1m/1：411.080ms/.770；0.2m/1：380.511ms/.760 | i9-14900 单线程 C++11 无 GPU、4M particles；DDOG 主导，未实时 |
| 参数敏感性/定性 | 1,000 组参数采样（50 场景）AUC spread ~3%，knee ~0.8；Waymo 雨/坡/遮挡/运动车尾迹；nuScenes 3 场景定性 | 无统计显著性检验；nuScenes 仅定性 |
| 局限/可用性 | 自车总在道路上假设；50×50m 局部网格；非学习固定参数；380–500ms/帧未实时；**无代码/权重/数据**；Waymo 定量+nuScenes 定性 | paper-only；非 CARLA/fixed-rig/S5 |

---

## 3. 代码级审计/许可/边界

1. **可用性/许可**：无 GitHub repo/代码/数据/项目 URL（arXiv abs/HTML/PDF 与 GitHub 搜索 0 匹配 2026-12-16）；论文称单线程 C++11 实现但未发布；snapshot 仅 4 元数据文件；`test_logicplus_contract.py` 通过；paper **CC BY 4.0**（期刊 open access + PDF footer）；外部 Waymo/nuScenes/Rangenet++/LOGIC 条款独立；无权重/数据下载；无 C++/GPU/CARLA 本地运行。
2. **代码级边界**：无法 AST/运行/复现；Waymo validation 40,400 帧定量结果和 nuScenes 定性为论文报告；表 6 时间仅 i9-14900 单线程 CPU 数据，不能当 S7 实时性证据；无 S7 70m LiDAR 适配/6V/radar/CARLA 0.9.16/B2D 接口。
3. **边界**：LiDAR-only 可行驶区域/占据感知方法，非规划器/控制器/6×2 动作；假设自车在道路内、50×50m 局部网格；非学习固定参数，规模/实时性未证明；未来工作明确列相机/低精地图/向量化/实车。

---

## 4. 对 S7/S5 的判断

**S7/S5：LiDAR drivable-area/free-space occupancy perception watchlist，不是部署候选/教师。**
- 可借鉴：① 四类互补 drivability（局部几何 Channel、Layer 曲率、非局部 Angular、非参数 Intensity）及 confidence map；② Linear Opinion Pool 置信加权融合与 DST 四假说（Occupied/Free-Drivable/Free-Non-Drivable/Unknown）表达未知/冲突/占用；③ DOG 粒子时序滤波处理动态障碍；④ 无训练/无逐场景调参的 LiDAR drivable-area 基线及 observed-cell 评价视角；⑤ 明确单线程 CPU 380–500ms 非实时、假设自车在道路、无代码可复现。
- 不可直接用于 S7/S5：paper-only 无代码/权重；Waymo 5 LiDAR/top LiDAR，非 CARLA0.9.16/B2D/S7 fixed-rig 6V+1×70m LiDAR+5 radar；仅感知/占据非 planner/6×2/控制；无 S5 work-zone/LEAD；**不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 5. CPU-only 校验

`experiments/ad_models/test_logicplus_contract.py` 已运行通过（纯 CPU 读 snapshot/论文/元数据，无代码/GPU/CARLA/数据集）：

```text
OK: LOGIC+ paper-only metadata/license contract check (CPU only).
  arXiv 2612.24727v1 (2026-12-15, cs.RO/cs.CV, 19 pages/6 tables/32 figures; CC BY 4.0; published IEEE OJITS vol.7 pp.728-745 2026, DOI 10.1109/OJITS.2026.3670457, published 4 March 2026; UPM-CSIC CAR, Madrid; arXiv formatting-only differs)
  paper-only: no code/data/project URL in arXiv abs/HTML/PDF; GitHub searches 0 on 2026-12-16; single-threaded C++11 implementation not released; snapshot 4 metadata files; no weights/data; no GPU/CARLA
  method: LiDAR-only non-learning drivable area; channel-based ground segmentation; Channel/Layer/Angular/Intensity drivability with confidence maps; Linear Opinion Pool fusion + Dempster-Shafer occupancy + Dynamic Drivable Occupancy Grid particle temporal filtering; assumed ego always on road; Waymo validation 202 seq x 200=40,400 frames; fixed Table 1 params; 1,000-sample sensitivity AUC spread ~3%
  results (paper): Table2 all cells Rangenet++0.767/0.768/0.749/0.795, LOGIC0.893/0.708/0.777/0.817, LOGIC+0.851/0.762/0.794/0.829; Table3 observed LOGIC+0.881/0.833/0.851/0.845; Table4 isolated CHAN F1 0.766/ANG 0.747/INT 0.750 vs LOGIC+0.794; Table5 subtractive w/o CHAN 0.767/w/o INT 0.788; Table6 0.1m/5 LiDAR GS2.066 DC43.582 DDOG454.730 All500.380ms F1 0.794, top-only All411.080ms F1 0.770 on i9-14900 CPU no GPU 4M particles
  caveats assumes ego on road/50x50m local grid/non-learning/single-thread C++11 380-500ms not real-time; no code/weights; Waymo quantitative+nuScenes qualitative; not AD planner/CARLA0.9.16 closed-loop/S7 fixed-rig6V/S5 work-zone/LEAD; LiDAR drivable-area/free-space perception watchlist; not S7/S5; 未实测
```

事实文件：`repos/ad_models/logicplus/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.24727v1、cs.RO/cs.CV、19 页/6 表/32 图、CC BY4.0、IEEE OJITS 2026 vol.7 pp.728–745 DOI 10.1109/OJITS.2026.3670457、作者/单位；
- 无代码/数据/项目 URL，GitHub 检索 0 匹配，snapshot 4 元数据文件，无权重/数据；
- 方法/结果/消融/时间/局限与无 CARLA/S7/S5 边界。

### 没证明

- C++11 代码可复现、Waymo/nuScenes 下载与 40,400 帧结果/消融/参数敏感性/时间复现、S7 70m LiDAR 适配、GPU/CARLA/S7/S5 集成；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.24727>
- <https://doi.org/10.1109/OJITS.2026.3670457>
- `repos/ad_models/logicplus/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_logicplus_contract.py`
