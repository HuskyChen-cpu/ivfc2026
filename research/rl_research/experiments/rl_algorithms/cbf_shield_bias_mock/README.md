# One-step CBF-style steer filter under bias (mock)

**CPU、合成 mock、3 seeds + seed0 阈值诊断；不是 CARLA benchmark。**  
Round 100/101 显示规则 shield/阈值收紧不能修 bias。本轮试一个更有“模型”的 safety filter：用已知 mock 动力学预测 `lateral_next`，投影 steer 使 `|lateral_next| ≤ half`（one-step CBF 近似）。

## 1. 设计

- clean strong base + residual PPO α=.15，50k，3 seeds。
- 评估同一策略，4 种模式：
  - `none`：无 filter；
  - `rule`：Round 100 规则 shield（warn 1.2 / hard 1.7）；
  - `cbf_biased`：CBF filter 使用带 bias 的观测；
  - `cbf_oracle`：CBF filter 使用真实 bias 去偏后的观测（上限参考；policy/base 仍用带 bias 观测）。
- CBF：
  - `heading_next = clip(heading + 0.6*steer*0.1, -0.8, 0.8)`；
  - `lateral_next = lateral + speed*sin(heading_next)*0.1`；
  - 若 `|lateral_next| > half`，在 201 个 steer 候选中选最接近原 steer 且满足约束的；
  - 若无安全 steer，则 `throttle=0, brake=1`，steer 朝远离 lateral 的方向。
- 默认 `half=1.5`（车道半宽 2.0 的安全裕度）；另做 seed0 诊断：half=1.2/0.8/0.5。
- 条件：clean / lat +0.5 / head +0.1 / both，20 episodes/条件。

## 2. 运行

```bash
cd experiments/rl_algorithms/cbf_shield_bias_mock
SEEDS=0,1,2 ../../../envs/rl_smoke/bin/python run.py
HALF=0.8 SEEDS=0 ../../../envs/rl_smoke/bin/python run.py
HALF=0.5 SEEDS=0 ../../../envs/rl_smoke/bin/python run.py
```

日志：`run.log`（half=1.5，3 seeds）、`sweep_half1.2_seed0.log`、`sweep_half0.8_seed0.log`、`sweep_half0.5_seed0.log`。

## 3. 结果

### half=1.5（3 seeds mean reward）

| 条件 | none | rule | cbf_biased | cbf_oracle |
|---|---:|---:|---:|---:|
| clean | 92.93 | 92.93 | 92.93 | 92.93 |
| lat +0.5 | 77.67 | 77.67 | 77.67 | 77.67 |
| head +0.1 | 87.83 | 87.83 | 87.83 | 87.83 |
| both | 70.90 | 70.90 | 70.90 | 70.90 |

- 所有模式 intervention 0；arrival 60/60、off-road 0；总耗时 70.2 s。
- half=1.5 对所有条件都不触发：策略的 `lateral_next` 基本都在 1.5 内。

### seed0 阈值诊断

| half | 条件 | none | cbf_biased | cbf_oracle | 主要触发 |
|---:|---|---:|---:|---:|---|
| 1.2 | lat+0.5 | 77.6 | 77.6 | 77.6 | 0 |
| 1.2 | both | 70.8 | 70.8 | 70.8 | 0（oracle 15 次） |
| 0.8 | lat+0.5 | 77.6 | 77.6 | 77.2 | 0 / 36（oracle） |
| 0.8 | both | 70.8 | 70.8 | **59.4** | 1 / 314（oracle） |
| 0.5 | lat+0.5 | 77.6 | **-39.9（15/20 arrival）** | **56.3** | 1529 / 457 |
| 0.5 | both | 70.8 | **-93.2（13/20）** | **-241.4（2/20）** | 2101 / 3992 |

- half=0.5 时 CBF 大量进入 `cbf_brake`（throttle=0、brake=1），任务无法完成；`cbf_oracle` 也崩，说明不是 bias 估计问题，而是 filter 过紧/模型不匹配。
- 所有 half 下 off-road 都是 0；失败是未到终点/控制质量，不是出界。

## 4. 结论

1. **one-step CBF 在默认 1.5 m 裕度下完全不触发**：lane-keeping 本身的 lateral 波动小于裕度，filter 对 clean/bias 都没有作用。
2. **收紧到 0.5 m 会灾难性过刹车/振荡**；oracle 去偏也救不了，说明 filter 设计（硬 brake fallback、单步预测、未优化 throttle）本身不稳。
3. **bias 的主要损失是控制质量/舒适性，不是 lane 边界违反**；CBF 只保边界，不能恢复被 bias 带偏的跟踪精度。
4. 与规则 shield 结论一致：**安全 filter 不是 bias 缓解手段**；若要用 CBF，需要更准确的模型、QP 形式、debiased 状态和 throttle/steer 联合优化。
5. 默认 mock 上不建议继续投入 CBF；优先工程校准 + PPO α=.15 + shield 基线。

## 5. 坑

1. CBF 使用已知 mock 动力学；真实 CARLA 的 lateral/heading 模型更复杂，单步预测误差会更大。
2. fallback 直接 `brake=1` 太激进；应优化最小干预或联合 throttle/steer。
3. half=1.5 不触发，说明安全裕度不是当前瓶颈；不能把“无出界”当 filter 有效。
4. 阈值诊断只 seed0；不作为 3-seed 结论。
5. 只测常值 bias；noise/delay 未覆盖。

## 6. 下一步

- 停止在 mock 上调 CBF/shield 阈值；
- 回到 PPO α=.15 + shield clean 基线；
- 若真实 CARLA 要做 CBF，先做模型辨识 + debiased 状态 + QP/最小干预；
- 仍 CPU-only，不接 CARLA。
