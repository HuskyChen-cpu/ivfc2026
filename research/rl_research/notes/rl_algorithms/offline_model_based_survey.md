# Offline model-based RL survey：MOReL / MOPO / COMBO / RAMBO

快照：2026-12-14。只做文献/CPU 设计，不训练、不接 CARLA、不占 GPU。  
目的：补齐 r16 离线线里“有模型”的分支；此前只有 model-free IQL/CQL/Cal-QL/ReBRAC 和在线 model-based MPC 探针。

## 0. 一句话结论

- **MOReL / MOPO** 是“ensemble dynamics + 悲观奖励/终止”，核心是**模型不确定性校准**。
- **COMBO** 是“dynamics model + conservative value penalty”，不显式依赖不确定性，工程上更容易落地。
- **RAMBO** 是“对抗 dynamics + robust MDP”，理论最保守、训练最重，暂不优先。
- 这些方法都需要 `(s,a,r,s',done)` 和**可靠 reward**；r16 目前只有专家轨迹/特征，没有奖励/碰撞标签，**不能直接套**。第一版仍 IQL/CQL/Cal-QL/ReBRAC；model-based offline 放 P2/P3，等 r16 转移 + proxy reward 稳定后再试。
- **本地 uncertainty 校准（2 seeds）**：clean Spearman .699/.753、top/bottom 6.96×/8.29×；lat+0.5 .599/.405、2.19×/1.89×；head+0.1 **-0.182/+0.717**、0.96×/1.37×；**MOPO 的 `r-λu` 只在 clean/轻度 shift 可用，head bias 下不可靠**。

## 1. MOReL（Model-Based Offline RL）

- 论文：Rahul Kidambi, Aravind Rajeswaran, Praneeth Netrapalli, Thorsten Joachims. **MOReL: Model-Based Offline Reinforcement Learning**. NeurIPS 2020. arXiv:2005.05951.
- 代码：官方 TensorFlow 实现；CORL/d3rlpy 无标准实现。
- 核心：
  1. 用离线数据训练 **ensemble dynamics**；
  2. 用 ensemble disagreement 构造 **pessimistic MDP (P-MDP)**：奖励按不确定性惩罚，高不确定区域可提前终止/加罚；
  3. 在 P-MDP 上用 model-free RL（如 SAC）优化；
  4. 给出 PAC-style 保证，误差项与模型误差/覆盖相关。
- 优点：把“模型不确定”显式写进 MDP，理论清晰；D4RL/Atari 有结果。
- 限制：ensemble 训练/调参成本高；不确定性阈值敏感；对 reward 质量敏感；实现不是 d3rlpy 一行能跑。
- IVFC：如果有可靠 reward 和足够覆盖，可做 MOPO/MOReL-lite；当前 r16 不满足。

## 2. MOPO（Model-based Offline Policy Optimization）

- 论文：Tianhe Yu, Garrett Thomas, Lantao Yu, Stefano Ermon, James Zou, Sergey Levine, Chelsea Finn, Tengyu Ma. **MOPO: Model-based Offline Policy Optimization**. NeurIPS 2020. arXiv:2007.03141.
- 代码：官方 PyTorch（tianheyu927/mopo）；CORL 归档仓库只有 CQL/IQL/EDAC/ReBRAC 等，**没有 MOPO**；需要独立环境 + d4rl/MuJoCo。
- 核心：
  1. ensemble dynamics（通常 5–7 个模型）；
  2. 不确定性 `u(s,a)` 用 ensemble 的 max/std/disagreement；
  3. 奖励惩罚：`r' = r - λ u(s,a)`；
  4. 从真实离线状态出发做**短 model rollout**（H=1–5），与真实数据混合训练 SAC；
  5. 理论 bound 显示：模型误差越大，需要越强的 λ。
- 优点：比 MOReL 更简单，短 rollout 降低复合误差；D4RL 强 baseline。
- 限制：λ 敏感；不确定性在 OOD 区域可能校准不好；ensemble 训练成本高；需要 reward。
- IVFC：最值得先试的 model-based offline 版本；但仍排在 CQL/IQL 之后。

## 3. COMBO（Conservative Offline Model-Based Policy Optimization）

- 论文：Tianhe Yu, Aviral Kumar, Rafael Rafailov, Aravind Rajeswaran, Sergey Levine, Chelsea Finn. **COMBO: Conservative Offline Model-Based Policy Optimization**. NeurIPS 2021. arXiv:2102.08363.
- 代码：官方 PyTorch；CORL 归档仓库**没有 COMBO**；需要独立环境。
- 核心：
  1. 学一个 dynamics model；
  2. 用真实数据 + model rollout 训练 actor/critic；
  3. 在 Q 目标上加 **conservative penalty**（类似 CQL），压低 OOD 动作的 Q；
  4. 不显式依赖 ensemble uncertainty，工程上比 MOPO 少一个不确定性校准环节。
- 优点：value conservatism 比 reward penalty 更直接；对模型不确定性不敏感；D4RL 强。
- 限制：保守性过强会伤 reward；模型偏差仍会传播；需要 reward 和覆盖。
- IVFC：如果 r16 的 proxy reward 可靠，COMBO 比 MOPO 更容易实现；但仍需先有转移数据。

## 4. RAMBO（Robust Adversarial Model-Based Offline RL）

- 论文：Marc Rigter, Bruno Lacerda, Nick Hawes. **RAMBO: Robust Adversarial Model-Based Offline Reinforcement Learning**. NeurIPS 2022. arXiv:2107.00661.
- 代码：官方实现；CORL 无标准入口。
- 核心：
  1. dynamics model 与 value function **对抗训练**：模型尽量产生让当前 policy 价值变差的轨迹；
  2. 在 robust MDP 上优化，等价于对模型误差做最坏情况保守；
  3. 不需要显式 uncertainty penalty。
- 优点：对模型误差更鲁棒；理论上是 robust MDP。
- 限制：对抗训练不稳定、计算重；超参多；D4RL 结果好但复现成本高。
- IVFC：P3；当前数据/算力不适合。

## 5. 对比

| 方法 | 模型 | 保守机制 | 需要 reward | 实现难度 | IVFC 优先级 |
|---|---|---|---|---|---|
| MOReL | ensemble dynamics | pessimistic MDP / 不确定性惩罚+终止 | 是 | 高 | P3 |
| MOPO | ensemble dynamics | `r - λu(s,a)` + 短 rollout | 是 | 中高 | P2（model-based 首选） |
| COMBO | 单/ensemble dynamics | conservative Q penalty | 是 | 中 | P2（工程更简单） |
| RAMBO | adversarial dynamics | robust MDP / 对抗训练 | 是 | 高 | P3 |
| 我们已有：MLP ensemble + CEM MPC | 3-model bootstrap | ensemble mean/pessimism | 否（mock reward） | 低 | 仅探针 |

补充：本地 `mb_mpc_ensemble_mock` 的 3-model bootstrap 只把 base 80.3 提到 85.5，pessimism 85.1（无收益），仍远低于 PPO 92.9；说明** ensemble 有帮助，但不确定性校准/模型偏差才是瓶颈**，不能把“加 ensemble”当成免费提升。

## 6. 对 IVFC 的落地条件

### 6.1 前置数据

- 必须先把 r16 构造成 `(s,a,r,s',done)`：动作反推、BEV/低维特征、proxy reward、done/碰撞标签；
- 必须有**覆盖**：专家轨迹只覆盖窄分布，model-based 在 OOD 区域会放大误差；
- 必须有**可靠 reward**：MOReL/MOPO/COMBO/RAMBO 都直接优化 reward；proxy reward 错了，model-based 只会更快利用它。
- 当前 r16 只有专家轨迹/特征，没有奖励/碰撞标签；这一步未完成前，model-based offline 不应启动。

### 6.2 最小实验（CPU，建议顺序）

1. 用 `r16_transitions` 的合成转移做 sanity check：ensemble dynamics 的 holdout MSE、uncertainty 与真实 error 的相关性；
2. 在 mock IVFC 上收集 32k–100k transitions（已有 `mb_mpc_*` 经验）；
3. 训练 5-model ensemble（MLP 256），预测 `Δobs` + reward；
4. MOPO-lite：从真实状态做 H=1–5 rollout，`r - λu`，λ 扫 0/0.1/0.3/1.0；
5. 与 model-free IQL/CQL/BC、以及“只用真实数据”的 SAC 对比；
6. 评估：holdout MSE、Q-ranking、闭环 reward/arrival/off-road；不要只看训练 loss。

### 6.3 停止条件

- ensemble uncertainty 与真实 error 相关性低（<0.3）→ 先修模型/特征，不要上 MOPO；
- model rollout 的 reward 明显高于真实数据分布 → 典型 reward hacking，停止；
- 闭环 reward 低于 model-free baseline → 记录负结果，回到 CQL/IQL。

## 7. 坑

1. **model-based offline 不是“更省数据”的免费午餐**：ensemble、rollout、保守惩罚都增加计算；数据覆盖不足时比 model-free 更脆。
2. **reward 质量是一切前提**：r16 没有 reward/碰撞标签，proxy reward 的偏差会被 model 放大。
3. **不确定性校准难**：ensemble disagreement 在 OOD 区域不一定可靠；本地 MPC 的 pessimism 无收益就是例子。
4. **短 rollout 很关键**：H 越大复合误差越大；MOPO 的 H=1–5 是有原因的。
5. **COMBO 的 conservative penalty 会压 Q**：过强会伤 reward，必须扫系数/早停。
6. **RAMBO 对抗训练不稳定**：不建议在数据/算力不足时先试。
7. **实现成本**：d3rlpy 2.8.1 没有 MOPO/COMBO/MOReL/RAMBO；CORL 归档仓库只有 CQL/IQL/EDAC/ReBRAC 等，没有这四种；官方代码依赖 d4rl/MuJoCo，需要独立环境。
8. **不能把 model-based 的 toy MPC 结果当成 offline RL 证据**：本地 `mb_mpc_*` 只是在线 MPC 探针，不是 MOPO/COMBO。

## 8. 结论

1. **r16 现阶段仍先做 model-free 离线**：IQL/TD3+BC/CQL/Cal-QL/ReBRAC；先把转移、reward、done、覆盖做对。
2. **model-based offline 排 P2/P3**：MOPO 作为第一候选，COMBO 作为工程简化候选；MOReL/RAMBO 暂不优先。
3. **不要直接套 D4RL 代码**：官方 MOPO/COMBO 实现依赖 d4rl/MuJoCo；CORL 归档仓库没有 MOPO/COMBO，和 IVFC 的 CARLA/r16 数据不兼容。
4. **最小验证顺序**：holdout dynamics MSE → uncertainty-error 相关性 → MOPO-lite mock → 再考虑真实 r16。
5. 全程 CPU/文献；未接 CARLA、未占 GPU。

## 9. 本地 uncertainty 校准探针（2026-12-14）

`experiments/rl_algorithms/mb_uncertainty_calibration_mock/`：30k mock transitions、5-model bootstrap、按 episode holdout、2 seeds。

| 条件 | Spearman(std, error) | top/bottom error | 备注 |
|---|---:|---:|---|
| clean | **0.699 / 0.753** | **6.96× / 8.29×** | 同分布可用 |
| lat+0.5 | 0.599 / 0.405 | 2.19× / 1.89× | 相关性下降 |
| head+0.1 | **-0.182 / +0.717** | 0.96× / 1.37× | 逐 seed 翻转，不可用 |
| noise0.1 | 0.99 / 0.99 | 32× / 39× | 数值爆炸，无意义 |

- clean 上 ensemble mean MSE 0.01405/0.01482 vs single 0.01686/0.01973（约 -17%/-25%）。
- **MOPO 的 `r-λu` 前提只在 clean/轻度 shift 成立；systematic heading bias 下 uncertainty-error 排序失效。**
- 对 r16：先按 case/场景 holdout 复现该探针；不达标就优先 COMBO（conservative Q）或 model-free，不要直接上 MOPO。
- 日志：`run.log`、`run_seed1.log`。

### 9.1 本地一步 model-aug CQL（中性/负结果）

`experiments/rl_algorithms/model_aug_cql_mock/`：19.7k real + 20k 一步 3-model ensemble dynamics transitions，d3rlpy CQL 3k、10 episodes。

- real-only 与 real+model 的 reward/cost/progress **逐位相同**（37.79/33.4/84.8）。
- 一步模型增广无可测收益；可能 CQL 策略塌缩或模型数据无新信息。
- 不是 COMBO/MOPO：没有 policy rollout、conservative Q on model data、uncertainty penalty。
- 结论：先做 dynamics holdout MSE/uncertainty，再多步/策略内 rollout；不要把一步增广当 model-based offline 证据。

## 10. 参考

- MOReL: https://arxiv.org/abs/2005.05951
- MOPO: https://arxiv.org/abs/2007.03141
- COMBO: https://arxiv.org/abs/2102.08363
- RAMBO: https://arxiv.org/abs/2107.00661
- 本地 model-based 探针：`notes/rl_algorithms/model_based_survey.md` 第 6–8 节、`experiments/rl_algorithms/mb_mpc_*`
- 本地离线线：`notes/rl_algorithms/offline_rl_survey.md`
