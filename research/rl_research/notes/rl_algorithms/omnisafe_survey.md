# OmniSafe 框架 survey 与 PPOLag 公式对照

更新：2026-12-14  
定位：安全/约束 RL 的参考框架；本文既有只读源码/README，也补了 **OmniSafe 0.5.0 PPOLag CPU smoke**（SafetyPointGoal1-v0，40k steps）。  
**不是完整评测**；重点是把它的 PPOLag/PID-Lag/CPO 设计映射到 IVFC，并验证真实库链路。

## 1. 框架卡片

| 项 | 内容 |
|---|---|
| 仓库 | https://github.com/PKU-Alignment/omnisafe |
| commit | `15603dd`（2025-03-17，`main`） |
| 许可证 | Apache-2.0 |
| stars / size | ~1,174 / ~55 MB |
| 维护 | 未归档，但最近 push 2025-03；不是高频维护 |
| 论文 | OmniSafe: An Infrastructure for Accelerating Safe RL Research, JMLR 2024, http://jmlr.org/papers/v25/23-0681.html |
| Python/torch | Python 3.8–3.10；torch>=1.10 |
| 环境 | Safety-Gymnasium（SafetyPoint/Goal 等）；支持自定义 env |
| 算法 | PPO-Lag / TRPO-Lag / RCPO / CPO / PCPO / PID-Lag（PPO/TRPO/DDPG/TD3/SAC）/ FOCOPS / IPO / CRPO / P3O / CUP / Simmer / model-based CPO / safe offline（BCQ-Lag、C-CRR）等 |

## 2. 代码级要点（与我们的实现直接相关）

### 2.1 PPOLag 的 advantage

`omnisafe/algorithms/on_policy/naive_lagrange/ppo_lag.py`：

```python
def _compute_adv_surrogate(self, adv_r, adv_c):
    penalty = self._lagrange.lagrangian_multiplier.item()
    return (adv_r - penalty * adv_c) / (1 + penalty)
```

关键：**除以 `1 + λ`**。我们之前在 mock 上用的是 `A_r - λ A_c` 再整体归一化；当 λ 变大时，advantage 的尺度会漂移。OmniSafe 的 `(1+λ)` 归一化让策略梯度在 λ 增大时仍保持相对稳定。

### 2.2 λ 的更新

`omnisafe/common/lagrange.py`：

```python
loss = -lambda_ * (mean_ep_cost - cost_limit)
lambda_optimizer.step()
lambda_.data.clamp_(0.0, upper_bound)
```

即 `λ ← clamp(λ + η (J_C - J_C*), 0, upper)`，其中 `J_C` 是**平均 episode cost**，不是 per-step cost。  
这会影响预算语义：IVFC 如果按 per-step 设 budget，和 OmniSafe 的 episode cost limit 不能直接混用。

### 2.3 PID-Lag

`omnisafe/common/pid_lagrange.py`：

```text
e = ep_cost_avg - cost_limit
I = max(0, I + e * Ki)
lambda = max(0, Kp * e_smooth + I + Kd * d)
```

- 积分项有非负/上限裁剪；
- 输出 λ 再 clamp 到 `penalty_max`；
- 适合 cost 噪声大/需要阻尼的场景，比纯积分更稳。

### 2.4 CPO

`omnisafe/algorithms/on_policy/second_order/cpo.py`：基于 TRPO 的二阶方法，cost constraint 通过 search step/line search 解；日志里有一堆 `Misc/A/B/q/r/s/Lambda_star/Nu_star`。  
实现复杂、依赖二阶优化；对 IVFC 第一版不建议，读思想即可。

## 3. 环境接口

- OmniSafe 用 Safety-Gymnasium 的 `cost` 信号；环境返回 `(obs, reward, cost, terminated, truncated, info)` 语义。
- 支持自定义 env（README 有 tutorial），但需要把 IVFC 的 collision/off-road/red-light 映射成 cost，并定义 episode cost limit。
- 没有 CARLA 原生适配；需要自建 wrapper。
- 训练入口示例：`python train_policy.py --algo PPOLag --env-id SafetyPointGoal1-v0 --parallel 1 --total-steps 10000000 --device cpu`。

## 4. 我们按 OmniSafe 公式做的 mock 实测

在 `experiments/rl_algorithms/cost_critic_ppo_omnisafe_style/` 里把上面的公式落到 mock IVFC：

- 策略优势：`(A_r - λ A_c) / (1 + λ)`；
- λ 用**平均 episode cost**更新：`λ ← clamp(λ + η(J_C - 10.0), 0, 10)`；
- cost：`speed > 6.0 m/s`；3 seeds × 100k steps。

| 模式 | reward | speed cost/step | lateral cost/step | λ |
|---|---:|---:|---:|---:|
| baseline | 61.8 ± 10.2 | 0.901 ± 0.007 | 0.000 | 0 |
| OmniSafe-style | 52.1 ± 22.3 | 0.099 ± 0.140 | 0.115 ± 0.083 | 0.529 ± 0.346 |

逐 seed：

| seed | baseline reward | baseline speed cost | Omni reward | Omni speed cost | Omni lateral cost |
|---:|---:|---:|---:|---:|---:|
| 0 | 64.9 | 0.903 | 81.7 | 0.000 | 0.000 |
| 1 | 72.4 | 0.908 | 46.8 | 0.000 | 0.193 |
| 2 | 48.0 | 0.892 | 27.8 | 0.298 | 0.152 |

结论：

1. **公式有效**：speed cost 从 0.90 降到 0.10（seed 0 完全为 0），说明 `(1+λ)` + episode cost 比上一版 per-step λ 更能压住被约束的 cost。
2. **但约束转移**：只约束 speed 时，策略会在 seed 1/2 用 lateral 偏移换速度，导致未约束的 lateral cost 出现（0.19/0.15）。
3. **reward 不稳**：3 seeds 中只有 seed 0 同时提升 reward；其余 reward 明显下降。λ 在 seed 1 升到 1.01，过度保守。
4. **单 cost 不够**：IVFC 必须同时约束 collision/off-road（以及可选的 comfort），否则会“按下葫芦浮起瓢”。

> 这是 toy 结果，不能外推到 CARLA；但足以说明 OmniSafe 的公式值得借鉴，且多约束是必须的。

## 5. 对 IVFC 的建议

1. **不必整体引入 OmniSafe**：它绑定 Safety-Gymnasium/torch 旧版本，CARLA 适配仍要自己写；先把 PPOLag 的 `(1+λ)` 和 episode-cost λ 更新移植到我们的双 critic PPO。
2. **多 cost 约束**：至少 collision + off-road；red-light/comfort 可作为软 cost 或日志。不要只约束一个指标。
3. **预算语义统一**：episode cost limit 与 per-step budget 不能混；按 episode 长度/场景归一化，并在日志里同时报 per-step 和 per-episode。
4. **PID-Lag 可作备选**：如果 λ 振荡/过度保守，试 PID 控制器（Kp/Ki/Kd + 积分裁剪）。
5. **CPO 暂不做**：二阶实现复杂，收益不确定；PPOLag/PID-Lag 已足够做第一版。

## 6. 维护/风险

- 最近 push 2025-03，Python 3.8–3.10、torch>=1.10；与当前 torch 2.8 可能有兼容问题，使用前固定环境。
- Safety-Gymnasium/MuJoCo 依赖较重；本机未安装。
- 没有 CARLA 原生接口；IVFC 的观测/动作/cost 都要自建 adapter。
- Apache-2.0，可研究/二次开发；商用前复核依赖许可证。

## 7. 下一步

- 在 `cost_critic_ppo_omnisafe_style` 上加入 **collision/off-road 的第二个 cost**，验证多约束；
- 扫 `cost_limit`/`eta`/`lam_max`，看 reward-cost 前沿；
- 如果仍不稳，试 PID-Lag 的 λ 更新；
- 仍不接 CARLA、不占 GPU。

## 8. 多 cost 实测（2026-12-11，mock）

在 `experiments/rl_algorithms/multi_cost_ppolag_mock/` 上把单 cost 扩成两个 cost（speed>6、|lateral|>1.0），两个 λ，优势 `(A_r-λ0A_c0-λ1A_c1)/(1+λ0+λ1)`：

| 配置 | reward | c0 | c1 | λ0 | λ1 |
|---|---:|---:|---:|---:|---:|
| baseline | 49.8 | 0.893 | 0.000 | 0 | 0 |
| multi, limit (10, 0.2) | 3.1 | 0.439 | 0.135 | 0.388 | 4.179 |
| multi, limit (10, 2.0) | 4.8 | 0.509 | 0.131 | 0.175 | 1.729 |

结论：**朴素多约束直接崩**（reward 49.8→3–5，progress 47m→6–8m），c1 仍 0.13；多约束需要单 cost 前沿/课程、分别归一化 `A_c`、更松 budget 或 PID-Lag。仅 seed 0，toy env。

## 9. PID-Lag 实测（2026-12-11，mock）

在同一 mock 环境、单 speed cost 上，把纯积分 λ 换成 PID（Kp=0.1, Ki=0.01, Kd=0.01, cost_limit=10）：

| 模式 | reward | speed cost/step | lateral cost/step | λ |
|---|---:|---:|---:|---:|
| baseline | 61.8 ± 10.2 | 0.901 ± 0.007 | 0.000 | 0 |
| PID-Lag | 69.8 ± 6.4 | 0.599 ± 0.193 | 0.000 | 1.252 ± 1.278 |

逐 seed：reward 64.9→73.4、72.4→75.3、48.0→60.8；cost 0.903→0.334、0.908→0.788、0.892→0.674。  
结论：**PID 比纯积分 PPOLag 稳**（3 seeds reward 都升、cost 都降、没有 lateral 转移），但 cost 仍高于 0.1 的严格预算，λ 非单调；下一步扫 Kp/Ki/Kd 与 limit，稳定后再加第二个 cost。

### 9.1 PID cost_limit 前沿（3 seeds）

| limit | reward | speed cost | lateral cost | λ |
|---:|---:|---:|---:|---:|
| 2 | 73.0 ± 11.4 | 0.157 ± 0.222 | 0.119 ± 0.168 | 1.476 ± 0.310 |
| 5 | 62.8 ± 27.1 | 0.302 ± 0.031 | 0.038 ± 0.052 | 1.042 ± 0.730 |
| 10 | 69.8 ± 6.4 | 0.599 ± 0.193 | 0.000 | 1.252 ± 1.278 |
| 20 | 57.3 ± 23.6 | 0.728 ± 0.044 | 0.147 ± 0.175 | 0.177 ± 0.151 |

前沿非单调：limit 2/20 出现 lateral 转移，limit 5/20 各有 seed 崩，limit 10 最稳但 cost 0.599 仍高。预算越紧不等于越安全；需要联合扫 PID 参数/limit 并做多 seed。

## 10. PID 参数联合扫（2026-12-11，mock）

针对上一轮失败点做 targeted 网格：

| 配置 | Kp/Ki/Kd | λmax | limit | seeds | reward | c0 | c1 |
|---|---|---:|---:|---|---:|---:|---:|
| old | .1/.01/.01 | 10 | 2 | 0,1,2 | 73.0 | 0.157 | 0.119 |
| damped | .1/.003/.03 | 5 | 2 | 0,1,2 | 77.9 | 0.192 | 0.028 |
| old | .1/.01/.01 | 10 | 5 | 0,1,2 | 62.8 | 0.302 | 0.038 |
| lowgain | .05/.003/.02 | 5 | 5 | 0,1,2 | 72.6 | 0.436 | 0.129 |
| cap3 | .1/.01/.01 | 3 | 2/5/20 | 问题 seed | 同 old | 同 old | 同 old |
| damped | .1/.003/.03 | 5 | 20 | 2 | 23.2 | 0.779 | 0.137 |
| lowgain | .05/.003/.02 | 5 | 20 | 2 | 34.8 | 0.705 | 0.430 |

结论：damped 修掉 limit2 的 lateral 转移；lowgain 让 limit5 seed2 reward 恢复但 lateral 仍 0.388；λmax=3 无效（λ 未触顶）；limit20 仍未解决。**reward 恢复不等于安全**。

## 11. 课程式 dual-cost 实测（2026-12-11，mock）

在 `multi_cost_ppolag_mock` 中先只约束 speed 50k 步，再启用 lateral cost（limit 2.0，eta 0.01），3 seeds：

| seed | reward | c0 | c1 | progress | λ0 | λ1 |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 17.2 | 0.639 | 0.098 | 13.2 | 0.140 | 2.067 |
| 1 | 11.5 | 0.279 | 0.110 | 10.4 | 0.151 | 2.382 |
| 2 | 12.7 | 0.148 | 0.112 | 11.2 | 0.350 | 1.604 |

课程式仍崩：reward 11.5–17.2、progress 10–13m，λ1 反而升到 1.6–2.4。结论：**只推迟第二个 cost 不够**，需要拉长单 cost 阶段、降 lateral 权重/eta，并分别归一化 `A_c`。

## 12. OmniSafe 0.5.0 PPOLag CPU smoke（2026-12-14）

独立 `envs/rl_omnisafe`：Python 3.10.22 / omnisafe 0.5.0 / torch 2.8.0+cpu / gymnasium 0.28.1 / safety-gymnasium 0.4.1 / mujoco 2.3.0 / numpy 1.26.4（pandas 2.0.3）。`torch.cuda.is_available()==False`。

```bash
cd experiments/rl_algorithms/smoke_omnisafe_ppolag
CUDA_VISIBLE_DEVICES="" MUJOCO_GL=osmesa OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 \
  ../../../envs/rl_omnisafe/bin/omnisafe train --algo PPOLag \
  --env-id SafetyPointGoal1-v0 --total-steps 40000 --device cpu \
  --vector-env-nums 1 --torch-threads 2 --log-dir /tmp/opencode/omnisafe_smoke40
```

结果（2 epochs）：

| epoch | EpRet | EpCost | EpLen | λ | Value/reward | Value/cost | FPS |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | -0.147 | 77.65 | 1000 | 0.036 | 0.0218 | -0.1332 | 292.5 |
| 1 | -0.009 | 64.10 | 1000 | 0.070 | 0.00663 | -0.00697 | 308.0 |

- 40k steps / 2 epochs，CPU **133 s**，约 **308 FPS**；PPOLag actor/critic/cost critic/λ 更新链路正常。
- 2 epochs 远未收敛；EpRet 仍为负、EpCost 很高；只证明链路，不作性能/安全结论。
- 坑：CLI 用 `--env-id`（不是 `--env_id`）；`--log-dir .` 会被解析成 float 报错，需绝对路径；默认 `steps_per_epoch=20000`，`--total-steps 2048` 会 epochs=0、`progress.csv` 为空；`numpy 2.2` 与 pandas 2.0.3 二进制不兼容，pin numpy 1.26.4。
- 结论：真实 OmniSafe PPOLag 可运行；但仍不是 CARLA/IVFC 环境，安全策略收益需在 mock/CARLA 重测。





