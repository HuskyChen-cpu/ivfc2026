# Tianshou 2.1 DiscreteCRR + DiscreteBCQ smoke（random CartPole）

**目的**：补齐 Tianshou 2.1 的离散离线算法覆盖，验证 `DiscreteCRR` 和 `DiscreteBCQ` 的 `buffer → OfflineTrainer → predict` 链路。  
**不是性能测试**：随机策略数据、1k updates、没有 test collector。

## 1. 设计

- 环境：`CartPole-v1`（离散动作 0/1）；
- 数据：`RandomPolicy` + `Collector` 采 **5,000 transitions** 进 `VectorReplayBuffer`；
- DiscreteCRR：
  - `DiscreteActor` + `DiscreteCritic` + `DiscreteActorPolicy`；
  - `gamma=.99, target_update_freq=320`；
  - `OfflineTrainerParams(max_epochs=2, epoch_num_steps=500, batch_size=64)` → 1,000 updates；
- DiscreteBCQ：
  - policy net + imitation net（`DiscreteActor`）；
  - `DiscreteBCQPolicy(unlikely_action_threshold=.6, eps_inference=.001)`；
  - `gamma=.99, n_step_return_horizon=3, target_update_freq=320, imitation_logits_penalty=.01`；
  - 1,000 updates；
- 预测前 8 个 obs，检查 shape/finite。

## 2. 运行

```bash
cd experiments/rl_algorithms/smoke_tianshou_discrete_crr_bcq_cartpole
../../../envs/rl_tianshou/bin/python run.py
```

日志：`run.log`。

## 3. 结果（2026-12-11，CPU）

```text
dataset transitions=5000
SMOKE_RESULT algo=DiscreteCRR env=CartPole-v1 transitions=5000 updates=1000
pred_shape=(8,) pred_finite=True wall_s=2.7
SMOKE_RESULT algo=DiscreteBCQ env=CartPole-v1 transitions=5000 updates=1000
pred_shape=(8,) pred_finite=True wall_s=1.4
SMOKE_DONE total_wall_s=8.3
```

- 两个算法都能训练/预测，pred finite；
- 总耗时 8.3 s（含数据采集）；DiscreteCRR 2.7 s、DiscreteBCQ 1.4 s；
- 随机数据 + 1k updates，**没有性能意义**。

## 4. 坑 / 注意

1. **DiscreteCritic 参数**：不是 `action_shape`，而是 `last_size=动作数`；第一次尝试因此报 `TypeError`。
2. **没有 test collector**：不报告 reward；这里只验证 predict finite。
3. **随机数据**：CartPole 随机策略覆盖有限，离线算法学不到有效策略。
4. **DiscreteBCQ API**：policy 需要 `model` + `imitator` 两个 `DiscreteActor`；不是 continuous BCQ 的 VAE 结构。
5. **CRR 只有 discrete**：Tianshou 2.1 没有 continuous CRR；continuous 离线仍是 d3rlpy IQL/CQL/BCQ。
6. 1k updates 远未收敛；不能据此比较 CRR/BCQ/CQL。

## 5. 对 IVFC 的意义

- Tianshou 的离散离线算法也能跑通，但 IVFC 的动作是连续 3 维（throttle/brake/steer），离散 CRR/BCQ 不是第一选择；
- 如果以后把动作 token 化（加速/左转/右转等），DiscreteBCQ/CRR 可作候选；当前仍优先连续 residual RL；
- 不接 CARLA、不占 GPU。

## 6. 下一步

- 若继续补覆盖：Tianshou `DiscreteCQL` 已经 smoke 过；可试 `BCQ` 的 save/load 或 `DiscreteBCQ` 在专家数据上的表现；
- 主路线仍是真实 r16 离线 IQL/CQL/Cal-QL + checkpoint/Q ranking；
- 仍 CPU-only，不接 CARLA。
