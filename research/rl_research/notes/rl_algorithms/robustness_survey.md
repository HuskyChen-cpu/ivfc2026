# Robustness / domain randomization survey（简版）

快照：2026-12-12。只读文献 + 一个 mock CPU smoke；不接 CARLA、不占 GPU。  
目的：为 IVFC 的 sim-to-real、传感器噪声、控制延迟提供最小参考，不是完整鲁棒 RL 综述。

## 1. 为什么需要

IVFC 最终要在 CARLA/真实车上闭环，以下差异会让 mock 上的 residual 策略退化：

- 观测噪声：速度、横向误差、航向角、历史动作估计都有误差；
- 动作延迟：感知/推理/控制链路有 1–3 步（10 Hz 下 100–300 ms）延迟；
- 动力学差异：轮胎、制动、转向响应与玩具模型不同；
- 场景分布差异：mock 只有直道，真实有路口、行人、红灯、遮挡。

两条经典路线：**domain randomization（DR）** 和 **adversarial RL**。本轮各选一篇代表论文，再用 mock 做一次噪声/延迟回放。

## 2. Tobin et al. 2017：Domain Randomization

- 论文：*Domain Randomization for Transferring Deep Neural Networks from Simulation to the Real World*，arXiv:1703.06907，IROS 2017。
- 做法：在仿真里随机化纹理、光照、相机位置/角度、物体颜色等，让策略见到大量视觉变化；真实世界只作为测试集，不用真实数据微调。
- 结果：随机化后的仿真策略能迁移到真实机械臂抓取；视觉 DR 明显优于单一仿真环境。
- 局限：
  - 主要是**视觉/外观随机化**，不保证动力学/延迟鲁棒；
  - 随机化范围需要覆盖真实分布，过宽会降低仿真内性能；
  - 论文任务和 IVFC 驾驶差异大，不能直接套参数。
- 对 IVFC：可用于 CARLA 的天气/光照/相机位姿/纹理随机化；但**传感器噪声和动作延迟要单独建模**，不能只靠视觉 DR。

## 3. Pinto et al. 2017：Robust Adversarial RL（RARL）

- 论文：*Robust Adversarial Reinforcement Learning*，arXiv:1703.02702，ICML 2017。
- 做法：同时训练 protagonist 和 adversary；adversary 在动作/环境上施加扰动，protagonist 学会在扰动下完成任务；目标是最小化最坏情况 cost。
- 结果：在多个连续控制/机器人任务上，RARL 策略对对抗扰动和模型差异更鲁棒。
- 局限：
  - 训练不稳定（minimax/非平稳）；
  - adversary 可能利用仿真漏洞，产生不真实的扰动；
  - 需要额外的扰动模型/预算，调参成本高。
- 对 IVFC：可作为第二阶段（对抗扰动/域随机化 residual），第一版仍用普通 PPO/SAC + SafetyMonitor；不要在没有真实延迟/噪声分布时先上 RARL。

## 4. Mock CPU smoke：噪声 + 动作延迟

目录：`experiments/rl_algorithms/residual_ppo_robustness_mock/`

- 策略：strong base + residual PPO α=.15，50k 步，3 seeds。
- 训练两种：
  - `clean`：无噪声、无延迟；
  - `aug_noise_delay`：训练时加 noise_scale=1.0（速度 .3 m/s、横向 .15 m、航向 .03 rad、历史动作 .05）+ 1 步动作延迟。
- 评估：20 个固定 episodes（seeds 123–142），确定性策略；条件：
  - clean；
  - noise_scale 0.5 / 1.0 / 2.0；
  - action delay 1 / 2 / 3 步。
- 参考：同一 wrapper 下的 strong base（零 residual）。
- 噪声只加在 speed/lateral/heading/prev action，target/progress 不加；动作延迟在 residual 组合后延迟执行，warmup 用当前动作。

### 结果（3 seeds mean）

| 条件 | clean 训练 | aug 训练 | strong base |
|---|---:|---:|---:|
| clean | **92.9** | 91.9 | 80.5 |
| noise 0.5 | 91.5 | 90.6 | 79.4 |
| noise 1.0 | 89.6 | 89.0 | 78.0 |
| noise 2.0 | **85.4** | 84.9 | 74.8 |
| delay 1 | 92.4 | 91.8 | 80.1 |
| delay 2 | 91.2 | 90.9 | 79.2 |
| delay 3 | **88.7** | 88.5 | 77.1 |

- 所有条件 arrivals 都是 20/20，off-road 都是 0；退化只体现在 reward/comfort，没有触发任务失败。
- clean 训练在 noise 2.0 下 -7.5 reward（-8.1%），delay 3 下 -4.2（-4.5%）；退化平滑、没有崩溃。
- **aug 训练没有收益**：所有条件都比 clean 训练低约 0.2–1.0 reward；clean 本身也低 1.0，说明噪声/延迟增强在 50k 步内主要增加了学习难度。
- residual 策略在所有条件下仍比 base 高约 10 reward；但 mock 太简单，不能据此说 residual 更鲁棒。
- 单环境/3 seeds/20 episodes；不是 CARLA，不能外推。

### 4b. 直接训练 delay=2/3（Round 70）

目录：`experiments/rl_algorithms/residual_ppo_delay_mock/`。训练时直接加 2 或 3 步动作延迟，再评估 delay 0–3（3 seeds mean）：

| 训练延迟 | eval 0 | eval 1 | eval 2 | eval 3 |
|---|---:|---:|---:|---:|
| clean | **92.9** | **92.4** | **91.2** | **88.7** |
| delay=2 | 91.7 | 91.3 | 90.5 | 88.5 |
| delay=3 | 89.4 | 89.6 | 89.4 | 87.6 |

- 所有条件 arrival 60/60、off-road 0。
- delay=2 训练在 eval 2 仍低于 clean（90.5 vs 91.2）；delay=3 训练在 eval 3 也低于 clean（87.6 vs 88.7）。
- 简单训练加延迟没有收益；clean 训练在所有 eval 延迟上更好。mock 观测已含上一动作，策略本身能部分适应延迟。

### 4c. 显式 pending action queue（Round 71）

目录：`experiments/rl_algorithms/residual_ppo_delay_queue_mock/`。把 3 个待执行动作槽（9 维）拼到观测，训练 delay=2/3，评估 delay 0–3：

| 训练/观测 | eval 0 | eval 1 | eval 2 | eval 3 |
|---|---:|---:|---:|---:|
| clean | **92.9** | **92.4** | **91.2** | 88.7 |
| delay2 + queue | 91.6 | 91.5 | 90.4 | 87.4 |
| delay3 + queue | 91.0 | 91.0 | 90.6 | **89.0** |

- 所有条件 arrival 60/60、off-road 0。
- queue delay3 比 no-queue delay3 全面好 +1.2~1.6，eval3 略高于 clean（89.0 vs 88.7），但 eval0–2 仍低于 clean；queue delay2 基本无提升。
- 结论：显式 delay state 对高延迟有一点帮助，但不是免费提升；clean 仍是 0–2 步延迟的首选。

### 4d. BC 专家策略的噪声/延迟（Round 78）

目录：`experiments/rl_algorithms/bc_noise_delay_mock/`。BC（imitation 1.0.1）在 expert_seed0/1 上训练，2 data seeds × 2 BC seeds，20 episodes/条件：

| 条件 | BC mean | PPO clean（Round 65） |
|---|---:|---:|
| clean | **93.05** | 92.9 |
| noise 0.5 | 91.7 | 91.5 |
| noise 1.0 | 89.78 | 89.6 |
| noise 2.0 | 85.45 | 85.4 |
| delay 1 | 92.48 | 92.4 |
| delay 2 | 91.25 | 91.2 |
| delay 3 | 88.73 | 88.7 |

- 所有条件 arrival 80/80、off-road 0。
- BC 与 clean-trained PPO 的退化曲线几乎重合；BC 没有更脆。
- 结论：在这套 mock 噪声/延迟范围内，BC 可以保持与 PPO 相近的鲁棒性；但 mock 未改变任务分布，不能外推真实 CARLA。

### 4e. ReBRAC 专家策略的噪声/延迟（Round 79）

目录：`experiments/rl_algorithms/rebrac_noise_delay_mock/`。ReBRAC β=1.0、离线 2k，2 seeds，20 episodes/条件：

| 条件 | ReBRAC | BC | PPO clean |
|---|---:|---:|---:|
| clean | **93.15** | 93.05 | 92.9 |
| noise 0.5 | 91.65 | 91.7 | 91.5 |
| noise 1.0 | 89.75 | 89.78 | 89.6 |
| noise 2.0 | 85.45 | 85.45 | 85.4 |
| delay 1 | **92.7** | 92.48 | 92.4 |
| delay 2 | **91.4** | 91.25 | 91.2 |
| delay 3 | **89.0** | 88.73 | 88.7 |

- 所有条件 arrival 80/80、off-road 0。
- ReBRAC 在 clean/delay 上略高 0.2–0.3，noise 与 BC/PPO 基本重合；没有更脆。
- 结论：三种策略（PPO/BC/ReBRAC）在 mock 噪声/延迟下退化曲线几乎重合；真实 CARLA 仍需实测。

### 4f. 常值传感器偏置（Round 80）

目录：`experiments/rl_algorithms/sensor_bias_mock/`。偏置同时加在 base controller 和策略观测上，2 seeds，20 episodes/条件：

| 条件 | PPO | BC | ReBRAC |
|---|---:|---:|---:|
| clean | 93.2 | 93.05 | 93.1 |
| lateral +0.2 | 87.8 | 87.7 | 87.5 |
| lateral +0.5 | 77.65 | 77.55 | 77.35 |
| lateral -0.5 | 77.3 | 77.15 | 77.55 |
| heading +0.05 | 91.0 | 90.95 | 90.75 |
| heading +0.10 | 87.8 | 87.7 | 87.5 |
| heading -0.10 | 87.45 | 87.35 | 87.7 |

- 所有条件 arrival 40/40、off-road 0。
- **lateral ±0.5 造成约 -15.5 reward**，远大于零均值 noise 2.0 的 -7.5；heading ±0.1 约 -5.4。
- PPO/BC/ReBRAC 曲线几乎重合，没有哪个策略对常值偏置更鲁棒；任务仍到终点，但真实场景偏置可能直接压线/碰撞。
- 结论：**常值标定偏置比零均值噪声更危险**；需要 bias-aware observation/在线估计/校准层，不能只做噪声增强。

### 4g. Bias randomization 负结果（Round 81）

目录：`experiments/rl_algorithms/bias_randomized_ppo_mock/`。训练时每 episode 随机采样 lat ±0.5 / head ±0.1，评估固定 bias 网格（2 seeds mean）：

| 条件 | bias-randomized PPO | clean PPO |
|---|---:|---:|
| clean | 90.65 | **93.2** |
| lat +0.2 | 85.25 | **87.8** |
| lat +0.5 | 75.25 | **77.65** |
| lat -0.5 | **78.3** | 77.3 |
| head +0.05 | 88.4 | **91.0** |
| head +0.10 | 85.25 | **87.8** |
| head -0.10 | 87.5 | 87.45 |

- 所有条件 arrival 40/40、off-road 0。
- 随机化在 clean、lat+、head+ 上全面变差（-1.5~-2.5），只在 lat -0.5 略好（+1.0）。
- 结论：**简单 bias randomization 不是免费提升**；训练分布变宽、clean 下降，且没有学会补偿固定偏置。需要 bias-aware observation/在线估计/校准层。

### 4h. Oracle bias-aware observation（Round 82）

目录：`experiments/rl_algorithms/bias_aware_ppo_mock/`。策略观测加真实 `[lat_bias, head_bias]`（oracle，12 维），训练仍随机 bias，2 seeds：

| 条件 | bias-aware | bias-randomized | clean PPO |
|---|---:|---:|---:|
| clean | 87.1 | 90.65 | **93.2** |
| lat +0.2 | 89.1 | 85.25 | 87.8 |
| lat +0.5 | 79.85 | 75.25 | 77.65 |
| lat -0.5 | 74.65 | 78.3 | 77.3 |
| head +0.05 | 88.65 | 88.4 | **91.0** |
| head +0.10 | 89.1 | 85.25 | 87.8 |
| head -0.10 | 83.25 | 87.5 | 87.45 |

- 所有条件 arrival 40/40、off-road 0。
- clean 掉到 87.1（-6.1），比 bias-randomized 还差；lat+/head+ 略好但 seed 方差很大（lat+0.5 75.4/84.3；lat-0.5 70.2）。
- 结论：**oracle bias 特征本身不够**；训练分布/优化不稳定，clean 损失大。需要 bias curriculum、估计误差建模或更好的训练策略，不能只加观测。

### 4i. Bias curriculum（Round 84）

目录：`experiments/rl_algorithms/bias_curriculum_ppo_mock/`。10k clean → 20k lat ±.25/head ±.05 → 20k lat ±.5/head ±.1，2 seeds：

| 条件 | bias curriculum | bias-randomized | oracle bias | clean PPO |
|---|---:|---:|---:|---:|
| clean | 89.3 | 90.65 | 87.1 | **93.2** |
| lat +0.2 | **89.55** | 85.25 | 89.1 | 87.8 |
| lat +0.5 | **79.95** | 75.25 | 79.85 | 77.65 |
| lat -0.5 | 74.8 | 78.3 | 74.65 | 77.3 |
| head +0.05 | 89.75 | 88.4 | 88.65 | **91.0** |
| head +0.10 | **89.55** | 85.25 | 89.1 | 87.8 |
| head -0.10 | 84.85 | 87.5 | 83.25 | 87.45 |

- 所有条件 arrival 40/40、off-road 0。
- 课程在正 lat/head bias 上明显更好，但 clean 掉 3.9；负 bias 反而更差（lat-0.5 74.8、head-0.1 84.85），seed 方差大（clean 87.5/91.1）。
- 结论：**bias curriculum 是部分改善，不是稳定解**；需要对称课程/更多 seed/校准层，不能只看正 bias。

### 4j. VecNormalize 观测归一化（Round 86）

目录：`experiments/rl_algorithms/vecnormalize_ppo_mock/`。只加 `VecNormalize(norm_obs=True)`，3 seeds：

| 条件 | VecNormalize PPO | clean PPO |
|---|---:|---:|
| clean | **94.03** | 92.9 |
| noise 2.0 | 78.63 | **85.4** |
| delay 3 | 87.77 | **88.7** |
| lat +0.5 | **78.57** | 77.65 |
| head +0.1 | 80.07 | **87.8** |

- 所有条件 arrival 60/60、off-road 0。
- clean +1.1、lat+0.5 +0.9；但 noise -6.8、head+0.1 -7.7，delay 基本持平。
- 结论：**归一化提升 clean 优化，但不自动提升鲁棒性**；固定 running stats 会改变噪声/偏置的有效尺度。不要全维归一化，先试只归一化速度/位置或 test-time 更新。

### 4k. Selective normalization（Round 87）

目录：`experiments/rl_algorithms/selective_vecnormalize_ppo_mock/`。自定义 running norm，只归一化选定维度，3 seeds：

| 条件 | all | speed_only | speed_lathead | nongeom | clean PPO |
|---|---:|---:|---:|---:|---:|
| clean | **94.03** | 92.77 | 93.30 | 92.70 | 92.9 |
| noise 2.0 | 79.80 | **84.80** | 84.63 | 81.17 | **85.4** |
| delay 3 | 89.77 | 89.00 | **91.67** | 64.43 | 88.7 |
| lat +0.5 | 78.63 | 77.07 | 77.17 | 76.80 | 77.65 |
| head +0.1 | 78.17 | **87.23** | 82.17 | 87.30 | **87.8** |

- `speed_only` 与 baseline 持平；`speed_lathead` clean 93.3、delay 91.67，但 head bias 仍 82.17；`nongeom` clean 92.7、head 87.3，但 delay 3 崩到 64.43，25/60 off-road。
- 结论：**clean 收益与几何量 running norm 绑定，而它正是 head bias 退化来源**；没有同时提升 clean 和 bias 鲁棒性的组合。归一化 prev_action/progress 会引入 delay 崩溃。
- 实现坑：第一版方差更新用了 `var += delta*(x-mean)/count`（不是 Welford M2），方差随步数增长，buggy clean 仅 72–76；修复后 93+。

### 4l. Fixed-scale scaling（Round 88）

目录：`experiments/rl_algorithms/fixed_scale_ppo_mock/`。固定常数缩放，无 running stats；3 seeds：

| 条件 | fixed_all | fixed_speed_only | fixed_geom | fixed_nongeom | clean PPO |
|---|---:|---:|---:|---:|---:|
| clean | 89.47 | 92.73 | 91.73 | 89.20 | **92.9** |
| noise 2.0 | 81.07 | **85.20** | 84.93 | 82.77 | **85.4** |
| delay 3 | 68.53 | 87.67 | 88.33 | **88.47** | **88.7** |
| lat +0.5 | 75.20 | **77.27** | 77.07 | 73.73 | **77.65** |
| head +0.1 | 80.70 | **87.37** | 87.00 | 84.07 | **87.8** |

- `fixed_speed_only` ≈ baseline；`fixed_geom` seed0 93.1 但 3-seed mean 91.73；`fixed_all` clean 89.47、delay 68.53（3/20 off-road）。
- 结论：固定缩放也不是免费提升；running norm 的 head bias 退化不是单纯尺度放大（fixed_geom head 87.0 vs running 82.17），但固定缩放也没拿到 clean 收益。下一步转显式 bias 估计/校准，不再扫归一化常数。

### 4m. Reset-based bias calibration（Round 89）

目录：`experiments/rl_algorithms/reset_bias_calibration_ppo_mock/`。clean 训练 3 seeds；评估时用 K 次 reset 的 lateral/heading 均值估计 bias 并减掉（假设起点零均值）：

| 条件 | no_calib | oracle | reset1 | reset3 | reset10 | reset30 |
|---|---:|---:|---:|---:|---:|---:|
| clean | **92.93** | – | – | – | 91.77 | – |
| lat +0.5 | 77.67 | **92.93** | 88.17 | 92.07 | 91.77 | 92.40 |
| head +0.1 | 87.83 | **92.93** | 88.17 | 92.07 | 91.77 | 92.40 |
| both | 70.90 | **92.93** | 88.17 | 92.07 | 91.77 | 92.40 |

- oracle 校准完全恢复 clean 92.93；reset3 已到 92.07，reset30 92.40，reset1 88.17。
- clean 上 reset10 因估计误差（lat_est=-0.0657）掉到 91.77（-1.16）；校准误差有代价。
- 结论：常值 bias 可以校准，但单条轨迹内 bias 与初始横向/航向误差混叠；必须靠起点零均值先验或独立参考。若真实起点系统性偏移，reset 校准会失效。下一步做“起点不居中”压力测试 + 在线/冗余估计。

### 4n. Reset calibration under non-centered starts（Round 90）

目录：`experiments/rl_algorithms/start_offset_bias_calibration_ppo_mock/`。校准数据与评估起点都有系统性偏移，K=10；3 seeds：

| 场景 | no_calib | oracle | reset10x1 | x0.8 | x0.5 |
|---|---:|---:|---:|---:|---:|
| lat+0.5 / off0 | 77.67 | 92.93 | **91.77** | 89.13 | 84.87 |
| lat+0.5 / off+0.2 | 77.37 | 92.63 | 89.67 | **92.63** | 87.80 |
| lat+0.5 / off-0.2 | 77.77 | 92.43 | **85.33** | 83.83 | 81.57 |
| lat+0.5 / off+0.5 | 76.53 | 91.10 | 79.53 | 85.63 | **90.77** |
| lat+0.5 / off-0.5 | 77.63 | 90.77 | 75.13 | 75.63 | 76.33 |
| head+0.1 / off0 | 87.83 | 92.93 | **91.77** | 91.03 | 89.87 |
| head+0.1 / off+0.1 | 87.57 | 91.70 | 88.80 | 90.57 | **91.57** |
| head+0.1 / off-0.1 | 87.10 | 91.73 | 84.63 | 85.13 | 85.90 |
| both / off0 | 70.90 | 92.93 | **91.77** | 87.80 | 81.47 |
| both / off+0.2+0.05 | 70.77 | 92.17 | 86.07 | **91.57** | 86.13 |
| both / off-0.2-0.05 | 70.60 | 92.00 | **81.63** | 79.47 | 76.17 |

- 正偏移过减（+0.5 时完整校准 79.53，x0.5 90.77）；负偏移欠减/翻转（-0.5 时 75.13，低于 no_calib 77.63；head -0.1 84.63 < 87.10）。
- 没有单一 shrink 系数全场景最优；0 偏移 x1、+0.2 x0.8、+0.5 x0.5。
- 若校准数据居中、只是评估起点偏移（diag 日志），校准仍接近正确；真正问题是校准数据被起点偏移污染。
- 结论：reset 校准必须先确认真实起步分布零均值/小方差；否则用独立定位/IMU/里程计，或按偏移先验 shrink，并保留 no_calib 兜底。所有场景 arrival 60/60、off-road 0。

### 4o. Known start-offset correction（Round 91）

目录：`experiments/rl_algorithms/known_offset_bias_calibration_ppo_mock/`。已知起点 pose 时，先从校准样本减掉起点 offset，再估计 bias；K=10，3 seeds：

| 场景 | no_calib | oracle | reset10_unknown | reset10_known |
|---|---:|---:|---:|---:|
| lat+0.5 / off0 | 77.67 | 92.93 | **91.77** | **91.77** |
| lat+0.5 / off+0.2 | 77.37 | 92.63 | 89.67 | **91.33** |
| lat+0.5 / off-0.2 | 77.77 | 92.43 | 85.33 | **91.63** |
| lat+0.5 / off+0.5 | 76.53 | 91.10 | 79.53 | **89.93** |
| lat+0.5 / off-0.5 | 77.63 | 90.77 | 75.13 | **90.40** |
| head+0.1 / off0 | 87.83 | 92.93 | **91.77** | **91.77** |
| head+0.1 / off+0.05 | 87.87 | 92.50 | **92.07** | 91.57 |
| head+0.1 / off-0.05 | 87.53 | 92.57 | 88.37 | **91.47** |
| head+0.1 / off+0.1 | 87.57 | 91.70 | 88.80 | **90.90** |
| head+0.1 / off-0.1 | 87.10 | 91.73 | 84.63 | **90.83** |
| both / off0 | 70.90 | 92.93 | **91.77** | **91.77** |
| both / off+0.2+0.05 | 70.77 | 92.17 | 86.07 | **91.07** |
| both / off-0.2-0.05 | 70.60 | 92.00 | 81.63 | **91.23** |

- `reset10_known` 在所有偏移下稳定在 89.9–91.8，接近 oracle（90.8–92.9）；`reset10_unknown` 在负偏移掉到 75.1–85.3。
- 与 oracle 差 1–2 分主要来自 K=10 有限样本误差；已知 offset 修复了起点污染。
- 前提：起点 pose 可由地图/定位/固定工装获得；定位误差仍需计入。所有场景 arrival 60/60、off-road 0。

### 4p. Localization noise in known-offset calibration（Round 92）

目录：`experiments/rl_algorithms/localization_noise_bias_calibration_ppo_mock/`。known offset 加 i.i.d. 高斯噪声 σ，K=3/10 平均；9 个 lat/head/both 偏移场景，3 seeds：

| σ | oracle mean | known_k3 mean / worst | known_k10 mean / worst |
|---:|---:|---:|---:|
| 0 | 92.03 | 91.35 / 90.23 | 91.07 / 89.93 |
| 0.05 | 92.03 | 91.49 / 90.33 | 91.07 / 89.87 |
| 0.1 | 92.03 | 89.40 / 84.87 | **90.48 / 89.43** |
| 0.2 | 92.03 | 87.66 / 83.50 | **88.44 / 84.90** |

- K=10 在 σ≤0.1 保持 mean ≥90.5、worst ≥89.4；σ=0.2 降到 mean 88.44、worst 84.90。
- K=3 在 σ=0.1 已出现 84.87 的坏场景；定位有噪声时至少 K=10。
- 残余误差约 σ/√K（σ=.2/K=10 → .063），但 reward 仍掉 2–3 分；定位目标应 ≲0.1（1σ）。
- 只测零均值 i.i.d. 噪声；系统性定位 bias 不会被平均掉。所有评估 off-road 0。

### 4q. Systematic localization bias（Round 93）

目录：`experiments/rl_algorithms/systematic_localization_bias_calibration_ppo_mock/`。known offset 加常值定位误差 ε，K=10；按 3 个起点 offset 取 mean/worst，3 seeds：

| 组 | ε | known_k10 mean / worst | oracle mean |
|---|---:|---:|---:|
| lat | 0 | 90.94 / 90.20 | 91.60 |
| lat | 0.05 | 89.66 / 88.83 | 91.60 |
| lat | 0.1 | 88.20 / 87.37 | 91.60 |
| lat | 0.2 | 85.07 / 84.23 | 91.60 |
| lat | 0.5 | 75.08 / 74.37 | 91.60 |
| head | 0 | 92.16 / 91.73 | 92.12 |
| head | 0.02 | 91.77 / 91.40 | 92.12 |
| head | 0.05 | 90.27 / 89.93 | 92.12 |
| head | 0.1 | 87.20 / 86.80 | 92.12 |
| both | (0,0) | 91.36 / 91.07 | 92.37 |
| both | (0.1,0.02) | 87.06 / 86.87 | 92.37 |
| both | (0.2,0.05) | 81.72 / 81.63 | 92.37 |
| both | (0.5,0.1) | 68.22 / 68.07 | 92.37 |

- 常值定位 bias 不会被 K 平均消掉：lat ε=0.5 → 75.08（no_calib ~77.6）；head ε=0.1 → 87.20（~87.8）；both ε=(0.5,0.1) → 68.22，略低于 no_calib ~70.9。
- 对比 Round 92：i.i.d. σ=0.2 K10 仍有 88.44；常值 ε=0.2 只有 85.07。
- 精度要求：lat ε≲0.05、head ε≲0.02–0.05；双通道同时误差更严。K 只降随机噪声，不降常值 bias；需单独估定位 bias 或相对车道感知。所有评估 off-road 0。

### 4r. Delta observations（Round 96）

目录：`experiments/rl_algorithms/delta_obs_ppo_mock/`。观测追加 `[Δspeed, Δlateral, Δheading]`（常值 bias 在差分中抵消），3 seeds：

| 条件 | delta obs (13D) | clean PPO (10D) |
|---|---:|---:|
| clean | 91.77 | **92.9** |
| noise 2.0 | 84.13 | **85.4** |
| delay 3 | 88.10 | **88.7** |
| lat +0.5 | 75.73 | **77.65** |
| head +0.1 | 85.90 | **87.83** |
| both | 69.00 | **70.90** |

- 差分没有改善任何条件，全部略低 0.6–1.9；lat 75.7/76.7/74.8、head 85.9/86.9/84.9、both 68.9/69.9/68.2。
- 结论：差分本身无偏，但 base controller 仍用带 bias 的绝对观测，residual ±0.15 无法纠正底层控制；额外维度还放大噪声。bias 必须在观测/控制器层校准，不能只改策略输入。所有条件 off-road 0。

### 4s. 观测鲁棒性文献（Round 97）

新增 `observation_robustness_survey.md`，三篇训练期方法：

- **SA-MDP**（arXiv:2003.08938，NeurIPS 2020）：有界观测扰动 + policy 平滑正则（KL/动作 L2），可加到 PPO；不需要 adversary 网络。
- **ATLA**（arXiv:2101.08452，ICLR 2021）：learned adversary + 交替训练；history/LSTM 有帮助，但计算量数倍。
- **RORL**（arXiv:2206.02829，NeurIPS 2022）：离线 RL conservative smoothing，兼顾保守性与观测扰动鲁棒性。

解释前面负结果：bias randomization 是无结构 DR；oracle bias 特征/差分/归一化只改输入表示，不提供 worst-case 正则或绝对参考；reset 校准依赖起点先验。**“加特征/加噪声/归一化”不等于观测鲁棒性**。IVFC 下一步先在 mock 做 SA-MDP 正则（β 扫 0.1/0.5/1.0），有收益再考虑 CARLA；ATLA 计算贵、RORL 等 r16 转移。

### 4t. SA-MDP smoothing smoke（Round 98）

目录：`experiments/rl_algorithms/sa_mdp_ppo_mock/`。在 PPO loss 上加 `β * KL(π(.|s) || π(.|s+δ))`，`δ_lat~U(-.5,.5)`、`δ_head~U(-.1,.1)`，每个 minibatch 随机采样：

| β（seed0） | clean | lat +0.5 | head +0.1 | both |
|---:|---:|---:|---:|---:|
| 0 | 93.5 | 77.6 | 87.8 | 70.8 |
| 1 | 92.3 | 75.8 | 85.9 | 69.0 |
| 10 | 93.4 | 77.3 | 87.5 | 70.5 |
| 100 | 93.0 | 76.6 | 86.8 | 69.8 |

- 3 seeds β=10：clean 92.83（92.9）、lat 77.40（77.65）、head 87.57（87.83）、both 70.60（70.90）；全部基本 neutral 或略差。
- 结论：**随机 δ 的 policy KL 平滑不够**；不是 worst-case 鲁棒，且 base controller 仍用带 bias 绝对观测。若继续 SA-MDP，需要 learned adversary/PGD 优化 δ（ATLA 方向），或回到工程校准 + shield。所有条件 off-road 0。

### 4u. PGD SA-MDP adversary smoke（Round 99）

目录：`experiments/rl_algorithms/pgd_sa_mdp_ppo_mock/`。δ 用 3 步 sign-gradient ascent 最大化 KL，投影回 `|δ_lat|≤0.5`、`|δ_head|≤0.1`；β 先 seed0 扫，再 β=0.1 跑 3 seeds：

| β（seed0） | clean | lat +0.5 | head +0.1 | both |
|---:|---:|---:|---:|---:|
| 0.1 | 92.8 | 76.9 | 87.0 | 70.1 |
| 1 | 92.1 | 76.3 | 86.4 | 69.5 |
| 10 | 92.7 | 76.0 | 86.2 | 69.2 |

- 3 seeds β=0.1：clean 92.87（92.9）、lat 77.37（77.65）、head 87.53（87.83）、both 70.60（70.90）；仍 neutral/略差。
- 与 Round 98 随机 δ（β=10：92.83/77.40/87.57/70.60）几乎一样：**瓶颈不是 δ 采样方式，而是 base controller 仍用带 bias 绝对观测，residual ±0.15 权限不足**。
- 若做训练期观测鲁棒性，必须同时让 base controller/状态估计去偏，或扩大 residual 权限；否则 SA-MDP/ATLA 只是平滑被带偏的输入。所有条件 off-road 0。

### 4v. History-based bias estimation（RMA-lite，Round 114）

目录：`experiments/rl_algorithms/history_bias_estimation_mock/`。用 clean PPO α=.15 + 20 步 `(obs, action)` 窗口训练 MLP，预测常值 `(lat_bias, head_bias)`；240 episodes，180/30/30 划分，4 条件 × 6 方法闭环。

| 方法 | lateral MAE | heading MAE |
|---|---:|---:|
| zero | 0.2242 | 0.0464 |
| first_obs（≈reset1） | 0.1415 | 0.0238 |
| first_shrink | **0.1218** | 0.0190 |
| history MLP | 0.1341 | **0.0006** |
| oracle | 0 | 0 |

闭环 reward：

| 条件 | none | oracle | first | first_shrink | history | history_head |
|---|---:|---:|---:|---:|---:|---:|
| clean | 93.5 | 93.5 | 89.5 | 90.7 | 82.2 | 89.8 |
| lat +0.5 | 77.6 | 93.5 | 89.5 | 88.8 | **60.2** | 89.5 |
| head +0.1 | 87.8 | 93.5 | 89.5 | 90.1 | 81.9 | 89.9 |
| both | 70.8 | 93.5 | 89.5 | 87.5 | 72.6 | 89.5 |

- **heading bias 可辨识**（MAE 0.0006），**lateral bias 不可由单条 ego 历史辨识**（0.1341，未超过 first_obs/shrink）；lateral 与初始横向误差混叠。
- `history` 直接校正会过纠：lat+0.5 仅 5/20 arrival、15/20 off-road；`history_head`（lat 用 first、head 用 MLP）≈`first`，无额外收益。
- 与在线标定文献的“地面车辆退化运动”一致（arXiv:2201.09170）；RMA 应估动力学参数，不应估绝对 lateral bias。详见 `adaptation_rma_survey.md`。

## 5. 对 IVFC 的建议

1. **先测量，再增强**：在 CARLA/真实数据上统计速度、横向、航向、历史动作的噪声分布，**常值偏置与零均值噪声分开测**，以及感知→控制的实际延迟；不要凭感觉设 DR 范围。mock 上 lateral ±0.5 的常值偏置（-15.5 reward）远大于 noise 2.0（-7.5）。
2. **第一版不加噪声/延迟/bias 随机化增强**：mock 上 clean 训练已平滑退化，噪声+延迟增强和 bias randomization 反而略降；真实闭环先用 clean residual + SafetyMonitor 做 baseline。bias 需要显式估计/校准；oracle bias 特征也不够，需 curriculum/误差建模，而不是只加观测或随机化。**RMA/history 只适合估 heading bias 和动力学参数；lateral bias 与初始横向误差混叠，单条 ego 历史不可辨识，必须用 reset 校准/相对车道感知/外部参考。**
3. **把延迟作为评估项**：至少测 0/1/2/3 步延迟，报告 reward/progress/arrival/off-road；mock 上简单 delay-aware 无收益，显式 queue 只在 delay3 略好、仍不如 clean 的 0–2 步。若真实延迟 >2 且 clean 明显退化，再试 queue/real-time RL。
4. **视觉 DR 与动力学 DR 分开**：CARLA 天气/光照/纹理可先做视觉 DR；轮胎/制动/转向/延迟需要单独参数化和验证。
5. **RARL 放第二阶段**：等有真实噪声/延迟分布和稳定 baseline 后，再试对抗扰动；不要用 RARL 掩盖模型错误。
6. **安全评估不能只看 reward**：本轮所有条件都到终点、无出界，reward 降但任务没失败；真实场景要额外看 collision/红灯/行人/TTC。

## 6. 下一步

- 在 mock 上加入“延迟 + 噪声 + 弱 base”组合，看是否出现 off-road/arrival 差异；
- 用真实 r16 低维特征统计噪声/延迟，替换当前手工 sigma；
- 若上 CARLA：先做 clean baseline，再做视觉 DR，最后做动力学/延迟 DR；
- 不接 CARLA、不占 GPU；闭环验证等主训练空闲窗口。
