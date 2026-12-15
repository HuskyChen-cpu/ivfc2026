# STATE — RL 算法/框架调研线

更新：2026-12-15  
目录：`/home/husky/IdeaProjects/ivfc2026/research/rl_research`（2026-12-15 迁移；venvs 在 `/home/husky/IdeaProjects/ivfc2026_data/envs/rl_research_envs/`）  
约束：不改主 agent/主训练/官方 SDK；不动 PID 590025；默认 CPU/文献/代码；GPU 训练需确认空闲并与主训练串行。

## 当前状态

| 项 | 状态 |
|---|---|
| 目录结构 | `notes/rl_algorithms/`、`repos/rl_algorithms/`、`papers/rl_algorithms/`、`experiments/rl_algorithms/` 已建 |
| 文献/框架 survey | 第一版完成：7 个主流框架 + OmniSafe + DI-engine + SB3-Contrib + d3rlpy/CORL + 6 个在线算法 + 5 个离线算法 + 2 个 model-based；新增 Residual RL survey（RPL / Johannink）、动作头 survey（Diffusion Policy / ACT）、LeRobot 框架 survey、Safety Shield survey（Alshiekh / Dalal）、skrl survey（2.1.2）、robustness survey（Tobin DR / Pinto RARL）、offline-to-online survey（Cal-QL / RLPD / AWAC / IQL）、imitation survey（1.0.1 BC/DAgger/GAIL）、interactive imitation survey（DAgger / HG-DAgger / ThriftyDAgger）、ReBRAC/TD7 survey、ElegantRL/SBX survey、SimBa/CrossQ/DroQ survey、observation robustness survey（SA-MDP / ATLA / RORL）、throughput frameworks survey（PufferLib 2.0 / EnvPool）、CBF 理论/学习补充（Ames 2019 / Robey 2020）、safe exploration survey（Recovery RL / Conservative Safety Critics）与 CARLA 学习补充（MILE / CaRL / Think2Drive / PlanT）、RMA/在线适应 survey（RMA / VINS 可观测性）、Smooth exploration/gSDE survey（Raffin 2021）、EDAC survey（Q-ensemble / gradient diversity）、PETS/MBPO 补充（model-based ensemble）、offline model-based survey（MOReL/MOPO/COMBO/RAMBO）、offline safe RL survey（COptiDICE/PDCA/Semi-gradient DICE）、trajectory generation survey（Trajectory Transformer/Diffuser/Decision Diffuser）、hierarchical RL survey（Option-Critic/FeUdal/HIRO/HAC）、Q-chunking survey（Li/Zhou/Levine，NeurIPS 2025，动作块 TD + flow 行为约束）、Decoupled Q-Chunking（DQC）survey（Li/Park/Levine，arXiv:2512.10926，长 critic + 短 reactive 策略 + partial critic 蒸馏）、IRL/奖励学习 survey（MaxEnt IRL / AIRL / IQ-Learn / LS-IQ；r16 无 reward 的辅助路线）、DSRL survey（CoRL 2025，arXiv:2506.15799，冻结 diffusion/flow BC + latent-noise RL steering）、HIQL survey（NeurIPS 2023，arXiv:2307.11949，offline goal-conditioned 层次 RL：action-free IQL value + 子目标 AWR）、风险敏感/CVaR/分布 critic survey（Tamar/Chow CVaR、QR-DQN/IQN/DSAC/TQC）、DPPO survey（arXiv:2409.00588v3，PPO 微调 diffusion policy 权重；与 DSRL 互补）、偏好强化学习/PbRL survey（Christiano 2017、PEBBLE、IPL、DPO/IPO）、探索与课程学习 survey（ε-greedy/count/UCB/NoisyNets/ICM/RND/DIAYN/Plan2Explore/Go-Explore；课程学习/GoalGAN/ADR/PLR）、多目标 RL / MORL survey（Pareto Q-learning、Envelope Q-learning、PGMORL、ε-constraint/Chebyshev）、从观测模仿/逆动力学/潜在动作 survey（BCO、VPT/IDM、LAPO）、Off-Policy Evaluation（OPE）survey（DM/FQE、IS/PDIS/WIS/SNIPS、DR、DICE/DualDICE、COBS）、iLQR/DDP/轨迹优化 survey（DDP、iLQR/iLQG、control-limited DDP、ALTRO、online MPC）、统计评估/rliable survey（IQM/median、stratified bootstrap CI、probability of improvement、performance profiles、catastrophic rate） |
| 隔离 venv | （2026-12-15 迁移后 venvs 在 `/home/husky/IdeaProjects/ivfc2026_data/envs/rl_research_envs/`；以下为迁移前名称）`envs/rl_smoke`：Python 3.10.22 / torch 2.8.0+cpu / gymnasium 0.29.1 / SB3 2.9.2 / skrl 2.1.2（`--no-deps`）/ imitation 1.0.1（`--no-deps`，仅 BC）；`envs/rl_offline`：同 Python/torch / d3rlpy 2.8.1；`envs/rl_tianshou`：Python 3.12.16 / tianshou 2.1.0；`envs/rl_torchrl`：torchrl 0.14.1 / tensordict 0.14.3；`envs/rl_contrib`：SB3 2.9.2 / sb3-contrib 2.9.2；`envs/rl_envpool312`：Python 3.12.16 / envpool 1.2.9 / gymnasium 1.4.0（仅吞吐）；`envs/rl_sbx`：Python 3.10 / jax 0.6.2 CPU / sbx-rl 0.24.0（仅 SBX smoke）；`envs/rl_rllib`：Python 3.10.22 / ray 2.40.0 / torch 2.8.0+cpu / gymnasium 1.0.0（仅 RLlib smoke）；`envs/rl_elegant`：Python 3.10.22 / elegantrl 0.3.6 / torch 2.8.0+cpu / gym 0.25.2 / numpy 1.26.4（仅 ElegantRL smoke）；`envs/rl_omnisafe`：Python 3.10.22 / omnisafe 0.5.0 / torch 2.8.0+cpu / safety-gymnasium 0.4.1 / mujoco 2.3.0 / numpy 1.26.4（仅 OmniSafe smoke） |
| CPU smoke | SB3 PPO CartPole、SB3 SAC Pendulum、CleanRL PPO CartPole、d3rlpy IQL/TD3+BC/BC/AWAC/CQL/Cal-QL/DecisionTransformer Pendulum、SB3 SAC mock IVFC、Tianshou 2.1 PPO CartPole / DiscreteCQL / ContinuousCQL / TD3+BC / continuous BCQ / DiscreteCRR / DiscreteBCQ、Lagrangian PPO mock、双 critic PPO mock、OmniSafe-style PPOLag / PID-Lag mock、multi-cost PPOLag / curriculum mock、SB3-Contrib TQC/CrossQ/RecurrentPPO/MaskablePPO、Residual SAC/PPO/RecurrentPPO mock（SAC strong/weak α=.25 各 3 seeds mean 77.3±7.9 / 75.5±3.6，旧 20k/10ep；SAC strong 50k/20ep 5 seeds 90.38±1.23；PPO strong α=.1/.125/.15/.175/.2/.25 3 seeds mean 88.0±0.5 / 90.2±0.7 / **92.28±1.04（5 seeds，20ep；旧 10ep 92.1±1.1；同 best-of-5 92.46±0.71）** / 89.7±0.3 / 87.8±0.9 / 88.2±1.8，weak α=.25 54.8±15.2（50k/20ep 5 seeds 58.42±10.75，best-of-5 59.12±9.31；weak SAC 5 seeds 85.83±0.92）；PPO α=.15 + L2 β=.01/.05/.10 mean 92.3/90.8/83.6；PPO α=.15 + jerk γ=.01/.05/.10 mean 91.9/92.3/92.4，act_diff 不变；PPO α=.15 + tighter rate limits medium/tight 90.9/88.8，act_diff 不变；规则 shield 回放 strong PPO 93.5/93.5、base_weak 31.3→52.1、random -221.7→-386.7、weak PPO 64.2/53.4→72.7/72.3；RecurrentPPO strong α=.1/.15/.25 各 3 seeds mean 84.7±3.6 / 80.7±1.8 / 85.7±5.1）、DAgger mock、BC+residual SAC/PPO/zero-init/penalty SAC mock（penalty 3 seeds + α/penalty 扫描）、BC+residual smooth SAC mock（γ 扫描 + γ=.1 3 seeds，负结果）、BC+residual EMA inference mock（3 seeds × 4 κ，负结果）、BC+residual filter-aware SAC mock（κ=.5/.7 × 3 seeds，负结果）、BC+residual physical jerk SAC mock（γ=.05 3 seeds，不稳健）、r16 合成 transitions → d3rlpy IQL/TD3+BC（1,180 transitions，2k/5k 步，链路 OK/指标不稳定）、r16 合成 + case-level val → IQL/TD3+BC/CQL/Cal-QL（944/236，2k/5k 步，IQL/TD3+BC 漂移、CQL/Cal-QL 稳定但慢）、r16 合成 Q-ranking（IQL/CQL 2k，IQL Q 平、CQL 有信号但 top1 .555）、r16 合成 checkpoint/early-stop（4 algos × 5k，best step 2k–5k 因算法而异）、r16 合成 action-chunk head（H=10，first MSE .000463→.000800，每动作延迟约 10× 低）、r16 合成 chunk first-action loss（λ=5 最好 .000763，仍差于 per-step .000463）、r16 合成 chunk temporal ensembling（3 seeds，per-step .000204 最好、ensemble .000246、open-loop .000367）、r16 合成 BCQ/CRR（BCQ val .00249/.00220，CRR 2k .73451 未收敛/5k .00434）、skrl 2.1.2 PPO Pendulum（50k × 3 runs mean -433.9±169.2；SB3 对照 -358.8±161.7，仅链路）、residual PPO 噪声/延迟鲁棒性（strong α=.15，3 seeds；clean 92.9，noise 2.0 85.4，delay 3 88.7，aug 训练全面低 0.2–1.0，所有条件 arrival 20/20/off-road 0）、delay-aware 训练（3 seeds；clean 92.9/92.4/91.2/88.7；delay2 训练 91.7/91.3/90.5/88.5；delay3 训练 89.4/89.6/89.4/87.6；无收益）、显式 pending action queue（3 seeds；queue delay2 91.6/91.5/90.4/87.4；queue delay3 91.0/91.0/90.6/89.0；仅 delay3 略优，仍不如 clean 0–2）、Cal-QL 离线→在线（base+噪声：约 4.8k transitions，2 seeds，offline 3k 80.1 → online 5k 80.8，scratch online 78.5；strong PPO 专家：2 seeds，offline 3k 91.8 → online 5k 92.9，同 seed PPO 93.6）、imitation 1.0.1 BC（专家数据 2 个 data seed × 3 BC seeds，20 epochs：93.6/93.1，mean 93.3；单次 2.2–2.6 s）、PPO 专家 + 手工 DAgger（2 seeds × 3 轮；BC 93.6/93.0 → DAgger 93.8/93.2，+0.2/+0.3 且波动；arrival 10/10、off-road 0）、d3rlpy ReBRAC on r16-like synthetic（β=.001 默认塌缩 val .37–.92；β=.1 best .00026 但 5k 漂移；β=1.0 2k .00029/.00077、5k .00144/.00026）、ReBRAC 每 500 步曲线（2 seeds；β=1.0 best mean 2.5k .000249/4k .000305，5k .000851；β=.1 best mean 3.5k .002031，5k .012091；固定 5k 非最佳）、ReBRAC 专家 mock 离线→在线（2 seeds；offline 5k 93.6/93.4 mean 93.5；online 93.4/93.0 mean 93.2；BC 93.3、Cal-QL 92.9、PPO 93.6）、ReBRAC 在线曲线（2 seeds；offline 93.5；online 1k 93.5、2k 93.3、3k 93.35、4k 93.3、5k 93.15；1k 中性，2k+ 无收益）、ReBRAC 离线 checkpoint 曲线（2 seeds × β .1/1.0；β=.1 1k–5k 93.65/93.5/93.25/92.7/92.75；β=1.0 93.5/93.45/93.45/93.35/93.4；5k 非最佳）、BC 专家噪声/延迟（2 data seeds × 2 BC seeds；clean 93.05；noise 91.7/89.78/85.45；delay 92.48/91.25/88.73；与 PPO clean 几乎重合）、ReBRAC 专家噪声/延迟（2 seeds；clean 93.15；noise 91.65/89.75/85.45；delay 92.7/91.4/89.0；与 BC/PPO 几乎重合）、常值传感器偏置（PPO/BC/ReBRAC，2 seeds；lat ±0.5 约 -15.5 reward，heading ±0.1 约 -5.4；三者几乎同样敏感；arrival 40/40、off-road 0）、bias randomization（2 seeds；clean 90.65 vs 93.2；lat+0.5 75.25 vs 77.65；head+0.1 85.25 vs 87.8；仅 lat-0.5 略好；负结果）、oracle bias-aware 观测（12 维；2 seeds；clean 87.1；lat+0.5 79.85 但 seed 75.4/84.3；lat-0.5 74.65；head-0.1 83.25；方差大，负结果/中性）、bias curriculum（2 seeds；10k clean→20k 小 bias→20k 大 bias；clean 89.3；lat+0.2 89.55；lat+0.5 79.95；lat-0.5 74.8；head+0.1 89.55；head-0.1 84.85；正 bias 改善、负 bias 更差）、SimBa-style critic（3 seeds；只换 critic trunk；clean 90.6 vs 92.9；noise 2.0 84.43 vs 85.4；delay 3 86.97 vs 88.7；负结果）、VecNormalize 观测归一化（3 seeds；clean 94.03 vs 92.9；noise 2.0 78.63 vs 85.4；delay 3 87.77 vs 88.7；lat+0.5 78.57 vs 77.65；head+0.1 80.07 vs 87.8；clean 提升、鲁棒性退化）、分维度归一化（3 seeds；all 94.03/79.80/89.77/78.63/78.17；speed_only 92.77/84.80/89.00/77.07/87.23；speed_lathead 93.30/84.63/91.67/77.17/82.17；nongeom 92.70/81.17/64.43/76.80/87.30，delay 25/60 off-road；clean 收益与几何 norm 绑定、head bias 退化；方差实现 bug 已修复）、固定尺度缩放（3 seeds；fixed_all 89.47/81.07/68.53/75.20/80.70，delay 3/60 off-road；fixed_speed_only 92.73/85.20/87.67/77.27/87.37；fixed_geom 91.73/84.93/88.33/77.07/87.00；fixed_nongeom 89.20/82.77/88.47/73.73/84.07；无免费收益）、reset 均值 bias 校准（3 seeds；clean 92.93，reset10 91.77；lat+0.5 77.67→oracle 92.93/reset1 88.17/reset3 92.07/reset30 92.40；head+0.1 87.83→同；both 70.90→同；依赖起点零均值）、起点偏移压力测试（3 seeds；off0 reset10x1 91.77；+0.2 x0.8 92.63；+0.5 x0.5 90.77；-0.5 x1 75.13 < no_calib 77.63；head -0.1 84.63 < 87.10；无单一 shrink 最优）、已知起点 offset 校准（3 seeds；reset10_known 89.9–91.8 vs unknown 负偏移 75.1–85.3；lat+0.5/off+0.5 76.53→89.93；both 负偏移 70.60→91.23；oracle 90.8–92.9）、定位噪声校准（3 seeds；K10 mean/worst σ0 91.07/89.93、σ.05 91.07/89.87、σ.1 90.48/89.43、σ.2 88.44/84.90；K3 σ.1 89.40/84.87、σ.2 87.66/83.50；off-road 0）、系统性定位 bias（3 seeds；lat ε0/.05/.1/.2/.5 → 90.94/89.66/88.20/85.07/75.08；head ε0/.02/.05/.1 → 92.16/91.77/90.27/87.20；both 91.36/87.06/81.72/68.22；常值 bias 不被平均；off-road 0）、SimBa+ortho+VecNorm 组合（3 seeds；clean 78.27/noise 76.97/delay 77.70/lat 69.33/head 61.83；单 SimBa 90.6、单 VecNorm 94.03；ORTHO=0 seed0 clean 74.1；负交互；project_norm seed0 clean 80.0、zero-init 75.1，仍未修好）、差分观测（3 seeds；13 维 Δspeed/Δlateral/Δheading；clean 91.77/noise 84.13/delay 88.10/lat 75.73/head 85.90/both 69.00，全部略低；bias 未改善）、SA-MDP 随机 δ 平滑（3 seeds；β=10 clean 92.83/lat 77.40/head 87.57/both 70.60，基本 neutral/略差；β=1 更差；需 learned adversary/PGD）、PGD SA-MDP δ（3 seeds；β=0.1 clean 92.87/lat 77.37/head 87.53/both 70.60，与随机 δ 几乎一样；瓶颈是 base controller 仍带 bias）、规则 shield × bias（3 seeds；on/off 完全一致 clean 92.93/lat 77.67/head 87.83/both 70.90；仅 mutex，env 本就会做；shield 不是 bias 缓解）、shield 阈值收紧（3 seeds；standard/mid=off；tight lat 76.6/both 70.6；very_tight lat 64.2/both 26.4、both 55/60 到终点；阈值不能修 bias）、one-step CBF filter（3 seeds half=1.5 全模式一致无触发；seed0 half=0.5 崩：lat -39.9、both -93.2、oracle both -241.4；CBF 只保边界，不修 bias）、EnvPool 1.2.9 吞吐（CartPole 16 envs 23,596 vs Dummy 11,229 vs Subproc 3,654 steps/s；Pendulum 8/16/32 38,054/26,206/14,882 vs Dummy 10,920/5,665/2,921；仅吞吐，不训练）、reward 设计对照（3 seeds；shaped vs simple vs 乘性；都 60/60 arrival、0 off-road；simple 速度 6.65 vs 5.87、`|lat|` 0.129 vs 0.044、`|steer|` 0.028 vs 0.014；simple_mult 阈值未触发）、乘性软约束收紧（3 seeds；mult_lat `|lat|` 0.165、mult_all 0.351，均差于 simple 0.129/shaped 0.044；速度仍 ~6.65；乘性缩放不保居中）、additive comfort cost（3 seeds；add_lat `|lat|` 0.065、add_comfort 0.054，接近 shaped 0.044；`|steer|` 0.016/0.018；速度 6.66；additive 有效）、speed cost（3 seeds；w=0.2 速度 6.66→5.88、lat 0.054、steer 0.014；w=0.1 不足、w=0.4 无额外降速；推荐 reward 接近 shaped）、history bias estimation（240 episodes；20 步 MLP：heading MAE 0.0006 vs first 0.0238，lateral 0.1341 vs first 0.1415/shrink 0.1218；闭环 history 82.2/60.2/81.9/72.6，lat+0.5 15/20 off-road；history_head≈first 89.5–89.9；lateral bias 不可由 ego 历史单独辨识）、RMA-lite drag adaptation（3 seeds；200k；drag 0.05–0.35；history MAE 0.0005±0.0002；闭环 history≈oracle；0.25 reward 85.9 vs nominal 72.0、0.35 81.4 vs 50.4；50k oracle 假负结果）、RMA-lite steer gain adaptation（3 seeds；200k；gain 0.6–1.4；history MAE 0.0341±0.0032；闭环 oracle/history 仅 +0.1–0.4、逐 seed 不一致；全 60/60 arrival、0 off-road；50k 假负）、dynamics sensitivity matrix（3 seeds；50k nominal；max_accel 1.5 drop 36.6、drag .30 drop 31.5、steer .70 drop 0.4、max_decel 0（brake=0）；combo_worst -7.3/drop100.2 但 60/60 arrival、0 off-road）、brake-required stop task（3 seeds；200k；max_decel 2.5/3.5 全 overshoot、≥5 全 success；base 0/20；0.3 m/s pilot 0/20，放宽 0.75 才有梯度）、brake-gain RMA（3 seeds；200k；history MAE 0.041/0.048/0.917；oracle/history 与 nominal 同：2.5/3.5 0/60、≥5 60/60；feature ablation 2.5/5/7.5 行为相同，policy 忽略 gain；可辨识但不可执行）、brake actionability（α_brake=.5；3 seeds；nominal/oracle/history 全 gain 60/60 success；nominal reward 2.5=8.2、3.5=18.1；oracle 低 gain +1.9/+0.6；feature ablation 有差异但收益小）、gSDE PPO（3 seeds；50k；gaussian 94.1±0.7/lat .054/act_diff .0036/jerk .0009；gsde4 87.9±4.6/lat .23；gsde8 84.8±2.3/lat .31；无平滑收益、确定性 eval 更差）、SBX CPU smoke（sbx-rl 0.24.0 / jax 0.6.2 CPU；PPO Pendulum 5k eval -1124.2±85.1、2.9s；plain `sbx` 是 StudyBox，0.28.0 需 tfp-nightly 装不上）、residual action space 2D vs 3D（3 seeds；50k；2d 94.6±0.4/lat .042 vs 3d 94.1±0.7/lat .054；brake_mean=0；speed-tracking 2D 够用，brake 任务需 3D）、CleanRL SAC/TD3 Pendulum（SAC 5k SPS 268→249、last return -1~-530；TD3 5k SPS 431→412、last -875~-1134；仅链路）、CORL EDAC loss smoke（随机 10/3、5 critics、100 updates；finite=True；critic 19.52/actor -2.15/alpha 0.97；q_policy_std .124/q_random_std .131；仅实现链路；d3rlpy 无 EDAC）、MLP dynamics + random-shooting MPC（32k transitions；base 80.3→MPC 82.7；10/10 arrival、0 off-road；远低于 PPO 92.9；仅最小 model-based 探针）、CEM MPC（同模型，base 80.3/random 82.7/CEM 83.2；lat .034/.053/.046；10/10 arrival；CEM 只 +0.5，仍远低于 PPO 92.9）、Ensemble CEM MPC（3-model bootstrap；base 80.3/single 83.2/ens_mean 85.5/ens_pess 85.1；10/10 arrival；ensemble +2.3 但仍远低于 PPO 92.9）、ensemble uncertainty calibration（30k transitions；5 models × 2 seeds；clean Spearman .699/.753、top/bottom 6.96×/8.29×；lat+0.5 .599/.405、2.19×/1.89×；head+0.1 -.182/.717、0.96×/1.37×；noise 数值爆炸）、offline cost critic（30k；residual cost step 0 → 退化；mixed cost step .129/.134、to-go 正样本 .410/.412 → R² .566/.651、Spearman .735/.827；reward R² .927/.937）、offline cost-penalized CQL（19.7k weak-base transitions；λ=0/.5/1：reward 15.20/18.47/19.19、cost 31.2/39.6/45.1；λ↑ reward/cost 同升，负结果）、HRL-lite speed option（高层 PPO 选 {4,6,8}，低层固定 base；3 seeds 全 80.50 = 固定 6，无动态切换）、model-aug CQL（19.7k real + 20k 一步 model；real-only vs real+model 指标逐位相同 37.79/33.4/84.8，无收益）、brake-task SAC（brake gain 2.5–7.5 全 60/60 success；20k × 3 seeds；stop 63.8/61.3/58.9/57.4/56.6；brake_mean .085→.048；PPO 200k 低 gain 0/60）、brake-task PPO 20k/50k/100k（α=.15 20k 0/300；α=.25 20k 2/5 seeds 200/500、50k 380/500、100k 500/500，seed4 在 100k 恢复；SAC 20k 300/300）、brake-prior（stop 后固定 brake：规则 bias .5/.75 全 20/20、bias .25 仅 2.5 失败；PPO α=.25 + bias .25/.50 20k × 5 seeds 均 500/500，seed4 恢复；固定规则 bias .5 单独也 100%）、distance-prior（physics t58/60/62 assumed 2.5 全 100/100，t60 assumed 5 **0/100**；fixed .5 max decel 2.20–4.69、mean |Δbrake| .0048 最低；physics t60 max decel 3.07–6.49、mean |Δbrake| .0311；PPO+physics 20k 500/500，高 gain max decel 6.37）、capped-distance-prior（cap .30 80/100；cap .35/.40/.50 全 100/100；cap .40 max decel 1.95–3.94、stop 59.5–63.0；PPO+cap .40 20k 500/500，max decel 1.83–3.90（mean 1.86–3.84）、mean |Δbrake| .0045–.0061、reward -13.9..9.2）、adaptive-prior（在线有效增益；不切 throttle：adaptive 全 100/100、g_hat 仅 1.77–2.89、oracle true-gain 3.5–7.5 全 overshoot；**stop intent 切 throttle 后 oracle true-gain 100/100、max decel 2.19–2.22、stop 60.1–61.4，adaptive g_hat 恢复 2.70–8.47**）、PPO+cut（no prior+cut 380/500，2.5 0/100；adaptive+cut 500/500，max decel 1.78–3.13、stop 59.9–61.0、g_hat 2.23–7.16；cut 单独不够，prior+cut 才低 gain 全覆盖）、PPO+adaptive+cut 10 seeds（1000/1000，max decel 1.77–3.13、stop 59.7–61.0、g_hat 2.23–7.07）、stop 延迟 sweep（≤5 步 100/100；10 步 60/100，仅高 gain；15 步 adaptive 7/100、fixed 20/100；20 步 0/100）、delay-aware PPO（delay_max=0 vs 10：0/2/5 步都 500/500；10 步 382→405/500，gain 2.5 2→25/100、3.5 80/100、5+ 100/100；1.0 s 延迟仍救不回低 gain）、early-trigger（adaptive early6 delay0/10 都 100/100、max 1.35–3.45；early3 delay10 92/100（2.5 12/20）；early0 delay10 60/100；fixed .5 early6 delay0 仅 60/100、delay10 100/100，固定 early margin 很脆）、PPO+early6（20k × 5 seeds，delay0/10 都 1000/1000，max 1.08–2.72/1.69–3.32、stop 58.7/59.9、reward -4.0/-8.9；early trigger 在学习策略上同样有效）、PPO+early6 10 seeds（delay0/10 都 2000/2000，max 1.08–2.72/1.69–3.41、stop 58.5/60.0、reward -2.5/-8.5）、speed/cap（speed4/6 基本 100；8 m/s gain2.5 即使无延迟也 0/20，cap .5 不够；cap .70+early8 才 delay0/10 都 100/100）、speed-adapt（cap .5/.5/.7 + early max(6,v×latency)：4/6/8 × delay0/5/10 全 **900/900**，8 m/s max 4.93；PPO 8 m/s cap .70/early8 5 seeds **993/1000**，delay0 500/500、delay10 493/500，gain2.5 93/100）、PPO 8 m/s cap .75/early9（5 seeds **1000/1000**，delay0/10 各 500/500，max 1.73–5.08、reward -11.6/-16.4；补上 .70/8 的 7/500）、decel penalty（8 m/s cap .75/early9，λ=0.5/2.0 squared threshold3；success/stop/max decel/mean |Δbrake|/g_hat 与 λ=0 **逐位相同**，仅 reward 降低；scalar penalty 负结果）、8 m/s 硬参数 Pareto（cap .60/early12：规则 delay0/10 都 100/100、delay10 max 2.44–3.57；PPO 20k 5 seeds 1000/1000、max 2.29–4.16；比 cap .75/early9 5.08 低；scalar penalty 无效，硬参数有效）、速度自适应 v2（4/6 cap .50/early6，8 cap .60/early12：4/6/8 × delay0/5/10 全 **900/900**；8 m/s max 3.57，v1 4.93）、PPO 8 m/s cap .60/early12 10 seeds（**2000/2000**，delay10 max 2.29–4.68、reward -18.4；规则仍更温和）、envelope（10 m/s delay10 early15 全 100 max4.86；12 m/s delay10 early18+cap .90/1.0 才 100 max5.04；8 m/s early18 delay15/20 都 100、delay20 max4.50；early12 delay15 87/delay20 60）、FQL loss smoke（随机 10/3、200 updates、flow+one-step distill+Q；finite；distill .534→.0062，Q -.010→.803，0.73 s；仅链路）、FQL multimodal（3 seeds；BC .496；FQL alpha10 500 步 .730/Q Spearman .909，2000 步 .607/.191；alpha1 .501；Q 漂移/爆炸）、FQL normalize_q_loss（3 seeds；alpha10 qnorm 1500 .721/.869、2000 .657/.761 vs baseline 500 .732/.911→2000 .607/.191；训练 Q 14–73→~1–2；alpha1 qnorm .596/.480）、DQC loss smoke（随机 10/3、h=10/ha=2、200 updates；chunk .693/distill .539→.336/value .0138→.00091/flow 1.469→1.255；finite；0.50 s；仅链路）、IQ-Learn gridworld smoke（tabular 5×5；clean reward Pearson .84/AUC .99；noisy eps=.1 Pearson .30/AUC .83；IQ/BC 24/24；11.09 s；仅 toy）、DSRL latent-noise steering smoke（3 seeds；base flow success .490→steer 1.000；MSE good .980→.026；Q_A Spearman .981；14.15 s；仅 toy）、HIQL loss smoke（随机 10/3、goal/subgoal 10；value .0979→.0408、high AWR 1.478→.116、low AWR 1.128→.944；finite；0.54 s；仅链路）、risk/CVaR bandit smoke（3 seeds；mean critic 3/3 选 risky，quantile critic 3/3 选 safe；pred CVaR .399/-1.165 vs 真值 .380/-.999；4.34 s；仅 toy）、DPPO loss smoke（随机 10/3、K=4；ratio mean .992–1.011、clip_frac .168–.188；finite；0.46 s；仅链路）、preference reward model smoke（4 维合成特征；clean Pearson .999/regret .0006；sym flip .2 .994/.0018；comfort bias .2 .966/.0130，comfort 权重 .40→.81；4.24 s；仅 toy）、exploration chain smoke（12 状态稀疏链；baseline 0.00、random_tie 50 ep 1.00、ucb_count 100 ep 1.00；0.48 s；仅 toy）、MORL Pareto front smoke（4 动作 2 目标；MAE .0026；linear 只选 A/C，B 0/3，coverage .67，HV .3600；ε-constraint A/B/C，B 3/3，coverage 1.00，HV .4825；1.08 s；仅 toy）、BCO inverse dynamics smoke（2D point-mass；det IDM expert MSE .0033/BC inferred .0041/oracle .0013/rollout .043 vs .035；noise .05 IDM .0182/BC .0063；10.90 s；仅 toy）、OPE contextual bandit smoke（true .6300；DM misspec bias -.28；p_b .5/.1/.05：IPS std .032/.075/.112、SNIPS .030/.053/.075、DR .022/.037/.054；0.28 s；仅 bandit）、iLQR double integrator smoke（2D 软障碍；J 1280→271.90、goal err .046、min_obs_dist .687<R=.8、final speed .206、max|u|=1.0；0.74 s；仅 toy）、rliable eval smoke（合成 3 methods×20 tasks×10 seeds×3 worlds；spiky mean .726/median .817/IQM .817/catastrophic .142；consistent mean .777/IQM .776/catastrophic 0；P(IQM spiky>consistent)=1.000；0.12 s；仅合成）、Tianshou 2.1 SAC Pendulum（3k transitions/2 epochs；best_reward -1150.1；11.5s CPU；test_in_training 需 stop_fn；仅链路）、Tianshou 2.1 SAC mock（α=.25，50k × 3 seeds，mean 86.32±0.45；SB3 SAC 5 seeds 90.38±1.23、PPO 5 seeds 92.28±1.04）、SB3 SAC 50k best-of-5（5 seeds，90.38±1.23；旧 77.3 是 20k/10-episode）、PPO strong 5 seeds（α=.15，92.28±1.04，20 episodes；best-of-5 92.46±0.71）、weak-base 统一（SAC 85.83±0.92 vs PPO 58.42/59.12）、RLlib 2.40 PPO（CartPole 20k return 82.24/12.0s；Pendulum 10k -1308/7.8s；仅链路）、ElegantRL 0.3.6 PPO（Pendulum 8k avgR -849~-1490/2.6s；旧 Gym/numpy 1.26；仅链路）、OmniSafe 0.5.0 PPOLag（SafetyPointGoal1 40k/2 epochs；EpRet -0.147/-0.009、EpCost 77.65/64.10、λ .036→.070；133s/308 FPS；仅链路）、TorchRL PPO Pendulum 均通过（仅链路验证；约束结果部分/负结果，TorchRL PPO 未学习） |
| CARLA/GPU | 未启动；未占用主训练 GPU；未连接官方环境 |
| 主项目改动 | 无；仅新增 `rl_research/` 内容 |
| PID 590025 | 未触碰（本机也未见该进程） |

## 本轮已完成（Round 1，2026-12-11）

1. 阅读 `README.md`、`00_INDEX.md`、`docs/RL_POLICY_SEARCH_NOTES.md`、`docs/r16_dataset_report.md`、`third_party/AutoMoT-release/docs/IVFC_GRPO.md`，确认 IVFC 的观测/动作/数据/GRPO 骨架。
2. 用 GitHub API + git ls-remote 记录各仓库当前 commit/日期/许可证/维护状态（2026-12-11）。
3. 浅克隆并检查：
   - `sb3` @ 95a4016（2026-11-28，MIT）
   - `cleanrl` @ fe8d8a0（2026-04-20，MIT）
   - `tianshou` @ 7d8d460（2026-12-10，MIT）
   - `d3rlpy` @ 38c34b6（2025-09-11，MIT）
   - `corl` @ 6afec90（2023-08-01，Apache-2.0，已归档）
   - `tdmpc2` @ 332f19e（2026-10-20，MIT）
   - `dreamerv3` @ e01491f（2026-10-03，MIT）
   - `iql` @ 09d7002（2022-01-23，MIT）、`td3_bc` @ 8791ad7（2021-12-17，MIT）、`cql` @ 21efac4（2022-10-14，MIT）
4. 写中文 survey：`frameworks_survey.md`、`online_rl_survey.md`、`offline_rl_survey.md`、`model_based_survey.md`、`carla_rl_survey.md`、`ivfc_adaptation.md`、`papers/rl_algorithms/INDEX.md`、`repos/rl_algorithms/MANIFEST.md`。
5. 在 `envs/rl_smoke` 跑通 3 个 CPU smoke，日志保存在 `experiments/rl_algorithms/*/run.log`。

## 本轮已完成（Round 2，2026-12-11 续）

1. 新增 `envs/rl_offline`（Python 3.10 / torch 2.8.0+cpu / d3rlpy 2.8.1）。
2. 跑通 d3rlpy **IQL** 与 **TD3+BC** 的离线 CPU smoke：随机 Pendulum 数据 → `MDPDataset` → `fit(1000 steps)` → `predict` → `save/load`；loss 均有限，预测形状正确（`(N,1)`）。
3. 记录 d3rlpy 2.8.1 的两个坑：`MDPDataset` 没有 `__len__`/`.transitions`（用 `transition_count`）；`(N,1)` 动作需显式 `action_space=ActionSpace.CONTINUOUS`，否则会被推断成离散。
4. 更新 `experiments/rl_algorithms/README.md`、`rl_offline.requirements.txt`、`SUMMARY.md`、`STATE.md`。
5. 新增 `experiments/rl_algorithms/mock_ivfc_env/`：
   - 10 维 ego/route 观测 + 3 维 `throttle/brake/steer` 动作；
   - 互斥、速率限制、off-road/arrival/timeout、shaping reward；
   - 单元测试 `ALL_TESTS_OK`；SB3 SAC 5k 步 smoke（eval 31.7 ± 0.1，23.2 s CPU）。
6. 本轮未接 CARLA、未占 GPU、未改主项目。

## 本轮已完成（Round 3，2026-12-11 续）

1. 新增 `envs/rl_tianshou`（Python 3.12.16 / torch 2.8.0+cpu / tianshou 2.1.0）。
2. 跑通 Tianshou 2.1 **PPO CartPole** smoke：10 epochs × 2,000 步，`best_reward=172.5`（接近但未过 195），9.7 s CPU；验证 API/训练器/Collector 链路。
3. 记录 Tianshou 2.1 的坑：`test_in_training=True` 必须同时给 `test_collector` 和 `stop_fn`；库要求 Python 3.11+。
4. 更新 `experiments/rl_algorithms/README.md`、`rl_tianshou.requirements.txt`、`SUMMARY.md`、`STATE.md`。
5. 新增 `notes/rl_algorithms/safe_rl_note.md`：CPO/Lagrangian PPO/cost 设计/Safety Shield，给出 collision/off-road cost 草案与 4 组最小实验。
6. 本轮未接 CARLA、未占 GPU、未改主项目。

## 本轮已完成（Round 4，2026-12-11 续）

1. 给 `mock_ivfc_env` 增加 `info["cost"]`：`|lateral|>1.0 m` 的路肩带，0/1，与 reward 分离。
2. 新增 `experiments/rl_algorithms/lagrangian_ppo_mock/`：SB3 PPO + cost penalty wrapper + λ callback；baseline / fixed λ / adaptive 三组。
3. 100k 步结果：baseline reward 68.7/cost 0；fixed λ=1 reward 4.8；adaptive reward 3.5/cost 0.136/λ=1.97。**链路跑通，但朴素 Lagrangian 惩罚不稳定，记为负结果。**
4. 记录坑：λ 棘轮、fixed λ 过强、只有 reward penalty 没有 cost critic、评估均值掩盖训练不稳。
5. 更新 `experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`、`mock_ivfc_env/README.md`。
6. 本轮未接 CARLA、未占 GPU、未改主项目。

## 本轮已完成（Round 5，2026-12-11 续）

1. 新增 `experiments/rl_algorithms/cost_critic_ppo_mock/`：自写 PPO，双 critic（reward/cost）+ 独立 GAE + `A=A_r-λA_c` + λ warmup/上限；cost=速度>6.0 m/s。
2. 3 seeds × 100k 步（CPU）：baseline reward 60.9±6.1 / cost 0.901±0.002；constrained reward 81.0±5.6 / cost 0.575±0.390 / λ 0.266±0.021。
3. 结论：双 critic 比 naive reward-penalty 稳（3 seeds reward 都升，不崩），但约束未稳定达标（仅 1/3 seed cost 降到 budget 以下）；记录 `A_r`/`A_c` 未分别归一化、λ 偏小、阈值抖动等问题。
4. 更新 `experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`、`safe_rl_note.md`。
5. 本轮未接 CARLA、未占 GPU、未改主项目。

## 本轮已完成（Round 6，2026-12-11 续）

1. 新增 `envs/rl_torchrl`：Python 3.10 / torch 2.8.0+cpu / torchrl 0.14.1 / tensordict 0.14.3 / gym 0.29.1。
2. 跑通 TorchRL **PPO Pendulum** 链路：`GymEnv → Collector → ClipPPOLoss → PPOTrainer`，20,480/102,400 frames 均正常结束，CPU 14.4/75.5 s。
3. 结果：eval return -1237.9 / -1038.5，接近随机，**配置未调，未学到有效策略**；只作为框架 API smoke，不作为算法结论。
4. 记录坑：TorchRL 0.15 要求 torch>=2.11（当前只能用 0.14.1）；`ProbabilisticActor` 需 `return_log_prob=True, log_prob_key="action_log_prob"`，否则 `ClipPPOLoss` KeyError；`PPOTrainer` 仍 experimental。
5. 更新 `experiments/rl_algorithms/README.md`、`rl_torchrl.requirements.txt`、`SUMMARY.md`、`STATE.md`、`frameworks_survey.md`。
6. 本轮未接 CARLA、未占 GPU、未改主项目。

## 本轮已完成（Round 7，2026-12-11 续）

1. 新增 `experiments/rl_algorithms/smoke_d3rlpy_offline_suite/`：BC / AWAC / CQL / Cal-QL 四个离线算法，同一随机 Pendulum 数据集，1,000 更新/算法。
2. 结果：四个算法预测/保存/加载全部正常；BC 3.2 s，AWAC 6.5 s，CQL 35.2 s，Cal-QL 39.2 s（CPU）。
3. 记录：CQL/Cal-QL 因 `n_action_samples=10` + 保守项明显更慢；AWAC `actor_loss≈3.1e4`（随机数据/默认 lam，需正式实验裁剪/调参）；不能跨算法比较 loss。
4. 更新 `experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`、`offline_rl_survey.md`。
5. 本轮未接 CARLA、未占 GPU、未改主项目。

## 本轮已完成（Round 8，2026-12-11 续）

1. 新增 `experiments/rl_algorithms/smoke_d3rlpy_decision_transformer/`：d3rlpy 2.8.1 Decision Transformer，随机 Pendulum 数据，500 更新。
2. 结果：loss 1.256→1.172；`as_stateful_wrapper(target_return=-500)` 预测 shape `(1,)` 有限；保存/加载正常；81.3 s CPU。
3. 记录坑：DT 的 `algo.predict(obs)` 不接受单帧 ndarray，需 `TransformerInput` 或 `as_stateful_wrapper`；`fit()` 返回 None，不能迭代 history；DT 需要 return-to-go，r16 目前没有奖励/回报。
4. 更新 `experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`、`offline_rl_survey.md`、`frameworks_survey.md`、`papers/rl_algorithms/INDEX.md`。
5. 本轮未接 CARLA、未占 GPU、未改主项目。

## 本轮已完成（Round 9，2026-12-11 续）

1. 新增 `notes/rl_algorithms/omnisafe_survey.md`：OmniSafe 框架卡片、PPOLag/PID-Lag/CPO 源码要点、环境接口、IVFC 适配与风险。未安装 OmniSafe。
2. 源码确认 PPOLag 使用 `(A_r - λ A_c)/(1+λ)`，λ 按 **平均 episode cost** 更新并 clamp；PID-Lag 用 Kp/Ki/Kd + 积分裁剪。
3. 新增 `experiments/rl_algorithms/cost_critic_ppo_omnisafe_style/`：把该公式落到 mock IVFC，3 seeds × 100k 步。
4. 结果：baseline reward 61.8/cost 0.901；Omni-style reward 52.1/speed cost 0.099/lateral 0.115/λ 0.529。**speed cost 被压下，但风险转移到未约束的 lateral cost，reward 不稳。**
5. 更新 `experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`、`frameworks_survey.md`、`papers/rl_algorithms/INDEX.md`。
6. 本轮未接 CARLA、未占 GPU、未改主项目。

## 本轮已完成（Round 10，2026-12-11 续）

1. 新增 `experiments/rl_algorithms/multi_cost_ppolag_mock/`：双 cost（speed>6、|lateral|>1.0）PPOLag，两个 λ，`A=(A_r-Σλ_iA_ci)/(1+Σλ_i)`，episode cost 更新。
2. seed 0 × 100k 步结果：baseline reward 49.8/c0 0.893/c1 0；multi (limit 10,0.2) reward 3.1/c0 0.439/c1 0.135/λ0 0.388/λ1 4.179；multi (limit 10,2.0) reward 4.8/c0 0.509/c1 0.131/λ0 0.175/λ1 1.729。
3. 结论：**朴素多约束过度保守、reward/progress 崩，lateral cost 仍在**；需要单 cost 前沿/课程、分别归一化 A_c、更松预算或 PID-Lag。
4. 更新 `experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`、`omnisafe_survey.md`。
5. 本轮未接 CARLA、未占 GPU、未改主项目。

## 本轮已完成（Round 11，2026-12-11 续）

1. 新增 PID-Lag 模式到 `cost_critic_ppo_omnisafe_style/run.py`：`err=mean_ep_cost-limit`，`I+=Ki*err`，`λ=clip(Kp*err+I+Kd*(err-prev),0,max)`；Kp=0.1/Ki=0.01/Kd=0.01。
2. 3 seeds × 100k 步：baseline reward 61.8±10.2/cost 0.901；PID-Lag reward 69.8±6.4/cost 0.599±0.193/lateral 0/λ 1.252±1.278。
3. 逐 seed：reward 64.9→73.4、72.4→75.3、48.0→60.8；cost 0.903→0.334、0.908→0.788、0.892→0.674。**PID 比纯积分 PPOLag 稳，且没有 lateral 转移；但 cost 仍未达 0.1 预算，λ 非单调。**
4. 更新 `experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`、`omnisafe_survey.md`、`papers/rl_algorithms/INDEX.md`。
5. 本轮未接 CARLA、未占 GPU、未改主项目。

## 本轮已完成（Round 12，2026-12-11 续）

1. 给 `cost_critic_ppo_omnisafe_style/run.py` 增加 `COST_LIMIT` env；扫 PID-Lag 的 episode cost limit 2/5/10/20（seed 0）。
2. 结果：limit 2 reward 56.9/c0 0/lateral 0.356/λ 1.633；limit 5 84.8/0.318/0/1.433；limit 10 73.4/0.334/0/0.750；limit 20 84.6/0.712/0/0。
3. 结论：前沿非单调，limit 2 出现 lateral 转移，limit 5 平衡最好但仍高于严格预算；单 seed 不足以选预算，下一步 3-seed + PID 参数扫描。
4. 更新 `experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`、`cost_critic_ppo_omnisafe_style/README.md`、`omnisafe_survey.md`。
5. 本轮未接 CARLA、未占 GPU、未改主项目。

## 本轮已完成（Round 13，2026-12-11 续）

1. 把 PID-Lag cost_limit 前沿从 seed 0 扩到 3 seeds（limit 2/5/10/20）。
2. 3-seed 均值：limit 2 reward 73.0/c0 0.157/c1 0.119；limit 5 62.8/0.302/0.038；limit 10 69.8/0.599/0；limit 20 57.3/0.728/0.147。
3. 结论：前沿非单调；limit 2/20 有 lateral 转移，limit 5/20 各有 seed 崩；limit 10 最稳但 cost 0.599。不能靠单 seed 或“更紧预算”选方案。
4. 更新 `experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`、`cost_critic_ppo_omnisafe_style/README.md`、`omnisafe_survey.md`。
5. 本轮未接 CARLA、未占 GPU、未改主项目。

## 本轮已完成（Round 14，2026-12-11 续）

> 注：上一轮（Round 13）的 PID-Lag 3-seed cost_limit 前沿为重复结果，本轮跳过、不再重复提交；直接进入 PID 参数联合扫。

1. 给 PID 脚本加 `PID_KP/PID_KI/PID_KD/LAM_MAX/TAG` env；做 targeted 联合扫（问题 seed + 有希望配置补 3 seeds）。
2. damped（Kp .1/Ki .003/Kd .03/λmax5）在 limit 2：3 seeds reward 77.9±2.2/c0 0.192/c1 0.028，**修掉 lateral 转移**。
3. lowgain（Kp .05/Ki .003/Kd .02/λmax5）在 limit 5：3 seeds reward 72.6±12.3/c0 0.436/c1 0.129；seed2 reward 24.6→55.2，但 lateral 0.388。
4. cap3（λmax=3）与 old 完全相同（λ 未触顶，cap 无效）；limit 20 seed2 在 damped/lowgain 下仍崩。
5. 更新 `experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`、`cost_critic_ppo_omnisafe_style/README.md`、`omnisafe_survey.md`。
6. 本轮未接 CARLA、未占 GPU、未改主项目。

## 本轮已完成（Round 15，2026-12-11 续）

1. 新增 `notes/rl_algorithms/di_engine_survey.md`：DI-engine 框架卡片、算法/环境覆盖、CARLA/AD 生态核查、与 SB3/d3rlpy/TorchRL 对比、IVFC 建议。
2. 关键核查：`main` recursive tree（2,175 文件）中 `carla`/`interfuser` 均 0 命中；DI-engine 核心**没有 CARLA 原生环境**，InterFuser 是独立生态项目。
3. PyPI 0.5.3 依赖 `gym==0.25.1`、`numpy<2`、`torch>=1.1`，与当前 torch 2.8/numpy 2.x 冲突；本轮**未安装**，只做只读 survey，不伪造运行结果。
4. 更新 `SUMMARY.md`、`STATE.md`、`frameworks_survey.md`、`repos/rl_algorithms/MANIFEST.md`、`papers/rl_algorithms/INDEX.md`。
5. 本轮未接 CARLA、未占 GPU、未改主项目。

## 本轮已完成（Round 16，2026-12-11 续）

1. 给 `multi_cost_ppolag_mock` 增加 `curriculum` 模式：前 24 个 rollout 只更新 λ0（speed），之后才启用 λ1（lateral）；`SWITCH_UPDATE` 可配。
2. 3 seeds × 100k 步：curriculum reward 17.2/11.5/12.7，c0 0.639/0.279/0.148，c1 0.098/0.110/0.112，progress 13.2/10.4/11.2，λ1 2.067/2.382/1.604。
3. 结论：**课程式仍然崩**——reward/progress 远低于 baseline（49.8/46.7），λ1 反而升到 1.6–2.4；“晚点加第二个 cost”不够，预算/尺度/归一化要一起改。
4. 更新 `experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`、`multi_cost_ppolag_mock/README.md`、`omnisafe_survey.md`。
5. 本轮未接 CARLA、未占 GPU、未改主项目。

## 本轮已完成（Round 17，2026-12-11 续）

1. 新增 `envs/rl_contrib`（Python 3.10 / torch 2.8.0+cpu / SB3 2.9.2 / sb3-contrib 2.9.2）和 `experiments/rl_algorithms/smoke_sb3_contrib/`。
2. TQC Pendulum 10k：eval -135.7±102.1，97.5 s；CrossQ Pendulum 10k：eval -131.8±95.4，240.7 s。
3. 结论：两个算法 CPU 链路可用，但 10k 步远未收敛（与 SAC 10k 的 -137.5 同量级），不能评价算法；CrossQ 明显更慢。
4. 记录坑：CrossQ 不接受 `tau`；未装 tensorboard 不能传 `tensorboard_log`；两个算法 kwargs 需分开。
5. 更新 `experiments/rl_algorithms/README.md`、`rl_contrib.requirements.txt`、`SUMMARY.md`、`STATE.md`、`papers/rl_algorithms/INDEX.md`。
6. 本轮未接 CARLA、未占 GPU、未改主项目。

## 本轮已完成（Round 18，2026-12-11 续）

1. 新增 `experiments/rl_algorithms/residual_sac_mock/`：固定 rule base + 3 维 residual SAC（`a=clip(a_base+0.25*residual)`），20k 步 CPU。
2. 结果：base-only eval 80.3，residual eval 85.7±0.6；base progress 100.4m（已到终点）；109.1 s。
3. 结论：**P0 residual 接口在 mock 上跑通**，residual 有小幅提升；但 base 已经能跑完，不能把 85.7 当作 CARLA 效果。
4. 更新 `experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`、`residual_sac_mock/README.md`、`ivfc_adaptation.md`。
5. 本轮未接 CARLA、未占 GPU、未改主项目。

## 本轮已完成（Round 19，2026-12-11 续）

1. 给 `residual_sac_mock` 增加 `BASE_MODE=strong|weak`、`ALPHA`、`TAG`，做 alpha/base 扫（每配置 20k 步，CPU）。
2. 结果：strong α=.1 74.0、α=.5 85.8；weak base（无转向）base 28.0 → α=.25 74.0、α=.5 82.4；base progress strong 100.4m / weak 76.5m。
3. 结论：**residual 能补救差 base**（28→74/82），但 strong base 下 α=.1 反而变差（74.0）；α=.5 最好；strong base 天花板低，不能外推 CARLA。
4. 更新 `experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`、`residual_sac_mock/README.md`。
5. 本轮未接 CARLA、未占 GPU、未改主项目。

## 本轮已完成（Round 20，2026-12-11 续）

1. 新增 `experiments/rl_algorithms/smoke_recurrent_ppo/`：SB3-Contrib `RecurrentPPO` + `MlpLstmPolicy`，CartPole 30k 步，CPU。
2. 结果：eval mean **284.8 ± 32.9**（过 195），147.6 s；是本轮 SB3-Contrib 实验中第一个明确学会的 toy 任务。
3. 结论：recurrent policy 链路可用，可作为 IVFC 4 帧历史的替代建模；但 CartPole 是离散动作，连续 3 维控制未验证。
4. 更新 `experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`、`smoke_recurrent_ppo/README.md`。
5. 本轮未接 CARLA、未占 GPU、未改主项目。

## 本轮已完成（Round 21，2026-12-11 续）

1. 新增 `experiments/rl_algorithms/residual_ppo_mock/`：同一 base/residual 接口，把 SAC 换成 PPO（50k 步，CPU）。
2. 结果：strong base 80.3→PPO 86.6（α=.25）/82.1（α=.5）；weak base 28.0→64.3（α=.5），低于 SAC 的 82.4；PPO 约 15 s/run。
3. 结论：strong base 小修正 PPO 略优且 CPU 更快；weak base 大修正 SAC 更强。CARLA 下采样贵，不能按 mock wall-clock 估 PPO 优势。
4. 更新 `experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`、`residual_ppo_mock/README.md`。
5. 本轮未接 CARLA、未占 GPU、未改主项目。

## 本轮已完成（Round 22，2026-12-11 续）

1. 新增 `experiments/rl_algorithms/recurrent_ppo_residual_mock/`：RecurrentPPO（MlpLstmPolicy）做 3 维 residual，20k 步，CPU。
2. 结果：strong α=.25 91.3±1.1、α=.5 76.7；weak α=.5 5.2±1.7（progress 24.5，崩溃）；~71 s/run。
3. 结论：strong base 小修正下 LSTM residual 最好（91.3），但 α=.5/weak base 不稳；评估必须手动维护 `lstm_states`/`episode_start`。
4. 更新 `experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`、`recurrent_ppo_residual_mock/README.md`、`ivfc_adaptation.md`。
5. 本轮未接 CARLA、未占 GPU、未改主项目。

## 本轮已完成（Round 23，2026-12-11 续）

1. 新增 `experiments/rl_algorithms/smoke_tianshou_cql_cartpole/`：Tianshou 2.1 `DiscreteCQL` 离线 smoke；用 `Collector` 采 5,000 CartPole transitions，训练 1,000 updates。
2. 结果：训练正常结束，13.3 s；`best_reward=0.0`（没有 test collector，不是性能）。
3. 记录坑：手工 `ReplayBuffer.add` 单步 Batch 会触发 n-step shape 错误；必须用 `Collector` 进 `VectorReplayBuffer`，并 `reset_before_collect=True`。
4. 更新 `experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`、`smoke_tianshou_cql_cartpole/README.md`。
5. 本轮未接 CARLA、未占 GPU、未改主项目。

## 本轮已完成（Round 24，2026-12-11 续）

1. 新增 `experiments/rl_algorithms/smoke_tianshou_cql_pendulum/`：Tianshou 2.1 连续 `CQL` + `SACPolicy` + `ContinuousActorProbabilistic/ContinuousCritic`；Collector 采 5,000 Pendulum transitions，1,000 updates。
2. 结果：训练正常结束，18.7 s；`best_reward=0.0`（没有 test collector，不是性能）。
3. 记录坑：连续 CQL 需要手搭 actor/critic/optimizer/alpha；`CQL` 默认 action bounds [-1,1] 与 Pendulum [-2,2] 不一致，正式实验要确认 scaling。
4. 更新 `experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`、`smoke_tianshou_cql_pendulum/README.md`、`frameworks_survey.md`。
5. 本轮未接 CARLA、未占 GPU、未改主项目。

## 本轮已完成（Round 25，2026-12-11 续）

1. 新增 `experiments/rl_algorithms/smoke_tianshou_td3bc_pendulum/`：Tianshou 2.1 `TD3BC` + `ContinuousDeterministicPolicy` + 双 critic；Collector 采 5,000 Pendulum transitions，1,000 updates。
2. 结果：训练正常结束，7.9 s；`best_reward=0.0`（没有 test collector，不是性能）。
3. 记录坑：`ContinuousActorDeterministic(max_action=2.0)` + 默认 action scaling/bound 会警告，正式实验用 `unbounded=True` 或关 scaling/bound。
4. 更新 `experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`、`smoke_tianshou_td3bc_pendulum/README.md`、`frameworks_survey.md`。
5. 本轮未接 CARLA、未占 GPU、未改主项目。

## 本轮已完成（Round 26，2026-12-11 续）

1. 新增 `experiments/rl_algorithms/r16_transitions/`：合成 r16 转移构造器 + 单测；**没有真实数据参与**。
2. 合成 3 cases × 12 frames：`episodes=3/transitions=33/state_dim=53`，action/reward finite；单测覆盖 shape/done、gap 切分、steer 符号、坏行跳过，`ALL_TESTS_OK`。
3. 明确假设：state=traj 12+route 40+token 1；action=traj 首点推 3 维代理控制；reward=progress/speed/smooth proxy；无碰撞/红灯/到达标签。
4. 更新 `experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`、`r16_transitions/README.md`、`ivfc_adaptation.md`。
5. 本轮未接 CARLA、未占 GPU、未改主项目。

## 本轮已完成（Round 27，2026-12-11 续）

> 注：本轮尝试的 Tianshou TD3+BC 已在 Round 25 记录过，属重复结果，已跳过，不重复提交；改为补 Acme 框架 survey。

1. 新增 `notes/rl_algorithms/acme_survey.md`：Acme 框架卡片、JAX/TF agents 列表、离线示例、依赖版本、与 SB3/d3rlpy/TorchRL 对比、IVFC 建议。
2. 关键核查：commit `1bc05be`（2026-11-12），Apache-2.0；JAX agents 22 个、TF agents 17 个；离线有 CQL/BC/BCQ/CRR 示例；依赖 `jax==0.4.3`/`tensorflow==2.8.0`/`dm-reverb==0.7.2`，版本老。
3. 结论：Acme 只读参考，不作 IVFC 第一起点；核心无 CARLA，仍需自建 dm_env/Gym adapter。
4. 更新 `SUMMARY.md`、`STATE.md`、`frameworks_survey.md`、`repos/rl_algorithms/MANIFEST.md`、`papers/rl_algorithms/INDEX.md`。
5. 本轮未接 CARLA、未占 GPU、未改主项目。

## 本轮已完成（Round 28，2026-12-11 续）

1. 新增 `experiments/rl_algorithms/maskable_ppo_token_mock/`：5 类 decision token + action mask，`MaskablePPO` 30k 步，CPU。
2. 结果：eval mean 25.3、progress 76.7m、**非法动作 0**；token 分布 accelerate 192/constant 895/left 0/right 0/stop 0（策略塌缩）。
3. 结论：action mask 链路可用，但“有 mask”不等于 token 有用；reward/token 映射需要重设计，否则策略只用最省事的 token。
4. 更新 `experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`、`maskable_ppo_token_mock/README.md`。
5. 本轮未接 CARLA、未占 GPU、未改主项目。

## 本轮已完成（Round 29，2026-12-11 续）

1. 新增 `experiments/rl_algorithms/dagger_mock/`：expert rule policy → BC → 3 轮 DAgger（学生 rollout + 专家在访问状态打标），CPU。
2. 结果：expert 80.3；BC 74.1；DAgger 72.7（3 轮，数据 3,216→7,853）；progress 都到终点；总耗时 5.5 s。
3. 结论：**DAgger 在 mock 上没有提升，反而略降**；BC loss 3e-4 但闭环 reward 低，专家简单/学生很快到终点导致分布纠正无增量。
4. 更新 `experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`、`dagger_mock/README.md`。
5. 本轮未接 CARLA、未占 GPU、未改主项目。

## 本轮已完成（Round 30，2026-12-11 续）

1. 新增 `experiments/rl_algorithms/bc_residual_sac_mock/`：BC（20 episodes/3,216 states）作冻结 base + residual SAC 20k 步，CPU。
2. 结果：expert 80.3；BC 74.1；BC+residual SAC 71.8±0.6；BC loss 2.5e-4；158.0 s。
3. 结论：**BC+residual 在 mock 上没有提升**；rule base 80.3→85.7，但 BC base 74.1→71.8，说明 base 动作分布/残差幅度很关键。
4. 更新 `experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`、`bc_residual_sac_mock/README.md`、`ivfc_adaptation.md`。
5. 本轮未接 CARLA、未占 GPU、未改主项目。

## 本轮已完成（Round 31，2026-12-11 续）

1. 新增 `experiments/rl_algorithms/bc_residual_ppo_mock/`：BC base + residual PPO 50k，α=0.25/0.5，CPU。
2. 结果：BC 74.1；residual PPO α=.25 65.3±1.3、α=.5 59.1±0.6；18.5 s/run。
3. 结论：**BC base 上 residual PPO 更差**（比 SAC residual 71.8 还低）；假设 residual 随机初始化、训练初期推离 BC base，且无 KL/行为正则。
4. 更新 `experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`、`bc_residual_ppo_mock/README.md`、`ivfc_adaptation.md`。
5. 本轮未接 CARLA、未占 GPU、未改主项目。

## 本轮已完成（Round 32，2026-12-11 续）

1. 新增 `experiments/rl_algorithms/bc_residual_zeroinit_sac_mock/`：residual actor `mu` 零初始化、`log_std` 固定 -3，SAC 20k，CPU。
2. 结果：expert 80.3；BC 74.1；zero-init residual SAC **21.3±9.9**；113.7 s。
3. 结论：**只零初始化 residual 不够**；step 0 等价 BC，但 SAC 均值仍漂移，闭环崩溃。需要 KL/BC 正则、幅度惩罚、小学习率/早停。
4. 更新 `experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`、`bc_residual_zeroinit_sac_mock/README.md`、`ivfc_adaptation.md`。
5. 本轮未接 CARLA、未占 GPU、未改主项目。

## 本轮已完成（Round 33，2026-12-11 续）

1. 新增 `experiments/rl_algorithms/bc_residual_penalty_sac_mock/`：BC base + residual SAC，`alpha=0.1`，训练奖励加 `-0.05*||residual||²`，20k 步，CPU。
2. 结果：expert 80.3；BC 74.1；penalty residual **81.2±1.0（raw env 评估）**；res progress 100.4；112.7 s。
3. 结论：**小 alpha + L2 residual 惩罚是 BC+residual 系列第一个明确提升**；无惩罚 71.8、zero-init 21.3、PPO 65.3。评估必须用 raw env，训练惩罚分会混淆比较。
4. 更新 `experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`、`bc_residual_penalty_sac_mock/README.md`、`ivfc_adaptation.md`。
5. 本轮未接 CARLA、未占 GPU、未改主项目。

## 本轮已完成（Round 34，2026-12-11 续）

1. 新增 `notes/rl_algorithms/residual_rl_survey.md`：RPL（arXiv:1812.06298）与 Johannink residual RL（arXiv:1812.03201）的文献、工程约束、IVFC 最小实验矩阵；不与已有 model-based/framework survey 重复。
2. `bc_residual_penalty_sac_mock` 增加 `SEED` 支持、`sweep.sh` 和 `analyze_sweep.py`，CPU 跑 3 seeds + α/penalty 单因素扫描（7 runs）。
3. 结果：α=.1/pen=.05 3 seeds 81.2/83.4/80.4（mean **81.7±1.6**；同 run BC 74.1/74.5/73.6）；α=.05 74.7、α=.2 77.6、pen=.1 73.5、pen=.02 81.2（其余 seed 0）。
4. 结论：penalty residual 的提升可跨 3 seeds 复现；α=.1 是当前 sweet spot，penalty .02–.05 不敏感、.1 过强；无惩罚/零初始化/PPO 仍退化。
5. 更新 `experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`、`ivfc_adaptation.md`、`residual_rl_survey.md`、`bc_residual_penalty_sac_mock/README.md`。
6. 未接 CARLA、未占 GPU、未改主项目；主闭环 S4-0002 未干预。

## 本轮已完成（Round 35，2026-12-11 续）

1. 新增 `experiments/rl_algorithms/bc_residual_smooth_sac_mock/`：在 L2 幅度惩罚上加 residual 平滑惩罚 `γ||r_t-r_{t-1}||²`（第一帧不罚），CPU 20k 步。
2. seed 0 γ 扫描：γ=.02 72.4、.05 74.7、.10 77.1，均低于 L2-only 81.2；平滑配置内部 `res_abs_l1` .614→.302、`res_diff_l1` .075→.037。
3. γ=.1 补 seed 1/2：77.1/76.0/71.1（mean **74.7±3.2**），确认是负结果；平滑降低 residual 幅度/抖动，但 reward 损失更大。
4. 结论：默认关闭 residual 平滑惩罚；若 CARLA comfort 是硬指标，优先推理端 EMA/物理动作 jerk/更小 γ（.005–.01），并做 3 seeds（注：Round 36 EMA、Round 38 jerk 均已测，均无稳定收益）。
5. 更新 `experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`、`ivfc_adaptation.md`、`residual_rl_survey.md`、`bc_residual_smooth_sac_mock/README.md`。
6. 未接 CARLA、未占 GPU、未改主项目；主闭环 S4-0002 未干预。

## 本轮已完成（Round 36，2026-12-11 续）

1. 新增 `experiments/rl_algorithms/bc_residual_ema_mock/`：训练与 L2-only 相同，训练后仅推理端做 residual EMA `f_t=(1-κ)f_{t-1}+κr_t`，κ=1.0/0.7/0.5/0.3，3 seeds。
2. 结果：reward mean 81.67/81.50/81.17/79.77；κ 降低时 `res_abs_l1` 0.836→1.002、`res_diff_l1` 0.063→0.089、`act_diff_l1` 0.010→0.013，comfort 代理反而变差。
3. 结论：**推理端 EMA 是负结果**；训练/推理不一致 + 反馈滞后，滤波后状态被带偏，策略输出更大的 residual 来补偿。
4. 下一步：训练时加物理动作 jerk 惩罚或 filter-aware training；不要训练后直接套 EMA（注：Round 37 已证 filter-aware 也为负结果）。
5. 更新 `experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`、`ivfc_adaptation.md`、`residual_rl_survey.md`、`bc_residual_ema_mock/README.md`。
6. 未接 CARLA、未占 GPU、未改主项目；主闭环 S5-0004 未干预。

## 本轮已完成（Round 37，2026-12-11 续）

1. 新增 `experiments/rl_algorithms/bc_residual_filteraware_sac_mock/`：训练时就用 residual EMA `f_t=(1-κ)f_{t-1}+κr_t`，并把 `f_{t-1}` 拼进观测（10→13 维），κ=.5/.7，3 seeds。
2. 结果：κ=.5 82.6/75.7/76.8（mean **78.4±3.7**）；κ=.7 80.9/78.3/80.5（mean **79.9±1.4**）；L2-only 81.7。comfort 指标没有改善，`res_diff_l1`/`act_diff_l1` 反而略高。
3. 结论：**filter-aware 训练也是负结果**；20k 步不足以学会补偿滤波滞后，κ=.5 seed 方差大；不能只看 seed0 的 82.6。
4. 下一步：物理动作 jerk 惩罚、filter-aware 扩到 50k–100k 步、5 seeds；仍 mock（注：Round 38 jerk 也不稳健）。
5. 更新 `experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`、`ivfc_adaptation.md`、`residual_rl_survey.md`、`bc_residual_filteraware_sac_mock/README.md`。
6. 未接 CARLA、未占 GPU、未改主项目；主闭环 S6-0003 未干预。

## 本轮已完成（Round 38，2026-12-11 续）

1. 新增 `experiments/rl_algorithms/bc_residual_jerk_sac_mock/`：L2 penalty + 执行动作 jerk 惩罚 `γ||a_exec,t-a_exec,t-1||_1`，`a_exec` 用 env 后处理后的 throttle/brake/steer；seed 0 扫 γ=.05/.10/.20。
2. seed 0：γ=.05 83.1（res_abs .723、res_diff .048）、.10 82.5、.20 79.3；L2-only 81.2，seed 0 看起来有希望。
3. γ=.05 补 seed 1/2：79.3/80.7，3-seed mean **81.0±1.9**，低于 81.7；`act_diff_l1` .012 vs 基线 .010，没有稳健 comfort 收益。
4. 结论：**物理 jerk 惩罚不稳健**；env 已有动作速率惩罚，外部 jerk 可能是双重约束；不能只看 seed 0 的 83.1。
5. 更新 `experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`、`ivfc_adaptation.md`、`residual_rl_survey.md`、`bc_residual_jerk_sac_mock/README.md`。
6. 未接 CARLA、未占 GPU、未改主项目；主闭环 S7-0057 未干预。

## 本轮已完成（Round 39，2026-12-11 续）

1. 新增 `experiments/rl_algorithms/r16_offline_smoke/`：用 `r16_transitions` 生成 20 cases × 60 frames → **1,180 transitions / 20 episodes**，state 53 / action 3，接 d3rlpy `MDPDataset` + IQL/TD3+BC。
2. 结果：2k 步 action MSE IQL .00038、TD3+BC .00444；5k 步 IQL .357、TD3+BC .0528；save/load OK；总耗时 ~20/48 s。
3. 结论：**链路跑通，但离线指标不稳定**；合成动作退化（brake 恒 0、steer 仅 [-.117,.147]）、无验证集/早停，长训练反而退化；没有真实 r16，不能宣称离线效果。
4. 下一步：真实 r16 挂载后跑 `--jsonl`、按 case 分 train/val、控制器反推动作、加 early stopping；合成阶段可加 CQL/Cal-QL 对照。
5. 更新 `experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`、`r16_transitions/README.md`、`r16_offline_smoke/README.md`。
6. 未接 CARLA、未占 GPU、未改主项目；主闭环 S7-0057 未干预。

## 本轮已完成（Round 40，2026-12-11 续）

1. 新增 `experiments/rl_algorithms/r16_offline_val_smoke/`：合成 20 cases，按 case 分 **16 train / 4 val**（944 / 236 transitions），跑 IQL/TD3+BC/CQL/Cal-QL × 2k/5k 步。
2. 结果：val MSE IQL .00022→.38248；TD3+BC .01413→.33120；CQL .00208→.00054；Cal-QL .01030→.00104；总耗时 407.2 s。
3. 结论：val 与 train 很接近，但 IQL/TD3+BC 5k 出现 actor 漂移；CQL/Cal-QL 5k 继续改善但慢 4–5×（113–125 s）；合成/proxy/单 seed，**不能据此说 CQL/Cal-QL 在 r16 更好**，只能说明必须按 val 早停/选 checkpoint。
4. 下一步：真实 r16 挂载后加 1k/2k/4k checkpoint、早停、多 seed；当前不宣称离线效果。
5. 更新 `experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`、`r16_offline_val_smoke/README.md`、`offline_rl_survey.md`。
6. 未接 CARLA、未占 GPU、未改主项目；主闭环 S8-0032 未干预。

## 本轮已完成（Round 41，2026-12-11 续）

1. 新增 `experiments/rl_algorithms/r16_qrank_smoke/`：合成 r16 16/4 split，训练 IQL/CQL 2k 步，对每个 val state 用专家动作 + 8 个 σ=.05 高斯扰动，评估 Q 排序。
2. 结果：IQL `pair_acc=.516 top1=.008 q_margin≈0`（Q 几乎平）；CQL `pair_acc=.902 top1=.555 q_margin=.785`；总耗时 54.6 s。
3. 结论：**action MSE 低 ≠ Q 可用于重排**；IQL Q 对该扰动无判别力，CQL Q 有信号但 top1 仅 55.5%，远不能当可靠安全 veto。合成/proxy/单 seed/单 σ，不能外推 r16。
4. 下一步：真实 r16 候选（专家轨迹 + 控制器扰动）、多 σ/多 seed、Q 校准；仍 CPU-only。
5. 更新 `experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`、`r16_qrank_smoke/README.md`、`offline_rl_survey.md`、`ivfc_adaptation.md`。
6. 未接 CARLA、未占 GPU、未改主项目；主闭环 S8-0032 未干预。

## 本轮已完成（Round 42，2026-12-11 续）

1. 新增 `experiments/rl_algorithms/r16_earlystop_smoke/`：合成 16/4 split，IQL/TD3+BC/CQL/Cal-QL 各训练一次 5k 步，每 1k 用 `epoch_callback` 评估 val action MSE，选 best checkpoint。
2. 结果：IQL best 3k `.00009`（5k `.38248`）；TD3+BC 2k `.01413`（5k `.33120`）；CQL 5k `.00054`；Cal-QL 4k `.00037`（5k `.00104`）；总耗时 312.2 s。
3. 结论：**固定 5k 对 3/4 算法不是最佳**；early stopping 对 IQL/TD3+BC 收益巨大，最佳步数因算法而异；合成/proxy/单 seed，步数不能搬到真实 r16。
4. 下一步：真实 r16 到位后每 1k checkpoint + val 选模型，多 seed/多 split，并加 Q 排序指标；仍 CPU-only。
5. 更新 `experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`、`r16_earlystop_smoke/README.md`、`offline_rl_survey.md`、`ivfc_adaptation.md`。
6. 未接 CARLA、未占 GPU、未改主项目；主闭环 S8-0032 未干预。

## 本轮已完成（Round 43，2026-12-11 续）

1. 新增 `experiments/rl_algorithms/smoke_tianshou_bcq_pendulum/`：RandomPolicy 采 5,000 Pendulum transitions，Tianshou 2.1 continuous BCQ（VAE + perturbation + double critic），1,000 updates。
2. 结果：训练/预测链路通过，pred finite，8.3 s；`best_reward=0` 是因为没有 test collector，**不是性能**。
3. 坑：BCQ algorithm 层没有 `compute_action`，要用 `algorithm.policy.compute_action`；Tianshou 2.1 的 CRR 只有 discrete，本次未 smoke。
4. 结论：BCQ 只作备选实现/交叉验证，不改变 d3rlpy IQL/CQL 的 r16 首选；不做算法效果结论。
5. 更新 `experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`、`smoke_tianshou_bcq_pendulum/README.md`、`frameworks_survey.md`。
6. 未接 CARLA、未占 GPU、未改主项目；主闭环 news8-0006 未干预。

## 本轮已完成（Round 44，2026-12-11 续）

1. 新增 `experiments/rl_algorithms/smoke_tianshou_discrete_crr_bcq_cartpole/`：RandomPolicy 采 5,000 CartPole transitions，Tianshou 2.1 DiscreteCRR + DiscreteBCQ，各 1,000 updates。
2. 结果：DiscreteCRR 2.7 s、DiscreteBCQ 1.4 s，总 8.3 s；pred finite；随机数据/无 test collector，**无性能意义**。
3. 坑：`DiscreteCritic` 用 `last_size=动作数`，不是 `action_shape`；CRR 只有 discrete；continuous 离线仍是 d3rlpy IQL/CQL/BCQ。
4. 结论：Tianshou 离线覆盖补齐（continuous BCQ + DiscreteCRR/DiscreteBCQ），但都只是链路验证，不能据此选算法。
5. 更新 `experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`、`smoke_tianshou_discrete_crr_bcq_cartpole/README.md`、`frameworks_survey.md`。
6. 未接 CARLA、未占 GPU、未改主项目；主闭环 news8-0006 未干预。

## 本轮已完成（Round 45，2026-12-11 续）

1. 新增 `notes/rl_algorithms/diffusion_policy_act_survey.md`：只读 survey **Diffusion Policy**（arXiv:2303.04137）与 **ACT / Action Chunking with Transformers**（arXiv:2304.13705）。
2. 要点：Diffusion Policy 用条件去噪生成动作序列 + receding horizon，多模态/训练稳定但迭代推理慢；ACT 用 action chunk + Transformer + temporal ensembling，单次前向更适合 10Hz；两者都是模仿学习，不是 RL。
3. 结论：第一版不替换 AutoMoT 动作头；若真实 r16 显示多模态/边缘场景问题，优先试 ACT-style chunk head 的离线 action loss + CPU 延迟，再考虑 diffusion；residual RL + SafetyMonitor 仍是补 reward/安全的现实路线。
4. 未跑新实验（仅文献 survey）；未接 CARLA、未占 GPU；主闭环 S1-0032 未干预。
5. 更新 `SUMMARY.md`、`STATE.md`、`ivfc_adaptation.md`。

## 本轮已完成（Round 46，2026-12-12 续）

1. 新增 `experiments/rl_algorithms/r16_chunk_head_smoke/`：合成 16/4 case split，H=10，per-step MLP vs chunk MLP（一次输出 10×3），300 epochs。
2. 结果：per-step first MSE `.000463`；chunk first `.000800`（更差）；chunk all `.000389`；latency per step `.028 ms` vs per chunk `.030 ms`（每动作 `.003 ms`，约 10× 更低）。
3. 结论：action chunk 的吞吐优势成立，但玩具 MLP 的 first-action 精度下降；这不是 ACT（无 Transformer/CVAE/temporal ensembling）；真实 CARLA 延迟由 base/视觉主导，不能外推。
4. 下一步：加 first-action loss / temporal ensembling / ACT-lite，真实 r16 到位后替换合成数据；仍 CPU-only。
5. 更新 `experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`、`r16_chunk_head_smoke/README.md`、`diffusion_policy_act_survey.md`、`ivfc_adaptation.md`。
6. 未接 CARLA、未占 GPU、未改主项目；主闭环 S8-0032 未干预。

## 本轮已完成（Round 47，2026-12-12 续）

1. 新增 `experiments/rl_algorithms/r16_chunk_loss_smoke/`：H=10，chunk loss `MSE(all) + λ*MSE(first)`，λ=0/5/20/100，对比 per-step。
2. 结果：per-step first `.000463`；chunk first `.000944/.000763/.000823/.000865`（λ=5 最好，仍差）；all chunk MSE `.000362–.000394`；总耗时 7.7 s。
3. 结论：简单 first-action loss 加权不能追平 per-step；需要 temporal ensembling/Transformer/CVAE；chunk 的 10× 延迟优势只在“一次执行整段/跳过前向”时成立，receding horizon 每步重前向就没有这个优势。
4. 下一步：实现 temporal ensembling + ACT-lite（Transformer+CVAE），真实 r16 到位后替换合成数据；仍 CPU-only。
5. 更新 `experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`、`r16_chunk_loss_smoke/README.md`、`diffusion_policy_act_survey.md`、`ivfc_adaptation.md`。
6. 未接 CARLA、未占 GPU、未改主项目；主闭环 S8-0032 未干预。

## 本轮已完成（Round 48，2026-12-12 续）

1. 新增 `experiments/rl_algorithms/r16_chunk_ensemble_smoke/`：H=10，比较 per-step / open-loop chunk / receding horizon / causal temporal ensembling（decay=0/.2/.5），3 seeds。
2. 结果：per-step mean `.000204`；open-loop `.000367`；receding `.000239`（范围 `.000092–.000485`）；ensemble decay=0/.2/.5 为 `.000315/.000282/.000246`。
3. 结论：**per-step 仍最好**；temporal ensembling 主要改善稳定性/相对 receding 的均值，但未超越 per-step；open-loop 误差累积最差；chunk 的 10× 吞吐只在开环执行时成立。
4. 下一步：ACT-lite（Transformer+CVAE）同口径比较；真实 r16 到位后替换合成数据；仍 CPU-only。
5. 更新 `experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`、`r16_chunk_ensemble_smoke/README.md`、`diffusion_policy_act_survey.md`、`ivfc_adaptation.md`。
6. 未接 CARLA、未占 GPU、未改主项目；主闭环 S7-0057 未干预。

## 本轮已完成（Round 49，2026-12-12 续）

1. 新增 `experiments/rl_algorithms/r16_offline_bcq_crr_smoke/`：合成 r16-like 16/4 case split（944/236），d3rlpy BCQ/CRR，2k/5k 步，val action MSE/MAE。
2. 结果：BCQ val .00249/.00220；CRR 2k .73451（严重未收敛）、5k .00434；总耗时 94.3 s。
3. 结论：BCQ/CRR 都能接入 r16-like 数据，但 CRR 短训练不稳；两者都不如已有 IQL/CQL/Cal-QL 的 best val（.00009–.00104），但单 seed/合成 proxy，不能排序。
4. 下一步：真实 r16 到位后按 case 分 train/val、1k–5k checkpoint、多 seed；BCQ/CRR 仅作对照；仍 CPU-only。
5. 更新 `experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`、`r16_offline_bcq_crr_smoke/README.md`、`offline_rl_survey.md`、`ivfc_adaptation.md`。
6. 未接 CARLA、未占 GPU、未改主项目；主闭环 S7-0057 未干预。

## 本轮已完成（Round 50，2026-12-12 续）

1. 新增 `notes/rl_algorithms/lerobot_survey.md`：只读 survey LeRobot（PyPI 0.7.1，Apache-2.0，Python>=3.12，main `09227cf` 2026-12-10，~29k stars）。
2. 覆盖：LeRobotDataset（Parquet+MP4）、ACT/Diffusion/VQ-BeT/DiT、HIL-SERL/TDMPC、VLA/world/reward models、`lerobot-train/eval/rollout` CLI、LIBERO/MetaWorld 仿真。
3. 结论：LeRobot 是机器人模仿学习/动作头工具链，不是 CARLA RL 框架；ACT/Diffusion 实现和数据集格式有参考价值，但需 Python 3.12 独立环境 + 数据格式转换；未安装/未跑 smoke，不替换 AutoMoT。
4. 更新 `frameworks_survey.md`、`SUMMARY.md`、`STATE.md`；未接 CARLA、未占 GPU；主闭环 S8-0032 未干预。

## 本轮已完成（Round 51，2026-12-12 续）

1. RecurrentPPO residual strong α=.25 跑 3 seeds：seed 0/1/2 = 91.3/81.4/84.3，mean **85.7±5.1**；单次 60–71 s。
2. 结论：**91.3 是 seed0 幸运值，不可复现**；3-seed mean 与 SAC 85.7 持平，seed1 只比 base 高 1.1；weak α=.5 仍崩到 5.2。
3. 更新 `experiments/rl_algorithms/recurrent_ppo_residual_mock/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`、`residual_rl_survey.md`、`ivfc_adaptation.md`。
4. 未接 CARLA、未占 GPU、未改主项目；主闭环 S8-0032 未干预。

## 本轮已完成（Round 52，2026-12-12 续）

1. RecurrentPPO residual strong α=.10 / .15 各 3 seeds（seed 0/1/2），20k 步，CPU。
2. 结果：α=.10 = 85.8/80.6/87.6（mean **84.7±3.6**）；α=.15 = 78.7/81.1/82.3（mean **80.7±1.8**）；α=.25 仍 85.7±5.1。
3. 结论：**没有稳定 alpha**；α=.15 基本等于 base（80.3），α=.1/.25 方差大，α 与收益非单调；停止继续扫 alpha，RecurrentPPO 不作第一版 residual 首选。
4. 更新 `experiments/rl_algorithms/recurrent_ppo_residual_mock/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`、`residual_rl_survey.md`、`ivfc_adaptation.md`。
5. 未接 CARLA、未占 GPU、未改主项目；主闭环 S1-0032 未干预。

## 本轮已完成（Round 53，2026-12-12 续）

1. Residual SAC strong/weak α=.25 各 3 seeds（seed 0/1/2），20k 步，固定 eval seeds 123–132，CPU。
2. 结果：strong = 85.4/69.6/77.0，mean **77.3±7.9**（低于 base 80.3）；weak = 73.2/73.7/79.6，mean **75.5±3.6**（远高于 base 28.0，但低于单 seed 82.4）。
3. 结论：**strong SAC 85.7 单 seed 不可复现**，residual 可能破坏强 base；weak base 补救方向成立但真实均值约 75；P0 的 mock 证据比之前弱，真实 AutoMoT 必须多 seed。
4. 更新 `experiments/rl_algorithms/residual_sac_mock/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`、`residual_rl_survey.md`、`ivfc_adaptation.md`。
5. 未接 CARLA、未占 GPU、未改主项目；主闭环 S1-0032 未干预。

## 本轮已完成（Round 54，2026-12-12 续）

1. Residual PPO strong/weak α=.25 各 3 seeds（seed 0/1/2），50k 步，固定 eval seeds 123–132，CPU。
2. 结果：strong = 86.6/88.0/90.1，mean **88.2±1.8**（三个都高于 base 80.3）；weak = 72.0/43.1/49.2，mean **54.8±15.2**。
3. 结论：**strong base 小修正优先 PPO**（3 seeds 最稳）；**weak base 大修正优先 SAC**（75.5±3.6 更稳）；单 seed 86.6 低估了 PPO strong；算法选择取决于 base 强度。
4. 更新 `experiments/rl_algorithms/residual_ppo_mock/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`、`residual_rl_survey.md`、`ivfc_adaptation.md`。
5. 未接 CARLA、未占 GPU、未改主项目；主闭环 S1-0032 未干预。

## 本轮已完成（Round 55，2026-12-12 续）

1. Residual PPO strong α=.10/.15/.20/.25 各 3 seeds（50k 步，固定 eval seeds 123–132，CPU）。
2. 结果：α=.10 88.0±0.5、α=.15 **92.8±0.5**、α=.20 87.8±0.9、α=.25 88.2±1.8；α=.15 三个 seed 92.3–93.3。
3. 结论：**α=.15 是明显 sweet spot**，稳定且远高于 base 80.3；α 与收益非单调，不能直接把 .15 搬到 CARLA/真实 AutoMoT，必须重扫。
4. 更新 `experiments/rl_algorithms/residual_ppo_mock/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`、`residual_rl_survey.md`、`ivfc_adaptation.md`。
5. 未接 CARLA、未占 GPU、未改主项目；主闭环 S1-0032 未干预。

## 本轮已完成（Round 56，2026-12-12 续）

1. Residual PPO strong 细扫：α=.125/.175 各 3 seeds，α=.15 扩到 5 seeds（50k 步，固定 eval seeds 123–132，CPU）。
2. 结果：α=.125 90.2±0.7；α=.15 **92.1±1.1（5 seeds：93.3/92.7/92.3/92.0/90.3）**；α=.175 89.7±0.3。
3. 结论：**α=.15 仍是最好的点**，5-seed 均值 92.1±1.1；细扫两侧更低，peak 较窄；仍是 mock 信号，真实 AutoMoT 必须重扫。
4. 更新 `experiments/rl_algorithms/residual_ppo_mock/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`、`residual_rl_survey.md`、`ivfc_adaptation.md`。
5. 未接 CARLA、未占 GPU、未改主项目；主闭环 S8-0032 未干预。

## 本轮已完成（Round 57，2026-12-12 续）

1. 新增 `experiments/rl_algorithms/residual_ppo_penalty_mock/`：strong PPO α=.15 + L2 residual penalty `r'=r_env-β||res||²`，β=.01/.05/.10 各 3 seeds，50k 步，CPU。
2. 结果：β=.01 92.3±0.5（中性）；β=.05 90.8±2.1；β=.10 83.6±1.2；β=.10 把 res_abs 1.3→.37、res_diff .017→.009，但 `act_diff_l1` 仍 ~.011。
3. 结论：**strong PPO 不需要默认加 L2 residual penalty**；β=.01 中性，β≥.05 伤 reward；residual 平滑 ≠ 物理动作平滑，comfort 应做物理 jerk/速率限制。
4. 更新 `experiments/rl_algorithms/residual_ppo_penalty_mock/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`、`residual_rl_survey.md`、`ivfc_adaptation.md`。
5. 未接 CARLA、未占 GPU、未改主项目；主闭环 S1-0032 未干预。

## 本轮已完成（Round 58，2026-12-12 续）

1. 新增 `experiments/rl_algorithms/residual_ppo_jerk_mock/`：strong PPO α=.15 + executed-action jerk penalty `r'=r_env-γ||Δa_exec||_1`，γ=.01/.05/.10 各 3 seeds，50k 步，CPU。
2. 结果：γ=.01/.05/.10 mean 91.9±0.2 / 92.3±0.1 / 92.4±0.8；baseline 92.1±1.1；`act_diff_l1` 始终 ~.011。
3. 结论：**executed jerk 惩罚没有稳定 comfort 收益**；env 已有动作速率惩罚，双重约束抵消；不要默认加，改用硬速率限制或 jerk-as-cost。
4. 更新 `experiments/rl_algorithms/residual_ppo_jerk_mock/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`、`residual_rl_survey.md`、`ivfc_adaptation.md`。
5. 未接 CARLA、未占 GPU、未改主项目；主闭环 S2-0012 未干预。

## 本轮已完成（Round 59，2026-12-12 续）

1. 新增 `experiments/rl_algorithms/residual_ppo_ratelimit_mock/`：strong PPO α=.15，收紧 env 硬速率限制 medium（steer .10/throttle .15）与 tight（.05/.10），各 3 seeds，50k 步，CPU。
2. 结果：medium 90.9±1.6、tight 88.8±1.1，低于 baseline 92.1±1.1；`act_diff_l1` 仍 ~.011；base eval 也从 80.3 降到 79.4/78.3。
3. 结论：**更紧的硬速率限制略降 reward，且没有降低 act_diff**；只能作 SafetyMonitor 最后一道闸，不能假设 comfort 收益。
4. 更新 `experiments/rl_algorithms/residual_ppo_ratelimit_mock/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`、`residual_rl_survey.md`、`ivfc_adaptation.md`。
5. 未接 CARLA、未占 GPU、未改主项目；主闭环 S2-0012 未干预。

## 本轮已完成（Round 60，2026-12-12 续）

1. 新增 `notes/rl_algorithms/safety_shield_survey.md`：只读 survey **Alshiekh et al. 2018**（arXiv:1708.08611）与 **Dalal et al. 2018**（arXiv:1801.08757）。
2. 要点：Alshiekh 用 temporal logic 合成 shield（pre/post-decision），有形式化规格但连续状态抽象难；Dalal 在连续动作后加 safety layer，用线性化模型解析投影动作，实验零违反但依赖模型准确。
3. 结论：IVFC 第一版仍用规则版 SafetyMonitor；若升级动作投影，参考 Dalal，但必须保留规则兜底、记录 intervention rate、做 shield on/off 评估；不把论文零违反外推 CARLA。
4. 更新 `SUMMARY.md`、`STATE.md`、`safe_rl_note.md`、`safety_shield_survey.md`；未接 CARLA、未占 GPU；主闭环 S4-0002 未干预。

## 本轮已完成（Round 61，2026-12-12 续）

1. 新增 `experiments/rl_algorithms/shield_replay_mock/`：strong residual PPO α=.15 训练 50k，20 episodes shield off/on 回放。
2. 结果：off/on reward 都是 93.5、progress 100.3、arrival 20、off-road 0；intervention 5.5% 全部是 throttle/brake mutex；speed/lateral/hard 规则 0 次。
3. 结论：mock 太简单、策略本身已安全，不能把“零违规”当 shield 有效证据；需要 weak/dangerous 策略或真实风险场景。
4. 更新 `experiments/rl_algorithms/shield_replay_mock/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`、`safety_shield_survey.md`。
5. 未接 CARLA、未占 GPU、未改主项目；主闭环 S4-0002 未干预。

## 本轮已完成（Round 62，2026-12-12 续）

1. 新增 `experiments/rl_algorithms/shield_replay_dangerous_mock/`：base_weak 与 random 两个危险策略，20 episodes shield off/on 回放。
2. 结果：base_weak reward 31.3→52.1、progress 78.1→100.3、arrival 8→20、off-road 12→0，intervention 8.9%；random reward -221.7→-386.7、off-road 17→1、progress 11.6，intervention 100%。
3. 结论：**shield 能救可纠正的弱策略，但对完全随机策略只能减少出界、无法恢复任务**；必须同时看 reward/progress/arrival/off-road/intervention，不能只看安全或 reward。
4. 更新 `experiments/rl_algorithms/shield_replay_dangerous_mock/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`、`safety_shield_survey.md`。
5. 未接 CARLA、未占 GPU、未改主项目；主闭环 S5-0004 未干预。

## 本轮已完成（Round 63，2026-12-12 续）

1. 新增 `experiments/rl_algorithms/shield_replay_weak_ppo_mock/`：weak residual PPO α=.5，2 seeds，20 episodes shield off/on 回放。
2. 结果：reward 64.2/53.4 → 72.7/72.3；progress/arrival/off-road 不变（20/20 到终点、无出界）；intervention 33.7%/55.5%，几乎全是 speed cap + mutex。
3. 结论：**shield 可能变成“隐形限速控制器”**；reward 提升不等于策略更安全。必须记录 intervention reason/动作差，区分安全救场与限速 shaping。
4. 更新 `experiments/rl_algorithms/shield_replay_weak_ppo_mock/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`、`safety_shield_survey.md`。
5. 未接 CARLA、未占 GPU、未改主项目；主闭环 S6-0003 未干预。

## 本轮已完成（Round 64，2026-12-12 续）

1. 新增 `notes/rl_algorithms/skrl_survey.md`：只读 survey **skrl 2.1.2**（MIT，PyTorch/JAX/Warp，在线 RL，无 IQL/CQL/TD3+BC）。
2. 在 `envs/rl_smoke` 里 `pip install skrl==2.1.2 --no-deps` + `tqdm`，未升级 gymnasium/torch/SB3；2.x API 用 `PPO_CFG`、`compute(inputs, role)`。
3. 新增 `experiments/rl_algorithms/smoke_skrl_ppo_pendulum/`：Pendulum-v1 PPO 50k × 3 runs，skrl mean **-433.9 ± 169.2**；同 eval seeds SB3 PPO 对照 **-358.8 ± 161.7**；两边都远好于随机，但 50k 方差大，只算链路 smoke。
4. 结论：skrl 可跑、依赖轻；但**不作 IVFC 第一起点**，SB3 仍首选；skrl 适合 Isaac Lab/JAX/多智能体或需要显式改模型时；r16 离线仍用 d3rlpy。
5. 更新 `notes/rl_algorithms/skrl_survey.md`、`frameworks_survey.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`；未接 CARLA、未占 GPU、未改主项目；主闭环 S6-0003 未干预。

## 本轮已完成（Round 65，2026-12-12 续）

1. 新增 `notes/rl_algorithms/robustness_survey.md`：Tobin 2017 domain randomization（arXiv:1703.06907）与 Pinto 2017 RARL（arXiv:1703.02702）简版 survey，连同噪声/延迟实验。
2. 新增 `experiments/rl_algorithms/residual_ppo_robustness_mock/`：strong residual PPO α=.15，3 seeds；clean 训练 vs 噪声+1 步延迟增强训练，评估 clean/noise 0.5/1.0/2.0/delay 1/2/3。
3. 结果：clean 训练 clean 92.9、noise 2.0 85.4、delay 3 88.7；aug 训练所有条件低 0.2–1.0（clean 91.9）；strong base 对应 80.5/74.8/77.1。所有条件 arrival 20/20、off-road 0，退化只在 reward/comfort。
4. 结论：mock 上 clean residual 对中等噪声/延迟平滑退化，**训练时噪声/延迟增强在 50k 步内无收益**；真实 CARLA 应先测噪声/延迟分布，不要盲目 DR；任务完成率不变，不能当安全结论。
5. 更新 `robustness_survey.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`；未接 CARLA、未占 GPU、未改主项目；主闭环 S7-0057 未干预。

## 本轮已完成（Round 66，2026-12-12 续）

1. 新增 `notes/rl_algorithms/offline_to_online_survey.md`：Cal-QL（arXiv:2303.05479）、RLPD（arXiv:2302.02948）、AWAC（arXiv:2006.09359）、IQL（arXiv:2110.06169）简版 survey 与 IVFC 建议。
2. 新增 `experiments/rl_algorithms/offline_to_online_calql_mock/`：strong base + 70% 零 residual / 30% 噪声收集 30 episodes（seed0 4,827 / seed1 4,837 transitions）；Cal-QL 离线 3k → 在线 5k（保留离线 buffer）→ 从零在线 5k 对照；评估 10 episodes；2 seeds。
3. 结果（2 seeds mean）：offline 80.1、offline→online 80.8、scratch online 78.5；所有模式 arrival 10/10、off-road 0。d3rlpy `fit` → `fit_online` 链路可用，但短时间在线没有超过 PPO 的 90+。
4. 结论：Cal-QL 离线→在线不是免费提升；离线数据质量（本实验是 base+噪声，≈base）和在线步数决定上限。`fit_online` 默认不保留离线数据，需手动构造 `ReplayBuffer` 并传 buffer。
5. 更新 `offline_to_online_survey.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`；未接 CARLA、未占 GPU、未改主项目；主闭环 S8-0032 未干预。

## 本轮已完成（Round 67，2026-12-12 续）

1. 延续 offline-to-online 线：新增 `experiments/rl_algorithms/offline_to_online_calql_mock/collect_expert.py`，用 strong PPO α=.15（50k，2 seeds）收集专家 residual 数据（专家 eval 93.8/93.3；5,123/5,135 transitions）。
2. `run.py` 加 `DATA_MODE=expert`：加载专家 npz，Cal-QL 离线 3k → 在线 5k（保留离线 buffer）；2 seeds，跳过 scratch。
3. 结果：专家数据 offline 91.8、offline→online 92.9（同 seed PPO 评估 93.6，非独立 5-seed）；对比 base+噪声数据 80.1→80.8。所有模式 arrival 10/10、off-road 0。
4. 结论：**离线数据质量是主因**；Cal-QL 能克隆专家并小幅 fine-tune，但 base+噪声数据只能到 base 水平。`fit_online` 默认丢离线 buffer，仍需手动传 `ReplayBuffer`。
5. 更新 `offline_to_online_survey.md`、`offline_to_online_calql_mock/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`；未接 CARLA、未占 GPU、未改主项目；主闭环 S9-0006 未干预。

## 本轮已完成（Round 68，2026-12-12 续）

1. 新增 `notes/rl_algorithms/imitation_survey.md`：imitation 1.0.1（MIT，BC/DAgger/GAIL/AIRL）API、数据格式、SB3 2.2.1 pin 冲突与 IVFC 建议。
2. 新增 `experiments/rl_algorithms/smoke_imitation_bc_mock/`：复用 strong PPO 专家 npz，imitation BC 2 个 data seed × 3 BC seeds × 20 epochs。
3. 结果：data seed0 93.6/93.5/93.6（mean 93.6），seed1 93.1/93.1/93.1（mean 93.1），总体 93.3；专家 PPO 93.6、Cal-QL 离线 91.8/在线 92.9；所有评估 arrival 10/10、off-road 0。
4. 结论：**专家数据上 BC 是非常强的 baseline**，Cal-QL 离线/在线没有超过 BC；residual RL 必须和 BC/SFT 同 seed 对比。imitation 1.0.1 钉 SB3 2.2.1，本机用 `--no-deps` 只验证 BC；DAgger/GAIL 未验证。
5. 更新 `imitation_survey.md`、`smoke_imitation_bc_mock/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`；未接 CARLA、未占 GPU、未改主项目；主闭环 S9-0006 未干预。

## 本轮已完成（Round 69，2026-12-12 续）

1. 新增 `notes/rl_algorithms/interactive_imitation_survey.md`：DAgger（arXiv:1011.0686）、HG-DAgger（arXiv:1810.02890）、ThriftyDAgger（arXiv:2109.08273）与 IVFC 查询/安全建议。
2. 新增 `experiments/rl_algorithms/dagger_ppo_mock/`：strong PPO 专家 + 手工 DAgger，2 seeds × 3 轮 × 10 episodes；学生探索噪声 .1，专家在访问状态打标后重训 BC。
3. 结果：seed0 BC 93.6 → DAgger 93.8；seed1 BC 93.0 → 93.2；提升仅 +0.2/+0.3 且有波动；所有轮 arrival 10/10、off-road 0；数据 1,708→6,835 transitions。
4. 结论：**BC 已接近专家时，DAgger 几乎不提升**；任务太简单/分布偏移小。真实 CARLA 学生偏差大时再试 DAgger/HG-DAgger；官方 imitation DAgger 需 datasets，本轮用手工实现。
5. 更新 `interactive_imitation_survey.md`、`dagger_ppo_mock/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`；未接 CARLA、未占 GPU、未改主项目；主闭环 S9-0006 → news8-0006 未干预。

## 本轮已完成（Round 70，2026-12-12 续）

1. 新增 `experiments/rl_algorithms/residual_ppo_delay_mock/`：strong residual PPO α=.15，训练时直接加动作延迟 2/3，评估 delay 0/1/2/3；3 seeds × 20 episodes。
2. 结果（3 seeds mean）：clean 92.9/92.4/91.2/88.7；delay2 训练 91.7/91.3/90.5/88.5；delay3 训练 89.4/89.6/89.4/87.6。所有条件 arrival 60/60、off-road 0。
3. 结论：**简单训练加动作延迟没有收益**；clean 训练在所有 eval 延迟上都更好，delay-aware 训练主要增加难度。mock 观测已含上一动作，策略本身能部分适应延迟。
4. 更新 `robustness_survey.md`、`residual_ppo_delay_mock/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`；未接 CARLA、未占 GPU、未改主项目；主闭环当前 S2-0012 未干预（本轮开始时未见，可能已重启）。
5. 日志：`experiments/rl_algorithms/residual_ppo_delay_mock/run.log`。

## 本轮已完成（Round 71，2026-12-12 续）

1. 新增 `experiments/rl_algorithms/residual_ppo_delay_queue_mock/`：把 3 个待执行动作槽（9 维）拼到观测，训练 delay=2/3，评估 delay 0–3；3 seeds × 20 episodes。
2. 结果：queue delay2 91.6/91.5/90.4/87.4；queue delay3 91.0/91.0/90.6/89.0；no-queue delay2/3 为 91.7/91.3/90.5/88.5、89.4/89.6/89.4/87.6；clean 92.9/92.4/91.2/88.7。所有条件 arrival 60/60、off-road 0。
3. 结论：**显式 queue 对 delay3 有一点帮助**（比 no-queue 全面 +1.2~1.6，eval3 略高于 clean），但 eval0–2 仍不如 clean；queue delay2 基本无提升。显式 delay state 不是免费提升。
4. 更新 `robustness_survey.md`（4c）、`residual_ppo_delay_queue_mock/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`；未接 CARLA、未占 GPU、未改主项目；主闭环 S2-0012 未干预。
5. 日志：`experiments/rl_algorithms/residual_ppo_delay_queue_mock/run.log`。

## 本轮已完成（Round 72，2026-12-12 续）

1. 新增 `notes/rl_algorithms/rebrac_td7_survey.md`：ReBRAC（arXiv:2305.09836，d3rlpy 2.8.1 内置）与 TD7（arXiv:2306.02451，SALE/checkpoint，d3rlpy 无实现）简版 survey。
2. 新增 `experiments/rl_algorithms/r16_rebrac_smoke/`：复用 r16-like case-level split（944/236，53 维/3 维），ReBRAC 3×256+LayerNorm、γ=.999、batch 256；`actor_beta` 扫 .001/.1/1.0，2 seeds，2k/5k。
3. 结果：默认 β=.001 塌缩/不拟合（val .37–.92）；β=.1 最好 2k .00026，但 5k 漂移（.01285/.01133）；β=1.0 最稳：2k .00029/.00077，5k .00144/.00026。对照 IQL 2k .00022、CQL 5k .00054、Cal-QL 5k .00104、TD3+BC 5k .33120。
4. 结论：**ReBRAC 可用但强依赖 actor_beta/早停**；默认 β 不适合 944 条小数据。2k 可能最好、5k 漂移；必须每 1k 验证。TD7 只作参考，暂不实现。
5. 更新 `rebrac_td7_survey.md`、`r16_rebrac_smoke/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`；未接 CARLA、未占 GPU、未改主项目；主闭环 S2-0012 → S5-0004 未干预。

## 本轮已完成（Round 73，2026-12-12 续）

1. 新增 `experiments/rl_algorithms/r16_rebrac_curve/`：ReBRAC 每 500 步评估 val action MSE，β=.1/1.0，2 seeds，5k 步。
2. 结果（val MSE mean）：β=1.0 2.5k **.000249**、4k .000305、5k .000851；β=.1 3.5k **.002031**、5k .012091。seed0/1 best step 不同（β=1.0 4k/3.5k；β=.1 2.5k/500），固定 5k 不是最佳。
3. 结论：ReBRAC 必须每 500–1000 步验证/早停；β=1.0 更稳，β=.1 单点好但波动大/5k 漂移。当前仍是 action MSE proxy，不是闭环。
4. 更新 `rebrac_td7_survey.md`（3.1 曲线）、`r16_rebrac_curve/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`；未接 CARLA、未占 GPU、未改主项目；主闭环 S5-0004 → S6-0003 未干预。
5. 日志：`experiments/rl_algorithms/r16_rebrac_curve/run.log`。

## 本轮已完成（Round 74，2026-12-12 续）

1. 新增 `experiments/rl_algorithms/rebrac_o2o_expert_mock/`：复用 strong PPO 专家 npz（5,123/5,135 transitions，10 维/3 维），ReBRAC β=1.0 离线 5k → 在线 5k（保留离线 buffer），2 seeds。
2. 结果：offline seed0/1 93.6/93.4（mean 93.5）；offline→online 93.4/93.0（mean 93.2）。同数据 BC 93.3、Cal-QL 离线 91.8/在线 92.9、PPO 93.6；所有评估 arrival 10/10、off-road 0。
3. 结论：**ReBRAC 离线在专家 mock 上与 BC/PPO 同量级**，高于 Cal-QL 离线；但 online 5k 反而 -0.3，没有 fine-tune 收益。专家数据接近最优时不要默认在线会涨；需要扫 online 步数/学习率/采样比例。
4. 更新 `rebrac_td7_survey.md`（3.2 expert mock 闭环）、`rebrac_o2o_expert_mock/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`；未接 CARLA、未占 GPU、未改主项目；主闭环 news8-0006 未干预。
5. 日志：`experiments/rl_algorithms/rebrac_o2o_expert_mock/run_seed0.log`、`run_seed1.log`。

## 本轮已完成（Round 75，2026-12-12 续）

1. 新增 `experiments/rl_algorithms/rebrac_o2o_online_curve/`：ReBRAC 离线 5k 后在线 5k，每 1k 评估 10 episodes；2 seeds，β=1.0，保留离线 buffer。
2. 结果（2 seeds mean）：offline 93.5；online 1k 93.5、2k 93.3、3k 93.35、4k 93.3、5k 93.15；所有评估 arrival 10/10、off-road 0。
3. 结论：**专家 mock 上 ReBRAC 离线已是最佳/持平**；online 1k 中性，2k+ 无收益并略降。不要默认 fine-tune 会涨；优先保留离线策略，若必须 online 只做 1k 小步验证。
4. 更新 `rebrac_td7_survey.md`（3.2 online 曲线）、`rebrac_o2o_online_curve/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未见 controller.py/sdk.host（可能已结束），未干预。
5. 日志：`experiments/rl_algorithms/rebrac_o2o_online_curve/run.log`。

## 本轮已完成（Round 76，2026-12-12 续）

1. 新增 `experiments/rl_algorithms/rebrac_offline_curve_expert_mock/`：ReBRAC 在专家 mock 上每 1k 评估 offline checkpoint，β=.1/1.0，2 seeds，5k。
2. 结果（mean reward）：β=.1 1k–5k 93.65/93.5/93.25/92.7/92.75；β=1.0 93.5/93.45/93.45/93.35/93.4；所有评估 arrival 10/10、off-road 0。
3. 结论：**离线 5k 也不是最佳 checkpoint**；1k/2k 更好。β=.1 早期高但 seed1 从 93.5 降到 92.5；β=1.0 更稳。必须每 1k 验证/保存 best，不要固定 5k。
4. 更新 `rebrac_td7_survey.md`（3.2 offline 曲线）、`rebrac_offline_curve_expert_mock/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`；未接 CARLA、未占 GPU、未改主项目；主闭环 news8-0006 未干预。
5. 日志：`experiments/rl_algorithms/rebrac_offline_curve_expert_mock/run.log`。

## 本轮已完成（Round 77，2026-12-12 续）

1. 新增 `notes/rl_algorithms/elegantrl_sbx_survey.md`：ElegantRL（PyPI 0.3.6，Apache-2.0 LICENSE，Isaac Gym/REDQ/MARL）与 SBX（`sbx-rl` 0.28.0，MIT，SB3 JAX proof-of-concept，SAC/TQC/DroQ/PPO/CrossQ/SimBa）只读 survey（Round 134 补了 ElegantRL PPO CPU smoke）。
2. 结论：ElegantRL 只在 Isaac Gym 大规模并行需求明确时考虑；SBX 只作 JAX/新算法对照；两者都没有 IQL/CQL/Cal-QL，均需自建 CARLA wrapper，不替换 SB3 + d3rlpy。
3. 更新 `frameworks_survey.md` 总表/第 17 节、`SUMMARY.md` 框架表/风险 #58、`STATE.md`；未安装/未跑 smoke；未接 CARLA、未占 GPU、未改主项目；主闭环 news8-0006 → S1-0032 未干预。
4. 本轮无新增实验日志。

## 本轮已完成（Round 78，2026-12-12 续）

1. 新增 `experiments/rl_algorithms/bc_noise_delay_mock/`：imitation BC 在 expert_seed0/1 上训练（2 data seeds × 2 BC seeds，20 epochs），复用 Round 65 的 RobustResidualWrapper 评估 clean/noise 0.5/1.0/2.0/delay 1/2/3。
2. 结果（4 个 BC run mean）：clean 93.05；noise 91.7/89.78/85.45；delay 92.48/91.25/88.73；PPO clean 对照 92.9/91.5/89.6/85.4/92.4/91.2/88.7。所有条件 arrival 80/80、off-road 0。
3. 结论：**BC 专家策略没有比 PPO 更脆**，退化曲线几乎重合；mock 噪声/延迟范围内 BC 可作鲁棒 baseline。真实 CARLA 分布未知，仍需实测。
4. 更新 `robustness_survey.md`（4d）、`bc_noise_delay_mock/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`；未接 CARLA、未占 GPU、未改主项目；主闭环 S1-0032 未干预。
5. 日志：`experiments/rl_algorithms/bc_noise_delay_mock/run.log`。

## 本轮已完成（Round 79，2026-12-12 续）

1. 新增 `experiments/rl_algorithms/rebrac_noise_delay_mock/`：ReBRAC β=1.0、离线 2k，在 expert_seed0/1 上训练，2 seeds；复用 Round 65 噪声/延迟条件，20 episodes/条件。
2. 结果（2 seeds mean）：clean 93.15；noise 91.65/89.75/85.45；delay 92.7/91.4/89.0。对比 BC 93.05/91.7/89.78/85.45/92.48/91.25/88.73、PPO 92.9/91.5/89.6/85.4/92.4/91.2/88.7；所有条件 arrival 80/80、off-road 0。
3. 结论：**ReBRAC 专家策略没有比 BC/PPO 更脆**；clean/delay 略高 0.2–0.3，noise 基本重合。三种策略退化曲线几乎重合。
4. 更新 `robustness_survey.md`（4e）、`rebrac_noise_delay_mock/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`；未接 CARLA、未占 GPU、未改主项目；主闭环 S1-0032 → S3-0002 未干预。
5. 日志：`experiments/rl_algorithms/rebrac_noise_delay_mock/run.log`。

## 本轮已完成（Round 80，2026-12-12 续）

1. 新增 `experiments/rl_algorithms/sensor_bias_mock/`：PPO（rl_smoke）、BC（rl_smoke）、ReBRAC（rl_offline）在常值 lateral/heading 偏置下的闭环评估；2 seeds，20 episodes/条件。
2. 条件：clean；lateral +0.2/+0.5/-0.5；heading +0.05/+0.10/-0.10。
3. 结果（2 seeds mean）：lateral ±0.5 约 -15.5 reward（PPO 77.3–77.65，BC 77.15–77.55，ReBRAC 77.35–77.55）；heading ±0.1 约 -5.4；三者曲线几乎重合。所有条件 arrival 40/40、off-road 0。
4. 结论：**常值传感器偏置比零均值噪声更危险**（noise 2.0 只 -7.5），且 PPO/BC/ReBRAC 没有谁更鲁棒；需要 bias-aware observation/校准层，不能只做噪声增强。
5. 更新 `robustness_survey.md`（4f）、`sensor_bias_mock/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`；未接 CARLA、未占 GPU、未改主项目；主闭环 S3-0002 → S5-0004 未干预。
6. 日志：`experiments/rl_algorithms/sensor_bias_mock/run_sb3.log`、`run_offline.log`。

## 本轮已完成（Round 81，2026-12-12 续）

1. 新增 `experiments/rl_algorithms/bias_randomized_ppo_mock/`：训练时每 episode 随机采样 lat ±0.5 / head ±0.1，评估固定 bias 网格；2 seeds，50k。
2. 结果（2 seeds mean）：clean 90.65（clean PPO 93.2）；lat+0.2 85.25（87.8）；lat+0.5 75.25（77.65）；lat-0.5 78.3（77.3）；head+0.05 88.4（91.0）；head+0.1 85.25（87.8）；head-0.1 87.5（87.45）。所有条件 arrival 40/40、off-road 0。
3. 结论：**简单 bias randomization 是负结果**；clean/lat+/head+ 全面变差 1.5–2.5，只在 lat-0.5 略好。训练分布变宽，但没有学会补偿固定偏置；需要 bias-aware observation/在线估计/校准层。
4. 更新 `robustness_survey.md`（4g）、`bias_randomized_ppo_mock/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`；未接 CARLA、未占 GPU、未改主项目；主闭环 S5-0004 → 未见 controller.py/sdk.host（可能已结束），未干预。
5. 日志：`experiments/rl_algorithms/bias_randomized_ppo_mock/run.log`。

## 本轮已完成（Round 82，2026-12-12 续）

1. 新增 `experiments/rl_algorithms/bias_aware_ppo_mock/`：策略观测加真实 `[lat_bias, head_bias]`（oracle，12 维），训练随机 bias；2 seeds，50k。
2. 结果（2 seeds mean）：clean 87.1（clean PPO 93.2）；lat+0.2 89.1；lat+0.5 79.85（seed 75.4/84.3）；lat-0.5 74.65（seed1 70.2）；head+0.05 88.65；head+0.1 89.1；head-0.1 83.25。所有条件 arrival 40/40、off-road 0。
3. 结论：**oracle bias 特征本身不够**；clean 掉 6.1，部分 bias 条件略好但 seed 方差很大；不能只加观测，需要 bias curriculum/估计误差建模/更稳训练。
4. 更新 `robustness_survey.md`（4h）、`bias_aware_ppo_mock/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`；未接 CARLA、未占 GPU、未改主项目；主闭环 S5-0004 未干预。
5. 日志：`experiments/rl_algorithms/bias_aware_ppo_mock/run.log`。

## 本轮已完成（Round 83，2026-12-12 续）

1. 新增 `notes/rl_algorithms/simba_crossq_survey.md`：SimBa（arXiv:2410.09754，ICLR 2025）、CrossQ（arXiv:1902.05605，ICLR 2024）、DroQ（arXiv:2110.02034，ICLR 2022）只读 survey。
2. 要点：SimBa 用 RSNorm + residual + LayerNorm，主要加宽 critic；CrossQ 用 BatchNorm/去 target/联合前向，UTD=1、计算低；DroQ 用 dropout + UTD=20，样本效率高但计算重。
3. 对 IVFC：先试 SimBa-style critic；CrossQ 作为 SB3-Contrib 备选；DroQ 不优先（UTD=20 与单卡 CARLA 串行冲突）。三者都需自建 CARLA wrapper。
4. 更新 `online_rl_survey.md` 第 10 节、`SUMMARY.md`、`STATE.md`；未新增实验；未接 CARLA、未占 GPU、未改主项目；主闭环 S5-0004 未干预。
5. 本轮无新增实验日志。

## 本轮已完成（Round 84，2026-12-12 续）

1. 新增 `experiments/rl_algorithms/bias_curriculum_ppo_mock/`：10k clean → 20k 小 bias（lat ±.25/head ±.05）→ 20k 大 bias（lat ±.5/head ±.1）；2 seeds，50k。
2. 结果（2 seeds mean）：clean 89.3；lat+0.2 89.55；lat+0.5 79.95；lat-0.5 74.8；head+0.05 89.75；head+0.1 89.55；head-0.1 84.85。所有条件 arrival 40/40、off-road 0。
3. 结论：**bias curriculum 只部分改善**；正 lat/head bias 明显更好，但 clean 掉 3.9，负 bias 更差，seed 方差大。需要对称课程/更多 seed/校准层，不能只看正 bias。
4. 更新 `robustness_survey.md`（4i）、`bias_curriculum_ppo_mock/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`；未接 CARLA、未占 GPU、未改主项目；主闭环 S5-0004 → 未见 controller.py/sdk.host（可能已结束），未干预。
5. 日志：`experiments/rl_algorithms/bias_curriculum_ppo_mock/run.log`。

## 本轮已完成（Round 85，2026-12-12 续）

1. 新增 `experiments/rl_algorithms/simba_critic_ppo_mock/`：只替换 SB3 PPO 的 critic trunk（LayerNorm + 2 residual blocks + post-LayerNorm），actor 保持默认；3 seeds，50k。
2. 结果（3 seeds mean）：clean 90.6（clean PPO 92.9）；noise 2.0 84.43（85.4）；delay 3 86.97（88.7）；所有条件 arrival 60/60、off-road 0。
3. 结论：**简化 SimBa critic 是负结果**；clean/noise/delay 全面略差（-1.0~-2.3），seed2 clean 87.2。缺少 RSNorm/正交初始化/调参，且 10 维任务小；不能据此否定 SimBa 论文，只说明“只换 critic trunk”在 mock 上无效。
4. 更新 `simba_crossq_survey.md`（第 5 节）、`online_rl_survey.md`、`simba_critic_ppo_mock/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未见 controller.py/sdk.host（可能已结束），未干预。
5. 日志：`experiments/rl_algorithms/simba_critic_ppo_mock/run_seed0.log`、`run_seed12.log`。

## 本轮已完成（Round 86，2026-12-12 续）

1. 新增 `experiments/rl_algorithms/vecnormalize_ppo_mock/`：只加 `VecNormalize(norm_obs=True)`（SimBa 的 RSNorm 组件），不改网络；3 seeds，50k。
2. 结果（3 seeds mean）：clean 94.03（clean PPO 92.9）；noise 2.0 78.63（85.4）；delay 3 87.77（88.7）；lat+0.5 78.57（77.65）；head+0.1 80.07（87.8）；所有条件 arrival 60/60、off-road 0。
3. 结论：**观测归一化提升 clean（+1.1）但伤鲁棒性**（noise -6.8、head+0.1 -7.7），delay 基本持平；固定 running stats 会改变噪声/偏置的有效尺度，clean 收益不能外推。下一步试分维度归一化/在线更新/组合式 SimBa。
4. 更新 `simba_crossq_survey.md`（第 6 节）、`online_rl_survey.md`、`vecnormalize_ppo_mock/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`；未接 CARLA、未占 GPU、未改主项目；验证时主闭环正在跑 S1-0032（`controller.py` PID 242204 / `sdk.host` PID 242317，GPU 约 2.9 GB / 65%），未干预。
5. 日志：`experiments/rl_algorithms/vecnormalize_ppo_mock/run_seed0.log`、`run_seed12.log`。

## 本轮已完成（Round 87，2026-12-12 续）

1. 新增 `experiments/rl_algorithms/selective_vecnormalize_ppo_mock/`：自定义 Welford running norm，只归一化选定维度；3 seeds，50k；4 variants（all / speed_only / speed_lathead / nongeom）。
2. 结果（3 seeds mean，clean/noise2/delay3/lat+.5/head+.1）：all 94.03/79.80/89.77/78.63/78.17；speed_only 92.77/84.80/89.00/77.07/87.23；speed_lathead 93.30/84.63/91.67/77.17/82.17；nongeom 92.70/81.17/64.43/76.80/87.30（delay 25/60 off-road）。
3. 结论：**分维度归一化没有免费收益**。clean 收益与 lateral/heading running norm 绑定，而它正是 head bias 退化来源；`speed_only` 维持 baseline 但无 clean 收益；`nongeom` 归一化 prev_action/progress 导致 delay 崩溃。下一步试固定尺度缩放/bias 校准层。
4. 实现坑：第一版方差更新写成 `var += delta*(x-mean)/count`（不是 Welford M2），方差随步数增长，buggy 版本 clean 仅 72.9–76.4；修复后 93+。buggy 日志保留为 `diag_buggy_v*_seed0.log`，不作为结果引用。
5. 更新 `simba_crossq_survey.md`（第 7 节）、`online_rl_survey.md`、`robustness_survey.md`（4k）、`selective_vecnormalize_ppo_mock/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`；未接 CARLA、未占 GPU、未改主项目；验证时主闭环正在跑 S3-0002（`controller.py` PID 367287 / `sdk.host` PID 367396，GPU 约 3.1 GB / 9%），未干预。
6. 日志：`experiments/rl_algorithms/selective_vecnormalize_ppo_mock/run.log`、`diag_fixed_allvariants_seed0.log`。

## 本轮已完成（Round 88，2026-12-13 续）

1. 新增 `experiments/rl_algorithms/fixed_scale_ppo_mock/`：固定常数缩放观测，无 running stats；3 seeds，50k；4 variants（fixed_all / fixed_speed_only / fixed_geom / fixed_nongeom）。
2. 结果（3 seeds mean，clean/noise2/delay3/lat+.5/head+.1）：fixed_all 89.47/81.07/68.53/75.20/80.70（delay 3/60 off-road）；fixed_speed_only 92.73/85.20/87.67/77.27/87.37；fixed_geom 91.73/84.93/88.33/77.07/87.00；fixed_nongeom 89.20/82.77/88.47/73.73/84.07。
3. 结论：**固定尺度缩放也没有免费收益**；`fixed_speed_only` ≈baseline 但无 clean 收益；`fixed_geom` seed0 93.1 是单 seed 假象，3 seeds 91.73；`fixed_all`/`fixed_nongeom` 明显伤 clean/bias。running norm 的 head bias 退化不是单纯尺度放大（fixed_geom head 87.0 vs running 82.17），但固定缩放也没拿到 clean 收益。下一步停扫归一化，转显式 bias 估计/校准。
4. 更新 `simba_crossq_survey.md`（第 8 节）、`online_rl_survey.md`、`robustness_survey.md`（4l）、`fixed_scale_ppo_mock/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`；未接 CARLA、未占 GPU、未改主项目；验证时主闭环正在跑 S4-0002（`controller.py` PID 443474 / `sdk.host` PID 443582，GPU 约 3.0 GB / 11%），未干预。
5. 日志：`experiments/rl_algorithms/fixed_scale_ppo_mock/run_seed0.log`、`run_seed12.log`。

## 本轮已完成（Round 89，2026-12-13 续）

1. 新增 `experiments/rl_algorithms/reset_bias_calibration_ppo_mock/`：clean 训练 3 seeds；评估时用 K 次 reset 的 lateral/heading 测量均值估计并减掉 bias（假设起点零均值）；K=1/3/10/30。
2. 结果（3 seeds mean reward，clean/lat+0.5/head+0.1/both）：no_calib 92.93/77.67/87.83/70.90；oracle 92.93/92.93/92.93/92.93；reset1 88.17（三个 bias 条件）；reset3 92.07；reset10 91.77；reset30 92.40；clean reset10 91.77（-1.16）。
3. 结论：**常值 bias 可以校准，但依赖起点先验**；oracle 上限就是 clean 92.93，reset3–30 能恢复到 92+，reset1 恢复大半。单条轨迹内 bias 与初始横向/航向误差混叠，若起点系统性偏移会失效；时变 bias 需在线/冗余估计。
4. 建议：若 IVFC 评测起点稳定在车道中心，收集 10–30 次起步测量做 lateral/heading 校准；否则改用地图定位/IMU/里程计等独立参考；下一步做“起点不居中”压力测试。
5. 更新 `robustness_survey.md`（4m）、`reset_bias_calibration_ppo_mock/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`；未接 CARLA、未占 GPU、未改主项目；验证时主闭环仍在跑 S4-0002（`controller.py` PID 443474 / `sdk.host` PID 443582，GPU 约 3.1 GB / 54%），未干预。
6. 日志：`experiments/rl_algorithms/reset_bias_calibration_ppo_mock/run_seed0.log`、`run_seed12.log`。

## 本轮已完成（Round 90，2026-12-13 续）

1. 新增 `experiments/rl_algorithms/start_offset_bias_calibration_ppo_mock/`：校准数据与评估起点都带系统性偏移（lat 0/±0.2/±0.5；head 0/±0.05/±0.1；both），K=10；对比 no_calib/oracle/shrink x1/x0.8/x0.5；3 seeds。
2. 结果（3 seeds mean reward）：off0 时 reset10x1 91.77（lat/head/both）；lat +0.2 时 x0.8 92.63、x1 89.67；lat +0.5 时 x0.5 90.77、x1 79.53；lat -0.5 时 x1 75.13 < no_calib 77.63；head -0.1 时 x1 84.63 < no_calib 87.10；both +0.2/+0.05 时 x0.8 91.57、x1 86.07。
3. 结论：**reset 校准对起点分布敏感**；正偏移过减、负偏移欠减/翻转，大负偏移可能比不校准更差。没有单一 shrink 系数全场景最优；不确定时用 0.5–0.8 并保留 no_calib。区分“校准数据被污染”与“仅评估起点偏移”（后者校准仍接近正确，见 diag 日志）。
4. 建议：先统计真实 r16 起步分布；确认零均值/小方差再用 reset 校准；否则用地图定位/IMU/里程计独立估计，或按偏移先验 shrink。
5. 更新 `robustness_survey.md`（4n）、`start_offset_bias_calibration_ppo_mock/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`；未接 CARLA、未占 GPU、未改主项目；验证时主闭环正在跑 S5-0004（`controller.py` PID 582933 / `sdk.host` PID 583047，GPU 约 3.2 GB / 62%），未干预。
6. 日志：`experiments/rl_algorithms/start_offset_bias_calibration_ppo_mock/run.log`、`diag_centered_calib_seed0.log`。

## 本轮已完成（Round 91，2026-12-13 续）

1. 新增 `experiments/rl_algorithms/known_offset_bias_calibration_ppo_mock/`：已知起点 pose 时，先从 K=10 次校准 reset 的测量中减掉起点 offset，再估计传感器 bias；3 seeds。
2. 结果（3 seeds mean reward）：reset10_known 在所有 lat/head/both 偏移场景稳定在 89.9–91.8，接近 oracle（90.8–92.9）；reset10_unknown 在负偏移只有 75.1–85.3。lat+0.5/off+0.5 76.53→89.93；lat+0.5/off-0.5 77.63→90.40；both 负偏移 70.60→91.23。
3. 结论：**已知起点 offset 是 reset 校准的关键修复**；先扣掉“起点不在中心”，剩下才是传感器 bias。与 oracle 差 1–2 分主要来自 K=10 有限样本误差。前提是起点 pose 可由地图/定位/固定工装获得；定位误差需计入。
4. 决策树：起点 pose 已知→reset10_known；起点零均值未知→reset10_unknown；起点可能偏移且未知→shrink 0.5–0.8 + no_calib 兜底/独立传感器；时变 bias→在线/冗余估计。
5. 更新 `robustness_survey.md`（4o）、`known_offset_bias_calibration_ppo_mock/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`；未接 CARLA、未占 GPU、未改主项目；验证时主闭环正在跑 S6-0003（`controller.py` PID 677382 / `sdk.host` PID 677491，GPU 约 3.3 GB / 9%），未干预。
6. 日志：`experiments/rl_algorithms/known_offset_bias_calibration_ppo_mock/run_seed0.log`、`run_seed12.log`。

## 本轮已完成（Round 92，2026-12-13 续）

1. 新增 `experiments/rl_algorithms/localization_noise_bias_calibration_ppo_mock/`：known offset 加 i.i.d. 高斯定位噪声 σ=0/0.05/0.1/0.2；K=3/10 平均；9 个 lat/head/both 偏移场景；3 seeds。
2. 结果（3 seeds mean/worst）：K10 σ0 91.07/89.93、σ.05 91.07/89.87、σ.1 90.48/89.43、σ.2 88.44/84.90；K3 σ.1 89.40/84.87、σ.2 87.66/83.50；oracle mean 92.03。
3. 结论：**K=10 对零均值定位噪声有较好容忍度（σ≤0.1）**，σ=0.2 掉到 ~88.4；K=3 在 σ=0.1 已出现 84.9 坏场景。定位 σ 目标应 ≲0.1，有噪声至少 K=10；系统性定位 bias 不会被平均掉，需另测。
4. 更新 `robustness_survey.md`（4p）、`localization_noise_bias_calibration_ppo_mock/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`；未接 CARLA、未占 GPU、未改主项目；验证时主闭环正在跑 S8-0032（`controller.py` PID 807121 / `sdk.host` PID 807228，GPU 约 3.1 GB / 11%），未干预。
5. 日志：`experiments/rl_algorithms/localization_noise_bias_calibration_ppo_mock/run_seed0.log`、`run_seed12.log`。

## 本轮已完成（Round 93，2026-12-13 续）

1. 新增 `experiments/rl_algorithms/systematic_localization_bias_calibration_ppo_mock/`：known offset 加常值定位误差 ε；K=10；lat ε=0–0.5、head ε=0–0.1、both；9 个起点偏移场景；3 seeds。
2. 结果（3 seeds，按 3 个起点 offset 取 mean）：lat 90.94/89.66/88.20/85.07/75.08（ε=0/.05/.1/.2/.5）；head 92.16/91.77/90.27/87.20（ε=0/.02/.05/.1）；both 91.36/87.06/81.72/68.22（ε=(0,0)/(.1,.02)/(.2,.05)/(.5,.1)）；oracle 91.6–92.4。
3. 结论：**系统性定位 bias 不会被 K 平均消掉**，直接变成残余传感器 bias；lat ε=0.5 回到 ~75（no_calib ~77.6），head ε=0.1 回到 ~87.2（~87.8），both (.5,.1) 68.22 甚至略低于 no_calib ~70.9。精度要求 lat ε≲0.05、head ε≲0.02–0.05；需单独估计定位 bias 或相对车道感知。
4. 早期未做通道隔离的 diag 版本 head ε=0.1 额外掉到 ~85；最终版只使用对应通道估计，避免无关通道有限样本误差。所有评估 off-road 0。
5. 更新 `robustness_survey.md`（4q）、`systematic_localization_bias_calibration_ppo_mock/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`；未接 CARLA、未占 GPU、未改主项目；验证时主闭环正在跑 S9-0006（`controller.py` PID 857616 / `sdk.host` PID 857746，GPU 约 3.4 GB / 39%），未干预。
6. 日志：`experiments/rl_algorithms/systematic_localization_bias_calibration_ppo_mock/run.log`、`diag_crosschannel_seed0.log`、`diag_crosschannel_seed12.log`。

## 本轮已完成（Round 94，2026-12-13 续）

1. 新增 `experiments/rl_algorithms/simba_norm_ppo_mock/`：SimBa critic trunk + 正交初始化 + VecNormalize(norm_obs) 组合；3 seeds，50k；评估 clean/noise/delay/lat/head。
2. 结果（3 seeds mean）：clean 78.27（74.4/83.3/77.1）；noise 76.97；delay 77.70；lat+0.5 69.33；head+0.1 61.83；所有条件 arrival 60/60、off-road 0。
3. 结论：**组件组合不是加法**；单 SimBa 90.6、单 VecNorm 94.03，组合反而 78.27，全面低于 baseline。ORTHO=0 的 seed0 仍 clean 74.1，说明正交初始化不是主因；问题更可能在 VecNormalize 与 input LayerNorm/残差 trunk 的负交互。不是完整 SimBa（缺 residual scaling/zero-init/原 RSNorm），但足以说明不能直接拼接，需先做单组件消融 + value loss/grad 诊断。
4. 更新 `simba_crossq_survey.md`（第 9 节）、`online_rl_survey.md`、`simba_norm_ppo_mock/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`；未接 CARLA、未占 GPU、未改主项目；验证时未见 controller.py/sdk.host（可能已结束），GPU 约 0.9 GB / 9%，非本实验占用。
5. 日志：`experiments/rl_algorithms/simba_norm_ppo_mock/run_seed0.log`、`run_seed12.log`、`diag_ortho0_seed0.log`。

## 本轮已完成（Round 95，2026-12-13 续）

1. 继续消融 `simba_norm_ppo_mock/`：去掉 input LayerNorm、改为投影后 LayerNorm（`TRUNK=project_norm`），以及再加 residual zero-init；seed0 诊断。
2. 结果（seed0，clean/noise/delay/lat/head）：current 74.4/76.7/73.8/60.2/68.7；project_norm 80.0/76.8/76.9/65.6/72.9；project_norm+zero-init 75.1/71.6/74.4/60.7/62.4。
3. 结论：**不是 input LayerNorm 或残差初始化单独造成的**；project_norm 只把 clean 从 74.4 提到 80.0，仍远低于 baseline 92.9，head 72.9 vs 87.8。zero-init 更差。暂停 SimBa 组合，回到已验证的 PPO α=.15 + shield；若继续需记录 value loss/grad norm/explained variance 或换 optimizer/lr。
4. 更新 `simba_norm_ppo_mock/README.md`（第 5 节消融）、`simba_crossq_survey.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`；未接 CARLA、未占 GPU、未改主项目；验证时主闭环正在跑 S2-0012（`controller.py` PID 1043957 / `sdk.host` PID 1044083，GPU 约 3.4 GB / 17%），未干预。
5. 日志：`experiments/rl_algorithms/simba_norm_ppo_mock/diag_projectnorm_seed0.log`、`diag_projectnorm_zeroinit_seed0.log`。

## 本轮已完成（Round 96，2026-12-13 续）

1. 新增 `experiments/rl_algorithms/delta_obs_ppo_mock/`：观测追加 `[Δspeed, Δlateral, Δheading]`（13 维），常值 bias 在差分中抵消；3 seeds，50k。
2. 结果（3 seeds mean）：clean 91.77（92.9）；noise 84.13（85.4）；delay 88.10（88.7）；lat+0.5 75.73（77.65）；head+0.1 85.90（87.83）；both 69.00（70.90）；所有条件 off-road 0。
3. 结论：**差分观测不能补偿常值 bias**；差分本身无偏，但 base controller 仍用带 bias 的绝对观测，residual ±0.15 权限不足，额外 3 维还放大噪声，全部条件略低 0.6–1.9。bias 必须在观测/控制器层校准（reset/known offset/独立参考），不能只改策略输入。
4. 更新 `robustness_survey.md`（4r）、`delta_obs_ppo_mock/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`；未接 CARLA、未占 GPU、未改主项目；验证时未见 controller.py/sdk.host（可能已结束），GPU 约 0.9 GB / 9%，非本实验占用。
5. 日志：`experiments/rl_algorithms/delta_obs_ppo_mock/run_seed0.log`、`run_seed12.log`。

## 本轮已完成（Round 97，2026-12-13 续）

1. 新增 `notes/rl_algorithms/observation_robustness_survey.md`：只读 survey，覆盖 SA-MDP（arXiv:2003.08938，NeurIPS 2020）、ATLA（arXiv:2101.08452，ICLR 2021）、RORL（arXiv:2206.02829，NeurIPS 2022）。
2. 要点：SA-MDP 用有界观测扰动 + policy 平滑正则（KL/动作 L2）；ATLA 用 learned adversary + 交替训练，history/LSTM 有帮助但计算贵；RORL 用离线 conservative smoothing 兼顾保守性与观测扰动鲁棒性。
3. 对我们 bias 实验的解释：bias randomization 是无结构 DR；oracle bias 特征/差分/归一化只改输入表示，不提供 worst-case 正则或绝对参考；reset 校准依赖起点先验。**“加特征/加噪声/归一化”不等于观测鲁棒性**。
4. 下一步最小实验：mock PPO + SA-MDP 正则（δ_lat ±0.5、δ_head ±0.1；loss + β·MSE/KL），3 seeds，β 扫 {0.1,0.5,1.0}，评估 clean/bias；有收益再考虑 CARLA。ATLA 计算贵、RORL 等 r16 转移。
5. 更新 `STATE.md`、`SUMMARY.md`、`robustness_survey.md`（4s）、`carla_rl_survey.md`；未新增实验、未接 CARLA、未占 GPU、未改主项目；验证时主闭环正在跑 S1-0032（`controller.py` PID 1282049 / `sdk.host` PID 1282184，GPU 约 5.7 GB / 12%），未干预。

## 本轮已完成（Round 98，2026-12-13 续）

1. 新增 `experiments/rl_algorithms/sa_mdp_ppo_mock/`：自定义 `SAPPO`，在 PPO loss 上加 `β * KL(π(.|s)||π(.|s+δ))`，`δ_lat~U(-.5,.5)`、`δ_head~U(-.1,.1)`；50k，3 seeds。
2. seed0 β 扫描：β=0 93.5/77.6/87.8/70.8；β=1 92.3/75.8/85.9/69.0；β=10 93.4/77.3/87.5/70.5；β=100 93.0/76.6/86.8/69.8（clean/lat/head/both）。
3. 3 seeds β=10：clean 92.83（92.9）、lat 77.40（77.65）、head 87.57（87.83）、both 70.60（70.90）；基本 neutral 或略差。
4. 结论：**随机 δ 的 policy KL 平滑不够**，不是 worst-case 鲁棒，且 base controller 仍用带 bias 绝对观测；若继续 SA-MDP，需要 learned adversary/PGD 优化 δ（ATLA 方向），或回到工程校准 + shield。所有条件 off-road 0。
5. 实现坑：初版 `CONDITIONS` 把 clean 误设成 lat+0.5，β=0 clean 只有 77.6，与 baseline 93.5 不符；修正后 β=0 clean 93.5。无效日志保留为 `diag_clean_mislabeled_*`。
6. 更新 `robustness_survey.md`（4t）、`sa_mdp_ppo_mock/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`；未接 CARLA、未占 GPU、未改主项目；验证时未见 controller.py/sdk.host（可能已结束），GPU 约 0.9 GB / 9%，非本实验占用。
7. 日志：`experiments/rl_algorithms/sa_mdp_ppo_mock/run.log`、`sweep_seed0_fixed.log`。

## 本轮已完成（Round 99，2026-12-13 续）

1. 新增 `experiments/rl_algorithms/pgd_sa_mdp_ppo_mock/`：把 SA-MDP 的 δ 从随机采样换成 3 步 sign-gradient PGD（最大化 KL，投影回 `|δ_lat|≤0.5`、`|δ_head|≤0.1`），β=0.1/1/10；3 seeds。
2. seed0 β=0.1/1/10：clean 92.8/92.1/92.7，lat 76.9/76.3/76.0，head 87.0/86.4/86.2，both 70.1/69.5/69.2。
3. 3 seeds β=0.1：clean 92.87（92.9）、lat 77.37（77.65）、head 87.53（87.83）、both 70.60（70.90）；与随机 δ β=10（92.83/77.40/87.57/70.60）几乎一样。
4. 结论：**瓶颈不是 δ 采样方式，而是 base controller 仍用带 bias 的绝对观测**；residual ±0.15 权限不足，SA-MDP/ATLA 只是在平滑被带偏的输入。停止只改策略正则；回到工程校准 + shield；若继续需让控制器/状态估计去偏或扩大 residual 权限。
5. 更新 `robustness_survey.md`（4u）、`pgd_sa_mdp_ppo_mock/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`；未接 CARLA、未占 GPU、未改主项目；验证时未见 controller.py/sdk.host（可能已结束），GPU 约 0.9 GB / 9%，非本实验占用。
6. 日志：`experiments/rl_algorithms/pgd_sa_mdp_ppo_mock/run.log`、`sweep_seed0.log`。

## 本轮已完成（Round 100，2026-12-13 续）

1. 新增 `experiments/rl_algorithms/shield_bias_mock/`：clean residual PPO α=.15，3 seeds；同一策略 shield off/on，条件 clean/lat+0.5/head+0.1/both；20 episodes/条件。
2. 结果（3 seeds mean）：shield off/on 完全一致：clean 92.93、lat 77.67、head 87.83、both 70.90；arrival 60/60、off-road 0。
3. 触发：唯一是 throttle/brake mutex；speed/lateral/hard 在 bias 下从未触发（lat+0.5 仍低于 |lateral|>1.2）。mock env 本就会做 mutex，执行动作不变，所以 reward 完全一致。
4. 结论：**规则 shield 不是 bias 缓解手段**；intervention rate 不能当安全收益。若要在 bias 下用 shield，需先去偏观测/估计状态，或加专门 bias 监控/收紧阈值并重评。
5. 实现坑：eval 初版把 raw action 又喂给 residual wrapper（二次叠加），clean 只有 78.8；修正为 `apply_residual=False` 后 clean 93.5/92.9/92.4。无效日志保留为 `diag_double_apply_run.log`。
6. 更新 `safety_shield_survey.md`（第 7 节）、`shield_bias_mock/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`；未接 CARLA、未占 GPU、未改主项目；验证时未见 controller.py/sdk.host（可能已结束），GPU 约 0.9 GB / 9%，非本实验占用。
7. 日志：`experiments/rl_algorithms/shield_bias_mock/run.log`、`diag_double_apply_run.log`。

## 本轮已完成（Round 101，2026-12-13 续）

1. 新增 `experiments/rl_algorithms/shield_bias_threshold_mock/`：clean PPO α=.15，3 seeds；shield lateral 阈值 standard 1.2/1.7、mid 0.8/1.3、tight 0.5/1.0、very_tight 0.3/0.7；条件 clean/lat+0.5/head+0.1/both。
2. 结果（3 seeds mean）：clean 所有模式 92.9；lat off/standard/mid 77.7、tight 76.6、very_tight 64.2；head 87.8（very_tight 88.2）；both 70.9/70.9/70.9/70.6/26.4。very_tight both 只有 55/60 到终点；无 off-road。
3. 结论：**收紧 lateral 阈值不能把 shield 变成 bias 限幅器**；standard/mid 不触发，tight 略伤，very_tight 明显过纠/振荡。阈值基于带 bias 的 lateral，越紧越容易把 bias 当真实偏差处理。bias-aware shield 必须先去偏观测/估计状态。
4. 更新 `safety_shield_survey.md`（第 8 节）、`shield_bias_threshold_mock/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`；未接 CARLA、未占 GPU、未改主项目；验证时未见 controller.py/sdk.host（可能已结束），GPU 约 0.9 GB / 8%，非本实验占用。
5. 日志：`experiments/rl_algorithms/shield_bias_threshold_mock/run.log`。

## 本轮已完成（Round 102，2026-12-13 续）

1. 新增 `experiments/rl_algorithms/cbf_shield_bias_mock/`：one-step CBF steer filter，用 mock 动力学预测 `lateral_next`，投影 steer 满足 `|lateral_next|≤half`；默认 half=1.5，3 seeds；另做 seed0 half=1.2/0.8/0.5 诊断。
2. 结果（3 seeds half=1.5）：none/rule/cbf_biased/cbf_oracle 完全一致：clean 92.93、lat 77.67、head 87.83、both 70.90；intervention 0；arrival 60/60、off-road 0。
3. seed0 收紧：half=1.2 不触发；0.8 少量触发，oracle both 59.4；0.5 大量 `cbf_brake`，lat -39.9（15/20 arrival）、both -93.2（13/20），oracle both -241.4（2/20）。
4. 结论：**one-step CBF 只保边界，不修 bias**；默认 1.5 不触发，过紧会过刹车/振荡，oracle 去偏也救不了（filter 设计/模型不匹配）。默认 mock 不建议继续投入 CBF；真实 CARLA 需模型辨识 + QP + debiased 状态 + 联合 throttle/steer。所有 half 下 off-road 0。
5. 更新 `safety_shield_survey.md`（第 9 节）、`cbf_shield_bias_mock/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`；未接 CARLA、未占 GPU、未改主项目；验证时主闭环正在跑 S7-0057（`controller.py` PID 1657527 / `sdk.host` PID 1657642，GPU 约 3.1 GB / 80%），未干预。
6. 日志：`experiments/rl_algorithms/cbf_shield_bias_mock/run.log`、`sweep_half1.2_seed0.log`、`sweep_half0.8_seed0.log`、`sweep_half0.5_seed0.log`。

## 本轮已完成（Round 103，2026-12-13 续）

1. 新增 `notes/rl_algorithms/throughput_frameworks_survey.md`：只读 survey，覆盖 **PufferLib 2.0**（RLJ 2025，arXiv:2406.12905）与 **EnvPool**（NeurIPS 2022，arXiv:2206.10558）。
2. 要点：两者都是环境执行/向量化工具，不是 RL 算法库；PufferLib 强在兼容 wrapper + 原生 C 环境/多智能体，EnvPool 强在 C++ threadpool + sync/async send-recv；对 CARLA 都没有原生支持，CARLA 瓶颈是 UE 渲染/AutoMoT 推理而不是 Python env loop。
3. 对 IVFC：当前单 CARLA + CPU mock 不换栈；SB3 DummyVecEnv 对 10 维 mock 足够；多 CARLA 实例/独立 GPU 窗口时可借鉴 EnvPool 的 `num_envs≈2–3×threads`、`batch_size<num_envs` 异步采样，但要处理 on-policy 滞后、显存竞争和 shield 统计。
4. 更新 `frameworks_survey.md`（第 18 节）、`STATE.md`、`SUMMARY.md`；未安装框架、未跑 smoke、未接 CARLA、未占 GPU、未改主项目；验证时未见 controller.py/sdk.host（可能已结束），GPU 约 0.9 GB / 9%，非本实验占用。

## 本轮已完成（Round 104，2026-12-13 续）

1. 新增 `experiments/rl_algorithms/envpool_throughput_smoke/`：独立 venv `envs/rl_envpool312`（Python 3.12.16 / EnvPool 1.2.9 / Gymnasium 1.4.0），与 `envs/rl_smoke` 的 SB3 VecEnv 做纯环境执行吞吐对比；随机动作，不训练、不接 CARLA。
2. 结果：CartPole 16 envs：EnvPool 23,596 vs DummyVecEnv 11,229 vs SubprocVecEnv 3,654 steps/s（2.1× / 0.33×）；EnvPool 4/8/16 = 34,929/27,986/23,596。Pendulum 8/16/32：EnvPool 38,054/26,206/14,882 vs Dummy 10,920/5,665/2,921（3.5×/4.6×/5.1×）。
3. 结论：EnvPool 在标准 CPU 环境上确实更快，但不是 env 越多越快（轻量任务线程/Python 开销占主导）；SubprocVecEnv 在轻量 CartPole 上最慢。对 IVFC：mock 不需要 EnvPool；单 CARLA 串行无收益；多 CARLA 也不能直接套，需自建适配。不能把 CartPole/Pendulum 倍数外推到 CARLA。
4. 安装坑：Python 3.10 只有 envpool 0.8.4（与 gymnasium 不兼容），1.2.9 需 3.11/3.12；step 返回 5-tuple，与 SB3 VecEnv 不同。`envs/rl_envpool`（3.10）已删除，保留 `rl_envpool312`。
5. 更新 `throughput_frameworks_survey.md`（第 7 节）、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`；未接 CARLA、未占 GPU、未改主项目；验证时未见 controller.py/sdk.host（可能已结束），GPU 约 0.96 GB / 65%，非本实验占用。
6. 日志：`experiments/rl_algorithms/envpool_throughput_smoke/run_envpool.log`、`run_sb3.log`、`bench_pendulum_envpool.log`、`bench_pendulum_sb3.log`。

## 本轮已完成（Round 105，2026-12-13 续）

1. 扩展 `safety_shield_survey.md`：新增 CBF 理论/学习论文，补上 Round 102 one-step CBF 负结果的理论背景。
2. Ames et al. 2019（ECC，arXiv:1903.11199）：CBF 条件、安全集前向不变、CBF-QP、输入约束/高阶相对度、汽车 ACC/车道保持应用。
3. Robey et al. 2020（CDC，arXiv:2004.03315）：从专家安全轨迹学习 CBF；Lipschitz 假设下可证明安全；凸参数化时学习问题凸；随机特征/DNN 参数化。
4. 结论：我们的 one-step filter 不是 CBF-QP（无 class-K 条件、无可行性/多约束、硬 brake fallback），负结果不能否定 CBF 理论；CBF 是安全层方向，不是 bias 校准方向。真实 CARLA 要做需模型辨识 + 状态估计去偏 + CBF-QP + 最小干预。
5. 更新 `safety_shield_survey.md`（第 10–12 节）、`STATE.md`、`SUMMARY.md`；未新增实验、未接 CARLA、未占 GPU、未改主项目；验证时未见 controller.py/sdk.host（可能已结束），GPU 约 0.92 GB / 64%，非本实验占用。

## 本轮已完成（Round 106，2026-12-13 续）

1. 新增 `notes/rl_algorithms/safe_exploration_survey.md`：只读 survey，覆盖 **Recovery RL**（RA-L/ICRA 2021，arXiv:2010.15920）与 **Conservative Safety Critics**（ICLR 2021，arXiv:2010.14497），并提到 TU-Recovery（arXiv:2309.11907）。
2. Recovery RL：离线违规数据学 safety critic，任务策略 + recovery 策略按 risk 阈值切换；6 仿真域 + 真实机器人，tradeoff 2–20×（真实 3×）；无形式保证，依赖违规数据/阈值。
3. CSC：conservative safety critic + chance constraint + primal-dual；训练期失败概率有概率上界，灾难失败率最多降 50%；需要二值 failure indicator，保守性可能伤任务。
4. 对 IVFC：第一版仍规则 shield + 工程校准；先收集 off-road/碰撞/急刹/红灯 failure 数据；mock 上做 Recovery RL-lite（risk critic + smooth recovery，阈值 0.1/0.3/0.5，3 seeds，对比 shield/无 shield）；CSC 作为离线对照，不直接上 CARLA。recovery 不要做成硬 brake（Round 102 已证明会过刹车）。
5. 更新 `safe_exploration_survey.md`、`STATE.md`、`SUMMARY.md`、`safe_rl_note.md`；未新增实验、未接 CARLA、未占 GPU、未改主项目；验证时未见 controller.py/sdk.host（可能已结束），GPU 约 0.91 GB / 66%，非本实验占用。

## 本轮已完成（Round 107，2026-12-13 续）

1. 尝试在独立 venv `envs/rl_envpool312`（Python 3.12）安装 **PufferLib**；PyPI 最新 3.0.0，但 `pip download --no-deps pufferlib` 在构建 wheel 阶段失败：`RemoteDisconnected` / `Failed to build 'pufferlib' when getting requirements to build wheel`。
2. 未安装成功（`pip show pufferlib` 为空），未跑 PufferLib smoke；没有修改主项目/主训练/官方 SDK。
3. 判断：失败在下载/构建依赖阶段，属于网络/构建环境问题，不能据此判断 PufferLib 不可用；当前不优先重试，因为 IVFC mock 不需要 PufferLib，CARLA 也没有原生支持。若要继续：重试/指定 2.0.6/源码安装，仍用独立 venv。
4. 更新 `throughput_frameworks_survey.md`（PufferLib 安装尝试）、`pufferlib_install_attempt/README.md`/`install.log`、`experiments/rl_algorithms/README.md`、`STATE.md`、`SUMMARY.md`；未接 CARLA、未占 GPU、未改主项目；验证时未见 controller.py/sdk.host（可能已结束），GPU 约 0.97 GB / 69%，非本实验占用。

## 本轮已完成（Round 108，2026-12-13 续）

1. 扩展 `carla_rl_survey.md`：新增第 4 节 **MILE / CaRL** 两篇 CARLA 学习论文（只读）。
2. MILE（NeurIPS 2022，arXiv:2210.07729）：model-based imitation，离线专家视频 + world model，camera-only，CARLA 0.9.11，新城镇/天气 driving score +31%；不是 RL，数据/版本成本高。
3. CaRL（CoRL 2025，arXiv:2504.17838）：privileged planning RL，CARLA Leaderboard 2.0 / nuPlan，单一路线完成 reward + 终止/乘性惩罚，PPO 300M samples/8-GPU，longest6 v2 64 DS；规模/硬件不匹配 IVFC，但 reward 设计有参考价值（简单主目标 + 终止）。
4. 结论：MILE/CaRL 都说明 CARLA 端到端/规划路线需要大规模数据/GPU；IVFC 仍应走 residual RL + shield + 校准，不直接搬栈；mock 的 progress+termination 方向与 CaRL 一致。
5. 更新 `carla_rl_survey.md`、`STATE.md`、`SUMMARY.md`；未新增实验、未接 CARLA、未占 GPU、未改主项目；验证时未见 controller.py/sdk.host（可能已结束），GPU 约 1.2 GB / 51%，非本实验占用。

## 本轮已完成（Round 109，2026-12-13 续）

1. 继续扩展 `carla_rl_survey.md` 第 4 节“相关”：补充 **Think2Drive**（ECCV 2024，arXiv:2402.16720）与 **PlanT**（CoRL 2022，arXiv:2210.14222；PlanT 2.0 arXiv:2511.07292）。
2. Think2Drive：DreamerV3 式 latent world model + planner，CARLA v2 39 场景，单 A6000 3 天；v1 90.2 DS/99.7% RC，v2 56.8 DS/98.6% RC；privileged BEV，CC BY-NC-ND 4.0（非商用）。
3. PlanT：object-level transformer planner，模仿学习，Longest6 匹配专家、推理比像素基线快 5.3×；PlanT 2.0 扩展到 Leaderboard 2.0。
4. 结论：Think2Drive 证明 model-based RL 在 CARLA 可行，但仍需大规模场景/privileged 状态/单 GPU 3 天；PlanT 说明紧凑 object-level 输入足够做强规划 baseline。IVFC 固定 rig 0.9.16 不能直接复用，仍走 residual RL + shield + 校准。
5. 更新 `carla_rl_survey.md`、`STATE.md`、`SUMMARY.md`；未新增实验、未接 CARLA、未占 GPU、未改主项目；验证时未见 controller.py/sdk.host（可能已结束），GPU 约 1.5 GB / 61%，非本实验占用。

## 本轮已完成（Round 110，2026-12-13 续）

1. 新增 `experiments/rl_algorithms/reward_design_ppo_mock/`：residual PPO α=.15，3 seeds；对比 shaped / simple progress+terminal / 乘性 soft-violation 三种 reward；训练 clean，20 episodes/条件。
2. 结果（3 seeds mean）：三种都 60/60 arrival、0 off-road；simple 速度 6.65 vs shaped 5.87 m/s、`|lat|` 0.129 vs 0.044、`|steer|` 0.028 vs 0.014；simple_mult 因阈值 1.0 未触发，与 simple 完全相同。
3. 结论：**简单 progress reward 能完成任务，但不保控制质量**（更快、横向偏移/转向约 2–3×）；CaRL 的简单 reward 不能直接当 IVFC 最终 reward，soft constraint 要覆盖 lateral/steer/comfort，阈值需降到 0.3–0.5。
4. 更新 `carla_rl_survey.md`（CaRL mock 对照）、`reward_design_ppo_mock/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`；未接 CARLA、未占 GPU、未改主项目；验证时未见 controller.py/sdk.host（可能已结束），GPU 约 5.0 GB / 14%，非本实验占用。
5. 日志：`experiments/rl_algorithms/reward_design_ppo_mock/run_seed0.log`、`run_seed12.log`。

## 本轮已完成（Round 111，2026-12-13 续）

1. 新增 `experiments/rl_algorithms/reward_design_soft_ppo_mock/`：在 simple progress reward 上收紧 lateral/速度/steer 乘性 soft 约束；3 seeds，50k；4 modes（shaped/simple/mult_lat/mult_all）。
2. 结果（3 seeds mean）：都 60/60 arrival、0 off-road；\|lateral\|：shaped 0.044、simple 0.129、mult_lat 0.165、mult_all 0.351；速度：shaped 5.87、其余 ~6.65；\|steer\|：shaped 0.014、simple 0.028、mult_all 0.031。
3. 结论：**乘性软约束不保控制质量**；收紧阈值反而让 lateral 更大，速度/steer 也没降。乘性缩放只改 progress 权重，不给居中/舒适足够信号；应使用 additive lateral/steer/jerk cost 或 Lagrangian，不能继续调乘性阈值。
4. 更新 `carla_rl_survey.md`（CaRL 小节）、`reward_design_soft_ppo_mock/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`；未接 CARLA、未占 GPU、未改主项目；验证时未见 controller.py/sdk.host（可能已结束），GPU 约 5.0 GB / 12%，非本实验占用。
5. 日志：`experiments/rl_algorithms/reward_design_soft_ppo_mock/run.log`。

## 本轮已完成（Round 112，2026-12-13 续）

1. 新增 `experiments/rl_algorithms/reward_design_additive_ppo_mock/`：simple progress + additive lateral/steer/Δsteer cost；3 seeds，50k；4 modes（shaped/simple/add_lat/add_comfort）。
2. 结果（3 seeds mean）：都 60/60 arrival、0 off-road；\|lateral\|：shaped 0.044、simple 0.129、add_lat 0.065、add_comfort 0.054；\|steer\|：0.014/0.028/0.016/0.018；速度：shaped 5.87、其余 6.66。
3. 结论：**additive comfort cost 有效**；简单 progress + `0.2|lat| + 0.05|steer| + 0.05|Δsteer|` 把居中/平滑拉回接近 shaped，同时保持更快任务完成。乘性 soft 约束无效，additive 才对。当前最平衡 mock reward 是 `add_comfort`（lateral 0.054、steer 0.018、速度 6.66）。
4. 局限：速度仍 > target 6.0；未加 speed/accel/jerk cost；权重未扫；3 seeds/20 episodes。
5. 更新 `carla_rl_survey.md`（CaRL 小节）、`reward_design_additive_ppo_mock/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`；未接 CARLA、未占 GPU、未改主项目；验证时未见 controller.py/sdk.host（可能已结束），GPU 约 4.3 GB / 5%，非本实验占用。
6. 日志：`experiments/rl_algorithms/reward_design_additive_ppo_mock/run.log`。

## 本轮已完成（Round 113，2026-12-13 续）

1. 新增 `experiments/rl_algorithms/reward_design_speed_ppo_mock/`：在 `add_comfort` 上加 `-w|speed-6|`，扫 w=0/0.1/0.2/0.4；3 seeds，50k。
2. 结果（3 seeds mean）：都 60/60 arrival、0 off-road；w=0 速度 6.66/lat 0.054/steer 0.018；w=0.1 6.25/0.047/0.014；w=0.2 **5.88**/0.054/0.014；w=0.4 5.87/0.054/0.015。
3. 结论：**speed cost w=0.2 最平衡**；速度拉回接近 target 6.0，lateral/steer 不退化。w=0.1 不足、w=0.4 过惩罚且无额外降速。推荐 mock reward：`progress - 0.2|lat| - 0.05|steer| - 0.05|Δsteer| - 0.2|speed-6| + terminal`，性能接近 shaped（5.88/0.054/0.014 vs 5.87/0.044/0.014）。
4. 局限：w 只扫 4 点；速度 cost 双侧；未加 accel/jerk；3 seeds/20 episodes；不能外推 CARLA。
5. 更新 `carla_rl_survey.md`（CaRL 小节）、`reward_design_speed_ppo_mock/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未干预。
6. 日志：`experiments/rl_algorithms/reward_design_speed_ppo_mock/run.log`。

## 本轮已完成（Round 114，2026-12-13 续）

1. 新增 `notes/rl_algorithms/adaptation_rma_survey.md`：整理 **RMA**（arXiv:2107.04034，RSS 2021）的 base policy + adaptation module 两阶段结构，并补充在线标定可观测性（VINS 自标定 arXiv:2201.09170、ground vehicle 退化运动）。
2. 新增 `experiments/rl_algorithms/history_bias_estimation_mock/`：clean residual PPO α=.15 + 20 步 history MLP，预测常值 lateral/heading bias；240 episodes，180/30/30 划分；4 条件 × 6 方法闭环。
3. 结果：heading bias MAE **0.0006**（first_obs 0.0238），lateral MAE 0.1341（first_obs 0.1415、first_shrink 0.1218、oracle 0）；闭环 `history` 82.2/60.2/81.9/72.6（clean/lat+0.5/head+0.1/both），lat+0.5 仅 5/20 arrival、15/20 off-road；`history_head`≈`first`（89.5–89.9）。
4. 结论：**RMA 式 history adaptation 适合动力学参数，不适合绝对 lateral bias**；heading bias 可辨识，lateral bias 与初始横向误差混叠，单条 ego 历史不可辨识。不要直接把 history 估计接在 residual 前；bias 仍用 reset 校准/相对车道感知/外部参考。
5. 更新 `adaptation_rma_survey.md`、`history_bias_estimation_mock/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未干预。
6. 日志：`experiments/rl_algorithms/history_bias_estimation_mock/run.log`、`run2.log`；首次运行会缓存 `ppo_clean.zip`（可删除重训）。

## 本轮已完成（Round 115，2026-12-13 续）

1. 新增 `experiments/rl_algorithms/rma_drag_adaptation_mock/`：把 mock 的 `drag` 设为 0.05–0.35（nominal 0.15），训练 nominal（10 维）/oracle（11 维，true drag）/history（11 维，20 步 MLP 估计 drag）；nominal 与 oracle 各 200k，3 seeds。
2. 结果：drag 估计 MAE nominal 0.0943、history **0.0005±0.0002**、oracle 0；闭环 history≈oracle：drag 0.25 reward **85.9 vs nominal 72.0**、0.35 **81.4 vs 50.4**、0.15 93.1 vs 93.1；所有条件 60/60 arrival、0 off-road。
3. **50k oracle 是假负结果**：0.05/0.15/0.35 为 51.2/68.7/79.4（nominal 74.5/93.5/50.9），低/中 drag 反而更差；200k 才修好。RMA 式条件化样本饥饿，报告必须写训练步数。
4. 结论：**动力学参数（drag）可由 history 辨识，RMA-lite 在 mock 上成立**；这与 Round 114 的 lateral sensor bias 负结果形成对照：可辨识的是动力学，不是绝对横向定位 bias。
5. 更新 `adaptation_rma_survey.md`（3b/4）、`rma_drag_adaptation_mock/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未干预。
6. 日志：`experiments/rl_algorithms/rma_drag_adaptation_mock/run.log`（50k）、`run_oracle200k.log`、`run_both200k.log`（seed0）、`run_seeds12_200k.log`（seed1/2）、`run_alpha05.log`（α=.5 诊断）。

## 本轮已完成（Round 116，2026-12-13 续）

1. 新增 `experiments/rl_algorithms/rma_steer_adaptation_mock/`：把 steer 动作乘 `steer_gain`（0.6–1.4，nominal 1.0），训练 nominal/oracle 各 200k、3 seeds；history 用 20 步 MLP 估 gain。
2. 结果：gain MAE nominal 0.1898、history **0.0341±0.0032**、oracle 0；闭环 oracle/history 仅比 nominal 高 **0.1–0.4**，且逐 seed 方向不一致（seed0 gain1.0 nominal 93.3 > oracle 93.1；seed1 92.5 < 93.4；seed2 持平）；所有条件 60/60 arrival、0 off-road。
3. **50k 又是假负结果**：seed0 oracle/history 91.7–92.2 vs nominal 92.8–93.7；200k 追平/略超，但仍没有 drag 那样的大收益。
4. 结论：**可辨识 ≠ 值得适应**；steer gain 可估但强反馈 base controller 本身鲁棒，RMA 没有稳定收益。应先做参数敏感性矩阵（drag/steer/brake/max_accel/latency ±30%），只对掉得多的参数做 adaptation。
5. 更新 `adaptation_rma_survey.md`（3c/4/5）、`rma_steer_adaptation_mock/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未干预。
6. 日志：`experiments/rl_algorithms/rma_steer_adaptation_mock/run_50k.log`、`run_200k.log`。

## 本轮已完成（Round 117，2026-12-13 续）

1. 新增 `experiments/rl_algorithms/sensitivity_matrix_mock/`：nominal residual PPO 50k × 3 seeds，做 drag/accel/decel/steer gain 的单参数敏感性 + 3 个组合条件；20 episodes/条件。
2. 结果：所有条件 60/60 arrival、0 off-road；最大 drop：`max_accel=1.5` **36.6**、`drag=0.30` **31.5**、`drag=0.075` 14.2、`max_accel=2.1` 15.6；`steer_gain=0.70` 仅 0.4；`max_decel` 2.5–7.5 **全为 0**（diag: brake_mean=0）。
3. `combo_worst`（drag .30/accel 1.5/decel 2.5/steer 1.3）reward **-7.3±0.4**、drop **100.2**，但仍 60/60 arrival、0 off-road、速度 3.95；说明**只看到达率/出界会漏掉严重退化**。`combo_low` 90.4、`combo_high` 93.4。
4. 结论：RMA 优先级 **max_accel/drag > brake（若会用）> steer gain**；先做敏感性矩阵，只对掉得多的参数做 adaptation；brake gain 要在 brake-required 场景重测。
5. 更新 `adaptation_rma_survey.md`（3d/4/5）、`sensitivity_matrix_mock/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未干预。
6. 日志：`experiments/rl_algorithms/sensitivity_matrix_mock/run.log`、`diag_brake.log`。

## 本轮已完成（Round 118，2026-12-13 续）

1. 新增 `experiments/rl_algorithms/brake_task_mock/`：前 50 m 目标 6 m/s，50 m 后 target=0，成功条件为 50–65 m 内降到 `speed<=0.75 m/s`；residual PPO 200k × 3 seeds，评估 max_decel 2.5–7.5。
2. 结果：gain 2.5/3.5 **每 seed 0/20 success、20/20 overshoot**（65 m 时 2.34/1.49 m/s）；gain 5/6.5/7.5 **每 seed 20/20 success**，停在 63.5/61.5/60.4 m，reward -20.6/-10.8/-5.6；base（0 residual）**0/20**、65 m 仍有 4.25 m/s、brake=0。
3. 0.3 m/s 全停 pilot（seed0，200k）仍 0/20；50–65 m / 0.3 m/s 对当前 residual 权限太紧，放宽到 0.75 才有梯度。**不能宣称完全停车**。
4. 结论：**brake gain 在 brake-required 场景里确实重要**，Round 117 的 max_decel 零影响是任务依赖（策略 brake=0），不是物理不重要；RMA 优先级按场景分：speed tracking 看 max_accel/drag，brake-required 看 brake gain。
5. 更新 `adaptation_rma_survey.md`（3e/4/5）、`brake_task_mock/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未干预。
6. 日志：`experiments/rl_algorithms/brake_task_mock/run.log`（3 seeds，.75）、`run_200k_stop075.log`（seed0）、`run_200k.log`（0.3 pilot）、`run_50k.log`（0.3 pilot）。

## 本轮已完成（Round 119，2026-12-13 续）

1. 新增 `experiments/rl_algorithms/brake_gain_rma_mock/`：stop 任务上训练 nominal（10 维，gain=5）/oracle（11 维，true brake gain，随机 2.5–7.5）各 200k、3 seeds；history 10 步 MLP 估 brake gain。
2. 结果：history MAE 0.0413/0.0476/0.9174（seed2 异常）；闭环 oracle≈nominal≈history：2.5/3.5 每 seed 0/20 success、5/6.5/7.5 每 seed 20/20；oracle 知道真实 gain 也没改善低 gain；history 在 seed2 估错也不改变闭环。
3. **Feature ablation**：真实 gain=5 时，仅把 oracle 观测里的 gain feature 改成 2.5/5/7.5，reward -20.37/-20.36/-20.37、stop progress 63.47/63.46/63.46、brake_mean 0.0501——**policy 忽略 gain feature**。
4. 结论：**brake gain 可辨识但不可执行（not actionable）**；瓶颈是 residual 权限/刹车时机/任务设计，不是估计器。RMA 需要“可辨识 + 知道后能采取不同且可执行的动作”；drag 满足，steer 不需要，brake 是需要但不可执行的负结果。
5. 更新 `adaptation_rma_survey.md`（3f/4/5）、`brake_gain_rma_mock/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未干预。
6. 日志：`experiments/rl_algorithms/brake_gain_rma_mock/run.log`（3 seeds）、`run_200k.log`（seed0）、`run_50k.log`（50k smoke）、`diag_gain_feature.log`。

## 本轮已完成（Round 120，2026-12-13 续）

1. 新增 `experiments/rl_algorithms/brake_actionability_mock/`：同一 stop 任务，把 brake residual 权限从 α=.15 提到 **α_brake=.5**，重训 nominal/oracle/history 200k × 3 seeds；另做 feature ablation。
2. 结果：所有方法、所有 brake gain（2.5–7.5）**60/60 success、0 overshoot、0 off-road、0 timeout**；nominal reward 8.2/18.1/25.0/30.3/32.7（2.5/3.5/5/6.5/7.5），oracle 10.1/18.7/25.5/30.4/32.2，history 7.0/17.2/25.2/30.6/33.0。
3. 对比 Round 119（α=.15）：2.5/3.5 nominal 从 0/60、reward -38.6/-38.5 变成 60/60、+8.2/+18.1；**低 gain 失败是刹车权限不够，不是不可控**。
4. oracle 只在低 gain 小幅收益（+1.9/+0.6），高 gain 略负；history 低 gain 低于 nominal（7.0 vs 8.2），受估计误差限制（MAE 0.175/0.183/0.439）。Feature ablation（α=.5）有可见差异但收益不大。
5. 结论：**actionability 首先是动作空间/权限问题**；先修 residual 权限/刹车时机/base controller，再谈 RMA；权限足够时鲁棒 nominal 可能已经够用，brake-gain RMA 边际收益不足以抵消估计误差/复杂度。
6. 日志：`experiments/rl_algorithms/brake_actionability_mock/run.log`、`run_ab05_200k.log`、`diag_gain_feature.log`。

## 本轮已完成（Round 121，2026-12-14 续）

1. 新增 `notes/rl_algorithms/smooth_exploration_survey.md`：整理 gSDE（Raffin/Kober/Stulp, CoRL 2021, arXiv:2005.05719）的动机、方法、SB3 接口、训练期 continuity cost 与推理注意。
2. 新增 `experiments/rl_algorithms/sde_ppo_mock/`：标准 Gaussian PPO vs gSDE-4/gSDE-8，推荐 comfort+speed reward，50k × 3 seeds，20 episodes/seed。
3. 结果（3 seeds mean）：gaussian reward **94.1±0.7**、lat .054、steer .014、act_diff .0036、jerk .0009；gsde4 87.9±4.6、lat .230、steer .037；gsde8 84.8±2.3、lat .308、steer .057；所有 60/60 arrival、0 off-road。
4. 结论：**gSDE 不是免费的最终策略提升**；它优化训练期探索平滑/磨损，但本 mock 的 deterministic eval 反而更差（lateral/steer/jerk 变大）。第一版仍标准 PPO/SAC + 动作率限制 + shield；gSDE 放“训练平滑性”专项，需记录训练期 continuity cost 并调 `sde_sample_freq/full_std/log_std_init/use_expln`。
5. 更新 `smooth_exploration_survey.md`、`sde_ppo_mock/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未干预。
6. 日志：`experiments/rl_algorithms/sde_ppo_mock/run.log`。

## 本轮已完成（Round 122，2026-12-14 续）

1. 新增 `experiments/rl_algorithms/sbx_smoke/`：独立 `envs/rl_sbx`（Python 3.10 / jax 0.6.2 CPU / sbx-rl 0.24.0），跑 SBX PPO Pendulum 5k CPU smoke。
2. 结果：`eval_mean=-1124.2±85.1`、`wall_s=2.9`、`jax.devices()=[CpuDevice]`；5k 远未收敛，只证明 SBX API/JAX 训练/预测链路可用。
3. **命名/依赖坑**：plain `pip install sbx` 装的是无关的 StudyBox 0.1.1；正确包名是 **`sbx-rl`**。最新 `sbx-rl` 0.28.0 依赖 `tfp-nightly>=0.26.0.dev20250831`，普通 PyPI 解析失败；实际用 0.24.0。`jax[cpu]` 仍可能带 CUDA wheels，必须 `JAX_PLATFORMS=cpu CUDA_VISIBLE_DEVICES=""`。
4. 结论：SBX 可作 JAX/CrossQ/SimBa 对照，但第一版仍 SB3；5k Pendulum 不能评价算法效果；独立 venv/锁版本，不替换主栈。
5. 更新 `elegantrl_sbx_survey.md`、`frameworks_survey.md`、`sbx_smoke/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未干预。
6. 日志：`experiments/rl_algorithms/sbx_smoke/run.log`。

## 本轮已完成（Round 123，2026-12-14 续）

1. 新增 `experiments/rl_algorithms/action_space_ablation_mock/`：speed-tracking residual PPO，比较 3-D `[throttle,brake,steer]` vs 2-D `[throttle,steer]`（brake 固定 0）；推荐 comfort+speed reward，50k × 3 seeds。
2. 结果（mean）：2-D reward **94.6±0.4**、lat .042、steer .013、brake_mean 0；3-D 94.1±0.7、lat .054、steer .014、brake_mean 0；所有 60/60 arrival、0 off-road。
3. 结论：**speed-tracking residual 用 2-D 足够**，去掉未使用的 brake 维度不伤、略好；**brake-required 任务仍需 3-D**（Round 118–120）。动作空间应按任务裁剪，或用 brake gate 按场景启用。
4. 更新 `action_space_ablation_mock/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未干预。
5. 日志：`experiments/rl_algorithms/action_space_ablation_mock/run.log`。

## 本轮已完成（Round 124，2026-12-14 续）

1. 新增 `experiments/rl_algorithms/smoke_cleanrl_sac_pendulum/` 与 `smoke_cleanrl_td3_pendulum/`：用 CleanRL 单文件 SAC/TD3 跑 Pendulum 5k CPU smoke。
2. 结果：SAC 正常结束，SPS 268→249，最后 episode return -1~-530；TD3 正常结束，SPS 431→412，最后 -875~-1134；5k 均未收敛，只证明 replay/target/训练循环可用。
3. 坑：从 repo 根目录跑需 `PYTHONPATH=<cleanrl repo root>`（`cleanrl_utils` 不在 sys.path）；默认 `--cuda` 开启，必须 `--no-cuda`；默认 `learning-starts` 较大，smoke 显式设 1000。
4. 结论：CleanRL 继续作为“读实现/单文件对照”，不是 IVFC 第一训练栈；5k Pendulum 不能评价算法效果，正式对照 50k–100k + 多 seed。
5. 更新 `smoke_cleanrl_sac_pendulum/README.md`、`smoke_cleanrl_td3_pendulum/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未干预。
6. 日志：`experiments/rl_algorithms/smoke_cleanrl_sac_pendulum/run.log`、`smoke_cleanrl_td3_pendulum/run.log`。

## 本轮已完成（Round 125，2026-12-14 续）

1. 新增 `notes/rl_algorithms/edac_survey.md`：整理 EDAC/SAC-N（An et al., NeurIPS 2021, arXiv:2110.01548）的 Q-ensemble、clipped Q、gradient diversity、优缺点与 IVFC 适配。
2. 新增 `experiments/rl_algorithms/edac_loss_smoke/`：stub `d4rl/gym/pyrallis/wandb`，直接加载 CORL `edac.py`，在随机 tensors（10/3、5 critics、100 updates）上跑 loss/act 链路。
3. 结果：`finite=True`，critic_loss 19.52、actor_loss -2.15、alpha_loss -0.15、alpha 0.97、q_policy_std 0.124、q_random_std 0.131、action shape (3,)；只证明 Q-ensemble/gradient diversity/actor/alpha loss 可用，不是离线训练/性能。
4. 结论：d3rlpy 2.8.1 **没有 EDAC**；CORL 有实现但已归档、依赖 d4rl/MuJoCo 较重。r16 当前只有专家轨迹，EDAC 需要先构造 transitions/reward，放二期；第一版仍 IQL/CQL/Cal-QL/ReBRAC，EDAC 作 Q-ensemble/uncertainty 对照。
5. 更新 `edac_survey.md`、`edac_loss_smoke/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未干预。
6. 日志：`experiments/rl_algorithms/edac_loss_smoke/run.log`。

## 本轮已完成（Round 126，2026-12-14 续）

1. 新增 `experiments/rl_algorithms/mb_mpc_mock/`：最小 model-based 探针——200 episodes/base+随机 residual 约 32k transitions，训练 MLP 预测 `[Δobs, reward]`，再用 H=3/N=128 random-shooting MPC。
2. 结果：base reward 80.3、MPC 82.7；10/10 arrival、0 off-road；MPC 速度 6.14 vs base 6.23，`|lat|` 0.053 vs 0.034；模型 val MSE ~0.013；总耗时 ~10 s CPU。
3. 结论：MLP 动力学 + random shooting 链路可跑、比 base 略好，但**远低于 PPO residual 92.9**；不是 TD-MPC2/Dreamer 的证据，也没有 ensemble/uncertainty/CEM/DAgger。model-based 仍 P3，第一栈仍 PPO/SAC residual + shield。
4. 更新 `model_based_survey.md`（第 6 节）、`mb_mpc_mock/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未干预。
5. 日志：`experiments/rl_algorithms/mb_mpc_mock/run.log`。

## 本轮已完成（Round 127，2026-12-14 续）

1. 新增 `experiments/rl_algorithms/mb_mpc_cem_mock/`：复用 Round 126 的 32k transitions/MLP dynamics，比较 base / random shooting（N=128,1 iter）/ CEM（N=64,2 iter,elite 8）。
2. 结果（10 episodes）：base 80.3、random 82.7、CEM **83.2**；速度 6.23/6.14/6.14；`|lat|` 0.034/0.053/0.046；都 10/10 arrival、0 off-road；总耗时 ~12.6 s CPU。
3. 结论：**CEM 只有 +0.5 的小幅收益**，lateral 略好；瓶颈是模型偏差/短 horizon/分布 shift，不是优化器。仍远低于 PPO residual 92.9；不是 TD-MPC2/Dreamer，model-based 仍 P3。
4. 更新 `model_based_survey.md`（第 6 节）、`mb_mpc_cem_mock/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未干预。
5. 日志：`experiments/rl_algorithms/mb_mpc_cem_mock/run.log`。

## 本轮已完成（Round 128，2026-12-14 续）

1. 新增 `experiments/rl_algorithms/mb_mpc_ensemble_mock/`：同一 32k transitions/MLP 结构，比较 single CEM vs 3-model bootstrap ensemble mean vs ensemble pessimism（mean−1.0×std）。
2. 结果（10 episodes）：base 80.3、single CEM 83.2、ens_mean **85.5**、ens_pess 85.1；速度 6.23/6.14/6.07/6.09；`|lat|` .034/.046/.043/.045；都 10/10 arrival、0 off-road；总耗时 ~46 s CPU。
3. 结论：**ensemble mean 比单模型 +2.3**，说明模型平均/方差有改善；pessimism 无额外收益（85.1<85.5），误差更像 bias 而非可用的 epistemic variance；仍远低于 PPO residual 92.9。
4. 更新 `model_based_survey.md`（第 7–8 节，PETS/MBPO + ensemble smoke）、`mb_mpc_ensemble_mock/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未干预。
5. 日志：`experiments/rl_algorithms/mb_mpc_ensemble_mock/run.log`。

## 本轮已完成（Round 129，2026-12-14 续）

1. 新增 `experiments/rl_algorithms/smoke_tianshou_sac_pendulum/`：Tianshou 2.1 online SAC Pendulum CPU smoke；先采 1000 transitions，再 2 epochs × 1000 steps。
2. 结果：`best_reward=-1150.1`、3k transitions、11.5 s CPU；SAC actor/critic/alpha/trainer 链路正常，3k 远未收敛。
3. 坑：`OffPolicyTrainerParams` 的 `test_in_training=True` 必须同时给 `test_collector` 和 `stop_fn`，否则 ValueError；smoke 用 `stop_fn=lambda _: False`。`show_progress=False` 仍会打印内部 gradient update tqdm。
4. 更新 `rebrac_td7_survey.md` 的 TD7 小节（SALE/LAP/checkpoints/BC、结果、d3rlpy/CORL 无实现、IVFC 二期）；`papers/rl_algorithms/INDEX.md` 加 TD7 行；未做 TD7 smoke。
5. 更新 `smoke_tianshou_sac_pendulum/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未干预。
6. 日志：`experiments/rl_algorithms/smoke_tianshou_sac_pendulum/run.log`。

## 本轮已完成（Round 130，2026-12-14 续）

1. 新增 `experiments/rl_algorithms/smoke_tianshou_sac_mock/`：Tianshou 2.1 SAC 直接跑 mock residual（α=.25，10 维/3 维），50k 步 × 3 seeds，5 epochs × 10k，每 epoch 20 test episodes。
2. 结果：3 seeds best_reward **85.88/86.14/86.93，mean 86.32±0.45**；~221 s/seed；对比当时 SB3 SAC residual 20k/10ep **77.3±7.9（3 seeds）**、PPO 10ep **92.1±1.1（5 seeds）**。
3. 结论：Tianshou SAC 3 seeds **低于当时 SB3 SAC 3 seeds 50k/20ep 91.08±0.95（5 seeds 90.38±1.23）、低于 PPO 92.1/92.28**；Tianshou best-of-5×20 已尽量对齐，仍不优先。之前“SAC 77.3”是 20k/10-episode 旧基线。
4. 坑：`best_reward` 可能乐观；tqdm 日志很大（~136 KB/seed+）；超参/α 未调；不能声称 Tianshou 优于 SB3；50k/单环境 CPU ~221 s/seed。
5. 更新 `smoke_tianshou_sac_mock/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未干预。
6. 日志：`experiments/rl_algorithms/smoke_tianshou_sac_mock/run_seed0.log`、`run_seed1.log`、`run_seed2.log`。

## 本轮已完成（Round 131，2026-12-14 续）

1. 新增 `experiments/rl_algorithms/sb3_sac_bestof_mock/`：SB3 SAC residual α=.25，50k/seed，每 10k eval 20 episodes，best-of-5，3 seeds；与 Tianshou SAC 同预算/同协议对照。
2. 结果：SB3 SAC **91.88/91.59/89.76，mean 91.08±0.95**；3 seeds 的 best 都在 50k（不是 cherry-pick）；Tianshou SAC 86.32±0.45；PPO α=.15 92.1±1.1。
3. 结论：**SB3 SAC 50k 是强 baseline**，接近 PPO，且高于 Tianshou SAC +4.8；之前“SAC 77.3”来自 20k/10-episode 旧基线（`residual_sac_mock/run.py` 实际 20k），不能与 50k/best-of-5 直接比。
4. 更新 `sb3_sac_bestof_mock/README.md`、`experiments/rl_algorithms/README.md`、`SUMMARY.md`、`STATE.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未干预。
5. 日志：`experiments/rl_algorithms/sb3_sac_bestof_mock/run.log`。

## 本轮已完成（Round 132，2026-12-14 续）

1. 把 Round 131 的 SB3 SAC 从 3 seeds 扩到 **5 seeds**（补 seed3/4，`run_seed34.log`）：best_reward **91.88/91.59/89.76/88.54/90.15，mean 90.38±1.23**；best step 50k/50k/50k/40k/50k；~245 s/seed。3 seeds 时 91.08±0.95，5 seeds 回落到 90.38，seed3 只有 88.54，说明 3 seeds 偏乐观。
2. 新增 `experiments/rl_algorithms/ppo_strong_5seed_mock/`：PPO α=.15、50k、20 eval episodes、5 seeds：**93.5/92.9/92.4/92.2/90.4，mean 92.28±1.04**；~14 s/seed；base 80.3；eval progress ~100（off-road 未单独记录）。
3. 新增 `experiments/rl_algorithms/ppo_strong_bestof_mock/`：PPO 也改成 5 × 10k、每 10k eval 20 episodes、best-of-5，5 seeds：**93.04/92.85/92.20/93.03/91.18，mean 92.46±0.71**；4/5 best 在 50k；~23.5 s/seed。用于排除“SAC best-of-5 占便宜”的质疑。
4. 同预算/同 20-episode eval 的 strong-base 排序：**PPO 92.28±1.04（单次）/92.46±0.71（同 best-of-5）> SB3 SAC 90.38±1.23 > Tianshou SAC 86.32±0.45 > base 80.3**；同 best-of-5 下 PPO 高 +2.1、方差更小、训练快约 10×（23.5 s vs 245 s）。
5. 新增 `experiments/rl_algorithms/weak_base_unified_mock/`：weak base（固定 0.35 throttle、无转向）下同 50k/20ep 协议；PPO α=.25 5 seeds 单次 eval：72.3/43.4/49.2/60.4/66.8，mean **58.42±10.75**（base 28.0；seed2 progress 90.9，其余 ~100）；同 best-of-5：71.14/52.60/50.37/51.68/69.82，mean **59.12±9.31**。SAC α=.25 5 seeds **85.23/86.54/86.70/84.31/86.37，mean 85.83±0.92**，5/5 best 在 50k，~257 s/seed。**50k 下 “weak→SAC” 成立**：SAC 比 PPO best-of-5 高 +26.7；旧 weak SAC 75.5（20k/10ep）是预算低估。
6. 更新 `sb3_sac_bestof_mock/README.md`（5 seeds）、新增 `ppo_strong_5seed_mock/README.md`、`ppo_strong_bestof_mock/README.md`、`weak_base_unified_mock/README.md`，并同步 `STATE.md`/`SUMMARY.md`/`experiments/rl_algorithms/README.md`/`residual_rl_survey.md`/`frameworks_survey.md`/`ivfc_adaptation.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未干预。
7. 日志：`sb3_sac_bestof_mock/run_seed34.log`、`ppo_strong_5seed_mock/run_seed0..4.log`、`ppo_strong_bestof_mock/run.log`、`weak_base_unified_mock/ppo_seed0..4.log`、`weak_base_unified_mock/sac_weak.log`。

## 本轮已完成（Round 133，2026-12-14 续）

1. 新增 `envs/rl_rllib`：Python 3.10.22 / `ray[rllib]==2.40.0` / `torch==2.8.0+cpu` / gymnasium 1.0.0 / numpy 2.2.6；`torch.cuda.is_available()==False`。
2. 新增 `experiments/rl_algorithms/smoke_rllib_ppo/`：RLlib 2.40 PPO，`num_env_runners=0`，`CUDA_VISIBLE_DEVICES=""`，5 iterations；CartPole 20k return 20.16→**82.24**、12.0 s；Pendulum 10k return -1363.26→**-1307.95**、7.8 s。
3. 结论：RLlib 离散/连续动作链路正常；但依赖重、API 变动大、自定义 env/module 成本高，仍不是 IVFC 第一栈；多 CARLA/分布式采样时再评估。
4. 坑：`ray[rllib]` 不装 torch，必须先装 CPU torch；Ray 2.40 默认新 API stack，`episode_return_mean` 在 `result["env_runners"]`；dashboard/deprecation warning 多；`num_env_runners=0` 单进程适合单 CARLA。
5. 更新 `experiments/rl_algorithms/README.md`（env 1.8、结果表、命令、坑）、`rl_rllib.requirements.txt`、`frameworks_survey.md`（RLlib 小节）、`STATE.md`/`SUMMARY.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未干预。
6. 日志：`experiments/rl_algorithms/smoke_rllib_ppo/run_cartpole.log`、`run_pendulum.log`。

## 本轮已完成（Round 134，2026-12-14 续）

1. 新增 `envs/rl_elegant`：Python 3.10.22 / `elegantrl==0.3.6`（`--no-deps`）/ `torch==2.8.0+cpu` / `gym==0.25.2` / `numpy==1.26.4`；`torch.cuda.is_available()==False`。
2. 新增 `experiments/rl_algorithms/smoke_elegantrl_ppo_pendulum/`：ElegantRL `Config` + `AgentPPO` + `train_agent`，`gpu_id=-1`，8k steps（8 × 1024），每 1k eval 3 episodes；avgR -849/-1241/**-1134**/-1145/-1281/-1151/-1490/-963/-1336，2.6 s CPU。
3. 结论：ElegantRL PPO 训练/评估/保存链路正常；但旧 Gym API、依赖坑多（metadata 拉 CUDA torch、gym 0.26.2 vs 代码 assert <=0.25.2、numpy 2 不兼容）、无离线 IQL/CQL，仍不是 IVFC 第一栈；只在 Isaac Gym/REDQ/大规模并行时评估。
4. 坑：`elegantrl==0.3.6` 直接装会拉 torch 2.14.1 + CUDA toolkit（数 GB）；必须先装 CPU torch，再 `--no-deps` 装 ElegantRL；gym 必须 0.25.2 + numpy 1.26.4；`eval_times=1` 会出 nan std，用 3；`box2d-py/swig` 未装（Pendulum 不需要）。
5. 更新 `experiments/rl_algorithms/README.md`（env 1.9、结果表、命令、坑）、`elegantrl_sbx_survey.md`、`rl_elegant.requirements.txt`、`STATE.md`/`SUMMARY.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未干预。
6. 日志：`experiments/rl_algorithms/smoke_elegantrl_ppo_pendulum/run.log`。

## 本轮已完成（Round 135，2026-12-14 续）

1. 新增 `notes/rl_algorithms/offline_model_based_survey.md`：MOReL（arXiv:2005.05951）、MOPO（arXiv:2007.03141）、COMBO（arXiv:2102.08363）、RAMBO（arXiv:2107.00661）；对比 uncertainty/reward penalty、conservative Q、adversarial dynamics。
2. 结论：这些方法都需要 `(s,a,r,s',done)` 和可靠 reward；r16 目前只有专家轨迹/特征，没有奖励/碰撞标签，不能直接套。第一版仍 IQL/CQL/Cal-QL/ReBRAC；model-based offline 排 P2/P3，MOPO 第一候选、COMBO 工程简化候选。
3. 引用本地证据：`mb_mpc_ensemble_mock` 3-model ensemble 只从 base 80.3 到 85.5，pessimism 85.1 无收益；说明 ensemble 有帮助，但不确定性校准/模型偏差是瓶颈，不能当免费提升。
4. 更新 `papers/rl_algorithms/INDEX.md`（Model-based 4 行）、`offline_rl_survey.md`/`model_based_survey.md` 交叉引用、`STATE.md`/`SUMMARY.md`；未跑训练、未接 CARLA、未占 GPU；主闭环未干预。
5. 本轮没有新增 CPU smoke；选择补论文线，避免重复框架 smoke。

## 本轮已完成（Round 136，2026-12-14 续）

1. 新增 `experiments/rl_algorithms/mb_uncertainty_calibration_mock/`：5-model ensemble dynamics，30k mock transitions，holdout by episode，2 seeds；检验 MOPO/MOReL 的“uncertainty 高=error 高”前提。
2. clean：ensemble MSE 0.01405/0.01482 vs single 0.01686/0.01973；Spearman **0.699/0.753**，top/bottom **6.96×/8.29×**。
3. lat+0.5：Spearman **0.599/0.405**，top/bottom 2.19×/1.89×；相关性下降。
4. head+0.1：MSE ~3.6–3.9，Spearman **-0.182/+0.717**（逐 seed 翻转），top/bottom 0.96×/1.37×；**systematic heading bias 下 uncertainty 不可靠**。
5. noise0.1：数值爆炸（MSE 1e6–1e8，std 1e3），correlation 高但无意义。
6. 结论：MOPO 的 `r-λu` 只在 clean/轻度 shift 可用；head bias 下应先 COMBO（conservative Q）或 model-free；r16 上 model-based offline 前必须复现该校准。
7. 更新 `experiments/rl_algorithms/README.md`、`offline_model_based_survey.md`、`STATE.md`/`SUMMARY.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未干预。
8. 日志：`experiments/rl_algorithms/mb_uncertainty_calibration_mock/run.log`、`run_seed1.log`。

## 本轮已完成（Round 137，2026-12-14 续）

1. 新增 `notes/rl_algorithms/offline_safe_rl_survey.md`：COptiDICE（arXiv:2204.08957，ICLR 2022）、PDCA（arXiv:2306.07818）、Semi-gradient DICE（arXiv:2506.08644，2025）；补齐“离线 + cost 约束”线。
2. 结论：offline safe RL 需要标准 `(s,a,r,c,s',done)` 和可靠 cost 标签；r16 目前没有碰撞/off-road cost 标签，只有专家轨迹/特征，不能直接套。第一版仍在线 cost critic + Lagrangian + shield；offline safe 排 P2/P3。
3. 当前候选：COptiDICE（有 cost 后第一候选）、Semi-gradient DICE（跟踪）、PDCA（理论参考）；先做 cost 标签审计 + cost critic holdout，再谈训练。
4. 更新 `papers/rl_algorithms/INDEX.md`（约束/离线约束 3 行）、`safe_rl_note.md`/`offline_rl_survey.md` 交叉引用、`STATE.md`/`SUMMARY.md`；未跑训练、未接 CARLA、未占 GPU；主闭环未干预。
5. 本轮没有新增 CPU smoke；选择补论文线，避免重复框架 smoke。

## 本轮已完成（Round 138，2026-12-14 续）

1. 新增 `experiments/rl_algorithms/offline_cost_critic_mock/`：30k mock transitions，按 episode holdout，训练 cost-to-go / reward-to-go critic；2 seeds。
2. residual-only（strong base + 随机 residual）：30k/187 episodes **cost step rate=0.0000、cost-to-go 正样本率=0.0000**；cost critic 退化；reward-to-go R²=0.950、Spearman .975。说明数据链路正常，但**没有 cost 覆盖**。
3. mixed failure data（strong+noise / weak+noise / random 各 1/3）：cost step rate **0.1286/0.1341**、cost-to-go 正样本率 **0.410/0.412**；cost R² **0.566/0.651**、Pearson .767/.859、Spearman .735/.827、top/bottom 12.8×/46.1×；reward R² .927/.937。
4. 结论：offline safe 的第一瓶颈是 **cost 标签/覆盖**，不是 critic 架构；纯专家+小噪声数据训不出 cost critic；mixed failure 数据可学，但分布与专家不同，不能代表 r16。
5. 更新 `experiments/rl_algorithms/README.md`、`offline_safe_rl_survey.md`、`safe_rl_note.md`、`STATE.md`/`SUMMARY.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未干预。
6. 日志：`experiments/rl_algorithms/offline_cost_critic_mock/run.log`、`run_mixed.log`、`run_mixed_seed1.log`。

## 本轮已完成（Round 139，2026-12-14 续）

1. 新增 `experiments/rl_algorithms/offline_cost_cql_mock/`：weak-base 19.7k transitions，d3rlpy CQL 3k steps，λ=0/.5/1，闭环 10 episodes/λ；检验 naive cost penalty。
2. 结果：λ=0/.5/1 → reward 15.20/18.47/19.19、cost 31.2/39.6/45.1、arrival 3/4/4、progress 55.2/62.1/64.7；**λ↑ reward/cost 同升，没有 Pareto**。
3. 解释：cost 与 progress/speed 在 mock 中正相关；只压 cost 会改变策略去更前进/加速；CQL 3k weak-base 数据本身质量差（arrival 3–4/10）。
4. 结论：**naive scalar cost penalty 不是 offline safe 的可行路径**；需要 cost critic + dual / COptiDICE，或先做 cost 标签审计 + failure 数据。不是 COptiDICE 实现，只是负 baseline。
5. 更新 `experiments/rl_algorithms/README.md`、`offline_safe_rl_survey.md`、`safe_rl_note.md`、`STATE.md`/`SUMMARY.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未干预。
6. 日志：`experiments/rl_algorithms/offline_cost_cql_mock/run.log`。

## 本轮已完成（Round 140，2026-12-14 续）

1. 新增 `notes/rl_algorithms/trajectory_generation_survey.md`：Trajectory Transformer（arXiv:2106.02039，NeurIPS 2021）与 Diffuser（arXiv:2205.09991，ICML 2022）；补齐“轨迹生成/规划”线。
2. 结论：两者都是离线轨迹生成/规划器，不是 policy；需要 return/reward 或约束引导，采样/beam search 慢，无硬安全保证。r16 缺 return/cost 标签且观测维度高，当前 TT P3、Diffuser P2/P3。
3. 第一版仍 BC/ACT/DT 动作头 + PPO/SAC residual + shield；TT/Diffuser 只做 tiny CPU 重建/延迟探针，不直接上 CARLA。
4. 更新 `papers/rl_algorithms/INDEX.md`（新增 4b 轨迹生成/规划 2 行）、`diffusion_policy_act_survey.md`/`offline_rl_survey.md` 交叉引用、`STATE.md`/`SUMMARY.md`；未跑训练、未接 CARLA、未占 GPU；主闭环未干预。
5. 本轮没有新增 CPU smoke；选择补论文线，避免重复框架 smoke。

## 本轮已完成（Round 141，2026-12-14 续）

1. 追加 **Decision Diffuser**（Anurag Ajay et al., ICLR 2023, arXiv:2211.15657）到 `trajectory_generation_survey.md`：把 policy 建模为 return/constraint-conditioned diffusion，绕过动态规划；测试时可组合约束/技能。
2. 结论：仍是迭代扩散采样、需要 return/约束标签、约束是软条件（无硬安全保证）；CARLA 高维观测/10Hz 不匹配。IVFC 可作为二期“按 return/cost 条件生成候选轨迹”的工具，但必须加 cost critic/shield；当前 P2/P3，不替换 PPO/SAC。
3. 更新 `papers/rl_algorithms/INDEX.md`（4b 增加 Decision Diffuser 1 行）、`trajectory_generation_survey.md` 对比表/结论、`STATE.md`/`SUMMARY.md`；未跑训练、未接 CARLA、未占 GPU；主闭环未干预。
4. 本轮没有新增 CPU smoke；选择补论文线，避免重复框架 smoke。

## 本轮已完成（Round 142，2026-12-14 续）

1. 新增 `envs/rl_omnisafe`：Python 3.10.22 / omnisafe 0.5.0 / torch 2.8.0+cpu / gymnasium 0.28.1 / safety-gymnasium 0.4.1 / mujoco 2.3.0 / numpy 1.26.4；`torch.cuda.is_available()==False`。
2. 新增 `experiments/rl_algorithms/smoke_omnisafe_ppolag/`：真实 OmniSafe PPOLag，SafetyPointGoal1-v0，40k steps/2 epochs，vector_env_nums=1、torch_threads=2、CPU；EpRet -0.147/-0.009、EpCost 77.65/64.10、λ .036→.070；133 s、~308 FPS。
3. 结论：真实 OmniSafe 的 actor/reward critic/cost critic/λ 更新链路正常；2 epochs 远未收敛，只证明链路；安全环境是 Safety-Gymnasium/MuJoCo，不是 CARLA/IVFC。
4. 坑：CLI 用 `--env-id` 不是 `--env_id`；`--log-dir .` 会被当 float；默认 `steps_per_epoch=20000`，2048 steps 会 epochs=0/progress 空；numpy 2.2 与 pandas 2.0.3 二进制不兼容，pin numpy 1.26.4。
5. 更新 `experiments/rl_algorithms/README.md`（env 1.10、结果表、命令、坑）、`rl_omnisafe.requirements.txt`、`omnisafe_survey.md` 第 12 节、`frameworks_survey.md`、`STATE.md`/`SUMMARY.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未干预。
6. 日志：`experiments/rl_algorithms/smoke_omnisafe_ppolag/run_40k.log`。

## 本轮已完成（Round 143，2026-12-14 续）

1. 新增 `notes/rl_algorithms/hierarchical_rl_survey.md`：Option-Critic（arXiv:1609.05140）、FeUdal Networks（arXiv:1703.01161）、HIRO（arXiv:1805.08296）、HAC（arXiv:1712.00948）；补齐“分层/时序抽象”线。
2. 结论：HRL 是二期路线；Option-Critic 易 termination collapse，FeUdal latent goal 不可解释，HIRO 是 HRL 首选参考（off-policy+relabel），HAC 多层/稀疏但复杂。
3. IVFC 优先“规则高层（route/decision token）+ residual 低层”，不要先端到端学 option；flat residual PPO/SAC + shield 仍是第一版；HRL 需先 mock 2–3 个可解释目标、固定低层只学高层。
4. 更新 `papers/rl_algorithms/INDEX.md`（分层 RL 4 行）、`carla_rl_survey.md` 交叉引用、`STATE.md`/`SUMMARY.md`；未跑训练、未接 CARLA、未占 GPU；主闭环未干预。
5. 本轮没有新增 CPU smoke；选择补论文线，避免重复框架 smoke。

## 本轮已完成（Round 144，2026-12-14 续）

1. 新增 `experiments/rl_algorithms/hrl_highlevel_speed_mock/`：高层 PPO 每 10 步选 target speed {4,6,8}，低层固定 base controller；50k × 3 seeds、20 eval episodes。
2. 结果：固定 4/6/8 reward 44.55/80.50/47.82；高层 3 seeds 全 **80.50**，与固定 6 逐位一致；progress/speed/lat 也完全一致 → 等价于恒选 6，无动态切换。
3. 结论：低层固定、目标太窄时，高层 PPO 塌缩到固定最优 option，HRL 无收益；支持“规则高层 + residual 低层”优先，HRL 需更丰富 option（lane/route/换道/停车）和更强低层。
4. 更新 `experiments/rl_algorithms/README.md`、`STATE.md`/`SUMMARY.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未干预。
5. 日志：`experiments/rl_algorithms/hrl_highlevel_speed_mock/run.log`。

## 本轮已完成（Round 145，2026-12-14 续）

1. 新增 `experiments/rl_algorithms/model_aug_cql_mock/`：19.7k real + 20k 一步 ensemble dynamics 增广，d3rlpy CQL 3k；对比 real-only vs real+model。
2. 结果：real-only reward 37.79/cost 33.4/progress 84.8；real+model **完全一致**（15 位小数）；20k 一步增广无可测收益，可能策略塌缩/数据无信息。
3. 结论：一步 model 增广不是 COMBO/MOPO，不能替代 policy rollout/uncertainty；先做 dynamics holdout MSE/uncertainty 校准，再做多步/策略内 rollout。
4. 更新 `experiments/rl_algorithms/README.md`、`offline_model_based_survey.md`、`STATE.md`/`SUMMARY.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未干预。
5. 日志：`experiments/rl_algorithms/model_aug_cql_mock/run.log`。

## 本轮已完成（Round 146，2026-12-14 续）

1. 新增 `experiments/rl_algorithms/brake_task_sac_mock/`：brake-required stop task + residual SAC α=.25，20k × 3 seeds；brake gain 2.5–7.5、20 episodes/gain。
2. 结果：**每个 seed、每个 gain 都 20/20 success**（3 seeds 合计 60/60），overshoot/offroad/timeout 0；stop 63.8/61.3/58.9/57.4/56.6；brake_mean .085/.073/.061/.052/.048；reward -34.5/-21.0/-8.1/-0.2/+3.4。
3. 对比 PPO α=.15 200k：2.5/3.5 0/20、≥5 20/20；SAC 只 20k 就覆盖低 gain，**但预算/α 未对齐**，不是公平 benchmark（Round 147 已补同预算对照）。
4. 结论：SAC 在 brake-required 任务上更样本高效；刹车权限/策略类型都影响低 gain 可执行性；需同预算/同 α 对照（PPO α=.25 20k）和 CARLA 复核。
5. 更新 `experiments/rl_algorithms/README.md`、`brake_task_mock/README.md` 交叉引用、`STATE.md`/`SUMMARY.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未干预。
6. 日志：`experiments/rl_algorithms/brake_task_sac_mock/run.log`、`run_seed12.log`。

## 本轮已完成（Round 147，2026-12-14 续）

1. 新增 `experiments/rl_algorithms/brake_task_ppo20k_mock/`：同预算/同 α 的 PPO 对照；20k α=.15 seeds 0–2、α=.25 seeds 0–4；50k α=.25 同一组 5 seeds；brake gain 2.5–7.5、20 episodes/gain。
2. 20k 结果：PPO α=.15 **0/300**；PPO α=.25 **200/500**（seed 0/3 全 100/100，seed 1/2/4 全 0/100）；SAC α=.25 20k **300/300**。
3. 20k PPO 失败为 **seed 级双峰**：不刹车（seed4 brake_mean 0）、刹太晚/不够（seed1 final speed .93–2.04；seed2 1.02–3.03）；成功 seeds 的 stop 63.6–63.9/61.2–61.4/58.8–59.0/57.3–57.4/56.6–56.7，与 SAC 接近。
4. 50k 预算检查：PPO α=.25 **380/500**；seed0/2/3 全 100/100，seed1 80/100（仅 2.5 失败），seed4 **仍 0/100 且 brake_mean 0**。预算能修复 seed2、部分修复 seed1，但不能修复 seed4。
5. 结论：同预算/α 下 SAC 仍明显更可靠；50k 只部分修复 PPO 的 seed 双峰，失败既含预算/探索，也含“没进入刹车模式”。brake-required 20k 优先 SAC；若用 PPO 至少 50k，并预期仍有 seed 失败。speed-tracking strong base 仍 PPO α=.15。
6. 下一步：seed4 轨迹诊断、PPO α=.25 50k/100k 补到 10 seeds、α=.3/.4 扫描、课程/示范/刹车偏置初始化；再做 SAC 50k 对照。
7. 更新 `experiments/rl_algorithms/README.md`、`brake_task_sac_mock/README.md`、`brake_task_mock/README.md` 交叉引用、`STATE.md`/`SUMMARY.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未干预。
8. 日志：`experiments/rl_algorithms/brake_task_ppo20k_mock/run_a015.log`、`run_a025.log`、`run_a025_seed34.log`、`run_a025_50k.log`。

## 本轮已完成（Round 148，2026-12-14 续）

1. 新增 `experiments/rl_algorithms/brake_task_brake_prior_mock/`：stop 目标出现后给固定 brake 先验；规则 bias 0/.1/.25/.5/.75 扫描 + PPO α=.25 20k × 5 seeds × bias .25/.50。
2. 规则结果：bias 0/.1 **全 gain 0/20**；bias .25 在 2.5 **0/20**、3.5–7.5 20/20；bias .5 与 .75 **全 gain 20/20**。bias .5 的 stop 61.3/59.0/56.9/55.6/55.0，bias .75 更早（58.8/56.9/55.3/54.3/53.9）。
3. PPO + 先验：bias .25 和 .50 在 20k × 5 seeds 都是 **500/500**（含之前完全不刹车的 seed4）；stop 分别约 59.4/57.4/55.7/54.6/54.1 与 57.2/55.6/54.3/53.6/53.2，reward 高于固定规则，但 brake_mean 更高。
4. 追加 100k 无先验：PPO α=.25 **500/500**，seed4 也恢复；预算曲线 20k/50k/100k = **200/380/500**。
5. 结论：seed4 的 20k/50k 失败是预算/探索问题，不是无能力；加 stop 后刹车先验可在 20k 达到 500/500，比 100k 无先验更省。固定规则本身是强 baseline；brake-required 场景优先“规则/先验 + residual”或 SAC 20k，纯 PPO 无先验约需 100k。
6. 注意：先验触发用的是 mock `progress>=50`，真实 IVFC 要用 target_speed=0/停止线/前车；固定 bias 对 gain 敏感，且未测 jerk/comfort；PPO+bias 停得更早/更重，需补 comfort cost。
7. 更新 `experiments/rl_algorithms/README.md`、`brake_task_ppo20k_mock/README.md`、`brake_task_sac_mock/README.md`、`brake_task_mock/README.md`、`ivfc_adaptation.md`、`STATE.md`/`SUMMARY.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未干预。
8. 日志：`experiments/rl_algorithms/brake_task_brake_prior_mock/run_rule.log`、`run_ppo_b025.log`、`run_ppo_b050.log`；`experiments/rl_algorithms/brake_task_ppo20k_mock/run_a025_100k.log`。

## 本轮已完成（Round 149，2026-12-14 续）

1. 新增 `experiments/rl_algorithms/brake_task_distance_prior_mock/`：stop 后距离/物理刹车先验 `v²/(2d)` + 固定 bias 对照，并记录 max decel / mean `|Δbrake|`。
2. 规则结果：fixed .5/.75 全 100/100；physics t58/60/62（assumed_decel 2.5）全 **100/100**，stop 分别 57.5–58.0 / 59.5–59.7 / 61.5–61.7；physics t60 assumed_decel 5.0 **0/100**（全 overshoot）。
3. 舒适性：fixed .5 max decel **2.20–4.69（mean 3.44）**、mean `|Δbrake|` **0.0048**；physics t60 max decel 3.07–6.49（mean 4.75）、mean `|Δbrake|` 0.0311；physics t62 max decel 2.73–5.62（mean 4.22）、mean `|Δbrake|` 0.0311。**停得准 ≠ 停得舒服；fixed .5 更温和但停车点随 gain 漂移。**
4. PPO + physics t60 / assumed 2.5，20k × 5 seeds：**500/500**；stop 59.6/58.8/57.8/56.8/56.3；max decel 2.71/3.37/4.33/5.22/5.76（高 gain 到 6.37）；mean `|Δbrake|` ~0.011；reward -6.3/-2.7/+2.8/+7.6/+10.2。
5. 结论：距离先验能精确停在目标点，但 PPO 会继续加刹车、停得更早、reward 更高，峰值减速度反而更高；assumed_decel 太乐观（5.0）会全失败，必须保守估计 + brake cap。fixed .5 仍是简单强基线；成功率和舒适性要分开评估。
6. 注意：mock 用 `progress` 代替停止线距离；max decel 由 10 Hz 速度差估计（含 drag），`mean |Δbrake|` 只是 jerk proxy；20 episodes/gain，未接 CARLA。
7. 更新 `experiments/rl_algorithms/README.md`、`brake_task_brake_prior_mock/README.md`、`brake_task_ppo20k_mock/README.md`、`ivfc_adaptation.md`、`STATE.md`/`SUMMARY.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未干预。
8. 日志：`experiments/rl_algorithms/brake_task_distance_prior_mock/run_rule.log`、`run_ppo_phys60.log`。

## 本轮已完成（Round 150，2026-12-14 续）

1. 新增 `experiments/rl_algorithms/brake_task_capped_prior_mock/`：给 physics 距离先验加 brake cap，规则 cap .30/.35/.40/.50 + fixed .5，PPO+cap .40 20k × 5 seeds。
2. 规则：cap .30 在 gain 2.5 **80/100**（欠刹）；cap .35/.40/.50 全 **100/100**；cap .40 stop 59.5–63.0、max decel 1.95–3.94、mean `|Δbrake|` .0181；fixed .5 仍 100/100、max decel 2.20–4.69、mean `|Δbrake|` .0048。
3. PPO + physics t60 / assumed 2.5 / cap .40，20k × 5 seeds：**500/500**；stop 61.0/59.3/58.0/57.0/56.4；max decel 1.86/2.26/2.85/3.45/3.84；mean `|Δbrake|` .0045–.0061；reward -13.9/-5.3/+1.0/+6.3/+9.2。
4. 对比 uncapped PPO：同样 500/500，但 max decel 6.37、mean `|Δbrake|` .011，reward 更高（-6.3..10.2）。**cap 明显降低峰值减速度/brake 变化，代价是 reward 降低（停得更晚/更柔和）。**
5. 结论：brake cap 是有效且简单的舒适性约束；cap .40 是成功率/舒适性折中，cap .30 会欠刹；固定 .5 仍是简单强基线。需要自适应 cap + peak decel/jerk/stop-window cost，不能只看 success。
6. 注意：cap 是命令上限，不是物理 decel 约束；cap=.40 是看规则结果后选的；low gain stop 63.0/61.0 仍接近 65 m；20 episodes/gain、5 seeds、未接 CARLA。
7. 更新 `experiments/rl_algorithms/README.md`、`brake_task_distance_prior_mock/README.md`、`STATE.md`/`SUMMARY.md`、`ivfc_adaptation.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未干预。
8. 日志：`experiments/rl_algorithms/brake_task_capped_prior_mock/run_rule.log`、`run_ppo_cap040.log`。

## 本轮已完成（Round 151，2026-12-14 续）

1. 新增 `experiments/rl_algorithms/brake_task_adaptive_prior_mock/`：从 `Δspeed/brake` 在线估有效增益，做 adaptive distance prior；规则-only，含 fixed .5、adaptive init 2.5/4.0/6.0、cap .40/.50、adaptive_raw、oracle true-gain、以及 stop intent 后切 throttle 的诊断。
2. 不切 throttle：adaptive 全部 **100/100**，init 4.0/cap .50 stop 60.5–62.1、max decel 2.05–3.20、mean `|Δbrake|` .0154–.0214、reward -18.5..-10.9；init 6.0/cap .50 max decel **2.03–2.48**；fixed .5 仍 100/100（max 2.20–4.69）。
3. 不切 throttle 时 `g_hat` 最终均值仅 1.77/2.05/2.41/2.76/2.89（真实 2.5/3.5/5/6.5/7.5），被压缩；true-gain oracle 反而失败（扣 drag 全 0/100，raw 仅 2.5 成功）。
4. 诊断：base throttle 在 `speed<1.8` 时仍 >0（`0.45-0.25v`），env 互斥 `throttle>=brake → brake=0`；高 gain 下 true-gain 距离律的 brake 命令太小，被低速 throttle 压过，车越过 65 m。fixed .5 稳定是因为 .5 始终大于 creep，不是 gain 估计更好。
5. stop intent 后切 throttle：oracle true-gain **100/100**、stop 60.1–61.4、max decel **2.19–2.22**、mean `|Δbrake|` .0035–.0075；oracle_raw 100/100、max decel 2.20–3.13；adaptive_raw 100/100、`g_hat` 恢复到 **2.70/3.67/5.39/7.22/8.47**。
6. 结论：**stop intent 下必须 throttle=0/brake priority**；切 throttle 后简单 true-gain 距离先验就 100% 且最温和。不切 throttle 时 adaptive 也能 100%，但 `g_hat` 是反馈缩放，不是物理辨识。fixed .5 仍是简单强基线；需要 PPO+adaptive+cut、RLS/显式纵向模型、comfort cost 和真实触发。
7. 注意：rule-only、未训 PPO；throttle cut 在 wrapper 实现，真实 ECU/控制器是否允许需验证；20 episodes/gain、未接 CARLA。
8. 更新 `experiments/rl_algorithms/README.md`、`STATE.md`/`SUMMARY.md`、`ivfc_adaptation.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未干预。
9. 日志：`experiments/rl_algorithms/brake_task_adaptive_prior_mock/run_rule_raw.log`、`experiments/rl_algorithms/brake_task_adaptive_prior_mock/run_cut.log`。

## 本轮已完成（Round 152，2026-12-14 续）

1. 在 `brake_task_adaptive_prior_mock/` 加 PPO 20k × 5 seeds 消融：`no prior + cut` 与 `adaptive init 4.0 + cut`，完成“cut 单独是否够”的关键对照。
2. no prior + cut：**380/500**；逐 gain 2.5 **0/100**、3.5 80/100、5/6.5/7.5 100/100；max decel 1.09–2.56；reward -43.1..-3.0。cut 修掉低速 throttle 互斥，但低 gain 仍学不到足够刹车。
3. adaptive + cut：**500/500**；max decel 1.78–3.13；stop 59.9–61.0；reward -14.7..-9.3；`g_hat` 2.23/3.09/4.52/6.08/7.16，接近真实 2.5–7.5。
4. 对照：no cut/no prior 200/500（Round 147）；no cut/cap .40 500/500、max decel 1.83–3.90（Round 150）。cut+adaptive 更温和（3.13 vs 3.90），但 reward 更低。
5. 结论：**cut 和 prior 缺一不可**——cut 修低速 throttle 互斥，prior 修低 gain 制动量。PPO+adaptive+cut 是本 mock 目前最稳的 20k 方案；fixed .5 仍是简单强基线。
6. 注意：PPO 20k × 5 seeds、20 episodes/gain；throttle cut 在 base action 上实现，PPO residual 仍可能加 throttle，真实实现要在最终动作做 throttle=0/brake priority；未接 CARLA。
7. 更新 `experiments/rl_algorithms/README.md`、`brake_task_adaptive_prior_mock/README.md`、`STATE.md`/`SUMMARY.md`、`ivfc_adaptation.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未干预。
8. 日志：`experiments/rl_algorithms/brake_task_adaptive_prior_mock/run_ppo_none_cut.log`、`run_ppo_adapt_cut.log`。

## 本轮已完成（Round 153，2026-12-14 续）

1. PPO+adaptive+cut（init 4.0 / cap .50，20k）扩到 **10 seeds**：**1000/1000**；每个 gain 200/200；stop 59.7–61.0、max decel 1.77–3.13、reward -14.6..-8.0；`g_hat` 2.23/3.10/4.53/6.04/7.07；wall 90.4 s。5-seed 500/500 已复现。
2. 新增 stop 触发延迟 sweep（规则；fixed .5 与 adaptive cap .50，均 cut）：延迟 0/2/5 步都 **100/100**；10 步整体 **60/100**（2.5/3.5 全 0/20，5/6.5/7.5 全 20/20）；15 步 adaptive 7/100、fixed 20/100；20 步全 0/100。
3. 延迟 5 步时 fixed stop 58.3–64.5、adaptive 60.0–64.7；延迟 10 步低 gain 先失败，说明低 gain 对触发延迟最敏感。fixed .5 与 adaptive 的延迟曲线几乎一样——**延迟是触发/控制器层问题，不是先验算法差异**。
4. 结论：PPO+adaptive+cut 20k 在 10 seeds 上稳定 100%；但 stop 触发预算约 **0.5 s（5 步 @10Hz）**，1.0 s 仅高 gain 能救，1.5 s 几乎全失败。需要停止线/前车距离/决策 token 提前触发，而不是等 target=0。
5. 注意：延迟 sweep 是 rule-only；延迟是“目标/先验整体推迟”，不是 perception 噪声；10 Hz/15 m 窗口是 mock 设定，真实 CARLA 要重测；未接 CARLA。
6. 更新 `experiments/rl_algorithms/README.md`、`brake_task_adaptive_prior_mock/README.md`、`STATE.md`/`SUMMARY.md`、`ivfc_adaptation.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未干预。
7. 日志：`experiments/rl_algorithms/brake_task_adaptive_prior_mock/run_ppo_adapt_cut_10seed.log`、`run_delay.log`。

## 本轮已完成（Round 154，2026-12-14 续）

1. 新增 delay-aware PPO 对照（`brake_task_adaptive_prior_mock/`）：立即触发训练（delay_max=0）vs 训练时随机 0–10 步延迟（delay_max=10），各 5 seeds；评估 0/2/5/10 步。
2. 立即触发训练：eval 0/2/5 步都 **500/500**；10 步 **382/500**（76.4%），逐 gain 2.5 **2/100**、3.5 80/100、5/6.5/7.5 100/100；delay 10 stop 62.8、max decel 2.10–4.68。
3. delay-aware 训练：eval 0/2/5 步仍 **500/500**；10 步 **405/500**（81.0%），逐 gain 2.5 **25/100**、3.5 80/100、5/6.5/7.5 100/100；比立即触发 +23/500，主要来自低 gain 2.5 的 2→25/100。
4. 结论：训练时随机延迟**不损害** ≤5 步（仍 100%），但对 1.0 s 延迟只小幅改善；gain 2.5 仍 75/100 失败，3.5 仍 80/100。**delay-aware 训练不能创造停车距离**：1.0 s 在 6 m/s 多走约 6 m，低 gain 剩余 ~9 m 物理上停不住；必须提前 0.5–1 s 触发、降速或增大制动能力。
5. 注意：5 seeds/20 episodes；delay_max 只 0–10 步；未测 15/20 训练；未接 CARLA。
6. 更新 `experiments/rl_algorithms/README.md`、`brake_task_adaptive_prior_mock/README.md`、`STATE.md`/`SUMMARY.md`、`ivfc_adaptation.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未干预。
7. 日志：`experiments/rl_algorithms/brake_task_adaptive_prior_mock/run_ppo_delay0_eval.log`、`run_ppo_delay10_eval.log`。

## 本轮已完成（Round 155，2026-12-14 续）

1. 新增 early trigger sweep（规则；adaptive cap .50 与 fixed .5，均 cut）：提前 0/3/6 m（6 m/s 下约 0/0.5/1.0 s）× stop 延迟 0/10 步。
2. adaptive：early0 delay0 100/100、delay10 **60/100**；early3 delay0 100/100、delay10 **92/100**（gain 2.5 12/20）；early6 delay0 **100/100**（max decel 1.35–1.68、stop 59.9）、delay10 **100/100**（max 2.08–3.45、stop 60.0–62.2）。
3. fixed .5：early0 delay0 100、delay10 60/100；early3 delay0 100、delay10 97/100；early6 delay0 **60/100**（6.5/7.5 高 gain 从 44 m 就固定刹车，停在 50 m 前）、delay10 100/100（延迟把停车点推回窗口）。
4. 结论：**提前 6 m（约 1 s）+ distance-target prior 可以完全补偿 1.0 s 延迟**，且无延迟时更温和（max 1.35–1.68）。early 3 m 不够；fixed bias + early margin 对延迟/速度很脆，必须按 `v×latency` 动态提前，而不是固定 bias/固定米数。
5. 这比 delay-aware 训练更有效：delay-aware 10 步只有 405/500，early6 adaptive 是 100/100；触发层提前是主要修复。
6. 注意：rule-only、20 episodes/gain；6 m 是按 6 m/s/1 s 选；未测 PPO+early、误触发、CARLA；throttle cut 仍在 wrapper 实现。
7. 更新 `experiments/rl_algorithms/README.md`、`brake_task_adaptive_prior_mock/README.md`、`STATE.md`/`SUMMARY.md`、`ivfc_adaptation.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未干预。
8. 日志：`experiments/rl_algorithms/brake_task_adaptive_prior_mock/run_early.log`。

## 本轮已完成（Round 156，2026-12-14 续）

1. PPO + early 6 m + adaptive/cut（20k × 5 seeds）：评估 delay 0/10 步，**两个延迟都 1000/1000**；每个 gain 100/100。
2. delay 0：stop 58.7、max decel **1.08–2.72（mean 1.46）**、mean `|Δbrake|` .0027、reward -4.0；delay 10：stop 59.9、max decel **1.69–3.32（mean 2.28）**、mean `|Δbrake|` .0048、reward -8.9；`g_hat` 4.69/4.53。
3. 对比：无 early PPO delay10 382/500、delay-aware 405/500；PPO+early6 把 1.0 s 延迟补到 1000/1000。max decel 比无 early PPO（1.77–3.13）更低，reward 更好（-4.0/-8.9 vs -10..-14）。
4. 结论：**early trigger 在 learned policy 上同样成立**；PPO+adaptive+cut+early6 是本 mock 目前最好的 20k 组合。fixed .50 + early6 仍很脆（无延迟停 <50 m），必须用 distance-target prior；early margin 应按 `v×latency` 动态化。
5. 注意：5 seeds/20 episodes；early 6 m 固定；未测 10 seeds、速度 4/8 m/s、延迟 0.5/1.5 s、误触发、CARLA。
6. 更新 `experiments/rl_algorithms/README.md`、`brake_task_adaptive_prior_mock/README.md`、`STATE.md`/`SUMMARY.md`、`ivfc_adaptation.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未干预。
7. 日志：`experiments/rl_algorithms/brake_task_adaptive_prior_mock/run_ppo_early6.log`。

## 本轮已完成（Round 157，2026-12-14 续）

1. PPO+early6（adaptive/cut，20k）扩到 **10 seeds**：delay 0/10 都 **2000/2000**；delay0 stop 58.5、max decel 1.08–2.72、reward -2.5；delay10 stop 60.0、max 1.69–3.41、reward -8.5；mean `|Δbrake|` .0027/.0050；wall 97.5 s。
2. 新增速度 × early × delay sweep（adaptive cap .50，cut）：speed4 全部 100；speed6 none delay10 60/100、fixed6/dynamic 100；speed8 none 80/59/0（delay0/5/10）、fixed6 100/97/60、dynamic 80/80/80。
3. speed8 唯一失败是 gain 2.5（0/20），**无延迟也失败**；说明不是触发时机，而是 cap .50 制动力不足。fixed6 用固定 .5 brake，delay0/5 能到 100/97，但 delay10 仍 60/100。
4. speed8 cap 扫描：cap .5 early8 delay10 80/100；cap .6 early8 delay10 91/100；**cap .7 early8 delay0/10 都 100/100**；cap .7 early0 delay10 仅 18/100。**必须同时提高 cap + early8**。
5. 结论：**没有单一 early margin/cap 覆盖 4–8 m/s**。4/6 m/s cap .50/early6 够；8 m/s 低 gain 需要 cap 约 .70 + early8（约 1 s）。`v×latency` 只解决时机，不解决制动力；真实需速度/增益相关 cap。
6. 注意：速度 sweep 是规则-only、20 episodes/gain；cap .70 可能在其他速度过刹；PPO 只测 6 m/s/early6；未接 CARLA。
7. 更新 `experiments/rl_algorithms/README.md`、`brake_task_adaptive_prior_mock/README.md`、`STATE.md`/`SUMMARY.md`、`ivfc_adaptation.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未干预。
8. 日志：`experiments/rl_algorithms/brake_task_adaptive_prior_mock/run_ppo_early6_10seed.log`、`run_speed.log`、`run_speed_cap.log`。

## 本轮已完成（Round 158，2026-12-14 续）

1. 新增速度自适应规则：`cap=.50 (4/6 m/s) / .70 (8 m/s)`，`early=max(6, v×latency)`，adaptive distance prior + cut。4/6/8 m/s × delay 0/5/10 全部 **900/900**。
2. max decel：4 m/s 0.74–1.37；6 m/s 1.35–3.45；8 m/s 2.16–4.93（delay10 early8）。速度相关 cap + early 规则可以覆盖 4–8 m/s/0–1.0 s。
3. PPO 8 m/s + cap .70 + early8（20k × 5 seeds）：**993/1000**；delay0 **500/500**、delay10 **493/500**（唯一失败 gain2.5 93/100，seed0 7/20 失败）；max decel 1.92–2.96 / 2.83–5.29；reward -13.0/-20.7；wall 45.5 s。
4. 对比：规则 speed-adapt 8 m/s delay10 100/100；PPO 99.3%、max decel 更高（5.29 vs 4.93）、reward 更低。8 m/s + 1.0 s 延迟是当前边界；PPO 需 cap .75/early9 或规则 fallback 才稳。
5. 结论：**速度相关 cap + early=max(6,v×latency) 是当前最稳的规则**；PPO 在 6 m/s 已 10 seeds 2000/2000，但 8 m/s/低 gain/1 s 延迟仍差 7/500。不能用一个固定 cap/early 覆盖 4–8 m/s。
6. 注意：速度 sweep/自适应规则是规则-only、20 episodes/gain；PPO 8 m/s 5 seeds；8 m/s max decel 到 5.29，舒适性未加 cost；未接 CARLA。
7. 更新 `experiments/rl_algorithms/README.md`、`brake_task_adaptive_prior_mock/README.md`、`STATE.md`/`SUMMARY.md`、`ivfc_adaptation.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未干预。
8. 日志：`experiments/rl_algorithms/brake_task_adaptive_prior_mock/run_speed_adapt.log`、`run_ppo_speed8.log`。

## 本轮已完成（Round 159，2026-12-14 续）

1. PPO 8 m/s + cap **.75** + early **9 m**（20k × 5 seeds）：delay 0/10 都 **500/500**，合计 **1000/1000**；每个 gain 100/100。
2. delay0：stop 59.2、max decel 1.73–3.00（mean 2.11）、mean `|Δbrake|` .0060、reward -11.6；delay10：stop 60.6、max 2.72–5.08（mean 3.71）、mean `|Δbrake|` .0106、reward -16.4；`g_hat` 4.72/4.52；wall 56.1 s。
3. 对比上轮 cap .70/early8：993/1000、delay10 493/500、max 5.29、reward -20.7。**cap .75/early9 不仅补上 7/500，max decel 还略低（5.08 vs 5.29），reward 更高。**
4. 对比规则 speed-adapt 8 m/s cap .70/early8：规则 100/100、max 4.93；PPO .75/9 100/100、max 5.08，略硬但 reward 更高。8 m/s 低 gain 1 s 延迟缺口已补。
5. 注意：PPO 8 m/s 仍 5 seeds/20 episodes；max decel 5.08 较高，舒适性未加 cost；未测 10/12 m/s、1.5 s 延迟、误触发、CARLA。
6. 更新 `experiments/rl_algorithms/README.md`、`brake_task_adaptive_prior_mock/README.md`、`STATE.md`/`SUMMARY.md`、`ivfc_adaptation.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未干预。
7. 日志：`experiments/rl_algorithms/brake_task_adaptive_prior_mock/run_ppo_speed8_cap075.log`。

## 本轮已完成（Round 160，2026-12-14 续）

1. 在 PPO 8 m/s + cap .75 + early9 上加 squared decel penalty：`reward -= λ·max(0, decel-3.0)²`，λ=0.5/2.0，各 5 seeds；评估 delay 0/10。
2. 结果：λ=0.5/2.0 与 λ=0 的 success（1000/1000）、stop（59.2/60.6）、max decel（1.73–3.00 / 2.72–5.08）、mean `|Δbrake|`（.0060/.0106）、`g_hat`（4.72/4.52）**逐位相同**；只有 eval reward 被 penalty 拉低（delay10 -16.4→-17.7/-21.5）。
3. 结论：**naive scalar decel penalty 没有改变策略**，只降低 reported reward。max decel 是短暂峰值，prior/cap 主导制动，PPO residual 很小；或 penalty 尺度/advantage 不够。不能据此说舒适性不可优化，但 scalar reward penalty 不是有效路径。
4. 下一步舒适性应用硬 decel 约束/Lagrangian/cost critic、动作平滑或 stop-window；不要只加 penalty。8 m/s max decel 仍 5.08，舒适性风险仍在。
5. 注意：只测 threshold 3.0、λ=0.5/2.0、squared excess、5 seeds；未测 10 seeds、其他 threshold/λ、CARLA。
6. 更新 `experiments/rl_algorithms/README.md`、`brake_task_adaptive_prior_mock/README.md`、`STATE.md`/`SUMMARY.md`、`ivfc_adaptation.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未干预。
7. 日志：`experiments/rl_algorithms/brake_task_adaptive_prior_mock/run_ppo_speed8_comfort05.log`、`run_ppo_speed8_comfort20.log`。

## 本轮已完成（Round 161，2026-12-14 续）

1. 新增 8 m/s 舒适性 Pareto（规则 adaptive/cut）：cap .50–.70 × early 8/10/12 × delay 0/10。**early12（1.5 s）让 cap .50–.70 在 delay0/10 都 100/100**；cap .60/early12 delay0 max 1.54–1.83、delay10 max 2.44–3.57、stop 60.0–61.8。cap .60/early8 delay10 只有 91，cap .50/early8 80。
2. PPO 8 m/s + cap .60 + early12（20k × 5 seeds）：**1000/1000**；delay0 stop 58.2、max 1.48–3.08、reward -11.3；delay10 stop 60.4、max 2.29–4.16、reward -17.8；mean `|Δbrake|` .0046/.0077；`g_hat` 4.72/4.55；wall 45.6 s。
3. 对比 cap .75/early9 PPO：success 都 1000/1000；delay10 max 5.08→4.16、delay0 max 3.00→3.08（均值 2.03 vs 2.11）；delay10 reward -16.4→-17.8。**硬参数（更早触发 + 较低 cap）比 scalar decel penalty 有效**，峰值明显下降。
4. 结论：8 m/s 舒适性可用 cap .60/early12 达到 100% + max 4.16；4/6 m/s 仍 cap .50/early6；early12 是 8 m/s 专用，不能直接套低速。8 m/s max decel 仍高于 4/6 m/s。
5. 注意：PPO 8 m/s 5 seeds/20 episodes；Pareto 规则-only；未测 10 seeds、10/12 m/s、1.5 s 延迟、误触发、CARLA。
6. 更新 `experiments/rl_algorithms/README.md`、`brake_task_adaptive_prior_mock/README.md`、`STATE.md`/`SUMMARY.md`、`ivfc_adaptation.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未干预。
7. 日志：`experiments/rl_algorithms/brake_task_adaptive_prior_mock/run_speed8_pareto.log`、`run_ppo_speed8_cap060_early12.log`。

## 本轮已完成（Round 162，2026-12-15）

1. 新增速度自适应 v2（规则 adaptive/cut）：`cap=.50 (4/6 m/s) / .60 (8 m/s)`，`early=6 (4/6) / 12 (8)`。4/6/8 × delay0/5/10 全 **900/900**。
2. max decel：4 m/s 0.74–1.37；6 m/s 1.35–3.45；8 m/s **1.54–3.57**（v1 的 8 m/s delay10 是 4.93）。early12/cap .60 明显改善 8 m/s 舒适性。
3. PPO 8 m/s cap .60/early12 扩到 **10 seeds**：delay0/10 都 **1000/1000**，合计 **2000/2000**；delay0 stop 58.9、max 1.48–3.08（mean 1.96）、reward -13.8；delay10 stop 60.5、max 2.29–4.68（mean 3.11）、reward -18.4；mean `|Δbrake|` .0048/.0082；`g_hat` 4.62/4.46；wall 101.8 s。
4. 5-seed delay10 max 4.16 → 10-seed 4.68，seed 方差明显；仍低于 cap .75/early9 的 5.08，但规则 v2 是 3.57，规则仍更温和/更稳。
5. 结论：**速度自适应 v2 是 4–8 m/s 当前最稳规则**；PPO 10 seeds 成功率稳定 100%，但 8 m/s delay10 max decel 4.68，规则 v2 可作舒适 fallback。early12 是 8 m/s 专用。
6. 注意：规则 v2 是 20 episodes/gain、规则-only；PPO 8 m/s 10 seeds/20 episodes；未测 10/12 m/s、1.5 s 延迟、误触发、CARLA。
7. 更新 `experiments/rl_algorithms/README.md`、`brake_task_adaptive_prior_mock/README.md`、`STATE.md`/`SUMMARY.md`、`ivfc_adaptation.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未干预。
8. 日志：`experiments/rl_algorithms/brake_task_adaptive_prior_mock/run_speed_adapt2.log`、`run_ppo_speed8_cap060_early12_10seed.log`。

## 本轮已完成（Round 163，2026-12-15 续）

1. 新增运行包络 sweep（规则 adaptive/cut）：10/12 m/s，caps .70–1.0，early = speed×{1.0,1.5}，delay 0/10；以及 8 m/s cap .60 × early12/18 × delay0/10/15/20。
2. 10 m/s：无延迟全 100；delay10 用 early1.0 只有 78–94/100，用 **early15 全 100**，max 3.46–4.86。12 m/s：无延迟全 100；delay10 early12 只有 60–76，**early18 + cap .90/1.0 才 100**，max 3.67–5.04；cap .70/.80 为 80/92。
3. 8 m/s：early12 delay15 **87/100**、delay20 **60/100**；**early18 delay0/10/15/20 都 100/100**，delay20 max 2.57–4.50。
4. 结论：**延迟预算不是固定 0.5 s，而取决于预览距离**。early6/低预览时 0.5 s；early18（2.25 s）可覆盖 2.0 s 延迟；10/12 m/s 需要更大 early/cap，12 m/s + 1 s 延迟是当前边界（cap .90/1.0、early18）。
5. 代价：早期预览需要停止线/前车/决策 token 提前 15–18 m 可见；12 m/s max decel 5.04、10 m/s 4.86，舒适性仍高；真实 CARLA 需重测。
6. 注意：包络 sweep 是规则-only、20 episodes/gain；未测 14/16 m/s、感知噪声、误触发、CARLA。
7. 更新 `experiments/rl_algorithms/README.md`、`brake_task_adaptive_prior_mock/README.md`、`STATE.md`/`SUMMARY.md`、`ivfc_adaptation.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未干预。
8. 日志：`experiments/rl_algorithms/brake_task_adaptive_prior_mock/run_envelope.log`。

## 本轮已完成（Round 164，2026-12-15 续）

1. 新增 **FQL（Flow Q-Learning）** survey：Park/Li/Levine，ICML 2025，arXiv:2502.02538；官方代码 `seohongpark/fql`（JAX，MIT）。
2. 方法：BC flow policy 只做 flow matching；one-step policy 蒸馏自 flow（Euler target detach）+ 最大化 Q；actor loss `L_flow + alpha*L_distill - Q`；部署 one-step，无 BPTT/迭代推理；distill 是 2-Wasserstein 行为正则上界。
3. 新增 `experiments/rl_algorithms/fql_loss_smoke/`：PyTorch 随机 tensor（10/3，batch256，200 updates，flow_steps=10）；不是官方 JAX 代码、不是性能评估。结果 finite；distill .534→.00621，Q mean -.010→.803，critic .00986→.2597；0.73 s。
4. 论文证据：73 OGBench/D4RL 任务，多数 best/near-best；8 seeds state/4 pixel；alpha 需按环境调（官方建议 normalize_q_loss 后从 0.03–10 搜）；可 offline-to-online。
5. IVFC：FQL 作 **P2/P3** 离线候选；潜在优点是多峰 residual + one-step 10Hz；阻塞是 r16 无可靠 reward/cost、官方 JAX/OGBench、d3rlpy 无 FQL、无 CARLA。第一版仍 IQL/CQL/Cal-QL/ReBRAC。
6. 注意：FQL 不是纯 BC；没有 reward/transitions 不能训；本 smoke 只验证 loss 结构，不能说明优于 IQL/CQL/ReBRAC。
7. 更新 `notes/rl_algorithms/fql_survey.md`、`offline_rl_survey.md`、`papers/rl_algorithms/INDEX.md`、`experiments/rl_algorithms/README.md`、`STATE.md`/`SUMMARY.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未干预。
8. 日志：`experiments/rl_algorithms/fql_loss_smoke/run.log`。

## 本轮已完成（Round 165，2026-12-15 续）

1. 新增 `experiments/rl_algorithms/fql_multimodal_smoke/`：合成 10 维状态/3 维动作 contextual bandit；数据 50% good mode / 50% bad mode，奖励只奖励靠近 good mode；3 seeds，2,000 steps，flow_steps=10。
2. 结果（3 seeds mean）：BC flow good-mode **0.496**、MSE good .978；FQL alpha=1 约 **0.501/0.507**、Q Spearman ~.01/.14；FQL alpha=10 500 步 **0.730**、MSE .601、Q Spearman **.909**；1000 步 .708/.538；2000 步 **0.607/.191**。
3. alpha=10 的 Q 值从 ~0.75 漂到 13.8，critic 追 OOD Q；alpha=1 更严重（训练 q 141→5597），几乎不 shift。**早停/Q 约束必要**。
4. 结论：FQL 的 one-step Q 抽取在 toy 多峰数据上有效（alpha=10 + 500 步），但 alpha 关键、Q 会漂移/爆炸；不是 r16/CARLA 结果，不能外推真实离线效果。
5. **目录迁移记录**：`rl_research` 现在位于 `/home/husky/IdeaProjects/ivfc2026/research/rl_research`；venvs 在 `/home/husky/IdeaProjects/ivfc2026_data/envs/rl_research_envs/`。旧文档里的 `Open_Docker/rl_research`/`envs/rl_smoke` 路径是迁移前路径。
6. 注意：PyTorch 复现非官方 JAX；bandit reward 对 bad action 很负，OOD Q 外推是 Q 爆炸主因之一；3 seeds/单一几何，未接 CARLA。
7. 更新 `notes/rl_algorithms/fql_survey.md`、`offline_rl_survey.md`、`experiments/rl_algorithms/README.md`、`STATE.md`/`SUMMARY.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未干预。
8. 日志：`experiments/rl_algorithms/fql_multimodal_smoke/run.log`。

## 本轮已完成（Round 166，2026-12-15 续）

1. 新增 **Q-chunking（Reinforcement Learning with Action Chunking）** survey：Qiyang Li/Zhiyuan Zhou/Sergey Levine，NeurIPS 2025，arXiv:2507.07969（v4 2026-05-11）；官方 `ColinQiyangLi/qc`（MIT，JAX/Flax，基于 FQL 基础设施；本线未安装运行）。
2. 方法：RL 直接跑在 h 步动作块空间：策略 π(a_{t:t+h}|s_t) 一次输出并开环执行 chunk；critic Q(s_t, a_{t:t+h}) 吃整个 chunk；chunk TD 目标 = Σγ^t' r + γ^h Q_target(s_{t+h}, next chunk)，相比 n-step return 无 off-policy 偏差且同样 h 步回传；行为约束：QC 用 flow 行为策略 + best-of-N 采样（KL 上界 logN−(N−1)/N），QC-FQL 用 FQL 的 flow + one-step 蒸馏 + Q 于 chunk 空间（α 比 h=1 大很多）；Gaussian chunk 策略失败。
3. 论文证据：OGBench 5 域 ×5 任务 + robomimic 3 任务；offline 1M + online 1M steps；总体 offline→online 成功：QC 52→86、QC-FQL 38→86、FQL 37→58、FQL-n 27→57、IFQL 36→47、ReBRAC 14→50、IQL 0→12；h 消融 {1,5,10,25,50} 到 h=10 最好、h=25 下降、h=50 失败；默认 h=5、K=2 critics、UTD=5 对 QC 无提升；QC online 约贵 50%，offline best-of-N 慢。
4. 本地 **FQL normalize_q_loss smoke**（`experiments/rl_algorithms/fql_qnorm_smoke/`）：同多峰 bandit，3 seeds，2,000 steps；官方 `lam=stop_gradient(1/|q.mean|)`、`q_loss=lam*(-q.mean())`。alpha=10 baseline 500 .732/.911→2000 .607/.191（Q 14–73）；alpha=10 + qnorm 1000 .703/.716、1500 .721/.869、2000 .657/.761（Q ~1–2，MSE .616 vs 1.524），但早期 500 仅 .520/.270；alpha=1 + qnorm 2000 .596/.480、Q 仍涨到 11–35。
5. 结论：normalize_q_loss 能防 Q 爆炸/保持 Q ranking，但不是免费午餐（早期慢、峰值约 1500 步，仍需早停/checkpoint）；alpha 仍关键，alpha=1 不够。仍只是 toy bandit，不是 r16/CARLA。
6. Q-chunking 对 IVFC：**P2/P3 offline-to-online 研究候选**，不是第一版；与之前 BC chunk head（first-action MSE 变差、per-step 最好）不是同一问题（Q-chunking 主打 chunk critic/h 步 TD 价值回传 + 时间一致探索）。阻塞：r16 无 reward/transitions；h=5@10Hz=0.5s 开环与 stop ≤0.5s 约束/per-step shield 冲突；无 cost 约束；官方 JAX+OGBench/robomimic；d3rlpy/CORL 无实现。
7. 更新 `notes/rl_algorithms/q_chunking_survey.md`、`fql_survey.md`、`offline_rl_survey.md`、`papers/rl_algorithms/INDEX.md`、`experiments/rl_algorithms/README.md`、`STATE.md`/`SUMMARY.md`；未接 CARLA、未占 GPU（主闭环仍在跑）、未改主项目；主闭环未干预。
8. 日志：`experiments/rl_algorithms/fql_qnorm_smoke/run.log`。

## 本轮已完成（Round 167，2026-12-15 续）

1. 新增 **Decoupled Q-Chunking（DQC）** survey：Qiyang Li/Seohong Park/Sergey Levine，arXiv:2512.10926（v1 2025-12-11，v2 2025-12-12，76 页；截至本轮为 arXiv preprint），官方 `ColinQiyangLi/dqc`（MIT，JAX/Flax，基于 Q-chunking/FQL 基础设施；本线只读未运行）。
2. 方法：解耦 critic chunk h（如 25）与 policy chunk ha（1/5）——chunk critic `Q_φ(s, a_{t:t+h})` 用长 chunk TD（V 值 + BCE/clip）；partial critic `Q^P(s, a_{t:t+ha})` 用 expectile 隐式最大化蒸馏自 chunk critic（近似补全最优长 chunk 的价值）；value `V(s)` 用 quantile 隐式 backup 从 target partial critic 学；behavior flow 只在短 chunk 上做 BC；策略抽取为从 flow 采 N=32 个短 chunk、取 `Q^P` 最大的（best-of-N），**无 Q 梯度 actor**。
3. 理论：提出 OLC（open-loop consistency）与 BOV（bounded optimality variability）。QC 在 OLC 下 near-optimal，不满足 OLC 可任意差；closed-loop QC 最坏退化 1/(1-γ)；BOV 下 DQC 的 closed-loop 策略 near-optimal 且误差与 OLC 的 ε 无关；界 tight（局部/全局条件必要）。
4. 论文结果：6 个最难 OGBench goal-conditioned 长时程任务，10 seeds，95% CI。DQC：cube-triple 98、cube-quadruple 92、cube-octuple 34、humanoidmaze-giant 92、puzzle-4x5 96、puzzle-4x6 83；对照 SHARSA 83/64/34/19/1/64、NS 93/27/9/95/93/91、QC 20/35/0/48/20/28、DQC-naïve 27/40/3/80/33/33。**蒸馏 partial critic 关键**（DQC 92 vs DQC-naïve 27 on cube-quadruple）；ha 要按环境调（cube 任务 ha=5，humanoidmaze/puzzle-4x6 ha=1 更好）；官方 batch 4096、hidden 1024×4、1M steps、N=32、κ_d=.8、κ_b=.93。
5. 本地 **DQC loss smoke**（`experiments/rl_algorithms/dqc_loss_smoke/`）：PyTorch 随机 tensor（10/3，h=10 长 chunk 30 维、ha=2 短 chunk 6 维，batch 256，200 updates），MDP 简化版四 loss：chunk critic BCE、partial critic expectile 蒸馏、value quantile 隐式 backup、短 chunk flow BC；全部 finite；distill .539→.336、value .0138→.00091、flow 1.469→1.255、chunk .693；q_chunk/q_act/v ~.48–.50；0.50 s。**不是官方 JAX/FLAX，不是 OGBench/性能**。
6. IVFC：DQC 比 Q-chunking 更贴合“per-step 反应性/shield + 长 horizon 价值回传”的冲突（ha=1/2 策略 + h=5–25 critic），且可用 OLC/BOV 审视专家/控制器数据的 open-loop 一致性；但仍是 **P2/P3**：r16 无可靠 reward/transitions/cost、goal/relabeling 需重定义、论文用 100M–1B 数据/1M steps、假设未必满足、benchmark 是长时程操作/人形迷宫不是驾驶、无 cost/shield、官方 JAX。
7. 更新 `notes/rl_algorithms/decoupled_q_chunking_survey.md`、`q_chunking_survey.md`、`fql_survey.md`、`offline_rl_survey.md`、`papers/rl_algorithms/INDEX.md`、`experiments/rl_algorithms/README.md`、`STATE.md`/`SUMMARY.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未干预。
8. 日志：`experiments/rl_algorithms/dqc_loss_smoke/run.log`。

## 本轮已完成（Round 168，2026-12-15 续）

1. 新增 **IRL / 奖励学习 survey**（`notes/rl_algorithms/inverse_rl_reward_learning_survey.md`）：MaxEnt IRL（Ziebart 2008）、AIRL（ICLR 2018，arXiv:1710.11248）、**IQ-Learn**（NeurIPS 2021 Spotlight，arXiv:2106.12142v4）、**LS-IQ**（arXiv:2303.00599，2023）与相邻 preference-based RL。动机：r16 缺可靠 reward/cost 标签，评估能否从专家轨迹反推 reward 代理。
2. IQ-Learn：单软 Q 隐式表示 reward 和 policy（`V*=logsumexp Q`，`r=Q-γV(s')`），非对抗；offline χ² 目标 Eq.12 `min -E[Q-V(s)] + 1/(4α)E[(Q-γV(s'))²]`（论文指出等价 zero-reward CQL）；官方 `Div99/IQ-Learn`（现 `Div-Infinity/IQ-Learn`）为 **research-only license + Stanford 专利声明**，不能直接复制进产品。论文：单专家轨迹 MuJoCo 接近专家（Hopper 3546 vs 3533、Humanoid 5227 vs 5313）；Atari 20 demos 3–7×；Hopper reward Pearson .99；局限是 reward 依赖 dynamics、专家错误会传播。
3. LS-IQ：平方范数隐式 reward 正则 = policy+expert 混合分布下的平方 Bellman error + 有界 χ²；修正 absorbing states；逆动力学模型可从 observation-only 数据学 reward（理论上对应 r16 无原始动作的问题）；官方 `robfiras/ls-iq`（MIT，2024）。
4. 新增 `experiments/rl_algorithms/iqlearn_gridworld_smoke/`：5×5 tabular GridWorld（25×4，goal 右下，r=1 当 s'==goal），按 Eq.12 独立实现（无官方代码），Adam lr .03、2000 步、α=.5/1/5、3 seeds、clean vs noisy eps=.1 专家。结果：全部 finite；IQ 与 BC greedy 策略都 24/24 到 goal（avg 4.17 步）；**clean reward Pearson .84 / AUC .99 / goal_gap +.11–.16；noisy Pearson .30 / AUC .83 / gap +.38–.49**；18 次训练 11.09 s CPU。
5. 结论：IQ-Learn 在 toy 上能学策略并给出正排序的隐式 reward；noisy expert 明显降低 Pearson；BC 在 toy 同样 100%，不能证明 IQ-Learn 优于 BC；reward 绝对尺度/偏置随 α 变（只排序可辨识）；不是官方实现、不是 IVFC/CARLA。
6. IVFC：IRL 是 r16 无 reward 的**研究性辅助**（reward 诊断/排序/特征一致性检查），**不能替代安全标签**——专家控制器不保证 IRL 最优性假设、r16 缺原始控制动作与 dynamics、没有碰撞/off-road 失败数据（cost 仍靠 failure 数据 + cost critic + shield）、reward dynamics-dependent；官方 IQ-Learn 许可限制；排 **P2/P3**，不替代 BC/PPO/SAC + shield 第一版。
7. 更新 `notes/rl_algorithms/inverse_rl_reward_learning_survey.md`、`offline_rl_survey.md`、`papers/rl_algorithms/INDEX.md`、`experiments/rl_algorithms/README.md`、`STATE.md`/`SUMMARY.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未干预。
8. 日志：`experiments/rl_algorithms/iqlearn_gridworld_smoke/run.log`。

## 本轮已完成（Round 169，2026-12-15 续）

1. 新增 **DSRL survey**（`notes/rl_algorithms/dsrl_survey.md`）：*Steering Your Diffusion Policy with Latent Space Reinforcement Learning*，Wagenmaker/Nakamoto/Zhang/Park/Yagoub/Nagabandi/Gupta/Levine，**CoRL 2025**，arXiv:2506.15799（v2 2025-06-25）；官网 diffusion-steering.github.io；官方 `ajwagen/dsrl`（GitHub API 未检测到 LICENSE；依赖 DPPO fork + SB3 fork；π0 steering `lasgroup/swissai-dsrl` 也无 license）——本线只读论文/README，未安装运行。
2. 方法：冻结 diffusion/flow BC `π_dp^W(s,w)`（DDIM/flow 确定性），把初始噪声 `w∈R^d` 当动作空间 → latent-action MDP `M^W`（`a=π_dp^W(s,w)`，`r^W(s,w)=r(s,a)`），用任意 RL 学 `π_W(s)`；只需 black-box forward、不改 base 权重、不 BPTT。变体：DSRL-SAC（在噪声空间跑 SAC，环境 wrapper）；**DSRL-NA**（A-critic `Q_A(s,a)` TD + W-critic `Q_W(s,w)` 蒸馏 `Q_A(s,π_dp^W(s,w))` + latent actor，可用 offline data；噪声 aliasing 让未见 w 借用对应 A-action 价值；纯 offline 下若 flow 与数据同源，输出天然在分布内，无需显式保守惩罚）。
3. 论文证据：online Robomimic 4 任务 + Gym 3 任务（5 seeds）near-optimal、比 DPPO/IDQL/DQL/DIPO/QSM 至少 5–10× 样本效率；offline OGBench 10 任务（4 seeds）DSRL-NA 约半数 SOTA：scene-play 88±9 vs BC 0/FQL 76，cube-double 53±14 vs BC 0/FQL 36，humanoidmaze-medium 34±20 vs BC 0，puzzle-4x4 37±13 vs BC 0/FQL 11；但 antmaze-large 40±29 vs ReBRAC 91±10、cube-single 93±14 vs FQL 97±2、antmaze-giant/puzzle-3x3 0；offline-to-online ~2× 样本效率提升；真机 Franka 单任务 2/10→9/10（~40 episodes/3500 steps）、Bridge V2 WidowX 100–150 episodes 提升、π0 Libero ≈20→≈100%（~10k online samples）、真机 toaster 5/20→18/20 / spoon 15/20→19/20（~80/65 episodes）；DSRL-NA 比 DSRL-SAC 在线样本效率约 2×。
4. 新增 `experiments/rl_algorithms/dsrl_noise_steer_smoke/`：复用多峰 contextual bandit（10/3，50% good/bad），训练并冻结 flow BC，按 DSRL-NA 简化流程训 Q_A(s,a)（离线 MSE）、Q_W(s,w)（uniform [-1.5,1.5]^3 蒸馏）、latent actor `1.5·tanh`；3 seeds、batch 256、flow 1000 步、Q_A 1000 步、DSRL 1000 步。结果（3 seeds mean）：base flow success **.490**/MSE good **.980** → steered success **1.000**/MSE **.026**；Q_A mean -.048→.999，Q_A Spearman .981，actor |w| .882；总计 14.15 s CPU；全部 finite。**非官方代码、非 r16/CARLA**。
5. 结论：DSRL-NA“只改噪声分布、不改 flow 权重”的链路在 toy 多峰 bandit 上有效；toy 无 dynamics、噪声维数=动作维数、无 OOD/steerability 限制，1.000 不可外推真实闭环。
6. IVFC：DSRL 与“冻结 AutoMoT + 学习小 RL 策略”高度相关；若 AutoMoT/flow 暴露确定性噪声接口，可作为 residual PPO/SAC 之外的 **latent steering** 候选（高动作 chunk/π0 1600 维也能 steer，且不破坏 BC 多峰）。阻塞：r16 无 reward/transitions/cost、AutoMoT 噪声接口/10Hz 去噪延迟未知、探索受 base steerability 限制、无 cost/shield、benchmark 是操作/人形不是驾驶、官方 license 不明；排 **P2/P3**，不替代第一版 residual PPO/SAC + shield。
7. 更新 `notes/rl_algorithms/dsrl_survey.md`、`residual_rl_survey.md`、`offline_rl_survey.md`、`papers/rl_algorithms/INDEX.md`、`experiments/rl_algorithms/README.md`、`STATE.md`/`SUMMARY.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未干预。
8. 日志：`experiments/rl_algorithms/dsrl_noise_steer_smoke/run.log`。

## 本轮已完成（Round 170，2026-12-15 续）

1. 新增 **HIQL survey**（`notes/rl_algorithms/hiql_survey.md`）：*HIQL: Offline Goal-Conditioned RL with Latent States as Actions*，Park/Ghosh/Eysenbach/Levine，**NeurIPS 2023**，arXiv:2307.11949v4（2024-03-10）；项目页 seohong.me/projects/hiql；官方 `seohongpark/HIQL`（MIT，JAX；2024-12 起推荐用 `seohongpark/ogbench` 中的干净实现，MIT）；本线只读未运行。
2. 方法：offline goal-conditioned RL，goal space=state space，稀疏 reward r(s,g)=0 if s==g else -1；**action-free goal-conditioned IQL value** `L_V=E[L_τ²(r(s,g)+γV_target(s',g)-V(s,g))]`（无需动作/任务 reward；goal 采样 future .5/random .3/current .2）；同一个 V 驱动 **high-level AWR**（state as action：预测 k 步后子目标 s_{t+k} 或表示 φ(s_{t+k})，A_h=V(s_{t+k},g)-V(s_t,g)）和 **low-level AWR**（条件在子目标上：A_l=V(s_{t+1},s_{t+k})-V(s_t,s_{t+k})）；超参 γ=.99、β=1、τ=.7；k=25（AntMaze/Kitchen）、50（Ultra）、3（Procgen/Roboverse）；eval 每步 query high+low（不做长时间开环）；可选 goal representation φ([g,s]) 10 dim normalized。
3. 论文证据（8 seeds，稀疏 goal reward 替换原 reward）：state-based 9 数据集 + pixel 3 域；AntMaze-large-diverse **88.2±5.3** vs GCBC 20.2/GC-IQL 50.7/GC-POR 49.0；Ultra-diverse 52.9±17.4；Kitchen-mixed 67.7±6.8；CALVIN 43.8±39.5；pixel Procgen-500 test 64.5±13.2、Visual AntMaze navigate 45.7±18.1、Roboverse 61.5±5.3；无 repr 变体在 AntMaze 接近但 Kitchen/CALVIN 降（46.3/36.8/23.4）；**仅 25% 轨迹有动作标签**仍大多接近 full（AntMaze-large 88.9 vs 88.2、CALVIN 35.8 vs 43.8、Ultra 38.2 vs 52.9）并超过 full 的 GC-IQL/GC-POR。限制：action-free IQL 只在确定性 dynamics 无偏，随机/部分可观测会过估；理论噪声独立假设可能不成立；无 safety/cost/driving。
4. 新增 `experiments/rl_algorithms/hiql_loss_smoke/`：PyTorch 随机 tensor（obs/goal 10、action 3、batch256、200 updates、hidden128、γ=.99/τ=.7/β=1、target EMA .005），三段 loss：action-free IQL value expectile、high-level Gaussian AWR（10 维子目标）、low-level Gaussian AWR（3 维动作）；无 goal representation、无轨迹采样/环境（简化版）。结果：全部 finite；value .0979→.0408（50 步最低 .0359）、high AWR 1.478→.116、low AWR 1.128→.944；subgoal shape (256,10)、action (256,3)；wall **0.54 s**。**非官方 JAX、非 OGBench/性能**。
5. 结论：random tensor 只验证 HIQL 三段 loss/更新链路；toy 网格世界对照未完成（不在本目录），不能说明层次优于 flat 或对 IVFC 有效。
6. IVFC：HIQL 的 **reward-free + action-free(value/high-level)** 与 r16 缺 reward/动作的形态相关，goal-conditioned + 层次子目标也对应 IVFC route/decision token 高层 + 低层 residual 的结构；但 **low-level 仍需动作标签**（r16 无原始控制，需逆动力学/代理）、action-free value 假设确定性 dynamics（驾驶随机/部分可观测会过估）、goal/subgoal 需定义（route 终点/waypoint/停止线；10Hz 下 k=25=2.5s）、无 cost/shield/driving、r16 数据远端不可用；排 **P2/P3** 离线 GCRL 候选，不替代第一版 BC/PPO/SAC + shield。
7. 更新 `notes/rl_algorithms/hiql_survey.md`、`hierarchical_rl_survey.md`、`offline_rl_survey.md`、`papers/rl_algorithms/INDEX.md`、`experiments/rl_algorithms/README.md`、`STATE.md`/`SUMMARY.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未干预。
8. 日志：`experiments/rl_algorithms/hiql_loss_smoke/run.log`。

## 本轮已完成（Round 171，2026-12-15 续）

1. 新增 **风险敏感 RL / CVaR / 分布 critic survey**（`notes/rl_algorithms/risk_sensitive_rl_survey.md`）：CVaR via Sampling（Tamar/Glassner/Mannor，AAAI 2015，arXiv:1404.3862）、CVaR MDP/鲁棒决策（Chow/Tamar/Mannor/Pavone，NeurIPS 2015，arXiv:1506.02188）、percentile risk constraints（Chow et al., JMLR 2017，arXiv:1512.01629）、Greenberg 2022（arXiv:2205.05138）、Keramati 2020（arXiv:1911.01546）；分布 critic：C51（arXiv:1707.06887）、QR-DQN（arXiv:1710.10044）、IQN（arXiv:1806.06923）、DSAC（arXiv:2004.14547 / 2001.02811）、TQC（arXiv:2005.04269）。
2. 关键理论/坑：CVaR 是静态 coherent risk measure 但序贯决策**非时间一致**，不能简单做 step-wise CVaR backup；episodic CVaR 策略梯度/增广 MDP/风险约束通常需要 primal-dual 或采样，方差大；静态 chance constraint `P(C>d)≤δ` vs CVaR 约束不同；分布 critic 可估 mean/VaR/CVaR，但本身不等于风险厌恶策略；尾部估计需要大量样本/高 K；α 与收益/成本方向和定义必须写清。
3. 新增 `experiments/rl_algorithms/risk_cvar_bandit_smoke/`：两臂 bandit（10D 状态、2 动作）：safe `r~N(0.45,0.05²)`；risky 92% +1 / 8% -4（真实 mean safe .45 < risky .60，但 CVaR_0.8 safe .38 vs risky -1.00）。Mean critic（MSE）与 QR-DQN 风格 quantile critic（K=51、quantile Huber loss，1000 steps、batch 256、3 seeds）对比：**mean critic 3/3 选 risky**（mean Q safe .471 / risky .615）；**quantile critic 3/3 选 safe**（pred CVaR_0.8 safe .399 / risky -1.165 vs 经验真值 .380 / -.999）；全部 finite；总 4.34 s CPU。**不是官方 QR-DQN/CVaR 代码、不是 IVFC/CARLA**。
4. 结论：toy 证明 distribution critic 可把“均值更高但尾部更差”的动作翻转（CVaR 选 safe），并给尾部估计；但只是 critic 估计+greedy 动作选择，无 policy 优化/dynamics/状态依赖；pred risky CVaR 有偏差（-1.13~-1.23 vs 真值 -1.0）；risk level α 依赖任务，不是 CVaR 一定更好。
5. 相关已有结论：IVFC brake 线中 naive scalar decel penalty（λ=0.5/2.0 与 λ=0 指标逐位相同）无效；cap .40/.60 + early12/18 等硬参数有效；max decel/jerk 是轨迹极值，不是可加 return，CVaR of cumulative return ≠ max decel CVaR；评估必须看 success/arrival/max decel/p95/jerk Pareto，不能只看 CVaR。
6. IVFC：风险敏感/分布 critic 适合作为 **P2/P3 评估与尾部约束补充**（cost CVaR、p95/max decel、DSAC/分布 critic、CVaR cost + Lagrangian），但不是第一版训练方法；r16 无可靠 cost/reward 标签，无法训风险敏感 critic；驾驶随机/部分可观测/安全需要硬 cap/early + cost critic + shield；先 mock 小实验（模拟数据/已有 brake mock）再考虑 CARLA。
7. 更新 `notes/rl_algorithms/risk_sensitive_rl_survey.md`、`offline_safe_rl_survey.md`、`papers/rl_algorithms/INDEX.md`、`experiments/rl_algorithms/README.md`、`STATE.md`/`SUMMARY.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未干预。
8. 日志：`experiments/rl_algorithms/risk_cvar_bandit_smoke/run.log`。

## 本轮已完成（Round 172，2026-12-15 续）

1. 新增 **DPPO survey**（`notes/rl_algorithms/dppo_survey.md`）：*Diffusion Policy Policy Optimization*，Allen Z. Ren/Justin Lidard/Lars L. Ankile/Anthony Simeonov/Pulkit Agrawal/Anirudha Majumdar/Benjamin Burchfiel/Hongkai Dai/Max Simchowitz，arXiv:2409.00588v3（v1 2024-09-01，v3 2024-12-09）；项目页 diffusion-ppo.github.io；官方 `irom-princeton/dppo`（**MIT**，Nvidia GPU/Python3.8-3.10，依赖 Gym/Kitchen/Robomimic/D3IL/Furniture-Bench）；本线只读未运行。
2. 方法：两层 Diffusion Policy MDP——外层 env MDP + 内层 denoising MDP（状态 `(s_t, a_t^{k+1})`，动作 `a_t^k`，reward 只在 k=0 给 env reward）；每步 Gaussian `πθ(a^k|a^{k+1},s)=N(μ,σ_{k+1}²)` 解析 log-prob；PPO clipped surrogate；advantage 用 denoising discount `γ_denoise^k`（实际用 GAE）并 state-only value `V(s_t)`（不看 denoised action，对困难任务关键）；best practices：只微调最后 K' 步（前 K-K' 步冻结）、DDIM 5 步/`η=1` 训练 `η=0` 评估、cosine schedule + σ min clip（采样 0.01–0.1 促探索、log-prob 0.1 稳训练）、MLP 更稳/UNet 支持 Tp>Ta。
3. 论文证据：Gym Hopper/Walker2D/HalfCheetah（D4RL medium，Ta=4）；Franka Kitchen Complete/Partial/Mixed（sparse）；Robomimic Lift/Can/Square/Transport（state/pixel，MH/PH，Ta=4/8）；Furniture-Bench One-leg/Lamp/Round-table（50 demos，Ta=8，low/med 随机）；D3IL Avoid 探索分析。结果：vs diffusion RL 基线（DRWR/DAWR/DIPO/IDQL/DQL/QSM）DPPO 最稳整体最强，Robomimic 尤其 Transport（state >90%、首个 state/pixel >50% 解 Transport）；vs demo-augmented RL（RLPD/Cal-QL/IBRL）：HalfCheetah RLPD 更快，但 Kitchen partial/mixed RLPD/IBRL 学不动、DPPO 最好（Kitchen-Complete 尤其），Robomimic DPPO 最终明显更强；vs Gaussian/GMM PPO：DPPO 在 Square/Transport 明显更好，Gaussian 在 Transport 0%；Furniture-Bench DPPO 6/6 设置提升，Gaussian 在 Med 全崩（Lamp 1 seed 除外）；One-leg zero-shot 真机 20 trials@10Hz：**DPPO 80%（16/20）** vs Gaussian 仿真 88%/实机 0%（+aux BC 53%/50%）。消融：state-only value、noise clip sweet spot、少微调 denoising 步可行、demo 量敏感性；机制：on-manifold 结构化探索、渐进更新、动力学/初态扰动鲁棒；caveat：需要 aggressive 探索时可能不如 Gaussian（Lamp Low）、预训练数据质量决定上限、wall-clock 比 Gaussian 最多慢 ~2×。
4. 新增 `experiments/rl_algorithms/dppo_loss_smoke/`：随机 tensor（obs10/action3、K=4 denoising steps、batch256、200 updates、PPO clip .2、γ_denoise=.9、lr 3e-3、old policy 每 20 步同步）实现 Gaussian denoising-step log-prob、PPO clipped surrogate、denoising-discounted advantage、state-only value MSE。结果：全部 finite；step1 total .54346（policy .06940/value .94813/ratio 1.0/clip 0）；step50 .42114（-.07676/.99579/ratio 1.0105/abs log ratio .1311/clip .1797）；step100 .46385/ratio .9923/clip .1680；step200 .44391/ratio .9922/clip .1875；action shape (256,3)；**0.46 s** CPU。**非官方实现、无环境/扩散训练/性能**。
5. IVFC：DPPO 是“**微调 diffusion/flow 权重**”路线，与 DSRL（冻结 base 只学噪声）互补：AutoMoT 若暴露可微 denoising steps/均值，可用最后 K' 步 + DDIM5 + PPO 微调，保留 on-manifold 探索与 action chunk（Ta=4/8），论文有 One-leg 真机 80% vs Gaussian 0% 强证据；但 DPPO 需反传去噪、GPU 显存/并行仿真/on-policy rollout，r16 无 reward/transitions、无 CARLA（主闭环占 GPU），AutoMoT 可微接口未知，无 cost/shield，benchmark 非驾驶；排 **P2/P3**，不替代第一版 residual PPO/SAC + hard cap/early + cost critic + shield；后续有 GPU 窗口/闭环 adapter 后同预算对比 DPPO vs DSRL vs residual。
6. 更新 `notes/rl_algorithms/dppo_survey.md`、`dsrl_survey.md`、`residual_rl_survey.md`、`papers/rl_algorithms/INDEX.md`、`experiments/rl_algorithms/README.md`、`STATE.md`/`SUMMARY.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未干预。
7. 日志：`experiments/rl_algorithms/dppo_loss_smoke/run.log`。

## 本轮已完成（Round 173，2026-12-15 续）

1. 新增 **偏好强化学习 / PbRL / RLHF-reward learning survey**（`notes/rl_algorithms/preference_based_rl_survey.md`）：**Christiano et al.** *Deep RL from Human Preferences*（NeurIPS 2017，arXiv:1706.03741，轨迹段 pairwise Bradley-Terry reward model + RL + active query）；**PEBBLE**（Lee/Smith/Abbeel，ICML 2021，arXiv:2106.05091，active query + reward model 更新后 relabel replay + 无监督探索预训练 + 实时反馈防 reward exploitation）；**IPL**（Hejna/Sadigh，NeurIPS 2023，arXiv:2305.15363，离线 PbRL 不学显式 reward，Q 直接编码 reward 学偏好）；**DPO**（Rafailov et al., NeurIPS 2023，arXiv:2305.18290，preference 对直接优化 policy vs reference log-ratio，无显式 RM）；**IPO**（Azar et al., 2023，arXiv:2310.12036）；RLHF 背景 InstructGPT（Ouyang et al., 2022，arXiv:2203.02155）；APReL 库（arXiv:2108.07259）。
2. 关键：BT `P(σ_i≻σ_j)=exp(R_i)/(exp(R_i)+exp(R_j))=σ(R_i-R_j)`，reward model 用 BCE on `R(i)-R(j)`；reward 只排序/单调变换可辨识；reward hacking/overoptimization（需要 RM ensemble/KL/active query/OOD）；query 成本与在线/离线差异；segment 长度/non-Markov/非传递偏好；与 IRL 一样不能凭空造出缺失失败/安全 cost 数据。
3. 新增 `experiments/rl_algorithms/preference_reward_model_smoke/`：合成 4 维 segment 特征 `[progress, comfort, safety, smoothness]~N(.5,.2²)`，隐藏 reward 权重 `[1,.4,.8,.3]`；3000 训练偏好对（BT β=8），reward MLP 4→64→64→1、BCE、800 steps、batch256、3 seeds；评估 deterministic pair acc（|Δr|>.02）、reward Pearson/Spearman、best-of-10 regret、线性 probe 特征权重。
4. 结果（3 seeds mean）：**clean** pair_acc .998 / Pearson .999 / Spearman .999 / regret .0006，probe 权重 [1,.41,.83,.31]（≈真实 [1,.4,.8,.3]）；**symmetric flip 20%** pair_acc .983 / Pearson .994 / Spearman .995 / regret .0018，probe 权重 [1,.40,.81,.28]（对称噪声主要衰减 scale，不强烈改排序）；**comfort bias 20%** pair_acc .934 / Pearson .966 / Spearman .964 / regret .0130（~22× clean），comfort 权重 **.40→.81**；全部 finite；9 次训练总 **4.24 s** CPU；仅 reward model 链路，无 RL policy/主动查询/环境，不是官方实现或 IVFC 性能。
5. 结论：偏好 reward model 可从 pairwise 比较恢复 reward 排序/特征权重；对称随机噪声相对可容忍，但**系统性标注 bias 会直接扭曲 reward 结构并显著增加选择 regret**；这提醒如果未来用规则/人工偏好，需测试 bias/噪声、留出验证、集成/鲁棒性；不能只看 pair accuracy。
6. IVFC：偏好学习是 **P3** 研究候选（未来舒适/风格偏好 reward 或 reward 诊断），不是第一版默认；r16 无偏好标签/原始动作/CARLA，偏好数据也无法提供 collision/off-road cost 标签；安全仍需 failure 数据 + cost critic + shield；核心风险：biased annotator（可能偏好极慢/过度保守）、reward hacking、无失败数据、标注成本；先在 mock 上合成偏好并做 bias/noise 测试，再考虑真实数据。
7. 更新 `notes/rl_algorithms/preference_based_rl_survey.md`、`inverse_rl_reward_learning_survey.md`、`offline_rl_survey.md`、`papers/rl_algorithms/INDEX.md`、`experiments/rl_algorithms/README.md`、`STATE.md`/`SUMMARY.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未干预。
8. 日志：`experiments/rl_algorithms/preference_reward_model_smoke/run.log`。

## 本轮已完成（Round 174，2026-12-15 续）

1. 新增 **探索与课程学习 survey**（`notes/rl_algorithms/exploration_curriculum_survey.md`）：探索——ε-greedy/tie-break/optimistic init、count-based/UCB/EX2（Bellemare 2016 arXiv:1606.01868；Fu 2017 arXiv:1703.01260）、NoisyNets（arXiv:1706.10295）、ICM（Pathak 2017 arXiv:1705.05363）、RND（Burda 2019 arXiv:1810.12894）、DIAYN（Eysenbach 2019 arXiv:1802.06070）、Plan2Explore（Sekar 2020 arXiv:2005.05960）、Go-Explore/Never Give Up（arXiv:1901.10995 / 2002.06038）；课程——Bengio 2009、learning progress（Graves 2017 arXiv:1704.03003；Portelas 2020 survey arXiv:2003.04664）、GoalGAN（Florensa 2018 arXiv:1705.06366）、ADR（OpenAI 2019 arXiv:1910.07113）、PLR（Jiang 2021 arXiv:2010.03934）。
2. 关键：tie-break/乐观初始化本身即探索；稀疏奖励+确定性 tie 可 self-loop 卡死；count/UCB 需要 bonus 加在 action selection（而非只加 Q target）且 Q 评估要干净；ICM/RND 有 noisy-TV/不可控随机风险；intrinsic reward 可能 reward hacking；Go-Explore 需 archive/状态存储；课程学习改变训练分布，评估必须用目标分布，可能遗忘/偏置；自动课程 noisy/不稳定；安全关键任务探索可能危险，必须 shield/约束。
3. 新增 `experiments/rl_algorithms/exploration_chain_smoke/`：12 状态链（0→11，2 动作，goal reward +1，30 步/ep），tabular Q-learning γ=.99、α=.3、ε=.1、500 ep、3 seeds；三种方法：baseline（ε-greedy+确定性 tie=action0）、random_tie（相等 Q 随机选）、ucb_count（动作 `argmax[Q+0.5/√(1+N)]`，Q 按真实 reward 更新）。结果：全部 finite；baseline succ@25/50/100/200/500 全 **0.00**（在状态0 self-loop）；random_tie **0.00/1.00/1.00/1.00/1.00**；ucb_count **0.00/0.00/1.00/1.00/1.00**；总 **0.48 s** CPU。**仅 toy、非 RND/ICM**。
4. 结论：稀疏奖励 toy 上 tie-break/探索实现可决定成败；random_tie 在 12 链上比 UCB 更快，UCB 不依赖 tie 随机性；baseline 失败部分是确定性 tie + 边界 self-loop 病理实现，不代表 ε-greedy 普遍无效；不能外推连续控制/IVFC。
5. 相关 IVFC 结论：brake-required PPO seed 双峰/探索失败（α=.15 20k 0/300、α=.25 20k 200/500、50k 380/500、100k 500/500；SAC 20k 300/300）已由任务先验（stop 后 throttle=0 + distance-target prior + early trigger + cap）在 PPO 20k 500/500 / 10 seeds 1000/1000 解决；actionability（可辨识≠可执行）比 exploration bonus 更根本；多 cost 课程式训练失败；speed/delay/early sweep 类似手工课程/包络。继续优先任务先验/硬参数/包络/shield；探索 bonus/自动课程排 **P3**，安全关键任务上 intrinsic reward/随机探索需谨慎。
6. 更新 `notes/rl_algorithms/exploration_curriculum_survey.md`、`safe_exploration_survey.md`、`papers/rl_algorithms/INDEX.md`、`experiments/rl_algorithms/README.md`、`STATE.md`/`SUMMARY.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未干预。
7. 日志：`experiments/rl_algorithms/exploration_chain_smoke/run.log`。

## 本轮已完成（Round 175，2026-12-15 续）

1. 新增 **多目标 RL / MORL survey**（`notes/rl_algorithms/multi_objective_rl_survey.md`）：MOMDP 向量 reward、Pareto 支配/前沿、supported vs unsupported（linear scalarization 只能 supported；非凸需 Chebyshev/ε-constraint/随机化）、hypervolume/coverage 评估；方法：Pareto Q-learning（Van Moffaert & Nowé, JMLR 2014）、**Envelope Q-Learning**（Yang/Sun/Narasimhan, NeurIPS 2019, arXiv:1908.08342, `RunzheYang/MORL`，偏好条件向量 Q + envelope backup）、**PGMORL**（Xu et al., ICML 2020, `mit-gfx/PGMORL`，多 PPO population + 性能预测器 + 演化）、MORL-Baselines 库、MGDA（arXiv:1810.04650）；与 constrained MDP 的区别：安全/碰撞应是硬约束而非可 trade-off 目标。
2. 新增 `experiments/rl_algorithms/morl_pareto_front_smoke/`：4 动作 2 目标 bandit：A fast=(1.00,.20)、**B balanced=(.55,.55) 非支配但 linear unsupported**、C comfort=(.20,1.00)、D dominated=(.30,.30)；离线 6000 条带噪向量样本（σ=.05），MLP 4→64→64→2 学向量 Q（800 steps batch 256、3 seeds）；比较 linear scalarization（w 网格 21 点）与 ε-constraint（comfort 阈值 18 点）。
3. 结果（3 seeds mean）：向量 Q MAE **.0026**；true front 大小 3（A/B/C）；**linear 只选 {A,C}，B 0/3，coverage .67，HV .3600**（true HV .4825）；**ε-constraint 选 {A,B,C}，B 3/3，coverage 1.00，HV .4825=true HV**；全部 finite；总 **1.08 s** CPU。注意 deterministic action vs stochastic mixture：若允许随机混合 A/C，(.55,.65) 可支配 B；仅 toy、非 Envelope/PGMORL 实现。
4. IVFC：MORL 最有价值是 **用 hypervolume/coverage/Pareto 前沿评估**（progress/comfort/safety）和未来**偏好条件策略族**（舒适/效率风格切换）；不能把 collision/off-road/红灯安全放进可 trade-off 目标（必须硬约束/cost critic/shield）；无 r16 向量回报/动作/CARLA、无 GPU，排 **P3**；第一版仍 scalar reward + 硬 cap/early + cost critic + shield + Pareto 指标表。
5. 相关已有结论：brake 线 cap .40/.60+early12/18、speed/delay 包络都是手工 Pareto/折中；scalar decel penalty 负结果；风险敏感/CVaR 线可处理极值尾部（max decel/jerk 不是可加 return）。
6. 更新 `notes/rl_algorithms/multi_objective_rl_survey.md`、`offline_safe_rl_survey.md`、`papers/rl_algorithms/INDEX.md`、`experiments/rl_algorithms/README.md`、`STATE.md`/`SUMMARY.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未干预。
7. 日志：`experiments/rl_algorithms/morl_pareto_front_smoke/run.log`。

## 本轮已完成（Round 176，2026-12-15 续）

1. 新增 **从观测模仿 / 逆动力学 / 潜在动作 survey**（`notes/rl_algorithms/observation_only_imitation_survey.md`）：**BCO**（Torabi/Warnell/Stone, IJCAI 2018, arXiv:1805.01954：探索带动作数据训 IDM `(s,s')->a`，再对 observation-only 专家推断动作 + BC）；**VPT**（Baker et al. 2022, arXiv:2206.11795：少量 contractor 标注训 IDM 给海量 YouTube 视频伪标注，再 BC）；**LAPO**（Schmidt & Jiang, ICLR 2024 spotlight, arXiv:2312.10812：纯观测/videos 学 latent actions、latent-action policies、world models、IDMs；少量动作标注离线或 online reward 微调）；相邻 GAIfO/IfO、LS-IQ observation-only inverse dynamics IRL。
2. 关键：IDM 可辨识性依赖确定性/低噪声 dynamics 与动作覆盖；随机/部分可观测（驾驶有噪声/遮挡/交通）导致 `(s,s')→a` one-to-many，IDM 回归平均/多模态困难；探索与专家分布 shift；IDM 误差累积到 BC/闭环；LAPO latent action 不一定与物理 throttle/brake/steer 1:1，需小标注解码/验证；observation-only 只解决动作/表征，不解决 reward/collision/cost；VPT/LAPO 需大规模视频/算力。
3. 新增 `experiments/rl_algorithms/bco_inverse_dynamics_smoke/`：2D point-mass（s=[x,y,vx,vy]，a=[ax,ay]∈[-1,1]，`pos'=pos+0.1*vel`、`vel'=0.9*vel+0.5*tanh(a)` + 可选过程噪声 σ）；专家 PD `clip(-1.5*pos-1.0*vel,-1,1)` 固定目标 0；20k 随机探索带动作转移训 IDM 8→128→128→2、1200 步；300 ep×20 步 observation-only 专家转移推断 `a_hat`；BC 4→128→128→2 分别在 true actions（oracle）和 inferred 上训 800 步；3 seeds。
4. 结果（3 seeds mean）：**deterministic** IDM rand MSE .0021 / IDM expert MSE .0033 / BC(true) .0013 / BC(inferred) .0041 / 闭环 30 步最终距目标 .043（expert .035）；**stochastic noise=.05** IDM rand .0159 / IDM expert **.0182（~5.5×）** / BC(true) .0013 / BC(inferred) .0063 / 闭环 .042 vs expert .035；全部 finite；6 次训练总 **10.90 s** CPU。**仅 toy，非官方 BCO/VPT/LAPO**；噪声下闭环距离对 IDM 误差不敏感（PD 平滑/toy 简单），不能只看闭环距离。
5. IVFC：BCO/IDM 是解决 r16 动作缺失的候选路线，但 **IDM 需要少量带动作数据**（CARLA/mock/controller logs 或探索）且需域一致；LAPO 可从 state-only 轨迹预训练 latent action 表征，但解码到 3 维物理控制/验证需少量标注或在线 RL；驾驶随机/部分可观测/执行器延迟增加 one-to-many 风险；伪标注动作错误在安全关键驾驶中危险，仍需 shield/人工审计；不能解决 reward/cost 缺失。r16 数据本地不可用、无 CARLA/GPU；排 **P3**，第一版仍 BC/proxy action/residual PPO/SAC + shield。
6. 更新 `notes/rl_algorithms/observation_only_imitation_survey.md`、`imitation_survey.md`、`papers/rl_algorithms/INDEX.md`、`experiments/rl_algorithms/README.md`、`STATE.md`/`SUMMARY.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未干预。
7. 日志：`experiments/rl_algorithms/bco_inverse_dynamics_smoke/run.log`。

## 本轮已完成（Round 177，2026-12-15 续）

1. 新增 **Off-Policy Evaluation（OPE）survey**（`notes/rl_algorithms/off_policy_evaluation_survey.md`）：问题设定（behavior π_b / target π_e / support / propensity）；DM/FQE、IS/PDIS/WIS/SNIPS/clipped IS、DR（Dudík/Langford/Li 2011 arXiv:1103.4601；Dudík 2015 arXiv:1503.02834；Jiang & Li ICML 2016）、MAGIC（Thomas & Brunskill 2016）、DICE/DualDICE（Nachum 2019 arXiv:1906.04733；Yang 2020 arXiv:2007.03438）、高置信 OPE；OPE benchmark/COBS/OPE-tools（Voloshin et al. arXiv:1911.06854，NeurIPS D&B 2021；`clvoloshin/OPE-tools`）。
2. 核心边界：support/overlap（`π_e>0 ⇒ π_b>0`）；DM 低方差但 misspecification 偏差；IS 无偏但方差大（长时程轨迹权重乘积指数增长）；SNIPS/WIS 低方差但小样本有偏；DR 双稳健需正确 propensity + support（propensity 估计误差会破坏保证）；DICE behavior-agnostic 不需 propensity 但函数逼近/超参敏感；FQE 需转移覆盖；连续动作密度比/多版本混合日志 propensity 难；OPE 估计期望回报，不保证安全/稀有事件（collision/off-road 日志无失败样本学不到）。
3. 新增 `experiments/rl_algorithms/ope_contextual_bandit_smoke/`：contextual bandit `x~N(0,1)`，奖励 `0.2+0.4x+a(0.3+0.7x)+N(0,0.2²)`，目标策略 `a=1[x>0]`，行为策略 `P(a=1)=p_b` 独立于 x（propensity 已知）；true value = .6300（2M MC）；n=2000、200 reps×3 seeds=600 estimates/设置；DM 故意 misspecified（线性 [1,x,a]，漏 a·x）；IPS/SNIPS/DR 用已知 propensity。
4. 结果：**p_b=.50** DM bias -.2810/std .0204/RMSE .2817；IPS -.0022/.0321/.0322；SNIPS -.0012/.0296/.0296；**DR -.0024/.0215/.0217**。**p_b=.10** DM -.2799/.0278/.2813；IPS -.0016/.0752/.0752；SNIPS -.0021/.0526/.0526；DR -.0020/.0373/.0373。**p_b=.05** DM -.2791/.0386/.2818；IPS +.0031/.1115/.1115；SNIPS -.0008/.0748/.0748；DR -.0016/.0535/.0535。全部 finite；总 **0.28 s** CPU。仅 contextual bandit（无 horizon/FQE/DICE/置信界），support=0 时 IS/DR 失效。
5. 结论：DM 模型 misspecification 带来 -0.28 bias，低方差也高 RMSE；IPS/SNIPS/DR 在 support 内基本无偏；行为策略对目标动作概率 .50→.05 时 IPS std .032→.112（3.5×）、SNIPS .030→.075、DR .022→.054（DR 利用模型主效应降方差）；support 窄/长时程/连续动作会更难。
6. IVFC：OPE 可作 **P2/P3 评估工具**，在 mock/已有日志（需记录 behavior propensities）上筛选 BC/IQL/CQL/ReBRAC/FQL 候选、校准 val/Q-ranking 与闭环 return；但 r16 当前缺 reward/动作/propensity、专家-only support 不足、无失败数据，不能 OPE 证明安全/稀有事件；第一版仍闭环 mock/CARLA + Pareto/comfort/safety 评估 + failure 数据 + shield；不接 CARLA。
7. 更新 `notes/rl_algorithms/off_policy_evaluation_survey.md`、`offline_rl_survey.md`、`papers/rl_algorithms/INDEX.md`、`experiments/rl_algorithms/README.md`、`STATE.md`/`SUMMARY.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未干预。
8. 日志：`experiments/rl_algorithms/ope_contextual_bandit_smoke/run.log`。

## 本轮已完成（Round 178，2026-12-15 续）

1. 新增 **iLQR / DDP / 轨迹优化 survey**（`notes/rl_algorithms/ilqr_ddp_survey.md`）：DDP（Mayne 1966；Jacobson & Mayne 1970）、iLQR/iLQG（Todorov & Li, ACC 2005；Li & Todorov 2004，Gauss-Newton 忽略 f 二阶导）、control-limited DDP（Tassa/Mansard/Todorov, ICML 2014，boxQP 控制界）、online trajectory optimization/MPC（Tassa et al. IROS 2012；Mayne et al. MPC survey 2000）、AL-iLQR/ALTRO（Howell et al. IROS 2019）；与 PETS/MBPO/TD-MPC2/DreamerV3 的采样/actor-critic 规划互补。
2. 核心：已知/学习确定性 dynamics + 显式 cost 下做有限时域局部最优控制；反向 Riccati 求 k/K、前向线搜索；iLQR 比 DDP 便宜稳、DDP 二阶收敛但复杂；约束需 boxQP/AL/CBF；坑：局部最优/初始化敏感、模型误差/驾驶非凸接触/延迟、软罚不保硬安全、cost 工程、无探索/奖励学习、10Hz 实时计算、无硬安全证明。
3. 新增 `experiments/rl_algorithms/ilqr_double_integrator_smoke/`：2D double integrator（x=[px,py,vx,vy]，u∈[-1,1]，dt=.1，N=60）；start (0,0,0,0)、goal (4,0,0,0)、软障碍 (2,0.55) R=.8；cost `||p-goal||²+0.1||v||²+0.05||u||²+20 max(0,R-d)²`、terminal `20||x-goal||²`；Gauss-Newton iLQR+线搜索+control clip、45 iter；4 初始轨迹（零控制+3 随机平滑）。
4. 结果（4 runs）：J_init 1280/1457/1311/1015 → **J_final 271.90（std 0）**；goal pos err .0460、final speed .2059、min_obs_dist **.6869 < R=.8**（软罚穿透）、max|u|=1.000（边界命中）；45 iter；全部 finite；**0.74 s** CPU。**仅 toy，非 control-limited DDP/约束求解器**；软罚不保证硬避障，终点速度未强制停稳（terminal 权重只 20）。
5. IVFC：iLQR/DDP 可作已知/可微车辆模型下的 **专家轨迹/舒适规划/低维 MPC 对照**（如 smooth progress/comfort 轨迹生成、AutoMoT warm start），但当前缺可靠 dynamics/动作模型、驾驶非凸/接触/延迟、实时计算/GPU/adapter、约束安全风险；排 **P3** 规划参考，不替代 PPO/SAC residual + hard cap/early + shield 第一版。
6. 相关已有结论：model-based 线已有 MLP dynamics random/CEM/ensemble MPC（base 80.3→85.5）、DreamerV3/TD-MPC2/PETS/MBPO 只 survey；iLQR/DDP 提供梯度/二阶轨迹优化补充，不是 RL/奖励学习；r16 无 dynamics/动作/CARLA。
7. 更新 `notes/rl_algorithms/ilqr_ddp_survey.md`、`model_based_survey.md`、`papers/rl_algorithms/INDEX.md`、`experiments/rl_algorithms/README.md`、`STATE.md`/`SUMMARY.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未干预。
8. 日志：`experiments/rl_algorithms/ilqr_double_integrator_smoke/run.log`。

## 本轮已完成（Round 179，2026-12-15 续）

1. 新增 **RL 统计评估 / rliable survey**（`notes/rl_algorithms/statistical_evaluation_survey.md`）：Agarwal/Schwarzer/Castro/Courville/Bellemare, *Deep RL at the Statistical Precipice*, **NeurIPS 2021 Outstanding Paper**, arXiv:2108.13264；库 `google-research/rliable`（**Apache-2.0**，2024-08 push）；相关 Henderson 2018 arXiv:1709.06560、Colas 2018 arXiv:1806.08295（seed/统计功效）。
2. 核心：score matrix `(T tasks × S seeds)`；mean/median/**IQM**（中间 50% 均值）；**stratified bootstrap CI**（按 task 内重采样 seeds，保留任务难度）；**probability of improvement**（paired bootstrap `P(metric_A > metric_B)`）；performance profile `P(score≥τ)` / score distributions / sample efficiency curves；坑：mean 与 IQM 可排序相反；IQM 会丢掉最低 25% 尾部 → 必须同时报 catastrophic/failure rate；3 seeds CI 很宽；best-of-k/checkpoint 选择、不同预算/eval episodes/任务归一化不可混比；统计显著≠实际重要，安全/舒适需 Pareto/CVaR。
3. 新增 `experiments/rl_algorithms/rliable_eval_smoke/`：合成分数矩阵 3 methods ×20 tasks ×10 seeds ×3 worlds：`spiky_high` 85% N(.84,.06²)+15% N(.08,.04²)；`consistent` N(.78,.05²)；`low` N(.55,.08²)；numpy 实现 IQM/median/mean、stratified bootstrap 2000 次 95% CI、catastrophic(<.2) 比例、survive≥.8、paired bootstrap `P(IQM_spiky>IQM_consistent)`。
4. 结果（3 worlds mean）：**spiky_high** mean .7262 / median .8170 / IQM .8174 / catastrophic .142 / survive≥.8 .598；**consistent** mean **.7768** / median .7745 / IQM .7763 / catastrophic 0 / survive .332；**low** mean .5483 / median .5480 / IQM .5482 / catastrophic 0 / survive .002；`P(IQM_spiky>consistent)=1.000`（3 worlds）；world0 示例 CI：spiky mean .7194 [.6826,.7535]、IQM .8145 [.8039,.8250]；consistent mean .7780 [.7716,.7847]、IQM .7780 [.7710,.7856]；全部 finite；总 **0.12 s** CPU。**仅合成，非官方 rliable 代码/IVFC**。
5. 结论：mean 最高的是 consistent（.777）但 median/IQM 更高的是 spiky_high（.817）；spiky 同时有 14.2% catastrophic；metric 选择会改变结论，IQM 也会掩盖尾部 failure → 报告必须同时给 mean/median/IQM + CI + catastrophic/failure rate + performance profile；本地 smoke 不涉及真实集群。
6. IVFC：对已有大量 3–10 seeds 结果（brake/PPO/SAC/离线）未来应补 **IQM/median + stratified bootstrap 95% CI + P(A>B)**，并同时报 failure 率（overshoot/off-road/timeout/shield intervention）与 max decel/p95/jerk/Pareto；旧 20k/10ep vs 50k/20ep、best-of-5 vs 单次不可混比；随机 tensor/单 seed smoke 只标链路；CARLA/真实评估用 paired seeds/cases + CI；排 **P2 方法学**，不替代闭环/安全评估；仍不接 CARLA。
7. 更新 `notes/rl_algorithms/statistical_evaluation_survey.md`、`risk_sensitive_rl_survey.md`、`papers/rl_algorithms/INDEX.md`、`experiments/rl_algorithms/README.md`、`STATE.md`/`SUMMARY.md`；未接 CARLA、未占 GPU、未改主项目；主闭环未干预。
8. 日志：`experiments/rl_algorithms/rliable_eval_smoke/run.log`。

## 待办 / 下一轮

| 优先级 | 任务 | 说明 |
|---|---|---|
| P0 | r16 转移构造器 | 合成原型 + 单测已完成（`experiments/rl_algorithms/r16_transitions/`）；真实数据可用后跑 `--jsonl` 统计，替换控制反推/BEV |
| P0 | mock env 接真实特征 | 用 r16 低维特征替换 mock 观测，检查动作/奖励一致性 |
| P1 | d3rlpy 真数据离线 | CPU smoke 已覆盖 IQL/TD3+BC/BC/AWAC/CQL/Cal-QL/DT；下一步在 r16 近似转移上跑小样本 |
| P1 | 闭环 adapter 设计 | 读 `controller.py` / `sdk/host.py` / `server.py`，确定如何在不改 SDK 的前提下驱动 Reset/Step |
| P1 | bias 外部参考 | history probe 证明 lateral bias 不可由 ego 历史单独辨识；下一步做相对车道感知/reset 联合，heading 可单独在线估 |
| P2 | RMA-style 动力学适应 | drag 正结果（MAE 0.0005、0.35 reward 81.4 vs 50.4）；steer gain 中性；敏感性矩阵 max_accel -36.6 / drag -31.5 / steer -0.4 / decel 0；brake-required stop：PPO 2.5/3.5 全 overshoot、≥5 全 success；SAC 20k 全 gain 60/60；**同预算/α PPO 20k：α=.15 0/300、α=.25 2/5 seeds 200/500；50k 380/500；100k 500/500（seed4 恢复），SAC 20k 300/300**；**stop 后固定 brake 先验：规则 bias .5 全 20/20；PPO+bias .25/.50 20k 500/500**；**distance-prior：physics t58/60/62 assumed 2.5 全 100/100，assumed 5 0/100；fixed .5 max decel 2.20–4.69/mean |Δbrake| .0048 最低；PPO+physics 20k 500/500 但高 gain max decel 6.37**；**capped-prior：cap .30 80/100，cap .35/.40/.50 全 100/100；PPO+cap .40 20k 500/500，max decel 1.83–3.90（mean 1.86–3.84）、mean |Δbrake| .0045–.0061、reward -13.9..9.2**；**adaptive-prior：不切 throttle 时 adaptive 100/100、max decel 2.03–3.20，但 g_hat 1.77–2.89 非真实 gain、oracle true-gain 3.5–7.5 全 overshoot；stop intent 切 throttle 后 oracle true-gain 100/100、max decel 2.19–2.22、stop 60.1–61.4，adaptive g_hat 恢复 2.70–8.47**；**PPO+cut：no prior 380/500（2.5 0/100），adaptive+cut 500/500、max decel 1.78–3.13、stop 59.9–61.0、reward -14.7..-9.3；cut 单独不够，prior+cut 才低 gain 全覆盖**；**PPO+adaptive+cut 10 seeds 1000/1000、max decel 1.77–3.13；stop 延迟 ≤5 步 100/100、10 步 60/100、15 步几乎全失败，触发预算约 0.5 s**；**delay-aware PPO：0/2/5 步 500/500；10 步 382→405/500，gain 2.5 2→25/100、3.5 80/100，1.0 s 延迟仍救不回低 gain**；**early-trigger：adaptive early6 delay0/10 都 100/100、max 1.35–3.45；early3 delay10 92/100；fixed .5 early6 delay0 仅 60/100（高 gain 停太早）、delay10 100/100，固定 early margin 很脆**；**PPO+early6：20k × 5 seeds，delay0/10 都 1000/1000，max 1.08–2.72/1.69–3.32、reward -4.0/-8.9；early trigger 在学习策略上同样有效**；**PPO+early6 10 seeds：delay0/10 都 2000/2000、max 1.08–3.41；speed8 低 gain cap .5 即使无延迟也 0/20，cap .70+early8 才 100/100，需速度相关 cap**；**speed-adapt：cap .5/.5/.7 + early max(6,v×latency)，4/6/8 × delay0/5/10 全 900/900；PPO 8 m/s cap .70/early8 993/1000（delay10 gain2.5 93/100），规则更稳**；**PPO 8 m/s cap .75/early9：5 seeds 1000/1000，delay0/10 各 500/500，max 5.08、reward -16.4，补上 .70/8 的 7/500且更温和**；**decel penalty λ=0.5/2.0 与 λ=0 指标逐位相同，仅 reward 降低——scalar penalty 无效**；**8 m/s 硬参数 Pareto：cap .60/early12 规则 delay0/10 都 100/100、delay10 max 3.57；PPO 1000/1000、max 4.16，比 cap .75/early9 5.08 低；硬参数有效**；**速度自适应 v2：4/6 cap .50/early6，8 cap .60/early12，4/6/8 × delay0/5/10 全 900/900，8 m/s max 3.57；PPO 8 m/s cap .60/early12 10 seeds 2000/2000，delay10 max 4.68，规则更温和**；**envelope：10 m/s delay10 early15 100/max4.86；12 m/s delay10 early18+cap .90/1.0 100/max5.04；8 m/s early18 delay20 100/max4.50；延迟预算取决于预览距离**；brake-gain RMA：可辨识但不可执行（oracle/history≈nominal，feature ablation 忽略 gain）；α_brake=.5 后 nominal 全 gain 60/60、oracle 低 gain +1.9；下一步 PPO+adaptive 20k 5 seeds、RLS/显式纵向模型、cap/target Pareto、peak decel/jerk/stop-window cost、先验触发（target=0/停止线/前车）、10 seeds |
| P1 | 安全约束代码 | 课程式 dual-cost 仍崩（3 seeds reward 11.5–17.2/progress 10–13m，λ1 1.6–2.4）；下一步拉长单 cost 阶段 + 降 lateral 权重/eta，并分别归一化 A_c；PID 参数联合扫已有部分修复 |
| P2 | OmniSafe 真实库 | 0.5.0 PPOLag CPU smoke：SafetyPointGoal1 40k/2 epochs、EpRet -0.147/-0.009、EpCost 77.65/64.10、λ .036→.070、133s/308 FPS；仅链路；CLI/log-dir/numpy 坑已记录；仍不是 CARLA/IVFC |
| P2 | Offline safe RL | COptiDICE/PDCA/Semi-gradient DICE survey 完成；都需 `(s,a,r,c,s',done)` + 可靠 cost；r16 无碰撞/off-road 标签；**cost critic probe**：residual-only 30k cost step 0 → 退化；mixed cost step .129/.134、to-go 正样本 .410/.412 → R² .566/.651、Spearman .735/.827；**cost-penalized CQL**：λ=0/.5/1 reward 15.20/18.47/19.19、cost 31.2/39.6/45.1，λ↑同升，负结果；先做 cost 标签审计 + 补 failure 数据；COptiDICE 第一候选、Semi-gradient DICE 跟踪、PDCA 理论参考；排 P2/P3，当前仍在线 cost critic + shield |
| P1 | d3rlpy 真数据离线 | 合成 1,180 transitions → IQL/TD3+BC/CQL/Cal-QL 链路已跑通；加 case-level val（16/4）后 IQL/TD3+BC 5k 漂移、CQL/Cal-QL 5k 改善但慢 4–5×；BCQ/CRR r16-like smoke：BCQ val .0025/.0022，CRR 2k .735 未收敛/5k .00434；下一步真实 r16 + 每 1k val + 多 seed |
| P2 | Offline model-based | MOReL/MOPO/COMBO/RAMBO survey 完成；都需 `(s,a,r,s',done)` + 可靠 reward；r16 目前不满足；MOPO 第一候选、COMBO 工程简化候选；uncertainty calibration 2 seeds：clean .699/.753、lat .599/.405、head -.182/.717；**model-aug CQL**：real-only vs +20k 一步 model 指标完全一致（37.79/33.4/84.8），无收益；先做 holdout dynamics MSE + uncertainty-error 相关性，再做多步/策略内 rollout |
| P2 | FQL 离线候选 | arXiv:2502.02538（ICML 2025）；官方 JAX `seohongpark/fql`；BC flow + one-step distill + Q，alpha 关键；loss smoke finite；**multimodal bandit 3 seeds：BC .496，FQL alpha10 500 步 .730/Q .909，2000 步 .607/.191，alpha1 .501；Q 漂移/爆炸，早停必要**；**normalize_q_loss 对照：alpha10 qnorm 1500 .721/.869、2000 .657/.761（baseline .607/.191），Q 14–73→~1–2，但 500 仅 .520/.270；alpha1 qnorm .596/.480；仍 toy**；r16 无 reward/cost、d3rlpy 无 FQL；等 transitions 后做 PyTorch 小数据对照 ReBRAC/CQL；P2/P3 |
| P2 | Q-chunking 研究候选 | arXiv:2507.07969（NeurIPS 2025）；Li/Zhou/Levine；官方 JAX `ColinQiyangLi/qc`（MIT）；动作块空间 TD（h 步无偏回传）+ flow 行为约束（QC best-of-N / QC-FQL W2，h=1 即 FQL）；OGBench 总体 offline→online QC 52→86、QC-FQL 38→86 vs FQL 37→58；h=5 默认、h=10 最好、h=50 失败；**IVFC P2/P3**：与 BC chunk head 不同问题，但 r16 无 reward/transitions、h=5@10Hz=0.5s 开环与 stop/shield 冲突、无 cost；先做 chunked TD vs 1-step mock 对照 |
| P2 | DQC 研究候选 | arXiv:2512.10926（2025-12 preprint）；Li/Park/Levine；官方 JAX `ColinQiyangLi/dqc`（MIT）；解耦 critic chunk h=25 与 policy chunk ha=1/5：expectile 蒸馏 partial critic + best-of-N=32 抽取，V 用 quantile 隐式 backup，flow 只在短 chunk 做 BC；理论 OLC/BOV；6 个最难 OGBench GCRL 任务 DQC 98/92/34/92/96/83 vs SHARSA 83/64/34/19/1/64、QC 20/35/0/48/20/28；**蒸馏关键**（DQC 92 vs DQC-naïve 27 on c4）；batch4096/hidden1024/1M steps/100M–1B 数据；本地 loss smoke finite 0.50 s；**IVFC P2/P3**：比 Q-chunking 更贴合 per-step shield/反应性（ha=1/5 + 长 critic），但 r16 无 reward/transitions/cost、goal/数据规模/OLC/BOV 未验证；先做 mock/r16-like 小规模对照 |
| P2 | IRL / 奖励学习 | MaxEnt IRL（AAAI 2008）、AIRL（arXiv:1710.11248，对抗+shaping）、**IQ-Learn**（NeurIPS 2021 Spotlight，arXiv:2106.12142，单 Q 隐式 reward/policy，offline χ² Eq.12 等价 0-reward CQL；官方 repo research-only+专利）、**LS-IQ**（arXiv:2303.00599，平方正则=平方 Bellman error+有界 χ²，修 absorbing states，observation-only 逆动力学，MIT）；本地 toy GridWorld smoke：clean Pearson .84/AUC .99、noisy eps=.1 Pearson .30/AUC .83，IQ/BC 都 24/24，11.09 s；**IVFC P2/P3**：只能作 reward 诊断/辅助，不能替代 cost/collision 标签（无失败数据）、缺动作/dynamics、专家非最优、reward 歧义/dynamics-dependent；不接 CARLA |
| P2 | DSRL 研究候选 | CoRL 2025，arXiv:2506.15799；Wagenmaker/Nakamoto/Zhang/Park/Yagoub/Nagabandi/Gupta/Levine；官方 `ajwagen/dsrl`（未检测到 LICENSE；DPPO/SB3 forks；π0 steering `lasgroup/swissai-dsrl`）；冻结 diffusion/flow BC，在初始噪声空间做 RL（`a=π_dp^W(s,w)`）：DSRL-SAC（在线噪声空间 SAC）vs **DSRL-NA**（Q_A(s,a) TD + Q_W(s,w) 蒸馏 Q_A(s,π_dp(s,w)) + latent actor，可用 offline 数据，噪声 aliasing）；online 比 DPPO/IDQL 等 5–10× 样本效率；offline OGBench 10 任务约半数 SOTA（scene 88 vs FQL 76、cube-double 53 vs 36；antmaze-large 40 vs ReBRAC 91、cube-single 93 vs FQL 97）；真机 Franka 2/10→9/10、π0 Libero ≈20→≈100%；本地 bandit smoke base .490→steer 1.000，MSE .980→.026，Q_A Spearman .981，14.15 s；**IVFC P2/P3**：冻结 AutoMoT/flow + latent-noise RL 的高相关替代，但 r16 无 reward/transitions/cost、AutoMoT 噪声接口/10Hz 去噪延迟未知、steerability/许可不明、无 cost/shield；先 mock 同预算对照 residual PPO/SAC |
| P2 | HIQL 离线 GCRL 候选 | NeurIPS 2023，arXiv:2307.11949v4；Park/Ghosh/Eysenbach/Levine；官方 `seohongpark/HIQL`（MIT，JAX），新实现并入 `seohongpark/ogbench`（MIT）；action-free goal-conditioned IQL value（expectile τ=.7，goal future/random/current）+ high-level state-as-action 子目标 AWR（k=25/50/3）+ low-level AWR，全部从同一 V 抽取；γ=.99/β=1；AntMaze-large 88.2±5.3、Ultra 52.9±17.4、Kitchen-mixed 67.7±6.8、CALVIN 43.8±39.5；pixel Procgen/Visual AntMaze/Roboverse 最优；25% 动作标签接近 full；本地 loss smoke finite 0.54 s；**IVFC P2/P3**：reward-free/action-free 对应 r16 缺 reward/动作，但 low-level 仍需动作（逆动力学/代理）、确定性 dynamics 假设、goal/subgoal/10Hz k 需定义、无 cost/shield/driving、数据远端不可用；先做带噪声 value 的 goal-conditioned toy 对照 |
| P2 | 风险敏感 / CVaR 候选 | Tamar 2015 CVaR via Sampling（arXiv:1404.3862）、Chow 2015 CVaR MDP（arXiv:1506.02188）、Chow 2017 percentile risk constraints（arXiv:1512.01629）、Greenberg 2022（arXiv:2205.05138）、Keramati 2020（arXiv:1911.01546）；分布 critic：C51（arXiv:1707.06887）、QR-DQN（arXiv:1710.10044）、IQN（arXiv:1806.06923）、DSAC（arXiv:2004.14547 / 2001.02811）、TQC（arXiv:2005.04269）；CVaR 非时间一致、step-wise backup 近似有坑；本地 bandit smoke：safe mean .45/CVaR .38 vs risky mean .60/CVaR -1.00；mean critic 3/3 选 risky（.471/.615），quantile critic 3/3 选 safe（pred CVaR .399/-1.165 vs 真值 .380/-.999），4.34 s；**IVFC P2/P3**：适合 cost CVaR/p95/max decel/jerk 尾部评估与分布 critic 小实验；max decel 是极值不是 return，scalar decel penalty 已证负结果；r16 无可靠 cost 标签、驾驶随机/部分可观测、安全仍需 hard cap/early + cost critic + shield；不接 CARLA |
| P2 | DPPO 研究候选 | arXiv:2409.00588v3（2024-12）；Ren/Lidard/Ankile/Simeonov/Agrawal/Majumdar/Burchfiel/Dai/Simchowitz；官方 `irom-princeton/dppo`（MIT，Nvidia GPU/Python3.8/3.10）；两层 Diffusion Policy MDP（env MDP + denoising MDP，Gaussian 步 log-prob，reward 只在 k=0）；PPO clipped loss + γ_denoise^k + state-only value；最后 K' 步微调、DDIM 5 步（η=1 训练/η=0 评估）、cosine schedule + σ min clip、MLP 更稳/UNet Tp>Ta；结果：Gym/Kitchen/Robomimic/Furniture-Bench 强（Transport state >90%、首个 state/pixel >50%；One-leg 真机 80% vs Gaussian 0%、+aux BC 50%）；消融 state-only value/noise clip/少步数；本地 loss smoke finite 0.46 s（clip_frac .17–.19）；**IVFC P2/P3**：与 DSRL 互补的“改权重”路线，若 AutoMoT 可微 denoising 可微调；但 r16 无 reward、GPU/on-policy rollout、AutoMoT 接口/算力/无 cost/shield/benchmark 非驾驶；先同预算对照 DPPO vs DSRL vs residual（需 GPU 窗口），不接 CARLA |
| P3 | 偏好强化学习 / PbRL 候选 | Christiano 2017（arXiv:1706.03741，轨迹段 pairwise BT RM + RL + active query）、**PEBBLE**（ICML 2021，arXiv:2106.05091，active query + RM relabel replay + 无监督探索预训练）、**IPL**（NeurIPS 2023，arXiv:2305.15363，Hejna/Sadigh，离线无显式 reward，Q 直接学偏好）、DPO（arXiv:2305.18290）/IPO（arXiv:2310.12036）、InstructGPT RLHF（arXiv:2203.02155）、APReL（arXiv:2108.07259）；BT `P(i≻j)=σ(R_i-R_j)`；reward 只排序可辨识、reward hacking、标注 bias/噪声；本地 smoke（`preference_reward_model_smoke/`，3 seeds，CPU 4.24 s）：隐藏权重 [1,.4,.8,.3]；clean pair_acc .998/Pearson .999/regret .0006；sym flip .2 .983/.994/.0018；**comfort bias .2 .934/.966/.0130，comfort 权重 .40→.81**；**IVFC P3**：未来舒适/风格偏好 reward 或诊断，不替代 failure/cost 标签与 shield；r16 无偏好/动作/CARLA、标注 bias/reward hacking/query 成本；先 mock 合成偏好做 bias/noise 测试 |
| P3 | 探索 / 课程学习 | 探索：count/UCB/EX2（Bellemare 2016、Fu 2017）、NoisyNets（2018）、ICM（Pathak 2017）、RND（Burda 2019）、DIAYN（2019）、Plan2Explore（2020）、Go-Explore/Never Give Up（2019/2020）；课程：Bengio 2009、learning progress（Graves 2017/Portelas 2020）、GoalGAN（2018）、ADR（2019）、PLR（2021）；本地 `exploration_chain_smoke/`（12 状态链，3 seeds，0.48 s）：baseline 确定性 tie succ@25–500 全 0；random_tie 50 ep 1.00；ucb_count 100 ep 1.00；**IVFC P3**：sparse stop/seed 双峰先用任务先验（throttle=0+distance prior+early+cap，PPO 20k 500/500）/actionability/shield；探索 bonus/自动课程放 P3，安全关键任务 intrinsic reward/课程风险大；多 cost 课程已负结果；先 mock 稀疏事件再评估 |
| P3 | 多目标 RL / MORL | Pareto Q-learning（JMLR 2014）、**Envelope Q-learning**（NeurIPS 2019，arXiv:1908.08342，偏好条件向量 Q + envelope backup，`RunzheYang/MORL`）、**PGMORL**（ICML 2020，`mit-gfx/PGMORL`，多 PPO population + 预测器 + 演化）、MORL-Baselines、MGDA（arXiv:1810.04650）；MOMDP/向量 reward、Pareto 支配/前沿、supported vs unsupported；本地 `morl_pareto_front_smoke/`（3 seeds，CPU 1.08 s）：A(1,.2),B(.55,.55),C(.2,1),D(.3,.3)；向量 Q MAE .0026；linear w 只选 A/C（B 0/3，coverage .67，HV .3600）；ε-constraint 选 A/B/C（B 3/3，coverage 1.00，HV .4825=true）；**IVFC P3**：MORL 用于 hypervolume/coverage/Pareto 评估与偏好条件驾驶风格；安全（collision/off-road/红灯）必须是硬约束/cost+shield 不是可 trade-off 目标；无 r16 向量回报/动作/CARLA、无 GPU；不接 CARLA |
| P3 | 从观测模仿 / 逆动力学 | **BCO**（Torabi 2018, IJCAI, arXiv:1805.01954：探索带动作数据训 IDM `(s,s')->a` → observation-only 专家推断动作+BC）、**VPT**（Baker 2022, arXiv:2206.11795：小标注 IDM 给海量视频伪标注→BC）、**LAPO**（Schmidt & Jiang, ICLR 2024 spotlight, arXiv:2312.10812：纯观测学 latent actions/policies/world models/IDMs，少量动作或 online reward 微调）、GAIfO/IfO、LS-IQ observation-only IDM；本地 `bco_inverse_dynamics_smoke/`（2D point-mass，3 seeds，10.90 s）：det IDM expert MSE .0033/BC inferred .0041/oracle .0013/rollout dist .043 vs expert .035；noise .05 IDM .0182（~5.5×）/BC .0063/rollout .042；**IVFC P3**：针对 r16 动作缺失，但 IDM 需少量动作标注/CARLA/mock 对齐、驾驶随机/部分可观测 one-to-many、latent 需解码/验证、伪标注安全风险、不解决 reward/cost；第一版仍 BC/proxy action/residual+shield；不接 CARLA |
| P2/P3 | Off-Policy Evaluation（OPE） | DM/FQE、IS/PDIS/WIS/SNIPS、DR（Dudík 2011 arXiv:1103.4601 / 2015 arXiv:1503.02834 / Jiang & Li 2016）、MAGIC（Thomas & Brunskill 2016）、DICE/DualDICE（Nachum 2019 arXiv:1906.04733；Yang 2020 arXiv:2007.03438）、高置信 OPE、OPE benchmark/COBS（Voloshin arXiv:1911.06854，`clvoloshin/OPE-tools`）；本地 `ope_contextual_bandit_smoke/`（3 seeds×200 reps，0.28 s）：true .6300；DM misspec bias -.281/-.280/-.279（RMSE ~.282）；p_b .5/.1/.05：IPS std .032/.075/.112，SNIPS .030/.053/.075，DR .022/.037/.054，bias ~-.002；**IVFC P2/P3 评估工具**：可离线筛选候选/校准 Q-ranking，但需 reward/动作/propensity/support；r16 缺这些+失败数据，无法估计稀有安全事件；第一版仍闭环 mock/CARLA+Pareto/comfort/shield；不接 CARLA |
| P3 | iLQR / DDP / 轨迹优化 | DDP（Mayne 1966）、iLQR/iLQG（Todorov & Li 2005）、control-limited DDP/boxQP（Tassa 2014）、online trajectory optimization/MPC（Tassa 2012；Mayne 2000）、AL-iLQR/ALTRO（Howell 2019）；本地 `ilqr_double_integrator_smoke/`（2D double integrator+软障碍，4 初始轨迹，0.74 s）：J 1280→271.90、goal pos err .046、final speed .206、min_obs_dist .687<R=.8（软罚穿透）、max|u|=1.0（边界命中）；**IVFC P3**：已知/可微车辆模型下可做专家轨迹/舒适规划/低维 MPC/warm start；但缺 dynamics/动作模型、驾驶非凸/接触/延迟、实时计算/GPU/adapter、约束安全风险；软罚/clip 非硬约束，仍需 shield；不接 CARLA |
| P2 | 统计评估 / rliable | **Deep RL at the Statistical Precipice**（NeurIPS 2021 Outstanding Paper，arXiv:2108.13264；`google-research/rliable` Apache-2.0）；IQM/median/mean、stratified bootstrap 95% CI、probability of improvement、performance profiles、score distributions；Henderson 2018（arXiv:1709.06560）、Colas 2018（arXiv:1806.08295）；本地 `rliable_eval_smoke/`（3 methods×20 tasks×10 seeds×3 worlds，0.12 s）：spiky_high mean .726/median .817/IQM .817/catastrophic .142/survive .598；consistent mean **.777**/median .775/IQM .776/catastrophic 0/survive .332；`P(IQM_spiky>consistent)=1.000`；**IVFC P2 方法学**：未来结果报 IQM/median+CI+P(A>B)+failure rate/max decel/p95/Pareto；旧 20k/10ep vs 50k/20ep 不混比；3 seeds CI 宽；IQM 隐藏尾部失败；不接 CARLA |
| P2 | EDAC 离线对照 | CORL `edac.py` loss smoke 通过（随机 10/3、5 critics、100 updates、finite；q_policy_std .124/q_random_std .131）；d3rlpy 无 EDAC；下一步 r16-like transitions 上比较 CQL/Cal-QL 的 val/Q-ranking/uncertainty |
| P3 | model-based MPC | 32k transitions、MLP dynamics；base 80.3→random 82.7→CEM 83.2→3-model ens 85.5（pess 85.1），10/10 arrival、0 off-road；ensemble +2.3 但仍远低于 PPO 92.9；下一步 PETS/MBPO/TD-MPC2 或 DAgger |
| P1 | BC+residual 约束 | L2 penalty 3 seeds 81.7±1.6；平滑、推理端 EMA、filter-aware、物理 jerk 均无稳健收益；下一步更小 γ/jerk as cost、更长训练、5 seeds、20–30 eval episodes；仍 mock |
| P2 | Tianshou smoke | 离线 DiscreteCQL + ContinuousCQL + TD3+BC + continuous BCQ + DiscreteCRR + DiscreteBCQ 已跑通（随机数据，1k updates）；online SAC Pendulum 3k/11.5s，best -1150（仅链路）；SAC mock 50k × 3 seeds **86.32±0.45**，低于 SB3 SAC 5 seeds 90.38±1.23、PPO 5 seeds 92.28±1.04；Tianshou 不优先 |
| P2 | SB3 SAC 预算修正 | 50k/seed、每 10k eval 20 episodes、5 seeds：**90.38±1.23**（88.54–91.88，4/5 best 在 50k、seed3 40k）；旧 77.3 是 20k/10-episode 基线；SAC 需 30k–50k 才到 90+，仍低于 PPO 92.28 |
| P2 | Strong-base 5-seed 排序 | PPO α=.15 92.28±1.04（单次 50k；同 best-of-5 92.46±0.71，~23.5 s/seed）> SB3 SAC 90.38±1.23（~245 s/seed）> Tianshou SAC 86.32±0.45 > base 80.3；同 best-of-5 PPO 高 +2.1、快约 10×；eval progress ~100（off-road 未单独记录） |
| P2 | Weak-base 统一协议 | PPO α=.25 5 seeds 58.42±10.75（单次）/59.12±9.31（best-of-5）；SAC α=.25 5 seeds **85.83±0.92**（85.23/86.54/86.70/84.31/86.37，5/5 best 在 50k），比 PPO best-of-5 高 +26.7；base 28.0；**50k 下 weak→SAC 成立**；旧 75.5/54.8 是 20k/10ep 低估 |
| P2 | TorchRL 配置 | 用官方 SOTA 配置或 SAC/DQN trainer 重跑；当前 PPO smoke 未学习 |
| P3 | gSDE/探索平滑性 | 3 seeds/50k：gaussian 94.1±0.7/lat .054/act_diff .0036/jerk .0009 vs gsde4 87.9±4.6/lat .23、gsde8 84.8±2.3/lat .31；确定性 eval 无平滑收益，暂不作为默认 |
| P3 | RLlib smoke | 2.40 PPO CPU：CartPole 20k return 82.24/12.0s；Pendulum 10k -1308/7.8s；`ray[rllib]` 需另装 CPU torch；新 API stack；仅链路，不作第一栈 |
| P3 | ElegantRL smoke | 0.3.6 PPO CPU：Pendulum 8k avgR -849~-1490/2.6s；gym 0.25.2/numpy 1.26；旧 Gym API；仅链路，只在 Isaac Gym/REDQ 时评估 |
| P3 | SBX JAX smoke | sbx-rl 0.24.0 / jax 0.6.2 CPU；PPO Pendulum 5k 2.9s；plain `sbx` 是 StudyBox，0.28.0 需 tfp-nightly；仅链路，不作性能/第一栈 |
| P3 | 动作空间裁剪 | speed-tracking 2D 94.6±0.4/lat .042 vs 3D 94.1±0.7/lat .054，brake=0；brake-required 仍 3D；下一步 brake gate/真实 brake 使用率 |
| P3 | 轨迹生成/规划 | Trajectory Transformer（离散 token+beam search）、Diffuser（整段轨迹扩散）、Decision Diffuser（return/constraint-conditioned diffusion policy）survey 完成；都需要 return/约束标签，采样/beam 慢、无硬安全保证；r16 观测维度高/闭环实时性差；只做 tiny CPU 重建/延迟探针，不替换 PPO/SAC |
| P3 | 分层 RL | Option-Critic/FeUdal/HIRO/HAC survey 完成；HIRO 是首选参考（off-policy+relabel），Option-Critic 易 termination collapse，FeUdal goal 不可解释，HAC 复杂；**HRL-lite speed option**：3 seeds 全塌缩到固定 6、无动态切换；IVFC 优先规则高层+residual 低层，HRL 放二期；需更丰富 option（lane/route/换道/停车）+ 更强低层 |
| P3 | CleanRL SAC/TD3 smoke | 5k Pendulum：SAC SPS 268→249/last -1~-530；TD3 431→412/last -875~-1134；`PYTHONPATH` + `--no-cuda`；仅链路，不作性能 |
| P2 | 3090 资源预算 | AutoMoT 推理 + CARLA 渲染显存/时延；确认空闲后串行短测 |
| P3 | GRPO 接入评估 | 对照 `ivfc_grpo.py` 的 RolloutEnv 接口，列缺口，不直接训练 |

## 关键决策 / 备忘

- **不把 CARLA 当 Gym 现成环境**：所有框架都需要自建 wrapper；官方 fixed-rig 是 Docker/gRPC case runner，第一版用 mock env 验证算法，闭环 adapter 单独设计。
- **不直接用 r16 做 CQL/IQL 训练并宣称有效**：数据只有专家轨迹、无奖励/碰撞/覆盖，必须先构造转移并明确假设。
- **动作设计按任务裁剪**：brake-required 用 3 维 `throttle/brake/steer`；纯 speed-tracking 用 2 维 `throttle/steer`（brake_mean=0，2D 94.6±0.4 vs 3D 94.1±0.7）；不要在所有任务固定 3 维；decision token 只作为高层选项/辅助输入，不作为第一版 RL 动作。
- **轨迹生成/规划的边界**：Trajectory Transformer（arXiv:2106.02039）用离散 token+GPT+beam search；Diffuser（arXiv:2205.09991）用整段轨迹扩散+引导；Decision Diffuser（arXiv:2211.15657）用 return/constraint-conditioned diffusion policy。三者都是离线轨迹生成/规划器，不是 policy；需要 return/约束标签，采样/beam 慢，无硬安全保证。r16 缺 return/cost、观测维度高、闭环 10Hz 不现实；TT P3、Diffuser P2/P3，只做 tiny CPU 重建/延迟探针；第一版仍 BC/ACT/DT 动作头 + PPO/SAC residual + shield。
- **分层 RL 的边界**：Option-Critic/FeUdal/HIRO/HAC survey 完成；HIRO 是 HRL 首选参考（off-policy+subgoal relabel），Option-Critic 易 termination collapse，FeUdal latent goal 不可解释，HAC 多层/稀疏但复杂。IVFC 优先“规则高层（route/decision token）+ residual 低层”，不要先端到端学 option；flat residual PPO/SAC + shield 仍是第一版。**HRL-lite speed option 3 seeds 全塌缩到固定 6**；若做 HRL，先 mock 更丰富的 lane/route/换道/停车 option + 更强低层，再联合微调；安全要跨层评估。
- **安全层是 shield，不是 RL 的一部分**：RL 输出先经过互斥/速率限制，再经 SafetyMonitor；避免训练时学会“依赖安全层擦屁股”。
- **Offline safe RL 的边界**：COptiDICE/PDCA/Semi-gradient DICE 都需要 `(s,a,r,c,s',done)` 和可靠 cost 标签；r16 目前没有碰撞/off-road cost 标签，只有专家轨迹/特征，不能直接套。第一版仍在线 cost critic + Lagrangian + shield；offline safe 排 P2/P3。先做 cost 标签审计（来源/阈值/覆盖率/正样本比例）和 cost critic holdout；COptiDICE 有 cost 后第一候选，Semi-gradient DICE 跟踪，PDCA 理论参考。评估必须同时看 reward/cost/violation/Pareto，不能只看 reward。**本地 cost critic probe**：residual-only 30k cost step 0 → cost-to-go 全 0、critic 退化；mixed failure data cost step 13%、cost-to-go 正样本 41% → cost R² .566/.651、Spearman .735/.827，reward R² .927/.937——**瓶颈是 cost 覆盖，不是 critic 架构**；mixed 分布不代表 r16，仍需真实 failure 数据。**本地 cost-penalized CQL**：weak-base 19.7k、CQL 3k、λ=0/.5/1 → reward 15.20/18.47/19.19、cost 31.2/39.6/45.1，λ↑ reward/cost 同升；**naive `r-λc` 不是 offline safe 可行路径**，需要 cost critic + dual/COptiDICE。
- **OmniSafe 真实库的边界**：0.5.0 PPOLag 在 SafetyPointGoal1-v0 40k/2 epochs CPU 133 s/308 FPS；EpRet -0.147/-0.009、EpCost 77.65/64.10、λ .036→.070；链路正常，但 2 epochs 远未收敛，且 Safety-Gymnasium/MuJoCo 不是 CARLA/IVFC。CLI 用 `--env-id`、log-dir 绝对路径、至少 40k steps、numpy 1.26.4；只作参考实现，不替换本地 mock 安全实验。
- **RMA/history adaptation 的边界**：history encoder 适合估动力学/环境参数（drag、brake/steer gain、latency、载荷）；mock drag 已 3 seeds 验证（MAE 0.0005，闭环≈oracle，200k；50k 是假负结果）；steer gain 也可估（MAE 0.034）但闭环收益仅 +0.1–0.4、逐 seed 不一致，**可辨识 ≠ 值得适应**。敏感性矩阵：max_accel 1.5× drop 36.6、drag .30 drop 31.5、steer .70 drop 0.4、max_decel 0（策略 brake=0）；combo_worst drop 100.2 但仍 60/60 arrival，评测不能只看完成率。brake-required stop 任务：brake gain 2.5/3.5 全 overshoot、≥5 全 success、base 0/20——所以 max_decel 的零影响是任务依赖，不是物理不重要。**SAC α=.25 20k × 3 seeds 在所有 gain（2.5–7.5）都 60/60 success**，stop 63.8/61.3/58.9/57.4/56.6、brake_mean .085→.048；**同预算/α PPO 20k 只有 200/500（α=.25，2/5 seeds）或 0/300（α=.15），50k 380/500，100k 500/500（seed4 恢复），SAC 20k 300/300**；PPO 失败是 seed 级双峰（不刹车/刹太晚），但 100k 能全恢复，说明是预算/探索而非无能力；**stop 后固定 brake 先验（bias .25/.50）把 PPO 20k 直接拉到 500/500**，固定规则 bias .5 单独也 100%。**距离先验 t58/60/62（assumed 2.5）也 100%，但停得准≠停得舒服：fixed .5 的 max decel/mean |Δbrake| 更低；assumed 5.0 全 overshoot；PPO+physics 20k 500/500 但高 gain max decel 6.37**。**brake cap .40 把规则/PPO 都保持 100%，max decel 降到 3.94/3.90；cap .30 欠刹 80/100。** **adaptive effective-gain 先验也 100%，init 4.0/6.0 cap .5 的 max decel 2.03–3.20；但 g_hat 只 1.77–2.89，不是物理 gain；true-gain oracle 反而欠刹——根因是低速 base throttle creep 压过小 brake，env 互斥把 brake 清零。stop intent 切 throttle 后 oracle true-gain 100/100、max decel 2.19–2.22，g_hat 恢复 2.70–8.47。** brake-required 优先“规则/先验 + residual”或 SAC 20k；纯 PPO 无先验约需 100k。**PPO 20k 消融：no prior+cut 380/500（2.5 0/100），adaptive+cut 500/500；10 seeds 1000/1000、max decel 1.77–3.13；cut 和 prior 缺一不可。** **stop 触发延迟 ≤5 步（0.5 s）100/100，10 步仅高 gain、整体 60/100，15 步几乎全失败；fixed/adaptive 曲线几乎一样，延迟是触发层约束。** **delay-aware PPO 只把 10 步 382→405/500（2.5 2→25/100），不能创造停车距离；必须提前 0.5–1 s 触发/降速。** **early 6 m（约 1 s）+ adaptive distance prior 在 delay 0/10 都 100/100，max 1.35–3.45；fixed .5 + early6 无延迟仅 60/100，固定 bias 的 early margin 必须匹配延迟，很脆。** **PPO+early6 在 delay 0/10 都 1000/1000，max 1.08–3.32、reward -4.0/-8.9；early trigger 在学习策略上同样有效。10 seeds 已是 2000/2000。** **速度泛化有边界：4/6 m/s cap .50/early6 够；8 m/s 低 gain 即使无延迟也 0/20，cap .70+early8 才 100/100。`v×latency` 只解决时机，不解决制动力；需速度/增益相关 cap。** **speed-adapt 规则（cap .5/.5/.7 + early max(6,v×latency)）在 4/6/8 × delay0/5/10 全 900/900；PPO 8 m/s 993/1000，规则仍是边界处更稳的 fallback。** **PPO 8 m/s cap .75/early9 已 5 seeds 1000/1000（delay0/10 各 500/500，max 5.08、reward -16.4），补上 .70/8 的 7/500。** **decel penalty λ=0.5/2.0 与 λ=0 指标逐位相同，仅 reward 降低；naive scalar penalty 无效。** **8 m/s 硬参数 Pareto：cap .60/early12 规则 100/100（delay10 max 3.57）、PPO 5 seeds 1000/1000（max 4.16），比 cap .75/early9 5.08 明显低；更早触发 + 较低 cap 是有效舒适性杠杆。** **FQL（Flow Q-Learning，ICML 2025）是 P2/P3 离线候选：BC flow + one-step distill + Q，适合多峰动作/one-step 10Hz；但 r16 无 reward/cost、官方 JAX/OGBench、d3rlpy 无实现。** **本地 multimodal bandit 3 seeds：BC .496；FQL alpha10 500 步 .730/Q Spearman .909，2000 步退化 .607/.191；alpha1 仅 .501。alpha 关键、Q 会漂移/爆炸，必须早停/Q 约束；不是 r16/CARLA。** **FQL normalize_q_loss 对照：alpha10 + qnorm 把训练 Q 从 14–73 压到 ~1–2，2000 步 .657/.761（baseline .607/.191），但 500 步更慢 .520/.270、峰值在 1500 步 .721/.869；alpha1+qnorm 仅 .596/.480；qnorm 是必要非充分，仍要 alpha/早停。** **Q-chunking（NeurIPS 2025，arXiv:2507.07969）是 FQL 的 chunk 动作空间扩展：chunk critic + h 步 TD 无偏回传 + flow 行为约束（QC best-of-N / QC-FQL W2）；OGBench 总体 offline→online 38→86 vs FQL 37→58；h=5 默认，h=50 失败。IVFC 仅 P2/P3：与 BC chunk head（first-action MSE 变差）不是同一问题，但 r16 无 reward/transitions、0.5 s 开环与 stop≤0.5s/per-step shield 冲突、无 cost；先做 chunked TD mock 对照，不接 CARLA。** **DQC（Decoupled Q-Chunking，arXiv:2512.10926，2025-12 preprint）把 critic chunk h 与 policy chunk ha 解耦：chunk critic h=25 做长 backup，partial critic 用 expectile 蒸馏自长 chunk critic（近似 max over completion），value 用 quantile 隐式 backup，短 chunk flow BC + best-of-N=32 抽取；6 个最难 OGBench GCRL 任务 10 seeds：DQC 98/92/34/92/96/83 vs SHARSA 83/64/34/19/1/64、QC 20/35/0/48/20/28，DQC-naïve 27/40/3/80/33/33（蒸馏 partial critic 关键）；ha 按环境调（cube ha=5，humanoidmaze/puzzle-4x6 ha=1 更好）；理论 OLC/BOV。对 IVFC 比 Q-chunking 更贴合 per-step shield/反应性（短策略 + 长 critic），但 r16 无 reward/transitions/cost、goal/数据规模（100M–1B、1M steps）/OLC/BOV 未验证，仍 P2/P3；本地 loss smoke 0.50 s finite 仅链路；不接 CARLA。** **IRL/奖励学习（MaxEnt IRL/AIRL/IQ-Learn/LS-IQ）是 r16 缺 reward 的研究性辅助，不是默认路线：IQ-Learn 单 Q 非对抗（NeurIPS 2021，official research-only+专利），offline χ² 目标 Eq.12 等价 zero-reward CQL，r=Q−γV(s')；LS-IQ（2023，MIT）修正 absorbing states 并支持 observation-only 逆动力学。本地 5×5 GridWorld smoke：IQ/BC 都 24/24 到 goal，clean 隐式 reward Pearson .84/AUC .99，noisy eps=.1 Pearson .30/AUC .83，goal_gap 正，11.09 s；仅 toy。IVFC 最大风险：专家控制器不等于 IRL 最优、r16 无原始动作/dynamics 信息、无碰撞/off-road 失败数据（不能生成 cost）、reward 只排序可辨识且 dynamics-dependent；只能做 reward 诊断/辅助，不能替代 failure 数据 + cost critic + shield；P2/P3，不接 CARLA。** **DSRL（CoRL 2025，arXiv:2506.15799）是冻结 diffusion/flow BC 的 latent-noise 空间 RL：不改 base 权重/不 BPTT，`a=π_dp^W(s,w)`；DSRL-SAC 直接在噪声空间 SAC，DSRL-NA 用 Q_A(s,a)+蒸馏 Q_W(s,w)+latent actor（可吃 offline 数据、噪声 aliasing，约 2× 样本效率）。论文 online Robomimic/Gym 5–10× 样本效率、offline OGBench 约半数 SOTA（但 antmaze-large 40 vs ReBRAC 91、cube-single 93 vs FQL 97）、真机 Franka 2/10→9/10、π0 Libero 20→100%；本地多峰 bandit smoke：冻结 flow base success .490→DSRL steered 1.000，MSE good .980→.026，Q_A Spearman .981，14.15 s（toy）。IVFC 与“冻结 AutoMoT + 小 RL 策略”高相关，可作 residual PPO/SAC 之外的 latent steering 候选；但 r16 无 reward/transitions/cost、AutoMoT 确定性噪声接口/10Hz 去噪延迟未知、探索受 base steerability 限制、无 cost/shield、benchmark 非驾驶、官方 repo 未检测到 LICENSE；P2/P3，不接 CARLA。** **HIQL（NeurIPS 2023，arXiv:2307.11949v4）是 offline goal-conditioned 层次 RL：action-free IQL value（无任务 reward/动作）+ high-level state-as-action 子目标 AWR + low-level AWR，同一 V 抽取；AntMaze-large 88.2/Ultra 52.9/Kitchen-mixed 67.7/CALVIN 43.8（8 seeds），25% 动作标签接近 full，pixel Procgen/Visual AntMaze/Roboverse 最优；本地 random tensor loss smoke：value .098→.041、high AWR 1.478→.116、low AWR 1.128→.944，0.54 s（仅链路）。对 IVFC：reward-free + action-free(value/high) 贴合 r16 缺 reward/动作，层次子目标贴合 route/决策高层+低层；但 low-level 仍需动作标签（r16 无原始控制需逆动力学/代理）、action-free value 仅确定性 dynamics 无偏（驾驶随机/部分可观测会过估）、goal/subgoal 定义与 10Hz k=25=2.5s 需重调、无 cost/shield/driving、官方 MIT 但 JAX；P2/P3，不接 CARLA。** **风险敏感 RL/CVaR/分布 critic（Tamar 2015 CVaR via Sampling；Chow 2015/2017 CVaR/percentile 约束；Greenberg 2022；Keramati 2020；C51/QR-DQN/IQN/DSAC/TQC）：CVaR 静态 coherent 但序贯非时间一致，step-wise CVaR backup 有坑；seq CVaR 梯度/增广状态/primal-dual 方差大；分布 critic 可估 mean/VaR/CVaR 但不自动风险厌恶；IVFC 的 max decel/jerk 是轨迹极值不是可加 return；本地两臂 bandit smoke（safe mean .45/CVaR .38 vs risky mean .60/CVaR -1.00）：mean critic 3/3 选 risky（Q .471/.615），quantile critic 3/3 选 safe（pred CVaR .399/-1.165 vs 真值 .380/-.999），4.34 s（toy，非官方代码）。IVFC 仅 P2/P3 评估/尾部约束补充（cost CVaR、p95/max decel/jerk、分布 critic、CVaR+Lagrangian），不能替代 hard cap/early + cost critic + shield；r16 无可靠 cost 标签、scalar decel penalty 已证负结果、评估须报 success/arrival/max decel/p95/jerk Pareto；不接 CARLA。** **DPPO（arXiv:2409.00588v3，MIT `irom-princeton/dppo`）是微调 diffusion policy 权重的 PPO 框架：两层 Diffusion Policy MDP（inner denoising + outer env，reward 仅 k=0）、Gaussian step log-prob、denoising discount γ_denoise^k、state-only value；best practices：只微调最后 K' 去噪步、DDIM 5 步（η=1 训练/η=0 评估）、σ min clip、MLP/UNet；Gym/Kitchen/Robomimic/Furniture-Bench 强，Robomimic Transport state >90%、首个 state/pixel >50%；One-leg zero-shot 真机 80% vs Gaussian 0%（+aux BC 50%）；本地随机构造 loss smoke：ratio .992–1.011、clip_frac .168–.188、finite 0.46 s。与 DSRL 互补（改权重 vs 冻结噪声 steering）。IVFC 若 AutoMoT 暴露可微 denoising steps，可试最后 K'+DDIM5+PPO 微调；但 r16 无 reward/transitions、无 GPU 窗口/CARLA、AutoMoT 可微接口未知、无 cost/shield、benchmark 非驾驶；P2/P3，不接 CARLA。** **偏好强化学习/PbRL（Christiano 2017、PEBBLE 2021、IPL 2023、DPO/IPO）是从 pairwise 轨迹偏好学 reward/策略的路线：BT 模型、active query/relabel replay、离线无显式 RM（IPL）、偏好直接优化（DPO）；本地 4 维合成 segment reward-model smoke（3 seeds，4.24 s）：隐藏权重 [1,.4,.8,.3]；clean pair_acc .998/Pearson .999/regret .0006、probe [1,.41,.83,.31]；symmetric flip 20% .983/.994/.0018（主要衰减 scale）；**comfort bias 20% .934/.966/.0130（~22× regret），comfort 权重 .40→.81**。对 IVFC 是 P3 研究候选（未来舒适/风格偏好 reward/诊断），不是第一版；r16 无偏好标签/原始动作/CARLA，偏好数据不能替代 collision/off-road cost 标签；需防标注 bias/reward hacking/query 成本，先 mock 合成偏好做鲁棒性测试；不接 CARLA。** **探索/课程学习（2026-12-15）：count/UCB/EX2、NoisyNets、ICM、RND、DIAYN、Plan2Explore、Go-Explore；课程 learning progress/GoalGAN/ADR/PLR。本地 12 状态稀疏链 smoke（tabular Q-learning，3 seeds，0.48 s）：baseline 确定性 tie succ@25–500 全 0.00（状态0 self-loop）；random_tie 50 ep 1.00；ucb_count 100 ep 1.00（非 RND/ICM）。IVFC 稀疏 brake PPO seed 双峰已被任务先验（throttle=0+distance prior+early+cap）解决（PPO 20k 500/500、10 seeds 1000/1000；SAC 20k 300/300），actionability/先验/shield 优于探索 bonus；多 cost 课程式训练失败；安全关键任务探索 bonus/自动课程风险高，排 P3；仍不接 CARLA。** **多目标 RL/MORL（2026-12-15）：MOMDP 向量 reward/Pareto 前沿；linear scalarization 只 supported，B=(.55,.55) 这种非凸非支配点需 Chebyshev/ε-constraint/随机化；Pareto Q（JMLR 2014）、Envelope Q-learning（NeurIPS 2019，arXiv:1908.08342，偏好条件向量 Q）、PGMORL（ICML 2020，多 PPO population+预测器）、MORL-Baselines、MGDA。本地 4 动作 2 目标 bandit smoke（3 seeds，1.08 s）：向量 Q MAE .0026；linear 只选 A/C（B 0/3，coverage .67，HV .3600）；ε-constraint 选 A/B/C（B 3/3，coverage 1.00，HV .4825=true）。IVFC P3：用 hypervolume/coverage/Pareto 评估(progress/comfort/safety)和偏好条件策略族；安全必须硬约束/cost/shield 不能 trade-off；无 r16 向量回报/动作/CARLA/GPU；第一版仍 scalar reward+硬 cap/early+cost critic+shield+Pareto 指标；不接 CARLA。** **从观测模仿/逆动力学/潜在动作（2026-12-15）：BCO（Torabi 2018，arXiv:1805.01954）探索动作数据→IDM→observation-only 专家伪动作→BC；VPT（Baker 2022，arXiv:2206.11795）小标注 IDM→海量视频伪标注→BC；LAPO（Schmidt & Jiang，ICLR 2024 spotlight，arXiv:2312.10812）纯观测学 latent actions/latent policies/world models/IDMs，小标注或 online reward 微调。本地 2D point-mass BCO smoke（3 seeds，10.90 s）：det IDM expert MSE .0033/BC inferred .0041/oracle .0013/闭环 dist .043 vs expert .035；stochastic noise .05 IDM .0182（~5.5×）/BC .0063/闭环 .042（PD toy 不敏感）；仅 toy。IVFC P3：r16 动作缺失的候选路线，但 IDM 需少量动作标注（CARLA/mock/日志）且域一致；LAPO 可从 state-only 预训练 latent action 但需解码到 3 维控制/验证；驾驶随机/部分可观测 one-to-many、伪标注动作安全风险、不解决 reward/cost；无 r16 数据/CARLA/GPU；不接 CARLA。** **Off-Policy Evaluation（OPE，2026-12-15）：DM/FQE、IS/PDIS/WIS/SNIPS、DR（Dudík 2011/2015、Jiang & Li 2016）、MAGIC、DICE/DualDICE（Nachum 2019 arXiv:1906.04733；Yang 2020 arXiv:2007.03438）、COBS/OPE-tools（Voloshin arXiv:1911.06854）。support/overlap 是硬前提；DM 低方差但 misspec bias；IS 无偏但方差大；SNIPS/WIS 小样本有偏；DR 双稳健需正确 propensity+support；DICE behavior-agnostic 但超参/函数逼近敏感；OPE 估期望回报不能替代安全/稀有事件/闭环。本地 contextual bandit smoke（600 est/设置，0.28 s）：true .6300；DM misspec bias -.28/RMSE .282；p_b .5/.1/.05：IPS std .032/.075/.112，SNIPS .030/.053/.075，DR .022/.037/.054（bias ~-.002）。IVFC P2/P3 评估工具：mock/日志上离线筛选/校准 val/Q-ranking；r16 缺 reward/动作/propensity/support 与失败数据，不能证明安全；第一版仍闭环 mock/CARLA+Pareto/comfort/safety+shield；不接 CARLA。** **iLQR/DDP/轨迹优化（2026-12-15）：DDP（Mayne 1966）、iLQR/iLQG（Todorov & Li 2005，Gauss-Newton 忽略 f 二阶导）、control-limited DDP/boxQP（Tassa 2014）、online MPC（Tassa 2012；Mayne 2000）、AL-iLQR/ALTRO（Howell 2019）；在已知/学习确定性 dynamics+显式 cost 下做有限时域局部最优控制（反向 Riccati+前向线搜索），与 PETS/MBPO/TD-MPC2/DreamerV3 采样/actor-critic 互补。本地 2D double integrator+软障碍 smoke（4 初始轨迹，0.74 s）：J 1280→271.90（std 0）、goal pos err .046、final speed .206、min_obs_dist .687<R=.8（软罚穿透）、max|u|=1.0（边界命中）、45 iter；仅 toy，非 control-limited DDP/约束求解器。IVFC P3：可作已知/可微车辆模型下专家轨迹/舒适规划/低维 MPC/warm start；但缺可靠 dynamics/动作/实时闭环/GPU、驾驶非凸/延迟/接触、软罚不保证安全；第一版仍 PPO/SAC residual+硬 cap/early+shield；不接 CARLA。** **统计评估/rliable（2026-12-15）：Agarwal et al. NeurIPS 2021 Outstanding Paper arXiv:2108.13264，`google-research/rliable` Apache-2.0（IQM/median、stratified bootstrap CI、probability of improvement、performance profiles、score distributions）；Henderson 2018 arXiv:1709.06560、Colas 2018 arXiv:1806.08295。本地合成 score matrix smoke（3 methods×20 tasks×10 seeds×3 worlds，0.12 s）：spiky_high mean .726/median .817/IQM .817/catastrophic .142/survive≥.8 .598；consistent mean .777/median .775/IQM .776/catastrophic 0/survive .332；low .548；P(IQM_spiky>consistent)=1.000；mean 与 IQM 排序相反且 IQM 隐藏尾部灾难。IVFC P2 方法学：新结果报 mean/median/IQM + stratified bootstrap 95% CI + P(A>B) + catastrophic/failure rate/performance profile + max decel/p95/jerk/Pareto；旧 20k/10ep vs 50k/20ep、best-of-5 vs 单次分开；3 seeds 不足；toy 只标链路；不接 CARLA。** **速度自适应 v2（4/6 cap .50/early6，8 cap .60/early12）在 4/6/8 × delay0/5/10 全 900/900，8 m/s max 3.57；PPO 8 m/s 10 seeds 2000/2000，但 delay10 max 4.68，规则 v2 仍是舒适 fallback。** **延迟预算取决于预览距离：early6 时 0.5 s，early18 可覆盖 2.0 s（8 m/s delay20 100/100 max4.50）；10 m/s delay10 early15 100/max4.86；12 m/s delay10 需 early18+cap .90/1.0 才 100/max5.04。** 下一步 14/16 m/s、预览不足、jerk/stop-window；不要只看 success。**brake-gain RMA：history 可估（MAE 0.04–0.9），但 α=.15 时 oracle/history≈nominal、feature ablation 忽略 gain；α_brake=.5 后 nominal 全 gain 60/60、oracle 低 gain +1.9，说明 actionability 首先是刹车权限问题**。RMA 准入 = 可辨识 + 可执行；先做敏感性矩阵和 actionability/权限检查，只对两者都满足的参数做 adaptation。绝对 lateral bias 与初始横向误差混叠，单条 ego 历史不可辨识，必须用 reset 校准/相对车道感知/外部参考。heading bias 可辨识，可单独在线估。
- **gSDE / 探索平滑**：gSDE（Raffin 2021）是训练期探索/磨损工具，不是免费的最终策略提升；mock 上 gaussian 94.1/lat .054/act_diff .0036 vs gsde4 87.9/lat .23、gsde8 84.8/lat .31，确定性 eval 更差。第一版不用；若真实训练动作抖动/磨损是主因，再试 gSDE-8 + 训练期 continuity cost，并调 `sde_sample_freq/full_std/log_std_init/use_expln`。
- **RLlib 2.40 的边界**：`ray[rllib]` 不自动装 torch，需先装 CPU torch；2.40 默认新 API stack，结果取 `result["env_runners"]["episode_return_mean"]`。CPU smoke：CartPole 20k return 82.24/12.0 s、Pendulum 10k -1308/7.8 s，链路正常；但依赖重、API 变动大、自定义 env/module 成本高，仍不是 IVFC 第一栈。只有多 CARLA/分布式采样/多智能体需求时才评估迁移，单实例先用 SB3。
- **ElegantRL 0.3.6 的边界**：直接装会拉 CUDA torch 2.14.1 + cuda-toolkit（数 GB）；必须先装 CPU torch，再 `--no-deps`。代码 assert `gym<=0.25.2`（metadata 写 0.26.2），gym 0.25.2 需 numpy 1.26.4、旧 reset/step API。CPU smoke：Pendulum 8k avgR -849~-1490、2.6 s，链路正常；但 API/依赖迁移成本高、无离线 IQL/CQL，Isaac Gym 并行才是它的优势。单卡 CARLA 仍用 SB3，除非明确要 Isaac Gym/REDQ。
- **SBX 命名/依赖**：PyPI `sbx` 是无关的 StudyBox，正确包名是 **`sbx-rl`**；最新 0.28.0 依赖 `tfp-nightly`，普通 PyPI 装不上，实际用 0.24.0；`JAX_PLATFORMS=cpu CUDA_VISIBLE_DEVICES=""` 强制 CPU。5k Pendulum 只证明链路，不作性能；第一栈仍 SB3。
- **CleanRL 单文件对照**：SAC/TD3 Pendulum 5k smoke 通过（SAC SPS ~250、TD3 ~410），需 `PYTHONPATH=<cleanrl repo root>` + `--no-cuda` + 显式 `learning-starts`；5k 不收敛，只作读实现/链路对照，不是 IVFC 第一训练栈。
- **EDAC 的边界**：Q-ensemble + clipped Q + gradient diversity，适合 offline uncertainty/Q rerank；d3rlpy 2.8.1 无 EDAC，CORL 有实现但已归档、依赖 d4rl/MuJoCo；r16 需先构造 transitions/reward。第一版仍 IQL/CQL/Cal-QL/ReBRAC，EDAC 放二期/小数据对照。
- **model-based 的边界**：MLP dynamics + random-shooting MPC（32k transitions，H=3/N=128）只把 base 80.3 提到 82.7；CEM 83.2；3-model bootstrap ensemble CEM 85.5、pessimism 85.1，仍远低于 PPO residual 92.9；ensemble 有 +2.3 但瓶颈仍是模型偏差/短 horizon/分布 shift。不是 TD-MPC2/Dreamer，缺概率模型/长训练/DAgger。model-based 留 P3，第一栈仍 PPO/SAC residual + shield。**Offline model-based（MOReL/MOPO/COMBO/RAMBO）另见 `offline_model_based_survey.md`**：都需要 `(s,a,r,s',done)` 和可靠 reward；r16 目前只有专家轨迹/特征，不能直接套；MOPO 第一候选、COMBO 工程简化候选，排 P2/P3。**本地 2-seed uncertainty probe**：clean Spearman .699/.753、top/bottom 6.96×/8.29×；lat+0.5 .599/.405、2.19×/1.89×；head+0.1 -.182/+.717、0.96×/1.37×；head bias 下 uncertainty 不可靠，优先 COMBO 或 model-free；r16 上 model-based offline 前必须复现该校准。
- **算法选择按 base 强度分（2026-12-14，5 seeds）**：strong base 80.3 → **PPO α=.15 50k/20ep 92.28±1.04**（同 best-of-5 92.46±0.71），SAC 90.38±1.23；PPO +2.1、快约 10×。weak base 28.0 → **SAC 85.83±0.92**，PPO 单次 58.42±10.75 / best-of-5 59.12±9.31；SAC +26.7。旧 20k 数字（SAC strong 77.3、weak SAC 75.5、weak PPO 54.8）都低估。第一版默认 PPO α=.15 + shield；只有 base 明显差时才优先 SAC，且先修 base controller。
- **Tianshou 2.1**：online SAC Pendulum 3k/11.5 s 链路正常；**SAC mock 50k × 3 seeds 86.32±0.45**（85.88/86.14/86.93），**低于 SB3 SAC 同预算 5 seeds 90.38±1.23、PPO 5 seeds 92.28±1.04**；Tianshou best-of-5×20 与 SB3 已尽量对齐，仍不优先。offline CQL/TD3+BC/BCQ/CRR 已覆盖；`test_in_training` 需 `stop_fn`。仍作 SB3 备选/离线对照，不是第一训练栈。
- **固定版本**：CleanRL pyproject 钉 Python<3.11/torch 2.4.1/gym 0.23.1；本项目 smoke 用 Python 3.10 + torch 2.8 + gymnasium 0.29.1 可跑，但正式实验要写 lockfile。
- **网络**：本机 git 全局配置把 GitHub 重写到 `ghproxy.com`（当前不可用）；clone 时用 `GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_SYSTEM=/dev/null` 绕过，不修改用户全局配置。

## 环境/日志位置

- venv：`envs/rl_smoke/`、`envs/rl_offline/`、`envs/rl_tianshou/`、`envs/rl_torchrl/`（gitignored）
- smoke 日志：`experiments/rl_algorithms/smoke_*/run.log`、`experiments/rl_algorithms/mock_ivfc_env/smoke_sac.log`、`experiments/rl_algorithms/lagrangian_ppo_mock/run_100k.log`、`experiments/rl_algorithms/cost_critic_ppo_mock/run*.log`、`experiments/rl_algorithms/cost_critic_ppo_omnisafe_style/run*.log`、`experiments/rl_algorithms/cost_critic_ppo_omnisafe_style/sweep_*.log`、`experiments/rl_algorithms/multi_cost_ppolag_mock/run_limit*.log`、`experiments/rl_algorithms/multi_cost_ppolag_mock/curriculum_*.log`、`experiments/rl_algorithms/smoke_torchrl_ppo_pendulum/run*.log`、`experiments/rl_algorithms/smoke_skrl_ppo_pendulum/seed_skrl_*.log`、`experiments/rl_algorithms/smoke_skrl_ppo_pendulum/seed_sb3_*.log`、`experiments/rl_algorithms/residual_ppo_robustness_mock/run.log`、`experiments/rl_algorithms/offline_to_online_calql_mock/run_seed*.log`、`experiments/rl_algorithms/offline_to_online_calql_mock/collect_expert.log`、`experiments/rl_algorithms/offline_to_online_calql_mock/run_expert_seed01.log`、`experiments/rl_algorithms/smoke_imitation_bc_mock/run.log`、`experiments/rl_algorithms/dagger_ppo_mock/run.log`、`experiments/rl_algorithms/residual_ppo_delay_mock/run.log`、`experiments/rl_algorithms/residual_ppo_delay_queue_mock/run.log`、`experiments/rl_algorithms/r16_rebrac_smoke/run_beta0.001.log`、`experiments/rl_algorithms/r16_rebrac_smoke/run_beta0.1.log`、`experiments/rl_algorithms/r16_rebrac_smoke/run_beta1.0.log`、`experiments/rl_algorithms/r16_rebrac_curve/run.log`、`experiments/rl_algorithms/rebrac_o2o_expert_mock/run_seed*.log`、`experiments/rl_algorithms/rebrac_o2o_online_curve/run.log`、`experiments/rl_algorithms/rebrac_offline_curve_expert_mock/run.log`、`experiments/rl_algorithms/bc_noise_delay_mock/run.log`、`experiments/rl_algorithms/rebrac_noise_delay_mock/run.log`、`experiments/rl_algorithms/sensor_bias_mock/run_sb3.log`、`experiments/rl_algorithms/sensor_bias_mock/run_offline.log`、`experiments/rl_algorithms/bias_randomized_ppo_mock/run.log`、`experiments/rl_algorithms/bias_aware_ppo_mock/run.log`、`experiments/rl_algorithms/bias_curriculum_ppo_mock/run.log`、`experiments/rl_algorithms/simba_critic_ppo_mock/run_seed0.log`、`experiments/rl_algorithms/simba_critic_ppo_mock/run_seed12.log`、`experiments/rl_algorithms/vecnormalize_ppo_mock/run_seed0.log`、`experiments/rl_algorithms/vecnormalize_ppo_mock/run_seed12.log`、`experiments/rl_algorithms/selective_vecnormalize_ppo_mock/run.log`、`experiments/rl_algorithms/selective_vecnormalize_ppo_mock/diag_fixed_allvariants_seed0.log`、`experiments/rl_algorithms/selective_vecnormalize_ppo_mock/diag_buggy_v0_seed0.log`、`experiments/rl_algorithms/selective_vecnormalize_ppo_mock/diag_buggy_v1_seed0.log`、`experiments/rl_algorithms/selective_vecnormalize_ppo_mock/diag_buggy_v2_seed0.log`、`experiments/rl_algorithms/fixed_scale_ppo_mock/run_seed0.log`、`experiments/rl_algorithms/fixed_scale_ppo_mock/run_seed12.log`、`experiments/rl_algorithms/reset_bias_calibration_ppo_mock/run_seed0.log`、`experiments/rl_algorithms/reset_bias_calibration_ppo_mock/run_seed12.log`、`experiments/rl_algorithms/start_offset_bias_calibration_ppo_mock/run.log`、`experiments/rl_algorithms/start_offset_bias_calibration_ppo_mock/diag_centered_calib_seed0.log`、`experiments/rl_algorithms/known_offset_bias_calibration_ppo_mock/run_seed0.log`、`experiments/rl_algorithms/known_offset_bias_calibration_ppo_mock/run_seed12.log`、`experiments/rl_algorithms/localization_noise_bias_calibration_ppo_mock/run_seed0.log`、`experiments/rl_algorithms/localization_noise_bias_calibration_ppo_mock/run_seed12.log`、`experiments/rl_algorithms/systematic_localization_bias_calibration_ppo_mock/run.log`、`experiments/rl_algorithms/systematic_localization_bias_calibration_ppo_mock/diag_crosschannel_seed0.log`、`experiments/rl_algorithms/systematic_localization_bias_calibration_ppo_mock/diag_crosschannel_seed12.log`、`experiments/rl_algorithms/simba_norm_ppo_mock/run_seed0.log`、`experiments/rl_algorithms/simba_norm_ppo_mock/run_seed12.log`、`experiments/rl_algorithms/simba_norm_ppo_mock/diag_ortho0_seed0.log`、`experiments/rl_algorithms/simba_norm_ppo_mock/diag_projectnorm_seed0.log`、`experiments/rl_algorithms/simba_norm_ppo_mock/diag_projectnorm_zeroinit_seed0.log`、`experiments/rl_algorithms/delta_obs_ppo_mock/run_seed0.log`、`experiments/rl_algorithms/delta_obs_ppo_mock/run_seed12.log`、`experiments/rl_algorithms/sa_mdp_ppo_mock/run.log`、`experiments/rl_algorithms/sa_mdp_ppo_mock/sweep_seed0_fixed.log`、`experiments/rl_algorithms/sa_mdp_ppo_mock/diag_clean_mislabeled_sweep_high.log`、`experiments/rl_algorithms/sa_mdp_ppo_mock/diag_clean_mislabeled_sweep_low.log`、`experiments/rl_algorithms/sa_mdp_ppo_mock/diag_clean_mislabeled_beta0.log`、`experiments/rl_algorithms/pgd_sa_mdp_ppo_mock/run.log`、`experiments/rl_algorithms/pgd_sa_mdp_ppo_mock/sweep_seed0.log`、`experiments/rl_algorithms/shield_bias_mock/run.log`、`experiments/rl_algorithms/shield_bias_mock/diag_double_apply_run.log`、`experiments/rl_algorithms/shield_bias_threshold_mock/run.log`、`experiments/rl_algorithms/cbf_shield_bias_mock/run.log`、`experiments/rl_algorithms/cbf_shield_bias_mock/sweep_half1.2_seed0.log`、`experiments/rl_algorithms/cbf_shield_bias_mock/sweep_half0.8_seed0.log`、`experiments/rl_algorithms/cbf_shield_bias_mock/sweep_half0.5_seed0.log`、`experiments/rl_algorithms/envpool_throughput_smoke/run_envpool.log`、`experiments/rl_algorithms/envpool_throughput_smoke/run_sb3.log`、`experiments/rl_algorithms/envpool_throughput_smoke/bench_pendulum_envpool.log`、`experiments/rl_algorithms/envpool_throughput_smoke/bench_pendulum_sb3.log`、`experiments/rl_algorithms/pufferlib_install_attempt/install.log`、`experiments/rl_algorithms/reward_design_ppo_mock/run_seed0.log`、`experiments/rl_algorithms/reward_design_ppo_mock/run_seed12.log`、`experiments/rl_algorithms/reward_design_soft_ppo_mock/run.log`、`experiments/rl_algorithms/reward_design_additive_ppo_mock/run.log`、`experiments/rl_algorithms/reward_design_speed_ppo_mock/run.log`、`experiments/rl_algorithms/history_bias_estimation_mock/run.log`、`experiments/rl_algorithms/history_bias_estimation_mock/run2.log`、`experiments/rl_algorithms/rma_drag_adaptation_mock/run.log`、`experiments/rl_algorithms/rma_drag_adaptation_mock/run_oracle200k.log`、`experiments/rl_algorithms/rma_drag_adaptation_mock/run_both200k.log`、`experiments/rl_algorithms/rma_drag_adaptation_mock/run_seeds12_200k.log`、`experiments/rl_algorithms/rma_drag_adaptation_mock/run_alpha05.log`、`experiments/rl_algorithms/rma_steer_adaptation_mock/run_50k.log`、`experiments/rl_algorithms/rma_steer_adaptation_mock/run_200k.log`、`experiments/rl_algorithms/sensitivity_matrix_mock/run.log`、`experiments/rl_algorithms/sensitivity_matrix_mock/diag_brake.log`、`experiments/rl_algorithms/brake_task_mock/run.log`、`experiments/rl_algorithms/brake_task_mock/run_200k_stop075.log`、`experiments/rl_algorithms/brake_task_sac_mock/run.log`、`experiments/rl_algorithms/brake_task_sac_mock/run_seed12.log`、`experiments/rl_algorithms/brake_task_ppo20k_mock/run_a015.log`、`experiments/rl_algorithms/brake_task_ppo20k_mock/run_a025.log`、`experiments/rl_algorithms/brake_task_ppo20k_mock/run_a025_seed34.log`、`experiments/rl_algorithms/brake_task_ppo20k_mock/run_a025_50k.log`、`experiments/rl_algorithms/brake_task_ppo20k_mock/run_a025_100k.log`、`experiments/rl_algorithms/brake_task_brake_prior_mock/run_rule.log`、`experiments/rl_algorithms/brake_task_brake_prior_mock/run_ppo_b025.log`、`experiments/rl_algorithms/brake_task_brake_prior_mock/run_ppo_b050.log`、`experiments/rl_algorithms/brake_task_distance_prior_mock/run_rule.log`、`experiments/rl_algorithms/brake_task_distance_prior_mock/run_ppo_phys60.log`、`experiments/rl_algorithms/brake_task_capped_prior_mock/run_rule.log`、`experiments/rl_algorithms/brake_task_capped_prior_mock/run_ppo_cap040.log`、`experiments/rl_algorithms/brake_task_adaptive_prior_mock/run_rule_raw.log`、`experiments/rl_algorithms/brake_task_adaptive_prior_mock/run_cut.log`、`experiments/rl_algorithms/brake_task_adaptive_prior_mock/run_ppo_none_cut.log`、`experiments/rl_algorithms/brake_task_adaptive_prior_mock/run_ppo_adapt_cut.log`、`experiments/rl_algorithms/brake_task_adaptive_prior_mock/run_ppo_adapt_cut_10seed.log`、`experiments/rl_algorithms/brake_task_adaptive_prior_mock/run_delay.log`、`experiments/rl_algorithms/brake_task_adaptive_prior_mock/run_ppo_delay0_eval.log`、`experiments/rl_algorithms/brake_task_adaptive_prior_mock/run_ppo_delay10_eval.log`、`experiments/rl_algorithms/brake_task_adaptive_prior_mock/run_early.log`、`experiments/rl_algorithms/brake_task_adaptive_prior_mock/run_ppo_early6.log`、`experiments/rl_algorithms/brake_task_adaptive_prior_mock/run_ppo_early6_10seed.log`、`experiments/rl_algorithms/brake_task_adaptive_prior_mock/run_speed.log`、`experiments/rl_algorithms/brake_task_adaptive_prior_mock/run_speed_cap.log`、`experiments/rl_algorithms/brake_task_adaptive_prior_mock/run_speed_adapt.log`、`experiments/rl_algorithms/brake_task_adaptive_prior_mock/run_ppo_speed8.log`、`experiments/rl_algorithms/brake_task_adaptive_prior_mock/run_ppo_speed8_cap075.log`、`experiments/rl_algorithms/brake_task_adaptive_prior_mock/run_ppo_speed8_comfort05.log`、`experiments/rl_algorithms/brake_task_adaptive_prior_mock/run_ppo_speed8_comfort20.log`、`experiments/rl_algorithms/brake_task_adaptive_prior_mock/run_speed8_pareto.log`、`experiments/rl_algorithms/brake_task_adaptive_prior_mock/run_ppo_speed8_cap060_early12.log`、`experiments/rl_algorithms/brake_task_adaptive_prior_mock/run_speed_adapt2.log`、`experiments/rl_algorithms/brake_task_adaptive_prior_mock/run_ppo_speed8_cap060_early12_10seed.log`、`experiments/rl_algorithms/brake_task_adaptive_prior_mock/run_envelope.log`、`experiments/rl_algorithms/fql_loss_smoke/run.log`、`experiments/rl_algorithms/fql_multimodal_smoke/run.log`、`experiments/rl_algorithms/fql_qnorm_smoke/run.log`、`experiments/rl_algorithms/dqc_loss_smoke/run.log`、`experiments/rl_algorithms/iqlearn_gridworld_smoke/run.log`、`experiments/rl_algorithms/dsrl_noise_steer_smoke/run.log`、`experiments/rl_algorithms/hiql_loss_smoke/run.log`、`experiments/rl_algorithms/risk_cvar_bandit_smoke/run.log`、`experiments/rl_algorithms/dppo_loss_smoke/run.log`、`experiments/rl_algorithms/preference_reward_model_smoke/run.log`、`experiments/rl_algorithms/exploration_chain_smoke/run.log`、`experiments/rl_algorithms/morl_pareto_front_smoke/run.log`、`experiments/rl_algorithms/bco_inverse_dynamics_smoke/run.log`、`experiments/rl_algorithms/ope_contextual_bandit_smoke/run.log`、`experiments/rl_algorithms/ilqr_double_integrator_smoke/run.log`、`experiments/rl_algorithms/rliable_eval_smoke/run.log`、`experiments/rl_algorithms/brake_task_mock/run_200k.log`、`experiments/rl_algorithms/brake_task_mock/run_50k.log`、`experiments/rl_algorithms/brake_gain_rma_mock/run.log`、`experiments/rl_algorithms/brake_gain_rma_mock/run_200k.log`、`experiments/rl_algorithms/brake_gain_rma_mock/run_50k.log`、`experiments/rl_algorithms/brake_gain_rma_mock/diag_gain_feature.log`、`experiments/rl_algorithms/brake_actionability_mock/run.log`、`experiments/rl_algorithms/brake_actionability_mock/run_ab05_200k.log`、`experiments/rl_algorithms/brake_actionability_mock/diag_gain_feature.log`、`experiments/rl_algorithms/sde_ppo_mock/run.log`、`experiments/rl_algorithms/sbx_smoke/run.log`、`experiments/rl_algorithms/action_space_ablation_mock/run.log`、`experiments/rl_algorithms/smoke_cleanrl_sac_pendulum/run.log`、`experiments/rl_algorithms/smoke_cleanrl_td3_pendulum/run.log`、`experiments/rl_algorithms/edac_loss_smoke/run.log`、`experiments/rl_algorithms/mb_mpc_mock/run.log`、`experiments/rl_algorithms/mb_mpc_cem_mock/run.log`、`experiments/rl_algorithms/mb_mpc_ensemble_mock/run.log`、`experiments/rl_algorithms/mb_uncertainty_calibration_mock/run.log`、`experiments/rl_algorithms/mb_uncertainty_calibration_mock/run_seed1.log`、`experiments/rl_algorithms/offline_cost_critic_mock/run.log`、`experiments/rl_algorithms/offline_cost_critic_mock/run_mixed.log`、`experiments/rl_algorithms/offline_cost_critic_mock/run_mixed_seed1.log`、`experiments/rl_algorithms/offline_cost_cql_mock/run.log`、`experiments/rl_algorithms/smoke_tianshou_sac_pendulum/run.log`、`experiments/rl_algorithms/smoke_tianshou_sac_mock/run.log`、`experiments/rl_algorithms/smoke_tianshou_sac_mock/run_seed0.log`、`experiments/rl_algorithms/smoke_tianshou_sac_mock/run_seed1.log`、`experiments/rl_algorithms/smoke_tianshou_sac_mock/run_seed2.log`、`experiments/rl_algorithms/sb3_sac_bestof_mock/run.log`、`experiments/rl_algorithms/sb3_sac_bestof_mock/run_seed34.log`、`experiments/rl_algorithms/ppo_strong_5seed_mock/run_seed0.log`、`experiments/rl_algorithms/ppo_strong_5seed_mock/run_seed1.log`、`experiments/rl_algorithms/ppo_strong_5seed_mock/run_seed2.log`、`experiments/rl_algorithms/ppo_strong_5seed_mock/run_seed3.log`、`experiments/rl_algorithms/ppo_strong_5seed_mock/run_seed4.log`、`experiments/rl_algorithms/ppo_strong_bestof_mock/run.log`、`experiments/rl_algorithms/weak_base_unified_mock/ppo_seed0.log`、`experiments/rl_algorithms/weak_base_unified_mock/ppo_seed1.log`、`experiments/rl_algorithms/weak_base_unified_mock/ppo_seed2.log`、`experiments/rl_algorithms/weak_base_unified_mock/ppo_seed3.log`、`experiments/rl_algorithms/weak_base_unified_mock/ppo_seed4.log`、`experiments/rl_algorithms/weak_base_unified_mock/ppo_bestof.log`、`experiments/rl_algorithms/weak_base_unified_mock/sac_weak.log`、`experiments/rl_algorithms/smoke_rllib_ppo/run_cartpole.log`、`experiments/rl_algorithms/smoke_rllib_ppo/run_pendulum.log`、`experiments/rl_algorithms/smoke_elegantrl_ppo_pendulum/run.log`、`experiments/rl_algorithms/smoke_omnisafe_ppolag/run_40k.log`、`experiments/rl_algorithms/hrl_highlevel_speed_mock/run.log`、`experiments/rl_algorithms/smoke_sb3_contrib/run.log`、`experiments/rl_algorithms/smoke_recurrent_ppo/run.log`、`experiments/rl_algorithms/residual_sac_mock/run.log`、`experiments/rl_algorithms/residual_sac_mock/seed_strong_a0.25_s*.log`、`experiments/rl_algorithms/residual_sac_mock/seed_weak_a0.25_s*.log`、`experiments/rl_algorithms/residual_sac_mock/analyze_seeds.py`、`experiments/rl_algorithms/residual_sac_mock/sweep_*.log`、`experiments/rl_algorithms/residual_ppo_mock/sweep_*.log`、`experiments/rl_algorithms/residual_ppo_mock/seed_strong_a0.25_s*.log`、`experiments/rl_algorithms/residual_ppo_mock/seed_strong_a0.1_s*.log`、`experiments/rl_algorithms/residual_ppo_mock/seed_strong_a0.125_s*.log`、`experiments/rl_algorithms/residual_ppo_mock/seed_strong_a0.15_s*.log`、`experiments/rl_algorithms/residual_ppo_mock/seed_strong_a0.175_s*.log`、`experiments/rl_algorithms/residual_ppo_mock/seed_strong_a0.2_s*.log`、`experiments/rl_algorithms/residual_ppo_mock/seed_weak_a0.25_s*.log`、`experiments/rl_algorithms/residual_ppo_penalty_mock/seed_p*.log`、`experiments/rl_algorithms/residual_ppo_jerk_mock/seed_j*.log`、`experiments/rl_algorithms/residual_ppo_ratelimit_mock/seed_sl*.log`、`experiments/rl_algorithms/shield_replay_mock/run.log`、`experiments/rl_algorithms/shield_replay_dangerous_mock/run.log`、`experiments/rl_algorithms/shield_replay_weak_ppo_mock/run.log`、`experiments/rl_algorithms/recurrent_ppo_residual_mock/run.log`、`experiments/rl_algorithms/recurrent_ppo_residual_mock/seed_strong_a0.25_s*.log`、`experiments/rl_algorithms/recurrent_ppo_residual_mock/seed_strong_a0.1_s*.log`、`experiments/rl_algorithms/recurrent_ppo_residual_mock/seed_strong_a0.15_s*.log`、`experiments/rl_algorithms/recurrent_ppo_residual_mock/analyze_seeds.py`、`experiments/rl_algorithms/recurrent_ppo_residual_mock/sweep_*.log`、`experiments/rl_algorithms/smoke_tianshou_cql_cartpole/run.log`、`experiments/rl_algorithms/smoke_tianshou_cql_pendulum/run.log`、`experiments/rl_algorithms/smoke_tianshou_td3bc_pendulum/run.log`、`experiments/rl_algorithms/smoke_tianshou_bcq_pendulum/run.log`、`experiments/rl_algorithms/smoke_tianshou_discrete_crr_bcq_cartpole/run.log`、`experiments/rl_algorithms/maskable_ppo_token_mock/run.log`、`experiments/rl_algorithms/dagger_mock/run.log`、`experiments/rl_algorithms/bc_residual_sac_mock/run.log`、`experiments/rl_algorithms/bc_residual_ppo_mock/run*.log`、`experiments/rl_algorithms/bc_residual_zeroinit_sac_mock/run.log`、`experiments/rl_algorithms/bc_residual_penalty_sac_mock/run.log`、`experiments/rl_algorithms/bc_residual_penalty_sac_mock/sweep_*.log`、`experiments/rl_algorithms/bc_residual_penalty_sac_mock/sweep.log`、`experiments/rl_algorithms/bc_residual_penalty_sac_mock/analyze_sweep.py`、`experiments/rl_algorithms/bc_residual_smooth_sac_mock/sweep_*.log`、`experiments/rl_algorithms/bc_residual_smooth_sac_mock/sweep.log`、`experiments/rl_algorithms/bc_residual_smooth_sac_mock/analyze_sweep.py`、`experiments/rl_algorithms/bc_residual_ema_mock/run_seed*.log`、`experiments/rl_algorithms/bc_residual_ema_mock/sweep.log`、`experiments/rl_algorithms/bc_residual_ema_mock/analyze_sweep.py`、`experiments/rl_algorithms/bc_residual_filteraware_sac_mock/run_s*_k*.log`、`experiments/rl_algorithms/bc_residual_filteraware_sac_mock/sweep.log`、`experiments/rl_algorithms/bc_residual_filteraware_sac_mock/analyze_sweep.py`、`experiments/rl_algorithms/bc_residual_jerk_sac_mock/run_*.log`、`experiments/rl_algorithms/bc_residual_jerk_sac_mock/sweep.log`、`experiments/rl_algorithms/bc_residual_jerk_sac_mock/analyze_sweep.py`、`experiments/rl_algorithms/r16_offline_smoke/run_2k.log`、`experiments/rl_algorithms/r16_offline_smoke/run_5k.log`、`experiments/rl_algorithms/r16_offline_val_smoke/run.log`、`experiments/rl_algorithms/r16_qrank_smoke/run.log`、`experiments/rl_algorithms/r16_earlystop_smoke/run.log`、`experiments/rl_algorithms/r16_chunk_head_smoke/run.log`、`experiments/rl_algorithms/r16_chunk_loss_smoke/run.log`、`experiments/rl_algorithms/r16_chunk_ensemble_smoke/run_s*.log`、`experiments/rl_algorithms/r16_offline_bcq_crr_smoke/run.log`、`experiments/rl_algorithms/smoke_d3rlpy_offline_suite/run.log`、`experiments/rl_algorithms/smoke_d3rlpy_decision_transformer/run.log`
- 仓库：`repos/rl_algorithms/`（gitignored）
- 论文索引：`papers/rl_algorithms/INDEX.md`

## 阻塞/风险

- r16 特征在远端工作站（`/home/root1/.../sft_data`），本机只有文档；构造转移前需确认数据可挂载/拷贝，注意 18 GiB 体积和磁盘余量。
- 本机是 RTX 5070 Laptop 8GB，不是 3090 24GB；GPU 结论以 3090 为目标，但当前不做 GPU 训练。
- CARLA 0.9.16 的 GitHub raw/页面访问偶发超时；Roach/CIRL 等旧环境版本需进一步核实，不要直接假设兼容。
- 官方 `controller.py`/`host.py` 是 case runner，不是持久 Gym 服务；闭环 adapter 可能需要启动 env 容器并实现 gRPC 客户端，工程量待评估。
