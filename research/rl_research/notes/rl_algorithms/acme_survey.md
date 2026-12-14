# Acme 框架 survey（JAX / TF agents）

更新：2026-12-11  
方式：只读 README + GitHub API 文件树/`setup.py`，**未安装、未跑训练**。  
结论：Acme 是 DeepMind 的研究型 agent 集合，算法覆盖广、分布式/离线示例多；但依赖老（jax 0.4.3 / TF 2.8 / reverb 0.7.2），对单卡 IVFC 不是第一选择。

## 1. 框架卡片

| 项 | 内容 |
|---|---|
| 仓库 | https://github.com/google-deepmind/acme |
| commit | `1bc05be`（2026-11-12，`master`） |
| 许可证 | Apache-2.0 |
| stars / size | ~4,103 / ~7 MB |
| 维护 | 活跃（最近 push 2026-11-12） |
| 论文 | https://arxiv.org/abs/2006.00979 |
| 依赖 | `jax==0.4.3`、`jaxlib==0.4.3`、`tensorflow==2.8.0`、`tensorflow_probability==0.15.0`、`dm-reverb==0.7.2`、`dm-launchpad==0.5.2`、`dm-env` |
| 环境接口 | dm_env（部分 Gym 兼容）；分布式用 Launchpad/Reverb |

## 2. 算法覆盖（从文件树）

- **JAX agents**：AIL、ARS、BC、BVE、CQL、CRR、D4PG、DQN、IMPALA、LfD、MBOP、MPO、MultiAgent、PPO、PWIL、R2D2、RND、SAC、SQIL、TD3、ValueDice、WPO。
- **TF agents**：BC、BCQ、CRR、D4PG、DDPG、DMPO、DQfD、DQN、IMPALA、IQN、MCTS、MO-G-MPO、MOM-PO、MPO、R2D2、R2D3、SVG0-prior。
- **离线示例**：`examples/offline/run_bc.py`、`run_bc_jax.py`、`run_bcq.py`、`run_cql_jax.py`；JAX CQL 在 `acme/agents/jax/cql/`。

## 3. 特点

- 研究导向：每个 agent 有 builder/config/learning 分层，适合读实现/改算法。
- 分布式：Launchpad + Reverb，支持单流/分布式；离线数据也有 experiment runner。
- JAX 与 TF 两套并存：新 agent 多在 JAX，TF 侧有历史实现。
- 环境：dm_env 为主；CARLA 需自建 wrapper。

## 4. 与 SB3/d3rlpy/TorchRL 对比

| 维度 | Acme | SB3 | d3rlpy | TorchRL |
|---|---|---|---|---|
| 生态 | JAX/TF | PyTorch | PyTorch | PyTorch |
| 在线连续控制 | MPO/SAC/D4PG/TD3 | PPO/SAC/TD3 | 离线为主 | PPO/SAC/TD3 |
| 离线 | CQL/BC/BCQ/CRR | 无 | 最全 | IQL/CQL/DT |
| 安装 | 重、版本老 | 轻 | 中 | 中-重 |
| CARLA | 无 | 无 | 无 | 无 |
| IVFC | 参考/读实现 | **P0** | **P1** | 长期统一栈 |

## 5. 对 IVFC 的建议

1. **不作为第一版训练框架**：JAX 0.4.3/TF 2.8 与当前环境差异大，单独 venv 成本高；IVFC 需要 PyTorch 生态与 AutoMoT 权重。
2. **读实现**：CQL/BC/CRR/MPO 的分层实现可作为公式/工程对照。
3. **CARLA 仍需自建**：Acme 用 dm_env；fixed-rig 需要 adapter。
4. **分布式参考**：若以后做多 CARLA 实例/多车，Launchpad/Reverb 的设计可参考，但不建议直接搬。

## 6. 是否值得 smoke

- 可选：独立 venv 安装 `dm-acme[jax]`，跑 CartPole/Pendulum 的 DQN/PPO；但依赖老，预计比 SB3/Tianshou 更容易踩版本坑。
- 优先级低于 r16 转移/d3rlpy 离线与 P0 residual；本轮**未安装**，不伪造运行结果。

## 7. 参考

- 仓库：https://github.com/google-deepmind/acme
- 论文：https://arxiv.org/abs/2006.00979
- 许可证：Apache-2.0
