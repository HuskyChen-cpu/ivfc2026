# imitation 1.0.1 BC on strong-PPO expert data

**合成 mock、CPU；不是 CARLA benchmark。** 目的：验证 `imitation` 的 BC 链路，并比较 BC vs Cal-QL/PPO。

## 1. 设计

- 数据：复用 `offline_to_online_calql_mock/expert_seed{0,1}.npz`（strong PPO α=.15 专家 + 70% 专家/30% 专家+噪声，30 episodes）。
- 观测 10 维，动作 3 维 residual；`Trajectory` 的 obs 末尾复制最后一项以满足 `len(obs)=len(acts)+1`。
- BC：`imitation.algorithms.bc.BC`，batch 128 / minibatch 64，lr 3e-4，20 epochs，CPU。
- 2 个数据 seed × 3 个 BC rng seed；评估 10 episodes（seeds 2000–2009），确定性策略。

## 2. 运行

```bash
# 先确保已有 expert_seed*.npz（见 offline_to_online_calql_mock）
cd experiments/rl_algorithms/smoke_imitation_bc_mock
DATA_SEEDS=0,1 BC_SEEDS=0,1,2 EPOCHS=20 ../../../envs/rl_smoke/bin/python run.py
```

安装：

```bash
# 注意：imitation 1.0.1 钉 SB3 ~2.2.1，正常安装会降级本机 SB3 2.9.2
../../../envs/rl_smoke/bin/python -m pip install imitation==1.0.1 --no-deps
```

日志：`run.log`。

## 3. 结果（2026-12-12）

| 数据 seed | BC seed 0 | BC seed 1 | BC seed 2 | mean |
|---|---:|---:|---:|---:|
| 0（5,123 transitions） | 93.6 | 93.5 | 93.6 | **93.6** |
| 1（5,135 transitions） | 93.1 | 93.1 | 93.1 | **93.1** |

- 总体 BC mean ≈ **93.3**；专家 PPO 参考 93.8/93.3（mean 93.6）；Cal-QL 离线 91.8、在线 92.9。
- 所有 BC 评估 arrival 10/10、off-road 0；单次 BC 训练约 2.2–2.6 s。
- 结论：专家数据上 BC 很强，甚至略高于 Cal-QL 离线/在线；residual RL 必须把 BC 当 baseline。
- 但专家数据就是 PPO 生成的，BC 评估与专家同 mock；不能外推 r16/CARLA。

## 4. 坑

1. `Trajectory` 要求 `len(obs) == len(acts) + 1`；直接传 N/N 会报 `ValueError`。
2. `imitation 1.0.1` 钉 SB3 ~2.2.1；本机 SB3 2.9.2 用 `--no-deps` 安装，BC 可用；DAgger/GAIL 未验证。
3. BC 训练日志可能刷屏；脚本重定向到 `run.log`。
4. 单次训练 2–3 s，但评估 10 episodes 才是主要耗时。
5. 2 个数据 seed、3 个 BC seed；不是多 seed 基准。
6. 所有评估到终点、无出界；reward 差异只反映控制质量。

## 5. 下一步

- 用 r16 真实专家数据跑 BC，与现有 SFT/BC 对齐；
- 在独立 venv 试 imitation DAgger；
- 同 seed 对比 BC / Cal-QL / PPO，再决定 residual RL 是否值得。
