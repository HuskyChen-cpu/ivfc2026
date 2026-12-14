# r16 synthetic offline smoke：d3rlpy IQL / TD3+BC

**重要：本实验只用合成数据，没有真实 r16 JSONL/特征参与。**  
目的：把 `r16_transitions` 的 53 维 state / 3 维 proxy action 接到 d3rlpy `MDPDataset`，验证 IQL / TD3+BC 的 `fit → predict → save/load` 链路。**不是离线效果 benchmark**。

## 1. 设计

- 合成 20 cases × 60 frames，经 `build_transitions.build_episodes` 得到 **1,180 transitions / 20 episodes**；
- state：traj 6×2 展平 12 + route 20×2 展平 40 + token 1 = **53**；
- action：traj 首点推 3 维 proxy 控制（throttle/brake/steer），brake 恒 0；
- reward：`0.1*Δx + 0.1*clip(x/3) - 0.05|Δsteer|`，无碰撞/红灯/到达标签；
- IQL：`batch_size=128, gamma=.99, expectile=.8, weight_temp=3.0`；
- TD3+BC：`batch_size=128, gamma=.99, alpha=2.5`；
- 2,000 / 5,000 步各跑一次；固定 numpy/torch seed 0；
- 评估：对前 32 个 state 预测动作，算 action MSE/MAE；只作为管线 sanity check。

## 2. 运行

```bash
cd experiments/rl_algorithms/r16_offline_smoke
N_STEPS=2000 ../../../envs/rl_offline/bin/python run.py
N_STEPS=5000 ../../../envs/rl_offline/bin/python run.py
```

日志：`run_2k.log`、`run_5k.log`。

## 3. 结果（2026-12-11，CPU）

数据统计：`episodes=20 transitions=1180 state_dim=53 action_dim=3`，action 范围 `throttle [0.27,0.86]`、`brake=0`、`steer [-0.117,0.147]`。

| steps | algo | action MSE | action MAE | pred finite | history finite | wall |
|---:|---|---:|---:|---|---|---:|
| 2,000 | IQL | 0.00038 | 0.01225 | ✓ | ✓ | 12.0 s |
| 2,000 | TD3+BC | 0.00444 | 0.05485 | ✓ | ✓ | 8.0 s |
| 5,000 | IQL | 0.35733 | 0.34681 | ✓ | ✓ | 28.2 s |
| 5,000 | TD3+BC | 0.05284 | 0.16716 | ✓ | ✓ | 19.8 s |

**结论：链路跑通，但离线指标不稳定，不能当作算法效果。**

- 2k 步两个算法都能较好拟合 proxy 动作；
- 5k 步 IQL 明显退化（MSE .00038→.357），TD3+BC 也变差（.00444→.0528）；
- 只有 1,180 条合成样本、没有验证集/早停，长训练容易过拟合或 actor 漂移；
- save/load round-trip 正常（`R16_SAVE_LOAD_OK`）。

## 4. 坑 / 注意

1. **合成数据不是 r16**：action/reward 都是 proxy，不能推断真实离线性能。
2. **动作退化**：brake 恒 0，steer 只有 [-0.117,0.147]，覆盖很窄；真实 r16 需要控制器反推动作。
3. **无验证集**：没有按 case 分 train/val，5k 步的退化无法用 early stopping 拦住。
4. **action MSE 不是闭环指标**：它只说明 actor 拟合数据动作，不代表安全/进度。
5. **IQL 对训练步数敏感**：2k 好、5k 差；需要小学习率/早停/更多数据。
6. **TD3+BC 的 bc_loss 也会波动**：不能只看最后一个 batch 的 loss。

## 5. 对 IVFC 的意义

- 管线已经能从 r16-like 53 维特征 + 3 维动作走到 d3rlpy IQL/TD3+BC，真实数据可用后只需替换数据源和动作反推；
- 但当前证据**不支持**宣称 IQL/TD3+BC 在 r16 上有效；
- 真实数据到位后必须先：
  - 按 case 分 train/val，统计 episode/transition/动作范围；
  - 用控制器反推 throttle/brake/steer，替换 proxy；
  - 补奖励事件/碰撞标签；
  - 加 early stopping，报告 val action MSE、Q 值分布和候选重排一致性。
- 仍 CPU-only，不接 CARLA。

## 6. 下一步

- 等真实 r16 挂载后跑 `build_transitions.py --jsonl`，统计 gap/动作范围；
- 在真实数据上先跑 IQL 2k/5k + 验证集，确认是否也退化；
- 加 CQL/Cal-QL 对照（合成数据上已做 `../r16_offline_val_smoke/`：IQL/TD3+BC 5k 漂移，CQL/Cal-QL 5k 稳定但慢 4–5×）；
- 仍不占 GPU、不改主训练/官方 SDK。
