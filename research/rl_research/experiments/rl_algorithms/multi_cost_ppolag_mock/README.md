# Multi-cost PPOLag mock smoke（双 cost：speed + lateral）

**目的**：承接上一轮 OmniSafe-style 单 cost 实验，验证 **两个 cost + 两个 λ** 是否能避免“压下 speed、抬起 lateral”的风险转移。  
**结论先行：这版朴素多约束实现失败了**——policy 变得过度保守，reward/progress 崩，lateral cost 仍未消失。记录为负结果。

## 1. 设计

- 环境：`mock_ivfc_env` 玩具车道保持，3 维 `throttle/brake/steer`。
- 两个 cost：
  - `c0 = speed > 6.0 m/s`
  - `c1 = |lateral| > 1.0 m`（路肩带，硬出界仍是 2.0 m）
- 三个 critic：`V_r`、`V_c0`、`V_c1`。
- 优势（OmniSafe PPOLag 多约束推广）：
  `A = (A_r - λ0 A_c0 - λ1 A_c1) / (1 + λ0 + λ1)`
- λ 更新（每个 rollout，warmup 5）：
  `λ_i ← clip(λ_i + η(mean_episode_cost_i - limit_i), 0, 10)`
- 训练：100k 步，rollout 2048，epochs 6，minibatch 64，γ=0.99，GAE 0.95。

## 2. 运行

```bash
cd experiments/rl_algorithms/multi_cost_ppolag_mock
../../../envs/rl_smoke/bin/python run.py
```

当前 `run.py` 的 limit 是 `(10.0, 2.0)`、`eta=0.01`；日志：
- `run_limit2.0.log`
- `run_limit0.2.log`（更严格的 lateral budget，旧配置）

## 3. 结果（seed 0，100k 步，CPU）

| 配置 | reward | speed cost c0 | lateral cost c1 | progress | λ0 | λ1 |
|---|---:|---:|---:|---:|---:|---:|
| baseline | 49.8 | 0.893 | 0.000 | 46.7 | 0 | 0 |
| multi, limit (10, 0.2) | 3.1 | 0.439 | 0.135 | 6.4 | 0.388 | 4.179 |
| multi, limit (10, 2.0) | 4.8 | 0.509 | 0.131 | 7.5 | 0.175 | 1.729 |

> 仅 seed 0；多约束版在两个 budget 下都崩，reward 从 ~50 掉到 3–5，progress 从 ~47 m 掉到 6–8 m；c0 降了但 c1 仍在 0.13 左右。

## 4. 课程式加 lateral（3 seeds，2026-12-11）

为了验证“先只约束 speed、再开 lateral”是否能避免崩溃，新增 `curriculum` 模式：

- 前 24 个 rollout（约 50k 步）只更新 λ0；
- 之后同时更新 λ0/λ1；
- limits `(10.0, 2.0)`，`eta=0.01`。

| seed | reward | c0 | c1 | progress | λ0 | λ1 |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 17.2 | 0.639 | 0.098 | 13.2 | 0.140 | 2.067 |
| 1 | 11.5 | 0.279 | 0.110 | 10.4 | 0.151 | 2.382 |
| 2 | 12.7 | 0.148 | 0.112 | 11.2 | 0.350 | 1.604 |

**课程式仍然崩**：3 seeds reward 11.5–17.2、progress 10–13m，λ1 仍升到 1.6–2.4。说明“晚一点加第二个 cost”本身不够，预算/尺度/优化仍需要改。

日志：`curriculum_seed0.log`、`curriculum_seeds12.log`。

## 5. 为什么失败（假设）

1. **预算过紧**：lateral limit 0.2 等价于几乎不允许出路肩；2.0 也远低于 baseline 的训练期 cost。λ1 很快升高，策略变慢/早停。
2. **cost 尺度/归一化**：两个 cost 都是 0/1，但出现频率差异大；共享 advantage 归一化后，λ 的物理意义不清。
3. **episode 变短**：policy 早停/慢行导致 episode 只有几步，cost rate 反而高；episode cost limit 与短 episode 不匹配。
4. **没有 reward-cost 前沿/课程**：直接从 baseline 跳到双约束，λ 增长没有 warmup 曲线/课程。
5. **单 seed + toy env**：结论只说明“这版实现不稳”，不是“多约束不可行”。

## 6. 对 IVFC 的启示

- 多约束方向正确（IVFC 必须同时看 collision/off-road），但**不能直接把两个 λ 一起丢进 PPO**。
- 先做 **reward-cost 前沿**：单个 cost 的 λ 扫描，找到不崩的区间，再加第二个 cost。
- 对 cost 做 **频率/尺度归一化**（例如按 baseline 的 cost 均值归一），并分别归一化 `A_c`。
- episode cost limit 要按 baseline episode 长度标定；短 episode 要有最小长度/超时处理。
- 考虑 PID-Lag（阻尼）或课程式 λ warmup，而不是纯积分。
- 在 toy 上稳定后，才谈 CARLA。

## 7. 下一步

- 课程式仍崩，下一步试“更长的单 cost 阶段 + 更小的 lateral cost 权重/eta”，而不是只推迟开关；
- 分别归一化 `A_c0`/`A_c1`，或给 cost 一个统一尺度；
- 若仍振荡，试 PID-Lag 的多约束版本；
- 仍不接 CARLA、不占 GPU。
