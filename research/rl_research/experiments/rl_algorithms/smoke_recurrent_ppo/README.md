# RecurrentPPO CPU smoke（CartPole-v1）

**目的**：验证 SB3-Contrib 的 **RecurrentPPO / MlpLstmPolicy** 在 CPU 上训练、序列处理、评估链路。  
**不是 IVFC benchmark**：CartPole 是离散动作，IVFC 是 3 维连续控制；这里只证明 recurrent policy 可用。

## 1. 环境 / 配置

- venv：`envs/rl_contrib`（Python 3.10 / torch 2.8.0+cpu / SB3 2.9.2 / sb3-contrib 2.9.2）
- 算法：`RecurrentPPO("MlpLstmPolicy")`
- 超参：`n_steps=128`、`batch_size=128`、`n_epochs=10`、`lr=3e-4`、`gamma=0.99`
- 训练：30k 步，CPU

## 2. 运行

```bash
cd experiments/rl_algorithms/smoke_recurrent_ppo
../../../envs/rl_contrib/bin/python run.py
```

日志：`run.log`。

## 3. 结果（2026-12-11，CPU）

| 算法 | 环境 | 步数 | eval mean | 耗时 |
|---|---|---:|---:|---:|
| RecurrentPPO | CartPole-v1 | 30,000 | **284.8 ± 32.9** | 147.6 s |

CartPole 的通过线是 195；30k 步已经明显超过，说明 recurrent 训练/评估链路正常。  
这是本轮 SB3-Contrib 实验中第一个在 toy 任务上明确学会的算法（TQC/CrossQ 10k Pendulum 都还接近随机）。

## 4. 对 IVFC 的意义

- IVFC 有 4 帧历史；RecurrentPPO 可以用 LSTM 维护历史，而不是显式堆 4 帧。
- 但 IVFC 动作是 3 维连续 `throttle/brake/steer`；`MlpLstmPolicy` 理论上支持 Box，本 smoke 未验证连续动作。
- 若用 recurrent policy：需要处理 episode 边界/`lstm_states`，并确认 CARLA 20Hz 下的推理延迟；LSTM 会增加每步开销。
- 第一版 residual 仍优先 MLP SAC；RecurrentPPO 作为“历史建模”对照，不是第一选择。

## 5. 坑 / 注意

- `RecurrentPPO` 的评估要保留 LSTM state；`evaluate_policy` 已封装，但自定义闭环要自己传 `lstm_states`/`episode_starts`。
- CartPole 是离散动作，不能说明连续控制效果。
- 30k 步 147.6 s，比普通 PPO CartPole 慢；正式实验要算预算。

## 6. 下一步

- 在 mock IVFC 的连续 3 维动作上试 `MlpLstmPolicy`（小步数）；
- 对比“4 帧堆叠 MLP” vs “单帧 + LSTM”在延迟/样本效率上的差异；
- 仍不接 CARLA、不占 GPU。
