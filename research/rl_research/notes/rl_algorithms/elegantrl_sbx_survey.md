# ElegantRL / SBX 框架 survey（补充）

快照：2026-12-14。只读 survey + 隔离 CPU smoke（ElegantRL PPO / SBX PPO）；不接 CARLA、不占 GPU。  
目的：补齐两个未覆盖的框架，说明为什么 IVFC 仍不把它们作为第一起点。

## 1. ElegantRL

- 仓库：https://github.com/AI4Finance-Foundation/ElegantRL ；文档：https://elegantrl.readthedocs.io 。
- PyPI：`elegantrl` 0.3.6；GitHub 约 4.4k stars；最近 push 2026-02-20。
- 许可证：仓库 LICENSE 文件为 **Apache-2.0**；GitHub API 标为 `NOASSERTION`，使用前以 LICENSE 原文为准。
- 定位：轻量、配置驱动的 DRL 库，强调 **Isaac Gym 大规模并行**；也有单环境训练脚本。
- 算法：
  - 连续：DDPG、TD3、SAC、PPO、REDQ；
  - 离散：DQN、Double DQN、D3QN、PPO-discrete；
  - 多智能体：QMIX、VDN 等。
- 环境：Gym/Gymnasium 风格、Isaac Gym；不是 SB3 的 `gym.Env` 即插即用体验，需要按它的 agent/config 组织。
- 优点：代码相对轻、REDQ/并行采样、Isaac Gym 生态；中文社区/AI4Finance 维护。
- 限制：
  - 不是 CARLA 原生；仍需自建 wrapper；
  - API/文档与 SB3 差异大，迁移成本高；
  - 没有 IQL/CQL/Cal-QL 等离线算法；
  - 单卡 24GB CARLA 场景用不上 Isaac Gym 的并行优势。
- **CPU smoke（2026-12-14，`experiments/rl_algorithms/smoke_elegantrl_ppo_pendulum/`）**：
  - 独立 `envs/rl_elegant`：Python 3.10 / `elegantrl==0.3.6`（`--no-deps`）/ `torch==2.8.0+cpu` / `gym==0.25.2` / `numpy==1.26.4`；`gpu_id=-1`。
  - `Config(AgentPPO, gym.make, env_args)` + `train_agent`；Pendulum 8192 steps（8 × 1024），每 1024 eval 3 episodes；avgR -849/-1241/**-1134**/-1145/-1281/-1151/-1490/-963/-1336，2.9 s CPU。
  - 8k 远未收敛，只证明 Config/AgentPPO/train_agent/评估/保存链路。
  - **坑**：`elegantrl==0.3.6` metadata 会拉 torch 2.14.1 + CUDA toolkit（数 GB）；必须先装 CPU torch，再 `--no-deps`；metadata 要 gym 0.26.2，但代码 assert `<=0.25.2`；gym 0.25.2 需 numpy 1.26.4；旧 Gym API（reset obs / step 4 元组）；`eval_times=1` 出 nan std。
- 对 IVFC：**不作第一起点**；只有在明确要用 Isaac Gym/大规模并行、或要 REDQ 对照时才考虑。

## 2. SBX（Stable Baselines Jax）

- 仓库：https://github.com/araffin/sbx ；PyPI：`sbx-rl` 0.28.0；MIT；约 0.6k stars；最近 push 2026-10-27。
- 定位：SB3 的 **JAX proof-of-concept** 版本，API 尽量对齐 SB3。
- 算法：SAC/SAC-N、TQC、DroQ、PPO、DQN、TD3、DDPG、CrossQ、SimBa；支持 parameter resets。
- 环境：Gymnasium；与 RL Zoo 兼容（覆盖 algo mapping 即可）。
- 优点：
  - 与 SB3 接近的 `learn/predict` API，迁移成本低于 ElegantRL；
  - JAX 编译/并行潜力；
  - 包含 CrossQ/SimBa 等较新算法；
  - 适合做 JAX vs PyTorch 的速度/稳定性对照。
- 限制：
  - **proof of concept**；功能/回调/文档不如 SB3 完整；
  - 需要 JAX/flax/optax 环境，CPU 上不一定比 PyTorch 快；
  - 没有离线 IQL/CQL/Cal-QL；
  - 无 CARLA 适配；
  - API/依赖可能随版本变化。
- **CPU smoke（2026-12-14，`experiments/rl_algorithms/sbx_smoke/`）**：
  - PyPI 包名是 **`sbx-rl`**；plain `pip install sbx` 会装成无关的 StudyBox 0.1.1（`import sbx` 没有 PPO/SAC）。
  - 最新 `sbx-rl` 0.28.0 依赖 `tfp-nightly>=0.26.0.dev20250831`，普通 PyPI 解析失败；实际装到 **0.24.0**，API 正常。
  - `jax[cpu]` 仍可能带 CUDA wheels；必须 `JAX_PLATFORMS=cpu CUDA_VISIBLE_DEVICES=""`，并确认 `jax.devices()=[CpuDevice]`。
  - PPO Pendulum 5k：`eval_mean=-1124.2±85.1`，2.9 s CPU；5k 远未收敛，只证明链路，不是性能结论。
  - 结论：SBX 可作 JAX/CrossQ/SimBa 对照，但第一版仍 SB3；不要用 5k Pendulum 评价算法。
- 对 IVFC：**SB3 仍是第一选择**；如果以后要 JAX、CrossQ/SimBa 或参数重置实验，可在独立 venv 试 SBX，不要直接替换主训练栈。

## 3. 对比

| 维度 | ElegantRL | SBX | SB3（基准） |
|---|---|---|---|
| 许可 | Apache-2.0（LICENSE） | MIT | MIT |
| API 风格 | 自有 agent/config | 接近 SB3 | SB3 |
| 算法 | DDPG/TD3/SAC/PPO/REDQ/DQN/MARL | SAC/TQC/DroQ/PPO/DQN/TD3/DDPG/CrossQ/SimBa | A2C/DDPG/DQN/PPO/SAC/TD3 |
| 并行/加速 | Isaac Gym | JAX | Gym VecEnv |
| 离线 RL | 无 | 无 | 无（d3rlpy 负责） |
| CARLA | 需自建 | 需自建 | 需自建 |
| IVFC 优先级 | 低（除非 Isaac Gym） | 中低（JAX/新算法） | 高 |

## 4. 对 IVFC 的建议

1. **不迁移主栈**：residual PPO/SAC + SB3 仍是第一版最短路径；d3rlpy 负责离线。
2. **ElegantRL 只在 Isaac Gym/大规模并行需求明确时评估**；单卡 CARLA 不需要。
3. **SBX 作为 JAX 对照**：如果以后要 CrossQ/SimBa 或 JAX 编译加速，用独立 venv + Pendulum/mock smoke 验证，不要动主训练环境。
4. **两者都没有离线 IQL/CQL/Cal-QL**；r16 离线仍用 d3rlpy。
5. **许可证/依赖先核对**：ElegantRL 的 GitHub API 与 LICENSE 不一致；SBX 是 proof-of-concept，版本 API 可能变。

## 5. 下一步

- ElegantRL CPU PPO smoke 已通（Pendulum 8k，2.6 s），但只在 Isaac Gym/大规模并行需求明确时再评估；不在单卡 CARLA 窗口投入。
- SBX CPU PPO smoke 已通（0.24.0）；JAX/CrossQ/SimBa 对照即可，不迁移主栈。
- 仍 CPU-only，不接 CARLA。
