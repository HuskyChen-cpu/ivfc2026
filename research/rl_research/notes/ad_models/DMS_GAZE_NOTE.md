# 个性化监督注视 DMS：自动驾驶监督中的驾驶员特定注视建模与概率偏差检测（UT Austin；12 驾驶员固定基座模拟器；paper-only 无代码；human-automation/DMS watchlist）

更新：2026-12-16  
来源：arXiv **2612.20986v1**（2026-12-13；12 页/6 图/6 表；cs.HC 主类/cs.RO；paper **arXiv nonexclusive-distrib 1.0** + PDF IEEE submission copyright-transfer notice；PDF 称 submitted to IEEE for possible publication，无 venue/acceptance）；作者 Jaeyoon Kim、Junmin Wang（Walker Department of Mechanical Engineering, University of Texas at Austin；部分由 U.S. DOE EcoCAR Program 支持）；**paper-only 无公开 repo/代码/权重/数据**（GitHub 标题检索 0；论文/abs 无代码/数据 URL；12 驾驶员模拟器注视数据未发布）；无 GPU/CARLA/模拟器运行（**未实测**）。  
结论先行：本文是**车辆车道保持自动化（LKA）中人类监督注视的个性化、不确定性感知偏差检测**方法（human-automation safety monitor；非驾驶规划器/CARLA 环境）。问题：传统注视 DMS 依赖通用启发式，忽略驾驶员个体差异与驾驶上下文（道路曲率/车速），固定绝对注视阈值难以区分“高难度弯道下正常较小的监督注视变化”与“低难度道路上的真实异常偏离”。方法：从道路坐标注视轨迹构造 **5 个驾驶员特定注视指标**（Table I：CCF Centerline Crossing Frequency、MSR Maximum Scanning Range、ORR Off-Road Ratio、COV Centerline Offset Variability、DSE Dynamic Scanning Energy）；用问卷主观评分偏相关+FDR 筛出每驾驶员保留指标与权重构成 **observed gaze model g_n(r,v)**；用道路曲率半径 r 与车速 v 构造物理启发的 **contextualized nominal baseline f_n(r,v)**（α_n/r + β_n(v−v_th)^2/(r·tanh(k(v−v_th))) + γ_n(v−v_th) + δ_n）；bootstrap ensemble 估计预测均值/不确定性并传播到 observed–nominal 偏差 d_n(s)=g'_n(s)−f_n(s)，相对 nominal baseline 归一化；计算正/正常/负偏离区域概率，加入上下文相关先验（β_pos=β_neg=log(0.10/0.80)、λ_pos=λ_neg=0.80），用概率比证据累积（L_E=10m、Δs_ref=1m）、方向阈值 H_pos=17/H_neg=25、边界因子 ρ_pos=0.3/ρ_neg=0.4、持续报警距离 L_cont=10m/L_acc=15m、滚动资格窗 L_roll=30m，持续方向报警判定为偏差。实验：**12 名持照驾驶员**固定基础驾驶模拟器、LKA 自动化；nominal 场景（无外因触发；40/50/60/70 kph，**55 kph 留出估计**）、cyclist 场景（最缓弯道处路侧自行车接近，40/55 kph）、secondary-task 场景（随机平板 Stroop/颜色记忆任务，40/55 kph）；直接平板交互时段剔除；基线 normalized-residual、RBF-SVM(C=1)、Isolation Forest(α=0.05)；Table V(A) matched 与 (B) 共同 55 kph 评估；Table VI 消融。结果（未实测）：指标选择因驾驶员而异：COV 被 8/12 选中，CCF/MSR/ORR 各 5/12，DSE 3/12；Effort 11/12、Physical/Frustration 各 8/12；nominal gaze 与问卷 PC1 平均 **R² 0.8000**（0.688–0.887，11/12 >0.75）、RMSE 0.951、MAE 0.765；留出 55 kph 下 observed–nominal 95% 带 agreement rate / mean agreement margin：直道 **0.976±0.057 / 0.114±0.157**、r=30 0.992±0.029/0.489±0.163、r=20 0.870±0.109/0.657±0.176、r=10 0.733±0.125/0.875±0.344。总体检测：proposed 对 **24/24 cyclist** 与 **24/24 secondary-task** 事件单元全部响应；正常单元 FP **3/84（3.6%）**；辅助预防性干预单元 **13/14（92.9%）**（2 个 nominal FP 和 1 个 aux miss 来自 Participant1 低频驾驶/无 ADAS 经验，另 1 FP 来自 Participant4 低频/低 ADAS 经验）。**Table V(A)**：vs normalized-residual proposed normal FP **1/53 vs 18/53**、cyclist24/24 vs20/24、secondary24/24 vs6/24、AUX10/11 vs8/11；vs RBF-SVM normal FP **2/53 vs 24/53**、cyclist12/12 vs11/12、secondary12/12 vs10/12、AUX10/11 vs6/11；vs Isolation Forest cyclist24/24 vs18/24、secondary24/24 vs15/24。**Table V(B) 55 kph**：Proposed 3/27 FP、12/12 cyclist、12/12 secondary vs Residual+persistence 12/27/9/12/3/12、RBF-SVM 17/27/11/12/10/12、IF 13/27/10/12/8/12。**Table VI 消融**：Proposed 3/84、24/24、24/24、13/14；无 context-dependent f_n 8/84、9/24、4/24、10/14；无 evidence accumulation 5/84、8/24、3/24、7/14；fixed uncertainty 15/84、16/24、15/24、9/14；context-independent prior 3/84、22/24、24/24、12/14。局限：仅固定基座模拟器验证；驾驶上下文与外因场景有限；模型/标定尚未考虑天气、路面摩擦、交通密度；12 驾驶员/模拟器注视数据未发布；无代码/权重/数据。边界：human-factors/DMS 安全监视方法，非规划器/动作策略/CARLA0.9.16闭环/S7 fixed-rig6V/S5 work-zone/LEAD；无 6×2 waypoint。**S7/S5 human-automation 安全/驾驶员监督 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Intelligent Driver Monitoring During Automation Supervision: Driver-Specific Gaze Modeling and Probabilistic Deviation Detection** |
| arXiv/状态 | **2612.20986v1**（2026-12-13；12页/6图/6表；cs.HC 主类/cs.RO；paper **arXiv nonexclusive-distrib 1.0** + IEEE submission copyright-transfer notice；PDF 称 submitted to IEEE for possible publication，无 venue/acceptance） |
| 作者/单位 | Jaeyoon Kim、Junmin Wang（Walker Department of Mechanical Engineering, University of Texas at Austin；部分支持 U.S. DOE EcoCAR Program） |
| 代码/数据 | **paper-only 无公开 repo/代码/权重/数据**（GitHub 标题检索 0；无代码/数据 URL）；12 驾驶员模拟器注视数据未发布；snapshot 仅 4 元数据文件 |
| 依赖 | 固定基座驾驶模拟器、眼动/注视跟踪器、平板；12 名持照驾驶员；无本地数据/GPU |

---

## 2. 方法/结果（论文，未实测）

- **方法/参数**：见上（5 指标 CCF/MSR/ORR/COV/DSE；问卷偏相关+FDR 选指标；observed g_n；curvature+speed nominal f_n；bootstrap 不确定性；归一化偏差；概率比证据累积/上下文先验/方向阈值；Table II 参数 Hpos17/Hneg25、ρ0.3/0.4、β=log(0.10/0.80)、λ0.80、L_E10m、Δsref1m、L_cont10m、L_acc15m、L_roll30m）。
- **结果表**：

| 结果（论文，未实测） | 数值 | 说明 |
|---|---|---|
| 模型/指标验证 | 指标选择 COV8/12、CCF/MSR/ORR各5/12、DSE3/12；Effort11/12、Physical/Frustration各8/12；PC1 平均 R² **0.8000**（0.688–0.887，11/12>0.75），RMSE0.951，MAE0.765 | 留出 55 kph agreement rate / mean margin：直道 **0.976±0.057/0.114±0.157**；r=30 0.992±0.029/0.489±0.163；r=20 0.870±0.109/0.657±0.176；r=10 0.733±0.125/0.875±0.344 |
| 总体检测 | 24/24 cyclist + 24/24 secondary 全部响应；正常单元 FP **3/84（3.6%）**；AUX 预防性干预 **13/14（92.9%）** | 2 nominal FP+1 aux miss 来自 Participant1（低频/无 ADAS），1 FP 来自 Participant4（低频/低 ADAS） |
| Table V(A) matched | Proposed vs Residual：normal FP **1/53 vs 18/53**、cyclist24/24 vs20/24、secondary24/24 vs6/24、AUX10/11 vs8/11；vs RBF-SVM：**2/53 vs 24/53**、12/12 vs11/12、12/12 vs10/12、10/11 vs6/11；vs IF：cyclist24/24 vs18/24、secondary24/24 vs15/24 | 55 kph 共同评估 Table V(B)：Proposed 3/27、12/12、12/12；Residual+persistence 12/27、9/12、3/12；RBF-SVM 17/27、11/12、10/12；IF 13/27、10/12、8/12 |
| Table VI 消融 | Proposed 3/84、24/24、24/24、13/14；无 context f_n 8/84、9/24、4/24、10/14；无 evidence accumulation 5/84、8/24、3/24、7/14；fixed uncertainty 15/84、16/24、15/24、9/14；context-independent prior 3/84、22/24、24/24、12/14 | 无上下文基线、无证据累积、固定不确定性均显著降低事件检测/增加 nominal FP；context-independent prior 略降 cyclist/AUX |
| 局限 | 仅模拟器；场景/驾驶上下文有限；未考虑天气/路面摩擦/交通密度；12 驾驶员数据未发布 | 无真实道路/实车验证；无代码/权重/数据 |

---

## 3. 代码级审计/许可/边界

1. **可用性**：paper-only；GitHub 标题检索 0；论文/abs 无代码/数据 URL；snapshot 仅 4 元数据文件；`test_dms_gaze_contract.py` 静态检查通过；无 GPU/CARLA/模拟器数据。
2. **许可**：paper arXiv nonexclusive-distrib 1.0 + IEEE submission notice；无代码/数据/权重许可；模拟器/眼动数据未发布。
3. **边界**：human-factors/DMS 安全监视方法（LKA 监督），非规划器/动作/CARLA 环境；无 6×2 waypoint；无 S7 fixed-rig6V/S5 work-zone；无本地 GPU/实时部署测试。

---

## 4. 对 S7/S5 的判断

**S7/S5：human-automation 安全/驾驶员监督 watchlist，不是部署候选/教师。**
- 可借鉴：① 个性化驾驶监督注视基线（曲率半径+车速物理函数）与 observed–nominal 偏差建模；② bootstrap 不确定性传播到偏差/区域概率并用概率比证据累积抑制瞬态误报；③ 上下文先验/方向阈值与 false-alarm vs event-detection 工作点评估（normal FP/curve、cyclist/secondary/AUX）；④ 明确区分外部触发与内部预防性干预，并报告逐驾驶员差异。
- 不可直接用于 S7/S5：无代码/权重/数据；human-factors 模拟器算法非规划器/控制/CARLA0.9.16闭环；12 名驾驶员/有限场景、未含天气/摩擦/交通密度、无实车验证；无 6×2 waypoint；无 S5 work-zone/LEAD；**不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 5. CPU-only 校验

`experiments/ad_models/test_dms_gaze_contract.py` 已运行通过（读 snapshot/论文/元数据事实，CPU only，无 GPU/CARLA/模拟器/权重/数据）：

```text
OK: DMS supervisory gaze paper/metadata/license contract check (CPU only).
  arXiv 2612.20986v1 (2026-12-13, 12 pages/6 figures/6 tables, cs.HC/cs.RO; arXiv nonexclusive-distrib 1.0 + IEEE submission notice; UT Austin)
  paper-only: no public DMS repo/code/weights/data (GitHub title search 0; no code/data URL); 12-driver fixed-base simulator study not released; no GPU/CARLA
  method 5 gaze indicators (CCF/MSR/ORR/COV/DSE), driver-specific observed model + curvature/speed physics nominal baseline f_n(r,v), bootstrap uncertainty, probability-ratio evidence accumulation, context prior/directional thresholds
  results 12 drivers: 24/24 cyclist + 24/24 secondary detected, 3/84 normal FP (3.6%), 13/14 Aux (92.9%); TableV proposed vs residual/RBF-SVM/IF and 55kph eval; TableVI ablations; held-out 55kph agreement straight0.976/r30 0.992/r20 0.870/r10 0.733
  caveats simulator-only/limited scenarios/excludes weather-friction-traffic density/no code/data; human-automation DMS watchlist; not planner/CARLA/S7 fixed-rig6V/S5 work-zone; 未实测
```

事实文件：`repos/ad_models/dms_gaze/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.20986v1、12页/6图/6表、arXiv nonexclusive-distrib 1.0 + IEEE submission notice、作者/单位/无 venue；
- paper-only 无 repo/代码/权重/数据（GitHub 检索 0）；
- 5 指标/observed-nominal 模型/不确定性/证据累积参数、12 驾驶员结果/Table V–VI/局限与无 CARLA/S7/S5 边界。

### 没证明

- DMS 代码/数据/权重复现、模拟器实验复现、真实道路/实车验证、实时/显存性能、S7/S5 迁移；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.20986>
- `repos/ad_models/dms_gaze/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_dms_gaze_contract.py`
