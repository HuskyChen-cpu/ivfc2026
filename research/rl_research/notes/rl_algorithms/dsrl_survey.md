# DSRL：Steering Your Diffusion Policy with Latent Space Reinforcement Learning（CoRL 2025）

## 1. 元信息

- 论文：**Steering Your Diffusion Policy with Latent Space Reinforcement Learning**（方法名 **DSRL**，Diffusion Steering via Reinforcement Learning），Andrew Wagenmaker, Mitsuhiko Nakamoto, Yunchu Zhang, Seohong Park, Waleed Yagoub, Anusha Nagabandi, Abhishek Gupta, Sergey Levine，**CoRL 2025**。
- arXiv：**2506.15799**（v1 2025-06-18；v2 2025-06-25）。
- 项目页：https://diffusion-steering.github.io/
- 官方代码：https://github.com/ajwagen/dsrl （GitHub API 未检测到 LICENSE 文件；依赖 DPPO fork + Stable-Baselines3 fork；π0 steering 另有 `lasgroup/swissai-dsrl`，同样未检测到 license 文件；本线只读论文/README，**未安装运行**）。
- 定位：**用 RL 微调预训练 diffusion / flow BC policy**；冻结原策略权重，只在**初始噪声空间**做 RL；online、offline（DSRL-NA）、offline-to-online、真机、π0 通用策略都验证；不是 driving，也不是约束/安全 RL。

## 2. 解决什么问题

- BC 学到的 diffusion/flow policy 很强，但部署到新场景可能不够好；继续补人类 demo 昂贵。
- 直接从零 RL 样本效率太低；直接 finetune diffusion policy 权重需要反传穿过整个 denoising chain（不稳定、贵），或做 RL 时受大网络/动作 chunk 维度困扰（如 π0 action chunk 50×32=1600 维）。
- 传统 residual RL 是在动作上后处理（action-level residual），可能破坏 BC 模态；DSRL 提出**在生成噪声空间 steer**：保持 base policy 完全冻结，只学一个小的 latent-noise policy。

## 3. 方法

### 3.1 核心：latent-noise MDP

对 DDIM 采样的 diffusion policy 或 flow-based policy，给定初始噪声 `w ∈ W = R^d`（`d` 为噪声维数）与状态 `s`，去噪/flow 过程是确定性的：

```text
π_dp^W(s, w) -> a ∈ A
```

把 `π_dp^W` 看作把动作空间换成噪声空间的环境变换，定义 **latent-action MDP** `M^W`：

```text
a = π_dp^W(s, w)
P^W(· | s, w) = P(· | s, a)
r^W(s, w) = r(s, a)
```

在这个 MDP 上可以直接套任意 RL 算法学 `π_W(s)`；只要求对 base policy 有 **black-box forward 访问**（给定 s、w 能拿到 a），不需要权重/中间步骤、不需要 BPTT。base 权重始终不变。

### 3.2 两种实现

- **DSRL-SAC**：直接在 `M^W` 上跑 SAC（用环境 wrapper 把动作空间从 A 换成 W：传入 w，内部去噪成 a 执行）。计算高效；需要 online 交互/环境 wrapper。
- **DSRL-NA（noise-aliased，默认更省样本）**：利用噪声 aliasing（不同 w 可能映射到同一个 a）：
  1. **A-critic** `Q_A(s,a)`：在原始动作空间做 TD（可用 offline data `(s,a,r,s')`）；
  2. **W-critic** `Q_W(s,w)`：对随机 `w`，把 `Q_A(s, π_dp^W(s,w))` 作为 target 蒸馏到噪声动作空间；
  3. **latent actor** `π_W(s)`：最大化 `Q_W(s, π_W(s))`；
  4. 若在线：采样 `w ~ π_W(s)`，`a = π_dp^W(s,w)` 执行，把 `(s,a,r,s')` 存入 replay；A-critic 在原始动作上更新。
  - 好处：`Q_A` 能利用已有 offline action 数据（不需要 offline 噪声标签）；`Q_W` 通过 aliasing 把未见过的 w 对应到已有 A-action 的价值，减少噪声空间探索；纯 offline 时若 `π_dp` 是在同一离线数据上训练的，所有输出的 a 都在数据分布内，**不需要显式保守惩罚**就有一定保守性（论文 §4.2）。
  - DSRL-NA 比 DSRL-SAC 在线样本效率约高 2×（Robomimic Square 消融）。

### 3.3 实践要点（README / 论文）

- 支持 diffusion（必须用 DDIM 采样，确定性）和 flow-matching policy。
- 关键超参：`action_magnitude`（噪声动作范围，通常 ~1.5）和 `utd`（update-to-data ratio，通常 ~20）；网络常用 3 层 MLP width ~2048；actor/critic 较大通常更好。
- 探索能力受 base policy 噪声空间可实现的动作分布限制（steerability）；分布非常窄的 BC policy 可能选项不足，且论文没有预先量化 steerability 的方法。

## 4. 论文证据

### 4.1 Online adaptation（仿真）

- **Robomimic 4 任务**（Lift/Can/Square/Transport，5 seeds）+ **OpenAI Gym 3 任务**（Hopper/Walker2D/HalfCheetah）；
- DSRL 达到 near-optimal，样本效率比 DPPO/IDQL/DQL/DIPO/QSM 等至少高 **5–10×**；
- 同时验证 diffusion（DDIM）与 flow policy。

### 4.2 Offline adaptation（OGBench 10 任务，4 seeds）

- 用同一离线数据训练 flow BC 后 freeze，直接跑 **DSRL-NA**（无需修改）：
  - Table 1 节选：scene-play **88±9** vs BC flow 0±0、FQL 76±9；cube-double **53±14** vs BC 0±0、FQL 36±6；humanoidmaze-medium **34±20** vs BC 0±0；puzzle-4x4 **37±13** vs BC 0±0、FQL 11±3；
  - 但并非全面 SOTA：antmaze-large 40±29 vs ReBRAC 91±10 / IQL 48±9；cube-single 93±14 vs FQL 97±2；antmaze-giant 0±0、puzzle-3x3 0±0；
  - 结论：在约一半任务 SOTA，相对 base flow BC 提升大；不同任务上仍可能输给传统 offline RL（ReBRAC/IQL）或 FQL。

### 4.3 Offline-to-online 与真机

- **Offline-to-online**：Robomimic Can/Square，加入 offline 数据约 **2×** 样本效率提升。
- **真机单任务**（Franka，pick-and-place，10 human demos，约 40 episodes/3500 online steps）：π_dp 2/10，RLPD 0/10，RLPD+human interventions 0/10，**DSRL 9/10**（20%→近 100%）。
- **真机多任务**（Bridge V2 WidowX 250，DiT diffusion policy，60k+ trajectories）：Pick-and-Place/Drawer Closing/Block Stacking，100–150 episodes 在线微调显著提升；RLPD 学不动。
- **π0 通用策略**（3.3B 参数，VLM backbone + flow action head，action chunk 50×32=1600 维）：
  - Libero 仿真 ≈20%→≈100%（约 10,000 online samples），AlohaTransferCube 也提升；ResiP/V-GPS 等 residual RL 方法不能显著提升 π0；
  - 真机 toaster 5/20→18/20，spoon 15/20→19/20（约 80/65 episodes，~10–11k steps）；论文称首个真机 RL 微调 π0 的成功演示。

### 4.4 消融与限制

- DSRL-NA ~2× 样本效率优于 DSRL-SAC（Square）；base policy 更大（width 1024）更好；数据质量差（Worse split）初始差但可恢复；base 训练 epoch 3000/6000/9000 对 DSRL 影响小（过拟合也能 steer）。
- **限制**（论文）：探索受 base diffusion policy 限制；不保证所有 diffusion policy 可 steer；窄分布 policy 可能没有足够选项；不能预先量化 steerability；仍需 reward、online rollouts（online 版）和 resets；没有安全/约束保证。

## 5. 对 IVFC 的适用性

**潜在优势**

1. **与 AutoMoT + 冻结 BC 的架构天然契合**：IVFC 已冻结 AutoMoT 轨迹生成器 + 基础控制器，只学 residual；DSRL 提出另一条更“模型无关”的路线——**完全不改 base diffusion/flow 权重**，只学一个小的噪声空间 RL policy。如果 AutoMoT/flow 策略暴露初始噪声或 flow 起点（且采样确定性），可以尝试把它当 `π_dp^W`，用 DSRL 在噪声空间微调，避免 BPTT 和大网络 finetune。
2. **支持大动作块/高维输出**：π0 的 50×32 action chunk 也能通过噪声空间 steering；对 IVFC 的轨迹动作块（chunk）或 AutoMoT 输出的高维轨迹有潜在意义。
3. **DSRL-NA 可吃 offline 数据**：若以后 r16 有可靠 reward/transitions，可在离线数据上训 Q_A 再蒸馏到噪声空间；offline-to-online 可先离线再少量在线。
4. **和 residual RL 的对比价值**：IVFC 当前最强基线是 residual PPO（strong α=.15 92.28±1.04）/SAC（weak 85.83）；DSRL 提供“latent steering vs additive residual”的对照，可能更好保留 BC 多峰行为/避免 residual 饱和。
5. **π0 级大模型结果 + 黑盒 forward**：不需要 AutoMoT 权重梯度，工程接入可能比 finetune 更容易（但仍需噪声接口）。

**阻塞 / 风险**

1. **r16 无 reward/cost/transitions**：DSRL online 需 reward+rollout+reset；offline DSRL-NA 仍需 reward 和 `(s,a,r,s')`；当前只有专家轨迹/特征，不能直接训练。
2. **AutoMoT 接口未知**：需要确认 AutoMoT 是否有随机噪声输入、是否支持确定性 DDIM/flow Euler 采样、噪声维数、action chunk 接口；若只能输出最终轨迹/无噪声访问，则不能直接用 DSRL（只能考虑动作 residual 或黑盒后处理）。
3. **探索受 base policy 限制**：若 BC/AutoMoT 学到的动作分布很窄（例如专家数据覆盖不足、总是偏保守/单一速度），噪声空间可能没有足够可 steer 的行为，DSRL 无法凭空产生新技能；论文明确承认此限制且无法预测量。
4. **无 cost/安全约束**：DSRL 只最大化标量 reward；没有 cost critic/Lagrangian/shield；安全仍靠外层。IVFC 必须保留 per-step shield 和 cost/失败数据审计。
5. **实时性**：每个控制步都要跑完整 diffusion/flow 去噪 + latent policy；10Hz 闭环要测延迟/吞吐（AutoMoT 推理本来可能是瓶颈；需要 GPU/优化，当前不占 GPU）。
6. **benchmark 不对口**：论文是操作/人形 locomotion/OGBench，没有驾驶、没有 CARLA、没有舒适性/延迟约束；真机结果强但不能直接推到 IVFC。
7. **官方代码许可不明**：`ajwagen/dsrl` 与 `swissai-dsrl` 均未检测到 LICENSE 文件；且依赖 DPPO/SB3 forks、diffusion checkpoints，接入前需确认许可/依赖。
8. **与 residual RL 关系**：DSRL 在 π0 上超过 ResiP/V-GPS，但那是因为 π0 动作空间 1600 维/预训练极强；IVFC 的 3 维 residual PPO/SAC 本身已很强，DSRL 是否更好需要同预算同数据对照，不能假定。

**结论（P2/P3 研究候选）**：DSRL 是“**冻结 AutoMoT/flow BC + 学小噪声空间 RL policy**”的高相关路线，尤其适合 offline-to-online 和动作块输出场景；但当前受 r16 reward/transitions 缺失、AutoMoT 噪声接口/延迟未知、无 cost/shield、许可不明阻塞。第一版默认仍是 residual PPO/SAC + cost critic + shield；等有可用的 flow 接口和 mock 闭环后再做同预算对照（residual vs DSRL-NA/SAC）。

## 6. 本地 CPU smoke

`experiments/rl_algorithms/dsrl_noise_steer_smoke/`：复用多峰 contextual bandit（10 维状态、3 维动作，50% good/50% bad，reward 只奖励靠近 good），训练并冻结 flow BC 策略；然后按 DSRL-NA 简化流程训练 `Q_A(s,a)`、蒸馏 `Q_W(s,w)`、latent actor `π_W(s)`（3 seeds，batch 256，flow 1000 步，Q_A 1000 步，DSRL 1000 步）。**不是官方实现，不是 r16/CARLA，不是 benchmark。**

3 seeds mean：

| 指标 | base flow（w~N(0,I)） | DSRL steered（w=π_W(s)） |
|---|---:|---:|
| good-mode success | 0.490 | **1.000** |
| MSE to good action | 0.9803 | **0.0260** |
| Q_A(s, action) mean | -0.048 | **0.999** |
| Q_A Spearman vs true reward | — | 0.981 |
| actor \|w\| mean | — | 0.882 |

- 3 seeds base success 0.503/0.476/0.491 → steer 1.000/1.000/1.000；Q_A Spearman 0.982/0.981/0.981；总计 **14.15 s** CPU。
- 说明 DSRL-NA“只在噪声空间 steer、不改 flow 权重”的链路在 toy 多峰 bandit 上有效；但 toy 无 dynamics、噪声维数=动作维数、无 OOD/steerability 约束，1.000 不能外推真实闭环。详见 `dsrl_noise_steer_smoke/README.md`。

## 7. 参考

- 论文：https://arxiv.org/abs/2506.15799
- 项目页：https://diffusion-steering.github.io/
- 代码：https://github.com/ajwagen/dsrl ；π0 steering：https://github.com/lasgroup/swissai-dsrl （均未检测到 LICENSE）
- 对比路线 **DPPO**（Ren et al., arXiv:2409.00588v3，MIT `irom-princeton/dppo`）：用 PPO 微调 diffusion policy 权重（两层 Diffusion Policy MDP + denoising discount + last-K' steps/DDIM/state-only value），vs DSRL 冻结权重只学噪声；详见 `dppo_survey.md`
- 相关：Diffusion Policy（arXiv:2303.04137）、DPPO（Ren et al. 2024）、IDQL（Hansen-Estruch et al. 2023）、FQL（arXiv:2502.02538，Park et al. 2025）、π0（arXiv:2410.24164）、ResiP（Ankile et al. 2024，arXiv:2407.16677）、V-GPS（Nakamoto et al. 2024，arXiv:2410.13816）
