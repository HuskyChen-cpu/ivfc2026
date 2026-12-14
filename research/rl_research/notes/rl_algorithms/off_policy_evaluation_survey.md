# Off-Policy Evaluation（OPE，离策略评估）survey（2026-12-15 补充）

## 1. 为什么看这个

IVFC/r16 的诊断/离线实验里常见做法是 **val action MSE / Q-ranking / 离线 loss**；这些不是策略的**实际闭环回报**。r16 在远端、CARLA 闭环昂贵且占用 GPU、在线 rollout 有风险；如果只能拿到历史日志（不同控制器/旧策略/人工/随机探索），**off-policy evaluation (OPE)** 是用日志数据估计目标策略 `π_e` 期望回报的标准工具。另一方面，r16 目前缺 reward/动作/behavior propensity，OPE 也有硬前提；需要厘清边界，避免把离线估计当安全证明。

本 survey 梳理 OPE 主要估计器、理论/方差/支持条件、工具与 IVFC 适用性。

## 2. 问题设定

- 行为策略 `π_b` 采集日志轨迹 `D = {(s_t, a_t, r_t, s_{t+1})}`（可能有行为 propensity `π_b(a_t|s_t)`，也可能没有/未知）；
- 目标策略 `π_e`（待评估的 BC/IQL/CQL/PPO/residual policy）；
- 目标：估计 `V(π_e) = E_{τ~π_e}[Σ_t γ^t r_t]`；
- **Support / overlap**：若 `π_e(a|s)>0` 而 `π_b(a|s)=0`（或接近 0），日志中没有该动作样本，IS/DR 权重爆炸/无定义，DM/FQE 只能靠模型外推；
- 日志轨迹长 → 轨迹级权重乘积方差指数增长；连续动作下 behavior density ratio 难估；日志来自多版本/自适应策略时 propensity 估计困难；
- OPE 估计的是**期望回报**，不是 tail risk（需风险敏感/分布 OPE/CVaR/置信界），也不能证明罕见 collision/off-road 安全（日志里没有的事件学不到）。

## 3. 主要方法

### 3.1 直接方法 / 模型基

- **DM（Direct Method）**：在日志上拟合奖励模型 `r̂(s,a)`（或 Q̂(s,a)），再对 `π_e` 求期望/规划：`V_DM = E_{s~d0}[V̂^{π_e}(s)]`。
  - 低方差（当 π_e 支持内），但**模型 misspecification 偏差**；对 OOD 动作外推危险。
- **FQE（Fitted Q Evaluation）**：用日志转移，对目标策略做 fitted Q iteration：
  `Q_{k+1}(s,a) ≈ E_D[r + γ Q_k(s', π_e(s'))]`（回归目标），评估 `Q(s0, π_e(s0))`；不需要 propensities，但需要覆盖转移/状态；离线 RL 文献常用 FQE/Q-ranking 评估，仍受 OOD/分布偏移影响。

### 3.2 重要性采样（IS）家族

- **IS / PDIS（per-decision IS）**：轨迹权重 `ρ_t = Π_{k=0}^t π_e(a_k|s_k)/π_b(a_k|s_k)`；
  `V_IS = 1/n Σ_i ρ_i G_i`；无偏但**高方差**（尤其长时程/支持差）；PDIS 逐决策用 prefix 权重降方差；
- **WIS / SNIPS（self-normalized）**：`Σ ρ_i G_i / Σ ρ_i`；有偏小样本但通常低方差；
- **Clipped IS / Weighted DR**：截断权重/混合（MAGIC，Thomas & Brunskill 2016）权衡 bias-variance；
- 需要 `π_b(a|s)` 或行为策略建模；连续动作中密度比评估本身难（且高维）。
- 参考：**Voloshin et al., Empirical Study of OPE for RL**（arXiv:1911.06854，NeurIPS D&B 2021）系统 benchmark 各种 OPE（IS/DR/FQE/DICE 等），代码 COBS/OPE-tools。

### 3.3 双重稳健（Doubly Robust, DR）

- **DR**（Dudík/Langford/Li 2011, arXiv:1103.4601，contextual bandit；Dudík et al. 2015 arXiv:1503.02834、Jiang & Li 2016 ICML 顺序版本）：
  `V_DR = 1/n Σ_i [ V̂(s0) + Σ_t γ^t ρ_{0:t} (r_t + γ V̂(s_{t+1}) - Q̂(s_t,a_t)) ]`（或 per-decision DR）。
- 若 propensity 正确，模型偏差被 IS 残差修正；若模型正确，权重噪声被控制；**“双稳健”**：模型或 propensity 至少一个正确即可一致（但仍受 support/方差限制）。
- 实现比 IPS/DM 复杂，需要 Q̂、行为 propensity、per-step 权重；propensity 估计误差会破坏保证；高维连续动作/长时程依然难。

### 3.4 DICE / stationary distribution correction 家族（behavior-agnostic）

- **DualDICE**（Nachum et al., NeurIPS 2019，arXiv:1906.04733）：用 convex dual 学 discounted stationary distribution ratio `d^{π_e}/d^D`，无需行为 action propensities，只需日志 `(s,a,r,s')` 和特征；behavior-agnostic OPE。
- **DICE / Regularized Lagrangian**（Yang et al., NeurIPS 2020，arXiv:2007.03438）：把 OPE 看成 regularized Lagrangian/凸优化，提供统一框架（LSTD-DICE 等变体）；离线 safe RL 中 COptiDICE（arXiv:2204.08957）是其 cost 约束扩展（见 `offline_safe_rl_survey.md`）。
- 优点：不需要显式行为 propensity/IS 权重；适合长时程/连续动作；缺点：仍需 reward/transitions 和特征覆盖，函数逼近误差/超参（discount/convex conjugate）影响大，bias 难检查；纯 offline 外推仍靠数据覆盖。

### 3.5 置信界 / 安全/评估

- **High-confidence OPE**（如 Thomas et al. 2015）给高概率下界/上界，用于安全策略筛选；通常需要 IS 权重/集中不等式，方差大/保守。
- 风险敏感 OPE（CVaR/分位回报估计）是另一条线（与 `risk_sensitive_rl_survey.md` 相接）；日志中罕见事件仍然不可估。
- 评估必须报告：estimator、assuming support、CI/std、behavior policy、propensity 已知/估计、是否 FQE/DM misspecification 检查、与真实闭环对照（在 mock/CARLA 上校验）。

## 4. OPE 的核心坑

1. **没有黄金免费午餐**：DM 低方差但有偏；IS 无偏但高方差；DR 双稳健但需要正确 propensity + support；DICE behavior-agnostic 但函数逼近/超参敏感；FQE 需覆盖转移。
2. **Support/coverage**：任何 OPE 都不能可靠评估日志从未覆盖的状态-动作；目标策略越偏离行为策略越难；连续动作/混合日志尤其严重。
3. **Propensity 未知/混合**：多版本控制器/CARLA 采集/自适应数据里 behavior policy 随时间/状态变化；估计 propensity 会引入误差，DR 的保证被削弱。
4. **长时程方差**：轨迹级权重乘积方差指数增长；需要 per-decision/clipped/WIS/DR/DICE 等降方差；horizon 越长越难。
5. **期望 ≠ 安全/尾部**：OPE 估 `E[return]`；collision/off-road/红灯这些稀有事件在专家日志里没有失败样本，无法用 OPE 评估/保证；需要 failure 数据、cost critic、风险敏感/置信界、闭环评估。
6. **benchmark 依赖**：Voloshin 等显示没有单一 OPE 在所有环境最好；需在自己的日志/策略族上做真实闭环对照校准。

## 5. 对 IVFC 的适用性

**潜在用途**

1. **离线筛选 BC/IQL/CQL/ReBRAC/FQL 候选**：在已有 mock/CARLA 日志（带 behavior policy 记录）上用 DR/FQE/DICE 估计候选策略回报，优先选少量候选做闭环评测，减少 CARLA/GPU 评估开销。
2. **校验现有 val/Q-ranking 指标**：当前 r16 离线用 action MSE/Q-ranking；可在 mock 上对照 OPE DM/DR/FQE 与真实闭环 return，评估这些代理指标是否与闭环一致。
3. **DICE/DualDICE 参考**：behavior-agnostic 性质适合日志 propensities 未知的场景（如多版本控制器/CARLA）；与 COptiDICE 线共享理论。

**阻塞 / 风险**

1. **r16 当前没有 reward/动作/行为 propensity**：r16 只有专家轨迹/特征，动作靠代理反推、reward 需手工/IRL 假设；缺少这些无法 OPE；且 expert-only 数据对偏离专家策略严重 support 不足。
2. **安全/稀有事件**：r16 无 collision/off-road/红灯标签，OPE 不能估计不可见失败；不能把 OPE 高估计当安全证明；仍需 failure 数据/成本标签 + shield + 闭环验证。
3. **长时程/连续动作/延迟**：驾驶 horizon 长、连续控制、10Hz 执行延迟/闭环反馈；IS 轨迹权重高方差，propensity 估计难；FQE/DICE 对函数逼近/覆盖敏感。
4. **现有 mock 日志**：需要保存 behavior policy/采样分布（如 PPO/SAC 中小方差高斯、残差噪声 std、规则/随机混合）才能算 propensity；当前很多实验只保存结果/轨迹，未必有完整 propensity/transition 日志；补日志有工程成本。
5. **不能替代闭环**：CARLA/真实安全、舒适性（max decel/jerk）、shield 干预必须闭环；OPE 只做离线候选排序/诊断；最终行评估在 mock/CARLA 闭环与失败数据上。

**结论（P2/P3 评估工具）**：OPE 是 r16 离线筛选/诊断的有价值工具（尤其 DR/FQE/DICE），但不是当前第一版主评估；r16 缺 reward/action/propensity 与失败数据，当前闭环 mock/CARLA 评估 + Pareto/metrics 仍是主方法。先在 mock 上保存带 propensities 的日志，做 DR/FQE/DICE vs 闭环 return 校准；无 support/cost 覆盖时不能用 OPE 宣称安全。

## 6. 本地 CPU smoke

`experiments/rl_algorithms/ope_contextual_bandit_smoke/`：contextual bandit `x~N(0,1)`、`r=0.2+0.4x+a(0.3+0.7x)+N(0,0.2²)`、目标策略 `a=1[x>0]`；行为策略 `P(a=1)=p_b`（已知 propensity、独立于 x）；true value = 0.6300（2M MC）；n=2000、200 reps × 3 seeds = 600 estimates/设置；DM 故意 misspecified（线性 `[1,x,a]`、无 `a·x` 交互），IPS/SNIPS/DR 用已知 propensity。**合成 contextual bandit，不是顺序 OPE benchmark/IVFC。**

| p_b | estimator | mean | bias | std | RMSE |
|---:|---|---:|---:|---:|---:|
| 0.50 | DM (misspec.) | 0.3491 | -0.2810 | 0.0204 | 0.2817 |
| 0.50 | IPS | 0.6279 | -0.0022 | 0.0321 | 0.0322 |
| 0.50 | SNIPS | 0.6288 | -0.0012 | 0.0296 | 0.0296 |
| 0.50 | **DR** | 0.6277 | -0.0024 | **0.0215** | 0.0217 |
| 0.10 | DM | 0.3501 | -0.2799 | 0.0278 | 0.2813 |
| 0.10 | IPS | 0.6285 | -0.0016 | 0.0752 | 0.0752 |
| 0.10 | SNIPS | 0.6280 | -0.0021 | 0.0526 | 0.0526 |
| 0.10 | DR | 0.6280 | -0.0020 | 0.0373 | 0.0373 |
| 0.05 | DM | 0.3509 | -0.2791 | 0.0386 | 0.2818 |
| 0.05 | IPS | 0.6331 | +0.0031 | **0.1115** | 0.1115 |
| 0.05 | SNIPS | 0.6292 | -0.0008 | 0.0748 | 0.0748 |
| 0.05 | DR | 0.6285 | -0.0016 | 0.0535 | 0.0535 |

- 全部 finite；总 **0.28 s** CPU。
- DM 漏交互项 bias -0.28，低方差也高 RMSE；IPS/SNIPS/DR 在 support 内基本无偏；p_b .50→.05 时 IPS std .032→.112（3.5×）、SNIPS .030→.075、DR .022→.054；DR 利用模型主效应降方差。
- 仅 contextual bandit（无长时程乘积/状态分布/FQE/DICE/置信界）；support=0 时 IS/DR 失效。详见 `experiments/rl_algorithms/ope_contextual_bandit_smoke/README.md`。

## 7. 参考

- Voloshin, Le, Jiang, Yue, *Empirical Study of Off-Policy Policy Evaluation for Reinforcement Learning*, arXiv:1911.06854（NeurIPS D&B 2021）；OPE-tools/COBS: https://github.com/clvoloshin/OPE-tools
- Dudík, Langford, Li, *Doubly Robust Policy Evaluation and Learning*, ICML 2011, https://arxiv.org/abs/1103.4601
- Dudík et al., *Doubly Robust Policy Evaluation and Optimization*, 2015, https://arxiv.org/abs/1503.02834
- Jiang & Li, *Doubly Robust Off-policy Value Evaluation for Reinforcement Learning*, ICML 2016
- Thomas & Brunskill, *Data-Efficient Off-Policy Policy Evaluation for Reinforcement Learning* (MAGIC), ICML 2016
- Nachum et al., *DualDICE: Behavior-Agnostic Estimation of Discounted Stationary Distribution Corrections*, NeurIPS 2019, https://arxiv.org/abs/1906.04733
- Yang et al., *Off-Policy Evaluation via the Regularized Lagrangian* (DICE), NeurIPS 2020, https://arxiv.org/abs/2007.03438
- 本线相关：`offline_rl_survey.md`、`offline_safe_rl_survey.md`（COptiDICE）、`risk_sensitive_rl_survey.md`（CVaR/尾部）
