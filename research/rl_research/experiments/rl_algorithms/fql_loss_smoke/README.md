# FQL loss smoke（随机 tensor，CPU）

**不是官方 JAX 实现，也不是 RL 性能评估。** 只验证 FQL 的 flow matching / one-step distillation / Q / critic loss 结构可跑通。

## 1. 设计

- 随机 obs `(256,10)`、action `(256,3)`；action 为 `tanh(N(0,1))`。
- `FlowField(s, x_t, t) -> velocity`；
- `OneStep(s, z) -> action`（tanh）；
- 2-head `Critic(s,a)` + target critic（tau=.005）；
- flow loss：`||v(s,x_t,t) - (a - x0)||²`，`x_t=(1-t)x0+t a`；
- distill：`||mu_omega(s,z) - Euler(flow,s,z)||²`，Euler 10 步，target detach；
- actor：`flow_loss + alpha * distill_loss - Q(s, mu_omega(s,z))`，alpha=10；
- critic：`(Q(s,a) - (r + gamma * Q_target(s', mu_omega(s',z'))))²`，gamma=.99；
- 200 updates，Adam 3e-4，batch 256；全程 CPU。

## 2. 运行

```bash
cd experiments/rl_algorithms/fql_loss_smoke
CUDA_VISIBLE_DEVICES="" ../../../envs/rl_smoke/bin/python run.py
```

日志：`run.log`。

## 3. 结果

| step | flow | distill | Q mean | critic |
|---:|---:|---:|---:|---:|
| 1 | 1.447 | 0.534 | -0.010 | 0.00986 |
| 50 | 1.389 | 0.182 | 0.458 | 0.1976 |
| 100 | 1.204 | 0.0213 | 0.595 | 0.2206 |
| 200 | 1.229 | **0.00621** | **0.803** | 0.2597 |

- 全部 finite；action shape `(256,3)`；flow_steps=10；wall 0.73 s。
- distill 明显下降、Q 上升，说明 one-step 蒸馏和 Q loss 链路可跑。
- flow loss 只轻微下降/波动，随机 tensor 上没有收敛意义；critic loss 上升也是随机 target/分布变化，不作性能判断。

## 4. 不是什么

- 不是官方 JAX 实现；没有用 OGBench/D4RL，没有环境 rollout。
- 不是 FQL 性能结果；不能说明 FQL 优于 IQL/CQL/ReBRAC。
- 没有 r16 数据、没有 CARLA、没有 GPU。

## 5. 坑 / 注意

1. 官方 FQL 是 **JAX**（`agents/fql.py`），本 smoke 是 PyTorch 公式复现；接口/数值不完全等价。
2. flow target 必须 **detach**，否则会引入 BPTT/额外梯度；这是 FQL 的核心。
3. `alpha` 很关键；本 smoke 固定 10，不代表真实任务最优。
4. 随机 tensor 上 loss 曲线不能当收敛/性能证据。
5. 官方默认 `flow_steps=10`、`normalize_q_loss` 可选；新任务建议开 `normalize_q_loss` 并从 0.03–10 调 alpha。
6. d3rlpy 2.8.1 无 FQL；要接 r16，需要先构造 transitions/reward，再做 PyTorch/JAX 适配。

## 6. 下一步

- 在 r16-like 合成 transitions 上实现 PyTorch FQL（flow + one-step + critic），与 ReBRAC/CQL 同数据对比。
- 先跑 alpha 0.1/1/10、flow_steps 5/10，检查 distillation 与 Q ranking；不要直接上 CARLA。
