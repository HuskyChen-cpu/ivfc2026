# BC expert policy under observation noise / action delay

**CPU、合成 mock、2 data seeds × 2 BC seeds；不是 CARLA benchmark。**  
目的：Round 65 只测了 clean-trained PPO 的噪声/延迟鲁棒性；本轮测 BC 专家策略是否更脆。

## 1. 设计

- 数据：`offline_to_online_calql_mock/expert_seed{0,1}.npz`（5,123/5,135 transitions，10 维/3 维）。
- BC：imitation 1.0.1，20 epochs，batch 128，lr 3e-4；2 data seeds × 2 BC seeds。
- 评估：复用 `residual_ppo_robustness_mock` 的 `RobustResidualWrapper`：
  - clean；
  - noise_scale 0.5/1.0/2.0；
  - delay 1/2/3。
- 每个条件 20 episodes（seeds 123–142），确定性策略。

## 2. 运行

```bash
cd experiments/rl_algorithms/bc_noise_delay_mock
DATA_SEEDS=0,1 BC_SEEDS=0,1 EPOCHS=20 ../../../envs/rl_smoke/bin/python run.py
```

日志：`run.log`。

## 3. 结果（4 个 BC run 的 mean reward）

| 条件 | BC mean | PPO clean（Round 65） |
|---|---:|---:|
| clean | **93.05** | 92.9 |
| noise 0.5 | 91.7 | 91.5 |
| noise 1.0 | 89.78 | 89.6 |
| noise 2.0 | 85.45 | 85.4 |
| delay 1 | 92.48 | 92.4 |
| delay 2 | 91.25 | 91.2 |
| delay 3 | 88.73 | 88.7 |

- 所有条件 arrival 10/10（每 run 20 episodes × 4 runs = 80/80）、off-road 0。
- BC 的退化曲线与 clean-trained PPO **几乎重合**：clean 略高 0.15，noise/delay 差 ≤0.1。
- data0 BC clean 93.3–93.4；data1 92.7–92.8；同一数据不同 BC seed 差异很小。
- 结论：**BC 专家策略并不比 PPO 更脆**；在这套 mock 噪声/延迟范围内，行为克隆可以保持与 PPO 相近的鲁棒性。
- 但这只是 mock；真实 CARLA 的传感器噪声/延迟分布未知，仍需实测。

## 4. 坑

1. BC 只在专家分布上训练；mock 噪声/延迟没有改变任务分布，不能证明真实泛化。
2. 2 data seeds × 2 BC seeds、20 episodes/条件；不是大规模基准。
3. 所有 condition 都到终点、无出界；reward 差异只是控制质量。
4. 噪声只加 speed/lateral/heading/prev action，target/progress 不加；真实噪声可能更复杂。

## 5. 下一步

- 用 r16 真实专家数据训练 BC，再测真实噪声/延迟；
- 对比 BC / ReBRAC / Cal-QL / PPO 在同噪声/延迟下的闭环；
- 真实 CARLA 先测分布，再决定是否加噪声增强；
- 仍 CPU-only，不接 CARLA。
