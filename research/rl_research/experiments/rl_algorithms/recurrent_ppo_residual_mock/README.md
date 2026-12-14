# RecurrentPPO residual mock smoke（连续 3 维）

**目的**：把 residual 策略从 MLP PPO/SAC 换成 **RecurrentPPO（MlpLstmPolicy）**，验证连续 3 维 `throttle/brake/steer` residual 的 LSTM 链路。  
**不是 CARLA benchmark**：mock 环境；strong α=.25 已跑 3 seeds，其余配置单 seed，20k 步。

## 1. 设计

- base policy 与 `residual_ppo_mock` 相同：strong / weak 两档；
- residual：`a = clip(a_base + alpha * LSTM_residual, low, high)`，动作 `Box(-1,1,(3,))`；
- RecurrentPPO：`n_steps=256`、`batch_size=128`、`n_epochs=5`、`lr=3e-4`、`gamma=0.98`，20k 步；
- 评估：**手动维护 `lstm_states` / `episode_start`**，10 episodes；base-only 同样 10 episodes。

## 2. 运行

```bash
cd experiments/rl_algorithms/recurrent_ppo_residual_mock
ALPHA=0.25 TAG=strong_a0.25 ../../../envs/rl_contrib/bin/python run.py
ALPHA=0.5 BASE_MODE=weak TAG=weak_a0.5 ../../../envs/rl_contrib/bin/python run.py
# 3 seeds strong α=.25
for s in 0 1 2; do SEED=$s ALPHA=0.25 BASE_MODE=strong TAG=strong_a0.25_s${s} ../../../envs/rl_contrib/bin/python run.py > seed_strong_a0.25_s${s}.log 2>&1; done
# 3 seeds strong α=.10/.15
for a in 0.1 0.15; do for s in 0 1 2; do SEED=$s ALPHA=$a BASE_MODE=strong TAG=strong_a${a}_s${s} ../../../envs/rl_contrib/bin/python run.py > seed_strong_a${a}_s${s}.log 2>&1; done; done
../../../envs/rl_contrib/bin/python analyze_seeds.py
```

日志：`run.log`、`seed_strong_a0.25_s*.log`、`seed_strong_a0.1_s*.log`、`seed_strong_a0.15_s*.log`、`sweep_strong_a0.5.log`、`sweep_weak_a0.5.log`。

## 3. 结果（2026-12-11，CPU）

| base | alpha | base eval | RecurrentPPO residual | base progress | residual progress | 耗时 |
|---|---:|---:|---:|---:|---:|---:|
| strong | 0.25 | 80.3 | **91.3 ± 1.1** | 100.4 m | 100.4 m | 71.1 s |
| strong | 0.50 | 80.3 | 76.7 ± 1.0 | 100.4 m | 100.3 m | 72.0 s |
| weak | 0.50 | 28.0 | **5.2 ± 1.7** | 76.5 m | 24.5 m | 72.3 s |

### strong α=.25：3 seeds（2026-12-12）

| seed | RecurrentPPO residual | 同 seed base |
|---:|---:|---:|
| 0 | 91.3 ± 1.1 | 80.3 |
| 1 | 81.4 ± 0.9 | 80.3 |
| 2 | 84.3 ± 0.9 | 80.3 |
| **mean** | **85.7 ± 5.1（across seeds）** | 80.3 |

**3-seed 结论：91.3 是 seed 0 的幸运值，不可复现。** mean 85.7±5.1，和 residual SAC 85.7 持平，远低于单 seed 的 91.3；seed 1 只比 base 高 1.1。RecurrentPPO 的 strong 结果不稳健。

### strong α=.10 / .15：各 3 seeds（2026-12-12）

| alpha | seed 0 | seed 1 | seed 2 | mean ± sd（across seeds） |
|---:|---:|---:|---:|---:|
| 0.10 | 85.8 | 80.6 | 87.6 | **84.7 ± 3.6** |
| 0.15 | 78.7 | 81.1 | 82.3 | **80.7 ± 1.8** |
| 0.25 | 91.3 | 81.4 | 84.3 | **85.7 ± 5.1** |

**alpha 扫描结论：**

- α=.10 mean 84.7±3.6，仍高方差，seed1 只比 base 高 0.3；
- α=.15 mean 80.7±1.8，基本等于 base（80.3），没有收益；
- α=.25 mean 85.7±5.1，方差最大；
- **没有稳定 alpha**；α 与收益非单调，seed 方差主导；
- RecurrentPPO 不适合作为第一版 residual 首选，仍优先 MLP SAC。

对照（同 base/接口，20k/50k）：

| 算法 | strong .25 | weak .5 |
|---|---:|---:|
| SAC residual | 85.7 | **82.4** |
| MLP PPO residual | 86.6 | 64.3 |
| RecurrentPPO residual | **85.7（3 seeds；seed0 91.3）** | **5.2** |

**结论：**

- strong base 小修正（α=.25）下，**seed 0 的 91.3 不能代表 3 seeds**；3-seed mean 85.7±5.1，和 SAC 85.7 持平，seed 1 只比 base 高 1.1；
- α=.5 过大，strong base 降到 76.7；
- **weak base + α=.5 灾难性崩溃（5.2，progress 24.5）**：LSTM residual 在大修正/差 base 下不稳，远差于 SAC 的 82.4；
- 单 seed/3 seeds 都是 toy；不能据此说 LSTM 一定好/坏。

## 4. 坑 / 注意

1. **评估必须维护 LSTM state**：`RecurrentPPO.predict(obs, state=lstm_states, episode_start=...)`；直接用无状态的 `evaluate_policy` 可能给出错误结果。本实验用显式状态循环。
2. LSTM 的 `episode_start` 要在每个 episode 第一步置 True，之后 False。
3. RecurrentPPO 训练/推理都比 MLP 慢；CARLA 20Hz 下要测延迟。
4. weak base 崩溃可能是 LSTM 过拟合/状态漂移/alpha 过大；需要更小 alpha、残差惩罚、3 seeds。

## 5. 对 IVFC 的意义

- 如果 base（AutoMoT）已经很强，RecurrentPPO 的小 residual 有潜力；但必须先做状态管理和稳定性验证；
- 如果 base 弱/需要大修正，SAC 仍更稳（至少在本 mock 上）；
- 第一版仍建议 MLP SAC；RecurrentPPO 作为“历史建模 + 小残差”的研究分支，不进主路线。

## 6. 下一步

- strong α 扫描已完成（.1/.15/.25 各 3 seeds），没有稳定 alpha；不建议继续只扫 alpha；
- weak base 加 residual 惩罚/更小 alpha，诊断 5.2 崩溃；
- 对比“4 帧堆叠 MLP” vs “单帧 + LSTM”的延迟/样本效率；
- 仍不接 CARLA、不占 GPU。
