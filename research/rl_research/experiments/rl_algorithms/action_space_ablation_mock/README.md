# Residual action space ablation: 2-D (throttle/steer) vs 3-D (+brake)

**CPU、合成 mock、3 seeds；不是 CARLA benchmark。**  
前面的 speed-tracking 实验里 nominal 策略 `brake_mean=0`；本轮直接去掉无用的 brake 维度，验证 2-D residual 是否够用。

## 1. 设计

- reward：`progress -0.2|lat| -0.05|steer| -0.05|Δsteer| -0.2|speed-6| + terminal`。
- residual PPO α=.15，50k，3 seeds。
- 变体：
  - `3d`：`[res_throttle, res_brake, res_steer]`（baseline）；
  - `2d`：`[res_throttle, res_steer]`，brake 固定 0。
- 20 eval episodes/seed；记录 reward、速度、`|lat|`、`|steer|`、brake_mean、act_diff。

## 2. 运行

```bash
cd experiments/rl_algorithms/action_space_ablation_mock
SEEDS=0,1,2 ../../../envs/rl_smoke/bin/python run.py
```

日志：`run.log`。

## 3. 结果（3 seeds mean±std）

| variant | reward | speed | \|lat\| | \|steer\| | brake_mean | act_diff | arrival |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2d | **94.6 ± 0.4** | 5.88 | **0.042** | **0.013** | 0.0000 | 0.0035 | 60/60 |
| 3d | 94.1 ± 0.7 | 5.88 | 0.054 | 0.014 | 0.0000 | 0.0036 | 60/60 |

- 所有条件 60/60 arrival、0 off-road。
- 2-D 略好：reward +0.5、`|lat|` 0.042 vs 0.054、方差更小（0.4 vs 0.7）。
- 3-D 的 brake 通道仍然完全没用（brake_mean=0.0000），与敏感性矩阵/Round 117 一致。
- 差异很小，不能宣称 2-D 大幅优于 3-D；结论是“**speed-tracking 不需要 brake 维度**，去掉不伤”。

## 4. 结论

1. **speed-tracking residual 用 2-D（throttle/steer）足够**：去掉 brake 不降反略升，维度更小、探索更简单。
2. **brake-required 任务仍需要 3-D**：Round 118–120 的 stop/brake-gain 实验里 residual 必须学刹车；2-D 不能覆盖。
3. **动作空间应按任务裁剪**：不要在所有任务里固定 3-D；speed tracking 2-D、停车/急刹/红灯 3-D，或用一个 brake gate 按场景启用。
4. 本 mock 的 throttle 已能覆盖 speed tracking；真实 IVFC 若需要制动/能量回收/紧急停车，仍要保留 brake 通道和 shield。
5. 所有条件都到终点、无出界；差异是控制质量，不是安全。

## 5. 坑

1. 只测 speed-tracking；没有在 stop/brake-required 场景比较 2-D vs 3-D（2-D 预计失败）。
2. 50k/3 seeds；2-D 的 +0.5 reward 很小，方差也小，但仍需更多 seed 才能确认。
3. brake_mean=0 是这个策略/奖励的结果，不代表所有工况都不需要 brake。
4. 没有测 2-D + 单独的 brake gate（按 TTC/红灯启用），这是更现实的折中。
5. 所有条件 60/60 arrival、0 off-road；不能把 reward 差异当安全结论。

## 6. 下一步

- 做 2-D speed-tracking + brake gate（按 TTC/红灯/停车目标启用）的混合动作空间。
- 在 stop/急刹场景比较 2-D vs 3-D，确认 3-D 的必要性。
- 用真实 r16/CARLA 检查 brake 使用率；如果长期为 0，再考虑 2-D 主策略。
- 仍 CPU-only，不接 CARLA；RL 主线回到 PPO α=.15 + shield。
