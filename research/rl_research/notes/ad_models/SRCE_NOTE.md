# SRCE：面向超稀疏 LiDAR 目标检测的传感器相对上下文编码（Measurement 在审 preprint；paper-only 无代码；远距离稀疏 LiDAR 检测 watchlist）

更新：2026-12-16  
来源：arXiv **2612.14576v1**（2026-12-09；36 页/12 表/7 图；cs.CV；paper **arXiv nonexclusive-distrib 1.0**；preprint of manuscript under review at **Measurement**，无录用声明）；作者 Xin Zhao、Kun Jiang、Mengmeng Yang、Diange Yang*（通讯；清华大学 School of Vehicle and Mobility / State Key Laboratory of Intelligent Green Vehicle and Mobility）；**paper-only 无公开 repo/代码/权重/数据**（GitHub 标题检索 0；论文/abs 无代码 URL）；nuScenes/Waymo/STF 数据未下载；无 GPU/CARLA 运行（**未实测**）。  
结论先行：SRCE（**Sensor-Relative Context Encoding**）是**单帧超稀疏 LiDAR 3D 目标检测**的上下文编码方法（感知方法；非规划器/CARLA 环境），针对远距离/部分遮挡目标仅有 1–5 个 LiDAR returns、形状难辨且易与背景 clutter 混淆的问题。核心：用**传感器原点**定义 inward/outward 方向、用**邻近已观测表面**提供局部高度参考，编码 **local support、inward–outward distributions、relative height**（9 个 measurement descriptors）；轻量共享 encoder（9→64→128 MLP，**9,088 可训练参数**）；**conditional residual fusion** 将 measured-input encoder 响应减去 zero-input encoder 响应（最后线性层零初始化，初始残差为 0），由 range 与 cell-count 条件决定在 sparse feature diffusion 之前把残差注入检测特征（插入 FSHNet backbone，保留原检测器/检测 loss）；**不增加额外传感器或时序输入**、不需要 class label。评测：nuScenes 主实验 17,978/5,239/4,913 train/dev/eval frames，十类，40–50 m 且 1–5 retained returns 目标，BEV crop |x|,|y|<51.2 m；五 epochs、batch8、seed666、单帧；阈值在 dev 上按 0.25 FP/class/dev frame 校准（另 0.5/1/2.5/5）后冻结；指标 TP、实测 FP/frame、**自定义 center-distance sparse AP**（匹配 0.5/1/2/4 m，忽略 valid dense/out-of-scope 目标；**不同于官方 nuScenes mAP/NDS 与 Waymo AP/APH**）；主配置单 seed。跨数据集分别训练评估：Waymo 28,845/3,035/8,069 frames（2 类 vehicle/pedestrian，converted LiDAR，effective train 28,426，每 5 帧）与 STF 8,989/2,257/1,745 frames（car/pedestrian，strongest-return cache，camera-left FOV，effective train 7,707）。结果（未实测）：**Table 2 nuScenes 4,913 holdout frames**：**SRCE car TP 841 / FP 0.2559、ped TP 475 / FP 0.5184、十类 sparse mean AP 8.0683%、total FP/frame 2.8852** vs FSHNet car 816/0.2748、ped 428/0.5652、mean AP 7.6607%、total FP 2.4146；SAFDNet 6.7597%、adapted DSVT 3.0596%、CenterPoint 2.5543%、VoxelNeXt 2.4596%；car TP **+3.06%**、ped TP **+10.98%**，FP/frame 0.2748→0.2559、0.5652→0.5184，mean AP **+0.4076 pp**。但类/工作点有 caveat：ped sparse AP 37.9301→40.0240%，car sparse AP 28.6412→**28.5320%**（未随置信度范围提升）；总十类 FP/frame 2.4146→**2.8852**；五个 dev FP 预算下 car/ped 检测增加且实测 FP 更少（budget1.0 car TP1485→1609、ped637→676）；IoU0.7 40–50 m car TP90→115（FP0.2738→0.2996）、ped11→22（FP0.6037→0.5671）；truck TP6→13、barrier0→17；稀疏 bus 两者均漏检。**Table 5 参数匹配控制**：nuScenes ped 无 measured context TP466/FP0.5677/AP36.9411 vs SRCE 475/0.5184/AP40.0240；car control 917/0.2353/AP28.5065 vs SRCE 841/0.2559/AP28.5320（car 增益部分来自参数化，ped 更直接支持 measured context）。**Table 7 跨数据集**：STF car FSHNet21/0.2573/AP10.5408→SRCE23/0.2521/6.8393，ped8/0.2355/19.5366→8/0.2441/20.3496；Waymo car57/0.2928/0.0000→73/0.3118/0.0290，ped31/0.1951/0.3910→36/0.1918/0.6721；IoU0.7 Waymo 两类均检测 0 个 1–5-return 目标；STF 天气子组样本极小。成本/局限：+9,088 params 且运行时开销（附录 forward-time；参数表列 total 13,053,550）；主十类配置单 seed、five-epoch 单帧预算、自定义 sparse AP、跨数据集稀疏子集小、无下游规划/车辆响应评估、天气/遮挡下 context 可能不可靠。边界：paper-only 无代码/权重/数据；感知-only、非 planner/CARLA0.9.16 闭环/S7 fixed-rig6V 1600×900+1LiDAR+5radar/S5 work-zone/LEAD；无 6×2 waypoint。**S7/S5 远距离稀疏 LiDAR 感知 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **SRCE: Sensor-Relative Context Encoding for Ultra-Sparse LiDAR Object Detection** |
| arXiv/状态 | **2612.14576v1**（2026-12-09；36页/12表/7图；cs.CV；paper **arXiv nonexclusive-distrib 1.0**；preprint of manuscript under review at Measurement，无录用声明） |
| 作者/单位 | Xin Zhao、Kun Jiang、Mengmeng Yang、Diange Yang*（清华大学 School of Vehicle and Mobility / State Key Laboratory of Intelligent Green Vehicle and Mobility） |
| 代码/数据 | **paper-only 无公开 repo/代码/权重/数据**（GitHub 标题检索 0；论文/abs 无代码 URL）；nuScenes/Waymo/STF 未下载；snapshot 仅 4 元数据文件 |
| 依赖 | nuScenes/Waymo/STF LiDAR 数据；FSHNet sparse detector；单帧五 epochs 训练（主配置单 seed）；无本地数据/GPU |

---

## 2. 方法/结果（论文，未实测）

- **方法**：见上（sensor origin + nearby observed surface 几何参考；local support/inward-outward/relative height 9 descriptors；共享 9→64→128 encoder 9,088 params；conditional residual fusion 零初始化；range/cell-count 条件注入 FSHNet sparse diffusion 前；无额外传感器/时序/类别标签）。
- **结果表**：

| 结果（论文，未实测） | 数值 | 说明 |
|---|---|---|
| Table 2 nuScenes（4,913 holdout, 40–50 m 1–5 returns） | **SRCE car 841/0.2559、ped 475/0.5184、mean AP 8.0683%、total FP/frame 2.8852** vs FSHNet car 816/0.2748、ped 428/0.5652、mean AP 7.6607%、total FP 2.4146 | car TP+3.06%、ped TP+10.98%；FP/frame 0.2748→0.2559、0.5652→0.5184；mean AP+0.4076pp；SAFDNet6.7597/adapted DSVT3.0596/CenterPoint2.5543/VoxelNeXt2.4596；car TP/FP per frame，ped TP/FP per frame |
| 类/工作点 caveat | ped sparse AP 37.9301→40.0240%；car sparse AP 28.6412→28.5320%；total ten-class FP/frame 2.4146→2.8852 | car AP 略降、总 FP 升（其他类）；五 dev FP budgets 0.25/0.5/1/2.5/5 car/ped 检测增且实测 FP 更少；budget1.0 car1485→1609、ped637→676；IoU0.7 40–50 m car90→115（FP0.2738→0.2996）、ped11→22（FP0.6037→0.5671）；truck6→13、barrier0→17；稀疏 bus 两者漏检 |
| Table 5 参数匹配控制 | nuScenes ped 无 measured context 466/0.5677/AP36.9411 → SRCE 475/0.5184/AP40.0240；car control 917/0.2353/AP28.5065 → SRCE 841/0.2559/AP28.5320 | ped 更直接支持 measured context；car 增益部分来自参数化 |
| Table 7 跨数据集 | STF car FSHNet 21/0.2573/AP10.5408→SRCE 23/0.2521/6.8393；STF ped 8/0.2355/19.5366→8/0.2441/20.3496；Waymo car 57/0.2928/0.0000→73/0.3118/0.0290；Waymo ped 31/0.1951/0.3910→36/0.1918/0.6721 | IoU0.7 Waymo 两类 1–5-return 目标检测均为 0；STF 天气子组极小（light fog+snow ped 1 vs3；snow-only 退化；rain 仅 4 sparse vehicles/3 pedestrians）；单帧五 epoch；无定量下游规划评估 |

- **成本/局限**：仅加 9,088 trainable params、无额外传感器/时序输入，但 runtime 仍高于参数存储（附录 forward-time；total params 13,053,550）；主十类配置 single seed；自定义 sparse AP 非官方 nuScenes mAP/NDS 或 Waymo AP/APH；单帧 5-epoch 预算；跨数据集稀疏子集小；no downstream vehicle response；weather/occlusion 下 context 可能不可靠。

---

## 3. 代码级审计/许可/边界

1. **可用性**：paper-only；GitHub 标题检索 0；论文/abs 无代码 URL；snapshot 仅 4 元数据文件；`test_srce_contract.py` 静态检查通过；无 GPU/CARLA/数据。
2. **许可**：paper arXiv nonexclusive-distrib 1.0；无代码/数据/权重许可；nuScenes/Waymo/STF 与 FSHNet 上游条款独立且未下载。
3. **边界**：远距离稀疏 LiDAR 3D 目标检测感知方法，非规划器/动作/CARLA 环境；无 S7 fixed-rig6V/S5 work-zone；无本地 GPU/延迟测量。

---

## 4. 对 S7/S5 的判断

**S7/S5：远距离稀疏 LiDAR 检测 watchlist，不是部署候选/教师。**
- 可借鉴：① 用传感器原点/邻近观测表面构造相对几何上下文（support/inward-outward/relative height）增强 1–5 returns 远距目标；② 轻量 9,088-param shared encoder + 零初始化 conditional residual fusion，不增额外传感器/时序；③ 对 TP/FP/AP 与多 FP 预算工作点的细粒度报告及参数匹配控制；④ 关注 car AP/总 FP/跨数据集天气子集 trade-off。
- 不可直接用于 S7/S5：无代码/权重/数据；感知-only 非 planner/控制/CARLA0.9.16闭环；自定义 sparse AP/单 seed/五 epoch 单帧预算、无官方 mAP/NDS 与下游规划验证；传感器/数据覆盖（nuScenes BEV crop/Waymo converted 5-LiDAR/STF camera-left FOV）与 S7 fixed-rig6V 1600×900+1LiDAR+5radar 不同；car AP 未提升、STF 天气样本小；无 6×2 waypoint；无 S5 work-zone/LEAD；**不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 5. CPU-only 校验

`experiments/ad_models/test_srce_contract.py` 已运行通过（读 snapshot/论文/元数据事实，CPU only，无 GPU/CARLA/nuScenes/Waymo/STF/权重/数据）：

```text
OK: SRCE paper/metadata/license contract check (CPU only).
  arXiv 2612.14576v1 (2026-12-09, 36 pages/12 tables/7 figures, cs.CV; arXiv nonexclusive-distrib 1.0; preprint under review at Measurement; Tsinghua)
  paper-only: no public SRCE repo/code/weights/data (GitHub title search 0; no code URL); no nuScenes/Waymo/STF/GPU/CARLA
  method sensor-origin + nearby-surface relative context (local support/inward-outward/relative height, nine descriptors; 9->64->128 shared encoder 9,088 params; conditional residual fusion before sparse diffusion in FSHNet; no extra sensor/temporal input)
  results nuScenes 4,913 holdout 40-50m 1-5 returns matched 5-epoch batch8 seed666: car TP841/FP0.2559 vs FSHNet816/0.2748 (+3.06%), ped475/0.5184 vs428/0.5652 (+10.98%), mean ten-class sparse AP8.0683 vs7.6607 (+0.4076pp), total FP/frame2.8852 vs2.4146; ped AP37.9301->40.0240, car AP28.6412->28.5320; control ped466/0.5677/36.9411->475/0.5184/40.0240; Waymo/STF mixed
  caveats single-sweep single-seed custom sparse AP not official mAP/NDS; car AP lower/total FP higher/STF weather tiny; no code/weights/data; perception-only LiDAR detection watchlist; not planner/CARLA/S7 fixed-rig6V/S5; 未实测
```

事实文件：`repos/ad_models/srce/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.14576v1、36页/12表/7图、Measurement 在审 preprint、arXiv nonexclusive-distrib 1.0、作者/单位；
- paper-only 无 repo/代码/权重/数据（GitHub 检索 0）；
- SRCE 方法、Table 2/5/7 数值/caveat/跨数据集/成本/局限与无 CARLA/S7/S5 边界。

### 没证明

- SRCE 代码/权重复现、nuScenes/Waymo/STF 数据训练推理、FP/AP/延迟复现、下游规划收益、S7/S5 迁移；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.14576>
- `repos/ad_models/srce/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_srce_contract.py`
