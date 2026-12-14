# Offline Cal-QL -> online fine-tuning smoke

**合成 mock、CPU、2 seeds；不是 CARLA benchmark，也不是 r16 效果结论。**

## 1. 设计

两种离线数据：

- `base_noise`：strong base + 70% 零 residual / 30% 高斯 residual（σ=.3，clip ±.6），30 episodes；seed0 4,827 / seed1 4,837 transitions。
- `expert`：strong PPO α=.15 专家（50k，seed0/1 eval 93.8/93.3）+ 70% 专家动作 / 30% 专家+噪声（σ=.1），30 episodes；seed0 5,123 / seed1 5,135 transitions。收集脚本 `collect_expert.py`。

训练/评估：

- state 10 维，action 3 维 residual（[-1,1]）。
- 离线：d3rlpy `CalQLConfig`，3,000 步。
- 在线：离线权重继续 `fit_online` 5,000 步，保留离线 replay buffer，`NormalNoise(std=.1)` 探索。
- 对照：`base_noise` 另跑 Cal-QL 从零在线 5,000 步；`expert` 跳过 scratch（复用 base_noise 的 scratch 结果）。
- 评估：10 episodes（seeds 2000–2009），`algo.predict` 确定性动作；2 seeds。

## 2. 运行

```bash
cd experiments/rl_algorithms/offline_to_online_calql_mock

# base+噪声数据
SEEDS=0,1 ../../../envs/rl_offline/bin/python run.py

# 收集 strong PPO 专家数据（rl_smoke）
SEEDS=0,1 ../../../envs/rl_smoke/bin/python collect_expert.py

# 专家数据离线→在线（rl_offline；跳过 scratch）
SEEDS=0,1 DATA_MODE=expert RUN_SCRATCH=0 ../../../envs/rl_offline/bin/python run.py
```

日志：`run_seed0.log`、`run_seed1.log`、`collect_expert.log`、`run_expert_seed01.log`。

## 3. 结果

### 3.1 base+噪声数据（2 seeds）

| 模式 | seed 0 | seed 1 | mean |
|---|---:|---:|---:|
| offline Cal-QL 3k | 80.4 | 79.8 | **80.1** |
| offline → online 5k | 81.0 | 80.5 | **80.8** |
| online scratch 5k | 79.0 | 77.9 | **78.5** |

### 3.2 strong PPO 专家数据（2 seeds）

| 模式 | seed 0 | seed 1 | mean |
|---|---:|---:|---:|
| PPO 专家（参考） | 93.8 | 93.3 | **93.6** |
| offline Cal-QL 3k | 92.0 | 91.5 | **91.8** |
| offline → online 5k | 93.0 | 92.7 | **92.9** |

- 所有模式 arrival 10/10、off-road 0；reward 差异只反映控制质量。
- 专家数据离线 Cal-QL 91.8，已经接近 PPO 93.6；在线 5k 再 +1.1 到 92.9。
- base+噪声数据离线只有 80.1（≈base 80.3），在线 80.8；数据质量是主因，不是算法名。
- d3rlpy `fit` → `fit_online` 链路可用；离线 buffer 可保留并继续 append 在线 transition。
- `fit_online` 默认新建 FIFO buffer，会丢离线数据；必须手动构造 `ReplayBuffer`。
- 总耗时：base+噪声 246–316 s/seed；专家数据 304 s / 2 seeds（无 scratch）。

## 4. 坑

1. **2 seeds / ~5k transitions / 5k online updates**；不能外推。
2. 专家数据由 strong PPO 生成，不是 r16 真实专家；r16 数据质量和覆盖仍未知。
3. 专家参考 93.6 是生成数据同一 seed 的 PPO 评估，不是独立 5-seed 均值（历史 5-seed 92.1），不能当严格上限。
4. 专家数据 70% 确定性 + 30% 噪声，噪声 σ=.1 是手工设的。
5. d3rlpy `predict` 需要 batch 维；单条 obs 要 `obs.reshape(1,-1)`。
6. 所有评估都到终点、无出界，reward 差异只是控制质量，不是安全差异。
7. 在线 5k 步仍短；真实 CARLA 慢得多，需要更长窗口/更多并行。

## 5. 下一步

- 用 r16 真实专家数据替换 synthetic expert，先做离线 Q/动作一致性检查；
- 扫离线/在线采样比例、online 10k/20k 步；
- 对比 IQL/AWAC/RLPD；
- 真实闭环前保留 SafetyMonitor，先低速/简单场景。
