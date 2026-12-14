# Tianshou 2.1 BCQ smoke（random Pendulum）

**目的**：补齐 Tianshou 离线算法覆盖，验证 **continuous BCQ** 的 `buffer → BCQ(VAE + perturbation + double critic) → OfflineTrainer → predict` 链路。  
**不是性能测试**：随机策略数据、1k updates、没有有意义的 reward。

## 1. 设计

- 环境：`Pendulum-v1`（连续动作，动作范围 [-2,2]）；
- 数据：`RandomPolicy` + `Collector` 采 **5,000 transitions** 进 `VectorReplayBuffer`；
- 网络：
  - perturbation：MLP(3+1→64→1)，`Perturbation(max_action=2.0, phi=.05)`；
  - critic：`ContinuousCritic`（double Q）；
  - VAE：encoder MLP(4→32→32)，decoder MLP(3+2→32→32→1)，latent_dim=2，`max_action=2.0`；
- `BCQPolicy` + `BCQ(gamma=.99, tau=.005, lmbda=.75, num_sampled_action=10)`；
- `OfflineTrainerParams(max_epochs=2, epoch_num_steps=500, batch_size=64)` → 1,000 updates；
- 预测前 8 个 obs 的动作，检查 shape/finite。

## 2. 运行

```bash
cd experiments/rl_algorithms/smoke_tianshou_bcq_pendulum
../../../envs/rl_tianshou/bin/python run.py
```

日志：`run.log`。

## 3. 结果（2026-12-11，CPU）

```text
dataset transitions=5000
SMOKE_RESULT algo=BCQ env=Pendulum-v1 transitions=5000 updates=1000
pred_shape=(8,) pred_finite=True best_reward=0.0 wall_s=8.3
```

- 训练/预测链路通过，8.3 s；
- `best_reward=0.0` 是因为没有 test collector/评估，**不是性能**；
- BCQ 的 `compute_action` 在 algorithm 层不存在，必须用 `algorithm.policy.compute_action(obs)`；第一次尝试因此报 `AttributeError`，已修复。

## 4. 坑 / 注意

1. **BCQ API 与 CQL 不同**：Tianshou 2.1 的 `BCQ` 没有 `compute_action`；用 `algorithm.policy.compute_action`。
2. **随机数据**：没有专家覆盖，Q/VAE 学不到有意义的行为；只验证链路。
3. **没有 test collector**：`best_reward=0.0` 没有意义，不要记录为效果。
4. **CRR 是 discrete**：当前 Tianshou 2.1 只有 `DiscreteCRR`，连续 CRR 不在这个版本；本次只覆盖 continuous BCQ。
5. BCQ 的 VAE/perturbation/critic 结构比 CQL/TD3+BC 复杂，CPU 8.3 s 只是 1k updates 的链路值；正式实验要重新调参。

## 5. 对 IVFC 的意义

- Tianshou 的 continuous BCQ 可以跑通；如果以后需要 batch-constrained 离线 Q/候选重排，多一个实现选择。
- 但 IVFC 第一版仍优先 d3rlpy IQL/CQL（API 更直接、r16 链路已跑通）；Tianshou BCQ 仅作备选/交叉验证。
- 不接 CARLA、不占 GPU。

## 6. 下一步

- 若需要：补 Tianshou `DiscreteBCQ`/`DiscreteCRR` 的 CartPole 离线 smoke；
- 或在真实 r16 上继续 d3rlpy IQL/CQL/Cal-QL；
- 仍 CPU-only，不接 CARLA。
