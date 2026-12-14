# ElegantRL 0.3.6 PPO Pendulum CPU smoke

**CPU-only、8k steps；只验证 ElegantRL 的 Config/AgentPPO/train_agent/评估链路，不作性能结论。**  
ElegantRL 之前只有 survey，本轮补一个最小链路；它的主优势是 Isaac Gym 并行，本机单卡用不上。

## 1. 环境

- 新 venv：`envs/rl_elegant`
- Python 3.10.22
- `elegantrl==0.3.6`（`--no-deps` 安装）
- `torch==2.8.0+cpu`
- `gym==0.25.2`（**不是** 0.26.2；ElegantRL 代码 assert `<=0.25.2`）
- `numpy==1.26.4`（gym 0.25.2 不兼容 NumPy 2.x）
- 其他：matplotlib、pygame、cloudpickle
- `torch.cuda.is_available() == False`；`gpu_id=-1`、`learner_gpus=-1`

安装：

```bash
cd rl_research
envs/rl_smoke/bin/python -m venv envs/rl_elegant
envs/rl_elegant/bin/python -m pip install --upgrade pip
envs/rl_elegant/bin/python -m pip install \
  --index-url https://download.pytorch.org/whl/cpu "torch==2.8.0"
envs/rl_elegant/bin/python -m pip install "gym==0.25.2" "numpy==1.26.4" \
  matplotlib pygame cloudpickle
envs/rl_elegant/bin/python -m pip install --no-deps "elegantrl==0.3.6"
```

> 不要直接 `pip install elegantrl==0.3.6`：会拉 **torch 2.14.1 + CUDA toolkit**（数 GB），本机只需要 CPU。先装 CPU torch，再 `--no-deps` 装 ElegantRL。

## 2. 运行

```bash
cd experiments/rl_algorithms/smoke_elegantrl_ppo_pendulum
CUDA_VISIBLE_DEVICES="" MPLBACKEND=Agg OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 \
  STEPS=8192 HORIZON=1024 ../../../envs/rl_elegant/bin/python run.py
```

日志：`run.log`。

## 3. 代码要点

```python
from elegantrl.agents import AgentPPO
from elegantrl.train.config import Config
from elegantrl.train.run import train_agent

env_args = dict(env_name='Pendulum-v1', num_envs=1, max_step=200,
                state_dim=3, action_dim=1, if_discrete=False)
args = Config(agent_class=AgentPPO, env_class=gym.make, env_args=env_args)
args.gpu_id = -1
args.learner_gpus = -1
args.num_threads = 2
args.horizon_len = 1024
args.batch_size = 128
args.repeat_times = 4.0
args.break_step = 8192
args.eval_per_step = 1024
args.eval_times = 3
args.cwd = './run_dir'
train_agent(args)
```

- `env_class=gym.make` 时 ElegantRL 会走 `gym.make(id=env_name)`；必须用旧 Gym API（`reset()` 返回 obs、`step()` 返回 4 元组）。
- `env_args` 必须显式给 `state_dim/action_dim/if_discrete`，不能用 Gymnasium 0.29 的 5 元组 API。
- `eval_times=1` 会让 `std()` 产生 nan warning；用 3 次评估即可。

## 4. 结果

8k steps，评估 3 episodes/点：

| step | avgR | avgS | expR | objC |
|---:|---:|---:|---:|---:|
| 1k | **-849.1** | 200 | -1.42 | 87.23 |
| 2k | -1240.5 | 200 | -1.41 | 97.82 |
| 3k | -1133.7 | 200 | -1.45 | 92.66 |
| 4k | -1145.3 | 200 | -1.42 | 82.05 |
| 5k | -1281.0 | 200 | -1.40 | 76.06 |
| 6k | -1151.3 | 200 | -1.44 | 97.17 |
| 7k | -1489.7 | 200 | -1.41 | 111.48 |
| 8k | -962.8 | 200 | -1.40 | 83.93 |
| 9k | -1335.9 | 200 | -1.43 | 78.88 |

- 训练/评估/保存链路正常，`ELEGANTRL_PPO_DONE steps=8192 wall_s=2.6`。
- 9k steps 远未收敛，avgR 在 -849 ~ -1490 间波动；**只证明链路**。
- `eval_times=3` 后 std 正常（58.9/559.3/...）；`avgS=200` 是 Pendulum 固定 200 步。

## 5. 坑

1. **依赖解析会拉 CUDA torch**：`elegantrl==0.3.6` 的 metadata 要求 `torch` 但没锁 CPU；直接装会拉 torch 2.14.1 + cuda-toolkit（数 GB）。先装 CPU torch + `--no-deps`。
2. **Gym 版本冲突**：metadata 要 `gym==0.26.2`，代码 `build_env` assert `0.18.0 <= gym.__version__ <= 0.25.2`；必须降到 0.25.2。
3. **NumPy 2 不兼容**：gym 0.25.2 在 NumPy 2.x 下会警告/出错；pin 1.26.4。
4. **旧 Gym API**：`reset()` 返回 obs、`step()` 返回 4 元组；不能直接接 Gymnasium 0.29/mock IVFC。
5. `eval_times=1` 时 `std()` 只有 1 个样本，输出 nan warning；用 3。
6. `box2d-py/swig` 未装；Pendulum 不需要，但 Box2D 环境会缺依赖。
7. 未接 mock IVFC/CARLA；ElegantRL 的自有 env/config 组织与 SB3 差异大，迁移成本高。

## 6. 结论

1. **ElegantRL 0.3.6 PPO CPU 链路可用**：Pendulum 8k/2.6 s，Config/AgentPPO/train_agent/评估/保存都正常。
2. **仍不是 IVFC 第一栈**：旧 Gym API、依赖坑多、文档/API 与 SB3 差异大、没有离线 IQL/CQL；单卡 CARLA 用不上 Isaac Gym 并行。
3. **只在明确要 Isaac Gym/REDQ/大规模并行时评估**；单实例继续 SB3，离线继续 d3rlpy。
4. 若迁移，最小路径：把 mock IVFC wrapper 改成旧 Gym 4 元组 API，再套 `Config`；注意动作必须在 (-1,1)。
5. 全程 CPU、未接 CARLA、未占 GPU；仅框架 smoke，不是性能结论。
