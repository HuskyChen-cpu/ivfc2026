# DAgger mock smoke（expert → BC → DAgger）

**目的**：验证模仿学习 + 专家纠正链路：强 rule expert → BC 学生 → 3 轮 DAgger（学生 rollout、专家在访问状态上打标）。  
**不是 CARLA benchmark**：mock 环境、单 seed、简单 MLP；结果只说明链路与现象。

## 1. 设计

- Expert：固定 rule policy（同 `residual_sac_mock` 的 strong base）：
  - `throttle=clip(0.45+0.25*(target_speed-speed),0,1)`，`steer=clip(-0.4*lateral-0.8*heading,-1,1)`。
- Student：MLP 10→64→64→3；输出 sigmoid(throttle/brake)、tanh(steer)。
- 初始数据：20 episodes，3,216 states，专家动作。
- BC：300 epochs full-batch MSE。
- DAgger：每轮用学生 + 0.15 高斯噪声跑 10 episodes，收集访问状态，专家重新打标，聚合后重训；共 3 轮。
- 评估：10 episodes，确定性学生，raw env。

## 2. 运行

```bash
cd experiments/rl_algorithms/dagger_mock
../../../envs/rl_smoke/bin/python run.py
```

日志：`run.log`。

## 3. 结果（2026-12-11，CPU）

| 阶段 | 数据量 | BC loss | eval reward | progress |
|---|---:|---:|---:|---:|
| expert | — | — | 80.3 | 100.4 m |
| BC (iter 0) | 3,216 | 0.0003 | 74.1 | 100.4 m |
| DAgger iter 1 | 4,595 | 0.0014 | 73.5 | 100.3 m |
| DAgger iter 2 | 6,202 | 0.0017 | 73.9 | 100.4 m |
| DAgger iter 3 | 7,853 | 0.0019 | **72.7** | 100.3 m |

**结论：DAgger 没有提升，反而略降（74.1→72.7）。** 两者 progress 都到终点，差异在 reward（速度/舒适度/动作细节），不是“会不会到终点”。  
可能原因：expert 策略简单、BC 已拟合很好（loss 3e-4）；DAgger 用带噪学生访问状态，专家标签虽正确，但数据分布/特征/模型容量没有带来新信息；单 seed。

## 4. 坑

1. BC loss 很小不等于闭环好；闭环误差会累积，reward 对速度/舒适度敏感。
2. DAgger 需要“学生真的会去专家没见过的状态”；本 mock 学生很快也能到终点，分布差异小。
3. 专家是 rule policy，动作平滑/确定性；学生 MLP 难以完全复现其细节。
4. 单 seed；不能据此否定 DAgger，只能说明这个 toy 设置无收益。
5. `float(loss)` 会警告 requires_grad；应 `loss.detach().item()`（不影响结果）。

## 5. 对 IVFC 的意义

- IVFC 已有 SFT/专家数据；DAgger 需要 **在线专家查询**（autopilot/AutoMoT），成本和工程量大。
- 如果 SFT 已能到终点，DAgger 的增量可能只在速度/舒适度/长尾；要先定义 reward/指标，否则看不出收益。
- 更现实的混合路线仍是 **BC/SFT + residual RL** 或 **offline-to-online Cal-QL**；DAgger 作为数据增广/纠偏工具，不是第一枪。

## 6. 下一步

- 用更弱的学生/更窄的初始数据，让 DAgger 有分布转移可修；
- 评估速度/舒适度/碰撞，而不只是 reward；
- 3 seeds；仍不接 CARLA、不占 GPU。
