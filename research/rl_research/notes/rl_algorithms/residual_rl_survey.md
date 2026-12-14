# Residual RL survey：从 RPL 到 IVFC 的 base + residual 设计

更新：2026-12-11  
用途：给“冻结 AutoMoT/控制器 + 3 维 residual RL”找文献依据和工程约束。  
范围：只读论文/代码 + 本地 mock smoke；没有 CARLA 闭环证据。

## 1. 为什么是 residual，而不是从零端到端

IVFC 已有可用的 AutoMoT/控制器，但从零 RL 需要大量 CARLA rollout、奖励工程和 GPU；residual RL 把问题拆成：

```text
a_t = a_base(s_t) + α * a_res(s_t),   a_res ∈ [-1, 1]^3, α 小
```

- base 负责“把车开到大致正确的位置”；
- residual 只学 base 的模型误差/局部修正（steering bias、速度跟踪、避让）；
- 动作空间更小、探索更安全、样本效率更高；
- base 可保持冻结，工程上可回滚（α=0 即 base）。

这和 IVFC 的“保留 AutoMoT + SafetyMonitor，只加小修正”路线一致。

## 2. 两篇基础论文

### 2.1 Residual Policy Learning（RPL）

- 论文：Tom Silver, Kelsey Allen, Josh Tenenbaum, Leslie Kaelbling. *Residual Policy Learning*. arXiv:1812.06298 (2018/2019)。
- 链接：https://arxiv.org/abs/1812.06298
- 问题：已有“好但不完美”的控制器（hand-designed 或 MPC），但从零 model-free RL 数据效率低/不可行。
- 方法：在初始控制器输出上加一个 residual policy，用 model-free deep RL 训练 residual；base 可以不可导。
- 实验：6 个 MuJoCo 任务，含部分可观测、传感器噪声、模型错误、控制器标定误差；RPL 一致且显著优于初始控制器，并能做长 horizon 稀疏奖励任务。
- 对 IVFC 的启示：
  1. base 不要求可导，AutoMoT 推理可以直接冻结；
  2. residual 的输入是状态，不需要把 base 动作显式喂给 residual（也可加，作为特征）；
  3. 关键是 base 要“大致正确”，residual 负责补偿系统性误差；
  4. 论文的 base 是 hand-designed/MPC，不是 SFT 大模型；SFT base 的脆弱性需要额外约束（见 §4）。

### 2.2 Residual Reinforcement Learning for Robot Control

- 论文：Tobias Johannink, Shikhar Bahl, Ashvin Nair, et al. *Residual Reinforcement Learning for Robot Control*. arXiv:1812.03201 (2018)。
- 链接：https://arxiv.org/abs/1812.03201
- 问题：传统反馈控制能处理刚体动力学，但接触/摩擦难建模；纯 RL 在真实世界 sample 成本高。
- 方法：最终控制 = 传统反馈控制器 + RL residual 的叠加；RL 只学控制器无法建模的部分。
- 实验：真实世界 block assembly（接触、不稳定物体），residual 在 conventional feedback control 之上学习。
- 对 IVFC 的启示：
  1. “控制器 + residual”在真实机器人上可行，不只是仿真玩具；
  2. residual 主要补偿接触/摩擦/未建模 dynamics，和驾驶中的轮胎/执行器延迟/坡度类似；
  3. 真实世界训练需要安全层/限幅，不能让学生输出无限制动作；
  4. base 和 residual 的叠加方式、动作限幅、控制频率必须固定，否则 residual 学到的是接口差异。

## 3. 和我们 mock 结果的关系

本地 mock（`experiments/rl_algorithms/`）的结论：

| base | base eval | residual | 结果 |
|---|---:|---|---|
| rule strong | 80.3 | SAC α=.25（50k/20ep） | **90.38±1.23（5 seeds；旧 20k 77.3±7.9 是低估）** |
| rule strong | 80.3 | PPO α=.15（50k/20ep） | **92.28±1.04（5 seeds；同 best-of-5 92.46±0.71；旧 10ep 92.1±1.1）** |
| rule strong | 80.3 | PPO α=.1/.125/.15/.175/.2/.25（10ep 旧扫） | 88.0±0.5 / 90.2±0.7 / **92.1±1.1（5 seeds）** / 89.7±0.3 / 87.8±0.9 / 88.2±1.8 |
| rule strong | 80.3 | PPO α=.15 + L2 β | β=.01 92.3±0.5（中性）/ .05 90.8±2.1 / .10 83.6±1.2 |
| rule strong | 80.3 | PPO α=.15 + executed jerk γ | γ=.01/.05/.10 91.9/92.3/92.4（act_diff 仍 .011） |
| rule strong | 80.3 | PPO α=.15 + tighter rate limits | 0.1/0.15 90.9±1.6；0.05/0.1 88.8±1.1；act_diff 仍 .011 |
| rule strong | 80.3 | RecurrentPPO α=.1/.15/.25 | 84.7±3.6 / 80.7±1.8 / 85.7±5.1（各 3 seeds；无稳定 alpha） |
| rule weak | 28.0 | SAC α=.25（50k/20ep） | **85.83±0.92（5 seeds；85.23/86.54/86.70/84.31/86.37，5/5 best 在 50k；旧 20k 75.5±3.6 是低估）** |
| rule weak | 28.0 | PPO α=.25（50k/20ep） | 单次 **58.42±10.75**（5 seeds；72.3/43.4/49.2/60.4/66.8）；best-of-5 **59.12±9.31**；旧 20k 54.8±15.2 |
| rule weak | 28.0 | RecurrentPPO α=.25 | 5.2（崩溃） |
| BC | 74.1 | SAC α=.25 | 71.8（退化） |
| BC | 74.1 | PPO α=.25/.5 | 65.3/59.1（退化） |
| BC | 74.1 | zero-init SAC α=.25 | 21.3（崩溃） |
| BC | 74.1 | penalty SAC α=.1, L2=.05 | **80.4–83.4（3 seeds，mean 81.7±1.6，raw eval）** |
| BC | 74.1 | smooth SAC α=.1, L2=.05, γ=.1 | 71.1–77.1（3 seeds，mean 74.7±3.2，**负结果**） |
| BC | 74.1 | L2 SAC + inference EMA κ=.3 | 78.3–82.0（3 seeds，mean 79.8±2.0，**负结果**） |
| BC | 74.1 | filter-aware SAC κ=.5 | 75.7–82.6（3 seeds，mean 78.4±3.7，**负结果**） |
| BC | 74.1 | L2 SAC + physical jerk γ=.05 | 79.3–83.1（3 seeds，mean 81.0±1.9，**不稳健**） |

解释：
- **rule base 的收益取决于 base 强度**：strong base 小修正 PPO α=.15 50k/20ep 5 seeds **92.28±1.04**（同 best-of-5 **92.46±0.71**；旧 10ep 92.1±1.1；.125/.175 为 90.2/89.7，.1/.2/.25 约 88），加 L2 residual penalty β=.01 中性、β≥.05 伤 reward，加 executed jerk γ=.01–.1 也无 comfort 收益，收紧硬速率限制也略降 reward；SAC 50k/20ep 5 seeds **90.38±1.23**（旧 20k 77.3±7.9 是低估）；weak base SAC 50k/20ep **85.83±0.92**（5 seeds，5/5 best 在 50k；旧 20k 75.5±3.6 是低估），PPO 50k/20ep 单次 **58.42±10.75**（best-of-5 **59.12±9.31**；旧 20k 54.8±15.2）；RecurrentPPO strong α=.1/.15/.25 各 3 seeds mean 84.7±3.6 / 80.7±1.8 / 85.7±5.1，无稳定 alpha；α=.15 基本等于 base；
- **BC base 更脆**：动作窄/饱和，residual 随机初始化或均值漂移会迅速把闭环推离专家分布；
- **小 α + L2 residual 惩罚**是目前唯一在 BC base 上明确提升的设置，3 seeds 已复现（mean 81.7±1.6）；但 α/penalty 窗口窄，其余配置仍只跑了 seed 0；
- **residual 平滑惩罚是负结果**：γ=.02/.05/.10（seed 0）均低于 L2-only，γ=.1 的 3 seeds 只有 74.7±3.2；平滑配置内部它降低了 `mean |r|`/`mean |Δr|`，但闭环 reward 损失更大。env 已有动作速率惩罚，双重约束可能过强；
- **推理端 EMA 也是负结果**：κ=1.0/0.7/0.5/0.3 的 3-seed reward mean 为 81.67/81.50/81.17/79.77；κ 降低时 `mean |r|`、`mean |Δr|`、`mean |Δa|` 反而升高。训练/推理不一致 + 反馈滞后，滤波后状态被带偏；不要训练后直接套 EMA；
- **filter-aware 训练仍负结果**：把 `f_{t-1}` 拼进观测、训练时就用同一 EMA，κ=.5/.7 的 3-seed mean 只有 78.4±3.7 / 79.9±1.4，低于 L2-only 81.7；20k 步不足以学会补偿滤波滞后，κ=.5 seed 方差很大；
- **物理 jerk 惩罚不稳健**：γ=.05 的 seed 0 是 83.1、res_diff .048，但 seed 1/2 只有 79.3/80.7，3-seed mean 81.0±1.9，低于 81.7；`act_diff` 反而 .012 vs .010。env 已有动作速率惩罚，外部 jerk 可能是双重约束；不能只看 seed 0；
- 这些是玩具环境结果，不能外推 CARLA；CARLA 下 base 推理延迟、动作频率、SafetyMonitor 介入都会改变 residual 的最优幅度。

## 4. 工程约束（比算法选择更重要）

### 4.1 base 侧

1. **冻结 base**：第一版不 fine-tune AutoMoT，避免“residual + base 同时变”导致无法归因。
2. **固定推理频率/延迟**：residual 训练和部署必须用同一控制周期；否则 residual 学到的是时序错位。
3. **固定动作语义**：throttle/brake/steer 的归一化、互斥、速率限制在 base 和 residual 两侧一致。
4. **记录 base-only 基线**：每个评估点都同时跑 α=0，否则无法判断 residual 是否真的有用。

### 4.2 residual 侧

1. **零初始化最后一层**：初始 residual=0，step 0 等价 base；但只零初始化不够（mock 21.3），还要限制后续漂移。
2. **小 α（0.05–0.1）**：α=.25 在 BC base 上已退化；CARLA 下更保守。
3. **输出限幅**：`tanh` 或 clip 到 [-1,1]，再乘 α；不要直接输出物理量。
4. **L2/幅度惩罚**：`r' = r - β||a_res||²`；mock 上 β=.05 有效，但会改变训练奖励，评估必须用 raw env。
5. **平滑惩罚**：`r_train = r_env - β||a_res||² - γ||a_res,t - a_res,t-1||²`；第一帧不罚差分（`prev=None`），减少抖动；CARLA 下对 comfort 很重要。评估仍用 raw env，并记录 `mean |a_res|`、`mean |Δa_res|` 作为舒适度代理。**但本地 mock 上 γ=.02–.1 都是负结果（reward 低于 L2-only）；默认关闭，除非 comfort 是硬约束，并优先试更小 γ（而非推理端 EMA，后者也已测负）。**
6. **KL/行为正则**：更严格地把 residual 拉向 0 或 base 动作分布；SB3 原生不直接支持，可在 wrapper 里加惩罚或用自定义 loss。
7. **α warmup**：0→目标 α，先让 critic 在 base 附近稳定，再放开 residual。
8. **早停/回滚**：按 base-only 评估和 safety cost 监控，退化就回滚到 α=0。
9. **推理端低通（post-hoc）**：`f_t = (1-κ)f_{t-1} + κ r_t`，`κ∈[0.3,1]`；`κ=1` 即原始策略。不重训、易回滚，但会引入 lag；必须在 raw env 同时看 reward 和物理动作 `mean |Δa|`，不能只看 residual 是否平滑。**本地 mock 上 κ=.7/.5/.3 的 3-seed reward 为 81.5/81.2/79.8，且 comfort 指标反而变差；默认不要训练后直接套 EMA。**
10. **filter-aware training**：训练时就用同一个 EMA `f_t=(1-κ)f_{t-1}+κr_t`，并把 `f_{t-1}` 拼进观测，让策略学习滤波滞后；评估必须用同一滤波。代价是 obs 维度 +3、训练/评估必须共享滤波状态；设计上比 post-hoc EMA 更合理，但**本地 mock 上仍为负结果：κ=.5/.7 的 3-seed mean 78.4/79.9，低于 L2-only 81.7；20k 步不足，κ=.5 seed 方差大。**
11. **物理动作 jerk 惩罚**：`r' = r_env - β||r||² - γ||a_exec,t - a_exec,t-1||_1`；`a_exec` 用 env 后处理后的 throttle/brake/steer，第一帧不罚差分。它比 residual diff 更贴近 comfort，但 env 可能已有动作速率惩罚，注意双重约束。**本地 mock 上 γ=.05 的 seed0 83.1 看起来有希望，但 3-seed mean 只有 81.0±1.9，低于 L2-only 81.7；不能只看 seed0。**

### 4.3 安全侧

1. SafetyMonitor/shield 不能替代训练时的 cost；它只是最后一道闸。
2. 评估必须报告 shield on/off、collision、off-road、红灯、jerk、route completion。
3. 训练 reward 里加 residual 惩罚后，不能把惩罚分当成环境 reward 与 base 比较。
4. 碰撞/出界用稀疏 cost，不要用大负 reward 掩盖。

## 5. IVFC 最小实验矩阵（建议）

| 阶段 | base | residual | 数据 | 目的 |
|---|---|---|---|---|
| M0（已完成） | rule strong/weak | SAC/PPO/RecurrentPPO | mock | 接口/幅度/稳定性 |
| M1（已完成） | BC | SAC + L2 penalty | mock | 3 seeds/参数敏感性 |
| M2 | AutoMoT（冻结） | SAC + zero-init + penalty | CARLA S1/S7 短 rollout | 真实闭环可行性 |
| M3 | AutoMoT（冻结） | SAC + L2/KL + shield（平滑默认关闭） | CARLA 多 case | 安全/舒适/泛化 |

M2 的前置条件：CARLA+AutoMoT 闭环 adapter、GPU 串行窗口、reward/cost 管线、SafetyMonitor 只读接入。当前不启动。

## 6. 风险与开放问题

1. **base 质量决定上限**：base 太差（weak 28.0）时 SAC 能补救，PPO/RNN 不一定；AutoMoT 的失败模式需要先统计。
2. **residual 分布外**：CARLA 的天气/交通/传感器噪声与训练不同，residual 可能输出训练时没见过的修正。
3. **奖励黑客**：residual 可能学会“骗过 reward”而不是真的更安全；需要 DS/SR 外部评测。
4. **推理成本**：base（AutoMoT）+ residual 每步两次前向；CARLA 20Hz 下要测延迟。
5. **动作耦合**：throttle/brake 互斥、steer 速率限制；residual 三项独立输出可能产生无效组合，需要后处理。
6. **评估噪声**：mock 81.7 是 3 seeds × 10 episodes；仍需 20–30 episodes 并补其他配置 seed；CARLA 更要多种子/多 case。

## 7. 结论

- residual RL 的文献基础成立：RPL 和 Johannink 都证明“好 base + 小 residual”比从零 RL 更 sample-efficient、更安全。
- 但“SFT/BC base + residual”不是自动成立：本地 mock 上无惩罚/零初始化/PPO 都退化；小 α + L2 惩罚是当前唯一正结果（3 seeds，mean 81.7±1.6），平滑惩罚（74.7±3.2）、推理端 EMA（κ=.3 79.8）、filter-aware（κ=.5 78.4）和物理 jerk（γ=.05 81.0）都没有稳定收益。
- IVFC 第一版应坚持：**冻结 base、零初始化、小 α、L2 幅度惩罚（平滑/EMA/filter-aware/jerk 默认关闭）、raw env 评估、base-only 对照、SafetyMonitor**；先在 mock 扩到 5 seeds/更多评估 episode，再考虑 CARLA 短闭环。
- 不把 mock 数值外推 CARLA；不占 GPU、不接官方环境。


## 8. 相关替代：DSRL（latent-noise steering，2025）

- **DSRL**（Wagenmaker et al., CoRL 2025, arXiv:2506.15799）是 residual RL 的另一种“冻结 base + 小 RL 策略”思路：不改 diffusion/flow base 的权重，也不在动作空间加 residual，而是在 base 的**初始噪声空间 w** 上学 RL policy `π_W(s)`，通过确定性 DDIM/flow 采样 `a=π_dp^W(s,w)` 执行。
- DSRL-NA 用 A-critic `Q_A(s,a)` + 蒸馏 W-critic `Q_W(s,w)` + latent actor，可吃 offline `(s,a,r,s')` 数据；Robomimic/Gym 5–10× 样本效率、OGBench 10 任务约半数 SOTA、真机 20%→90%、π0 3.3B 参数微调（50×32 action chunk）都验证；local multi-mode bandit smoke 把冻结 flow 的 good-mode success 从 .49 提到 1.00（见 `dsrl_survey.md`、`dsrl_noise_steer_smoke/`）。
- 与 IVFC 关系：如果 AutoMoT/flow policy 暴露噪声接口且能确定性采样，DSRL 是“冻结 AutoMoT + 噪声空间 RL”的候选，比 additive residual 更保 BC 多峰；但同样缺 r16 reward、无 cost/shield、需要每步完整去噪推理、base 可能不可 steer、官方 repo 未检测到 license。仍排 P2/P3，第一版仍 residual PPO/SAC + 冻结 base + L2 penalty + shield。
- 对比 **DPPO**（Ren et al., arXiv:2409.00588v3，MIT `irom-princeton/dppo`）：PPO 微调 diffusion policy 最后 K' 去噪步（两层 MDP、γ_denoise^k、DDIM、state-only value）；Robomimic/Furniture/真机 80% vs Gaussian 0%；需要可微去噪+GPU，和 DSRL 互为“改权重 vs 冻结噪声 steering”两条路线，详见 `dppo_survey.md`、`dppo_loss_smoke/`。
