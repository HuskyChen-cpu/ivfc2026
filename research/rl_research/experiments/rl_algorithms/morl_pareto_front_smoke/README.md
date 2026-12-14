# MORL Pareto front smoke（合成 4 动作向量 bandit，3 seeds，CPU）

**不是官方 MORL 实现，不是 benchmark，不是 IVFC/CARLA。** 验证：离线学的向量 Q 在 **linear scalarization** 下只能找到 supported 动作，会漏掉 non-convex/unsupported 的 Pareto 点；**ε-constraint** 能恢复完整 deterministic Pareto 集合并达到 true hypervolume。

## 1. 设计

- 4 个动作，2 个目标 `(progress, comfort)`（向量奖励）：

| 动作 | progress | comfort | 角色 |
|---|---:|---:|---|
| 0 = A fast | 1.00 | 0.20 | Pareto（fast 端点） |
| 1 = B balanced | 0.55 | 0.55 | **非支配但 linear scalarization unsupported** |
| 2 = C comfort | 0.20 | 1.00 | Pareto（comfort 端点） |
| 3 = D dominated | 0.30 | 0.30 | 被 B 支配 |

- 离线数据：6000 条随机动作样本，观测向量 = true_r + N(0, 0.05²)；训练 MLP `4→64→64→2`（输入 action one-hot，MSE，lr 1e-3，800 steps，batch 256，3 seeds）。
- 对比两种偏好/前沿抽取：
  1. **linear scalarization**：`argmax_a w·q(a)`，w 在 [0,1] 取 21 个点；
  2. **ε-constraint**：`max progress s.t. comfort ≥ t`，t 从 .15 到 1.00 取 18 个点。
- 指标：
  - predicted vector Q vs true 的 MAE；
  - Pareto set coverage（unique actions / true front size=3）；
  - 2D hypervolume（reference (0,0)，用 selected actions 的 true reward vector 计算）；
  - B 是否被选中。

## 2. 运行

```bash
cd /home/husky/IdeaProjects/ivfc2026/research/rl_research/experiments/rl_algorithms/morl_pareto_front_smoke
CUDA_VISIBLE_DEVICES="" \
  /home/husky/IdeaProjects/ivfc2026_data/envs/rl_research_envs/rl_smoke/bin/python run.py
```

日志：`run.log`。

## 3. 结果（3 seeds mean）

| 指标 | linear scalarization | ε-constraint |
|---|---:|---:|
| 选中动作 | {A, C}（B 0/3） | {A, B, C}（B 3/3） |
| Pareto coverage | 0.67 | **1.00** |
| hypervolume（true reward 计算） | 0.3600 | **0.4825** |
| true front hypervolume | 0.4825 | 0.4825 |

- 向量 Q 预测 MAE **0.0026**（预测准确）；全部 finite；3 seeds 共 **1.08 s** CPU。
- linear scalarization 在所有 w 下都只选 A 或 C（B=(.55,.55) 位于 A-C 连线的下方/非凸区域，无任何 w 支持它）；ε-constraint 对 comfort 阈值 .55 左右选中 B，恢复完整 deterministic Pareto 集合，hypervolume 与 true 相同。

## 4. 不是什么 / 坑

- 不是 Envelope Q-learning/PGMORL 实现，没有 RL/多步 TD/策略网络；只是向量回归 + 两种前端抽取。
- **确定性策略 vs 随机策略**：若允许随机混合 A/C，则 0.4375A+0.5625C=(.55,.65) 在 comfort 上优于 B，B 会被随机策略支配/凸化；本 smoke 的“unsupported”是针对 deterministic action policies + linear scalarization。
- 没有状态依赖、没有约束/cost/shield；真实 MORL 还要面对高维前沿近似、偏好条件网络、样本效率与评估成本。
- 没有 r16 数据、没有 CARLA、没有 GPU。
