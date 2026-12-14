# ReBRAC / TD7 survey（简版）

快照：2026-12-12。只读文献 + 一个 r16-like 合成离线 CPU smoke；不接 CARLA、不占 GPU。  
目标：在 IQL/CQL/Cal-QL/TD3+BC 之外，补充两个较新的离线算法参考。

## 1. ReBRAC

- 论文：*Revisiting the Minimalist Approach to Offline Reinforcement Learning*，arXiv:2305.09836，NeurIPS 2023。
- 代码：https://github.com/tinkoff-ai/ReBRAC ；d3rlpy 2.8.1 已内置 `ReBRAC`。
- 做法：在 TD3+BC 上加一组“最小改动”：
  - 更深网络（3 层）+ LayerNorm；
  - 更大 batch（论文 1024）；
  - 更大 discount（.999）；
  - actor/critic 的 BC 惩罚解耦（`actor_beta` / `critic_beta`）；
  - target smoothing / delayed actor update。
- 优点：无 ensemble、结构简单；D4RL 上强。
- 风险：对 batch/lr/β 敏感；小数据上默认 `actor_beta=.001` 可能被 Q 项主导，actor 塌缩。

## 2. TD7

- 论文：*For SALE: State-Action Representation Learning for Deep Reinforcement Learning*，Fujimoto et al.，arXiv:2306.02451，NeurIPS 2023。
- 代码：https://github.com/sfujim/TD7 。
- 做法：TD7 = TD3 + 4 additions：SALE（state-action learned embedding）、policy checkpoints、LAP（Loss-Adjusted Prioritized replay）、离线 BC 项；同时做 online/offline。
- 结果：论文报告相对 TD3 平均提升 276.7%（300k steps）/50.7%（5M）；ablation 里 SALE 贡献最大，LAP/checkpoints 次之。
- 优点：在线/离线都强；对低维状态也有收益；不需要大 ensemble/额外 update。
- 风险：实现/调参复杂；d3rlpy 2.8.1 和 CORL 都没有 TD7；官方代码依赖较重；本项目未做 smoke，不能报性能。
- IVFC：第一版仍 IQL/CQL/Cal-QL/ReBRAC；若 r16 低维特征的 Q 排序/泛化不足，再试 SALE encoder + TD3+BC/BC 正则，不直接上完整 TD7。

## 3. r16-like 合成离线 smoke：ReBRAC

目录：`experiments/rl_algorithms/r16_rebrac_smoke/`

- 数据/划分完全复用 `r16_offline_val_smoke`：16 train / 4 val cases，944 / 236 transitions，53 维 state、3 维 action。
- 配置：3 层 256 + LayerNorm，batch 256，γ=.999，lr 1e-3，`critic_beta=.01`，`update_actor_interval=2`。
- 2 seeds；2k/5k 步；指标是 action MSE/MAE（proxy，不是闭环）。

| actor_beta | seed | 2k val MSE | 5k val MSE |
|---:|---:|---:|---:|
| .001（默认） | 0 | .36929 | .92259 |
| .001（默认） | 1 | .73860 | .73860 |
| .1 | 0 | **.00026** | .01285 |
| .1 | 1 | .02491 | .01133 |
| 1.0 | 0 | .00029 | .00144 |
| 1.0 | 1 | .00077 | **.00026** |

### 3.1 每 500 步验证曲线（Round 73）

目录：`experiments/rl_algorithms/r16_rebrac_curve/`；2 seeds，5k 步：

| β | 500 | 1000 | 1500 | 2000 | 2500 | 3000 | 3500 | 4000 | 4500 | 5000 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1.0 mean | .000725 | .000443 | .000642 | .000531 | **.000249** | .000497 | .000754 | **.000305** | .000522 | .000851 |
| 0.1 mean | .002459 | .005308 | .013873 | .012585 | .004949 | .003208 | **.002031** | .003069 | .007472 | .012091 |

- β=1.0 的 seed0 best .000191 @ 4000，seed1 best .000169 @ 3500；5k 不是最佳但仍在 .00085。
- β=.1 的 seed0 best .000239 @ 2500，seed1 best .002759 @ 500；5k 漂到 .0121，不能固定 5k。
- 结论：**必须每 500–1000 步验证/早停**；β=1.0 更稳，best mean 在 2.5k/4k。

对照（同数据/划分）：

| 算法 | 2k val MSE | 5k val MSE |
|---|---:|---:|
| IQL | .00022 | .38248 |
| TD3+BC | .01413 | .33120 |
| CQL | .00208 | .00054 |
| Cal-QL | .01030 | .00104 |

- 默认 `actor_beta=.001` 在 944 条小数据上塌缩/不拟合（val .37–.92）；不要直接用默认。
- `actor_beta=.1` 的 seed0 2k 很好（.00026），但 5k 漂到 .01285；seed1 2k 已 .02491。
- `actor_beta=1.0` 最稳：2k .00029/.00077，5k .00144/.00026；与 CQL/Cal-QL 同量级，优于 TD3+BC 5k。
- 2k/5k 的 best 因 seed/β 而异；每 500 步曲线显示 β=1.0 best mean 在 2.5k/4k；必须每 500–1000 步验证/早停，不能固定 5k。
- 预测/history 全部 finite；但只是 action MSE proxy，无闭环/安全结论。

### 3.2 Expert mock 闭环：ReBRAC 离线 → 在线（Round 74）

目录：`experiments/rl_algorithms/rebrac_o2o_expert_mock/`

- 数据：strong PPO 专家 `expert_seed0/1.npz`（5,123/5,135 transitions，10 维 obs、3 维 residual action）。
- ReBRAC：3×256 + LayerNorm，batch 256，γ=.999，lr 1e-3，β=1.0；离线 5k。
- 在线：从离线权重 `fit_online` 5k，保留离线 buffer，`NormalNoise(.1)`。
- 评估：10 episodes，确定性策略，同 mock env。

| seed | offline 5k | offline→online 5k |
|---|---:|---:|
| 0 | 93.6 | 93.4 |
| 1 | 93.4 | 93.0 |
| mean | **93.5** | **93.2** |

对照同一专家数据：BC 93.3、Cal-QL 离线 91.8/在线 92.9、PPO 93.6。

- ReBRAC 离线 93.5，与 BC/PPO 同量级，高于 Cal-QL 离线。
- 在线 5k 反而略降（-0.3），没有看到 fine-tune 收益；可能因为专家数据已接近最优、在线探索/更新扰动策略。
- 所有评估 arrival 10/10、off-road 0；仍只是 mock，不是 CARLA。

**Online 曲线（每 1k 评估，2 seeds mean）**：offline 93.5 → 1k 93.5 → 2k 93.3 → 3k 93.35 → 4k 93.3 → 5k 93.15。1k 中性，2k+ 无收益；专家数据上优先保留离线策略，若必须 online 只在 1k 内小步验证。

**Offline checkpoint 曲线（每 1k 评估，2 seeds mean）**：β=.1 为 93.65/93.5/93.25/92.7/92.75（1k–5k），β=1.0 为 93.5/93.45/93.45/93.35/93.4。**5k 不是最佳**，1k/2k 更好；β=.1 早期高但 seed1 下降明显，β=1.0 更稳。必须保存 best checkpoint，而不是最后一个。

## 4. 对 IVFC 的建议

1. **ReBRAC 可作为 CQL/Cal-QL 之后的离线 baseline**：专家 mock 上离线 93.5，与 BC/PPO 同量级；但必须先扫 `actor_beta`（至少 .1/1.0），不能直接用默认 .001。
2. **小数据要早停**：ReBRAC 2k 可能最好，5k 漂移；expert mock 离线 1k/2k 更好（β=1.0 93.5/93.45，5k 93.4），online 1k 持平、2k+ 降到 93.3 以下。不要默认 fine-tune 会涨；优先保存离线 best checkpoint。
3. **TD7 只作参考**：d3rlpy 无实现，复现/调参成本高；r16 真实数据到位前不投入。
4. **继续用 BC 作强 baseline**：专家数据上 BC 93.3，ReBRAC 的离线 action MSE 不能直接说明闭环更好。
5. **真实 r16**：先做数据/特征一致性、按 case 划分、每 500–1000 步 checkpoint；当前结果不能外推。

## 5. 下一步

- 用 r16 真实数据跑 ReBRAC β 扫描 + case-level val/早停；
- expert mock 上离线已 93.5，在线 5k 略降；下一步扫 online 步数/学习率/离线在线比例，不要默认 fine-tune 涨；
- 对比 IQL/CQL/Cal-QL/BC 的闭环候选重排；
- TD7 暂不实现，除非需要 online+offline 统一算法；
- 仍 CPU-only，不接 CARLA。
