# Brake-required stop task with residual SAC（mock，3 seeds）

**CPU、20k steps × 3 seeds；正结果：SAC 在所有 brake gain 下都 20/20 成功。**  
对比之前 residual PPO α=.15 200k：2.5/3.5 全 overshoot、≥5 才成功。SAC 只 20k 就覆盖低 gain；同预算/同 α 的 PPO 20k 对照已补：PPO α=.25 **200/500**（2/5 seeds）、α=.15 **0/300**；PPO 50k **380/500**（seed4 仍 0/100）、**100k 500/500**；加 stop 后固定 brake 先验，PPO 20k 也 **500/500**。SAC 20k **300/300**，见 `brake_task_ppo20k_mock/`、`brake_task_brake_prior_mock/`。

## 1. 任务设计

复用 `brake_task_mock` 的 `BrakeTaskWrapper`：

- 前 50 m 目标 6 m/s；50 m 后 target=0，base 松油门；
- 成功：50–65 m 内 `speed <= 0.75`（rolling stop）；
- 失败：>65 m 仍 >0.75（overshoot），或 off-road/超时；
- 奖励：前 50 m 用 env reward；50 m 后 `0.1Δprogress -0.5 speed -0.2|lat| -0.05|steer| -0.05|Δsteer|`；成功 +5、overshoot -5。
- 训练：residual SAC α=.25，nominal `max_decel=5.0`，**20k steps × 3 seeds**。
- 评估：`max_decel ∈ {2.5,3.5,5.0,6.5,7.5}`，20 episodes/条件。

## 2. 运行

```bash
cd experiments/rl_algorithms/brake_task_sac_mock
CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=8 MKL_NUM_THREADS=8 \
  SEEDS=0,1,2 ALPHA=0.25 TRAIN_STEPS=20000 \
  ../../../envs/rl_smoke/bin/python run.py
```

日志：`run.log`（seed0）、`run_seed12.log`（seed1/2）。

## 3. 结果（3 seeds，20 episodes/条件）

每个 seed、每个 gain 都是 **success 20/20、overshoot 0、offroad 0、timeout 0**；总计 **60/60**。

| brake gain | success (3 seeds) | stop progress | final speed | reward mean | brake mean |
|---:|---:|---:|---:|---:|---:|
| 2.5 | **60/60** | 63.8 | 0.70 | -34.5 | 0.085 |
| 3.5 | **60/60** | 61.3 | 0.68 | -21.0 | 0.073 |
| 5.0 | **60/60** | 58.9 | 0.71 | -8.1 | 0.061 |
| 6.5 | **60/60** | 57.4 | 0.70 | -0.2 | 0.052 |
| 7.5 | **60/60** | 56.6 | 0.58 | +3.4 | 0.048 |
| base（0 residual） | 0/20 | 65.2 | 4.25 | -43.9 | 0.000 |

- 低 gain（2.5/3.5）SAC 也成功：更早/更重刹车（brake_mean 0.085/0.073），停在 63.8/61.3 m。
- 高 gain 停得更早（7.5 → 56.6 m）、reward 更好；brake_mean 随 gain 下降。
- 之前 PPO α=.15 200k：2.5/3.5 **0/20**，≥5 **20/20**。SAC 只 20k 就覆盖低 gain，但 **预算和 α 不同**，不是公平对比。
- CPU ~85 s/seed（20k），3 seeds ~173 s。

## 4. 结论

1. **SAC 在 brake-required 任务上明显更样本高效**：20k × 3 seeds 全 gain 60/60；PPO 200k 低 gain 0/60。
2. **刹车权限/策略类型都会影响低 gain 可执行性**：α=.15 PPO 在 2.5/3.5 不够；α=.25 SAC 能学更重刹车。
3. 同预算/同 α 对照已补（`brake_task_ppo20k_mock`）：PPO α=.25 20k **200/500**（2/5 seeds）、α=.15 **0/300**；PPO 100k **500/500**，PPO+刹车先验 20k 也 **500/500**；SAC 20k **300/300**。SAC 仍是强基线，但“PPO 学不会”已被 100k/先验否定。
4. 说明“brake actionability”不只靠 α_brake 权限，**off-policy + 熵探索**也能让策略更早学会刹车。
5. 第一版 brake-required 场景可优先试 SAC；speed-tracking strong base 仍 PPO α=.15。
6. mock rolling stop 0.75 m/s，不是完全停车；未接 CARLA。

## 5. 坑

1. **预算/α 不对齐**：SAC 20k/α=.25 vs PPO 200k/α=.15；不能直接说 SAC 算法更好。
2. 只测 nominal brake gain=5 训练；低 gain 是 zero-shot 评估，SAC 仍成功。
3. 20k steps 对 SAC 也许刚好；未测 5k/10k/50k 曲线。
4. 0.75 m/s 是 rolling stop；完全停车（0.3）仍可能失败。
5. brake_mean 0.05–0.085，策略是轻刹/连续刹；未测 jerk/舒适性。
6. 3 seeds × 20 episodes，success 二值；60/60 方向很强，但仍需 CARLA。
7. 同预算/α PPO 20k 已补：α=.25 5 seeds **200/500**（seed 0/3 全成功、seed 1/2/4 全失败）、α=.15 **0/300**；PPO 50k **380/500**、100k **500/500**（seed4 恢复）；PPO+刹车先验 20k **500/500**；SAC 3 seeds **300/300**。

## 6. 下一步

- 同预算/同 α 对照已完成（`brake_task_ppo20k_mock`）：PPO α=.25 20k 200/500、50k 380/500、100k 500/500，α=.15 20k 0/300；`brake_task_brake_prior_mock` 中 PPO+bias 20k 500/500，SAC 20k 300/300。下一步 PPO+bias 10 seeds、comfort/jerk/触发测试，再做 SAC 50k 与 CARLA 对照。
- 扫 SAC α=.15/.25/.5 和 5k/10k/20k/50k，确认样本效率曲线。
- 加完全停车 0.3 m/s、jerk/舒适性、动态 brake gain。
- 仍 CPU-only，不接 CARLA。
