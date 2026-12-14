# r16 synthetic offline val smoke：IQL / TD3+BC / CQL / Cal-QL

**重要：仍是合成数据，没有真实 r16。**  
目的：在上一轮 `r16_offline_smoke` 基础上加 **按 case 分 train/val**，比较 IQL / TD3+BC / CQL / Cal-QL 在 2k/5k 步的 val action MSE，验证“长训练是否真的更好”和 early stopping 的必要性。**不是离线效果 benchmark。**

## 1. 设计

- 合成 20 cases × 60 frames → 20 episodes / 1,180 transitions；
- 按 case 随机划分（seed 0）：**16 train episodes / 944 transitions**，**4 val episodes / 236 transitions**；val cases = S10/S12/S14/S9；
- state 53 维（traj 12 + route 40 + token 1），action 3 维 proxy；
- 算法：
  - IQL：`batch=128, gamma=.99, expectile=.8, weight_temp=3.0`
  - TD3+BC：`batch=128, gamma=.99, alpha=2.5`
  - CQL：`batch=128, lr=3e-4, conservative_weight=5.0, n_action_samples=10`
  - Cal-QL：同 CQL 参数；
- 每个算法跑 2,000 / 5,000 步，固定 numpy/torch seed 0；
- 指标：train/val action MSE/MAE；没有闭环评估。

## 2. 运行

```bash
cd experiments/rl_algorithms/r16_offline_val_smoke
../../../envs/rl_offline/bin/python run.py
```

日志：`run.log`。

## 3. 结果（2026-12-11，CPU）

Split：`train_episodes=16 train_transitions=944 val_episodes=4 val_transitions=236`。

| algo | 2k train MSE | 2k val MSE | 5k train MSE | 5k val MSE | 5k val MAE | 5k wall |
|---|---:|---:|---:|---:|---:|---:|
| IQL | 0.00019 | **0.00022** | 0.38155 | 0.38248 | 0.52973 | 27.5 s |
| TD3+BC | 0.01300 | **0.01413** | 0.33405 | 0.33120 | 0.46323 | 21.3 s |
| CQL | 0.00213 | 0.00208 | **0.00050** | **0.00054** | 0.01706 | 124.5 s |
| Cal-QL | 0.01138 | 0.01030 | **0.00098** | **0.00104** | 0.02474 | 113.2 s |

总耗时 407.2 s（CQL/Cal-QL 占大部分）。

**结论：**

1. **val MSE 与 train MSE 很接近**，没有明显“训练集过拟合、验证集崩”的 gap；但 IQL/TD3+BC 在 5k 步整体 actor 漂移（train/val 同时变差）。
2. **CQL/Cal-QL 在 5k 步继续改善**（CQL .00208→.00054，Cal-QL .01030→.00104），而 IQL/TD3+BC 明显退化。
3. 这不代表 CQL/Cal-QL 在真实 r16 更好；合成数据、proxy 动作、单 seed，只能说明 **训练步数/早停很关键**。
4. CQL/Cal-QL 的代价是时间：5k 步约 113–125 s，是 IQL/TD3+BC 的 4–5 倍；CARLA 离线阶段要预留预算。

## 4. 坑 / 注意

1. **动作退化**：brake 恒 0，steer 仅约 [-.12,.15]；真实 r16 必须用控制器反推。
2. **单 seed、单 split**：val cases 只有 4 个；不能据此选算法。
3. **proxy reward 不影响 action MSE，但影响 Q**：这里只看 action MSE，没有评估 Q 排序/重排。
4. **长训练不等于更好**：IQL/TD3+BC 5k 退化，必须用 val 早停/checkpoint 选择。
5. **CQL/Cal-QL 慢**：正式实验要限制 `n_action_samples` 或步数。
6. **仍无真实 r16**：不能对外说“离线 RL 在 r16 上有效”。

## 5. 对 IVFC 的意义

- 离线管线现在支持 **case-level train/val + 4 个算法 + val MSE**，比上一轮只看 train 动作拟合更接近真实实验。
- 真实 r16 到位后，建议：
  - 先跑 1k/2k/4k checkpoint，按 val action MSE 选步数，不要固定 5k；
  - IQL/TD3+BC 作为快速基线，CQL/Cal-QL 作为稳定但慢的对照；
  - 再评估 Q 排序/候选重排，而不是只看 action MSE；
  - 按 case 分 train/val，避免相邻帧泄漏。
- 当前结论只适用于合成 proxy 数据；不接 CARLA、不占 GPU。

## 6. 下一步

- 真实 r16 挂载后替换 `make_rows`，并统计动作范围/gap；
- 加 1k/2k/4k val checkpoint 和 early stopping；
- 多 seed + 多 split，报告 mean±sd；
- 加 Q 排序/扰动实验，验证离线 Q 是否能做安全 veto；
- 仍 CPU-only，不接 CARLA。
