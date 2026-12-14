# d3rlpy offline suite smoke：BC / AWAC / CQL / Cal-QL

**目的**：在已有 d3rlpy IQL/TD3+BC smoke 之外，补齐 **BC、AWAC、CQL、Cal-QL** 的离线数据 → `fit` → `predict` → `save/load` 链路验证。  
**不是 benchmark**：随机 Pendulum 数据、1,000 更新、无超参调优；loss 数值不可跨算法比较。

## 1. 环境

- `envs/rl_offline`：Python 3.10.22 / torch 2.8.0+cpu / d3rlpy 2.8.1 / gymnasium 1.0.0
- 数据：随机策略 Pendulum-v1，30 episodes / 6,000 transitions
- 动作：1 维连续，显式 `ActionSpace.CONTINUOUS`

## 2. 运行

```bash
cd experiments/rl_algorithms/smoke_d3rlpy_offline_suite
../../../envs/rl_offline/bin/python run.py
```

日志：`run.log`。

## 3. 结果（2026-12-11，CPU）

| 算法 | 预测形状 | 预测有限 | history 有限 | save/load | 耗时 | 最后 loss |
|---|---|---:|---:|---:|---:|---|
| BC | (8,1) | 是 | 是 | 是 | 3.2 s | `loss=1.325` |
| AWAC | (8,1) | 是 | 是 | 是 | 6.5 s | `critic_loss=7.87`，`actor_loss=31393.8` |
| CQL | (8,1) | 是 | 是 | 是 | 35.2 s | `critic_loss=-55.17`，`conservative_loss=-68.03`，`alpha=0.924` |
| Cal-QL | (8,1) | 是 | 是 | 是 | 39.2 s | `critic_loss=-52.57`，`conservative_loss=-64.52`，`alpha=0.925` |

> AWAC 的 `actor_loss` 数值很大但有限；随机数据 + 1k 更新 + 默认超参，不能据此判断发散。CQL/Cal-QL 的负 critic/conservative loss 也是其目标函数形式（含保守项），不是“负损失=更好”。

## 4. 结论 / 坑

1. **d3rlpy 的离线套件可用**：BC/AWAC/CQL/Cal-QL 都能在 CPU 上完成数据加载、训练、预测、保存/加载。
2. **CQL/Cal-QL 明显更慢**：`n_action_samples=10` + 保守项，1k 更新约 35–39 s；IQL/TD3+BC 约 4–6 s。真实 r16 上要算预算。
3. **不要跨算法比较 loss**：BC/AWAC 的 actor loss、CQL 的保守项、Cal-QL 的校准项定义不同；只能看是否有限、是否能保存、是否能预测。
4. **AWAC 的 actor_loss 需要警惕**：默认 `lam=1.0`、随机数据、1k 更新下数值到 3e4；正式实验要检查 advantage/权重是否爆炸，必要时裁剪。
5. **Cal-QL 需要 offline-to-online 才有意义**：这里只验证离线段能跑，没有在线 fine-tune，不能评价校准效果。

## 5. 下一步

- 在 r16 近似转移上先跑 IQL/TD3+BC（便宜），再跑 CQL/Cal-QL（贵）；
- 对 AWAC 加 advantage 权重裁剪/学习率扫描；
- 记录每个算法的显存/时间预算，供 3090 串行排期；
- 仍不接 CARLA、不占 GPU。
