# PGD SA-MDP adversary for residual PPO (mock)

**CPU、合成 mock、3 seeds；不是 CARLA benchmark。**  
Round 98 的随机 δ SA-MDP 平滑没有收益。本轮把 δ 换成 **PGD 优化的 worst-case 观测扰动**（ATLA-lite），看是否比随机扰动更有用。

## 1. 设计

- strong base + residual PPO α=.15，50k，3 seeds。
- 自定义 `SAPPO(PPO)`：loss 加 `β * KL(π(.|s) || π(.|s+δ))`。
- δ 优化：
  - 每 minibatch 初始化 `δ_lat ~ U(-0.5,0.5)`、`δ_head ~ U(-0.1,0.1)`；
  - 3 步 sign-gradient ascent 最大化 KL，步长 0.05；
  - 投影回 `|δ_lat|≤0.5`、`|δ_head|≤0.1`；
  - 用最终 δ 计算 KL penalty。
- 训练 clean；评估 clean / lat +0.5 / head +0.1 / both。
- β 先 seed0 扫 0.1/1/10，再用 β=0.1 跑 3 seeds。
- 对照：clean PPO（10 维）clean 92.9、lat 77.65、head 87.83、both 70.90。

## 2. 运行

```bash
cd experiments/rl_algorithms/pgd_sa_mdp_ppo_mock
SEEDS=0 BETAS=0.1,1,10 ../../../envs/rl_smoke/bin/python run.py
SEEDS=0,1,2 BETAS=0.1 ../../../envs/rl_smoke/bin/python run.py
```

日志：`sweep_seed0.log`、`run.log`。

## 3. 结果

### seed0 β 扫描

| β | clean | lat +0.5 | head +0.1 | both |
|---:|---:|---:|---:|---:|
| 0.1 | 92.8 | 76.9 | 87.0 | 70.1 |
| 1 | 92.1 | 76.3 | 86.4 | 69.5 |
| 10 | 92.7 | 76.0 | 86.2 | 69.2 |

### 3 seeds，β=0.1

| 条件 | PGD SA-MDP | clean PPO | 差异 |
|---|---:|---:|---:|
| clean | 92.87 | **92.9** | -0.03 |
| lat +0.5 | 77.37 | **77.65** | -0.28 |
| head +0.1 | 87.53 | **87.83** | -0.30 |
| both | 70.60 | **70.90** | -0.30 |

- 所有条件 arrival 60/60、off-road 0；3 seeds 总耗时 57.0 s。
- β=0.1 几乎 neutral（clean -0.03，bias -0.28~-0.30）；β=1/10 更差。
- PGD δ 没有把 bias 拉回，也没有出现 clean 提升。

## 4. 结论

1. **PGD 优化 δ 也不够**：即使把随机扰动换成 worst-case 方向，KL 平滑对常值 lateral/heading bias 仍无实质帮助。
2. 原因仍是 **base controller 使用带 bias 的绝对观测**；residual 只有 ±0.15 权限，策略平滑不能纠正底层控制。
3. 与 Round 98 对比：随机 δ β=10 3 seeds clean 92.83/lat 77.40/head 87.57/both 70.60；PGD β=0.1 92.87/77.37/87.53/70.60，几乎一样。**瓶颈不是 δ 采样方式，而是 bias 不在策略可纠正的范围内。**
4. 如果要做训练期观测鲁棒性，必须同时让 **base controller/状态估计**使用去偏观测，或给策略更大的动作权限；否则 SA-MDP/ATLA 只是在“平滑一个被带偏的输入”。
5. 优先仍是工程校准（reset/known offset/独立参考）+ shield；训练期正则只作为补充。
6. 所有条件都到终点、无出界；reward 差异是控制质量，不是碰撞率。

## 5. 坑

1. δ 是 2 维（lat/head），PGD 很小；但每 minibatch 3 步仍增加约 2–3× 训练时间。
2. KL 用 underlying Normal，不是 squashed 动作分布；动作饱和区间的鲁棒性可能被低估。
3. β 只扫了 0.1/1/10；更小 β 可能更 neutral，但不会带来收益。
4. 不是完整 ATLA：没有 adversary 网络、没有交替策略优化、没有 history/LSTM。
5. 只测常值 bias；noise/delay 未覆盖。

## 6. 下一步

- 停止在“只改策略正则”上加码；回到工程校准 + shield；
- 若继续观测鲁棒性，必须让 base controller 也使用去偏/估计状态，或扩大 residual 权限并重测 α；
- ATLA 完整实现计算贵，暂不优先；
- 仍 CPU-only，不接 CARLA。
