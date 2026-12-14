# VecNormalize observation normalization for residual PPO (mock)

**CPU、合成 mock、3 seeds；不是 CARLA benchmark。**  
Round 85 的 SimBa-style critic 失败后，单独验证 SimBa 的一个组件：**running observation normalization（RSNorm 等价物）**。只加 `VecNormalize(norm_obs=True)`，不改网络结构。

## 1. 设计

- strong base + residual PPO α=.15，50k，3 seeds。
- `DummyVecEnv` 外包 `VecNormalize(norm_obs=True, norm_reward=False, clip_obs=10.0)`；策略/价值网络仍 SB3 默认 MLP。
- 评估时用训练得到的 `obs_rms` 手动归一化（固定统计量），覆盖：
  - clean / noise 2.0 / delay 3；
  - 常值 bias：lat +0.5、head +0.1。
- 20 episodes/条件（seeds 123–142）。
- 对照：Round 65 clean PPO（clean 92.9、noise 2.0 85.4、delay 3 88.7）；Round 84/85 的 bias 与 SimBa 结果。

## 2. 运行

```bash
cd experiments/rl_algorithms/vecnormalize_ppo_mock
SEEDS=0,1,2 ../../../envs/rl_smoke/bin/python run.py
```

日志：`run_seed0.log`、`run_seed12.log`。

## 3. 结果（3 seeds mean reward）

| 条件 | VecNormalize PPO | clean PPO（Round 65） | 差异 |
|---|---:|---:|---:|
| clean | **94.03** | 92.9 | +1.1 |
| noise 2.0 | 78.63 | **85.4** | -6.8 |
| delay 3 | 87.77 | **88.7** | -0.9 |
| lat +0.5 | **78.57** | 77.65 | +0.9 |
| head +0.1 | 80.07 | **87.8** | -7.7 |

- 所有条件 arrival 60/60、off-road 0。
- clean 明显提升（94.2/94.2/93.7，方差很小），delay 基本持平，lat+0.5 略好；
- **noise 2.0 明显变差**（82.8/74.1/79.0），**head+0.1 也明显变差**（76.4/86.2/77.6，seed 方差大）。
- 结论：**观测归一化能提升 clean 优化，但不自动提升鲁棒性**；固定 running stats 可能把噪声/偏置放大或改变其分布，clean 收益不能外推到扰动条件。
- 总耗时 59.8 s（3 seeds，含评估）。

## 4. 坑

1. 评估用训练期固定 `obs_rms`，不是 test-time 自适应；真实部署若在线更新统计量，结果可能不同。
2. 只做 obs norm，没有 reward norm / 正交初始化 / 网络结构改动；不是完整 SimBa。
3. noise/head bias 的退化可能来自归一化后的有效噪声尺度变化，需单独扫 clip_obs/是否归一化特定维度。
4. 3 seeds、20 episodes；head+0.1 的 seed1 86.2 明显高于 seed0/2。
5. 所有条件都到终点、无出界；reward 差异只是控制质量。

## 5. 下一步

- 只归一化部分维度（速度/位置），不归一化噪声敏感的 heading/lateral；
- 对比 test-time 更新 vs 固定统计量；
- 在归一化后再试 SimBa critic（RSNorm + residual 组合）；
- 真实 r16/CARLA 前不直接换主栈；仍 CPU-only，不接 CARLA。
