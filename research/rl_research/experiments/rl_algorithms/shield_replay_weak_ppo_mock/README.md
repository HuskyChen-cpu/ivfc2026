# Rule shield on weak residual PPO α=.5

**重要：合成 mock、2 seeds；不是 CARLA benchmark。**  
目的：上一轮 shield 在 base_weak/random 上有效/有害；本轮用**学习到的 weak residual PPO α=.5**，验证 shield 对弱策略的 on/off 影响。

## 1. 设计

- weak base：固定 `throttle=0.35, brake=0, steer=0`；
- residual PPO α=.5，50k 步，seed 0/1；
- 评估 20 episodes（seeds 123–142），shield off/on；
- shield 规则同 `shield_replay_mock`：speed cap、lateral 修正、hard brake、mutex；
- 指标：reward/progress/arrival/off-road、intervention rate、动作差、规则触发次数。

## 2. 运行

```bash
cd experiments/rl_algorithms/shield_replay_weak_ppo_mock
../../../envs/rl_smoke/bin/python run.py
```

日志：`run.log`。

## 3. 结果（2026-12-12，CPU）

| seed | shield | reward | progress | arrivals | off-roads | intervention | mean delta |
|---:|---|---:|---:|---:|---:|---:|---:|
| 0 | off | 64.2 | 100.3 | 20 | 0 | — | — |
| 0 | on | **72.7** | 100.4 | 20 | 0 | 33.7% | 0.202 |
| 1 | off | 53.4 | 100.3 | 20 | 0 | — | — |
| 1 | on | **72.3** | 100.4 | 20 | 0 | 55.5% | 0.213 |

规则触发：
- seed0：speed 1082、lateral 0、hard 0、mutex 1082；
- seed1：speed 1767、lateral 0、hard 0、mutex 1772。

**结论：**

1. shield on 后两个 seed 的 reward 都提升（64.2→72.7、53.4→72.3）；progress/arrival/off-road 不变（都到终点、无出界）。
2. intervention 33.7%/55.5%，几乎全部是 **speed cap + mutex**；lateral/hard 规则 0 次。
3. 这说明 shield 不只是“安全兜底”，还可能通过限速/互斥改善任务 reward（减少超速惩罚）。
4. 但不能据此说 shield 提升安全：两 seed 都没出界，shield 没有救场；主要是 reward shaping/限速。
5. 单环境/2 seeds；不能外推 CARLA。

## 4. 坑 / 注意

1. **shield 可能变成“隐形控制器”**：speed cap 频繁触发，reward 提升可能来自限速，而不是策略更好。
2. **intervention 高**：33–55% 的 step 被改；真实部署要记录原因和动作差。
3. **无 off-road 差异**：weak PPO 仍能到终点，shield 没有展示安全救场。
4. **mutex 与 env 重复**：触发计数包含重复互斥。
5. **2 seeds/20 episodes**；不能外推。

## 5. 对 IVFC 的意义

- shield 在弱策略上可能同时改善 reward 和安全性；但必须区分“真安全”与“限速 shaping”。
- 评估必须同时看：
  - reward/progress；
  - collision/off-road；
  - intervention rate/reason；
  - 投影前后动作差。
- 第一版规则 SafetyMonitor 可以保留，但要避免把 shield 的限速收益当成 RL 策略收益。
- 真实 CARLA 需要 shield on/off + 真实风险场景。

## 6. 下一步

- 在 CARLA 风险场景（行人/红灯/TTC）验证 shield 救场；
- 用 p95/最大干预幅度；
- 加“shield 依赖性”评估：训练时 shield on、评估时 off；
- 不接 CARLA；等真实闭环窗口。
