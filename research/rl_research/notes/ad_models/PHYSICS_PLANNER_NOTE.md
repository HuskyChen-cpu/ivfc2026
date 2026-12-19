# Physics-Aware Generative Trajectory Planning（arXiv 2612.06910v1；KAIST CCS Graduate School of Mobility；physics-aware flow-matching 规划：白化初始状态约束 PCA 系数 + 可微逆动力学/轮载转移/摩擦椭圆/路缘/功率/转向可行性模型与认证 + terminal QP projection + 摩擦惩罚 SL/RFT + NMPC；闭环 racing reset 0.3/0 km per100km、p50 81ms；paper arXiv nonexclusive-distrib 1.0；无代码/权重/数据 URL，仅 YouTube 视频，GitHub 搜索 0，snapshot 4 metadata files only；S7/S5 物理可行性/生成规划/闭环执行 watchlist）

更新：2026-12-18  
来源：arXiv **2612.06910v1**（提交 2026-12-04；cs.RO；comments **14 pages, 6 figures, 8 tables. Submitted to IEEE Transactions on Vehicular Technology. Video: this https URL**；无 journal ref；HTML **8 表/6 图**（Tables I–VIII；Figs. 1–6）；PDF 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**）；2 作者 Seokjun Lee、Seung-Hyun Kong*（CCS Graduate School of Mobility, KAIST, Daejeon, Korea, 34051；emails `{seokjunlee, skong}@kaist.ac.kr`；*通讯）；仅外部视频 https://youtu.be/Uy2wsY_yqm8；2026-12-18 GitHub 精确标题/phrase 搜索 **total_count 0**；snapshot 4 metadata files only；无代码/权重/数据/PDF 下载。

结论先行：生成式 motion planner 复现示范但**几何误差小≠轮胎力可行**、**单条可行≠闭环可靠执行**（模型/跟踪误差与连续计划不一致），在操控极限尤为关键。**本文 physics-aware flow-matching planner**：context `c=(o,T,x0)`（2s 历史、ego-frame 450m road window、实测状态）→ 6s 轨迹（n=60，Δt=.1s，`(X,Y,ψ)`）并保持初始位姿/平移速度；**白化初始状态约束主系数**（每通道 X/Y/ψ K=15 PCA 基，3K=45；`τ_q=p_q+B_q(σ_q⊙z+μ_q)`，由构造保留初态；yaw 直接生成、sideslip `β=χ−ψ`；grip/drift 共用）；**可微 vehicle-specific feasibility model**：逆动力学、逐轮 load transfer（下限 100N）、载荷敏感摩擦椭圆 `μ_x,w=D_x(F_z,w/F_z0)^(λ_x−1)`、轴容量/组合摩擦利用率 `u_i`（u=1 限制）、5 组 barrier（friction `1−u_i²`、8 road 边界 barrier（4 轮胎接地点×2 边界）、min speed、power、steering authority `1−(θ_f/θ_max)²`）；Spa 人类极限圈验证轮载 RMS 617N（实测 SD 1550N）、摩擦利用率 p95 .96/p99 1.03（固定摩擦圆 1.18/1.38）。认证：`h_k≥0`；recovery admissibility `T_rec=1s/ε_rec=1e-3`；有限恢复可行计划 certified（离散 waypoint 不含采样间/短时违反）；**terminal projection**（flow 后序列 QP 修系数）+ **candidate selection/continuity/plan commitment** + **NMPC**（acados/HPIPM，Gauss–Radau，20Hz，plan age≤2s）。训练：SL flow matching + 摩擦惩罚 `L_SL=L_CFM+λ_dyn(L̄_CFM/L̄_dyn)L_dyn`（λ_dyn=1）+ **RFT**（group16/128 contexts/550 iters/M=8/PPO .05/dual3/log-ratio clip1；网络 width128/4 heads/2 enc/4 flow layers；SL 128 epochs/EMA.99/clip1；AdamW lr5e-5 cosine）。数据：Assetto Corsa BMW F82 M4 RWD 278kW 半热熔胎；14 赛道 3.6–7.0km×20 圈@20Hz=**778k contexts**；Nürburgring GP 5.1km unseen；Magione 2.5km BMW E92 M3 漂移 39min/23 圈/46k contexts/|β|>10° 38%；RTX3090 32 contexts 延迟。结果（论文 HTML v1，**未实测**）：**Open-loop Table I** proposed SL1+RFT+projection+selection train p̄ **95.3%**/u>1 **1.6%**/road **7.0%**/div0%/prog209.8m/ADE2.39m/jerk6.2；unseen p̄ **97.7%**/u>1 2.3%/road5.5%/**p50 65ms/p99 348ms**（raw 42.8/36.9%、u>1 13.1/9.2%、road49.8/58.8%、ADE.79m、p50 16/p99 127ms；PCFM 96.9/99.0% 但 4423/8148ms；ECI 93.9/97.5% 但 1252/2011ms；D-Flow 94.7/92.4% 289/1581ms；Projected Diffusion 84.2/80.1%；Cost Guidance 27.1/30.3%/div51.0%；SafeDiffuser 2.7/3.5%/road97.3%）。**Closed-loop Table II**：train cert **99.7%**/rec0.6%/exc4.7/rst **0.3/100km**（384km 1 reset）/115.9km/h/track0.21m；unseen cert **99.9%**/rec0.1%/exc0/rst **0**（26km）/110.7km/h/track0.18m；**p50 81ms/p99 378ms**；NMPC min-time 参考 speed122.7/118.2km/h；所提 p95 executed friction utilization **0.84 vs 0.91**、best lap +5.4%；D-Flow 97.8/93.8% cert 但 rst3.5/39.1；Projected Diffusion rst93.5/78.8；ECI rst325/1356；raw rst39.1/91.4。**Ablations Table III–V**：waypoints u>1 99.5/99.8% vs decorrelated B-spline 15.0/12.1% vs proposed PCA 13.1/9.2%（ADE .79/2.53m、FDE2.13m、Δv0 0、raw cert63.9/49.2%）；无 initial-state 约束 Δv0 .39m/s/cert 50.6%；CBF .25s 降至 88.3/79.7%（2s 91.4/88.3%）vs projected 95.3/97.7%；single-sample projection open-loop 95.5/98.4% 但 closed-loop resets 15.7/100km；RFT raw cert 48.8→68.3%、road violation 50.0→31.9%、excursions 6.9→4.7、unseen tracking .33→.18m。**Drifting**：RFT raw cert41.6→63.2%；SL 3/10 clean laps vs SL+RFT 9/10/1 reset；excursions 88→12/100km；sideslip tracking7.1°→4.7°；certified plans98.2% cycles。局限：无专门 limitations 节；Assetto Corsa 赛道/漂移 only（非公开道路/CARLA/B2D/fixed-rig/S5/LEAD）；依赖车辆/轮胎/赛道实测参数；离散认证不含采样间/短时违反；recovery plan 无保证；无代码/权重/数据（仅 YouTube）；RTX3090；无实车；**未实测**。**S7/S5 physics-aware flow-matching 轨迹生成/可行性认证/terminal QP projection/friction SL+RFT/NMPC 闭环执行 watchlist；非策略/教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Physics-Aware Generative Trajectory Planning at the Limits of Vehicle Handling** |
| arXiv/状态 | **2612.06910v1**（2026-12-04；cs.RO；comments 14 pages/6 figures/8 tables，Submitted to IEEE TVT，Video link；无 journal ref；HTML **8 表/6 图**；PDF 未下载；paper **arXiv nonexclusive-distrib 1.0**） |
| 作者/单位 | Seokjun Lee、Seung-Hyun Kong* — CCS Graduate School of Mobility, KAIST, Daejeon, Korea, 34051；emails `{seokjunlee, skong}@kaist.ac.kr`；*通讯 |
| 项目/代码/许可 | 无自有项目页/代码/权重/数据 URL；仅外部视频 https://youtu.be/Uy2wsY_yqm8；GitHub 搜索 0；snapshot 4 metadata files only；paper arXiv nonexclusive-distrib 1.0；外部 Assetto Corsa/BMW/acados/HPIPM/基线各自条款未下载 |
| 方法/评测 | physics-aware flow-matching + whitened initial-state-constrained PCA 系数（K=15/channel）+ 可微可行性模型/认证 + terminal QP projection + 摩擦惩罚 SL/RFT + NMPC；Assetto Corsa 14 赛道 778k contexts/Nürburgring unseen/Magione drift 46k；RTX3090；**未实测** |

---

## 2. 方法/结果（论文 HTML v1，**未实测**）

- **输入/输出**：`c=(o,T,x0)`：2s 实测历史、ego-frame 前方 450m 道路窗口、实测状态 x0；输出 n=60 步 Δt=.1s（6s）`(Xk,Yk,ψk)`，初始位姿与平移速度由构造满足。
- **Representation**：白化、初始状态约束 PCA 主系数（q∈{X,Y,ψ}，K=15/channel，3K=45；`τ_q=p_q+B_q(σ_q⊙z+μ_q)`）；yaw 直接生成、β=χ−ψ；保留模态限制高频、yaw rate/steer/wheel speeds 不直接匹配。
- **Feasibility/certification**：逆动力学 + 逐轮 load transfer + 载荷敏感摩擦椭圆 `μ_x,w=D_x(F_z,w/F_z0)^{λx−1}`、`μ_y,w` + 轴容量/组合利用率 u_i；5 组 barrier（friction、8 road、min speed、power、steering）；车辆质量/几何/制动/轮胎来自定义，CG height/downforce/lateral transfer/axle-load offsets 拟合实测轮载；Spa wheel-load RMS617N（SD1550N）、摩擦利用 p95.96/p99 1.03（固定摩擦圆1.18/1.38）。认证 `h_k≥0` + recovery `T_rec=1s/ε=1e-3`；离散 waypoint 限制；若预算内无 certified 则 last certified plan（bounded commitment）后最小违反 recovery plan（无保证，统计 rec%）。
- **Training/inference/setup**：SL flow matching + friction penalty λ_dyn=1（`L_dyn=E[t²/n Σ max(0,u_k−1)²]`）；RFT group16/128 contexts/550 iters/M=8/PPO .05/dual3/log-ratio clip1/velocity-field anchor；SL128 epochs/EMA.99/clip1；network width128/4 heads/2 enc/4 flow layers；history11/road features8；AdamW lr5e-5 cosine；inference certify→terminal QP projection→candidate selection/continuity/plan commitment→NMPC（Gauss-Radau+SQP HPIPM/acados，20Hz，plan age≤2s）。Assetto Corsa BMW F82 M4 RWD 278kW semi-slick；14 赛道×20laps@20Hz=778k contexts（blocks 2000，1/10 validation）；Nürburgring GP 5.1km unseen；Magione 2.5km BMW E92 M3 漂移 39min/23laps/46k contexts/|β|>10°38%；RTX3090 32 contexts 测延迟。
- **Table I open-loop**：proposed SL1+RFT+projection+selection train p̄95.3%/u>1 1.6%/road7.0%/div0%/prog209.8m/ADE2.39m/jerk6.2；unseen p̄97.7%/u>1 2.3%/road5.5%/p50 65ms/p99 348ms；raw train 42.8%/13.1%/49.8%/0%/210.4m/.79m/6.1，unseen 36.9%/9.2%/58.8%/16ms/127ms；PCFM 96.9/99.0% at4423/8148ms；ECI 93.9/97.5% at1252/2011ms；D-Flow 94.7/92.4% at289/1581ms；Projected Diffusion 84.2/80.1%；Cost Guidance 27.1/30.3%/div51.0%；SafeDiffuser 2.7/3.5%/road97.3%；SafeFlow 71.9/67.8%/div25.4%；SafeFlowMatcher 40.8/35.9%；UniConFlow 24.6/27.1%；SAD-Flower 53.3/52.9%。
- **Table II closed-loop**：proposed train cert99.7%/rec0.6%/exc4.7/rst0.3 per100km/speed115.9km/h/track0.21m；unseen cert99.9%/rec0.1%/exc0/rst0/speed110.7/track0.18m；p50 81ms/p99 378ms；NMPC min-time ref speed122.7/118.2km/h；p95 executed friction utilization0.84 vs0.91、best lap +5.4%；D-Flow 97.8/93.8% cert/rst3.5/39.1；Projected Diffusion rst93.5/78.8；ECI rst325/1356；SafeFlowMatcher 40.7/36.3%；UniConFlow 22.9/24.0%；raw rst39.1/91.4。
- **Table III–V**：waypoints u>1 99.5/99.8%；control rates ADE10.03/11.90m/FDE34.77m；PCA no initial constraint Δv0.39m/s/cert50.6%；B-spline 97.0/98.0%/raw7.6/5.5；DCT99.6/100%/0.6/0；decorrelated B-spline15.0/12.1%/raw62.9/56.2；proposed PCA13.1/9.2%/ADE.79/2.53m/FDE2.13m/raw63.9/49.2。Table IV: proposed pbar95.3/97.7%,u>11.6,road7.0,prog209.8,jerk6.2,p50 65ms；single-sample no selection95.5/98.4%,u>11.2,road5.9,19ms；single-sample projection SL0 95.9/97.7%,35ms；CBF .25s 88.3/79.7%,u>12.3,road14.8；CBF2s 91.4/88.3%；CBF SL0 82.8/75.8%；closed-loop single-sample projection SL0 resets15.7/100km vs proposed SL0 0.2；SL1+RFT CBF+selection cert96.8/96.2%,rec5.0/6.1%,rst1.3/2.5。Table V SL0 63.9/49.2|42.8/36.9|13.1/9.2|49.8/58.8|210.4|93.8/96.9；SL1 63.9/54.3|48.8/45.5|4.7/4.2|50.0/54.0|204.5|93.8/96.1；SL0+RFT80.7/57.1|68.4/47.1|3.9/4.2|31.3/53.4|206.3|93.8/96.4；SL1+RFT80.5/61.1|68.3/52.8|2.3/2.9|31.9/47.4|206.7|95.3/97.7；RFT raw cert48.8→68.3%、road violation50.0→31.9%、excursions6.9→4.7、unseen tracking .33→.18m。
- **Drifting**：BMW E92 M3 street tires Magione 39min/23laps/46k/|β|>10°38%；wheel-load RMS650N；u p95.95/p99 1.01；RFT raw cert41.6→63.2%；46.7% planned states >10°；SL3/10 clean laps vs SL+RFT9/10/1reset；excursions88→12/100km；sideslip tracking7.1°→4.7°；certified plans98.2% cycles；每弯 sideslip>10°。
- **局限/审计**：无专门 limitations 节；Assetto Corsa 赛道/漂移 only（非公开道路/CARLA/B2D/fixed-rig/S5/LEAD）；依赖车辆/轮胎/赛道实测；离散认证不含采样间/短时违反；recovery plan 无保证；无代码/权重/数据（仅 YouTube 视频）；RTX3090 延迟；无实车；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：无自有项目页/代码/权重/数据 URL；仅外部 YouTube 视频 https://youtu.be/Uy2wsY_yqm8；2026-12-18 GitHub 搜索 0；snapshot 4 metadata files only。
2. **许可**：paper **arXiv nonexclusive-distrib 1.0**；无代码/权重 LICENSE；外部 Assetto Corsa/BMW F82 M4/E92 M3/acados/HPIPM/10 个 diffusion-flow baselines 等各自条款未下载。
3. **CPU-only 审计（2026-12-18）**：arXiv v1 abs/HTML（8 表/6 图；comments 14 页/6 图/8 表）+ YouTube 链接（未观看/未下载）+ GitHub 搜索 0；snapshot 4 metadata files only；无代码可执行；无 Assetto Corsa/RTX3090/GPU/CARLA 运行；无 caches；`test_physics_planner_contract.py` 通过。
4. **边界**：Assetto Corsa 赛道/漂移 physics-aware flow-matching planning + NMPC 执行研究；非 S7 fixed-rig 6V+5 radar/S5/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：physics-aware flow-matching 轨迹生成 + vehicle-specific 可行性认证 + terminal QP projection + friction-aware SL/RFT + NMPC 闭环执行 watchlist；非策略/教师。**
- 可借鉴：初始状态约束 PCA 主系数避免 waypoint/控制率误差放大；可微逆动力学/逐轮载荷转移/载荷敏感摩擦椭圆/路缘/功率/转向 barrier；terminal QP projection + candidate selection/continuity/plan commitment；friction penalty SL + RFT（group16/550 iters）提升 raw 可行性与闭环可靠性；开环认证 vs 闭环 resets 解耦评测；NMPC/acados/HPIPM 20Hz。
- 不可直接用于 S7/S5：仅 Assetto Corsa 赛道 racing/drifting（14 赛道+Nürburgring unseen+Magione drift），非公开道路/CARLA/城市/S5 施工区；车辆/轮胎/道路 mesh/轮载参数专用；离散认证不含 between-sample/短时违反；recovery plans 无保证；无代码/权重/数据（仅 YouTube）；无实车/本地 GPU 复现；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_physics_planner_contract.py` 已运行通过（CPU-only；无 GPU/CUDA/权重/数据/CARLA）：
- snapshot 仅 4 个元数据文件（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`）；无 `code/`、`cpu_check_output.txt`、`commits.txt`、`__pycache__`、`.pyc`、`.pytest_cache`。
- 关键事实、数值、未实测、S7/S5 路线断言通过。
