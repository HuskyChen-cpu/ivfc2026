# Throughput frameworks survey：PufferLib 2.0 / EnvPool

更新：2026-12-13  
范围：高吞吐 RL 环境执行/向量化框架；只读论文与文档，不安装、不跑 CARLA。  
目的：判断能否加速 IVFC 的 mock/离线/多 CARLA 数据采集，以及是否值得替换现有 SB3 DummyVecEnv。

## 1. 为什么看这个

IVFC 的瓶颈不是 PPO 更新，而是：

- CARLA 渲染/物理 + AutoMoT 推理，单步成本高；
- 主训练/主闭环占 GPU，RL 研究只能用 CPU 或串行窗口；
- mock 环境单步很便宜，DummyVecEnv 已够用；
- 真实 r16 数据是离线特征，不需要并行环境。

因此，高吞吐框架的价值主要在**多环境并行采样**，而不是算法本身。

## 2. PufferLib 2.0（RLJ 2025）

- 论文：Joseph Suarez. *PufferLib 2.0: Reinforcement Learning at 1M steps/s*. Reinforcement Learning Journal 6:1378–1388, 2025.  
  https://rlj.org/papers/suarez2025pufferlib  
  早期版本：arXiv:2406.12905（2024）
- 代码/文档：https://github.com/PufferAI/PufferLib ，https://puffer.ai/
- 许可证：MIT。
- 核心：
  - 不是算法库，而是**环境兼容 + 向量化 + 高性能环境**工具；
  - 一行 wrapper 把复杂环境（NetHack、Neural MMO、Gymnasium/PettingZoo）转成标准张量观测/多离散动作；
  - 自研向量化：serial / multiprocessing / Ray，多进程通常比 Gymnasium 快 30%–3×；
  - Puffer Ocean：12 个 C 环境，单核 >1M steps/s；
  - 自带一个 CleanRL PPO demo，但不是完整算法集合。
- 限制（论文自述）：
  - 缺一些较新的 Gymnasium spaces；
  - 少数同步多进程场景可能比 Gymnasium/SB3 慢；
  - 高性能主要来自原生 C 环境和异步采样，不是“套上就快”。
- 对 IVFC：
  - CARLA 是 UE 服务端 + Python API，不是 Puffer 原生 C 环境；**不能让 CARLA 变成 1M steps/s**；
  - 可用于 mock/自定义 CPU 环境的多进程加速，或把复杂观测/动作 flatten；
  - 如果将来有多个 CARLA 实例，PufferLib 的异步采样思路可参考，但 GPU/显存仍是硬瓶颈；
  - 第一版不替换 SB3；SB3 + DummyVecEnv 对 10 维 mock 足够。

## 3. EnvPool（NeurIPS 2022）

- 论文：Jiayi Weng, Min Lin, Shengyi Huang, Bo Liu, Denys Makoviichuk, Viktor Makoviychuk, Zichen Liu, Yufan Song, Ting Luo, Yukun Jiang, Zhongwen Xu, Shuicheng Yan. *EnvPool: A Highly Parallel Reinforcement Learning Environment Execution Engine*. NeurIPS 2022.  
  https://arxiv.org/abs/2206.10558  
  代码：https://github.com/sail-sg/envpool
- 核心：
  - C++ threadpool + pybind11，支持 Gym/Gymnasium 与 dm_env；
  - 同步/异步 send/recv；异步时 `batch_size < num_envs`，避免等最慢环境；
  - 支持 Atari/MuJoCo/DMC/ViZDoom/经典控制等；
  - 与 CleanRL、rl_games、Acme 等集成；
  - 单机高吞吐：Atari ~1M FPS、MuJoCo ~3M FPS（DGX-A100）。
- 限制：
  - 原生环境是 C++ 实现；CARLA 不是 EnvPool 环境，不能直接套；
  - 多进程/线程池与 CARLA 服务端的同步模式需要自己适配；
  - 异步采样会改变 on-policy 数据分布（需要处理 off-policy/滞后）。
- 对 IVFC：
  - 单 CARLA + 主训练串行时没有收益；
  - 多 CARLA/多进程时，异步 send/recv 思路可减少等待，但显存/渲染仍是瓶颈；
  - mock 环境不需要 EnvPool；真实 r16 离线数据不需要环境执行。

## 4. 对比

| 维度 | PufferLib 2.0 | EnvPool | SB3 DummyVecEnv/SubprocVecEnv |
|---|---|---|---|
| 定位 | 环境兼容 + 向量化 + 原生环境 | 高吞吐环境执行引擎 | 通用 RL 库自带向量化 |
| 算法 | 只带 CleanRL PPO demo | 不带算法 | PPO/SAC/TD3 等 |
| CARLA 直接支持 | 否 | 否 | 否（需自建 wrapper） |
| 多进程/异步 | 有（serial/mp/Ray） | 有（sync/async） | SubprocVecEnv 同步 |
| 适合 IVFC mock | 可以但没必要 | 可以但没必要 | **已够用** |
| 适合多 CARLA | 需自建 wrapper/资源窗口 | 需自建 wrapper/资源窗口 | 需自建 wrapper/资源窗口 |
| 主要风险 | 兼容性/依赖，收益依赖原生环境 | C++ 集成/异步分布 | 单进程慢，但简单稳定 |

## 5. 对 IVFC 的建议

1. **第一版不换框架**：mock/小数据用 SB3 + DummyVecEnv；离线用 d3rlpy；不需要 PufferLib/EnvPool。
2. **不要指望它们加速 CARLA**：CARLA 瓶颈是 UE 渲染/物理和 AutoMoT 推理，不是 Python 环境循环。
3. **多 CARLA 数据采集再考虑异步**：如果未来有多个 CARLA 实例和独立 GPU 窗口，可参考 EnvPool 的 `num_envs=2–3× threads`、`batch_size<num_envs` 思路；但必须处理 on-policy 滞后和显存竞争。
4. **PufferLib 更适合原生 C 环境/多智能体**；IVFC 的观测/动作是简单 10/3 维，收益不大。
5. **保持 SafetyMonitor/shield 在环境侧**：高吞吐框架不会替代安全层；异步采样还会让 shield 干预统计更难。

## 6. 结论

- PufferLib 2.0 和 EnvPool 都是“环境执行/向量化”工具，不是新 RL 算法；对 IVFC 当前的单 CARLA + CPU mock 场景**没有直接收益**。
- 值得借鉴的是**异步采样/多环境池**思想，而不是替换栈。
- 在真实 r16/CARLA 多实例窗口出现前，不投入安装/集成。

## 7. CPU smoke：EnvPool 1.2.9（Round 104）

目录：`experiments/rl_algorithms/envpool_throughput_smoke/`；独立 venv `envs/rl_envpool312`（Python 3.12，EnvPool 1.2.9 / Gymnasium 1.4.0）。只测环境执行，随机动作：

| 环境 | 实现（envs） | steps/s | 相对 SB3 Dummy |
|---|---|---:|---:|
| CartPole | EnvPool 16 | **23,596** | 2.1× |
| CartPole | DummyVecEnv 16 | 11,229 | 1.0× |
| CartPole | SubprocVecEnv 16 | 3,654 | 0.33× |
| Pendulum | EnvPool 8 / 16 / 32 | **38,054 / 26,206 / 14,882** | 3.5× / 4.6× / 5.1× |
| Pendulum | DummyVecEnv 8 / 16 / 32 | 10,920 / 5,665 / 2,921 | 1.0× |

- EnvPool 在标准 CPU 环境上确实快，但不是 env 越多越快：轻量任务 4–8 envs 可能优于 16/32。
- SubprocVecEnv 在轻量 CartPole 上最慢；只有环境步很重时才可能回本。
- 对 IVFC：mock 不需要 EnvPool；多 CARLA 也不能直接套（需自建适配），单 CARLA 串行无收益。不能把 CartPole/Pendulum 倍数外推到 CARLA。
- 安装坑：Python 3.10 无 1.2.9 wheel（只有 0.8.4），需 3.11/3.12；step 返回 5-tuple，与 SB3 VecEnv 不同。

### PufferLib 安装尝试（Round 107）

- 在 `envs/rl_envpool312`（Python 3.12）执行 `pip download --no-deps pufferlib`；PyPI 最新为 **3.0.0**（也提供 2.0.6/2.0.2 等）。
- 下载/构建 wheel 阶段失败：`RemoteDisconnected: Remote end closed connection without response`，报 `Failed to build 'pufferlib' when getting requirements to build wheel`。
- 未安装成功；`pip show pufferlib` 为空；未跑 PufferLib smoke。
- 判断：这是网络/构建环境问题，不是 PufferLib 本身不可用；若要继续，可重试、指定 2.0.6，或从 GitHub clone 后本地安装。当前不优先，因为 IVFC mock/CARLA 都用不上其原生 C 环境。

## 8. 链接

- PufferLib 2.0: https://rlj.org/papers/suarez2025pufferlib
- PufferLib arXiv: https://arxiv.org/abs/2406.12905
- PufferLib code: https://github.com/PufferAI/PufferLib
- EnvPool: https://arxiv.org/abs/2206.10558
- EnvPool code: https://github.com/sail-sg/envpool
