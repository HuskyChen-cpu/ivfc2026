# DQC loss smoke（随机 tensor，CPU）

**不是官方 JAX/Flax 实现，不是 OGBench/IVFC 性能评估。** 只验证 Decoupled Q-Chunking（arXiv:2512.10926，`ColinQiyangLi/dqc` `agents/dqc.py`）四个 loss 的结构/梯度链路可跑通。

## 1. 设计

- 随机 obs `(256,10)`、action 3 维；长 critic chunk `h=10`（30 维），短 policy chunk `ha=2`（6 维）。
- 网络：2-head chunk critic（sigmoid）、2-head action critic（sigmoid）+ target action critic（EMA τ=.005）、value network（sigmoid）、短 chunk flow actor；hidden 128。
- 四个 loss（MDP 简化，无 goal conditioning / valid mask）：
  1. **chunk critic**：`target_v = clip(r_h + γ^h · mask · detach(V(s_next)), 0, 1)`，BCE(q_logit, target_v)，h=10，γ=.999；
  2. **action critic（蒸馏）**：`chunk_target = detach(sigmoid(Q_chunk(s, full_chunk))).mean(heads)`；expectile 权重 `w_d = κ_d if target >= q else 1-κ_d`，BCE(q_act_logit, target)，κ_d=.8；
  3. **value（隐式 backup）**：`ex_q = detach(target_action_critic(s, short_chunk))`；quantile 权重 `w_b = κ_b if ex_q >= v else 1-κ_b`，`w_b * |v_logit - logit(ex_q)|`，κ_b=.93；
  4. **flow actor（BC）**：短 chunk 空间 flow matching `||v(s, x_t, t) - (a_short - x0)||²`，无 Q 梯度；best-of-N 抽取只在 eval 用（smoke 不实现）。
- 200 updates、Adam 3e-4、batch 256；CPU。

## 2. 运行

```bash
cd /home/husky/IdeaProjects/ivfc2026/research/rl_research/experiments/rl_algorithms/dqc_loss_smoke
CUDA_VISIBLE_DEVICES="" \
  /home/husky/IdeaProjects/ivfc2026_data/envs/rl_research_envs/rl_smoke/bin/python run.py
```

日志：`run.log`。

## 3. 结果

| step | chunk BCE | distill | value quantile | flow | q_chunk | q_act | v | finite |
|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | 0.69317 | 0.53922 | 0.01376 | 1.46931 | 0.5025 | 0.4727 | 0.5218 | True |
| 50 | 0.69201 | 0.18481 | 0.00206 | 1.32544 | 0.4804 | 0.4933 | 0.4834 | True |
| 100 | 0.69216 | 0.38945 | 0.00122 | 1.24635 | 0.4877 | 0.4855 | 0.4836 | True |
| 200 | 0.69287 | 0.33582 | 0.00091 | 1.25499 | 0.4868 | 0.4876 | 0.4849 | True |

- 全部 finite；short chunk shape `(256,6)`、full chunk shape `(256,30)`；wall **0.50 s**。
- distill 从 .539 降到 .336、value .0138→.00091、flow 1.469→1.255；chunk BCE ~.693（随机高价值目标 ~0.5 附近，属正常）。
- 只是随机 tensor 上的 loss 链路验证；曲线不是收敛/性能证据。

## 4. 不是什么 / 坑

- 不是官方 JAX/Flax；没有 goal-conditioning、goal relabeling、valid mask、target chunk critic、best-of-N 抽取。
- 官方 DQC 的 action loss 还有 value_loss 部分；本 smoke 把它拆成独立 value loss，语义一致但数值不同。
- 官方 `agents/dqc.py` 的 chunk critic / action critic 用 sigmoid+BCE（goal-conditioned 成功概率），不是连续 Q 回归；本地 FQL 的 Q 回归不同。
- 官方配置：batch 4096、hidden 1024×4、1M steps、N=32、κ_d=.8、κ_b=.93；本 smoke 只是 toy 缩小版。
- **没有 r16 数据、没有 CARLA、没有 GPU**；不能说明 DQC 在 IVFC 上有效。

## 5. 下一步

- 在带 reward 的 r16-like 合成 transitions（或带稀疏奖励的 mock env）上实现 PyTorch DQC（含 goal/reward 定义、best-of-N 抽取），对照 1-step TD、FQL、DQC-naïve 与有/无蒸馏 partial critic。
- 重点检查 IVFC 关心的指标：ha=1 vs ha=2/5 的闭环反应性/延迟/停止、per-step shield 干预、舒适性；仍不接 CARLA。
