# Observation robustness survey：SA-MDP / ATLA / RORL

更新：2026-12-13  
范围：观测扰动/传感器 bias 下的鲁棒 RL；只读论文与代码，不启动 CARLA。  
目的：解释前面 bias 实验为什么“加特征/加噪声/归一化”都不稳，并给出下一轮可测试的训练期方法。

## 1. 问题定义

标准 MDP 假设 agent 看到真实状态 `s`。实际系统看到 `o = s + b + ε`：

- `b`：常值/慢变 bias（标定误差、安装偏差、车道线检测系统偏移）；
- `ε`：零均值噪声/延迟/遮挡；
- `o` 与 `s` 不是一一对应，单条轨迹内 `b` 与初始状态误差可能混叠。

前面 Round 80–96 的 mock 结论：

- 常值 lateral ±0.5 / heading ±0.1 比 noise 2.0 更伤（-15.5 / -5.4 vs -7.5）；
- bias randomization、oracle bias 特征、bias curriculum、全维/分维/固定尺度归一化、差分观测都没有稳定收益；
- reset 均值校准在起点零均值时有效，但依赖先验/独立参考；系统性定位 bias 无法靠平均消除。

这些结果说明：**只改输入表示或训练分布，不等于让策略对观测扰动鲁棒**。下面三篇给出更“有原则”的训练期方案。

## 2. SA-MDP：state-adversarial MDP（NeurIPS 2020）

- 论文：Huan Zhang, Hongge Chen, Chaowei Xiao, Bo Li, Mingyan Liu, Duane Boning, Cho-Jui Hsieh. *Robust Deep Reinforcement Learning against Adversarial Perturbations on State Observations*. NeurIPS 2020.  
  https://arxiv.org/abs/2003.08938
- 核心：
  - 把观测扰动建模为 adversary `ν(s)`，环境仍从真实 `s` 转移，但策略看到 `ν(s)`；
  - 扰动集合 `B(s)` 有界（对应传感器误差范围）；
  - 提出 policy regularization：让 `π(a|s)` 与 `π(a|ν(s))` 的 KL/动作差在扰动集合内尽量小；
  - 可加到 PPO/DDPG/DQN；不需要 adversary 网络，只需在训练时采样/优化扰动。
- 结论：
  - 分类任务常用的 adversarial training 在 RL 里经常无效；
  - SA-MDP 正则在强白盒攻击下显著提升鲁棒性；
  - 在某些环境，鲁棒策略在**无攻击**时也更好（正则带来平滑）。
- 对 IVFC：
  - 可以把 `B(s)` 设为 `|Δlateral|≤0.5 m`、`|Δheading|≤0.1 rad`、`|Δspeed|≤0.5 m/s`；
  - 在 PPO loss 里加 `KL(π(.|s) || π(.|s+δ))` 或动作 L2，`δ` 从 `B(s)` 采样/优化；
  - 这是**训练期**方法，不是推理期 shield；仍可与 SafetyMonitor 叠加。

## 3. ATLA：learned optimal adversary（ICLR 2021）

- 论文：Huan Zhang, Hongge Chen, Duane Boning, Cho-Jui Hsieh. *Robust Reinforcement Learning on State Observations with Learned Optimal Adversary*. ICLR 2021.  
  https://arxiv.org/abs/2101.08452  
  代码：https://github.com/huanzhang12/ATLA_robust_RL
- 核心：
  - 固定策略时，可学习一个 adversary 得到最坏观测扰动；
  - ATLA 交替训练 adversary 和 agent（adversary 用 policy gradient 更新）；
  - 受 SA-MDP 分析启发，**history（过去状态/动作）** 对鲁棒性有帮助；LSTM policy 在攻击下更稳。
- 结论：
  - learned adversary 比手工攻击强；
  - 交替训练在连续控制上达到当时的 SOTA 鲁棒性；
  - 但计算量约为普通训练的数倍（adversary 前向/反向）。
- 对 IVFC：
  - CARLA rollout 很贵，ATLA 的在线对抗训练成本高；
  - 更现实的是先在 mock/离线数据上做 ATLA，确认收益，再考虑 CARLA 串行窗口；
  - history/LSTM 方向与我们 RecurrentPPO 的负结果不冲突：RecurrentPPO 在 clean 上更差，但在**观测扰动**下可能更稳，需要单独测。

## 4. RORL：offline conservative smoothing（NeurIPS 2022）

- 论文：Rui Yang, Chenjia Bai, Xiaoteng Ma, Zhaoran Wang, Chongjie Zhang, Lei Han. *RORL: Robust Offline Reinforcement Learning via Conservative Smoothing*. NeurIPS 2022.  
  https://arxiv.org/abs/2206.02829
- 核心：
  - 离线 RL 的保守性会让策略对观测扰动更脆；
  - 在数据集支撑附近对 policy/value 加平滑正则，并对 OOD 状态做保守估计；
  - 在 D4RL 等离线基准上兼顾保守性与观测扰动鲁棒性。
- 对 IVFC：
  - 适合 r16 专家数据/合成转移的离线阶段；
  - 如果离线数据只有专家轨迹、覆盖窄，平滑正则会受限于数据支撑；
  - 不是第一版在线 CARLA 方案，但可作为“离线预训练 + 在线微调”的鲁棒性补充。

## 5. 相关但未细读

- *Robust Reinforcement Learning in POMDPs with Incomplete and Noisy Observations*（arXiv:1902.05795）：用模型/belief imputation 处理缺失与噪声观测；偏 model-based，计算重，暂不作为第一版。
- 传感器标定文献（如视觉-惯性/外参标定）主要解决 extrinsic/intrinsic，不是“车道相对 lateral/heading 的常值 additive bias”；不能直接替代状态估计/校准。

## 6. 为什么前面的 bias 实验会失败

| 方法 | 为什么不够 |
|---|---|
| bias randomization | 只是无结构 DR；常值 bias 的 worst-case 没被覆盖，clean 还会退化 |
| oracle bias 特征 | 增加 nuisance 维度，不保证策略对扰动平滑；优化可能忽略 |
| bias curriculum | 改善正 bias 的分布覆盖，但负 bias/clean 退化，seed 方差大 |
| 全维/分维 running norm | 改变尺度/中心，但不提供绝对参考；还会放大 bias/noise |
| 固定尺度缩放 | 线性缩放不改变相对 bias 影响；没有 worst-case 正则 |
| 差分观测 | 差分无偏，但 base controller 仍用绝对带 bias 观测，residual 权限不足 |
| reset 校准 | 依赖起点零均值/known offset；系统性定位 bias 无法平均 |

## 7. 对 IVFC 的建议（按优先级）

1. **工程校准优先**：如果 r16 起步分布/定位精度允许，先做 reset/known offset 校准；这是最便宜、最可解释的。
2. **训练期鲁棒性第二**：在 mock PPO 上加 SA-MDP 正则（bounded `δ`，动作/KL penalty），3 seeds，评估 clean/noise/bias/delay；不要直接上 CARLA。
3. **需要更强对抗再试 ATLA**：但计算量高，必须与主训练串行；先用 mock 验证，且记录 adversary 强度/训练稳定性。
4. **离线阶段可试 RORL**：等 r16 转移构造器可用后，在 IQL/CQL/Cal-QL 上加平滑正则；不要在没有真实转移前空跑。
5. **history/LSTM 只在观测扰动是主因时试**：RecurrentPPO 在 clean 上已负结果，但可做“bias/noise 下 vs MLP”的专项对照。
6. **始终保留 shield/no_calib 兜底**：训练期鲁棒性不能替代 SafetyMonitor；评估必须同时看 on/off、干预率和 off-road。

## 8. 下一轮可执行的最小实验

- `sa_mdp_ppo_mock/`：
  - PPO α=.15，50k，3 seeds；
  - 每个 minibatch 采样 `δ_lat ∈ [-0.5,0.5]`、`δ_head ∈ [-0.1,0.1]`（可加 speed）；
  - loss = PPO loss + β * MSE(π_mean(s), π_mean(s+δ))（或 KL）；
  - β 扫 {0.1, 0.5, 1.0}，评估 clean/lat+0.5/head+0.1/both；
  - 对照 baseline 92.9/77.67/87.83/70.90。
- 若 SA-MDP 在 mock 上把 bias 条件拉回 85–90 且 clean 不崩，再考虑 CARLA 串行窗口；否则回到校准+shield。

## 9. 链接

- SA-MDP: https://arxiv.org/abs/2003.08938
- ATLA: https://arxiv.org/abs/2101.08452 ；代码 https://github.com/huanzhang12/ATLA_robust_RL
- RORL: https://arxiv.org/abs/2206.02829
- POMDP noisy observations: https://arxiv.org/abs/1902.05795
