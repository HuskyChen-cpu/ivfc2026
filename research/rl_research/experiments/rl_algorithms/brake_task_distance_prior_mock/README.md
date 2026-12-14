# Distance-aware brake prior + comfort metrics（mock，CPU）

**CPU；距离/物理刹车先验 + 固定 bias 对照。结果：距离先验能 100% 停在目标附近，但“停得准”不等于“停得舒服”——固定 bias=.5 的峰值减速度和 brake 变化率反而更低。**

这是对 Round 148 “固定刹车先验 20k 500/500，但停得更早/更重”的跟进：用 `v²/(2d)` 计算到目标停车点的所需减速度，比较固定 bias 与距离先验的停车位置、max decel、brake 变化率，并训练 PPO+physics prior 20k × 5 seeds。

后续 `brake_task_capped_prior_mock/` 给 physics 先验加了 brake cap：cap=.40 时规则/PPO 20k 都保持 100%，max decel 从 6.49/6.37 降到 3.94/3.90；cap=.30 会欠刹。

## 1. 设计

- 复用 `brake_task_mock` stop 任务：50 m 后 target=0，50–65 m 内 `speed<=0.75` 成功；
- 先验只在 `progress >= 50` 后启用：
  - `fixed`：`brake += bias`；
  - `physics`：`d = max(stop_target - progress, 0.5)`，`a_req = v²/(2d)`，`brake = max(brake, clip(a_req / assumed_decel, 0, 1))`；
- 规则扫描：fixed .50/.75；physics target 58/60/62，assumed_decel 2.5；physics target 60，assumed_decel 5.0；
- PPO：α=.25，20k × 5 seeds，physics target 60 / assumed 2.5；
- 每个条件 20 episodes，brake gain 2.5/3.5/5/6.5/7.5；
- 指标：success、stop progress、max decel（由 `Δspeed/0.1s` 估计）、mean `|Δbrake|`（jerk proxy）、reward。

## 2. 运行

```bash
cd experiments/rl_algorithms/brake_task_distance_prior_mock

# 规则 / 物理先验扫描
MODE=rule ../../../envs/rl_smoke/bin/python run.py > run_rule.log 2>&1

# PPO + physics prior（20k × 5 seeds）
MODE=ppo PRIOR=physics TARGET=60 ASSUMED=2.5 \
  SEEDS=0,1,2,3,4 TRAIN_STEPS=20000 \
  ../../../envs/rl_smoke/bin/python run.py > run_ppo_phys60.log 2>&1
```

日志：`run_rule.log`、`run_ppo_phys60.log`。

## 3. 结果

### 3.1 规则先验：停车位置 vs 舒适性

| 先验 | success / 100 | stop 范围 | max decel 范围（mean） | mean \|Δbrake\| | reward 范围 |
|---|---:|---|---:|---:|---:|
| fixed .50 | **100** | 55.0–61.3 | 2.20–4.69（**3.44**） | **0.0048** | -14.5..16.2 |
| fixed .75 | **100** | 53.9–58.8 | 2.80–6.49（4.64） | 0.0076 | -2.1..21.7 |
| physics t58 / a2.5 | **100** | 57.5–58.0 | 3.38–7.35（5.55） | 0.0318 | 1.6..4.0 |
| physics t60 / a2.5 | **100** | 59.5–59.7 | 3.07–6.49（4.75） | 0.0311 | -6.9..-5.9 |
| physics t62 / a2.5 | **100** | 61.5–61.7 | 2.73–5.62（4.22） | 0.0311 | -16.7..-15.6 |
| physics t60 / a5.0 | **0**（全 overshoot） | 65.0–65.1 | 2.50–4.15（3.26） | 0.0507 | -43.0 |

- **距离先验停得很准**：t58/60/62 的 stop 范围都在 ±0.3 m 内。
- **但没有免费舒适性**：physics 的 max decel 和 mean `|Δbrake|` 都高于 fixed .50；fixed .50 的峰值减速度和 brake 变化率最低，代价是停车点随 gain 漂移（55–61 m）。
- **assumed_decel 不能太乐观**：用 5.0 假设时全部 overshoot（final speed ~1.0 m/s），说明低 brake gain/保守估计很重要。
- t62 是距离先验里最温和的：max decel 2.73–5.62、stop 61.5–61.7，但 reward 最低（停得晚、速度惩罚时间长）。

### 3.2 PPO + physics prior（target 60 / assumed 2.5）

| 指标 | 结果 |
|---|---|
| success | **500 / 500**（5 seeds 全 100/100） |
| stop progress（2.5→7.5） | 59.6 / 58.8 / 57.8 / 56.8 / 56.3 |
| max decel（mean） | 2.71 / 3.37 / 4.33 / 5.22 / 5.76 |
| mean \|Δbrake\| | ~0.011（各 gain 0.0106–0.0111） |
| reward（2.5→7.5） | -6.3 / -2.7 / 2.8 / 7.6 / 10.2 |
| brake_mean | .129 / .094 / .070 / .058 / .052 |
| wall | 35.6 s / 5 seeds |

- PPO 仍 500/500，但会**在 physics 先验上继续加刹车**：高 gain 停到 56.3 m（比规则 t60 的 59.6 早），reward 更高。
- 代价：高 gain max decel 到 **6.37**，高于 fixed .50 的 4.69；mean `|Δbrake|` 0.011，高于 fixed .50 的 0.0048。
- 结论：**成功率/停车点与舒适性是不同目标**；PPO 的 reward 仍偏向早停（速度惩罚更少），没有自动产生舒适刹车。

## 4. 结论

1. **距离先验能精确停在目标点**：t58/60/62 都 100%，stop 误差 <0.3 m；但 assumed_decel=5.0 全失败，先验必须用保守刹车能力估计。
2. **“停得准”不等于“停得舒服”**：physics 先验的 max decel 和 brake 变化率都高于 fixed .50；fixed .50 是更温和的简单基线，但停车点随 gain 漂移。
3. **PPO+physics 20k 500/500**：学习会利用先验继续加刹车，reward 更高，但峰值减速度更高；当前 reward 没有 comfort 项，不能把 success 当舒适性证据。
4. **IVFC 建议**：如果用停止线/前车距离先验，先做保守 decel 估计 + brake 上限；同时加 peak decel / jerk / 停车窗口约束，否则 PPO 会学成“尽早重刹”。
5. **仍是 mock**：decel 由 10 Hz 速度差估计，`progress` 代替停止线距离；真实 IVFC 需要感知/规划提供 stop-line/lead distance，并处理误触发。

## 5. 坑

1. **`progress` 不是停止线距离**：mock 用 `progress>=50` 触发；真实要用 target=0/停止线/前车距离，触发错会误刹。
2. **assumed_decel 敏感性**：2.5 保守可用，5.0 全 overshoot；真实 brake gain/载荷未知，固定假设不稳健。
3. **max decel 是速度差估计**：`(v_prev-v)/0.1` 包含 drag，10 Hz 分辨率粗；不是加速度计/ISO 舒适性指标。
4. **`mean |Δbrake|` 只是 jerk proxy**：受 brake rate limit 影响，不等于物理 jerk；需要真实纵向加速度/加加速度。
5. **PPO 会利用先验早停**：reward 只有速度/进度项，早停更省速度惩罚；当前没有 comfort/停车点奖励。
6. **20 episodes/gain、5 seeds**：规则是确定性的，PPO 仍有 seed 方差；不能替代 CARLA。
7. **没有 off-road/交通车**：只测直线 stop，未测前车/红灯/弯道。

## 6. 下一步

- 加 peak decel / jerk / stop-window cost（或 Lagrangian/约束），比较 fixed .50、physics t62、PPO+physics 的舒适性-成功率前沿。
- 用保守 decel 估计 + brake cap（如 .5/.6）重跑 physics，看能否降低高 gain 峰值减速度而不 overshoot。后续已做 capped-prior：cap=.40 保持 100%、max decel 3.94/3.90；cap=.30 欠刹。详见 `brake_task_capped_prior_mock/`。
- 触发换成 target=0/停止线/前车距离，测误触发、延迟和不同 brake gain。
- PPO+physics 补 10 seeds；再做 CARLA 单场景，仍不接主训练。
