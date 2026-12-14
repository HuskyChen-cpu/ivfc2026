# Rule shield on dangerous mock policies

**重要：合成 mock、无 PPO 训练；不是 CARLA benchmark。**  
目的：上一轮 strong PPO 上 shield 几乎不触发；本轮用 **base_weak** 和 **random** 两个危险策略，验证规则 shield 的救场能力和副作用。

## 1. 设计

- 策略：
  - `base_weak`：固定 `throttle=0.35, brake=0, steer=0`（无转向）；
  - `random`：每步均匀随机 `[throttle, brake, steer]`（固定 RNG seed）；
- Shield 规则与 `shield_replay_mock` 相同：speed cap、lateral 修正、hard brake、throttle/brake mutex；
- 每个策略 20 episodes（seeds 123–142），shield off/on；
- 指标：reward、progress、arrival、off-road、intervention rate、动作差、规则触发次数。

## 2. 运行

```bash
cd experiments/rl_algorithms/shield_replay_dangerous_mock
../../../envs/rl_smoke/bin/python run.py
```

日志：`run.log`。

## 3. 结果（2026-12-12，CPU）

| policy | shield | reward | progress | arrivals | off-roads | intervention | mean delta |
|---|---|---:|---:|---:|---:|---:|---:|
| base_weak | off | 31.3 | 78.1 | 8/20 | 12 | — | — |
| base_weak | on | **52.1** | **100.3** | **20/20** | **0** | 8.9% | 0.210 |
| random | off | -221.7 | 12.4 | 0/20 | 17 | — | — |
| random | on | -386.7 | 11.6 | 0/20 | **1** | 100% | 0.609 |

规则触发：
- base_weak：speed 215、lateral 113、hard 0、mutex 215；
- random：speed 0、lateral 2752、hard 372、mutex 5503。

**结论：**

1. **base_weak 上 shield 有明确救场**：reward 31.3→52.1，progress 78.1→100.3，arrival 8→20，off-road 12→0；intervention 8.9%。
2. **random 上 shield 降低 off-road（17→1），但 reward 更差（-221.7→-386.7）、progress 不升**；100% 干预，几乎一直在刹车/修正。
3. Shield 不是“安全又保性能”的免费午餐：在可纠正的弱策略上有效；在完全随机策略上只能减少出界，无法恢复任务。
4. off-road 从 17→1 仍不是 0；规则 shield 不能保证安全，尤其面对极端动作。
5. 合成/proxy/单环境；不能外推 CARLA。

## 4. 坑 / 注意

1. **intervention rate 高不等于好**：random 上 100% 干预，但 reward 崩。
2. **mutex 计入干预**：env 也会做互斥，shield 的计数有重叠；base_weak 的 mutex 215 包含真实纠正和重复处理。
3. **hard 规则触发少**：base_weak hard=0，仍靠 speed/lateral 救回；random hard=372。
4. **单环境/20 episodes**；没有多 seed。
5. **shield 依赖规则阈值**：阈值/修正方向对 CARLA 不一定适用。

## 5. 对 IVFC 的意义

- 规则 shield 可以在弱 base 上显著改善安全/完成率；这支持 SafetyMonitor 作为兜底。
- 但对完全随机/极端策略，shield 只能减少出界，无法恢复任务；不能把“off-road 降低”当成策略可用。
- 评估必须同时看 reward/progress/arrival + off-road + intervention；只看安全或只看 reward 都会误判。
- 真实 CARLA 的红灯/行人/TTC 规则更复杂，需要单独验证。

## 6. 下一步

- 对 weak residual PPO/SAC 策略做 shield on/off（不是固定 base/random）；
- 加入红灯/行人/TTC 规则；
- 用 p95/最大干预幅度评估；
- 不接 CARLA；等真实闭环窗口再做 on/off 验证。
