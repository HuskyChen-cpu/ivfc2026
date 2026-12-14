# Q-chunking：Reinforcement Learning with Action Chunking（2025，NeurIPS）

## 1. 元信息

- 论文：**Reinforcement Learning with Action Chunking**（方法名 **Q-chunking / QC**），Qiyang Li, Zhiyuan Zhou, Sergey Levine（UC Berkeley），**NeurIPS 2025**。
- arXiv：**2507.07969**（v1 2025-07-10；v4 2026-05-11）。
- 项目页：https://colinqiyangli.github.io/qc/
- 官方代码：https://github.com/ColinQiyangLi/qc （**MIT**；JAX 0.6.0 / Flax / gymnasium 1.1.1，基于 FQL 代码基础设施；本线只读论文/README，**未安装运行**）。
- 定位：**offline-to-online RL**，长时程、稀疏奖励机器人操作（OGBench + robomimic）；不是 driving，不是安全约束 RL，不是 IVFC 现成方案。

## 2. 解决什么问题

Offline-to-online RL 的痛点：

1. **探索**：从 offline 数据预训练后，在线阶段如何探索出能覆盖新状态的行为；
2. **价值回传慢 / n-step 偏差**：1-step TD 回传慢；朴素 n-step return 用数据动作的 n 步奖励和 1-step Q 备份，off-policy 时目标有偏。

Q-chunking 的核心：**直接把 RL 跑在“动作块（action chunk）”空间**，让策略和 critic 都以 h 步动作序列为单位：

- 策略 `π_ψ(a_t, ..., a_{t+h-1} | s_t)` 一次输出 h 个动作，在线交互时**开环执行**这 h 个动作，每 h 步重采样一次；
- critic `Q_θ(s_t, a_{t:t+h})` 输入状态 + 整个动作块，估计“执行完这 h 步动作”的价值。

两个收益：

1. **价值回传加速且无 off-policy 偏差**：critic 吃到具体动作块，h 步 TD 备份和 n-step return 一样每次回传 h 步，但 Q 条件在**产生这段奖励的同一动作块**上，避免了 n-step return 中“奖励来自旧策略动作、bootstrap 却用新策略单步动作”的偏差（论文 Appendix A Prop A.1）；
2. **时间一致的行为约束 → 更好的探索**：在动作块空间对行为分布做约束，策略学到的是“连贯的技能片段”，而不是逐步跳变的动作；论文用 end-effector 轨迹的 temporal coherency 指标和早期状态覆盖验证。

## 3. 算法/损失

### 3.1 动作块 TD 损失

记 `a_{t:t+h} = [a_t, ..., a_{t+h-1}]`，`R^h_t = Σ_{t'=0}^{h-1} γ^{t'} r_{t+t'}`：

```text
L(θ) = E_w [ ( Q_θ(s_t, a_{t:t+h})
               - R^h_t
               - γ^h Q_target(s_{t+h}, a_{t+h:t+2h}) )² ]
```

其中下一步动作块 `a_{t+h:t+2h} ~ π(· | s_{t+h})`，用 target critic 和 target actor（论文用 K 个 Q 的均值/ensemble）。这就是把 FQL/FQL-n 的 1-step/n-step 备份换成 **chunk 动作空间上的 TD**。`h=1` 退化为 FQL。

### 3.2 行为约束：QC 与 QC-FQL

**QC（implicit KL via best-of-N）**

- 用 flow matching 学行为策略 `f_ξ(a_chunk | s)`（只做 BC，不接 Q 梯度）；
- 不单独参数化 actor：每个决策时刻从 `f_ξ` 采样 N 个 chunk，选 `Q(s, a_chunk)` 最大的一个执行；
- 该 best-of-N 选择满足 KL 上界 `D_KL(a* ‖ f_ξ) ≤ log N - (N-1)/N`，用 N 控制行为约束强度；
- 优点：只有一个 critic loss + flow BC loss，无 actor；缺点：训练/推理要采样 N 个 chunk（offline 训练 N=32 时明显慢；online 约比基线贵 50%）。

**QC-FQL（explicit W2 via distillation，FQL 的 chunk 版）**

- 三个网络：flow 行为策略 `f_ξ(s, m, u) -> velocity`（动作块维 `A·h`）；one-step noise-conditioned 策略 `μ_ψ(s, z) -> chunk`；chunk critic `Q_θ(s, a_chunk)`（K 个 ensemble）；
- **flow BC loss**：在 chunk 空间做 flow matching；
- **actor loss**：`-Q_θ(s_t, μ_ψ(s_t, z)) + α · || μ_ψ(s_t, z) - FlowODE_Euler(s_t, z, f_ξ, T) ||²`，flow target **detach**，不 BPTT；
- **critic loss**：chunk TD（式 20）；
- actor 与 critic 都直接吃 `A·h` 维 chunk；部署也是 one-step `μ_ψ`，无迭代采样；
- **α 比 FQL h=1 大很多**：OGBench 用 FQL 默认 α 附近 `{α/3, α, 3α}` 调；robomimic 扫 `{100, 1000, 10000}`。

**Gaussian 策略不行**：论文 Figure 2 用 RLPD-AC（chunk + Gaussian + BC）在 cube 任务上明显塌缩；chunk 空间需要 flow/diffusion 这类表达力足够的策略来捕捉多峰/时序相关的动作块。

### 3.3 其他实现要点

- 默认 **h=5**（便宜且普遍不错）；默认 **K=2** critic ensemble；UTD=5 对 QC 无提升。
- chunk 长度消融（cube-triple，5 seeds）：`h ∈ {1,5,10,25,50}`，到 **h=10** 左右最好，h=25 早期快但最终下降，h=50 完全失败——chunk 过长损失反馈/反应性；具体最优依赖任务。
- K=10 critic 在 cube-triple-task3 上对 QC/BFN 都更好，但算力更贵。
- 在线执行：`t mod h == 0` 时采样并输出一个 chunk，然后**开环逐动作执行**；写回 per-step transition，再更新 flow/actor/critic。

## 4. 论文证据

- **环境**：6 个长时程稀疏奖励操作域：
  - OGBench 5 个域 × 5 任务 = 25 任务：scene-sparse、puzzle-3x3-sparse、cube-double、cube-triple、cube-quadruple（大任务用 100M 数据）；
  - robomimic 3 任务：lift/can/square（multi-human 数据）。
- **协议**：先 offline 1M steps，再 online 1M steps（online 每步一次梯度更新）；OGBench 5 seeds、robomimic 5 seeds。
- **OGBench 总体成功（Table 1，offline → online，25 任务汇总，%）**：

| 方法 | offline → online | 类型 |
|---|---|---|
| IQL | 0 → 12 | 1-step Gaussian |
| ReBRAC | 14 → 50 | 1-step Gaussian |
| IFQL | 36 → 47 | 1-step flow (rejection) |
| FQL | 37 → 58 | 1-step flow (distill) |
| FQL-n | 27 → 57 | n-step return，无 chunk |
| QC-IFQL | 39 → 59 | chunk + IFQL |
| **QC-FQL** | **38 → 86** | chunk + FQL W2 |
| QC | 52 → 86 | chunk + best-of-N |
| RLPD / RLPD-AC | 0 → 67 / 0 → 61 | 从零 online（无行为约束） |

- 结论：所有 Q-chunking 变体都优于对应的 1-step 和 n-step-return 对照；困难任务（cube-triple/quadruple）在线提升更大；n-step 基线常早期有效但会 collapse（如 cube-quadruple）。
- 探索分析：QC 早期 end-effector 覆盖更广、停顿更少，temporal coherency 更高。
- robomimic：QC 三任务均强（5 seeds，1M offline + 1M online）；QC-FQL 也强于 FQL/FQL-n（Figure 3/4）。

## 5. 对 IVFC 的适用性

**潜在相关点**

1. IVFC 已经做过 **action chunk 动作头** 的离线模仿实验（chunk head H=10、first-action loss 加权、temporal ensembling）：结论是 first-action MSE 比 per-step 差，per-step 仍是最好 baseline。**Q-chunking 是另一件事**：它不是“为了模仿而输出 chunk”，而是把 critic 和 TD 备份也放到 chunk 空间，主打 h 步价值回传 + 时间一致的探索。不能拿之前 BC chunk head 的负结果直接否定它，也不能拿它的正结果替 IVFC 的 chunk head 翻案。
2. 理论上适合长时程/稀疏奖励任务（红灯、路口、到达目标等事件稀疏的驾驶任务）；h 步 TD 能减少 bootstrap 次数。
3. one-step `μ_ψ` 推理与 FQL 一样是单次前向，比迭代 diffusion 便宜；chunk 输出维度 `A·h` 只是线性增大。

**当前阻塞/风险**

1. **r16 没有可靠 reward/transitions**：Q-chunking 需要 `(s_t, a_chunk, R^h_t, s_{t+h})`，没有 reward 标注无法训练；r16 只有专家轨迹/特征。离线-to-online 还需要可靠模拟器闭环（CARLA/GPU，当前不占）。
2. **开环执行与安全/反应性冲突**：10Hz 下 h=5 是 **0.5 s 开环**；IVFC 的 brake-required 结论是 stop 触发延迟 ≤0.5 s 才稳、且需要 per-step throttle/brake priority 和 shield。若执行 chunk 时遇前车/红灯/停止线，开环可能危险；每步重规划（receding horizon）可恢复反应性，但会改变 chunk 语义/增加开销。
3. **shielding 兼容性**：现有 shield 是 per-step 互斥/速率限制；chunk 里每个动作都要过 shield，被改写后 chunk TD 的“动作块一致性”被破坏，训练/部署要约定重新规划还是继续执行剩余 chunk。
4. **benchmark 不对口**：OGBench/robomimic 是操作任务、离线数据大（1M steps + 100M 数据集），IVFC 的驾驶任务奖励更稠密、动作 3 维、评估看成功率/舒适/安全；Q-chunking 的稀疏奖励优势未必迁移。
5. **官方是 JAX/Flax + OGBench/robomimic 依赖**；d3rlpy/CORL 无实现；IVFC 要用需 PyTorch 复现（FQL + chunk 化 critic/flow/one-step）。
6. **无 cost/约束**：没有 Lagrangian/cost critic/shield；安全仍靠外层。

**结论（优先级 P2/P3）**：Q-chunking 是 **offline-to-online 研究候选**，不是第一版默认。第一版仍：离线 IQL/CQL/Cal-QL/ReBRAC；在线 strong base PPO α=.15，weak base SAC；安全 cost critic + shield。等 r16 有 reward/transitions 和可跑的 mock/CARLA 闭环后，可在 mock 上先做：

- chunked critic / h 步 TD 与 1-step TD 的对照（控制相同 flow 策略）；
- 动作块开环 vs 每步重规划 + shield 的延迟/反应性/舒适权衡；
- 再看是否值得接 CARLA。

## 6. 与 FQL / IVFC 已有工作的关系

- **Q-chunking = FQL 的动作块扩展**：`h=1` 即 FQL；`QC-FQL` 的 actor 是 chunk 版 FQL（flow + one-step distill + Q），critic 改为 chunk TD。
- **FQL 本地结果**：随机 tensor loss smoke + 多峰 bandit smoke（alpha=10 500 步 0.73/Q Spearman .91，2000 步因 Q 漂移退化到 .61/.19）；加官方 `normalize_q_loss` 后 Q 不再爆炸，2000 步 success .657 / Spearman .761，但早期更慢、峰值在 1500 左右（详见 `fql_survey.md`、`fql_qnorm_smoke/README.md`）。这些都只是 toy，不能外推 r16/CARLA。
- **IVFC chunk head 旧结果**：BC chunk head H=10 first-action MSE .000463→.000800；first-action loss 加权 λ=5 仅 .000763；temporal ensembling .000246 vs per-step .000204。结论仍是 per-step 动作头第一版不换 chunk；Q-chunking 的 chunk 是 RL 的“价值备份/探索单位”，若要试，先单独验证 critic/chunk TD 收益，不要和 BC 动作头混为一谈。
- **直接后续 DQC（Decoupled Q-Chunking，arXiv:2512.10926）**：把 critic chunk h 与 policy chunk ha 解耦（如 h=25, ha=1/5），用 expectile 蒸馏 partial critic + best-of-N 抽取，避免 Q-chunking 长 chunk 开环执行的反应性/学习难题；6 个最难 OGBench GCRL 任务上 DQC 成功率 98/92/34/92/96/83（SHARSA 83/64/34/19/1/64；QC 20/35/0/48/20/28）。对 IVFC 的 per-step shield 更贴合，但同样受 r16 reward/transitions/cost 阻塞，仍 P2/P3；详见 `decoupled_q_chunking_survey.md`。

## 7. 参考

- 论文：https://arxiv.org/abs/2507.07969
- 项目页：https://colinqiyangli.github.io/qc/
- 代码：https://github.com/ColinQiyangLi/qc
- 相关：FQL（arXiv:2502.02538）、IFQL/IDQL（rejection sampling）、RLPD、ReBRAC、IQL、OGBench、robomimic
