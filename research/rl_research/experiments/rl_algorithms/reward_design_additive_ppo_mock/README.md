# Additive comfort costs on simple progress reward (mock)

**CPU、合成 mock、3 seeds；不是 CARLA benchmark。**  
Round 110/111 显示简单 progress reward 能完成任务但控制变差，乘性 soft 约束无效。本轮改回 **additive** 的 lateral/steer/Δsteer 成本，验证能否在简单主目标上保住居中/平滑。

## 1. 设计

- strong base + residual PPO α=.15，50k，3 seeds。
- reward 变体：
  - `shaped`：环境默认。
  - `simple`：`progress_delta` + off-road -1 + arrival +1。
  - `add_lat`：`progress_delta - 0.2*|lateral|` + terminal。
  - `add_comfort`：再减 `0.05*|steer| + 0.05*|Δsteer|`。
- 训练 clean；评估 20 episodes，记录 progress/arrival/off-road/速度/`|lateral|`/`|steer|`。
- 对照：Round 110/111 的 shaped/simple/乘性结果。

## 2. 运行

```bash
cd experiments/rl_algorithms/reward_design_additive_ppo_mock
SEEDS=0,1,2 ../../../envs/rl_smoke/bin/python run.py
```

日志：`run.log`。

## 3. 结果（3 seeds mean）

| 指标 | shaped | simple | add_lat | add_comfort |
|---|---:|---:|---:|---:|
| reward（各自定义） | 92.93 | 101.37 | 99.40 | 99.63 |
| progress | 100.3 | 100.4 | 100.4 | 100.4 |
| arrival（/60） | 60 | 60 | 60 | 60 |
| off-road（/60） | 0 | 0 | 0 | 0 |
| 平均速度 | 5.87 | 6.65 | 6.66 | 6.66 |
| 平均 \|lateral\| | **0.044** | 0.129 | 0.065 | **0.054** |
| 平均 \|steer\| | **0.014** | 0.028 | 0.016 | 0.018 |

- 所有模式 60/60 arrival、0 off-road；总耗时 164.0 s。
- `add_lat` 把 lateral 从 simple 的 0.129 拉回 **0.065**，steer 0.016；`add_comfort` 进一步到 **0.054/0.018**，接近 shaped 0.044/0.014。
- 速度仍保持 6.66（比 shaped 5.87 快），progress/arrival 不变。
- 对比 Round 111 乘性：mult_lat 0.165、mult_all 0.351；additive 明显更好。

## 4. 结论

1. **additive comfort cost 有效**：简单 progress + `0.2|lat| + 0.05|steer| + 0.05|Δsteer|` 能把居中/平滑拉回接近 shaped，同时保持更快任务完成。
2. **乘性 soft constraint 无效**，additive 才对；这与控制/gym reward 的常见经验一致：直接惩罚状态/动作，而不是缩放 progress。
3. `add_comfort` 是当前最平衡的 mock reward：progress/arrival 满、lateral 0.054、steer 0.018、速度 6.66。
4. 但速度仍高于 shaped（6.66 vs 5.87），若 IVFC 有速度上限/舒适要求，需再加 speed/accel/jerk cost；本轮没有调这些权重。
5. 所有模式都到终点、无出界；reward 差异是控制质量，不是碰撞率。

## 5. 坑

1. 权重是手工选的（与 shaped 的 lateral/steer 权重一致），没有扫；不能保证最优。
2. `add_comfort` 只惩罚 |steer|/|Δsteer|，没有惩罚 throttle/brake 变化或纵向 jerk。
3. 速度 6.66 > target 6.0，说明 speed_err 没加；真实 IVFC 应加。
4. 只测 3 seeds/20 episodes；更细的 comfort 指标（jerk、accel）未统计。
5. 没测 batch size；CaRL 的 large-batch scaling 未验证。

## 6. 下一步

- 在 `add_comfort` 上加 speed/accel/jerk cost，扫权重；目标是在保持 arrival 的同时把速度拉回 6.0。
- 用 additive cost + Lagrangian 做硬约束（cost critic），而不是固定权重。
- 不再使用乘性 soft reward。
- 仍 CPU-only，不接 CARLA。
