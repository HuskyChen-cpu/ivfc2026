# BATPriors：行为感知轨迹先验的端到端规划（NAVSIM v1 PDMS 92.7 / v2 EPDMS 89.3，超 SparseDriveV2 92.0；paper-only 无代码/权重、非 CARLA/6V/radar/S5，NAVSIM 规划 watchlist）

更新：2026-12-15  
来源：arXiv **2612.13257v1**（2026-12-08，11 页/5 图/3 表；cs.RO；paper **arXiv nonexclusive-distrib 1.0**；无 venue/录用声明）、论文 PDF/abs 审计。**paper-only，无公开 repo/代码/权重/项目链接**（arXiv abs/PDF 未发现；GitHub 标题检索 0 匹配，2026-12-15）；未下载权重/数据；无本地 GPU/NAVSIM 运行，结果均为论文报告（**未实测**）。  
结论先行：BATPriors 针对“每条场景仅一条专家轨迹”导致的行为无关规划病态（确定性回归平均多模态、WTA 需可靠模式分配且监督稀疏/偏置、预计算 anchor 固定 path-speed 模式牺牲场景覆盖/在线选择成本），提出 **VLM 场景条件行为轨迹先验 + 几何感知 BEV 扩散细化 + 内外部混合评分** 的端到端规划框架：Qwen2.5-0.5B（LoRA）+ 冻结 DINOv2/SigLIP 双塔视觉编码器编码多视角观测、ego-motion 与导航指令；9 个行为查询（3 横向 × 3 纵向速度策略；纵向阈值对应 4 秒内 ±0.5 m/s² 匀加速偏移，横向阈值由训练轨迹 |lateral offset|<1m 子集均值±2σ 估计）分别对多层 VLM 隐特征 cross-attend，时间解码器相对恒速参考轨迹预测纵向/横向/航向残差，产生行为条件轨迹先验（训练时仅匹配专家行为标签的分支受监督，0.5 L_res+0.5 L_abs）；随后对每个先验采样 G 个高斯噪声候选，用时间步条件扩散残差预测器细化，并在 8 个未来 waypoint 沿车体对齐矩形（ego 尺寸+clearance）在 BEV 网格上 masked average pooling 采样局部特征（Nw=8，waypoint softmax 权重残差融合），训练组按 correction ratio ρ_j、k_j=round(T(1−ρ_j)) 监督；最终内部评分头（仿 DriveSuprim：DAC/NC/Comfort/TTC 用 BCE，EP 用 pairwise margin ranking）与冻结外部评分器 [14]《Driving on registers》分别归一化后等权融合选最高分轨迹。三阶段训练（① LoRA 微调 Qwen2.5-0.5B，冻结 DINOv2/SigLIP，轨迹监督训练行为查询；② 冻结 BEV encoder，用行为先验训练扩散生成器；③ 替换预测头为评分头并训练内部评分器），4×NVIDIA RTX A6000。结果（NAVSIM navtest，论文，未复现）：**NAVSIM v1 PDMS 92.7**（NC 98.9/DAC 99.1/TTC 96.5/C 99.7/EP 87.7），Table1 最高 PDMS，超 DiffusionDriveV2 91.2（+1.5）、ManeuverFlow 90.6（+2.1）、**SparseDriveV2 92.0（+0.7）**，DAC 并列最高；但 EP 87.7 低于 SparseDriveV2 88.6/iPad 88.0/LatentVLA 88.2，Comfort 99.7 低于满分项；**NAVSIM v2 EPDMS 89.3**（NC 98.9/DAC 99.0/DDC 98.8/TLC 100.0/EP 90.4/TTC 98.5/LK 94.1/HC 97.6/EC 65.7），Table2 最高 EPDMS，超 EponaV2 88.9（+0.4）、DiffusionDrive 88.2（+1.1）、DiffusionDriveV2 87.5（+1.8），NC/DAC/TLC/EP/TTC 第一；但 LK 94.1、EC 65.7 明显低于多数条目，DDC 98.8 低于 99.2–99.6 同行；消融：无细化时 clustered anchors 83.7 / free queries 88.5 / behavior-mode queries 89.0 PDMS，经几何细化 +5.8/+3.9/+3.7，geometry-aware sampling 92.4→92.7；选择器 internal only 92.0、external only 91.4、hybrid 92.7。**审计/边界**：**无代码/权重/项目链接**；无 venue；论文未单列 Limitations；NAVSIM v1/v2 **非反应式**（他车不响应 ego 计划，4 秒 2Hz 轨迹），**非 CARLA 0.9.x/Bench2Drive 闭环**，非 S7 fixed-rig 6V 1600×900+LiDAR/radar，无雷达/传感器融合；依赖 Qwen2.5-0.5B、DINOv2、SigLIP、LoRA、NAVSIM v1/v2 数据、外部评分器 [14] 与 DriveSuprim 目标；4×A6000 三阶段训练，未报告训练时长/epoch/数据划分规模；**中间轨迹先验的规划 SOTA 研究 watchlist**（可作为 SparseDriveV2 条件路线的对照设计参考，但无代码权重、非 CARLA/6V/radar、无 S5，不改 S7 6V 顺序/SafeDriveVLA fallback）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **BATPriors: Learning Behavior-Aware Trajectory Priors for End-to-End Autonomous Driving** |
| arXiv/状态 | **2612.13257v1**（2026-12-08；11 页/5 图/3 表；cs.RO）；paper **arXiv nonexclusive-distrib 1.0**；无 venue/录用声明 |
| 作者/单位 | Haojie Gui（重庆大学）、Kai Yang（清华大学）、Yuansheng Lian（清华大学）、Anyou Wang（清华大学）、Ning Deng（清华大学）、Mengchi Cai（清华大学）、Junjie Zhang（重庆大学）、Xiaolin Tang（重庆大学）、Meng Li（清华大学）、Shen Li*（清华大学）；* 通讯 |
| 代码/权重 | **paper-only，无公开 repo/代码/权重/项目链接**（arXiv abs/PDF 未发现；GitHub 标题检索 0 匹配）；无 commit/tree/LICENSE/checkpoint；无本地运行/下载 |
| 许可 | 论文 arXiv nonexclusive-distrib 1.0；无代码/权重许可可审计；Qwen2.5-0.5B/DINOv2/SigLIP/LoRA/NAVSIM v1,v2/外部评分器 "Driving on registers" [14]/DriveSuprim 等上游条款独立 |

---

## 2. 方法/实验/结果

- **9 行为模式**：3 横向 × 3 纵向速度策略；纵向阈值对应 4 秒内 ±0.5 m/s² 匀加速偏移；横向阈值取训练轨迹 |lateral offset|<1m 子集均值上下 2σ；每个模式一个可学习 query b=(b_lat,b_lon)，对多层 VLM 隐特征 cross-attend；时间解码器 D_temp 预测相对恒速参考 P_cv 的纵向/横向/航向残差；训练只监督专家行为标签 b 对应分支 L=0.5L_res(b)+0.5L_abs(b)。
- **几何感知扩散细化**：每行为先验独立采样 G 个高斯噪声候选；去噪每步按候选未来 waypoint 车体对齐矩形（ego 尺寸+clearance）在 BEV 上 N_lon×N_lat 网格 masked average pooling 采特征（8 个 waypoint）；softmax waypoint 权重残差融合 h_BEV=h+φ_o(Σ a_l v_l)；时间步条件残差头输出局部位移；训练组 rho_j、k_j=round(T(1-rho_j))，最后一组全残差；0.5 residual+0.5 planar position loss，仅匹配行为分支监督。
- **混合选择器**：内部评分头（candidate slot encoding + 未来 poses 局部 BEV + 与周围 agent/ego 特征 cross-attn；DAC/NC/Comfort/TTC 用 BCE，EP 用 pairwise margin ranking，仿 DriveSuprim）+ 冻结外部评分器 [14]《Driving on registers》（Kirby et al., CVPR 2026）；各自在候选集内归一化后等权融合，取最高分。
- **训练/评测设置**：三阶段（LoRA 微调 Qwen2.5-0.5B、冻结 DINOv2/SigLIP 视觉塔并训练 behavior queries；冻结 BEV encoder 训练扩散生成器；替换预测头为评分头并训练内部评分器）；4×NVIDIA RTX A6000；NAVSIM v1 navtest 12,146 场景，4 秒 2Hz 轨迹，PDMS（NC/DAC/EP/TTC/C）；NAVSIM v2 navtest EPDMS 增加 DDC/TLC/连续项（表列 NC/DAC/DDC/TLC/EP/TTC/LK/HC/EC）。未报告训练时长/epoch/数据划分规模。
- **结果（论文，未复现）**：

| 设置 | 指标 | 对照 |
|---|---:|---|
| NAVSIM v1 navtest | **PDMS 92.7**；NC 98.9/DAC 99.1/TTC 96.5/C 99.7/EP 87.7 | Table1 最高；+1.5 vs DiffusionDriveV2 91.2、+2.1 vs ManeuverFlow 90.6、+0.7 vs SparseDriveV2 92.0；DAC 并列最高；EP 低于 SparseDriveV2 88.6/iPad 88.0/LatentVLA 88.2 |
| NAVSIM v2 navtest | **EPDMS 89.3**；NC 98.9/DAC 99.0/DDC 98.8/TLC 100.0/EP 90.4/TTC 98.5/LK 94.1/HC 97.6/EC 65.7 | Table2 最高；+0.4 vs EponaV2 88.9、+1.1 vs DiffusionDrive 88.2、+1.8 vs DiffusionDriveV2 87.5；NC/DAC/TLC/EP/TTC 第一；LK 94.1/EC 65.7 偏弱 |
| 先验消融（无细化） | clustered anchors 83.7、free queries 88.5、behavior-mode queries 89.0 PDMS | 几何细化 +5.8/+3.9/+3.7；geometry-aware sampling 92.4→92.7 PDMS |
| 选择器消融 | internal only 92.0、external only 91.4、hybrid 92.7 PDMS | hybrid 98.9/99.1/96.5/99.7/87.7 |

- 结论：显式 9 行为先验 + 几何局部 BEV 扩散 + 混合评分在 NAVSIM v1/v2 达 SOTA；但 v2 舒适/车道保持分项弱，且仅在非反应式 NAVSIM 评测。

---

## 3. 代码/许可/审计

1. **paper-only**：arXiv abs/PDF 无代码/权重/项目链接；GitHub 标题检索 0 匹配（2026-12-15）；无 repo/commit/tree/LICENSE/checkpoint；无本地运行/数据下载。
2. **许可/依赖**：论文 arXiv nonexclusive-distrib 1.0；无 BATPriors 代码/权重许可；Qwen2.5-0.5B、DINOv2、SigLIP、LoRA、NAVSIM v1/v2、外部评分器 [14]、DriveSuprim 条款独立；未下载。
3. **S7/S5 边界**：无 venue、无 explicit limitations 章节；NAVSIM v1/v2 非反应式、4 秒 2Hz、无 CARLA 0.9.x/Bench2Drive 闭环、无 S7 fixed-rig 6V 1600×900+LiDAR/radar、无闭环/10Hz 控制契约；4×A6000 三阶段训练；未实测；无 S5 work-zone/LEAD 语义/教师。

---

## 4. 对 S7/S5 的判断

**S7：NAVSIM v1/v2 规划 SOTA 研究 watchlist，不是部署候选。**
- 可借鉴：① 行为感知先验（3 横向×3 纵向）避免 anchor 固定 path-speed 与 WTA 模式分配问题；② 几何感知 BEV 局部采样扩散细化；③ 内外部混合评分；④ 在 NAVSIM v1 Table1 以 92.7 PDMS 超过 SparseDriveV2 92.0（+0.7），可作为 **SparseDriveV2 条件路线**（权重许可未明）的对照/替代设计 watchlist。
- 不可直接用于 S7：paper-only 无代码/权重/项目链接；仅 NAVSIM 非反应式开环；无 CARLA 0.9.x/Bench2Drive 闭环、无 S7 fixed-rig 6V 1600×900+LiDAR/radar、无雷达/10Hz/输出控制接口；4×A6000 训练；论文未单列 Limitations；**不改 AlignDrive→SparseDriveV2→HiP-AD 顺序或 SafeDriveVLA fallback**。
- **S5**：无 S5 work-zone/LEAD 场景语义/教师证据。

---

## 5. CPU-only 校验

`experiments/ad_models/test_batpriors_contract.py` 已运行通过（读 snapshot/论文事实，CPU only，无 GPU/CARLA/NAVSIM/权重）：

```text
OK: BATPriors paper/license/contract check (CPU only).
  arXiv 2612.13257v1 (2026-12-08, 11 pages/5 figures/3 tables, cs.RO; arXiv nonexclusive-distrib 1.0; no venue; Chongqing Univ/Tsinghua)
  paper-only: no public code/weights/project URL; GitHub title search 0 matches; 4x RTX A6000; 3-stage training
  Qwen2.5-0.5B LoRA + frozen DINOv2/SigLIP multi-layer VLM features -> 9 behavior queries (3 lateral x 3 longitudinal) -> priors
  geometry-aware BEV diffusion refinement (8 waypoints, vehicle-footprint sampling) + hybrid internal/external scorer (Driving on registers [14])
  NAVSIM v1 navtest PDMS 92.7 (NC98.9/DAC99.1/TTC96.5/C99.7/EP87.7); +0.7 vs SparseDriveV2 92.0; +1.5 vs DiffusionDriveV2 91.2
  NAVSIM v2 navtest EPDMS 89.3 (NC98.9/DAC99.0/DDC98.8/TLC100.0/EP90.4/TTC98.5/LK94.1/HC97.6/EC65.7); +0.4 vs EponaV2 88.9
  NAVSIM v1/v2 non-reactive only; no CARLA/6V/radar/LiDAR/S5; planning SOTA watchlist; 未实测
```

事实文件：`repos/ad_models/batpriors/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.13257v1、11 页/5 图/3 表、cs.RO、无 venue、10 作者/重庆大学+清华大学、paper arXiv nonexclusive-distrib 1.0；
- paper-only 无代码/权重/项目链接（GitHub 标题检索 0 匹配）；
- 9 行为先验、几何感知 BEV 扩散细化、内部+外部混合评分与三阶段训练；NAVSIM v1 92.7 PDMS / v2 89.3 EPDMS 及消融细节；
- 无 CARLA/6V/radar/LiDAR/S5、无代码权重、无本地运行的边界。

### 没证明

- 代码/权重/训练/评测可复现性与许可；4×A6000 训练成本与数据划分；CARLA/Bench2Drive 闭环、S7 fixed-rig 6V+radar、SafeDriveVLA 或 S5 迁移；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.13257>
- <https://arxiv.org/pdf/2612.13257>
- `repos/ad_models/batpriors/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_batpriors_contract.py`
