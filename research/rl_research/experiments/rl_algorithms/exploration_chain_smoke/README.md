# Exploration chain smoke（稀疏奖励 12 状态链，tabular Q-learning，3 seeds，CPU）

**不是 RND/ICM 实现，不是 benchmark，不是 IVFC/CARLA。** 验证稀疏奖励下探索实现细节（ε-greedy tie-break、count-based UCB bonus）对学习成功率的影响。

## 1. 设计

- 1D 链 12 状态 `s∈{0..11}`；2 动作 left/right（边界 clamp 原地）；起点 0，终点 11；到达终点 reward +1，其余 0；每 episode 最多 30 步；γ=.99。
- Tabular Q-learning：α=.3，ε-greedy ε=.1，500 episodes，3 seeds，CPU。
- 三种探索方式：
  1. **baseline**：ε-greedy + 确定性 tie-break（argmax 取 action 0=left）；
  2. **random_tie**：ε-greedy + 相等 Q 时随机选动作；
  3. **ucb_count**：动作选择 `argmax_a [Q(s,a) + β/√(1+N(s,a))]`，β=.5（Q 仍按真实 reward 更新，eval 用纯 greedy Q）。
- Checkpoint ep 25/50/100/200/500 评估：从状态 0 执行确定性 greedy 策略，30 步内是否到 goal。

## 2. 运行

```bash
cd /home/husky/IdeaProjects/ivfc2026/research/rl_research/experiments/rl_algorithms/exploration_chain_smoke
CUDA_VISIBLE_DEVICES="" \
  /home/husky/IdeaProjects/ivfc2026_data/envs/rl_research_envs/rl_smoke/bin/python run.py
```

日志：`run.log`。

## 3. 结果（3 seeds mean）

| 方法 | succ@25 | succ@50 | succ@100 | succ@200 | succ@500 |
|---|---:|---:|---:|---:|---:|
| baseline（确定性 tie） | 0.00 | 0.00 | 0.00 | 0.00 | **0.00** |
| random_tie | 0.00 | **1.00** | 1.00 | 1.00 | 1.00 |
| ucb_count (β=.5) | 0.00 | 0.00 | **1.00** | 1.00 | 1.00 |

- 3 seeds 每方法结果完全一致；全部 finite；总耗时 **0.48 s** CPU。
- baseline 的确定性 tie 总选 action 0（left，在状态 0 原地 self-loop），ε=.1 随机噪声几乎走不到 12 步外的 goal；**random_tie** 在 Q 相等时随机探索，50 ep 内全成功；**ucb_count** 100 ep 内全成功（tiny chain 上比 random_tie 慢，但不需要依赖 tie 随机性）。
- 只说明探索/tie-break 在稀疏奖励小 toy 上很关键；不代表 RND/ICM 或 IVFC 性能。

## 4. 不是什么 / 坑

- 不是 ICM/RND/pseudo-count 实现；UCB count 只用于 tabular action selection，Q target 未加 bonus；没有神经网络/连续动作/状态泛化。
- baseline 的失败部分是确定性 tie 在边界 self-loop 的病理实现，不代表 ε-greedy 普遍无效（多数实现会用 random tie 或修复边界）；恰好说明探索细节/乐观性会主导结果。
- 没有 r16 数据、没有 CARLA、没有 GPU。
