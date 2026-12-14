# Lagrangian PPO mock smoke：cost → reward penalty → λ 更新

**目的**：验证“cost 上报 → 惩罚 reward → 用 rollout 平均 cost 更新 λ”这条链路，不是证明约束 RL 有效。  
**环境**：`experiments/rl_algorithms/mock_ivfc_env/` 的玩具车道保持；动作 3 维 `throttle/brake/steer`；CPU。

## 1. 设计

- cost 定义（mock env 的 `info["cost"]`）：`|lateral| > 1.0 m` 的“路肩带”，硬出界阈值仍是 2.0 m；每步 0/1。
- 三种模式：
  - `baseline`：只用 task reward；
  - `fixed`：`reward - 1.0 * cost`；
  - `adaptive`：`reward - λ * cost`，每个 PPO rollout 更新
    `λ ← max(0, λ + η * (mean_cost - budget))`，`η=0.05`，`budget=0.05`。
- 训练：SB3 PPO，2 个并行 mock env，20k 步（默认）；可选 100k 步。
- 评估：5 个 episode，原始 env（不加惩罚），报告 reward、cost/step、平均速度、progress、最终 λ。

## 2. 运行

```bash
cd experiments/rl_algorithms/lagrangian_ppo_mock
../../../envs/rl_smoke/bin/python run.py              # 20k
TOTAL_STEPS=100000 ../../../envs/rl_smoke/bin/python run.py   # 100k
```

## 3. 结果（2026-12-11，100k 步，CPU）

日志：`run_100k.log`。

| 模式 | eval reward | eval cost/step | 平均速度 | progress | 最终 λ | 耗时 |
|---|---:|---:|---:|---:|---:|---:|
| baseline | 68.7 | 0.000 | 6.41 | 48.1 | 0 | 16.3 s |
| fixed λ=1 | 4.8 | 0.185 | 5.89 | 8.0 | 1.0 | 15.9 s |
| adaptive | 3.5 | 0.136 | 5.52 | 6.5 | 1.97 | 15.9 s |

20k 步版本见 `run.log`：baseline reward 10.9 / cost 0.167；adaptive λ=0.45 / cost 0.463。  
**结论：链路跑通，但朴素 Lagrangian 惩罚在 toy 上不稳定，不能作为算法效果证据。**

## 4. 解释 / 坑

1. **λ 棘轮效应**：训练早期 cost 高，λ 被推高；之后即使 cost 下降，λ 也不会快速回落，导致策略过度保守、reward 崩。
2. **fixed λ 也会崩**：λ=1 的惩罚相对 task reward 太强，PPO 学到“少动/早停”，不是安全驾驶。
3. **baseline 在 100k 评估时 cost=0**，但训练中期仍有 cost；说明“最终评估 cost”会掩盖训练不稳定。
4. **只有 reward penalty 没有 cost critic**：λ 基于 rollout 平均 cost，噪声大；真正的 Lagrangian PPO 应同时学 `V_c`，用 cost advantage。
5. **cost 尺度/预算**：0/1 cost + budget 0.05 是任意选的；IVFC 要按 episode 长度/场景重新标定。
6. **mock 动力学是玩具**：这里的“安全”只是横向偏移，不能外推到 CARLA。

## 5. 对 IVFC 的启示

- 不要直接把 cost 乘一个固定大系数塞进 reward；先做 **cost critic + λ warmup/衰减 + shield**。
- λ 只在 cost 超预算时缓慢增加，并设上限/回退；训练日志必须同时看 reward 和 cost。
- 评估要分 shield on/off，并报告 cost 分布，不只报均值。
- 第一版仍建议 collision/off-road 作为硬 cost，不要用“路肩带”这种软阈值代替。

## 6. 下一步

- 在 mock env 上实现双头 PPO（reward critic + cost critic），用 cost advantage 而不是 reward penalty；
- 加 λ warmup / 上限 / 衰减，比较稳定性；
- 把 cost 换成“超速/急转/出路肩”的组合，做消融；
- 仍不接 CARLA、不占 GPU。
