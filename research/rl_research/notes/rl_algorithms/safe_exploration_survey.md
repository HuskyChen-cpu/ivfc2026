# Safe exploration survey：Recovery RL / Conservative Safety Critics

更新：2026-12-13  
范围：安全探索、学习型 recovery/shield、保守 safety critic；只读论文，不跑 CARLA。  
目的：为 IVFC 的规则 shield 找“学习型替代/补充”，并判断需要什么数据与代价。

## 1. 问题

IVFC 当前安全层是规则 SafetyMonitor（限速/横向/急刹/mutex）。它的优点是便宜、可解释；缺点是：

- 阈值手工设定，bias/分布偏移下可能不触发或过触发；
- 不学习“未来风险”，只看当前状态；
- 不能主动 recovery，只会覆盖动作。

安全 RL 的三种路线：

1. **约束优化**：Lagrangian/CPO（OmniSafe 线），把 cost 放进优化；
2. **shield/filter**：规则或 CBF，覆盖危险动作；
3. **学习型 safety critic + recovery policy**：预测未来违规概率，风险高时切换到 recovery 策略。

本 survey 覆盖第 3 类的两篇代表工作。

## 2. Recovery RL（RA-L / ICRA 2021）

- 论文：Brijen Thananjeyan, Ashwin Balakrishna, Suraj Nair, Michael Luo, Krishnan Srinivasan, Minho Hwang, Joseph E. Gonzalez, Julian Ibarz, Chelsea Finn, Ken Goldberg. *Recovery RL: Safe Reinforcement Learning with Learned Recovery Zones*. RA-L / ICRA 2021.  
  https://arxiv.org/abs/2010.15920  
  代码：https://github.com/abalakrishna123/recovery-rl
- 核心：
  - 用**离线违规数据**先学 safety critic `Q_risk(s,a)`，估计未来 constraint violation 概率；
  - 任务策略只优化 reward；recovery 策略优化“降低 risk”；
  - 在线执行时，risk 低于阈值用任务策略，高于阈值切 recovery；
  - recovery 策略可以是 model-free，也可以用 learned dynamics + MPC。
- 结果：
  - 6 个仿真域（导航/操作/视觉导航）+ 真实机器人避障；
  - 相比 5 个约束 RL/奖励塑形基线，约束违反与任务成功的 tradeoff 好 2–20×（真实 3×）；
  - 对 `γ_risk` 等超参相对不敏感（论文范围内）。
- 假设/限制：
  - 需要离线违规数据/可查询的 constraint 标签；
  - 没有形式化安全保证；
  - 阈值决定任务/recovery 切换频率，过保守会伤任务；
  - recovery 策略本身也要训练/验证。
- 对 IVFC：
  - 如果 r16/CARLA 能收集**碰撞/出界/急刹**的离线片段，可以学 risk critic；
  - recovery 可以是“减速回中/靠边停车”策略，而不是硬 brake；
  - 但 CARLA 违规数据昂贵，且 recovery 策略在闭环中可能引入新风险；
  - 第一版仍用规则 shield，学习型 recovery 作为二期。

## 3. Conservative Safety Critics（ICLR 2021）

- 论文：Homanga Bharadhwaj, Aviral Kumar, Nicholas Rhinehart, Sergey Levine, Florian Shkurti, Animesh Garg. *Conservative Safety Critics for Exploration*. ICLR 2021.  
  https://arxiv.org/abs/2010.14497
- 核心：
  - 用 conservative Q-learning 训练 safety critic，**高估**失败概率；
  - 把“失败概率 ≤ χ”作为 chance constraint，用 primal-dual 更新策略；
  - 对策略更新加 KL 约束，限制状态分布漂移；
  - 理论上给出训练期间失败概率上界/收敛性（不差于标准 RL 的渐近性能）。
- 结果：
  - 5 个仿真域（导航/操作/ locomotion，含 car navigation）；
  - 相比 prior safe exploration，灾难失败率最多降低 50%；
  - 任务性能有竞争力。
- 假设/限制：
  - 需要稀疏/二值 failure indicator；
  - CMDP + conservative critic；保守性可能伤任务；
  - 理论上界依赖函数逼近误差；实验中仍有非零失败。
- 对 IVFC：
  - 可把碰撞/出界/闯红灯作为 failure indicator；
  - r16 数据覆盖窄时，保守 critic 可能过度保守或只在数据附近有效；
  - 与 Cal-QL/IQL 的 conservative 机制相近，可复用 d3rlpy/离线经验；
  - 仍需在线验证，不能只看离线指标。

## 4. 相关：TU-Recovery（2023）

- 论文：Haoyu Wang, Xin Yuan, Qinqing Ren. *Learning to Recover for Safe Reinforcement Learning*. arXiv:2309.11907（2023）。
- 要点：三阶段架构，先学 safety critic + recovery policy，再任务训练；指出 task/recovery 策略不一致的“adversarial phenomenon”，用 auxiliary reward 缓解；机器人导航实验。
- 对 IVFC：更接近工程落地，但仍需 failure 数据和闭环调参；暂列参考。

## 5. 与规则 shield 的对比

| 维度 | 规则 shield | Recovery RL | CSC |
|---|---|---|---|
| 需要数据 | 无 | 离线违规数据 | failure indicator + 在线/离线 |
| 需要模型 | 无 | 可选（model-free 也可） | 无（critic） |
| 安全保证 | 规则内可解释 | 无形式保证 | 概率上界（假设下） |
| 计算 | 极低 | 中（risk critic + recovery） | 中（conservative critic + dual） |
| 过保守风险 | 阈值手工 | 切换阈值 | 保守 critic |
| IVFC 第一版 | **推荐** | 二期 | 二期/离线 |
| 主要风险 | bias/阈值失效 | 违规数据贵、recovery 新风险 | 数据覆盖窄、保守伤任务 |

## 6. 对 IVFC 的建议

1. **第一版保留规则 shield + 工程校准**：没有违规数据前，学习型 recovery/critic 没有可靠训练信号。
2. **先收集 failure 数据**：在 mock/CARLA 小窗口记录 off-road、碰撞、急刹、闯红灯片段；至少覆盖 `(s,a,cost)`。
3. **mock 上做 Recovery RL-lite**：
   - safety critic 输入 `(obs, action)`，输出未来 N 步 cost 概率；
   - recovery 策略目标是最小化 cost + 保持 progress；动作空间与 residual 相同；
   - 切换阈值扫 0.1/0.3/0.5；与规则 shield、无 shield 对比；
   - 3 seeds，评估 reward/off-road/arrival/intervention。
4. **CSC 作为离线对照**：用 d3rlpy 的 conservative critic 思路，先看 r16 合成转移上的 failure 概率排序，不直接上 CARLA。
5. **不要把 recovery 做成硬 brake**：Round 102 CBF 的 `brake=1` fallback 已证明会过刹车/振荡；recovery 要平滑、可学习、有最小干预。
6. **安全指标优先**：off-road/碰撞/红灯 > reward；intervention rate 不能单独当安全收益。

## 7. 链接

- Recovery RL: https://arxiv.org/abs/2010.15920 ；代码 https://github.com/abalakrishna123/recovery-rl
- Conservative Safety Critics: https://arxiv.org/abs/2010.14497
- TU-Recovery: https://arxiv.org/abs/2309.11907
- Offline safe RL（COptiDICE/PDCA/Semi-gradient DICE）：`offline_safe_rl_survey.md`


## 补充（2026-12-15）：通用探索 / 课程学习 survey

- 安全探索（Recovery RL/CSC）之外，新增 `exploration_curriculum_survey.md`：ε-greedy/tie-break/optimistic init、count-based/UCB/EX2、NoisyNets、ICM、RND、DIAYN、Plan2Explore、Go-Explore；课程学习（learning progress、GoalGAN、ADR、PLR、teacher-student）。
- 本地 12 状态稀疏链 smoke（`exploration_chain_smoke/`，3 seeds，0.48 s）：baseline（确定性 tie）全 0；random_tie 50 ep 全成功；ucb_count 100 ep 全成功；仅 toy、非 RND/ICM。
- IVFC 结论：brake-required 的 PPO seed 双峰/稀疏 stop 先用任务先验（throttle 切 0 + distance prior + early + cap）和 actionability 检查；探索 bonus/自动课程排 P3；安全关键任务上 intrinsic reward/随机探索有风险，必须配 shield/约束；课程需在目标分布评估、不能替代 final-distribution 训练。
