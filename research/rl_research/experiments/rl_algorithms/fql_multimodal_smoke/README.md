# FQL multimodal bandit smoke（3 seeds，CPU）

**合成 contextual bandit，不是 r16/CARLA，不是 FQL 性能 benchmark。** 目的：验证 FQL 的 one-step policy 是否会在 Q 引导下从多峰数据中选高价值 mode，以及 alpha/早停的影响。

## 1. 数据/任务

- 10 维状态 `s ~ N(0,I)`，3 维动作 `a ∈ [-1,1]^3`。
- good mode：`a_good = 0.7·tanh(s[:3])`；bad mode = `-a_good`。
- 数据 50% good + 50% bad，动作加 0.08 高斯噪声并 clip。
- 奖励：`r(s,a) = 1 - ||a - a_good(s)||²`（只奖励靠近 good mode；bandit，done=1）。
- 10,000 transitions；训练 2,000 steps、batch 256、flow_steps=10；评估 2,000 states。
- BC flow 只做 flow matching；FQL 加 one-step distill + Q；`alpha=1/10`，各 3 seeds。
- PyTorch reimplementation，不是官方 JAX 代码。

## 2. 运行

```bash
# 当前目录结构（2026-12-15 迁移后）：
cd /home/husky/IdeaProjects/ivfc2026/research/rl_research/experiments/rl_algorithms/fql_multimodal_smoke
CUDA_VISIBLE_DEVICES="" \
  /home/husky/IdeaProjects/ivfc2026_data/envs/rl_research_envs/rl_smoke/bin/python run.py
```

日志：`run.log`。

## 3. 结果（3 seeds mean）

| 方法 | step | good-mode success | MSE to good | Q Spearman |
|---|---:|---:|---:|---:|
| BC flow | 500 | 0.496 | 0.978 | — |
| FQL alpha=1 | 500 | 0.501 | 3.569 | ~0.01 |
| FQL alpha=1 | 2000 | 0.507 | 3.570 | ~0.14 |
| **FQL alpha=10** | **500** | **0.730** | **0.601** | **0.909** |
| FQL alpha=10 | 1000 | 0.708 | 0.534 | 0.538 |
| FQL alpha=10 | 2000 | 0.607 | 1.524 | 0.191 |

- **alpha=10 + 500 步最好**：good-mode 0.73 vs BC ~0.50；Q Spearman .91；3 seeds 稳定（.728/.728/.733）。
- alpha=10 继续训练会退化：1000 步 0.708/0.538，2000 步 0.607/0.191；Q 值从 ~0.75 漂到 13.8，critic 目标被迫追 OOD Q。
- alpha=1 基本不 shift（~0.50），Q ranking 接近 0；Q 值爆炸更严重（训练 q 141→5597）。
- BC flow 保持 50/50 mixture（0.496），符合预期。

## 4. 结论

1. **FQL 的 one-step + Q 抽取在 toy 多峰数据上有效**：alpha=10 能把 good-mode 选择率从 ~0.50 提到 ~0.73。
2. **alpha 是关键**：alpha=1 几乎不 shift；alpha=10 才能压过 distill/保持 Q 引导。
3. **必须早停/Q 约束**：Q 值随训练漂移/爆炸，Q ranking 和 success 在 500 步后下降；2000 步 alpha=10 已退化到 0.61。
4. 这不是 r16/CARLA 结果；bandit reward 对 bad action 很负，OOD Q 外推是 Q 爆炸主因之一。
5. 真正接 r16 前需要：reward/cost 标签、PyTorch/JAX 适配、Q normalization/clip、early stopping、与 ReBRAC/CQL 同数据对比。

## 5. 坑

1. **不是官方 JAX 实现**；只是 loss/策略抽取的 PyTorch 复现。
2. **Q 值爆炸**：bandit 中 actor 会找 OOD 动作，critic 在数据外推；alpha=1 尤其严重。需要 normalize_q_loss/Q clip/保守 critic。
3. **早停很关键**：500 步最好，2000 步退化；不能固定 `STEPS=2000` 报结果。
4. 只 3 seeds、单一 bandit 几何；不能外推真实 offline RL。
5. 没接 CARLA、没接 r16、没占 GPU。

## 6. 下一步

- 加 `normalize_q_loss`/Q clip/weight decay，看能否让 alpha=10 在 2000 步保持 0.73 和 Q Spearman .9。
- 把 reward 改成更接近 r16 的 proxy（progress/speed/comfort），再做小数据对照 ReBRAC/CQL。
- 仍不接 CARLA。
