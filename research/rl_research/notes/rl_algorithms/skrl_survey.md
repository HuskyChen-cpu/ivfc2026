# skrl survey（2.1.2）

快照：2026-12-12。版本来自 PyPI `skrl==2.1.2`；仓库 https://github.com/Toni-SM/skrl，文档 https://skrl.readthedocs.io 。  
**只读 survey + 一个隔离 CPU smoke；不接 CARLA、不占 GPU。**

## 1. 定位

- **模块化 RL 库**，不是单文件实现；用“模型 + 内存 + agent + trainer”四层组装。
- 同一套 API 支持 **PyTorch / JAX / NVIDIA Warp** 后端；本轮只验证 PyTorch CPU。
- 许可证 MIT；Python `>=3.10`；GitHub 约 1.1k stars（2026-11-21 最近 push）。
- 与 Isaac Lab/Isaac Sim 集成较好；Gymnasium 环境通过 `wrap_env` 包装，支持向量化/多智能体。
- **在线 RL 为主，不含 IQL/CQL/TD3+BC 等标准离线算法**；不能替代 d3rlpy 做 r16 离线。

## 2. 算法覆盖（2.1.2 安装包实际目录）

| 后端 | 算法 |
|---|---|
| PyTorch | A2C、AMP、CEM、DDPG、DDQN、DQN、PPO、RPO、SAC、SARSA、TD3、TRPO、Q-learning |
| JAX | A2C、CEM、DDPG、DDQN、DQN、PPO、RPO、SAC、TD3 |
| 多智能体（PyTorch） | IPPO、MAPPO |

- 连续控制有 PPO/SAC/TD3/DDPG/TRPO；离散有 DQN/DDQN/SARSA/Q-learning。
- 没有 model-based（Dreamer/TD-MPC2）、没有离线 CQL/IQL、没有 Diffusion/ACT。
- 算法实现是模块化的，超参通过 dataclass 配置（2.x 的 `PPO_CFG`、`SAC_CFG` 等）。

## 3. API 形态

```python
from skrl.agents.torch.ppo import PPO, PPO_CFG
from skrl.envs.wrappers.torch import wrap_env
from skrl.memories.torch import RandomMemory
from skrl.models.torch import DeterministicMixin, GaussianMixin, Model
from skrl.trainers.torch import SequentialTrainer

env = wrap_env(gym.make("Pendulum-v1"))
memory = RandomMemory(memory_size=1024, num_envs=env.num_envs, device=env.device)
agent = PPO(models={"policy": Policy(...), "value": Value(...)},
            memory=memory, cfg=PPO_CFG(), observation_space=env.observation_space,
            action_space=env.action_space, device=env.device)
trainer = SequentialTrainer(cfg={"timesteps": 50_000, "headless": True}, env=env, agents=agent)
trainer.train()
```

- 模型要继承 `Model` + `GaussianMixin`/`DeterministicMixin`，实现 `compute(inputs, role)`，返回 `(output, extras)`；策略的 `extras` 里要有 `log_std`。
- 2.x 用 `PPO_CFG()` 字段赋值；网上不少 1.x 示例还是 `PPO_DEFAULT_CONFIG` 字典，直接照抄会报 `ImportError`。
- `agent.act(observations, states=None, timestep=..., timesteps=...)`；训练/评估循环由 `SequentialTrainer`/`ParallelTrainer`/`StepTrainer` 接管。
- 日志/checkpoint 通过 `cfg.experiment.write_interval/checkpoint_interval/directory` 控制；smoke 里设为 0，避免写 runs/。

## 4. CPU smoke

目录：`experiments/rl_algorithms/smoke_skrl_ppo_pendulum/`

- 安装：在 `envs/rl_smoke` 里 `pip install skrl==2.1.2 --no-deps` + `tqdm`；保留 gymnasium 0.29.1 / torch 2.8.0+cpu / SB3 2.9.2，未升级依赖。
- 任务：Pendulum-v1，PPO，50,000 步，rollouts=1024，epochs=10，mini_batches=32，γ=.9，GAE λ=.95，lr=1e-3，KLAdaptiveLR，obs/value RunningStandardScaler。
- 评估：10 episodes，固定 eval seeds 1000–1009；策略为随机采样（skrl `agent.act`），不是确定性均值。
- 对照：同一脚本目录下 `sb3_baseline.py`，SB3 PPO 同样 50k、同 eval seeds；两边都只跑 3 个 run。
- 注意：skrl 的 `set_seed` 不保证给 Gymnasium 环境播种，训练轨迹未严格同 seed；3 个 run 只作独立重复，不是严格配对实验。

| 实现 | run 0 | run 1 | run 2 | mean ± std |
|---|---:|---:|---:|---:|
| skrl 2.1.2 PPO | -321.8 | -351.3 | -628.5 | **-433.9 ± 169.2** |
| SB3 2.9.2 PPO | -279.3 | -544.9 | -252.3 | **-358.8 ± 161.7** |

- 训练耗时：skrl 约 28 s/run；SB3 约 26 s/run（CPU）。
- 两边都远好于随机策略（Pendulum 随机约 -1200），说明链路可用；但 50k 步方差很大，**不能据此判断谁更好**。
- 日志：`seed_skrl_*.log`、`seed_sb3_*.log`。

## 5. 优点

1. **轻量、显式**：模型/内存/算法/训练器分层清楚，改网络或 loss 比 SB3 的直接封装更透明。
2. **多后端**：同一套代码可切 PyTorch/JAX/Warp；如果以后上 Isaac Lab/JAX 扫描，迁移成本低。
3. **Isaac 生态**：Isaac Lab 官方支持 skrl，适合以后做高并行仿真或人形/机器人任务。
4. **多智能体**：内置 IPPO/MAPPO，若 IVFC 以后做多车/路侧协同可直接用。
5. **MIT、依赖少**：核心只依赖 gymnasium/torch/tqdm/tensorboard；CPU 安装快。

## 6. 坑 / 限制

1. **没有离线 RL**：IQL/CQL/TD3+BC/Cal-QL/BCQ/CRR 都没有；r16 离线仍用 d3rlpy。
2. **2.x API 断代**：`PPO_DEFAULT_CONFIG` → `PPO_CFG`，`compute` 参数从 `(states, role)` 改成 `(inputs, role)`；旧教程不能直接跑。
3. **Gymnasium wrapper 的 reset 不接受 seed**：要固定评估种子得设 `env._seed`（私有属性，已在本 smoke 验证）；正式实验应自己包一层 eval env。
4. **生态/社区比 SB3 小**：排错资料少，算法实现不如 SB3 经过大量用户验证。
5. **没有 CARLA 原生支持**：仍需自建 Gymnasium wrapper；和 SB3 一样要处理 10Hz、动作后处理、SafetyMonitor。
6. **默认日志会写 runs/ 和 checkpoint**：smoke/批量实验要显式关掉，否则污染目录。

## 7. 对 IVFC 的建议

- **仍以 SB3 为第一起点**：residual PPO/SAC、mock/CARLA wrapper、回调/评估链路都更成熟。
- skrl 作为**第二备选**，适合以下情况：
  - 以后迁移到 Isaac Lab/Isaac Sim 做高并行仿真；
  - 需要同一套代码跑 PyTorch 和 JAX；
  - 需要显式改模型/算法结构，又不想自己写训练循环；
  - 需要 IPPO/MAPPO 多智能体。
- **不要用 skrl 做 r16 离线**；离线仍 d3rlpy（IQL/CQL/TD3+BC/Cal-QL）。
- 若在 IVFC 上试 skrl residual：把 3 维 residual 动作、10 维观测、动作后处理和 SafetyMonitor 封装成 Gymnasium wrapper；先 mock 对齐 SB3 的 PPO α=.15，再考虑 CARLA。
- 本轮的 50k Pendulum 只证明“能装、能训练、能评估”，不证明 skrl 比 SB3 更适合 IVFC。
