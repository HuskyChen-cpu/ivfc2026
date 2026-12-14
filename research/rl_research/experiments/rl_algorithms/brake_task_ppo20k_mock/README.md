# Brake-required stop task with residual PPO: 20k vs 50k vs 100k（同预算/α 对照，mock，5 seeds）

**CPU、20k/50k/100k steps；PPO α=.15 20k 3 seeds 全失败；PPO α=.25 20k 200/500、50k 380/500、100k 500/500；SAC α=.25 20k 300/300。**  
同预算 20k 下 SAC **300/300** vs PPO **200/500**；50k 到 **380/500**（seed4 仍 0/100）；**100k 到 500/500，seed4 也恢复**。所以 seed4 不是无能力，20k/50k 失败至少部分是预算/探索；`brake_task_brake_prior_mock` 用 stop 后固定刹车先验把 PPO 20k 直接拉到 **500/500**。

## 1. 设计

复用 `brake_task_mock` 的 `BrakeTaskWrapper`，只改训练算法/α/预算：

- 前 50 m 目标 6 m/s；50 m 后 target=0、base 松油门；
- 成功：50–65 m 内 `speed <= 0.75`（rolling stop）；>65 m 仍 >0.75 算 overshoot；
- 奖励：前 50 m 用 env reward；50 m 后 `0.1Δprogress -0.5 speed -0.2|lat| -0.05|steer| -0.05|Δsteer|`；成功 +5、overshoot -5；
- 训练：residual PPO，nominal `max_decel=5.0`；
  - 20k：α=.15 × seeds 0,1,2；α=.25 × seeds 0,1,2,3,4；
  - 50k：α=.25 × seeds 0,1,2,3,4（同一组 seeds，配对比较）；
  - 100k：α=.25 × seeds 0,1,2,3,4（同一组 seeds，配对比较）；
- 评估：`max_decel ∈ {2.5,3.5,5.0,6.5,7.5}`，20 episodes/条件。
  - 20k α=.25：5 × 5 × 20 = 500 episodes；
  - 50k α=.25：5 × 5 × 20 = 500 episodes；
  - 20k α=.15：3 × 5 × 20 = 300 episodes。

## 2. 运行

```bash
cd experiments/rl_algorithms/brake_task_ppo20k_mock
CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=8 MKL_NUM_THREADS=8 \
  SEEDS=0,1,2 ALPHA=0.15 TRAIN_STEPS=20000 \
  ../../../envs/rl_smoke/bin/python run.py > run_a015.log 2>&1

CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=8 MKL_NUM_THREADS=8 \
  SEEDS=0,1,2 ALPHA=0.25 TRAIN_STEPS=20000 \
  ../../../envs/rl_smoke/bin/python run.py > run_a025.log 2>&1

CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=8 MKL_NUM_THREADS=8 \
  SEEDS=3,4 ALPHA=0.25 TRAIN_STEPS=20000 \
  ../../../envs/rl_smoke/bin/python run.py > run_a025_seed34.log 2>&1

CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=8 MKL_NUM_THREADS=8 \
  SEEDS=0,1,2,3,4 ALPHA=0.25 TRAIN_STEPS=50000 \
  ../../../envs/rl_smoke/bin/python run.py > run_a025_50k.log 2>&1

CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=8 MKL_NUM_THREADS=8 \
  SEEDS=0,1,2,3,4 ALPHA=0.25 TRAIN_STEPS=100000 \
  ../../../envs/rl_smoke/bin/python run.py > run_a025_100k.log 2>&1
```

日志：`run_a015.log`、`run_a025.log`、`run_a025_seed34.log`、`run_a025_50k.log`、`run_a025_100k.log`。

## 3. 结果

### 3.1 总览

| 算法 / α | 预算 | seeds | success / total | 逐 seed 行为 |
|---|---:|---:|---:|---|
| PPO α=.15 | 20k | 0,1,2 | **0 / 300** | 3 seeds 全 0/100；几乎不刹车（brake_mean .007–.025），全部 overshoot |
| PPO α=.25 | 20k | 0,1,2,3,4 | **200 / 500** | seed 0/3 全 gain 100/100；seed 1/2/4 全 gain 0/100 |
| PPO α=.25 | 50k | 0,1,2,3,4 | **380 / 500** | seed 0/2/3 全 100/100；seed1 80/100（仅 2.5 失败）；seed4 仍 0/100 |
| SAC α=.25（Round 146） | 20k | 0,1,2 | **300 / 300** | 3 seeds 全 gain 60/60 |

- 同预算 20k：PPO α=.15 **0/300**、PPO α=.25 **200/500**、SAC **300/300**。
- PPO α=.25 20k→50k：**200→380/500**（40%→76%）。
- 20k 的失败是 **seed 级双峰**；50k 后 seed2 完全恢复、seed1 部分恢复，seed4 仍完全不刹车。

### 3.2 PPO α=.25 20k 成功 / 失败 seeds

| seed | 结果 | stop progress (2.5→7.5) | brake_mean (2.5→7.5) | 备注 |
|---:|---|---|---|---|
| 0 | 100/100 | 63.6 / 61.2 / 58.8 / 57.3 / 56.6 | .084 / .074 / .061 / .052 / .047 | 与 SAC 的 63.8/61.3/58.9/57.4/56.6 几乎一致 |
| 3 | 100/100 | 63.9 / 61.4 / 59.0 / 57.4 / 56.7 | .087 / .075 / .064 / .054 / .050 | 同样学会按 gain 调整刹车 |
| 1 | 0/100 | 65.1 / 65.1 / 65.0 / 65.0 / 65.0 | .076 / .081 / .072 / .062 / .058 | 刹了但太晚/不够，final speed .93–2.04 |
| 2 | 0/100 | 65.2 / 65.1 / 65.1 / 65.1 / 65.1 | .030 / .032 / .034 / .035 / .032 | 轻刹，final speed 1.02–3.03 |
| 4 | 0/100 | 65.2（全 gain） | .000（全 gain） | 完全没学会刹车，等同 base |

- 成功 seeds 的 reward：seed0 −26.2/−13.9/−1.5/+6.2/+10.2；seed3 −25.7/−13.2/−1.3/+6.7/+10.3。
- PPO α=.15 的 final speed：seed0 2.10–3.74、seed1 2.88–3.64、seed2 3.25–3.66；都是滑行到 65 m 后仍太快。
- **PPO 一旦学会，停车距离/brake_mean 与 SAC 相当；问题是 20k 时 5 seeds 里 3 seeds 完全没学会。**

### 3.3 50k 预算检查（α=.25，5 seeds，配对）

| seed | success / total | 逐 gain 结果 | 说明 |
|---:|---:|---|---|
| 0 | 100/100 | 5/5 gains | 与 20k 一样全成功 |
| 1 | **80/100** | 3.5–7.5 成功；2.5 失败 | 20k 全失败，50k 部分恢复；2.5 final speed 1.12 |
| 2 | **100/100** | 5/5 gains | 20k 全失败，50k 完全恢复 |
| 3 | 100/100 | 5/5 gains | 与 20k 一样全成功 |
| 4 | **0/100** | 5/5 gains 全失败 | 20k/50k 都完全不刹车（brake_mean 0），等同 base |

- 每个 gain 的成功率：2.5 **60/100**（seed 1/4 失败）；3.5/5.0/6.5/7.5 各 **80/100**（seed 4 失败）。
- 50k 成功 seeds 的 stop progress：2.5 约 63.6–63.8；3.5 61.2–62.8；5.0 58.7–60.2；6.5 57.2–58.5；7.5 56.4–57.6。seed1 的停车点整体更晚，和它 2.5 失败一致。
- 50k 的所有 round 共 75.5 s（5 seeds）；20k 5 seeds 约 36 s。
- **50k 时预算能修复一部分失败（seed2、seed1），但不能修复 seed4 的“完全不刹车”；100k 才恢复 seed4。**

### 3.4 100k 预算检查（α=.25，5 seeds，配对）

| seed | success / total | 逐 gain 结果 | 说明 |
|---:|---:|---|---|
| 0 | 100/100 | 5/5 gains | 20k/50k/100k 都全成功 |
| 1 | **100/100** | 5/5 gains | 50k 仅 2.5 失败，100k 恢复 |
| 2 | **100/100** | 5/5 gains | 50k 已恢复，100k 保持 |
| 3 | 100/100 | 5/5 gains | 20k/50k/100k 都全成功 |
| 4 | **100/100** | 5/5 gains | 20k/50k 完全不刹车，**100k 学会** |

- 每个 gain 都 **100/100**；stop 距离：2.5 约 63.4–63.8；3.5 61.0–61.3；5.0 58.6–58.9；6.5 57.0–57.4；7.5 56.4–56.6。
- 100k 5 seeds 共 132.8 s；比 50k 多约 1.8×，是 SAC 20k 的约 5× 预算。
- **seed4 的失败是预算/探索，不是该 seed 无能力；但 100k 不是唯一解，刹车先验在 20k 就能 500/500（见 `brake_task_brake_prior_mock/`）。**

### 3.5 耗时

| 运行 | seeds | wall |
|---|---:|---:|
| PPO α=.15 20k | 3 | 20.9 s |
| PPO α=.25 20k | 3 | 22.2 s |
| PPO α=.25 20k | +2 | 14.1 s |
| PPO α=.25 50k | 5 | 75.5 s |
| PPO α=.25 100k | 5 | 132.8 s |
| SAC α=.25 20k（Round 146） | 3 | ~173 s |

PPO 更快，但这里比较的是**成功率/可靠性**，不是墙钟效率；SAC 的 off-policy 更新更贵，但 20k 就 3/3 seeds 全成功。注：本轮测量时主 CARLA 闭环在跑（GPU ~6.8 GB/99%），PPO 只用 CPU，墙钟可能受 CPU 竞争影响，仅作粗略参考。

## 4. 结论

1. **同预算同 α 下 SAC 明显更可靠**：SAC 20k/α=.25 **300/300**；PPO 20k/α=.25 **200/500**；PPO 20k/α=.15 **0/300**。上一轮“预算/α 未对齐”的保留意见已被补齐。
2. **100k 无先验能 500/500**：PPO α=.25 20k→50k→100k 为 **200/500→380/500→500/500**；seed4 在 100k 恢复。所以 20k/50k 的失败至少部分是预算/探索，不是该 seed 无能力。
3. **50k 不是收敛点，100k 才是无先验的收敛点**：50k 仍 seed4 0/100、seed1 仅低 gain 失败；100k 全 5 seeds 全 gain 成功。把 50k 当最终结论会低估 PPO。
4. **刹车先验比加预算更划算**：`brake_task_brake_prior_mock` 中 stop 后固定 brake bias=.25/.50，PPO 20k 都是 **500/500**，wall ~33 s/5 seeds；100k 无先验 132.8 s。固定规则 bias=.5 单独也 100%。
5. **20k 的失败是 seed 级双峰，不是 gain 泛化**：成功 seed 全 gain 成功，失败 seed 全 gain 失败；50k 后 seed1 才变成“仅低 gain 失败”的渐变。
6. **α 决定 PPO 能否进入刹车模式**：α=.15 在 20k 几乎不刹车；α=.25 让 2/5 seeds 在 20k 学会，50k 后到 4/5 seeds，100k 才 5/5。
7. **场景选型**：brake-required/急刹场景，优先“规则/刹车先验 + residual”或 SAC 20k；纯 PPO 无先验需要约 100k。speed-tracking strong base 仍 PPO α=.15。
8. **成功策略质量接近**：PPO 成功 seeds 的 stop 与 SAC 基本一致；差距在探索/预算，不在最终策略形态。
9. **不能外推 CARLA**：mock 10 维/3 维、rolling stop 0.75 m/s、20 episodes/gain；真实 IVFC 需重新验证。

## 5. 坑

1. **seed 数不对齐**：SAC 3 seeds、PPO α=.25 5 seeds；严格同 seeds 0–2 比较，20k PPO 是 100/300 vs SAC 300/300。seed 3/4 是看到 0–2 后补跑，20k 的 5-seed 成功率有选择偏差；50k 用同一组 5 seeds，20k vs 50k 是配对的。
2. **不要只看 gain 平均**：PPO α=.25 20k 每个 gain 都是 40/100，看起来“稳定 40%”，实际是 2 seeds 100%、3 seeds 0% 的双峰。必须报告逐 seed。
3. **预算曲线不是单调小样本结论**：20k/50k/100k 分别是 200/380/500，100k 才让 seed4 恢复；不能把 50k 的 380/500 当收敛上限，也不能把 100k 的 500/500 当所有 seeds 保证。
4. **α=.15 20k 全失败不否定 200k**：`brake_task_mock` 中 α=.15 200k 在 gain≥5 已 20/20；20k 是预算不足 + α 偏小，不是算法完全不能学。
5. **0.75 m/s 是 rolling stop**，不是完全停车；0.3 m/s 全停 pilot 仍 0/20。
6. **20 episodes/gain、二值 success**：40/100、60/100 与 100/100 的置信区间不窄；要估计成功概率需 10+ seeds。
7. **墙钟不可比**：PPO on-policy 很快，SAC off-policy 更新慢；这里只比成功率，不做 compute-matched 结论。
8. **无 CARLA、无真实 brake 动力学**：mock 的 nominal max_decel 固定 5.0，低/高 gain 是 zero-shot 评估；主 CARLA 闭环未接、未干预。

## 6. 下一步

- 诊断 seed4 的 20k/50k 失败：打印 50 m 后 brake/速度轨迹，确认是“梯度没进入 brake”“刹车被 steer 抑制”还是初始动作饱和；100k 已能恢复，重点转向为什么需要这么久。
- PPO α=.25 100k 补到 10 seeds；再扫 α=.3/.4，看能否降低所需预算。
- 试刹车偏置/课程（已做 20k 500/500，见 `brake_task_brake_prior_mock/`）、SAC→PPO 蒸馏/BC 初始化。
- 加 jerk/comfort/停车窗口；brake prior 停得更早/更重，需确认舒适性；距离/物理先验的舒适性对照见 `brake_task_distance_prior_mock/`（停得准 ≠ 停得舒服）。
- 对齐预算做 SAC 50k，确认 SAC 是否仍 100%；再加完全停车 0.3 m/s、jerk/舒适性、动态 brake gain。
- 仍 CPU-only，不接 CARLA；speed-tracking 主线仍 PPO α=.15 + shield。
