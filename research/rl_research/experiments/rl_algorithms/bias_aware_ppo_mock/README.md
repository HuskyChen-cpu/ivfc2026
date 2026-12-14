# Bias-aware residual PPO (oracle bias feature)

**CPU、合成 mock、2 seeds；不是 CARLA benchmark。**  
Round 81 的 bias randomization 负结果；本轮把真实 bias 作为额外观测（oracle），看“可观测性”是否是瓶颈。

## 1. 设计

- strong base + residual PPO α=.15，50k，2 seeds。
- 策略观测 = 带 bias 的 10 维 mock obs + `[lat_bias, head_bias]` → 12 维。
- 训练：每 episode 随机采样 lat ±0.5 / head ±0.1，并把真实 bias 喂给策略（oracle）。
- 评估：固定 clean / lat ±0.2/±0.5 / head ±0.05/±0.10，20 episodes（seeds 123–142）。
- 对照：Round 80 clean PPO、Round 81 bias-randomized PPO。

## 2. 运行

```bash
cd experiments/rl_algorithms/bias_aware_ppo_mock
SEEDS=0,1 ../../../envs/rl_smoke/bin/python run.py
```

日志：`run.log`。

## 3. 结果（2 seeds mean reward）

| 条件 | bias-aware（oracle） | bias-randomized | clean PPO |
|---|---:|---:|---:|
| clean | 87.1 | 90.65 | **93.2** |
| lat +0.2 | 89.1 | 85.25 | 87.8 |
| lat +0.5 | 79.85 | 75.25 | 77.65 |
| lat -0.5 | 74.65 | 78.3 | 77.3 |
| head +0.05 | 88.65 | 88.4 | **91.0** |
| head +0.10 | 89.1 | 85.25 | 87.8 |
| head -0.10 | 83.25 | 87.5 | 87.45 |

- 所有条件 arrival 40/40、off-road 0。
- **clean 掉到 87.1**（-6.1），比 bias-randomized 还差。
- lat+0.2/+0.5、head+0.1 略好，但 seed 间方差很大（如 lat+0.5 seed0 75.4 / seed1 84.3；lat-0.5 seed1 70.2）。
- 结论：**oracle bias 特征本身不够**；训练分布/优化不稳定，clean 性能损失大。不能只加 bias 观测，需要更好的训练策略/课程/估计器。
- 总耗时 37.1 s。

## 4. 坑

1. 2 seeds；seed 间方差很大，不能用单 seed 判断。
2. bias 是 oracle；真实系统还要估计，误差会更大。
3. 随机 bias 训练 + 额外特征可能让策略过拟合 bias 分布。
4. 所有条件都到终点、无出界；reward 差异只是控制质量。

## 5. 下一步

- 试 bias curriculum（先小 bias 后大 bias）、分 stage 训练；
- 加 bias 估计误差/噪声，模拟真实估计器；
- 用真实 r16/CARLA bias 分布；
- 仍 CPU-only，不接 CARLA。
