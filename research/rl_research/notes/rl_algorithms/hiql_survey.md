# HIQL：Offline Goal-Conditioned RL with Latent States as Actions（NeurIPS 2023）

## 1. 元信息

- 论文：**HIQL: Offline Goal-Conditioned RL with Latent States as Actions**（Hierarchical Implicit Q-Learning），Seohong Park, Dibya Ghosh, Benjamin Eysenbach, Sergey Levine，**NeurIPS 2023**。
- arXiv：**2307.11949**（v1 2023-07-22；v4 2024-03-10）。
- 项目页：https://seohong.me/projects/hiql/
- 官方代码：https://github.com/seohongpark/HIQL （**MIT**；JAX；已更新：2024-12-01 起推荐用 OGBench 仓库中更干净的 HIQL/GCBC/GCIVL/GCIQL/QRL/CRL 实现，https://github.com/seohongpark/ogbench 也是 MIT；本线只读论文/README，**未安装运行**）。
- 定位：**offline goal-conditioned RL（GCRL）**，从无任务 reward 的离线轨迹（可含 action-free 状态轨迹）学 goal-reaching policy；不是 driving，不是约束/安全 RL；但 **reward-free / action-free 特性与 r16 的 reward/动作缺失直接相关**。

## 2. 解决什么问题

- Goal-conditioned RL 可以用大量无 reward 数据自监督训练：给定目标 g，学 π(a|s,g) 到达 g；但 **长时程目标的价值函数 V(s,g) 很难估准**，且离目标越远噪声越大。
- Flat 策略 π(a|s,g) 直接对所有动作做 AWR；当 V(s,g) 有噪声时，远目标处动作间价值差很小、容易被噪声淹没，策略选错。
- 层次化思路：先选一个 **k 步后的中间子目标（subgoal）**，再执行动作到达子目标。子目标间价值差比单步动作间大得多，价值信号信噪比更高；近距离子目标的价值也更容易估准。
- 关键设计：**high-level 的动作空间就是状态空间**（state as action）——高层直接输出（潜在表示的）子目标状态 `s_{t+k}`，低层输出到达该子目标的 primitive action；两层都从**同一个 goal-conditioned value V** 抽取，不需要单独的训练目标/额外网络。

## 3. 方法/损失

### 3.1 Action-free goal-conditioned IQL value

Goal space G = S；稀疏 goal reward `r(s,g) = 0 if s==g else -1`；数据 `D`（带动作）+ 可选 `D_S`（state-only 轨迹）。HIQL 用 action-free IQL 学 `V_θ(s,g)`（不需要动作）：

```text
L_V(θ) = E_{(s,s') ~ D_S, g ~ p(g|τ)} [ L_τ²( r(s,g) + γ V_target(s',g) - V_θ(s,g) ) ]
```

其中 `L_τ²(x) = |τ - 1(x<0)| x²` 是 expectile loss（τ∈[0.5,1)），`V_target` 是延迟 target network。论文目标采样：**future 0.5（Geom(1-γ)）、random states 0.3、current state 0.2**（Ghosh et al. 2023）。

- 不需要 task reward；只需要状态轨迹（可无动作）。
- **限制**：action-free IQL 在**确定性 dynamics** 下无偏；在随机/部分可观测环境中会过估价值（把噪声当成可控动作的结果），论文明确列为 limitation。

### 3.2 层次策略抽取（同一 V，AWR）

从同一个 V 学两个策略（Eq. 6/7）：

```text
J_h(θ_h) = E_{s_t, s_{t+k}, g} [ exp(β · Ã_h(s_t, s_{t+k}, g)) · log π_h(s_{t+k} | s_t, g) ]
J_l(θ_l) = E_{s_t, a_t, s_{t+1}, s_{t+k}} [ exp(β · Ã_l(s_t, a_t, s_{t+k})) · log π_l(a_t | s_t, s_{t+k}) ]
```

简化 advantage（Eq. 10/11，论文实验用）：

```text
Ã_h = V(s_{t+k}, g) - V(s_t, g)       # high-level: 子目标对比当前状态
Ã_l = V(s_{t+1}, s_{t+k}) - V(s_t, s_{t+k})   # low-level: 动作对比子目标价值
```

- 高层输出 **子目标状态**（或 latent 表示 `z_{t+k}=φ(s_{t+k})`）；
- 低层条件在 **子目标** 而不是最终 goal 上；只需学局部动作，较容易；
- 训练目标采样（Appendix A）：先采轨迹和时刻 t；高层以 0.7 从轨迹未来状态均匀采 g、设置 target subgoal `s_{min(t+k,tg)}`，或 0.3 从数据集随机采 g、target subgoal `s_{min(t+k,T)}`；低层 input subgoal 为 `s_{min(t+k,T)}`；k 是超参（AntMaze/Kitchen k=25、AntMaze-Ultra k=50、Procgen/Roboverse k=3）。
- **表示学习（可选）**：用 value function 中间层作 goal representation `φ([g,s])`（10 维归一化），
  `V(s, φ([g,s]))`；高层预测 `z_{t+k}=φ(s_{t+k})`，低层输入 z；pixel/操作任务中表示很重要；state-based 也可不用 repr。
- 论文超参：HIQL 用 `(γ, β, τ) = (0.99, 1, 0.7)`；evaluation 时**每一步都同时查询 high 和 low**（不做长时间开环 subgoal 固定；论文说固定多步影响不大）；离散动作评估用 ε-greedy 0.05。
- Algorithm 1：先训 V（可用 action-free 数据），再训 high-level（可用 state-only），最后训 low-level（需要动作标签）；三个目标分离。

### 3.3 理论直觉

- 论文用 1-D toy / GridWorld（Fig 2–4）证明：当 V̂(s,g) 有噪声时，flat 策略在离目标远的状态误差大；层次策略先用高层选中间子目标、低层只对近目标选动作，误差界更低（Proposition 4.1）。
- 假设：理论分析假设每个 V(s,g) 的噪声独立；连续状态/smooth function approximator 下可能不成立（论文 limitation）。
- 价值噪声随 state-goal 距离增大是 Procgen Maze 实证（Fig 8）；HIQL 对远目标（dist≥50）策略准确率提升更大。

## 4. 论文证据

**环境**（8 random seeds，均值 ± 标准差；训练时把原 reward 换成稀疏 goal reward `r(s,g)=0 if s==g else -1`）：

- **State-based**：AntMaze medium/large/ultra 共 6 个数据集；Kitchen partial/mixed；CALVIN（共 9 个数据集）；
- **Pixel-based**：Procgen Maze（500/1000 levels train/test）、Visual AntMaze（3 数据集）、Roboverse；
- 对照：GCBC、HGCBC、GC-IQL、GC-POR、TAP、TT。

**State-based Table 1（节选，8 seeds）**：

| 数据集 | GCBC | GC-IQL | GC-POR | HIQL (ours) |
|---|---:|---:|---:|---:|
| antmaze-medium-diverse | 67.3±10.1 | 63.5±14.6 | 74.8±11.9 | **86.8±4.6** |
| antmaze-large-diverse | 20.2±9.1 | 50.7±18.8 | 49.0±17.2 | **88.2±5.3** |
| antmaze-large-play | 23.1±15.6 | 56.5±14.4 | 63.2±16.1 | **86.1±7.5** |
| antmaze-ultra-diverse | 14.4±9.7 | 21.6±15.2 | 29.8±13.6 | **52.9±17.4** |
| antmaze-ultra-play | 20.7±9.7 | 29.8±12.4 | 31.0±19.4 | **39.2±14.8** |
| kitchen-partial | 38.5±11.8 | 39.2±13.5 | 18.4±14.3 | **65.0±9.2** |
| kitchen-mixed | 46.7±20.1 | 51.3±12.8 | 27.9±17.9 | **67.7±6.8** |
| calvin | 17.3±14.8 | 7.8±17.6 | 12.4±18.6 | **43.8±39.5** |

- 论文称 AntMaze-Large 88%、AntMaze-Ultra 53% 为当时最好；state-based 上 HIQL 多数最好；`HIQL (w/o repr.)` 在 AntMaze 接近（89.9/87.0/87.3/81.2/52.6/56.0），但在 Kitchen/CALVIN 明显更低（46.3/36.8/23.4）→ **表示学习对操作/长时程高维目标重要**。
- **Pixel-based Table 2（节选）**：Procgen-500 test 64.5±13.2、Procgen-1000 test 78.2±17.9、Visual AntMaze navigate 45.7±18.1、Roboverse 61.5±5.3；HIQL 在 pixel 任务全部最好；Procgen 测试集泛化差距尤其大。
- **Action-free 数据（Table 3）**：只用 25% 轨迹的动作标签（其余 75% state-only）训练 HIQL，多数任务接近 full HIQL（AntMaze-large 88.9 vs 88.2；Kitchen-mixed 59.1 vs 67.7；CALVIN 35.8 vs 43.8；AntMaze-ultra 38.2 vs 52.9），仍超过 full 数据的 GC-IQL/GC-POR 基线。原因：V 和 high-level 可用状态-only 数据，只有 low-level 需要动作。
- **Limitation**（论文 §7）：action-free IQL 仅确定性环境无偏，随机/部分可观测会过估；理论噪声独立假设在连续状态/smooth value 下可能不成立；没有安全/约束保证，没有 driving。

## 5. 对 IVFC 的适用性

**潜在价值**

1. **reward-free → 直接对应 r16 无 task reward**：goal-conditioned 稀疏 reward 可由“是否达到目标状态”自动定义（目标可以是未来轨迹状态、路线终点、停止线/决策 token 的目标状态），不需要人工 reward 标签；V 和 high-level 可以只用状态轨迹训练。若 r16 能定义「目标/子目标状态」（route 终点、未来位姿、决策点），HIQL 是离线 GCRL 的正统候选。
2. **action-free 数据**：r16 只有轨迹/特征、缺少原始控制动作；HIQL 的 V 和 high-level 可以先用 state-only 轨迹学，只有 low-level 需要动作（或逆动力学恢复动作）。这比要求全部动作标签的离线 RL 更贴合 r16 的数据形态。
3. **层次结构对应 IVFC 的“规则高层 + residual/低层”**：高层输出子目标状态/表示，低层 goal-conditioned 动作；可以作为 offline 预训练低层 goal-reaching 策略、或 route-conditioned 低层；但论文是端到端二层 AWR，不是 rule high-level。
4. **对噪声 value 更稳健**：长时程稀疏导航（AntMaze/Procgen）与驾驶到远处目标有相似结构；但驾驶 reward/cost 更复杂，仍需验证。

**阻塞 / 风险**

1. **缺动作标签**：low-level 抽取必须有 action-labeled 轨迹（论文至少 25% 轨迹有动作；完全 action-free 只能学 V/high-level，不能执行低层动作）；r16 无原始 throttle/brake/steer，动作只能代理反推，反推一致性存疑；需要逆动力学模型或动作恢复。
2. **确定性 dynamics 假设**：action-free IQL 在随机/部分可观测 dynamics 下过估 value；真实驾驶有感知噪声、遮挡、其他交通参与者（不可控随机性），`offline_action_free` 直接套会偏乐观；CARLA/实车都是部分可观测/随机。
3. **目标空间/状态设计**：HIQL 假设 goal space = state space、稀疏 goal reward；驾驶中 goal 需定义（route终点/waypoint/决策目标/停止线），状态含 route/ego/BEV 特征；目标采样分布、子目标步长 k（10Hz 下 k=25 是 2.5 s）需重调；没有碰撞/出界 cost，不能替代安全层。
4. **数据覆盖/规模**：论文用 D4RL（AntMaze/Kitchen）/CALVIN/Procgen/Roboverse 数据；r16 本地数据在远端 ~18.27 GiB 当前不可用；需要 train/val 按 case 划分；专家/控制器轨迹覆盖窄会影响 goal relabeling 的有效目标分布。
5. **离线 RL 第一版仍简单优先**：IVFC 第一版仍 BC/IQL/CQL/Cal-QL/ReBRAC + PPO/SAC residual + shield；HIQL 是 P2/P3 研究候选，先等 r16 reward/动作/目标定义和可靠 mock/CARLA 闭环。
6. **benchmark 不对口**：AntMaze/Kitchen/CALVIN/Procgen/Roboverse 是 GCRL/操作/导航，无驾驶、无 cost、无 shield、无 CARLA、无实时性；论文不涉及安全约束。官方 MIT 但 JAX + D4RL/OGBench 依赖；OGBench 已有干净实现可参考。

**结论（P2/P3 离线 GCRL 候选）**：HIQL 的价值主要是 **reward-free + action-free(value/high-level) + 层次 goal-conditioning**，与 r16 的 reward/动作缺失和 IVFC 高层-低层结构相关；但 low-level 仍需动作标签、action-free 价值依赖确定性 dynamics、驾驶目标/安全/cost 未定义，不能直接上 CARLA。先做：在 mock/带 goal 的驾驶片段上定义 goal/subgoal、用 action-free 状态轨迹训 V + high-level，比较 GC-IQL vs HIQL 的远距离到达/泛化；再考虑真实 r16 和 CARLA。

## 6. 本地 CPU smoke

`experiments/rl_algorithms/hiql_loss_smoke/`：随机 tensor（obs/goal 10 维、action 3 维、batch 256、200 updates、hidden 128、γ=.99、τ=.7、β=1、target EMA .005），PyTorch 简化版（无 goal-representation bottleneck、无轨迹 goal 采样/环境）实现三段 loss：action-free IQL value（expectile）、high-level Gaussian AWR（state-as-action 子目标 10 维）、low-level Gaussian AWR（3 维动作）。**不是官方 JAX、不是 OGBench/IVFC 性能评估。** 结果：全部 finite；value loss .0979→.0408（50 步最低 .0359）、high AWR 1.478→.116、low AWR 1.128→.944；subgoal shape `(256,10)`、action shape `(256,3)`；0.54 s CPU。详见 `experiments/rl_algorithms/hiql_loss_smoke/README.md`。

## 7. 参考

- 论文：https://arxiv.org/abs/2307.11949
- 项目页：https://seohong.me/projects/hiql/
- 代码：https://github.com/seohongpark/HIQL （MIT）；更新版/OGBench：https://github.com/seohongpark/ogbench （MIT）
- 相关：IQL（Kostrikov et al., ICLR 2022）、GCBC（Ghosh et al.）、GC-IQL、GC-POR、HGCBC、D4RL、OGBench、action-free RL（Ghosh et al. 2023）
