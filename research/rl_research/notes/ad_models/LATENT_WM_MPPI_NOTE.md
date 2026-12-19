# WM-MPPI / Sampling-based MPC over Latent World Models（arXiv 2612.26579v1；TU Delft/University of Zaragoza；history/action-conditioned causal transformer 潜空间世界模型 + 联合训练物理 state decoder + MPPI 滚动时域规划；SIGReg/LeWorldModel 潜空间目标 + 多步自回归 rollout 监督；mjlab 移动机械臂 + 2 kg 箱子；Reach-Goal/Reach-Goal-Clearance/Push-Box 高于 IQL/TD3+BC 观测成功率；9 图/0 表，paper arXiv nonexclusive-distrib 1.0；无公开代码/权重/数据，GitHub 搜索 0，snapshot 4 metadata files only；S7/S5 潜空间世界模型/MPPI 规划 watchlist；未实测）

更新：2026-12-19  
来源：arXiv **2612.26579v1**（提交 2026-12-16；cs.RO；无 comments/journal ref；HTML **0 表/9 图**（Figs. 1–9）；PDF 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**；HTML 注明 submitted to IEEE for possible publication）；3 作者 Andrei-Carlo Papuc、Diego Martinez-Baselga、Javier Alonso-Mora（TU Delft Cognitive Robotics；University of Zaragoza RoPeRt Group；ONR Global Grant N62909-25-12027 Project SECURE 资助）；无项目/代码/权重/数据 URL；2026-12-19 GitHub 精确标题/短语搜索 **total_count 0**；snapshot **4 元数据文件**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`；无 `code/`、`cpu_check_output.txt`、`commits.txt`）；无权重/数据下载。

结论先行：论文研究**离线潜空间世界模型 + sampling-based MPC（MPPI）**的交互感知规划：观测/动作 MLP 编码器 + **causal transformer** 预测器（自适应 LayerNorm 动作条件、滑动窗口 H=5）自回归预测 T=4 步 latent（不解码/重编码），同时联合训练一个只输出任务相关 15 维物理量的 MLP decoder（base pose、末端 pose、箱子 pose），训练目标沿用 **LeWorldModel/SIGReg** 并改为多步自回归 rollout 监督 + decoder 二次损失。部署时冻结世界模型，用 **MPPI** 在 latent rollout + decoder 物理量上评价任务 cost，执行首动作后滚动重规划；MPPI 用 Halton→高斯扰动、biased weighting + no-input ancillary controller，可只改 planning cost 切换任务。实验在 **mjlab 移动机械臂 + 2 kg 箱子**（3 类专家数据各 5,056 episodes，共 15,168/~21h；64 并行），评测 Reach-Goal、Reach-Goal-Clearance、Push-Box（3 seeds × 100 匹配 episode seeds）：WM-MPPI 在两项 reaching 任务成功率最高，Push-Box 成功率略低于 IQL 但最终箱子平均距离几乎减半；无解析碰撞/执行 guard；仅仿真、无代码/权重/数据、无 CARLA/AD。**S7/S5 潜空间世界模型/MPPI 规划 watchlist；非策略/教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线；未实测**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Sampling-based Model Predictive Control over Latent World Models for Interaction-Aware Planning** |
| arXiv/状态 | **2612.26579v1**（提交 2026-12-16；cs.RO；无 comments/journal ref；HTML 0 表/9 图；PDF 未下载；paper arXiv nonexclusive-distrib 1.0；HTML IEEE submission notice） |
| 作者/单位 | Andrei-Carlo Papuc、Diego Martinez-Baselga、Javier Alonso-Mora — TU Delft Cognitive Robotics / University of Zaragoza RoPeRt；ONR Global N62909-25-12027 Project SECURE；HTML 打印邮箱 |
| 项目/代码/许可 | 无项目/代码/权重/数据 URL；外链仅 DOI 引用与 arXiv feedback；GitHub 搜索 0；snapshot 4 metadata files only；paper arXiv nonexclusive-distrib 1.0；无 repo/LICENSE |
| 方法/评测 | 潜空间世界模型（MLP encoder + causal transformer + AdaLN 动作条件 + 联合 decoder）+ SIGReg/LeWorldModel 多步 rollout 损失 + MPPI（Halton 扰动/biased weighting）；mjlab 移动机械臂+2 kg 箱；3 任务 × 100 seeds × 3 trainings；**未实测** |

---

## 2. 方法/结果（论文 HTML v1，**未实测**）

- **World model**：观测 encoder `E_θ`（MLP，输入 32 维：planar base pose/velocity、6 joint pos/vel、末端 pos+quaternion、箱子 pos+quaternion）→ latent `z∈R^Z`；动作 encoder `A_θ`（MLP）；causal transformer `F_θ`（learned positional embedding、GELU FF、action embedding 经 adaptive LayerNorm 提供 shift/scale/residual gate、causal mask）；滑动窗口 H=5 自回归预测 T=4 步 latent（不逐帧 decode/re-encode）；decoder `D_φ`（MLP）输出 15 维任务相关物理量（base pose、末端 pos+rotvec、箱子 pos+rotvec），不重建完整输入。
- **Training**：沿用 **LeWorldModel / SIGReg（LeJEPA）** 潜空间预测目标，但监督自回归多步 rollout（而非 teacher-forced next-embedding）；`L = L_pred + λ_SIG L_SIG + λ_dec L_dec`，decoder 二次损失，梯度穿过 target embeddings，各组件联合训练。
- **Planning（WM-MPPI）**：部署时世界模型冻结；MPPI 从 nominal 序列采样 K 候选（Halton→高斯，时间上线性插值），latent rollout + decoder 得 `ŷ` 评价任务 cost；rollout-cost-only + **biased weighting** [6]，ancillary controller 为 no-input-actions；只执行首动作、新测量后滚动重规划；序列平移/重复末动作 warm-start；任务目标只通过 planning cost 修改，无需重训动力学。
- **Robot/tasks**：mjlab 移动机械臂（planar base + 6-joint arm）推/绕 2 kg 自由箱子（0.7×0.7×0.5 m，初始中心 (0.5,0,0.25) m）；Δt=0.1 s，H=5/T=4（0.4 s lookback/horizon）；base 速度命令 `(0.5u_x,0.5u_y,u_ψ)`，joint 目标 `q+0.05u_q`；cost：reach `−||p_e−g||² + w_u T Δt ||u||²`（`w_u=0.001`，成功 0.06 m）；clearance 对 base-box 重叠加 `w_c=100` 惩罚（margin 0.05 m）；push 目标在箱子中心外 0.5 m、±30° 偏差，按箱子中心 0.06 m 判成功。
- **Dataset**：kinematic MPPI + ground-truth 动力学专家采集 Far-Goal / Volume-Goal / Relative-Goal 各 **5,056 episodes**（共 **15,168**，每 episode 5 s，64 并行，约 **21 h** 经验，关闭 success termination）。
- **Evaluation/results**：3 任务 × **100 matched seeds** × **3 次不同初始化训练**，10 s timeout；基线 IQL/TD3+BC（d3rlpy，同 encoder/projector 结构、同 H=5 历史、每 episode 4 个 hindsight-relabeled 副本、measured successor state 奖励）。结果：WM-MPPI 在 **Reach-Goal / Reach-Goal-Clearance** 观测成功率最高；**Push-Box** 成功率略低于 IQL 但最终箱子平均距离几乎减半；TD3+BC 方差大；clearance 降低所有方法成功率；误差来自数据覆盖/rollout 误差下进入差表征状态后累积；仅用 learned rollouts，无解析碰撞/执行 guard；成功率数值仅在 Figs. 3–5（正文无数值表）；**未实测**。
- **局限**：仅仿真移动操作；依赖交互数据覆盖与 rollout 精度；MPPI K/R/λ 与层宽/Z 未在 HTML 正文给出；无代码/权重/数据；无实机；非 AD/CARLA；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：无公开 repo/项目页；abs/HTML 无自有代码/权重/数据 URL（仅 DOI 引用/arXiv feedback）；GitHub 精确标题/短语搜索 total_count 0；snapshot 4 metadata files。
2. **许可**：paper **arXiv nonexclusive-distrib 1.0**；无 repo/LICENSE；外部 LeWorldModel/SIGReg（LeJEPA）、MPPI/biased-MPPI、mjlab、d3rlpy/IQL/TD3+BC 各自条款未下载。
3. **CPU-only 审计（2026-12-19）**：abs/HTML 0 表/9 图；无代码可执行；无 mjlab/LeWorldModel/MPPI/d3rlpy/CARLA/PyTorch/GPU/CUDA 运行；无 caches；`test_latent_wm_mppi_contract.py` 通过。
4. **边界**：仅机器人移动操作潜空间世界模型/MPPI 研究；无 CARLA0.9.15/0.9.16/B2D/fixed-rig6V/S5/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：潜空间世界模型 + MPPI 规划 watchlist；不是策略/教师。**
- 可借鉴：状态+动作条件 causal transformer latent rollout（H=5/T=4）与任务 cost 解耦；**只 decode 任务相关物理量**（15 维）而不重建全状态；SIGReg/LeWorldModel 潜空间目标 + 多步自回归 rollout 监督；MPPI biased weighting + no-input ancillary controller 与滚动首动作执行；同一动力学模型通过 planning cost 切换任务；警示数据覆盖/rollout 误差会累积。
- 不可直接用于 S7/S5：仅 mjlab 移动机械臂 + 2 kg 箱子的 7-DoF 操作任务；动作非车辆转向/油门；需自建 15,168 episodes 专家数据与 GPU 仿真/训练；无代码/权重/数据；无感知/fixed-rig6V/S5/LEAD/CARLA 闭环；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_latent_wm_mppi_contract.py` 已运行通过（CPU-only；无 GPU/权重/数据/CARLA）：
- snapshot **4 元数据文件**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`）；无 `code/`、`cpu_check_output.txt`、`commits.txt`；无 caches。
- 关键事实、无代码审计、arXiv nonexclusive 许可、未实测、S7/S5 路线断言通过。
