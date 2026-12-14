# Smooth exploration / gSDE survey（PPO）

更新：2026-12-14  
范围：gSDE（generalized State-Dependent Exploration）与 IVFC residual PPO 的平滑性/舒适性。  
结论先行：**gSDE 是为“训练期探索平滑/减少磨损”设计的，不是免费的最终策略提升**；在低维 residual mock 上，gSDE-4/8 的 deterministic eval 反而更差（lateral/steer/jerk 全面变大）。

## 1. 论文

- **Smooth Exploration for Robotic Reinforcement Learning**  
  Antonin Raffin, Jens Kober, Freek Stulp, CoRL 2021.  
  arXiv: https://arxiv.org/abs/2005.05719  
  PMLR: https://proceedings.mlr.press/v164/raffin22a/raffin22a.pdf
- 问题：常用高斯动作噪声是 step-independent 的，训练时动作会抖；真实机器人上造成磨损、探索差、甚至损坏。
- 方法：把 State-Dependent Exploration（SDE）推广到 deep RL：
  - 用策略的 learned features（而不是原始状态）作为 exploration function 输入；
  - 每 `n` 步重新采样噪声矩阵（noise repeat），在探索多样性与平滑性之间折中；
  - gSDE-8（每 8 步重采样）在论文里取得较好的 performance/continuity 折中。
- 评估：PyBullet 连续控制 + 三种真实机器人（tendon-driven elastic robot、quadruped、RC car）；除 reward 外还报告 **continuity cost**（训练期动作连续性/磨损）。
- 关键点：论文的收益主要是**训练期平滑/减少 wear-and-tear**，不是保证 deterministic eval 的策略更好。

## 2. SB3 实现

SB3 PPO 直接支持：

```python
PPO(
    "MlpPolicy", env,
    use_sde=True,
    sde_sample_freq=8,   # 每 8 步重采样；-1 表示每个 rollout 只采一次
    # full_std=False,     # 是否用 n_features x n_actions 的 std
    # use_expln=False,    # 用 expln() 保证 std 为正
    # squash_output=False
)
```

- `sde_sample_freq` 越小，噪声变化越快、越接近 step noise；越大越平滑、探索相关性越强。
- 推理注意：SB3 文档指出，`use_sde=True` 的模型在 `model.predict()` 时不会自动重置噪声；deterministic=True 时用均值策略。
- 训练期 continuity cost 需要额外记录动作差分；普通 eval 只看 deterministic 策略，可能看不到 gSDE 的“训练平滑”收益。

## 3. CPU smoke：PPO vs gSDE-4/8

目录：`experiments/rl_algorithms/sde_ppo_mock/`。

- mock IVFC residual PPO α=.15，推荐 reward：
  `progress -0.2|lat| -0.05|steer| -0.05|Δsteer| -0.2|speed-6| + terminal`。
- 3 seeds × 50k；变体：`gaussian`、`gsde4`、`gsde8`；20 eval episodes/seed。
- 指标：reward、速度、`|lat|`、`|steer|`、applied-action `act_diff`、jerk（二阶差分）。

### 结果（3 seeds mean±std）

| variant | reward | speed | \|lat\| | \|steer\| | act_diff | jerk | arrival |
|---|---:|---:|---:|---:|---:|---:|---:|
| gaussian | **94.1 ± 0.7** | 5.88 | **0.054** | **0.014** | **0.0036** | **0.0009** | 60/60 |
| gsde4 | 87.9 ± 4.6 | 5.88 | 0.230 | 0.037 | 0.0048 | 0.0019 | 60/60 |
| gsde8 | 84.8 ± 2.3 | 5.89 | 0.308 | 0.057 | 0.0058 | 0.0021 | 60/60 |

- 所有条件 60/60 arrival、0 off-road；差异是控制质量/平滑性。
- gSDE 的 deterministic eval **更差**：lateral 0.054→0.23/0.31，steer 0.014→0.037/0.057，act_diff/jerk 也更大。
- 没有看到“gSDE 让最终策略更平滑”的证据；它改变的是训练探索，且在本 mock 上损害了收敛后的居中/转向。

## 4. 结论

1. **gSDE 不是免费的最终策略提升**：它优化训练期探索平滑/磨损，不保证 deterministic eval 更好。
2. 在低维 residual mock、50k 步、已有动作率/steer 惩罚的条件下，**gSDE-4/8 全面差于 Gaussian**；不要直接替换强 baseline。
3. 如果真实 IVFC 的训练动作抖动/磨损是主要问题，可以试 gSDE-8，但要：
   - 记录训练期 continuity cost（动作差分/jerk），而不只是 eval reward；
   - 调 `sde_sample_freq`、`full_std`、`log_std_init`、`use_expln`；
   - 与 Gaussian + 动作平滑惩罚/物理限速对比。
4. 第一版仍用标准 PPO/SAC + 动作率限制 + shield；gSDE 放“训练平滑性”专项，不作为默认。

## 5. 复现

```bash
cd experiments/rl_algorithms/sde_ppo_mock
SEEDS=0,1,2 ../../../envs/rl_smoke/bin/python run.py
```

日志：`run.log`。

## 6. 参考

- gSDE paper: https://arxiv.org/abs/2005.05719
- PMLR: https://proceedings.mlr.press/v164/raffin22a/raffin22a.pdf
- SB3 PPO docs: https://stable-baselines3.readthedocs.io/en/master/modules/ppo.html
- SB3 gSDE issue/PR: https://github.com/DLR-RM/stable-baselines3/pull/110
