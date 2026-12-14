# SB3-Contrib TQC / CrossQ CPU smoke

**目的**：验证 SB3 生态扩展 **sb3-contrib 2.9.2** 的两个连续控制算法（TQC、CrossQ）在 CPU 上能跑通。  
**不是 benchmark**：Pendulum 10k 步远未收敛；数值只说明链路可用。

## 1. 环境

- venv：`envs/rl_contrib`
- Python 3.10.22
- torch 2.8.0+cpu
- stable-baselines3 2.9.2
- sb3-contrib 2.9.2
- gymnasium 0.29.1
- 完整依赖：`experiments/rl_algorithms/rl_contrib.requirements.txt`

## 2. 运行

```bash
cd experiments/rl_algorithms/smoke_sb3_contrib
../../../envs/rl_contrib/bin/python run.py
```

日志：`run.log`。

## 3. 结果（2026-12-11，CPU）

| 算法 | 环境 | 步数 | eval mean | 耗时 | 备注 |
|---|---|---:|---:|---:|---|
| TQC | Pendulum-v1 | 10,000 | -135.7 ± 102.1 | 97.5 s | 与 SB3 SAC 10k 的 -137.5 同量级，远未收敛 |
| CrossQ | Pendulum-v1 | 10,000 | -131.8 ± 95.4 | 240.7 s | 比 TQC 慢很多；同样远未收敛 |

## 4. 坑

- `CrossQ.__init__` 不接受 `tau`（TQC 接受）；两个算法不能共用同一套 kwargs。
- 未装 tensorboard 时不能传 `tensorboard_log`，否则 import 报错。
- CrossQ 10k 步耗时 240 s，明显高于 TQC 的 97 s；正式实验要单独算预算。
- 10k Pendulum 的 eval 接近随机，不能据此评价算法优劣。

## 5. 对 IVFC 的意义

- TQC/CrossQ 都是 SAC 的连续控制替代：
  - TQC：分布式 quantile critic + 截断，抑制过估计；
  - CrossQ：batch norm + 更大更新，追求样本效率。
- 第一版 residual 仍优先 SAC（SB3 主线、资料多、稳定）；TQC/CrossQ 作为后续对照，不建议先上。
- 若用，动作空间仍可复用 IVFC 的 3 维 `throttle/brake/steer`；需要自建 Gym wrapper。

## 6. 参考

- TQC: https://arxiv.org/abs/2005.04269
- CrossQ: https://arxiv.org/abs/1902.05605
- sb3-contrib: https://github.com/Stable-Baselines-Team/stable-baselines3-contrib
