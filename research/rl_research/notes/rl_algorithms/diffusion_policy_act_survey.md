# 模仿学习动作头 survey：Diffusion Policy / ACT

更新：2026-12-11  
用途：评估“AutoMoT 的 token/traj 回归头”之外的动作生成方案；不是 RL 算法，也不替代 residual RL。  
范围：只读论文/项目页；没有训练/推理实验。

## 1. 为什么看这两个

IVFC 的 AutoMoT 输出 `decision token + 6×2 traj + 20×2 route`，再由控制器转 throttle/brake/steer。它本质上是**专家轨迹/动作的监督学习**，和机器人模仿学习（imitation learning）的动作头有很多共同点：

- 专家演示可能多模态（左/右/直行、不同速度）；
- 需要动作序列/短 horizon，而不是单步回归；
- 推理必须满足 10–20Hz 的控制预算；
- 离线 SFT 之后仍需要 residual RL 补 reward/安全。

Diffusion Policy 和 ACT 是两条有代表性的“动作序列生成”路线，值得作为 AutoMoT 动作头的备选/对照，而不是直接替换。

## 2. Diffusion Policy

- 论文：Cheng Chi, Zhenjia Xu, Siyuan Feng, Eric Cousineau, Yilun Du, Benjamin Burchfiel, Russ Tedrake, Shuran Song. *Diffusion Policy: Visuomotor Policy Learning via Action Diffusion*. arXiv:2303.04137 (v5, 2024)。
- 链接：https://arxiv.org/abs/2303.04137
- 核心：
  1. 把 visuomotor policy 表示成**条件去噪扩散**：从噪声动作序列逐步 denoise，条件为视觉/状态；
  2. 预测 **action sequence**，配合 **receding horizon control**（只执行前几步，再重新规划）；
  3. 视觉 conditioning + time-series diffusion transformer；
  4. 迭代推理（多步 denoising），不是单次前向。
- 论文结果：12 个任务 / 4 个机器人操作 benchmark，平均比现有方法高 46.9%；强调多模态动作分布、高维动作空间、训练稳定。
- 优点：
  - 天然处理多模态专家数据（不会平均成“中间动作”）；
  - 动作序列+receding horizon，减少 compounding error；
  - 训练稳定，少调参。
- 坑：
  - 推理是迭代去噪，延迟高；10–100 步 denoising 在 10Hz 控制下可能不够；
  - 需要大量演示；对分布外状态仍会失败；
  - 没有 reward/cost，不能替代 RL 的安全/进度优化；
  - CARLA 的 4 帧 RGB + BEV 输入会放大算力/显存。
- IVFC 适配：
  - 可作为 **SFT 动作头备选**：输入 BEV/ego/route，输出未来 10–20 步的 throttle/brake/steer 序列；
  - 先在离线数据上比较 validation action loss / 多模态覆盖，不直接上 CARLA；
  - 推理延迟必须在目标硬件上实测；如果 >100ms，不适合 10Hz 闭环。

## 3. ACT（Action Chunking with Transformers）

- 论文：Tony Z. Zhao, Vikash Kumar, Sergey Levine, Chelsea Finn. *Learning Fine-Grained Bimanual Manipulation with Low-Cost Hardware*. arXiv:2304.13705 (2023)。
- 链接：https://arxiv.org/abs/2304.13705
- 核心：
  1. **Action chunking**：一次预测一段动作序列（chunk），而不是单步；
  2. Transformer 生成动作序列；带 CVAE 风格 latent 以建模演示多模态；
  3. **Temporal ensembling**：相邻 chunk 重叠时做加权平均，减少边界抖动；
  4. 用低成本硬件 + 10 分钟演示，6 个真实任务 80–90% 成功率。
- 优点：
  - 单次前向（比 diffusion 迭代快），更适合高频控制；
  - action chunk 减少 compounding error；
  - temporal ensembling 改善 chunk 边界平滑；
  - 代码/数据生态成熟（ACT/ALOHA）。
- 坑：
  - 仍是模仿学习，没有 reward/cost；
  - chunk 长度、temporal ensembling 权重需要调；
  - 多模态建模不如 diffusion 灵活；
  - 对分布外恢复能力有限。
- IVFC 适配：
  - 可能比 Diffusion Policy 更适合 10Hz 闭环：一次前向输出 10–20 步控制；
  - 可直接复用 r16 专家轨迹做离线 SFT 对照；
  - 输出 chunk 需要和控制器/速率限制/SafetyMonitor 对齐，避免 chunk 边界跳变；
  - 仍建议在 ACT/AutoMoT base 上做 residual RL，而不是端到端 RL。

## 4. 和 AutoMoT / residual RL 的关系

| 方案 | 输出 | 推理 | 训练信号 | 适合 IVFC 的角色 |
|---|---|---|---|---|
| AutoMoT（当前） | token + traj + route | 单次/自回归 | SFT/GRPO | 现有 base，先冻结 |
| Diffusion Policy | 动作序列 | 多步去噪，慢 | 演示 | 离线动作头备选；需测延迟 |
| ACT | 动作 chunk | 单次前向，较快 | 演示 | 更现实的 SFT 动作头备选 |
| Residual SAC/PPO | 3 维修正 | 单次前向 | reward/cost | 在冻结 base 上做安全/进度优化 |

结论：
- Diffusion/ACT 解决的是**动作分布建模/多模态**，不是 reward 优化；
- IVFC 第一版不需要换动作头；如果 SFT base 在多模态路口/遮挡场景表现差，再考虑 ACT-style chunking；
- 无论用哪种 base，residual RL + SafetyMonitor 仍是补 reward/安全的现实路线；
- 不要在 CARLA 闭环里直接上 diffusion，先做离线 action loss/延迟对比。

## 5. 最小验证建议（CPU/离线）

1. 用 r16 专家轨迹构造 action chunk 数据（例如 10 步）；
2. 在 CPU 上训练小 MLP/Transformer 的 ACT-style chunk head，比较 val action MSE 与 AutoMoT 回归头；
3. 测单次前向延迟（CPU/目标 GPU），确认 10Hz 预算；
4. 如果多模态明显（同一状态专家动作分叉），再试 tiny diffusion head（10 步 denoising）并测延迟；
5. 仍不接 CARLA、不占 GPU；真实闭环前必须做 SafetyMonitor 包装。
6. **已做玩具 CPU smoke**（`experiments/rl_algorithms/r16_chunk_head_smoke/`）：H=10、MLP，per-step first MSE .000463 vs chunk .000800（更差），chunk all .000389；每动作延迟 .028→.003 ms（约 10×，但只是玩具 MLP）。说明 chunk 吞吐优势成立，first-action 精度需要 loss/ensembling 修。
7. **first-action loss 加权已试**（`experiments/rl_algorithms/r16_chunk_loss_smoke/`）：λ=0/5/20/100 的 chunk first MSE 为 .000944/.000763/.000823/.000865；λ=5 最好，但仍差于 per-step .000463。简单加权不够，下一步需要 temporal ensembling + Transformer/CVAE（ACT-lite）。
8. **temporal ensembling 已试**（`experiments/rl_algorithms/r16_chunk_ensemble_smoke/`，3 seeds）：per-step mean .000204；receding .000239（范围 .000092–.000485）；ensemble decay=.5 .000246（范围 .000203–.000305）；open-loop .000367。ensembling 让 chunk 更稳，但仍不如 per-step；open-loop 误差累积最差。

## 6. 结论

- Diffusion Policy 和 ACT 都是“动作序列生成”的强基线，但都属于模仿学习，不是 RL；
- 对 IVFC，ACT-style action chunking 比 diffusion 更符合 10Hz 推理预算，值得作为 SFT 动作头备选；但玩具 MLP 的 first-action MSE 反而变差，first-action loss 加权也只能到 .000763（仍差于 per-step .000463），temporal ensembling 3-seed mean .000246 仍不如 per-step .000204；需要 ACT-lite（Transformer+CVAE）；
- 当前优先级仍低于“真实 r16 离线 Q + checkpoint”和“residual RL 安全约束”；
- 不把论文的机器人操作成功率外推到 CARLA/IVFC。
- 轨迹级生成/规划（Trajectory Transformer / Diffuser / Decision Diffuser）另见 `trajectory_generation_survey.md`；它们不是 10Hz policy，当前只做 tiny CPU 重建/延迟探针。
