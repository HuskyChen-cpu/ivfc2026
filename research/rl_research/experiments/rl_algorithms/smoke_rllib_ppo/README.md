# RLlib 2.40 PPO CPU smoke（CartPole + Pendulum）

**CPU-only、5 iterations；只验证 Ray RLlib 的安装/PPO/新 API stack/连续动作链路，不作性能结论。**  
这是框架覆盖 smoke：RLlib 之前只在 survey 里，没有本地跑通。

## 1. 环境

- 新 venv：`envs/rl_rllib`
- Python 3.10.22
- `ray[rllib]==2.40.0`
- `torch==2.8.0+cpu`（RLlib extra 不自动装 torch，需单独装 CPU wheel）
- numpy 2.2.6 / gymnasium 1.0.0
- `torch.cuda.is_available() == False`；全程 `CUDA_VISIBLE_DEVICES=""`

安装：

```bash
cd rl_research
envs/rl_smoke/bin/python -m venv envs/rl_rllib
envs/rl_rllib/bin/python -m pip install --upgrade pip
envs/rl_rllib/bin/python -m pip install \
  --index-url https://download.pytorch.org/whl/cpu "torch==2.8.0"
envs/rl_rllib/bin/python -m pip install "ray[rllib]==2.40.0"
```

## 2. 运行

```bash
cd experiments/rl_algorithms/smoke_rllib_ppo
CUDA_VISIBLE_DEVICES="" RAY_USAGE_STATS_ENABLED=0 RAY_DISABLE_DASHBOARD=1 \
  OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 \
  ENV=CartPole-v1 BATCH=4000 ITERS=5 \
  ../../../envs/rl_rllib/bin/python run.py

CUDA_VISIBLE_DEVICES="" RAY_USAGE_STATS_ENABLED=0 RAY_DISABLE_DASHBOARD=1 \
  OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 \
  ENV=Pendulum-v1 BATCH=2000 ITERS=5 \
  ../../../envs/rl_rllib/bin/python run.py
```

日志：`run_cartpole.log`、`run_pendulum.log`。

## 3. 代码要点

RLlib 2.40 默认新 API stack：

```python
from ray.rllib.algorithms.ppo import PPOConfig

config = (
    PPOConfig()
    .environment("CartPole-v1")
    .env_runners(num_env_runners=0)      # 本地 runner，单进程
    .training(train_batch_size=4000, minibatch_size=512,
              num_epochs=5, lr=3e-4, gamma=0.99)
    .evaluation(evaluation_interval=None)
    .debugging(seed=0)
)
algo = config.build()
for _ in range(5):
    result = algo.train()
    ret = result["env_runners"]["episode_return_mean"]
algo.stop()
```

- `ray.init(num_cpus=2, include_dashboard=False, log_to_driver=False)` 避免 dashboard 和多余 CPU。
- `num_env_runners=0` 用本地 env runner；CARLA 单实例时也应先用这种单进程模式。
- 结果取 `result["env_runners"]["episode_return_mean"]`；旧字段 `episode_return_mean` 可能不存在。
- 新 API stack 会警告 `RLModule(config=...)` 弃用 / `Catalog` 未创建；本 smoke 不自定义 module，忽略即可。

## 4. 结果

| env | 预算 | return 曲线 | wall_s |
|---|---|---:|---:|
| CartPole-v1 | 5 × 4000 = 20k steps | 20.16 → 28.13 → 36.48 → 58.54 → **82.24** | 12.0 |
| Pendulum-v1 | 5 × 2000 = 10k steps | -1363.26 → -1363.59 → -1350.14 → -1329.27 → **-1307.95** | 7.8 |

- 两个 env 都正常结束，PPO loss/优化器/采样/日志链路 OK。
- CartPole 20k 到 82.2，说明在学；但**明显低于本机 SB3 PPO 20k 的 eval 208.0**（不同实现/默认超参/评测口径；本轮未调 RLlib 超参），不能据此说 RLlib 样本效率差，只能说不作性能结论。
- Pendulum 10k 只从 -1363 到 -1308，远未收敛。
- **这不是算法对比**：只证明 RLlib 能跑离散和连续动作；没有调参、没有多 seed。

## 5. 坑

1. **`ray[rllib]` 不装 torch**：dry-run 的依赖列表里没有 torch；必须先装 CPU torch，否则 `framework="torch"` 会在 build 时失败。
2. Ray 2.40 的 `PPOConfig` 默认新 API stack；网上大量旧教程用 `rollouts()`/`training()` 旧字段，和 2.40 不完全兼容。
3. `result["episode_return_mean"]` 在新 API stack 下为空；要用 `result["env_runners"]["episode_return_mean"]`（本 smoke 做了 fallback）。
4. `ray.init` 默认会起 dashboard/占用更多 CPU；smoke 显式 `num_cpus=2`、`include_dashboard=False`。
5. 仍有大量 deprecation warning（JsonLogger/CSVLogger/TBXLogger、RLModule/Catalog）；不影响本次链路，但正式接入要锁版本/清 warning。
6. 只跑内置 env；未接 mock IVFC/CARLA 自定义 wrapper。RLlib 自定义 env 需要 `env_creator`/`RLModule`/connector 适配，成本高于 SB3。
7. 安装体积/依赖明显大于 SB3；本机 31 GB 内存、CPU-only 可跑，但不建议为单 CARLA 闭环引入。

## 6. 结论

1. **RLlib 2.40 PPO CPU 链路可用**：CartPole 20k 82.2（低于本机 SB3 20k 的 208，未调 RLlib 超参）、Pendulum 10k -1308，离散/连续动作都正常。
2. **仍不是 IVFC 第一栈**：依赖重、API 变动大、自定义 env/module 成本高；SB3 仍是首选，Tianshou/TorchRL 作备选。
3. **适合的场景**：多 CARLA 实例/分布式采样、需要 RLlib 的 connector/多智能体/离线组件时再评估；单实例先不迁移。
4. 若迁移，最小路径：先用 `env_creator` 包 `IVFCBellEnv`/residual wrapper，`num_env_runners=0` 单进程跑通，再考虑多 runner。
5. 全程 CPU、未接 CARLA、未占 GPU；仅框架 smoke，不是性能结论。
