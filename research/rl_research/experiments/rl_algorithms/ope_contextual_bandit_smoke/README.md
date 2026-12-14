# Off-policy evaluation smoke（contextual bandit，3 seeds × 200 reps，CPU）

**合成 contextual bandit，不是 sequential RL OPE benchmark，不是 IVFC/CARLA。** 验证 DM / IPS / SNIPS / DR 在模型 misspecification 与行为策略 support 变窄时的 bias-variance 行为。

## 1. 设计

- 上下文 `x ~ N(0,1)`；行为策略 `a ~ Bernoulli(p_b)`, 与 x 独立；已知 propensity `P(a=1)=p_b`、`P(a=0)=1-p_b`。
- 奖励：`r(x,a) = 0.2 + 0.4x + a·(0.3 + 0.7x) + N(0, 0.2²)`（含 `a·x` 交互）。
- 目标策略：`π_e(a=1|x)=1[x>0]`，否则 a=0；true value 由 2,000,000 蒙特卡洛样本估计 = **0.6300**。
- 日志数据：n=2000，每设置 200 replications × 3 seeds（共 600 estimates）。
- 估计器：
  - **DM**：OLS 奖励模型 `[1, x, a]`（**故意 misspecified：省略 a·x 交互**），plug-in 目标策略；
  - **IPS**：`mean(1[a==π_e(x)]/π_b(a) · r)`；
  - **SNIPS**（self-normalized IPS）：`Σwr/Σw`；
  - **DR**：`mean(r̂(x,π_e(x)) + w·(r - r̂(x,a)))`，同一个 misspecified 模型 + 正确 propensity。
- 行为策略 support：`p_b ∈ {0.50, 0.10, 0.05}`（动作 1 越来越少；目标策略仍在一半状态选动作 1）。

## 2. 运行

```bash
cd /home/husky/IdeaProjects/ivfc2026/research/rl_research/experiments/rl_algorithms/ope_contextual_bandit_smoke
CUDA_VISIBLE_DEVICES="" \
  /home/husky/IdeaProjects/ivfc2026_data/envs/rl_research_envs/rl_smoke/bin/python run.py
```

日志：`run.log`。

## 3. 结果（true value = 0.6300；600 estimates/设置）

| 行为 p_b | 估计器 | mean | bias | std | RMSE |
|---:|---|---:|---:|---:|---:|
| 0.50 | DM (misspec.) | 0.3491 | -0.2810 | 0.0204 | 0.2817 |
| 0.50 | IPS | 0.6279 | -0.0022 | 0.0321 | 0.0322 |
| 0.50 | SNIPS | 0.6288 | -0.0012 | 0.0296 | 0.0296 |
| 0.50 | **DR** | 0.6277 | -0.0024 | **0.0215** | 0.0217 |
| 0.10 | DM | 0.3501 | -0.2799 | 0.0278 | 0.2813 |
| 0.10 | IPS | 0.6285 | -0.0016 | 0.0752 | 0.0752 |
| 0.10 | SNIPS | 0.6280 | -0.0021 | 0.0526 | 0.0526 |
| 0.10 | DR | 0.6280 | -0.0020 | 0.0373 | 0.0373 |
| 0.05 | DM | 0.3509 | -0.2791 | 0.0386 | 0.2818 |
| 0.05 | IPS | 0.6331 | +0.0031 | **0.1115** | 0.1115 |
| 0.05 | SNIPS | 0.6292 | -0.0008 | 0.0748 | 0.0748 |
| 0.05 | DR | 0.6285 | -0.0016 | 0.0535 | 0.0535 |

- 全部 finite；总耗时 **0.28 s** CPU。
- DM 因漏掉交互项 bias -0.28，哪怕方差小也 RMSE ~0.28；IPS/SNIPS/DR 在 support 内基本无偏。
- 当行为策略动作 1 概率从 .50 降到 .05（support 变窄/权重变大）：IPS std .032→.075→.112（~3.5×），SNIPS .030→.053→.075，DR .022→.037→.054；DR 仍比 IPS 方差低（模型抓住了主效应，IPS correction 修正 misspecification）。
- 仅 contextual bandit（无长时程乘积权重/状态分布），真实 OPE 更长、更难；support 为 0 时 IS/DR 失效（无法估计未见 target action）。

## 4. 不是什么 / 坑

- 不是 sequential RL OPE benchmark（Voloshin/COBS）复现；没有轨迹/horizon/FQE/DICE/MAGIC/置信界。
- 行为策略独立于 x 且 propensity 精确已知；真实日志（尤其多版本控制器/CARLA 采集）propensity 未知/混合、连续动作密度比难估。
- 没有 reward 模型 misspecification 的自动检测；DR 的“unbiased if either model or propensities correct”依赖 support；若 propensity 也估错，DR 会有偏。
- 没有 r16 数据、没有 CARLA、没有 GPU。
