# CleanRL TD3 Pendulum CPU smoke

**CPU、5k 步；只证明 CleanRL 单文件 TD3 链路，不是性能结论。**

## 运行

```bash
cd experiments/rl_algorithms/smoke_cleanrl_td3_pendulum
PYTHONPATH=../../../repos/rl_algorithms/cleanrl \
  ../../../envs/rl_smoke/bin/python \
  ../../../repos/rl_algorithms/cleanrl/cleanrl/td3_continuous_action.py \
  --env-id Pendulum-v1 --total-timesteps 5000 \
  --no-cuda --no-track --seed 1 \
  --learning-starts 1000 --batch-size 256 \
  --exp-name td3_pendulum
```

日志：`run.log`。

## 结果

- 训练正常结束，5k 步；SPS 431→412（CPU）。
- 最后几个 episode return：-1134 / -1079 / -1122 / -875 / -1002（波动大）。
- 5k 远未收敛；只证明 CleanRL TD3 的 replay、target smoothing、delayed policy、训练循环可用。
- 未使用 GPU。

## 坑

1. 同样需要 `PYTHONPATH=<cleanrl repo root>`，否则 `cleanrl_utils` 导入失败。
2. 默认 `--cuda` 开启；必须 `--no-cuda`。
3. 默认 `learning-starts` 较大；smoke 里显式设 1000，否则 5k 步几乎不更新。
4. 5k 步的 return 不能评价 TD3；正式对照至少 50k–100k + 多 seed。
5. TD3 的 SPS 比 SAC 高，但 update 频率/算法不同，不能直接当性能对比。
