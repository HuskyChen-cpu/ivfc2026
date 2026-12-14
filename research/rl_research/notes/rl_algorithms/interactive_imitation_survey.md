# Interactive imitation / DAgger survey（简版）

快照：2026-12-12。只读文献 + 一个 mock CPU smoke；不接 CARLA、不占 GPU。  
目标：判断 r16 专家数据 → DAgger/交互式模仿是否值得做，不是完整综述。

## 1. 为什么需要 DAgger

普通 BC 只在专家状态分布上训练；学生一旦偏离，就会进入专家没见过的状态，误差累积（covariate shift）。DAgger 的核心是：

1. 用当前学生 rollout；
2. 在学生访问到的状态上查询专家动作；
3. 把新标签加入数据集，重新训练；
4. 重复多轮。

理论上 DAgger 有 no-regret 保证；代价是需要一个可查询的专家（人/控制器/强策略）和更多交互。

## 2. 代表方法

### 2.1 DAgger（Ross et al. 2011）

- 论文：*A Reduction of Imitation Learning and Structured Prediction to No-Regret Online Learning*，AISTATS 2011，arXiv:1011.0686。
- 做法：dataset aggregation；每轮用当前策略采样，专家标注访问状态；混合所有数据训练。
- 优点：直接针对 covariate shift；理论保证好。
- 风险：专家查询成本高；学生早期可能访问危险状态；聚合数据越来越大。

### 2.2 HG-DAgger（Kelly et al. 2019）

- 论文：*HG-DAgger: Interactive Imitation Learning with Human Experts*，ICRA 2019，arXiv:1810.02890。
- 做法：人在环；人类专家在认为必要时接管/纠正，学生继续执行；处理执行器延迟/人类反应延迟。
- 优点：适合真实机器人/驾驶的人机交互；不需要每步都查询专家。
- 风险：依赖人类可用性和干预质量；需要安全/接管机制。

### 2.3 ThriftyDAgger（Hoque et al. 2021）

- 论文：*ThriftyDAgger: Budget-Aware Novelty and Risk Gating for Interactive Imitation Learning*，CoRL 2021，arXiv:2109.08273。
- 做法：机器人主动决定何时查询人类：用 novelty（状态新颖度）和 risk（任务失败风险）门控，在预算内查询。
- 优点：减少人类负担；把查询预算显式化。
- 风险：novelty/risk 估计误差；阈值/预算要调；真实驾驶风险高。

## 3. Mock CPU smoke：PPO 专家 + 手工 DAgger

目录：`experiments/rl_algorithms/dagger_ppo_mock/`

- 专家：strong PPO α=.15，50k，seed0/1；专家 eval 93.8/93.3。
- 初始数据：10 episodes，70% 专家动作 / 30% 专家+噪声（σ=.1）。
- BC：imitation 1.0.1，20 epochs，batch 128 / minibatch 64，lr 3e-4。
- DAgger：3 轮，每轮 10 episodes；学生执行 `BC action + N(0,.1)` 探索，专家在访问状态打标；聚合后从零重训 BC。
- 评估：10 episodes，确定性策略；同 mock env / 同 eval seeds。

| seed | round 0 (BC) | round 1 | round 2 | round 3 | expert |
|---|---:|---:|---:|---:|---:|
| 0 | 93.6 | 93.7 | 93.6 | **93.8** | 93.8 |
| 1 | 93.0 | 93.1 | **93.3** | 93.2 | 93.3 |

- 所有轮 arrival 10/10、off-road 0。
- 数据量约 1,708 → 3,423 → 5,126 → 6,835 transitions。
- 结论：**BC 已经接近专家时，DAgger 几乎不提升**（seed0 +0.2，seed1 +0.3，且有波动）。
- 这与之前 rule expert 的 DAgger 负结果一致：任务太简单/学生很快到终点，分布偏移小，DAgger 没有发挥空间。
- 单环境、2 seeds、3 轮、10 episodes/轮；不能外推 CARLA。

## 4. 对 IVFC 的建议

1. **r16 是静态专家数据**：DAgger 需要一个可查询专家；r16 本身只能做 BC/离线 RL，不能直接 DAgger。
2. **可用的专家来源**：AutoMoT/控制器、强 PPO 策略、或 CARLA 中的人类接管；需要保证专家在访问状态上可靠。
3. **先做 BC/Cal-QL**：mock 上 BC 93.3、Cal-QL 92.9，已经接近 PPO；DAgger 只 +0.2~0.3，投入产出比低。
4. **真实 CARLA 再考虑**：如果学生经常偏离/出界，DAgger/HG-DAgger 才有价值；优先 HG-DAgger/ThriftyDAgger 的“按需查询”思路，降低专家负担。
5. **安全门控**：把 SafetyMonitor 作为查询/接管触发器（risk gating），而不是让专家每步盯着；但需要先有可靠的 risk/cost 估计。
6. **不要把 DAgger 当免费提升**：本 mock 和之前 rule expert 都没有显著收益；需要真实分布偏移和足够学生误差才值得。

## 5. 下一步

- 用 r16 真实专家数据训练 BC，测闭环偏差；若偏差大，再设计 DAgger 查询策略；
- 在 CARLA 中用 AutoMoT/控制器作为可查询专家，先小规模离线/闭环；
- 试 HG-DAgger/ThriftyDAgger 的 risk gate，而不是全量 DAgger；
- 仍 CPU-only，不接 CARLA。
