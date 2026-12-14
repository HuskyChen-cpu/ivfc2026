# Tianshou 2.1 SAC on mock IVFC residual (CPU, 3 seeds)

**CPU、3 seeds、50k/seed；结果比预期好，但评测协议与 SB3 基线不同。**  
Tianshou SAC 之前只做了 Pendulum 链路；本轮直接跑 mock residual（base + α=.25 SAC action），3 seeds 复核。

## 1. 设计

- mock IVFC 10 维观测 / 3 维 residual 动作；α=.25，base controller 为 strong。
- Tianshou 2.1 `SAC`：actor 64–64、双 critic 64–64、batch 256、lr 3e-4、γ=.99、τ=.005、α=.2。
- 每 seed：先采 1000 transitions，再 5 epochs × 10k = 50k；每 epoch 20 test episodes；取 best_reward。
- 3 seeds（0/1/2），CPU。

## 2. 运行

```bash
cd experiments/rl_algorithms/smoke_tianshou_sac_mock
for s in 0 1 2; do
  SEED=$s ../../../envs/rl_tianshou/bin/python run.py > run_seed$s.log 2>&1
done
```

日志：`run_seed0.log`、`run_seed1.log`、`run_seed2.log`（很大，含 Tianshou gradient tqdm）。

## 3. 结果（3 seeds）

| seed | best_reward | wall_s |
|---:|---:|---:|
| 0 | 85.88 | 220.9 |
| 1 | 86.14 | 221.1 |
| 2 | 86.93 | 221.6 |
| **mean ± std** | **86.32 ± 0.45** | ~221 s/seed |

- Tianshou SAC 3-seed mean **86.32 ± 0.45**，非常稳。
- 对比之前：
  - SB3 SAC residual 50k/20ep best-of-5：**90.38 ± 1.23（5 seeds；3 seeds 时 91.08±0.95 偏乐观）**；旧 77.3±7.9 是 20k/10ep，不能直接比；
  - PPO α=.15：**92.1 ± 1.1（5 seeds）**。
- Tianshou 用 best-of-5 × 20 test episodes，SB3 是训练后固定 eval，**协议不同**；Tianshou 的 best-of-5 可能乐观，不能直接宣称 Tianshou 优于 SB3。
- 但 3 seeds 都在 85.9–86.9，说明不是单 seed 偶然；Tianshou SAC 是可行的 residual SAC 备选。

## 4. 结论

1. **Tianshou SAC 在 mock residual 上 3 seeds 86.32±0.45**，低于 SB3 SAC 同预算 90.38±1.23、也低于 PPO 5 seeds 92.28±1.04；Tianshou 不是 SAC 的优先备选。
2. **仍需统一评测协议**：Tianshou best-of-5×20 vs SB3 fixed eval；需要同 checkpoint/同 episodes 才能排序。
3. **Tianshou SAC 可作 SAC 备选**：如果统一协议后仍保持，尤其适合需要模块化/离线统一栈的场景。
4. 第一栈仍 **PPO α=.15 + shield**；SAC 只是备选/弱 base 路线。
5. 3 seeds 都稳定，单 seed 85.9 不是偶然；但 50k/单环境 CPU 约 221 s/seed，比 SB3 慢。

## 5. 坑

1. 评测协议不同（best-of-5×20 vs 固定 eval），不能直接排名。
2. Tianshou `best_reward` 取 5 个 epoch 的 best，可能乐观；没有保存固定 checkpoint。
3. tqdm 日志很大（每个 seed ~136 KB+）；`show_progress=False` 仍打印内部 gradient update。
4. 单环境/50k；SB3 基线也是 50k，但 batch/网络可能不同。
5. 只测 α=.25；PPO 的最优 α=.15，SAC 的 α 可能不同。
6. 没有跑 SB3 SAC 的 best-of-5 版本；公平比较待下一轮。

## 6. 下一步

- 统一协议：SB3 SAC 也每 10k eval 20 episodes 取 best，3 seeds；或都保存固定 checkpoint 后 eval 20 episodes。
- 扫 α=.15/.25/.5；确认 Tianshou SAC 的 residual 权限。
- 若统一后 Tianshou 仍 ~86，可把 Tianshou 作为 SAC 备选；PPO α=.15 + shield 仍是主基线。
- 仍 CPU-only，不接 CARLA。
