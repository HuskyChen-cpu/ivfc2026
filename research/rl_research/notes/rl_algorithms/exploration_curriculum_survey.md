# 探索与课程学习 survey（2026-12-15 补充）

## 1. 为什么看这个

- IVFC 的 PPO brake-required 线曾出现 seed 级双峰/探索失败（α=.15 20k 0/300、α=.25 20k 2/5 seeds 200/500、50k 380/500、100k 500/500；SAC 20k 300/300），之后用任务先验（stop 后 throttle=0 + distance-target prior + early trigger + cap）解决；稀疏事件（红灯/刹车/碰撞恢复）和长时程目标仍可能需要更好的探索或课程。
- 此前的 `safe_exploration_survey.md` 聚焦安全探索（Recovery RL/CSC），本 survey 补充**通用探索方法**和**课程学习**两大块，以及 IVFC 的使用边界。

## 2. 探索（Exploration）

### 2.1 经典/实现层

| 方法 | 说明/论文 | 要点 |
|---|---|---|
| ε-greedy / 随机 tie-break / optimistic init | 经典（如 R-max、乐观初始化） | ε 噪声 vs tie-break 都是探索；稀疏奖励+确定性 tie 可导致 self-loop 陷阱；optimistic initialization（Q 初始高值）促使尝试未访问动作 |
| count-based / UCB / EX2 | Bellemare et al. 2016 pseudo-counts（arXiv:1606.01868）；Fu et al. 2017 EX2（arXiv:1703.01260） | 给访问少的 state-action 高探索奖；表格可用 `β/√(1+N(s,a))`；高维用 density model pseudo-count 或 exemplar hash |
| **NoisyNets** | Fortunato et al. 2018（arXiv:1706.10295） | 网络参数加噪声（替代 ε 噪声）；DQN/连续控制可用；不是 intrinsic reward |

### 2.2 内在动机 / 好奇心 / 随机网络蒸馏

| 方法 | 论文 | 核心 |
|---|---|---|
| **ICM (Intrinsic Curiosity Module)** | Pathak et al. 2017（arXiv:1705.05363，ICML 2017） | 用 inverse dynamics model 学特征空间，再用 forward model 预测误差作为 novelty reward；对随机噪声/不可控因素敏感（noisy-TV 问题） |
| **RND (Random Network Distillation)** | Burda et al. 2019（arXiv:1810.12894，ICLR 2019） | 固定随机网络 vs 预测网络；预测误差作为新颖性奖励；在 Montezuma's Revenge 上有效；对随机/不可控环境需小心（episodic vs non-episodic） |
| **DIAYN** | Eysenbach et al. 2019（arXiv:1802.06070，ICLR 2019） | 无监督技能发现：最大化 skill-state 互信息 + 多样性，学一组可复用技能；PEBBLE 用类似无监督探索预训练提高 human feedback 利用率 |
| **Plan2Explore** | Sekar et al. 2020（arXiv:2005.05960，ICML 2020） | 在世界模型 latent 空间用 ensemble disagreement/novelty 做自监督 exploration；model-based 探索参考 |
| **Go-Explore / Never Give Up** | Ecoffet et al. 2019/2021（arXiv:1901.10995；Nature 2021）；Badia et al. 2020（arXiv:2002.06038） | 先“返回”高价值状态再探索（archive + random/策略探索）；解决 hard-exploration；工程/状态存储复杂 |

关键问题：noisy-TV（不可控随机性被误当 novelty）、intrinsic reward 衰减/外 extrinsic 权重、适应 non-stationary reward、安全风险（探索动作可能危险）。

## 3. 课程学习（Curriculum Learning）

| 方法 | 说明/论文 | 要点 |
|---|---|---|
| **手动/预定义课程** | Bengio et al. 2009（Curriculum Learning）；IVFC 的 speed/delay/early sweep 类似 | 按任务难度/距离/速度/交通密度分阶段；简单可靠但需领域知识；可能引入课程 bias/遗忘 |
| **Automated Curriculum / learning progress** | Graves et al. 2017（arXiv:1704.03003）；Portelas et al. 2020 survey（arXiv:2003.04664） | 用学习进度/不确定性/损失变化选择任务/样本；可自动调难度 |
| **GoalGAN** | Florensa et al. 2018（arXiv:1705.06366，ICML 2018） | 用 GAN 生成“当前成功率约 50%”的目标，自动中间难度 |
| **ADR (Automatic Domain Randomization)** | OpenAI 2019（arXiv:1910.07113） | 随性能自动扩大域随机化范围（Rubik's cube）；与域随机化结合 |
| **Prioritized Level Replay (PLR)** | Jiang et al. 2021（arXiv:2010.03934，ICML 2021） | 回放高价值/高学习空间关卡（procedural env）；可减少过拟合 |
| **Self-paced / teacher-student** | 多篇（Narvekar et al. 2020 survey 等） | 教师选择任务/目标/起点；学生反馈；容易 complexity/不稳定 |

风险：curriculum 改变训练分布，评估必须用目标分布；可能“学会简单任务但忘掉/不迁移”；自动课程 noisy/不稳定；多目标/安全任务上课程可能破坏约束（IVFC 之前 multi-cost PPOLag 课程式训练仍崩，需要拉长单 cost 阶段/调权重，不能只加课程）。

## 4. 对 IVFC 的适用性

**探索**

- 驾驶任务 reward 多有稠密 progress/lane/comfort；探索主要影响**稀疏事件/停止/刹车子任务**与 PPO seed 双峰。
- IVFC brake-required 已有正结果：任务先验（distance-target prior、stop intent 切 throttle、early trigger、cap）把 PPO 20k 从 200/500 提到 500/500，且速度/延迟包络清楚；因此**先修任务/动作先验和探索的可执行性（actionability）比加 intrinsic bonus 更有效**（类似之前 RMA actionability 结论：可辨识≠可执行）。
- 若要加探索：优先 **UCB/count/RND** 这类轻量 novelty（mock 上验证），不要一开始上 Go-Explore/Plan2Explore；RND/ICM 在安全关键实车/闭环上会奖励危险探索，必须配 shield/约束；summary 的 reward hacking/不可控噪声风险适用。
- SB3 PPO 的探索是高斯策略 std；tie-break 问题主要在离散/表格实现；因此本地 chain smoke 的 random_tie 只说明探索实现重要性，不直接外推到 PPO。更实际的是：PPO 探索 std/初始策略、SAC 的 entropy α、任务先验与课程。

**课程**

- 可把 stop 任务按速度/距离/延迟/制动增益分阶段（当前 speed-adapt/cap/early 是手工课程/包络）；未来 CARLA 可按天气/交通密度/场景难度分阶段；ADR 可用于域随机化（观测噪声/参数）。
- 但课程不是免费：IVFC 多 cost 课程失败；课程分布偏差会让 final eval 过估计；必须始终在目标包络上评估、保留最终分布训练/微调。
- r16 离线/无 reward 的状态下，课程暂时无法系统化验证；先 mock/CARLA 小规模。

**结论（P3）**：探索与课程是 sparse/长时程/seed 双峰问题的工具箱，但 IVFC 目前更有效的是任务先验、硬参数/动作优先级、shield 和明确 speed/delay 包络；自动课程/novelty bonus 排 P3，待 mock 稀疏事件或 CARLA 多场景纳入后再评估。

## 5. 本地 CPU smoke

`experiments/rl_algorithms/exploration_chain_smoke/`：12 状态链（0→11，左右动作，goal reward +1，30 步/ep），tabular Q-learning（γ=.99、α=.3、ε=.1、500 ep、3 seeds），比较：

- baseline：ε-greedy + 确定性 tie-break（argmax→action 0）；
- random_tie：ε-greedy + 相等 Q 随机选；
- ucb_count：动作 `argmax_a[Q(s,a)+0.5/√(1+N(s,a))]`（Q 按真实 reward 更新）。

结果（3 seeds，全部 finite，0.48 s CPU）：baseline succ@25/50/100/200/500 全 **0.00**；random_tie **0.00/1.00/1.00/1.00/1.00**；ucb_count **0.00/0.00/1.00/1.00/1.00**。说明稀疏奖励下 tie-break/乐观探索可决定成败；不是 RND/ICM，不是性能 benchmark。详见 `experiments/rl_algorithms/exploration_chain_smoke/README.md`。

## 6. 参考

- Bellemare et al., *Unifying Count-Based Exploration and Intrinsic Motivation*, NIPS 2016, https://arxiv.org/abs/1606.01868
- Fu et al., *EX2: Exploration with Exemplar Models for Deep Reinforcement Learning*, 2017, https://arxiv.org/abs/1703.01260
- Pathak et al., *Curiosity-driven Exploration by Self-supervised Prediction* (ICM), ICML 2017, https://arxiv.org/abs/1705.05363
- Burda et al., *Exploration by Random Network Distillation* (RND), ICLR 2019, https://arxiv.org/abs/1810.12894
- Eysenbach et al., *Diversity is All You Need* (DIAYN), ICLR 2019, https://arxiv.org/abs/1802.06070
- Sekar et al., *Planning to Explore via Self-Supervised World Models* (Plan2Explore), ICML 2020, https://arxiv.org/abs/2005.05960
- Fortunato et al., *Noisy Networks for Exploration*, ICLR 2018, https://arxiv.org/abs/1706.10295
- Ecoffet et al., *Go-Explore*, https://arxiv.org/abs/1901.10995 ；Never Give Up: https://arxiv.org/abs/2002.06038
- Bengio et al., *Curriculum Learning*, ICML 2009；Graves et al. 2017, https://arxiv.org/abs/1704.03003 ；Portelas et al. survey, https://arxiv.org/abs/2003.04664
- Florensa et al., *Automatic Goal Generation for RL Robustness* (GoalGAN), ICML 2018, https://arxiv.org/abs/1705.06366
- OpenAI et al., *Solving Rubik's Cube with a Robot Hand* (ADR), 2019, https://arxiv.org/abs/1910.07113
- Jiang et al., *Prioritized Level Replay*, ICML 2021, https://arxiv.org/abs/2010.03934
- 本线相关：`safe_exploration_survey.md`（Recovery RL/CSC）、`smooth_exploration_survey.md`（gSDE）、`brake_task_adaptive_prior_mock/README.md`（先验/early/cap 正结果、scalar penalty 负结果）、`multi_cost_ppolag_mock/`（课程式 multi-cost 负结果）
