# d3rlpy Decision Transformer CPU smoke

**目的**：验证 d3rlpy 2.8.1 的 **Decision Transformer (DT)** 离线序列模型链路：`MDPDataset → fit → stateful wrapper predict → save/load`。  
**不是 benchmark**：随机 Pendulum 数据、500 更新、无调参；DT 在随机数据上不可能学到有效策略。

## 1. 环境 / 数据

- `envs/rl_offline`：Python 3.10.22 / torch 2.8.0+cpu / d3rlpy 2.8.1
- 数据：随机策略 Pendulum-v1，30 episodes / 6,000 transitions
- 模型：`DecisionTransformerConfig(context_size=20, max_timestep=1000, num_heads=4, num_layers=2, lr=1e-4)`
- 训练：500 更新（250/epoch）

## 2. 运行

```bash
cd experiments/rl_algorithms/smoke_d3rlpy_decision_transformer
../../../envs/rl_offline/bin/python run.py
```

日志：`run.log`。

## 3. 结果（2026-12-11，CPU）

| 项 | 结果 |
|---|---|
| 数据 | 6,000 transitions / 30 episodes |
| 训练 | 500 更新，loss 1.256 → 1.172 |
| 预测 | `as_stateful_wrapper(target_return=-500)` → shape `(1,)`，有限 |
| 保存/加载 | 通过，加载后预测有限 |
| 耗时 | 81.3 s |

> 只是链路验证；DT 的 loss 和随机数据没有策略含义。

## 4. 坑 / 注意

1. **不要直接 `algo.predict(obs)`**：DT 的 `predict` 需要 `TransformerInput` 序列；单步推理用 `algo.as_stateful_wrapper(target_return=...)`，再 `wrapper.predict(obs, reward)`。
2. **`fit()` 返回 None**：DT 的 `fit` 不返回 history（至少 2.8.1 如此），不能像 IQL/CQL 那样迭代 metrics；训练日志在 logger 里。
3. **target return 是超参**：`as_stateful_wrapper` 的 `target_return` 决定条件；IVFC 上要用数据里的 return-to-go 统计来选，不能拍脑袋。
4. **比 MLP 离线算法慢**：500 更新 77 s，CQL/Cal-QL 1k 更新 35–39 s；正式实验要算预算。
5. **随机数据无意义**：DT 需要带回报信息的轨迹；r16 只有专家轨迹、无奖励/return，直接训 DT 不可行（除非先构造 proxy reward）。

## 5. 对 IVFC 的意义

- DT 天然吃“轨迹序列”，和 IVFC 的 4 帧历史 + 6×2 traj + 20×2 route 结构契合；
- 但 DT 需要 **return-to-go**，r16 没有奖励/回报；必须先有 reward/progress 标注，才能把 DT 当作离线策略或轨迹重排器；
- 短期优先级低于 IQL/TD3+BC：DT 的工程/序列长度/推理状态管理更复杂，收益不确定。

## 6. 下一步

- 如果做 DT：先定义 return-to-go（progress/safety/comfort 的折扣和），再在按 case 划分的 r16 上跑小模型；
- 对比 DT vs IQL/TD3+BC 的离线指标与闭环行为；
- 仍不接 CARLA、不占 GPU。
