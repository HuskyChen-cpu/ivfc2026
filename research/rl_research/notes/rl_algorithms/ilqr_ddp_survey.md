# iLQR / DDP / 轨迹优化 survey（2026-12-15 补充）

## 1. 为什么看这个

IVFC 的模型基线已有 DreamerV3/TD-MPC2/PETS/MBPO、MLP dynamics + random/CEM/ensemble MPC（`model_based_survey.md`、`mb_mpc_*`），但还没有系统整理经典 **iLQR / DDP / 轨迹优化**：

- 它们不是从 reward 学策略，而是在**已知/学习的确定性 dynamics 和显式 cost**下，用二阶局部优化求有限时域最优控制序列/反馈增益；
- 对 IVFC 的潜在价值：用车辆运动学/动力学 + 显式 progress/comfort/control-bound cost 生成平滑专家轨迹（BC/离线数据/教师）、作为 AutoMoT/MPC 的 warm start/对照、或在低维场景做 receding-horizon 规划；
- 边界：需要可靠 dynamics 与 cost、对非凸/模型误差/约束敏感、不能替代 RL 的探索/学习 reward、无硬安全保证（除非约束求解+shield）。

## 2. 方法核心

### 2.1 问题形式

给定离散时域 `t=0..N-1`、dynamics `x_{t+1}=f(x_t,u_t)`、running cost `l(x_t,u_t)`、terminal cost `l_f(x_N)`：

```text
min_{u_0..u_{N-1}}  Σ_{t=0}^{N-1} l(x_t,u_t) + l_f(x_N)
```

- **轨迹优化**（open-loop）：给定模型和 cost，直接优化控制序列；可做反馈增益 `K_t` 用于稳定；
- **MPC**：每步只执行最优序列第一个控制，下一时刻用新状态重新优化（receding horizon，需 warm start）；
- 可带约束：控制界 `u_min≤u≤u_max`、状态约束（车道/障碍/速度）、终端约束（stop）；
- 与 RL 区别：无探索、无值函数/奖励学习；需要已知/学习模型；cost 设计仍需人工/IRL/偏好。

### 2.2 iLQR（iterative LQR / Gauss-Newton）

- 对当前轨迹做一阶 dynamics 线性化 `δx_{t+1}≈A_t δx_t + B_t δu_t` 和二阶 cost 近似 `l_xx,l_uu,l_ux`；**忽略 dynamics 的二阶导数**（Gauss-Newton），得到 LQR 子问题：
  - 反向 Riccati：`k_t = -Q_uu^{-1} Q_u`、`K_t = -Q_uu^{-1} Q_ux`；`V_x,V_xx` 递推；
  - 前向 rollout：`u_t^new = u_t + α k_t + K_t (x_t^new - x_t)`，线搜索 α；
  - 迭代到收敛/线搜索失败；需要正则化 `μ` 处理非正定 Q_uu。
- 优点：比 DDP 便宜/稳（无需二阶 dynamics tensor）；适合中等维数、平滑 dynamics/cost；
- 缺点：局部最优、需初始轨迹/线搜索、非光滑/接触/不可微 dynamics 困难；对 cost/dynamics 近似误差敏感。

### 2.3 DDP（Differential Dynamic Programming）

- 原始 DDP（Mayne 1966；Jacobson & Mayne 1970）用完整二阶展开，包括 dynamics 二阶导数 `f_xx,f_ux`；在局部最优附近二次收敛，但计算/实现复杂、非正定处理难；
- **iLQG / iLQR**（Todorov & Li 2005；Li & Todorov 2004）用 Gauss-Newton 近似简化；
- **Control-Limited DDP**（Tassa, Mansard, Todorov, ICML 2014）：每步反向用 box-QP 求 `k_t`（控制界 `u_min≤u≤u_max`），是实际机器人控制常用；
- **约束处理**：Augmented Lagrangian iLQR（AL-iLQR）/ ALTRO（Howell et al., IROS 2019）/ iLQG 惩罚/障碍函数；状态约束/终端约束通过 AL 或 QP；硬约束保证依赖求解器收敛/可行性检查；
- **在线轨迹优化 / MPC**（Tassa et al. IROS 2012；Mayne et al. MPC survey 2000）：iLQR/DDP 作为 MPC 求解器，warm start，短 horizon；高维多障碍需 GPU/实时优化。

### 2.4 与 learned dynamics / model-based RL 的关系

- **PETS**（Chua et al. 2018）：probabilistic ensemble dynamics + MPC（CEM/random shooting），不是梯度 iLQR；
- **MBPO**（Janner et al. 2019）：短 model rollout 训练 SAC；
- **TD-MPC2**（Hansen et al. 2023）：latent dynamics + CEM 规划；
- **DreamerV3**（Hafner et al. 2023）：latent world model + imagination actor-critic；
- 若 dynamics 可微且局部平滑，iLQR/DDP 比 CEM/random shooting 更 sample-efficient（利用梯度/二阶信息），但需要可微模型/代价；对复杂接触/交通规则/不可微事件难。
- 也可用轨迹优化做 **expert/teacher/data generator**（cost 已知时），为 BC/离线 RL 生成专家轨迹或 warm start。

## 3. 关键坑 / 边界

1. **局部最优/初始化敏感**：iLQR/DDP 只保证局部收敛；非凸障碍/多模态需多起点/采样/CEM 混合；线搜索失败/正则化调参常见。
2. **模型误差**：MPC 性能受 dynamics 模型精度限制；学习模型在 OOD 状态外推差；CARLA/实车有延迟/执行器/轮胎非线性/接触，简单 bicycle 模型不够。
3. **约束不是免费**：软 penalty 不保证硬避障/控制界（本地 smoke 中 min obstacle dist .687<R=.8、max|u|=1 边界命中）；精确控制受限需 boxQP（Tassa 2014），状态/安全约束需 AL/QP+CBF/shield；非凸约束可能局部不可行。
4. **代价工程**：需要 cost/l_f 的权重（progress/comfort/terminal stop velocity/lane/obstacle），仍是手工设计；不能自动获得 reward/cost/collision 标签；与 RL 一样需评估 Pareto/舒适/安全。
5. **无探索/无奖励学习**：不是 RL 替代；不能从数据中自动发现任务目标（除非用 IRL/偏好/学习 cost）。
6. **计算/实时**：iLQR 反向 O(N(n^3+m^3))，高维/长 horizon/多障碍可能超 10Hz 预算；在线规划需暖启动/GPU；CARLA adapter/GPU 当前不可用。
7. **无硬安全证明**：轨迹优化可给出局部最优轨迹，但安全仍需可行约束/验证、shield、failure 数据；r16 无 dynamics/动作模型，无法直接套。

## 4. 对 IVFC 的适用性

**潜在用途**

1. **专家轨迹/教师**：用可信车辆模型（double integrator/kinematic bicycle）+ 明确 cost（progress、lane、comfort max decel/jerk、control limits）跑 iLQR/DDP 生成平滑目标轨迹/控制序列，作为 BC/离线 RL 的专家数据或 AutoMoT 对照；比手工规则更平滑、可优化舒适性。
2. **AutoMoT/MPC warm start 或低维规划器**：在简单场景（直线/低速/无复杂交通）用 iLQR-MPC 生成控制，作为 residual RL 的 base/参考；与现有 MLP dynamics MPC/CEM/ensemble 对照。
3. **可微模型 + 学习动力学**：若以后有可微车辆/道路模型，iLQR 可用梯度信息做长 horizon 规划；与 TD-MPC2/Dreamer 的采样规划互补。
4. **舒适性/约束实验**：iLQR 可直接加控制界/终端速度约束（boxQP/AL），研究 max decel/jerk 与 progress 的 Pareto；但需要约束求解器/验证。

**阻塞 / 风险**

1. **r16 缺动作/dynamics 模型/奖励/成本**：iLQR 需要显式 dynamics f 和 cost；r16 只有轨迹/特征，动作需反推，dynamics 不可靠；CARLA/实车需建模/标定；当前主闭环占 GPU。
2. **驾驶非凸/混合动力学**：接触、轮胎滑移、换道/交通参与者、红灯语义、延迟；局部优化+简单模型容易失败；需要多起点/混合规划/学习模型+安全约束。
3. **10Hz/实时计算**：长 horizon/多障碍/在线重规划计算大；当前本机 CPU-only，CARLA 闭环 adapter 未设计；需 GPU/优化/暖启动。
4. **约束/安全**：软 penalty/clip 不是硬保证（本地 smoke 已见穿透/边界命中）；需 boxQP/AL/CBF/shield + 闭环验证；不能因为轨迹优化 cost 低就宣称安全。
5. **benchmark 不对口**：iLQR/DDP 是控制/机器人轨迹优化，不是驾驶 benchmark；无 IVFC/CARLA 验证；仍需与 PPO/SAC/residual 对照。
6. **第一版不需要**：IVFC 当前强基线 PPO/SAC residual + 硬参数/shield 已 92.28/90+；iLQR/DDP 排 **P3** 参考/专家生成工具，不替代 RL 第一版。

**结论（P3）**：iLQR/DDP 是有用的经典模型基规划/轨迹优化工具，适合在已知/可微车辆模型下生成专家/舒适轨迹或做低维 MPC 对照；但当前缺可靠 dynamics/动作/实时闭环，且约束/非凸/模型误差风险高。第一版仍 PPO/SAC residual + 硬 cap/early + shield；以后在 mock/简化车辆模型上可做 iLQR 专家数据或 MPC 对照，不接 CARLA。

## 5. 本地 CPU smoke

`experiments/rl_algorithms/ilqr_double_integrator_smoke/`：二维 double integrator（状态 `[px,py,vx,vy]`，控制 `±1`，dt=.1，N=60），起点 `(0,0,0,0)`、目标 `(4,0,0,0)`、软障碍 `(2,0.55),R=.8`；cost=`||p-goal||²+0.1||v||²+0.05||u||²+20·max(0,R-d)²`、terminal `20||x-goal||²`；Gauss-Newton iLQR+线搜索+控制 clip，45 iter；4 个初始轨迹（零控制+3 随机平滑）。**确定性 toy，不是 control-limited DDP/IVFC。**

| 初始控制 | J_init | J_final | iters | goal pos err | final speed | min_obs_dist | max\|u\| | finite |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| zero | 1280.00 | 271.90 | 45 | .0460 | .2059 | .6869 | 1.000 | True |
| seed 0 | 1457.39 | 271.90 | 45 | .0460 | .2059 | .6869 | 1.000 | True |
| seed 1 | 1310.97 | 271.90 | 45 | .0460 | .2059 | .6869 | 1.000 | True |
| seed 2 | 1014.99 | 271.90 | 45 | .0460 | .2059 | .6869 | 1.000 | True |

- J 1280→271.90（4 runs std 0），全部 finite，**0.74 s** CPU；goal pos err .046；控制边界激活 `max|u|=1.0`；障碍软罚允许穿透（min dist .687<R=.8）；终点速度 .206 非零（terminal 权重只 20，未强制停稳）。
- 说明 iLQR 反向/前向链路可用；**软罚不保证硬避障，clip 不是精确 boxQP，终点速度需更大权重/终端约束**。详见 `experiments/rl_algorithms/ilqr_double_integrator_smoke/README.md`。

## 6. 参考

- Mayne, *A second-order gradient method for determining optimal trajectories of non-linear discrete-time systems*, 1966（DDP 原始）
- Todorov & Li, *A generalized iterative LQG method for locally-optimal feedback control of constrained nonlinear stochastic systems*, ACC 2005（iLQG/iLQR）
- Tassa, Mansard, Todorov, *Control-Limited Differential Dynamic Programming*, ICML 2014（control-limited DDP, boxQP）
- Tassa, Erez, Todorov, *Synthesis and stabilization of complex behaviors through online trajectory optimization*, IROS 2012（online iLQG/MPC）
- Howell et al., *ALTRO: A Fast Solver for Constrained Trajectory Optimization*, IROS 2019（AL-iLQR/约束）
- Mayne et al., *Constrained model predictive control: Stability and optimality*, Automatica 2000（MPC 综述）
- 本线相关：`model_based_survey.md`（DreamerV3/TD-MPC2/PETS/MBPO/MLP-MPC）、`mb_mpc_mock/`、`mb_mpc_cem_mock/`、`mb_mpc_ensemble_mock/`
