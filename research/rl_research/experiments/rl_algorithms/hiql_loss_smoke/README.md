# HIQL loss smoke（随机 tensor，CPU）

**不是官方 JAX 实现，不是 OGBench/IVFC 性能评估。** 只验证 HIQL（arXiv:2307.11949v4）的三段 loss/更新链路可跑通：action-free goal-conditioned IQL value、high-level AWR（state as action 子目标）、low-level AWR（动作）。

## 1. 设计

- 随机 tensor：obs 10 维、action 3 维、goal 10 维、subgoal 10 维；batch 256；hidden 128；200 updates；lr 3e-4；CPU。
- 简化：不做 optional goal-representation bottleneck（对应论文 state-based 的 `HIQL (w/o repr.)` 形态，直接 `V(s,g)` MLP 输入 concat）。
- 三个 loss/模块：
  1. **Action-free IQL value**（目标网络 EMA τ=.005，γ=.99，expectile τ=.7）：
     `L_V = E[ L_τ²( r(s,g) + γ V_target(s', g) - V(s, g) ) ]`，随机 toy reward `r ~ U[-1,0]`（模拟 goal-cost 形状）；
  2. **High-level AWR**（state as action，子目标 Gaussian 10 维）：
     `A_h = detach(V_target(s_sub,g) - V_target(s,g))`，`w_h = exp(clip(β·A_h,-5,5))`（β=1，再除以 batch 均值稳定），
     `L_h = - w_h · log π_h(s_sub | s, g)`；
  3. **Low-level AWR**（动作 Gaussian 3 维）：
     `A_l = detach(V_target(s_next,s_sub) - V_target(s,s_sub))`，`w_l = exp(clip(β·A_l,-5,5))` 归一化，
     `L_l = - w_l · log π_l(a | s, s_sub)`。
- 总 loss = `L_V + L_h + L_l`，联合 Adam 更新；value 公式不含动作（action-free）；high/low 都从同一 value 抽 AWR 权重。

## 2. 运行

```bash
cd /home/husky/IdeaProjects/ivfc2026/research/rl_research/experiments/rl_algorithms/hiql_loss_smoke
CUDA_VISIBLE_DEVICES="" \
  /home/husky/IdeaProjects/ivfc2026_data/envs/rl_research_envs/rl_smoke/bin/python run.py
```

日志：`run.log`。

## 3. 结果

| step | value loss | high AWR | low AWR | mean w_h | v_mean | finite |
|---:|---:|---:|---:|---:|---:|---|
| 1 | 0.09788 | 1.47774 | 1.12811 | 1.000 | -0.0451 | True |
| 50 | 0.03588 | 1.34331 | 0.98257 | 1.000 | -0.4898 | True |
| 100 | 0.03963 | 1.11353 | 0.94692 | 1.000 | -0.5493 | True |
| 200 | 0.04075 | 0.11623 | 0.94437 | 1.000 | -0.7235 | True |

- 全部 finite；subgoal shape `(256,10)`、action shape `(256,3)`；wall **0.54 s**。
- high AWR loss 明显下降、value loss 从 .098 降到 ~.04、low loss 小幅降到 .944；只说明随机 tensor 上 loss 链路可跑。
- 随机数据没有可学习目标/结构，不能说明 HIQL 的策略效果或层次结构优势；不是收敛曲线。

## 4. 不是什么 / 坑

- 不是官方 JAX；没有 goal representation 学习（`φ([g,s])`）、没有目标采样分布（future/random/current）、没有轨迹数据、没有 env rollout、没有 AWR 温度/子目标步长 k 调参。
- 本 smoke 的 high/low 用 Gaussian 策略；论文连续控制还涉及确定性/高斯细节与网络架构（LayerNorm 等），不完全等价。
- AWR 权重在本 smoke 里除以 batch 均值（论文是 `exp(β·A)`；不归一化会导致权重尺度随 batch 波动）；两者不等价，仅为了数值稳定。
- 没有 r16 数据、没有 CARLA、没有 GPU；不能说明 HIQL 在 IVFC 上有效。

## 5. 下一步

- 在可学习 goal-conditioned toy（例如有噪声 value 的 gridworld，比较 flat GC-IQL vs HIQL 远距离目标成功率）上复现论文的层次鲁棒性；当前只做了 loss smoke。
- 真实 r16 若可获得动作/逆动力学代理，可评估 HIQL 的 **action-free value+high-level** 是否能利用状态-only 轨迹；低层策略仍必须有动作标签，且确定性 dynamics 假设在驾驶中未必成立；仍不接 CARLA。
