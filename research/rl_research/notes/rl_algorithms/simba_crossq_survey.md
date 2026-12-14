# SimBa / CrossQ / DroQ survey（简版）

快照：2026-12-12。只读 survey；未新增训练；不接 CARLA、不占 GPU。  
目标：补充三篇“用架构/训练技巧提升样本效率”的工作，判断是否值得改 IVFC 的 MLP policy/critic。

## 1. SimBa（arXiv:2410.09754，ICLR 2025）

- 全称：*SimBa: Simplicity Bias for Scaling Up Parameters in Deep Reinforcement Learning*。
- 核心：给 MLP 加三种“简单性偏置”：
  1. **RSNorm**：用 running mean/std 标准化观测；
  2. **residual feedforward block**：`x + MLP(LayerNorm(x))`，保留线性通路；
  3. **post-LayerNorm**：输出前再 LayerNorm。
- 结论：在 SAC/PPO/TD-MPC2 上，SimBa 让“加大 critic 宽度”持续变好；普通 MLP 加大反而退化。
- 细节：主要收益来自 **critic 加宽**；actor 加宽收益有限；输入维度越高，SimBa 优势越明显。
- 对 IVFC：10 维 mock 输入维度低，SimBa 的收益可能有限；但 RSNorm + residual + LayerNorm 是低风险改动，可先在 mock PPO/SAC 上试。
- 坑：SB3 默认 `MlpPolicy` 把 actor/critic 网络耦合；要改 critic 结构需要自定义 policy 或 `policy_kwargs` 的 `net_arch`/`features_extractor`，不是一行开关。

## 2. CrossQ（arXiv:1902.05605，ICLR 2024）

- 全称：*CrossQ: Batch Normalization in Deep Reinforcement Learning for Greater Sample Efficiency and Simplicity*。
- 核心：SAC + **BatchNorm/Batch Renorm**，**去掉 target network**；把 `(s,a)` 与 `(s',a')` 拼成一个 batch 做一次前向，解决 BN 统计分布不匹配；再加宽 critic。
- 结果：UTD=1 就能匹配/超过 REDQ/DroQ（UTD=20）的样本效率，梯度步数少约 20×，wall-clock 约 4× 快。
- 对 IVFC：单卡 CARLA rollout 慢，CrossQ 的低 UTD/低计算量有吸引力；SB3-Contrib 已提供 CrossQ（我们只跑过 10k Pendulum link smoke，-131.8，不能评价）。
- 坑：BatchNorm 在在线非平稳/小 batch 下要小心；动作范围/residual 后处理可能影响 BN 统计；需要与 SB3-Contrib 版本对齐。

## 3. DroQ（arXiv:2110.02034，ICLR 2022）

- 全称：*Dropout Q-Functions for Doubly Efficient Reinforcement Learning*。
- 核心：critic 加 dropout + LayerNorm，使用 **高 UTD（20）** 和 target networks；用 dropout 代替 ensemble 降低计算。
- 结果：样本效率高，但梯度步数是 UTD=20，计算量明显高于 CrossQ；SBX 支持 DroQ。
- 对 IVFC：如果 CARLA 采样极贵、GPU 计算相对便宜，DroQ 可作为备选；但单卡 24GB + 主训练串行时，UTD=20 不一定划算。
- 坑：dropout 与 BN/LayerNorm 的组合敏感；高 UTD 训练时间长；SB3 主库没有 DroQ。

## 4. 对比

| 方法 | 基础 | 关键改动 | UTD | Target net | Ensemble | 计算 | IVFC 优先级 |
|---|---|---|---|---:|---|---|---|---|
| SimBa | 任意 | RSNorm + residual + LayerNorm，宽 critic | 原算法 | 原算法 | 无 | 低–中 | 中（低风险架构试验） |
| CrossQ | SAC | BatchNorm + 去 target + 联合前向 + 宽 critic | 1 | 无 | 无 | 低 | 中（SB3-Contrib 可用） |
| DroQ | SAC | dropout + LayerNorm + 高 UTD | 20 | 有 | 无（dropout） | 高 | 低–中（采样贵时） |

## 5. Mock smoke：SimBa-style critic（Round 85）

目录：`experiments/rl_algorithms/simba_critic_ppo_mock/`。只替换 SB3 PPO 的 critic trunk（LayerNorm + 2 residual blocks + post-LayerNorm），actor 保持默认；3 seeds，50k：

| 条件 | SimBa critic | clean PPO |
|---|---:|---:|
| clean | 90.6 | **92.9** |
| noise 2.0 | 84.43 | **85.4** |
| delay 3 | 86.97 | **88.7** |

- 所有条件 arrival 60/60、off-road 0。
- 简化 SimBa critic 全面略差（-1.0~-2.3），seed2 掉到 87.2；不是免费提升。
- 缺少 RSNorm/正交初始化/调参，且 10 维任务小；不能据此否定 SimBa 论文，只说明“只换 critic trunk”在 mock 上无效。

## 6. Mock smoke：VecNormalize（RSNorm 组件，Round 86）

目录：`experiments/rl_algorithms/vecnormalize_ppo_mock/`。不改网络，只加 `VecNormalize(norm_obs=True)`，3 seeds，50k；评估用固定 `obs_rms` 手动归一化：

| 条件 | VecNormalize PPO | clean PPO |
|---|---:|---:|
| clean | **94.03** | 92.9 |
| noise 2.0 | 78.63 | **85.4** |
| delay 3 | 87.77 | **88.7** |
| lat +0.5 | **78.57** | 77.65 |
| head +0.1 | 80.07 | **87.8** |

- 所有条件 arrival 60/60、off-road 0。
- clean +1.1、lat+0.5 +0.9、delay 基本持平；**noise 2.0 -6.8、head+0.1 -7.7**。
- 结论：**观测归一化提升 clean 优化，但不自动提升鲁棒性**；固定 running stats 可能改变噪声/偏置的有效尺度。clean 收益不能外推到扰动条件。

## 7. Mock smoke：Selective normalization（Round 87）

目录：`experiments/rl_algorithms/selective_vecnormalize_ppo_mock/`。自定义 running mean/var，只归一化选定维度，其余原样；3 seeds，50k：

| 条件 | all（全维） | speed_only | speed_lathead | nongeom | clean PPO |
|---|---:|---:|---:|---:|---:|
| clean | **94.03** | 92.77 | 93.30 | 92.70 | 92.9 |
| noise 2.0 | 79.80 | **84.80** | 84.63 | 81.17 | **85.4** |
| delay 3 | 89.77 | 89.00 | **91.67** | 64.43 | 88.7 |
| lat +0.5 | 78.63 | 77.07 | 77.17 | 76.80 | 77.65 |
| head +0.1 | 78.17 | **87.23** | 82.17 | 87.30 | **87.8** |

- `speed_only` 基本等于 baseline：没有 clean 收益，也没有鲁棒性损失。
- `speed_lathead` clean 93.3、delay 91.67，但 head+0.1 仍掉到 82.17。
- `nongeom` clean 92.7、head 87.3，但 **delay 3 崩到 64.43，25/60 off-road**。
- 结论：**clean 收益与几何量（lateral/heading）running norm 绑定，而它正是 head bias 退化来源**；没有找到同时提升 clean 和 bias 鲁棒性的组合。归一化 prev_action/progress 还会引入 delay 崩溃。
- 实现坑：第一版方差更新写错（`var += delta*(x-mean)/count`，不是 Welford M2），buggy 版本 clean 只有 72–76；修复后回到 93+。buggy 日志保留但不引用。

## 8. Mock smoke：Fixed-scale scaling（Round 88）

目录：`experiments/rl_algorithms/fixed_scale_ppo_mock/`。用固定常数缩放选定维度，无 running stats、无 clip；3 seeds，50k：

| 条件 | fixed_all | fixed_speed_only | fixed_geom | fixed_nongeom | clean PPO |
|---|---:|---:|---:|---:|---:|
| clean | 89.47 | 92.73 | 91.73 | 89.20 | **92.9** |
| noise 2.0 | 81.07 | **85.20** | 84.93 | 82.77 | **85.4** |
| delay 3 | 68.53 | 87.67 | 88.33 | **88.47** | **88.7** |
| lat +0.5 | 75.20 | **77.27** | 77.07 | 73.73 | **77.65** |
| head +0.1 | 80.70 | **87.37** | 87.00 | 84.07 | **87.8** |

- `fixed_speed_only` ≈ baseline；没有收益也没有损失。
- `fixed_geom` seed0 93.1 但 3-seed mean 91.73；单 seed 假象。
- `fixed_all` clean 89.47、delay 68.53（3/20 off-road）；固定全维缩放伤任务。
- 结论：**固定缩放也不是免费提升**；running norm 的 head bias 退化不是单纯尺度放大（fixed_geom head 87.0 vs running 82.17），但固定缩放也没拿到 clean 收益。下一步转显式 bias 估计/校准，不再扫归一化常数。

## 9. Mock smoke：Combined SimBa + VecNorm（Round 94）

目录：`experiments/rl_algorithms/simba_norm_ppo_mock/`。SimBa critic trunk + 正交初始化 + VecNormalize(norm_obs)，3 seeds：

| 条件 | 组合版 | clean PPO | SimBa-only | VecNorm-only |
|---|---:|---:|---:|---:|
| clean | 78.27 | **92.9** | 90.6 | **94.03** |
| noise 2.0 | 76.97 | **85.4** | 84.43 | 78.63 |
| delay 3 | 77.70 | **88.7** | 86.97 | 87.77 |
| lat +0.5 | 69.33 | **77.65** | – | 78.57 |
| head +0.1 | 61.83 | **87.8** | – | 80.07 |

- 所有条件 arrival 60/60、off-road 0。
- 组合版全面崩；ORTHO=0 的 seed0 仍 clean 74.1，说明正交初始化不是主因。
- 单独 SimBa 90.6、单独 VecNorm 94.03，组合 78.27：**组件不是加法**，VecNormalize 与 input LayerNorm/残差 trunk 有负交互。
- 不是完整 SimBa（缺 residual scaling/zero-init/原 RSNorm），但足以说明不能直接拼接；下一步做单组件消融 + value loss/grad 诊断。
- **消融（Round 95，seed0）**：去掉 input LayerNorm、改成投影后 LayerNorm，clean 74.4→80.0，仍远低于 baseline 92.9，head 72.9 vs 87.8；再加 residual zero-init 更差（clean 75.1、head 62.4）。说明负交互不是 input LN/初始化单独造成，暂停止 SimBa 组合。

## 10. 对 IVFC 的建议

1. **SimBa 组合已试但负结果**：单独 critic 90.6、单独 obs norm 94.03、组合 78.27；先做 input LayerNorm/残差缩放/zero-init 消融，不要直接改主训练。
2. **CrossQ 作为 SB3-Contrib 备选**：如果 CARLA rollout 是瓶颈、GPU 计算有余，再试 CrossQ；先 Pendulum/mock link + 3 seeds，不要用 10k smoke 评价。
3. **DroQ 不优先**：UTD=20 与单卡 CARLA 串行窗口冲突；除非确认采样成本远高于计算。
4. **不要继续扫归一化常数**：全维/running/selective/fixed 都没有同时提升 clean 和 bias；优先显式 bias 估计/校准层，且必须扫 delay 0–3（`nongeom` running norm delay 崩）。
5. **不要只看样本效率**：IVFC 还要看动作平滑、SafetyMonitor 干预、碰撞/红灯；架构改动可能改变动作分布。
6. **所有改动保持 CPU mock 先行**；真实 CARLA 仍需单独窗口。

## 11. 下一步

- 诊断组合版：去 input LayerNorm、residual scaling/zero-init、记录 value loss/grad norm/explained variance；
- 显式 bias 估计/校准层（用控制器误差/低通估计）；
- 训练期对称 bias 课程 + 校准；
- CrossQ：用 `envs/rl_contrib` 跑 Pendulum 50k + mock 3 seeds；DroQ 暂不投入；
- 仍 CPU-only，不接 CARLA。
