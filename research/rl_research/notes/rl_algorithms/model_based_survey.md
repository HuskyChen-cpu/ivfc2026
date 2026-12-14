# Model-based RL survey：DreamerV3 / TD-MPC2

面向 IVFC 的判断：model-based 的价值是**样本效率**和**从数据中学科目动力学**，但 CARLA 的高维图像、20Hz 控制、奖励缺失会把优势抵消。两者都**不建议作为第一版**；如果要做，优先低维状态 + 低控制频率，而不是直接吃 512×256 RGB。

## 1. DreamerV3

- 论文：https://arxiv.org/abs/2301.04104（Nature 2025 版本：Mastering diverse control tasks through world models）
- 仓库：https://github.com/danijar/dreamerv3（MIT，commit `e01491f`，2026-10-03）
- 类型：model-based、world model + actor-critic in imagination。
- 核心：
  1. **RSSM world model**：把观测编码成离散 categorical latent，预测 next latent、reward、continue、重建观测；
  2. 在 latent 空间“想象”多条轨迹，用 actor-critic 在想象中优化策略；
  3. **symlog** 变换 + **two-hot** 离散回归稳定不同量级的奖励/价值；固定超参跨域。
- 训练流程：
  1. 用当前策略/探索策略收集真实轨迹进 replay；
  2. 训练 world model（重建 + reward + continue + KL）；
  3. 从 replay 的 latent 起点 imagination rollout（horizon 15 左右）；
  4. 用 imagined returns 更新 actor/critic；
  5. 重复；通常需要大量环境步（百万级）才能从像素学会驾驶。
- 输入/动作：图像/向量；连续/离散动作；DMControl/Atari 等。CARLA 需要自建 env。
- 计算：
  - 官方模型尺寸从 ~12M 到 400M；小模型单卡 24GB 可以；
  - 但像素重建 + imagination + replay 显存/时间都不小；
  - CARLA 的 512×256×4 帧输入需要降采样/裁剪，否则 world model 很快吃满显存。
- 优点：样本效率高（相对 model-free）；固定超参；世界模型可复用；适合“先学科目动力学，再少量在线”的思路。
- 坑：训练长、调参/调试复杂；world model 可能忽略小障碍物（重建 loss 主导背景）；奖励稀疏时 imagination 学不到；CARLA 非平稳交通/天气；纯离线数据没有动作/奖励时无法直接训 world model。
- IVFC 适配：
  - 如果做，建议输入 **降采样 BEV + ego 状态 + 少量 RGB**，控制 10Hz，先在小场景（S1/S7）验证；
  - 需要大量 CARLA rollout 或已有转移数据；r16 只有专家帧，不够；
  - 不作为 P0/P1。

## 2. TD-MPC2

- 论文：https://arxiv.org/abs/2310.16828
- 仓库：https://github.com/nicklashansen/tdmpc2（MIT，commit `332f19e`，2026-10-20）
- 类型：model-based、latent dynamics + MPC（模型预测控制）。
- 核心：
  1. 学一个 latent dynamics model：`z_{t+1} = f(z_t, a_t)`，预测 reward/value；
  2. 用 **MPC**（CEM/MPPI）在 latent 空间采样动作序列，优化短期 return；
  3. 只执行第一个动作，滚动再规划；
  4. 训练时同时学 dynamics、reward、value、policy（policy 用于 warm-start/采样）。
- 训练流程：
  1. 在线/离线数据进 replay；
  2. 采样序列，编码 latent，训练 dynamics/reward/value；
  3. 规划：采样 N 条动作序列、迭代 CEM 更新均值/方差、选最优；
  4. 执行首动作，重复。
- 输入/动作：状态/像素；连续动作；DMControl/Meta-World/ManiSkill2/MyoSuite。
- 计算：
  - 单任务 5M 参数，官方建议 ≥8GB GPU、≥12GB RAM；
  - 多任务 317M 参数需要 ≥24GB；
  - 规划本身有 CPU/GPU 延迟；20Hz 控制（50ms/步）下，CEM 采样可能来不及，需要降频/并行。
- 优点：连续控制强、样本效率高、规划可解释；单任务模型小；支持离线多任务。
- 坑：规划超参（horizon、CEM 迭代、样本数）敏感；高维图像 encoder 成本；CARLA 动态障碍/交通不适合短 horizon MPC；需要 reward；规划延迟可能破坏实时性。
- IVFC 适配：
  - 可作为**高层规划器**（例如 5–10Hz 输出轨迹/目标点），底层仍用控制器；不要直接 20Hz 输出 throttle/brake；
  - 观测用 BEV + ego，不用 4 帧 RGB；动作用 3 维控制或轨迹参数；
  - 需要 online 数据或高质量转移；r16 缺动作/奖励，不能直接训。
  - 不作为 P0/P1。

## 3. 对比

| 维度 | DreamerV3 | TD-MPC2 |
|---|---|---|
| 核心 | world model + imagination | latent dynamics + MPC |
| 动作 | 连续/离散 | 连续 |
| 样本效率 | 高 | 高 |
| 计算 | 中-高（像素重建） | 中（规划延迟） |
| 实时性 | 策略前向快，训练慢 | 每步规划，可能达不到 20Hz |
| 离线 | 需要转移/奖励 | 支持离线多任务，但需大数据 |
| CARLA 适配 | 高维图像难；需降采样 | 高维图像 + 规划延迟；需降频 |
| IVFC 优先级 | P3（研究） | P3（高层规划） |

## 4. 如果一定要做 model-based，最小设计

1. **状态版 TD-MPC2**：输入 `[speed, steer, yaw_rate, heading_error, target_point(5), bev_downsampled(1×64×64)]`；动作 3 维；控制 10Hz；horizon 5–10；CEM 64 samples × 3 iterations；先离线训练 dynamics，再在线 fine-tune。
2. **DreamerV3 小模型**：输入 64×64 灰度 BEV + ego；RGB 只作为辅助；先在小场景收集 100k–500k 步；固定 seed/天气；评估重建和想象 rollout 的物理合理性。
3. **评估重点**：规划延迟（P50/P95）、碰撞、route completion、对动态障碍的反应；如果延迟 >100ms，直接放弃 20Hz 低层控制。

## 5. 结论

- 两个算法都值得读/做对照，但**不是 IVFC 的第一枪**。
- 第一枪仍是 model-free residual（SAC/PPO）+ 离线 Q（IQL）验证数据/奖励。
- 只有当 P0/P1 证明“奖励/仿真/数据管线可靠”后，才考虑 model-based 的样本效率收益。

## 6. CPU smoke：MLP 动力学 + random-shooting / CEM MPC（Round 126–127）

目录：`experiments/rl_algorithms/mb_mpc_mock/`、`mb_mpc_cem_mock/`。这是**最小 model-based 探针**，不是 TD-MPC2/Dreamer：

- 200 episodes、base + 随机 residual，约 32k transitions；输入 `[obs(10), action(3)]`，预测 `[Δobs(10), reward]`。
- MLP 256–256–256，50 epochs；H=3、residual std .3；包含纯 base 候选。
- 10 eval episodes：

| 方法 | reward | progress | arrival | off-road | 速度 | \|lat\| |
|---|---:|---:|---:|---:|---:|---:|
| base（0 residual） | 80.3 | 100.4 | 10/10 | 0 | 6.23 | 0.034 |
| random (N=128, 1 iter) | 82.7 | 100.3 | 10/10 | 0 | 6.14 | 0.053 |
| CEM (64×2, elite 8) | **83.2** | 100.3 | 10/10 | 0 | 6.14 | **0.046** |

- random 比 base +2.4；CEM 再 +0.5，lateral 从 .053 降到 .046；都远低于 PPO residual 92.9。
- 结论：MLP 动力学 + MPC 链路可跑，**CEM 只有小幅收益**；模型偏差/短 horizon/分布 shift 才是主瓶颈。**不是 TD-MPC2/Dreamer 的证据**，也不足以竞争 PPO；model-based 仍 P3，需 ensemble/uncertainty/DAgger 后再评估。
- 日志：`mb_mpc_mock/run.log`、`mb_mpc_cem_mock/run.log`。

## 7. PETS / MBPO（补充）

- **PETS**（Chua et al., NeurIPS 2018，arXiv:1805.12114）：probabilistic ensemble of dynamics models（Gaussian MLP），用 trajectory sampling 保留不确定性，再做 CEM/MPC；强调少量真实 trials 的 model-based RL。
- **MBPO**（Janner et al., NeurIPS 2019，arXiv:1906.08253）：ensemble dynamics + 短 branched rollouts，把模型 rollout 混入 SAC replay；关键是 rollout 长度控制，避免 model bias 累积。
- 共同点：**ensemble/uncertainty 是核心**；单模型 + 长 rollout 容易被 model bias 欺骗。
- IVFC：PETS 的 ensemble+CEM 可用于低维状态/轨迹规划；MBPO 更像“模型生成数据 + model-free RL”，需要可靠奖励/终止和短 rollout。两者都比 toy MLP-MPC 重，仍 P3。

## 8. Ensemble CEM smoke（Round 128）

目录：`experiments/rl_algorithms/mb_mpc_ensemble_mock/`。同一 32k transitions/MLP 结构，比较：

- `single_cem`：单模型 + CEM；
- `ens_mean`：3-model bootstrap ensemble，score=mean，β=0；
- `ens_pess`：score=mean−1.0×std（跨模型不确定性惩罚）。

10 eval episodes：

| 方法 | reward | 速度 | \|lat\| | arrival | off-road |
|---|---:|---:|---:|---:|---:|
| base | 80.3 | 6.23 | 0.034 | 10/10 | 0 |
| single CEM | 83.2 | 6.14 | 0.046 | 10/10 | 0 |
| **ens_mean** | **85.5** | 6.07 | 0.043 | 10/10 | 0 |
| ens_pess (β=1) | 85.1 | 6.09 | 0.045 | 10/10 | 0 |

- ensemble mean 比单模型 +2.3，说明模型方差/偏差有改善；pessimism 没有额外收益（略低 0.4）。
- 仍远低于 PPO residual 92.9；模型偏差/短 horizon/分布 shift 仍是主瓶颈。
- 结论：ensemble 是正确方向，但 toy MLP-MPC 仍不足以竞争 PPO；要上 PETS/MBPO/TD-MPC2 的量级，需更好的概率模型、更长训练和 DAgger/在线数据。
- 日志：`mb_mpc_ensemble_mock/run.log`。

## 9. Offline model-based（补充）

- **MOReL / MOPO / COMBO / RAMBO** 是离线 model-based 的另一条线：ensemble dynamics + pessimistic MDP（MOReL）、`r - λu` 短 rollout（MOPO）、conservative Q（COMBO）、adversarial dynamics（RAMBO）。
- 它们都需要 `(s,a,r,s',done)` 和可靠 reward；r16 目前只有专家轨迹/特征，没有奖励/碰撞标签，不能直接套。第一版仍 IQL/CQL/Cal-QL/ReBRAC，model-based offline 排 P2/P3。
- 详见 `offline_model_based_survey.md`。
- 本地 uncertainty 校准（`mb_uncertainty_calibration_mock`，2 seeds）：clean Spearman .699/.753、lat+0.5 .599/.405、head+0.1 -.182/+0.717；**MOPO 的 `r-λu` 在 systematic heading bias 下不可靠**，r16 上先复现再决定。
- 本地一步 model-aug CQL（`model_aug_cql_mock`）：20k 一步模型增广与 real-only 指标完全一致（37.79/33.4/84.8）；无收益，不是 COMBO/MOPO。


## 10. 补充：iLQR / DDP / 轨迹优化（2026-12-15）

- 新增 `ilqr_ddp_survey.md`：DDP（Mayne 1966）、iLQR/iLQG（Todorov & Li 2005）、control-limited DDP/boxQP（Tassa 2014）、AL-iLQR/ALTRO（Howell 2019）、online trajectory optimization/MPC；与 PETS/MBPO/TD-MPC2/DreamerV3 的采样/actor-critic 规划互补。
- 本地 2D double-integrator + 软障碍 smoke（`ilqr_double_integrator_smoke/`，4 初始轨迹，0.74 s）：J 1280→271.90、goal pos err .046、max|u|=1.0、min_obs_dist .687<R=.8（软罚穿透）、final speed .206；说明反向/线搜索链路可用但软罚/clip 不是硬约束，终点速度需更强终端约束；不是 control-limited DDP。
- IVFC：iLQR/DDP 可作已知/可微车辆模型下的专家轨迹/舒适规划/低维 MPC 对照（P3）；缺可靠 dynamics/动作/实时闭环、非凸/模型误差/约束安全风险；第一版仍 PPO/SAC residual + 硬参数/shield，不接 CARLA。
