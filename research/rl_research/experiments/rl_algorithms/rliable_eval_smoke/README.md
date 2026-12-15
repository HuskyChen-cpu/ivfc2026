# rliable-style 统计评估 smoke（合成 score matrix，3 worlds，CPU）

**合成分数矩阵，不是官方 rliable 代码/IVFC/CARLA。** 验证 IQM / median / stratified bootstrap CI / catastrophic rate / performance profile / probability of improvement 等稳健评估指标，并展示 mean 与 IQM 可能给出相反排序。

## 1. 设计

- 3 methods × 20 tasks × 10 seeds，3 independent worlds；每个 run 分数 ∈ [0,1]：
  - `spiky_high`：85% `N(0.84, 0.06²)` + 15% `N(0.08, 0.04²)`（高 IQM/median，但 15% catastrophes）；
  - `consistent`：`N(0.78, 0.05²)`（最低平均分更高，无 catastrophes）；
  - `low`：`N(0.55, 0.08²)`。
- 指标（numpy 独立实现，非官方 `google-research/rliable`）：
  - **mean / median / IQM**（interquartile mean：中间 50% 分数的均值）；
  - **stratified bootstrap 95% CI**：在每个 task 内对 seeds 有放回重采样 2000 次，保留任务难度结构；
  - **catastrophic rate**：score < .2 的比例；
  - **survive_0.8**：score ≥ .8 的比例（performance profile 单点）；
  - **probability of improvement**：paired stratified bootstrap `P(IQM_spiky_high > IQM_consistent)`。

## 2. 运行

```bash
cd /home/husky/IdeaProjects/ivfc2026/research/rl_research/experiments/rl_algorithms/rliable_eval_smoke
CUDA_VISIBLE_DEVICES="" \
  /home/husky/IdeaProjects/ivfc2026_data/envs/rl_research_envs/rl_smoke/bin/python run.py
```

日志：`run.log`。

## 3. 结果（3 worlds mean）

| method | mean | median | IQM | catastrophic (<.2) | survive ≥.8 |
|---|---:|---:|---:|---:|---:|
| spiky_high | 0.7262 | **0.8170** | **0.8174** | **0.142** | **0.598** |
| consistent | **0.7768** | 0.7745 | 0.7763 | 0.000 | 0.332 |
| low | 0.5483 | 0.5480 | 0.5482 | 0.000 | 0.002 |

- `P(IQM_spiky_high > IQM_consistent) = 1.000`（3 worlds 均 1.000）。
- world 0 示例 CI：spiky_high mean 0.7194 [0.6826, 0.7535]、IQM 0.8145 [0.8039, 0.8250]；consistent mean 0.7780 [0.7716, 0.7847]、IQM 0.7780 [0.7710, 0.7856]。
- 全部 finite；总 **0.12 s** CPU。
- 关键现象：**spiky_high 的 mean 更低（.726 vs .777）但 median/IQM 更高（.817 vs .776），且 14.2% 灾难性失败**；consistent 的 mean 最高、无 catastrophic 但 ≥.8 比例低；所以 **IQM/median 与 mean 可能给出相反排序，而 IQM 本身也会隐藏尾部失败**——必须同时报告 catastrophic rate/score distribution/performance profile。

## 4. 不是什么 / 坑

- 不是官方 rliable 实现（官方 `google-research/rliable` Apache-2.0，提供 JAX/Colab 图和 bootstrap 工具）；这里只用 numpy 实现核心指标。
- 合成分布刻意构造 mean/IQM 排序反转；不是实际算法性能；没有归一化跨任务多样性/样本效率曲线。
- 没有 r16/CARLA/GPU；不替代真实闭环评估。
