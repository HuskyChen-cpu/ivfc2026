# Decoupled Q-Chunking（DQC，2025，arXiv preprint）

## 1. 元信息

- 论文：**Decoupled Q-Chunking**，Qiyang Li, Seohong Park, Sergey Levine（UC Berkeley），**arXiv:2512.10926**（v1 2025-12-11；v2 2025-12-12；76 页 / 14 图；截至本轮为 arXiv preprint，未见正式会议标注）。
- 项目页：https://colinqiyangli.github.io/dqc/
- 官方代码：https://github.com/ColinQiyangLi/dqc （**MIT**；JAX/Flax，基于 Q-chunking/FQL 基础设施；`agents/dqc.py`；本线只读论文/代码，**未安装运行**）。
- 定位：**offline goal-conditioned RL（OGBench 长时程稀疏奖励）**，是 Q-chunking（arXiv:2507.07969）的直接后续。不是 driving，不是安全约束 RL，不是 IVFC 现成方案。

## 2. 解决什么问题

TD 自举（bootstrapping）会累积偏差；Q-chunking（QC）用 chunked critic 在 h 步动作块上做 TD，加速价值回传且避免 n-step return 的 off-policy 偏差。但 QC 有两个问题：

1. **策略必须输出并开环执行整个 h 步 chunk**：对需要高频反馈/反应性的环境（例如驾驶的刹车/避障）会次优；chunk 越长，策略学习也越难；
2. **数据不一致性**：如果数据采集策略在 chunk 中间会反应（reactive），则“开环执行同一 chunk”的状态/奖励分布与数据不一致。QC 的理论保证依赖 open-loop consistency（OLC）；不满足 OLC 时，QC 可能任意差。

DQC 的核心：**把 critic 的 chunk 长度 h 与 policy 的 chunk 长度 `ha << h` 解耦**：

- critic 仍吃长 chunk（h=25）获得多步价值回传；
- policy 只输出短 chunk（`ha=1/5`）甚至单步，保持反应性，也更容易学；
- 用一个**蒸馏出的 partial critic** `Q^P(s, a_{t:t+ha})` 近似“短 chunk 补全成最优长 chunk 后的最大价值”，再从中抽取短 chunk 策略。

## 3. 算法/损失

数据：offline trajectory chunk `(s_t, a_{t:t+h}, r_{t:t+h}, s_{t+h})`。

### 3.1 四个网络/模块（官方 `agents/dqc.py`）

1. **Chunk critic** `Q_φ(s_t, a_{t:t+h})`：长 chunk critic（K=2 ensemble），sigmoid 输出（goal-conditioned 成功概率，值域 [0,1]）。目标：
   `target_v = clip(r_h + γ^h · mask · V(s_{t+h}), 0, 1)`（V detach），`r_h` 为高价值转移的 (goal-conditioned) 奖励/backup；BCE loss。
2. **Distilled partial critic** `Q^P_ψ(s_t, a_{t:t+ha})`：只吃短 chunk（`ac_action_dim = ha·A`）。用 **expectile 隐式最大化** 蒸馏自长 chunk critic：
   `L(ψ) = f_expectile^{κ_d}( Q̄_φ(s_t, a_{t:t+h}) - Q^P_ψ(s_t, a_{t:t+ha}) )`
   直观上让 `Q^P(s, a_short) ≈ max_{a_ext} Q_φ(s, [a_short, a_ext])`；官方实验 `κ_d=0.8`（代码默认 0.5，实验配置用 0.8）。
3. **Value network** `V_ξ(s_t)`：给 chunk TD 提供 value target，再用 **quantile 隐式 backup** 从 target partial critic 的短 chunk 价值学习：
   `L(ξ) = f_quantile^{κ_b}( Q̄^P_ψ(s_t, a_{t:t+ha}) - V_ξ(s_t) )`
   论文解释 best-of-N 的最大次序统计量对应约 `(N-1)/N` 分位，故 `κ_b ≈ (N-1)/N`；数值稳定取 `κ_b=0.93`（N=32）。
4. **Behavior flow policy** `π_β(a_{t:t+ha}|s_t)`：在短 chunk 空间做标准 flow matching（BC），不接 Q 梯度。
   **策略抽取**：从 `π_β` 采 N 个短 chunk，选 `Q^P_ψ(s, a_short)` 最大的一个（best-of-N；官方 `N=32`，类似 IDQL/SHARSA 的 test-time 抽取）。没有显式 one-step 蒸馏 actor 或 Q 梯度 actor。

注意：DQC 的 actor 损失只有 flow BC；actionability 来自 **best-of-N + 蒸馏 critic**，与 FQL 的“one-step 蒸馏 + Q loss”路线不同。官方默认 `policy_chunk_size=1`、`backup_horizon=25`、`use_chunk_critic=True`、`distill_method=expectile`、`implicit_backup_type=quantile`、`best_of_n=32`、`num_qs=2`，`q_agg` 在示例命令用 `min`。

### 3.2 关键超参

- `policy_chunk_size`（ha）5（cube 任务）或 1（humanoidmaze / puzzle-4x6 更好）；`backup_horizon` h=25；h=5 可用于消融。
- batch 4096（重要；1024/256 明显差）、flow_steps 10、discount .999、tau .005、lr 3e-4、actor/value hidden 1024×4 + LayerNorm；offline 1M steps。
- `κ_d=0.8`、`κ_b=0.93`（默认 .5/.9 不行）；敏感度分析在 cube-quadruple 上做（10 seeds）。

### 3.3 理论（Table 1）

- **OLC（Open-Loop Consistency）**：开环执行数据里的动作块所得状态分布 vs 数据采集策略的 reactive 状态分布的偏差 ε。Weak OLC 给 chunked critic 的价值估计误差界 `O(ε_h H H̄)`；Strong OLC 给 chunk 策略最优性界；closed-loop 执行 QC 策略可退化到 `1/(1-γ)` 因子。
- **BOV（Bounded Optimality Variability）**：数据是多个来源的混合，每个来源局部 h-step 最优性变化小（ϑ_L），全局变化也小（ϑ_G）。BOV 下 DQC 的 closed-loop 策略 near-optimal，误差 `Θ(ϑ_L^h H + ϑ_G^h H H̄)`，**与 OLC 的 ε 无关**；OLC 与 BOV 的界都 tight（局部/全局条件都必要）。
- 结论：OLC 好且数据次优时 QC 比 n-step return 好；OLC 不保证时，解耦 + 蒸馏 critic 的 DQC 在 BOV 下给出 closed-loop 保证。

## 4. 论文证据

**基准**：6 个最难的 OGBench goal-conditioned 长时程任务，10 seeds，均值 [95% CI]：

- `cube-triple-100M`、`cube-quadruple-100M`、`cube-octuple-1B`（机器人臂组合操作）；
- `humanoidmaze-giant`（高维人形机器人导航 3000 步）；
- `puzzle-4x5`、`puzzle-4x6-1B`（组合拼图，需串起最多 24 个原子动作）。
- 每任务 5 个子任务 × 50 次 eval；play/navigate 数据；cube-octuple/puzzle-4x6 用 1B 数据。SW 1M offline steps。

**Table 2（10 seeds，成功率 %）**：

| 任务 | FBC | IQL | SHARSA | OS (1-step) | NS (n-step) | QC (h=5) | DQC-naïve | **DQC** |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| cube-triple-100M | 54 | 66 | 83 | 47 | 93 | 20 | 27 | **98** |
| cube-quadruple-100M | 34 | 53 | 64 | 0 | 27 | 35 | 40 | **92** |
| cube-octuple-1B | 0 | 0 | 34 | 0 | 9 | 0 | 3 | **34** |
| humanoidmaze-giant | 1 | 3 | 19 | 0 | 95 | 48 | 80 | **92** |
| puzzle-4x5 | 0 | 20 | 1 | 19 | 93 | 20 | 33 | **96** |
| puzzle-4x6-1B | 1 | 6 | 64 | 19 | 91 | 28 | 33 | **83** |

- DQC 在全部 6 个环境 on par/better than OS/NS/QC/DQC-naïve；对前 SOTA SHARSA 在 5/6 明显更好，cube-octuple 打平（34 vs 34；项目页说“除了 cube-octuple 相近”）。
- **DQC vs DQC-naïve（相同 h=25 只执行前 ha 步，但不用蒸馏 critic）**：cube-quadruple 92 vs 27、cube-triple 98 vs 27、puzzle-4x5 96 vs 33——**蒸馏 partial critic 是关键**，不是“长 chunk 截短执行”就够。
- **超参配置（Table 3，节选）**：
  - `DQC h=25, ha=5`：c3 98 / c4 92 / c8 34 / hg 51 / p45 96 / p46 68；
  - `DQC h=25, ha=1`：76 / 45 / 10 / hg **92** / 91 / p46 **83**；
  - `DQC h=5, ha=1`：95 / 84 / 0 / 19 / 90 / 44；
  - `QC h=5, ha=5`：20 / 35 / 0 / 48 / 20 / 28；
  - `QC-NS n=25, ha=5`（无蒸馏）：51 / 53 / 18 / 60 / 95 / 95——某些环境强，但整体不如 DQC h=25。
  - **ha 要按环境调**：cube 任务 ha=5 好；humanoidmaze-giant ha=1 更好（92 vs 51）；puzzle-4x6 ha=1 更好（83 vs 68）。DQC 论文的 Table 2 是每环境选最佳 h/ha。
- 消融：best-of-N N=32 足够（8→32 提升，128 不更好）；batch 4096 重要；expectile distill + quantile backup 最好；κ_d=.8、κ_b=.93。

## 5. 对 IVFC 的适用性

**吸引点**

1. **直接回应 IVFC 的核心矛盾**：Q-chunking 的长 chunk 价值回传 vs 逐 step shield/反应性。DQC 的 `ha=1`（或 2）可让策略逐 step 输出、过 shield、遇前车/红灯/停止线及时刹车；critic 仍用 h=5–25 的长 backup 提升长时程价值学习。理论上比 Q-chunking 的 0.5 s 开环更贴合 10Hz 驾驶闭环。
2. 之前 IVFC 的 BC chunk head 负结果（H=10 first-action MSE .000463→.000800；per-step 最好）与 DQC 不冲突：DQC 的短策略头 ha=1/5 仍保留 per-step 控制，长 chunk 只在 critic/TD 层。
3. 有理论边界（OLC/BOV）可用来判断离线数据是否满足：IVFC 的专家轨迹/控制器数据是否存在“chunk 内反应”导致的 open-loop 不一致？很可能是（控制器每步反馈），所以 OLC 假设需审视；BOV 也需检查数据是否多源混合/局部最优性方差。

**当前阻塞/风险**

1. **r16 没有可靠 reward/transitions/cost**：DQC 需要带 reward 的高价值 chunk transitions；当前 r16 只有专家轨迹/特征，无法直接训练；且它是 offline goal-conditioned 方法（需要 goal/relabeling），IVFC 的 goal 定义（到达终点/停止线/车道）需要重新设计。
2. **离线数据覆盖/规模**：论文 cube-octuple/puzzle-4x6 用 **1B transitions**，其余 hard task 用 100M；batch 4096、hidden 1024×4、1M steps，CPU 不可重训；本地只能做 toy/mock 小数据 smoke。
3. **理论依赖 OLC/BOV**：驾驶数据由反馈控制器采集，open-loop consistency 可能不成立；BOV 也未必满足。DQC 的理论保证不是无条件的。
4. **benchmark 不对口**：OGBench 长时程稀疏成功奖励、7-DoF 操作/3000 步人形迷宫；IVFC 驾驶任务奖励更稠密、horizon 数百步、3 维动作；DQC 的收益未必迁移。
5. **无 cost/约束、无 shield 交互分析**；安全仍靠外层 cost critic/shield；per-step shield 改写后 chunk transition 的统计也会改变。
6. **官方 JAX/Flax + OGBench**，d3rlpy/CORL 无实现；PyTorch 复现需要重写 chunk critic/partial critic/value/flow + best-of-N 抽取。

**结论（P2/P3）**：DQC 是 **比 Q-chunking 更贴合 IVFC 的 offline-to-online/离线研究候选**（长 critic + 短 reactive 策略），但仍是 P2/P3、不是第一版。第一版仍：离线 IQL/CQL/Cal-QL/ReBRAC；在线 strong base PPO α=.15 / weak base SAC + cost critic + shield。等 r16 有 reward/transitions 或具备可靠 reward 的 mock/CARLA 后，先做小规模 PyTorch DQC 对照（`ha=1/5`、`h=5/25`、有/无蒸馏 critic），比较：
- 价值回传/样本效率是否优于 1-step TD 与 FQL（同数据、同网络规模）；
- 有蒸馏 partial critic vs DQC-naïve/QC 的差异；
- 与 per-step shield/延迟/停止任务的闭环反应性与安全指标（success、off-road、max decel、shield intervention）。

## 6. 本地 CPU smoke

`experiments/rl_algorithms/dqc_loss_smoke/`：PyTorch 随机 tensor（10 维 obs、3 维 action、h=10 长 chunk=30 维、ha=2 短 chunk=6 维、batch 256、200 updates），按 `agents/dqc.py` 实现 MDP 简化版四个 loss（chunk critic BCE、partial critic expectile 蒸馏、value quantile 隐式 backup、短 chunk flow BC），**不是官方 JAX/FLAX + OGBench，也不是性能评估**。结果：全部 finite；distill .539→.336、value .0138→.00091、flow 1.469→1.255；q_chunk/q_act/v 均值稳定在 0.48–0.50；shape `(256,6)` / `(256,30)`；0.50 s。详见 `experiments/rl_algorithms/dqc_loss_smoke/README.md`。

## 7. 参考

- 论文：https://arxiv.org/abs/2512.10926
- 项目页：https://colinqiyangli.github.io/dqc/
- 代码：https://github.com/ColinQiyangLi/dqc （`agents/dqc.py`）
- 前置：Q-chunking（arXiv:2507.07969，NeurIPS 2025）、FQL（arXiv:2502.02538，ICML 2025）、IDQL（Hansen-Estruch et al., 2023）、SHARSA（Park et al., 2025）、IQL（Kostrikov et al., 2022）、OGBench
