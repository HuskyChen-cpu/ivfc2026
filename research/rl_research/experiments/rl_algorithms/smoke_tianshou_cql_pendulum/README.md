# Tianshou 2.1 Continuous CQL CPU smoke（Pendulum）

**目的**：验证 Tianshou 2.1 的**连续动作**离线 CQL 链路：`Collector → VectorReplayBuffer → CQL(SACPolicy) → OfflineTrainer`。  
**不是 benchmark**：随机/未训练策略采的数据、1k 更新、无 test collector；`best_reward=0.0` 不是性能。

## 1. 环境 / 配置

- `envs/rl_tianshou`：Python 3.12.16 / torch 2.8.0+cpu / tianshou 2.1.0
- 算法：`CQL` + `SACPolicy` + `ContinuousActorProbabilistic` + `ContinuousCritic`
- 数据：`Collector` 在 Pendulum-v1 上采 5,000 transitions
- 训练：2 epochs × 500 = 1,000 updates，batch 64，CPU
- `CQL` 默认 action bounds `[-1,1]`（Pendulum 实际 `[-2,2]`；与 Tianshou 测试一致，正式实验需确认 scaling）

## 2. 运行

```bash
cd experiments/rl_algorithms/smoke_tianshou_cql_pendulum
../../../envs/rl_tianshou/bin/python run.py
```

日志：`run.log`。

## 3. 结果（2026-12-11，CPU）

| 项 | 结果 |
|---|---|
| 数据 | 5,000 transitions |
| 更新 | 1,000 |
| 训练 | 正常结束，18.7 s |
| best_reward | 0.0（没有 test collector，不是性能） |

## 4. 坑

1. 连续 CQL 需要自己搭 `SACPolicy` + actor/critic/optimizer/alpha；比 d3rlpy `CQLConfig` 繁琐。
2. 数据仍要用 `Collector` 采进 `VectorReplayBuffer`，不要手工拼 Batch。
3. `CQL` 默认 `min_action=-1, max_action=1`；Pendulum 是 `[-2,2]`。本 smoke 按 Tianshou 测试默认跑通，但正式实验要确认 action scaling/bounds。
4. 没有 test collector，`best_reward=0.0` 无意义。
5. 18.7 s 只是 1k 更新；真实 r16 数据要重新标定 batch/epoch。

## 5. 对 IVFC 的意义

- Tianshou 的连续 CQL 路径可用，但 API 成本明显高于 d3rlpy；**离线首选仍是 d3rlpy**。
- 若需要 Tianshou 的模块化/离线 trainer，可作为第二实现做交叉验证。
- 对 IVFC：连续 3 维控制仍优先 d3rlpy CQL/IQL；Tianshou 适合验证 buffer/terminal 语义。

## 6. 下一步

- 用 Tianshou TD3+BC 做连续对照；
- 在 r16 近似转移上先跑 d3rlpy，Tianshou 只做交叉检查；
- 仍不接 CARLA、不占 GPU。
