# Residual PPO mock smoke（与 Residual SAC 对照）

**目的**：在同一 mock IVFC、同一 base/residual 组合下，把 residual 策略从 SAC 换成 **PPO**，比较 CPU 训练成本与小修正/大修正场景。  
**不是 CARLA benchmark**：玩具环境，base 很强/很弱两档；50k 步 PPO；strong/weak α=.25 已做 3 seeds。

## 1. 设计

- base policy 与 `residual_sac_mock` 相同：
  - `strong`：P 控制油门 + 横向/航向 P 控制转向；
  - `weak`：固定 `throttle=0.35`、`steer=0`（无转向）。
- residual：`a = clip(a_base + alpha * PPO_residual, low, high)`，动作 `Box(-1,1,(3,))`。
- PPO：`n_steps=512`、`batch_size=256`、`n_epochs=10`、`lr=3e-4`、`gamma=0.98`、`ent_coef=0.01`，50k 步。
- 评估：base-only 与 residual 各 10 episodes，raw env。

## 2. 运行

```bash
cd experiments/rl_algorithms/residual_ppo_mock
BASE_MODE=strong ALPHA=0.25 ../../../envs/rl_smoke/bin/python run.py
# 3 seeds strong/weak α=.25
for m in strong weak; do for s in 0 1 2; do SEED=$s ALPHA=0.25 BASE_MODE=$m TAG=${m}_a0.25_s${s} ../../../envs/rl_smoke/bin/python run.py > seed_${m}_a0.25_s${s}.log 2>&1; done; done
# strong alpha 扫描 3 seeds + α=.15 5 seeds
for a in 0.1 0.125 0.15 0.175 0.2; do for s in 0 1 2; do SEED=$s ALPHA=$a BASE_MODE=strong TAG=strong_a${a}_s${s} ../../../envs/rl_smoke/bin/python run.py > seed_strong_a${a}_s${s}.log 2>&1; done; done
for s in 3 4; do SEED=$s ALPHA=0.15 BASE_MODE=strong TAG=strong_a0.15_s${s} ../../../envs/rl_smoke/bin/python run.py > seed_strong_a0.15_s${s}.log 2>&1; done
```

日志：`sweep_*.log`、`seed_strong_a*.log`、`seed_weak_a0.25_s*.log`。

## 3. 结果（2026-12-11，CPU）

| base | alpha | base eval | PPO residual eval | 耗时 | SAC 对照 |
|---|---:|---:|---:|---:|---:|
| strong | 0.25 | 80.3 | **86.6 ± 0.8** | 15.2 s | 85.7（SAC 20k, 109 s） |
| strong | 0.50 | 80.3 | 82.1 ± 0.6 | 15.3 s | 85.8 |
| weak | 0.50 | 28.0 | 64.3 ± 0.9 | 14.6 s | **82.4** |

### 3 seeds α=.25（2026-12-12）

| base | seed 0 | seed 1 | seed 2 | mean ± sd（across seeds） | SAC 3-seed 对照 |
|---|---:|---:|---:|---:|---:|
| strong | 86.6 | 88.0 | 90.1 | **88.2 ± 1.8** | 77.3 ± 7.9 |
| weak | 72.0 | 43.1 | 49.2 | **54.8 ± 15.2** | 75.5 ± 3.6 |

### strong alpha 扫描（各 3 seeds）

| alpha | seed 0 | seed 1 | seed 2 | seed 3 | seed 4 | mean ± sd（across seeds） |
|---:|---:|---:|---:|---:|---:|---:|
| 0.10 | 87.5 | 87.9 | 88.5 | — | — | **88.0 ± 0.5** |
| 0.125 | 90.6 | 90.5 | 89.4 | — | — | 90.2 ± 0.7 |
| **0.15** | **93.3** | **92.7** | **92.3** | **92.0** | **90.3** | **92.1 ± 1.1（5 seeds）** |
| 0.175 | 89.6 | 89.5 | 90.1 | — | — | 89.7 ± 0.3 |
| 0.20 | 88.0 | 88.5 | 86.8 | — | — | 87.8 ± 0.9 |
| 0.25 | 86.6 | 88.0 | 90.1 | — | — | 88.2 ± 1.8 |

**alpha 扫描结论：**

- **α=.15 仍是最好的点**：3 seeds 92.8±0.5，扩到 5 seeds 为 92.1±1.1（90.3–93.3）；
- 细扫 .125/.175 为 90.2/89.7，低于 .15，但仍高于 .1/.2/.25（约 88）；
- α 与收益非单调，peak 比较窄；真实 AutoMoT 必须重新扫；
- strong PPO 在 α=.15 下稳定且方差小；这是目前 mock strong base 最好的正结果。

**结论（3 seeds 修正）：**

- **strong base：PPO 更稳且更好**：α=.15 5 seeds 92.1±1.1（3 seeds 92.8±0.5）；α=.25 88.2±1.8；SAC strong 只有 77.3±7.9。强 base + 小修正优先 PPO，α 需要扫。
- **weak base：SAC 更稳**：PPO 54.8±15.2（seed1/2 只有 43/49），SAC 75.5±3.6。差 base/大修正优先 SAC。
- α=.5 strong 降到 82.1（单 seed）；弱 base 单 seed 64.3，仍低于 SAC。
- CPU 成本：PPO 50k 约 15 s；SAC 20k 约 110 s。但 CARLA 下 PPO 需要更多新交互，不能按 mock wall-clock 外推。
- 单 seed 的 86.6 低估了 PPO strong；3 seeds 后 PPO strong 是最稳的正结果之一。

## 4. 对 IVFC 的意义

- residual 算法不是非 SAC 不可：如果 base 已很强、只需小修正，**PPO α=.15 是更稳的选择**（5-seed 92.1±1.1）；
- 如果 base 较弱/需要大修正，**SAC 的 off-policy 复用更稳**；
- 第一版建议：strong base 用 PPO α=.15 起，weak base 优先 SAC；两者都要限制 residual 幅度并保留 SafetyMonitor；
- 不要用单 seed 的 86.6/85.7 做算法排序；3 seeds 后 strong PPO、weak SAC 分别最稳。

## 5. 坑 / 注意

- PPO 50k 步 15 s 是 mock env 便宜；CARLA 下每步成本高，不能按这个比例估。
- strong base 已到终点（progress 100.4），天花板低；α=.15 的 92.1（5 seeds）是 mock 信号，不能外推。
- strong α=.1/.15/.2/.25 各 3 seeds；weak α=.5 仍单 seed，不能据此排序。
- 评估固定 seeds 123–132；训练 seed 只影响 PPO/初始状态。

## 6. 下一步

- strong 在 α=.125/.175 附近细扫，并扩 5 seeds；
- weak base 优先 SAC，并扩 5 seeds；
- 加 residual 幅度/平滑惩罚，看 α=.15 是否仍稳；
- 用 AutoMoT 控制器替代 rule base 前，先在 mock 上固定接口；
- 仍不接 CARLA、不占 GPU。
