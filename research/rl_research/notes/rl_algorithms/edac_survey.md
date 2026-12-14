# EDAC survey：uncertainty-based offline RL with diversified Q-ensemble

更新：2026-12-14  
范围：EDAC / SAC-N 的离线 RL 思路、CORL 实现、d3rlpy 缺口与 IVFC 适配。  
结论先行：EDAC 用 **Q-ensemble + clipped Q + gradient diversity** 惩罚 OOD 动作，是强 offline baseline；但需要离线 reward/transitions 和较多 critic 计算量，r16 当前只有专家轨迹，EDAC 只能放二期/构造转移之后。

## 1. 论文

- **Uncertainty-Based Offline Reinforcement Learning with Diversified Q-Ensemble**  
  Gaon An, Seungyong Moon, Jang-Hyun Kim, Hyun Oh Song, NeurIPS 2021.  
  arXiv: https://arxiv.org/abs/2110.01548
- 核心：
  - **SAC-N**：把 SAC 的 clipped double-Q 扩展到 N 个 Q 网络，用 `min_i Q_i` 作为保守值；N 越大，OOD 动作的 Q 方差/惩罚越强，但计算量线性增长（论文里 hopper 需要 200–500 个 Q）。
  - **EDAC**：在 SAC-N 上加 **ensemble gradient diversity** 正则，最大化不同 Q 网络对动作梯度的差异（/最小化余弦相似度），让少量 Q 网络也能覆盖 OOD 方向；论文把 ensemble 数量降到约 1/10，仍保持 SOTA。
- 优点：
  - 不需要行为策略估计/OOD 采样（区别于 CQL/BCQ/BEAR 的一些形式）；
  - 对 suboptimal/random/medium 数据也能超过行为策略；
  - 实现相对直接，适合做 offline Q ensemble/uncertainty。
- 限制：
  - 需要 `(s,a,r,s',done)` 和 reward；纯专家轨迹不够；
  - N 个 Q 网络 + 梯度正则，显存/计算比 IQL/TD3+BC 重；
  - 超参（N、eta、alpha、gradient penalty）敏感；
  - 主要是 MuJoCo/D4RL 结果，CARLA/驾驶没有直接验证。

## 2. CORL 实现

- 文件：`repos/rl_algorithms/corl/algorithms/offline/edac.py`。
- 组件：
  - `Actor`：3 层 MLP + tanh Gaussian，`max_action` 缩放；
  - `VectorizedCritic`：`num_critics` 个并行 Q（`VectorizedLinear`），输出 `[N, batch]`；
  - `EDAC.update`：alpha → actor → critic → target soft update；critic loss 用 `min_i Q_i` 目标 + 可选的 gradient diversity 正则；
  - `q_policy_std` / `q_random_std`：集成方差诊断。
- 依赖：`d4rl`、`gym`、`pyrallis`、`wandb`；CORL 已归档（2023-08），D4RL/MuJoCo 安装较重。
- **d3rlpy 2.8.1 没有 EDAC**：`d3rlpy.algos` 只有 CQL/IQL 等；要跑 EDAC 需 CORL/原作者实现或自己写。

## 3. CPU loss smoke

目录：`experiments/rl_algorithms/edac_loss_smoke/`。

- 为避开 d4rl/MuJoCo， stub `d4rl/gym/pyrallis/wandb`，直接加载 CORL `edac.py`。
- 随机 tensors：state 10 维、action 3 维、batch 256、`num_critics=5`；跑 100 次 `EDAC.update`。
- 结果：

```text
EDAC_SMOKE_RESULT updates=100 finite=True
critic_loss=19.5174 actor_loss=-2.1480 alpha_loss=-0.1499 alpha=0.9704
q_policy_std=0.1238 q_random_std=0.1306
action_shape=(3,) action_finite=True
```

- 说明：Q-ensemble、clipped min、gradient diversity、actor/alpha loss、`act` 形状/有限性都跑通。
- **不是离线训练/性能结果**：随机 tensors，没有环境/reward 语义，也没有 D4RL 数据。

## 4. 对 IVFC 的建议

1. **第一版仍 IQL/CQL/Cal-QL/ReBRAC**：r16 只有专家轨迹、无 reward/碰撞标签；EDAC 需要先构造 transitions + reward，和现有 offline 线的前置条件一样。
2. **EDAC 作为二期 Q-ensemble/uncertainty 对照**：如果 r16 转移构造完成、且 CQL/Cal-QL 的 Q 排序有信号，EDAC 可用来做候选轨迹 rerank/安全 veto 的 uncertainty 估计；但 N 个 critic 的 CPU/GPU 成本要算。
3. **不要直接用 EDAC 替代 BC**：专家数据上 BC 93.3 已经很强；EDAC 需要离线数据覆盖和 reward，不能保证更好。
4. **实现路径**：优先用 CORL `edac.py`（读实现/小数据 smoke），或自己写 `VectorizedCritic + gradient diversity`；d3rlpy 目前没有现成 EDAC。
5. **评测**：离线 val MSE/Q-ranking/uncertainty 校准，再加 online fine-tune；不要只看 D4RL 分数。

## 5. 复现

```bash
cd experiments/rl_algorithms/edac_loss_smoke
../../../envs/rl_smoke/bin/python run.py
```

日志：`run.log`。

## 6. 参考

- EDAC: https://arxiv.org/abs/2110.01548
- CORL: https://github.com/tinkoff-ai/CORL（已归档）
- 原实现: https://github.com/snu-mllab/EDAC
- d3rlpy: https://github.com/takuseno/d3rlpy（2.8.1 无 EDAC）
