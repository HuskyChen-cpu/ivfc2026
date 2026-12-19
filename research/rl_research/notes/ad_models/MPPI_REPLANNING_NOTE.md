# Sampling-Based Motion Replanning（清华大学；训练-free MPPI 轨迹后处理：以端到端规划器 4s 预测轨迹为 warm start，运动学自行车模型+成对 AR(1) 扰动 N=256/K=3，冻 DrivoR scorer 缓存视觉特征批量打分，候选池保底 τ0 平局优先；NAVSIM-v1 navtest 12,146 场景 12 个规划器全提升且不重训：DrivoR 94.65→95.27、TransFuser 83.41→92.11、LTF 84.15→92.04；控制 (a,δ) 相对轨迹/(a,r) 采样 0% 曲率违规；256×3 RTX 3090 1.94–2.66ms；paper arXiv nonexclusive-distrib 1.0；无公开代码/权重/数据链接、GitHub 精确标题搜索 0，snapshot 4 元数据文件；S7/S5 轨迹后处理/冻结 scorer 局部优化 watchlist）

更新：2026-12-18  
来源：arXiv **2612.26754v1**（提交 2026-12-16；cs.RO 主类+eess.SY；comments **6 pages, 2 figures, 5 tables**；无 journal ref；HTML **2 图/5 表**；PDF 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**）；6 作者 Yuhong Jiang、Junzhi Zhang、Shijie Zhao、Xinhan Li、Chengkun He、Ruihai Ma（School of Vehicle and Mobility, Tsinghua University；State Key Laboratory of Intelligent Green Vehicle and Mobility, Tsinghua University；HTML 含 `Thanks: * Corresponding author` 标记，具体作者星号在剥离 HTML 后未解析，不标注）；无项目页/代码链接；论文 abs/HTML 中无 code/GitHub 链接；2026-12-18 GitHub 仓库搜索精确标题 **total_count 0**（MPPI replanning autonomous driving / "Motion Replanning" driving / "Sampling-Based Motion Replanning" 也均为 0）；无官方 repo/commit/code license；snapshot **4 元数据文件**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`），无 `code/`、无 `cpu_check_output.txt`；无权重/数据/PDF 下载。

结论先行：端到端规划器一次前向输出单条轨迹或有限候选，离执行前仍有连续运动空间可局部改进。**Sampling-Based Motion Replanning** 是把任意基座规划器输出轨迹 `τ0` 当 warm start 的**训练-free** MPPI（Model Predictive Path Integral）后处理：从 `τ0` 估计速度、加速度、截断偏航率 `r∈[-0.5,0.5] rad/s`，反解前轮转角 `δ=atan(L r/v)`（仅初始化时 `v` 下限 3 m/s；L=3.089m）；在运动学自行车模型（中点航向积分、非负速度钳位、加速度 `[-4,2.4] m/s²`、前轮转角 `±0.5 rad`，曲率 `|κ|≤tan δmax/L` 由构造保证）上，每轮抽 `N=256` 个控制扰动（128 个 AR(1) 时间相关扰动 `ρ=0.55`、`σa=.65 m/s²`、`σr=.035 rad/s`、`σδ=L σr/max(v,v_min)` 及各自负值），CUDA 并行 rollout，用**冻结 DrivoR scorer**（模仿 NAVSIM PDM 的 NC/DAC/TTC/EP/C 头）与缓存视觉特征整批打分：`S(τ)=log[pNC·pDAC·(5pTTC+5pEP+2pC)]`，`J_i=S(τ0)−S(τ_i)`，`w_i=softmax(−J_i/T)`（T=.016），`U^{j+1}=U^j+Σ w_i ΔU_i`；每轮把更新后的控制序列再 rollout 成 `τ̂^{j+1}` 放入候选池 `C={τ0,τ̂1..τ̂K}`，`K=3` 轮后统一重评并取 `argmin J`，`τ0` 在平局时优先，因此只接受严格提升的修正，否则保留原计划。在 **NAVSIM-v1 navtest 全部 12,146 场景/136 日志**（非反应开环 PDM 代理分，RTX 3090，多 seed，TOAD 复现的 CEM 64×10 对照）上对所有 12 个规划器**无需重训**一致提升：TransFuser 83.41→92.11（+8.70）、LTF 84.15→92.04（+7.89）、MeanFuser 89.03→93.06（+4.03）、GoalFlow 90.13→93.22（+3.09）、DiffusionDrive 90.41→92.46（+2.05）、ManeuverFlow 90.51→93.47（+2.96）、WoTE 88.22→92.55（+4.33）、PDM-Closed 89.99→92.66（+2.67）、Hydra-MDP 90.84→93.42（+2.58）、iPad 91.79→94.03（+2.24）、RAP-DINO 93.81→94.73（+0.92）、**DrivoR 94.65→95.27（+0.62，最高）**；MPPI 在全部 12 上高于 CEM（Hydra-MDP/iPad/RAP-DINO 平均高 0.64）；采样空间消融（DrivoR 256×3）：直接轨迹 `(X,Y,ψ)` 94.35 PDMS/7.38% 曲率违规、`(a,r)` 94.90/6.91%、**`(a,δ)` 95.27/0.00%**；选中轨迹来源：原轨迹 45.6%、Round1 15.4%、Round2 10.3%、Round3 28.7%（中间轮贡献接受修正的 47.2%）；耗时（缓存视觉特征、不含上游骨干）：256×3 为 TransFuser 1.94ms / DrivoR 2.66ms（64→1024 样本 <1/约2ms，轮数近线性增长）。局限：无独立 Limitations；仅 NAVSIM-v1 非反应开环 PDM 代理分 + 冻结 DrivoR scorer，无闭环/反应式/CARLA/真实车（列为未来工作）；迭代优化可能过拟合学习 scorer（用候选池缓解）；提升受 scorer 保真度与初始规划质量限制；固定超参/4s 时域/运动学自行车；`v_min=3` 仅用于转向初始化；RTX 3090 CUDA 实现与缓存特征未发布；无代码/权重/checkpoint/数据/项目页；无 LiDAR/radar/6V/S5 work-zone/LEAD；无安全认证。**S7/S5 轨迹后处理/冻结 scorer 局部优化 watchlist**，不是策略/教师。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Sampling-Based Motion Replanning for End-to-End Autonomous Driving** |
| arXiv/状态 | **2612.26754v1**（2026-12-16；cs.RO 主类+eess.SY；comments 6 pages, 2 figures, 5 tables；无 journal ref；HTML 2 图/5 表；PDF 未下载；paper arXiv nonexclusive-distrib 1.0） |
| 作者/单位 | Yuhong Jiang、Junzhi Zhang、Shijie Zhao、Xinhan Li、Chengkun He、Ruihai Ma；School of Vehicle and Mobility, Tsinghua University；State Key Laboratory of Intelligent Green Vehicle and Mobility, Tsinghua University |
| 代码/许可 | **无公开代码/权重/数据**；abs/HTML 无 code/GitHub/project 链接；GitHub 精确标题搜索 total_count 0（2026-12-18）；无 repo/commit/license；snapshot 4 元数据文件（`FACTS.json`、`repo_audit.json`、`ABSTRACT.md`、`SOURCE.md`），无 `code/`、无 `cpu_check_output.txt` |
| 方法/评测 | 训练-free MPPI 轨迹后处理；运动学自行车模型；N=256/K=3 成对 AR(1) 控制扰动；冻结 DrivoR scorer 缓存视觉特征批量打分；候选池含 τ0 平局优先；NAVSIM-v1 navtest 12,146 场景/136 日志/12 规划器；RTX 3090；CEM/TOAD 对照 |

---

## 2. 方法/结果（论文 HTML v1，未实测）

- **控制初始化/模型**：`τ0` 8 步×0.5s=4s；从相邻 waypoint 估计参考速度、加速度、截断偏航率 `r∈[-r_max,r_max]`（r_max=0.5 rad/s）；`δ=atan(L r/v)`（L=3.089m；仅初始化 v 下限 3 m/s，rollout 用传播速度不设下限）；自行车模型 `dX=v cos ψ, dY=v sin ψ, dψ=(v/L) tan δ, dv=a`，中点航向积分、非负速度钳位、控制先钳位 `a∈[-4,2.4] m/s²`、`δ∈[-0.5,0.5] rad`；`|κ|≤tan δmax/L` 由构造满足，v=0 不能原地转。
- **采样/打分/更新**：每轮 N=256（128 对 ±ΔU）；AR(1) `z_k=ρ z_{k-1}+sqrt(1-ρ²) ξ_k`、`ρ=0.55`、`Δu_k=diag(σa,σδ) z_k`、`σa=.65 m/s²`、`σr=.035 rad/s`、`σδ=L σr/max(v,v_min)`；rollout 与 τ0 同批送入冻结 DrivoR scorer（含 τ0 的候选上下文），`S(τ)=log[pNC pDAC (5pTTC+5pEP+2pC)]`；`J_i=S(τ0)-S(τ_i)`；`w_i=softmax(-J_i/T)`、`T=.016`；`U^{j+1}=U^j+Σ w_i ΔU_i`；每轮更新后 rollout `τ̂^{j+1}` 入池 `C={τ0,τ̂1,...,τ̂K}`；K 轮后统一重评选 `argmin J`，`τ0` 平局优先；算法 1/式 (1)-(8) 已核。
- **评测**：NAVSIM-v1 navtest 全部 **12,146 场景/136 日志**；PDMS；12 个规划器；单冻结 DrivoR scorer；CEM 基线复现 TOAD（64 samples/round × 10 iterations，原接受规则）；RTX 3090；多 seed 均值±标准差；不重训。
- **结果表**：Table I 参数：Np=8、Ts=.5s、L=3.089m、amin=-4/amax=2.4、δmax=.5rad、rmax=.5rad/s、vmin=3m/s、σa=.65、σr=.035、σδ=Lσr/max(v,vmin)、N=256、K=3、ρ=.55、T=.016。Table II（Initial/CEM/MPPI/gain）：TransFuser 83.41/91.40/92.11/+8.70；LTF 84.15/91.35/92.04/+7.89；MeanFuser 89.03/92.13/93.06/+4.03；GoalFlow 90.13/92.13/93.22/+3.09；DiffusionDrive 90.41/92.19/92.46/+2.05；ManeuverFlow 90.51/92.59/93.47/+2.96；WoTE 88.22/91.65/92.55/+4.33；PDM-Closed 89.99/92.01/92.66/+2.67；Hydra-MDP 90.84/92.34/93.42/+2.58；iPad 91.79/93.44/94.03/+2.24；RAP-DINO 93.81/94.47/94.73/+0.92；DrivoR 94.65/94.92/95.27/+0.62。正文：12/12 提升、DrivoR 95.27 最高、DiffusionDrive 20 提案最优 88.07→90.41→MPPI 92.46、MPPI 全高于 CEM（Hydra-MDP/iPad/RAP-DINO 平均 +0.64）。Table III 采样空间（DrivoR 256×3）：`(X,Y,ψ)` 94.35/7.38% CVR、`(a,r)` 94.90/6.91%、`(a,δ)` 95.27/0.00%。Table IV 来源：45.6%/15.4%/10.3%/28.7%。Table V 预算/耗时：64×3 92.11/1.81ms & 95.12/2.30ms；128×3 92.00/1.87 & 95.13/2.45；256×3 92.11/1.94 & 95.27/2.66；512×3 92.03/2.23 & 95.15/3.29；1024×3 91.94/2.67 & 95.16/4.43；256×1 91.14/1.11 & 95.06/1.63；256×2 91.83/1.51 & 95.12/2.15；256×4 92.15/2.36 & 95.13/3.16；256×5 92.20/2.81 & 95.13/3.71（RTX 3090 中位搜索耗时，缓存视觉特征，骨干提取不计）。
- **局限**：无独立 Limitations 章节；仅 NAVSIM-v1 开环非反应 PDM 代理分；冻结 DrivoR scorer（模仿 PDM）非真值；无闭环/反应式/CARLA/真实车；可能过拟合 scorer；固定超参/时域/运动学自行车；v_min=3 仅初始化；RTX 3090 CUDA 实现/缓存特征未发布；无代码/权重/checkpoint/数据/项目页；无 LiDAR/radar/6V/S5 work-zone/LEAD；无安全认证。

---

## 3. 代码/许可/审计/边界

1. **许可**：paper **arXiv nonexclusive-distrib 1.0**；无 code/weights/data repo/license；外部 NAVSIM-v1/NAVSIM 数据、DrivoR scorer、12 个基座规划器、TOAD/CEM/MPPI 组件各自条款；无代码可再分发。
2. **CPU-only 审计（2026-12-18）**：arXiv v1 abs/HTML（Sections III–V、Algorithm 1、Tables I–V）与 GitHub 搜索元数据；snapshot 4 元数据文件；无 `code/`、无 `cpu_check_output.txt`；无代码/权重/数据/PDF 下载；无 GPU/CUDA/CARLA；无 `__pycache__`/`.pyc`；`test_mppi_replanning_contract.py` 通过。
3. **边界**：仅轨迹后处理层（输入已有基座轨迹+冻结 scorer 特征，输出修正轨迹），不是完整策略/教师/环境；依赖外部 NAVSIM、scorer 与基座规划器；无相机/LiDAR/radar/控制执行验证；非 CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5 runtime/LEAD。

---

## 4. 对 S7/S5 的判断

**S7/S5：轨迹后处理/冻结 scorer 局部优化 watchlist，不是部署候选/教师。**
- 可借鉴：以基座轨迹为 warm start 的训练-free MPPI 控制空间细化；运动学自行车+曲率约束采样空间（`(a,δ)` 优于轨迹/偏航率采样）；成对 AR(1) 扰动+跨轮候选池（保留 τ0、平局优先，避免 scorer 过拟合导致退化）；统一重评选择；冻结 scorer 缓存特征+批量打分的毫秒级后处理思路；按场景/样本预算/轮数消融与运行时间报告方式。
- 不可直接用于 S7/S5：无公开代码/权重/scorer/NAVSIM 数据；仅 navtest 开环 PDM 代理分，无闭环/反应式/CARLA/真实车；无 LiDAR/radar/6V/控制/安全认证；非 CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5 work-zone/LEAD；**不改 S7 AlignDrive→SparseDriveV2→HiP-AD 顺序、SafeDriveVLA fallback 或 S5 LEAD/CaRL 教师路线。**

---

## 5. 校验

`experiments/ad_models/test_mppi_replanning_contract.py` 已运行通过（CPU-only；无 GPU/CUDA/CARLA/权重/数据）：
- 快照仅 4 元数据文件（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`）；无 `code/`、无 `cpu_check_output.txt`；无 `__pycache__`/`.pyc`。
- 事实文件：`repos/ad_models/mppi_replanning/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.26754v1（2026-12-16，cs.RO+eess.SY，6 pages/2 figures/5 tables，无 journal ref，paper arXiv nonexclusive-distrib 1.0，6 作者清华大学）；无 code/GitHub/project 链接，GitHub 精确标题搜索 0；snapshot 4 元数据文件。
- 方法（warm start 控制初始化、运动学自行车约束、AR(1) 对称采样、冻结 DrivoR scorer/缓存特征、MPPI 权重更新、跨轮候选池与 τ0 平局优先）、Tables I–V 数值、局限与保守 watchlist 边界；未实测。

### 没证明

- 代码/权重/scorer/NAVSIM-v1 数据复现、12 规划器与 DrivoR scorer 运行、Tables I–V/图1–2 复现、RTX 3090 1.94–2.66ms 实测、闭环/反应式/真实车验证、任何 CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD 迁移或安全认证；**未实测**。
