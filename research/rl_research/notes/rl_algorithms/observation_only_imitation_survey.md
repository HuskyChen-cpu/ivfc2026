# 从观测模仿 / 逆动力学 / 潜在动作 survey（2026-12-15 补充）

## 1. 为什么看这个

r16 目前**缺少原始控制动作**（只有轨迹/特征，动作需反推代理）；之前调研的离线 RL、Q-chunking/DQC、DSRL/DPPO、HIQL low-level、偏好/IRL 等都不同程度依赖动作标签或环境交互。另一条直接相关的路线是 **imitation from observation（IfO）/ behavioral cloning from observation（BCO）/ inverse dynamics model（IDM）/ latent action pretraining**：

- 用少量/或没有动作标签的数据，从状态转移或视频中推断动作或潜在动作；
- 对 IVFC：理论上可从 r16 的 state-only 轨迹 + 少量带动作数据（CARLA/mock/controller logs）恢复控制/潜在动作，缓解动作缺失。

## 2. 主要方法

### 2.1 BCO：Behavioral Cloning from Observation

- 论文：Torabi, Warnell, Stone，*Behavioral Cloning from Observation*，**IJCAI 2018**，arXiv:1805.01954。
- 两阶段：
  1. **探索阶段**：智能体用随机/探索策略执行，记录带动作标签的 `(s_t, a_t, s_{t+1})`，训练 **inverse dynamics model (IDM)** `f(s_t, s_{t+1}) → a_t`；
  2. **模仿阶段**：对只有观测（无动作）的专家演示用 IDM 推断 `â_t = f(s_t, s_{t+1})`，再用 `(s_t, â_t)` 训练 BC policy。
- 优点：简单、无需环境 reward、只需少量 exploration action labels；对确定性 dynamics 动作可辨识时有效。
- 限制：**动作可辨识性**依赖动力学/覆盖；随机 dynamics 下 `(s,s')` 到 `a` one-to-many，IDM 只能估条件均值/多模态；探索分布与专家分布 shift；IDM 误差会累积到 BC/闭环；需要至少一部分带动作数据；无 reward/cost。

### 2.2 VPT / IDM 伪标注大规模视频

- 论文：Baker et al.，*Video PreTraining (VPT): Learning to Act by Watching Unlabeled Online Videos*，2022，arXiv:2206.11795；代码 `openai/Video-Pre-Training`（本线未装）。
- 三段式：
  1. 小规模 contractor 标注数据（带键盘/鼠标动作）训练 IDM；
  2. 用 IDM 给大量无动作 YouTube 视频打伪动作标签；
  3. 在伪标注视频上训练 BC policy（行为克隆），可进一步 RLHF/RL 微调。
- 关键：少量精确对齐的动作标注 + 大规模无动作观察数据可放大；IDM 必须能处理视觉/时序；仍是模仿/预训练框架，需要 reward/RL 做目标改进；依赖大规模视频/算力。

### 2.3 LAPO：从纯观测学习 latent actions / policies

- 论文：Schmidt & Jiang，*Learning to Act without Actions*（**LAPO: Latent Action Policies from Observation**），**ICLR 2024 spotlight**，arXiv:2312.10812；代码 `schmidtdominik/LAPO`（本线未装）。
- 主张：**不需要任何动作标签**也能从视频/状态转移中学到 latent action 信息（latent-action policies、world models、inverse dynamics models 纯从观测恢复；在 procedurally-generated 环境中能恢复真实动作空间结构）。
- 用法：先在无动作视频上预训练 latent action 模型/latent policy；再用少量带动作标签的数据离线微调，或用 online reward 微调 latent-action policy 到专家级。
- 与 BCO/VPT 区别：不要求先用 IDM 给所有数据伪标注真实动作；学习 latent actions 作为中间表示，之后再用小标注数据/在线 RL 对齐物理动作/任务。
- 限制：latent action 与真实控制不一定 1:1 对应（可能学到可控因素/多模态/抽象技能），解码到 throttle/brake/steer 需要少量标注或在线交互；世界模型/表征质量依赖数据；reward/cost 仍需外部；计算/视频数据规模大、代码/环境复杂。

### 2.4 相邻路线

- **GAIfO / IfO**（generative adversarial imitation from observation）：只在 observation 上用对抗判别器匹配专家状态转移；训练不稳定、需要专家/策略交互。
- **LS-IQ**（arXiv:2303.00599，见 `inverse_rl_reward_learning_survey.md`）：用 inverse dynamics model 从 observation-only 轨迹学 IRL reward；同样需动作数据训练逆动力学/假设。
- **latent action / world model pretraining**（LAPO 及后续）与 VLA/视频预训练相连；IVFC 数据规模/模态不同，不直接搬。

## 3. 关键坑 / 理论边界

1. **可辨识性（identifiability）**：同一 `(s_t,s_{t+1})` 可能由多个动作或 dynamics 噪声导致；确定性/低噪声且动作对转移有区分时 IDM 才有意义；随机/部分可观测（驾驶有感知噪声、交通随机性、遮挡）会导致 one-to-many，IDM 误差/多模态问题。
2. **探索/专家分布 shift**：BCO 在随机探索数据上训 IDM，专家访问的状态/动作不同；需要探索覆盖专家动作范围；离线 RL/BC 的 covariate shift 仍存在。
3. **误差累积/闭环**：IDM 动作误差进入 BC，闭环会放大；本地 deterministic point-mass toy 上 BC inferred 接近 oracle，但高维/噪声/多步误差更大。
4. **latent action 语义/解码**：LAPO 的 latent actions 不一定对应物理动作；要执行/接安全 shield/动作接口，必须有解码器或少量带动作数据对齐；latent action 维度/可控性需验证。
5. **无 reward/cost**：从观测只能推动作/表征，不能自动获得任务 reward、collision/off-road cost；r16 缺 reward/cost 的阻塞依然存在。
6. **规模/工程**：VPT/LAPO 依赖大规模视频/算力/分布式训练；本线无 GPU/CARLA；容易在 toy 上忽略真实难度。

## 4. 对 IVFC 的适用性

**潜在用途**

1. **缓解 r16 无原始动作**：r16 轨迹/特征 + 少量带动作数据（CARLA/mock/controller 日志或少量人工控制）可以：
   - 用 **BCO/IDM** 在带动作探索/CARLA 数据上训练 `s,s'→a`，给 r16 state-only 轨迹伪标注代理动作（需验证 IDM 在 r16 域的一致性）；
   - 用 **LAPO** 风格从 state-only 轨迹预训练 latent action/world model/policy，再用少量带动作数据解码到 throttle/brake/steer 或在线 RL 微调；
   - 与 **HIQL** action-free value/high-level 结合：latent action/value 抽象层 + 少量动作解码低层。
2. **动作接口**：IVFC 动作是已知 3 维（throttle/brake/steer），连续且受控制器/物理约束；比 VPT 键盘鼠标/机器人高维更窄，理论上 IDM 可能更可行（但仍受随机 dynamics/延迟/液压/控制频率影响）。
3. **评估**：动作推断误差 + 闭环 state/goal 误差 + safety/comfort 指标一起看；不能只看 BC action MSE（toy 中噪声下闭环距离对 IDM 误差不敏感）。

**阻塞 / 风险**

1. **r16 本地不可用 + 没有带动作对齐数据**：BCO/VPT 至少需要一小份动作标注数据来训 IDM；r16 只有轨迹/特征，动作需代理反推；CARLA 闭环 adapter/GPU 窗口未具备（主闭环占 GPU，不能抢）；mock env 可造动作数据但到 r16/CARLA 有域差。
2. **驾驶随机/部分可观测**：交通参与者、传感器噪声、执行器延迟使 `(s,s')→a` 多模态；IDM 需要概率/多模态模型/隐变量；简单回归会平均化/偏差；LAPO latent actions 需 ground-truth 验证/对齐。
3. **误动作安全风险**：伪标注/推断动作错误会让 BC/离线 RL 学到危险动作；驾驶安全不可仅靠 IDM 自洽；需要 shield/失败数据/人工审计。
4. **reward/cost 仍缺**：观测模仿只解决动作（或表征），不解决 reward/collision/off-road 标签；离线 RL/风险敏感/安全仍需奖励/成本来源。
5. **规模/框架**：LAPO/VPT 代码复杂、需视频/GPU；本线仅 CPU 小 toy；benchmark 不是驾驶；无 CARLA。

**结论（P3）**：从观测模仿/逆动力学是解决 **r16 动作缺失**最有针对性的方向之一，但需要少量动作标注/CARLA/mock 对齐数据和可验证动力学；r16 当前既无动作也无 reward/cost，且驾驶随机 dynamics 增加可辨识性难度。第一版仍用现有 proxy action/BC/mock；后续若做：先在 mock/CARLA 小数据上验证 IDM 推断动作误差与闭环安全，再考虑 LAPO 风格 latent action 预训练；不能替代 cost/failure 数据与 shield。

## 5. 本地 CPU smoke

`experiments/rl_algorithms/bco_inverse_dynamics_smoke/`：2D point-mass（状态 [x,y,vx,vy]、动作 2 维 [-1,1]），动力学 `pos'=pos+0.1*vel`、`vel'=0.9*vel+0.5*tanh(a)`（可选过程噪声 σ=0 或 .05）；专家 PD `a=clip(1.5*(-pos)-1.0*vel,-1,1)`。20k 随机探索带动作数据训 IDM；300 条 observation-only 专家转移用 IDM 推断动作，再训 BC（与 oracle BC 对照）；3 seeds。**合成 toy，不是官方 BCO/VPT/LAPO/IVFC。**

| 动力学 | IDM rand MSE | IDM expert MSE | BC(true) MSE | BC(inferred) MSE | BC(inferred) 闭环 dist | expert dist |
|---|---:|---:|---:|---:|---:|---:|
| deterministic | 0.0021 | 0.0033 | 0.0013 | 0.0041 | 0.043 | 0.035 |
| stochastic noise=.05 | 0.0159 | **0.0182** | 0.0013 | 0.0063 | 0.042 | 0.035 |

- 全部 finite；6 次训练总 **10.90 s** CPU。
- 确定性下 IDM 几乎恢复专家动作、BCO BC 接近 oracle；随机动力学下 IDM MSE 升约 5.5×（one-to-many/噪声），BC inferred 仍尚可（PD 平滑/toy 简单），闭环最终距离对 IDM 误差不敏感 → 不能只看闭环距离/简单 toy 断言 IDM 可靠。
- 详见 `experiments/rl_algorithms/bco_inverse_dynamics_smoke/README.md`。

## 6. 参考

- Torabi, Warnell, Stone, *Behavioral Cloning from Observation* (BCO), IJCAI 2018, https://arxiv.org/abs/1805.01954
- Baker et al., *Video PreTraining (VPT): Learning to Act by Watching Unlabeled Online Videos*, 2022, https://arxiv.org/abs/2206.11795 ；代码 https://github.com/openai/Video-Pre-Training
- Schmidt & Jiang, *Learning to Act without Actions* (LAPO), ICLR 2024 spotlight, https://arxiv.org/abs/2312.10812 ；代码 https://github.com/schmidtdominik/LAPO
- LS-IQ（observation-only inverse dynamics IRL）：https://arxiv.org/abs/2303.00599
- 本线相关：`inverse_rl_reward_learning_survey.md`（IQ-Learn/LS-IQ）、`imitation_survey.md`（BC/DAgger/GAIL）、`hiql_survey.md`（action-free value/high-level）、`r16_transitions/README.md`（r16 proxy actions 假设）
