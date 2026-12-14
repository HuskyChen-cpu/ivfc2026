# Bias-randomized residual PPO

**CPU、合成 mock、2 seeds；不是 CARLA benchmark。**  
Round 80 发现常值 lateral/heading 偏置很伤；本轮训练时每个 episode 随机采样偏置（lat ±0.5、head ±0.1），看能否提升偏置鲁棒性。

## 1. 设计

- strong base + residual PPO α=.15，50k，seed 0/1。
- 训练：每个 episode reset 时采样 `lat_bias ~ U(-0.5, 0.5)`、`head_bias ~ U(-0.1, 0.1)`，加在 base controller 和策略观测上。
- 评估：固定条件 clean / lat ±0.2/±0.5 / head ±0.05/±0.10，20 episodes（seeds 123–142）。
- 对照：Round 80 的 clean-trained PPO。

## 2. 运行

```bash
cd experiments/rl_algorithms/bias_randomized_ppo_mock
SEEDS=0,1 ../../../envs/rl_smoke/bin/python run.py
```

日志：`run.log`。

## 3. 结果（2 seeds mean reward）

| 条件 | bias-randomized PPO | clean PPO（Round 80） |
|---|---:|---:|
| clean | 90.65 | **93.2** |
| lat +0.2 | 85.25 | **87.8** |
| lat +0.5 | 75.25 | **77.65** |
| lat -0.5 | **78.3** | 77.3 |
| head +0.05 | 88.4 | **91.0** |
| head +0.10 | 85.25 | **87.8** |
| head -0.10 | 87.5 | 87.45 |

- 所有条件 arrival 40/40、off-road 0。
- bias 随机化在 clean、lat+、head+ 上**全面变差**（约 -1.5~-2.5）；只在 lat -0.5 略好（+1.0）。
- 结论：**简单 bias randomization 不是免费提升**；训练分布变宽，clean 性能下降，且没有覆盖到固定 bias 的补偿。
- 需要 bias-aware observation / 在线偏置估计/校准层，或显式把 bias 作为状态；不要只做随机化。

## 4. 坑

1. 2 seeds、20 episodes/条件；bias 随机化范围是手工设的。
2. 只在训练 episode 内固定 bias；真实 bias 可能随时间漂移。
3. 所有条件都到终点、无出界；reward 差异只是控制质量。
4. clean 性能下降 2.5，不能接受为“鲁棒性收益”。

## 5. 下一步

- 试显式 bias 估计/校准层，或把 bias 作为观测的一部分；
- 用真实 r16/CARLA 统计 bias 分布；
- 对比 bias-aware 训练与 clean 的 clean/bias 权衡；
- 仍 CPU-only，不接 CARLA。
