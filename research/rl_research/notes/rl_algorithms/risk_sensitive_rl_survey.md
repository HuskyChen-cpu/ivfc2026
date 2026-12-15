# 风险敏感 RL / CVaR / 分布 critic survey（2026-12-15 补充）

## 1. 为什么看这个

IVFC 的 brake/comfort 线已经得到两个硬结论：

1. **naive scalar decel penalty 无效**：PPO 8 m/s cap .75/early9 加 `reward -= λ·max(0,decel-3)²`（λ=0.5/2.0）后，success/stop/max decel/mean |Δbrake|/g_hat 与 λ=0 **逐位相同**，只是 eval reward 变低；
2. **评估不能只看 mean/success**：max decel、p95、jerk、stop-window 等**尾部/极值指标**才是舒适性/风险关键；硬参数（cap .40/.60、early12/18）有效，但不是概率风险控制。

风险敏感 RL 试图直接优化收益/成本的**分布或尾部**（CVaR、分位数、风险约束、分布 critic），可能比“给 mean reward 加 scalar penalty”更对症。本 survey 梳理主流方法、理论坑与 IVFC 可用边界。

## 2. 风险度量定义（先统一符号）

设 Z 为回报 R 或成本 C（episode/step 随机变量）：

- **Expected value**（risk-neutral）：`E[Z]`。
- **VaR_α**（Value at Risk）：α 分位数；对收益 `VaR_α(R)` 是下 α 分位，对成本 `VaR_α(C)` 是上 (1-α) 分位。
- **CVaR_α**（Conditional VaR / Expected Shortfall）：
  - 对收益，定义为最差 (1-α) 尾部的均值：`CVaR_α(R) = E[R | R ≤ VaR_α(R)]`；
  - 对成本，定义为最差 (1-α) 尾部的均值：`CVaR_α(C) = E[C | C ≥ VaR_α(C)]`；
  - 也有 Rockafellar–Uryasev 优化形式 `min_s s + 1/(1-α) E[(Z-s)_+]`（loss 视角）。
  - **注意本 survey / 本地 smoke 使用“收益下尾 / 成本上尾”的约定；读论文时务必先看 α 是置信度还是尾部比例、是 loss 还是 return。**
- **Mean-variance / variance penalty**：`E[Z] - λ·Var[Z]`；对尾部不敏感，且非动态一致。
- **Chance constraint**：`P(C > d) ≤ δ`。
- **风险敏感指数（exponential utility）**：最大化 `-(1/β) log E[exp(-β Z)]`（β>0 越大越保守）；会惩罚所有波动，不只是尾部。

## 3. 主要方法线

### 3.1 CVaR 策略优化 / 风险约束 MDP

| 方法 | 论文 | 核心/要点 |
|---|---|---|
| **CVaR via Sampling** | Tamar, Glassner, Mannor, **AAAI 2015**，arXiv:1404.3862 | 推导 CVaR 的 conditional expectation 梯度，用采样估计（likelihood-ratio 风格）做 SGD；高方差；适用于 episodic/可采样场景 |
| **Risk-Sensitive & Robust Decision-Making: CVaR** | Chow, Tamar, Mannor, Pavone, **NeurIPS 2015**，arXiv:1506.02188 | 在 MDP 中优化累积成本的 CVaR 目标，连接风险敏感/鲁棒 MDP；一般需要 CVaR Bellman/增广状态或优化技巧；不是简单把 step reward 换掉 |
| **Risk-Constrained RL with Percentile Risk Criteria** | Chow et al., JMLR 2017（arXiv:1512.01629） | 百分位/CVaR 约束下的策略优化；chance constraint / CVaR constraint；通常用 primal-dual 或增广; 理论完整但实现复杂 |
| **Efficient Risk-Averse RL** | Greenberg et al., 2022，arXiv:2205.05138 | 风险厌恶 RL 的实用方法/理论（CVaR 等）；(本线只读元信息，未深入公式) |
| **Optimistic CVaR** | Keramati et al., AAAI 2020，arXiv:1911.01546 | “乐观地保守”：快速学习 CVaR 策略的探索/风险估计方法 |

**关键理论坑**：

- CVaR 是**静态随机变量的 coherent risk measure**（单调、次可加、平移不变、正齐次），但对**序贯决策不一定时间一致（time-consistent）**。简单在每个 step 对 `Q(s,a)` 做 CVaR backup（如 `Q_CVaR(s,a)=CVaR_α[r+γQ(s',a')]`）**一般不对应全局 CVaR 目标**，除非增广状态/风险预算或使用特定分布假设。
- 因此 episodic CVaR 策略梯度（Tamar 2015）/ 增广 MDP / 约束优化往往不是“换个 loss 就行”；工程上常见近似是**分布 critic + 尾部动作选择/CVaR 评估**或 **CVaR constraint + Lagrangian**，但理论和实现要分开看。
- 尾部事件样本少、方差大：低概率高损失时 CVaR 估计需要很多样本/重要性采样/乐观探索；α 越极端越难。

### 3.2 分布 RL（distributional critic）

| 方法 | 论文 | 核心 |
|---|---|---|
| **C51** | Bellemare et al., ICML 2017，arXiv:1707.06887 | categorical 分布表示回报分布（固定 support bins + projection Bellman） |
| **QR-DQN** | Dabney et al., AAAI 2018，arXiv:1710.10044 | K 个可学习 quantile + pinball/quantile Huber loss；直接从分位输出算 mean/CVaR |
| **IQN** | Dabney et al., ICML 2018，arXiv:1806.06923 | implicit quantile network，连续 τ 采样；可表示任意风险偏好（CVaR 等） |
| **DSAC** | Ma et al., 2020，arXiv:2004.14547（risk-sensitive 版本；另 arXiv:2001.02811） | Distributional Soft Actor-Critic：SAC + 分布 critic；用于风险敏感连续控制（distributional value distribution + risk measure/utility） |
| **TQC** | Kuznetsov et al., 2020，arXiv:2005.04269 | truncated quantile critics：多分布 critic + 截断 top quantiles 抑制过估计；主要用于 SAC 性能，不是严格 CVaR 策略优化 |

**优点**：critic 学回报/成本分布后，0 额外 RL 训练即可评估 mean、方差、VaR、CVaR、分位；适合 IVFC 这种需要同时看 success/comfort tail 的评估。
**限制**：分布 critic 容量/采样要求高；quantile crossing/网格误差；高维连续控制里分布 Bellman backup 可能不稳；分布 critic 本身不等于风险厌恶策略（需动作选择/策略更新用风险度量）；尾部精度依赖 K 与数据量。

### 3.3 与约束/安全 RL 的关系

- **风险约束（CVaR 约束）**通常和 Lagrangian/primal-dual 结合：`max E[R] s.t. CVaR_α(C) ≤ d`；比单纯 `E[C] ≤ d` 更保守但更难估/调。
- 与 `offline_safe_rl_survey.md` 相接：COptiDICE/PDCA/Semi-gradient DICE 都是期望 cost 约束；若需要尾部风险，可把 cost critic 换成分位数/CVaR 估计（但需要可靠 cost 标签与覆盖；r16 目前没有）。
- 与 shield/CBF 的关系：风险敏感训练是**软偏好/概率约束**；shield/CBF 是部署期硬约束，不能互相替代。
- 与 IVFC 的 **scalar penalty 负结果**：scalar penalty 仍只改 mean reward；如果 penalty 没被策略利用（如上轮观测），换 CVaR constraint/分布 critic 也不自动保证有效——需要看信号、优化器、信用分配和硬约束。

## 4. 对 IVFC 的适用性

**潜在用途**

1. **舒适性/尾部评估**：即使不用风险敏感训练，分布 critic 也可以输出 max decel/jerk/cost 的分位数/CVaR，评估“平均很好但 5% 很差”的策略；比只看 mean reward/success 更合理。
2. **CVaR 约束/成本 critic 的替代**：当前在线安全线是 cost critic + Lagrangian + shield；若 cost 分布长尾（碰撞/急刹），CVaR 约束可能比期望 cost 更贴近安全目标；可作为 P2/P3 实验。
3. **与 brake 任务结合**：已有 hard cap/early trigger 等硬参数手段解决峰值；风险敏感线更适合后续“多目标 tail comfort”或“stop-window/jerk 尾部”约束，而不是替代硬参数。

**阻塞 / 风险**

1. **r16 缺可靠 cost/reward 标签**：CVaR/cost critic 需要逐 step 的 decel/jerk/collision/off-road 标签；r16 无碰撞/off-road 标签，甚至 reward 需代理；没有 cost 标签就无法训练风险敏感 critic。
2. **指标定义**：峰值减速度/jerk 是**轨迹极值**，不是可加累计 return；CVaR of cumulative return ≠ max decel 的 CVaR；要直接建模 `max_t decel_t` 或定义 per-episode cost（如 `C=Σ max(0,decel-3)^2`）并对其做 CVaR，需谨慎对齐论文的 cumulative-cost MDP。
3. **时间一致性/算法复杂**：CVaR 序贯优化常需增广状态、采样/dual；比 PPO/SAC + hard cap 复杂且方差大；先做小规模 mock 探针，别直接上 CARLA。
4. **与既有硬参数冲突/叠加**：cap/early/shield 已把峰值压下（cap .40/.60 规则/PPO 100% 且 max decel 降低）；风险敏感训练可能牺牲 mean reward/success，需做 Pareto 曲线（success、arrival、max decel/p95、jerk、reward），不能只报 CVaR 改善。
5. **本地/官方实现**：QR-DQN/IQN/TQC 主要在离散/连续 distributional RL；CVaR-PPO/DSAC 没有统一稳定实现；本线只有 toy critic smoke，无第四方验证。

**结论（P2/P3）**：风险敏感 RL / 分布 critic 是 IVFC **评估与安全/舒适尾部**的有价值补充（尤其 CVaR cost 约束/分布 critic 评估 p95/max decel），但不是第一版训练方法。第一版仍是 residual PPO/SAC + 硬参数 cap/early + cost critic + shield + 报告 success/arrival/max decel/p95/jerk；等有可靠 cost 标签（r16 或 mock 上）再试 CVaR cost critic / DSAC-style 分布 critic 小规模对照。

## 5. 本地 CPU smoke

`experiments/rl_algorithms/risk_cvar_bandit_smoke/`：两臂 contextual bandit（10D 状态、2 动作；safe `r~N(0.45, .05²)`；risky 92% +1 / 8% -4；真实 mean safe .45 < risky .60，但 `CVaR_0.8` safe .38 vs risky -1.00）。离线 20k、K=51 quantiles、quantile Huber loss（QR-DQN 风格）、mean critic MSE；3 seeds；**不是官方 QR-DQN/CVaR 代码，不是 IVFC/CARLA**。

3 seeds 结果：

| seed | mean Q safe/risky | mean 选择 | pred CVaR_0.8 safe/risky | CVaR 选择 | 经验 CVaR_0.8 safe/risky |
|---:|---|---|---|---|---|
| 0 | .457 / .587 | risky | .400 / -1.225 | **safe** | .380 / -.999 |
| 1 | .503 / .626 | risky | .396 / -1.142 | **safe** | .380 / -.999 |
| 2 | .452 / .633 | risky | .401 / -1.128 | **safe** | .380 / -.999 |

- mean critic 3/3 选 risky；quantile critic 3/3 选 safe；总耗时 4.34 s CPU；全部 finite。
- quantile critic 尾部估计有偏（pred risky -1.13~-1.23 vs 真值 -1.0，safe .40 vs .38），但排名翻转正确；toy 只有 critic 估计 + greedy 动作选择，没有 policy optimization/环境/dynamics。
- 详见 `experiments/rl_algorithms/risk_cvar_bandit_smoke/README.md`。

## 6. 参考

- Tamar, Glassner, Mannor, *Optimizing the CVaR via Sampling*, AAAI 2015, https://arxiv.org/abs/1404.3862
- Chow, Tamar, Mannor, Pavone, *Risk-Sensitive and Robust Decision-Making: a CVaR Optimization Approach*, NeurIPS 2015, https://arxiv.org/abs/1506.02188
- Chow et al., *Risk-Constrained Reinforcement Learning with Percentile Risk Criteria*, JMLR 2017, https://arxiv.org/abs/1512.01629
- Greenberg et al., *Efficient Risk-Averse Reinforcement Learning*, 2022, https://arxiv.org/abs/2205.05138
- Keramati et al., *Being Optimistic to Be Conservative: Quickly Learning a CVaR Policy*, AAAI 2020, https://arxiv.org/abs/1911.01546
- Bellemare, Dabney, Munos, *A Distributional Perspective on Reinforcement Learning* (C51), ICML 2017, https://arxiv.org/abs/1707.06887
- Dabney et al., *Distributional Reinforcement Learning with Quantile Regression* (QR-DQN), AAAI 2018, https://arxiv.org/abs/1710.10044
- Dabney et al., *Implicit Quantile Networks for Distributional Reinforcement Learning* (IQN), ICML 2018, https://arxiv.org/abs/1806.06923
- Ma et al., *Distributional Soft Actor-Critic for Risk-Sensitive Reinforcement Learning* (DSAC), 2020, https://arxiv.org/abs/2004.14547
- Kuznetsov et al., *Controlling Overestimation Bias with Truncated Mixture of Continuous Distributional Quantile Critics* (TQC), 2020, https://arxiv.org/abs/2005.04269
- 本线相关：`offline_safe_rl_survey.md`（cost CVaR/Pareto 评估）、`brake_task_adaptive_prior_mock/README.md`（scalar decel penalty 负结果、cap/early hard Pareto）


## 补充：统计评估（rliable）

- 均值/均值±std 对少量 seeds/离群/尾部 failure 敏感；建议用 `statistical_evaluation_survey.md`（rliable：IQM/median + stratified bootstrap 95% CI + probability of improvement + performance profiles + catastrophic rate）。本地 synthetic smoke 显示 spiky_high mean .726 < consistent .777，但 median/IQM .817 > .776，同时 catastrophic .142 vs 0；**metric 选择会翻转排序，IQM 也会隐藏尾部灾难** → 必须同时报告 mean/median/IQM/CI + catastrophic/failure profile；对 IVFC 安全/舒适（off-road/overshoot/max decel）尤其重要。
