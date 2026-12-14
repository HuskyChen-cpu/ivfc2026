# Trajectory generation / planning survey：Trajectory Transformer / Diffuser

快照：2026-12-14。只做文献/CPU 设计，不训练、不接 CARLA、不占 GPU。  
目的：补齐“把轨迹当序列/生成对象”这条线；此前已覆盖 Decision Transformer、ACT、Diffusion Policy，但没有 Trajectory Transformer / Diffuser。

## 0. 一句话结论

- **Trajectory Transformer (TT)** 把状态/动作/奖励/return 离散成 token，用 GPT 式自回归模型 + beam search 做离线规划；是 model-based offline planning，不是 policy RL。
- **Diffuser** 用扩散模型生成整段轨迹，通过 return/约束引导去噪；也是规划器，不是 policy。
- **Decision Diffuser** 把 policy 直接建模为 return/constraint-conditioned diffusion，绕过动态规划；仍是迭代采样，约束是软条件。
- 三者都需要**轨迹 + return/reward 或约束标签**；r16 有专家轨迹，但没有可靠 return/碰撞标签，且闭环控制/安全约束未解决。
- 第一版仍 **BC/ACT/DT 动作头 + PPO/SAC residual + shield**；TT/Diffuser 放 P2/P3，先做 tiny CPU 轨迹重建/延迟探针，不直接上 CARLA。

## 1. Trajectory Transformer（TT）

- 论文：Michael Janner, Qiyang Li, Sergey Levine. **Offline Reinforcement Learning as One Big Sequence Modeling Problem**. NeurIPS 2021. arXiv:2106.02039.
- 代码：https://github.com/jannerm/trajectory-transformer（官方 PyTorch）。
- 核心：
  1. 把轨迹 `(s_t, a_t, r_t, return_t)` 按维度离散成 token；
  2. 用 GPT 式自回归 transformer 建模整个轨迹序列；
  3. 推理时用 **beam search** 生成高 return 的轨迹；
  4. 可用于 imitation（给定状态/动作前缀）、goal-conditioned RL、offline RL。
- 优点：
  - 统一序列建模，不需要显式 critic；
  - beam search 可注入 return/目标；
  - 对长 horizon/稀疏奖励有潜力。
- 限制：
  - 序列长度随 horizon × 状态维度增长，CARLA 的 BEV/图像不可直接 token 化；
  - beam search 计算贵，实时 10Hz 控制困难；
  - 离散化误差、模型复合误差；
  - 没有安全约束/ shield；碰撞/off-road 需要额外 cost 引导或后处理。
- IVFC：r16 是专家轨迹，可做 tiny TT 的轨迹重建/动作预测，但闭环规划/实时性/安全都不成熟；P3。

## 2. Diffuser

- 论文：Michael Janner, Yilun Du, Joshua B. Tenenbaum, Sergey Levine. **Planning with Diffusion for Flexible Behavior Synthesis**. ICML 2022. arXiv:2205.09991.
- 代码：https://github.com/jannerm/diffuser（官方 PyTorch）。
- 核心：
  1. 在整段轨迹（state/action 序列）上训练扩散模型；
  2. 推理时从噪声去噪生成轨迹；
  3. 可用 return/约束/观测 inpainting 引导；
  4. receding-horizon 执行第一条动作，再重规划。
- 优点：
  - 多模态轨迹生成强；
  - 约束/目标可用引导注入；
  - 不需要 policy network/critic。
- 限制：
  - 扩散采样慢（几十步去噪），实时性差；
  - 约束引导不是硬保证；碰撞/off-road 仍要 shield；
  - 长 horizon 计算/内存大；
  - 对数据覆盖/return 标签敏感；CARLA 图像/BEV 维度高。
- IVFC：可作为轨迹生成/候选重排的离线工具，不适合第一版实时闭环；P2/P3。

## 2b. Decision Diffuser（补充）

- 论文：Anurag Ajay, Yilun Du, Abhi Gupta, Joshua Tenenbaum, Tommi Jaakkola, Pulkit Agrawal. **Is Conditional Generative Modeling all you need for Decision-Making?** ICLR 2023. arXiv:2211.15657.
- 代码：https://github.com/anuragajay/decision-diffuser（官方 PyTorch）。
- 核心：
  1. 把 policy 建模为 **return-conditional diffusion model**，直接生成动作/轨迹，不做动态规划；
  2. 训练时可条件于 return、constraint、skill；
  3. 测试时可组合多个约束/技能（conditional generation）；
  4. 在 D4RL 离线 benchmark 上报告强结果。
- 优点：绕过 Q/critic 的动态规划；约束/技能条件化自然；多模态动作生成强。
- 限制：扩散采样慢；需要 return/约束标签；约束是软条件，不是硬保证；CARLA 高维观测/10Hz 实时性仍不匹配。
- IVFC：可作为“按 return/cost 条件生成候选轨迹”的二期工具；仍需 cost 标签 + shield，当前 P2/P3。

## 3. 对比

| 方法 | 表示 | 推理 | 需要 return/奖励 | 实时性 | 安全保证 | IVFC 优先级 |
|---|---|---|---|---|---|---|
| Trajectory Transformer | 离散 token 自回归 | beam search | 是（return/reward） | 差 | 无 | P3 |
| Diffuser | 连续轨迹扩散 | 迭代去噪 + 引导 | 是/可用约束引导 | 差 | 无硬保证 | P2/P3 |
| Decision Diffuser | return/constraint-conditioned diffusion policy | 迭代去噪 | 是（return/constraint） | 差 | 软条件，无硬保证 | P2/P3 |
| Decision Transformer | return-conditioned policy | 单次前向 | 是（return-to-go） | 好 | 无 | P2（已有 d3rlpy smoke） |
| ACT / Diffusion Policy | 动作 chunk/去噪策略 | 单次/少步 | 否（模仿） | 较好 | 无 | P2 |
| PPO/SAC residual | policy + critic | 单次前向 | reward | 好 | shield 兜底 | P0（当前） |

## 4. 对 IVFC 的落地条件

- **数据**：r16 有专家轨迹/特征，但没有可靠 return、reward、碰撞/off-road 标签；TT/Diffuser 需要 return 或 cost 引导，不能直接套。
- **观测**：r16 的 `history_rgb` / `bev_feature` 维度大；TT 的逐维 token 化会爆炸，Diffuser 的整段轨迹扩散也重。第一版应只用低维 ego/route/动作做 tiny 探针。
- **动作**：3 维连续；TT 需离散化，Diffuser 可直接连续；但闭环 10Hz 实时性都不够。
- **安全**：两者都没有硬约束保证；即使加 cost 引导，也要保留规则 shield。
- **评估**：不能只看轨迹重建 MSE；要看闭环 reward/cost/arrival/off-road，且要固定 checkpoint/多 seed。

## 5. 最小 CPU 实验（建议，不现在跑）

1. 用现有 `r16_chunk_*` 合成轨迹，构造 `(s,a,return)` 窗口；
2. tiny TT：状态/动作离散到 32/64 bins，2 层 transformer，H=10；只做 action/state 重建和延迟；
3. tiny Diffuser：1D conv/MLP denoiser，H=10，10–20 步采样；只做重建/延迟；
4. 指标：action MSE、轨迹 MSE、每步延迟、显存/内存；不做闭环；
5. 如果重建都追不平 BC/per-step，停止，不上 CARLA。
6. 现有 `r16_chunk_*` 已说明 chunk head 的 first-action MSE 不如 per-step；TT/Diffuser 需要先证明能超过这个 baseline。

## 6. 坑

1. **TT 不是 policy**：beam search 规划与闭环策略不同；不能直接替换 PPO/SAC。
2. **Diffuser 不是实时控制器**：去噪采样慢；receding horizon 也要多次采样。
3. **return 标签**：r16 没有可靠 return；用 proxy return 会把 reward hacking 带进生成模型。
4. **离散化**：TT 的 bin 数/序列长度/beam 宽度都是大超参；CARLA 高维观测不可行。
5. **安全**：return/约束引导不是硬约束；必须保留 shield，并报告 intervention。
6. **数据覆盖**：专家轨迹窄；生成模型会放大 OOD。
7. **算力**：TT/Diffuser 训练比 MLP BC 重；CPU 只适合 tiny 探针。

## 7. 结论

1. **TT/Diffuser/Decision Diffuser 是轨迹生成/规划线，不是第一版 residual RL 的替代**。
2. r16 缺 return/cost 标签、观测维度高、闭环实时性差；当前排 P3（TT）/P2–P3（Diffuser/Decision Diffuser）。
3. 第一版仍 BC/ACT/DT 动作头 + PPO/SAC residual + shield；TT/Diffuser/Decision Diffuser 只做 tiny CPU 重建/延迟探针。
4. 若以后做候选轨迹重排/安全 veto，Diffuser/Decision Diffuser 比 TT 更自然；但必须加 cost critic/shield。
5. 全程 CPU/文献；未接 CARLA、未占 GPU。

## 8. 参考

- Trajectory Transformer: https://arxiv.org/abs/2106.02039
- Diffuser: https://arxiv.org/abs/2205.09991
- Decision Diffuser: https://arxiv.org/abs/2211.15657
- 本地动作头/序列线：`diffusion_policy_act_survey.md`、`offline_rl_survey.md`（Decision Transformer）、`r16_chunk_*`
