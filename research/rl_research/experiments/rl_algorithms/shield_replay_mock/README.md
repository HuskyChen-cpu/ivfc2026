# Rule-based shield replay smoke（strong residual PPO）

**重要：合成 mock、单 seed；不是 CARLA benchmark。**  
目的：训练一个 strong residual PPO α=.15，然后对同一策略做 **shield off/on 离线回放**，统计 intervention rate、动作差、reward/progress/arrival/off-road。

## 1. 设计

- 训练：strong base + residual PPO α=.15，50k 步，seed 0（无 shield）。
- 评估：固定 20 episodes（seeds 123–142），确定性策略。
- Shield 规则（加在 env 之后、动作前）：
  1. `speed > target+0.5`：throttle ≤ 0.25，brake ≥ 0.05；
  2. `|lateral| > 1.2`：steer 向中心修正 0.4，throttle ≤ 0.4；
  3. `|lateral| > 1.7`：throttle=0，brake=1，steer 向中心；
  4. throttle/brake 互斥（env 也会做，这里显式记录）。
- 指标：
  - shield off/on 的 reward、progress、arrivals、off-roads；
  - intervention rate、`mean_abs_delta = mean ||a_shield - a_raw||_1`；
  - 各规则触发次数。

## 2. 运行

```bash
cd experiments/rl_algorithms/shield_replay_mock
../../../envs/rl_smoke/bin/python run.py
```

日志：`run.log`。

## 3. 结果（2026-12-12，CPU）

```text
SHIELD_RESULT off_reward=93.5 off_progress=100.3 off_arrivals=20 off_offroads=0
              on_reward=93.5  on_progress=100.3  on_arrivals=20  on_offroads=0
              intervention_rate=0.055 mean_abs_delta=0.010
              reasons={'speed': 0, 'lateral': 0, 'hard': 0, 'mutex': 188}
```

**结论：**

1. shield on/off 的 reward/progress/arrivals/off-roads **完全相同**（93.5 / 100.3 / 20 / 0）。
2. intervention rate 5.5%，但触发全部来自 **mutex**（throttle/brake 互斥）；speed/lateral/hard 规则一次都没触发。
3. 说明该 mock 上 strong PPO 策略已经足够保守，speed/lateral shield 没有发挥空间；mutex 又被 env 重复处理。
4. 这是“shield 无收益”的 neutral 结果，不代表 shield 在真实 CARLA 无用；mock 场景太简单。
5. 单 seed/20 episodes；不能据此评价 DL/Dalal safety layer。

## 4. 坑 / 注意

1. **环境已做互斥/速率限制**：shield 再做一遍会统计到大量“伪干预”。
2. **没有真实危险场景**：mock 的 off-road 很少，speed/lateral 规则不触发。
3. **shield 可能掩盖策略缺陷**：本实验 on/off 相同，是因为策略本身安全；不能外推。
4. **只回放一个策略**：没有 weak base/危险策略，无法看 shield 的救场能力。
5. **固定 20 episodes**；没有多 seed。

## 5. 对 IVFC 的意义

- 规则 shield 在简单 mock 上几乎不干预；真实 CARLA 的红灯/行人/遮挡才会触发。
- 第一版仍应保留 SafetyMonitor，但**不能把 mock 的“零违规”当作安全证据**。
- 评估必须：
  - shield on/off；
  - intervention rate/reason；
  - 投影前后动作差；
  - collision/off-road/红灯。
- 若 shield 干预率极低，可能是场景太简单，也可能是规则没覆盖真实风险。

## 6. 下一步

- 用 weak/dangerous 策略或真实 r16 动作回放，制造更多违规；
- 加入红灯/行人/TTC 规则，做离线回放；
- 用 Dalal 式动作投影做对照；
- 不接 CARLA；等真实闭环窗口再做 on/off 验证。
