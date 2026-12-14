# r16 synthetic early-stopping smoke：checkpoint 选择

**重要：合成数据、proxy 动作/奖励，没有真实 r16。**  
目的：用 case-level val 在训练过程中选 checkpoint，验证“固定 5k 步”是否合理，以及 early stopping 能否修复 IQL/TD3+BC 的 5k 漂移。**不是 r16 效果 benchmark。**

## 1. 设计

- 数据/Split 与 `r16_offline_val_smoke` 相同：20 cases，16 train / 4 val（944 / 236），val cases S9/S10/S12/S14；
- state 53 / action 3（proxy）；
- 每个算法只训练一次：`n_steps=5000, n_steps_per_epoch=1000`；
- 用 d3rlpy `epoch_callback` 在 1k/2k/3k/4k/5k 各评估一次 val action MSE；
- 4 个算法：IQL / TD3+BC / CQL / Cal-QL；
- 选 val MSE 最低的 checkpoint，报告 best_step、best_val_mse、fixed 2k/5k 对比；
- 固定 seed 0。

## 2. 运行

```bash
cd experiments/rl_algorithms/r16_earlystop_smoke
../../../envs/rl_offline/bin/python run.py
```

日志：`run.log`。

## 3. 结果（2026-12-11，CPU）

Split：`train=944 / val=236`，val cases S9/S10/S12/S14。

| algo | 1k | 2k | 3k | 4k | 5k | best step | best val MSE | gain vs 5k | wall |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| IQL | .33743 | .00022 | **.00009** | .00228 | .38248 | 3k | **.00009** | .38239 | 27.6 s |
| TD3+BC | .07128 | **.01413** | .05303 | .10724 | .33120 | 2k | **.01413** | .31707 | 20.4 s |
| CQL | .03236 | .00208 | .00257 | .00104 | **.00054** | 5k | **.00054** | 0 | 131.8 s |
| Cal-QL | .02831 | .01030 | .00040 | **.00037** | .00104 | 4k | **.00037** | .00067 | 132.3 s |

总耗时 312.2 s。

**结论：**

1. **固定 5k 步对 3/4 算法都不是最佳**：IQL 最佳 3k、TD3+BC 最佳 2k、Cal-QL 最佳 4k；只有 CQL 到 5k 仍在改善。
2. **early stopping 收益很大**：IQL 5k val MSE .38248 → 3k .00009；TD3+BC .33120 → 2k .01413。
3. **最佳步数因算法而异**，不能用一个固定步数同时跑 IQL/TD3+BC/CQL/Cal-QL。
4. IQL 曲线非单调：1k 差、2k 好、3k 最好、4k 开始漂移、5k 崩；只看最终值会误导。
5. CQL 5k 仍最好，但不代表 6k/10k 不会漂移；需要继续监控 val。
6. 合成/proxy/单 seed；这些步数**不能**直接搬到真实 r16，只证明 early stopping 流程必要。

## 4. 坑 / 注意

1. `epoch_callback` 在 epoch 结束时评估；`n_steps_per_epoch=1000` 决定 checkpoint 粒度。
2. 评估用 `algo.predict`，没有额外训练；不影响权重。
3. val 只有 4 cases / 236 transitions，方差大；正式实验要多 seed/多 split。
4. CQL/Cal-QL 5k 需 132 s，checkpoint 评估本身很便宜；时间主要花在训练。
5. 不能把 best_step 当作真实 r16 的超参；真实数据要重新扫。
6. 仍无碰撞/红灯标签，val MSE 只是动作拟合，不是安全/闭环指标。

## 5. 对 IVFC 的意义

- 真实 r16 离线实验必须：
  - 按 case 分 train/val；
  - 每 1k 步存 checkpoint + 评估 val；
  - 按 val action MSE（以及 Q 排序/重排）选模型，不要固定 5k；
  - IQL/TD3+BC 要特别小心后期漂移，CQL/Cal-QL 要监控是否过保守。
- 合成证据支持“early stopping 流程”，不支持任何具体步数或算法排序。
- 仍 CPU-only，不接 CARLA。

## 6. 下一步

- 真实 r16 到位后替换数据，跑 1k–5k checkpoint；
- 多 seed / 多 split，报告 best-step 分布；
- 加 Q 排序指标作为第二选择标准；
- 仍不占 GPU、不改主训练/官方 SDK。
