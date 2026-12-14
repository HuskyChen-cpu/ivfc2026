# Ensemble dynamics + CEM MPC (mock)

**CPU、合成 mock、10 eval episodes；不是 PETS/MBPO/TD-MPC2 的完整实现。**  
Round 127 的 CEM 只到 83.2（PPO 92.9）。本轮加 3-model bootstrap ensemble 和跨模型不确定性惩罚，验证 ensemble 能否改善 model bias。

## 1. 设计

- 数据/模型同 `mb_mpc_mock`：200 episodes、base + 随机 residual，约 32k transitions；MLP 256 预测 `[Δobs, reward]`，50 epochs。
- 模型：
  - `single_cem`：单模型 CEM；
  - `ens_mean`：3 个 bootstrap MLP，score=mean（β=0）；
  - `ens_pess`：score=mean−1.0×std（跨模型不确定性惩罚）。
- CEM：N=64、H=3、2 iterations、elite=8；包含纯 base 候选。
- 10 episodes；base 对照。

## 2. 运行

```bash
cd experiments/rl_algorithms/mb_mpc_ensemble_mock
EVAL_EPISODES=10 ../../../envs/rl_smoke/bin/python run.py
```

日志：`run.log`。

## 3. 结果（10 episodes）

| 方法 | reward | progress | arrival | off-road | 速度 | \|lat\| |
|---|---:|---:|---:|---:|---:|---:|
| base | 80.3 | 100.4 | 10/10 | 0 | 6.23 | 0.034 |
| single CEM | 83.2 | 100.3 | 10/10 | 0 | 6.14 | 0.046 |
| **ens_mean** | **85.5** | 100.3 | 10/10 | 0 | 6.07 | **0.043** |
| ens_pess (β=1) | 85.1 | 100.4 | 10/10 | 0 | 6.09 | 0.045 |

- ensemble mean 比单模型 +2.3 reward，速度更接近 6.0，lateral 略好。
- pessimism 没有额外收益（85.1 vs 85.5），说明跨模型 std 没有抓住主要误差（更像 bias 而不是 variance）。
- 仍远低于 PPO residual 92.9；模型偏差/短 horizon/分布 shift 仍是主瓶颈。
- 模型训练 ~27.5 s、总耗时 ~46 s CPU；所有条件 10/10 arrival、0 off-road。

## 4. 结论

1. **ensemble 是正确方向**：3-model mean 把 CEM 从 83.2 提到 85.5，说明模型平均/方差能改善规划。
2. **pessimism 不是免费收益**：β=1 略低；模型误差更多是 bias，不是可用的 epistemic variance。
3. **仍远不如 PPO**：没有概率模型、长训练、DAgger/在线数据；toy MLP-MPC 不能代表 PETS/MBPO/TD-MPC2。
4. **IVFC 仍 P3**：model-based 只有在 CARLA/r16 模型误差可控、且需要 sample efficiency 时才值得；第一栈仍 PPO/SAC residual + shield。

## 5. 坑

1. ensemble 是 bootstrap MLP，不是 PETS 的 probabilistic/Gaussian 模型；没有 trajectory sampling。
2. CEM 超参未扫；β 只试 1.0；10 episodes/单 seed。
3. 模型仍在随机 residual 数据上训练，MPC 分布 shift；没有 DAgger。
4. 奖励模型/终端稀疏；heuristic terminal penalty 仍在。
5. 不能把结果当 PETS/MBPO/TD-MPC2 的复现或性能结论。

## 6. 下一步

- 实现 PETS 式 probabilistic ensemble + trajectory sampling，或 MBPO 短 rollout + SAC。
- 用 MPC 自身数据做 DAgger/迭代训练，减少 model bias。
- 在 CARLA/r16 上先验证动力学模型误差和规划延迟；再谈 model-based。
- 仍 CPU-only，不接 CARLA；RL 主线回到 PPO α=.15 + shield。
