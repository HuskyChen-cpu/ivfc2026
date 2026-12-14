# Ensemble dynamics uncertainty calibration（mock，2 seeds）

**CPU、30k transitions、5-model ensemble；检验 MOPO/MOReL 的前提：高 uncertainty 是否对应高 prediction error。**  
不是策略训练；只做 dynamics holdout + 偏移观测压力测试。

## 1. 设计

- mock IVFC 10 维观测 / 3 维动作；base + 随机 residual 收集 30k transitions（约 187 episodes）。
- 按 episode 切分：最后 40 个 episode 做 val（~6.3k 样本），其余训练。
- 5 个 MLP dynamics（256–256–256）bootstrap ensemble，预测 `[Δobs(10), reward(1)]`；30 epochs，batch 256，lr 1e-3。
- 在 val 上比较：
  - ensemble mean 的标准化 MSE vs 单模型平均 MSE；
  - ensemble std 与 per-sample error 的 Pearson/Spearman 相关；
  - uncertainty top/bottom decile 的 error 比；
  - clean / `lat+0.5` / `head+0.1` / `noise0.1` 四种输入。
- `noise0.1` 是极端 OOD 压力测试，只用于看数值稳定性，不作为可用性结论。

## 2. 运行

```bash
cd experiments/rl_algorithms/mb_uncertainty_calibration_mock
CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 \
  ../../../envs/rl_smoke/bin/python run.py
CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 SEED=1 \
  ../../../envs/rl_smoke/bin/python run.py > run_seed1.log 2>&1
```

日志：`run.log`（seed0）、`run_seed1.log`（seed1）。

## 3. 结果（2 seeds）

Clean val：

| seed | ensemble MSE | single MSE | mean std | Pearson | Spearman | top/bottom error |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 0.01405 | 0.01686 | 0.0261 | 0.547 | 0.699 | 6.96× |
| 1 | 0.01482 | 0.01973 | 0.0348 | 0.609 | 0.753 | 8.29× |

- ensemble mean 比单模型 MSE 低约 17–25%；clean 上 uncertainty 与 error 中等偏强相关。
- 但这是**同分布 holdout**；不能直接外推到偏移观测。

`lat+0.5`：

| seed | MSE | mean std | Pearson | Spearman | top/bottom |
|---:|---:|---:|---:|---:|---:|
| 0 | 0.0554 | 0.0672 | 0.359 | 0.599 | 2.19× |
| 1 | 0.0450 | 0.0877 | 0.265 | 0.405 | 1.89× |

- 误差和 uncertainty 都上升，但相关性明显下降；top/bottom 只剩 ~2×。
- 说明横向偏置下 ensemble disagreement **不是可靠的 error 排序器**。

`head+0.1`：

| seed | MSE | mean std | Pearson | Spearman | top/bottom |
|---:|---:|---:|---:|---:|---:|
| 0 | 3.598 | 0.0754 | -0.101 | -0.182 | 0.96× |
| 1 | 3.893 | 0.1208 | 0.837 | 0.717 | 1.37× |

- heading shift 造成巨大 systematic error（MSE ~3.6–3.9），但 uncertainty-error 相关性**逐 seed 符号翻转**（-0.18 vs +0.72），top/bottom 只有 ~1×。
- 结论：**systematic heading bias 下不能用 ensemble std 做保守惩罚**；MOPO 的 `r-λu` 前提不成立。

`noise0.1`：

- seed0 MSE 8.2e6、seed1 8.8e7；std 4.8e3/6.8e3；Spearman ~0.99。
- 数值上 correlation 很高，但模型完全外推、误差爆炸；这不是“校准好”，只是**都坏了**；不能作为可用信号。

## 4. 结论

1. **clean 同分布**：ensemble uncertainty 可用（Spearman 0.70/0.75，top/bottom 7–8×），ensemble mean 也比单模型好。
2. **lat+0.5**：相关性降到 0.40–0.60，top/bottom ~2×；可用于粗排序，但不能当强惩罚。
3. **head+0.1**：systematic error 大且相关性逐 seed 翻转；**MOPO/MOReL 的不确定性惩罚不适用**。
4. **极端 OOD**：数值爆炸，correlation 高没有意义。
5. 对 r16：上 model-based offline 前，必须先在真实偏移/新场景上做同样的 uncertainty-error 校准；否则优先 COMBO（conservative Q）或继续 model-free。
6. 本轮只做 dynamics，不含 policy；不能据此判断 MOPO/COMBO 的闭环收益。

## 5. 坑

1. 按 episode 切分比随机切分更严格；随机切分会泄漏相邻状态，correlation 会虚高。
2. `noise0.1` 加在 obs 前 4 维，模型会外推到训练分布外；数值爆炸说明需要输入裁剪/归一化/更宽训练分布。
3. `head+0.1` 的结果对 seed 敏感；单 seed 不能下结论，必须至少 2 seeds。
4. uncertainty 的 top/bottom decile 比 correlation 更直观；只看 Pearson 会被极端值影响。
5. 这不是 MOPO/COMBO 实现；只是前置校准探针。d3rlpy 无这些算法，CORL 归档仓库也没有。
6. 30k transitions 仍是小数据；真实 r16 覆盖更窄，结论可能更差。

## 6. 下一步

- 若继续 model-based offline：先在 r16 近似转移上复现本探针（holdout by case、lat/head shift），相关性不达标就停。
- 若相关性只在 clean 成立：优先 COMBO 的 conservative Q，而不是 MOPO 的 uncertainty penalty。
- 否则回到 model-free：IQL/CQL/Cal-QL/ReBRAC + 候选重排/安全 veto。
- 仍 CPU-only，不接 CARLA。
