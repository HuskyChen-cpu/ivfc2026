# Residual SAC mock（20k 旧基线）

> **2026-12-14 更新**：本目录是 **20k 步**旧基线，strong base 77.3±7.9 被后来的 50k/20-episode best-of-5 **91.08±0.95** 覆盖；SAC 需要 30k–50k 才到 90+。详见 `../sb3_sac_bestof_mock/README.md`。
 smoke（IVFC 3 维控制）

**目的**：验证 IVFC P0 路线的最小形态：固定 rule-based base policy + 学习 3 维 residual（SAC）。  
**不是 CARLA benchmark**：mock 动力学是玩具，base 已经能跑完，residual 只做小幅修正。strong/weak α=.25 已做 3 seeds；其余配置单 seed。

## 1. 设计

Base policy（不使用学习）：

```text
throttle = clip(0.45 + 0.25 * (target_speed - speed), 0, 1)
brake    = 0
steer    = clip(-0.4 * lateral - 0.8 * heading, -1, 1)
```

Residual policy：

```text
a = clip(a_base + alpha * residual, action_low, action_high)
alpha = 0.25
```

- 动作空间：`Box(-1,1,(3,))`（residual）；
- SAC：MLP，20k 步，CPU，batch 256，lr 3e-4；
- 评估：base-only 与 residual 各 10 episodes，raw env。

## 2. 运行

```bash
cd experiments/rl_algorithms/residual_sac_mock
../../../envs/rl_smoke/bin/python run.py
# 3 seeds strong/weak α=.25
for m in strong weak; do for s in 0 1 2; do SEED=$s ALPHA=0.25 BASE_MODE=$m TAG=${m}_a0.25_s${s} ../../../envs/rl_smoke/bin/python run.py > seed_${m}_a0.25_s${s}.log 2>&1; done; done
../../../envs/rl_smoke/bin/python analyze_seeds.py
```

日志：`run.log`、`seed_strong_a0.25_s*.log`、`seed_weak_a0.25_s*.log`。

## 3. 结果（2026-12-11，CPU）

### 3.1 base 强度 × alpha（单 seed）

| base | alpha | base eval | residual eval（10 ep） | base progress |
|---|---:|---:|---:|---:|
| strong | 0.10 | 80.3 | 74.0 ± 1.1 | 100.4 m |
| strong | 0.25 | 80.3 | 85.7 ± 0.6 | 100.4 m |
| strong | 0.50 | 80.3 | 85.8 ± 0.5 | 100.4 m |
| weak | 0.25 | 28.0 | 74.0 ± 1.0 | 76.5 m |
| weak | 0.50 | 28.0 | 82.4 ± 0.7 | 76.5 m |

### 3.2 strong/weak α=.25：3 seeds（2026-12-12）

| base | seed 0 | seed 1 | seed 2 | mean ± sd（across seeds） |
|---|---:|---:|---:|---:|
| strong | 85.4 | 69.6 | 77.0 | **77.3 ± 7.9** |
| weak | 73.2 | 73.7 | 79.6 | **75.5 ± 3.6** |

**结论（修正）：**

- **strong base 的 85.7/85.8 是单 seed 结果，不可复现**：α=.25 的 3-seed mean 77.3±7.9，低于 base 80.3；seed1 只有 69.6。strong base 已到终点，residual 容易破坏而不是提升。
- **weak base 的补救方向仍成立**：3-seed mean 75.5±3.6，远高于 base 28.0；但单 seed 的 82.4 也偏高，真实均值约 75。
- alpha 0.25/0.5 的 85.7/85.8 不能作为 strong base 的可靠收益；不能据此说 residual SAC 在强 base 上有效。
- 耗时约 94–113 s/run（20k 步 SAC，CPU）。

## 4. 坑 / 注意

- residual 的 `alpha` 要限制；不限制会破坏 base。
- 评估必须同时跑 base-only 与 residual；只看 residual 会误判。
- 动作仍经过 env 的 throttle/brake 互斥和速率限制，residual 不能绕过。
- mock env 是玩具；不能把 85.7 当作 CARLA/IVFC 效果。
- 20k 步 109 s；CARLA 闭环会慢很多，必须串行/off-hours。

## 5. 对 IVFC 的意义

- 证明 **“冻结 base + 3 维 residual”** 的接口是可行的，和 `ivfc_adaptation.md` 的 P0 设计一致；
- 下一步把 base 换成 AutoMoT/控制器，residual 输入换成低维 ego/路线 + 降采样 BEV；
- 加 residual 幅度惩罚/动作平滑，避免 residual 学出抖动；
- 先在 S1/S7 短闭环验证，不要直接全场景。

## 6. 下一步

- strong base 已 3 seeds 且 mean 低于 base：不要继续在 mock strong 上调 alpha；要换更真实/更强的 AutoMoT base 或改奖励；
- weak base 加 residual 惩罚/更小 alpha，并扩 5 seeds；
- 试 alpha schedule（warmup）与更弱/更真实的 base（AutoMoT 控制器）；
- 对比 SAC vs PPO 的多 seed 方差，优先选稳定者；
- 仍不接 CARLA、不占 GPU。
