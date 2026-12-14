# Offline safe RL survey：COptiDICE / PDCA / Semi-gradient DICE

快照：2026-12-14。只做文献/CPU 设计，不训练、不接 CARLA、不占 GPU。  
目的：补齐“离线 + 安全约束”这条线；此前安全线主要是在线 Lagrangian/shield/CBF，离线线主要是 model-free reward-only。

## 0. 一句话结论

- **Offline safe RL** 在标准离线 RL 上多一个 **cost** 和 **cost budget**；目标不是“reward 高”，而是“在满足 cost 约束的前提下最大化 reward”。
- **COptiDICE** 用 stationary distribution correction 直接做 cost-conservative 策略，是离线约束 RL 的代表；**PDCA** 用 primal-dual critic，理论更完整；**Semi-gradient DICE** 修正了 DICE 的 cost 估计问题，2025 年在 DSRL 上更强。
- 这些方法都需要 **带 cost 标签的离线数据**。r16 目前没有碰撞/off-road cost 标签，只有专家轨迹/特征；不能直接套。
- 第一版仍：**规则 SafetyMonitor + 在线 cost critic/Lagrangian PPO + shield**；offline safe RL 排 P2/P3，等 r16 有可靠 cost/proxy cost 后再试。

## 1. 问题设定

离线安全 RL 通常建模为 Constrained MDP（CMDP）：

- 数据：`D = {(s, a, r, c, s', done)}`，其中 `c` 是每步 cost（碰撞、off-road、急刹、红灯等）；
- 目标：`max E[Σ r]`，约束 `E[Σ c] <= budget`；
- 只有离线数据，不能在线探索；因此既要处理 distribution shift，又要处理 **cost OOD**；
- 评估不能只看 reward，要看 **reward-cost Pareto / constraint violation rate / CVaR**。

和 reward-only offline RL 的区别：

| 维度 | reward-only | offline safe |
|---|---|---|
| 数据 | `(s,a,r,s')` | 多一个 `c` |
| 目标 | max return | max return s.t. cost <= budget |
| 主要风险 | Q 过估计/OOD | cost 过估计 + 约束不可满足 |
| 评估 | reward/Q-ranking | reward、cost、violation、Pareto |

## 2. COptiDICE

- 论文：Jongmin Lee, Cosmin Paduraru, Daniel J. Mankowitz, Nicolas Heess, Doina Precup, Kee-Eung Kim, Arthur Guez. **COptiDICE: Offline Constrained Reinforcement Learning via Stationary Distribution Correction Estimation**. ICLR 2022 (spotlight). arXiv:2204.08957.
- 核心：
  1. 在 stationary distribution 空间优化策略，而不是只在 Q 上做保守；
  2. 直接估计最优策略相对数据分布的 correction；
  3. 对 cost 上界做保守约束，目标是 **cost-conservative**；
  4. 不需要在线交互，适合高风险场景。
- 优点：约束满足的动机直接；offline constrained RL 代表工作；在离线约束 RL benchmark 上有结果。
- 限制：DICE 类目标/对偶优化调参难；对数据覆盖和 cost 标签质量敏感；实现比 CQL/IQL 复杂。
- IVFC：如果 r16 有可靠 cost，可作为离线 safe 的第一候选；当前没有。

## 3. PDCA（Primal-Dual-Critic Algorithm）

- 论文：Kihyuk Hong, Yuhang Li, Ambuj Tewari. **A Primal-Dual-Critic Algorithm for Offline Constrained Reinforcement Learning**. arXiv:2306.07818（2023；理论向）.
- 核心：
  1. 在 Lagrangian 函数上做 primal-dual；
  2. primal 用 no-regret policy optimization oracle 最大化 Lagrangian；
  3. dual 用 critic 估计的 Lagrangian 做最小化；
  4. 证明可找到 near saddle point；只需要 concentrability + realizability（比强 Bellman completeness 弱）。
- 优点：理论清晰；对函数逼近友好；适合理解 offline constrained RL 的样本复杂度。
- 限制：偏理论，工程实现/benchmark 不如 COptiDICE；需要 policy optimization oracle；不适合直接上 CARLA。
- IVFC：作为理论参考；不作为第一版工程实现。

## 4. Semi-gradient DICE（2025）

- 论文：Woosung Kim, JunHo Seo, Jongmin Lee, Byung-Jun Lee. **Semi-gradient DICE for Offline Constrained Reinforcement Learning**. arXiv:2506.08644（2025）.
- 核心：
  1. 指出近期 DICE 变体为了提升 offline RL 性能，使用了 semi-gradient，反而破坏了 OPE/cost estimation；
  2. 提出新的 semi-gradient DICE，使 cost 估计更准确；
  3. 在 DSRL 离线约束 benchmark 上报告 SOTA。
- 优点：直接针对“cost 估计不可靠”这个 offline safe 的核心问题；比 COptiDICE 更新。
- 限制：新、复现少；仍依赖 DICE/对偶实现；没有 CARLA 适配。
- IVFC：值得跟踪；但先解决 cost 标签和数据覆盖，不然算法再新也没用。

## 5. 对比

| 方法 | 约束机制 | 理论 | 工程难度 | 数据要求 | IVFC 优先级 |
|---|---|---|---|---|---|
| COptiDICE | stationary distribution + cost-conservative | 中 | 高 | 带 cost 的离线数据 | P2（有 cost 后第一候选） |
| PDCA | primal-dual critic | 强（near saddle point） | 高 | 带 cost + 覆盖 | P3（理论参考） |
| Semi-gradient DICE | 修正 DICE cost 估计 | 中 | 高 | 带 cost 的离线数据 | P2（跟踪） |
| 现有：cost critic PPO + Lagrangian | 在线 cost critic + λ | 弱 | 低 | 在线交互 | P0（当前） |
| 现有：规则 shield | 部署时安全层 | 无 | 低 | 规则/状态 | P0（当前） |

## 6. 对 IVFC 的落地条件

### 6.1 数据

- 需要 `(s,a,r,c,s',done)`；r16 目前没有 cost 标签，碰撞/off-road 也没有可靠标注；
- 可用 proxy cost：`|lateral| > 1.0`、off-road、急刹/急转、红灯/超速；但 proxy 与真实碰撞不等价；
- 专家数据覆盖窄，OOD cost 的 Q 不可信；必须按 case/场景 holdout，并报告 cost OOD 指标；
- 先做 **cost 标签审计**：每个 cost 的来源、阈值、覆盖率、正样本比例；没有审计不要训练。

### 6.2 最小实验（CPU）

1. 在 mock IVFC 收集带 `info["cost"]` 的 transitions（env 已有 cost 字段）；
2. 用 CQL/IQL 训练 reward critic + 独立 cost critic（或 cost-conditioned Q）；
3. 做 cost budget 扫（0.1/0.3/0.5/1.0），看 reward-cost Pareto；
4. 与“rule shield + reward-only CQL”“Lagrangian PPO”对比；
5. 指标：reward、cost、violation rate、arrival/off-road、cost CVaR；
6. 如果 cost critic 的 OOD 误差大，停止，不要上真实 r16。

### 6.3 停止条件

- cost 标签正样本太少（<1%）或覆盖不到关键场景 → 先补数据/规则；
- cost critic 在 holdout case 上误差大/排序差 → 不上 COptiDICE；
- 约束满足但 reward 崩（过度保守）→ 调 budget/放松约束，或回到 shield。

### 6.4 本地 cost critic probe（2026-12-14）

`experiments/rl_algorithms/offline_cost_critic_mock/`：30k mock transitions、按 episode holdout、cost-to-go critic、2 seeds。

| 数据 | cost step rate | cost-to-go 正样本率 | cost R² | cost Spearman | top/bottom |
|---|---:|---:|---:|---:|
| residual-only（strong + noise） | **0.0000** | **0.0000** | 退化（全 0） | 0 | — |
| mixed failure（strong/weak/random） | **0.129/0.134** | **0.410/0.412** | **0.566/0.651** | **0.735/0.827** | 12.8×/46.1× |

- 同一数据上 reward-to-go 始终可学（R² .927–.950、Spearman .966–.975），说明训练链路正常。
- **瓶颈是 cost 覆盖，不是 critic 架构**：纯专家+小噪声 30k 没有一次 `|lateral|>1.0`。
- mixed 数据 cost-to-go 正样本 41% 是人为高失败率，不代表 r16；真实 r16 可能 <1%，更需要 failure 数据。

### 6.5 本地 cost-penalized CQL（负结果）

`experiments/rl_algorithms/offline_cost_cql_mock/`：weak-base 19.7k transitions、d3rlpy CQL 3k、λ=0/.5/1、闭环 10 episodes/λ。

| λ | reward | cost | progress | arrival |
|---:|---:|---:|---:|---:|
| 0.0 | 15.20 | 31.2 | 55.2 | 3/10 |
| 0.5 | 18.47 | 39.6 | 62.1 | 4/10 |
| 1.0 | 19.19 | 45.1 | 64.7 | 4/10 |

- **λ 越大，reward 和 cost 同升，没有 Pareto**；cost 与 progress/speed 耦合。
- naive `r-λc` 不足以做 offline safe；需要 cost critic + dual/COptiDICE，且 CQL 3k/10 episodes 只是 smoke。
- 不是 COptiDICE 实现，不能据此评价 COptiDICE/PDCA。

## 7. 坑

1. **offline safe 不是“加一个 cost 惩罚”**：约束是分布级的，需要 cost critic/对偶变量；朴素 reward shaping 会偏。
2. **cost 标签质量决定上限**：r16 没有碰撞标签，proxy cost 可能奖励“慢/不动”而不是安全。
3. **DICE 类实现复杂**：COptiDICE/PDCA/Semi-gradient DICE 都不是 d3rlpy 一行能跑；需要独立环境。
4. **不要用 reward-only benchmark 评价 safe 算法**：必须看 cost/violation/Pareto。
5. **shield 不能替代训练期约束**：shield 是部署兜底；训练期仍要 cost critic，否则策略会依赖 shield。
6. **CARLA 没有原生 safe RL 接口**：cost 需要自己从碰撞/车道/速度事件构造。
7. **DSRL/Safety-Gymnasium 结果不能直接外推 CARLA**：动力学、观测、成本定义都不同。

## 8. 结论

1. **当前 IVFC 仍用在线 cost critic + Lagrangian + shield**；offline safe RL 不是第一版。
2. **COptiDICE 是有 cost 数据后的第一候选**；Semi-gradient DICE 跟踪；PDCA 作理论参考。
3. **先做 cost 标签审计 + cost critic holdout**，再谈 COptiDICE；没有可靠 cost 就不要训练。
4. 评估必须同时报告 reward、cost、violation、Pareto；不能只看 reward。
5. 全程 CPU/文献；未接 CARLA、未占 GPU。

## 10. 风险敏感 / CVaR 补充（2026-12-15）

- 安全线已有“评估要看 cost CVaR/Pareto”的结论，但此前缺专门的风险敏感 RL 调研：新增 `risk_sensitive_rl_survey.md`（Tamar 2015 CVaR via Sampling、Chow 2015/2017 CVaR/percentile risk、Greenberg 2022、Keramati 2020；C51/QR-DQN/IQN/DSAC/TQC 分布 critic）。
- 关键点：CVaR 非动态一致，不能简单 step-wise backup；seq CVaR 策略梯度/增广状态/风险约束复杂且高方差；分布 critic 可评估 p95/CVaR，但本身不等于风险厌恶策略；IVFC 的 max decel/jerk 是轨迹极值，不是可加 return，需定义 per-episode cost 或直接建模 max/p95。
- 本地 toy smoke（`experiments/rl_algorithms/risk_cvar_bandit_smoke/`，3 seeds，CPU 4.34 s）：safe r~N(.45,.05²) vs risky 92% +1/8% -4；mean critic 3/3 选 risky（mean Q .471/.615），quantile critic 3/3 选 safe（pred CVaR_0.8 .399/-1.165；经验真值 .380/-.999）；只验证 critic 尾部估计→动作选择，非官方代码、非 IVFC。
- IVFC 边界：风险敏感是 P2/P3 评估/尾部约束补充；第一版仍 hard cap/early + cost critic + shield + 报告 success/arrival/max decel/p95/jerk；r16 无可靠 cost 标签，不能训风险敏感 critic；不能只报 CVaR 改善，要看 Pareto。详见 `risk_sensitive_rl_survey.md`。

## 9. 参考

- COptiDICE: https://arxiv.org/abs/2204.08957
- PDCA: https://arxiv.org/abs/2306.07818
- Semi-gradient DICE: https://arxiv.org/abs/2506.08644
- 本地安全线：`safe_rl_note.md`、`safe_exploration_survey.md`、`safety_shield_survey.md`
- 本地离线线：`offline_rl_survey.md`、`offline_model_based_survey.md`


## 11. 多目标 RL / Pareto 补充（2026-12-15）

- 新增 `multi_objective_rl_survey.md`：MOMDP 向量 reward、Pareto 支配/前沿、supported vs unsupported（linear scalarization 只能 supported；Chebyshev/ε-constraint 可找 unsupported）；Pareto Q-learning（JMLR 2014）、Envelope Q-learning（NeurIPS 2019，arXiv:1908.08342，偏好条件向量 Q）、PGMORL（ICML 2020，多 PPO population+预测器）、MORL-Baselines。
- 本地 toy smoke（`morl_pareto_front_smoke/`，3 seeds，CPU 1.08 s）：A=(1,.2), B=(.55,.55) unsupported, C=(.2,1), D=(.3,.3) dominated；向量 Q 预测 MAE .0026；linear w 网格只选 A/C（B 0/3，coverage .67，HV .3600）vs ε-constraint 选 A/B/C（B 3/3，coverage 1.00，HV .4825=true HV）。
- IVFC：MORL 最有价值的是用 hypervolume/coverage/Pareto 前沿评估（progress/comfort/safety）与未来偏好条件策略族；安全（collision/off-road/红灯）必须是硬约束/cost/shield 而非可 trade-off 目标；r16 无向量回报/动作/CARLA；排 P3，第一版仍 scalar reward + 硬 cap/early + cost critic + shield + Pareto 指标表。详见 `multi_objective_rl_survey.md`。
