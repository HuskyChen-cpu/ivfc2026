# Model-generated data augmentation + CQL（mock，CPU smoke）

**CPU、19.7k real + 20k model transitions；检验“一步 ensemble dynamics 增广”能否改善 offline CQL。**  
不是 COMBO/MOPO：只有一步模型增广，没有 policy rollout/uncertainty penalty。

## 1. 设计

- mock IVFC 10 维/3 维；weak base（0.35 throttle、无 steer）。
- 收集 19,686 real transitions（160 episodes，随机 residual）。
- 3-model MLP ensemble dynamics 预测 `[Δobs, reward]`（30 epochs，256 hidden）。
- 从 real 状态/动作生成 20,000 个一步模型 transitions（ensemble mean）。
- d3rlpy CQL：3k steps、batch 256、γ=.98、conservative_weight=5.0。
- 对比 real-only vs real+model；闭环 10 episodes。
- **不是 COMBO**：没有 conservative Q on model rollouts，没有模型不确定性惩罚。

## 2. 运行

```bash
cd experiments/rl_algorithms/model_aug_cql_mock
CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 \
  ../../../envs/rl_offline/bin/python run.py
```

日志：`run.log`。

## 3. 结果

| 数据 | n | CQL train | reward | cost | progress |
|---|---:|---:|---:|---:|---:|
| real-only | 17,282 | 3k | 37.79 | 33.4 | 84.8 |
| real + model | 37,282 | 3k | **37.79** | **33.4** | **84.8** |

- 两组闭环指标**逐位相同**（reward/cost/progress 到 15 位小数）。
- 说明 20k 一步模型增广在这个 CQL/weak-base 设置下没有改变策略；很可能是 CQL 策略塌缩到同一个常量动作，或模型数据没有提供有效的新信息。
- 模型数据没有单独计算 holdout MSE；这是 smoke，不是模型质量评估。
- 总耗时 ~256 s CPU。

## 4. 结论

1. **一步模型增广 + CQL 没有可测收益**：real-only 与 real+model 完全一致。
2. 不能据此评价 COMBO/MOPO；它们需要 policy rollout、conservative Q/uncertainty，和本实验不同。
3. 在 weak-base/随机 residual 数据上，CQL 策略本身可能塌缩；模型增广无法修复策略/数据问题。
4. 若继续 model-based offline：先做 dynamics holdout MSE/uncertainty 校准（见 `mb_uncertainty_calibration_mock`），再做多步/策略内 rollout；不要只加一步数据。
5. 第一版仍 model-free CQL/IQL/Cal-QL/ReBRAC。

## 5. 坑

1. 两组指标完全一致；不要把它当“模型增广有效”，更可能是策略塌缩/数据无信息。
2. 没有保存/评估模型 holdout MSE，不能判断模型好坏。
3. 一步模型数据可能重复真实分布，CQL 没有获益。
4. 20k 模型数据、3k CQL、10 episodes 都只是 smoke。
5. 不是 COMBO；没有 conservative penalty on model Q、没有 uncertainty、没有 policy rollout。
6. weak base + 随机 residual 数据质量差；真实 r16 需要先构造 transitions/reward。

## 6. 下一步

- 若继续 model-based offline：先做 ensemble holdout MSE + uncertainty-error 相关性；再做 MOPO/COMBO-lite 的多步/策略内 rollout。
- 若回到主线：r16 真转移 + IQL/CQL Q-ranking；不要用一步增广当结论。
- 仍 CPU-only，不接 CARLA。
