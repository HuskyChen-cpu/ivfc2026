# DynaDreamer：自车动力学增强 BEV 世界模型与零样本跨底盘适应（物理神经 ODE/轮胎模型+单轨参数头；CarDreamer CARLA0.9.15；paper-only 无代码；跨底盘 WM watchlist）

更新：2026-12-16  
来源：arXiv **2607.13410v3**（v3 2026-12-13，v2 2026-09-11，v1 2026-07-15；14 页/9 表/7 图；cs.RO；paper **arXiv nonexclusive-distrib 1.0**；无 venue/comments）；作者 Zhidong Wang、Jingsong Liang、Zirui Li、Zhan Chen、Han Yu、Chen Lv*（南洋理工大学 Singapore；*通讯）；**paper-only 无公开 DynaDreamer repo/代码/权重/数据**（GitHub 标题检索 0；论文无代码 URL；实验基于单独的 CarDreamer 平台，root 许可为 UC Regents **非商业研究/教育**、CARLA0.9.15 Town03，已在本轮作为环境单独审计）；无 GPU/CARLA/权重运行；结果均论文报告（**未实测**）。  
结论先行：DynaDreamer 关注**BEV 世界模型（WM）的跨底盘泛化**：BEV WM 中观测转移把自车运动与环境动力学纠缠，且不同底盘在相同动作下产生不同观测 warp，消耗建模容量并降低想象精度。DynaDreamer 在 **STORM Transformer WM** 上，从车载**自车状态/动作历史**（窗口 K=15）在线通过**物理信息 neural-ODE 编解码器 + 神经轮胎力模型**提取 dim64 的 **ego-dynamics context ψ_t**，同时用参数头估计动态一致的单轨底盘参数（`m, I_z, l_f, l_r, C_f, C_r, δ_max`，7 参数；可识别组合 `C_f/m, C_r/m, l_f C_f/I_z, l_r C_r/I_z, l_f, l_r, δ_max`）；**参考底盘参数只在训练时监督**（α_param=0.1、α_aux=1.0），部署无需底盘参数/车辆 ID；ψ_t 经 **AdaLN** 条件化 WM 序列模型/无观测先验，并在想象中由 ODE predictor 刷新；可选 **hazard shield**（horizon10、latent samples4、threshold0.3/margin0.1、Nhold10）。信息论分析（理想假设下）表明条件化可从 WM 转移熵和 prior–posterior KL 中移除自车运动项。实验在 **CarDreamer CARLA0.9.15 Town03** 低维特权 **BEV 64×64（4 语义层：road map/waypoints/ego/surrounding vehicles）** + **2D 连续动作 [a_acc,a_steer]∈[-1,1]** @10Hz 的城市任务（hard left/right turns、roundabout）进行：17 个训练车型变体（Sedan/SUV/Van/Truck 4 类）+ PhysX 域随机化；零样本测试未见 **Fusorosa 巴士**（轴距5.63m）与 **Microlino 微型车**（轴距1.52m）；1e5 交互步、3 训练种子、每条件 2 评测种子×100 episodes。论文报告：S1/S2/S3 success **0.79/0.57/0.85** vs STORM **0.54/0.26/0.75**（平均 success 相对 STORM **+42%**，无 shield +32%）；S1 WM KL **8.1** vs STORM 10.6（但零样本 KL 12.8 不低于 STORM 12.5、H≥5 PSNR 增益<1dB）；参数 abs/ident 误差 S1 0.19/0.17、S2 0.92/0.22、S3 2.77/0.56；模型 **24.45M**（context3.38M）、RTX5090 **5.0ms**/p95 5.7ms（STORM19.92M/3.2ms）；hazard shield S1 0.71→0.79（p=0.001），零样本增益不显著（p=0.12/0.30）；Microlino 上 DynaDreamer/STORM 种子范围重叠。局限：理想假设（弱激励/时变负载/渲染遮挡）、绝对参数尺度不可识别、轮胎力为有效模型而非真轮胎曲线、无实车验证；CarDreamer/CARLA0.9.15 低维特权 BEV+2D 动作非 S7 fixed-rig6V/传感器感知/B2D/S5 work-zone；**S7/S5 跨底盘/世界模型动力学条件化 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Ego-Dynamics-Augmented World Model for Autonomous Driving with Zero-Shot Cross-Embodiment Adaptation** |
| arXiv/状态 | **2607.13410v3**（v3 2026-12-13，v2 2026-09-11，v1 2026-07-15；14 页/9 表/7 图；cs.RO；paper **arXiv nonexclusive-distrib 1.0**；无 venue/录用声明） |
| 作者/单位 | Zhidong Wang、Jingsong Liang、Zirui Li、Zhan Chen、Han Yu、Chen Lv*（School of Mechanical and Aerospace Engineering, Nanyang Technological University；Han Yu 兼 College of Computing and Data Science, NTU） |
| 代码/数据 | **paper-only 无公开 DynaDreamer repo/代码/权重/数据集**（GitHub 标题检索 0；论文无代码 URL）；依赖 **CarDreamer**（单独 repo `ucd-dare/CarDreamer`，自定义 UC Regents 非商业许可，CARLA0.9.15 Town03）与 STORM/DreamerV3；无代码/权重下载/无运行 |
| 依赖 | CarDreamer+CARLA0.9.15；STORM/DreamerV3/SAC 风格 latent WM RL；neural ODE/轮胎模型；上游条款独立 |

---

## 2. 方法/结果（论文，未实测）

- **任务/观测/动作**：CarDreamer CARLA0.9.15 Town03 城市任务（hard left/right turns、roundabout），IDM/MOBIL 背景交通，10Hz；BEV 128×128×3 下采样 **64×64**，4 语义层（road map、planned waypoints、ego vehicle、surrounding traffic vehicles）；连续动作 `[a_acc,a_steer]∈[-1,1]`；episode 终止于碰撞/500步超时/越界/到达目的地。
- **方法**：基于 STORM Transformer WM。**ego-dynamics encoder-decoder**：窗口 K=15 自车状态/动作 → MLP/GRU128/128/proj64 → ψ_t dim64；参数头 64-64-7 输出单轨参数（m,I_z,l_f,l_r,C_f,C_r,δ_max）；neural tire MLP 3-32-32-1 + residual MLP+resblock 72-128-6；ODE step0.1s、accel gain3m/s²、K_pred5、nominal m/I_z/l_f/l_r=1800/1350/1.4/1.6、C_f/C_r=60/55kN/rad、δ_max70°、steering gain 1.0/0.9/0.8/0.7@0/20/60/120km/h；参考参数训练监督（α_param0.1/α_aux1.0），推理无需底盘/ID；ψ_t 经 AdaLN 注入 WM 序列模型/prior，在想象中由 ODE predictor 刷新；optional hazard shield（horizon10/samples4/threshold0.3/margin0.1/Nhold10）。
- **训练/评测设置**：17 个训练车型（Sedan: Coupe/MKZ/Mustang/TT/Model3；SUV: Patrol21/Patrol/Wrangler/e-tron；Van: Ambulance/Sprinter/T2/T2 21；Truck: Euro HGV/Firetruck/Cybertruck/CarlaCola），零样本 Fusorosa 巴士与 Microlino 微型车；PhysX 随机化 mass×U[0.8,1.5]、drag×U[0.7,1.3]、friction×U[0.5,1.5]、damping×U[0.7,1.4]、CoM±0.15m/±0.05m、steering limit×U[0.85,1.15]、tire stiffness×U[0.7,1.3]；1e5 交互步 Town03、replay1e5、warmup1024、3 训练种子、eval 2 seeds×100 episodes/条件。

| 结果（论文，未实测） | 数值 | 说明 |
|---|---|---|
| Table IV 任务 success/collision/return | S1 训练池 DynaDreamer **0.79±0.04/0.20±0.05/641±15**（w/o shield 0.71±0.07/0.29±0.07/572±35）；S2 Fusorosa 巴士 **0.57±0.02/0.42±0.02/500±26**；S3 Microlino **0.85±0.06/0.10±0.03/690±29** | STORM S1/S2/S3 **0.54±0.11/0.26±0.11/0.75±0.12**（coll 0.35/0.63/0.21）；DreamerV3 0.32/0.14/0.44；VD-STORM 0.25/0.17/0.27；w/o context S1 0.56±0.01；PP-PID 非学习参考 0.80/0.60/0.88；平均 S1-S3 success 较 STORM **+42%**（w/o shield +32%，avg0.69±0.03，所有消融变体更低）；Microlino 上 DynaDreamer/STORM 种子范围重叠；hazard shield S1 0.71→0.79（McNemar p=0.001），零样本同向不显著（bus p=0.12、Microlino p=0.30），越界增加≤0.028 |
| Table V 跟踪/平滑 | S1 lateral0.25±0.01m/heading5.3±0.5°/HF>1Hz0.27±0.05；S2 0.30±0.03/5.9±0.5/0.16±0.03；S3 0.35±0.02/6.1±0.3/0.37±0.02 | STORM S1 0.27±0.05/5.3±1.1/0.39±0.02；S2 0.27±0.08/5.0±0.8/0.26±0.06；S3 0.31±0.05/5.7±0.8/0.48±0.04；PP-PID 巴士 lateral0.48m（nominal0.17）；DynaDreamer 平均转向率 53–65% STORM；低通滤波去 36–60% 高频功率/~1/3反转，success 变化≤0.04（Microlino −0.06） |
| Table VI WM 质量（KL/H5/H15） | S1 STORM 10.6±1.4/20.0±0.6/16.8±0.4；DynaDreamer w/o shield **8.1±0.5/22.2±0.4/19.3±0.2**；w/o Neural-ODE7.1/22.8/19.6；w/o Lparam8.2/22.4/19.4；w/o Modulation7.0/22.8/19.8；w/o Multi-step9.0/22.2/19.2；w/o context11.6/19.7/16.7；DreamerV3 28.1/17.5/15.0 | 零样本 ZS w/o shield KL12.8±0.9/H5 18.6±0.3/H15 16.7±0.1 vs STORM12.5±0.7/18.3±0.1/16.1±0.1：**零样本 PSNR 增益<1dB、KL 不低于 STORM** |
| Table VIII 参数识别（abs/ident） | S1 DynaDreamer w/o shield0.19±0.02/0.17±0.01；S2 0.92±0.16/0.22±0.00；S3 2.77±0.57/0.56±0.07 | 绝对参数因尺度对称不可识别；可识别组合一致；有效轮胎力律（离线重拟合饱和6.6°对 ego-state 误差改变<1.5%），不是真轮胎曲线 |
| Table IX 成本 | DynaDreamer **24.45M** 参数（context3.38M），**5.0ms** p95 5.7ms RTX5090（无 shield） | STORM19.92M/0/3.2/4.2ms；VD-STORM20.18M/0.16M/4.4/5.6ms；参数+22.7% |

---

## 3. 代码级审计/许可/边界

1. **可用性**：**paper-only**，GitHub 标题检索 0、论文无代码 URL；snapshot 仅元数据 4 文件（FACTS/repo_audit/ABSTRACT/SOURCE）；无代码/权重/数据可运行；`test_dynadreamer_contract.py` 静态检查通过。实验平台 CarDreamer 单独 repo 有代码（本轮环境审计），但其 root license 为非商业研究/教育许可且 CARLA0.9.15。
2. **许可**：paper arXiv nonexclusive-distrib 1.0；无 DynaDreamer 代码许可；依赖 CarDreamer（UC Regents 非商业）与 STORM/DreamerV3/CARLA 上游条款；HF/数据未下载。
3. **局限**：低维特权 BEV 64×64+2D 连续动作，Town03 固定转弯/环岛任务；非传感器固定 rig 6V/1600×900+LiDAR/radar，无 B2D/leaderboard/CARLA0.9.16 闭环，无实车验证；假设理想化（弱激励、时变载荷、遮挡）；绝对底盘参数不可识别；零样本 Microlino 种子范围重叠、WM 零样本 KL 未优于 STORM、hazard shield 零样本不显著；无 S5 work-zone/LEAD。

---

## 4. 对 S7/S5 的判断

**S7/S5：跨底盘/世界模型动力学条件化 watchlist，不是部署候选/教师。**
- 可借鉴：① 用自车状态/动作历史在线估计自车动力学/底盘上下文，条件化 latent WM 的 prior/转移，缓解 BEV 中 ego-motion 与环境动力学纠缠；② 参考物理参数仅训练监督、部署不需底盘参数/ID，用于多车型零样本适应思路；③ neural-ODE + 轮胎力参数头 + AdaLN 注入 + ODE 想象刷新 + hazard shield 的设计；④ 消融显示上下文、参数监督、多步预测、AdaLN 调制各有贡献，但也显示零样本 WM 质量提升有限。
- 不可直接用于 S7/S5：无代码/权重；低维特权 BEV+2D 动作 CarDreamer/CARLA0.9.15，非固定 rig 6V/传感器感知/规划器/B2D；CarDreamer 非商业许可；假设与现实 gap、参数不可识别、零样本部分不显著、无实车；无 S5 work-zone/LEAD；**不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 5. CPU-only 校验

`experiments/ad_models/test_dynadreamer_contract.py` 已运行通过（读 snapshot/论文/元数据事实，CPU only，无 GPU/CARLA/权重/数据）：

```text
OK: DynaDreamer paper/metadata/license contract check (CPU only).
  arXiv 2607.13410v3 (v1 2026-07-15/v2 2026-09-11/v3 2026-12-13, 14 pages/9 tables/7 figures, cs.RO; arXiv nonexclusive-distrib 1.0; no venue; NTU Singapore)
  paper-only: no DynaDreamer repo/code/checkpoints/data (GitHub search 0); built on CarDreamer CARLA0.9.15 (separate noncommercial repo audited Round 214); no local execution
  method STORM WM + physics-informed neural-ODE encoder/tire model/7-param single-track chassis head context (training-only reference params) via AdaLN, ODE refresh in imagination, optional hazard shield
  results TableIV success S1 0.79/0.57(S2 Fusorosa bus)/0.85(S3 Microlino) vs STORM0.54/0.26/0.75 (avg +42%, 32% w/o shield); 24.45M params/5.0ms RTX5090
  caveats privileged 64x64 BEV+2D continuous action Town03 tasks, WM zero-shot KL not lower, Microlino seed overlap, no real-vehicle/B2D/fixed-rig6V/S5; cross-embodiment dynamics watchlist; 未实测
```

事实文件：`repos/ad_models/dynadreamer/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`；基础环境见 `CARDREAMER_NOTE.md`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2607.13410v3、14页/9表/7图、arXiv nonexclusive-distrib 1.0、作者/单位、无 venue；
- paper-only 无 DynaDreamer repo/代码/权重/数据（GitHub 检索0）；
- 方法（STORM+neural ODE/轮胎模型/单轨参数头/AdaLN/ODE 刷新/hazard shield）、CarDreamer CARLA0.9.15 Town03 设置、结果表 IV/V/VI/VIII/IX 与 caveat；
- 无 S7 fixed-rig6V/S5 work-zone/实车验证边界。

### 没证明

- DynaDreamer 代码/权重/数据复现；CarDreamer/CARLA0.9.15 运行与训练评测；VRAM/延迟复测；S7/S5 迁移与实车验证；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2607.13410>
- `repos/ad_models/dynadreamer/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_dynadreamer_contract.py`
- `CARDREAMER_NOTE.md`（基础环境 CarDreamer）
