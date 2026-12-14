# BC base + residual PPO mock smoke

**目的**：在 `bc_residual_sac_mock` 之后，把 residual 从 SAC 换成 on-policy PPO，验证 BC/SFT + residual RL 是否更稳。  
**不是 CARLA benchmark**：mock 环境、单 seed；BC 300 epochs，PPO 50k 步。

## 1. 设计

- Expert：固定 rule policy。
- BC：MLP 10→64→64→3，20 episodes / 3,216 states，300 epochs。
- Base = 冻结 BC；residual = `a=clip(a_BC + alpha*PPO_residual)`。
- PPO 50k 步，CPU；alpha 0.25/0.5；评估 10 episodes。

## 2. 运行

```bash
cd experiments/rl_algorithms/bc_residual_ppo_mock
ALPHA=0.25 TAG=a0.25 ../../../envs/rl_smoke/bin/python run.py
ALPHA=0.5  TAG=a0.5  ../../../envs/rl_smoke/bin/python run.py
```

日志：`run_a0.25.log`、`run_a0.5.log`。

## 3. 结果（2026-12-11，CPU）

| 策略 | eval reward | progress |
|---|---:|---:|
| expert | 80.3 | 100.4 m |
| BC | 74.1 | 100.4 m |
| BC + residual SAC (20k, α=.25) | 71.8 | — |
| BC + residual PPO (50k, α=.25) | **65.3 ± 1.3** | — |
| BC + residual PPO (50k, α=.5) | **59.1 ± 0.6** | — |
| PPO 耗时 | 18.5 s/run | — |

**结论：BC base 上 residual PPO 更差（74.1→65.3/59.1），比 SAC residual 还差。**

## 4. 原因假设

1. **残差策略是随机初始化**，不是零初始化；训练开始就把 BC base 推离原动作，BC base 比 rule base 更脆弱。
2. **BC 动作分布窄/饱和**（sigmoid/tanh 输出），残差探索容易落在无效区域。
3. **没有 KL/行为正则**，RL 目标（reward）可以把速度/舒适度细节改坏。
4. 单 seed、50k PPO；不能据此否定 BC+RL，但说明“直接加随机 residual”不可行。

## 5. 对 IVFC 的意义

- “SFT + residual RL”不能直接套；必须：
  - **residual 头零初始化 / 输出层初始为 0**；
  - alpha warmup（0→目标值）；
  - 加 residual 幅度/平滑惩罚；
  - KL 到 SFT 策略或 behavior cloning 正则；
  - 先冻结 base、只训练极小的 residual MLP。
- rule base 上 residual 有效（80.3→85.7），BC base 上无效（74.1→65.3），说明 base 的鲁棒性/动作分布很关键。
- AutoMoT 更接近 BC base，第一版 residual 必须零初始化 + 小 alpha + 安全层。

## 6. 下一步

- 实现零初始化 residual 头（输出层 weight/bias=0）与 alpha warmup；
- 加 residual 惩罚/KL to BC；
- 3 seeds；仍不接 CARLA、不占 GPU。
