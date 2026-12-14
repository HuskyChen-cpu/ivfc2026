# BC base + penalty residual SAC mock smoke

**目的**：验证“小 residual + L2 幅度惩罚”能否让 BC/SFT base 的 residual RL 不退化。  
**不是 CARLA benchmark**：mock 环境；BC 300 epochs，SAC 20k 步；主配置 3 seeds + α/penalty 敏感性扫描。

## 1. 设计

- Expert：固定 rule policy。
- BC：MLP 10→64→64→3，20 episodes / 3,216 states，300 epochs。
- Base = 冻结 BC；residual = `a=clip(a_BC + alpha*SAC_residual)`。
- 训练奖励：`r_train = r_env - penalty * ||residual||^2`。
- `alpha=0.1`、`penalty=0.05`，SAC 20k 步，CPU。
- 评估：**raw env**（不加惩罚），手动组合 BC+residual，10 episodes；固定评估 seed 123–132。
- 3 seeds（训练/数据 seed 0/1/2；评估 seed 固定），另做 α/penalty 单因素扫描。

## 2. 运行

```bash
cd experiments/rl_algorithms/bc_residual_penalty_sac_mock
SEED=0 ALPHA=0.1 PENALTY=0.05 ../../../envs/rl_smoke/bin/python run.py
# 3 seeds + 敏感性扫描
bash sweep.sh
../../../envs/rl_smoke/bin/python analyze_sweep.py
```

日志：`run.log`、`sweep_*.log`、`sweep.log`。

## 3. 结果（2026-12-11，CPU）

| 策略 | eval reward（raw env） | progress |
|---|---:|---:|
| expert | 80.3 | 100.4 m |
| BC | 74.1 | 100.4 m |
| BC + residual SAC（无惩罚，α=.25） | 71.8 | — |
| BC + zero-init residual SAC | 21.3 | — |
| BC + residual PPO（α=.25） | 65.3 | — |
| **BC + penalty residual SAC（α=.1, penalty=.05）** | **81.7 ± 1.6（3 seeds: 81.2/83.4/80.4）** | 100.4 m |
| 耗时 | ~114 s/run | — |

**结论：3 seeds 均提升（BC 73.6–74.5 → 80.4–83.4，mean 81.7±1.6），略高于 expert 80.3。**  
小 alpha + L2 residual 惩罚把 residual 限制在 base 附近，避免了无惩罚/零初始化版本的漂移崩溃。

## 3.1 α/penalty 敏感性（seed 0，单因素）

| α | penalty | residual raw | 同 run BC | 说明 |
|---:|---:|---:|---:|---|
| 0.05 | 0.05 | 74.7 ± 1.9 | 74.1 | 修正太小，无提升 |
| 0.10 | 0.02 | 81.2 ± 0.5 | 74.1 | 与 penalty=.05 相同 |
| **0.10** | **0.05** | **81.2/83.4/80.4（3 seeds）** | 74.1/74.5/73.6 | 最佳；3 seeds 均提升 |
| 0.10 | 0.10 | 73.5 ± 0.6 | 74.1 | 惩罚过强，退化 |
| 0.20 | 0.05 | 77.6 ± 1.3 | 74.1 | 仍有提升，但不如 α=.1 |

- **α=.1 是当前 sweet spot**：α=.05 学不到有效修正，α=.2 开始变差；
- penalty 在 0.02–0.05 之间不敏感，0.1 过强；
- 除 3-seed 主配置外，其余配置只跑了 seed 0，不能宣称跨 seed 稳健。

## 4. 关键坑

1. **评估必须用 raw env**：训练 wrapper 的 reward 含 `-penalty*||residual||²`；直接用 `evaluate_policy` 会得到被惩罚的分数（之前 77.4 就是这样），不能和 BC/expert 比。
2. 惩罚系数/alpha 要小；alpha=.25 无惩罚会退化。
3. 零初始化只保证 t=0，不限制后续均值漂移。
4. 主配置 3 seeds，但评估只有 10 episodes；81.7 相对 expert 80.3 的余量很小，不能过度解读。
5. 惩罚会改变训练奖励，正式实验要记录 `raw_reward`、`penalty`、`residual_norm`。
6. 其余 α/penalty 组合只跑了 seed 0；需要扩 seed 才能判断参数稳健性。

## 5. 对 IVFC 的意义

- “SFT/AutoMoT + residual RL”可行，但必须：
  - 小 alpha（当前 α=.1；0.05 太小）；
  - residual L2/平滑惩罚；
  - KL 到 SFT 策略（更严格）；
  - 评估用 raw reward，不能把训练惩罚混进对比。
- mock 证据：BC 73.6–74.5→penalty residual 80.4–83.4（mean 81.7±1.6，3 seeds）；rule base 80.3→85.7（无惩罚也能提升）。AutoMoT 更接近 BC，应优先用 penalty/KL 版本。
- 第一版闭环仍建议：residual 零初始化/小 alpha + 惩罚 + SafetyMonitor，先 S1/S7 短测。

## 6. 下一步

- 加 KL to BC / 平滑惩罚（|Δresidual|），对比 L2 residual；
- 主配置扩到 5 seeds、评估 episodes 加到 20–30，确认 81.7 不是评估噪声；
- 其余 α/penalty 组合补 seed 1/2；
- 仍不接 CARLA、不占 GPU。
