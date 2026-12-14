# ReBRAC offline -> online on expert mock IVFC data

**合成 mock、CPU、2 seeds；不是 CARLA benchmark。**

## 1. 设计

- 数据：`offline_to_online_calql_mock/expert_seed{0,1}.npz`（strong PPO 专家 + 70% 专家/30% 噪声；10 维 obs、3 维 residual action；5,123/5,135 transitions）。
- ReBRAC：3×256 + LayerNorm，batch 256，γ=.999，lr 1e-3，`actor_beta=1.0`，`critic_beta=.01`。
- 离线：5,000 步；评估 10 episodes（seeds 2000–2009）。
- 在线：从离线权重 `fit_online` 5,000 步，保留离线 replay buffer，`NormalNoise(.1)`；再评估。
- 2 seeds；确定性评估。

## 2. 运行

```bash
cd experiments/rl_algorithms/rebrac_o2o_expert_mock
SEEDS=0,1 OFFLINE_STEPS=5000 ONLINE_STEPS=5000 ACTOR_BETA=1.0 \
  ../../../envs/rl_offline/bin/python run.py
```

日志：`run_seed0.log`、`run_seed1.log`。

## 3. 结果

| seed | offline 5k | offline→online 5k |
|---|---:|---:|
| 0 | 93.6 | 93.4 |
| 1 | 93.4 | 93.0 |
| mean | **93.5** | **93.2** |

同数据对照：BC 93.3、Cal-QL 离线 91.8/在线 92.9、PPO 93.6（同 seed 参考）。

- ReBRAC 离线 93.5，与 BC/PPO 同量级，高于 Cal-QL 离线。
- 在线 5k 反而略降（-0.3），没有 fine-tune 收益；专家数据已接近最优，在线更新可能扰动策略。
- 所有评估 arrival 10/10、off-road 0；总耗时约 83 s/seed。
- 离线/在线 reward 只反映控制质量，不是安全结论。

## 4. 坑

1. 2 seeds、5k 离线/5k 在线；没有扫 β/online 步数/学习率。
2. 专家数据是 PPO 合成，不是 r16；同 seed PPO 参考 93.6，非独立 5-seed。
3. ReBRAC 离线 5k 在 r16-like 53 维数据上需要早停；本 10 维 expert mock 未扫曲线。
4. 在线 fine-tune 需要手动保留离线 buffer；默认会丢。
5. 所有评估到终点、无出界；不能当安全结论。

## 5. 下一步

- 扫 ReBRAC online 步数/学习率/离线在线比例，确认是否应保持离线策略；
- 用 r16 真实专家数据跑 ReBRAC 离线 + 早停，再考虑在线；
- 对比 BC/Cal-QL/ReBRAC 同 seed 闭环；
- 仍 CPU-only，不接 CARLA。
