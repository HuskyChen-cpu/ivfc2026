# 框架 survey：CleanRL / SB3 / Tianshou / RLlib / Acme / Sample Factory / TorchRL / d3rlpy / CORL / skrl / imitation / ElegantRL / SBX

快照日期：2026-12-11。commit、许可证、维护状态来自 GitHub API / `git ls-remote` / 本地浅克隆；未标注的“维护状态”只代表最近 push，不代表质量承诺。  
**所有框架都不原生支持 CARLA**：需要自建 Gymnasium wrapper，或接 Roach/CIRL 之类的旧 CARLA RL 环境。本文的“CARLA”列指“是否有官方或成熟现成适配”。

## 1. 总表

| 框架 | 仓库 / commit | 许可证 | 最近 push | 算法范围 | 观测/动作 | CARLA | 离线 RL | 24GB 可行性 | 结论 |
|---|---|---|---|---|---|---|---|---|
| CleanRL | `vwxyzjn/cleanrl` @ `fe8d8a0` (2026-04-20) | MIT | 活跃 | PPO/SAC/TD3/DQN/C51/Rainbow/DDPG/PPG/RND/PQN/QDagger，含 JAX 变体 | Gymnasium `Box`/`Discrete`/图像；连续 `Box` | 需自建 wrapper | 仅 QDagger（离线蒸馏），无 CQL/IQL | 轻松 | 读算法/快速原型首选 |
| Stable-Baselines3 | `DLR-RM/stable-baselines3` @ `95a4016` (2026-11-28)，PyPI 2.9.2 | MIT | 稳定维护 | A2C/DDPG/DQN/HER/PPO/SAC/TD3；contrib 有 TQC/CrossQ/RecurrentPPO/MaskablePPO 等 | `Box`/`Discrete`/`MultiDiscrete`/`MultiBinary`/`Dict`；`CnnPolicy`/`MultiInputPolicy` | 需自建 wrapper | 无 | 轻松 | 第一版在线 baseline 首选 |
| Tianshou | `thu-ml/tianshou` @ `7d8d460` (2026-12-10)，v2.1.0 | MIT | 活跃 | 在线 DQN 家族/A2C/PPO/TRPO/NPG/DDPG/TD3/SAC/RedQ；离线 CQL/TD3+BC/BCQ/CRR；GAIL；实验性 model-based/MARL | 任意 Gymnasium 空间；自定义网络 | 需自建 wrapper | CQL/TD3+BC/BCQ（连续）/CRR（离散）（**无 IQL/AWAC**） | 轻松 | 需要模块化+离线时备选 |
| LeRobot | `huggingface/lerobot` @ `09227cf` (2026-12-10)，PyPI 0.7.1 | Apache-2.0 | 活跃（~29k stars） | 模仿学习 ACT/Diffusion/VQ-BeT/DiT；HIL-SERL/TDMPC；VLA/world/reward models | 机器人硬件；LeRobotDataset（Parquet+MP4） | **无 CARLA** | 无标准离线 RL（HIL-SERL 需人干预） | 小策略可以，完整训练偏重 | 动作头/模仿学习参考，非第一起点 |
| RLlib | `ray-project/ray` @ `b31f190` (2026-12-10)，smoke ray 2.40.0 | Apache-2.0 | 活跃 | PPO/APPO/IMPALA/DQN/Rainbow/SAC/TD3/DDPG/A2C/MARL 等 | Gymnasium/多智能体；自定义 `RLModule` | 需自建 wrapper | 版本相关（历史有 CQL/BC/MARWIL，需按版本核实） | 可以，但依赖重 | 分布式/多智能体才考虑；CPU PPO smoke 已通 |
| Acme | `google-deepmind/acme` @ `1bc05be` (2026-11-12) | Apache-2.0 | 活跃（研究向） | DQN/D4PG/DDPG/MPO/SAC/PPO/IMPALA 等；JAX/TF | Gym/dm_env；自定义 | 需自建 | 有离线组件 | 可以 | 读 DeepMind 参考实现，不作第一起点 |
| Sample Factory | `alex-petrenko/sample-factory` @ `cb3e914` (2026-11-29) | MIT | 活跃 | PPO/APPO（同步/异步），高吞吐 | 图像/向量；`Box`/`Discrete` | 需自建 | 无 | 可以，但很吃 CPU/环境并行 | 只适合大规模 PPO 采样 |
| TorchRL | `pytorch/rl` @ `0645ec1` (2026-12-10) | MIT | 活跃 | PPO/SAC/TD3/DQN/IQL/CQL/Dreamer/TD-MPC2/Decision Transformer 等 | TensorDict；任意结构化观测/动作 | 需自建 | IQL/CQL/Decision Transformer | 可以 | 统一 data+algos，学习曲线陡 |
| skrl | `Toni-SM/skrl` (PyPI 2.1.2，2026-11-21 push) | MIT | 活跃 | A2C/PPO/RPO/SAC/TD3/DDPG/TRPO/DQN 系列/CEM/IPPO/MAPPO；PyTorch/JAX/Warp | Gymnasium；自定义模型 | 需自建 | **无**（在线 RL） | 轻松 | 轻量显式，Isaac Lab/JAX 备选 |
| imitation | `HumanCompatibleAI/imitation` (PyPI 1.0.1，2025-01 push) | MIT | 维护变慢 | BC/DAgger/GAIL/AIRL/密度奖励 | Gymnasium + SB3 | 需自建 | 模仿学习/轨迹 | 轻松 | BC/DAgger 参考；钉 SB3 2.2.1 |
| ElegantRL | `AI4Finance-Foundation/ElegantRL` (PyPI 0.3.6，2026-02 push) | Apache-2.0（LICENSE） | 活跃 | DDPG/TD3/SAC/PPO/REDQ/DQN/MARL | Gym/Isaac Gym；自定义 | 需自建 | 无 | 可以（Isaac Gym 另计） | Isaac Gym 并行备选，CPU PPO smoke 已通，不作第一起点 |
| SBX | `araffin/sbx` (PyPI `sbx-rl` 0.28.0，2026-10 push) | MIT | 活跃（proof of concept） | SAC/TQC/DroQ/PPO/DQN/TD3/DDPG/CrossQ/SimBa | Gymnasium；SB3 风格 | 需自建 | 无 | 轻松 | JAX 对照，不作第一起点 |
| d3rlpy | `takuseno/d3rlpy` @ `38c34b6` (2025-09-11)，2.8.1 | MIT | 维护中 | 离线 CQL/IQL/TD3+BC/AWAC/Cal-QL/BC/BCQ/CRR/EDAC/ReBRAC 等；也在线 | 向量/像素观测；连续/离散 | 需自建 wrapper | **首选** | 轻松 | 离线 RL 第一选择 |
| OmniSafe | `PKU-Alignment/omnisafe` @ `15603dd` (2025-03-17) | Apache-2.0 | 维护（2025-03；0.5.0 CPU smoke 通过） | PPO-Lag/TRPO-Lag/CPO/PCPO/RCPO/PID-Lag/FOCOPS/IPO/CRPO/P3O/CUP/Simmer/safe offline 等 | Safety-Gymnasium；自定义 env；连续/离散 | 无原生 CARLA | 安全离线（BCQ-Lag/C-CRR） | 轻松 | 安全/约束 RL 参考 |
| DI-engine | `opendilab/DI-engine` @ `d0b21d0` (2026-11-25) | Apache-2.0 | 活跃 | DQN/PPO/TD3/SAC/IMPALA/MARL/IL/离线 CQL/DT/EDAC/model-based 等 | `dizoo` 多环境；Gym 0.25 | **核心无 CARLA** | CQL/TD3BC/DT/EDAC | 可以但重 | 参考/二期，不作第一起点 |
| CORL | `tinkoff-ai/CORL` @ `6afec90` (2023-08-01) | Apache-2.0 | **已归档** | 单文件 CQL/IQL/TD3+BC/AWAC/Cal-QL/BC/DT/EDAC 等 | 向量观测为主；D4RL 风格 | 无 | 参考实现 | 轻松 | 读代码/复现，不作为依赖 |

> LeRobot 本轮只做只读 survey（Apache-2.0，PyPI 0.7.1，Python>=3.12，main `09227cf` 2026-12-10）；它是机器人模仿/策略工具链，不是 CARLA RL 框架，未安装/未跑 smoke；详见 `lerobot_survey.md`。

## 2. CleanRL

- 仓库：https://github.com/vwxyzjn/cleanrl  
- 文档：https://docs.cleanrl.dev/  
- 定位：**单文件、可读、可复制**的算法实现；不是模块化库，官方明确不建议 `import cleanrl`。
- 覆盖：`ppo.py` / `ppo_continuous_action.py` / `sac_continuous_action.py` / `td3_continuous_action.py` / `dqn.py` / `c51.py` / `rainbow_atari.py` / `ddpg_continuous_action.py` / `ppg_procgen.py` / `pqn.py` / `qdagger_*`；另有 JAX 版本。
- 输入/动作：Gymnasium `Box` / `Discrete`；连续控制用对角高斯策略，动作按 `action_space` 缩放。
- 训练流程（PPO 连续版）：N 个并行 env 采样 `num_steps` → 计算 GAE → 多个 minibatch/epoch 做 clipped surrogate + value loss + entropy → 周期评估/保存。SAC 版：replay buffer → 双 Q + target Q + 自动熵系数 → 延迟 policy 更新。
- 离线：只有 QDagger（用教师 Q 做离线蒸馏），没有 CQL/IQL/TD3+BC。
- CARLA：无；需要把 CARLA/IVFC 封装成 Gymnasium env（`reset` 返回 obs, info；`step` 返回 obs, reward, terminated, truncated, info）。
- 24GB：任何单卡都能跑；真正瓶颈是环境采样。
- 优点：代码短、无抽象税、调试直观、复现实验方便；适合在 IVFC 上快速改 reward/动作。
- **CPU smoke（2026-12-14）**：`sac_continuous_action.py` / `td3_continuous_action.py` Pendulum 5k 正常结束；SAC SPS 268→249、TD3 431→412；需 `PYTHONPATH=<cleanrl repo root>`、`--no-cuda`、显式 `learning-starts`；5k 未收敛，只作链路/读实现对照。
- 坑：依赖钉得旧（pyproject 要求 Python `>=3.8,<3.11`、`torch==2.4.1`、`gym==0.23.1`、`gymnasium==0.29.1`）；不同算法文件有重复代码；没有统一 callback/checkpoint 体系；并行采样只靠 Gym VecEnv。
- IVFC 适配：**推荐作为 PPO/SAC 的参考实现和二次开发底稿**；如果只想快速跑 residual PPO，可直接复制 `ppo_continuous_action.py` 改 env/动作后处理。

## 3. Stable-Baselines3 (SB3)

- 仓库：https://github.com/DLR-RM/stable-baselines3  
- 论文：https://jmlr.org/papers/v22/20-1364.html  
- 定位：PyTorch 版 Stable Baselines，强调可靠、文档、统一接口；当前 PyPI 2.9.2（要求 Python>=3.10、torch>=2.8）。
- 核心算法：A2C、DDPG、DQN、HER、PPO、SAC、TD3；SB3 Contrib 提供 TQC、CrossQ、RecurrentPPO、MaskablePPO、QR-DQN 等；SBX 提供 JAX 加速变体。
- 输入/动作：`Box`/`Discrete`/`MultiDiscrete`/`MultiBinary`；`Dict` 观测用 `MultiInputPolicy` + `CombinedExtractor`；图像用 `CnnPolicy`。
- 训练流程：`model.learn(total_timesteps)`；内部 `collect_rollouts` → `train`；支持 `VecEnv`/`SubprocVecEnv`、callbacks、TensorBoard、save/load、`evaluate_policy`。
- 离线：无 CQL/IQL；不要用 SB3 做 offline RL。
- CARLA：无官方；自建 `gymnasium.Env`，或用 `VecEnv` 包多个 CARLA 实例（每个实例都很重，实际不推荐多进程）。
- 24GB：轻松；SAC/PPO 的小 CNN/MLP 只占几百 MB。
- 优点：最稳的工程接口；文档/示例多；保存加载、评估、回调齐全；适合 first baseline。
- 坑：算法实现不易改（要 subclass）；没有 offline；`Dict` + 图像 + 1ch BEV 需要自己写 extractor；SB3 2.9 要求 torch>=2.8，老环境要锁版本。
- 扩展：`sb3-contrib` 2.9.2 提供 TQC/CrossQ/RecurrentPPO/MaskablePPO/QRDQN/TRPO 等；实测 TQC/CrossQ Pendulum 10k 均能跑（但远未收敛，CrossQ 240s 明显更慢）；RecurrentPPO CartPole 30k eval 284.8（过线）；MaskablePPO 5-token mock 30k 非法动作 0，但策略塌缩到 accelerate/constant。
- IVFC 适配：**P0 推荐**。用 `MultiInputPolicy` 或自定义 `CombinedExtractor` 接 `{rgb, bev, ego}`；动作 `Box(3)`；`SAC` 做 residual，`PPO` 做 on-policy 对照。**mock 50k/20ep 5 seeds（2026-12-14）**：strong base PPO α=.15 **92.28±1.04**（同 best-of-5 92.46±0.71），SAC **90.38±1.23**；PPO 高 +2.1、快约 10×，strong base 首选 PPO。weak base PPO α=.25 58.42±10.75（best-of-5 59.12±9.31），SAC 85.83±0.92（5 seeds，5/5 best 在 50k）——weak base 优先 SAC，但等真实 base 强度再定。

## 4. Tianshou

- 仓库：https://github.com/thu-ml/tianshou  
- 论文：https://arxiv.org/abs/2107.14171  
- 定位：模块化 PyTorch RL 库；v2.1 重构后区分 `Algorithm` / `Policy`，在线/离线/多智能体/模仿学习分目录。
- 覆盖：DQN 家族（Double/Dueling/Branching/C51/Rainbow/QR-DQN/IQN/FQF）、A2C/PPO/TRPO/NPG/REINFORCE、DDPG/TD3/SAC/RedQ/Discrete SAC；离线 CQL/TD3+BC/BCQ/CRR（在 `algorithm/imitation/` 下）；GAIL；实验性 model-based/MARL。**没有 IQL/AWAC**（截至本 commit）。
- 输入/动作：任意 Gymnasium 空间；支持 dict/自定义 state；RNN 策略；向量 env；EnvPool。
- 训练流程：`Collector` 采样 → replay buffer → `Algorithm.update`；`Trainer`/highlevel API 管理 epoch、评估、日志；离线算法直接用固定 dataset buffer 更新。
- 离线：CQL、TD3+BC、BCQ（连续）、CRR（离散）；没有 IQL/AWAC/Cal-QL。
- CARLA：无官方；自建 wrapper。
- 24GB：轻松。
- 优点：抽象清晰，适合改算法；离线/在线/模仿学习在一个库；测试覆盖较好；支持 PER/n-step/RNN。
- 坑：v2 API 与旧教程/博客差异大（`tianshou.algorithm` 新路径）；Python 3.11+；文档更新滞后；生态不如 SB3。
- 实测（2026-12-11，CPU smoke）：Tianshou 2.1 PPO CartPole 20k 步 `best_reward=172.5`（未过 195），9.7 s；`test_in_training=True` 必须同时给 `test_collector` 和 `stop_fn`，否则构造参数时报错。DiscreteCQL 离线：Collector 采 5k transitions + 1k updates 正常结束（13.3 s）；ContinuousCQL（Pendulum，5k transitions + 1k updates）18.7 s；TD3+BC 8.0 s。手工 `ReplayBuffer.add` 单步 Batch 会触发 n-step shape 错误。continuous BCQ（Pendulum，5k transitions + 1k updates）8.3 s，pred finite；`BCQ` algorithm 层没有 `compute_action`，要用 `algorithm.policy.compute_action`；DiscreteCRR + DiscreteBCQ 也已跑通（CartPole，各 1k updates，2.7/1.4 s）；CRR 只有 discrete。**online SAC（2026-12-14）**：Pendulum 3k transitions / 2 epochs，best_reward -1150.1，11.5 s，仅链路；`OffPolicyTrainerParams` 的 `test_in_training=True` 必须同时给 `test_collector` 和 `stop_fn`，`show_progress=False` 仍会打印内部 gradient tqdm。**SAC mock residual（2026-12-14）**：α=.25、50k × 3 seeds，best_reward 85.88/86.14/86.93（mean 86.32±0.45），~221 s/seed；低于 SB3 SAC 同预算 5 seeds 90.38±1.23、PPO 5 seeds 92.28±1.04；SB3 旧 77.3 是 20k/10-episode，Tianshou 不优先。
- IVFC 适配：如果 SB3 的封装不够、又不想自己写算法，可用 Tianshou 的 CQL/TD3+BC 做离线对照；在线 residual 仍优先 SB3/CleanRL。

## 5. RLlib

- 仓库：https://github.com/ray-project/ray（`rllib/`）  
- 论文：https://arxiv.org/abs/1712.09381  
- 定位：Ray 生态的分布式 RL 库；支持多智能体、离线/在线、多个前端（PyTorch/TF）。
- 覆盖：PPO/APPO/IMPALA/DQN/Rainbow/SAC/TD3/DDPG/A2C/MARL 等；新 API stack 用 `RLModule`/`EnvRunner`。
- 输入/动作：Gymnasium/多智能体；自定义 module；支持复杂观测。
- 离线：历史上提供 CQL/BC/MARWIL 等；新 API stack 下支持情况随版本变化，使用前必须查对应版本文档。
- CARLA：无官方；自建多智能体 env。
- 24GB：算法本身可以；Ray 集群/对象存储/多 worker 开销大；单机小实验不划算。
- 优点：分布式、多智能体、超参搜索、与 Ray Tune 集成。
- 坑：依赖巨大（ray 仓库约 890MB，安装包也大）；API 变动频繁；调试链路长；单卡 IVFC 用不上它的核心优势。
- **CPU smoke（2026-12-14，Ray 2.40.0）**：独立 `envs/rl_rllib`（Python 3.10 / ray 2.40.0 / torch 2.8.0+cpu / gymnasium 1.0.0）；PPO `num_env_runners=0`、5 iterations：CartPole 20k return **82.24**（12.0 s）、Pendulum 10k return **-1307.95**（7.8 s）；离散/连续动作链路正常，预算小不作性能结论。**安装坑**：`ray[rllib]` 不自动装 torch，必须先装 CPU torch；2.40 默认新 API stack，`episode_return_mean` 在 `result["env_runners"]`；dashboard/deprecation warning 多。详见 `experiments/rl_algorithms/smoke_rllib_ppo/README.md`。
- IVFC 适配：**暂不推荐**。除非后续要做多车/多智能体或大规模并行扫描；单 CARLA/单实例仍用 SB3。

## 6. Acme

- 仓库：https://github.com/google-deepmind/acme  
- 论文：https://arxiv.org/abs/2006.00979  
- 定位：DeepMind 的研究框架，强调可读的 agent 组件和分布式/单流两种规模；JAX + TensorFlow 生态。
- 覆盖：JAX agents 含 AIL/ARS/BC/BVE/CQL/CRR/D4PG/DQN/IMPALA/LfD/MBOP/MPO/PPO/PWIL/R2D2/RND/SAC/SQIL/TD3/ValueDice/WPO；TF agents 含 BC/BCQ/CRR/D4PG/DDPG/DMPO/DQfD/DQN/IMPALA/IQN/MCTS/MPO/R2D2/R2D3/SVG0-prior。离线示例有 `run_bc.py`、`run_bcq.py`、`run_cql_jax.py`。
- 依赖（`setup.py`）：`jax==0.4.3`、`jaxlib==0.4.3`、`tensorflow==2.8.0`、`dm-reverb==0.7.2`、`dm-launchpad==0.5.2`、`dm-env`；版本很老，需单独 venv。
- 输入/动作：dm_env/Gym；自定义。
- CARLA：无官方；自建。
- 24GB：可以；JAX 编译/依赖是主要成本。
- 优点：DeepMind 参考实现质量高；分布式组件完整；适合读设计。
- 坑：安装/版本兼容麻烦（jax/tf 版本敏感）；社区小；与 PyTorch 生态割裂；CARLA 无现成适配。
- IVFC 适配：**只读参考**，不作为第一起点。

## 7. Sample Factory

- 仓库：https://github.com/alex-petrenko/sample-factory  
- 论文：https://arxiv.org/abs/2006.11751  
- 定位：极致吞吐的 PPO/APPO 实现，专注图像/3D 环境；同步/异步采样。
- 覆盖：PPO/APPO（主要），支持单/多智能体、自对弈、多策略。
- 输入/动作：图像/向量；`Box`/`Discrete`；自动根据 action/obs space 建模型。
- CARLA：无官方；需要自建 env，且每个 CARLA 实例很重，APPO 的并行优势难以发挥。
- 24GB：算法可以；但需要大量 CPU/环境 worker，CARLA 场景下不现实。
- 优点：采样吞吐高；工程成熟；适合 IsaacGym/VizDoom/DMLab。
- 坑：只做 PPO 家族；CARLA 单实例延迟高，异步 worker 会放大资源需求；不适合离线。
- IVFC 适配：**不推荐第一版**；如果以后有大规模并行 CARLA 集群再说。

## 8. TorchRL

- 仓库：https://github.com/pytorch/rl  
- 论文：https://arxiv.org/abs/2306.00577  
- 定位：PyTorch 官方风格的 RL 库，核心是 `TensorDict` 数据模型 + 可组合的 env/collector/replay/objective。
- 覆盖（0.15 文档）：PPO/SAC/TD3/DQN/IQL/CQL/Dreamer/TD-MPC2/Decision Transformer/CrossQ/GAIL/BC/MAPPO/IPPO 等；离线数据、memmap replay、多智能体。
- 输入/动作：`TensorDict`，任意嵌套观测/动作；对复杂多模态输入友好。
- CARLA：无官方；自建 env，包装成 TensorDict。
- 24GB：可以；代码抽象层多，性能取决于实现。
- 优点：数据模型统一；离线/在线/模型基都能放一起；与 PyTorch 生态一致；新算法跟进快。
- 坑：学习曲线陡；API 仍在演进；文档示例多但版本差异大；CARLA 适配仍需自己写。
- 实测（2026-12-11，CPU smoke）：torchrl 0.14.1 + torch 2.8 的 `GymEnv → Collector → ClipPPOLoss → PPOTrainer` 能跑完 Pendulum 20k/100k frames，但默认配置 eval 接近随机（-1237.9 / -1038.5），未学到有效策略；`ProbabilisticActor` 必须开 `return_log_prob=True` 并写 `action_log_prob`，否则 `ClipPPOLoss` KeyError。TorchRL 0.15 要求 torch>=2.11，当前只能用 0.14.1。
- IVFC 适配：如果要把 RGB+BEV+ego 做成统一 TensorDict、并同时试 IQL/CQL/TD-MPC2，TorchRL 是长期统一栈的候选；第一版不必上。

## 9. d3rlpy

- 仓库：https://github.com/takuseno/d3rlpy  
- 定位：离线 RL 优先的库，API 简单（`fit(dataset)` / `fit_online(env)`）。
- 覆盖：CQL、IQL、TD3+BC、AWAC、Cal-QL、BC、BCQ、CRR、EDAC、ReBRAC、SAC-N、LB-SAC、Decision Transformer 等；连续/离散；支持像素观测（`PixelObservationScaler`）。
- 输入/动作：`MDPDataset`（observations/actions/rewards/terminals）；向量或图像；连续/离散动作。
- CARLA：无官方；离线数据不依赖 CARLA，在线 `fit_online` 需要 Gym wrapper。
- 24GB：轻松；小 MLP/CNN。
- 优点：离线算法最全；实现经过 D4RL 基准；文档/例子多；CPU 也能跑小数据。
- 坑：数据格式要求严格（episode/terminal 边界）；图像+dict 观测需要自定义 encoder；在线部分不如 SB3 灵活；版本 2.8.1（2025-09）后更新放缓。
- 实测（2026-12-11，CPU smoke）：d3rlpy 2.8.1 的 IQL/TD3+BC/BC/AWAC/CQL/Cal-QL 都能在随机 Pendulum 数据上完成 `fit → predict → save/load`；1k 更新耗时约 3–39 s（CQL/Cal-QL 最慢）。AWAC 在随机数据上 `actor_loss≈3e4`，正式实验需检查 advantage 权重。DecisionTransformer 500 更新 81.3 s，单步推理需 `as_stateful_wrapper(target_return=...)`，`fit()` 不返回 history。
- IVFC 适配：**离线 Q/重排/Cal-QL 的首选实现**；把 r16 转成 `MDPDataset` 即可试 IQL/CQL/TD3+BC。

## 10. OmniSafe（安全/约束 RL 专用）

- 仓库：https://github.com/PKU-Alignment/omnisafe  
- 论文：JMLR 2024, http://jmlr.org/papers/v25/23-0681.html  
- 定位：安全 RL 的 benchmark/toolkit；PPO-Lag/TRPO-Lag/CPO/PCPO/RCPO/PID-Lag/FOCOPS/IPO/CRPO/P3O/CUP/Simmer/safe offline 等。
- 环境：Safety-Gymnasium；支持自定义 env；无 CARLA 原生适配。
- 关键实现：PPOLag 用 `(A_r - λA_c)/(1+λ)`；λ 按平均 episode cost 更新并 clamp；PID-Lag 用 Kp/Ki/Kd + 积分裁剪；CPO 是 TRPO 二阶实现。
- 实测（2026-12-11）：把 PPOLag 公式移植到 mock IVFC，3 seeds 下 speed cost 0.901→0.099，但 lateral cost 0→0.115、reward 不稳；说明单 cost 会转移风险。详见 `notes/rl_algorithms/omnisafe_survey.md` 和 `experiments/rl_algorithms/cost_critic_ppo_omnisafe_style/`.
- **CPU smoke（2026-12-14，OmniSafe 0.5.0）**：独立 `envs/rl_omnisafe`（torch 2.8.0+cpu / safety-gymnasium 0.4.1 / mujoco 2.3.0 / numpy 1.26.4）；真实 PPOLag on SafetyPointGoal1-v0，40k steps/2 epochs：EpRet -0.147/-0.009、EpCost 77.65/64.10、λ .036→.070、133 s、~308 FPS；actor/reward critic/cost critic/λ 更新链路正常。2 epochs 未收敛，只作链路 smoke；不是 CARLA/IVFC。坑：`--env-id`、绝对 log-dir、≥40k steps、numpy 1.26.4。
- 结论：作为安全约束的**参考实现**，不整体引入；移植公式即可。维护到 2025-03，Python 3.8–3.10/torch>=1.10，需固定环境。

## 11. CORL

- 仓库：https://github.com/tinkoff-ai/CORL  
- 定位：CleanRL 风格的离线 RL 单文件集合；D4RL 基准。
- 覆盖：CQL、IQL、TD3+BC、AWAC、Cal-QL、BC、DT、EDAC、ReBRAC、SAC-N、LB-SAC、SPOT。
- 状态：**2023-08 归档（archived）**，不再维护；但代码短、可读，适合对照公式。
- 输入/动作：D4RL 向量观测为主；图像需要自己改 encoder。
- IVFC 适配：读 `algorithms/offline/iql.py`、`cql.py`、`td3_bc.py` 的 loss 实现；不作为长期依赖。

## 12. 选型建议（针对 IVFC）

1. **在线 residual / 低层控制**：SB3（SAC/PPO）→ 需要读透/魔改时用 CleanRL。
2. **离线 Q/重排/offline-to-online**：d3rlpy（IQL/CQL/TD3+BC/Cal-QL）→ 公式对照 CORL。
3. **需要模块化+离线+模仿学习**：Tianshou（CQL/TD3+BC/BCQ/CRR）。
4. **长期统一多模态栈**：TorchRL（TensorDict + IQL/CQL/TD-MPC2）。
5. **不推荐第一版**：RLlib（CPU smoke 已通，但仍太重）、Acme（JAX/TF 生态）、Sample Factory（PPO-only + 吃环境并行）。

## 13. 维护/许可证备注

- 所有列的仓库都可研究/二次开发；CORL 已归档，d3rlpy 最近 push 2025-09，CleanRL 最近 push 2026-04；使用前固定 commit。
- CARLA 本身代码 MIT，但资产/地图有单独条款；商用/再分发前查 `carla-simulator/carla` 的 LICENSE 与资产说明。本文只做研究用途记录。
- 许可证以仓库 LICENSE 为准；本表不构成法律意见。

## 14. DI-engine（补充）

- 仓库：https://github.com/opendilab/DI-engine  
- commit：`d0b21d0`（2026-11-25），Apache-2.0，约 307 MB，活跃。
- 覆盖：DQN/PPO/TD3/SAC/IMPALA、MARL、IL、离线 CQL/TD3BC/DT/EDAC、model-based、LLM+RL、MCTS（LightZero）。
- 环境：`dizoo` 多环境（classic control/Atari/MuJoCo/D4RL/SMAC 等）；**核心树中 `carla`/`interfuser` 均 0 命中**，没有 CARLA 原生环境；InterFuser 是独立生态项目。
- 依赖：PyPI 0.5.3 钉 `gym==0.25.1`、`numpy<2`、`torch>=1.1`，与当前 torch 2.8/numpy 2.x 冲突；需单独 venv。
- 结论：算法/环境覆盖广、分布式和中文文档是优势，但对单卡 IVFC 太重；作为离线算法/分布式参考，不作第一起点。详见 `notes/rl_algorithms/di_engine_survey.md`。

## 15. skrl（补充）

- 仓库：https://github.com/Toni-SM/skrl；文档：https://skrl.readthedocs.io；PyPI 2.1.2，MIT，Python>=3.10。
- 定位：轻量模块化 RL 库，模型/内存/agent/trainer 四层；PyTorch/JAX/Warp 后端；Isaac Lab 集成较好。
- 覆盖：A2C/PPO/RPO/SAC/TD3/DDPG/TRPO/DQN/DDQN/SARSA/CEM/Q-learning；多智能体 IPPO/MAPPO；**没有离线 IQL/CQL/TD3+BC**。
- 2.x API：dataclass 配置（`PPO_CFG`），`compute(inputs, role)`；旧 1.x 的 `PPO_DEFAULT_CONFIG` 示例不兼容。
- CPU smoke：`experiments/rl_algorithms/smoke_skrl_ppo_pendulum/`；Pendulum 50k × 3 seeds，skrl PPO -433.9±169.2，SB3 PPO 对照 -358.8±161.7（高方差，仅链路验证）。
- 结论：不作 IVFC 第一起点；SB3 仍首选。skrl 适合 Isaac Lab/JAX/多智能体或需要显式改模型时；r16 离线仍用 d3rlpy。详见 `skrl_survey.md`。

## 16. imitation（补充）

- 仓库：https://github.com/HumanCompatibleAI/imitation；文档：https://imitation.readthedocs.io；PyPI 1.0.1，MIT，Python>=3.8。
- 定位：基于 SB3 + Gymnasium 的模仿学习/逆 RL 库；BC、DAgger、GAIL、AIRL、密度奖励、rollout/serialize 工具。
- 数据：`Trajectory(obs, acts, infos, terminal)` 要求 `len(obs)=len(acts)+1`；也支持扁平 `Transitions`。
- 兼容性：1.0.1 钉 `stable-baselines3~=2.2.1`、`gymnasium~=0.29`；正常安装会降级本机 SB3 2.9.2。本轮用 `--no-deps` 只验证 BC；DAgger/GAIL 未验证。
- CPU smoke：`smoke_imitation_bc_mock/`；专家数据 2 个 seed × 3 BC seeds，BC 93.6/93.1（mean 93.3），高于 Cal-QL 离线 91.8/在线 92.9，接近 PPO 93.6。
- DAgger：`dagger_ppo_mock/` 用手工 DAgger（官方 `imitation.algorithms.dagger` 需 datasets）；3 轮只 +0.2/+0.3，BC 接近专家时收益很小。
- 结论：BC/SFT 是必须报告的强 baseline；residual RL 必须同 seed 对比 BC。imitation 适合 BC/DAgger 参考，不适合作为 IVFC 在线 RL 主框架。详见 `imitation_survey.md`、`interactive_imitation_survey.md`。

## 17. ElegantRL / SBX（补充）

- **ElegantRL**：`AI4Finance-Foundation/ElegantRL`，PyPI 0.3.6，LICENSE 为 Apache-2.0（GitHub API 标 NOASSERTION，使用前核对）；DDPG/TD3/SAC/PPO/REDQ/DQN/MARL；Isaac Gym 并行。适合大规模并行/Isaac Gym，不是单卡 CARLA 第一起点，也没有离线 IQL/CQL。
- **ElegantRL CPU smoke**：独立 `envs/rl_elegant`（elegantrl 0.3.6 `--no-deps` / torch 2.8.0+cpu / gym 0.25.2 / numpy 1.26.4）；`Config(AgentPPO, gym.make, env_args)` + `train_agent`，Pendulum 8192 steps：avgR -849/-1241/-1134/-1145/-1281/-1151/-1490/-963/-1336，2.6 s CPU；8k 远未收敛，仅链路。**坑**：直接装会拉 CUDA torch 2.14.1 + cuda-toolkit（数 GB）；metadata 要 gym 0.26.2 但代码 assert <=0.25.2；gym 0.25.2 需 numpy 1.26.4；旧 Gym API。详见 `smoke_elegantrl_ppo_pendulum/README.md`。
- **SBX**：`araffin/sbx`，PyPI `sbx-rl` 0.28.0，MIT；SB3 的 JAX proof-of-concept，支持 SAC/TQC/DroQ/PPO/DQN/TD3/DDPG/CrossQ/SimBa，API 接近 SB3，RL Zoo 可覆盖 algo mapping。适合 JAX/新算法对照，不替换主栈；无离线 RL。
- **SBX CPU smoke**：plain `pip install sbx` 是无关的 StudyBox；必须用 **`sbx-rl`**。最新 0.28.0 依赖 `tfp-nightly`，普通 PyPI 装不上；实际用 0.24.0。`JAX_PLATFORMS=cpu CUDA_VISIBLE_DEVICES=""` 强制 CPU；PPO Pendulum 5k 2.9 s，eval -1124（未收敛，仅链路）。详见 `sbx_smoke/README.md`。
- 结论：IVFC 仍 SB3 + d3rlpy；ElegantRL 只在 Isaac Gym 需求明确时评估，SBX 只在 JAX/CrossQ/SimBa 对照时用独立 venv。详见 `elegantrl_sbx_survey.md`。

## 18. PufferLib / EnvPool（吞吐补充，Round 103）

- **PufferLib 2.0**：RLJ 2025（https://rlj.org/papers/suarez2025pufferlib），早期 arXiv:2406.12905；MIT；不是算法库，而是环境兼容 + 向量化 + 原生 C 环境（Puffer Ocean）；自带 CleanRL PPO demo。适合复杂观测/多智能体/高吞吐原生环境；对 CARLA 没有直接加速，IVFC mock 也没必要换。
- **EnvPool**：NeurIPS 2022（arXiv:2206.10558）；C++ threadpool + pybind11；同步/异步 send-recv，`batch_size < num_envs` 可减少等待；支持 Gym/Gymnasium/dm_env；与 CleanRL/rl_games/Acme 集成。CARLA 不是原生环境，多 CARLA 时才有参考价值。
- 结论：两者都是“环境执行/向量化”工具，不是新 RL 算法；当前单 CARLA + CPU mock 不换栈。值得借鉴异步采样/多环境池思想，等真实多实例 CARLA 窗口再评估。详见 `throughput_frameworks_survey.md`。
