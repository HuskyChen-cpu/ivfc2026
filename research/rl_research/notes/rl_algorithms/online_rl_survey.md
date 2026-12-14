# 在线 RL 算法 survey：PPO / SAC / TD3 / DQN / A2C / IMPALA（+ GRPO）

面向 IVFC 的连续控制（throttle/brake/steer）与高维观测（4 帧 RGB + 1ch BEV）。  
说明：公式只保留理解/实现所需的核心；完整推导看论文。所有“适配”判断都假设先有 Gymnasium/CARLA wrapper。

## 0. 先看动作空间

| IVFC 可选动作 | 维度 | 适合算法 | 备注 |
|---|---|---|---|
| 低层控制 `throttle[0,1], brake[0,1], steer[-1,1]` | 3 连续 | SAC/TD3/PPO | **第一版推荐**；需互斥/速率限制/安全层 |
| 加 `reverse, hand_brake` | 3 连续 + 2 离散 | 混合动作（需自定义） | 第一版固定为 False，减少探索维度 |
| 6×2 轨迹 waypoints | 12 连续 | SAC/TD3/PPO | 动作相关性强，探索难；需要轨迹平滑/约束 |
| 5 类 decision token | 1 离散 | DQN/PPO-discrete | 只表达高层意图；低层仍要控制器 |
| 20×2 route | 40 连续 | 不推荐直接 RL | 维度高、语义强，适合监督/规划 |

结论：**低层 3 维连续控制 + residual** 是最小可行入口；decision token 更适合做高层选项/辅助分类，不要拿它当唯一动作。

## 1. PPO（Proximal Policy Optimization）

- 论文：https://arxiv.org/abs/1707.06347
- 类型：on-policy、actor-critic、policy gradient。
- 核心：限制策略更新幅度，避免一步更新毁掉策略。朴素策略梯度对步长敏感；PPO 用 clipped surrogate：
  `L_CLIP = E_t[min(r_t(θ) A_t, clip(r_t(θ), 1-ε, 1+ε) A_t)]`
  其中 `r_t = π_θ(a_t|s_t) / π_θold(a_t|s_t)`，`A_t` 用 GAE(λ) 估计；总损失通常加 value loss（可 clip）和 entropy bonus。
- 训练流程：
  1. N 个并行 env 采样 `T` 步；
  2. 用当前 value 计算 GAE/returns；
  3. 对同一批数据做 K 个 epoch、多个 minibatch 的 clipped 更新；
  4. 丢弃旧数据，重复。
- 优点：实现简单、稳定、并行友好；连续/离散都能用；不依赖 replay；对 reward scale 相对宽容（仍需 normalization）。
- 坑：sample efficiency 低于 off-policy；超参（clip、lr、epoch、batch、GAE）敏感；并行 env 多时吞吐高但 CARLA 单实例很重；on-policy 不能复用旧数据。
- IVFC 适配：
  - **residual PPO**：动作 = 小修正 Δa，策略用对角高斯；从 0 均值初始化；对 Δa 做 tanh/缩放；奖励稀疏+shaping。
  - 观测先用低维 ego/路线/轨迹特征，避免 4 帧 RGB 让 PPO 样本需求爆炸。
  - 需要并行 rollout 才有样本效率；CARLA 下建议 2–4 个实例，或单实例 + 10Hz 决策。
- 实现：CleanRL `ppo_continuous_action.py`（最短）、SB3 `PPO`（工程最稳）、Tianshou `PPO`。
- **探索平滑（gSDE）**：SB3 `use_sde=True, sde_sample_freq=n` 用 state-dependent 噪声代替 step Gaussian；论文（Raffin 2021，arXiv:2005.05719）目标是训练期平滑/减少磨损，不是保证 deterministic eval 更好。**mock smoke**：gaussian 94.1±0.7/lat .054/act_diff .0036/jerk .0009；gsde4 87.9±4.6/lat .23；gsde8 84.8±2.3/lat .31；60/60 arrival、0 off-road——gSDE 在本 mock 反而更差。第一版不用；若真实训练抖动/磨损是主因，再试 gSDE-8 + training continuity cost。详见 `smooth_exploration_survey.md`。

## 2. SAC（Soft Actor-Critic）

- 论文：https://arxiv.org/abs/1801.01290；v2：https://arxiv.org/abs/1812.05905
- 类型：off-policy、最大熵 actor-critic、连续控制。
- 核心目标：
  `J(π) = E[Σ_t r(s_t,a_t) + α H(π(·|s_t))]`
  软 Q 学习：`Q(s,a) ← r + γ E_{s'}[V(s')]`，其中 `V(s') = E_{a'~π}[Q(s',a') - α log π(a'|s')]`；实际用 twin Q 取 min 抑制过估计，target network 稳定；`α` 可自动调节（目标熵）。
- 训练流程：
  1. env 采样，动作从 tanh 高斯策略 + 噪声；
  2. 存 replay buffer；
  3. 每步/每若干步采样 minibatch，更新双 Q → 策略（重参数化）→ α；
  4. 软更新 target。
- 优点：连续控制样本效率高、探索由熵驱动、对超参相对鲁棒；off-policy 可复用数据；适合 residual/低层控制。
- 坑：Q 过估计/不稳定；reward scale 敏感；buffer 大；CARLA 采样仍然慢；高维图像需要 CNN + 大量数据；训练/评估频率要调。
- IVFC 适配：
  - **P0 residual SAC**：3 维动作、MLP 或小 CNN；residual 幅度受限；动作惩罚/平滑项；安全层 shield。
  - 观测：`[speed, steer, yaw_rate, heading_error, target_point(5), traj(12), route_summary, bev_downsampled]`；先不用 4 帧 RGB。
  - 若用 RGB/BEV：CNN encoder + 小 MLP，单卡 24GB 足够，但样本需求大；建议冻结/复用 AutoMoT 视觉特征。
- 实现：SB3 `SAC`（首选）、CleanRL `sac_continuous_action.py`（读实现）、Tianshou `SAC`。

## 3. TD3（Twin Delayed DDPG）

- 论文：https://arxiv.org/abs/1802.09477
- 类型：off-policy、deterministic actor-critic。
- 核心：DDPG 的稳定化三件套：
  1. **twin critics** 取 min，抑制 Q 过估计；
  2. **target policy smoothing**：target action 加 clipped noise，防止 Q 在尖峰处过拟合；
  3. **delayed policy update**：critic 更新多次才更新一次 actor。
- 训练流程：replay buffer → 双 Q 更新（target 用平滑动作）→ 每 `policy_delay` 步更新 actor → 软更新 target；探索用 Gaussian noise。
- 优点：连续控制强、实现比 SAC 简单、确定性策略部署方便；适合动作维度低、奖励较密的任务。
- 坑：探索噪声敏感；稀疏奖励不如 SAC；确定性策略容易卡在局部；训练稳定性依赖超参。
- IVFC 适配：可作为 SAC 的对照；若奖励是稠密的 progress/comfort，TD3 可能更直接；但 residual 探索仍建议 SAC（熵）或 PPO（on-policy 稳定）。
- 实现：SB3 `TD3`、CleanRL `td3_continuous_action.py`、Tianshou `TD3`。

## 4. DQN（Deep Q-Network）

- 论文：Nature 2015 https://www.nature.com/articles/nature14236；arXiv https://arxiv.org/abs/1312.5602
- 类型：off-policy、value-based、离散动作。
- 核心：用深度网络近似 `Q(s,a)`；experience replay 打破相关性；target network 稳定目标；ε-greedy 探索；损失 `(r + γ max_a' Q_target(s',a') - Q(s,a))^2`。变体：Double DQN、Dueling、Prioritized Replay、C51/Rainbow。
- 训练流程：env 交互存 replay → 采样 batch → 计算 TD target → 更新 online Q → 周期同步 target → 衰减 ε。
- 优点：离散动作简单、样本可复用、工程成熟；适合 decision token/离散高层选项。
- 坑：连续动作不行（除非离散化，维度爆炸）；Q 过估计；稀疏奖励难；高维图像需要 CNN + 大量数据；不适合直接输出 throttle/brake/steer。
- IVFC 适配：
  - 可以把 5 类 decision token 当离散动作做 DQN/PPO-discrete，但低层控制仍要控制器；奖励要落到 token 上（信用分配困难）。
  - **不作为第一版低层控制方案**；如果要做高层决策/选项，可作为对照。
- 实现：CleanRL `dqn.py`、SB3 `DQN`、Tianshou `DQN`。

## 5. A2C（Advantage Actor-Critic）

- 论文：A3C https://arxiv.org/abs/1602.01783（A2C 是同步版本，常见于 OpenAI Baselines/SB3，无单独论文）
- 类型：on-policy、actor-critic、同步多环境。
- 核心：多个 worker 同步采样，拼成一个 batch；用 n-step 或 GAE 估计 advantage；`L = -log π(a|s) A(s,a) - β H(π) + value loss`。A3C 是异步版本，A2C 去掉异步、用同步 batch 换稳定性和 GPU 利用率。
- 训练流程：N 个 env 各走 t 步 → 计算 returns/advantages → 更新 actor/critic → 丢弃数据。
- 优点：实现简单、比 REINFORCE 方差低、并行友好；适合快速 baseline。
- 坑：样本效率低；对超参敏感；通常被 PPO 取代；CARLA 并行成本高。
- IVFC 适配：只作为 PPO 的廉价对照；不建议作为主方案。
- 实现：SB3 `A2C`、Tianshou `A2C`。

## 6. IMPALA（Importance Weighted Actor-Learner Architecture）

- 论文：https://arxiv.org/abs/1802.01561
- 类型：分布式、off-policy correction、actor-learner。
- 核心：多个 actor 并行采样（可异步），把轨迹送到 learner；用 **V-trace** 对行为策略与目标策略的偏差做重要性加权裁剪，稳定 off-policy 学习；actor 和 learner 解耦，吞吐高。
- 训练流程：actor 持续采样 → 队列 → learner 计算 V-trace targets + policy gradient/value loss → 更新参数 → 同步给 actor。
- 优点：吞吐高、可扩展、适合大规模并行环境；对延迟/异步鲁棒。
- 坑：实现复杂；单卡/CARLA 场景用不上；V-trace 超参（ρ̄, c̄）敏感；调试难。
- IVFC 适配：**不推荐第一版**；除非有 CARLA 集群/多机并行。
- 实现：RLlib `IMPALA`、Acme `IMPALA`；CleanRL 无。

## 7. GRPO（Group Relative Policy Optimization，项目已有骨架）

- 论文：DeepSeekMath https://arxiv.org/abs/2402.03300
- 类型：on-policy、无 critic、组相对优势；常用于 LLM/VLM 的 RL 微调。
- 核心：同一 prompt/场景采样 G 条轨迹，奖励 `R_i` 做组内归一化：
  `A_i = (R_i - mean(R)) / max(std(R), std_floor)`
  用 PPO 式 clipped surrogate 或优势加权 CE 更新策略；可选 KL 到参考策略。无 value network，省显存。
- 训练流程：固定场景/冻结策略快照 → 采 G 条短轨迹 → 事件奖励 → 组内优势 → 更新 LoRA/策略 → 同步快照。
- 优点：不需要 critic；适合大模型/LoRA；组内 baseline 降低方差；与 SFT 衔接自然。
- 坑：组内奖励全相等时无梯度；G 条 rollout 成本高；奖励设计/事件上报必须可靠；长轨迹信用分配弱；KL/熵监控重要。
- IVFC 适配：项目已有 `train/ivfc_grpo.py` + `ivfc_rewards.py` 骨架（UE 冻结、AE LoRA、稀疏奖励、dry-run）。真实接入缺 CARLA rollout、事件管线、模型加载；建议作为第二阶段。
- 备注：GRPO 不在最初 7 个在线算法列表里，但它是项目现有资产，必须纳入路线评估。

## 8. 算法-场景匹配表

| 场景 | 首选 | 备选 | 理由 |
|---|---|---|---|
| 低层 3 维 residual，在线 CARLA | SAC | PPO / TD3 | off-policy 样本效率；连续动作；residual 小幅修正 |
| 低层 3 维， 并行 env 多 | PPO | IMPALA | on-policy 稳定；并行吞吐 |
| 高层 decision token 离散 | PPO-discrete / DQN | A2C | 离散动作；但信用分配难 |
| 大模型 AE LoRA 微调 | GRPO | PPO + value head | 无 critic、省显存；项目已有骨架 |
| 离线数据利用 | IQL/CQL/Cal-QL | TD3+BC/AWAC | 见 `offline_rl_survey.md` |
| 模型基/世界模型 | TD-MPC2 / DreamerV3 | — | 见 `model_based_survey.md` |

## 9. 训练/奖励工程要点（对所有在线算法）

1. **观测归一化**：速度、steer、target point 量纲差异大；用 running mean/std 或固定范围。
2. **奖励归一化/裁剪**：稀疏事件 ±1，shaping 限制在 ±0.25；避免 progress 主导。
3. **动作后处理**：throttle/brake 互斥；steer 速率限制；residual 幅度限制；安全层覆盖时记录日志。
4. **终止条件**：碰撞、冲出道路、路线偏离、超时、到达；truncation 与 termination 要区分（bootstrap）。
5. **评估**：固定场景/种子，报告 DS/SR/碰撞/舒适度/平均速度；不要用训练 reward 代替外部指标。
6. **随机性**：CARLA 交通/天气/seed 要固定；评估至少多 seed，报告方差。
7. **日志**：TensorBoard + JSONL；记录动作饱和率、安全层干预率、episode 长度、奖励分量。

## 10. 架构/样本效率补充：SimBa / CrossQ / DroQ

- **SimBa**（arXiv:2410.09754，ICLR 2025）：RSNorm + residual block + post-LayerNorm；主要加宽 critic；SAC/PPO/TD-MPC2 都可用。
- **CrossQ**（arXiv:1902.05605，ICLR 2024）：SAC + BatchNorm/BatchRenorm，去 target network，联合前向；UTD=1，计算量低；SB3-Contrib 可用。
- **DroQ**（arXiv:2110.02034，ICLR 2022）：dropout Q + LayerNorm + UTD=20；样本效率高但计算重。
- IVFC 建议：先试 SimBa-style critic；CrossQ 作为 SB3-Contrib 备选；DroQ 不优先。**mock smoke**：只换 critic trunk 的简化 SimBa 90.6 vs clean PPO 92.9，未提升；只加 VecNormalize（RSNorm 组件）clean 94.03 但 noise 78.63 vs 85.4、head+0.1 80.07 vs 87.8；分维度 running norm 中 `speed_only` 维持 baseline 但无 clean 收益，`speed_lathead` clean 93.3 但 head 82.17，`nongeom` delay 崩到 64.43；固定尺度缩放 `fixed_speed_only` 92.73/85.20/87.67/77.27/87.37 ≈baseline，`fixed_geom` 3 seeds 91.73、`fixed_all` delay 68.53；**组合 SimBa+ortho+VecNorm 78.27/76.97/77.70/69.33/61.83，组件不是加法**。结论：归一化/架构不是免费提升，转显式 bias 估计/校准；详见 `simba_crossq_survey.md`。
