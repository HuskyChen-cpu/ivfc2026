# FQL：Flow Q-Learning（离线 RL，2025）

## 1. 元信息

- 论文：**Flow Q-Learning**，Seohong Park, Qiyang Li, Sergey Levine，**ICML 2025**。
- arXiv：**2502.02538**（v1 2025-02-04；v2 2025-05-25）。
- 项目页：https://seohong.me/projects/fql/
- 官方代码：https://github.com/seohongpark/fql （MIT；**JAX**；`master`；主实现 `agents/fql.py`）。
- 依赖：Python 3.9+ / JAX >= 0.4.26 / `ogbench==1.1.0` / `gymnasium==0.29.1`；D4RL 需 MuJoCo 2.1.0。

## 2. 解决什么问题

离线 RL 的数据行为分布可能是多峰的，高斯策略表达力不足；flow/diffusion 策略能建模复杂动作分布，但直接用 Q 梯度“引导”迭代生成过程需要 **BPTT through ODE/SDE**，不稳定且昂贵。FQL 把“行为建模”和“价值最大化”拆开：

1. **BC flow policy** `mu_theta(s,z)`：只用 flow matching/BC 训练，不接 Q 梯度；
2. **one-step policy** `mu_omega(s,z)`：学习从噪声 `z` 直接到 flow 输出动作，同时最大化 Q；
3. 部署 one-step policy，推理不需要迭代 flow steps。

## 3. 损失/算法

记 `x0 ~ N(0,I)`、`x1=a ~ D`、`t~U[0,1]`、`xt=(1-t)x0+t x1`：

```text
L_flow    = || v_theta(s, xt, t) - (x1 - x0) ||^2
L_distill = || mu_omega(s, z) - flow_euler(s, z) ||^2
L_actor   = L_flow + alpha * L_distill - Q_phi(s, mu_omega(s,z))
L_critic  = (Q_phi(s,a) - (r + gamma * Q_target(s', mu_omega(s',z'))))^2
```

- flow target 用当前 BC flow 的 Euler 积分，**detach**（不回传 BPTT）；
- critic 的 next action 用 one-step policy；
- `alpha` 是最关键超参（BC/distill 强度）；官方建议新任务开 `normalize_q_loss=True` 后从 `[0.03, 0.1, 0.3, 1, 3, 10]` 调；
- `q_agg` 可 `mean`/`min`（clipped double Q 有时略好）；
- 论文指出 distill loss 是 2-Wasserstein 行为正则的上界，和 TD3+BC 的 KL、CQL 的 chi-square 类比；metric-aware 是卖点。
- 官方默认：`flow_steps=10`、`alpha=10`、`tau=0.005`、`lr=3e-4`、batch 256、actor/value hidden 512x4。

### 与常见离线算法对比

| 方法 | 行为正则 | 策略 | 部署推理 |
|---|---|---|---|
| TD3+BC | KL/BC | Gaussian | 1 step |
| CQL | chi-square/保守 Q | Gaussian | 1 step |
| Diffusion-QL/Consistency-AC | diffusion/consistency + BPTT 或蒸馏 | diffusion | 多步/少步 |
| **FQL** | **Wasserstein（distill from flow）** | **one-step** | **1 step** |

## 4. 论文证据

- 73 个 OGBench + D4RL 任务（state/pixel；locomotion/manipulation/antmaze/adroit）。
- 论文报告 FQL 在多数任务 best/near-best；强于 Gaussian（IQL/ReBRAC）和 diffusion（IDQL/SRPO/CAC）基线；尤其多峰 manipulation。
- 8 seeds（state）、4 seeds（pixel）；offline-to-online 直接微调，常优于 Cal-QL/RLPD。
- 重要 caveat：**alpha 需要按环境/数据次优程度调**；论文的强结果不是一套超参通吃。

## 5. 对 IVFC 的适用性

**潜在优点**

- residual 动作是 3 维连续控制，可能多峰（刹车/转向/滑行）；flow 策略表达力比 Gaussian 强。
- one-step 推理适合 10Hz 闭环；不需要多步 diffusion/flow 采样。
- 若以后有 r16 transitions + reward/cost，FQL 可作为 IQL/CQL/ReBRAC 之外的离线候选，尤其多峰 residual。
- 可直接 offline-to-online 微调，和 Cal-QL/RLPD 路线可比较。

**当前阻塞/风险**

1. **r16 没有可靠 reward/collision/cost 标签**；FQL 是离线 RL，不是纯 BC，不能直接训。
2. 官方实现是 **JAX + OGBench**，不是 d3rlpy/CORL；接入 IVFC 需要 PyTorch/JAX 适配或重实现。
3. `alpha` 需按数据调；r16 数据少/覆盖窄时，distill 与 Q 的平衡可能很脆。
4. 没有 CARLA/实车验证；OGBench/D4RL 的强结果不能直接外推。
5. flow 策略的推理虽 one-step，但训练仍需 flow 网络 + one-step + critic，显存/调参比 Gaussian 高。

**结论**：FQL 是值得跟踪的 **P2/P3 离线候选**，不是第一版默认。第一版仍 IQL/CQL/Cal-QL/ReBRAC；等 r16 有 reward/cost 和稳定 transitions 后，先做 FQL-PyTorch loss/小数据 smoke，再与 ReBRAC/CQL 对比。

## 6. 本地 CPU loss smoke

`experiments/rl_algorithms/fql_loss_smoke/`：PyTorch 随机 tensor（10 维 obs、3 维 action、batch 256、200 updates），实现上述 flow/distill/Q/critic loss；**不是官方 JAX 代码，也不是性能评估**。

结果（200 updates，CPU，0.73 s）：

- flow loss 1.447→1.229；
- distill loss 0.534→**0.00621**；
- Q mean -0.010→**0.803**；
- critic loss 0.00986→0.2597；
- 全部 finite，action shape `(256,3)`，`flow_steps=10`。

只证明 loss 结构/链路可跑通；不能说明 FQL 在 IVFC 上有效。

### 多峰 contextual bandit（3 seeds）

`experiments/rl_algorithms/fql_multimodal_smoke/`：10 维状态、3 维动作，数据 50% good mode / 50% bad mode；奖励只奖励靠近 good mode。2,000 steps、batch 256、flow_steps=10：

| 方法 | step | good-mode success | MSE to good | Q Spearman |
|---|---:|---:|---:|---:|
| BC flow | 500 | 0.496 | 0.978 | — |
| FQL alpha=1 | 500 | 0.501 | 3.569 | ~0.01 |
| FQL alpha=1 | 2000 | 0.507 | 3.570 | ~0.14 |
| **FQL alpha=10** | **500** | **0.730** | **0.601** | **0.909** |
| FQL alpha=10 | 1000 | 0.708 | 0.534 | 0.538 |
| FQL alpha=10 | 2000 | 0.607 | 1.524 | 0.191 |

- alpha=10 在 500 步把 good-mode 从 ~0.50 提到 ~0.73，Q Spearman .91；继续训练 Q 漂移/爆炸（训练 q ~0.75→13.8），2000 步退化到 0.61/.19。
- alpha=1 几乎不 shift，Q 爆炸更严重（训练 q 141→5597）。
- 结论：FQL 的 one-step Q 抽取在 toy 多峰数据上有效，但 **alpha 关键、早停/Q 约束必要**；不是 r16/CARLA 结果。

## 7. 参考

- 论文：https://arxiv.org/abs/2502.02538
- 项目页：https://seohong.me/projects/fql/
- 代码：https://github.com/seohongpark/fql
- 官方 loss：`agents/fql.py` 的 `critic_loss` / `actor_loss` / `compute_flow_actions`
- 相关：TD3+BC（arXiv:2106.06860）、CQL（arXiv:2006.04779）、Diffusion-QL、Consistency-AC、IFQL/IDQL（rejection sampling）
