# Tianshou 2.1 TD3+BC CPU smoke（Pendulum）

**目的**：验证 Tianshou 2.1 的连续离线 **TD3+BC** 链路：`Collector → VectorReplayBuffer → TD3BC → OfflineTrainer`。  
**不是 benchmark**：随机/未训练策略数据、1k 更新、无 test collector；`best_reward=0.0` 不是性能。

## 1. 环境 / 配置

- `envs/rl_tianshou`：Python 3.12.16 / torch 2.8.0+cpu / tianshou 2.1.0
- 算法：`TD3BC` + `ContinuousDeterministicPolicy` + 双 `ContinuousCritic`
- 数据：`Collector` 在 Pendulum-v1 上采 5,000 transitions
- 训练：2 epochs × 500 = 1,000 updates，batch 64，CPU

## 2. 运行

```bash
cd experiments/rl_algorithms/smoke_tianshou_td3bc_pendulum
../../../envs/rl_tianshou/bin/python run.py
```

日志：`run.log`。

## 3. 结果（2026-12-11，CPU）

| 项 | 结果 |
|---|---|
| 数据 | 5,000 transitions |
| 更新 | 1,000 |
| 训练 | 正常结束，7.9 s |
| best_reward | 0.0（没有 test collector，不是性能） |

## 4. 坑

1. `ContinuousActorDeterministic(max_action=2.0)` 会触发 Tianshou 警告：`action_scaling/action_bound_method` 只适合无界 actor；正式实验要用 `unbounded=True`，或设 `action_scaling=False` + `action_bound_method=None`。
2. 数据仍必须用 `Collector` 采进 `VectorReplayBuffer`；手工 Batch 会破坏 n-step/episode 语义。
3. 没有 test collector，`best_reward=0.0` 无意义。
4. 7.9 s 只是 1k 更新；真实 r16 要重标 batch/epoch。

## 5. 对 IVFC 的意义

- Tianshou 的连续离线路径现在覆盖 **CQL + TD3+BC**；TD3+BC 最轻量（7.9 s/1k updates）。
- 但 d3rlpy 的 `CQLConfig`/`TD3PlusBCConfig` 更简单，**离线首选仍是 d3rlpy**。
- Tianshou 适合作为第二实现/交叉验证，尤其是检查 buffer/terminal 语义。
- 连续 3 维控制优先 d3rlpy TD3+BC/IQL。

## 6. 下一步

- 用 Tianshou TD3+BC 在真实 r16 近似转移上做小样本交叉检查（若数据可用）；
- 修正 actor 的 `unbounded/action_scaling` 配置后再测；
- 仍不接 CARLA、不占 GPU。
