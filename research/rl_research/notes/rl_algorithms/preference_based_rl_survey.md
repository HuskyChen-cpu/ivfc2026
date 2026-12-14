# 偏好强化学习 / PbRL / RLHF-reward learning survey（2026-12-15 补充）

## 1. 为什么看这个

r16 缺可靠 reward/cost 标签；之前调研了 IRL（IQ-Learn/LS-IQ，从专家轨迹反推 reward）。另一条 reward learning 路线是 **preference-based RL (PbRL)**：不要求逐 step 人工 reward，而是让标注者/规则对**两段轨迹（或 segment）**做二选一偏好，再学 reward model 并用 RL 优化。RLHF（LLM 对齐）与 DPO 系列也属于偏好数据驱动的奖励/策略学习。本文梳理 PbRL/RLHF 的关键算法、理论/偏差/工程边界及 IVFC 适用性。

## 2. 基本形式

- 数据：偏好对 `(σ_1, σ_2, y)`，其中 σ 为轨迹段，y=1 表示 σ_1 被偏好（或 y=0 反向；平局/不可比另处理）。
- 常用 **Bradley-Terry 模型**：把 segment 总奖励 `R(σ) = Σ_t r(s_t,a_t)` 映射为概率

```text
P(σ_1 ≻ σ_2) = exp(R(σ_1)) / (exp(R(σ_1)) + exp(R(σ_2)))
             = sigmoid(R(σ_1) - R(σ_2))
```

- 训练 reward model `R_ψ` 的损失（二分类 cross-entropy / BT NLL）：

```text
L(ψ) = -E[(log σ(R_ψ(σ_1)-R_ψ(σ_2)))^y · (log σ(R_ψ(σ_2)-R_ψ(σ_1)))^(1-y)]
```

- 之后用 `R_ψ` 当作 reward 做 RL（在线/离线/交互式），或直接把偏好用于策略优化（DPO/IPL）。

## 3. 主要方法与论文

### 3.1 经典 PbRL（在线）

| 方法 | 论文 | 核心 |
|---|---|---|
| **Deep RL from Human Preferences** | Christiano, Leike, Brown, Martic, Legg, Amodei, **NeurIPS 2017**，arXiv:1706.03741 | 人类比较两条**轨迹片段**（非单步动作），用 BT 模型训练 reward model，RL 学习 policy；主动选不确定的 query；在 Atari/MuJoCo 上用约千次 human comparisons 学出行为；后续 PbRL 基础 |
| **PEBBLE** | Lee, Smith, Abbeel, **ICML 2021**，arXiv:2106.05091 | 交互式 off-policy PbRL：主动查询 teacher 对两段 clips 的偏好；reward model 更新后**重标注 replay buffer 里所有历史经验**；用无监督探索预训练提高 feedback 利用率；在 locomotion/操作上减少查询；可实时 human feedback 防止 reward exploitation |
| **Active/preference query 研究** | APReL 等（arXiv:2108.07259 等） | 主动 query 选择、偏好奖励学习库；query 效率是 PbRL 核心问题 |

### 3.2 离线偏好 RL / 无显式 reward model

| 方法 | 论文 | 核心 |
|---|---|---|
| **IPL: Inverse Preference Learning** | Hejna & Sadigh，**NeurIPS 2023**，arXiv:2305.15363 | 离线 preference-based RL，**不学显式 reward function**；对固定策略 Q 函数编码 reward 信息（reward 与 Q 可互换），直接用偏好数据学习 Q；参数更少，连续控制/机器人 benchmark 与复杂 transformer/non-Markov reward 方法相当 |
| **DPO: Direct Preference Optimization** | Rafailov et al., **NeurIPS 2023**，arXiv:2305.18290 | 将 RLHF 的 KL-正则最优策略与 reward model 重参数化，直接在偏好对上优化 policy（vs reference policy 的 log-ratio），无需显式 reward model/RL 循环；主要用于 LLM 对齐，但形式上是离线偏好策略优化 |
| **IPO** | Azar et al., 2023，arXiv:2310.12036 | 对偏好学习的一般理论范式（identity preference optimization），处理 DPO 在确定性偏好/过拟合上的问题；离线偏好优化 |
| **RLHF pipeline（背景）** | Ouyang et al., NeurIPS 2022，arXiv:2203.02155（InstructGPT） | SFT → pairwise preference reward model → PPO with KL penalty；经典 RLHF 流程，可视为 PbRL 在语言模型上的大规模实例 |

## 4. 关键问题 / 理论边界

1. **reward 可辨识性**：偏好只确定 reward 的**单调变换/排序**（BT 下 reward 差决定 log-odds），绝对尺度/偏置不可辨识；不同标注者/温度 β 会改变 reward 强度。
2. **标注噪声**：随机/对称噪声一般会衰减 learned reward 尺度、可能降低排序；**系统性 bias**（总偏好某种特征如 comfort、速度慢、保守）会直接把 reward model 学偏；偏好数据无法告诉模型“未出现的失败/碰撞”更重要（没有负样本/失败数据就没有 cost 信息）。
3. **reward hacking / overoptimization**：策略可能利用 reward model 的 OOD 区域/特征漏洞；需要奖励模型集成、KL/行为正则、主动查询、OOD 检测、真实验证（PPO 对 RM 的过优化在 RLHF 文献中很常见）。
4. **query 成本与在线/离线**：Christiano/PEBBLE 在线交互可主动选 query，但需要环境交互/人类时间；离线偏好 RL（IPL/DPO/IPL-like）只需固定数据集，但依赖离线覆盖与动作数据。
5. **non-Markov/segment 长度**：轨迹级偏好奖励模型可能用 segment 累计 reward；不对称/非传递偏好需特殊处理；长时程 credit assignment 难。
6. **与 IRL 的关系**：IRL 假设 expert 轨迹接近最优；PbRL 假设成对偏好可靠；两者都不能凭空造出缺失的安全/失败数据。与 hand-designed reward 相比，偏好学习可捕捉难以写出的舒适/风格偏好，但更容易受标注偏差影响。

## 5. 对 IVFC 的适用性

**潜在用途**

1. **舒适性/风格偏好**：brake/comfort 线发现 scalar decel penalty 无效、max decel/jerk/stop-window 是尾部指标；可让人/规则对两段刹车/变道轨迹做 pairwise 偏好，学 reward model 捕捉“平顺/不突兀/可信”的偏好，再作为离线/在线 reward 辅助（类似 PEBBLE 用反馈防止 reward exploitation）。
2. **减少 reward 手调**：IVFC 的 reward 由 progress/lane/comfort/shift 多项组成；偏好模型可帮助校验或校准这些项（类似 IRL 诊断用途）。
3. **离线偏好 RL（IPL/DPO-style）**：若 r16 有动作/轨迹段与偏好标签，可绕过显式 reward model；但 r16 当前既无偏好标签也缺原始控制动作。
4. **主动查询/RLHF 参考**：如果未来有人工标注预算，PEBBLE 式主动 query + reward model relabel 比随机 query 更省；但每轮偏好都需要保存 segment/特征。

**阻塞 / 风险**

1. **没有偏好数据**：r16 只有轨迹/特征、无 pairwise preference；需要设计 query 流程（人类或规则 oracle）并评估标注者一致性；用规则/控制器生成合成偏好可能只是把现有控制器 bias 编码成 reward（本地 smoke 已显示 20% comfort bias 会把 comfort 权重 .4→.81，regret 升 20×）。
2. **r16 缺动作/环境**：在线 PbRL 需要 rollout/环境交互（CARLA/GPU）；离线偏好 RL 仍需动作标签或轨迹数据；r16 动作只能代理反推。
3. **安全/失败数据缺失**：偏好数据通常只覆盖专家/正常工况，无法学到 collision/off-road 等罕见负事件；安全 cost 仍必须有 failure 数据 + 显式 cost/critic + shield；PbRL 不能替代 cost 标签审计。
4. **reward hacking/biased annotator**：偏好是主观的，可能偏向极慢/过度保守，损害通行效率；需要同时看 success/arrival/progress、max decel/p95/jerk、shield intervention 的 Pareto；偏好 reward model 要做留出/交叉验证/集成/对抗扰动测试。
5. **算法/许可/规模**：PEBBLE/Christiano 的代码/环境依赖复杂；DPO/IPO 主要 LLM 域；IPL 是离线 PbRL 但少 control 生态；本线只做 toy reward-model smoke，未训练策略。
6. **第一版不需要**：IVFC 当前 mock 已有手工 reward 且 strong PPO 92.28；PbRL 是 reward 设计/舒适偏好 **P3** 研究候选，不是第一版默认；在 CARLA/真实数据上收集偏好成本高且安全风险大。

**结论（P3）**：偏好学习是 IRL 之外处理“reward 难写/难标注”的有力工具，特别适合未来优化**舒适性/风格**而非替代物理安全标签；当前被无偏好数据、无动作、无 failure/cost 标签、无 CARLA 环境阻塞。若试：先在 mock 上合成成对轨迹，比较 BT reward model vs 手工 reward 的排序/闭环表现，并显式注入 bias/noise 做鲁棒性测试。

## 6. 本地 CPU smoke

`experiments/rl_algorithms/preference_reward_model_smoke/`：合成 segment 特征 `[progress, comfort, safety, smoothness]`（4 维，N(0.5,0.2²)），隐藏 reward 权重 `[1.0,0.4,0.8,0.3]`；3000 训练偏好对（BT β=8），MLP reward model（4→64→64→1，BCE，800 步，batch 256），3 seeds。三种标注：clean / symmetric_flip0.2（20% 随机翻转）/ comfort_bias0.2（20% 查询只按 comfort 更高偏好）。**合成数据，非官方/非 PbRL 策略 benchmark/非 IVFC。**

3 seeds mean：

| 标注模式 | pair acc | reward Pearson | reward Spearman | best-of-10 regret | 线性 probe 权重（归一化） |
|---|---:|---:|---:|---:|---|
| clean | 0.998 | 0.999 | 0.999 | 0.0006 | [1.00, 0.41, 0.83, 0.31] |
| symmetric_flip0.2 | 0.983 | 0.994 | 0.995 | 0.0018 | [1.00, 0.40, 0.81, 0.28] |
| comfort_bias0.2 | 0.934 | 0.966 | 0.964 | 0.0130 | [1.00, **0.81**, 0.81, 0.29] |

- clean 恢复真实特征权重 `[1,.4,.8,.3]`；对称 flip 20% 主要衰减 reward 尺度（probe 权重整体缩小、比例不变），Pearson 仍 .994、regret 仅 .0018；**comfort bias 20% 把 comfort 权重从 .40 拉到 .81，regret 升到 .013（~22×）**。
- 全部 finite；9 次训练共 **4.24 s** CPU；详见 `experiments/rl_algorithms/preference_reward_model_smoke/README.md`。

## 7. 参考

- Christiano et al., *Deep Reinforcement Learning from Human Preferences*, NeurIPS 2017, https://arxiv.org/abs/1706.03741
- Lee, Smith, Abbeel, *PEBBLE: Feedback-Efficient Interactive Reinforcement Learning via Relabeling Experience and Unsupervised Pre-training*, ICML 2021, https://arxiv.org/abs/2106.05091
- Hejna, Sadigh, *Inverse Preference Learning: Preference-based RL without a Reward Function*, NeurIPS 2023, https://arxiv.org/abs/2305.15363
- Rafailov et al., *Direct Preference Optimization: Your Language Model is Secretly a Reward Model*, NeurIPS 2023, https://arxiv.org/abs/2305.18290
- Azar et al., *A General Theoretical Paradigm to Understand Learning from Human Preferences* (IPO), 2023, https://arxiv.org/abs/2310.12036
- Ouyang et al., *Training language models to follow instructions with human feedback* (InstructGPT), NeurIPS 2022, https://arxiv.org/abs/2203.02155
- APReL: https://arxiv.org/abs/2108.07259 （active preference-based reward learning library）
- 本线相关：`inverse_rl_reward_learning_survey.md`（IRL/IQ-Learn/LS-IQ）、`offline_safe_rl_survey.md`（cost CVaR/Pareto）、`experiments/rl_algorithms/brake_task_adaptive_prior_mock/README.md`（scalar penalty 负结果/尾部舒适性）
