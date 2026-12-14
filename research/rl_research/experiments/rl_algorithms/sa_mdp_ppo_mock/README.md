# SA-MDP style policy smoothing for residual PPO (mock)

**CPU、合成 mock、3 seeds；不是 CARLA benchmark。**  
Round 97 survey 建议先试 SA-MDP 正则。本轮在 mock PPO 上加 **有界观测扰动的 policy KL 正则**，看能否改善常值 lateral/heading bias。

## 1. 设计

- strong base + residual PPO α=.15，50k，3 seeds。
- 自定义 `SAPPO(PPO)`：复制 SB3 PPO.train，在 loss 上加
  `β * KL(π(.|s) || π(.|s+δ))`；
  - `δ_lat ~ U(-0.5, 0.5)`，`δ_head ~ U(-0.1, 0.1)`，每个 minibatch 随机采样；
  - KL 用 underlying Normal（squashed Gaussian）。
- 训练 clean；评估 clean / lat +0.5 / head +0.1 / both。
- 先 seed0 扫 β=0/1/10/100；再用 β=10 跑 3 seeds。
- 对照：clean PPO（10 维）clean 92.9、lat 77.65、head 87.83、both 70.90。

## 2. 运行

```bash
cd experiments/rl_algorithms/sa_mdp_ppo_mock
SEEDS=0 BETAS=0,1,10,100 ../../../envs/rl_smoke/bin/python run.py
SEEDS=0,1,2 BETAS=10 ../../../envs/rl_smoke/bin/python run.py
```

日志：`sweep_seed0_fixed.log`、`run.log`。早期 `diag_clean_mislabeled_*` 是 clean 条件被误设成 lat+0.5 的无效版本，不作为结果。

## 3. 结果

### seed0 β 扫描

| β | clean | lat +0.5 | head +0.1 | both |
|---:|---:|---:|---:|---:|
| 0 | 93.5 | 77.6 | 87.8 | 70.8 |
| 1 | 92.3 | 75.8 | 85.9 | 69.0 |
| 10 | 93.4 | 77.3 | 87.5 | 70.5 |
| 100 | 93.0 | 76.6 | 86.8 | 69.8 |

### 3 seeds，β=10

| 条件 | SA-MDP β=10 | clean PPO | 差异 |
|---|---:|---:|---:|
| clean | 92.83 | **92.9** | -0.07 |
| lat +0.5 | 77.40 | **77.65** | -0.25 |
| head +0.1 | 87.57 | **87.83** | -0.26 |
| both | 70.60 | **70.90** | -0.30 |

- 所有条件 arrival 60/60、off-road 0；3 seeds 总耗时 49.1 s。
- β=1 明显伤 clean 和 bias；β=10/100 基本 neutral 或略差。
- **没有出现“clean 不降、bias 明显改善”的点**。

## 4. 结论

1. **随机 δ 的 SA-MDP KL 正则不够**：它只让策略对随机扰动平滑，不是 worst-case 鲁棒；对常值 bias 没有实质帮助。
2. β=10 时 clean 92.83（baseline 92.9），lat/head/both 各低 0.25–0.30；β=1 全面更差。
3. 与 Round 96 差分观测一致：**base controller 仍使用带 bias 的绝对观测**，residual 权限只有 ±0.15；策略平滑不能纠正底层控制。
4. 若要继续 SA-MDP，需要 **learned adversary / PGD 优化 δ**（ATLA 方向），而不是均匀随机采样；计算量会明显上升。
5. 更优先仍是工程校准（reset/known offset/独立参考）+ shield；训练期鲁棒性只作为补充。
6. 所有条件都到终点、无出界；reward 差异是控制质量，不是碰撞率。

## 5. 实现坑

1. 第一版 `CONDITIONS` 把 `clean` 误设成 `lat_bias=0.5`，导致 β=0 的 clean 只有 77.6，和 baseline 93.5 对不上；修正后 β=0 clean 93.5。无效日志保留为 `diag_clean_mislabeled_*`。
2. `SAPPO.train` 是 SB3 2.9.2 `PPO.train` 的复制 + 正则；SB3 升级后需要重新对照源码。
3. KL 用 underlying Normal，不是 squashed 后的动作分布；对动作饱和区间的鲁棒性可能被低估。
4. δ 每 minibatch 随机采样，没有优化；不是完整 SA-MDP/ATLA。
5. 只测 4 个条件；noise/delay 未覆盖。

## 6. 下一步

- 用 PGD/learned adversary 优化 δ（ATLA-lite），再测 clean/bias；
- 或回到工程校准 + shield，不再只改策略正则；
- 若上 CARLA，必须与主训练串行并记录 adversary 计算开销；
- 仍 CPU-only，不接 CARLA。
