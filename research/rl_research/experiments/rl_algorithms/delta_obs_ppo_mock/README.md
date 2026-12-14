# Delta observations for constant sensor bias (mock)

**CPU、合成 mock、3 seeds；不是 CARLA benchmark。**  
之前的 bias 实验显示常值 lateral/heading 偏置比噪声更危险。本轮试一个轻量可部署特征：在 10 维观测后追加 **帧间差分** `[Δspeed, Δlateral, Δheading]`，常值偏置在差分中会抵消，看策略能否利用它补偿 bias。

## 1. 设计

- strong base + residual PPO α=.15，50k，3 seeds。
- 观测：13 维 = 原 10 维 + 3 维差分（当前测量 − 上一帧测量）。
- base controller 仍使用当前（可能带 bias 的）10 维观测；策略看到 13 维。
- 训练 clean；评估 clean / noise 2.0 / delay 3 / lat +0.5 / head +0.1 / both（lat +0.5 且 head +0.1）。
- 对照：clean PPO（10 维）clean 92.9、noise 85.4、delay 88.7、lat 77.65、head 87.83、both 70.90。

## 2. 运行

```bash
cd experiments/rl_algorithms/delta_obs_ppo_mock
SEEDS=0,1,2 ../../../envs/rl_smoke/bin/python run.py
```

日志：`run_seed0.log`、`run_seed12.log`。

## 3. 结果（3 seeds mean reward）

| 条件 | delta obs (13D) | clean PPO (10D) | 差异 |
|---|---:|---:|---:|
| clean | 91.77 | **92.9** | -1.1 |
| noise 2.0 | 84.13 | **85.4** | -1.3 |
| delay 3 | 88.10 | **88.7** | -0.6 |
| lat +0.5 | 75.73 | **77.65** | -1.9 |
| head +0.1 | 85.90 | **87.83** | -1.9 |
| both | 69.00 | **70.90** | -1.9 |

- 所有条件 arrival 60/60、off-road 0；3 seeds 总耗时 33.6 s。
- 差分特征没有改善任何条件，clean/noise/delay/bias 全部略低 0.6–1.9。
- seed 间稳定：lat 75.7/76.7/74.8，head 85.9/86.9/84.9，both 68.9/69.9/68.2。

## 4. 结论

1. **给 residual policy 加差分特征不能补偿常值 bias**：差分本身无偏，但 base controller 仍用带 bias 的绝对测量；residual 只有 ±0.15 的动作权限，无法纠正被 bias 带偏的底层控制。
2. 3 个额外维度还增加了输入维度和噪声（差分放大零均值噪声），clean/noise 都略降。
3. 这与 Round 82/89–93 的结论一致：**bias 问题必须在观测/控制器层面校准**（reset 校准、known offset、独立参考），不能指望 residual policy 从差分中“学会补偿”。
4. 所有条件都到终点、无出界；reward 差异是控制质量，不是碰撞率。

## 5. 坑

1. 差分是相对量，不提供绝对位置；单条轨迹内无法恢复绝对 bias。
2. base controller 未使用差分，只给策略看，控制权限受限。
3. 只加了 3 维差分；没有试 frame stack、双传感器、显式 bias 状态。
4. 训练 clean 时差分分布与 eval 一致，但 bias 下差分只差一个常数（理论上无偏），实际仍受噪声/延迟影响。
5. 3 seeds；未扫 α 或差分维度组合。

## 6. 下一步

- 若继续 bias 方向：在控制器/观测层做校准（reset/known offset/独立参考），而不是只改策略输入；
- 可试 frame stack 或双传感器冗余，但需明确绝对参考；
- 回到 PPO α=.15 + shield 的可靠基线；
- 仍 CPU-only，不接 CARLA。
