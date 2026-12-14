# 逆强化学习 / 奖励学习 survey（IRL，2026-12-15 补充）

## 0. 相关补充：偏好学习

- 另一条 reward learning 路线是 **preference-based RL / RLHF**（Christiano 2017、PEBBLE 2021、IPL 2023、DPO/IPO 2023）：不要求逐 step reward 或 expert action，而是从轨迹段 pairwise 偏好学 reward/策略；本地合成 reward-model smoke 显示 clean 可恢复特征权重、系统性 comfort bias 20% 会把 comfort 权重 .4→.81、regret 升 22×。详见 `preference_based_rl_survey.md`、`preference_reward_model_smoke/`。与 IRL 一样，偏好数据也不能凭空提供缺失的 collision/off-road cost 标签。

## 1. 范围与元信息

**为什么现在看 IRL**：r16 的主要阻塞之一是缺少可靠的 reward/collision/cost 标签（离线 RL、离线 model-based、离线 safe RL 都被卡住）。IRL 试图**从专家轨迹反推一个能解释专家行为的奖励函数**，理论上可以把“专家数据”转成 reward 代理，再送入离线 RL / 评估。本 survey 聚焦：

| 方法 | 论文/实现 | 核心 |
|---|---|---|
| **MaxEnt IRL** | Ziebart, Maas, Bagnell, Dey, *Maximum Entropy Inverse Reinforcement Learning*, AAAI 2008（无 arXiv；经典论文） | 用最大熵路径分布建模专家；线性 reward feature；soft optimal policy；凸优化但需内层 RL / 频繁前向求解 |
| **AIRL** | Fu, Luo, Levine, *Learning Robust Rewards with Adversarial Inverse Reinforcement Learning*, ICLR 2018，**arXiv:1710.11248** | 对抗式 GAIL 变体 + potential shaping `h(s)`，试图恢复对 dynamics 变化稳健的 reward；需 online 采样/对抗训练 |
| **IQ-Learn** | Garg, Chakraborty, Cundy, Song, Geist, Ermon, *IQ-Learn: Inverse soft-Q Learning for Imitation*, **NeurIPS 2021 Spotlight**，**arXiv:2106.12142v4** | 学单个软 Q 函数，隐式同时表示 reward 和 policy；非对抗；offline/online IL 都支持；可恢复 reward；官方 `Div99/IQ-Learn`（现 `Div-Infinity/IQ-Learn`，**research-only license**，涉及 Stanford 专利声明） |
| **LS-IQ** | Al-Hafez, Tateo, Arenz, Zhao, Peters, *LS-IQ: Implicit Reward Regularization for Inverse Reinforcement Learning*, **arXiv:2303.00599**（2023） | 分析平方范数隐式 reward 正则（policy+expert 混合分布下等价于平方 Bellman error + 有界 χ² 散度）；正确处理 absorbing states；可用逆动力学从 observation-only 数据学习；官方 `robfiras/ls-iq`（MIT） |
| Preference-based RL（相邻） | Christiano et al., *Deep RL from Human Preferences*, NeurIPS 2017，arXiv:1706.03741；DPO（Rafailov et al., 2023，arXiv:2305.18290）为 LLM 偏好优化 | 从**成对偏好**而非环境 reward 学奖励；需要人工/规则比较数据；不是 r16 现有数据形态 |

> 本线 `imitation_survey.md` 只把 GAIL/AIRL 列作 imitation 1.0.1 库能力；这里补充 IRL 的算法/边界，不重复 BC/DAgger 细节。

## 2. 问题设定

给定 MDP `(S, A, P, r, γ)`、专家轨迹 `D_E = {(s_t, a_t, s_{t+1})}`，假设专家策略 π_E 在某个未知 reward r 下近似最优。IRL 学 r（或隐式 r），使 π_E 相对其他策略最优；IL 再利用 r 学 π。

- 经典 MaxEnt IRL（Ziebart 2008）：`max_r min_π E_{ρ_E}[r] - (E_{ρ_π}[r] + H(π))`（reward 最大化 + 策略熵正则）；在 feature 线性 reward 下对 feature 期望做凸优化，需反复解 forward RL；**reward 只在专家占用/feature 支撑上可辨识**，存在加性势函数 shaping 与尺度/偏置歧义。
- AIRL（2018）：把 GAIL 的判别器奖励 `log D` 换成带 shaping 的 reward，目标是恢复“dynamics-invariant” reward，但仍是 min-max 对抗训练；在 IVFC 离线状态下没有 online 环境交互难度大。
- IQ-Learn（2021）：利用 soft Bellman 逆算子把 `(π, r)` 一一映射到 `(π_Q, Q)`：`V*(s) = log Σ_a exp Q(s,a)`（discrete），`r(s,a) = Q(s,a) - γ E_{s'}[V*(s')]`；对 Q 做**非对抗**优化，避免 min-max 不稳定。连续空间用 SAC actor 近似 `π_Q`；offline 训练用专家 transition 估计 `(1-γ) E_{p0}[V]`（`E[V(s)-γV(s')]`）以缓解初始状态过拟合。
- IQ-Learn offline χ² 目标（论文 Eq. 12）：

```text
min_Q  -E_{ρ_E}[ Q(s,a) - V*(s) ]
       + 1/(4α) E_{ρ_E}[ (Q(s,a) - γ V*(s'))² ]
```

（论文 §5.3 指出该 offline 目标与 **zero-reward CQL** 形式相同；说明它同时有保守 Q/占用匹配的解释，不是纯有监督 reward 回归。）

- 隐式 reward 恢复：`r_hat(s,a,s') = Q(s,a) - γ V*(s')`（论文 Eq. 11）。
- LS-IQ（2023）：指出 IQ-Learn 类隐式 reward 正则（平方范数）在 policy+expert 混合分布下可理解为平方 Bellman error 最小化 + expert 与混合分布间有界 χ² 散度；修正 absorbing state 处理；提出用 inverse dynamics model 从没有 expert action 的 observation-only 轨迹学 reward（重要：r16 恰好缺少原始控制动作，只有轨迹/特征，这个方向理论上相关，但逆动力学本身需要带动作数据训练/验证）。

## 3. 论文证据（IQ-Learn 为主）

- **Offline IL**（CartPole/Acrobot/LunarLander）：在极少专家轨迹（1 条轨迹）下接近/达到专家；比 BC/ValueDICE/EDM/AVRIL 更省数据。
- **MuJoCo 单专家轨迹（Table 3，IQ vs Expert）**：
  - Hopper 3546.4 vs 3532.7；Half-Cheetah 5076.6 vs 5098.3；Walker 5134.0 vs 5274.5；Ant 4362.9 vs 4700.0；Humanoid 5227.1 vs 5312.8；
  - 对照 GAIL/DAC/ValueDICE 明显更低（例如 Humanoid ValueDICE 644.5、GAIL 232.6）。
- **Atari**（20 expert demos）：Space Invaders 到专家，Pong/Breakout 接近专家；比 SQIL 高 3–7× 归一化分数，~300k steps 收敛（Q-learning 类需 >1M steps）；GAIL/ValueDICE 1M 步仍接近随机。
- **Recovered reward**：Hopper 学到的 reward 与真实 reward Pearson **0.99**；5×5 GridWorld（30 demos）可视化 recovered reward；鲁棒性：对初始状态/目标分布 shift 表现好，可作 meta-learner。
- **局限**（论文 §8）：recovered reward **依赖环境 dynamics**，不能简单跨 dynamics 迁移；专家数据可能含错误，错误会传播；自动驾驶等应用需考虑安全性和不确定性；未来工作是把 reward 显式化。LS-IQ 进一步针对 absorbing states 和 observation-only 逆动力学问题改进。

## 4. 对 IVFC 的适用性

**潜在价值**

1. **直接对应 r16 无 reward 标签**：若把专家控制器轨迹视为“隐式最优”，IRL 可以给出 transition-level reward 代理 `r_hat(s,a,s')` 或检验手工 reward 设计（progress/lane/comfort）是否与专家行为一致，作为离线 RL 的辅助信号。
2. **LS-IQ 的 observation-only 方向**：r16 没有原始 throttle/brake/steer（只有 traj/route/特征，动作只能反推），用逆动力学从状态轨迹恢复潜在动作/奖励理论上契合；但逆动力学必须额外训练/验证（可能需要 CARLA 或带控制日志的数据），不能凭 r16 状态自己保证。
3. **非对抗/稳定**：IQ-Learn 单 Q 目标比 GAIL/AIRL 简单，且 offline 目标与 CQL 有联系，可与现有离线 RL 线结合。

**关键风险 / 阻塞（必须写进实验边界）**

1. **专家并非 IRL 假设下的最优**：r16 是控制器/采集策略日志，可能包含人为规则、保守制动、路线偏置、传感器误差；IRL 会把这些“策略 quirks”当成 reward，学到的 reward 不等于任务目标。Noisy/多源专家会显著降低 reward 恢复（本地 toy 已看到 Pearson .84→.30）。
2. **缺少动作与可靠 dynamics**：IRL 需要 `(s,a,s')`；r16 只有轨迹/特征，动作反推有系统偏差（此前 r16_transitions 文档已指出）。offline IQ-Learn 仍假设 `s'` 来自真实 dynamics；dynamics mismatch（proxy env vs 实车/仿真）会让隐式 reward 变成 dynamics-dependent。
3. **不能恢复未观测的安全/成本标签**：r16 没有碰撞、off-road、红灯违规的失败数据；从专家-only 数据学到的 reward 无法给出 cost/collision 信号，也无法替代 safe RL 的 cost 标签审计（`offline_cost_critic_mock` 已证明 residual-only cost step=0 → critic 退化）。安全仍靠显式 cost/failure 数据 + cost critic + shield。
4. **reward 歧义**：加性势函数/尺度/偏置不可辨识（本地 toy 中 r_hat 随 α 缩放/偏移，只保留排序）；IRL reward 只覆盖专家占用与特征支撑，OOD 区域的 reward 不可靠。
5. **规模/数据**：r16 数据在远端（约 18.27 GiB）本地不可用；真实离线 IRL 需要先有可挂载数据与 train/val 划分。IQ-Learn 官方实现是 research-only license + 专利声明，不能直接复制进产品/训练代码；LS-IQ 官方 MIT，但仍是学术实现（Python/torch）。
6. **BC 已经很强**：IVFC 专家 mock 上 BC 93.3，与 PPO 93.6 接近；IRL 的增量价值需要证明在**偏差/分布 shift/新目标**上优于 BC，而不是在专家数据集上再做一次模仿。

**结论（优先级 P2/P3）**：IRL 是解决“r16 没 reward”的**研究性补充**，不是第一版；第一版仍 BC/DAgger/PPO/SAC + shield。若继续：先在有可靠模拟器/代理动作的 mock 或 CARLA 小数据上验证 IQ-Learn/LS-IQ 恢复的 reward 是否与手工 reward 的排序/特征一致；再谈用其做离线 RL 辅助。没有 failure/cost 数据之前，IRL 不能解决安全标签缺失。

## 5. 本地 CPU smoke

`experiments/rl_algorithms/iqlearn_gridworld_smoke/`：5×5 tabular GridWorld（25 状态 ×4 动作，goal 右下，`r=1` 当 `s'==goal`），按 IQ-Learn offline Eq. 12 实现 tabular Q（`V=logsumexp`，Adam lr .03，2000 步，α=.5/1/5，3 seeds；clean 专家 vs 10% 噪声专家）。**按论文公式独立实现的玩具，不是官方代码，不是 IVFC/CARLA。**

3 seeds mean：

| 数据 | alpha | BC success | IQ success | avg steps | reward Pearson | reward AUC | goal_gap |
|---|---:|---:|---:|---:|---:|---:|---:|
| clean | 0.5 | 1.000 | 1.000 | 4.17 | 0.840 | 0.993 | 0.106 |
| clean | 1.0 | 1.000 | 1.000 | 4.17 | 0.840 | 0.993 | 0.127 |
| clean | 5.0 | 1.000 | 1.000 | 4.17 | 0.838 | 0.987 | 0.155 |
| noisy eps=0.1 | 0.5 | 1.000 | 1.000 | 4.17 | 0.309 | 0.836 | 0.379 |
| noisy eps=0.1 | 1.0 | 1.000 | 1.000 | 4.17 | 0.309 | 0.836 | 0.431 |
| noisy eps=0.1 | 5.0 | 1.000 | 1.000 | 4.17 | 0.295 | 0.832 | 0.490 |

- 全部 finite；18 次训练共 **11.09 s** CPU。
- IQ-Learn 能从 Q 抽取 greedy 策略 24/24 到 goal；隐式 reward 对真实 goal 转移有正排序（clean AUC .99；noisy AUC .83）；但 **BC 在 toy 上也 100%**；noisy expert 明显降低 Pearson；绝对尺度随 α 变。详见 `iqlearn_gridworld_smoke/README.md`。

## 6. 参考

- Ziebart et al., *Maximum Entropy Inverse Reinforcement Learning*, AAAI 2008.
- Fu, Luo, Levine, *Learning Robust Rewards with Adversarial Inverse Reinforcement Learning*, ICLR 2018, https://arxiv.org/abs/1710.11248
- Garg et al., *IQ-Learn: Inverse soft-Q Learning for Imitation*, NeurIPS 2021, https://arxiv.org/abs/2106.12142 ；代码 https://github.com/Div99/IQ-Learn （重定向至 `Div-Infinity/IQ-Learn`，research-only license）
- Al-Hafez et al., *LS-IQ: Implicit Reward Regularization for Inverse Reinforcement Learning*, 2023, https://arxiv.org/abs/2303.00599 ；代码 https://github.com/robfiras/ls-iq （MIT）
- Christiano et al., *Deep Reinforcement Learning from Human Preferences*, NeurIPS 2017, https://arxiv.org/abs/1706.03741
- 相邻本地实验：`imitation_survey.md`（BC/DAgger/GAIL 库）、`offline_cost_critic_mock`（cost 覆盖瓶颈）、`r16_transitions/README.md`（r16 proxy actions/reward 假设）
