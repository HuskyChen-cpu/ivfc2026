# Safety Shield survey：Alshiekh 2018 / Dalal 2018

更新：2026-12-12  
用途：给 IVFC 的 SafetyMonitor 找论文依据，区分“训练时约束”和“执行时 shield”。  
范围：只读论文/摘要；没有实现/实验。

## 1. 为什么需要 shield

IVFC 的 residual RL 输出 3 维动作，最后经过互斥/速率限制/SafetyMonitor。shield 的作用是：

- 在策略输出不安全动作时纠正/覆盖；
- 保证执行阶段（至少近似）不违反硬约束；
- 与训练时的 Lagrangian/cost 分离：cost 影响策略，shield 是最后一道闸。

但 shield 也可能：
- 掩盖策略本身的缺陷（评估只看 shield on 会高估）；
- 因模型/规则不准而误判；
- 让策略学会“依赖 shield 擦屁股”。

## 2. Alshiekh et al. 2018：Safe RL via Shielding

- 论文：Mohammed Alshiekh, Roderick Bloem, Ruediger Ehlers, Bettina Könighofer, Scott Niekum, Ufuk Topcu. *Safe Reinforcement Learning via Shielding*. arXiv:1708.08611 (2017/2018)。
- 链接：https://arxiv.org/abs/1708.08611
- 核心：
  1. 用 **temporal logic** 表达安全规格；
  2. 从规格合成一个 reactive system（shield）；
  3. 两种放置：
     - **pre-decision**：agent 决策前，shield 给出安全动作列表；
     - **post-decision**：agent 先选动作，shield 只在会违反规格时纠正；
  4. 讨论 shield 需要满足什么条件才能保留 learner 的收敛保证；
  5. 在多个 RL 场景演示。
- 优点：有形式化安全规格；可以给出安全动作集合；理论清晰。
- 限制：
  - 规格/状态抽象通常面向离散/有限状态；直接套 CARLA 连续状态需要抽象/离散化；
  - shield 合成/验证成本高；
  - 对复杂动态障碍/多车交互，规格难写。
- 对 IVFC：适合把“红灯/车道/限速/碰撞”写成规则/自动机；第一版不必做完整 temporal logic 合成，可用规则版 SafetyMonitor。

## 3. Dalal et al. 2018：Safe Exploration in Continuous Action Spaces

- 论文：Gal Dalal, Krishnamurthy Dvijotham, Matej Vecerik, Todd Hester, Cosmin Paduraru, Yuval Tassa. *Safe Exploration in Continuous Action Spaces*. arXiv:1801.08757 (2018)。
- 链接：https://arxiv.org/abs/1801.08757
- 核心：
  1. 在策略输出后加一个 **safety layer**；
  2. 每个状态解析求解一个 **action correction** 问题（QP/闭式解），把动作投影到“不违反线性化约束”的集合；
  3. 约束模型从过去任意行为策略的轨迹中学习（线性化动力学）；
  4. 实验里保持 **零约束违反**，而 reward shaping 失败。
- 优点：连续动作、计算相对轻；可直接放在 residual 输出后；适合“动作投影”。
- 限制：
  - 依赖线性化模型/约束的准确性；模型误差会破坏保证；
  - 只处理瞬时约束，不处理长期/多步风险；
  - 投影可能显著改变动作，影响任务性能；
  - 需要可靠的状态/约束特征。
- 对 IVFC：最接近 SafetyMonitor 的“动作投影/纠正”实现；可用于 steer/lane/TTC 约束，但 CARLA 动力学非线性，需保守/规则兜底。

## 4. 两种 shield 的对比

| 维度 | Alshiekh shield | Dalal safety layer | IVFC 现状 |
|---|---|---|---|
| 规格 | temporal logic | 线性化约束 | 规则/阈值 |
| 动作 | 离散/抽象为主 | 连续 | 连续 3 维 |
| 计算 | 合成/验证重 | 每步 QP/闭式，轻 | 规则判断，轻 |
| 保证 | 规格内形式化 | 模型准确时零违反 | 工程规则，无形式化 |
| 主要风险 | 抽象/规格难 | 模型误差/保守 | 规则覆盖不足/误判 |
| 适合 | 红灯/车道/规则 | TTC/转向/速度投影 | 第一版兜底 |

## 5. 对 IVFC 的建议

1. **第一版仍用规则版 SafetyMonitor**：互斥、速率限制、车道/TTC 阈值、紧急刹车；不引入完整 temporal logic 合成。
2. 若要升级，参考 Dalal：在 residual 输出后做 **保守动作投影**（例如限制横向偏移/转向速率/TTC），但必须：
   - 只在模型可信时投影；
   - 保留规则兜底；
   - 记录 `intervention_rate`、投影前后动作差、collision/off-road。
3. **评估必须 shield on/off 两套**：只看 shield on 会高估策略；同时报告策略本身和 shield 后的指标。
4. **不要让 shield 成为训练信号**：shield 覆盖的动作不应直接当作 RL 动作；训练 cost 仍由 Lagrangian/cost critic 处理。
5. 若策略学会依赖 shield，需要加干预惩罚或 curriculum，但惩罚过大会抑制探索。

## 6. 最小验证（CPU/离线）

**已做规则 shield 回放**（`experiments/rl_algorithms/shield_replay_mock/`）：

- strong residual PPO α=.15，20 episodes，shield off/on；
- off/on reward 都是 93.5、progress 100.3、arrival 20、off-road 0；
- intervention rate 5.5%，全部是 throttle/brake mutex；speed/lateral/hard 规则 0 次；
- 说明 mock 太简单、策略本身已安全，不能把“零违规”当 shield 有效证据。

**危险策略回放**（`experiments/rl_algorithms/shield_replay_dangerous_mock/`）：

- base_weak：reward 31.3→52.1、progress 78.1→100.3、arrival 8→20、off-road 12→0，intervention 8.9%；
- random：off-road 17→1，但 reward -221.7→-386.7、progress 不升，intervention 100%；
- 结论：shield 能救可纠正的弱策略，但对完全随机策略只能减少出界，无法恢复任务。

**weak residual PPO α=.5 回放**（`experiments/rl_algorithms/shield_replay_weak_ppo_mock/`，2 seeds）：

- reward 64.2/53.4 → 72.7/72.3；
- progress/arrival/off-road 不变（都到终点、无出界）；
- intervention 33.7%/55.5%，几乎全是 speed cap + mutex；
- 说明 shield 可能变成“隐形限速控制器”，reward 提升不等于策略更安全。

后续：

- 用 weak/dangerous 策略或真实 r16 动作序列过规则 shield，制造更多违规；
- 统计 intervention rate、投影前后动作差、collision/off-road；
- 对 PPO/SAC residual 策略做 shield on/off 的离线回放；
- 不接 CARLA、不占 GPU；闭环验证必须等 SafetyMonitor 只读接入和 GPU 串行窗口。

## 7. Bias 条件下的 shield 回放（Round 100）

目录：`experiments/rl_algorithms/shield_bias_mock/`。clean residual PPO α=.15，3 seeds，20 episodes，条件 clean/lat+0.5/head+0.1/both：

| 条件 | shield off | shield on | 触发 |
|---|---:|---:|---|
| clean | 92.93 | 92.93 | 仅 mutex，0–100% |
| lat +0.5 | 77.67 | 77.67 | 仅 mutex |
| head +0.1 | 87.83 | 87.83 | 仅 mutex |
| both | 70.90 | 70.90 | 仅 mutex |

- speed/lateral/hard 规则在 bias 条件下从未触发（lat+0.5 仍低于 |lateral|>1.2）。
- 唯一触发的是 throttle/brake mutex，而 mock env 本来就会做同样处理，执行动作不变。
- 结论：**规则 shield 不是 bias 缓解手段**；intervention rate 不能当安全收益。若要在 bias 下用 shield，需先去偏观测/估计状态，或加专门的 bias 监控。
- 实现坑：eval 不能把 raw action 再喂给 residual wrapper（会二次叠加），第一版 clean 只有 78.8；已修正为 `apply_residual=False`。

## 8. 收紧 lateral 阈值（Round 101）

目录：`experiments/rl_algorithms/shield_bias_threshold_mock/`。5 种阈值，3 seeds：

| 条件 | off | standard 1.2/1.7 | mid 0.8/1.3 | tight 0.5/1.0 | very_tight 0.3/0.7 |
|---|---:|---:|---:|---:|---:|
| clean | 92.9 | 92.9 | 92.9 | 92.9 | 92.9 |
| lat +0.5 | **77.7** | **77.7** | **77.7** | 76.6 | 64.2 |
| head +0.1 | 87.8 | 87.8 | 87.8 | 87.8 | **88.2** |
| both | **70.9** | **70.9** | **70.9** | 70.6 | 26.4 |

- standard/mid 与 off 完全一致；tight 在 lat/both 略伤；very_tight 明显过纠/振荡，both 只有 55/60 到终点（无 off-road）。
- 阈值基于带 bias 的 lateral，越紧越容易把 bias 当真实偏差，sign 修正会推向另一侧。
- 结论：**收紧阈值不能把 shield 变成 bias 限幅器**；bias-aware shield 必须先去偏观测/估计状态。所有模式无 off-road。

## 9. One-step CBF filter（Round 102）

目录：`experiments/rl_algorithms/cbf_shield_bias_mock/`。用 mock 动力学预测 `lateral_next`，投影 steer 满足 `|lateral_next| ≤ half`；默认 half=1.5，3 seeds：

| 条件 | none | rule | cbf_biased | cbf_oracle |
|---|---:|---:|---:|---:|
| clean | 92.93 | 92.93 | 92.93 | 92.93 |
| lat +0.5 | 77.67 | 77.67 | 77.67 | 77.67 |
| head +0.1 | 87.83 | 87.83 | 87.83 | 87.83 |
| both | 70.90 | 70.90 | 70.90 | 70.90 |

- half=1.5 完全不触发；策略 lateral 波动小于裕度，filter 无作用。
- seed0 收紧：half=1.2 仍不触发；0.8 少量触发，oracle both 59.4；0.5 大量 `cbf_brake`，lat -39.9（15/20 arrival）、both -93.2（13/20），oracle both -241.4（2/20）。
- 结论：**one-step CBF 只保边界，不修 bias**；过紧会过刹车/振荡，oracle 去偏也救不了。默认 mock 不建议继续投入 CBF；真实 CARLA 需模型辨识 + QP + debiased 状态 + 联合 throttle/steer。所有 half 下 off-road 0。

## 10. CBF 理论：Ames et al. 2019

- 论文：Aaron D. Ames, Samuel Coogan, Magnus Egerstedt, Gennaro Notomista, Koushil Sreenath, Paulo Tabuada. *Control Barrier Functions: Theory and Applications*. ECC 2019.  
  https://arxiv.org/abs/1903.11199
- 核心：
  - 对控制仿射系统 `ẋ = f(x) + g(x)u`，定义 barrier `h(x)`，安全集 `C={x:h(x)≥0}`；
  - CBF 条件：存在 class-K 函数 α，使 `sup_u [∇h·(f+gu)] ≥ -α(h)`；
  - 把 CBF 条件作为 QP 约束，和 CLF/性能目标联合求解；可处理输入约束、高阶相对度；
  - 应用包括自适应巡航、车道保持等汽车控制。
- 对 IVFC：
  - 正确做法不是“扫 steer 看 lateral_next”，而是定义 `h(lateral)=lane_half - |lateral|`，用模型/输入约束构造 CBF-QP；
  - 需要可靠的状态估计/模型；带 bias 的 lateral 会让 CBF 约束本身偏移。
  - 我们的 one-step filter 没有 class-K 条件、没有 QP 可行性处理，属于近似，负结果不能否定 CBF 理论。

## 11. Learning CBF：Robey et al. 2020

- 论文：Alexander Robey, Haimin Hu, Lars Lindemann, Hanwen Zhang, Dimos V. Dimarogonas, Stephen Tu, Nikolai Matni. *Learning Control Barrier Functions from Expert Demonstrations*. CDC 2020.  
  https://arxiv.org/abs/2004.03315
- 核心：
  - 已知控制仿射系统 + 专家安全轨迹，学习 CBF；
  - 在 Lipschitz 平滑假设下，学习到的 CBF 可提供安全保证；
  - 若 CBF 参数化是凸的，学习问题也是凸的；
  - 用随机特征/神经网络参数化，在平面/自驾场景验证。
- 对 IVFC：
  - 如果以后有 r16 专家轨迹 + 可靠动力学模型，可以学 CBF 而不是手调阈值；
  - 但仍需状态估计/去偏；专家轨迹覆盖窄时，学到的 CBF 可能只在数据附近有效；
  - 比“固定 lateral 阈值”更有原则，但工程量/验证成本高，不是第一版。

## 12. 为什么 one-step CBF smoke 失败

| 问题 | 说明 |
|---|---|
| 不是 CBF-QP | 没有 class-K 条件、没有可行性与多约束联合优化 |
| 状态带 bias | `lateral/heading` 带偏，barrier 本身偏移；oracle 去偏也受 filter 设计限制 |
| fallback 太硬 | 无安全 steer 时直接 `brake=1`，导致过刹车/振荡 |
| 只调 steer | 没有联合 throttle/brake，未优化最小干预 |
| 模型单步 | 只预测一步，未考虑未来轨迹/延迟 |

结论：**CBF 是安全层方向，不是 bias 校准方向**；在 mock 上继续调阈值/单步 filter 收益低。若真实 CARLA 要做，先模型辨识 + 状态估计 + CBF-QP + 最小干预。

## 13. 结论

- Alshiekh 提供“规格→shield”的形式化框架；Dalal 提供“连续动作投影”的工程实现；
- IVFC 第一版用规则 SafetyMonitor 即可，不需要上完整 shield 合成；
- 若做动作投影，优先 Dalal 思路，但必须处理模型误差/保守性和 shield on/off 评估；
- 不把论文的零违反结果外推到 CARLA。
