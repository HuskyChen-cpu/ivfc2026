# IQ-Learn gridworld smoke（tabular，CPU）

**不是官方 IQ-Learn 代码，不是 IVFC/CARLA，不是 benchmark。** 在 5×5 网格世界上按论文 Eq. (12) 实现 tabular 离线 IQ-Learn，验证：

1. loss/梯度链路与策略抽取可跑通；
2. 隐式 reward `r_hat(s,a,s') = Q(s,a) - γ V(s')` 是否能排序真实 reward（进入/停留在 goal）。

## 1. 设计

- 5×5 网格（25 状态）× 4 动作（上/下/左/右，越界原地）；goal 在右下角 (4,4)。
- 真实 reward：`r(s,a)=1` 当且仅当 `s' == goal`（进入或停留在 goal），否则 0；γ=.95。
- 专家数据：从随机起点、按价值迭代最优策略走 12 步 × 400 episodes；两种数据：
  - `clean`：完全最优策略（eps=0）；
  - `noisy_eps0.1`：10% 随机动作（更接近非完美专家/控制器）。
- 离线 IQ-Learn（论文 Eq. 12）：tabular Q (25×4)，`V(s)=logsumexp_a Q(s,a)`，Adam lr=.03，2000 步全批量：
  `min_Q -E[Q(s,a) - V(s)] + 1/(4α)·E[(Q(s,a) - γ V(s'))²]`
  α ∈ {0.5, 1.0, 5.0}，3 seeds。
- 评估：
  - 从 24 个非 goal 状态 greedy 执行 Q 策略，20 步内到 goal 成功率；BC（经验条件动作众数）作对照；
  - `r_hat` 与真实 reward 的 Pearson 相关、AUC（正/负样本排序）、`goal_gap = mean r_hat(r=1) - mean r_hat(r=0)`。

## 2. 运行

```bash
cd /home/husky/IdeaProjects/ivfc2026/research/rl_research/experiments/rl_algorithms/iqlearn_gridworld_smoke
CUDA_VISIBLE_DEVICES="" \
  /home/husky/IdeaProjects/ivfc2026_data/envs/rl_research_envs/rl_smoke/bin/python run.py
```

日志：`run.log`；全程 CPU，18 次训练合计约 11 s。

## 3. 结果（3 seeds mean）

| 数据 | alpha | BC success | IQ success | avg steps | reward Pearson | reward AUC | goal_gap | loss |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| clean | 0.5 | 1.000 | 1.000 | 4.17 | 0.840 | 0.993 | 0.106 | 0.0085 |
| clean | 1.0 | 1.000 | 1.000 | 4.17 | 0.840 | 0.993 | 0.127 | 0.0059 |
| clean | 5.0 | 1.000 | 1.000 | 4.17 | 0.838 | 0.987 | 0.155 | 0.0023 |
| noisy eps=0.1 | 0.5 | 1.000 | 1.000 | 4.17 | 0.309 | 0.836 | 0.379 | 0.5896 |
| noisy eps=0.1 | 1.0 | 1.000 | 1.000 | 4.17 | 0.309 | 0.836 | 0.431 | 0.4915 |
| noisy eps=0.1 | 5.0 | 1.000 | 1.000 | 4.17 | 0.295 | 0.832 | 0.490 | 0.3820 |

## 4. 结论

1. 离线 IQ-Learn 链路可跑通：全部 finite；从 Q 抽取的 greedy 策略在 clean/noisy、所有 alpha 下都 24/24 到 goal（avg 4.17 步）。
2. 隐式 reward 对真实“goal 转移”奖励有正排序能力：clean Pearson .84 / AUC .99；noisy eps=.1 降到 Pearson ~.30 / AUC ~.83，但 goal 转移仍显著高于其他转移（gap +0.38–0.49）。
3. **不是免费 reward 恢复**：奖励绝对尺度/偏置随 alpha 变（只关心排序）；noisy expert 显著拉低 Pearson；BC 在这个小网格上也 100% success，不能说明 IQ-Learn 优于 BC；只有“额外给出 transition reward 排序”是 IQ-Learn 的增量。
4. 论文 Eq. 12 的离线目标本身等价于 zero-reward 的 CQL 形式（论文 §5.3 也指出），所以它是“从专家占用中隐式恢复 reward + 模仿”，不是有监督 reward 标注。

## 5. 坑 / 注意

1. **不是官方实现**；官方 `Div99/IQ-Learn`（现 `Div-Infinity/IQ-Learn`）是 **research-only license**（商业使用/再分发需 Stanford 许可，且涉及专利声明）；本 smoke 仅按论文公式独立实现 tabular 版，没有复制官方代码。
2. 没有 goal-conditioned relabeling、没有连续动作 SAC actor、没有 target Q、没有真实观测特征；只是 5×5 tabular 玩具。
3. `r_hat` 有任意加性/尺度自由度；Pearson 在 noisy 数据低不代表排序差，AUC/gap 更直接。
4. 专家数据 `noisy eps=.1` 会让 loss 停在 ~0.4–0.6（未到 0），说明目标与噪声专家分布不完全一致；不要把它当收敛曲线。
5. 网格只有 25 状态且每状态基本都被覆盖；不能外推高维/稀疏覆盖/未知动作的 r16。
