# BCO / inverse dynamics smoke（2D point-mass，3 seeds，CPU）

**合成连续控制 toy，不是官方 BCO/VPT/LAPO 实现，不是 IVFC/CARLA。** 验证 observation-only imitation 的核心链路：动作标注探索数据 → 学 inverse dynamics model (IDM) → 对 **只含状态轨迹** 的专家演示推断动作 `a_hat` → BC，并观察随机动力学对 IDM 的影响。

## 1. 设计

- 2D point-mass：状态 `s=[x,y,vx,vy]`（4 维），动作 `a=[ax,ay]∈[-1,1]²`。
- 动力学：`pos' = pos + 0.1*vel`；`vel' = 0.9*vel + 0.5*tanh(a)`；可选过程噪声 `+ noise*N(0,1)`（noise=0 或 0.05，作用于 vel）。
- 专家策略（固定目标 0）：`a = clip(1.5*(0-pos) - 1.0*vel, -1, 1)`；专家轨迹 **只保留 (s_t, s_{t+1})**。
- 两阶段 BCO：
  1. **探索数据**：20,000 条随机状态 + 随机动作 `a~U[-1,1]²` 的 `(s,a,s')` 标注转移；训练 IDM MLP `8→128→128→2`，MSE，lr 1e-3，1200 steps，batch 256，3 seeds；
  2. **observation-only 专家**：300 ep ×20 步只给 `(s,s')`；用 IDM 推断 `a_hat`；分别训练 `BC(s)`（MLP `4→128→128→2`，800 steps）在 `a_hat`（BCO）和真实 `a`（oracle 上界）上；评估 held-out expert 状态上的 action MSE 与闭环 30 步到目标 0 的平均最终距离（100 episodes）。
- 两种动力学模式：`noise=0.0` / `noise=0.05`。

## 2. 运行

```bash
cd /home/husky/IdeaProjects/ivfc2026/research/rl_research/experiments/rl_algorithms/bco_inverse_dynamics_smoke
CUDA_VISIBLE_DEVICES="" \
  /home/husky/IdeaProjects/ivfc2026_data/envs/rl_research_envs/rl_smoke/bin/python run.py
```

日志：`run.log`。

## 3. 结果（3 seeds mean）

| 动力学 | IDM rand MSE | IDM expert MSE | BC(true) action MSE | BC(inferred) action MSE | rollout BC(inferred) dist | expert dist |
|---|---:|---:|---:|---:|---:|---:|
| deterministic (noise=0) | 0.0021 | 0.0033 | 0.0013 | 0.0041 | 0.043 | 0.035 |
| stochastic (noise=0.05) | 0.0159 | **0.0182** | 0.0013 | 0.0063 | 0.042 | 0.035 |

- 全部 finite；6 次训练总 **10.90 s** CPU。
- 确定性动力学下：IDM 对专家转移推断动作 MSE 仅 .0033；BCO 用推断动作训练的 BC action MSE .0041（接近 oracle BC .0013），闭环最终距目标 .043（expert .035）。
- 随机动力学（vel 加 σ=.05 噪声）下：IDM MSE 升到 .0182（约 5.5×），因为 `(s,s')` 到 `a` 变成 one-to-many/部分不可辨识；BC(inferred) action MSE .0063 仍尚可（PD 专家动作平滑、toy 简单），闭环距离几乎不变（.042 vs .035）——不能把简单 toy 的闭环不敏感当作随机系统 IDM 没问题。
- 只说明在确定性/低噪声 toy 上 BCO 链路可恢复专家动作/策略；不是 VPT/LAPO，不是性能 benchmark。

## 4. 不是什么 / 坑

- 不是官方 BCO/VPT/LAPO；没有图像/视频/高维编码器，没有 latent action 学习，没有 reward/RL 训练，没有 CARLA/r16。
- IDM 只用随机动作探索数据、专家分布不同（PD 动作在 [-1,1] 流形内），有分布偏移；线性结构让 IDM 很容易拟合（MSE ~.002），高维非线性真实驾驶会更难。
- 随机动力学下 one-to-many 是本质问题；真实驾驶有感知噪声/遮挡/其他车辆，IDM 需要概率/多模态动作模型、更多标注或 latent action。
- 没有 r16 数据、没有 CARLA、没有 GPU。
