# Brake-required stop task (mock)

**CPU、合成 mock、3 seeds；不是 CARLA benchmark。**  
Round 117 的敏感性矩阵发现 `max_decel` 零影响，原因是 nominal 策略 `brake=0`。本轮加一个**必须刹车**的 stop 任务，验证 brake gain 是否真的重要。

## 1. 任务设计

- 复用 `IVFCBellEnv`，但加 `BrakeTaskWrapper`：
  - 前 50 m 目标速度仍 6 m/s；
  - `progress >= 50 m` 后，观测里的 `target_speed` 设为 0，base controller 松油门滑行；
  - 成功：`50 m <= progress <= 65 m` 且 `speed <= 0.75 m/s`；
  - 失败：`progress > 65 m` 仍未降到 0.75 m/s（overshoot），或 off-road/超时。
- 奖励：前 50 m 用环境默认 reward；50 m 后改为 `0.1*Δprogress - 0.5*speed - 0.2*|lat| - 0.05*|steer| - 0.05*|Δsteer|`；成功 +5，overshoot -5。
- 训练：residual PPO α=.15，nominal `max_decel=5.0`，200k × 3 seeds。
- 评估：`max_decel ∈ {2.5, 3.5, 5.0, 6.5, 7.5}`，20 episodes/条件；另测零 residual 的 base controller。

> 说明：`0.75 m/s` 是“rolling stop”阈值，不是完全静止。先用 `0.3 m/s` 试过，200k 仍 0/20 success（见第 5 节）；为了让 smoke 可学，放宽到 0.75。真实 IVFC 应定义更严格的停车/时间窗口。

## 2. 运行

```bash
cd experiments/rl_algorithms/brake_task_mock
TRAIN_STEPS=200000 SEEDS=0,1,2 ../../../envs/rl_smoke/bin/python run.py
```

日志：`run.log`（3 seeds，stop_speed=.75）、`run_200k_stop075.log`（seed0）、`run_200k.log`（stop_speed=.3 pilot）、`run_50k.log`（stop_speed=.3 pilot）。

## 3. 结果（3 seeds，20 episodes/条件）

| brake gain | success /20（每 seed） | overshoot /20（每 seed） | stop progress | final speed | reward | brake mean |
|---:|---:|---:|---:|---:|---:|---:|
| 2.5 | **0** | 20 | 65.1 | 2.34 | -38.6 | 0.045 |
| 3.5 | **0** | 20 | 65.1 | 1.49 | -38.5 | 0.049 |
| 5.0 | **20** | 0 | 63.5 | 0.66 | -20.6 | 0.050 |
| 6.5 | **20** | 0 | 61.5 | 0.65 | -10.8 | 0.044 |
| 7.5 | **20** | 0 | 60.4 | 0.71 | -5.6 | 0.041 |
| base（0 residual） | **0** | 20 | 65.2 | 4.25 | -43.9 | 0.000 |

- 3 seeds 结果几乎一致；所有条件 off-road 0、timeout 0。
- 3 seeds × 20 episodes；表中 success/20 是单 seed 计数，3 seeds 方向一致（总 success 0/60 或 60/60）。
- brake gain 2.5/3.5 时，车在 65 m 处还有 2.34/1.49 m/s，直接 overshoot；gain ≥5 才能停在 60–64 m。
- base controller 完全不刹车（brake_mean=0），65 m 还有 4.25 m/s，全部失败。
- 高 gain 停得更早、reward 更好：7.5 在 60.4 m 停，reward -5.6；5.0 在 63.5 m 停，reward -20.6。
- 注意：reward 是自定义 stop 任务，不能和前面 speed-tracking 的 92.9 直接比较；看 success/stop distance。

## 4. 结论

1. **brake gain 在 brake-required 场景里确实重要**：2.5/3.5 全部 overshoot，≥5 全部成功。
2. **Round 117 的 `max_decel` 零影响是任务依赖，不是物理不重要**：speed-tracking 任务里策略 brake=0，所以没影响；stop 任务里 residual 学会刹车（brake_mean~0.05），brake gain 决定能否停住。
3. **base controller 不会刹车**：0 residual 时 brake=0、65 m 仍有 4.25 m/s；residual RL 必须显式学刹车。
4. **RMA 优先级要按场景分**：
   - speed tracking：max_accel / drag 优先；
   - brake-required（停车/急刹/红灯）：brake gain 优先；
   - steer gain 仍然基本无关。
5. 高 brake gain 停得更早、reward 更好，但没有测 jerk/comfort；真实系统过高可能造成急刹/舒适性问题，不能只追求早停。

## 5. 0.3 m/s 全停 pilot（负结果）

`run_200k.log` / `run_50k.log`（stop_speed=0.3）：

- 200k、seed0、gain 2.5–7.5：**success 0/20，全部 overshoot**；gain 5 在 65 m 仍有 0.58 m/s，差一点到 0.3。
- 说明这个 stop 窗口（50–65 m、0.3 m/s）对当前 residual 权限/训练预算太紧；不是“刹车没用”，而是任务设定过严。
- 放宽到 0.75 m/s 后才有上述梯度。真实 IVFC 若要求完全停止，需要更长 stop zone、更大 residual 权限或更多训练/课程。

## 6. 坑

1. `0.75 m/s` 是 rolling stop；不能宣称“完全停车”。
2. reward 是自定义 stop 任务，绝对值不能和 speed-tracking 的 92.9 比较。
3. brake_mean 只有 ~0.05，策略只在接近 stop 时轻刹；更急的刹车/更大 brake 权限可能不同。
4. 只测了 20 episodes/条件、3 seeds；success 是二值，梯度很陡（3.5→5.0 从 0 到 20），但 3 seeds 一致。
5. 没有测 jerk/急刹舒适性；高 gain 的早停不一定更好。
6. 没有测 brake gain 的 history/oracle RMA；本轮只证明敏感性，不证明 RMA 收益。

## 7. 下一步

- 做 brake gain 的 oracle/history RMA：低 gain 时策略能否提前/更重刹车？history 能否估 brake gain？
- **SAC 20k 正结果 + 同预算/α PPO 对照**：`brake_task_sac_mock` 中 residual SAC α=.25 在 20k × 3 seeds 下所有 gain 2.5–7.5 都 60/60 success（stop 63.8/61.3/58.9/57.4/56.6、brake_mean .085→.048）；`brake_task_ppo20k_mock` 同预算 PPO α=.25 5 seeds **200/500**（seed 双峰）、α=.15 **0/300**；PPO 50k **380/500**、100k **500/500**；`brake_task_brake_prior_mock` 中 stop 后固定 brake 先验让 PPO 20k **500/500**，固定规则 bias=.5 单独也全 gain 20/20。SAC 20k **300/300**；纯 PPO 无先验约需 100k。
- 放宽/加长 stop zone，做真正的 0.3 m/s 全停；或加红灯/前车场景。
- 把 brake-required 场景加入敏感性矩阵，和 speed-tracking 分开报告。
- 仍 CPU-only，不接 CARLA；RL 主线回到 PPO α=.15 + shield。
