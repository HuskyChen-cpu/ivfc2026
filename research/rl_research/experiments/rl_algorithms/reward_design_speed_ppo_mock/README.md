# Speed cost on additive comfort reward (mock)

**CPU、合成 mock、3 seeds；不是 CARLA benchmark。**  
Round 112 的 `add_comfort` 已把 lateral/steer 拉回接近 shaped，但速度仍 6.66 > target 6.0。本轮加 `-w*|speed-6|`，扫 w=0/0.1/0.2/0.4。

## 1. 设计

- strong base + residual PPO α=.15，50k，3 seeds。
- reward：
  `progress_delta - 0.2|lat| - 0.05|steer| - 0.05|Δsteer| - w|speed-6| + terminal`
- w = 0（comfort）、0.1、0.2、0.4。
- 训练 clean；评估 20 episodes，记录 progress/arrival/off-road/速度/`|lateral|`/`|steer|`。
- 对照：shaped（speed 5.87/lat 0.044/steer 0.014）、simple（6.65/0.129/0.028）。

## 2. 运行

```bash
cd experiments/rl_algorithms/reward_design_speed_ppo_mock
SEEDS=0,1,2 ../../../envs/rl_smoke/bin/python run.py
```

日志：`run.log`。

## 3. 结果（3 seeds mean）

| w_speed | reward | progress | arrival | off-road | speed | \|lat\| | \|steer\| |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 99.63 | 100.4 | 60/60 | 0 | 6.66 | 0.054 | 0.018 |
| 0.1 | 90.93 | 100.3 | 60/60 | 0 | 6.25 | **0.047** | **0.014** |
| 0.2 | 94.07 | 100.3 | 60/60 | 0 | **5.88** | 0.054 | **0.014** |
| 0.4 | 89.70 | 100.3 | 60/60 | 0 | 5.87 | 0.054 | 0.015 |

- 所有 w 都 60/60 arrival、0 off-road；总耗时 167.9 s。
- w=0.1 把速度降到 6.25，但 reward 最低 90.93；w=0.2 把速度降到 **5.88**（接近 target 6.0），lateral/steer 保持 0.054/0.014；w=0.4 没有进一步降速，reward 更低。
- w=0.2 与 shaped 的 speed/lat/steer（5.87/0.044/0.014）几乎一致，但 reward 更简单、progress 100.3。

## 4. 结论

1. **speed cost 有效且 w=0.2 最平衡**：速度 6.66→5.88，lateral/steer 不退化（0.054/0.014），arrival 仍 60/60、0 off-road。
2. w=0.1 不足以把速度拉回，w=0.4 过惩罚且无额外降速；w=0.2 是当前最佳。
3. 当前推荐的 mock reward：
   `progress - 0.2|lat| - 0.05|steer| - 0.05|Δsteer| - 0.2|speed-6| + terminal`
   性能接近 shaped（speed 5.88 vs 5.87、lat 0.054 vs 0.044、steer 0.014），但主目标更简单。
4. 这说明 **additive cost 可以逐步加回 shaped 的效果**，而乘性 soft 约束不行。
5. 仍不能外推到 CARLA；真实系统还需 accel/jerk/红灯/碰撞等 cost。

## 5. 坑

1. w 只扫了 4 个点；0.15/0.25 可能更好。
2. 速度是 episode 平均；瞬时超速/加速度未单独统计。
3. `|speed-6|` 同时惩罚低速和高速；若更在意超速，应改为单边 `max(0, speed-6)`。
4. 3 seeds/20 episodes；reward 方差未细看。
5. 没有扫 batch size 或 Lagrangian。

## 6. 下一步

- 扫 w=0.15/0.2/0.25，并把速度 cost 改成单边超速 + accel/jerk cost。
- 用 cost critic/Lagrangian 做硬速度约束，而不是固定权重。
- 在真实 r16/CARLA 前，保持 PPO α=.15 + shield 基线；仍 CPU-only，不接 CARLA。
