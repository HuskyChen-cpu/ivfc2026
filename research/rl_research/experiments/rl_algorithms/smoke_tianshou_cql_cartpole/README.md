# Tianshou 2.1 DiscreteCQL CPU smoke

**目的**：验证 Tianshou 2.1 的**离线**路径：`VectorReplayBuffer → DiscreteCQL → OfflineTrainer`。  
**不是 benchmark**：随机策略数据、1k 更新、无有效评估；`best_reward=0.0` 是因为没有 test collector，不是算法效果。

## 1. 环境 / 配置

- `envs/rl_tianshou`：Python 3.12.16 / torch 2.8.0+cpu / tianshou 2.1.0 / gymnasium 0.29.1
- 算法：`DiscreteCQL` + `QRDQNPolicy` + `Net(num_atoms=200)`
- 数据：用 `Collector` 在 CartPole 上采 5,000 transitions（随机/未训练策略）
- 训练：2 epochs × 500 updates = 1,000 updates，batch 64，CPU

## 2. 运行

```bash
cd experiments/rl_algorithms/smoke_tianshou_cql_cartpole
../../../envs/rl_tianshou/bin/python run.py
```

日志：`run.log`。

## 3. 结果（2026-12-11，CPU）

| 项 | 结果 |
|---|---|
| 数据 | 5,000 transitions |
| 更新 | 1,000 |
| 训练 | 正常结束，13.3 s |
| best_reward | 0.0（**没有 test collector，不是性能**） |

## 4. 坑

1. **不要手工往 `ReplayBuffer` 塞单步 Batch**：容易触发 n-step 索引 shape 错误（`all input arrays must have the same shape`）。
2. 用 Tianshou 的 `Collector` 采数据进 `VectorReplayBuffer`，n-step/episode 字段才正确。
3. `collector.collect(...)` 前需要 `reset` 或 `reset_before_collect=True`。
4. 本 smoke 只验证 **discrete** CQL；连续 CQL（`SACPolicy` + `CQL`）未验证。
5. 没有 test collector，`best_reward=0.0` 不代表算法失败/成功。

## 5. 对 IVFC 的意义

- Tianshou 离线路径可用，但 API 比 d3rlpy 繁琐；d3rlpy 仍是离线首选。
- 如果以后要把 **decision token** 当离散动作做离线 CQL，Tianshou `DiscreteCQL` 是一个参考实现；连续 3 维控制仍优先 d3rlpy CQL/IQL。
- 数据构造最好是 Collector/标准 buffer，不要手工拼 Batch。

## 6. 下一步

- 连续 CQL（Pendulum）smoke；或 Tianshou TD3+BC；
- 用真实 r16 转移前，先确保 buffer 的 episode/terminal 语义正确；
- 仍不接 CARLA、不占 GPU。
