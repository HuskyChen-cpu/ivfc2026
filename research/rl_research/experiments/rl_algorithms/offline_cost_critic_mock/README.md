# Offline cost critic probe（mock，2 seeds）

**CPU；30k transitions；检验 offline safe RL 的前置条件：cost-to-go 是否可学、cost 标签是否有覆盖。**  
不是 COptiDICE/PDCA 实现；只训练 cost/reward critic，不做策略。

## 1. 设计

- mock IVFC 10 维/3 维；`cost = |lateral| > 1.0`（env `info["cost"]`）。
- 两种数据：
  - `residual`：strong base + 随机 residual（和之前 uncertainty probe 同分布）；
  - `mixed`：每 3 个 episode 轮换 strong+noise / weak+noise / random action，专门制造 cost 事件。
- 每个 episode 从后往前算 discounted to-go：`G_t = c_t + γ G_{t+1}`，γ=.99；reward-to-go 作为对照。
- 最后 40 个 episode 做 holdout；MLP 256–256–256，40 epochs，batch 256，lr 1e-3。
- 指标：标准化 MSE / R²、Pearson/Spearman、按预测 top/bottom decile 的实际 cost-to-go。

## 2. 运行

```bash
cd experiments/rl_algorithms/offline_cost_critic_mock

# residual-only（无 cost 事件）
CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 \
  ../../../envs/rl_smoke/bin/python run.py

# mixed failure data（2 seeds）
CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 DATA_MODE=mixed \
  ../../../envs/rl_smoke/bin/python run.py > run_mixed.log 2>&1
CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 DATA_MODE=mixed SEED=1 \
  ../../../envs/rl_smoke/bin/python run.py > run_mixed_seed1.log 2>&1
```

日志：`run.log`、`run_mixed.log`、`run_mixed_seed1.log`。

## 3. 结果

### residual-only（无 cost 事件）

| 目标 | cost step rate | cost-to-go 正样本率 | R² | Pearson | Spearman |
|---|---:|---:|---:|---:|---:|
| cost | **0.0000** | **0.0000** | 负（全 0，方差 0） | 0 | 0 |
| reward | — | — | 0.950 | 0.976 | 0.975 |

- 30k transitions / 187 episodes 里 **没有一次 `|lateral|>1.0`**；cost-to-go 全 0。
- 不是 critic 架构问题，而是**数据没有 cost 覆盖**；cost critic 无法训练/评估。
- reward-to-go 正常可学，说明数据和训练链路没问题。

### mixed failure data（2 seeds）

| seed | n | cost step rate | cost-to-go 正样本率 | cost R² | cost Pearson | cost Spearman | cost top/bottom |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 22,881 | **0.1286** | 0.410 | 0.566 | 0.767 | 0.735 | 12.8× |
| 1 | 22,694 | **0.1341** | 0.412 | 0.651 | 0.859 | 0.827 | 46.1× |

- reward 对照：R² 0.927/0.937、Spearman 0.966/0.967。
- 有 failure 数据后，cost-to-go 明显可学；top decile 的实际 cost-to-go 远高于 bottom decile。
- 但 mixed 数据包含 random/weak 策略，分布与专家不同；**不能直接代表 r16 专家数据的 cost 覆盖**。

## 4. 结论

1. **cost 标签覆盖是 offline safe RL 的第一瓶颈**：residual-only 数据 0% cost step/cost-to-go，cost critic 退化。
2. 有 failure/random 数据后，cost-to-go 可学（R² .57–.65、Spearman .74–.83），但分布偏移明显。
3. 对 r16：先做 cost 标签审计（正样本率/覆盖/阈值），再谈 COptiDICE；不要用纯专家轨迹直接训 cost critic。
4. 若补数据：优先 off-road/碰撞/急刹/红灯 failure episodes，而不是只加随机动作；随机动作会改变状态分布。
5. 这是 supervised critic probe，不是 COptiDICE/PDCA；不能据此判断约束策略收益。

## 5. 坑

1. cost 是稀疏二值事件；residual-only 30k 都没有触发，说明“专家+小噪声”不会覆盖 failure。
2. cost-to-go 全 0 时 R² 会变成大负数（除零/零方差），不要把它当“模型很差”。
3. top/bottom 比值对负值/零值敏感；本实验只看 cost，reward 的比值没有意义。
4. mixed 数据 cost step 13%、cost-to-go 正样本 41%，是人为制造的高失败率，不代表真实 r16；真实数据可能 <1%。
5. 只做 one-step 数据上的 supervised to-go；没有 Q bootstrap、没有策略优化。
6. 2 seeds 仅用于稳定性检查；不是 benchmark。

## 6. 下一步

- 若继续 offline safe：先在 mock 上做 cost budget 扫 + cost critic holdout，再试 COptiDICE-lite。
- 若回到 r16：先构造 cost 标签并审计正样本率/覆盖；没有 failure 数据就继续 online cost critic + shield。
- 仍 CPU-only，不接 CARLA。
