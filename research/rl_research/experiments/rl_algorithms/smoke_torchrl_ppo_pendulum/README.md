# TorchRL PPO CPU smoke（Pendulum-v1）

**目的**：验证 TorchRL 0.14 的 `GymEnv → Collector → ClipPPOLoss → PPOTrainer` 链路能否在 CPU 跑通。  
**不是 benchmark**：20k/100k frames 远未收敛，且没有调 PPO 超参；数值不能说明 TorchRL 或 PPO 的好坏。

## 1. 环境

- venv：`envs/rl_torchrl`
- Python 3.10.22
- torch 2.8.0+cpu
- torchrl 0.14.1
- tensordict 0.14.3
- gymnasium 0.29.1
- 完整依赖：`experiments/rl_algorithms/rl_torchrl.requirements.txt`

> TorchRL 0.15 要求 torch>=2.11.0a0，与当前 CPU torch 2.8 不兼容；这里固定 0.14.1（要求 torch>=2.1）。

## 2. 脚本

`run.py`：

```text
GymEnv("Pendulum-v1")
  → MLP + NormalParamExtractor → ProbabilisticActor(TanhNormal)
  → ValueOperator critic
  → ClipPPOLoss
  → Collector(frames_per_batch=1024)
  → PPOTrainer(optim_steps_per_batch=4)
```

关键点：

- `ProbabilisticActor` 必须设置 `return_log_prob=True, log_prob_key="action_log_prob"`，否则 `ClipPPOLoss` 报 `KeyError: action_log_prob`。
- `Collector` 的 `total_frames` 最好能被 `frames_per_batch` 整除，否则会多采一段并 warning。
- `PPOTrainer` 在 0.14 仍是 experimental/prototype，API 会变。

## 3. 结果（2026-12-11，CPU）

| 设置 | frames | eval return（3 episodes） | 耗时 | 日志 |
|---|---:|---:|---:|---|
| 默认 | 20,480 | -1237.9 ± 69.2 | 14.4 s | `run.log` |
| 默认 | 102,400 | -1038.5 ± 121.0 | 75.5 s | `run_100k.log` |
| 2048/10 步 | 102,400 | -1148.3 ± 64.1 | 76.2 s | `run_100k_tuned.log` |

Pendulum 的 return 范围大致 -1200（随机）到 0（最优）；以上都接近随机，说明**链路跑通但没有学到有效策略**。

## 4. 结论 / 坑

1. **框架链路可用**：GymEnv、Collector、ClipPPOLoss、PPOTrainer 都能在 CPU 跑完，数据/梯度/优化器没有崩溃。
2. **默认配置不学习**：100k frames 仍接近随机；可能是 PPO 超参、GAE/advantage normalization、TanhNormal 参数化或 trainer 默认值的问题，未继续调。
3. **不能据此评价 TorchRL**：TorchRL 的 SOTA 示例有自己的配置；本 smoke 只验证 API。
4. **对 IVFC 的优先级低**：TorchRL 的 TensorDict/Collector/ReplayBuffer 很适合多模态，但学习曲线和调试成本高；第一版仍用 SB3。

## 5. 复现

```bash
cd experiments/rl_algorithms/smoke_torchrl_ppo_pendulum
../../../envs/rl_torchrl/bin/python run.py
TOTAL_FRAMES=102400 ../../../envs/rl_torchrl/bin/python run.py
TOTAL_FRAMES=102400 FRAMES_PER_BATCH=2048 OPTIM_STEPS=10 ../../../envs/rl_torchrl/bin/python run.py
```

## 6. 下一步

- 若继续 TorchRL：用官方 SOTA 配置跑 PPO/SAC，或改用 `SACTrainer` 在 Pendulum 上验证学习；
- 对 IVFC：暂不把 TorchRL 作为第一版训练栈，保留为多模态/离线统一栈的候选；
- 仍不接 CARLA、不占 GPU。
