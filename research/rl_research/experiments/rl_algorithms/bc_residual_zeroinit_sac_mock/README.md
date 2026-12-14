# BC base + zero-init residual SAC mock smoke

**目的**：验证“residual 头零初始化”能否避免上一轮 BC+residual 的退化。  
**不是 CARLA benchmark**：mock 环境、单 seed；BC 300 epochs，SAC 20k 步。

## 1. 设计

- Expert：固定 rule policy。
- BC：MLP 10→64→64→3，20 episodes / 3,216 states，300 epochs。
- Base = 冻结 BC；residual = `a=clip(a_BC + 0.25*SAC_residual)`。
- 初始化：
  - residual actor 的 `mu.weight/bias = 0`（初始均值 0）；
  - `log_std.weight=0`、`log_std.bias=-3`，并冻结（std≈0.05）。
  - 因此 step 0 时 residual≈0，动作应等于 BC base。
- SAC 20k 步，CPU；评估 10 episodes。

## 2. 运行

```bash
cd experiments/rl_algorithms/bc_residual_zeroinit_sac_mock
../../../envs/rl_smoke/bin/python run.py
```

日志：`run.log`。

## 3. 结果（2026-12-11，CPU）

| 策略 | eval reward | progress |
|---|---:|---:|
| expert | 80.3 | 100.4 m |
| BC | 74.1 | 100.4 m |
| BC + zero-init residual SAC | **21.3 ± 9.9** | — |
| 耗时 | 113.7 s | — |

**结论：零初始化也没有救回来，反而更差（74.1→21.3）。**  
step 0 的 residual 是 0（等价 BC base），但 20k SAC 更新把 residual 均值推坏；冻结 log_std 只限制了方差，没有限制均值漂移。

## 4. 原因假设

1. **零初始化只保证 t=0**；SAC 的 critic/熵目标会继续更新 `mu`，没有 KL/行为约束。
2. 冻结 `log_std` 到 -3 让探索很小，但均值仍可大幅移动；策略可能学到 critic 偏差。
3. BC base 的动作分布窄；residual 均值一旦漂移，闭环迅速退化。
4. 单 seed、20k SAC；不能据此说零初始化无用，但“只零初始化”不够。

## 5. 需要的最小修复

- 加 **KL to BC** 或 behavior cloning 正则（residual 输出惩罚）；
- residual 均值/输出层 **weight decay** 或 L2；
- 小学习率 + 更短训练 + 早期停止（按 base-only 评估）；
- 用 **residual 幅度惩罚**（|residual|、|Δresidual|）；
- 或先冻结 residual 为 0 跑基线，再逐步放开。

## 6. 对 IVFC 的意义

- AutoMoT/SFT base 更接近 BC，residual RL 不能只靠零初始化；必须加行为约束/惩罚。
- 第一版 residual 建议：
  - base 用 rule/控制器（已验证 residual 有提升）；
  - AutoMoT base 先只做小 alpha + 强 KL/惩罚 + 安全层；
  - 监控 base-only vs residual 的闭环差异，退化就回滚。
- 仍不接 CARLA、不占 GPU。

## 7. 下一步

- 实现 residual KL/BC 正则与幅度惩罚，重新跑；
- 3 seeds；仍 CPU-only。
