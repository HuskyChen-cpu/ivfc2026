# FQL normalize_q_loss smoke（多峰 bandit，3 seeds，CPU）

**合成 contextual bandit，不是 r16/CARLA，不是基准性能。** 目的：验证官方 FQL 的 `normalize_q_loss` 是否能缓解上一轮 `fql_multimodal_smoke` 中 alpha=10 的 Q 漂移/爆炸问题。

## 1. 设计

- 数据/网络/评估与 `fql_multimodal_smoke/` 完全一致：10 维状态、3 维动作，50% good mode / 50% bad mode；奖励只奖励靠近 good mode；10,000 transitions；2000 updates、batch 256、flow_steps 10；3 seeds。
- 新增官方选项 `normalize_q_loss`（`seonghongpark/fql` `agents/fql.py`）：

```python
lam = 1.0 / q_mean.abs().detach().clamp_min(1e-6)   # stop_gradient(1/|q.mean|)
q_loss = lam * (-q_mean)
```

- 对照 3 组：
  1. `alpha=10, qnorm=0`：上一轮 baseline；
  2. `alpha=10, qnorm=1`：官方推荐的新任务配置方向（alpha 网格 0.03–10 + normalize）；
  3. `alpha=1, qnorm=1`：检查 normalize 后较小 alpha 是否够用。

## 2. 运行

```bash
cd /home/husky/IdeaProjects/ivfc2026/research/rl_research/experiments/rl_algorithms/fql_qnorm_smoke
CUDA_VISIBLE_DEVICES="" \
  /home/husky/IdeaProjects/ivfc2026_data/envs/rl_research_envs/rl_smoke/bin/python run.py
```

日志：`run.log`。全程 CPU，约 70 s（9 次 2000-update 训练）。

## 3. 结果（3 seeds mean）

| 配置 | step=500 success / Spearman | step=1000 | step=1500 | step=2000 | 2000 MSE(good) | 训练 Q 终点（3 seeds） |
|---|---:|---:|---:|---:|---:|---:|
| alpha=10, qnorm=0 | **0.732 / 0.911** | 0.708 / 0.538 | 0.683 / 0.363 | 0.607 / 0.191 | 1.524 | 13.8 / 23.6 / 72.8 |
| alpha=10, qnorm=1 | 0.520 / 0.270 | 0.703 / 0.716 | **0.721 / 0.869** | **0.657 / 0.761** | **0.616** | 0.97 / 1.62 / 2.08 |
| alpha=1, qnorm=1 | 0.545 / 0.079 | 0.645 / 0.404 | 0.643 / 0.482 | 0.596 / 0.480 | 2.534 | 11.4 / 27.5 / 34.8 |

逐步细节（3 seeds）：

- alpha=10 baseline：500 步 0.735/0.728/0.733，Spearman .911/.906/.916；2000 步 0.682/0.649/0.489，Spearman .332/.183/.058；critic loss 从 0.36 升到 5.63（seed0）/22.08（seed2）。
- alpha=10 + qnorm：500 步仅 0.498/0.521/0.542（Spearman -0.034/.307/.537），1000 步 0.577/0.753/0.780，1500 步 0.747/0.729/0.687（Spearman .863/.933/.810），2000 步 0.748/0.623/0.599（Spearman .907/.739/.638）；critic loss 2000 步仅 0.26–0.31。
- alpha=1 + qnorm：success 0.596，Spearman .480；训练 Q 仍涨到 11–35，MSE 2.53。

## 4. 结论

1. **normalize_q_loss 确实能防 Q 爆炸/保持 Q ranking**：alpha=10 下训练 Q 从 baseline 的 14–73 压到 ~1–2；2000 步 success .657 vs .607、Spearman .761 vs .191、MSE .616 vs 1.524；并且 1000–2000 步不发散。
2. **但不是免费午餐**：qnorm 让早期策略 shift 变慢（500 步 .520 vs .732），峰值仍在 1500 步附近（.721/.869），2000 步比 1500 步略降（.657/.761）；仍要早停/选 checkpoint。
3. **alpha 仍关键**：alpha=1 + qnorm 只有 .596 success / .480 Spearman，Q 仍缓慢增长（训练 Q 11–35）；不能只开 qnorm 就降到小 alpha。
4. **仍需在 r16 风格/带 reward 的合成 transitions 上验证**；本实验只说明 toy bandit 上 normalize_q_loss 修住了 Q 漂移，不说明 FQL 在 IVFC 上有效。

## 5. 坑 / 注意

1. 官方 JAX 实现是 `lam = stop_gradient(1 / abs(q).mean()); q_loss = lam * (-q.mean())`；本 PyTorch 版本用 `q_mean.abs().detach().clamp_min(1e-6)`，避免除零。
2. qnorm 后 `q_loss` 恒为 -1（若 q_mean>0），不能把 `q_loss` 大小当 Q 大小；要看 `q` 和 eval `q_good/q_bad`。
3. 随机种子间仍有差异（1060 步左右 seed0 偏慢）；3 seeds 只够看方向。
4. 不是官方 JAX 实现，不是 r16/CARLA，不占 GPU。
