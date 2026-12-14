# BC base + residual SAC mock smoke

**目的**：验证“先 SFT/BC，再在 BC 策略上做 residual RL”的混合路线。  
**不是 CARLA benchmark**：mock 环境、单 seed；BC 用 20 episodes 专家数据，residual SAC 20k 步。

## 1. 设计

- Expert：固定 rule policy（同 `residual_sac_mock` 的 strong base）。
- BC：MLP 10→64→64→3，20 episodes / 3,216 states，300 epochs MSE。
- Base = BC 策略（冻结，确定性）；residual = `a=clip(a_BC+0.25*SAC_residual)`。
- SAC 20k 步，CPU；评估 10 episodes。

## 2. 运行

```bash
cd experiments/rl_algorithms/bc_residual_sac_mock
../../../envs/rl_smoke/bin/python run.py
```

日志：`run.log`。

## 3. 结果（2026-12-11，CPU）

| 策略 | eval reward | progress |
|---|---:|---:|
| expert | 80.3 | 100.4 m |
| BC | 74.1 | 100.4 m |
| BC + residual SAC | **71.8 ± 0.6** | — |
| 耗时 | 158.0 s | — |

**结论：BC + residual SAC 没有提升，反而略降（74.1→71.8）。**  
BC loss 2.5e-4，已拟合专家动作；residual 20k 步没有找到有用的修正，可能把 BC 的细节（速度/舒适度）改坏。

## 4. 与 rule-base residual 的对比

| base | base eval | residual SAC |
|---|---:|---:|
| rule strong | 80.3 | **85.7** |
| BC | 74.1 | **71.8** |

rule base 更“规则/平滑”，residual 有空间；BC base 的动作分布更窄/更确定，residual 可能过拟合或破坏。

## 5. 坑

1. BC loss 小 ≠ 闭环好；residual 需要看 base 的动作分布/饱和情况。
2. alpha=0.25 可能对 BC base 太大；没有做 alpha 扫描。
3. 单 seed、20k SAC；不能据此否定 BC+RL。
4. 评估必须同时跑 base-only 与 residual；只看 residual 会误判。
5. 158 s 主要是 SAC 20k；CARLA 下不可比。

## 6. 对 IVFC 的意义

- “SFT + residual RL”方向仍合理，但不能假设 residual 一定提升；需要：
  - 限制 residual 幅度/加平滑惩罚；
  - 用更弱/更规则的 base，或先做 alpha 扫描；
  - 评估速度/舒适度/碰撞，而不只看 reward。
- 当前 mock 证据：rule base 上 residual 有提升；BC base 上没有。IVFC 的 AutoMoT base 更接近 BC，需谨慎验证。
- 第一版建议先用 rule/控制器 base 做 residual，再逐步替换为 AutoMoT。

## 7. 下一步

- 对 BC base 扫 alpha 0.05/0.1/0.25，并加 residual 惩罚；
- 试 BC + residual PPO（on-policy，可能更稳）；
- 3 seeds；仍不接 CARLA、不占 GPU。
