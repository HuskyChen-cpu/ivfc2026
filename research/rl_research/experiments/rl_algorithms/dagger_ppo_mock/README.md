# DAgger with strong PPO expert (mock IVFC)

**合成 mock、CPU、2 seeds；不是 CARLA benchmark。**

## 1. 设计

- 专家：strong PPO α=.15，50k，seed0/1（专家 eval 93.8/93.3）。
- 初始数据：10 episodes，70% 专家动作 / 30% 专家+噪声（σ=.1）。
- BC：imitation 1.0.1，20 epochs，batch 128 / minibatch 64，lr 3e-4。
- DAgger：3 轮，每轮 10 episodes；学生执行 `BC action + N(0,.1)` 探索，专家在访问状态打标；聚合后从零重训 BC。
- 评估：10 episodes，确定性策略；同 mock env / 同 eval seeds（2000–2009）。

## 2. 运行

```bash
cd experiments/rl_algorithms/dagger_ppo_mock
SEEDS=0,1 ROUNDS=3 INITIAL_EPISODES=10 ROUND_EPISODES=10 BC_EPOCHS=20 EXPLORE_NOISE=0.1 \
  ../../../envs/rl_smoke/bin/python run.py
```

日志：`run.log`。

## 3. 结果（2026-12-12）

| seed | round 0 (BC) | round 1 | round 2 | round 3 | expert |
|---|---:|---:|---:|---:|---:|
| 0 | 93.6 | 93.7 | 93.6 | **93.8** | 93.8 |
| 1 | 93.0 | 93.1 | **93.3** | 93.2 | 93.3 |

- 所有轮 arrival 10/10、off-road 0。
- 数据量约 1,708 → 3,423 → 5,126 → 6,835 transitions。
- 总耗时 46.2 s（2 seeds × 3 rounds）。
- 结论：BC 已经接近专家时，DAgger 几乎不提升（+0.2/+0.3，且有波动）；任务太简单/分布偏移小。
- 与之前 rule expert DAgger 负结果一致。

## 4. 坑

1. 单环境、2 seeds、3 轮、10 episodes/轮；不能外推。
2. 学生探索噪声 σ=.1 是手工设的；太小没有新状态，太大评估会差。
3. 专家是 PPO 合成策略，不是人；真实 DAgger 需要人类/控制器查询预算。
4. BC/DAgger 都用 imitation 1.0.1 `--no-deps`；没有用 imitation 的 DAgger 类（需要 datasets）。
5. 所有评估到终点、无出界；reward 差异只是控制质量。
6. BC 已经 93+，DAgger 的收益空间很小；不要用这个结果否定 DAgger 在真实分布偏移下的作用。

## 5. 下一步

- 用 r16 真实专家数据训练 BC，测闭环偏差；
- 若偏差大，再设计 DAgger/ HG-DAgger 查询策略；
- 在 CARLA 中用 AutoMoT/控制器作为专家，先小规模；
- 仍 CPU-only，不接 CARLA。
