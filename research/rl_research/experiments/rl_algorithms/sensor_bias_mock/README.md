# Sensor bias robustness: PPO / BC / ReBRAC

**CPU、合成 mock、2 seeds；不是 CARLA benchmark。**  
Round 65/78/79 测的是零均值噪声/延迟；本轮测**常值偏置**（标定误差），对控制器和策略都更危险。

## 1. 设计

- 数据：`expert_seed0/1.npz`；PPO 用 strong residual α=.15（50k），BC 20 epochs，ReBRAC β=1.0 离线 2k。
- 2 seeds；每条件 20 episodes（seeds 123–142），确定性策略。
- 偏置加在观测的 lateral/heading 上，**base controller 和策略都看到偏置**：
  - clean；
  - lateral +0.2 / +0.5 / -0.5 m；
  - heading +0.05 / +0.10 / -0.10 rad。

## 2. 运行

```bash
# PPO + BC（rl_smoke）
cd experiments/rl_algorithms/sensor_bias_mock
SEEDS=0,1 ../../../envs/rl_smoke/bin/python run_sb3.py

# ReBRAC（rl_offline）
SEEDS=0,1 N_STEPS=2000 ACTOR_BETA=1.0 ../../../envs/rl_offline/bin/python run_offline.py
```

日志：`run_sb3.log`、`run_offline.log`。

## 3. 结果（2 seeds mean reward）

| 条件 | PPO | BC | ReBRAC |
|---|---:|---:|---:|
| clean | 93.2 | 93.05 | 93.1 |
| lateral +0.2 | 87.8 | 87.7 | 87.5 |
| lateral +0.5 | 77.65 | 77.55 | 77.35 |
| lateral -0.5 | 77.3 | 77.15 | 77.55 |
| heading +0.05 | 91.0 | 90.95 | 90.75 |
| heading +0.10 | 87.8 | 87.7 | 87.5 |
| heading -0.10 | 87.45 | 87.35 | 87.7 |

- 所有条件 arrival 40/40（每策略 2 seeds × 20 episodes）、off-road 0。
- **lateral ±0.5 造成约 -15.5 reward**，远大于零均值 noise 2.0 的 -7.5；heading ±0.1 约 -5.4。
- PPO/BC/ReBRAC 三条曲线几乎重合；**没有哪个策略对常值偏置更鲁棒**。
- 任务仍都能到终点/不出界，退化只体现在 reward/comfort；真实场景偏置可能直接导致压线/碰撞。

## 4. 坑

1. 2 seeds、20 episodes/条件；mock 偏置是手工设的，真实标定误差要先测。
2. 偏置同时作用在 base controller 和 RL 策略上；只偏策略或只偏 base 会不同。
3. 所有条件都到终点、无出界；不能把“没出界”当安全结论。
4. 真实 CARLA 的 lateral/heading 估计误差可能随时间漂移，不是常值。

## 5. 下一步

- 用 r16/真实数据统计 lateral/heading 标定偏差，替换手工值；
- 试 bias-aware observation / 在线估计偏置 / 校准层；
- 同 seed 对比 PPO/BC/ReBRAC 的 bias 敏感度；
- 真实闭环前保留 SafetyMonitor，偏置大时降级/退出；
- 仍 CPU-only，不接 CARLA。
