# PPOLag / PID-Lag-style constrained PPO（按 OmniSafe 公式）CPU smoke

**目的**：把 OmniSafe 的 PPOLag/PID-Lag 关键公式落到 mock IVFC 上，比较 `(A_r - λA_c)/(1+λ)` + episode-cost 的两种 λ 更新方式。  
**不是 benchmark**：玩具动力学、单一 speed cost、3 seeds、100k 步。

## 1. 公式

- 策略优势：`A = (A_r - λ A_c) / (1 + λ)`（再 minibatch 归一化）。
- λ 更新（每个 rollout）：
  `λ ← clip(λ + η * (mean_episode_cost - cost_limit), 0, λ_max)`
  - `cost_limit=10.0`（每 episode），`η=0.02`，`λ_max=10`；
  - 前 5 个 rollout warmup。
- cost：`speed > 6.0 m/s`；episode cost = 每步 cost 之和。
- 训练：100k 步 / seed，rollout 2048，epochs 6，minibatch 64，γ=0.99，GAE 0.95。

## 2. 运行

```bash
cd experiments/rl_algorithms/cost_critic_ppo_omnisafe_style
../../../envs/rl_smoke/bin/python run.py          # seed 0, baseline + PPOLag
SEEDS=1,2 ../../../envs/rl_smoke/bin/python run.py
SEEDS=0,1,2 MODES=baseline,pid ../../../envs/rl_smoke/bin/python run.py   # PID-Lag
```

日志：`run.log`（seed 0 PPOLag）、`run_seeds12.log`（seed 1/2 PPOLag）、`run_pid.log`（seed 0 PID）、`run_pid_seeds12.log`（seed 1/2 PID）、`run_pid_limit{2,5,10,20}.log` + 对应 `*_seeds12.log`。

## 3. 结果（2026-12-11，3 seeds）

| 模式 | reward | speed cost/step | lateral cost/step | λ |
|---|---:|---:|---:|---:|
| baseline | 61.8 ± 10.2 | 0.901 ± 0.007 | 0.000 | 0 |
| OmniSafe-style | 52.1 ± 22.3 | 0.099 ± 0.140 | 0.115 ± 0.083 | 0.529 ± 0.346 |

逐 seed：

| seed | baseline reward | baseline speed cost | Omni reward | Omni speed cost | Omni lateral cost |
|---:|---:|---:|---:|---:|---:|
| 0 | 64.9 | 0.903 | 81.7 | 0.000 | 0.000 |
| 1 | 72.4 | 0.908 | 46.8 | 0.000 | 0.193 |
| 2 | 48.0 | 0.892 | 27.8 | 0.298 | 0.152 |

## 4. PID-Lag 结果（2026-12-11，3 seeds）

PID 更新（参考 OmniSafe `pid_lagrange.py`，默认 on-policy 配置）：

```text
err = mean_ep_cost - cost_limit
I   = max(0, I + Ki * err)
D   = err - prev_err
λ   = clip(Kp*err + I + Kd*D, 0, λ_max)
Kp=0.1, Ki=0.01, Kd=0.01, cost_limit=10, λ_max=10
```

| 模式 | reward | speed cost/step | lateral cost/step | λ |
|---|---:|---:|---:|---:|
| baseline | 61.8 ± 10.2 | 0.901 ± 0.007 | 0.000 | 0 |
| PID-Lag | 69.8 ± 6.4 | 0.599 ± 0.193 | 0.000 | 1.252 ± 1.278 |

逐 seed：

| seed | baseline reward | baseline cost | PID reward | PID cost | PID λ |
|---:|---:|---:|---:|---:|---:|
| 0 | 64.9 | 0.903 | 73.4 | 0.334 | 0.750 |
| 1 | 72.4 | 0.908 | 75.3 | 0.788 | 3.006 |
| 2 | 48.0 | 0.892 | 60.8 | 0.674 | 0.000 |

**PID-Lag 比 PPOLag 稳**：3 个 seed 的 reward 都高于 baseline，cost 都有下降，且没有出现 lateral cost 转移；但 cost 仍未到 0.1 的严格预算，λ 非单调（seed 2 最终为 0）。

## 5. cost_limit 前沿（3 seeds，PID-Lag）

固定 PID 参数，扫 `COST_LIMIT`（episode cost limit），每个 limit 3 seeds × 100k 步：

| cost_limit | reward | speed cost c0 | lateral cost c1 | progress | λ |
|---:|---:|---:|---:|---:|---:|
| 2 | 73.0 ± 11.4 | 0.157 ± 0.222 | 0.119 ± 0.168 | 48.3 | 1.476 ± 0.310 |
| 5 | 62.8 ± 27.1 | 0.302 ± 0.031 | 0.038 ± 0.052 | 38.7 | 1.042 ± 0.730 |
| 10 | 69.8 ± 6.4 | 0.599 ± 0.193 | 0.000 | 47.7 | 1.252 ± 1.278 |
| 20 | 57.3 ± 23.6 | 0.728 ± 0.044 | 0.147 ± 0.175 | 44.7 | 0.177 ± 0.151 |

逐 seed 关键点：

- limit 2：seed 0 把 speed cost 压到 0，但 lateral 0.356；seed 1/2 没有 lateral 转移。
- limit 5：seed 2 崩（reward 24.6，progress 18.5）；另外两个 seed 正常。
- limit 10：3 seeds 都无 lateral 转移，reward 最稳（69.8±6.4），但 cost 0.599 仍高。
- limit 20：seed 2 出现 lateral 0.392，reward 崩到 27.1；λ 几乎为 0。

**结论：前沿非单调，预算越紧不等于越安全**；limit 2 容易把风险转移到 lateral，limit 5/20 有 seed 崩，limit 10 最稳但 cost 高。单 seed 结果不可用，必须多 seed。

## 6. 联合扫 PID 参数（2026-12-11，targeted）

针对上一轮失败点做小网格（每个配置只跑问题 seed，随后对两个有希望的配置补满 3 seeds）：

| 配置 | Kp/Ki/Kd | λ_max | limit | seeds | reward | c0 | c1 | 结论 |
|---|---|---:|---:|---|---:|---:|---:|---|
| old PID | 0.1/0.01/0.01 | 10 | 2 | 0,1,2 | 73.0 | 0.157 | 0.119 | seed0 lateral 0.356 |
| damped | 0.1/0.003/0.03 | 5 | 2 | 0,1,2 | 77.9 ± 2.2 | 0.192 | 0.028 | **修掉 lateral 转移** |
| old PID | 0.1/0.01/0.01 | 10 | 5 | 0,1,2 | 62.8 | 0.302 | 0.038 | seed2 崩 |
| lowgain | 0.05/0.003/0.02 | 5 | 5 | 0,1,2 | 72.6 ± 12.3 | 0.436 | 0.129 | reward 恢复，但 seed2 lateral 0.388 |
| cap3 | 0.1/0.01/0.01 | 3 | 2/5/20 | 问题 seed | 与 old 相同 | 相同 | 相同 | λ 未触顶，cap 无效 |
| damped | 0.1/0.003/0.03 | 5 | 20 | 2 | 23.2 | 0.779 | 0.137 | 仍崩 |
| lowgain | 0.05/0.003/0.02 | 5 | 20 | 2 | 34.8 | 0.705 | 0.430 | 仍差 |

**结论：**

- `limit=2` 的 lateral 转移可以用 **damped**（Ki 降 3×、Kd 升 3×、λ_max=5）修掉，3 seeds reward 77.9、c1 0.028。
- `limit=5` 的 seed 崩可以用 **lowgain**（Kp/Ki/Kd 都降）恢复 reward（24.6→55.2），但 seed2 仍有 lateral 0.388；是“换风险”不是彻底解决。
- `λ_max=3` 与 old 完全一样，说明失败时 λ 没触顶，问题不在 cap。
- `limit=20` 仍然没修好（damped/lowgain 的 seed2 reward 23–35、lateral 0.14–0.43）。

## 7. 结论

1. **公式有效**：speed cost 均值 0.90 → 0.10，seed 0 完全为 0；`(1+λ)` + episode cost 比 per-step budget 更能压住被约束 cost。
2. **约束转移**：只约束 speed 时，seed 1/2 出现 lateral cost（0.19/0.15）；单 cost 不够。
3. **reward 不稳**：3 seeds 只有 seed 0 提升；seed 1/2 过度保守（λ 最高 1.01）。
4. **需要多 cost**：IVFC 至少 collision + off-road；否则会拿未约束指标换 reward。
5. **预算语义**：episode cost limit 与 per-step budget 不能混；日志要同时报两者。

## 8. 与上一版双 critic 的对比

| 版本 | 优势 | λ 更新 | 3-seed 结果 |
|---|---|---|---|
| `cost_critic_ppo_mock` | `A_r - λA_c` 后归一化 | per-step budget 0.05 | reward 81.0，cost 0.575（仅 1/3 达标） |
| `cost_critic_ppo_omnisafe_style` | `(A_r - λA_c)/(1+λ)` | episode cost limit 10，纯积分 | reward 52.1，speed cost 0.099，但 lateral 0.115 |
| 本目录 PID-Lag | 同上 | episode cost limit 10，PID | reward 69.8，cost 0.599，lateral 0 |

> 两个版本都说明：单一 cost + 单一 λ 不够；需要多约束和 reward-cost 前沿扫描。

## 9. 下一步

- 对 damped（limit 2）和 lowgain（limit 5）做更多 seed/Kp/Kd 组合，确认 lateral 转移是否可消；
- 对 limit 20 单独诊断（seed2 崩，λ 几乎为 0）；
- 在 limit 10 / damped 稳定设置上课程式加第二个 cost（`|lateral|>1.0` 或 off-road）；
- 仍不接 CARLA、不占 GPU。
