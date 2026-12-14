# Hierarchical RL survey：Option-Critic / FeUdal / HIRO / HAC

快照：2026-12-14。只做文献/CPU 设计，不训练、不接 CARLA、不占 GPU。  
目的：补齐“分层/时序抽象”线；IVFC 已有高层 decision token + 低层轨迹，但当前 residual RL 是扁平策略，HRL 是潜在的第二阶段路线。

## 0. 一句话结论

- **Option-Critic** 端到端学 option 内策略 + termination，最“通用”但 termination 容易塌缩。
- **FeUdal Networks** 用 manager 输出 latent goal、worker 执行；适合长 horizon，但 goal 不可解释、训练非平稳。
- **HIRO** 用两层 off-policy + subgoal relabeling，样本效率高；**HAC** 用多层 hindsight + nested goals，适合稀疏奖励但更复杂。
- IVFC 的高层 decision token/route 天然适合“高层选目标、低层 residual 控制”；但第一版 flat PPO/SAC residual + shield 已够，HRL 排 P2/P3，且必须解决安全/非平稳/评估。

## 1. 问题设定

HRL 的核心是 **temporal abstraction**：

- 高层策略在较慢时间尺度上选 option/subgoal（例如每 0.5–2 s，或每 10–50 个低层 step）；
- 低层策略在 10Hz 上执行动作/跟踪 subgoal；
- 目标是长 horizon、稀疏奖励、信用分配、探索。

常见形式：

1. **Options**：`(I, π_o, β_o)`， initiation set、option policy、termination；
2. **Manager-worker**：manager 输出 goal/latent，worker 以 goal 为条件动作；
3. **Subgoal + relabeling**：高层选 subgoal，低层到达；用 hindsight 重标定失败轨迹。

## 2. Option-Critic

- 论文：Pierre-Luc Bacon, Jean Harb, Doina Precup. **The Option-Critic Architecture**. AAAI 2017. arXiv:1609.05140.
- 核心：
  1. option 内策略 `π_o(a|s)` 和 termination `β_o(s)` 端到端可微；
  2. 用 intra-option policy gradient 更新 option 内策略；
  3. termination gradient 决定何时切换 option；
  4. 可发现/利用时序抽象，不需要人工 subgoal。
- 优点：通用、端到端；不需要预定义 option 数量之外的结构。
- 限制：
  - termination collapse（所有 option 秒切/永不切）；
  - 非平稳（多个 option 同时学）；
  - option 数量/初始化敏感；
  - 安全约束难加，option 切换可能抖动。
- IVFC：可作为“高层离散 option”候选（跟车/换道/减速），但需要 termination 正则/安全门控；当前 P3。

## 3. FeUdal Networks（FuN）

- 论文：Alexander Sasha Vezhnevets, Simon Osindero, Tom Schaul, Nicolas Heess, Max Jaderberg, David Silver, Koray Kavukcuoglu. **FeUdal Networks for Hierarchical Reinforcement Learning**. ICML 2017. arXiv:1703.01161.
- 核心：
  1. manager 在较慢时间尺度输出 latent goal `g_t`；
  2. worker 以 `(s_t, g_t)` 为条件输出动作；
  3. manager 用 dilated LSTM/低时间分辨率；
  4. 用 goal 的 cosine 相似度/内在奖励训练 worker。
- 优点：长 horizon、探索；manager/worker 分工清晰。
- 限制：latent goal 不可解释/难约束；manager 非平稳；超参多；安全约束难。
- IVFC：latent goal 不适合直接做“路线/红绿灯”这类可解释高层；若用，goal 应改为可解释的 route/speed target。

## 4. HIRO

- 论文：Ofir Nachum, Shixiang Gu, Honglak Lee, Sergey Levine. **Data-Efficient Hierarchical Reinforcement Learning**. NeurIPS 2018. arXiv:1805.08296.
- 核心：
  1. 两层：高层选 subgoal，低层执行；
  2. 两层都 off-policy（TD3/SAC 类）；
  3. **subgoal relabeling**：低层用实际到达的状态重标定 subgoal；
  4. 高层用低层到达情况更新；样本效率高。
- 优点：off-policy、样本效率高；适合连续控制/机器人。
- 限制：需要设计 goal space；relabeling 复杂；两层非平稳；安全约束仍要外挂。
- IVFC：可作为“高层 route/speed target + 低层 residual”的首选 HRL 参考；但当前 flat residual 已强，收益未证明。

## 5. HAC

- 论文：Andrew Levy, George Konidaris, Robert Platt. **Learning Multi-Level Hierarchies with Hindsight**. ICLR 2019. arXiv:1712.00948.
- 核心：
  1. 多层 hierarchy，每层选 subgoal；
  2. **hindsight relabeling**：失败轨迹也重标定为“到达了某个 goal”；
  3. 嵌套 goal/时间抽象； sparse reward 下样本效率高。
- 优点：多层、稀疏奖励、hindsight；适合长 horizon。
- 限制：实现复杂、层数/目标空间敏感；训练不稳定；安全约束难。
- IVFC：多层路线/行为/控制可映射，但工程量大；P3。

## 6. 对比

| 方法 | 高层动作 | 低层 | 学习方式 | 样本效率 | 安全 | IVFC 优先级 |
|---|---|---|---|---|---|---|
| Option-Critic | option 选择 | option 内策略 | 端到端 PG | 中 | 难 | P3 |
| FeUdal | latent goal | goal-conditioned worker | PG/内在奖励 | 中 | 难 | P3 |
| HIRO | subgoal | off-policy low-level | off-policy + relabel | 高 | 外挂 | P2（HRL 首选参考） |
| HAC | nested subgoal | 多层 | hindsight + off-policy | 高（稀疏） | 外挂 | P3 |
| 当前 flat residual | 无 | 单层 PPO/SAC | on/off-policy | 高（强 base） | shield | P0 |

## 7. IVFC 映射

- **高层**：route/场景/决策 token（直行/左转/右转/跟车/减速），时间尺度 0.5–2 s 或 10–50 low-level steps。
- **低层**：10Hz residual `throttle/brake/steer`，base controller + PPO/SAC，SafetyMonitor/shield 兜底。
- **现有资产**：AutoMoT decision token 已经是高层离散动作；可直接做高层 BC/规则，不一定要端到端 HRL。
- **HRL 的潜在收益**：长路线/多路口/红绿灯的信用分配；高层可解释、可约束；低层复用。
- **HRL 的风险**：两层非平稳、subgoal 不可解释、termination 抖动、安全约束跨层、评估困难。
- **第一版不建议**：flat residual PPO α=.15 + shield 已 92.28±1.04（5 seeds），HRL 没有 mock 证据；HRL 放二期，先做“规则高层 + residual 低层”而不是端到端 option 学习。

## 8. 最小 CPU 实验（建议，不现在跑）

1. mock IVFC 加 2–3 个高层目标（target speed 5/7/9 或 lane offset -0.5/0/+0.5），每 H=10 步切换；
2. 低层用已训练的 residual PPO/SAC 或规则 base；高层用 tabular/PPO 选目标；
3. 对比 flat residual PPO；指标 reward、arrival、off-road、切换频率、jerk；
4. 若高层只学到“固定目标”或切换抖动，停止；不要直接上 CARLA。
5. 先做“规则高层 + 低层 residual”，再考虑 HIRO/Option-Critic。

## 9. 坑

1. **非平稳**：两层同时学，低层目标分布随高层变化；需要 relabeling/慢更新/分阶段训练。
2. **termination collapse**：Option-Critic 常见；需要 entropy/最低持续步数/正则。
3. **subgoal 表示**：latent goal 不可解释、难加安全约束；IVFC 应优先可解释目标（速度/车道/route）。
4. **安全跨层**：高层可能选危险目标；低层 shield 只能兜底，不能保证高层目标安全。
5. **评估**：HRL 的 reward 提升可能来自更频繁切换/更慢速度；必须看 comfort/jerk/intervention。
6. **数据**：HIRO/HAC 需要在线交互/relabeling；r16 专家轨迹只能做高层 BC，不足以端到端 HRL。
7. **算力**：两层训练比 flat 贵；CARLA 闭环更贵。

## 10. 结论

1. **HRL 是二期路线**：当前 flat residual PPO/SAC + shield 已足够；HRL 没有 mock 证据。
2. **HIRO 是 HRL 首选参考**（off-policy + relabeling），Option-Critic 适合研究 option 发现，FeUdal/HAC 更偏长 horizon/稀疏奖励。
3. **IVFC 优先“规则高层 + residual 低层”**：route/决策 token 由规则/AutoMoT 给，低层 residual RL；不要先端到端学 option。
4. 若做 HRL：先 mock 2–3 个可解释目标、固定低层、只学高层；再加低层微调；安全约束必须在高层和低层同时评估。
5. 全程 CPU/文献；未接 CARLA、未占 GPU。

## 11. 参考

- Option-Critic: https://arxiv.org/abs/1609.05140
- FeUdal Networks: https://arxiv.org/abs/1703.01161
- HIRO: https://arxiv.org/abs/1805.08296
- HAC: https://arxiv.org/abs/1712.00948
- 本地 CARLA/HRL 提及：`carla_rl_survey.md` 第 64 行；动作头/决策 token：`diffusion_policy_act_survey.md`、`ivfc_adaptation.md`


## 补充：HIQL（offline goal-conditioned RL，NeurIPS 2023）

- **HIQL**（Park/Ghosh/Eysenbach/Levine，arXiv:2307.11949，NeurIPS 2023，MIT 代码 `seohongpark/HIQL`，新实现并入 MIT 的 `seohongpark/ogbench`）是离线 **goal-conditioned** 层次 RL：一个 action-free goal-conditioned value `V(s,g)`（action-free IQL expectile）同时驱动 high-level（state as action，预测 k 步后子目标状态/潜在表示）和 low-level（条件在子目标上预测动作）AWR 策略；V 与 high-level 可用 state-only 轨迹，low-level 需动作标签；稀疏 goal reward 不需人工 reward。
- 证据：AntMaze-large 88.2±5.3、Ultra 52.9±17.4、Kitchen-mixed 67.7±6.8、CALVIN 43.8±39.5（8 seeds）；pixel Procgen/Visual AntMaze/Roboverse 最优；25% 动作标签仍大多接近 full HIQL；理论/didactic 说明子目标分解对噪声 value 更稳。限制：action-free IQL 只在确定性 dynamics 无偏，随机/部分可观测会过估；low-level 仍需动作；无 cost/shield/driving。
- 对 IVFC：reward-free 与 action-free(value/high-level) 与 r16 数据形态相关，可作 route/goal-conditioned 离线低层预训练候选；但 r16 动作缺失/需逆动力学、驾驶随机 dynamics 违背假设、goal/subgoal 定义与 safety 未解决；本地只有 random-tensor loss smoke（finite，0.54 s，非性能），排 P2/P3。详见 `hiql_survey.md`、`hiql_loss_smoke/README.md`。
