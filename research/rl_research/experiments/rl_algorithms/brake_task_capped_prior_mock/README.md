# Capped distance-aware brake prior（mock，CPU）

**CPU；给 physics 刹车先验加 brake 上限。`cap=.40` 时规则和 PPO 20k 都 100%，同时把 max decel 从 uncapped 的 7.35/6.37 降到 3.94/3.90。**  
这是 Round 149 “距离先验停得准但不够舒服”的直接修复：不是换算法，而是给先验加一个保守 brake cap。

后续 `brake_task_adaptive_prior_mock/` 做了在线有效增益估计与 throttle-cut 诊断：不切 throttle 时 adaptive 100/100、max decel 2.03–3.20，但 `g_hat` 不是真实 brake gain；true-gain oracle 反而欠刹（低速 base throttle 压过小 brake）。stop intent 切 throttle 后 oracle true-gain 100/100、max decel 2.19–2.22。详见该目录 README。

## 1. 设计

复用 `brake_task_distance_prior_mock` 的 stop 任务和 physics 先验：

- 50 m 后 target=0，50–65 m 内 `speed<=0.75` 成功；
- `d = target_stop - progress`，`a_req = v²/(2d)`；
- `brake_cmd = min(a_req / assumed_decel, cap)`；
- 规则：fixed .50；physics target 60 / assumed 2.5，cap .30/.35/.40/.50；physics target 62 / assumed 2.5，cap .40；
- PPO：α=.25，20k × 5 seeds，physics target 60 / assumed 2.5 / cap .40；
- 每个条件 20 episodes，brake gain 2.5–7.5；
- 指标：success、stop、max decel（10 Hz 速度差估计）、mean `|Δbrake|`、reward。

## 2. 运行

```bash
cd experiments/rl_algorithms/brake_task_capped_prior_mock

# 规则 cap 扫描
MODE=rule ../../../envs/rl_smoke/bin/python run.py > run_rule.log 2>&1

# PPO + cap .40（20k × 5 seeds）
MODE=ppo PRIOR=physics TARGET=60 ASSUMED=2.5 CAP=0.40 \
  SEEDS=0,1,2,3,4 TRAIN_STEPS=20000 \
  ../../../envs/rl_smoke/bin/python run.py > run_ppo_cap040.log 2>&1
```

日志：`run_rule.log`、`run_ppo_cap040.log`。

## 3. 结果

### 3.1 规则：cap 阈值

| 先验 | success / 100 | stop 范围 | max decel 范围（mean） | mean \|Δbrake\| |
|---|---:|---|---:|---:|
| fixed .50 | **100** | 55.0–61.3 | 2.20–4.69（3.44） | **0.0048** |
| physics cap .30 | **80**（2.5 失败） | 59.5–65.0 | 1.70–3.19（2.44） | 0.0109 |
| physics cap .35 | **100** | 59.5–64.0 | 1.83–3.56（2.69） | 0.0165 |
| physics cap .40 | **100** | 59.5–63.0 | 1.95–3.94（2.94） | 0.0181 |
| physics cap .50 | **100** | 59.5–61.4 | 2.20–4.69（3.44） | 0.0229 |
| physics t62 cap .40 | **100** | 61.5–63.0 | 1.95–3.94（2.94） | 0.0231 |

- `cap=.30` 在 gain 2.5 制动力不够，全部 overshoot；`cap=.35` 刚够，但低 gain stop 64.0 m，离 65 m 上限只有 1 m。
- `cap=.40` 是更稳的折中：低 gain stop 63.0 m（2 m 余量），max decel ≤3.94。
- `cap=.50` 更接近 uncapped，max decel 回到 4.69；停得更早（低 gain 61.4）。
- 与 uncapped physics t60 比：max decel 6.49→3.94（cap .40），mean `|Δbrake|` .0311→.0181；固定 .50 的 mean `|Δbrake|` 仍最低（.0048），但高 gain max decel 4.69。

### 3.2 PPO + cap .40（20k × 5 seeds）

| 指标 | 结果 |
|---|---|
| success | **500 / 500**（5 seeds 全 100/100） |
| stop progress（2.5→7.5） | 61.0 / 59.3 / 58.0 / 57.0 / 56.4 |
| max decel（mean） | 1.86 / 2.26 / 2.85 / 3.45 / 3.84 |
| mean \|Δbrake\| | 0.0045–0.0061 |
| reward（2.5→7.5） | -13.9 / -5.3 / +1.0 / +6.3 / +9.2 |
| brake_mean | .113 / .090 / .067 / .056 / .050 |
| wall | 39.8 s / 5 seeds |

对比 uncapped PPO+physics（Round 149）：

| 设置 | success | max decel | mean \|Δbrake\| | reward（2.5→7.5） |
|---|---:|---|---:|---|
| uncapped PPO | 500/500 | 2.71–6.37 | .0106–.0111 | -6.3/-2.7/+2.8/+7.6/+10.2 |
| **capped .40 PPO** | **500/500** | **1.86–3.90** | **.0045–.0061** | -13.9/-5.3/+1.0/+6.3/+9.2 |

- cap 明显降低峰值减速度和 brake 变化率，同时保持 500/500。
- 代价是 reward 降低（低 gain 从 -6.3 到 -13.9），因为停得更晚/更柔和；这是**舒适性–效率 tradeoff**，不是免费提升。
- PPO 仍会在 cap 内继续加刹车：高 gain stop 56.4 m（规则 cap .40 是 59.5），但 max decel 仍 ≤3.90。

## 4. 结论

1. **给 physics 先验加 brake cap 是有效的舒适性约束**：cap .40 让规则和 PPO 20k 都 100%，max decel 从 6.49/6.37 降到 3.94/3.90。
2. **cap 不能太低**：cap .30 在低 gain 失败；cap .35 虽 100%，但低 gain 停车点 64.0 m，余量太小。cap .40 是更稳的折中。
3. **PPO+cap .40 的 reward 更低**：更柔和的刹车需要更长时间/更晚停；当前 reward 仍偏速度/进度，不能把 success 当舒适性。
4. **固定 .50 仍是简单强基线**：100%，mean `|Δbrake|` 最低，但高 gain max decel 4.69；cap .40 PPO 峰值更低但 brake 变化更多、reward 更低。
5. **IVFC 建议**：停止线/前车距离先验 + 保守 decel 估计 + brake cap（约 .4，需按真实 brake 能力校准）；再叠加 peak decel/jerk/stop-window cost，做“成功率–舒适性”前沿。
6. **仍是 mock**：cap 是命令上限，不是物理减速度约束；low gain 的 stop 63.0/61.0 仍接近 65 m 上限；未接 CARLA。

## 5. 坑

1. **cap=.40 是看规则结果后选的**：不是预注册；换 brake gain/载荷/速度可能要到 .45–.55 或需要自适应 cap。
2. **cap 是 brake 命令，不是 decel 约束**：实际减速度 = cap × max_decel + drag；低 gain 时 cap .35 才勉强够，高 gain 时仍可能偏重。
3. **cap .35 低 gain 太靠近 65 m**：stop 64.0 m，只有 1 m 余量；20 episodes 不能保证所有 seed/速度。
4. **max decel 由 10 Hz 速度差估计**：含 drag，分辨率粗；不是加速度计/ISO 舒适性指标。
5. **mean `|Δbrake|` 只是 jerk proxy**：受 rate limit 影响；真实 jerk 还要看纵向加速度变化。
6. **reward 仍偏早停/速度**：PPO 会利用 cap 内空间继续加刹车；需要显式 comfort cost/约束，而不是只靠 cap。
7. **20 episodes/gain、5 seeds、单场景**：未测前车/红灯/弯道/不同载荷；未接 CARLA。

## 6. 下一步

- 扫 cap .38/.40/.42/.45 + target 60/62，做成功率–max decel–reward 的 Pareto；再用 10 seeds 复核。
- 加 peak decel / jerk / stop-window cost 或 Lagrangian 约束，比较 fixed .50、cap .40 rule、cap .40 PPO。
- 自适应 cap：按估计 brake gain/载荷/速度调整，避免低 gain 欠刹、高 gain 过刹。
- 触发换成 `target_speed==0`/停止线/前车距离，测误触发和延迟；之后 CARLA 单场景，仍不接主训练。
