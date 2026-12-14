# Offline-to-online RL survey（简版）

快照：2026-12-12。只读文献 + 一个 mock CPU smoke；不接 CARLA、不占 GPU。  
目标：为 r16 离线数据 → CARLA 在线微调提供算法/工程参考，不是完整综述。

## 1. 为什么难

离线预训练策略在在线微调时常见问题：

- **分布偏移**：在线探索会离开离线数据分布，Q 值外推误差大；
- **过度保守**：CQL/Cal-QL 的保守项压低 OOD 动作 Q，在线初期学得慢；
- **遗忘/崩溃**：在线更新可能把离线学到的行为快速冲掉；
- **数据混合**：离线数据是否继续留在 replay buffer、采样比例如何，影响很大；
- **安全**：在线探索早期最容易违规，必须保留 SafetyMonitor/shield。

## 2. 代表方法

### 2.1 Cal-QL（arXiv:2303.05479）

- 全称：*Cal-QL: Calibrated Offline RL Pre-Training for Efficient Online Fine-Tuning*，NeurIPS 2023。
- 核心：在 CQL 保守 Q 的基础上加**校准项**，让 Q 不低于行为策略的价值下界，避免离线 Q 被压得过低；在线微调时能更快恢复。
- 适合：离线数据较好、需要在线快速提升；r16 专家数据 → CARLA 微调是典型场景。
- 风险：校准仍依赖行为策略估计；离线数据覆盖窄时，在线初期仍可能外推。

### 2.2 RLPD（arXiv:2302.02948）

- 全称：*Efficient Online Reinforcement Learning with Offline Data*，ICML 2023。
- 核心：在线 RL 的 replay buffer 同时放离线数据和在线数据，**对称采样**；配合 layer norm、高 UTD、critic ensemble 等工程技巧。
- 适合：离线数据量不大、想尽快在线提升；比“先离线再切换”更简单。
- 风险：高 UTD/ensemble 计算贵；离线/在线比例需要调；不是纯离线算法。

### 2.3 AWAC（arXiv:2006.09359）

- 全称：*Accelerating Online Reinforcement Learning with Offline Datasets*。
- 核心：advantage-weighted actor-critic，用离线数据做行为正则，在线继续更新 actor/critic。
- 适合：离线数据质量中等、需要保守更新；实现比 Cal-QL 简单。
- 风险：advantage 估计偏差；离线数据差时提升有限。

### 2.4 IQL（arXiv:2110.06169）

- 全称：*Offline Reinforcement Learning with Implicit Q-Learning*，ICLR 2022。
- 核心：expectile regression 学 V，不直接 query OOD 动作；actor 用 advantage-weighted regression。
- 适合：纯离线/数据覆盖窄；d3rlpy 已 smoke。
- 风险：在线微调时需要额外处理 Q 校准/探索；不如 Cal-QL 专门为 fine-tuning 设计。

## 3. 方法对比（IVFC 视角）

| 方法 | 离线预训练 | 在线微调 | 主要优点 | 主要风险 |
|---|---|---|---|---|
| Cal-QL | 是 | 是（推荐） | 校准保守 Q，fine-tune 快 | 仍需行为策略估计；数据覆盖窄 |
| RLPD | 可选 | 是 | 离线+在线混合简单有效 | 计算贵；比例/UTD 要调 |
| AWAC | 是 | 是 | 简单、保守 | 提升有限；advantage 偏差 |
| IQL | 是 | 需改造 | 纯离线稳、d3rlpy 成熟 | 在线 fine-tune 不是主设计 |

## 4. Mock CPU smoke：Cal-QL 离线 → 在线

目录：`experiments/rl_algorithms/offline_to_online_calql_mock/`

两种数据，同一套 Cal-QL 离线→在线流程：

- `base_noise`：strong base + 70% 零 residual / 30% 高斯 residual，30 episodes；约 4.8k transitions。
- `expert`：strong PPO α=.15 专家（50k，seed0/1 eval 93.8/93.3）+ 70% 专家动作 / 30% 专家+噪声（σ=.1），30 episodes；seed0 5,123 / seed1 5,135 transitions。
- 离线：Cal-QL 3,000 步；在线：`fit_online` 5,000 步，保留离线 replay buffer，`NormalNoise(std=.1)`；评估 10 episodes。
- `base_noise` 另有从零在线 5,000 步对照；`expert` 跳过 scratch。
- 2 seeds（0/1）；合成 mock，不是性能 benchmark。

| 数据/模式 | seed 0 | seed 1 | mean |
|---|---:|---:|---:|
| base+噪声 offline 3k | 80.4 | 79.8 | **80.1** |
| base+噪声 offline→online 5k | 81.0 | 80.5 | **80.8** |
| base+噪声 online scratch 5k | 79.0 | 77.9 | **78.5** |
| expert PPO 参考 | 93.8 | 93.3 | **93.6** |
| expert offline 3k | 92.0 | 91.5 | **91.8** |
| expert offline→online 5k | 93.0 | 92.7 | **92.9** |

- 所有模式 arrival 10/10、off-road 0；reward 差异只反映控制质量。
- 注意：专家参考 93.6 是**生成数据同一 seed 的 PPO 评估**，不是独立 5-seed 均值（历史 5-seed 为 92.1）；不能把 93.6 当成严格上限。

**结论：**

1. **离线数据质量是主因**：expert 数据 offline 91.8、online 92.9，接近 PPO 93.6；base+噪声数据只有 80.1/80.8（≈base）。
2. d3rlpy Cal-QL 的 `fit` → `fit_online` 链路可用；离线 buffer 可保留并继续追加在线 transition；expert 在线 5k 再 +1.1。
3. base+噪声的 scratch online 只有 78.5；Cal-QL 不是“短时间在线就能超过 PPO”的免费替代。
4. 所有模式 arrival 10/10、off-road 0；mock 太简单，不能当安全结论。
5. 2 seeds、约 5k transitions、5k online updates；专家是 PPO 合成数据，不是 r16；不能外推 CARLA。

## 5. 对 IVFC 的建议

1. **离线数据质量优先**：r16 专家数据比 base+噪声更有价值；先做数据清洗/覆盖统计，再谈算法。
2. **保留离线 buffer**：Cal-QL/RLPD 在线阶段继续混合离线数据，避免遗忘；采样比例要记录。
3. **分开评估**：offline-only、offline→online、online-scratch 三条线都要报告；不要只报最终 online。
4. **在线步数要够**：本 smoke 5k 在线更新太短；真实 CARLA 需要更长窗口/更多并行。
5. **安全第一**：在线探索早期保留 SafetyMonitor/shield；先做低速/简单场景，再放开。
6. **不要先上 RLPD 高 UTD**：单卡 CARLA rollout 慢，先 Cal-QL/AWAC 小步验证；RLPD 的 ensemble/UTD 成本高。

## 6. 下一步

- 用 strong PPO 专家数据构造离线集，重复 Cal-QL → online smoke，看离线质量对 fine-tune 的影响；
- 加离线/在线采样比例（1:1、1:3）和 online 10k/20k 步；
- 若 d3rlpy 稳定，再考虑 RLPD 的混合采样实现；
- 真实 r16 数据可用后，先做离线 Q/动作一致性检查，再进 CARLA；仍 CPU-only。
