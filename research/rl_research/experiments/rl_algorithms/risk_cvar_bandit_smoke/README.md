# 风险敏感 / CVaR critic smoke（两臂 bandit，3 seeds，CPU）

**合成两臂 bandit，不是 r16/CARLA，不是基准性能。** 目的：对比 risk-neutral mean critic 与 QR-DQN 风格 quantile critic 的动作选择，验证“均值更高但尾部更差”时 CVaR 会选安全动作。

## 1. 设计

- 状态 `s ~ N(0, I_10)`（本 toy 中 reward 不依赖状态，仅保持 contextual 接口）；动作 0=safe，1=risky；离线 20,000 条 `(s,a,r)`，动作 50/50 探索。
- 奖励分布：
  - safe：`r ~ N(0.45, 0.05²)`，真实均值 0.45；
  - risky：`r = +1.0`（概率 0.92）或 `-4.0`（概率 0.08），真实均值 0.60，真实 `CVaR_0.8`（最差 20% 均值）= -1.0。
- 网络/训练：hidden 128；batch 256；1000 steps；Adam lr 1e-3；CPU。
  - **Mean critic**：输入 `[s, onehot(a)]`，MSE 回归 `r`；
  - **Quantile critic**：输入 `s`，输出 `2×K`（K=51）quantiles；taus=(i+0.5)/K；quantile Huber loss（κ=1）：
    `u = r - q_i`，`w_i = |tau_i - 1(u<0)|`，huber(u) weighted mean。
- 评估 4096 个状态：
  - mean critic 的 `Q(s,safe)` vs `Q(s,risky)` 及 argmax；
  - quantile critic 的 predicted mean（对 K 个 quantile 求均值）与 **CVaR_0.8 = 对 `tau <= 0.2` 的预测 quantile 求均值**；与 200k 样本的经验 CVaR 对照。
- 3 seeds；总耗时 **4.34 s** CPU。

## 2. 运行

```bash
cd /home/husky/IdeaProjects/ivfc2026/research/rl_research/experiments/rl_algorithms/risk_cvar_bandit_smoke
CUDA_VISIBLE_DEVICES="" \
  /home/husky/IdeaProjects/ivfc2026_data/envs/rl_research_envs/rl_smoke/bin/python run.py
```

日志：`run.log`。

## 3. 结果（3 seeds）

| seed | mean Q safe | mean Q risky | mean 选 | pred CVaR_0.8 safe | pred CVaR_0.8 risky | CVaR 选 | 经验 CVaR_0.8 safe / risky | wall |
|---:|---:|---:|---|---:|---:|---|---|---:|
| 0 | 0.457 | 0.587 | risky | 0.400 | -1.225 | **safe** | 0.380 / -0.999 | 1.46 s |
| 1 | 0.503 | 0.626 | risky | 0.396 | -1.142 | **safe** | 0.380 / -0.999 | 1.43 s |
| 2 | 0.452 | 0.633 | risky | 0.401 | -1.128 | **safe** | 0.380 / -0.999 | 1.45 s |

汇总：mean critic **3/3 选 risky**（mean Q safe .471 / risky .615）；quantile critic **3/3 选 safe**（pred CVaR safe .399 / risky -1.165；经验真值 .380 / -.999）；全部 finite。

- quantile critic 的 predicted mean 为 safe .446–.452、risky .486–.530（近似真实 .45/.60，略低估 risky，quantile 网格/训练误差）；但**尾部估计足够把 risk 排名翻转**。
- 结果说明：只看期望收益会选均值更高（.60 > .45）但 8% 概率 -4 的 risky 动作；CVaR_0.8 看到下尾会选 safe。不是“CVaR 一定更好”——高风险高回报场景可能仍应选 risky，风险水平 α 依赖任务。

## 4. 不是什么 / 坑

- 不是官方 QR-DQN / CVaR-PPO / DSAC 代码；没有 policy 优化、没有 bootstrap、没有状态依赖、没有风险约束的 λ/dual；只做 critic 估计 + 贪婪动作选择。
- 不是官方实现，也不是 IVFC/CARLA 结果；2 个动作、reward 分布手工设定；`CVaR` 定义是“最差 (1-α) 尾部均值”（与 loss 的 CVaR 记号相反，这里 0.8 表示看最差 20%）。
- quantile Huber loss 的 K=51 网格对 8% 尾部事件只有约 4 个网格点；尾部估计有偏差（pred risky CVaR -1.13~-1.23 vs 真值 -1.0）；真实应用要更多样本/更大 K 或显式尾部估计。
- 无 GPU、无 r16 数据、无 CARLA。
