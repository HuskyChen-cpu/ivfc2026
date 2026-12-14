# ReBRAC online fine-tuning curve (expert mock)

**CPU、合成 mock、2 seeds；不是 CARLA benchmark。**  
Round 74 的 5k 端点显示 online 略降；本轮每 1000 步评估，确认是否存在短 online 提升。

## 1. 设计

- 数据：`offline_to_online_calql_mock/expert_seed{0,1}.npz`（5,123/5,135 transitions，10 维/3 维）。
- ReBRAC：3×256 + LayerNorm，batch 256，γ=.999，lr 1e-3，β=1.0。
- 离线 5k；在线 `fit_online` 5k，保留离线 buffer，`NormalNoise(.1)`。
- 每 1000 在线步评估 10 episodes（seeds 2000–2009），确定性策略。
- 2 seeds。

## 2. 运行

```bash
cd experiments/rl_algorithms/rebrac_o2o_online_curve
SEEDS=0,1 OFFLINE_STEPS=5000 ONLINE_STEPS=5000 ACTOR_BETA=1.0 EVAL_EVERY=1000 \
  ../../../envs/rl_offline/bin/python run.py
```

日志：`run.log`。

## 3. 结果（reward，2 seeds）

| step | 0 (offline) | 1000 | 2000 | 3000 | 4000 | 5000 |
|---|---:|---:|---:|---:|---:|---:|
| seed0 | 93.7 | 93.6 | 93.6 | 93.6 | 93.6 | 93.4 |
| seed1 | 93.3 | 93.4 | 93.0 | 93.1 | 93.0 | 92.9 |
| mean | **93.5** | **93.5** | 93.3 | 93.35 | 93.3 | 93.15 |

- 所有评估 arrival 10/10、off-road 0。
- online 1k 与 offline 持平（seed0 -0.1、seed1 +0.1）；2k 起略降；5k 最低。
- 结论：**专家数据上 ReBRAC 离线 93.5 已是最佳/持平；短 online 1k 中性，2k+ 无收益**。不要默认 online fine-tune 会涨；优先保留离线策略。
- 总耗时 139.5 s（2 seeds，含每 1k 评估）。

## 4. 坑

1. 2 seeds、固定 β=1.0；未扫 online 学习率/离线在线比例。
2. 每 1k 评估增加时间；评估 episodes 只有 10。
3. 专家是 PPO 合成数据，不是 r16；不能外推。
4. 所有评估到终点、无出界；reward 差异只是控制质量。

## 5. 下一步

- 真实 r16 专家数据上先保留离线 ReBRAC，online 只做 1k 小步验证；
- 扫 online 学习率/采样比例，确认是否能超过离线；
- 同 seed 对比 BC/Cal-QL/ReBRAC；
- 仍 CPU-only，不接 CARLA。
