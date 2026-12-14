# 安全/约束 RL 笔记：从 CPO 到 IVFC 的 Lagrangian PPO + Safety Shield

更新：2026-12-11  
用途：给 P0 residual RL 定义“安全”到底怎么进训练，而不是只在推理时加一层规则。  
注意：本文是设计与文献笔记，没有跑 CARLA/约束实验。

## 1. 为什么需要约束 RL

普通 RL 最大化 `E[Σ r]`，会把碰撞/冲出道路当成“负奖励”而不是硬约束；奖励尺度一调，策略就可能用危险动作换进度。  
约束 MDP（CMDP）形式：

```text
max_π  J_r(π) = E_π[Σ_t r_t]
s.t.   J_c_i(π) = E_π[Σ_t c_i,t] ≤ d_i,  i = 1..m
```

- `c_i,t`：第 i 类安全 cost（碰撞、冲出道路、闯红灯、过大 jerk…）；
- `d_i`：允许的预算（例如每 episode 碰撞 cost ≤ 0）。

对 IVFC，建议先做 **1–2 个硬 cost**（碰撞、冲出道路），不要把十几个指标都塞进去。

## 2. CPO（Constrained Policy Optimization）

- 论文：https://arxiv.org/abs/1705.10528
- 核心：在 trust region 内同时约束策略变化和 cost 期望；用 surrogate objective + cost surrogate，解一个带约束的优化问题（通常用 conjugate gradient + line search）。
- 形式（简化）：
  `max_θ E[ (π_θ/π_old) A_r ]`
  `s.t. E[ (π_θ/π_old) A_c ] + J_c(π_old) ≤ d`
  `D_KL(π_old || π_θ) ≤ δ`
- 优点：有理论保证；缺点：二阶/共轭梯度实现复杂；像素/大网络扩展差；超参敏感。
- IVFC 结论：**读思想，不在第一版实现 CPO**。用 Lagrangian PPO 近似约束，外层加 Safety Shield。

## 3. Lagrangian PPO（推荐第一版）

### 3.1 目标

```text
L(θ) = L_PPO(θ) - λ * (J_c(θ) - d)
```

- `L_PPO`：clipped surrogate + value loss + entropy；
- `J_c`：cost critic 估计的期望 cost return（用 GAE 算 cost advantage）；
- `λ ≥ 0`：拉格朗日乘子，cost 超预算时增大，低于预算时减小。

### 3.2 训练流程

1. 采样时同时记录 reward 和 cost（每个 step 的 cost 向量）；
2. 用两个 critic：`V_r(s)`、`V_c(s)`；分别算 reward/cost 的 GAE；
3. actor loss 用 `A_r - λ * A_c`（或 `A_r` + cost 惩罚项）；
4. 更新 `λ ← max(0, λ + η * (mean(J_c) - d))`；
5. 监控 `J_c`、`λ`、cost advantage、干预率；
6. 评估时报告 reward 和 cost 两条曲线，不用单一 reward。

### 3.3 实现要点

- cost 必须是**每步可加**的：碰撞是终止事件，可在终止步给 `c=1`；冲出道路同理；闯红灯可给 `c=1` 但不终止。
- cost 尺度要统一（0/1 或归一化），否则 `λ` 会被大 cost 主导。
- `λ` 学习率 `η` 要小（如 0.01–0.05），并在日志里看是否震荡。
- 训练初期 `λ=0` 或很小，先学基本驾驶；cost 超限后逐步增大。
- 如果 cost 一直为 0（没有碰撞），`λ` 会衰减到 0；这不代表安全，只代表当前场景太简单——要换关键场景。
- 评估必须分“shield on/off”，否则无法判断策略本身是否安全。

### 3.4 与 residual 的结合

```text
a_base = AutoMoT/controller
Δa     = α * tanh(π_res(s))
a      = clip(a_base + Δa)
a_safe = SafetyShield(a)      # 规则/动力学约束/紧急刹车
```

- residual 幅度限制本身就是一种“动作约束”；
- cost 可以加在 `Δa` 过大、急刹、急转上；
- SafetyShield 是最后一道闸，不能替代训练时的 cost。

## 4. Safety Shield / 安全层

现有 `SafetyMonitor` 已经在做前向障碍、TTC、超速、卡死倒车等规则；RL 接入时建议：

| 机制 | 做法 | 风险 |
|---|---|---|
| 动作投影 | throttle/brake 互斥、steer/throttle 速率限制 | 投影后动作分布偏移 |
| 紧急覆盖 | TTC/障碍距离触发刹车 | RL 学会依赖 shield |
| 干预惩罚 | 被 shield 覆盖时给负 reward/cost | 惩罚太大会抑制探索 |
| 评估对照 | shield on/off 两套指标 | 只报 on 会高估策略 |

建议记录 `intervention_rate`、`override_reason`、`pre/post action`，用于后续分析。

文献参考：Alshiekh et al. 2018（arXiv:1708.08611）用 temporal logic 合成 shield；Dalal et al. 2018（arXiv:1801.08757）在连续动作后加 safety layer，用线性化模型解析投影。两者都要求规格/模型准确，且 shield on 会高估策略；详见 `safety_shield_survey.md`。

## 5. IVFC 的 cost 设计（草案）

| cost | 触发 | 值 | 终止？ | 备注 |
|---|---|---|---:|---|
| collision | 碰撞事件 | 1 | 是 | 最硬约束；必须可靠上报 |
| off_road | 车身/中心点出道路 | 1 | 是 | 与 route/lane 定义一致 |
| red_light | 闯红灯 | 1 | 否 | 需要交通灯状态 |
| route_deviation | 横向偏离 > 阈值 | 0.1–0.5/步 | 否 | 避免长期偏离 |
| comfort | jerk/steer rate 超阈值 | 0.01–0.1/步 | 否 | 只做软约束 |
| speed_limit | 超速 | 0.1/步 | 否 | 与限速/曲率相关 |

- 第一版只启用 collision + off_road，其他先做日志；
- cost 预算 `d=0` 对碰撞/出界；comfort 用软惩罚，不进硬约束；
- 事件检测必须在 env wrapper 里做，不能靠训练脚本猜。

## 6. 最小实验设计

| 实验 | 策略 | cost | shield | 目的 |
|---|---|---|---|---|
| B0 | AutoMoT baseline | 记录 | on | 基线 |
| B1 | PPO residual，无 cost | 记录 | on | 看纯 reward 是否用危险动作换进度 |
| B2 | Lagrangian PPO residual | collision/off_road | on | 看 cost 是否下降、reward 是否可接受 |
| B3 | Lagrangian PPO residual | 同上 | off（仅评估） | 判断策略本身安全性 |

- 场景：S1/S7 各 1 个固定 case，3 seeds；
- 步数：先 10k–30k；看 `J_c` 是否随 `λ` 下降；
- 指标：collision rate、off-road rate、route completion、DS/SR、comfort、intervention rate、`λ` 曲线；
- Kill criteria：cost 不降或 reward 崩，先检查 cost 上报/尺度，不要盲目加步数。

## 7. 参考

- CPO: https://arxiv.org/abs/1705.10528
- PPO: https://arxiv.org/abs/1707.06347
- 项目奖励骨架：`third_party/AutoMoT-release/train/ivfc_rewards.py`
- 项目安全层：`sdk/examples/ivfc_agent/safety.py`（只读参考，不修改）

## 8. 结论

- 第一版不做 CPO；用 **Lagrangian PPO + cost critic + Safety Shield**。
- cost 先少而硬（碰撞/出界），其余做日志/软惩罚。
- 评估必须同时报告 reward 和 cost，并做 shield on/off 对照。
- 如果 10k–30k 步内 cost 不降，优先怀疑事件上报和 cost 尺度，而不是算法。

## 9. 实测补充（2026-12-11，mock）

在 `experiments/rl_algorithms/lagrangian_ppo_mock/` 上验证了“reward - λ*cost + rollout 平均 cost 更新 λ”的最简链路：

| 模式 | eval reward | cost/step | λ |
|---|---:|---:|---:|
| baseline | 68.7 | 0.000 | 0 |
| fixed λ=1 | 4.8 | 0.185 | 1.0 |
| adaptive | 3.5 | 0.136 | 1.97 |

结论：链路能跑，但**朴素 reward-penalty 形式不稳定**；λ 会棘轮式上升，策略过度保守。对 IVFC 的启示：

1. 不要只做 reward penalty；要学 cost critic，用 cost advantage 约束策略。
2. λ 要 warmup、设上限，并在 cost 低于预算时缓慢衰减。
3. 评估均值会掩盖训练中期的高 cost；要记录 cost 分布和 λ 轨迹。
4. 如果 baseline 本身已满足 cost，惩罚只会伤害 reward；先测基线 cost，再决定是否加约束。

## 10. 双 critic 实测（2026-12-11，mock）

在 `experiments/rl_algorithms/cost_critic_ppo_mock/` 上实现了“reward critic + cost critic + cost GAE + λ warmup/上限”，cost = 速度 > 6.0 m/s，100k 步 × 3 seeds：

| 模式 | reward | cost/step | 速度 | λ |
|---|---:|---:|---:|---:|
| baseline | 60.9 ± 6.1 | 0.901 ± 0.002 | 6.79 | 0 |
| constrained | 81.0 ± 5.6 | 0.575 ± 0.390 | 5.95 | 0.266 ± 0.021 |

逐 seed constrained cost：`0.027 / 0.790 / 0.908`。  
结论：**双 critic 明显比 reward-penalty 稳**（3 个 seed 都学到更高 reward，没有崩），但约束满足仍不可靠（只有 1/3 达标）。下一步要分别归一化 `A_r`/`A_c`、扫 λ/budget、把 cost 换成稀疏碰撞/出界事件；不能直接把 toy 结论外推到 CARLA。



## 11. 学习型 safety critic / recovery（2026-12-13 补充）

新增 `safe_exploration_survey.md`，两篇代表工作：

- **Recovery RL**（arXiv:2010.15920，RA-L/ICRA 2021）：离线违规数据学 risk critic，任务策略 + recovery 策略按阈值切换；无形式保证，需要违规数据。
- **Conservative Safety Critics**（arXiv:2010.14497，ICLR 2021）：conservative safety critic + chance constraint + primal-dual；训练期失败概率有概率上界，但保守性可能伤任务。

对 IVFC：第一版仍规则 shield + 工程校准；先收集 off-road/碰撞/急刹/红灯 failure 数据，再在 mock 做 Recovery RL-lite（risk critic + smooth recovery，阈值 0.1/0.3/0.5，3 seeds）；recovery 不要做成硬 brake（Round 102 CBF 已证明会过刹车/振荡）。

## 12. Offline safe RL（2026-12-14 补充）

新增 `offline_safe_rl_survey.md`：

- **COptiDICE**（arXiv:2204.08957，ICLR 2022）：stationary distribution correction + cost-conservative，offline constrained RL 代表。
- **PDCA**（arXiv:2306.07818）：primal-dual critic，理论向；near saddle point，需要 concentrability + realizability。
- **Semi-gradient DICE**（arXiv:2506.08644，2025）：修正 DICE 的 cost 估计问题，论文声称 DSRL SOTA。

对 IVFC：都需要 `(s,a,r,c,s',done)` 和可靠 cost 标签；r16 目前没有碰撞/off-road cost 标签，不能直接套。第一版仍在线 cost critic + Lagrangian + shield；offline safe 排 P2/P3。先做 cost 标签审计 + cost critic holdout；COptiDICE 有 cost 后第一候选，Semi-gradient DICE 跟踪，PDCA 理论参考。评估同时看 reward/cost/violation/Pareto。

本地 **cost critic probe**（`offline_cost_critic_mock`，2 seeds）：residual-only 30k cost step rate **0.0000**、cost-to-go 全 0、critic 退化；mixed failure data cost step **0.129/0.134**、cost-to-go 正样本 **0.410/0.412**，cost R² **0.566/0.651**、Spearman **0.735/0.827**，reward-to-go 始终可学（R² .927–.950）。**第一瓶颈是 cost 覆盖，不是 critic 架构**；mixed cost-to-go 正样本 41% 是人为高失败率，不代表 r16。

本地 **cost-penalized CQL**（`offline_cost_cql_mock`，负结果）：weak-base 19.7k、CQL 3k、λ=0/.5/1；reward 15.20/18.47/19.19、cost 31.2/39.6/45.1，**λ↑ reward/cost 同升，无 Pareto**；naive `r-λc` 不是可行路径，需要 cost critic + dual/COptiDICE。
