# Explicit delay queue for residual PPO

**合成 mock、CPU、3 seeds；不是 CARLA benchmark。**  
Round 70 显示简单 delay-aware 训练没有收益；本轮把**待执行动作队列**加入观测，看策略能否利用已知延迟。

## 1. 设计

- strong base + residual PPO α=.15，50k，seed 0/1/2。
- `QueueDelayResidualWrapper`：
  - 3 个队列槽（flatten 9 维），拼到 10 维 mock 观测后 → 19 维；
  - 动作组合后进入队列，延迟 d 步执行；
  - 策略能看到 pending action queue。
- 训练延迟 d=2/3；评估 delay 0/1/2/3，20 episodes（seeds 123–142），确定性策略。
- 对照：Round 65 clean（无 queue）、Round 70 delay2/3（无 queue）。

## 2. 运行

```bash
cd experiments/rl_algorithms/residual_ppo_delay_queue_mock
SEEDS=0,1,2 TRAIN_DELAYS=2,3 ../../../envs/rl_smoke/bin/python run.py
```

日志：`run.log`。

## 3. 结果（3 seeds mean）

| 训练/观测 | eval 0 | eval 1 | eval 2 | eval 3 |
|---|---:|---:|---:|---:|
| clean（无 queue） | **92.9** | **92.4** | **91.2** | 88.7 |
| delay2（无 queue） | 91.7 | 91.3 | 90.5 | 88.5 |
| delay3（无 queue） | 89.4 | 89.6 | 89.4 | 87.6 |
| delay2 + queue | 91.6 | 91.5 | 90.4 | 87.4 |
| delay3 + queue | 91.0 | 91.0 | 90.6 | **89.0** |

- 所有条件 arrival 60/60、off-road 0。
- delay2 + queue 与 no-queue 基本一样，没有提升。
- delay3 + queue 比 no-queue 全面好约 +1.2~1.6，且在 eval3 上略高于 clean（89.0 vs 88.7），但 clean 在 eval0–2 仍更好。
- queue delay2 的 seed1 在 delay3 掉到 83.6，方差较大；不能过度解读。
- 结论：**显式 delay queue 对高延迟有一点帮助，但不是免费提升**；训练时仍损失 clean 性能。clean 仍是 0–2 步延迟的首选。

## 4. 坑

1. 队列槽固定 3；训练/评估同一维度，但 delay0 时队列全 0，与 clean 观测分布不同。
2. 只测固定延迟；真实延迟可能时变/抖动。
3. 3 seeds、20 episodes；mock 太简单，不能外推 CARLA。
4. 所有条件任务都完成，reward 差异只是控制质量。

## 5. 下一步

- 真实 CARLA 测延迟分布；若延迟 >2 且 clean 明显退化，再试 queue/real-time RL。
- 可试自适应队列长度、delay 估计、时变延迟课程。
- 仍 CPU-only，不接 CARLA。
