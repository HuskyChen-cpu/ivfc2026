# Time-Optimal Autonomous Racing MPC / Time-Optimal Autonomous Racing using Economic and Tuned-Tracking Model Predictive Control（arXiv 2612.28455v1；IMT Lucca/ETH Zurich；周期时间最优轨道 PTOCP + periodic EMPC + 离线调参使局部一阶等价于 EMPC 的 TMPC + MPCC 基线；dynamic bicycle/Pacejka；CRS 仿真 + 迷你赛车硬件；acados SQP-RTI N=40/P=120；4 编号图/1 表，paper CC BY 4.0；无公开代码/权重/数据，GitHub 搜索 0，snapshot 4 metadata files only；S7/S5 控制/规划参考 watchlist；未实测）

更新：2026-12-19  
来源：arXiv **2612.28455v1**（提交 2026-12-17；eess.SY 主类+cs.RO；comments **8 pages, 5 figures, 1 table. Submitted to IEEE Robotics and Automation Letters**；无 journal ref/DOI；HTML 解析 **4 个编号图/1 表**（Figs. 1–4；Fig. 2 含 3 个 panel；Table I）；PDF 未下载、页数未本地核验；paper **CC BY 4.0**）；6 作者 Matteo Facchino、Christian Friedrich、Amon Lahr、Melanie N. Zeilinger、Mario Zanon、Andrea Carron（IMT School for Advanced Studies Lucca；ETH Zurich Institute for Dynamic Systems and Control；Facchino 由 NCCR Automation / SNSF grant 51NF40_225155 资助；HTML 打印邮箱）；无项目/代码/权重/数据 URL（HTML 外链仅 DOI 引用与 arXiv feedback；正文提及 accompanying video 但 HTML 无 URL）；2026-12-19 GitHub 精确标题/短语搜索 **total_count 0**；snapshot **4 元数据文件**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`；无 `code/`、`cpu_check_output.txt`、`commits.txt`）；无权重/数据下载。

结论先行：论文研究**实时周期时间最优自主赛车 MPC**。先把完整多圈最小时间控制通过最优解的近似重复性压缩为**周期时间最优控制问题（PTOCP）**（P=120 段、变步长 T_j∈[25,50] ms、dynamic bicycle+Pacejka 轮胎、圆形赛道边界约束、CasADi 离线求解）得到周期时间最优轨道（**PTOO**）；再由 PTOO 构造 **periodic economic MPC（EMPC）** 与二次 **tracking MPC（TMPC）**，TMPC 权重离线通过原始-对偶/Lagrange 乘子代价旋转调参，使反馈律在 PTOO 附近**局部一阶等价于 EMPC**；对比手工调权的 **MPCC**（固定 T_s=33 ms）。在线用 acados SQP-RTI（N=40，每次 3 次 SQP-RTI，~9 ms/次更新）。结果（论文 HTML v1，**未实测**）：Table I PTOO 圈时 γ=0→3.941 s、γ=1e-3→4.001 s、γ=1e-2→4.311 s；CRS 完美模型仿真第 1 圈 EMPC 4.293/TMPC 4.467/MPCC 4.527 s，第 2 圈 EMPC/TMPC 均 4.020 s、MPCC 4.336 s；硬件（迷你赛车+动作捕捉，50 连续圈/控制器）所有圈时 > PTOO 4.311 s，EMPC 平均圈时最低，TMPC 有竞争力且变异性与 EMPC 相当，MPCC 圈时变异性最大且需手工调权，所有控制器约 9 ms/次优化。边界：单台迷你赛车、已知固定赛道、无感知/交通、无 CARLA；无代码/权重/数据；**S7/S5 控制/规划参考 watchlist；非策略/教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线；未实测**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Time-Optimal Autonomous Racing using Economic and Tuned-Tracking Model Predictive Control** |
| arXiv/状态 | **2612.28455v1**（2026-12-17；eess.SY 主类+cs.RO；comments 8 pages, 5 figures, 1 table，Submitted to IEEE RA-L；无 journal ref/DOI；HTML 4 编号图+1 表；paper CC BY 4.0） |
| 作者/单位 | Matteo Facchino、Christian Friedrich、Amon Lahr、Melanie N. Zeilinger、Mario Zanon、Andrea Carron — IMT Lucca / ETH Zurich IfA；SNSF NCCR Automation 51NF40_225155；HTML 打印邮箱 |
| 项目/代码/许可 | 无项目/代码/权重/数据 URL；外链仅 DOI/arXiv feedback；GitHub 搜索 0；snapshot 4 metadata files only；paper CC BY 4.0；无 repo/LICENSE |
| 方法/评测 | PTOCP(P=120, T∈[25,50]ms)→PTOO；EMPC + 离线调参 TMPC（局部一阶等价 EMPC）vs MPCC；CRS 仿真 + 迷你赛车硬件 50 连续圈；**未实测** |

---

## 2. 方法/结果（论文 HTML v1，**未实测**）

- **Vehicle/track model**：continuous-time dynamic bicycle + Pacejka lateral tire forces；状态 `z=[X,Y,ψ,vx,vy,ω,τ,δ]`（油门 τ、前轮转角 δ 作为附加状态），控制 `u=[uτ,uδ]` 为速率；赛道约束 `(X_k−X_k^c)²+(Y_k−Y_k^c)²≤ρ²`（中心线参考点+保守圆约束）。
- **Periodic PTOCP**：min `Σ(T_j + γ(uτ_j²+uδ_j²))`，P=120 段，`T_j∈[25,50] ms`，周期闭环约束；CasADi 离线求解 PTOO。Table I：γ=0→**3.941 s**、γ=1e-3→**4.001 s**（仿真用）、γ=1e-2→**4.311 s**（硬件用）。
- **Online controllers**：soft-constrained periodic EMPC（直接最小化预测经过时间+输入正则）；TMPC 的二次代价 P/Q 由 PTOO 的 primal-dual 解/Lagrange 乘子代价旋转离线构造，使反馈在 PTOO 附近局部一阶等价 EMPC；MPCC 固定 T_s=33 ms、进度最大+手工权重的 contouring/lag 误差。全部用 **acados SQP-RTI**（N=40，每次 3 次 SQP-RTI，更新中心线参考点）。
- **Simulation（CRS，无模型误差/无噪声）**：同一初态（纵向速度低于 PTOO）；第 1 圈 **EMPC 4.293 s / TMPC 4.467 s / MPCC 4.527 s**；第 2 圈 **EMPC 4.020 s / TMPC 4.020 s / MPCC 4.336 s**；EMPC/TMPC 逼近 PTOO，MPCC 稳态有差距（尤其油门输入 profile）。
- **Hardware（迷你赛车平台 Chronos+CRS；外部基站计算、无线发控制；外部 motion capture 测位姿）**：EMPC/TMPC γ=1e-2（PTOO 4.311 s），每控制器 **50 连续圈**；所有圈时 > PTOO（Pacejka 参数不确定/未建模轮胎/测量噪声）；**EMPC 平均圈时最低**，TMPC 有竞争力且变异性与 EMPC 相当，MPCC 最快圈也快但变异性最大且需手工调权；所有控制器平均约 **9 ms/次 MPC 优化**；论文未在正文给硬件平均圈时数值（仅 Fig. 4）。
- **局限**：单台迷你赛车/已知固定赛道/无感知/无交通；只与 MPCC 对比；硬件差值主要来自轮胎模型失配；未来工作学习未建模动力学（激进高速）；无代码/权重/数据；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：无公开 repo/项目页；abs/HTML 无自有代码/权重/数据 URL；GitHub 精确标题/短语搜索 total_count 0；snapshot 4 metadata files。
2. **许可**：paper **CC BY 4.0**；无 repo/LICENSE；外部 CasADi/acados/CRS/Chronos 各自条款未下载。
3. **CPU-only 审计（2026-12-19）**：abs/HTML 1 表/4 编号图（Fig. 2 含 3 panel）；无代码可执行；无 CRS/CasADi/acados/motion-capture/CARLA/PyTorch/GPU/CUDA 运行；无 caches；`test_time_optimal_racing_mpc_contract.py` 通过。
4. **边界**：自主赛车控制研究；无 CARLA0.9.15/0.9.16/B2D/fixed-rig6V/S5/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：周期时间最优轨道 + EMPC/离线调参 TMPC 控制参考 watchlist；不是策略/教师。**
- 可借鉴：将重复性任务压缩为离线周期时间最优轨道；EMPC 直接优化时间+正则；离线 primal-dual 代价旋转让二次 TMPC 局部一阶等价 EMPC，减少手工调权；与手工权重 MPCC 的圈时/变异性对比；SQP-RTI 实时性与 ~9 ms 计算报告。
- 不可直接用于 S7/S5：仅单台迷你赛车已知固定赛道；无感知/动态交通/CARLA/完整 AD 栈；需要 Pacejka 参数/动作捕捉硬件/CasADi/acados；无代码/权重/数据；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_time_optimal_racing_mpc_contract.py` 已运行通过（CPU-only；无 GPU/权重/数据/CARLA）：
- snapshot **4 元数据文件**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`）；无 `code/`、`cpu_check_output.txt`、`commits.txt`；无 caches。
- 关键事实、Table I/仿真/硬件结果、无代码审计、CC BY 4.0、未实测、S7/S5 路线断言通过。
