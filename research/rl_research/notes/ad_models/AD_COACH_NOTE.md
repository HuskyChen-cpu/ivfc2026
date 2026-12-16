# 自动驾驶作为 Physical AI 教练：高性能驾驶具身学习试点（Toyota Research Institute；IEEE SMC 2026；N=8 human-subject paper-only；human-factors watchlist）

更新：2026-12-16  
来源：arXiv **2612.14212v1**（2026-12-09；7 页/10 图/2 表；cs.HC 主类/cs.RO；paper **arXiv nonexclusive-distrib 1.0** + ©2026 IEEE personal-use notice；**Published in 2026 IEEE International Conference on Systems, Man, and Cybernetics (SMC 2026)**，accepted manuscript，DOI **10.1109/SMC63593.2026.11788824**）；作者 Makoto Suminaka§、Hiroshi Yasuda§（共同一作）、Jonathan Y. Goh、Michael Thompson、John Subosits（Toyota Research Institute, Los Altos, CA）；**paper-only 无公开 repo/代码/权重/数据**（GitHub 标题检索 0；论文/abs 无代码/数据 URL；human-subject/车辆数据未发布）；无 GPU/CARLA/车辆运行（**未实测**）。  
结论先行：本文是**“自动驾驶系统作为具身教学代理（physical AI coach）”的人类受试试点研究**（human-factors/驾驶技能学习；非 AD 规划器/环境，非 CARLA）。问题：在轮胎摩擦极限附近的高性能驾驶需要精确控制输入与对身体加速度/载荷转移的感知，这在真实环境外难以获得；研究 AD 系统能否通过提供身体经验的演示充当教学代理。实验平台：改装自动驾驶 Toyota GR Yaris（200 Hz OxTS RT3003 RTK-GPS/IMU；Intel Xeon E-2278GE RAVE ATC8110-F 运行非线性 MPC；dSPACE MicroAutoBox II；single-track Fiala Brush 轮胎模型近摩擦极限；离线预计算时间最优轨迹 **26.8 s** benchmark）；Fuji Speedway skidpad 封闭赛道，3 段：S1 0–165 m（直道+收缩半径弯）、S2 165–330 m（高速扫弯）、S3 330–494 m（低速紧弯）。被试：**N=8（每组 4 人）**，汽车行业男性、中等驾驶技能（均非职业赛车/常规赛车运动）；被试间设计：**Target** 组在驾驶座体验 10 分钟 AD ride-along（5 圈、休息、5 圈）；**Control** 组观看相同时长的 AD 视频；流程：10 分钟熟悉、初始评估正/反向各 5 圈、观察学习、立即评估 5 圈、≥30 分钟休息、保留 5 圈 + 反向赛道迁移 5 圈、NASA-TLX 与 Acceptance Scale 问卷；仅报告均值/标准差描述性结果，**不做推断统计**（试点样本不足）。结果（未实测；均描述性趋势，不可声称统计显著）：**Gap Closing Rate**（相对 26.8 s 最优圈速的差距缩小百分比）立即评估 Target **M=11.95% SD=12.94** vs Control M=3.27% SD=20.25；保留阶段 Target **M=16.43% SD=19.70** vs Control M=8.21% SD=23.21；反向赛道迁移 Target **M=20.79% SD=15.50** vs Control M=12.98% SD=19.09。车辆控制适应：S1 平均速度增幅 Target M=0.32 SD=0.60 vs Control M=0.26 SD=0.38；S1 峰值横向加速度（99百分位绝对加速度）Target M=0.42 SD=0.67 vs Control M=0.06 SD=0.30；S2/S3 无显著差异；轨迹 G-weighted RMSE vs 初始（探索）评估 Target1.61 SD0.35 vs Control0.86 SD0.11、保留 Target1.88 SD0.39 vs Control0.90 SD0.20；相对 AD 参考轨迹收敛评估 Target1.71 SD0.17 vs Control2.04 SD0.15、保留 Target2.06 SD0.45 vs Control2.10 SD0.34（提示暂时适应而非内化）；制动曲线 Target 转为高强度尖峰并在 300/400 m 与 AD 接近，Control 仍宽峰低峰。主观：NASA-TLX 总体负荷 Target12.71±2.07 vs Control9.79±3.03；Physical Demand17.25±1.71 vs5.00±8.00；Mental13.75±4.57 vs16.50±3.11；Temporal12.00±5.16 vs7.50±5.26；Performance9.25±6.34 vs9.00±3.37；Effort16.50±2.65 vs15.00±2.58；Frustration7.50±3.00 vs5.75±2.99；Acceptance Satisfaction Target1.44±0.52 vs Control0.44±0.43、Usefulness1.35±0.55 vs1.25±0.30。开放式主题：身体负荷/G力作为信息反馈、理想赛车线、稳定可重复 AD 演示、驾驶座视角/光流。局限：N=8 试点不做统计推断；全男性中等技能（缺专业/多样人群）、保留仅约 30 分钟非数天/月；封闭赛道/高性能手动驾驶教育语境；无代码/数据/权重。边界：human-factors/AD 教学试点，非 AD 模型/规划器/传感器/动作/CARLA0.9.16 闭环/S7 fixed-rig6V/S5 work-zone/LEAD；无 6×2 waypoint。**S7/S5 human-factors/AD-as-teaching-agent watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Autonomous Driving as Physical AI Coach for High-Performance Driving** |
| arXiv/状态 | **2612.14212v1**（2026-12-09；7页/10图/2表；cs.HC 主类/cs.RO；paper **arXiv nonexclusive-distrib 1.0** + ©2026 IEEE personal-use notice；**Published in 2026 IEEE SMC 2026, accepted manuscript, DOI 10.1109/SMC63593.2026.11788824**） |
| 作者/单位 | Makoto Suminaka§、Hiroshi Yasuda§（共同一作）、Jonathan Y. Goh、Michael Thompson、John Subosits（Toyota Research Institute, Los Altos, CA, USA） |
| 代码/数据 | **paper-only 无公开 repo/代码/权重/数据**（GitHub 标题检索 0；无代码/数据 URL）；human-subject/车辆数据未发布；snapshot 仅 4 元数据文件 |
| 依赖 | Toyota GR Yaris AD race car（OxTS RT3003 200Hz、RAVE ATC8110-F Intel Xeon E-2278GE、dSPACE MicroAutoBox II、非线性 MPC single-track Fiala Brush tire）、Fuji Speedway skidpad 封闭赛道；N=8 人类被试；无本地环境 |

---

## 2. 方法/结果（论文，未实测）

- **方法/流程**：见上（N=8 组间，Target 10 分钟 AD 驾驶座体验 5 圈+休息+5 圈 vs Control 视频；初始评估/立即评估/保留/反向迁移各 5 圈；26.8s benchmark；仅描述统计）。
- **结果表**：

| 结果（论文，未实测） | 数值（Target vs Control） | 说明 |
|---|---|---|
| Gap Closing Rate 立即评估 | **11.95%±12.94 vs 3.27%±20.25** | 相对 26.8s 最优圈速差距缩小；描述性趋势 |
| Gap Closing Rate 保留/反向迁移 | 保留 **16.43%±19.70 vs 8.21%±23.21**；反向 **20.79%±15.50 vs 12.98%±19.09** | 仅约 30 分钟休息；无统计显著性检验 |
| S1 速度/峰值横向加速度变化 | 平均速度 +0.32±0.60 vs +0.26±0.38；峰值|a| +0.42±0.67 vs +0.06±0.30 | S2/S3 无有意义差异；利用更多速度/横向加速度 |
| 轨迹适应/收敛（G-weighted RMSE） | 探索 vs 初始：评估 1.61±0.35 vs 0.86±0.11；保留 1.88±0.39 vs 0.90±0.20。收敛 vs AD 参考：评估 1.71±0.17 vs 2.04±0.15；保留 2.06±0.45 vs 2.10±0.34 | Target 更大行为探索/评估期靠近 AD，但保留期趋同消失（暂时适应非内化）；制动 Target 更尖锐 AD-like（300/400m） |
| 主观 NASA-TLX/验收 | 总体负荷 **12.71±2.07 vs 9.79±3.03**；Physical Demand **17.25±1.71 vs 5.00±8.00**；Mental13.75±4.57 vs16.50±3.11；Temporal12.00±5.16 vs7.50±5.26；Performance9.25±6.34 vs9.00±3.37；Effort16.50±2.65 vs15.00±2.58；Frustration7.50±3.00 vs5.75±2.99；Satisfaction **1.44±0.52 vs 0.44±0.43**；Usefulness1.35±0.55 vs1.25±0.30 | 开放式主题：G力/身体负荷信息反馈、理想赛车线、稳定可重复AD演示、驾驶座视角/光流 |
| 局限 | N=8 试点不做推断统计/不作显著性声明；全男性中等技能行业被试；保留仅约30分钟；单封闭赛道/高性能手动驾驶教育 | 无代码/数据/权重；无真实道路日常驾驶/自动驾驶栈验证 |

---

## 3. 代码级审计/许可/边界

1. **可用性**：paper-only；GitHub 标题检索 0；论文/abs 无代码/数据 URL；snapshot 仅 4 元数据文件；`test_ad_coach_contract.py` 静态检查通过；无 GPU/CARLA/车辆数据。
2. **许可**：paper arXiv nonexclusive-distrib 1.0 + ©2026 IEEE personal-use notice；无代码/数据/权重许可；车辆/被试数据未发布。
3. **边界**：human-factors 示范/学习试点（AD作为教学代理），非规划器/动作策略/CARLA 环境；无 6×2 waypoint；无 S7 fixed-rig6V/S5 work-zone；无本地 GPU/实车测试。

---

## 4. 对 S7/S5 的判断

**S7/S5：human-factors/AD-as-teaching-agent watchlist，不是部署候选/教师。**
- 可借鉴：① 把 AD 系统作为可重复、稳定、具身示范（ride-along/驾驶座视角/光流/G力体验）用于人类技能学习而非仅视觉视频；② 评估技能获得/短期保留/反向迁移/行为探索 vs 轨迹模仿分离；③ 同时报告 NASA-TLX 身体/认知负荷与 Acceptance；④ 明确试点方法学边界（小样本、无推断统计、被试单一、保留时间短）。
- 不可直接用于 S7/S5：无代码/数据/权重；human-factors 试点非 AD 规划器/控制/CARLA0.9.16闭环；N=8 全男性中等技能、短保留、封闭赛道/实车赛车平台不可复现；无 6×2 waypoint；无 S5 work-zone/LEAD；**不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 5. CPU-only 校验

`experiments/ad_models/test_ad_coach_contract.py` 已运行通过（读 snapshot/论文/元数据事实，CPU only，无 GPU/CARLA/车辆/权重/数据）：

```text
OK: AD as Physical AI Coach paper/metadata/license contract check (CPU only).
  arXiv 2612.14212v1 (2026-12-09, 7 pages/10 figures/2 tables, cs.HC/cs.RO; arXiv nonexclusive-distrib 1.0 + ©2026 IEEE; IEEE SMC 2026 DOI 10.1109/SMC63593.2026.11788824; Toyota Research Institute)
  paper-only: no public AD Coach repo/code/weights/data (GitHub title search 0; no code/data URL); N=8 human-subject pilot not released; no GPU/CARLA
  method Toyota GR Yaris AD race car nonlinear MPC Fiala tire near limits, Fuji Speedway skidpad 26.8s benchmark, N=8 (4/group) males intermediate skill, Target 10-min AD ride-along vs Control video, no inferential stats
  results gap closing immediate Eval Target11.95%±12.94 vs Control3.27%±20.25; Retention16.43%±19.70 vs8.21%±23.21; reverse transfer20.79%±15.50 vs12.98%±19.09; S1 peak lat accel+0.42 vs+0.06; trajectory exploration1.61/1.88 vs0.86/0.90; NASA-TLX overall12.71 vs9.79, physical17.25 vs5.00; satisfaction1.44 vs0.44
  caveats N=8 pilot/no statistical significance claims/all male intermediate skill/short retention/closed track; no code/data; human-factors/AD teaching watchlist; not planner/CARLA/S7 fixed-rig6V/S5; 未实测
```

事实文件：`repos/ad_models/ad_coach/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.14212v1、7页/10图/2表、IEEE SMC 2026 DOI、arXiv nonexclusive-distrib 1.0 + IEEE 版权声明、作者/单位；
- paper-only 无 repo/代码/权重/数据（GitHub 检索 0）；
- 试点设计/平台/26.8s benchmark/N=8 分组、Gap Closing Rate/轨迹/制动/NASA-TLX/验收/open-ended 结果与无统计显著性/局限/无 CARLA/S7/S5 边界。

### 没证明

- 代码/数据/车辆实验复现、更大样本/统计显著/长期保留、日常道路/自动驾驶栈适用、S7/S5 迁移；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.14212>
- `repos/ad_models/ad_coach/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_ad_coach_contract.py`
