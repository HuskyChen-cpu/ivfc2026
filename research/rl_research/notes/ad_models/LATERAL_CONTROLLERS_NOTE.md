# Cross-Vehicle Lateral Path-Tracking Controller Benchmark：跨车型横向路径跟踪控制器基准（TUM/淮北师范大学；10 控制器×2 车型×7 路线×4 速度=1,680 trials；CC BY-SA 4.0；paper-only；低层控制器验证 watchlist）

更新：2026-12-16  
来源：arXiv **2612.24035v1**（2026-12-15；cs.RO 主类 + eess.SY；PDF **11 页**；HTML **12 表（I–XII）/4 图**；paper **CC BY-SA 4.0**；abs 无 comments/venue）；作者 Le Yuan、Liguo Zhou*（通讯）、Alois Knoll（Technical University of Munich, Munich, Germany；Huaibei Normal University, Huaibei, China）；**paper-only**：abs/HTML/PDF 无代码/数据/项目 URL；GitHub 精确标题检索 **0 匹配**（2026-12-16）；无公开 Unity benchmark 工程/控制器代码/trial ledger；snapshot 仅 4 元数据文件；无 Unity/NWH/GPU/CARLA 本地运行（**未实测**）。  
结论先行：该文是**低层横向路径跟踪控制器的跨车型仿真基准**（非 planner/CARLA 环境）：在 **Unity + NWH Vehicle Physics** 中统一复现 **10 个文献控制器**（Xu LQR、Seiffer Stanley、Matute STSMC、Emirler PID、Samak POP、Yim LQR2、Yim LQR4、Samak PID、Honda SVG-MPPI、Falcone LTV-MPC），在 **pickup（皮卡，4200kg，yaw inertia≈19000kg·m²，质心前后 1.555/1.555m，后前转向比 -0.5）**与 **sports car（1485kg，2100kg·m²，1.217/1.446m，转向比 0）**两种车型上，用相同 **7 条参考路线**（Straight 500m、Straight to left/right 1237.8m/R800m、Rounded rectangle 6626.5m、Double loop 10653.1m、Single lane shift 800m、S-bend 2690.6m/R300m）与 **4 个目标速度 30/60/90/120 km/h**，每条件 3 次重复，共 **1,680 trials**（每控制器每车型 84 trials，每车型 840）；控制周期 **0.05s（20Hz）**、物理步长 **0.01s**、平面道路、给定参考路径与仿真车辆状态、车型专用转向命令映射；评分相位开始时横向偏移 1m；完成要求车辆质心正向通过终点线且在 4.0m gate 内（并满足路线进度/超时规则）。指标：完成率/终止事件、完成 trial 的横向 RMSE、直线 4–14s 窗口转向/航向振荡（实测转角峰峰值、反向次数率）、控制器调用计算时间（T95/中位/P95 vs **50ms** 预算）以及超时 trial 的终点 gate 横向偏移。主要结果（论文，未实测）：**完成率** pickup **508/840=60.5%**、sports **798/840=95.0%**；30 km/h 完成 208/210 vs 210，120 km/h 仅 54 vs 174；**Xu LQR 与 Seiffer Stanley 在两车型全部 84/84 trial 完成**；双环路线完成率最低（pickup 64/120、sports 111/120）；**Honda SVG-MPPI** 完成 pickup 21/84、sports 84/84 但所有完成 trial 的 T95 均超 50ms（中位 250.42/255.59ms，约 5× 控制周期）；Falcone LTV-MPC 完成 42/60（sports 在 90/120km/h 出现 QP Hessian symmetry exception 3/21 次），Yim LQR4 pickup 在 90/120km/h 各 21 次因固定转向比下侧滑约束不可行终止；**完成后且 T95≤50ms** 的 trial 为 pickup 487（58.0%）、sports 714（85.0%）。**Table V 每控制器中位结果（pickup/sports）**：Xu LQR 完成84/84、RMSE .119/.106m、T95 .02/.02ms、miss 0%；Seiffer Stanley 84/84、.086/.066m；Matute STSMC 67/66、.446/.183m、T95 3.73/3.86ms；Emirler PID 42/84、.078/.122m；Samak POP 42/84、.077/.087m；Yim LQR2 21/84、.071/.095m；Yim LQR4 42/84、.072/.077m；Samak PID 63/84、.156/.262m；Honda SVG-MPPI 21/84、.067/.073m、T95 250.42/255.59ms、100% miss；Falcone LTV-MPC 42/60、.072/.065m、T95 .47/.59ms。**直线转向振荡（Table VIII）**：Samak PID 90km/h pickup 2.11° vs sports **18.06°**（反向率 ~0.50 vs ~6.63/s）；Emirler PID sports 90km/h 18.00°（~8.78 reversals/s）；Yim LQR2 sports 90km/h 15.98°（航向误差幅值 10.64°）；30km/h Emirler PID 33.20°/31.27°；而 Xu LQR/Seiffer Stanley sports 90km/h 均 <0.01°。**Table X 配对 RMSE 对比**（两车型均有 3 次完成的 task cells；sports 相对 pickup 中位变化）：Xu LQR 28 cells/26 更低/-10.3%、Seiffer 28/28/-25.3%、Matute 20/15/-43.9%、Emirler 14/0/+48.4%、Samak POP 14/8/-3.3%、Yim LQR2 7/7/-19.0%、Yim LQR4 14/14/-30.0%、Samak PID 21/4/+33.0%、Honda 7/7/-16.2%、Falcone 14/14/-24.4%；Table XI 两车型均完成 cell 从 30km/h 的 69/70 降至 120km/h 的 16/70（全部 167 both/2 pickup-only/98 sports-only/13 neither）。**Table IX 终止事件**：pickup 332 个未完成中 vehicle envelope 231、tracking departure 50、course timeout 9、Yim LQR4 slip infeasibility 42；sports 42 个未完成中 tracking departure 12、course timeout 6、Falcone QP exception 24。**Table XII 终点 gate**：15 个超时 trial 均达到 100% projected route progress 但越出 4.0m gate，pickup Yim LQR2 在 Straight 60km/h 偏 7.225–7.324m、Single lane shift 60km/h 偏 7.572–7.642m，Matute STSMC 在 120km/h 偏 4.099–4.100m；sports Matute 120km/h 左/右转偏 4.908–4.909/5.886–5.887m（各 3 次重复）。局限：Unity/NWH 平面道路/给定参考路径/仿真车辆状态，实车需验证轮胎-路面、转向执行器、状态测量；pickup 用 30/40km/h 标定的一套等效侧偏刚度而 sports 按速度分别标定，高速差异混入配置与标定；转向振荡仅在直线 4–14s 窗口统计，弯道需区分曲率所需转角且更长窗口；计算时延在记录的 Unity Editor 主机上测得，硬件/构建模式/求解器并行改变需重测；每条件 3 次重复固定配置；数值复现原实验不在范围；仅 10 控制器/2 车型/7 路线/4 速度；无代码/benchmark 数据发布；非完整 planner/CARLA0.9.16 闭环/B2D/S7/S5；无本地运行。**S7/S5 低层横向控制器选择/验证 watchlist**（完成率、横向 RMSE、转向振荡、终点 gate 偏移、T95 计算预算互补且依赖车型配置；可借鉴 S7/S5 控制器/PID 选择、振荡与延迟检查、4m gate 完成标准；非 S7 fixed-rig 可部署/S5 教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Cross-Vehicle Benchmarking of Lateral Path-Tracking Controllers for Autonomous Driving: Tracking Accuracy, Steering Oscillation, and Computational Feasibility** |
| arXiv/状态 | **2612.24035v1**（2026-12-15；cs.RO/eess.SY；PDF 11 页；HTML 12 表（I–XII）/4 图；paper **CC BY-SA 4.0**；无 comments/venue） |
| 作者/单位 | Le Yuan、Liguo Zhou*（通讯）、Alois Knoll（Technical University of Munich；Huaibei Normal University） |
| 代码/数据 | **paper-only**：无代码/数据/项目 URL；GitHub 精确标题检索 **0**（2026-12-16）；无公开 Unity 工程/控制器代码/trial ledger；snapshot 4 元数据文件；外部 Unity/NWH 与源控制器实现/参考文献条款独立 |
| 运行/数据 | Unity + NWH Vehicle Physics；2 车型/7 路线/4 速度/3 重复=1,680 trials；控制周期0.05s/物理0.01s；无本地 Unity/NWH/GPU/CARLA |

---

## 2. 方法/结果（论文，未实测）

- **方法/协议**：见上（10 控制器、两车型参数/侧偏刚度、7 路线、4 速度、1,680 trials、完成/终止/RMSE/转向振荡/T95/终点 gate 指标）。
- **结果表**：

| 结果（论文，未实测） | 数值/内容 | 说明 |
|---|---|---|
| 完成率/速度/路线 | pickup **508/840=60.5%** vs sports **798/840=95.0%**；30km/h 208/210 vs 210；120km/h 54 vs 174；Xu LQR/Seiffer 全 84/84；双环最低 64/120 vs111/120 | 高速度差距大；完成后且 T95≤50ms：pickup487=58.0%、sports714=85.0% |
| Table V 每控制器 | Xu LQR .119/.106m T95.02/.02；Seiffer .086/.066；Matute 67/66 .446/.183 T953.73/3.86；Emirler42/84 .078/.122；Samak POP42/84 .077/.087；Yim LQR2 21/84 .071/.095；Yim LQR4 42/84 .072/.077；Samak PID63/84 .156/.262；Honda21/84 .067/.073 T95250.42/255.59ms 100% miss；Falcone42/60 .072/.065 T95.47/.59 | P/S；84 planned trials/vehicle |
| Table VIII 转向振荡 | Samak PID 90km/h pickup 2.11° vs sports 18.06°（reversal ~0.50 vs 6.63/s）；Emirler PID sports90 18.00°（~8.78/s）；Yim LQR2 sports90 15.98° heading10.64°；30km/h Emirler 33.20/31.27°；Xu/Seiffer sports90 <.01° | 直线4–14s峰峰值；完成≠无振荡 |
| Table X/XI/IX/XII | 配对 RMSE Xu26/28 -10.3%、Seiffer28/28 -25.3%、Samak PID4/21 +33.0%；both cells 69/70@30→16/70@120；pickup incomplete332（vehicle envelope231/tracking50/timeout9/LQR4 slip42）；sports incomplete42（tracking12/timeout6/Falcone QP24）；15超时 gate 偏4.099–7.642m | 完成/精度/振荡/算力互补 |
| 局限 | Unity 平面道路/给定参考路径/仿真状态；pickup固定侧偏刚度 vs sports按速度标定；振荡仅直线窗口；Unity Editor计时；3次固定配置；10控制器/2车型/7路线/4速度；无代码/数据；非 planner/CARLA0.9.16/B2D/S7/S5 | 未实测 |

---

## 3. 代码级审计/许可/边界

1. **可用性/许可**：arXiv abs/HTML/PDF 无代码/数据/项目 URL；GitHub 精确标题检索 **0 匹配**（2026-12-16）；HTML 提及源控制器实现/归档配置 [29–31] 但无本文 benchmark Unity 工程/代码/trial ledger 链接；snapshot 仅 4 元数据文件；`test_lateral_controllers_contract.py` 通过；paper **CC BY-SA 4.0**（ShareAlike）；外部 Unity/NWH Vehicle Physics 与各源控制器实现/文献条款独立；无代码/数据/模型/Unity/本地运行。
2. **代码级边界**：无代码可 AST/执行/复现；Table I–XII/1,680 trial 结果仅论文报告；无法直接导入 S7/S5 控制器或复现 trial ledger。
3. **边界**：低层横向路径跟踪仿真基准（Unity/NWH，两车型，平面道路），非 planner/控制栈/6×2/CARLA0.9.16 闭环/B2D/fixed-rig6V/S5 work-zone；计时在 Unity Editor 主机；无 S7/S5 部署。

---

## 4. 对 S7/S5 的判断

**S7/S5：低层横向控制器选择/验证 watchlist，不是部署候选/教师。**
- 可借鉴：① 同一完成标准下同时报告完成率、横向 RMSE、转向振荡（峰峰值+反向率）、终点 gate 偏移和 T95 计算延迟，避免“完成即好”；② 跨车型差异巨大（Samak PID 90km/h 2.11° vs 18.06°，Yim LQR2 pickup 完成率 25% vs sports 100%），说明 S7/S5 控制器/PID 必须按实际车型/载荷/速度匹配验证；③ 计算预算独立检查（Honda SVG-MPPI T95 250/255ms 远超 50ms 预算但完成率仍高）；④ 4m 终点 gate 偏移揭示“100% projected progress”但未完成的失败模式；⑤ 明确 Unity Editor 计时、标定混杂、3 次重复等 caveat。
- 不可直接用于 S7/S5：Unity/NWH 平面仿真，无 CARLA0.9.16/B2D/fixed-rig6V/S5 work-zone；无代码/数据/Unity 工程；两车型非 fixed-rig 车辆；非 S7 planner/S5 教师；**不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 5. CPU-only 校验

`experiments/ad_models/test_lateral_controllers_contract.py` 已运行通过（CPU-only 读 snapshot/论文 HTML/PDF/元数据，无代码/Unity/NWH/GPU/CARLA）：

```text
OK: Cross-Vehicle Lateral Path-Tracking Controller Benchmark paper-only metadata/license contract check (CPU only).
  arXiv 2612.24035v1 (2026-12-15, cs.RO/eess.SY; PDF 11 pages/12 tables/4 figures; CC BY-SA 4.0; TUM/Huaibei Normal University; no venue/comments)
  paper-only: no code/data/project URL; GitHub exact-title search 0 on 2026-12-16; snapshot 4 metadata files; no code/data/Unity/GPU/CARLA
  method: Unity+NWH Vehicle Physics lateral path-tracking benchmark; 10 controllers (Xu LQR/Seiffer Stanley/Matute STSMC/Emirler PID/Samak POP/Yim LQR2/Yim LQR4/Samak PID/Honda SVG-MPPI/Falcone LTV-MPC); pickup4200kg vs sports1485kg; 7 routes (Straight500m..Double loop10653.1m/S-bend R300m); 4 speeds 30/60/90/120km/h; 3 reps=1,680 trials; control period0.05s/physics0.01s; metrics completion/lateral RMSE/steering oscillation straight4-14s/T95 controller-call vs50ms/finish gate4.0m
  results (paper): completion pickup508/840=60.5% vs sports798/840=95.0%; 30km/h208/210 vs210; 12054 vs174; Xu LQR & Seiffer Stanley 84/84 both vehicles; double loop64/120 vs111/120; completed+T95<=50ms 487/714=58.0%/85.0%; TableV Xu LQR RMSE.119/.106m T95.02/.02ms, Seiffer.086/.066, Matute.446/.183, Emirler.078/.122, Samak POP.077/.087, Yim LQR2.071/.095, Yim LQR4.072/.077, Samak PID.156/.262, Honda.067/.073 T95250.42/255.59ms 100% miss, Falcone.072/.065; steering Samak PID90 2.11deg pickup vs18.06deg sports reversal~0.50 vs6.63/s; paired RMSE Xu26/28 -10.3% Seiffer28/28 -25.3% Samak PID4/21 +33.0%; 15 timed-out finish-gate misses 7.225-7.642m/4.099-5.887m
  caveats Unity/NWH planar roads prescribed path/simulated states; pickup fixed stiffness vs sports speed-specific; oscillation only straight 4-14s; timing Unity Editor host; 3 reps fixed config; 10 controllers/2 vehicles/7 routes/4 speeds; no code/data release; not planner/CARLA0.9.16 closed-loop/B2D/fixed-rig6V/S5/LEAD; low-level controller validation watchlist; not S7/S5; 未实测
```

事实文件：`repos/ad_models/lateral_controllers/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.24035v1、cs.RO/eess.SY、PDF 11 页、HTML 12 表/4 图、CC BY-SA 4.0、TUM/淮北师范大学、无 venue/comments；
- 无代码/数据/项目 URL，GitHub 检索 0，snapshot 4 元数据文件，无权重/数据/Unity；
- 方法/1,680 trials/完成率/RMSE/振荡/计算预算/gate 偏移/局限与无 CARLA0.9.16/B2D/S7/S5 边界。

### 没证明

- Unity/NWH 工程、10 控制器代码、trial ledger 发布、1,680 trial/Table I–XII 复现、实车轮胎/执行器/状态测量验证、S7/S5 迁移；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.24035>
- `repos/ad_models/lateral_controllers/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_lateral_controllers_contract.py`
