# r16 synthetic offline BCQ / CRR smoke

**重要：合成数据、proxy 动作/奖励，没有真实 r16。**  
目的：在已有 IQL/TD3+BC/CQL/Cal-QL 之外，补 d3rlpy 的 **BCQ / CRR** 在 r16-like 数据上的 case-level val 链路。**不是离线效果 benchmark。**

## 1. 设计

- 数据/split 同 `r16_offline_val_smoke`：20 cases，16 train / 4 val（944 / 236），val cases S9/S10/S12/S14；
- state 53 / action 3（proxy，brake 恒 0、steer 窄）；
- BCQ：`batch=128, gamma=.99, n_action_samples=10, action_flexibility=.05, lam=.75`；
- CRR：`batch=128, gamma=.99, beta=1.0, n_action_samples=4, advantage_type=mean, weight_type=exp`；
- 每个算法 2k/5k 步，固定 seed 0；
- 指标：train/val action MSE/MAE；没有闭环评估。

## 2. 运行

```bash
cd experiments/rl_algorithms/r16_offline_bcq_crr_smoke
../../../envs/rl_offline/bin/python run.py
```

日志：`run.log`。

## 3. 结果（2026-12-12，CPU）

| algo | steps | train MSE | val MSE | val MAE | wall |
|---|---:|---:|---:|---:|---:|
| BCQ | 2,000 | 0.00250 | 0.00249 | 0.04821 | 19.6 s |
| BCQ | 5,000 | 0.00217 | 0.00220 | 0.04659 | 46.9 s |
| CRR | 2,000 | 0.72464 | 0.73451 | 0.71133 | 8.3 s |
| CRR | 5,000 | 0.00597 | 0.00434 | 0.04063 | 19.4 s |

总耗时 94.3 s。

**结论：**

1. BCQ 在 2k/5k 都稳定，val MSE .0025→.0022；比之前 IQL/CQL/Cal-QL 的 best val（.00009–.00104）差，但只是单 seed/合成 proxy，不能排序。
2. CRR 2k 严重未收敛（val .735），5k 才到 .00434；再次说明**训练步数/早停很关键**。
3. BCQ/CRR 都是随机动作采样（VAE/CWP），action MSE 有采样噪声；这里只验证链路。
4. 没有真实 r16、没有碰撞标签；不能宣称 BCQ/CRR 在 IVFC 有效。
5. 与 Tianshou 的 BCQ/CRR smoke 不同：这里是 d3rlpy + r16-like 53 维状态 + 3 维连续动作。

## 4. 坑 / 注意

1. CRR 2k 没收敛，不能只看短训练；5k 才可用。
2. BCQ `n_action_samples=10` 和 CRR `n_action_samples=4` 都是 smoke 设置，正式实验要扫。
3. 动作退化（brake 恒 0、steer 窄），真实 r16 要控制器反推。
4. 没有 test collector/闭环，不报告 reward。
5. 单 seed/单 split；不能据此选算法。

## 5. 对 IVFC 的意义

- d3rlpy 的 BCQ/CRR 可以接入 r16-like 数据，作为 IQL/CQL/Cal-QL 之外的对照；
- 但当前证据不支持把它们作为首选；IQL/CQL/Cal-QL 的 r16 链路更成熟；
- 真实数据到位后，建议先跑 IQL/CQL/Cal-QL + checkpoint，再补 BCQ/CRR 对照；
- 仍 CPU-only，不接 CARLA。

## 6. 下一步

- 真实 r16 挂载后替换数据，跑 1k/2k/4k checkpoint；
- BCQ/CRR 多 seed、扫 `n_action_samples`/`beta`；
- 加 Q 排序/候选重排评估，不只看 action MSE；
- 仍不占 GPU、不改主训练/官方 SDK。
