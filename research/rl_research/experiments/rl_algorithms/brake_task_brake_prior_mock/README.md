# Brake prior / fixed rule for brake-required stop（mock，CPU）

**CPU；固定刹车先验 + PPO/规则基线。核心结果：停车目标出现后加固定 brake，PPO 20k × 5 seeds 从 200/500 提到 500/500；固定规则 bias=0.5 单独也 100%。**

这是 Round 147 “PPO seed 双峰、50k 仍 seed4 不刹车”的机制检查：到底是 PPO 没能力，还是动作探索/先验问题？同时补了 100k 无先验对照：**100k 时 seed4 也学会了，PPO 500/500**。

后续 `brake_task_distance_prior_mock/` 做了距离/物理先验与舒适性跟进：physics t58/60/62 都能 100% 停在目标点，但 fixed .5 的 max decel/mean `|Δbrake|` 反而更低；详见该目录 README。

## 1. 设计

复用 `brake_task_mock` 的 stop 任务：

- 前 50 m target speed=6；50 m 后 target=0，base 松油门；
- 成功：50–65 m 内 `speed <= 0.75`；>65 m 仍 >0.75 算 overshoot；
- 奖励：前 50 m 用 env reward；50 m 后 `0.1Δprogress -0.5 speed -0.2|lat| -0.05|steer| -0.05|Δsteer|`；成功 +5、overshoot -5；
- 本实验在 `progress >= 50` 后给 brake 维加固定 `brake_bias`：
  `action[1] = clip(base_brake + α·residual_brake + bias, 0, 1)`；
- 规则模式：zero residual，只测 bias；
- PPO 模式：residual PPO α=.25，20k × 5 seeds，训练和评估使用同一个 bias；
- 评估：brake gain 2.5/3.5/5.0/6.5/7.5，20 episodes/gain。

## 2. 运行

```bash
cd experiments/rl_algorithms/brake_task_brake_prior_mock

# 固定规则 bias 扫描（无 RL）
MODE=rule ../../../envs/rl_smoke/bin/python run.py > run_rule.log 2>&1

# PPO + 固定刹车先验（20k × 5 seeds）
MODE=ppo BIAS=0.25 SEEDS=0,1,2,3,4 TRAIN_STEPS=20000 \
  ../../../envs/rl_smoke/bin/python run.py > run_ppo_b025.log 2>&1
MODE=ppo BIAS=0.50 SEEDS=0,1,2,3,4 TRAIN_STEPS=20000 \
  ../../../envs/rl_smoke/bin/python run.py > run_ppo_b050.log 2>&1
```

日志：`run_rule.log`、`run_ppo_b025.log`、`run_ppo_b050.log`。

## 3. 结果

### 3.1 固定规则：bias 阈值很明显

| brake bias | 2.5 | 3.5 | 5.0 | 6.5 | 7.5 | stop 距离（2.5→7.5） |
|---:|---:|---:|---:|---:|---:|---|
| 0.00 | 0/20 | 0/20 | 0/20 | 0/20 | 0/20 | 65.2（全 overshoot） |
| 0.10 | 0/20 | 0/20 | 0/20 | 0/20 | 0/20 | 65.0–65.2 |
| 0.25 | **0/20** | 20/20 | 20/20 | 20/20 | 20/20 | 63.9 / 61.1 / 59.2 / 58.3 |
| 0.50 | **20/20** | 20/20 | 20/20 | 20/20 | 20/20 | 61.3 / 59.0 / 56.9 / 55.6 / 55.0 |
| 0.75 | **20/20** | 20/20 | 20/20 | 20/20 | 20/20 | 58.8 / 56.9 / 55.3 / 54.3 / 53.9 |

- `bias=0.5` 是**最小全 gain 鲁棒**的固定规则；`0.25` 在 gain 2.5 时制动力不够（stop 65.1，final speed 1.88）。
- `bias=0.75` 更早停、reward 更高（2.5→7.5：-2.1/+7.2/+14.9/+19.6/+21.7），但刹车更重。
- 规则 wall ~2 s；无训练。

### 3.2 PPO + 刹车先验：20k 直接 500/500

| 设置 | success / total | 逐 seed | stop 距离（2.5→7.5） | reward mean（2.5→7.5） |
|---|---:|---|---|---|
| PPO α=.25 + bias .25，20k | **500 / 500** | 5/5 seeds 全 100/100 | 59.4 / 57.4 / 55.7 / 54.6 / 54.1 | -5.5 / +4.6 / +13.4 / +18.7 / +21.2 |
| PPO α=.25 + bias .50，20k | **500 / 500** | 5/5 seeds 全 100/100 | 57.2 / 55.6 / 54.3 / 53.6 / 53.2 | +7.4 / +15.3 / +21.9 / +25.7 / +27.6 |

- 两个 bias 都让**之前完全不刹车的 seed4** 变成 100/100。
- PPO 不是简单“靠 bias 混过去”：它会在此前基础上继续加刹车，stop 比固定规则更早，reward 更高。
- 代价是 brake_mean 更高（bias .25：.127→.062；bias .50：.147→.065），需要 jerk/comfort 评估。
- PPO + bias 20k wall ~33 s / 5 seeds（单个 bias），比 100k 无先验 132.8 s 省约 4×。

### 3.3 100k 无先验：seed4 也学会

在 `brake_task_ppo20k_mock/` 追加：

| 预算 | success / total | 逐 seed |
|---|---:|---|
| 20k | 200 / 500 | seed 0/3 全成功；1/2/4 全失败 |
| 50k | 380 / 500 | seed 0/2/3 全成功；seed1 仅 2.5 失败；seed4 仍 0/100 |
| **100k** | **500 / 500** | 5/5 seeds 全 100/100 |

- 100k 无先验的 stop：2.5 约 63.4–63.8；3.5 61.0–61.3；5.0 58.6–58.9；6.5 57.0–57.4；7.5 56.4–56.6。
- 所以 seed4 不是“无能力”，20k/50k 的失败至少部分是**预算/探索**；100k 才收敛。
- 但 100k 是 SAC 20k 的 5× 预算；加刹车先验把 PPO 拉回 20k，更划算。

## 4. 结论

1. **PPO 的 seed 双峰主要是动作探索/先验问题**：一个简单的“stop 目标出现后加 brake”先验，让 20k PPO 从 200/500 提到 **500/500**。
2. **固定规则本身就很强**：bias=0.5 在所有 gain 上 20/20，bias=0.25 只差最低 gain；这类 stop 任务不应先假设“必须端到端 RL”。
3. **100k 无先验也能 500/500**：seed4 的失败是预算/探索，不是该 seed 永远学不会；但 100k 比 PPO+prior 20k 贵约 4×。
4. **PPO+prior 优于固定规则**：学到的策略会在先验上继续加刹车，stop 更早、reward 更高；但 brake_mean 更高，舒适性未测。
5. **场景特定**：先验只在 target=0/停车意图时启用；不能套到 speed-tracking/弯道。IVFC 可用 route/decision token/停止线/前车距离触发，而不是 `progress>=50`。
6. **SAC 仍是强对照**：SAC 20k 3 seeds 300/300；PPO+prior 20k 5 seeds 500/500，但 PPO 用了任务先验，不能说是纯算法优势。
7. **不是 CARLA**：mock 10 维/3 维、rolling stop 0.75 m/s、20 episodes/gain。

## 5. 坑

1. **规则用 ground-truth progress 触发**：真实 IVFC 没有 `progress>=50` 这个量；要换成 target_speed=0、停止线距离、红灯/前车停止意图。触发错会误刹。
2. **固定 bias 对 gain 敏感**：bias=0.25 在 2.5 失败、3.5+ 成功；bias=0.5 全成功但刹车更重。真实 brake 增益/载荷变化更大，固定值不稳健。
3. **没有 jerk/comfort**：PPO+bias 停得更早（53–57 m）、brake_mean 更高；可能更颠。需要加 jerk/减速度 cost 或限制 stop 窗口。
4. **20 episodes/gain、5 seeds**：success 是二值；100% 方向强，但仍需更多 seeds/CARLA。
5. **先验是执行层加的，不是策略参数**：策略可以学习抵消/放大；这仍是“动作先验”，不是严格的 safety shield。
6. **100k 只测了一组 seeds**：seed4 在 100k 学会，不能保证所有 seed 都这样；但足以否定“20k/50k 失败=无能力”。
7. **规则基线没有转向学习**：steer 仍由 base controller；stop 场景足够，但换道/避障不适用。

## 6. 下一步

- 把触发从 `progress>=50` 换成 `target_speed==0`/停止线距离/前车距离，测误触发和延迟。
- 加 jerk/减速度/停车窗口 cost，比较 rule bias .5/.75 与 PPO+bias 的舒适性；不要只看 success。
- 动态先验：按 speed、brake gain、载荷调整 bias；或学一个小的 brake gate，而不是固定 0.5。距离先验/舒适性对照见 `brake_task_distance_prior_mock/`：停得准不等于停得舒服，下一步加 peak decel/jerk/stop-window cost。
- PPO+bias 补 10 seeds；再做 CARLA 单场景（仍不接主训练）。
- 与 SAC 20k 在同 seeds/同 episodes 下对齐，区分“先验收益”与“算法收益”。
