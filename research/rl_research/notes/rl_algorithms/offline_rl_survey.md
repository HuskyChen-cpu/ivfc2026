# 离线 RL survey：CQL / IQL / TD3+BC / AWAC / Cal-QL

面向 IVFC：现有 r16 是 **专家轨迹数据**（10,679 行 / 116 case，缺 S4/S5/S9），没有标准 RL 的 `(s,a,r,s',done)`，也没有碰撞/探索样本。  
因此本文件的重点不是“哪个算法 SOTA”，而是：**在专家数据、奖励缺失、覆盖窄的条件下，哪个算法最不容易骗自己**。

## 0. 先明确数据前提

离线 RL 训练需要：

| 字段 | r16 是否已有 | 备注 |
|---|---|---|
| `s` 观测 | 部分有：`history_rgb (4,3,256,512)`, `bev_feature (1,256,256)` | 还需 ego speed/target point/route 等；部分可从轨迹/路线推 |
| `a` 动作 | **没有原始 throttle/brake/steer** | 只有 decision token + 6×2 traj + 20×2 route；需用现有控制器从轨迹反推控制量 |
| `r` 奖励 | **没有** | 需启发式事件/进度奖励；没有真实碰撞标签 |
| `s'` 下一帧 | 有 frame_id/case，可按时间对齐 | 20Hz/10Hz 采样需确认 stride |
| `done` | 可由 case 结束/到达/超时推 | 碰撞/冲出道路未知 |
| 覆盖 | **专家单一策略** | 没有探索动作，OOD 动作的 Q 不可信 |
| 场景覆盖 | 缺 S4/S5/S9；S6 只有 pure_pursuit | 不能代表全部评测分布 |

**结论**：r16 可以直接做 BC/SFT（已有），但做 offline RL 必须先构造“近似转移 + 启发式奖励”，并明确所有假设；不能把离线 Q 的结果当作真实驾驶收益。

> Offline **model-based**（MOReL/MOPO/COMBO/RAMBO）另见 `offline_model_based_survey.md`；它们同样需要 reward/覆盖，且不确定性校准/模型误差更重，当前排在 IQL/CQL/Cal-QL/ReBRAC 之后。
>
> Offline **safe RL**（COptiDICE/PDCA/Semi-gradient DICE）另见 `offline_safe_rl_survey.md`；它们需要 cost 标签/预算，r16 目前没有碰撞/off-road cost，当前仍用在线 cost critic + shield。

## 1. CQL（Conservative Q-Learning）

- 论文：https://arxiv.org/abs/2006.04779
- 核心：在标准 TD loss 之外，压低 OOD 动作的 Q、抬高数据动作的 Q，让 Q 在数据分布外保守。离散动作有精确的 log-sum-exp；连续动作通常从当前策略/均匀分布采样动作估计：
  `L_CQL = α E_{s~D}[ log Σ_{a'} exp Q(s,a') - E_{a~πβ(·|s)} Q(s,a) ] + L_TD`
  变体 CQL(H) 加熵项；`α` 控制保守程度。
- 训练流程：固定 dataset → 采样 batch → 双 Q TD 更新 + CQL 正则 → 策略（SAC 风格）更新；不需要在线交互。
- 优点：对窄数据/OOD 动作最保守；离线 benchmark 强；实现多（d3rlpy/CORL/Tianshou/TorchRL）。
- 坑：`α` 难调；太保守会压死好动作；连续动作的 logsumexp 是采样近似；对 reward scale 敏感；专家数据上可能退化成 BC。
- IVFC 适配：
  - 适合“安全优先”的 Q critic/候选重排：Q 低 = 风险高；但不要直接用 CQL policy 闭环，除非先验证。
  - 若做 offline-to-online，CQL 的过度保守会拖慢在线微调 → 考虑 Cal-QL。
- 实现：`d3rlpy.algos.CQLConfig`、CORL `algorithms/offline/cql.py`、Tianshou `CQL`、TorchRL `CQLLoss`。

## 2. IQL（Implicit Q-Learning）

- 论文：https://arxiv.org/abs/2110.06169
- 核心：**不查询 OOD 动作**。用 expectile 回归学 V：
  `L_V = E_{(s,a)~D}[ L_τ^2(Q(s,a) - V(s)) ]`，`L_τ^2(u) = |τ - 1(u<0)| u^2`
  Q 目标：`Q(s,a) ← r + γ V(s')`；策略抽取用 AWR：
  `L_π = -E[ exp(β (Q(s,a) - V(s))) log π(a|s) ]`
  常见 `τ=0.7–0.9`, `β=3–10`。
- 训练流程：dataset → V/Q 交替更新（不采样 OOD 动作）→ AWR 策略更新；可选 advantage 权重裁剪。
- 优点：简单稳定；不查 OOD 动作，避免 CQL 的采样近似；离线-to-online 表现好；对专家数据友好。
- 坑：expectile/β 敏感；策略抽取仍偏向数据动作；如果数据全是专家，RL 提升有限；没有显式安全约束。
- IVFC 适配：**离线第一候选**。用 Q/V 做候选轨迹排序或安全 veto；策略抽取可作为 BC 的对照，不指望立刻超过 SFT。
- 实现：`d3rlpy.algos.IQLConfig`、CORL `iql.py`、TorchRL `IQL`；Tianshou 无 IQL。

## 3. TD3+BC（TD3 + Behavior Cloning）

- 论文：https://arxiv.org/abs/2106.06860
- 核心：在 TD3 actor loss 上加 BC 正则：
  `L_π = -E[Q(s, π(s))] + λ E[(π(s) - a)^2]`
  常见 `λ = α / (1/N Σ |Q(s,a)|)`，`α≈2.5`；状态归一化很重要。
- 训练流程：标准 TD3 双 Q 更新 + 上述 actor loss；不需要额外策略约束网络。
- 优点：极简、强 baseline、训练稳定；在 D4RL 上常与复杂方法打平；适合专家/混合数据。
- 坑：λ 需要调；Q scale 影响大；对多模态动作分布会平均化；图像观测要改 encoder。
- IVFC 适配：如果动作能从轨迹反推，TD3+BC 是最容易实现的离线对照；可作为 IQL 的 baseline。
- 实现：`d3rlpy.algos.TD3PlusBCConfig`、CORL `td3_bc.py`、Tianshou `TD3BC`。

## 4. AWAC（Advantage-Weighted Actor-Critic）

- 论文：https://arxiv.org/abs/2006.09359
- 核心：Q 用 TD 学；策略用优势加权 BC：
  `L_π = -E[ log π(a|s) · exp(A(s,a)/β) ]`，`A = Q - V`（或 Q - E[Q]）
  优势大的数据动作权重大；β 控制权重温度。
- 训练流程：离线数据上 Q/V 更新 + 加权策略更新；可无缝切到在线 fine-tune。
- 优点：offline-to-online 平滑；实现简单；比 CQL 少一些保守偏差。
- 坑：β 敏感；Q 不准时权重会放大坏动作；对数据覆盖要求比 IQL 高；纯专家数据上接近 BC。
- IVFC 适配：如果计划“r16 预训练 → CARLA 在线微调”，AWAC 是比 CQL 更轻的起点；但第一版仍不如 IQL 稳。
- 实现：`d3rlpy.algos.AWACConfig`、CORL `awac.py`；Tianshou 无 AWAC。

## 5. Cal-QL（Calibrated Q-Learning）

- 论文：https://arxiv.org/abs/2303.05479
- 核心：CQL 的保守性会拖慢在线 fine-tune；Cal-QL 给 Q 加一个**校准下界**（参考行为策略/离线数据的价值），只在需要时保守，从而在离线预训练后快速在线提升。
- 训练流程：离线阶段用 Cal-QL 目标（CQL + calibration）→ 在线阶段正常 SAC/Q 更新；需要 offline + online 两段。
- 优点：专为 offline-to-online 设计；比 CQL 更适合“先专家数据、再 CARLA 微调”的路线。
- 坑：需要可靠的 reference value/behavior policy；实现比 IQL/TD3+BC 复杂；在线阶段仍有分布漂移。
- IVFC 适配：**如果 P1 离线 Q 有信号，P2 可试 Cal-QL**；第一版不要直接上。
- 实现：CORL `finetune/cal_ql.py`（归档）、d3rlpy `CalQLConfig`；Tianshou 无。

## 5b. EDAC（补充，2026-12-14）

- 论文：An et al., *Uncertainty-Based Offline Reinforcement Learning with Diversified Q-Ensemble*, NeurIPS 2021，arXiv:2110.01548。
- 核心：SAC-N 用 N 个 Q + clipped min 惩罚 OOD；EDAC 再加 gradient diversity，把 N 降到约 1/10。
- 优点：不需要显式行为策略/OOD 采样；对 suboptimal/random 数据也能超过行为策略；Q 集成方差可作为 uncertainty。
- 限制：需要 `(s,a,r,s',done)` 和 reward；N 个 critic + gradient penalty，计算/显存比 IQL/TD3+BC 重；超参敏感。
- 实现：**d3rlpy 2.8.1 无 EDAC**；CORL `algorithms/offline/edac.py` 有实现，但已归档、依赖 d4rl/MuJoCo。本轮做了 stub 的 loss smoke（随机 10/3、5 critics、100 updates，finite；`q_policy_std .124/q_random_std .131`），只证明链路，不是离线训练/性能。
- IVFC 适配：r16 先构造 transitions/reward，EDAC 放二期，做 Q-ensemble/uncertainty 对照或候选 rerank；第一版仍 IQL/CQL/Cal-QL/ReBRAC。详见 `edac_survey.md`、`edac_loss_smoke/README.md`。

## 5c. FQL（Flow Q-Learning，补充，2026-12-15）

- 论文：Park/Li/Levine，*Flow Q-Learning*，ICML 2025，**arXiv:2502.02538**；官方代码 `seohongpark/fql`（JAX，MIT）。
- 核心：BC flow policy 只做 flow matching；另训一个 one-step policy，蒸馏自 flow（detach Euler target）+ 最大化 Q；部署 one-step，避免 BPTT 和迭代推理。
- 优点：能建模多峰动作分布；one-step 推理适合 10Hz；Wasserstein 行为正则（distill）是卖点；可 offline-to-online 微调。
- 限制：`alpha` 需按数据调；需要可靠 reward/transitions；官方是 JAX+OGBench，d3rlpy 无实现；r16 还没有 reward/cost。
- 本地 CPU loss smoke：随机 10/3、200 updates，finite；distill .534→.006，Q -.010→.803，0.73 s；只证明 loss 链路，不是性能。详见 `fql_survey.md`、`experiments/rl_algorithms/fql_loss_smoke/`。
- 本地多峰 bandit smoke（3 seeds）：BC 0.50 good-mode；FQL alpha=10 在 500 步 0.73、Q Spearman .91；2000 步退化 0.61/.19，Q 漂移；alpha=1 基本不 shift。早停/Q 约束必要。详见 `experiments/rl_algorithms/fql_multimodal_smoke/`。
- `normalize_q_loss` 对照（3 seeds）：alpha=10 + qnorm 把训练 Q 从 14–73 压到 ~1–2，2000 步 success .657/Spearman .761（baseline .607/.191），但早期更慢、峰值在 1500 步（.721/.869）；alpha=1+qnorm 仅 .596/.480。详见 `experiments/rl_algorithms/fql_qnorm_smoke/`。
- 延伸 **Q-chunking（NeurIPS 2025，arXiv:2507.07969）**：把 FQL 扩展到 h 步 chunk 动作空间（chunk critic + h 步 TD，QC-FQL 38→86 vs FQL 37→58）；详见 `q_chunking_survey.md`，本线仅作 P2/P3 候选。
- 再延伸 **Decoupled Q-Chunking（DQC，arXiv:2512.10926，2025-12）**：解耦 critic chunk h（如 25）与 policy chunk ha（1/5），expectile 蒸馏 partial critic + best-of-N 抽取；6 个最难 OGBench GCRL 任务比 SHARSA/QC 强（DQC 98/92/34/92/96/83）；理论依赖 OLC/BOV；本地 loss smoke finite（0.50 s）；IVFC 的 per-step shield/反应性更匹配，但仍 P2/P3、需 r16 reward；详见 `decoupled_q_chunking_survey.md`、`experiments/rl_algorithms/dqc_loss_smoke/`。
- IVFC 优先级：**P2/P3**，等 r16 transitions/reward 可用后，先做 PyTorch FQL 小数据对照 ReBRAC/CQL；第一版仍 IQL/CQL/Cal-QL/ReBRAC。

## 5d. IRL / 奖励学习（补充，2026-12-15）

- r16 缺可靠 reward/cost 标签 → 调研 IRL 作为“从专家轨迹反推 reward”的补充路线：MaxEnt IRL（Ziebart 2008，Entropy/线性 feature/内层 RL 贵）、AIRL（arXiv:1710.11248，对抗+shaping）、**IQ-Learn**（NeurIPS 2021 Spotlight，arXiv:2106.12142，单 Q 隐式 reward+policy，非对抗，offline χ² 目标 Eq.12 等价 zero-reward CQL；官方 repo research-only license）、**LS-IQ**（arXiv:2303.00599，隐式 reward 平方正则=平方 Bellman error+有界 χ²；处理 absorbing states；逆动力学可 observation-only；MIT 代码）。
- 本地 toy smoke（`experiments/rl_algorithms/iqlearn_gridworld_smoke/`）：5×5 tabular GridWorld，clean 专家 reward Pearson .84 / AUC .99 / goal_gap +.11–.16；noisy eps=.1 Pearson .30 / AUC .83 / gap +.38–.49；IQ 策略 24/24 到 goal（但 BC 也 24/24）；11.09 s CPU。**仅 toy，非官方实现，非 IVFC**。
- 结论：IRL 不能直接解决 r16 —— 专家控制器不保证 IRL 假设下的最优、缺原始动作/dynamics、无碰撞/off-road 失败数据（不能生成 cost）、reward 仅排序可辨识且 dynamics-dependent；官方 IQ-Learn 许可限制；排 **P2/P3**，仅作 reward 诊断/辅助，不替代 cost 标签审计与 BC/PPO/SAC + shield 第一版。详见 `inverse_rl_reward_learning_survey.md`。

## 5e. DSRL（latent-noise RL finetuning of diffusion/flow policies，补充 2026-12-15）

- 论文：Wagenmaker et al., *Steering Your Diffusion Policy with Latent Space Reinforcement Learning*, **CoRL 2025**，arXiv:2506.15799；官方 `ajwagen/dsrl`（未检测到 LICENSE，依赖 DPPO/SB3 forks；π0 steering `lasgroup/swissai-dsrl`）。
- 核心：冻结 diffusion/flow BC policy `π_dp^W(s,w)`（DDIM/flow 确定性），把初始噪声 `w` 当动作空间 → latent-action MDP `M^W`，用任意 RL 学 `π_W(s)`；只需 base forward、不改权重/不 BPTT。变体：DSRL-SAC（直接在噪声空间跑 SAC，需 online wrapper）；**DSRL-NA**（A-critic `Q_A(s,a)` + 蒸馏 W-critic `Q_W(s,w)←Q_A(s,π_dp^W(s,w))` + latent actor，可用 offline data，噪声 aliasing 提速，约 2× 样本效率优于 DSRL-SAC）。
- 证据：Robomimic/Gym online 5 任务 5 seeds，near-optimal，≥5–10× 样本效率；OGBench 10 任务 offline 约半数 SOTA（scene-play 88 vs FQL 76、cube-double 53 vs FQL 36；但 antmaze-large 40 vs ReBRAC 91、cube-single 93 vs FQL 97、antmaze-giant/puzzle-3x3 0）；真机 Franka 单任务 2/10→9/10（~40 episodes）、WidowX 多任务 100–150 episodes 提升、π0 Libero ≈20→≈100%（~10k online samples）、真机 toaster 5/20→18/20 / spoon 15/20→19/20（~80/65 episodes）。
- 本地 bandit smoke（`experiments/rl_algorithms/dsrl_noise_steer_smoke/`，3 seeds，CPU 14.15 s）：冻结 flow BC 50/50 good/bad，base success .490 → DSRL-NA noise steering **1.000**，MSE good .980→.026，Q_A Spearman .981；非官方实现/非性能。
- 局限/IVFC：探索受 base policy 噪声空间限制（steerability 无法预知）；仍需 reward/online rollout；无 cost/shield 约束；需 AutoMoT 暴露确定性噪声接口并测 10Hz 推理延迟；r16 无 reward/transitions、无 CARLA；官方 license 不明。排 P2/P3，与 residual PPO/SAC 同预算对照后再定。详见 `dsrl_survey.md`。

## 5f. HIQL（offline goal-conditioned RL，NeurIPS 2023，补充 2026-12-15）

- 论文：Park/Ghosh/Eysenbach/Levine，*HIQL: Offline Goal-Conditioned RL with Latent States as Actions*，**NeurIPS 2023**，arXiv:2307.11949v4；官方 `seohongpark/HIQL`（MIT，JAX），更新实现并入 `seohongpark/ogbench`（MIT）。
- 核心：**action-free goal-conditioned IQL value** `L_V = E[L_τ²(r(s,g)+γV_target(s',g)-V(s,g))]`（不需动作/任务 reward；goal 采样 future .5/random .3/current .2）；同一 V 驱动 **high-level AWR**（state-as-action，预测 k 步后子目标 `s_{t+k}` 或表示 φ(s_{t+k})，A_h=V(s_{t+k},g)-V(s_t,g)）与 **low-level AWR**（条件在子目标上，A_l=V(s_{t+1},s_{t+k})-V(s_t,s_{t+k})）；超参 γ=.99, β=1, τ=.7；k=25 AntMaze/Kitchen、k=50 Ultra、k=3 Procgen/Roboverse；eval 每步 query high+low。
- 证据（8 seeds）：AntMaze-large-diverse **88.2±5.3**（GCBC 20.2/GC-IQL 50.7/GC-POR 49.0）、Ultra-diverse 52.9±17.4、Kitchen-mixed 67.7±6.8、CALVIN 43.8±39.5；pixel Procgen-500 test 64.5、Visual AntMaze navigate 45.7、Roboverse 61.5；**仅 25% 轨迹带动作标签**仍接近 full（AntMaze-large 88.9 vs 88.2、CALVIN 35.8 vs 43.8）并超过 full 的 GC-IQL/GC-POR；没有 goal representation 时 Kitchen/CALVIN 明显降（46.3/36.8/23.4）。
- 限制/IVFC：action-free IQL 仅确定性 dynamics 无偏，随机/部分可观测会过估；low-level 仍需动作标签（r16 无原始动作，需逆动力学/代理）；goal/subgoal 在驾驶中要定义（route终点/waypoint/停止线）、10Hz 下 k=25=2.5s；无 reward/cost/shield/driving；r16 数据远端不可用。本地 random-tensor loss smoke（`experiments/rl_algorithms/hiql_loss_smoke/`）：value .098→.041、high AWR 1.478→.116、low AWR 1.128→.944，finite，0.54 s；仅链路、非官方 JAX。**P2/P3 离线 GCRL 候选**，不能直接上 CARLA。详见 `hiql_survey.md`。

## 5g. 偏好强化学习 / PbRL（补充 2026-12-15）

- 论文/方法：Christiano et al. *Deep RL from Human Preferences*（NeurIPS 2017，arXiv:1706.03741，轨迹段 pairwise BT reward model + RL）；**PEBBLE**（Lee/Smith/Abbeel，ICML 2021，arXiv:2106.05091，active query + reward model relabel replay + 无监督探索预训练）；**IPL**（Hejna/Sadigh，NeurIPS 2023，arXiv:2305.15363，离线 PbRL 无显式 reward，直接 Q）；**DPO**（arXiv:2305.18290）/IPO（arXiv:2310.12036）离线偏好优化（LLM 对齐为主）；RLHF/InstructGPT（arXiv:2203.02155）背景。
- 关键：BT `P(i≻j)=σ(R_i-R_j)`，reward 只排序/单调变换可辨识；对称标签噪声主要衰减尺度，**系统性标注 bias** 会扭曲 reward 结构；reward hacking/overoptimization；query 成本/离线覆盖；无失败/负样本数据就学不到 collision/off-road cost。
- 本地 smoke（`experiments/rl_algorithms/preference_reward_model_smoke/`，3 seeds，CPU 4.24 s）：4 维合成特征隐藏 reward 权重 [1,.4,.8,.3]；clean pair_acc .998/Pearson .999/regret .0006；symmetric flip .2 pair_acc .983/Pearson .994/regret .0018；**comfort bias .2 pair_acc .934/Pearson .966/regret .0130，comfort 权重 .40→.81**；仅 reward model，不是 PbRL 策略训练/性能。
- IVFC：P3 研究候选，适合未来舒适/风格偏好 reward（需人类/规则偏好数据），不能替代 failure/cost 数据与 shield；r16 无偏好标签/原始动作/CARLA；第一版仍手工 reward + cost critic + shield。详见 `preference_based_rl_survey.md`。

## 5h. Off-Policy Evaluation（OPE，补充 2026-12-15）

- 新增 `off_policy_evaluation_survey.md`：DM/FQE、IS/PDIS/WIS/SNIPS、DR（Dudík 2011/2015；Jiang & Li 2016）、DICE/DualDICE（Nachum 2019 arXiv:1906.04733；Yang 2020 arXiv:2007.03438）、高置信 OPE；Voloshin 2019/2021 OPE benchmark（arXiv:1911.06854，COBS/OPE-tools）。
- 核心：support/overlap（`π_e>0 ⇒ π_b>0`）、propensity 已知/可估、长时程/连续动作方差、DM misspecification bias、DR 双稳健但需 support、DICE behavior-agnostic 但超参/函数逼近敏感；OPE 估期望回报不能替代安全/稀有事件/闭环。
- 本地 contextual bandit smoke（`ope_contextual_bandit_smoke/`，3 seeds×200 reps，CPU 0.28 s）：true value .6300；p_b=.5/.1/.05；DM misspecified bias -.281/-.280/-.279（RMSE ~.282）；IPS std .032/.075/.112；SNIPS .030/.053/.075；DR std .022/.037/.054、bias ~-.002；support 变窄方差增大；仅 contextual bandit。
- IVFC：OPE 可作 mock/日志上的离线候选筛选/诊断（DR/FQE/DICE），但 r16 当前缺 reward/动作/propensity 与失败数据；support 不足、不能证明安全；第一版仍闭环 mock/CARLA + Pareto/comfort/safety 评估 + 失败数据/shield；排 P2/P3 评估工具。详见 `off_policy_evaluation_survey.md`。

## 6. 算法对比

| 算法 | 是否查 OOD 动作 | 关键超参 | 数据要求 | 稳定性 | 离线-to-online | IVFC 优先级 |
|---|---|---|---|---|---|---|
| CQL | 是（采样近似） | α | 中 | 中 | 保守，需 Cal-QL | P1（安全 critic） |
| IQL | 否 | τ, β | 低-中 | 高 | 好 | **P0** |
| TD3+BC | 否（用 actor） | λ/α | 低 | 高 | 一般 | P0（baseline） |
| AWAC | 否（加权 BC） | β | 中 | 中 | 好 | P1 |
| Cal-QL | 是（校准） | α, ref | 中-高 | 中 | **最好** | P2 |
| FQL | distill/flow | alpha | 中 | 待验证 | 好（论文） | P2/P3（新） |

## 7. IVFC 离线实验设计（不接 CARLA）

### 7.1 数据构造

1. 从 r16 JSONL 读 `case_id, frame_id, history_rgb, bev_feature, decision_token, traj, spatial_route_points`。
2. 按 `(case_id, frame_id)` 排序，构造 `s_t → s_{t+1}`；`done` 用 case 结束/到达/超时；缺失帧丢弃并记录。
3. 动作 `a_t`：
   - 方案 A（推荐）：用现有 `controller.py` / `AutomotAgentBackend.control_pid` 从 `traj` + 估计速度反推 `throttle/brake/steer`；保留原始 `traj` 作为辅助标签。
   - 方案 B：直接把 6×2 traj 当 12 维动作；维度高、相关性大，第一版不推荐。
4. 奖励 `r_t`（启发式，明确标注为 proxy）：
   `r = w_prog * Δprogress + w_speed * speed_track - w_steer * |Δsteer| - w_jerk * |Δ²steer| - w_dev * route_deviation`；事件（碰撞/红灯/到达）在 r16 中大多缺失，先置 0，并在报告中声明。
5. 特征 `s`：低维 ego/路线/轨迹 + 降采样 BEV；4 帧 RGB 先不用，避免小数据过拟合。
6. 归一化：按 train split 统计 mean/std；val 只用 train 统计。

### 7.2 训练/评估

- 数据规模：10,679 帧，按 case 划分 train/val；val 仅 3 个 case（S1-0081/S2-0033/S7-0081），**不足以做可靠泛化结论**，只能做管线 sanity check。
- 模型：2–3 层 MLP（256–512）或小 CNN；d3rlpy IQL/TD3+BC；batch 256；1e5–5e5 梯度步 CPU 可承受。
- 指标：
  - 离线：TD loss、Q/V 分布、动作排名（专家动作 vs 随机扰动）、BC 一致性、OOD 动作 Q 差、过拟合（train/val gap）。
  - 闭环（后续）：DS/SR/碰撞/舒适度；不能用离线 Q 代替。
- 预期：专家数据上 IQL/TD3+BC 的策略很可能接近 BC；真正有价值的是 **Q 作为 critic/reranker**，以及验证特征/奖励管线。

### 7.3 最小实验（建议下周）

```text
E1: r16 → transitions（低维特征）→ IQL（d3rlpy）→ 离线指标
E2: 同数据 → TD3+BC → 对照
E3: 用 IQL Q 对 val case 的候选轨迹（专家轨迹 + 扰动）排序，看是否把扰动排在专家之后
```

不启动 CARLA、不占 GPU；CPU 即可。

### 7.4 d3rlpy 实测（2026-12-11，CPU）

已用随机 Pendulum 数据跑通 d3rlpy 2.8.1 的 **IQL / TD3+BC / BC / AWAC / CQL / Cal-QL**：

| 算法 | 1k 更新耗时 | 预测/保存/加载 | 备注 |
|---|---:|---|---|
| IQL | 6.3 s | 通过 | 默认 expectile/weight_temp |
| TD3+BC | 4.5 s | 通过 | 默认 alpha=2.5 |
| BC | 3.2 s | 通过 | 最便宜 |
| AWAC | 6.5 s | 通过 | `actor_loss≈3.1e4`，需检查 advantage 权重 |
| CQL | 35.2 s | 通过 | `n_action_samples=10` + 保守项，慢 |
| Cal-QL | 39.2 s | 通过 | 离线段可跑；未做在线 fine-tune |

结论：离线算法都能在 CPU 跑；正式 r16 实验优先 IQL/TD3+BC，CQL/Cal-QL 要预留更多时间。所有数值仅链路验证，不是算法效果。

### 7.5 Decision Transformer 实测（2026-12-11，CPU）

d3rlpy 2.8.1 的 `DecisionTransformer` 也跑通了随机 Pendulum 数据（6,000 transitions，500 更新）：

- 训练 loss 1.256 → 1.172；
- 单步推理必须用 `algo.as_stateful_wrapper(target_return=...)`，不能直接 `algo.predict(obs)`；
- `fit()` 返回 None（2.8.1），不能像 IQL/CQL 那样迭代 history；
- 500 更新 81.3 s，比 MLP 离线算法慢。

对 IVFC：DT 天然吃轨迹序列（4 帧历史 + traj/route），但需要 **return-to-go**；r16 没有奖励/回报，必须先构造 proxy return。短期优先级低于 IQL/TD3+BC。

### 7.6 合成 r16 带 val 的离线 smoke（2026-12-11，CPU）

用 `r16_transitions` 合成 20 cases × 60 frames → 1,180 transitions；按 case 分 16 train / 4 val（944 / 236）。state 53、action 3（proxy），固定 seed 0，跑 2k/5k 步：

| 算法 | 2k val MSE | 5k val MSE | 5k val MAE | 5k 耗时 |
|---|---:|---:|---:|---:|
| IQL | 0.00022 | 0.38248 | 0.52973 | 27.5 s |
| TD3+BC | 0.01413 | 0.33120 | 0.46323 | 21.3 s |
| CQL | 0.00208 | **0.00054** | 0.01706 | 124.5 s |
| Cal-QL | 0.01030 | **0.00104** | 0.02474 | 113.2 s |

结论：val 与 train 接近，但 **IQL/TD3+BC 5k 出现 actor 漂移**；CQL/Cal-QL 5k 继续改善，但慢 4–5×。合成/proxy/单 seed，不能据此说 CQL/Cal-QL 在 r16 更好；只能说明必须按 val 早停/选 checkpoint。详见 `experiments/rl_algorithms/r16_offline_val_smoke/`。

### 7.7 合成 r16 Q-ranking smoke（2026-12-11，CPU）

同样 16/4 case split，训练 IQL/CQL 2k 步；对每个 val state，用专家动作 + 8 个 σ=.05 高斯扰动候选，比较 `Q(s, expert)` 与 `Q(s, perturbed)`：

| 算法 | pair_acc | top1_acc | q_margin | 2k 耗时 |
|---|---:|---:|---:|---:|
| IQL | 0.516 | 0.008 | 0.0000 | 11.2 s |
| CQL | **0.902** | **0.555** | **0.7854** | 43.3 s |

结论：**action MSE 低 ≠ Q 可用于重排**。IQL 的 Q 几乎是平的（pair_acc≈随机）；CQL 的 Q 有判别力，但 top1 只有 55.5%，不能当可靠安全 veto。合成/proxy/单 seed/单 σ，真实 r16 要用专家轨迹 + 控制器扰动候选重跑，并做 Q 校准。详见 `experiments/rl_algorithms/r16_qrank_smoke/`。

### 7.8 合成 r16 checkpoint / early stopping（2026-12-11，CPU）

同样 16/4 split；每个算法训练 5k 步，每 1k 用 `epoch_callback` 评估 val action MSE：

| 算法 | 1k | 2k | 3k | 4k | 5k | best |
|---|---:|---:|---:|---:|---:|---:|
| IQL | .33743 | .00022 | **.00009** | .00228 | .38248 | 3k |
| TD3+BC | .07128 | **.01413** | .05303 | .10724 | .33120 | 2k |
| CQL | .03236 | .00208 | .00257 | .00104 | **.00054** | 5k |
| Cal-QL | .02831 | .01030 | .00040 | **.00037** | .00104 | 4k |

结论：**固定 5k 对 3/4 算法不是最佳**；IQL/TD3+BC 后期漂移，CQL 5k 仍改善，Cal-QL 4k 最佳。early stopping 收益很大，最佳步数因算法而异；合成/proxy/单 seed，步数不能搬到真实 r16，但流程必须用 val checkpoint。详见 `experiments/rl_algorithms/r16_earlystop_smoke/`。

### 7.9 合成 r16 BCQ / CRR（2026-12-12，CPU）

同 16/4 split（944/236），d3rlpy 2.8.1：

| 算法 | 2k val MSE | 5k val MSE | 5k val MAE | 5k 耗时 |
|---|---:|---:|---:|---:|
| BCQ | 0.00249 | 0.00220 | 0.04659 | 46.9 s |
| CRR | 0.73451 | 0.00434 | 0.04063 | 19.4 s |

结论：BCQ 稳定；CRR 2k 严重未收敛、5k 才到 .00434；两者都不如已有 IQL/CQL/Cal-QL 的 best val（.00009–.00104），但单 seed/合成 proxy，不能排序。CRR 必须更长训练/早停，BCQ/CRR 都要多 seed 和采样参数扫描。详见 `experiments/rl_algorithms/r16_offline_bcq_crr_smoke/`。



## 8. 常见坑（务必写进实验记录）

1. **把 BC 当 offline RL**：专家数据上策略抽取≈BC；如果不做候选扰动/OOD 评估，RL 没有增量。
2. **奖励造假**：r16 没有碰撞标签，不能声称“碰撞率下降”；只能报告 proxy 指标。
3. **Q 外推**：随机扰动动作的 Q 可能虚高；CQL/Cal-QL 缓解，但不能证明安全。
4. **数据泄漏**：按 frame 随机划分会让相邻帧进 train/val；必须按 case 划分。
5. **terminal 处理**：超时是 truncation，不是 termination；d3rlpy 的 `terminals` 要区分。
6. **动作反推不一致**：控制器版本/参数与数据采集时不一致，反推动作会有系统偏差；记录控制器 commit/参数。
7. **图像过拟合**：10k 帧训练 CNN 很容易过拟合；优先冻结 AutoMoT/BEV encoder 或低维特征。
8. **库的默认值**：d3rlpy/CORL 的超参是 D4RL 调过的，IVFC 的奖励尺度/动作范围不同，必须重新标定。
9. **离线→在线**：单独见 `offline_to_online_survey.md`（Cal-QL / RLPD / AWAC / IQL）。d3rlpy `fit_online` 默认新建 FIFO buffer，会丢掉离线数据；要手动传 `ReplayBuffer`。
10. **轨迹生成/规划**：Trajectory Transformer / Diffuser / Decision Diffuser 另见 `trajectory_generation_survey.md`；它们不是 policy，需 return/约束标签，当前只作 tiny CPU 重建/延迟探针。
