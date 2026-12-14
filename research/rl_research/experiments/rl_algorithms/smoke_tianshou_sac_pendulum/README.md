# Tianshou 2.1 SAC Pendulum CPU smoke

**CPU、~3k transitions / 2 epochs；只验证 Tianshou 2.1 online SAC API，不是性能结论。**

## 1. 运行

```bash
cd experiments/rl_algorithms/smoke_tianshou_sac_pendulum
../../../envs/rl_tianshou/bin/python run.py
```

日志：`run.log`。

## 2. 结果

```text
Tianshou_SAC_BUFFER transitions=1000
TIANSHOU_SAC_RESULT algo=SAC env=Pendulum-v1 transitions=3000
best_reward=-1150.1119930540303 wall_s=11.5
```

- `Collector` 先采 1000 transitions，再 2 epochs × 1000 env steps；总 3000 transitions。
- SAC actor/critic/alpha/trainer 链路正常；11.5 s CPU。
- Pendulum 3k 远未收敛，`best_reward=-1150` 只是链路值。

## 3. 坑

1. Tianshou 2.1 `OffPolicyTrainerParams` 需要 `training_collector`；`test_in_training=True` 必须同时给 `test_collector` 和 `stop_fn`，否则 `ValueError`。smoke 用 `stop_fn=lambda _: False`。
2. `ContinuousActorProbabilistic` + `SACPolicy` + `SAC` 的 API 与 SB3 不同；`action_space` 要显式传。
3. 即使 `show_progress=False`，内部 gradient update 仍会打印 tqdm 进度条；日志会比较长。
4. 3k transitions 不能评价 SAC；正式对照至少 50k–100k + 多 seed。
5. 只测 Pendulum；CARLA/mock 需要自建 Gymnasium wrapper。

## 4. 结论

- Tianshou 2.1 online SAC 链路可用；之前已有 PPO/CQL/TD3+BC/BCQ/CRR smoke，这次补齐 SAC。
- Tianshou 仍作 SB3 的备选/离线对照，不是 IVFC 第一训练栈。
- 5k/3k 的 reward 不作性能比较。
