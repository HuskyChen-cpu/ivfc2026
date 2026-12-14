# ReBRAC offline checkpoint curve on expert mock data

**CPU、合成 mock、2 seeds；不是 CARLA benchmark。**  
Round 74/75 只看 offline 5k 与 online 曲线；本轮每 1k 评估 offline checkpoint，确认 5k 是否最佳。

## 1. 设计

- 数据：`offline_to_online_calql_mock/expert_seed{0,1}.npz`（5,123/5,135 transitions，10 维/3 维）。
- ReBRAC：3×256 + LayerNorm，batch 256，γ=.999，lr 1e-3，`critic_beta=.01`。
- `actor_beta` = .1 / 1.0；2 seeds；5k 步；每 1k 评估 10 episodes（seeds 2000–2009）。
- 确定性策略；指标为闭环 reward，不是 action MSE。

## 2. 运行

```bash
cd experiments/rl_algorithms/rebrac_offline_curve_expert_mock
SEEDS=0,1 BETAS=0.1,1.0 N_STEPS=5000 EPOCH=1000 \
  ../../../envs/rl_offline/bin/python run.py
```

日志：`run.log`。

## 3. 结果（reward）

### actor_beta=0.1

| step | 1000 | 2000 | 3000 | 4000 | 5000 |
|---|---:|---:|---:|---:|---:|
| seed0 | 93.8 | 93.9 | 93.6 | 93.0 | 93.0 |
| seed1 | 93.5 | 93.1 | 92.9 | 92.4 | 92.5 |
| mean | **93.65** | 93.5 | 93.25 | 92.7 | 92.75 |

### actor_beta=1.0

| step | 1000 | 2000 | 3000 | 4000 | 5000 |
|---|---:|---:|---:|---:|---:|
| seed0 | 93.9 | 93.9 | 93.8 | 93.5 | 93.5 |
| seed1 | 93.1 | 93.0 | 93.1 | 93.2 | 93.3 |
| mean | **93.5** | 93.45 | 93.45 | 93.35 | 93.4 |

- 所有评估 arrival 10/10、off-road 0。
- β=.1 的 1k/2k 最高（93.65/93.5），但 seed1 从 93.5 降到 92.5；5k 不是最佳。
- β=1.0 更平（93.5→93.4），但同样 1k 最好、5k 略低。
- 结论：**离线 5k 不是最佳 checkpoint**；1k/2k 更好。需要每 1k 验证/早停；β=.1 早期高但方差大，β=1.0 更稳。
- 总耗时 150.4 s（2 seeds × 2 β，含每 1k 评估）。

## 4. 坑

1. 2 seeds、10 episodes/评估；best step 因 seed 而异。
2. β=.1 单点高但 seed1 下降明显；不能只看 mean 或单 seed。
3. 专家是 PPO 合成数据，不是 r16；不能外推。
4. 所有评估到终点、无出界；reward 差异只是控制质量。

## 5. 下一步

- 真实 r16 上按 case 每 1k 验证，保存 best checkpoint；
- 对比 β=.1/1.0 的闭环与 Q 排序，不要只固定 5k；
- 与 BC/Cal-QL 同 seed 对比；
- 仍 CPU-only，不接 CARLA。
