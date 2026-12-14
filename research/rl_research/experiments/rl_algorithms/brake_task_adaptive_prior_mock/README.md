# Adaptive distance brake prior + stop-intent throttle cut（mock，CPU）

**CPU；规则 + PPO 20k 消融；关键发现：停车意图下必须切 throttle，且 cut 单独不够，低 gain 还需要刹车先验。** 不切 throttle 时，低速 base throttle creep 会压过小的 brake 命令，连 true-gain oracle 都欠刹；切掉 throttle 后，true-gain 距离先验 100%、max decel 仅 2.19–2.22，在线 `g_hat` 也恢复到接近真实 gain。PPO 20k：no prior+cut **380/500**（2.5 仍 0/100），adaptive+cut **500/500**、max decel 1.78–3.13。

这是 Round 150 “固定 cap .40 可用但对 brake gain 敏感”的跟进：先做在线有效增益估计，再诊断为什么 true-gain oracle 反而失败。结论不是“再调一个 gain”，而是 **stop intent 下 base controller 的 throttle 必须置零/让 brake 优先**。

## 1. 设计

- 复用 stop 任务：50 m 后 target=0，50–65 m 内 `speed<=0.75` 成功；
- 先验只在 `progress >= 50` 后启用；
- 距离目标 60 m，`a_des = v²/(2d)`；
- `adaptive`：`a_brake = max(a_des - 0.15v, 0)`，`brake = min(a_brake / g_hat, cap)`；
- 在线估计：`a_obs = (v_prev-v)/0.1`，`g_sample = (a_obs - 0.15v_prev)/max(brake_prev, .05)`，`g_hat ← (1-α)g_hat + α·clip(g_sample,1,9)`，α=.2；
- `cut_throttle=True`：`progress>=50` 后把 base throttle 强制置 0；
- 规则变体：
  - fixed .5；
  - adaptive init 4.0 / 2.5 / 6.0，cap .50；
  - adaptive init 4.0，cap .40；
  - `oracle`/`oracle_raw`：真实 `max_decel` 作 gain（特权对照）；
  - `adaptive_raw`：不扣 drag 的简单距离律；
  - 另跑 `oracle`/`oracle_raw`/`adaptive_raw` + throttle cut；
- 每个条件 20 episodes，brake gain 2.5–7.5；
- 指标：success、stop、max decel、mean `|Δbrake|`、最终 `g_hat`。

## 2. 运行

```bash
cd experiments/rl_algorithms/brake_task_adaptive_prior_mock

# 不切 throttle
MODE=rule ../../../envs/rl_smoke/bin/python run.py > run_rule_raw.log 2>&1

# stop intent 后切 throttle
MODE=cut ../../../envs/rl_smoke/bin/python run.py > run_cut.log 2>&1
```

日志：`run_rule_raw.log`、`run_cut.log`。

## 3. 结果

### 3.1 不切 throttle：adaptive 100%，但 g_hat 被压缩

| 先验 | success / 100 | stop 范围 | max decel 范围（mean） | mean \|Δbrake\| | reward 范围 |
|---|---:|---|---:|---:|---:|
| fixed .50 | **100** | 55.0–61.3 | 2.20–4.69（3.44） | **0.0048** | -14.5..16.2 |
| adaptive init 4.0 / cap .50 | **100** | 60.5–62.1 | 2.05–3.20（2.55） | 0.0154–0.0214 | -18.5..-10.9 |
| adaptive init 2.5 / cap .50 | **100** | 60.4–61.6 | 2.20–4.55（3.31） | 0.0119–0.0245 | -16.1..-14.1 |
| adaptive init 6.0 / cap .50 | **100** | 60.7–62.5 | **2.03–2.48（2.17）** | 0.0143–0.0214 | -20.3..-11.6 |
| adaptive init 4.0 / cap .40 | **100** | 60.6–63.4 | **1.88–3.20（2.48）** | 0.0130–0.0214 | -25.1..-11.4 |
| adaptive_raw cap .50 | **100** | 60.4–61.7 | 2.20–4.69（3.41） | 0.0145–0.0238 | -16.7..-10.1 |
| oracle_raw（true max_decel） | **20**（仅 2.5 成功） | 61.4 / 65.0+ | 2.20–3.08 | 0.0300–0.0694 | -14.9..-43.1 |

- adaptive 全部 100%，stop 稳定在 60–63 m；init 6.0 / cap .50 的 max decel 最低（2.03–2.48）。
- fixed .50 的 brake 变化率最低（.0048），但高 gain max decel 4.69；adaptive 峰值更低，但 brake 连续调节更多。
- **true-gain oracle 反而失败**（扣 drag 全 0/100；不扣 drag 只 2.5 成功），这提示问题不在“gain 估得不够大”，而在 base controller。

### 3.2 不切 throttle 时 g_hat 被压缩

adaptive（init 4.0/cap .50）的最终 `g_hat`：

| 真实 brake gain | 2.5 | 3.5 | 5.0 | 6.5 | 7.5 |
|---|---:|---:|---:|---:|---:|
| `g_hat`（不切 throttle） | 1.77 | 2.05 | 2.41 | 2.76 | 2.89 |

`g_hat` 随真实 gain 单调上升，但明显压缩（7.5 → 2.89），**不是物理 brake gain 估计**；它把 drag、throttle/brake 互斥、rate limit、离散化都吸收进了一个反馈缩放。

### 3.3 原因：低速 base throttle 会压过 brake

base controller：

```text
throttle = clip(0.45 + 0.25 * (target_speed - speed), 0, 1)
```

`target_speed=0` 时，只要 `speed < 1.8 m/s`，throttle 就 >0。env 的互斥规则是 `if throttle >= brake: brake=0`，所以：

- 不切 throttle 时，高 gain 下 true-gain 距离律算出的 brake 命令很小（例如 7.5 gain 时 ~0.1–0.2）；
- 低速时 throttle creep（最高 0.45）大于 brake，互斥把 brake 清零；
- 车被“推着”越过 65 m，final speed ~0.9–1.1，oracle 失败；
- fixed .5 之所以稳，是因为 .5 始终大于 throttle creep；adaptive 之所以能救，是因为 `g_hat` 偏小、命令更大。

**这是 base controller/动作后处理问题，不是 RL 或 gain 估计问题。**

### 3.4 stop intent 后切 throttle：true-gain oracle 直接 100%

| 先验 + throttle cut | success / 100 | stop 范围 | max decel 范围（mean） | mean \|Δbrake\| | reward 范围 | g_hat（2.5→7.5） |
|---|---:|---|---:|---:|---:|---|
| oracle（true gain，扣 drag） | **100** | 60.1–61.4 | **2.19–2.22（2.20）** | 0.0035–0.0075 | -15.3..-8.5 | — |
| oracle_raw（true gain，不扣 drag） | **100** | 59.6–61.4 | 2.20–3.13（2.61） | 0.0042–0.0072 | -14.9..-6.4 | — |
| adaptive_raw + cut | **100** | 59.7–61.5 | 2.20–4.69（3.41） | 0.0075–0.0091 | -15.7..-7.0 | 2.70/3.67/5.39/7.22/8.47 |

- 切 throttle 后，true-gain oracle 100%，max decel 仅 **2.19–2.22**，stop 60.1–61.4；这是目前最干净的“距离先验 + 已知增益”结果。
- adaptive_raw 的 `g_hat` 也恢复到 **2.70/3.67/5.39/7.22/8.47**（真实 2.5–7.5），不再被 throttle creep 压缩；说明之前的偏差主要来自 base controller 互斥。
- adaptive_raw+cut 的高 gain max decel 仍到 4.69，因为 `g_hat` 在起始阶段偏低/命令偏大；oracle 更温和。

### 3.5 PPO 20k 消融：cut 单独不够，prior+cut 才 500/500

| 设置（20k × 5 seeds） | success / 500 | 逐 gain 成功 | max decel | stop | reward |
|---|---:|---|---:|---|---:|
| no cut / no prior（Round 147） | 200/500 | 2.5–7.5 都 40/100 | 2.71–6.37 | 56.3–59.6 | -6.3..10.2 |
| **cut / no prior** | **380/500** | 2.5 **0/100**、3.5 80/100、5/6.5/7.5 100/100 | 1.09–2.56 | 59.0–65.1 | -43.1..-3.0 |
| **cut / adaptive init 4.0 cap .50** | **500/500** | 全 gain 100/100 | **1.78–3.13** | 59.9–61.0 | -14.7..-9.3 |
| no cut / cap .40（Round 150） | 500/500 | 全 gain 100/100 | 1.83–3.90 | 56.4–61.0 | -13.9..9.2 |

- **cut 单独把 PPO 从 200/500 提到 380/500**，但 gain 2.5 仍 **0/100**：没有先验时 PPO 在低 gain 学不到足够刹车（max decel 1.09–1.49）。
- **cut + adaptive prior 20k 500/500**，max decel 1.78–3.13，stop 59.9–61.0；`g_hat` 2.23/3.09/4.52/6.08/7.16，接近真实 2.5–7.5。
- 对比 no cut + cap .40：同样 500/500，但 cap .40 高 gain max decel 3.90，adaptive+cut 3.13；cut+adaptive 更温和，reward 更低（-14.7..-9.3 vs -13.9..9.2）。
- 所以 **throttle cut 和刹车先验缺一不可**：cut 修低速互斥，先验修低 gain 制动量。

### 3.6 PPO+adaptive+cut 10-seed 稳定性

| 设置 | success / 1000 | 逐 seed | max decel | stop | reward |
|---|---:|---|---:|---|---:|
| PPO 20k + adaptive init 4.0 / cap .50 + cut | **1000/1000** | 10/10 seeds 全 100/100 | 1.77–3.13 | 59.7–61.0 | -14.6..-8.0 |

- 每个 gain 都是 **200/200**；`g_hat` 2.23/3.10/4.53/6.04/7.07。
- 5-seed 的 500/500 不是运气；10 seeds 仍是 100%。wall 90.4 s / 10 seeds。

### 3.7 stop 触发延迟 sweep（规则；cut 后）

延迟 N 步 = 目标出现后 N×0.1 s 才切 throttle/启用 brake 先验：

| 先验 | 0 步 | 2 步 | 5 步 | 10 步 | 15 步 | 20 步 |
|---|---:|---:|---:|---:|---:|---:|
| fixed .50 | 100/100 | 100/100 | 100/100 | **60/100** | 20/100 | 0/100 |
| adaptive cap .50 | 100/100 | 100/100 | 100/100 | **60/100** | 7/100 | 0/100 |

- **≤5 步（0.5 s）延迟仍 100/100**：fixed stop 58.3–64.5，adaptive 60.0–64.7。
- **10 步（1.0 s）只有高 gain 能救**：2.5/3.5 全 0/20，5/6.5/7.5 全 20/20；整体 60/100。
- **15 步几乎全失败**：adaptive 仅 7/100（7.5 gain），fixed 20/100（7.5 gain）；20 步全 0/100。
- fixed .5 和 adaptive 的延迟曲线几乎一样：**延迟是 controller/触发层问题，不是先验算法问题**；低 gain 对延迟最敏感。

### 3.8 delay-aware PPO：训练随机化只能小幅救 1.0 s 延迟

训练时随机 stop 延迟 0–10 步（`delay_max=10`），评估 0/2/5/10 步；对照立即触发训练（`delay_max=0`），各 5 seeds。

| 训练 | eval delay 0 | 2 | 5 | 10 | delay 10 逐 gain |
|---|---:|---:|---:|---:|---|
| 立即触发（delay_max=0） | 500/500 | 500/500 | 500/500 | **382/500** | 2.5 **2/100**、3.5 80/100、5/6.5/7.5 100/100 |
| 随机 0–10 步（delay_max=10） | 500/500 | 500/500 | 500/500 | **405/500** | 2.5 **25/100**、3.5 80/100、5/6.5/7.5 100/100 |

- 训练时随机化**不损害** 0/2/5 步（都 500/500），1.0 s 延迟从 382→405/500（+23），主要来自 gain 2.5 的 2→25/100。
- 但 gain 2.5 仍有 **75/100 失败**，gain 3.5 仍 80/100；**训练随机化不能创造停车距离**：1.0 s 延迟在 6 m/s 下多走约 6 m，低 gain 在剩余 ~9 m 内物理上停不住。
- delay 10 时 stop 62.6–62.8、max decel 2.08–4.68；高 gain 仍 100%，低 gain 是瓶颈。
- 结论：**1.0 s 延迟不能靠 delay-aware 训练单独解决，必须提前触发/降速/增大制动能力**；0.5 s 内仍可靠。

### 3.9 提前触发：6 m（约 1 s）可以完全补偿 1.0 s 延迟

把 stop 意图提前 `early_margin` 米（0/3/6 m，6 m/s 下约 0/0.5/1.0 s），再叠加 0/10 步延迟；规则 fixed .5 与 adaptive cap .50，均 cut。

| 先验 | early | delay 0 | delay 10 |
|---|---:|---:|---:|
| adaptive cap .50 | 0 m | 100/100，stop 60.0–61.8，max 2.05–3.20 | **60/100**，stop 61.9–65.2 |
| adaptive cap .50 | 3 m | 100/100，stop 59.9–60.3，max 1.68–2.26 | **92/100**，stop 60.0–64.9（2.5 12/20） |
| adaptive cap .50 | 6 m | 100/100，stop 59.9，max **1.35–1.68** | **100/100**，stop 60.0–62.2，max 2.08–3.45 |
| fixed .50 | 0 m | 100/100，stop 55.0–61.3 | **60/100** |
| fixed .50 | 3 m | 100/100，stop 52.1–58.3 | **97/100** |
| fixed .50 | 6 m | **60/100**（6.5/7.5 停太早，<50 m） | **100/100**，stop 55.5–61.8 |

- **adaptive + early 6 m + 1.0 s 延迟 = 100/100**，max decel 2.08–3.45；即使没有延迟也 100%，max decel 仅 1.35–1.68。
- early 3 m 不够：1.0 s 延迟下整体 92/100，低 gain 2.5 只有 12/20。
- fixed .50 + early 6 m 在 **无延迟**时只有 60/100：高 gain（6.5/7.5）从 44 m 就开始固定刹车，停在 50 m 之前；延迟 10 步反而把停车点推回窗口内，所以 100/100。**固定 bias 的 early margin 必须和延迟匹配，很脆。**
- adaptive 的距离目标（60 m）会让 early 触发只“提前开始、仍停在 60 m”，因此对未知延迟更稳。

### 3.10 PPO + early 6 m：delay 0/10 都 1000/1000

PPO 20k × 5 seeds，adaptive init 4.0 / cap .50 / cut / early 6 m；评估 delay 0 与 10 步：

| 指标 | delay 0 | delay 10 |
|---|---:|---:|
| success | **500/500** | **500/500** |
| stop | 58.7 | 59.9 |
| max decel | **1.08–2.72（mean 1.46）** | **1.69–3.32（mean 2.28）** |
| mean \|Δbrake\| | .0027 | .0048 |
| reward | -4.0 | -8.9 |
| `g_hat` | 4.69 | 4.53 |

- 每个 gain 都是 100/100；**early 6 m 让 PPO 在 1.0 s 延迟下也 100%**，对比无 early 的 PPO delay10 382/500、delay-aware 405/500。
- max decel 比无 early PPO 更低（delay0 1.08–2.72 vs 1.77–3.13；delay10 1.69–3.32），reward 也更好（-4.0/-8.9 vs -10..-14）。
- PPO 仍会在 distance prior 上略加刹车：stop 58.7/59.9，未停太早；rule early6 的 stop 59.9/60.0–62.2。
- 结论：**early trigger + PPO + adaptive prior 是本 mock 目前最好的 20k 组合**；但 early 6 m 是按 6 m/s/1 s 选的，真实需 `v×latency` 动态提前。

### 3.11 PPO+early6 10 seeds：2000/2000

| 指标 | delay 0 | delay 10 |
|---|---:|---:|
| success | **1000/1000** | **1000/1000** |
| stop | 58.5 | 60.0 |
| max decel | **1.08–2.72（mean 1.52）** | **1.69–3.41（mean 2.34）** |
| mean \|Δbrake\| | .0027 | .0050 |
| reward | -2.5 | -8.5 |
| `g_hat` | 4.71 | 4.55 |

5-seed 的 1000/1000 在 10 seeds 上复现为 2000/2000；wall 97.5 s。

### 3.12 速度 × early margin × cap：8 m/s 不是“时机问题”，是制动力问题

adaptive cap .50，cut，规则；speed 4/6/8，delay 0/5/10，early 模式 none/fixed6/dynamic=`speed×delay×0.1`：

| speed | 模式 | delay 0 | delay 5 | delay 10 |
|---:|---|---:|---:|---:|
| 4 | none | 100/100 | 100/100 | 100/100 |
| 4 | fixed6 | 100/100 | 100/100 | 100/100 |
| 4 | dynamic | 100/100 | 100/100 | 100/100 |
| 6 | none | 100/100 | 100/100 | **60/100** |
| 6 | fixed6 | 100/100 | 100/100 | 100/100 |
| 6 | dynamic | 100/100 | 100/100 | 100/100 |
| 8 | none | **80/100** | **59/100** | **0/100** |
| 8 | fixed6 | **100/100** | **97/100** | **60/100** |
| 8 | dynamic | **80/100** | **80/100** | **80/100** |

- speed 4/6：early 6 m / dynamic 都能 100；4 m/s 即使不提前也 100（15 m 窗口足够）。
- speed 8：**adaptive/dynamic 始终 80/100，唯一失败是 gain 2.5（0/20）**；no delay 也失败，说明不是触发时机，而是 cap .50 的制动力不足。fixed6 用固定 .5 brake，delay0/5 能到 100/97，但 delay10 低 gain 仍 60/100。
- speed8 cap 扫描（adaptive，early 0/8 m）：
  - cap .50：early0 delay0 80、early8 delay0 100、early8 delay10 **80**
  - cap .60：early8 delay0 100、delay10 **91**
  - cap .70：early8 delay0 **100**、delay10 **100**；cap .70 early0 delay10 仅 18/100
- **结论：8 m/s + 低 gain 需要更高 brake cap（约 .7）和 early8（约 1 s）**；只做 `v×latency` 提前、cap 仍 .5 不够。cap/early 必须随速度/制动能力调整，单一固定规则不能覆盖 4–8 m/s。

### 3.13 速度自适应规则：4/6/8 m/s × delay 0/5/10 全 100/100

规则：`cap = .50 (4/6 m/s) / .70 (8 m/s)`，`early = max(6, v×latency)`，adaptive distance prior + cut。

| speed | cap | early（delay 0/5/10） | success | max decel |
|---:|---:|---|---:|---:|
| 4 | .50 | 6 / 6 / 6 m | **100/100** | 0.74–1.37 |
| 6 | .50 | 6 / 6 / 6 m | **100/100** | 1.35–3.45 |
| 8 | .70 | 6 / 6 / 8 m | **100/100** | 2.16–4.93 |

- 合计 **900/900**；这是目前覆盖 4–8 m/s、0–1.0 s 延迟最稳的规则。
- 4/6 m/s 用 cap .50；8 m/s 必须 cap .70，且 1.0 s 延迟要 early8。
- 代价：8 m/s + delay10 的 max decel 到 4.93，比 4/6 m/s 高；舒适性仍需 cost。

### 3.14 PPO 8 m/s + cap .70 + early8：993/1000

PPO 20k × 5 seeds，target speed 8 m/s，adaptive/cut/cap .70/early8：

| 指标 | delay 0 | delay 10 |
|---|---:|---:|
| success | **500/500** | **493/500** |
| stop | 59.5 | 61.2 |
| max decel | 1.92–2.96（mean 2.28） | 2.83–5.29（mean 3.94） |
| mean `|Δbrake|` | .0060 | .0108 |
| reward | -13.0 | -20.7 |
| wall | 45.5 s / 5 seeds | |

- delay10 唯一失败是 gain 2.5：**93/100**（seed0 有 7/20 失败）；其他 gain 全 100。
- 对比规则 speed-adapt：8 m/s delay10 规则 100/100，PPO 99.3%；PPO 的 max decel 更高（5.29 vs 4.93），reward 更低。
- 结论：8 m/s + 1.0 s 延迟是当前边界；PPO 很接近但未完全稳，规则/固定 fallback 更可靠。

### 3.15 PPO 8 m/s + cap .75 + early9：1000/1000

上轮 PPO 8 m/s cap .70/early8 是 993/1000；把 cap 提到 .75、early 提到 9 m 后：

| 指标 | delay 0 | delay 10 |
|---|---:|---:|
| success | **500/500** | **500/500** |
| stop | 59.2 | 60.6 |
| max decel | 1.73–3.00（mean 2.11） | 2.72–5.08（mean 3.71） |
| mean \|Δbrake\| | .0060 | .0106 |
| reward | -11.6 | -16.4 |
| wall | 56.1 s / 5 seeds | |

- 5 seeds、delay 0/10 合计 **1000/1000**，每个 gain 100/100；上轮 7/500 的低 gain 失败被补齐。
- 对比 cap .70/early8：success 993→1000，delay10 max decel 5.29→5.08，reward -20.7→-16.4；**cap .75/early9 不仅更稳，也更温和/更高 reward**。
- 对比规则 speed-adapt 8 m/s cap .70/early8：规则 100/100、max 4.93；PPO .75/9 100/100、max 5.08，略硬但 reward 更高。
- 8 m/s + 1.0 s 延迟的 PPO 缺口已补；但 max decel 仍 ~5.08，舒适性风险高。

### 3.16 峰值减速度惩罚：负结果，策略完全没变

在 8 m/s + cap .75 + early9 上，加 squared decel penalty：`reward -= λ·max(0, decel-3.0)²`，λ=0.5/2.0，各 5 seeds：

| λ | success（delay0/10） | max decel（delay0/10） | stop（delay0/10） | mean \|Δbrake\| | reward（delay0/10） |
|---:|---|---|---|---:|---|
| 0（baseline） | 500/500 / 500/500 | 1.73–3.00 / 2.72–5.08 | 59.2 / 60.6 | .0060 / .0106 | -11.6 / -16.4 |
| 0.5 | 500/500 / 500/500 | 1.73–3.00 / 2.72–5.08 | 59.2 / 60.6 | .0060 / .0106 | -11.6 / -17.7 |
| 2.0 | 500/500 / 500/500 | 1.73–3.00 / 2.72–5.08 | 59.2 / 60.6 | .0060 / .0106 | -11.6 / -21.5 |

- **成功率、stop、max decel、mean `|Δbrake|`、`g_hat` 全部逐位相同**；λ 只把 eval reward 拉低（penalty 本身），没有改变策略。
- 说明在这个设置下，**标量 squared decel penalty 不足以让 PPO 改动作**：max decel 是短暂峰值，prior/cap 主导制动，PPO residual 很小；或者惩罚尺度/advantage 不够。
- 不能据此说“舒适性不可优化”，但**naive reward penalty 不是有效路径**；需要硬 decel 约束、Lagrangian/cost critic、动作平滑或 stop-window 设计。

### 3.17 8 m/s 舒适性 Pareto：early12 + 较低 cap 明显优于 cap .75/early9

规则 adaptive+cut，8 m/s，扫 cap .50–.70 × early 8/10/12 × delay 0/10：

| cap | early | delay0 | delay10 | delay10 max decel | delay10 stop |
|---:|---:|---:|---:|---:|---:|
| .50 | 8 | 100/100 | **80/100** | 2.45–4.93 | 60.1–65.1 |
| .50 | 12 | 100/100 | **100/100** | **2.29–3.57** | 60.0–63.2 |
| .55 | 10 | 100/100 | 100/100 | 2.48–4.48 | 60.1–64.1 |
| .55 | 12 | 100/100 | **100/100** | **2.37–3.57** | 60.0–62.4 |
| .60 | 8 | 100/100 | 91/100 | 2.66–4.93 | 60.1–64.9 |
| .60 | 12 | 100/100 | **100/100** | **2.44–3.57** | 60.0–61.8 |
| .75 / early9（baseline） | 9 | 100/100 | 100/100 | 2.72–5.08 | 60.0–62.2 |

- **early12（1.5 s）是舒适性关键**：它让 cap .50–.70 在 delay10 都 100%，并把 max decel 压到 3.57；cap .50/early8 仍 80%。
- cap .60/early12 是折中：delay0 max 1.54–1.83、delay10 2.44–3.57、stop 60.0–61.8；比 cap .75/early9 的 5.08 明显低。
- 低 cap 单独不够：cap .60/early8 delay10 只有 91；必须提前触发 + 较低 cap 同时满足。
- 代价：early12 更早开始刹车，delay10 reward 略低；但舒适性显著改善。

### 3.18 PPO 8 m/s + cap .60 + early12：1000/1000，max decel 4.16

PPO 20k × 5 seeds，target speed 8 m/s，adaptive/cut/cap .60/early12：

| 指标 | delay 0 | delay 10 |
|---|---:|---:|
| success | **500/500** | **500/500** |
| stop | 58.2 | 60.4 |
| max decel | 1.48–3.08（mean 2.03） | 2.29–4.16（mean 2.99） |
| mean \|Δbrake\| | .0046 | .0077 |
| reward | -11.3 | -17.8 |
| wall | 45.6 s / 5 seeds | |

- 对比 cap .75/early9：success 都 1000/1000，但 delay10 max decel **5.08→4.16**、delay0 max **3.00→3.08**（上限略高但均值 2.03 vs 2.11）；delay10 reward -16.4→-17.8（略低）。
- **硬参数 Pareto（更早触发 + 较低 cap）比 scalar decel penalty 更有效**：scalar penalty 完全没改策略；early12/cap .60 直接把峰值降下来。
- 8 m/s delay10 max 4.16 仍高于 4/6 m/s，但已从 5.08 明显改善。

### 3.19 速度自适应 v2：4/6/8 m/s × delay0/5/10 全 900/900

规则：`cap=.50 (4/6) / .60 (8)`，`early=6 (4/6) / 12 (8)`，adaptive+cut：

| speed | cap | early | success | max decel |
|---:|---:|---:|---:|---:|
| 4 | .50 | 6 | **100/100** | 0.74–1.37 |
| 6 | .50 | 6 | **100/100** | 1.35–3.45 |
| 8 | .60 | 12 | **100/100** | 1.54–3.57 |

- 合计 **900/900**；8 m/s delay10 max decel 从 v1 的 **4.93 降到 3.57**。
- 这是目前覆盖 4–8 m/s、0–1.0 s 延迟最稳、最温和的规则；代价是 8 m/s 需要 early12（1.5 s）。
- 4/6 m/s 仍 early6；不要把 early12 直接套到低速。

### 3.20 PPO 8 m/s cap .60/early12 10 seeds：2000/2000

| 指标 | delay 0 | delay 10 |
|---|---:|---:|
| success | **1000/1000** | **1000/1000** |
| stop | 58.9 | 60.5 |
| max decel | 1.48–3.08（mean 1.96） | 2.29–4.68（mean 3.11） |
| mean \|Δbrake\| | .0048 | .0082 |
| reward | -13.8 | -18.4 |
| wall | 101.8 s / 10 seeds | |

- 5-seed 的 1000/1000 在 10 seeds 复现为 **2000/2000**。
- delay10 max decel 5-seed 4.16 → 10-seed 4.68（seed 方差），仍低于 cap .75/early9 的 5.08；规则 v2 是 3.57，仍更温和。
- PPO 10-seed reward -18.4，低于规则/5-seed；硬参数规则仍是舒适性 fallback。

### 3.21 运行包络：10/12 m/s

规则 adaptive+cut；target speed 10/12 m/s，caps .70–1.0，early = speed×{1.0,1.5}，delay 0/10：

| speed | delay | early1.0 s | early1.5 s | early1.5 max decel |
|---:|---:|---|---|---:|
| 10 | 0 | 100/100 | 100/100 | 1.92–2.23 |
| 10 | 10 | 78–94/100（cap 越高越好） | **100/100（所有 cap）** | 3.46–4.86 |
| 12 | 0 | 100/100 | 100/100 | 2.22–2.75 |
| 12 | 10 | 60–76/100 | **80–100/100**；cap .90/1.0 才全 100 | 3.67–5.04（cap .90/1.0） |

- **10 m/s + 1.0 s 延迟可行**：early15（1.5 s）、cap .70–1.0 都 100，max 3.46–4.86。
- **12 m/s + 1.0 s 延迟是边界**：early12 只有 60–76；early18 + cap .90/1.0 才 100，max 3.67–5.04；cap .70/0.80 仍 80/92。
- 无延迟时 10/12 m/s 都 100，early1.5 的 max decel 只有 1.92–2.75。

### 3.22 8 m/s 延迟扩展：early18 可覆盖 2.0 s 延迟

规则 adaptive+cut，8 m/s，cap .60，early12/18：

| early | delay 0 | delay 10 | delay 15 | delay 20 |
|---:|---:|---:|---:|---:|
| 12 m（1.5 s） | 100/100 | 100/100 | **87/100** | **60/100** |
| 18 m（2.25 s） | 100/100 | 100/100 | **100/100** | **100/100** |

- early18 在 delay0/10/15/20 都 **100/100**；max decel 1.20–1.34（delay0）、2.18–2.96（delay15）、2.57–4.50（delay20）。
- 所以之前“0.5 s 延迟预算”只适用于 early6/低预览设置；**预览距离足够时，2.0 s 延迟也可补偿**。
- 代价：early18 需要提前 18 m 看到停止意图/停止线；真实感知距离是硬约束。

## 4. 结论

1. **stop intent 下必须切 throttle/让 brake 优先**：否则低速 throttle creep 会压过小 brake 命令，连 true-gain 距离先验都会 overshoot。
2. **cut 单独不够**：PPO 20k 从 200/500 提到 380/500，但 gain 2.5 仍 0/100；低 gain 需要先验补足制动量。
3. **cut + adaptive prior 20k 10 seeds 1000/1000**：max decel 1.77–3.13、stop 59.7–61.0、reward -14.6..-8.0。
4. **触发延迟预算约 0.5 s**：0/2/5 步都 100/100；10 步 PPO 382/500（规则 60/100）；15 步几乎全失败，20 步全 0。
5. **delay-aware 训练只能小幅救 1.0 s 延迟**：10 步 382→405/500，主要低 gain 2→25/100；不能创造停车距离。
6. **提前触发 6 m（约 1 s）可以完全补偿 1.0 s 延迟**：adaptive + early6 delay0/10 都 100/100；PPO+early6 10 seeds 也是 delay0/10 各 1000/1000、max 1.08–3.41，是目前最好的 6 m/s 组合。
7. **速度自适应规则覆盖 4–8 m/s**：`cap=.50 (4/6) / .70 (8)` + `early=max(6, v×latency)` 在 4/6/8 × delay0/5/10 全部 **900/900**；8 m/s delay10 max decel 4.93。4/6 m/s 用 cap .50 够，8 m/s 必须 cap .70。
8. **PPO 8 m/s 的缺口可用 cap .75/early9 补齐**：cap .70/early8 是 993/1000；cap .75/early9 是 **1000/1000**，delay0/10 各 500/500，max decel 1.73–3.00 / 2.72–5.08，reward -11.6/-16.4；比 cap .70/early8 更稳、更温和、reward 更高。
9. **naive decel penalty 是负结果**：λ=0.5/2.0 的 squared penalty（threshold 3.0）在 8 m/s 下成功率仍 1000/1000，但 max decel、stop、mean `|Δbrake|`、`g_hat` 与 λ=0 **逐位相同**；只有 reward 被 penalty 拉低。策略没有改变。舒适性不能用简单 reward penalty。
10. **硬参数 Pareto 有效**：8 m/s 下 early12（1.5 s）+ cap .50–.70 在 delay0/10 都 100/100，delay10 max decel 3.57；cap .60/early12 规则 delay10 max 2.44–3.57，PPO 2.29–4.68。比 cap .75/early9 的 5.08 明显低。**提前触发 + 较低 cap 比 scalar penalty 更有效。**
11. **速度自适应 v2 覆盖 4–8 m/s**：`cap=.50 (4/6) / .60 (8)`，`early=6 (4/6) / 12 (8)`，4/6/8 × delay0/5/10 全 **900/900**；8 m/s max 3.57。PPO 8 m/s cap .60/early12 10 seeds **2000/2000**，但 delay10 max 4.68，规则仍更温和。
12. **运行包络可扩到 10/12 m/s，但依赖提前量**：10 m/s + delay10 用 early15 全 100（max 4.86）；12 m/s + delay10 需 early18 + cap .90/1.0 才 100（max 5.04）；无延迟 10/12 都 100。**8 m/s + delay20（2.0 s）用 early18 也 100/100，max 4.50。**
13. **延迟预算不是固定 0.5 s**：它取决于预览距离；early6/低预览时 0.5 s，early18 时可覆盖 2.0 s。代价是感知/停止线必须提前 15–18 m 可见。
14. **fixed .50 + early6 很脆**：无延迟时高 gain 停在 50 m 前，只有 60/100；延迟 10 步反而 100/100。固定 bias 的 early margin 必须和延迟匹配。
15. **IVFC 落地建议**：stop intent 先 throttle=0/brake priority；用停止线/前车距离/决策 token 提前 **预览距离 = v×latency + margin**；distance-target prior + **速度/增益相关 cap/early**；4/6 m/s cap .50/early6，8 m/s cap .60/early12，10/12 m/s 需 early15–18 + cap .9–1.0。
16. **仍是 mock**：15 m 停车窗口、20 episodes；PPO 8 m/s 10 seeds；速度/包络 sweep 规则-only；未接 CARLA。

## 5. 坑

1. **throttle cut 是控制器改动**：本轮在 base action 上强制 throttle=0；PPO residual 仍可能再加 throttle，真实实现要在最终动作上做 throttle=0/brake priority。真实 IVFC 需要控制器/ECU 支持，并做安全/舒适性检查，不能只在 RL wrapper 里假设。
2. **`g_hat` 不切 throttle 时有偏**：1.77–2.89 vs 真实 2.5–7.5；切 throttle 后才接近 2.23–8.47，仍不是精确辨识。
3. **oracle 是特权对照**：真实 `max_decel` 未知；只用于诊断，不是可部署方案。
4. **init/cap 是看结果选的**：init 4.0/6.0、cap .40/.50 不是预注册；换速度/载荷/窗口可能失效。
5. **low gain stop 59.7–63.4 m**：离 65 m 上限 1.6–5 m；20 episodes/10 seeds 不能保证所有速度/载荷。
6. **max decel 是 10 Hz 速度差估计**：含 drag，分辨率粗；mean `|Δbrake|` 只是 jerk proxy。
7. **cut 单独不够**：no prior + cut 只 380/500，gain 2.5 0/100；cut 修低速互斥，但不能替代低 gain 的制动先验。
8. **延迟 sweep 的 PPO 部分只 5 seeds/20 episodes**：delay-aware 训练只随机 0–10 步，未测 15/20；低 gain 的物理停车距离仍是瓶颈。
9. **延迟预算依赖 10 Hz/15 m 窗口**：0.5 s 对应 5 步；真实 CARLA/控制器频率、执行器延迟、停止线距离不同，需重测。
10. **delay-aware 训练不等于解决延迟**：1.0 s 延迟下 gain 2.5 仍 75/100 失败；不要用训练随机化替代提前触发/降速。
11. **early margin 是固定米数**：6 m 是按 6 m/s/1 s 延迟选的；真实速度/延迟变化时用 `max(6, v×latency)`，但还要速度相关 cap。
12. **PPO+early6 已 10 seeds**：2000/2000；PPO 8 m/s cap .75/early9 5 seeds 1000/1000，但 max decel 5.08，仍需 comfort cost。
13. **速度 sweep/自适应规则是规则-only**：20 episodes/gain；cap .70 可能在其他速度过刹；未测 10/12 m/s、1.5 s 延迟。
14. **`v×latency` 只解决时机**：8 m/s + cap .5 时 dynamic early 仍 80/100；必须同时提高制动能力/选择更强 fixed fallback。
15. **8 m/s 的 max decel 仍高**：PPO .60/12 到 4.16、.75/9 到 5.08；early12/cap .60 改善明显但仍高于 4/6 m/s。
16. **decel penalty 阈值/尺度未扫完**：只测 threshold 3.0、λ=0.5/2.0、squared excess；已证明 scalar penalty 无效，硬参数 Pareto 有效；未测 Lagrangian/cost critic/动作平滑。
17. **early12 是 8 m/s 专用**：4/6 m/s 用 early12 可能过刹/停太早；未测跨速度统一 early12；需速度相关 early/cap。
18. **PPO 8 m/s cap .60/early12 已 10 seeds**：2000/2000，但 delay10 max 4.68（5-seed 4.16），seed 方差明显；规则 v2 是 3.57，仍更温和。
19. **速度自适应 v2 是规则-only**：900/900、20 episodes/gain；early12 是 8 m/s 专用。
20. **10/12 m/s 包络是规则-only**：20 episodes/gain；12 m/s + delay10 只有 cap .90/1.0 100，max 5.04；10 m/s max 4.86；未接 CARLA。
21. **early18/2.0 s 延迟依赖长预览**：18 m 提前量在 mock 可行，真实感知/停止线不一定有；不能把“2 s 延迟可补偿”当成无成本结论。

## 6. 下一步

- PPO 8 m/s cap .75/early9 已 5 seeds 1000/1000；下一步补 10 seeds，并测 cap .75/.80 × early8/9/10 的 Pareto。
- 运行包络已到 12 m/s + 1 s 延迟（cap .90/1.0、early18），8 m/s + 2 s 延迟（early18）；下一步测 14/16 m/s 或更长延迟的真实物理极限。
- 把 early 明确写成 `v×latency + margin`，测预览距离不足（如只有 10/12 m）时的退化；这是真实感知约束。
- 加 jerk/stop-window 硬约束，比较 4–12 m/s 的成功率–max decel 前沿；12 m/s max 5.04 仍需舒适性评估。
- 在真实控制器/官方 SDK 外层实现“stop intent → throttle=0/brake priority”，不修改 SDK；之后 CARLA 单场景，仍不接主训练。
