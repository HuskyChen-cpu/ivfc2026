# imitation survey（1.0.1）+ BC CPU smoke

快照：2026-12-12。只读 survey + 隔离 CPU smoke；不接 CARLA、不占 GPU。  
仓库：https://github.com/HumanCompatibleAI/imitation；文档：https://imitation.readthedocs.io 。

## 1. 定位

- **模仿学习/逆强化学习库**，不是通用 RL 框架；构建在 Stable-Baselines3 + Gymnasium 之上。
- 许可证 MIT；PyPI 1.0.1；Python >=3.8；GitHub 约 1.8k stars，最近 push 2025-01（维护变慢）。
- 覆盖：BC、DAgger（含 interactive/DAgger variants）、GAIL、AIRL、Density-based reward、trajectory serialization/rollout 工具。
- 适合：专家数据上的 BC/DAgger baseline、GAIL/AIRL 参考实现、从 SB3 策略收集 rollout。

## 2. API / 数据格式

```python
from imitation.algorithms.bc import BC
from imitation.data.types import Trajectory

bc = BC(
    observation_space=env.observation_space,
    action_space=env.action_space,
    rng=np.random.default_rng(0),
    demonstrations=trajectories,   # list[Trajectory] 或 Transitions
    batch_size=128, minibatch_size=64,
    optimizer_kwargs={"lr": 3e-4},
    device="cpu",
)
bc.train(n_epochs=20, progress_bar=False)
action, _ = bc.policy.predict(obs, deterministic=True)
```

- `Trajectory(obs, acts, infos, terminal)` 要求 `len(obs) == len(acts) + 1`；最后一项是 terminal 后的 next observation。
- `Transitions(obs, acts, infos, next_obs, dones)` 是扁平格式；BC 两种都接受。
- 与 SB3 共用 `ActorCriticPolicy`/`VecEnv`；DAgger 可用 SB3 policy 作为 learner。
- 数据收集可用 `imitation.data.rollout.rollout` 或自己循环；r16 数据需要转成上述格式。

## 3. 依赖/兼容性

- `imitation 1.0.1` 钉 `stable-baselines3~=2.2.1`、`gymnasium~=0.29`、`seals~=0.2.1`、`datasets`、`sacred`、`huggingface-sb3`、`optuna` 等。
- 本机 `envs/rl_smoke` 是 SB3 2.9.2；**正常安装会降级 SB3**。本轮用 `pip install imitation==1.0.1 --no-deps`，BC 的 import/训练/评估可用；未验证 DAgger/GAIL 的额外依赖。
- 若要长期用 DAgger/GAIL，建议单独 venv + 固定 SB3 2.2.1，或只把 imitation 当参考实现。

## 4. CPU smoke：BC on strong-PPO expert data

目录：`experiments/rl_algorithms/smoke_imitation_bc_mock/`

- 数据复用 `offline_to_online_calql_mock/expert_seed{0,1}.npz`：strong PPO α=.15 专家 + 70% 专家/30% 专家+噪声，30 episodes，10 维 obs、3 维 residual action。
- 2 个数据 seed × 3 个 BC rng seed；20 epochs；batch 128 / minibatch 64；lr 3e-4。
- 评估：10 episodes，确定性策略，同 mock env / 同 eval seeds（2000–2009）。
- 结果：

| 数据 seed | BC seed 0 | BC seed 1 | BC seed 2 | mean |
|---|---:|---:|---:|---:|
| 0（5,123 transitions） | 93.6 | 93.5 | 93.6 | **93.6** |
| 1（5,135 transitions） | 93.1 | 93.1 | 93.1 | **93.1** |

- 总体 BC mean ≈ **93.3**；专家 PPO 参考 93.8/93.3（mean 93.6）；Cal-QL 离线 92.0/91.5（mean 91.8）、在线 93.0/92.7（mean 92.9）。
- 所有 BC 评估 arrival 10/10、off-road 0；单次 BC 训练约 2.2–2.6 s。
- 结论：**在专家数据上 BC 是非常强的 baseline**，甚至略高于 Cal-QL 离线/在线；不能假设 residual RL 一定超过 BC/SFT。
- Caveat：专家数据就是 PPO 生成的，BC 评估与专家同 mock；r16 真实专家覆盖率/动作噪声未知，不能外推。

## 5. 对 IVFC 的建议

1. **BC/SFT 是必须报告的 baseline**：r16 专家数据上先做 BC；residual RL/Cal-QL 必须和 BC 同 seed 对比，不能只和 base 比。
2. **BC 的上限是专家数据**：如果 r16 专家轨迹覆盖窄，BC 可能过拟合；需要 DAgger/在线探索才能超过专家。
3. **先用轻量 BC**：IVFC 已有 SFT/BC 流程；imitation 适合做 DAgger/GAIL 参考，不必为 BC 引入重依赖。
4. **DAgger 要单独验证**：之前 mock DAgger 无提升；imitation 的官方 DAgger 需要 `datasets` 等额外依赖。本轮已用手工 DAgger 在 PPO 专家上验证（3 轮只 +0.2/+0.3），详见 `interactive_imitation_survey.md`。
5. **安全**：BC 不会主动探索危险动作，但也不能保证安全；部署仍保留 SafetyMonitor/shield。
6. **不要用 BC 结果替代 RL 结论**：BC 高只说明数据/任务简单；真实 CARLA 的分布偏移、延迟、红灯/行人仍需闭环验证。

## 6. 下一步

- 用 r16 真实专家数据跑 imitation BC，和现有 SFT/BC 对齐；
- 在 mock 上试 imitation DAgger（独立 venv，避免降级 SB3）；
- 对比 BC、Cal-QL、PPO 同 seed/同 eval episodes；
- 真实闭环仍不接，等数据/窗口。


## 补充（2026-12-15）：从观测模仿 / 逆动力学 / 潜在动作

- 新增 `observation_only_imitation_survey.md`：**BCO**（Torabi 2018 arXiv:1805.01954，exploration 带动作数据训 IDM → observation-only 专家推断动作 → BC）、**VPT**（Baker 2022 arXiv:2206.11795，小标注 IDM 伪标注大规模视频 → BC）、**LAPO**（Schmidt & Jiang, ICLR 2024 spotlight, arXiv:2312.10812，从纯观测学 latent actions/policy/world model/IDM，少量动作数据或 online reward 微调）；GAIfO/LS-IQ observation-only 相邻。
- 本地 BCO point-mass smoke（`bco_inverse_dynamics_smoke/`，3 seeds，10.90 s）：确定性动力学 IDM expert MSE .0033、BC(inferred) .0041 vs oracle .0013；随机噪声 .05 下 IDM MSE .0182（约 5.5×）但 toy 闭环 dist .042 vs expert .035 不敏感；仅 toy。
- IVFC P3：针对 r16 动作缺失的候选路线（IDM 需少量动作标注/CARLA/mock 对齐；LAPO 可从 state-only 预训练 latent action 但需解码/验证）；驾驶随机/部分可观测导致 one-to-many，动作伪标注有安全风险；不解决 reward/cost 缺失，不能替代 shield/cost/failure 数据。
