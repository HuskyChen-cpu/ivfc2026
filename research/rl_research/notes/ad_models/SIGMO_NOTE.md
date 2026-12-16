# SIGMO：Sigmoid 门控交互感知运动规划（Honda Research Institute USA/UIUC；Polygate 多特征 sigmoid 让行评分 + MPPI 风险门控；窄通道/汇入/ MetaDrive 150 场景与 F1Tenth 15Hz 实机；CC BY-NC-ND 4.0 非商用禁衍生；Submitted to IEEE；paper-only 无代码/权重；interaction-aware planning watchlist）

更新：2026-12-17  
来源：arXiv **2611.14414v1**（2026-11-10；cs.RO；comments **Submitted to IEEE**；无 journal reference；HTML 全文 **4 编号表/6 图**；PDF 未下载、页数未本地核验；paper **CC BY-NC-ND 4.0**；无 venue/journal ref）；作者 Avinash Singh、Manish Saroya、Fatemeh Cheraghi Pouria、Faizan Tariq、Jovin D'sa、David Isele、Yosuke Sakamoto、Sangjae Bae（Honda Research Institute, USA, Inc., San Jose, CA；University of Illinois Urbana-Champaign）；**paper-only**：abs/HTML 无 repo/project/code/weights/data URL，摘要仅提供外部仿真/硬件实验视频链接；GitHub 精确标题检索 **0**（2026-12-17）；snapshot 仅 4 元数据文件；无本地 GPU/MetaDrive/Waymo/F1Tenth 仿真或实车运行（**未实测**）。  
结论先行：论文提出 **SIGMO（Sigmoid Gated Interaction-Aware Motion Planning）**，用于窄通道多行人、密集车流汇入等交互密集场景，目标是可解释、可扩展多 agent、可适应其他 agent 行为且不过度保守/冻结。两个贡献：① **Polygate 多项式 sigmoid 让行评分**：用物理直觉特征（TTC、加速度和、接近速度比/车身距离/路径接近度）以 sigmoid 函数解析估计周围 agent 的 yield 概率/分数；参数与权重（Table I）：TTC（μ3.0s,τ0.5,+）、Σa（μ0,τ1.0,-）、closing-speed ratio c（μ0,τ1.0,-）、path π（μ0,τ3.0,+）、body-radius proximity d_body（μ4.0,τ0.5,+）；组合权重 `w_Σa=.30`、`w_speed=.40`、`w_TTC=.80`、`w_I=.20`、`w_path=.10`、`w_base=.90`、`P_bar=.30`。② **SIGMO 规划器**：将 Polygate 作为风险乘子/门控集成进 MPPI 滚动时域规划器，可配合任意轨迹预测（包括朴素非交互恒定预测），在拥挤场景中主动 nudge/让行与防御性退让；名义代价（Table II）包括横向目标跟踪、横向速度阻尼、速度偏差、控制量（加速度+转向²）、jerk、转向率、车道保持、边界违背软惩罚、终端目标；MPPI 2000 采样、2 次迭代、10 步 horizon。评测：两个交互密集仿真场景——窄通道（行人 4 类 same_dir/oncoming/crossing/loitering、隐藏 cooperativeness `c∈[0,1]`、d_react=8m、d_avoid=8m）与密集车流汇入；各 Monte Carlo N=100；基线 MPPI、Oracle-yield（真实 cooperation 参数）、Oracle-traj（完美响应预测上界）；泛化：MetaDrive 150 个场景（由 Waymo Open Motion 初始化的左/右转、车道跟随/变道、T/四向路口、高速汇入），基线 IANN-MPPI（MPPI+Social GAN 交互，仅在 merge 训练）；硬件：1/10 比例 F1Tenth 赛车室内赛道（坡道+汇入车道），Asus NUC 15 Pro Intel ARC GPU/NPU + Hokuyo 10LX LiDAR，平均 15Hz。结果（论文 HTML，未实测）：**Table III Monte Carlo N=100** 窄通道：SIGMO Succ **73%**/Coll 25%/T.O 2%/Min-d .36m/t_comp 70.6s/Stall 13.7s vs MPPI 69%/26%/5%/.37m/71.8s/18.1s、Oracle-yield 70/30/0/.36/69.0/11.3、Oracle-traj 93/7/0/.57/66.5/8.2；汇入 packed：SIGMO **38%**/2%/T.O 60%/.62m/21.6s vs MPPI 26%/2%/72%/.82m/23.1s、Oracle-yield 49/1/50/.51/20.3、Oracle-traj 69/6/25/.26/19.0；论文称窄通道 +4% 成功率、stall time −24.3%（18.1→13.7s）且碰撞率未升；汇入 +12% 成功率、timeout 转成功、min distance −0.2m；理想响应 Oracle-traj 上界仍仅窄通道 93%、汇入 69%。**Table IV MetaDrive 150 场景**：SIGMO Succ **92.7%**/Coll 7.3%/OOR 0.0%/T.O 0.0% vs IANN-MPPI 89.3/10.7/0.0/0.0；论文称把 3.4% 碰撞（与 IANN-MPPI 相比）转为成功，碰撞主要发生在高速/汇入。**F1Tenth 实机**：平均处理频率 **15Hz**（2000 MPPI 采样/2 优化迭代/10 步 horizon）；MPPI 汇入失败而 SIGMO 成功；SIGMO 出现 “surrender-long/short” 行为（尝试超车后及时放弃并从行人后方汇入）。审计/边界/局限：**paper-only** 无 repo/project/代码/权重/数据；GitHub 精确标题检索 0；snapshot 4 元数据文件；`test_sigmo_contract.py` 通过；paper **CC BY-NC-ND 4.0（非商用/禁衍生）**；外部 MPPI/IANN-MPPI/Social GAN/Waymo Open Dataset/MetaDrive/F1Tenth/Hokuyo/Asus/Intel 条款独立；Submitted to IEEE（无录用/journal ref）；局限：交通交互模型较简单（4 类行人/隐藏 cooperativeness，不代表真实人类行为）；SIGMO 建立在无硬碰撞约束的 MPPI 上、无形式化安全保证（Polygate 可作附加惩罚移入 MPC 等硬约束方案）；仿真场景有限（窄通道/汇入、MetaDrive 150）；实机仅 1/10 F1Tenth 室内 15Hz、无全尺寸/道路验证；无 CARLA0.9.16/B2D0.0.4/fixed-rig6V+LiDAR+5radar/S5 work-zone/LEAD。**S7/S5：interaction-aware planning/safety watchlist**（可借鉴可解释 Polygate 让行评分+风险门控用于 S7/S5 汇入/窄通道/交互规划与成本设计；不是 S7 6V 部署候选或 S5 教师；不改 AlignDrive→SparseDriveV2→HiP-AD 顺序、SafeDriveVLA 单前视 fallback 或 S5 LEAD/CaRL 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **SIGMO: Sigmoid Gated Interaction-Aware Motion Planning** |
| arXiv/状态 | **2611.14414v1**（2026-11-10；cs.RO；comments Submitted to IEEE；无 journal ref；HTML 4 编号表/6 图；PDF 未下载、页数未本地核验；paper CC BY-NC-ND 4.0） |
| 作者/单位 | Avinash Singh、Manish Saroya、Fatemeh Cheraghi Pouria、Faizan Tariq、Jovin D'sa、David Isele、Yosuke Sakamoto、Sangjae Bae（Honda Research Institute, USA, Inc., San Jose, CA；University of Illinois Urbana-Champaign） |
| 代码/数据 | **paper-only** 无 repo/project/代码/权重/数据 URL；摘要仅外部仿真/硬件视频链接；GitHub 精确标题检索 0；snapshot 4 元数据文件；无本地 GPU/MetaDrive/Waymo/F1Tenth 仿真或实车运行 |
| 方法/评测 | Polygate 多项式 sigmoid 让行评分（5 特征+组合权重）集成 MPPI 风险乘子/门控；名义代价横向目标/阻尼/速度/控制/jerk/转向率/车道/边界/终端；窄通道行人/密集汇入 Monte Carlo N=100、Oracle-yield/Oracle-traj；MetaDrive 150 场景 vs IANN-MPPI；F1Tenth 1/10 实机 15Hz |

---

## 2. 方法/结果（论文 HTML，未实测）

- **方法**：见上（Polygate 参数/权重、SIGMO MPPI 风险门控、名义代价、MPPI 2000 采样/2 iters/10 步、仿真/实机设置）。
- **关键结果**：

| 结果（未实测） | 数值/内容 | 说明 |
|---|---|---|
| Table III 窄通道/汇入 | 窄通道 SIGMO Succ73%/Coll25%/T.O2%/Min-d .36m/t_comp70.6s/Stall13.7s vs MPPI69/26/5/.37/71.8/18.1；汇入 SIGMO38%/2%/60%/.62/21.6 vs MPPI26/2/72/.82/23.1 | 窄通道 +4% 成功/stall −24.3%；汇入 +12% 成功/超时转成功；Oracle-traj 93%/69% 上界 |
| Table IV MetaDrive | SIGMO Succ92.7%/Coll7.3%/OOR0.0%/T.O0.0% vs IANN-MPPI89.3/10.7/0/0 | 150 场景；把 3.4% 碰撞转成功 |
| F1Tenth 实机 | 平均 15Hz；2000 采样/2 迭代/10 步 horizon；MPPI 汇入失败 vs SIGMO 成功；surrender-long/short | 1/10 室内赛道，无全尺寸/道路 |
| 局限/许可 | 交通交互模型简单；MPPI 无硬碰撞约束/无形式安全保证；实机仅 1/10 F1Tenth 室内；CC BY-NC-ND 4.0 非商用禁衍生；无代码/权重；Submitted to IEEE 无录用；非 CARLA0.9.16/B2D/S7/S5/LEAD | 未实测 |

---

## 3. 代码级审计/许可/边界

1. **可用性/许可**：**paper-only**；无 repo/project/code/weights/data URL；摘要仅指向外部仿真/硬件视频；GitHub 精确标题检索 0；无根 LICENSE 可核；paper **CC BY-NC-ND 4.0（非商用/禁衍生）**；外部 MPPI/IANN-MPPI/Social GAN/Waymo Open Dataset/MetaDrive/F1Tenth/Hokuyo/Asus/Intel 条款独立；comments Submitted to IEEE（无录用/journal ref）；snapshot 4 元数据文件；`test_sigmo_contract.py` 通过；无本地 GPU/仿真/硬件运行。
2. **代码级边界**：无源码/配置/权重，无法 AST/执行/复现；Table I–IV 与实机结果均论文 HTML 报告。
3. **边界**：MPPI 滚动时域交互运动规划方法（非 CARLA/6V 环境/端到端 VLA/planner benchmark）；仿真为自建窄通道/汇入 + MetaDrive 150 场景；硬件仅 1/10 F1Tenth；无 CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD。

---

## 4. 对 S7/S5 的判断

**S7/S5：interaction-aware planning/safety watchlist，不是部署候选/教师。**
- 可借鉴：① 用少量物理直觉特征（TTC/加速度和/接近速度比/路径/body-radius 距离）构成可解释 sigmoid 让行评分，并在 MPPI 中作为风险乘子，兼顾主动 nudge 与防御退让；② 交互建模不依赖学习型 agent 预测器，可配合任意/恒定轨迹预测，适合作为 S7/S5 交互规划基线/成本项参考；③ 用 Oracle-yield/Oracle-traj 上界分解“交互估计误差 vs 响应预测误差”，并在 MetaDrive 150 场景与 IANN-MPPI 对比；④ F1Tenth 15Hz 轻量部署验证可参考其效率设定。
- 不可直接用于 S7/S5：paper-only 无代码/权重/数据；交通 agent 模型简单（4 类行人/隐藏 cooperativeness）；基于无硬约束 MPPI、无形式安全保证；实机仅 1/10 室内低速；paper CC BY-NC-ND 4.0 非商用/禁衍生；无 CARLA0.9.16/B2D0.0.4/fixed-rig6V+LiDAR/5radar/S5/LEAD；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线。

---

## 5. CPU-only 校验

`experiments/ad_models/test_sigmo_contract.py` 已运行通过（CPU-only 读 snapshot/论文 HTML 元数据，无代码/权重/数据/GPU/MetaDrive/Waymo/F1Tenth）：

```text
OK: SIGMO paper/HTML metadata/license contract check (CPU only).
  arXiv 2611.14414v1 (2026-11-10, cs.RO, comments Submitted to IEEE; HTML 4 numbered tables/6 figures; PDF not downloaded; paper CC BY-NC-ND 4.0; Honda Research Institute USA/UIUC; 8 authors)
  paper-only: no repo/project/code/weights/data URL (abstract external simulation/hardware videos only); GitHub exact-title search 0; snapshot 4 metadata files; no GPU/MetaDrive/Waymo/F1Tenth simulation or hardware run
  method: SIGMO Polygate sigmoid yield-score interaction features (TTC mu3.0/tau0.5 +, accel-sum mu0/tau1.0 -, closing speed mu0/tau1.0 -, path pi mu0/tau3.0 +, body-radius proximity mu4.0/tau0.5 +; weights wSigma a .30/wspeed .40/wTTC .80/wI .20/wpath .10/wbase .90/Pbar .30) integrated into MPPI receding-horizon planner as risk multiplier/gate; nominal costs lateral goal/lateral velocity/speed/control/jerk/steer rate/lane/boundary/terminal; arbitrary/constant trajectory predictions
  results (paper HTML, 未实测): Table III Monte Carlo N=100 narrow passage SIGMO Succ73%/Coll25%/T.O2%/Min-d.36m/tcomp70.6s/stall13.7(43) vs MPPI 69/26/5/.37/71.8/18.1(47), Oracle-yield70/30/0/.36/69.0/11.3, Oracle-traj93/7/0/.57/66.5/8.2; merge SIGMO38/2/60/.62/21.6 vs MPPI26/2/72/.82/23.1, Oracle-yield49/1/50/.51/20.3, Oracle-traj69/6/25/.26/19.0; stall -24.3%, merge +12% success; Table IV MetaDrive 150 scenarios SIGMO Succ92.7/Coll7.3/OOR0.0/T.O0.0 vs IANN-MPPI89.3/10.7/0/0; F1Tenth 1/10 indoor 15Hz, MPPI fails merge vs SIGMO
  caveats: simple pedestrian/agent interaction models; MPPI lacks hard collision-avoidance constraints/no formal safety guarantee; simulation scenarios limited; hardware only 1/10 F1Tenth indoor, no full-size/road; paper CC BY-NC-ND 4.0 noncommercial/no-derivatives; no code/weights/data; non-CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD; interaction-aware planning/safety watchlist; not S7/S5; 未实测
```

事实文件：`repos/ad_models/sigmo/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2611.14414v1（2026-11-10）、cs.RO、comments Submitted to IEEE、无 journal ref、HTML 4 编号表/6 图、PDF 未下载、paper CC BY-NC-ND 4.0、作者/单位；
- paper-only 无 repo/project/code/weights/data（摘要仅外部视频链接），GitHub 精确标题检索 0；
- 方法（Polygate 特征/权重、MPPI 风险门控、名义代价）、Table I–IV/F1Tenth 结果与局限；未实测。

### 没证明

- 代码/权重/数据复现、窄通道/汇入 Monte Carlo/MetaDrive/F1Tenth 结果复现、实时 15Hz 实际部署、全尺寸车辆/道路验证或 S7/S5 迁移。**未实测**。
