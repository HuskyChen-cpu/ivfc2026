# Delay-aware residual PPO: train with action delay, evaluate across delays

**合成 mock、CPU、3 seeds；不是 CARLA benchmark。**  
目的：Round 65 发现 clean 训练在 delay 3 下只降 -4.5%，但当时只做了噪声+1 步延迟增强；本轮直接训练 delay=2/3 的策略，看能否在对应延迟下超过 clean 训练。

## 1. 设计

- strong base + residual PPO α=.15，50k 步，seed 0/1/2。
- 训练：`DelayResidualWrapper`，训练延迟 2 或 3；warmup 执行当前动作。
- 评估：delay 0/1/2/3，20 episodes（seeds 123–142），确定性策略。
- 对照：Round 65 的 clean 训练（delay 0）结果：92.9 / 92.4 / 91.2 / 88.7。

## 2. 运行

```bash
cd experiments/rl_algorithms/residual_ppo_delay_mock
SEEDS=0,1,2 TRAIN_DELAYS=2,3 ../../../envs/rl_smoke/bin/python run.py
```

日志：`run.log`。

## 3. 结果（2026-12-12，3 seeds mean）

| 训练延迟 | eval 0 | eval 1 | eval 2 | eval 3 |
|---|---:|---:|---:|---:|
| clean（Round 65） | **92.9** | **92.4** | **91.2** | **88.7** |
| delay=2 | 91.7 | 91.3 | 90.5 | 88.5 |
| delay=3 | 89.4 | 89.6 | 89.4 | 87.6 |

- 所有条件 arrival 60/60、off-road 0。
- delay=2 训练：在 eval 2 上 90.5，**低于** clean 的 91.2；clean/eval0 也从 92.9 降到 91.7。
- delay=3 训练：在 eval 3 上 87.6，**低于** clean 的 88.7；clean/eval0 只有 89.4。
- 结论：**简单地在训练时加动作延迟没有收益**；clean 训练在所有 eval 延迟上都更好。mock 观测已含上一动作，策略本身能部分适应延迟；训练加延迟主要增加难度。
- 这与 Round 65 的 noise+delay 增强负结果一致：不要默认 delay-aware 训练会提升鲁棒性。

## 4. 坑

1. 动作延迟是执行端延迟；真实感知/推理延迟可能更复杂。
2. 只测了固定延迟；真实延迟可能时变/抖动。
3. 3 seeds、20 episodes；mock 太简单，不能外推 CARLA。
4. 所有条件任务都完成；reward 差异只是控制质量。

## 5. 下一步

- 真实 CARLA 测延迟分布/抖动，而不是只在 mock 上固定 delay。
- 若真实延迟 >2 步且任务退化，再试显式 delay state/action queue 或 real-time RL，而不是简单训练加延迟。
- 仍 CPU-only，不接 CARLA。
