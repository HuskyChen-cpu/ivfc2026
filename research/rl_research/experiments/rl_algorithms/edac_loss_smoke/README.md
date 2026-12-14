# CORL EDAC loss smoke (CPU, random tensors)

**CPU、随机 tensors、100 updates；只验证 EDAC 实现，不是离线训练/性能。**  
d3rlpy 2.8.1 没有 EDAC；CORL `edac.py` 依赖 d4rl/MuJoCo，本轮 stub 掉环境依赖，只跑 Q-ensemble/gradient-diversity/actor/alpha loss 链路。

## 1. 设计

- 论文：An et al., *Uncertainty-Based Offline Reinforcement Learning with Diversified Q-Ensemble*, NeurIPS 2021，arXiv:2110.01548。
- 直接加载 `repos/rl_algorithms/corl/algorithms/offline/edac.py`。
- stub `d4rl/gym/pyrallis/wandb`，避免 D4RL/MuJoCo 安装。
- 随机 batch：state 10 维、action 3 维、256 条；`num_critics=5`，hidden 64。
- 跑 100 次 `EDAC.update`，检查 loss 有限、Q-ensemble std、`actor.act` 形状。

## 2. 运行

```bash
cd experiments/rl_algorithms/edac_loss_smoke
../../../envs/rl_smoke/bin/python run.py
```

日志：`run.log`。

## 3. 结果

```text
EDAC_SMOKE_RESULT updates=100 finite=True
critic_loss=19.5174 actor_loss=-2.1480 alpha_loss=-0.1499 alpha=0.9704
q_policy_std=0.1238 q_random_std=0.1306
action_shape=(3,) action_finite=True
```

- Q-ensemble（5 critics）、clipped min、gradient diversity、actor/alpha loss、`act` 全部跑通。
- 随机 tensors，没有环境/reward 语义；**不能当离线训练/算法效果**。

## 4. 结论

1. CORL EDAC 的核心实现可跑；d3rlpy 无 EDAC，若要用需 CORL/自己实现。
2. EDAC 需要 `(s,a,r,s',done)` 和 reward；r16 目前只有专家轨迹，先构造 transitions/reward，EDAC 放二期。
3. 适合作为 Q-ensemble/uncertainty 对照（候选轨迹 rerank/安全 veto），不是第一版离线首选；第一版仍 IQL/CQL/Cal-QL/ReBRAC。
4. N 个 critic + gradient penalty 的计算量比 IQL/TD3+BC 重；CPU 上只适合小数据 smoke。

## 5. 坑

1. CORL 已归档，依赖 `d4rl/gym/pyrallis/wandb` 较老；本轮用 stub，未跑 D4RL/MuJoCo。
2. 随机 tensors 的 loss 绝对值无意义；只看有限性/形状/方差。
3. 没有做 save/load、评估、D4RL 数据；不能声称复现论文。
4. 没有比较 CQL/IQL/Cal-QL 在同一数据上的 Q 排序/uncertainty；需要真实/合成转移后再做。
5. 只测 5 critics/100 updates；论文常用更多 critics/更长训练。

## 6. 下一步

- 在 r16-like 合成 transitions（已有 `r16_transitions`）上跑 EDAC 小样本，比较 CQL/Cal-QL 的 val MSE/Q-ranking/uncertainty。
- 若真实 r16 转移可用，再做离线→在线/候选 rerank。
- 仍 CPU-only，不接 CARLA。
