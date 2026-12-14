# DI-engine 框架 survey（含 CARLA/AD 生态核查）

更新：2026-12-11  
方式：只读 README + GitHub API 文件树/源码，**未安装、未跑训练**。  
结论先行：DI-engine 是算法/环境覆盖很广的国产 RL 框架，但**核心仓库没有 CARLA 原生环境**；对 IVFC 第一版不是首选，适合做离线算法/分布式训练的参考。

## 1. 框架卡片

| 项 | 内容 |
|---|---|
| 仓库 | https://github.com/opendilab/DI-engine |
| commit | `d0b21d0`（2026-11-25，`main`） |
| 许可证 | Apache-2.0 |
| stars / size | ~3,644 / ~307 MB |
| 维护 | 活跃（最近 push 2026-11-25） |
| 文档 | https://di-engine-docs.readthedocs.io/ （中英双语） |
| PyPI | `DI-engine` 0.5.3；`gym==0.25.1`、`numpy<2`、`torch>=1.1.0` |
| Python | >=3.7（实际建议 3.8–3.10） |

## 2. 算法/环境覆盖（README + 文件树）

- 基础 DRL：DQN、Rainbow、PPO、TD3、SAC、R2D2、IMPALA 等。
- 多智能体：QMIX、WQMIX、MAPPO、HAPPO、ACE。
- 模仿学习：GAIL、SQIL、Guided Cost Learning、Implicit BC。
- 离线 RL：BCQ、CQL、TD3BC、Decision Transformer、EDAC、Diffuser、Decision Diffuser、SO2。
- Model-based：SVG、STEVE、MBPO、DDPPO、DreamerV3。
- 探索：HER、RND、ICM、NGU。
- LLM + RL：PPO-max、DPO、PromptPG、PromptAWR。
- MCTS/生成式：LightZero、GenerativeRL（独立子项目）。
- 环境：`dizoo` 覆盖 classic control、Atari、MuJoCo、D4RL、SMAC、GRF、CityFlow、EvoGym 等；CartPole 有 DQN/PPO/CQL/Decision Transformer 等 entry。

## 3. CARLA / 自动驾驶生态核查

- 在 `main` 的 recursive tree（2,175 个文件）中搜索 `carla`：**0 命中**；`dizoo/carla` 不存在（GitHub API 也返回 404）。
- 搜索 `interfuser`：**0 命中**。README 只把 [InterFuser](https://github.com/opendilab/InterFuser) 列为生态项目，不是 DI-engine 内置环境。
- 结论：**DI-engine 核心没有 CARLA/fixed-rig 适配**；做 CARLA 需要自己写 `BaseEnv`/`DingEnvWrapper`，或直接用 InterFuser/其他 AD 仓库。
- README 有 “awesome-end-to-end-autonomous-driving” 列表，但那是资源集合，不是可运行环境。

## 4. 与 SB3/d3rlpy/TorchRL 的定位对比

| 维度 | DI-engine | SB3 | d3rlpy | TorchRL |
|---|---|---|---|---|
| 主要优势 | 算法/环境覆盖广、分布式/异步、MARL、中文文档 | 稳定、简单、连续控制 | 离线 RL 最全 | TensorDict、统一 data/algos |
| 依赖重量 | 重（gym 0.25/numpy<2/多子包） | 轻 | 中 | 中-重 |
| 单卡 24GB | 可以 | 轻松 | 轻松 | 可以 |
| CARLA 原生 | 无 | 无 | 无 | 无 |
| 适合 IVFC | 参考/二期 | **P0** | **P1** | 长期统一栈 |

## 5. 对 IVFC 的建议

1. **不作为第一版训练框架**：IVFC 只需单卡小规模 residual/离线实验，DI-engine 的分布式/多智能体优势用不上，依赖反而更重。
2. **离线算法参考**：DI-engine 的 CQL/TD3BC/DT 实现可以对照 d3rlpy；若 d3rlpy 某算法缺失，可读 DI-engine 源码。
3. **CARLA 不要期待现成支持**：核心没有 CARLA，官方 AD 生态是 InterFuser 等独立项目；接 fixed-rig 仍要自建 wrapper。
4. **版本风险**：PyPI 0.5.3 钉 `gym==0.25.1`、`numpy<2`，与当前 torch 2.8/numpy 2.x 环境冲突；若尝试，必须单独 venv + 固定依赖。
5. **可复现性**：固定 commit `d0b21d0`；不要追 main。

## 6. 是否值得后续 smoke

- 可选：在独立 venv 跑 CartPole DQN/PPO，验证 `BaseEnvManager + policy + collector + learner` 链路；预计依赖安装比 SB3 重。
- 优先级低于 r16 转移构造器和 PID 多约束；除非需要 MARL/分布式或 DI-engine 特有条件。
- 本轮**未安装**，不伪造运行结果。

## 7. 参考

- 仓库：https://github.com/opendilab/DI-engine
- 文档：https://di-engine-docs.readthedocs.io/
- InterFuser：https://github.com/opendilab/InterFuser
- 许可证：Apache-2.0
