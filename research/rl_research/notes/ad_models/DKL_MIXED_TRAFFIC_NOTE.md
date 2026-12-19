# Uncertainty-Aware Deep Kernel GP for PPO in Mixed Autonomy Traffic（arXiv 2612.28538v1；University of Sheffield/Universitas Negeri Semarang；2026 IEEE MFI；SUMO 单环道 C=200m N=16 Δt=.5s，PPO 连续加速度纵向控制 + DKL（LN/256/128/8/Tanh + Matérn-1/2 ARD GP）预测缺失前车速度 + 不确定性门控（均值 vs 10 粒子采样）；前车速度缺失 burst 24/36/48s、每 episode 1440 缺失步、前 5 episode 干净用于训练估计器；RMSE ep6–10 DKL 0.0760–0.0994 vs GP 0.1311–0.2645 m/s；PPO-DKL 累计奖励 15774.53–15810.39 vs No Missing 16062.67（~98%），平均 AV 速度 8.3059–8.3142 vs 8.4760 m/s；DKL 训练 8,738.71s vs GP 10,291.24s；3 表/4 图，paper arXiv nonexclusive-distrib 1.0 + IEEE notice/DOI 10.1109/MFI71415.2026.11787729；无公开代码/权重/数据，snapshot 4 metadata files only；S7/S5 缺失观测不确定性插补/门控 PPO watchlist；与 Round 282 Speed DKL 同组不同论文；未实测）

更新：2026-12-19  
来源：arXiv **2612.28538v1**（提交 2026-12-17；cs.LG 主类 + eess.SY；comments **Author-accepted manuscript of a paper published in the 2026 IEEE International Conference on Multisensor Fusion and Integration for Intelligent Systems (MFI)**；journal ref **2026 IEEE MFI, Pilsen, Czech Republic, 2026, pp. 1-6**；HTML **3 表/4 图**（Tables I–III；Figures 1–4）；PDF 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**；HTML 含 IEEE 2026 copyright notice 与 DOI `10.1109/MFI71415.2026.11787729`）；4 作者 Esa Apriaskar、Xingyu Liu、Amornyos Horprasert、Lyudmila Mihaylova（School of Electrical and Electronic Engineering, University of Sheffield, UK；Apriaskar 兼 Department of Electrical Engineering, Universitas Negeri Semarang, Indonesia；emails `eapriaskar1@sheffield.ac.uk`、`xliu231@sheffield.ac.uk`、`ahorprasert1@sheffield.ac.uk`、`l.s.mihaylova@sheffield.ac.uk`）；**无项目页/自有代码/权重/数据 URL**；HTML 外链仅参考文献/DOI；2026-12-19 GitHub 精确标题/`Uncertainty-Aware Deep Kernel Gaussian Process PPO Mixed Autonomy` 搜索 **total_count 0**；snapshot **4 元数据文件**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`；无 `code/`、`cpu_check_output.txt`、`commits.txt`）；无权重/数据下载。**与 Round 282 Speed DKL（同组，arXiv 2612.28453，ICCMA 2024）为不同论文**：本文是在线 PPO 训练中的缺失前车速度插补（N=16、Δt=.5s、burst 24/36/48s），Speed DKL 为离线前车速度估计（N=19、δ=.2s、n=525/3000）。

结论先行：混合自主交通 PPO 控制依赖观测完整性，但传感器/通信故障会造成缺失数据。本文提出**不确定性感知 DKL 插补 + PPO**：**SUMO 单环道**（C=200 m，N=16 车，Δt=0.5 s；AV 观测 3-D `o_t=[v_AV, v_L, d]`，输出连续加速度裁剪到 `[-2.5, 1.8]`；warm-up 500 s + 固定 horizon 1000 s；奖励瞬时 AV 速度 `v_AV`）；PPO actor-critic（Gaussian 策略；critic 两层 64-unit Tanh MLP；GAE γ=.99 λ=.95、clip ε=.2、Adam ε=1e-5、grad clip .5、学习率线性衰减）。**缺失机制**：下一观测的前车速度分量被移除并替换为估计值，固定连续 burst `H∈{48,72,96}` 步 = **24/36/48 s**，每训练 episode 共 **1440** 个缺失前车速度状态（30/20/15 burst）；缺失在前 5 个 PPO episode 关闭并用于训练概率估计器。**DKL**：输入滑动窗口 `f_t=[a_t, v_AV, d_t, v_L]`，`x_t=vec([f_{t-W+1},…,f_t])∈R^{W×F}`（W 数值未在 HTML 给出）；MLP `E_ψ`（LayerNorm，256-128-8 三层，Tanh）→ `z∈R^8` → 映射到 `[-1,1]^8`；GP 用 **Matérn-1/2 ARD** 核，输出下一前车速度 `N(μ_t,σ_t²)`；端到端 Adam 最大化精确 MLL；**不确定性门控**：`σ_t≤σ_thr`（训练不确定性 95 分位）取均值，否则从 `N(μ_t,σ_t²)` 采 10 粒子并聚合。对比：标准 GP（同窗口/同核）与线性外推（最近 `N_le=10` 观测一阶最小二乘，不回灌历史）。结果（论文 HTML v1，**未实测**）：**Table I** 50 次 MC 前车速度 RMSE（m/s）DKL vs GP：ep6 **0.0788±.0009 vs 0.1311±.0010**、ep7 **0.0994±.0009 vs 0.1500±.0014**、ep8 **0.0873±.0009 vs 0.2018±.0013**、ep9 **0.0760±.0017 vs 0.2645±.0017**、ep10 **0.0931±.0010 vs 0.1352±.0013**；DKL 预测 std 更低。**Table II** PPO 累计奖励（final / mean last 20）：No Missing **16062.67 / 16210.39**；Missing 无预测 24s 14292.02/14633.99、36s 14296.68/14685.91、48s 14270.89/14708.29；Linear 24s 15512.13/15665.04、36s 15021.80/15387.23、48s 14278.05/14699.99；PPO-GP 24s 15167.42/15383.18、36s 15202.55/15454.23、48s 15289.25/15524.75；**PPO-DKL 24s 15774.53/15948.79、36s 15794.80/15958.91、48s 15810.39/15971.26**，跨 burst 保留约 **98%** No Missing 奖励。**Table III** 50 次 MC 平均 AV 速度（m/s）：No Missing **8.4760±0**；Missing 无预测 7.7614±.0011、7.7997±.0006、7.8061±.0002；Linear 8.2490±.0006、8.1645±.0026、7.9820±.0028；PPO-GP 8.0194±.0010、8.0556±.0013、8.0985±.0009；**PPO-DKL 8.3059±.0003、8.3109±.0002、8.3142±.0002**（最接近 No Missing，MC std 低于 PPO-GP）。DKL 训练 **8,738.71 s** vs GP **10,291.24 s**（同设备，GP 大矩阵更慢；未给硬件）。边界：无独立 Limitations 节；仅单环道 SUMO/N=16/3-D 观测；仅前车速度缺失且固定 burst/预算；前 5 episode 干净；W 数值未给；无实车/CARLA/路口/传感器模型与碰撞安全指标；未来核近似降时延与 Kalman filter；无代码/数据/权重；无 SUMO/PPO/DKL/GP/GPU/CARLA 运行；**未实测**。**S7/S5 缺失观测 DKL/GP 插补与不确定性门控 PPO watchlist；非策略/教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Uncertainty-Aware Deep Kernel Gaussian Process Estimation for Proximal Policy Optimisation Control in Mixed Autonomy Traffic Systems** |
| arXiv/状态 | **2612.28538v1**（2026-12-17；cs.LG 主类+eess.SY；comments 2026 IEEE MFI 作者接受稿；journal ref 2026 IEEE MFI, Pilsen, Czech Republic, 2026, pp. 1-6；HTML **3 表/4 图**；PDF 未下载；paper **arXiv nonexclusive-distrib 1.0** + IEEE 2026 notice/DOI `10.1109/MFI71415.2026.11787729`） |
| 作者/单位 | Esa Apriaskar、Xingyu Liu、Amornyos Horprasert、Lyudmila Mihaylova — University of Sheffield EEE；Apriaskar 兼 Universitas Negeri Semarang；emails eapriaskar1/xliu231/ahorprasert1/l.s.mihaylova@sheffield.ac.uk |
| 项目/代码/许可 | 无项目页/代码/权重/数据 URL；GitHub 搜索 0；snapshot 4 metadata files only；paper arXiv nonexclusive-distrib 1.0 + IEEE 2026 notice/DOI；外部 SUMO/PPO/DKL/GP 各自条款未下载 |
| 方法/评测 | SUMO 单环道 C=200m N=16 Δt=.5s；PPO + DKL（LN/256/128/8/Tanh + Matérn-1/2 ARD GP）缺失前车速度插补 + 不确定性门控；missing burst 24/36/48s；**未实测** |

---

## 2. 方法/结果（论文 HTML v1，**未实测**）

- **Environment/PPO**：C=200m、N=16、Δt=.5s、observation `[v_AV,v_L,d]`、action accel clip `[-2.5,1.8]`、warm-up 500s + horizon 1000s、reward `v_AV`；critic 2×64 Tanh、GAE γ.99 λ.95、clip .2、Adam ε1e-5、grad clip .5。
- **Missing + DKL**：前车速度缺失 burst H={48,72,96} 步（24/36/48s），每 episode 1440 缺失状态；前 5 episode 干净训练估计器；DKL MLP 256-128-8 + `[-1,1]^8` + Matérn-1/2 ARD GP；MLL 训练；95 分位门控均值 vs 10 粒子。
- **Results**：Table I RMSE ep6–10 DKL 0.0788/0.0994/0.0873/0.0760/0.0931 vs GP 0.1311/0.1500/0.2018/0.2645/0.1352；Table II PPO-DKL 累计奖励 15774.53/15794.80/15810.39（~98% of 16062.67），PPO-GP 15167.42/15202.55/15289.25，Linear 15512.13/15021.80/14278.05，无预测 14292.02/14296.68/14270.89；Table III avg AV speed PPO-DKL 8.3059/8.3109/8.3142 vs No Missing 8.4760、PPO-GP 8.0194/8.0556/8.0985；DKL 训练 8,738.71s vs GP 10,291.24s。
- **局限**：单环道 SUMO、3-D obs、仅前车速度缺失固定 burst、前 5 episode 干净、W 数值未给、无硬件/碰撞安全/真实数据/CARLA；无代码/权重/数据；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：无公开 repo/URL；GitHub 搜索 0；snapshot 4 metadata files。
2. **许可**：paper **arXiv nonexclusive-distrib 1.0** + IEEE 2026 copyright notice/DOI；无 repo/LICENSE；外部 SUMO/TraCI/PPO/DKL/GP 各自条款未下载。
3. **CPU-only 审计（2026-12-19）**：abs/HTML 3 表/4 图；无代码可执行；无 SUMO/PPO/DKL/GPU/CARLA 运行；无 caches；`test_dkl_mixed_traffic_contract.py` 通过。
4. **边界**：仅单环道 mixed-autonomy 纵向控制研究；无 CARLA0.9.15/0.9.16/B2D/fixed-rig6V/S5/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：缺失传感器/通信观测的 DKL/GP 概率插补、不确定性门控（均值 vs 粒子采样）与 PPO 训练鲁棒性 watchlist；不是策略/教师。**
- 可借鉴：用初始干净 episode 训练概率先验；对缺失前车速度的不确定性门控；比较标准 GP/线性外推/无预测；PPO 训练中在线插补而不回灌历史。
- 不可直接用于 S7/S5：仅 SUMO 单环道 N=16、3-D 观测、单一缺失特征；无摄像头/LiDAR/雷达/CARLA 闭环；无代码/权重；DKL/GP 训练时间 ~2.4–2.9 h 且 W 未给；无安全/碰撞指标；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_dkl_mixed_traffic_contract.py` 已运行通过（CPU-only；无 GPU/权重/数据/CARLA）：
- snapshot **4 元数据文件**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`）；无 `code/`、`cpu_check_output.txt`、`commits.txt`；无 `__pycache__`/`.pyc`/`.pytest_cache`。
- 关键事实、数值、与 Speed DKL 区分、无代码审计、未实测、S7/S5 路线断言通过。
