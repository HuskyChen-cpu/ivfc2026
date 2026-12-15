# 论文索引：RL 算法 / 框架 / CARLA / 安全与混合方法

更新：2026-12-15。链接以 arXiv 为主；代码列给出官方或主流实现。  
“优先级”是相对 IVFC 的调研优先级，不是论文质量。

## 1. 基础/在线 RL

| 优先级 | 论文 | 链接 | 代码/实现 | 一句话 |
|---|---|---|---|---|
| P0 | PPO: Proximal Policy Optimization Algorithms | https://arxiv.org/abs/1707.06347 | CleanRL / SB3 / Tianshou | clipped surrogate，on-policy 稳定基线 |
| P0 | SAC: Soft Actor-Critic | https://arxiv.org/abs/1801.01290 | SB3 / CleanRL / Tianshou | 最大熵 off-policy，连续控制样本效率高 |
| P0 | SAC v2 / 自动熵 | https://arxiv.org/abs/1812.05905 | 同上 | 自动 α、稳定训练 |
| P1 | TD3: Addressing Function Approximation Error | https://arxiv.org/abs/1802.09477 | SB3 / CleanRL / Tianshou | twin critic + target smoothing + delayed policy |
| P3 | TQC: Truncated Quantile Critics | https://arxiv.org/abs/2005.04269 | sb3-contrib | 分布式 quantile critic，抑制过估计 |
| P3 | CrossQ: Batch Norm for Sample Efficiency | https://arxiv.org/abs/1902.05605 | sb3-contrib | batch norm + 高更新比，样本效率 |
| P1 | DQN: Human-level control through deep RL | https://www.nature.com/articles/nature14236 | CleanRL / SB3 / Tianshou | replay + target network；离散动作 |
| P2 | A3C: Asynchronous Methods for Deep RL | https://arxiv.org/abs/1602.01783 | SB3 A2C / Tianshou | 异步 actor-critic；A2C 是同步版 |
| P2 | IMPALA: Scalable Distributed Deep-RL | https://arxiv.org/abs/1802.01561 | RLlib / Acme | actor-learner + V-trace |
| P2 | GRPO: DeepSeekMath | https://arxiv.org/abs/2402.03300 | 项目 `train/ivfc_grpo.py` | 组相对优势、无 critic；大模型微调 |

## 2. 框架/系统

| 优先级 | 名称 | 链接 | 代码 | 备注 |
|---|---|---|---|---|
| P0 | Stable-Baselines3 (JMLR) | https://jmlr.org/papers/v22/20-1364.html | https://github.com/DLR-RM/stable-baselines3 | 工程稳定，第一版首选 |
| P0 | CleanRL（ docs, 无正式论文） | https://docs.cleanrl.dev/ | https://github.com/vwxyzjn/cleanrl | 单文件参考实现 |
| P1 | Tianshou | https://arxiv.org/abs/2107.14171 | https://github.com/thu-ml/tianshou | 模块化，在线+部分离线 |
| P1 | d3rlpy（离线 RL 库，无正式论文） | https://github.com/takuseno/d3rlpy | 同上 | 离线算法最全 |
| P2 | RLlib | https://arxiv.org/abs/1712.09381 | https://github.com/ray-project/ray | 分布式/多智能体 |
| P2 | Acme | https://arxiv.org/abs/2006.00979 | https://github.com/google-deepmind/acme | DeepMind 研究框架 |
| P2 | Sample Factory | https://arxiv.org/abs/2006.11751 | https://github.com/alex-petrenko/sample-factory | 高吞吐 PPO/APPO |
| P2 | TorchRL | https://arxiv.org/abs/2306.00577 | https://github.com/pytorch/rl | TensorDict + 统一算法栈 |
| P3 | CORL（离线 RL 单文件库，无正式论文） | https://github.com/tinkoff-ai/CORL | 同上 | 已归档；读 loss 实现 |
| P2 | OmniSafe（安全 RL 基础设施） | http://jmlr.org/papers/v25/23-0681.html | https://github.com/PKU-Alignment/omnisafe | PPOLag/CPO/PID-Lag 参考 |
| P3 | DI-engine（国产 RL 框架，文档） | https://di-engine-docs.readthedocs.io/ | https://github.com/opendilab/DI-engine | 算法/环境广；核心无 CARLA |

## 3. Model-based

| 优先级 | 论文 | 链接 | 代码 | 备注 |
|---|---|---|---|---|
| P2 | DreamerV3: Mastering Diverse Domains through World Models | https://arxiv.org/abs/2301.04104 | https://github.com/danijar/dreamerv3 | RSSM + imagination；Nature 2025 |
| P2 | TD-MPC2: Scalable, Robust World Models for Continuous Control | https://arxiv.org/abs/2310.16828 | https://github.com/nicklashansen/tdmpc2 | latent dynamics + MPC；单任务 5M 参数 |
| P3 | MOReL: Model-Based Offline Reinforcement Learning | https://arxiv.org/abs/2005.05951 | 官方 TF；CORL/d3rlpy 无 | ensemble dynamics + pessimistic MDP；需 reward |
| P2 | MOPO: Model-based Offline Policy Optimization | https://arxiv.org/abs/2007.03141 | 官方 PyTorch；CORL 无 | ensemble + `r-λu` + 短 rollout；model-based offline 首选 |
| P2 | COMBO: Conservative Offline Model-Based Policy Optimization | https://arxiv.org/abs/2102.08363 | 官方 PyTorch；CORL 无 | dynamics + conservative Q；不显式依赖 uncertainty |
| P3 | RAMBO: Robust Adversarial Model-Based Offline RL | https://arxiv.org/abs/2107.00661 | 官方实现；CORL 无 | adversarial dynamics + robust MDP；重 |

## 4. 离线 RL

| 优先级 | 论文 | 链接 | 代码 | 备注 |
|---|---|---|---|---|
| P0 | IQL: Offline RL with Implicit Q-Learning | https://arxiv.org/abs/2110.06169 | d3rlpy / CORL / TorchRL | 不查 OOD 动作，稳 |
| P0 | TD3+BC: A Minimalist Approach to Offline RL | https://arxiv.org/abs/2106.06860 | d3rlpy / CORL / Tianshou | 最简强 baseline |
| P1 | CQL: Conservative Q-Learning | https://arxiv.org/abs/2006.04779 | d3rlpy / CORL / Tianshou / TorchRL | 保守 Q，适合安全 critic |
| P1 | EDAC: Uncertainty-Based Offline RL with Diversified Q-Ensemble | https://arxiv.org/abs/2110.01548 | CORL | Q-ensemble + gradient diversity；d3rlpy 无实现 |
| P2 | FQL: Flow Q-Learning | https://arxiv.org/abs/2502.02538 | https://github.com/seohongpark/fql （JAX, MIT） | flow BC + one-step distill + Q；ICML 2025；alpha 关键；r16 需 reward |
| P2 | Q-chunking: Reinforcement Learning with Action Chunking | https://arxiv.org/abs/2507.07969 | https://github.com/ColinQiyangLi/qc （JAX, MIT） | 动作块空间 TD（h 步无偏备份）+ flow 行为约束（QC best-of-N / QC-FQL W2）；NeurIPS 2025；h=5 默认；IVFC 需 reward/transitions 且与 per-step shield 冲突，P2/P3 |
| P2 | Decoupled Q-Chunking (DQC) | https://arxiv.org/abs/2512.10926 | https://github.com/ColinQiyangLi/dqc （JAX, MIT） | 解耦 critic chunk h=25 与 policy chunk ha=1/5；expectile 蒸馏 partial critic + best-of-N；OGBench 6 难任务 SOTA（2025-12 preprint）；理论 OLC/BOV；贴合 per-step 反应性但仍需 reward，P2/P3 |
| P2 | TD7: For SALE — State-Action Representation Learning | https://arxiv.org/abs/2306.02451 | https://github.com/sfujim/TD7 | SALE + LAP + checkpoints + BC；d3rlpy/CORL 无实现 |
| P1 | AWAC: Accelerating Online RL with Offline Datasets | https://arxiv.org/abs/2006.09359 | d3rlpy / CORL | 优势加权 BC，offline-to-online |
| P2 | Cal-QL: Calibrated Offline RL Pre-Training | https://arxiv.org/abs/2303.05479 | d3rlpy / CORL | 校准保守性，适合先离线后在线 |
| P3 | Decision Transformer: RL via Sequence Modeling | https://arxiv.org/abs/2106.01345 | d3rlpy / CORL | 轨迹序列 + return-to-go；需奖励/回报 |

## 4b. 轨迹生成/规划

| 优先级 | 论文 | 链接 | 代码 | 备注 |
|---|---|---|---|---|
| P3 | Trajectory Transformer: Offline RL as One Big Sequence Modeling Problem | https://arxiv.org/abs/2106.02039 | https://github.com/jannerm/trajectory-transformer | 离散 token + GPT + beam search；规划器，不是 policy |
| P2 | Diffuser: Planning with Diffusion for Flexible Behavior Synthesis | https://arxiv.org/abs/2205.09991 | https://github.com/jannerm/diffuser | 整段轨迹扩散 + 引导；采样慢，无硬安全保证 |
| P2 | Decision Diffuser: Is Conditional Generative Modeling all you need for Decision-Making? | https://arxiv.org/abs/2211.15657 | https://github.com/anuragajay/decision-diffuser | return/constraint-conditioned diffusion policy；软约束，采样慢 |

## 5. 安全/约束、残差、分层、模仿+RL

| 方向 | 论文 | 链接 | 备注 |
|---|---|---|---|
| 约束 RL | CPO: Constrained Policy Optimization | https://arxiv.org/abs/1705.10528 | 约束 MDP；实现复杂，先用 Lagrangian PPO |
| 约束 RL | PID Lagrangian（Responsive Safety in RL） | https://arxiv.org/abs/2007.03964 | PID 控制 λ；OmniSafe PPOPID/TD3PID 等 |
| 离线约束 | COptiDICE: Offline Constrained RL via Stationary Distribution Correction | https://arxiv.org/abs/2204.08957 | ICLR 2022；cost-conservative DICE；需 cost 标签 |
| 离线约束 | PDCA: A Primal-Dual-Critic Algorithm for Offline Constrained RL | https://arxiv.org/abs/2306.07818 | 理论向；primal-dual critic；near saddle point |
| 离线约束 | Semi-gradient DICE for Offline Constrained RL | https://arxiv.org/abs/2506.08644 | 2025；修正 DICE cost 估计；DSRL SOTA（论文声称） |
| 约束 RL | Lagrangian PPO + Safety Shield（项目笔记） | `notes/rl_algorithms/safe_rl_note.md` | cost 设计、λ 更新、shield on/off 评估 |
| 残差 RL | Residual RL for Robot Control | https://arxiv.org/abs/1812.03201 | base + residual，IVFC P0 的核心 |
| 残差策略 | Residual Policy Learning | https://arxiv.org/abs/1812.06298 | 另一条 residual 路线 |
| 分层 RL | Data-Efficient Hierarchical RL (HIRO) | https://arxiv.org/abs/1805.08296 | 双层、off-policy + subgoal relabeling |
| 分层 RL | Learning Multi-Level Hierarchies with Hindsight (HAC) | https://arxiv.org/abs/1712.00948 | 多层、hindsight/nested goals |
| 分层 RL | The Option-Critic Architecture | https://arxiv.org/abs/1609.05140 | 端到端 option/termination；termination 易塌缩 |
| 分层 RL | FeUdal Networks (FuN) | https://arxiv.org/abs/1703.01161 | manager latent goal + worker；goal 不可解释 |
| 分层/离线 GCRL | HIQL: Offline Goal-Conditioned RL with Latent States as Actions | https://arxiv.org/abs/2307.11949 | https://github.com/seohongpark/HIQL （MIT）；新实现并入 `seohongpark/ogbench` | NeurIPS 2023；action-free goal-conditioned IQL value + high-level state-as-action 子目标 AWR + low-level AWR；25% 动作标签可接近 full；AntMaze-large 88.2/CALVIN 43.8；reward-free/action-free 与 r16 相关但确定性 dynamics 假设、low-level 需动作；本地 loss smoke 0.54 s；P2/P3 |
| 模仿+RL | DAgger: A Reduction of Imitation Learning ... | https://arxiv.org/abs/1011.0686 | 学生执行、专家纠正 |
| 模仿+RL | AWAC / IQL / Cal-QL | 见离线部分 | BC+RL / offline-to-online |
| 大模型 RL | GRPO | https://arxiv.org/abs/2402.03300 | 项目已有骨架 |
| P2 | DSRL: Steering Your Diffusion Policy with Latent Space Reinforcement Learning | https://arxiv.org/abs/2506.15799 | https://github.com/ajwagen/dsrl （未检测到 LICENSE） | CoRL 2025；冻结 diffusion/flow BC，在初始噪声空间做 RL；DSRL-NA 双 critic 蒸馏支持 offline/online；Robomimic/Gym 5–10× 样本效率、OGBench 约半数 SOTA、真机/π0 验证；需 reward/噪声接口、无 cost；本地 bandit smoke .49→1.00；P2/P3 |
| P2 | DPPO: Diffusion Policy Policy Optimization | https://arxiv.org/abs/2409.00588 | https://github.com/irom-princeton/dppo （MIT） | 两层 Diffusion MDP 上 PPO 微调 diffusion policy 权重；denoising discount γ_denoise^k、只微调最后 K' 步、DDIM、state-only value；Robomimic/Kitchen/Gym/Furniture-Bench 强，One-leg 真机 80% vs Gaussian 0%；无 cost/shield、需 GPU/可微接口；本地 loss smoke 0.46 s；P2/P3 |

## 5b. 在线适应 / 观测校准

| 优先级 | 论文 | 链接 | 备注 |
|---|---|---|---|
| P1 | RMA: Rapid Motor Adaptation for Legged Robots | https://arxiv.org/abs/2107.04034 | 特权环境因子 + history adaptation；适合动力学，不解决绝对横向 bias |
| P1 | Online Self-Calibration for Visual-Inertial Navigation Systems | https://arxiv.org/abs/2201.09170 | 可观测性/退化运动；地面车辆直线/匀速下在线标定不可靠 |
| P2 | Online IMU-odometer Calibration using GNSS Measurements | https://arxiv.org/abs/2510.08880 | 地面车辆在线外参/尺度；需要 GNSS/激励 |
| P2 | Degenerate Motions of Multisensor Fusion-based Navigation | https://www.chuchuchen.net/s/Lee2024ICRA.pdf | 退化运动对多传感器融合标定的影响 |

## 5c. 逆强化学习 / 奖励学习（补充，2026-12-15）

| 优先级 | 论文 | 链接 | 代码/实现 | 备注 |
|---|---|---|---|---|
| P2 | MaxEnt IRL: Maximum Entropy Inverse Reinforcement Learning | AAAI 2008（无 arXiv） | 经典实现参考；无统一官方库 | 最大熵路径分布 + 线性 reward feature；需内层 RL；reward 歧义；仅作理论起点 |
| P2 | AIRL: Learning Robust Rewards with Adversarial Inverse Reinforcement Learning | https://arxiv.org/abs/1710.11248 | imitation 库有 AIRL 参考 | 对抗判别器 + potential shaping，试图提 dynamics 稳健 reward；需 online 采样/难稳 |
| P2 | IQ-Learn: Inverse soft-Q Learning for Imitation | https://arxiv.org/abs/2106.12142 | https://github.com/Div-Infinity/IQ-Learn （research-only license） | NeurIPS 2021 Spotlight；单 Q 隐式 reward+policy；非对抗；offline χ² 目标 Eq.12；本地 gridworld smoke reward AUC .99/clean、.83/noisy |
| P2 | LS-IQ: Implicit Reward Regularization for Inverse RL | https://arxiv.org/abs/2303.00599 | https://github.com/robfiras/ls-iq （MIT） | 平方 reward 正则=平方 Bellman error+有界 χ²；修正 absorbing states；observation-only 逆动力学；r16 无动作方向相关 |
| P3 | Deep RL from Human Preferences / DPO（相邻） | https://arxiv.org/abs/1706.03741 / https://arxiv.org/abs/2305.18290 | 无统一控制库 | 从成对偏好学 reward；需人工/规则比较数据，不是 r16 现有数据形态 |

## 5d. 风险敏感 / 分布 RL（补充 2026-12-15）

| 优先级 | 论文 | 链接 | 代码/实现 | 备注 |
|---|---|---|---|---|
| P2 | Optimizing the CVaR via Sampling | https://arxiv.org/abs/1404.3862 | 无统一官方库 | AAAI 2015；CVaR 的 conditional expectation 采样梯度；高方差、episodic |
| P2 | Risk-Sensitive and Robust Decision-Making: a CVaR Optimization Approach | https://arxiv.org/abs/1506.02188 | 无统一官方库 | NeurIPS 2015；CVaR MDP/鲁棒 MDP；非简单 reward 替换 |
| P2 | Risk-Constrained RL with Percentile Risk Criteria | https://arxiv.org/abs/1512.01629 | 无统一官方库 | JMLR 2017；chance/CVaR 约束，primal-dual；理论完整但实现复杂 |
| P2 | DSAC: Distributional Soft Actor-Critic for Risk-Sensitive RL | https://arxiv.org/abs/2004.14547 | https://github.com/xtma/dsac | 分布 critic + SAC；连续控制风险敏感（另有 arXiv:2001.02811 性能版） |
| P2 | QR-DQN: Distributional RL with Quantile Regression | https://arxiv.org/abs/1710.10044 | SB3-Contrib/RSL 等有 QR-DQN | AAAI 2018；K quantile + quantile Huber loss；可估 mean/CVaR；本地 bandit smoke 3/3 选 safe vs mean 选 risky |
| P3 | IQN: Implicit Quantile Networks | https://arxiv.org/abs/1806.06923 | 多个开源实现 | ICML 2018；连续 τ 隐式分位；风险偏好可调 |
| P3 | TQC: Truncated Quantile Critics | https://arxiv.org/abs/2005.04269 | sb3-contrib | 截断 top quantiles 抑过估计；分布 critic 但非严格 CVaR 策略优化 |
| P2 | C51: A Distributional Perspective on RL | https://arxiv.org/abs/1707.06887 | d3rlpy/CleanRL 等 | ICML 2017；categorical 回报分布；基础分布 RL |
| P3 | Efficient Risk-Averse RL / Optimistic CVaR | https://arxiv.org/abs/2205.05138 / https://arxiv.org/abs/1911.01546 | 无统一官方库 | 2022/AAAI 2020；风险厌恶/CVaR 探索参考 |

## 5e. 偏好学习 / PbRL（补充 2026-12-15）

| 优先级 | 论文 | 链接 | 代码/实现 | 备注 |
|---|---|---|---|---|
| P3 | Deep RL from Human Preferences | https://arxiv.org/abs/1706.03741 | 无统一官方库 | NeurIPS 2017；轨迹段 pairwise BT reward model + RL + active query；PbRL 基础 |
| P3 | PEBBLE: Feedback-Efficient Interactive RL via Relabeling Experience and Unsupervised Pre-training | https://arxiv.org/abs/2106.05091 | 官方代码；依赖较复杂 | ICML 2021；active query + reward model 更新后 relabel replay + 无监督探索预训练；实时 human feedback 防 reward exploitation |
| P3 | IPL: Inverse Preference Learning (Preference-based RL without a Reward Function) | https://arxiv.org/abs/2305.15363 | 官方代码 | NeurIPS 2023（Hejna/Sadigh）；离线 PbRL；Q 直接学偏好，无显式 reward model；参数更少 |
| P3 | DPO: Direct Preference Optimization | https://arxiv.org/abs/2305.18290 | 多个 LLM 库 | NeurIPS 2023；偏好对直接优化策略（vs ref log-ratio），无需显式 RM；LLM 对齐为主 |
| P3 | IPO: A General Theoretical Paradigm for Human Preferences | https://arxiv.org/abs/2310.12036 | 多个 LLM 库 | 2023；离线偏好优化理论范式；处理确定性偏好/过拟合 |
| P3 | InstructGPT / RLHF: Training Language Models to Follow Instructions with Human Feedback | https://arxiv.org/abs/2203.02155 | OpenAI 未开源 | NeurIPS 2022；SFT→RM→PPO+KL 经典 RLHF 流程 |
| P3 | APReL: Active Preference-based Reward Learning library | https://arxiv.org/abs/2108.07259 | 官方库 | 主动偏好查询/reward learning 工具参考 |

## 5f. 探索与课程学习（补充 2026-12-15）

| 优先级 | 论文/方法 | 链接 | 备注 |
|---|---|---|---|
| P3 | Count-based exploration / pseudo-counts (Bellemare 2016) / EX2 (Fu 2017) | https://arxiv.org/abs/1606.01868 / https://arxiv.org/abs/1703.01260 | 访问计数/pseudo-count 作为 novelty；UCB 型探索；高维需 density model |
| P3 | ICM: Curiosity-driven Exploration by Self-supervised Prediction | https://arxiv.org/abs/1705.05363 | ICML 2017；inverse+forward dynamics 预测误差；noisy-TV 风险 |
| P3 | RND: Exploration by Random Network Distillation | https://arxiv.org/abs/1810.12894 | ICLR 2019；固定随机网络预测误差作 novelty；随机/不可控环境需谨慎 |
| P3 | DIAYN: Diversity is All You Need | https://arxiv.org/abs/1802.06070 | ICLR 2019；无监督技能发现/互信息；PEBBLE 预训练参考 |
| P3 | Plan2Explore | https://arxiv.org/abs/2005.05960 | ICML 2020；world model ensemble disagreement 自监督探索 |
| P3 | NoisyNets: Noisy Networks for Exploration | https://arxiv.org/abs/1706.10295 | ICLR 2018；参数噪声替代 ε 噪声 |
| P3 | Go-Explore / Never Give Up | https://arxiv.org/abs/1901.10995 / https://arxiv.org/abs/2002.06038 | Go-Explore archive+return-then-explore；hard-exploration；Never Give Up |
| P3 | Curriculum Learning (Bengio 2009) / Automated Curriculum (Graves 2017) / ACL survey (Portelas 2020) | ICML 2009 / https://arxiv.org/abs/1704.03003 / https://arxiv.org/abs/2003.04664 | 手动/学习进度自动课程；分布偏移风险 |
| P3 | GoalGAN | https://arxiv.org/abs/1705.06366 | ICML 2018；GAN 生成约 50% 成功率目标 |
| P3 | ADR: Solving Rubik's Cube with a Robot Hand | https://arxiv.org/abs/1910.07113 | 2019；自动域随机化随性能扩范围 |
| P3 | PLR: Prioritized Level Replay | https://arxiv.org/abs/2010.03934 | ICML 2021；按学习空间优先回放关卡 |
| P3 | 本地 smoke: exploration_chain_smoke | `experiments/rl_algorithms/exploration_chain_smoke/` | 12 状态稀疏链；baseline 0 vs random_tie 50 ep 全成功 vs ucb_count 100 ep 全成功；0.48 s；仅 toy |

## 5g. 多目标 RL / MORL（补充 2026-12-15）

| 优先级 | 论文/方法 | 链接 | 代码/实现 | 备注 |
|---|---|---|---|---|
| P3 | A Survey of Multi-Objective Sequential Decision-Making | JAIR 2013（Roijers et al.） | 无 | MORL 基础综述；MOMDP/Pareto/标量化 |
| P3 | Pareto Q-Learning: Multi-Objective RL using Sets of Pareto Dominating Policies | JMLR 2014（Van Moffaert & Nowé） | 无统一库 | Q(s,a) 存非支配向量集合；表格可行，连续易集合爆炸 |
| P3 | Envelope Q-Learning: A Generalized Algorithm for Multi-Objective RL and Policy Adaptation | https://arxiv.org/abs/1908.08342 | https://github.com/RunzheYang/MORL | NeurIPS 2019；偏好条件 Q(s,a,ω)+envelope backup；一个网络覆盖多偏好、测试时换 w |
| P3 | PGMORL: Prediction-Guided Multi-Objective RL for Continuous Robot Control | ICML 2020（Xu et al.） | https://github.com/mit-gfx/PGMORL | 多 PPO workers（preference weights）+ 性能预测模型指导新 w 采样 + 演化；连续控制输出 Pareto 策略集 |
| P3 | MORL-Baselines | https://github.com/LucasAlegre/morl-baselines | 同左 | CleanRL 风格 MORL 算法库（Envelope/PGMORL/Pareto 等）；参考/复现 |
| P3 | MGDA: Multi-Task Learning as Multi-Objective Optimization | https://arxiv.org/abs/1810.04650 | 多实现 | NeurIPS 2018；多任务梯度冲突平衡，与 MORL 相关 |
| P3 | 本地 smoke: morl_pareto_front_smoke | `experiments/rl_algorithms/morl_pareto_front_smoke/` | — | A(1,.2),B(.55,.55),C(.2,1),D(.3,.3)；linear 只选 A/C（B 0/3，coverage .67，HV .3600）vs ε-constraint 选 A/B/C（HV .4825=true）；1.08 s；仅 toy |

## 5h. 从观测模仿 / 逆动力学 / 潜在动作（补充 2026-12-15）

| 优先级 | 论文/方法 | 链接 | 代码/实现 | 备注 |
|---|---|---|---|---|
| P3 | BCO: Behavioral Cloning from Observation | https://arxiv.org/abs/1805.01954 | 无统一官方库 | IJCAI 2018；探索数据训 IDM (s,s')->a，再给 observation-only 专家推断动作 + BC；需动作标注探索/动力学可辨识 |
| P3 | VPT: Video PreTraining | https://arxiv.org/abs/2206.11795 | https://github.com/openai/Video-Pre-Training | 2022；小标注 IDM 伪标注大规模无动作视频 → BC；需海量视频/算力 |
| P3 | LAPO: Learning to Act without Actions | https://arxiv.org/abs/2312.10812 | https://github.com/schmidtdominik/LAPO | ICLR 2024 spotlight；纯观测学 latent actions/latent policies/world models/IDMs；少量动作数据或 online reward 微调；latent→物理动作需解码/验证 |
| P3 | LS-IQ（observation-only inverse dynamics IRL） | https://arxiv.org/abs/2303.00599 | https://github.com/robfiras/ls-iq | 见 IRL survey；逆动力学从 observation-only 学 reward |
| P3 | GAIfO / Imitation from Observation | 经典 IfO 线 | imitation 库/文献 | observation-only 对抗模仿；训练不稳、需交互 |
| P3 | 本地 smoke: bco_inverse_dynamics_smoke | `experiments/rl_algorithms/bco_inverse_dynamics_smoke/` | — | 2D point-mass PD 专家；det: IDM MSE .0033/BC(inferred) .0041/oracle .0013；noise .05: IDM .0182；10.90 s；仅 toy |

## 5i. 离策略评估 / OPE（补充 2026-12-15）

| 优先级 | 论文/方法 | 链接 | 代码/实现 | 备注 |
|---|---|---|---|---|
| P2 | Empirical Study of Off-Policy Policy Evaluation for RL | https://arxiv.org/abs/1911.06854 | https://github.com/clvoloshin/OPE-tools | Voloshin et al. 2019/NeurIPS D&B 2021；OPE benchmark/COBS；系统比较 IS/DR/FQE/DICE 等；没有单一最优 |
| P2 | Doubly Robust Policy Evaluation and Learning | https://arxiv.org/abs/1103.4601 | 无统一库 | Dudík/Langford/Li ICML 2011；contextual bandit DR；模型或 propensity 正确则一致 |
| P2 | Doubly Robust Policy Evaluation and Optimization | https://arxiv.org/abs/1503.02834 | 无统一库 | Dudík et al. 2015；序列决策 DR |
| P2 | Doubly Robust Off-policy Value Evaluation for RL | ICML 2016（Jiang & Li） | 无统一库 | PDIS/DR 序列版本；长时程+propensity |
| P3 | MAGIC: Data-Efficient Off-Policy Policy Evaluation | ICML 2016（Thomas & Brunskill） | 无统一库 | 混合 IS/DR；bias-variance 权衡 |
| P2 | DualDICE / DICE | https://arxiv.org/abs/1906.04733 / https://arxiv.org/abs/2007.03438 | 参考实现分散 | DualDICE（NeurIPS 2019）behavior-agnostic 稳态分布纠正；DICE（NeurIPS 2020）regularized Lagrangian；不需显式 propensity，但需 reward/转移/特征覆盖 |
| P3 | High-Confidence OPE / FQE | AAAI 2015（Thomas et al.）等 | 参考实现分散 | OPE 置信界/Fitted Q Evaluation；安全策略筛选；方差大/模型依赖 |
| P2 | 本地 smoke: ope_contextual_bandit_smoke | `experiments/rl_algorithms/ope_contextual_bandit_smoke/` | — | true .6300；DM misspec bias -.28；p_b .5/.1/.05：IPS std .032/.075/.112、SNIPS .030/.053/.075、DR .022/.037/.054；0.28 s；仅 contextual bandit |

## 5j. iLQR / DDP / 轨迹优化（补充 2026-12-15）

| 优先级 | 论文/方法 | 链接 | 代码/实现 | 备注 |
|---|---|---|---|---|
| P3 | DDP: second-order gradient method for optimal trajectories | Mayne 1966 | 无统一库 | DDP 原始；二阶 dynamics 展开；局部二次收敛但实现/非正定处理复杂 |
| P3 | iLQR/iLQG: generalized iterative LQG | Todorov & Li, ACC 2005 | 多个开源实现 | Gauss-Newton 近似（忽略 f 二阶导）；反向 Riccati + 前向线搜索；局部最优、需 dynamics/cost |
| P3 | Control-Limited DDP | Tassa/Mansard/Todorov, ICML 2014 | 作者参考实现分散 | 反向 box-QP 处理控制界 `u_min≤u≤u_max`；实际机器人常用 |
| P3 | Online trajectory optimization / iLQG++ | Tassa/Erez/Todorov, IROS 2012 | — | receding-horizon trajectory optimization / MPC |
| P3 | ALTRO: Fast Solver for Constrained Trajectory Optimization | Howell et al., IROS 2019 | 参考实现分散 | AL-iLQR 约束轨迹优化；状态/控制约束；实现/调参复杂 |
| P3 | MPC survey: Constrained MPC | Mayne et al., Automatica 2000 | — | receding horizon/稳定性/约束理论背景 |
| P3 | 本地 smoke: ilqr_double_integrator_smoke | `experiments/rl_algorithms/ilqr_double_integrator_smoke/` | — | 2D double integrator + 软障碍；4 runs J 1280→271.90、goal err .046、min_obs_dist .687<R=.8、final speed .206、max|u|=1.0；0.74 s；仅 toy |

## 5k. 统计评估 / rliable（补充 2026-12-15）

| 优先级 | 论文/方法 | 链接 | 代码/实现 | 备注 |
|---|---|---|---|---|
| P2 | Deep RL at the Statistical Precipice (rliable) | https://arxiv.org/abs/2108.13264 | https://github.com/google-research/rliable （Apache-2.0） | NeurIPS 2021 Outstanding Paper；IQM/median/mean、stratified bootstrap CI、probability of improvement、performance profiles、score distributions；report all runs/足够 seeds |
| P2 | Deep Reinforcement Learning that Matters | https://arxiv.org/abs/1709.06560 | — | AAAI 2018；seed/超参/实现差异；指出不可只报少量 seeds/单次结果 |
| P2 | How Many Random Seeds? Statistical Power Analysis in Deep RL | https://arxiv.org/abs/1806.08295 | — | Colas et al. 2018；seed 数与统计功效/t-test/bootstrap；3 seeds 很弱 |
| P2 | 本地 smoke: rliable_eval_smoke | `experiments/rl_algorithms/rliable_eval_smoke/` | — | 3 methods×20 tasks×10 seeds×3 worlds；spiky_high mean .726/median .817/IQM .817/catastrophic .142；consistent mean .777/IQM .776/catastrophic 0；`P(IQM_spiky>consistent)=1.000`；0.12 s；仅合成 |

## 6. CARLA / 自动驾驶

| 优先级 | 论文/项目 | 链接 | 代码 | 备注 |
|---|---|---|---|---|
| P0 | CARLA: An Open Urban Driving Simulator | https://arxiv.org/abs/1711.03938 | https://github.com/carla-simulator/carla | 0.9.16，项目环境 |
| P1 | Roach: End-to-End Urban Driving by Imitating a RL Coach | https://arxiv.org/abs/2108.08265 | https://github.com/zhejz/carla-roach | RL coach + IL；旧版 CARLA，需核实 |
| P2 | CIRL: Controllable Imitative RL for Vision-based Self-driving | https://arxiv.org/abs/1807.03776 | 旧版 CARLA | IL+RL 早期工作 |
| P1 | CARLA Leaderboard | https://leaderboard.carla.org/ | https://github.com/carla-simulator/leaderboard | 官方评测 |
| P1 | ScenarioRunner | https://scenario-runner.readthedocs.io/ | https://github.com/carla-simulator/scenario_runner | 场景执行 |

## 7. 阅读顺序建议

1. PPO + SAC（先懂 on-policy/off-policy 和连续控制）；
2. IQL + TD3+BC（离线最小集）；
3. Roach（CARLA RL 的观测/动作/奖励设计）；
4. 项目 `ivfc_grpo.py` + `ivfc_rewards.py`（已有资产）；
5. 需要时再看 CQL/Cal-QL、FQL（flow + one-step distill）、Q-chunking（动作块 RL，FQL 的 h-step 扩展）、DQC（长 critic + 短 reactive 策略，Q-chunking 后续）、DSRL（冻结 diffusion/flow 的 latent-noise RL steering）、DPPO（PPO 微调 diffusion policy 权重）、DreamerV3/TD-MPC2、CPO/分层；缺 reward 时可评估 IRL（IQ-Learn/LS-IQ），但只作辅助、不替代 cost/shield；
6. 有离线 cost/reward 标签后再看 offline model-based（MOReL/MOPO/COMBO/RAMBO）和 offline safe（COptiDICE/PDCA/Semi-gradient DICE）；
7. 轨迹生成/规划（Trajectory Transformer / Diffuser / Decision Diffuser）只做 tiny 重建/延迟探针，不直接上 CARLA；
8. HRL 先做“规则高层 + 固定低层”的 mock 对照，再考虑 HIRO/Option-Critic；离线 goal-conditioned 层次 RL 可看 HIQL（arXiv:2307.11949，reward-free/action-free value + 子目标 AWR），但需动作标签/确定性 dynamics。
9. 风险敏感/舒适尾部评估可看 `risk_sensitive_rl_survey.md`（CVaR policy / 分布 critic QR-DQN/IQN/DSAC/TQC）；先用于 cost CVaR/p95 评估与 P2/P3 小实验，不替代 hard cap/early/shield。
10. 偏好学习/reward model 可看 `preference_based_rl_survey.md`（Christiano/PEBBLE/IPL/DPO）；只作未来舒适性偏好/P3，不替代 cost/failure 数据与 shield。
11. 稀疏奖励/探索/课程可看 `exploration_curriculum_survey.md`；IVFC 先靠任务先验/硬参数/包络，探索 bonus/自动课程排 P3，安全关键任务需 shield。
12. 多目标/Pareto 评估与偏好条件策略可看 `multi_objective_rl_survey.md`（Envelope Q-learning/PGMORL/ε-constraint）；安全仍是约束+shield，不是可 trade-off 目标；排 P3。
13. r16 无原始动作的候选路线可看 `observation_only_imitation_survey.md`（BCO/VPT/LAPO/IDM）；需少量动作标注/CARLA/mock 对齐与可辨识动力学，仍解决不了 reward/cost，排 P3。
14. 离线候选筛选/OPE 可看 `off_policy_evaluation_survey.md`（IS/SNIPS/DR/FQE/DICE/DualDICE/COBS）；需要 reward/动作/propensity/support，不能替代安全/闭环，排 P2/P3 评估工具。
15. 经典模型基轨迹优化可看 `ilqr_ddp_survey.md`（iLQR/DDP/control-limited DDP/ALTRO/MPC）；需可靠 dynamics+cost，约束/非凸/实时风险，排 P3 专家/规划参考。
16. 结果汇总/对比统计可看 `statistical_evaluation_survey.md`（rliable：IQM/median+stratified bootstrap CI+probability of improvement+catastrophic rate/profile）；mean 与 IQM 可能排序相反，IQM 也会掩盖尾部 failure；排 P2 方法学。

## 8. 备注

- arXiv 链接可能随版本更新；引用时记录版本号/日期。
- 代码链接以官方仓库为准；第三方复现（如 CORL/d3rlpy）只作为实现参考。
- 未列入的 TransFuser/InterFuser/Think2Drive 等主要是 IL/规划路线，不在本线范围；需要时另开笔记。
