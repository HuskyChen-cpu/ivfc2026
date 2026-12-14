# RMA / 在线适应 survey：能学的是动力学，不是绝对横向 bias

更新：2026-12-13  
范围：RMA 及其“用历史估计环境因子”的思路，和 IVFC 的常值传感器 bias 问题的区别。  
结论先行：**RMA 式 history adaptation 适合估计动力学/环境参数（摩擦、载荷、执行器增益、延迟等），不适合单独估计绝对横向定位 bias；后者在直线/匀速等退化运动下不可观测，需要外部参考或多 reset 先验。**

## 1. RMA（Rapid Motor Adaptation）

- 论文：Kumar, Fu, Pathak, Malik, *RMA: Rapid Motor Adaptation for Legged Robots*, RSS 2021，arXiv:2107.04034。
- 链接：https://arxiv.org/abs/2107.04034
- 核心结构：
  - **base policy** π：输入当前本体状态、上一动作、特权环境因子 `e_t`（摩擦、载荷、地形等），输出关节目标；用 PPO 在仿真中训练。
  - **environment factor encoder** μ：把 `e_t` 编码成低维 latent `z_t`。
  - **adaptation module** φ：用最近一段 `(state, action)` 历史预测 `z_t`；监督学习，标签来自仿真中的特权 `z_t`。
  - 部署时 φ 以较低频率（论文 10 Hz）更新 `z_t`，base policy 以 100 Hz 运行；无需真实世界微调。
- 关键假设：**历史动作和本体响应能反映环境动力学**。RMA 的实验是地形/载荷/磨损等动力学变化，不是“绝对横向定位偏了 0.5 m 但 ego 观测看起来正常”。
- 训练成本：论文级十亿级仿真步 / 单 GPU 数小时；IVFC 不能直接复现，只能借结构。

## 2. 为什么 RMA 不等于 sensor bias 校准

把 IVFC 的观测写成：

```text
lateral_meas = lateral_true + b_lat
heading_meas = heading_true + b_head
```

- `b_head` 可以通过 `Δheading_meas` 与 `steer` 的关系估计：`Δheading_true = k * steer * dt`，而 `Δheading_meas = Δheading_true`（常值 bias 差分后消失）。所以 **heading bias 是可辨识的**。
- `b_lat` 不行：`Δlateral_meas = Δlateral_true`，常值 bias 在差分后也消失；单条轨迹里 `b_lat` 与初始横向误差 `lateral_true(0)` 完全混在一起。没有外部参考（车道线、地图、GNSS、多 reset 先验），ego 历史无法区分“车真的偏了 0.5 m”和“传感器偏了 0.5 m”。
- 这不是 RMA 的实现问题，而是**可观测性**问题。在线标定文献也反复指出：地面车辆的直线/匀速运动是退化运动，IMU/外参的在线标定在退化运动下不可观；例如 Geneva et al., *Online Self-Calibration for Visual-Inertial Navigation Systems: Models, Analysis and Degeneracy*（arXiv:2201.09170）明确指出 ground vehicle 的退化运动会让在线 IMU 内参标定不可靠。

## 3. CPU probe：history MLP 能估 heading，估不了 lateral

目录：`experiments/rl_algorithms/history_bias_estimation_mock/`。  
设置：

- clean residual PPO α=.15（50k）先训练好，作为部署策略；
- 240 个 episode，随机 `b_lat ~ U(-0.5, 0.5)`、`b_head ~ U(-0.1, 0.1)`；60% 用 PPO、40% 用随机 residual 采集；
- 输入 20 步窗口（13 维/步：speed、lat/head 测量、target_speed、上一动作、当前动作、Δlat/Δhead），MLP 128×128，监督预测 `(b_lat, b_head)`；
- 按 episode 划分 180/30/30，评估 episode 级 MAE；再做闭环 20 episodes × 4 条件。

### 3.1 离线 bias MAE

| 方法 | lateral MAE | heading MAE |
|---|---:|---:|
| zero（不估） | 0.2242 | 0.0464 |
| first obs（重置首帧，≈reset1） | 0.1415 | 0.0238 |
| first obs + 线性 shrink | **0.1218** | 0.0190 |
| history MLP（20 步） | 0.1341 | **0.0006** |
| oracle | 0 | 0 |

- **heading bias 几乎被完美估计**（0.0006），符合“差分后可辨识”的分析。
- **lateral bias 没有实质改善**：history MLP 0.1341，反而略差于 first obs 0.1415 的简单基线；线性 shrink 最好 0.1218，但仍远高于 oracle。
- 说明 history encoder 主要学到了“heading 动力学”，没有突破 lateral 的可观测性限制。

### 3.2 闭环（20 episodes/条件，reward）

| 条件 | none | oracle | first | first_shrink | history | history_head |
|---|---:|---:|---:|---:|---:|---:|
| clean | 93.5 | 93.5 | 89.5 | 90.7 | **82.2** | 89.8 |
| lat +0.5 | 77.6 | 93.5 | 89.5 | 88.8 | **60.2** | 89.8 |
| head +0.1 | 87.8 | 93.5 | 89.5 | 90.1 | **81.9** | 89.9 |
| both | 70.8 | 93.5 | 89.5 | 87.5 | **72.6** | 89.5 |

- `history`（同时用 MLP 的 lat/head 估计）**最差**：clean 82.2、lat+0.5 60.2，lat+0.5 有 15/20 off-road；错误 lateral 估计会把车推出去，clean 上也会预测非零 bias（训练先验的均值）。
- `history_head`（lat 用 first obs，head 用 MLP）与 `first` 基本一致（89.5–89.9），没有额外收益；说明 head 估计虽准，但瓶颈仍是 lateral。
- `first` 在所有 bias 条件下 reward 都是 89.5（把常值 bias 抵消，但把初始状态误差留下了），与之前 reset1 的 88.17 同量级；`first_shrink` 在 clean/head 更好，但在 lat+0.5/both 过减，和之前“没有单一 shrink 最优”的结论一致。
- 所有方法都 20/20 arrival（除 history 的 17/5/17/13）；失败主要是横向/出界，不是任务无法完成。

## 3b. 正面对照：drag 是可辨识的动力学参数（Round 115）

目录：`experiments/rl_algorithms/rma_drag_adaptation_mock/`。把 mock 的 `drag` 设为变量（0.05–0.35，nominal 0.15），训练：

- `nominal`：10 维观测，只在 drag=0.15 训练；
- `oracle`：11 维观测，追加 true drag，训练时随机 drag；
- `history`：11 维观测，追加 20 步 history MLP 估计的 drag。

nominal/oracle 各 200k 步，3 seeds；drag 估计 MAE 与闭环 reward：

| 方法 | drag MAE |
|---|---:|
| nominal（固定 0.15） | 0.0943 |
| history MLP | **0.0005 ± 0.0002** |
| oracle | 0 |

| drag | nominal | oracle | history |
|---:|---:|---:|---:|
| 0.05 | 74.2 ± 0.3 | 76.9 ± 1.6 | 76.3 ± 1.8 |
| 0.10 | 83.6 ± 0.4 | 84.3 ± 0.0 | 83.9 ± 0.0 |
| 0.15 | 93.1 ± 0.4 | 93.1 ± 0.1 | 93.1 ± 0.2 |
| 0.25 | 72.0 ± 0.4 | **85.9 ± 0.6** | **85.9 ± 0.6** |
| 0.35 | 50.4 ± 0.5 | **81.5 ± 0.3** | **81.4 ± 0.2** |

- 所有条件 60/60 arrival、0 off-road；差异是速度/舒适，不是安全。
- **history ≈ oracle**，说明 drag 可辨识、估计误差不传递到闭环；高 drag 下 reward +31。
- **50k 的 oracle 是假负结果**：0.05/0.15/0.35 分别为 51.2/68.7/79.4（nominal 74.5/93.5/50.9），低/中 drag 反而更差；200k 才修好。RMA 式条件化是样本饥饿的，报告时必须写训练步数。
- 与 Round 114 对照：**动力学参数可以从 history 估；绝对 lateral bias 不能**。RMA 的方向是对的，但只适用于前者。

## 3c. 第二个参数：steer gain 可辨识，但没有稳定控制收益（Round 116）

目录：`experiments/rl_algorithms/rma_steer_adaptation_mock/`。把 steer 动作在送入 env 前乘 `steer_gain ∈ [0.6,1.4]`（nominal 1.0），同样训练 nominal/oracle 各 200k、3 seeds；history MLP 20 步：

| 方法 | gain MAE |
|---|---:|
| nominal（固定 1.0） | 0.1898 |
| history MLP | **0.0341 ± 0.0032** |
| oracle | 0 |

| gain | nominal | oracle | history |
|---:|---:|---:|---:|
| 0.6 | 92.4 ± 0.2 | 92.7 ± 0.1 | 92.7 ± 0.1 |
| 0.8 | 92.8 ± 0.3 | 93.1 ± 0.1 | 93.1 ± 0.1 |
| 1.0 | 93.1 ± 0.4 | 93.3 ± 0.1 | 93.3 ± 0.1 |
| 1.2 | 93.2 ± 0.4 | 93.4 ± 0.2 | 93.4 ± 0.2 |
| 1.4 | 93.3 ± 0.4 | 93.4 ± 0.2 | 93.5 ± 0.2 |

- 所有条件 60/60 arrival、0 off-road；oracle/history 只比 nominal 高 0.1–0.4，且逐 seed 方向不一致，**不能宣称稳定收益**。
- 50k 的 oracle/history 反而低 1.1–1.5；200k 追平/略超，但仍没有 drag 那样的大收益。
- 解释：强反馈 base controller 对 steer gain 本身有鲁棒性；drag 在高值时会显著掉速，所以“必须适应”。**可辨识 ≠ 值得适应**。

## 3d. 敏感性矩阵：先筛参数，再做 RMA（Round 117）

目录：`experiments/rl_algorithms/sensitivity_matrix_mock/`。训练一个 nominal residual PPO（默认参数，50k，3 seeds），然后 one-at-a-time 扰动参数；所有条件 20 episodes × 3 seeds：

| 参数 | 网格 | 最大 drop vs nominal | 结论 |
|---|---|---|---|
| `max_accel` | 1.5–4.5 | **36.6**（1.5） | 最敏感；低油门权限最伤 |
| `drag` | 0.075–0.30 | **31.5**（0.30）；14.2（0.075） | 高/低都敏感，高 drag 更伤 |
| `steer_gain` | 0.70–1.30 | 0.4（0.70） | 基本无关；与 Round 116 一致 |
| `max_decel` | 2.5–7.5 | **0.0** | 策略完全不刹车（brake=0），本 mock 中无关 |

组合条件：

| 条件 | reward | drop | 速度 |
|---|---:|---:|---:|
| combo_low | 90.4 ± 0.3 | 2.5 | 5.79 |
| combo_high | 93.4 ± 0.5 | -0.5 | 5.92 |
| combo_worst | **-7.3 ± 0.4** | **100.2** | **3.95** |

- `combo_worst` 仍 60/60 arrival、0 off-road，但速度 3.95、reward 为负；**只看到达率/出界会漏掉严重退化**。
- 组合 drop 100.2 > 单参数 drop 之和（≈68.5），说明耦合/非线性会放大。
- `diag_brake.log`：nominal 的 brake_mean=0、brake_max=0；`max_decel` 2.5/7.5 结果完全相同。brake gain 要在“需要刹车”的场景重测。
- 结论：RMA 优先级 **max_accel / drag > brake（若会用）> steer_gain**；敏感性矩阵是 RMA 的前置筛选，不要因为参数可辨识就加模块。

## 3e. Brake-required stop task：brake gain 在需要刹车时才重要（Round 118）

目录：`experiments/rl_algorithms/brake_task_mock/`。前 50 m 目标 6 m/s；50 m 后 target=0，成功条件为 50–65 m 内降到 `speed<=0.75 m/s`（rolling stop）；residual PPO 200k × 3 seeds，评估 `max_decel ∈ {2.5,3.5,5,6.5,7.5}`：

| brake gain | success/20 | overshoot/20 | stop progress | final speed | reward | brake mean |
|---:|---:|---:|---:|---:|---:|---:|
| 2.5 | 0 | 20 | 65.1 | 2.34 | -38.6 | 0.045 |
| 3.5 | 0 | 20 | 65.1 | 1.49 | -38.5 | 0.049 |
| 5.0 | 20 | 0 | 63.5 | 0.66 | -20.6 | 0.050 |
| 6.5 | 20 | 0 | 61.5 | 0.65 | -10.8 | 0.044 |
| 7.5 | 20 | 0 | 60.4 | 0.71 | -5.6 | 0.041 |
| base（0 residual） | 0 | 20 | 65.2 | 4.25 | -43.9 | 0.000 |

- 低 gain（2.5/3.5）全部 overshoot；gain ≥5 全部成功；base 完全不刹车，全部失败。
- 3 seeds × 20 episodes；表中 success/20 是单 seed 计数，3 seeds 方向一致（总 0/60 或 60/60）。
- 0.3 m/s 全停 pilot（seed0，200k）仍 0/20；50–65 m / 0.3 m/s 对当前 residual 权限太紧，放宽到 0.75 才有梯度。**不能宣称完全停车**。
- 结论：**Round 117 的 max_decel 零影响是任务依赖**；brake-required 场景里 brake gain 决定能否停住，RMA 优先级应按场景分：speed tracking 看 max_accel/drag，brake-required 看 brake gain。

## 3f. Brake-gain RMA：可辨识但不可执行（Round 119）

目录：`experiments/rl_algorithms/brake_gain_rma_mock/`。在 Round 118 的 stop 任务上训练 nominal（10 维，gain=5）和 oracle（11 维，true gain，随机 2.5–7.5）各 200k、3 seeds；history 用 10 步 MLP 估 brake gain：

| 方法 | brake gain MAE |
|---|---:|
| nominal（固定 5.0） | 1.3399 |
| history MLP | **0.0413 / 0.0476 / 0.9174**（3 seeds） |
| oracle | 0 |

闭环 success（每条件 3 seeds × 20 episodes）：

| gain | nominal | oracle | history |
|---:|---:|---:|---:|
| 2.5 | 0/60 | 0/60 | 0/60 |
| 3.5 | 0/60 | 0/60 | 0/60 |
| 5.0 | 60/60 | 60/60 | 60/60 |
| 6.5 | 60/60 | 60/60 | 60/60 |
| 7.5 | 60/60 | 60/60 | 60/60 |

- oracle 知道真实 gain 也没有改善低 gain（2.5/3.5 仍全失败）；高 gain 的 stop progress 与 nominal 几乎一样。
- history ≈ oracle；seed2 估计 MAE 0.917，闭环仍≈oracle。
- **Feature ablation**：真实 gain=5 时，仅把 oracle 观测里的 gain feature 改成 2.5/5/7.5，reward -20.37/-20.36/-20.37、stop progress 63.47/63.46/63.46、brake_mean 0.0501——**policy 忽略 gain feature**。
- 结论：brake gain 可辨识，但当前 residual 权限/任务设计下**不可执行（not actionable）**；RMA 需要“参数可辨识 + 知道后能采取不同且可执行的动作”。drag 满足，steer 不需要，brake 是“需要但不可执行”的负结果。
- 修复方向：更大 brake residual 权限、提前 target=0、base controller 加刹车；否则 observation conditioning 是空操作。

## 3g. Actionability 修复：更大 brake 权限让低 gain 可停（Round 120）

目录：`experiments/rl_algorithms/brake_actionability_mock/`。同一个 stop 任务，把 brake residual 权限从 α=.15 提到 **α_brake=.5**，重训 nominal/oracle/history 200k × 3 seeds：

| gain | nominal reward | oracle reward | history reward |
|---:|---:|---:|---:|
| 2.5 | 8.2 ± 0.9 | **10.1 ± 0.7** | 7.0 ± 1.2 |
| 3.5 | 18.1 ± 0.5 | **18.7 ± 0.2** | 17.2 ± 1.0 |
| 5.0 | 25.0 ± 1.1 | 25.5 ± 0.3 | 25.2 ± 0.2 |
| 6.5 | 30.3 ± 1.0 | 30.4 ± 0.2 | 30.6 ± 0.3 |
| 7.5 | 32.7 ± 1.0 | 32.2 ± 0.2 | 33.0 ± 0.1 |

- **所有方法、所有 gain 都 60/60 success、0 overshoot、0 off-road、0 timeout**。
- Round 119 里 gain 2.5/3.5 nominal 是 0/60、reward -38.6/-38.5；现在 60/60、reward 8.2/18.1。**低 gain 失败是权限不够，不是不可控。**
- oracle 只在低 gain 小幅收益（2.5 +1.9、3.5 +0.6），高 gain 略负；history 低 gain 低于 nominal（7.0 vs 8.2）。
- Feature ablation（α=.5，真实 gain=5）：feature 2.5/5/7.5 → reward 22.36/24.78/23.74，行为有可见差异，说明 policy 开始用 gain 输入；但收益不大。
- 结论：**先修 action space/权限/base controller，再谈 RMA**；权限足够时，一个鲁棒 nominal 可能已经够用，brake-gain RMA 的边际收益不足以抵消估计误差和复杂度。

## 4. 对 IVFC 的建议

1. **RMA 只借“历史适应动力学”的结构，并且要同时满足“可辨识 + 可执行”**：drag 满足（MAE 0.0005，高 drag reward +31）；steer gain 可估（MAE 0.034）但不需要（闭环收益 ≤0.4）；brake gain 可估（MAE ~0.04–0.9）但当前 residual 权限/任务下不可执行（oracle 也救不了低 gain）。真实系统可估 drag、brake gain、steer gain、latency、载荷，而不是绝对横向定位 bias。
2. **先做参数敏感性矩阵，并按场景分开**：speed-tracking 矩阵：max_accel -36.6、drag -31.5、steer_gain -0.4、max_decel 0（策略 brake=0）；brake-required stop 任务：brake gain 2.5/3.5 全 overshoot，≥5 全部成功。`max_decel` 的零影响是任务依赖，不是物理不重要。只对“掉得多”的参数做 RMA，并同时看 reward/速度/时间/comfort，不要只看 arrival/off-road。
3. **再做 actionability 检查**：知道真实参数后，policy 是否会采取不同且可执行的动作？brake-gain Round 119（α=.15）的 feature ablation 2.5/5/7.5 完全一样——policy 忽略 gain；Round 120 把 brake 权限提到 α_brake=.5 后，nominal 在 2.5–7.5 全部 60/60 success，oracle 低 gain 只 +1.9，feature ablation 有可见差异但收益不大。**actionability 首先是动作空间/权限问题；先修 residual 权限/刹车时机/base controller，再谈 RMA；权限足够时鲁棒 nominal 可能已经够用。**
4. **常值 lateral bias 必须用外部参考/多 reset 先验**：车道线相对位置、地图匹配、GNSS/RTK、或多次 reset 的零均值假设；不要指望单条 ego 历史“自己学会”。
5. **heading bias 可以优先在线估**：它对控制影响较小但可辨识；lateral bias 是主因，必须单独工程校准。
6. **不要把 history encoder 直接接在 residual 前面**：probe 里 history 的 lateral 误差会造成过纠/出界；如果要用，至少用 first obs/shrink 兜底，并只在 heading 通道启用。drag 的 history 结果则是正面的，关键是参数可辨识且可执行。
7. **RMA 的训练成本也不匹配**：论文级十亿级步 + 特权环境因子；mock drag 已需要 200k 步/策略。IVFC 第一版仍 PPO α=.15 + shield + 校准，RMA 放二期。

## 5. 复现

```bash
# Round 114：history 估 sensor bias（负结果）
cd experiments/rl_algorithms/history_bias_estimation_mock
../../../envs/rl_smoke/bin/python run.py

# Round 115：history 估 drag（正结果，200k）
cd experiments/rl_algorithms/rma_drag_adaptation_mock
NOMINAL_STEPS=200000 ORACLE_STEPS=200000 SEEDS=0,1,2 \
  ../../../envs/rl_smoke/bin/python run.py

# Round 116：history 估 steer gain（中性/负结果，200k）
cd experiments/rl_algorithms/rma_steer_adaptation_mock
NOMINAL_STEPS=200000 ORACLE_STEPS=200000 SEEDS=0,1,2 \
  ../../../envs/rl_smoke/bin/python run.py

# Round 117：参数敏感性矩阵（50k nominal；3 seeds）
cd experiments/rl_algorithms/sensitivity_matrix_mock
SEEDS=0,1,2 ../../../envs/rl_smoke/bin/python run.py
../../../envs/rl_smoke/bin/python diag_brake.py

# Round 118：brake-required stop task（200k；3 seeds）
cd experiments/rl_algorithms/brake_task_mock
TRAIN_STEPS=200000 SEEDS=0,1,2 ../../../envs/rl_smoke/bin/python run.py

# Round 119：brake-gain RMA（200k；3 seeds）
cd experiments/rl_algorithms/brake_gain_rma_mock
NOMINAL_STEPS=200000 ORACLE_STEPS=200000 SEEDS=0,1,2 \
  ../../../envs/rl_smoke/bin/python run.py
../../../envs/rl_smoke/bin/python diag_gain_feature.py

# Round 120：brake actionability（α_brake=.5；3 seeds）
cd experiments/rl_algorithms/brake_actionability_mock
ALPHA_BRAKE=0.5 NOMINAL_STEPS=200000 ORACLE_STEPS=200000 SEEDS=0,1,2 \
  ../../../envs/rl_smoke/bin/python run.py
ALPHA_BRAKE=0.5 ../../../envs/rl_smoke/bin/python diag_gain_feature.py
```

日志：`history_bias_estimation_mock/run.log`、`run2.log`；`rma_drag_adaptation_mock/run.log`、`run_oracle200k.log`、`run_both200k.log`、`run_seeds12_200k.log`、`run_alpha05.log`；`rma_steer_adaptation_mock/run_50k.log`、`run_200k.log`；`sensitivity_matrix_mock/run.log`、`diag_brake.log`；`brake_task_mock/run.log`、`run_200k_stop075.log`、`run_200k.log`、`run_50k.log`；`brake_gain_rma_mock/run.log`、`run_200k.log`、`run_50k.log`、`diag_gain_feature.log`；`brake_actionability_mock/run.log`、`run_ab05_200k.log`、`diag_gain_feature.log`。  
首次运行会训练并缓存 `ppo_clean.zip`（bias probe）；可删除后重训。

## 6. 参考

- RMA: https://arxiv.org/abs/2107.04034
- Online Self-Calibration for Visual-Inertial Navigation Systems: https://arxiv.org/abs/2201.09170
- Online IMU-odometer Calibration using GNSS Measurements for Autonomous Ground Vehicle Localization: https://arxiv.org/abs/2510.08880
- Degenerate Motions of Multisensor Fusion-based Navigation (ICRA 2024): https://www.chuchuchen.net/s/Lee2024ICRA.pdf
