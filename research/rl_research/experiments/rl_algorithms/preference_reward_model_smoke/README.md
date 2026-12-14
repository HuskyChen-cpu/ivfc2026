# Preference reward model smoke（合成 pairwise preference，3 seeds，CPU）

**合成数据 + 小型 MLP，不是 PbRL 策略训练/机器人 benchmark，不是 IVFC/CARLA。** 验证 Bradley-Terry 偏好→奖励模型链路，以及**对称标签噪声 vs 系统性标注 bias** 对奖励恢复的影响。

## 1. 设计

- 每个 trajectory segment 有 4 维已知特征：
  `phi = [progress, comfort, safety, smoothness] ~ N(0.5, 0.2²)`，clip 到 `[0,1]`。
- 隐藏真实奖励：`r* = 1.0·progress + 0.4·comfort + 0.8·safety + 0.3·smoothness`。
- 偏好标签：Bradley-Terry `P(i ≻ j) = sigmoid(β·(r*_i - r*_j))`，β=8；训练 3000 对，2 个随机 segment/对；测试 2000 对。
- 三种标注模式（3 seeds）：
  1. `clean`：无噪声；
  2. `symmetric_flip0.2`：20% 标签随机翻转（对称噪声）；
  3. `comfort_bias0.2`：20% 查询由有偏标注者回答——只看舒适性（comfort）高者偏好，不管真实奖励（系统 bias）。
- Reward model：`4→64→64→1` MLP，loss `BCEWithLogits(R(i)-R(j), y)`，Adam lr 1e-3、800 steps、batch 256；CPU。
- 评估：
  - 确定性排序 pair accuracy（排除 |r_i-r_j|≤.02 的近 tie）；
  - held-out 2000 segments 上 `r_hat` vs `r*` 的 Pearson / Spearman；
  - best-of-10 选择遗憾 `mean(max r* - r*(argmax r_hat))`；
  - 对 `r_hat` 做线性 probe 得到归一化特征权重（除以 progress 权重）；真实权重应归一化为 `[1, .4, .8, .3]`。

## 2. 运行

```bash
cd /home/husky/IdeaProjects/ivfc2026/research/rl_research/experiments/rl_algorithms/preference_reward_model_smoke
CUDA_VISIBLE_DEVICES="" \
  /home/husky/IdeaProjects/ivfc2026_data/envs/rl_research_envs/rl_smoke/bin/python run.py
```

日志：`run.log`。

## 3. 结果（3 seeds mean）

| 标注模式 | pair acc | reward Pearson | reward Spearman | best-of-10 regret | 线性 probe 特征权重（归一化） |
|---|---:|---:|---:|---:|---|
| clean | 0.998 | 0.999 | 0.999 | 0.0006 | [1.00, 0.41, 0.83, 0.31] |
| symmetric_flip0.2 | 0.983 | 0.994 | 0.995 | 0.0018 | [1.00, 0.40, 0.81, 0.28] |
| comfort_bias0.2 | 0.934 | 0.966 | 0.964 | 0.0130 | [1.00, **0.81**, 0.81, 0.29] |

- clean 恢复特征权重 `[1,.41,.83,.31]` ≈ 真实 `[1,.4,.8,.3]`；reward Pearson .999、regret .0006。
- **对称随机 flip 20%**：pair acc 降到 .983、regret 升到 .0018，但 reward 排序/Pearson 仍高（.994），线性 probe 权重只是整体缩小但比例几乎不变 → 对称标注噪声在 toy 里主要衰减 scale，不强烈改变排序。
- **系统性 comfort bias 20%**：comfort 权重从 .40 被拉到 **.81**，reward Pearson 降到 .966，best-of-10 regret 升到 **.0130**（clean 的 ~22×）→ 有偏标注会直接扭曲 reward 结构。
- 全部 finite；总计 **4.24 s** CPU（9 次训练）。

## 4. 不是什么 / 坑

- 不是官方/完整 PbRL 实现：没有 RL policy 训练、没有 reward model 集成/主动查询、没有 segment/轨迹特征提取；只是离线 pairwise reward model。
- 合成特征直接给定，真实驾驶需要从轨迹提取 progress/comfort/safety/smoothness 特征；没有 collision/红灯/失败数据时无法从偏好中学到安全 cost。
- 真实标注噪声可能既非纯对称也非固定 bias，可能随场景/时间变化；β=8 是手工设置。
- 没有 r16 数据、没有 CARLA、没有 GPU。
