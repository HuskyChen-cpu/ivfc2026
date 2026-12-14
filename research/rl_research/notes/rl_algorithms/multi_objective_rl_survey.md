# 多目标强化学习（MORL）survey（2026-12-15 补充）

## 1. 为什么看这个

IVFC 的 brake/comfort 线反复出现**多目标 Pareto**：

- cap .40 规则/PPO 保持 100% 成功但 max decel 1.83–3.90、reward -13.9..9.2；cap .75/early9 的 max decel 5.08、reward 更高；
- 8 m/s cap .60/early12 比 cap .75/early9 max decel 低（4.16 vs 5.08），但 reward 略低；early12/18 降低 max decel 但需更大预览距离；
- 延迟/速度包络（4/6/8/10/12 m/s × delay）显示 success、comfort、preview distance、reward 之间的权衡；scalar decel penalty 无效；
- 安全线又要求 reward-cost Pareto、violation rate、CVaR。

目前 IVFC 用 scalar reward + 硬 cap/early + cost/Lagrangian + sweep 看 Pareto；**MORL** 提供正式的向量奖励框架/前沿近似/偏好条件策略，可作为评估与策略自适应（不同驾驶风格）的参考。本文梳理 MORL 核心、算法、指标、理论坑与 IVFC 边界。

## 2. 基本定义

- **MOMDP**：`(S, A, P, r, γ)`，其中向量奖励 `r(s,a) ∈ R^m`（如 progress、comfort、safety/cost）。
- 策略 π 的期望向量回报 `J(π) = E_π[Σ_t γ^t r(s_t,a_t)] ∈ R^m`。
- **Pareto 支配**：`J(π) ≻ J(π')` 若所有目标不差且至少一个更好；Pareto 前沿是所有非支配向量回报的集合。
- **Supported vs unsupported**：线性标量化 `max_π w·J(π)`（w≥0）只能找到前沿的**凸包/supported** 点；非凸部分的非支配点（unsupported）需要 Chebyshev/ε-constraint 等非线性标量化、随机策略混合或直接集合/多策略方法。
- **标量化方法**：
  - weighted sum：`w·r`，最简单但只能 supported；每个 w 需重训一个策略；
  - Chebyshev：`min_i max_j w_j (z*_j - J_i(π)_j)`，需要 ideal point z*；
  - ε-constraint：`max J_1 s.t. J_k ≥ ε_k`，可找 unsupported 点；与受限 MDP/Lagrangian 相似。
- **评估指标**：hypervolume（相对参考点的支配体积）、Pareto coverage/recall、sparsity、cardinality/unique policies、偏好条件策略在不同 w 下的 return；不要只看单个标量 reward。
- **随机策略**：若允许在策略间随机混合，可实现前沿的凸包（convexification）；许多 MORL 算法输出一组确定性策略或随机条件策略，需区分。

## 3. 主要 MORL 方法

| 方法 | 论文/实现 | 核心 |
|---|---|---|
| **Pareto Q-learning** | Van Moffaert & Nowé, *Multi-Objective Reinforcement Learning using Sets of Pareto Dominating Policies*, JMLR 2014 | Q(s,a) 存一组非支配向量回报；表格可行，连续/函数逼近时集合爆炸/噪声大；输出一组 Pareto 策略 |
| **Envelope Q-Learning** | Yang, Sun, Narasimhan, *A Generalized Algorithm for Multi-Objective RL and Policy Adaptation*, **NeurIPS 2019**，arXiv:1908.08342；官方 https://github.com/RunzheYang/MORL | 偏好条件向量 Q(s,a,ω)；envelope value update（用 `max_a min_{ω'} ω^T Q(s',a,ω')` 的 envelope 目标）；一个网络近似多偏好策略，测试时换 ω 适配新偏好 |
| **PGMORL** | Xu, Tian, Ma, Rus, Sueda, Matusik, *Prediction-Guided Multi-Objective Reinforcement Learning for Continuous Robot Control*, **ICML 2020**；官方 https://github.com/mit-gfx/PGMORL | 连续控制多策略 MORL：population of PPO workers（不同 preference weights）+ 性能预测模型指导新偏好采样 + 演化；输出 Pareto 策略集合 |
| **MORL-Baselines** | 开源实现库 https://github.com/LucasAlegre/morl-baselines | 复用 CleanRL 风格实现多种 MORL 算法（Envelope/PGMORL/Pareto Q/多策略等）；适合参考/复现（本线未安装） |
| **多目标策略梯度/约束** | 多篇；如 ε-constraint + PPO/Lagrangian、MGDA（Désidéri 2012；Sener & Koltun 2018 多任务梯度平衡） | 直接处理多目标梯度/约束；与受限 MDP/safe RL 衔接；非凸前沿需非标量化或随机化 |

**与 constrained MDP / safe RL 的关系**：约束 `E[C] ≤ d` 或 `CVaR(C) ≤ d` 是“一个目标最大化 + 其他硬约束”；MORL 通常把所有目标都当可 trade-off 的向量。IVFC 的碰撞/off-road/安全**不应**只是可交易目标，而应保留硬约束/Lagrangian/shield；MORL 只用于舒适/效率风格或评估。

## 4. 关键坑 / 理论边界

1. **线性标量化只能 supported**：非凸 Pareto 点永远不是任何 w 的最优（本地 smoke 中 B=(.55,.55) 被漏掉）；不能把“扫 w 的 weighted sum”当作完整 Pareto 前沿。
2. **随机化可凸化**：允许随机混合策略时，unsupported 点可能被混合策略支配；若产品只允许确定性策略，需明确。
3. **偏好条件策略误差**：Envelope/偏好条件网络在连续偏好空间可能有泛化误差/插值问题；reward scale/归一化影响极大。
4. **采样/计算成本**：Pareto Q 集合爆炸；PGMORL 需多个 PPO 并行/GPU、预测模型/演化；偏好条件网络要覆盖足够 w；超体积评估也计算。
5. **非平稳/非加性风险**：max decel/jerk/stop-window 等轨迹极值是**极值风险**，不是可加回报；可定义 per-episode cost/constraint；需和 CVaR/风险敏感线（见 `risk_sensitive_rl_survey.md`）配合。
6. **没有硬安全保证**：MORL 输出前沿上的策略，但 IVFC 的碰撞/越界/红灯仍需 shield、cost critic、故障数据审计；不能因为“前沿上”就安全。
7. **benchmark 不对口**：MORL 文献多为资源/速度/精度、机器人控制/连续操作（PGMORL 等）；没有驾驶/CARLA/交通规则/舒适性定义。

## 5. 对 IVFC 的适用性

**潜在用途**

1. **评估**：用 hypervolume/coverage/Pareto 前沿报告 (progress, comfort/safety) 而非只看 mean reward 或 success；把现有 cap/early/speed 规则和 PPO 的 sweep 画成前沿，可更清楚比较 Pareto 改进（cap .40 vs .60/early12 vs .75/9 等）。
2. **偏好条件策略**：Envelope-style 偏好条件策略可学习“偏好更舒适/更快速”时切换驾驶风格；部署时给 w 或在安全约束下调整；但要处理安全约束与硬 cap。
3. **多策略集合/PGMORL**：若以后有 CARLA/GPU，可训练舒适-效率不同权重的一族策略，输出 Pareto 集合而不是单点；IVFC 现有 speed/delay/cap sweep 可以看作手工形式。
4. **与 IRL/偏好学习/风险敏感结合**：舒适性目标可来自偏好/奖励模型；尾部风险可用 CVaR cost 约束；MORL 提供向量回报组织方式。

**阻塞 / 风险**

1. **r16 缺可靠 reward/cost/向量回报/动作**：MORL 需要每步多目标回报（progress/comfort/safety）或至少离线向量标签；r16 无碰撞/off-road 标签，无法定义 safety 目标；动作需逆动力学/代理。
2. **安全不能 trade-off**：若把 collision/off-road 放进 MORL 目标，前沿上会出现“更快但更危险”策略，与 IVFC 安全目标冲突；必须作为约束/shield/硬阈值，而不是普通目标。
3. **模型/算法成本**：偏好条件/PGMORL 需大量采样/多策略/GPU；当前 CPU-only、主 CARLA 闭环占 GPU、无 CARLA adapter；不占 GPU 只能做 toy（如本地 smoke）。
4. **benchmark 不对口**：文献没有驾驶/停止任务/交通规则；车辆动力学、延迟、路权、舒适性定义都不同。
5. **指标/实现**：超体积需目标归一化/参考点；unsupported/随机策略区别、non-convex 前沿、reward scale 等容易误读；本地只做向量回归+toy，不代表 MORL 训练有效。

**结论（P3）**：MORL 对 IVFC 最有价值的不是马上替换 scalar reward，而是**用 Pareto/hypervolume/coverage 评估**和未来的**偏好条件策略族**（舒适/效率权衡）；安全必须留在约束+shield 里。第一版仍 scalar reward + 硬 cap/early + cost critic + shield + Pareto 指标表；MORL 排 P3，无 r16 数据/无 GPU 时不展开真实训练。

## 6. 本地 CPU smoke

`experiments/rl_algorithms/morl_pareto_front_smoke/`：4 动作 2 目标 bandit：A=(1,.2) fast、B=(.55,.55) balanced（非支配但 linear unsupported）、C=(.2,1) comfort、D=(.3,.3) dominated；离线 6000 条带噪向量样本（σ=.05），MLP 4→64→64→2 学向量 Q（800 steps，3 seeds）。**合成 toy，不是 MORL 训练/官方实现/IVFC。**

3 seeds mean：

| 抽取方式 | 选中动作 | Pareto coverage | hypervolume（true reward 计算） |
|---|---|---:|---:|
| linear scalarization（21 个 w） | {A, C}，B 0/3 | 0.67 | 0.3600 |
| ε-constraint（comfort 阈值） | {A, B, C}，B 3/3 | **1.00** | **0.4825** |
| true front（A,B,C） | — | 1.00 | 0.4825 |

- 预测 MAE .0026；全部 finite；3 seeds 共 **1.08 s** CPU。
- linear 只能选 supported 的 A/C，漏掉 B；ε-constraint 恢复完整 deterministic Pareto 集合和 hypervolume；若允许随机混合 A/C，B 会被 stochastic mixture 支配（(.55,.65)）。
- 详见 `experiments/rl_algorithms/morl_pareto_front_smoke/README.md`。

## 7. 参考

- Roijers et al., *A Survey of Multi-Objective Sequential Decision-Making*, JAIR 2013（综述）
- Van Moffaert & Nowé, *Multi-Objective Reinforcement Learning using Sets of Pareto Dominating Policies* (Pareto Q-learning), JMLR 2014
- Yang, Sun, Narasimhan, *A Generalized Algorithm for Multi-Objective Reinforcement Learning and Policy Adaptation* (Envelope Q-Learning), NeurIPS 2019, https://arxiv.org/abs/1908.08342 ；代码 https://github.com/RunzheYang/MORL
- Xu et al., *Prediction-Guided Multi-Objective Reinforcement Learning for Continuous Robot Control* (PGMORL), ICML 2020 ；代码 https://github.com/mit-gfx/PGMORL
- MORL-Baselines: https://github.com/LucasAlegre/morl-baselines
- Sener & Koltun, *Multi-Task Learning as Multi-Objective Optimization* (MGDA), NeurIPS 2018, https://arxiv.org/abs/1810.04650
- 本线相关：`risk_sensitive_rl_survey.md`（CVaR/分布 critic）、`offline_safe_rl_survey.md`（reward-cost Pareto）、`experiments/rl_algorithms/brake_task_adaptive_prior_mock/README.md`（cap/early/speed Pareto 实测）
