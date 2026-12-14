# CleanRL SAC Pendulum CPU smoke

**CPU、5k 步；只证明 CleanRL 单文件 SAC 链路，不是性能结论。**

## 运行

```bash
cd experiments/rl_algorithms/smoke_cleanrl_sac_pendulum
PYTHONPATH=../../../repos/rl_algorithms/cleanrl \
  ../../../envs/rl_smoke/bin/python \
  ../../../repos/rl_algorithms/cleanrl/cleanrl/sac_continuous_action.py \
  --env-id Pendulum-v1 --total-timesteps 5000 \
  --no-cuda --no-track --seed 1 \
  --learning-starts 1000 --batch-size 256 \
  --exp-name sac_pendulum
```

日志：`run.log`。

## 结果

- 训练正常结束，5k 步；SPS 268→249（CPU）。
- 最后几个 episode return：-530 / -130 / -125 / -129 / -249 / -1.0 / -249（波动大）。
- 5k 远未收敛；只证明 CleanRL SAC 的 replay buffer、target network、自动熵、训练循环可用。
- 未使用 GPU。

## 坑

1. 从 repo 根目录跑时，`cleanrl_utils` 不在 `sys.path`：需要 `PYTHONPATH=<cleanrl repo root>`，或 `pip install -e .`。
2. 默认 `--cuda` 是开启的；CPU smoke 必须 `--no-cuda`。
3. 默认 `learning-starts=5000`，5k 步几乎不更新；smoke 里显式设 1000。
4. 5k 步的 episode return 不能评价 SAC 效果；正式对照至少 50k–100k + 多 seed。
5. CleanRL 默认写 `runs/`；本目录只保留 `run.log`，`runs/` 可删。
