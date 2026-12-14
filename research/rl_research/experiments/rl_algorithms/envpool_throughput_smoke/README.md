# EnvPool CPU throughput smoke

**CPU only；CartPole/Pendulum；不是 CARLA benchmark。**  
Round 103 survey 认为 EnvPool 对单 CARLA 没直接收益，但值得验证它在标准环境上的吞吐。本轮在**独立 venv** 安装 EnvPool 1.2.9，和 SB3 DummyVecEnv/SubprocVecEnv 做纯环境执行吞吐对比。

## 1. 环境

- venv：`envs/rl_envpool312`（Python 3.12.16）
- `envpool==1.2.9`、`gymnasium==1.4.0`、`numpy`
- 对照 venv：`envs/rl_smoke`（Python 3.10.22，SB3 2.9.2）
- 未安装 torch 到 envpool venv；只测环境执行，不训练。

注：先试 Python 3.10 venv，PyPI 只给 envpool 0.8.4（与 gymnasium 不兼容），所以改用 3.12；`envs/rl_envpool` 已删除，保留 `rl_envpool312`。

## 2. 代码

目录：`experiments/rl_algorithms/envpool_throughput_smoke/`

- `run_envpool.py`：EnvPool CartPole，num_envs 16/32/64，每配置 3×20k steps。
- `run_sb3.py`：SB3 DummyVecEnv/SubprocVecEnv CartPole，num_envs 16，3×20k steps。
- `bench_pendulum_envpool.py` / `bench_pendulum_sb3.py`：Pendulum，num_envs 8/16/32，10k steps。
- 全部随机动作（CartPole 0；Pendulum 0），先 warmup，再计时；只测 `env.step` 吞吐，不含策略前向。

## 3. 结果（steps/s）

### CartPole（离散，16 envs）

| 实现 | steps/s | 相对 DummyVecEnv |
|---|---:|---:|
| EnvPool | **23,596** | 2.1× |
| SB3 DummyVecEnv | 11,229 | 1.0× |
| SB3 SubprocVecEnv | 3,654 | 0.33× |

EnvPool 4/8/16 envs：34,929 / 27,986 / 23,596 steps/s（**env 越少越快**，轻量任务下线程池/Python 开销占主导）。

### Pendulum（连续，8/16/32 envs）

| num_envs | EnvPool | SB3 DummyVecEnv | 倍数 |
|---:|---:|---:|---:|
| 8 | **38,054** | 10,920 | 3.5× |
| 16 | **26,206** | 5,665 | 4.6× |
| 32 | **14,882** | 2,921 | 5.1× |

- 所有测试 CPU-only；wall time 见日志。
- CartPole 上 EnvPool 16 envs ≈23.6k steps/s；Pendulum 8 envs ≈38k steps/s。
- SubprocVecEnv 在 CartPole 上最慢（进程切换/通信开销），不适合轻量环境。

## 4. 结论

1. **EnvPool 在标准 CPU 环境上确实快**：CartPole 16 envs 约 2.1× DummyVecEnv；Pendulum 8/16/32 envs 约 3.5–5.1×。
2. **不是 env 越多越快**：CartPole/Pendulum 的 Python 动作循环/线程开销明显；轻量任务 4–8 envs 可能比 16/32 更快。
3. **SubprocVecEnv 不适合轻量 CartPole**：比 DummyVecEnv 慢 3×；只有环境步很重时才可能回本。
4. **对 IVFC 的启示**：
   - mock（10 维、单步很便宜）不需要 EnvPool；DummyVecEnv 足够；
   - 多 CARLA 实例时，EnvPool 不能直接运行 CARLA（需自建 C++/Python 适配），但“少而重”的 env 池 + 异步 batch 思路更合理；
   - 单 CARLA + 主训练串行时没有吞吐收益。
5. 不能把 CartPole/Pendulum 的倍数外推到 CARLA；CARLA 瓶颈是 UE 渲染/AutoMoT 推理。

## 5. 坑

1. EnvPool 1.2.9 在 Python 3.10 上无 wheel（只有 0.8.4）；需要 Python 3.11/3.12。
2. EnvPool step 返回 5-tuple（gymnasium 风格）；与 SB3 VecEnv 4-tuple 不同，接入训练库需要 wrapper。
3. 只测环境执行，不含策略/训练；真实训练还要加观测归一化、replay/rollout buffer。
4. CartPole/Pendulum 都很轻；EnvPool 的线程池优势在更重环境（Atari/MuJoCo）更明显。
5. 没有测 EnvPool 异步 `batch_size<num_envs`；当前 API 默认同步。

## 6. 下一步

- 若要多 CARLA，先做“多实例 + 异步采样”资源评估，而不是直接装 EnvPool；
- mock/离线仍用 SB3/d3rlpy；
- 可补 EnvPool `batch_size` 异步吞吐测试（标准环境），但仍不接 CARLA；
- 仍 CPU-only。
