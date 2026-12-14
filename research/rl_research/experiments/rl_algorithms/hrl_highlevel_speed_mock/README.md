# HRL-lite: learned high-level speed option（mock，3 seeds）

**CPU、50k steps × 3 seeds；高层 PPO 选目标速度，低层固定 base controller。**  
不是 Option-Critic/HIRO；只检验“高层时序抽象”在简单 speed option 上是否有收益。

## 1. 设计

- mock IVFC 10 维/3 维；低层固定 base controller（throttle/steer 由 speed/lateral/heading 算，brake=0）。
- 高层每 H=10 步选目标速度 `{4, 6, 8}`（离散 PPO，50k steps）。
- 对照：固定目标 4/6/8；高层学到的策略。
- 评估 20 episodes，reward/progress/speed/`|lat|`。

## 2. 运行

```bash
cd experiments/rl_algorithms/hrl_highlevel_speed_mock
CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 \
  SEEDS=0,1,2 TOTAL_STEPS=50000 EVAL_EPISODES=20 \
  ../../../envs/rl_smoke/bin/python run.py
```

日志：`run.log`。

## 3. 结果

| 策略 | reward | progress | speed | `|lat|` |
|---|---:|---:|---:|---:|
| 固定 4 m/s | 44.55 | 100.29 | 4.83 | 0.0009 |
| **固定 6 m/s** | **80.50** | 100.36 | 6.50 | 0.0029 |
| 固定 8 m/s | 47.82 | 100.42 | 8.17 | 0.0039 |
| 高层 PPO seed0 | **80.50** | 100.36 | 6.50 | 0.0029 |
| 高层 PPO seed1 | **80.50** | 100.36 | 6.50 | 0.0029 |
| 高层 PPO seed2 | **80.50** | 100.36 | 6.50 | 0.0029 |

- 3 seeds 的高层策略与**固定 6 m/s 完全一致**（reward/progress/speed/lat 逐位相同）：等价于恒选 6。
- 没有学到“根据状态切换 4/8”的时序策略；简单 speed option 上没有 HRL 收益。
- 50k/3 seeds、20 eval episodes；CPU ~82 s total。

## 4. 结论

1. **高层 PPO 塌缩到固定最优 option**：3 seeds 都等价于恒选 6；没有动态切换。
2. 低层固定 base 时，高层可学空间很小；reward 主要由固定 target 决定。
3. 这支持“规则高层 + residual 低层”优先，而不是先端到端 HRL；也说明 HRL 需要**更丰富的 option/目标**（lane/route/换道/停车）和更强的低层。
4. 不是 Option-Critic/HIRO 实现；不能据此否定 HRL，只能说明这个 speed-option smoke 无收益。
5. 第一版仍 flat residual PPO/SAC + shield。

## 5. 坑

1. 高层 reward 与固定 6 完全一致，说明策略可能从未切换；没有保存动作分布，但逐位相同已足够判断。
2. 低层固定 base，高层只能改 target speed；动作空间/目标太窄，HRL 没有发挥空间。
3. 50k/3 seeds/20 episodes 只是 smoke；更长训练可能仍塌缩。
4. 目标速度 {4,6,8} 与 env reward 的 target 6 耦合；选 6 是显然最优。
5. 不是 Option-Critic/HIRO；没有 termination/subgoal relabeling。
6. 未接 CARLA，不能外推。

## 6. 下一步

- 若继续 HRL：换成 lane/route/换道/停车等更丰富 option，低层用 residual PPO 而不是固定 base；先固定低层只学高层。
- 否则回到 flat residual + shield；r16 真数据优先。
- 仍 CPU-only，不接 CARLA。
