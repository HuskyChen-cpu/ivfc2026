# 实验记录：RL 算法/框架 CPU smoke

目录：`experiments/rl_algorithms/`  
原则：只做隔离 venv 的 CPU smoke；不接 CARLA、不占 GPU、不训练大模型；失败也记录。

## 1. 环境

### 1.1 在线 smoke：`envs/rl_smoke`

- Python：3.10.22（conda env `ivfc2026` 的解释器创建 venv）
- torch：2.8.0+cpu
- gymnasium：0.29.1
- stable-baselines3：2.9.2
- 其他：tyro 1.0.17、tensorboard 2.22.0、rich 15.0.0
- 完整依赖：`experiments/rl_algorithms/rl_smoke.requirements.txt`

### 1.2 离线 smoke：`envs/rl_offline`

- Python：3.10.22
- torch：2.8.0+cpu
- d3rlpy：2.8.1
- gymnasium：1.0.0 / numpy：2.2.6
- 完整依赖：`experiments/rl_algorithms/rl_offline.requirements.txt`

### 1.3 Tianshou smoke：`envs/rl_tianshou`

- Python：3.12.16
- torch：2.8.0+cpu
- tianshou：2.1.0
- gymnasium：0.29.1 / numpy：2.5.5
- 完整依赖：`experiments/rl_algorithms/rl_tianshou.requirements.txt`

### 1.4 TorchRL smoke：`envs/rl_torchrl`

- Python：3.10.22
- torch：2.8.0+cpu
- torchrl：0.14.1 / tensordict：0.14.3
- gymnasium：0.29.1
- 完整依赖：`experiments/rl_algorithms/rl_torchrl.requirements.txt`

### 1.5 SB3-Contrib smoke：`envs/rl_contrib`

- Python：3.10.22
- torch：2.8.0+cpu
- stable-baselines3：2.9.2 / sb3-contrib：2.9.2
- gymnasium：0.29.1
- 完整依赖：`experiments/rl_algorithms/rl_contrib.requirements.txt`

### 1.6 skrl smoke：复用 `envs/rl_smoke`

- skrl：2.1.2（`pip install skrl==2.1.2 --no-deps` + `tqdm`）
- 复用 rl_smoke 的 torch 2.8.0+cpu / gymnasium 0.29.1；未升级依赖
- 注意：skrl 2.x 用 `PPO_CFG` 不是 `PPO_DEFAULT_CONFIG`；`GymnasiumWrapper.reset()` 不接受 `seed`，固定评估种子需设 `env._seed`
- 详见 `notes/rl_algorithms/skrl_survey.md`

### 1.7 imitation smoke：复用 `envs/rl_smoke`

- imitation：1.0.1（`pip install imitation==1.0.1 --no-deps`）
- **不要正常安装**：imitation 1.0.1 钉 `stable-baselines3~=2.2.1`，会降级本机 SB3 2.9.2；本轮只验证 BC，`--no-deps` 下可用
- DAgger/GAIL 的额外依赖（seals/datasets 等）未验证；要长期用建议独立 venv + 固定 SB3 2.2.1
- 详见 `notes/rl_algorithms/imitation_survey.md`

### 1.8 RLlib smoke：`envs/rl_rllib`

- Python 3.10.22
- `ray[rllib]==2.40.0` / `torch==2.8.0+cpu` / gymnasium 1.0.0 / numpy 2.2.6
- **`ray[rllib]` 不自动装 torch**：先装 CPU torch，再装 ray；否则 `framework="torch"` build 失败
- RLlib 2.40 默认新 API stack；结果取 `result["env_runners"]["episode_return_mean"]`
- 完整依赖：`experiments/rl_algorithms/rl_rllib.requirements.txt`
- 详见 `experiments/rl_algorithms/smoke_rllib_ppo/README.md`、`notes/rl_algorithms/frameworks_survey.md`

### 1.9 ElegantRL smoke：`envs/rl_elegant`

- Python 3.10.22
- `elegantrl==0.3.6`（`--no-deps`）/ `torch==2.8.0+cpu` / `gym==0.25.2` / `numpy==1.26.4`
- **不要直接装 elegantrl**：metadata 会拉 CUDA torch；先装 CPU torch，再 `--no-deps`
- ElegantRL 代码 assert `gym<=0.25.2`（不是 metadata 的 0.26.2）；旧 Gym API（reset obs / step 4 元组）
- 完整依赖：`experiments/rl_algorithms/rl_elegant.requirements.txt`
- 详见 `experiments/rl_algorithms/smoke_elegantrl_ppo_pendulum/README.md`、`notes/rl_algorithms/elegantrl_sbx_survey.md`

### 1.10 OmniSafe smoke：`envs/rl_omnisafe`

- Python 3.10.22
- omnisafe 0.5.0 / torch 2.8.0+cpu / gymnasium 0.28.1 / safety-gymnasium 0.4.1 / mujoco 2.3.0
- **numpy 必须 1.26.4**：numpy 2.2 与 pandas 2.0.3 二进制不兼容
- CLI 用 `--env-id` 不是 `--env_id`；`--log-dir` 用绝对路径（`.` 会被当 float 解析）
- 默认 `steps_per_epoch=20000`；`--total-steps 2048` 会 epochs=0、progress.csv 空
- 完整依赖：`experiments/rl_algorithms/rl_omnisafe.requirements.txt`
- 详见 `experiments/rl_algorithms/smoke_omnisafe_ppolag/README.md`、`notes/rl_algorithms/omnisafe_survey.md` 第 12 节

创建命令（参考）：

```bash
cd rl_research
~/anaconda3/envs/ivfc2026/bin/python -m venv envs/rl_smoke
envs/rl_smoke/bin/pip install --index-url https://download.pytorch.org/whl/cpu \
  --extra-index-url https://pypi.tuna.tsinghua.edu.cn/simple torch==2.8.0
envs/rl_smoke/bin/pip install stable-baselines3==2.9.2 gymnasium==0.29.1 tyro tensorboard rich
```

> 注意：SB3 2.9.2 要求 torch>=2.8；CleanRL pyproject 钉 torch==2.4.1/Python<3.11，本项目 smoke 用 torch 2.8 也能跑，但正式复现要按各自 lockfile。

## 2. 结果（仅链路验证，不是性能对比）

| 日期 | 实验 | 算法 | 环境 | 步数 | 结果 | 耗时 | 日志 |
|---|---|---|---|---:|---|---:|---|
| 2026-12-11 | `smoke_sb3_ppo_cartpole` | SB3 PPO | CartPole-v1 | 20,000 | eval mean 208.0 ± 28.2 | 2.1 s | `run.log` |
| 2026-12-11 | `smoke_sb3_sac_pendulum` | SB3 SAC | Pendulum-v1 | 10,000 | eval mean -137.5 ± 103.0 | 43.7 s | `run.log` |
| 2026-12-11 | `smoke_cleanrl_ppo_cartpole` | CleanRL PPO | CartPole-v1 | 15,000 | SPS ≈ 7,973，正常结束 | <1 min | `run.log` |
| 2026-12-11 | `smoke_d3rlpy_iql_pendulum` | d3rlpy IQL | 随机 Pendulum 数据 | 1,000 更新 | critic_loss 4.43 / q_loss 4.38 / v_loss 0.055 / actor_loss 4.18；预测/保存/加载正常 | 6.3 s | `run.log` |
| 2026-12-11 | `smoke_d3rlpy_iql_pendulum` | d3rlpy TD3+BC | 随机 Pendulum 数据 | 1,000 更新 | critic_loss 1.26 / actor_loss 3.84 / bc_loss 1.34；预测正常 | 4.5 s | `run.log` |
| 2026-12-11 | `mock_ivfc_env/test_env.py` | 接口单测 | mock IVFC | — | `ALL_TESTS_OK`（接口/互斥/速率/确定性） | <1 s | 终端输出 |
| 2026-12-11 | `mock_ivfc_env/smoke_sb3_sac.py` | SB3 SAC | mock IVFC | 5,000 | eval mean 31.7 ± 0.1 | 23.2 s | `smoke_sac.log` |
| 2026-12-11 | `smoke_tianshou_ppo_cartpole` | Tianshou 2.1 PPO | CartPole-v1 | 10 epochs × 2,000 | best_reward 172.5（接近但未过 195） | 9.7 s | `run.log` |
| 2026-12-11 | `lagrangian_ppo_mock` | SB3 PPO + cost penalty | mock IVFC | 100,000 | baseline reward 68.7/cost 0；fixed λ=1 reward 4.8；adaptive reward 3.5/cost 0.136/λ=1.97（**不稳定，负结果**） | ~16 s/模式 | `run_100k.log` |
| 2026-12-11 | `cost_critic_ppo_mock` | 双 critic PPO + cost GAE | mock IVFC | 100,000 × 3 seeds | baseline reward 60.9±6.1/cost 0.901；constrained reward 81.0±5.6/cost 0.575±0.390/λ 0.266（**部分改善，约束未稳定达标**） | ~39 s/模式/seed | `run.log`, `run_seeds12.log` |
| 2026-12-11 | `smoke_torchrl_ppo_pendulum` | TorchRL 0.14 PPO | Pendulum-v1 | 20,480 / 102,400 | 链路跑通；eval return -1237.9 / -1038.5（接近随机，未学习） | 14.4 s / 75.5 s | `run.log`, `run_100k.log` |
| 2026-12-11 | `smoke_d3rlpy_offline_suite` | BC/AWAC/CQL/Cal-QL | 随机 Pendulum 数据 | 1,000 更新/算法 | 全部预测/保存/加载正常；CQL/Cal-QL 约 35–39 s，AWAC actor_loss 3e4（需警惕） | 3.2–39.2 s | `run.log` |
| 2026-12-11 | `smoke_d3rlpy_decision_transformer` | Decision Transformer | 随机 Pendulum 数据 | 500 更新 | 训练/stateful 预测/保存加载正常；loss 1.256→1.172 | 81.3 s | `run.log` |
| 2026-12-11 | `cost_critic_ppo_omnisafe_style` | PPOLag 公式 + 双 critic | mock IVFC | 100,000 × 3 seeds | baseline reward 61.8/cost 0.901；Omni-style reward 52.1/speed cost 0.099/lateral 0.115/λ 0.529（**cost 转移，reward 不稳**） | ~40 s/模式/seed | `run.log`, `run_seeds12.log` |
| 2026-12-11 | `cost_critic_ppo_omnisafe_style` | PID-Lag 公式 | mock IVFC | 100,000 × 3 seeds | baseline reward 61.8/cost 0.901；PID reward 69.8/cost 0.599/lateral 0/λ 1.252（**较稳，cost 未达预算**） | ~40 s/模式/seed | `run_pid.log`, `run_pid_seeds12.log` |
| 2026-12-11 | `cost_critic_ppo_omnisafe_style` | PID cost_limit sweep | mock IVFC | 100,000 × 4 limits × 3 seeds | limit 2: reward 73.0/c0 0.157/c1 0.119；5: 62.8/0.302/0.038；10: 69.8/0.599/0；20: 57.3/0.728/0.147（**非单调，limit 2/20 有 lateral 转移**） | ~38 s/run | `run_pid_limit*.log` |
| 2026-12-11 | `cost_critic_ppo_omnisafe_style` | PID 参数联合扫 | mock IVFC | targeted 3 seeds/config | damped(limit2) 77.9/c0 0.192/c1 0.028（**修掉 lateral**）；lowgain(limit5) 72.6/0.436/0.129（**seed2 lateral 0.388**）；cap3 无效；limit20 仍崩 | ~38 s/run | `sweep_*.log` |
| 2026-12-11 | `multi_cost_ppolag_mock` | 双 cost PPOLag | mock IVFC | 100,000 × 1 seed | baseline reward 49.8/c0 0.893/c1 0；multi reward 3.1–4.8/c0 0.44–0.51/c1 0.13（**过度保守，负结果**） | ~46 s/模式 | `run_limit0.2.log`, `run_limit2.0.log` |
| 2026-12-11 | `multi_cost_ppolag_mock` | 课程式 dual-cost | mock IVFC | 100,000 × 3 seeds | curriculum reward 11.5–17.2/c0 0.15–0.64/c1 0.10–0.11/progress 10–13m（**仍崩，负结果**） | ~45 s/模式/seed | `curriculum_seed0.log`, `curriculum_seeds12.log` |
| 2026-12-11 | `smoke_sb3_contrib` | TQC | Pendulum-v1 | 10,000 | eval mean -135.7 ± 102.1 | 97.5 s | `run.log` |
| 2026-12-11 | `smoke_sb3_contrib` | CrossQ | Pendulum-v1 | 10,000 | eval mean -131.8 ± 95.4 | 240.7 s | `run.log` |
| 2026-12-11 | `residual_sac_mock` | Residual SAC（base rule） | mock IVFC | 20,000 | base 80.3；strong α=.25 单 seed 85.7，3 seeds **77.3 ± 7.9**（低于 base）；weak α=.25 3 seeds **75.5 ± 3.6**（补救） | 109.1 s；~110 s/run | `run.log`, `seed_*_a0.25_s*.log` |
| 2026-12-11 | `residual_sac_mock` | Residual SAC alpha/base 扫 | mock IVFC | 20,000 × 4 runs | strong α=.1 74.0 / .5 85.8；weak base 28.0 → α=.25 74.0 / .5 82.4（**weak base 可被 residual 补救**） | 94–106 s/run | `sweep_*.log` |
| 2026-12-11 | `smoke_recurrent_ppo` | RecurrentPPO | CartPole-v1 | 30,000 | eval mean 284.8 ± 32.9（过 195） | 147.6 s | `run.log` |
| 2026-12-11 | `residual_ppo_mock` | Residual PPO | mock IVFC | 50,000 | strong α=.15 5 seeds 93.3/92.7/92.3/92.0/90.3（mean **92.1 ± 1.1**，最稳）；α=.125/.175 mean 90.2/89.7；α=.1/.2/.25 mean 88.0/87.8/88.2；weak α=.25 3 seeds 72.0/43.1/49.2（mean **54.8 ± 15.2**，SAC 75.5 更稳） | ~15 s/run | `sweep_*.log`, `seed_*.log` |
| 2026-12-12 | `residual_ppo_penalty_mock` | PPO α=.15 + L2 residual penalty | mock IVFC | 50,000 × 3 β × 3 seeds | β=.01 92.3±0.5（中性）；β=.05 90.8±2.1；β=.1 83.6±1.2；`act_diff` 仍 ~.011 | ~15 s/run | `seed_p*.log` |
| 2026-12-12 | `residual_ppo_jerk_mock` | PPO α=.15 + executed-action jerk penalty | mock IVFC | 50,000 × 3 γ × 3 seeds | γ=.01/.05/.1 mean 91.9/92.3/92.4（baseline 92.1）；`act_diff` 仍 ~.011 | ~15 s/run | `seed_j*.log` |
| 2026-12-12 | `residual_ppo_ratelimit_mock` | PPO α=.15 + tighter hard rate limits | mock IVFC | 50,000 × 2 限制 × 3 seeds | medium .1/.15 90.9±1.6；tight .05/.1 88.8±1.1；baseline 92.1；`act_diff` 仍 ~.011 | ~15 s/run | `seed_sl*.log` |
| 2026-12-12 | `shield_replay_mock` | strong PPO α=.15 规则 shield off/on 回放 | mock IVFC | 20 episodes | off/on reward 都是 93.5、progress 100.3、arrival 20、off-road 0；intervention 5.5% 全部是 mutex；speed/lateral/hard 0 | 15.4 s | `run.log` |
| 2026-12-12 | `shield_replay_dangerous_mock` | base_weak/random 规则 shield off/on | mock IVFC | 20 episodes × 2 policies | base_weak reward 31.3→52.1、arrival 8→20、off-road 12→0；random reward -221.7→-386.7、off-road 17→1、intervention 100% | <1 s | `run.log` |
| 2026-12-12 | `shield_replay_weak_ppo_mock` | weak residual PPO α=.5 规则 shield off/on | mock IVFC | 2 seeds × 20 episodes | reward 64.2/53.4 → 72.7/72.3；intervention 33.7%/55.5% 主要是 speed+mutex；off-road 都是 0 | 28.9 s | `run.log` |
| 2026-12-12 | `smoke_skrl_ppo_pendulum` | skrl 2.1.2 PPO | Pendulum-v1 | 50,000 × 3 runs | mean **-433.9 ± 169.2**；SB3 PPO 对照 **-358.8 ± 161.7**（同 eval seeds，训练未严格同 seed；高方差，仅链路） | ~28 s/run | `seed_skrl_*.log` |
| 2026-12-12 | `smoke_skrl_ppo_pendulum` | SB3 PPO 对照 | Pendulum-v1 | 50,000 × 3 runs | eval mean -358.8 ± 161.7；仅用于判断 skrl 链路是否合理 | ~26 s/run | `seed_sb3_*.log` |
| 2026-12-12 | `residual_ppo_robustness_mock` | strong PPO α=.15 + obs noise/action delay | mock IVFC | 50k × 3 seeds × 2 train modes；20 episodes/条件 | clean 92.9；noise 2.0 85.4；delay 3 88.7；aug 训练全面低 0.2–1.0；所有条件 arrival 20/20、off-road 0 | 107.1 s | `run.log` |
| 2026-12-12 | `residual_ppo_delay_mock` | 训练延迟 2/3，评估 delay 0–3 | mock IVFC | 50k × 3 seeds × 2 train delays；20 episodes/条件 | clean 92.9/92.4/91.2/88.7；delay2 训练 91.7/91.3/90.5/88.5；delay3 训练 89.4/89.6/89.4/87.6；全部 arrival 60/60、off-road 0 | 88.6 s | `run.log` |
| 2026-12-12 | `residual_ppo_delay_queue_mock` | 显式待执行动作队列 + 延迟 2/3 | mock IVFC | 50k × 3 seeds × 2 train delays；20 episodes/条件 | no-queue 对照；queue delay2 91.6/91.5/90.4/87.4；queue delay3 91.0/91.0/90.6/89.0；全部 arrival 60/60、off-road 0 | 96.3 s | `run.log` |
| 2026-12-12 | `r16_rebrac_smoke` | d3rlpy ReBRAC（actor_beta 扫） | r16-like 合成（53 维/3 维） | 944 train / 236 val；2 seeds；2k/5k | β=.001 塌缩（val .37–.92）；β=.1 best .00026 但 5k 漂移；β=1.0 2k .00029/.00077、5k .00144/.00026 | 125–132 s | `run_beta*.log` |
| 2026-12-12 | `r16_rebrac_curve` | ReBRAC 每 500 步验证曲线 | r16-like 合成（53 维/3 维） | 2 seeds × β .1/1.0 × 5k | β=1.0 best mean 2.5k .000249/4k .000305，5k .000851；β=.1 best mean 3.5k .002031，5k .012091；需早停 | 172.6 s | `run.log` |
| 2026-12-12 | `rebrac_o2o_expert_mock` | ReBRAC 离线 5k → 在线 5k（专家 mock） | mock IVFC（residual，10 维/3 维） | 2 seeds；2 × 5k 步；10 episodes | offline 93.5；offline→online 93.2（BC 93.3、Cal-QL 91.8/92.9、PPO 93.6）；arrival 10/10、off-road 0 | 83 s/seed | `run_seed*.log` |
| 2026-12-12 | `rebrac_o2o_online_curve` | ReBRAC 在线曲线（每 1k 评估） | mock IVFC（10/3） | 2 seeds；offline 5k + online 5k | offline 93.5；online 1k 93.5、2k 93.3、3k 93.35、4k 93.3、5k 93.15；1k 中性、2k+ 无收益 | 139.5 s / 2 seeds | `run.log` |
| 2026-12-12 | `rebrac_offline_curve_expert_mock` | ReBRAC 离线 checkpoint 曲线（每 1k） | mock IVFC（10/3） | 2 seeds × β .1/1.0 × 5k | β=.1 93.65/93.5/93.25/92.7/92.75；β=1.0 93.5/93.45/93.45/93.35/93.4；5k 不是最佳 | 150.4 s | `run.log` |
| 2026-12-12 | `bc_noise_delay_mock` | BC 专家策略 + 噪声/延迟 | mock IVFC（10/3） | 2 data seeds × 2 BC seeds；20 episodes/条件 | clean 93.05；noise 91.7/89.78/85.45；delay 92.48/91.25/88.73；与 PPO clean 几乎重合；arrival 80/80、off-road 0 | 22.8 s | `run.log` |
| 2026-12-12 | `rebrac_noise_delay_mock` | ReBRAC 专家策略 + 噪声/延迟 | mock IVFC（10/3） | 2 seeds；2k 离线；20 episodes/条件 | clean 93.15；noise 91.65/89.75/85.45；delay 92.7/91.4/89.0；与 BC/PPO 几乎重合；arrival 80/80、off-road 0 | 35.9 s | `run.log` |
| 2026-12-12 | `sensor_bias_mock` | PPO/BC/ReBRAC 常值 lateral/heading 偏置 | mock IVFC（10/3） | 2 seeds；20 episodes/条件 | lateral ±0.5 约 -15.5 reward（PPO 77.3–77.65/BC 77.15–77.55/ReBRAC 77.35–77.55）；heading ±0.1 约 -5.4；三者几乎重合；arrival 40/40、off-road 0 | 47.1 s + 43.1 s | `run_sb3.log`, `run_offline.log` |
| 2026-12-12 | `bias_randomized_ppo_mock` | 训练时随机 bias，评估固定 bias | mock IVFC（10/3） | 2 seeds；50k | clean 90.65（clean PPO 93.2）；lat+0.5 75.25（77.65）；head+0.1 85.25（87.8）；仅 lat-0.5 略好；arrival 40/40、off-road 0 | 33.7 s | `run.log` |
| 2026-12-12 | `bias_aware_ppo_mock` | oracle bias 特征（12 维）+ 随机 bias 训练 | mock IVFC（10/3） | 2 seeds；50k | clean 87.1（93.2）；lat+0.5 79.85（77.65，seed 75.4/84.3）；lat-0.5 74.65（77.3）；head+0.1 89.1（87.8）；方差大；arrival 40/40、off-road 0 | 37.1 s | `run.log` |
| 2026-12-12 | `bias_curriculum_ppo_mock` | 10k clean → 20k 小 bias → 20k 大 bias | mock IVFC（10/3） | 2 seeds；50k | clean 89.3（93.2）；lat+0.2 89.55（87.8）；lat+0.5 79.95（77.65）；lat-0.5 74.8（77.3）；head+0.1 89.55（87.8）；正 bias 好、负 bias 差；arrival 40/40、off-road 0 | 35.2 s | `run.log` |
| 2026-12-12 | `simba_critic_ppo_mock` | SimBa-style critic trunk（只换 critic） | mock IVFC（10/3） | 3 seeds；50k；20 episodes/条件 | clean 90.6（clean PPO 92.9）；noise 2.0 84.43（85.4）；delay 3 86.97（88.7）；arrival 60/60、off-road 0 | 66.3 s | `run_seed0.log`, `run_seed12.log` |
| 2026-12-12 | `vecnormalize_ppo_mock` | VecNormalize(norm_obs)（RSNorm 组件） | mock IVFC（10/3） | 3 seeds；50k；20 episodes/条件 | clean 94.03（92.9）；noise 2.0 78.63（85.4）；delay 3 87.77（88.7）；lat+0.5 78.57（77.65）；head+0.1 80.07（87.8）；clean 提升、鲁棒性退化；arrival 60/60、off-road 0 | 59.8 s | `run_seed0.log`, `run_seed12.log` |
| 2026-12-12 | `selective_vecnormalize_ppo_mock` | 自定义 running norm，只归一化部分维度 | mock IVFC（10/3） | 3 seeds；50k；4 variants；20 episodes/条件 | all 94.03/79.80/89.77/78.63/78.17；speed_only 92.77/84.80/89.00/77.07/87.23；speed_lathead 93.30/84.63/91.67/77.17/82.17；nongeom 92.70/81.17/64.43/76.80/87.30（delay 25/60 off-road）；clean 收益与几何 norm 绑定、head bias 退化 | 210.7 s | `run.log` |
| 2026-12-13 | `fixed_scale_ppo_mock` | 固定常数缩放，无 running stats | mock IVFC（10/3） | 3 seeds；50k；4 variants；20 episodes/条件 | fixed_all 89.47/81.07/68.53/75.20/80.70（delay 3/60 off-road）；fixed_speed_only 92.73/85.20/87.67/77.27/87.37；fixed_geom 91.73/84.93/88.33/77.07/87.00；fixed_nongeom 89.20/82.77/88.47/73.73/84.07；固定缩放无免费收益 | 201.9 s | `run_seed0.log`, `run_seed12.log` |
| 2026-12-13 | `reset_bias_calibration_ppo_mock` | K 次 reset 均值估计并减掉 lateral/heading bias | mock IVFC（10/3） | 3 seeds；50k clean；20 episodes/条件；K=1/3/10/30 | clean 92.93（reset10 91.77）；lat+0.5 77.67→oracle 92.93、reset1 88.17、reset3 92.07、reset30 92.40；head+0.1 87.83→同；both 70.90→同；arrival 60/60、off-road 0 | 49.4 s | `run_seed0.log`, `run_seed12.log` |
| 2026-12-13 | `start_offset_bias_calibration_ppo_mock` | 起点偏移压力测试 + shrink | mock IVFC（10/3） | 3 seeds；50k clean；K=10；shrink x1/x0.8/x0.5 | off0 时 reset10x1 91.77；+0.2 x0.8 92.63、+0.5 x0.5 90.77；-0.5 x1 75.13 < no_calib 77.63；head -0.1 84.63 < 87.10；无单一 shrink 最优；arrival 60/60、off-road 0 | 144.8 s | `run.log` |
| 2026-12-13 | `known_offset_bias_calibration_ppo_mock` | 校准前减已知起点 offset，再估计 bias | mock IVFC（10/3） | 3 seeds；50k clean；K=10；lat/head/both 偏移 | reset10_known 全场景 89.9–91.8（oracle 90.8–92.9）；unknown 负偏移仅 75.1–85.3；lat+0.5/off+0.5 76.53→89.93；both 负偏移 70.60→91.23；arrival 60/60、off-road 0 | 82.3 s | `run_seed0.log`, `run_seed12.log` |
| 2026-12-13 | `localization_noise_bias_calibration_ppo_mock` | known offset 加定位噪声 σ，K=3/10 平均 | mock IVFC（10/3） | 3 seeds；9 场景；σ=0/0.05/0.1/0.2 | K10 mean/worst：σ0 91.07/89.93、σ.05 91.07/89.87、σ.1 90.48/89.43、σ.2 88.44/84.90；K3 σ.1 89.40/84.87、σ.2 87.66/83.50；off-road 0 | 141.3 s | `run_seed0.log`, `run_seed12.log` |
| 2026-12-13 | `systematic_localization_bias_calibration_ppo_mock` | known offset 常值误差 ε，K=10 | mock IVFC（10/3） | 3 seeds；9 场景；lat ε 0–0.5、head ε 0–0.1、both | lat 90.94→89.66→88.20→85.07→75.08；head 92.16→91.77→90.27→87.20；both 91.36/87.06/81.72/68.22；常值 bias 不被平均；off-road 0 | 164.9 s | `run.log` |
| 2026-12-13 | `simba_norm_ppo_mock` | SimBa critic + 正交初始化 + VecNormalize | mock IVFC（10/3） | 3 seeds；50k；20 episodes/条件 | clean 78.27（92.9）；noise 76.97（85.4）；delay 77.70（88.7）；lat+0.5 69.33（77.65）；head+0.1 61.83（87.8）；arrival 60/60、off-road 0；ORTHO=0 seed0 clean 74.1 | 55.2 s | `run_seed0.log`, `run_seed12.log` |
| 2026-12-13 | `simba_norm_ppo_mock` 消融 | project_norm / zero-init | mock IVFC（10/3） | seed0 诊断 | current clean 74.4；project_norm 80.0；project_norm+zero-init 75.1；仍远低于 baseline 92.9；head 72.9/62.4 vs 87.8 | 84 s | `diag_projectnorm_seed0.log`, `diag_projectnorm_zeroinit_seed0.log` |
| 2026-12-13 | `delta_obs_ppo_mock` | 观测追加 Δspeed/Δlateral/Δheading | mock IVFC（13/3） | 3 seeds；50k；20 episodes/条件 | clean 91.77（92.9）；noise 84.13（85.4）；delay 88.10（88.7）；lat+0.5 75.73（77.65）；head+0.1 85.90（87.83）；both 69.00（70.90）；差分未改善 bias；off-road 0 | 33.6 s | `run_seed0.log`, `run_seed12.log` |
| 2026-12-13 | `sa_mdp_ppo_mock` | PPO + 随机 δ 的 policy KL 平滑 | mock IVFC（10/3） | 3 seeds；50k；β=10；seed0 扫 β=0/1/10/100 | β=10 clean 92.83（92.9）、lat 77.40（77.65）、head 87.57（87.83）、both 70.60（70.90）；β=1 全面更差；随机 δ 不够；off-road 0 | 49.1 s | `run.log`, `sweep_seed0_fixed.log` |
| 2026-12-13 | `pgd_sa_mdp_ppo_mock` | PGD 优化 δ 的 SA-MDP KL 平滑 | mock IVFC（10/3） | 3 seeds；50k；β=0.1；seed0 扫 β=0.1/1/10 | β=0.1 clean 92.87（92.9）、lat 77.37（77.65）、head 87.53（87.83）、both 70.60（70.90）；与随机 δ 几乎一样；off-road 0 | 57.0 s | `run.log`, `sweep_seed0.log` |
| 2026-12-13 | `shield_bias_mock` | 规则 shield on/off × clean/lat/head/both | mock IVFC（10/3） | 3 seeds；50k clean；20 episodes/条件 | shield off/on 完全一致：clean 92.93、lat 77.67、head 87.83、both 70.90；仅 mutex 触发；arrival 60/60、off-road 0 | 52.7 s | `run.log` |
| 2026-12-13 | `shield_bias_threshold_mock` | 收紧 lateral 阈值（1.2/0.8/0.5/0.3） | mock IVFC（10/3） | 3 seeds；5 modes；4 conditions | clean/head 基本不变；lat off/standard/mid 77.7、tight 76.6、very_tight 64.2；both 70.9→70.6→26.4；very_tight both 55/60 到终点；无 off-road | 72.7 s | `run.log` |
| 2026-12-13 | `cbf_shield_bias_mock` | one-step CBF steer filter × bias | mock IVFC（10/3） | 3 seeds half=1.5；seed0 half=1.2/0.8/0.5 | half=1.5 全模式一致（clean 92.93/lat 77.67/head 87.83/both 70.90，无触发）；half=0.5 崩：lat -39.9、both -93.2、oracle both -241.4；无 off-road | 70.2 s | `run.log`, `sweep_half*.log` |
| 2026-12-13 | `envpool_throughput_smoke` | EnvPool 1.2.9 vs SB3 VecEnv 吞吐 | CartPole / Pendulum（CPU） | 独立 venv；随机动作；3×20k/10k steps | CartPole 16：EnvPool 23,596 vs Dummy 11,229 vs Subproc 3,654 steps/s；Pendulum 8/16/32：EnvPool 38,054/26,206/14,882 vs Dummy 10,920/5,665/2,921；不是 env 越多越快 | 见日志 | `run_envpool.log`, `run_sb3.log`, `bench_pendulum_*.log` |
| 2026-12-13 | `pufferlib_install_attempt` | PufferLib 安装尝试 | 独立 venv（Python 3.12） | `pip download --no-deps pufferlib` | PyPI 3.0.0；构建 wheel 时 `RemoteDisconnected`；未安装、未跑 smoke；网络/构建问题，非框架结论 | – | `install.log` |
| 2026-12-13 | `reward_design_ppo_mock` | shaped vs simple progress vs 乘性 soft-violation | mock IVFC（10/3） | 3 seeds；50k；20 episodes/条件 | 三种都 60/60 arrival、0 off-road；simple 速度 6.65 vs shaped 5.87，\|lat\| 0.129 vs 0.044，\|steer\| 0.028 vs 0.014；simple_mult 阈值未触发、同 simple | 86.6 s | `run_seed0.log`, `run_seed12.log` |
| 2026-12-13 | `reward_design_soft_ppo_mock` | 收紧 lateral/speed/steer 乘性软约束 | mock IVFC（10/3） | 3 seeds；50k；4 modes | 都 60/60 arrival、0 off-road；lateral：shaped 0.044、simple 0.129、mult_lat 0.165、mult_all 0.351；速度都 ~6.65（除 shaped 5.87）；乘性软约束不保居中 | 174.6 s | `run.log` |
| 2026-12-13 | `reward_design_additive_ppo_mock` | 简单 progress + additive lateral/steer/Δsteer cost | mock IVFC（10/3） | 3 seeds；50k；4 modes | 都 60/60 arrival、0 off-road；\|lat\| shaped 0.044、simple 0.129、add_lat 0.065、add_comfort 0.054；\|steer\| 0.014/0.028/0.016/0.018；additive 有效、乘性无效 | 164.0 s | `run.log` |
| 2026-12-13 | `reward_design_speed_ppo_mock` | add_comfort + speed cost w=0.1/0.2/0.4 | mock IVFC（10/3） | 3 seeds；50k；4 modes | 都 60/60 arrival、0 off-road；w=0 speed 6.66/lat 0.054/steer 0.018；w=0.2 speed 5.88/lat 0.054/steer 0.014；w=0.4 speed 5.87 但 reward 更低 | 167.9 s | `run.log` |
| 2026-12-13 | `history_bias_estimation_mock` | 20 步 history MLP 估常值 lateral/heading bias | mock IVFC（10/3） | 240 episodes；180/30/30；4 条件 × 6 方法 | heading MAE **0.0006**、lateral 0.1341（first_obs 0.1415、shrink 0.1218）；闭环 history 82.2/60.2/81.9/72.6（lat+0.5 15/20 off-road），history_head≈first（89.5–89.9）；lateral bias 不可由 ego 历史单独辨识 | 20.0 s | `run.log`, `run2.log` |
| 2026-12-13 | `rma_drag_adaptation_mock` | RMA-lite 估 drag：nominal/oracle/history | mock IVFC（10/3） | 3 seeds；nominal/oracle 各 200k；drag 0.05–0.35；3 方法 | history drag MAE **0.0005±0.0002**；闭环≈oracle；0.25 reward 85.9 vs nominal 72.0、0.35 81.4 vs 50.4、0.15 93.1 持平；60/60 arrival、0 off-road；50k oracle 假负 | ~366 s / 3 seeds | `run.log`, `run_oracle200k.log`, `run_both200k.log`, `run_seeds12_200k.log` |
| 2026-12-13 | `rma_steer_adaptation_mock` | RMA-lite 估 steer gain：nominal/oracle/history | mock IVFC（10/3） | 3 seeds；nominal/oracle 各 200k；gain 0.6–1.4；3 方法 | gain MAE **0.0341±0.0032**（nominal 0.1898）；闭环 oracle/history 仅 +0.1–0.4、逐 seed 不一致；60/60 arrival、0 off-road；50k 假负、200k 仍无大收益 | ~386 s / 3 seeds | `run_50k.log`, `run_200k.log` |
| 2026-12-13 | `sensitivity_matrix_mock` | 参数敏感性矩阵：drag/accel/decel/steer + 组合 | mock IVFC（10/3） | 3 seeds；50k nominal；4 params × 5 + 3 combos | max_accel 1.5 drop **36.6**、drag .30 drop **31.5**、steer .70 drop 0.4、decel 0（brake=0）；combo_worst -7.3/drop 100.2 但 60/60 arrival、0 off-road | 79.2 s | `run.log`, `diag_brake.log` |
| 2026-12-13 | `brake_task_mock` | brake-required stop（50–65 m；max_decel 2.5–7.5） | mock IVFC（10/3） | 3 seeds；200k；20 episodes/条件 | 2.5/3.5 **每 seed 0/20 success、全 overshoot**；5/6.5/7.5 **每 seed 20/20 success**；base 0/20；0.3 m/s pilot 0/20，0.75 rolling stop 才有梯度；brake mean ~0.05 | 171.3 s / 3 seeds | `run.log`, `run_200k_stop075.log`, `run_200k.log`, `run_50k.log` |
| 2026-12-13 | `brake_gain_rma_mock` | stop 任务：nominal/oracle/history × brake gain | mock IVFC（10/3） | 3 seeds；200k；gain 2.5–7.5；3 方法 | history MAE 0.041/0.048/0.917；oracle/history≈nominal；2.5/3.5 0/60、≥5 60/60；feature ablation 2.5/5/7.5 行为相同、policy 忽略 gain；可辨识但不可执行 | 364.5 s / 3 seeds | `run.log`, `run_200k.log`, `run_50k.log`, `diag_gain_feature.log` |
| 2026-12-13 | `brake_actionability_mock` | α_brake=.5；nominal/oracle/history × brake gain | mock IVFC（10/3） | 3 seeds；200k；all gain 2.5–7.5；3 方法 | 全 60/60 success、0 off-road；nominal 8.2/18.1/25.0/30.3/32.7；oracle 低 gain +1.9/+0.6；history 低 gain 低于 nominal；feature ablation 有差异但收益小 | 367.4 s / 3 seeds | `run.log`, `run_ab05_200k.log`, `diag_gain_feature.log` |
| 2026-12-14 | `sde_ppo_mock` | PPO Gaussian vs gSDE-4/8 | mock IVFC（10/3） | 3 seeds；50k；20 episodes/seed | gaussian 94.1±0.7/lat .054/act_diff .0036/jerk .0009；gsde4 87.9±4.6/lat .23；gsde8 84.8±2.3/lat .31；60/60 arrival、0 off-road；确定性 eval 更差 | 135.9 s | `run.log` |
| 2026-12-14 | `sbx_smoke` | SBX（JAX）PPO Pendulum 5k CPU | Pendulum-v1 | 5,000；1 seed | eval -1124.2±85.1；2.9 s；jax CPU；sbx-rl 0.24.0；plain `sbx` 是 StudyBox；0.28.0 需 tfp-nightly、装不上 | 2.9 s | `run.log` |
| 2026-12-14 | `action_space_ablation_mock` | residual 2D（throttle/steer）vs 3D（+brake） | mock IVFC（10/3） | 3 seeds；50k；20 episodes/seed | 2d 94.6±0.4/lat .042/steer .013/brake 0；3d 94.1±0.7/lat .054/steer .014；60/60 arrival、0 off-road；speed-tracking 2D 够用 | 83.8 s | `run.log` |
| 2026-12-14 | `smoke_cleanrl_sac_pendulum` | CleanRL SAC Pendulum 5k | Pendulum-v1 | 5,000；1 seed | SPS 268→249；最后 return -1~-530；`PYTHONPATH` + `--no-cuda`；5k 未收敛，仅链路 | ~20 s | `run.log` |
| 2026-12-14 | `smoke_cleanrl_td3_pendulum` | CleanRL TD3 Pendulum 5k | Pendulum-v1 | 5,000；1 seed | SPS 431→412；最后 return -875~-1134；`PYTHONPATH` + `--no-cuda`；5k 未收敛，仅链路 | ~12 s | `run.log` |
| 2026-12-14 | `edac_loss_smoke` | CORL EDAC loss/ensemble on random tensors | 随机 10/3 | 100 updates；5 critics | finite=True；critic 19.52/actor -2.15/alpha .97；q_policy_std .124/q_random_std .131；d3rlpy 无 EDAC | <1 s | `run.log` |
| 2026-12-15 | `fql_loss_smoke` | FQL flow + one-step distill + Q loss on random tensors | 随机 10/3 | 200 updates；batch256；flow_steps=10 | finite；distill .534→.00621、Q -.010→.803、critic .00986→.2597；0.73 s；不是官方 JAX/不是性能 | 0.73 s | `run.log` |
| 2026-12-15 | `fql_multimodal_smoke` | FQL one-step policy extraction on synthetic multimodal bandit | 合成 10/3 | 10k transitions；50% good/50% bad；2,000 steps；flow_steps=10；3 seeds | BC .496；FQL alpha1 .501/.507、Q ~.01/.14；**alpha10 500 步 .730/Q .909**，1000 .708/.538，2000 .607/.191；Q 漂移/爆炸 | 3 seeds ~21 s | `run.log` |
| 2026-12-15 | `fql_qnorm_smoke` | FQL normalize_q_loss on multimodal bandit | 合成 10/3 | 10k transitions；50% good/50% bad；2,000 steps；flow_steps=10；3 seeds；alpha10/1 × qnorm | alpha10 baseline 500 .732/.911→2000 .607/.191；**alpha10 qnorm 1000 .703/.716、1500 .721/.869、2000 .657/.761**；Q 14–73→~1–2；alpha1 qnorm .596/.480 | 3 seeds ~70 s | `run.log` |
| 2026-12-15 | `dqc_loss_smoke` | DQC chunk critic + partial critic distill + value + short-chunk flow loss on random tensors | 随机 10/3；h=10、ha=2 | 200 updates；batch256；2 critics；κ_d=.8、κ_b=.93 | finite；chunk .693、distill .539→.336、value .0138→.00091、flow 1.469→1.255；q_chunk .503→.487/q_act .473→.488/v .522→.485；0.50 s；非官方 JAX/非性能 | 0.50 s | `run.log` |
| 2026-12-15 | `iqlearn_gridworld_smoke` | Tabular IQ-Learn offline Eq.12 on 5×5 GridWorld | 25 状态/4 动作；clean vs noisy eps=.1 | 400 eps ×12 步；2000 步；α=.5/1/5；3 seeds | IQ/BC success 均 1.0（24/24）；clean reward Pearson .84/AUC .99；noisy Pearson .30/AUC .83；goal_gap +.11–.49；11.09 s；非官方实现/非性能 | 11.09 s | `run.log` |
| 2026-12-15 | `dsrl_noise_steer_smoke` | DSRL-NA latent-noise steering of frozen flow BC on multimodal bandit | 合成 10/3；noise 3D | 10k transitions；flow 1000 步 freeze；Q_A 1000 步；DSRL 1000 步；3 seeds | base flow success .490/MSE .980 → steered **1.000/MSE .026**；Q_A Spearman .981；actor \|w\| .882；14.15 s；非官方实现/非性能 | 14.15 s | `run.log` |
| 2026-12-15 | `hiql_loss_smoke` | HIQL action-free IQL value + high/low AWR losses on random tensors | 随机 10/3；goal/subgoal 10 | 200 updates；batch256；γ=.99/τ=.7/β=1 | finite；value .0979→.0408、high AWR 1.478→.116、low AWR 1.128→.944；subgoal (256,10)/act (256,3)；0.54 s；非官方 JAX/非性能 | 0.54 s | `run.log` |
| 2026-12-15 | `risk_cvar_bandit_smoke` | Mean critic vs quantile (CVaR) critic on two-arm bandit | 合成 10D 状态/2 动作 | 20k 离线；K=51 quantiles；1000 steps；3 seeds | safe mean .45/CVaR .38 vs risky mean .60/CVaR -1.00；mean critic **3/3 选 risky**（Q .471/.615）；quantile critic **3/3 选 safe**（pred CVaR .399/-1.165）；4.34 s；非官方实现/非性能 | 4.34 s | `run.log` |
| 2026-12-15 | `dppo_loss_smoke` | DPPO denoising-step PPO clipped loss + denoising discount + state-only value on random tensors | 随机 10/3；K=4 | 200 updates；batch256；clip .2；γ_denoise=.9 | finite；step1 loss .543→step200 .444；ratio mean .992–1.011；clip_frac .168–.188；value ~.98–1.05；0.46 s；非官方实现/非性能 | 0.46 s | `run.log` |
| 2026-12-15 | `preference_reward_model_smoke` | Bradley-Terry preference reward model on synthetic segments | 4 维特征；隐藏 reward [1,.4,.8,.3] | 3000 pairs；β=8；800 steps；batch256；3 seeds；clean/symmetric flip .2/comfort bias .2 | clean pair_acc .998/Pearson .999/regret .0006；flip .2 .983/.994/.0018；**bias .2 .934/.966/.0130，comfort 权重 .40→.81**；4.24 s；仅 RM | 4.24 s | `run.log` |
| 2026-12-15 | `exploration_chain_smoke` | Sparse 12-state chain exploration: deterministic tie vs random tie vs UCB count bonus | 12 状态链/2 动作 | 500 episodes；γ=.99/α=.3/ε=.1；3 seeds | baseline 确定性 tie succ@25–500 全 0.00；random_tie **50 ep 1.00**；ucb_count **100 ep 1.00**；0.48 s；仅 toy/非 RND | 0.48 s | `run.log` |
| 2026-12-15 | `morl_pareto_front_smoke` | MORL vector-Q regression + linear scalarization vs ε-constraint on 4-action 2-objective bandit | 4 动作/2 目标；离线 6000 条 σ=.05 | MLP 4→64→64→2；800 steps；3 seeds | true front A/B/C；预测 MAE .0026；linear w 只选 A/C（B 0/3，coverage .67，HV .3600）；ε-constraint 选 A/B/C（B 3/3，coverage 1.00，HV .4825=true）；1.08 s；仅 toy | 1.08 s | `run.log` |
| 2026-12-15 | `bco_inverse_dynamics_smoke` | BCO-style IDM (s,s')->a + BC on observation-only expert demos (2D point-mass) | 状态 4D/动作 2D；det vs noise .05 | 20k 探索带动作；IDM 1200 步；300×20 专家 state-only；BC 800 步；3 seeds | det: IDM expert MSE .0033、BC(inferred) .0041 vs oracle .0013、闭环 dist .043 vs expert .035；noise .05: IDM .0182、BC(inferred) .0063；10.90 s；仅 toy | 10.90 s | `run.log` |
| 2026-12-15 | `ope_contextual_bandit_smoke` | DM (misspecified) / IPS / SNIPS / DR off-policy evaluation on contextual bandit | 合成 x~N(0,1)/2 动作；n=2000 | 200 reps×3 seeds；p_b=.5/.1/.05；β_known | true .6300；DM bias -.281/-.280/-.279（RMSE .282）；p_b .5/.1/.05：IPS std .032/.075/.112，SNIPS .030/.053/.075，DR std .022/.037/.054；0.28 s；仅 bandit | 0.28 s | `run.log` |
| 2026-12-15 | `ilqr_double_integrator_smoke` | iLQR trajectory optimization on 2D double integrator with soft obstacle | 4D 状态/2D 控制；N=60；4 初始轨迹 | Gauss-Newton iLQR+线搜索+control clip；45 iter；REG=.01 | J 1280→**271.90**（4 runs std 0）；goal pos err .046；final speed .206；**min_obs_dist .687<R=.8**（软罚穿透）；max\|u\|=1.0；0.74 s；仅 toy | 0.74 s | `run.log` |
| 2026-12-15 | `rliable_eval_smoke` | rliable-style IQM/median/bootstrap CI/catastrophic/performance profile on synthetic score matrices | 3 methods×20 tasks×10 seeds×3 worlds | 2000 stratified bootstrap；paired PI | spiky_high mean .726/median .817/IQM .817/catastrophic .142/survive≥.8 .598；consistent mean .777/IQM .776/catastrophic 0/survive .332；low .548；`P(IQM_spiky>consistent)=1.000`；0.12 s；仅合成 | 0.12 s | `run.log` |
| 2026-12-14 | `mb_mpc_mock` | MLP dynamics + random-shooting MPC | mock IVFC（10/3） | 32k transitions；H=3/N=128；10 episodes | base 80.3/6.23/.034；MPC 82.7/6.14/.053；10/10 arrival、0 off-road；val MSE .013；远低于 PPO 92.9 | ~10 s | `run.log` |
| 2026-12-14 | `mb_mpc_cem_mock` | CEM vs random-shooting MPC | mock IVFC（10/3） | 32k transitions；H=3；10 episodes | base 80.3/random 82.7/CEM 83.2；lat .034/.053/.046；10/10 arrival、0 off-road；CEM 只 +0.5，仍远低于 PPO 92.9 | ~12.6 s | `run.log` |
| 2026-12-14 | `mb_mpc_ensemble_mock` | 3-model bootstrap ensemble + CEM | mock IVFC（10/3） | 32k transitions；10 episodes | base 80.3/single 83.2/ens_mean 85.5/ens_pess 85.1；10/10 arrival、0 off-road；ensemble +2.3，pess 无收益，仍远低于 PPO 92.9 | ~46 s | `run.log` |
| 2026-12-14 | `model_aug_cql_mock` | 一步 ensemble dynamics 增广 + CQL | mock IVFC（10/3，weak base） | 19.7k real + 20k model；CQL 3k；10 eval episodes | real-only reward 37.79/cost 33.4/progress 84.8；real+model **完全一致**；model 增广无可测收益/可能策略塌缩 | ~256 s | `run.log` |
| 2026-12-14 | `offline_cost_cql_mock` | cost-penalized offline CQL（λ=0/.5/1） | mock IVFC（10/3，weak base） | 19.7k transitions；CQL 3k；10 eval episodes/λ | λ=0/0.5/1：reward 15.20/18.47/19.19，cost 31.2/39.6/45.1，arrival 3/4/4；**λ↑ reward/cost 同升，无 Pareto**；naive scalar penalty 负结果 | ~409 s / 3 λ | `run.log` |
| 2026-12-14 | `brake_task_sac_mock` | brake-required stop task + residual SAC | mock IVFC（10/3） | 20k × 3 seeds；brake gain 2.5–7.5；20 episodes/gain | **所有 gain 60/60 success**、overshoot 0、offroad 0；stop 63.8/61.3/58.9/57.4/56.6；brake_mean .085/.073/.061/.052/.048；同预算/α PPO 20k 200/500、50k 380/500 | ~173 s / 3 seeds | `run.log`, `run_seed12.log` |
| 2026-12-14 | `brake_task_ppo20k_mock` | brake-required stop task + residual PPO 20k/50k/100k（α/预算对照） | mock IVFC（10/3） | 20k：α=.15 3 seeds、α=.25 5 seeds；50k/100k：α=.25 5 seeds；gain 2.5–7.5；20 episodes/gain | α=.15 20k **0/300**；α=.25 20k **200/500**、50k **380/500**、100k **500/500**（seed4 在 100k 恢复）；SAC 20k 300/300；学会后 stop 与 SAC 接近 | 20k ~36 s / 5 seeds；50k 75.5 s；100k 132.8 s | `run_a015.log`, `run_a025.log`, `run_a025_seed34.log`, `run_a025_50k.log`, `run_a025_100k.log` |
| 2026-12-14 | `brake_task_brake_prior_mock` | stop 后固定 brake 先验 + PPO/规则基线 | mock IVFC（10/3） | 规则 bias 0/.1/.25/.5/.75；PPO α=.25 20k × 5 seeds × bias .25/.50；gain 2.5–7.5；20 episodes/gain | 规则 bias .5/.75 全 gain 20/20，bias .25 仅 2.5 失败，bias 0/.1 全失败；PPO+bias .25/.50 均 **500/500**（含 seed4）；PPO+bias stop 57.2–59.4/53.2–54.1，reward 高于固定规则 | 规则 2 s；PPO+bias ~33 s / 5 seeds | `run_rule.log`, `run_ppo_b025.log`, `run_ppo_b050.log` |
| 2026-12-14 | `brake_task_distance_prior_mock` | 距离/物理刹车先验 + 舒适性指标 | mock IVFC（10/3） | 规则 fixed .5/.75、physics t58/60/62（assumed 2.5）、physics t60（assumed 5）；PPO+physics t60 20k × 5 seeds；20 episodes/gain | 规则 fixed .5/.75 与 physics t58/60/62 均 100/100；physics t60 assumed 5 **0/100**；fixed .5 max decel 2.20–4.69、mean \|Δbrake\| .0048 最低；PPO+physics 20k **500/500**，但高 gain max decel 6.37 | 规则 2.9 s；PPO+physics 35.6 s / 5 seeds | `run_rule.log`, `run_ppo_phys60.log` |
| 2026-12-14 | `brake_task_capped_prior_mock` | capped distance prior + comfort | mock IVFC（10/3） | 规则 fixed .5、physics t60 cap .30/.35/.40/.50、t62 cap .40；PPO+physics t60 cap .40 20k × 5 seeds；20 episodes/gain | cap .30 **80/100**（2.5 失败）；cap .35/.40/.50 全 100/100；cap .40 max decel 1.95–3.94、低 gain stop 63.0；PPO+cap .40 **500/500**，max decel 1.83–3.90（mean 1.86–3.84）、mean \|Δbrake\| .0045–.0061、reward -13.9..9.2 | 规则 3.2 s；PPO+cap .40 39.8 s / 5 seeds | `run_rule.log`, `run_ppo_cap040.log` |
| 2026-12-14 | `brake_task_adaptive_prior_mock` | adaptive prior + throttle cut + PPO + delay/early + speed-cap + speed-adapt | mock IVFC（10/3） | 规则 fixed .5；adaptive init 2.5/4.0/6.0 cap .50、init 4.0 cap .40；oracle true-gain；不切/切 throttle；PPO 20k：no prior+cut、adaptive+cut 5/10 seeds；延迟 0/2/5/10/15/20 步；PPO delay_max=0 vs 10；early 0/3/6 m × delay 0/10；PPO early6 5/10 seeds；speed 4/6/8 × early × delay；speed8 cap .5/.6/.7；20 episodes/gain | 切 throttle 后 oracle 100/100、max decel 2.19–2.22；PPO no prior+cut 380/500；adaptive+cut 10 seeds 1000/1000、max decel 1.77–3.13；延迟 ≤5 步 100/100；PPO delay10 382/500、delay-aware 405/500；early6+adaptive delay0/10 都 100/100；**PPO+early6 10 seeds delay0/10 都 2000/2000、max 1.08–3.41、reward -2.5/-8.5**；**speed 4/6 基本 100，8 m/s gain2.5 即使无延迟也 0/20；cap .70+early8 才 100/100** | 规则 3.3 s；cut 1.4 s；PPO 5/10 seeds 41/97.5 s；delay PPO ~65 s/arm；early ~5 s；speed ~10 s；speedcap ~3 s | `run_rule_raw.log`, `run_cut.log`, `run_ppo_none_cut.log`, `run_ppo_adapt_cut.log`, `run_ppo_adapt_cut_10seed.log`, `run_delay.log`, `run_ppo_delay0_eval.log`, `run_ppo_delay10_eval.log`, `run_early.log`, `run_ppo_early6.log`, `run_ppo_early6_10seed.log`, `run_speed.log`, `run_speed_cap.log` |
| 2026-12-14 | `offline_cost_critic_mock` | cost/reward-to-go critic holdout；residual vs mixed failure data | mock IVFC（10/3） | 30k transitions；2 seeds；holdout by episode | residual cost step 0 → cost critic 退化，reward R² .950；mixed cost step .129/.134、to-go 正样本 .410/.412 → cost R² .566/.651、Spearman .735/.827、top/bottom 12.8×/46.1×；reward R² .927/.937 | ~12–18 / 8.9 / 8.6 s | `run.log`, `run_mixed.log`, `run_mixed_seed1.log` |
| 2026-12-14 | `mb_uncertainty_calibration_mock` | 5-model ensemble dynamics uncertainty vs error | mock IVFC（10/3） | 30k transitions；2 seeds；holdout by episode | clean Spearman .699/.753、top/bottom 6.96×/8.29×；lat+0.5 .599/.405、2.19×/1.89×；head+0.1 -.182/.717、0.96×/1.37×；noise0.1 数值爆炸；MOPO 前提只在 clean 成立 | 13.7 / 13.3 s | `run.log`, `run_seed1.log` |
| 2026-12-14 | `hrl_highlevel_speed_mock` | HRL-lite：高层 PPO 选 target speed，低层固定 base | mock IVFC（10/3） | 50k × 3 seeds；目标 {4,6,8}；20 eval episodes | 固定 4/6/8 reward 44.55/80.50/47.82；高层 3 seeds 全 **80.50**，与固定 6 完全一致；无动态切换/无 HRL 收益 | ~82 s / 3 seeds | `run.log` |
| 2026-12-14 | `smoke_omnisafe_ppolag` | OmniSafe 0.5.0 PPOLag | SafetyPointGoal1-v0 | 40k steps；2 epochs；vector=1 | EpRet -0.147/-0.009；EpCost 77.65/64.10；λ .036→.070；133 s、~308 FPS；仅链路 | 133 s | `run_40k.log` |
| 2026-12-14 | `smoke_elegantrl_ppo_pendulum` | ElegantRL 0.3.6 PPO Pendulum | Pendulum-v1 | 8192 steps；1 seed；eval 3 ep/1k | avgR -849/-1241/-1134/-1145/-1281/-1151/-1490/-963/-1336；2.6 s CPU；`gpu_id=-1`；仅链路 | 2.6 s | `run.log` |
| 2026-12-14 | `smoke_rllib_ppo` | RLlib 2.40 PPO CPU（CartPole + Pendulum） | CartPole-v1 / Pendulum-v1 | 20k / 10k steps；5 iters；1 seed | CartPole return 20.16→82.24，12.0 s；Pendulum -1363.26→-1307.95，7.8 s；`ray[rllib]` 需另装 CPU torch；仅链路 | 12.0 / 7.8 s | `run_cartpole.log`, `run_pendulum.log` |
| 2026-12-14 | `smoke_tianshou_sac_pendulum` | Tianshou 2.1 SAC Pendulum | Pendulum-v1 | 3k transitions；2 epochs | best -1150.1；11.5 s；test_in_training 需 stop_fn；3k 未收敛，仅链路 | 11.5 s | `run.log` |
| 2026-12-14 | `smoke_tianshou_sac_mock` | Tianshou 2.1 SAC mock residual | mock IVFC（10/3） | 50k；3 seeds；5 epochs | 85.88/86.14/86.93，mean 86.32±0.45；~221 s/seed；SB3 SAC 5 seeds 90.38±1.23、PPO 92.28±1.04；低于 SB3 | ~663 s / 3 seeds | `run_seed0.log`, `run_seed1.log`, `run_seed2.log` |
| 2026-12-14 | `sb3_sac_bestof_mock` | SB3 SAC 50k，每 10k eval 20 episodes，best-of-5 | mock IVFC（10/3） | 5 seeds；50k；20 episodes/checkpoint | 91.88/91.59/89.76/88.54/90.15，mean 90.38±1.23；4/5 best 在 50k；PPO 92.28±1.04；旧 77.3 是 20k/10ep | ~1,225 s / 5 seeds | `run.log`, `run_seed34.log` |
| 2026-12-14 | `ppo_strong_5seed_mock` | PPO α=.15 strong base，50k，20 eval episodes | mock IVFC（10/3） | 5 seeds；50k；20 episodes | 93.5/92.9/92.4/92.2/90.4，mean 92.28±1.04；~14 s/seed；base 80.3；强 base 首选 | ~70 s / 5 seeds | `run_seed0.log` … `run_seed4.log` |
| 2026-12-14 | `ppo_strong_bestof_mock` | PPO α=.15，5 × 10k，20 episodes/checkpoint，best-of-5 | mock IVFC（10/3） | 5 seeds；50k；20 episodes/checkpoint | 93.04/92.85/92.20/93.03/91.18，mean 92.46±0.71；4/5 best 在 50k；同协议仍胜 SAC 90.38 | ~118 s / 5 seeds | `run.log` |
| 2026-12-14 | `weak_base_unified_mock` | weak base 同协议：PPO α=.25（单次 + best-of-5）+ SAC α=.25 | mock IVFC（10/3） | 5 seeds；50k；20 episodes | PPO 单次 58.42±10.75；PPO best-of-5 59.12±9.31；SAC 85.23/86.54/86.70/84.31/86.37，mean 85.83±0.92（5/5 best 50k）；base 28.0；weak→SAC 成立 | ~70/117 s PPO；~1,287 s SAC | `ppo_seed0..4.log`, `ppo_bestof.log`, `sac_weak.log` |
| 2026-12-12 | `offline_to_online_calql_mock` | Cal-QL 离线 3k → 在线 5k（base+噪声数据） | mock IVFC（residual，10 维/3 维） | 30 episodes / ~4.8k transitions；2 seeds | offline 80.1；offline→online 80.8；online scratch 78.5；arrival 10/10、off-road 0 | 246–316 s/seed | `run_seed0.log`, `run_seed1.log` |
| 2026-12-12 | `offline_to_online_calql_mock` | strong PPO 专家数据收集 | mock IVFC（residual） | 50k × 2 seeds；30 episodes | 专家 eval 93.8/93.3；5,123/5,135 transitions | 30.1 s | `collect_expert.log`, `expert_seed*.npz` |
| 2026-12-12 | `offline_to_online_calql_mock` | Cal-QL 离线 3k → 在线 5k（专家数据） | mock IVFC（residual） | 2 seeds；跳过 scratch | offline 91.8；offline→online 92.9（同 seed PPO 93.6）；arrival 10/10、off-road 0 | 303.9 s / 2 seeds | `run_expert_seed01.log` |
| 2026-12-12 | `smoke_imitation_bc_mock` | imitation 1.0.1 BC（专家数据 seed0） | mock IVFC（residual） | 3 BC seeds × 20 epochs | mean **93.6**（93.6/93.5/93.6）；arrival 10/10、off-road 0 | 2.2–2.6 s/run | `run.log` |
| 2026-12-12 | `smoke_imitation_bc_mock` | imitation 1.0.1 BC（专家数据 seed1） | mock IVFC（residual） | 3 BC seeds × 20 epochs | mean **93.1**（93.1/93.1/93.1）；arrival 10/10、off-road 0 | 2.2–2.3 s/run | `run.log` |
| 2026-12-12 | `dagger_ppo_mock` | PPO 专家 + 手工 DAgger（3 轮） | mock IVFC（residual） | 2 seeds × 3 轮 × 10 episodes | BC 93.6/93.0 → 93.8/93.2（+0.2/+0.3，波动）；arrival 10/10、off-road 0 | 46.2 s / 2 seeds | `run.log` |
| 2026-12-11 | `recurrent_ppo_residual_mock` | RecurrentPPO residual | mock IVFC | 20,000 | strong α=.1/.15/.25 各 3 seeds：mean **84.7±3.6 / 80.7±1.8 / 85.7±5.1**；α=.5 76.7；weak α=.5 5.2（**weak 下崩溃**） | ~60–74 s/run | `run.log`, `seed_strong_a*.log`, `sweep_*.log` |
| 2026-12-11 | `smoke_tianshou_cql_cartpole` | Tianshou DiscreteCQL | CartPole-v1（随机离线） | 1,000 更新 | 训练正常结束；13.3 s；best_reward=0（无 test collector，非性能） | 13.3 s | `run.log` |
| 2026-12-11 | `smoke_tianshou_cql_pendulum` | Tianshou Continuous CQL | Pendulum-v1（随机离线） | 1,000 更新 | 训练正常结束；18.7 s；best_reward=0（无 test collector，非性能） | 18.7 s | `run.log` |
| 2026-12-11 | `smoke_tianshou_td3bc_pendulum` | Tianshou TD3+BC | Pendulum-v1（随机离线） | 1,000 更新 | 训练正常结束；7.9 s；best_reward=0（无 test collector，非性能） | 7.9 s | `run.log` |
| 2026-12-11 | `smoke_tianshou_bcq_pendulum` | Tianshou continuous BCQ | Pendulum-v1（随机离线） | 5,000 transitions / 1,000 updates | 链路 OK；pred finite；8.3 s；best_reward=0（无 test collector，非性能） | 8.3 s | `run.log` |
| 2026-12-11 | `smoke_tianshou_discrete_crr_bcq_cartpole` | Tianshou DiscreteCRR + DiscreteBCQ | CartPole-v1（随机离线） | 5,000 transitions / 1,000 updates each | 链路 OK；pred finite；CRR 2.7 s、BCQ 1.4 s；无性能意义 | 8.3 s | `run.log` |
| 2026-12-11 | `maskable_ppo_token_mock` | MaskablePPO（5 token） | mock IVFC | 30,000 | eval mean 25.3/progress 76.7/非法动作 0；token 只用 accelerate/constant（**策略塌缩**） | 14.4 s | `run.log` |
| 2026-12-11 | `dagger_mock` | DAgger（expert→BC→3 iter） | mock IVFC | 3,216→7,853 states | expert 80.3；BC 74.1；DAgger 72.7（**无提升，略降**） | 5.5 s | `run.log` |
| 2026-12-11 | `bc_residual_sac_mock` | BC base + residual SAC | mock IVFC | 20,000 | expert 80.3；BC 74.1；residual 71.8 ± 0.6（**无提升，略降**） | 158.0 s | `run.log` |
| 2026-12-11 | `bc_residual_ppo_mock` | BC base + residual PPO | mock IVFC | 50,000 × 2 α | BC 74.1；PPO α=.25 65.3 / α=.5 59.1（**更差**） | ~18.5 s/run | `run_a0.25.log`, `run_a0.5.log` |
| 2026-12-11 | `bc_residual_zeroinit_sac_mock` | BC base + zero-init residual SAC | mock IVFC | 20,000 | BC 74.1；zero-init residual 21.3 ± 9.9（**更差，均值漂移**） | 113.7 s | `run.log` |
| 2026-12-11 | `bc_residual_penalty_sac_mock` | BC base + penalty residual SAC | mock IVFC | 20,000 | BC 74.1；penalty residual **81.2 ± 1.0（raw eval，超过 expert 80.3）** | 112.7 s | `run.log` |
| 2026-12-11 | `bc_residual_penalty_sac_mock`（sweep） | 3 seeds + α/penalty 敏感性 | mock IVFC | 20,000 × 7 runs | 3 seeds 81.2/83.4/80.4（mean **81.7 ± 1.6**）；α=.05 74.7、α=.2 77.6、pen=.1 73.5 | ~114 s/run | `sweep_*.log`, `sweep.log` |
| 2026-12-11 | `bc_residual_smooth_sac_mock` | BC base + smooth residual SAC（seed 0 γ 扫描） | mock IVFC | 20,000 × 3 | γ=.02 72.4 / .05 74.7 / .10 77.1；L2-only 81.2（**均更低**） | ~114 s/run | `sweep_*.log` |
| 2026-12-11 | `bc_residual_smooth_sac_mock`（γ=.1, 3 seeds） | 平滑惩罚 3 seeds | mock IVFC | 20,000 × 3 | 77.1/76.0/71.1（mean **74.7 ± 3.2**；低于 81.7，**负结果**） | ~114 s/run | `sweep_*.log` |
| 2026-12-11 | `bc_residual_ema_mock` | 推理端 residual EMA（3 seeds × 4 κ） | mock IVFC | 20,000 × 3 + eval | κ=1.0 81.7；.7 81.5；.5 81.2；.3 79.8；comfort 指标反而变差（**负结果**） | ~113 s/run + eval | `run_seed*.log`, `sweep.log` |
| 2026-12-11 | `bc_residual_filteraware_sac_mock` | filter-aware residual SAC（κ=.5/.7 × 3 seeds） | mock IVFC | 20,000 × 6 | κ=.5 78.4±3.7（seed0 82.6，seed1/2 75.7/76.8）；κ=.7 79.9±1.4；L2-only 81.7（**负结果**） | ~114 s/run | `run_s*_k*.log`, `sweep.log` |
| 2026-12-11 | `bc_residual_jerk_sac_mock` | 物理动作 jerk 惩罚（seed 0 γ 扫描） | mock IVFC | 20,000 × 3 | γ=.05 83.1 / .10 82.5 / .20 79.3；L2-only 81.2（seed0 有希望） | ~112 s/run | `run_s0_j*.log`, `sweep.log` |
| 2026-12-11 | `bc_residual_jerk_sac_mock`（γ=.05, 3 seeds） | 物理 jerk 惩罚 3 seeds | mock IVFC | 20,000 × 3 | 83.1/79.3/80.7（mean **81.0 ± 1.9**；低于 81.7，**不稳健**） | ~112 s/run | `run_s*_j0.05.log`, `sweep.log` |
| 2026-12-11 | `r16_offline_smoke` | 合成 r16 → d3rlpy IQL/TD3+BC | 1,180 transitions | 2k/5k steps | 链路 OK；2k action MSE IQL .00038 / TD3+BC .00444；5k .357/.0528（**不稳定，无真实数据**） | ~20/48 s | `run_2k.log`, `run_5k.log` |
| 2026-12-11 | `r16_offline_val_smoke` | 合成 r16 + case-level val；IQL/TD3+BC/CQL/Cal-QL | 944 train / 236 val | 2k/5k steps | IQL/TD3+BC 5k 退化（val MSE .382/.331）；CQL/Cal-QL 5k val MSE .00054/.00104，但慢 113–125 s | 407.2 s total | `run.log` |
| 2026-12-11 | `r16_qrank_smoke` | 合成 r16 Q-ranking（IQL/CQL 2k） | 944 train / 236 val | 2,000 × 2 | IQL pair_acc .516/top1 .008（Q 平）；CQL .902/.555/margin .785（有信号但 top1 低） | 54.6 s | `run.log` |
| 2026-12-11 | `r16_earlystop_smoke` | 合成 r16 checkpoint/early stopping（1k–5k） | 944 train / 236 val | 4 algos × 5k | IQL best 3k .00009；TD3+BC 2k .01413；CQL 5k .00054；Cal-QL 4k .00037；固定 5k 对 3/4 算法不是最佳 | 312.2 s | `run.log` |
| 2026-12-11 | `r16_chunk_head_smoke` | 合成 r16 per-step vs action-chunk head（H=10） | 800 train / 200 val chunks | 300 epochs | per-step first MSE .000463 vs chunk .000800；chunk all .000389；每动作延迟 .028→.003 ms（约 10×） | 3.1 s | `run.log` |
| 2026-12-12 | `r16_chunk_loss_smoke` | chunk first-action loss 权重扫描（λ=0/5/20/100） | 800 train / 200 val chunks | 300 epochs × 4 | per-step first .000463；chunk λ=5 最好 .000763，仍差；all MSE .000362–.000394 | 7.7 s | `run.log` |
| 2026-12-12 | `r16_chunk_ensemble_smoke` | per-step vs open-loop/receding/temporal ensemble | 800 chunks / 4 val cases | 3 seeds | per-step **.000204** 最好；receding .000239（范围 .000092–.000485）；ensemble decay=.5 .000246 更稳；open-loop .000367 | ~3.5 s/seed | `run_s*.log` |
| 2026-12-12 | `r16_offline_bcq_crr_smoke` | 合成 r16 + case-level val：d3rlpy BCQ/CRR | 944 train / 236 val | 2k/5k steps | BCQ val MSE .00249/.00220；CRR 2k .73451（未收敛）、5k .00434 | 94.3 s | `run.log` |
| 2026-12-11 | `r16_transitions` | 合成 r16 转移构造器 | 合成 3×12 行 | — | `episodes=3/transitions=33/state_dim=53`；`ALL_TESTS_OK`；**无真实数据** | <1 s | 终端输出 |

> d3rlpy 的 smoke 数据是**随机策略**采的 Pendulum，不是专家数据；loss 有限只证明离线数据格式、训练循环、保存/加载链路可用，**不证明 IQL/TD3+BC 在这个任务上学到了好策略**。

**不要**把 CartPole 20k / Pendulum 10k 的数值当作算法效果；它们只说明：
- 依赖能装、能 import；
- 训练循环、replay/GAE、TensorBoard、评估、保存链路可用；
- CPU 单线程/少并行能跑，不占 GPU。

## 3. 复现

```bash
cd rl_research

# SB3 PPO
(cd experiments/rl_algorithms/smoke_sb3_ppo_cartpole && \
  ../../../envs/rl_smoke/bin/python run.py)

# SB3 SAC
(cd experiments/rl_algorithms/smoke_sb3_sac_pendulum && \
  ../../../envs/rl_smoke/bin/python run.py)

# CleanRL PPO（在 cleanrl 仓库根目录跑）
cd repos/rl_algorithms/cleanrl
../../../envs/rl_smoke/bin/python cleanrl/ppo.py \
  --env-id CartPole-v1 --total-timesteps 15000 \
  --num-envs 4 --num-steps 128 \
  --no-cuda --no-track --no-capture-video --seed 1

# d3rlpy IQL/TD3+BC 离线 smoke
cd experiments/rl_algorithms/smoke_d3rlpy_iql_pendulum
../../../envs/rl_offline/bin/python run.py

# d3rlpy BC/AWAC/CQL/Cal-QL 离线 suite
cd experiments/rl_algorithms/smoke_d3rlpy_offline_suite
../../../envs/rl_offline/bin/python run.py

# d3rlpy Decision Transformer
cd experiments/rl_algorithms/smoke_d3rlpy_decision_transformer
../../../envs/rl_offline/bin/python run.py

# OmniSafe-style PPOLag
cd experiments/rl_algorithms/cost_critic_ppo_omnisafe_style
SEEDS=0,1,2 ../../../envs/rl_smoke/bin/python run.py

# PID-Lag
SEEDS=0,1,2 MODES=baseline,pid ../../../envs/rl_smoke/bin/python run.py

# PID cost_limit 前沿（3 seeds）
for L in 2 5 10 20; do
  COST_LIMIT=$L SEEDS=0,1,2 MODES=pid ../../../envs/rl_smoke/bin/python run.py
done

# PID 参数联合扫（示例：damped, limit 2, 3 seeds）
TAG=damped COST_LIMIT=2 SEEDS=0,1,2 MODES=pid \
  PID_KP=0.1 PID_KI=0.003 PID_KD=0.03 LAM_MAX=5 \
  ../../../envs/rl_smoke/bin/python run.py

# multi-cost PPOLag
cd experiments/rl_algorithms/multi_cost_ppolag_mock
../../../envs/rl_smoke/bin/python run.py

# 课程式 dual-cost（先 speed，后 lateral）
SEEDS=0,1,2 MODES=curriculum SWITCH_UPDATE=24 ../../../envs/rl_smoke/bin/python run.py

# SB3-Contrib TQC / CrossQ
cd experiments/rl_algorithms/smoke_sb3_contrib
../../../envs/rl_contrib/bin/python run.py

# residual SAC on mock IVFC
cd experiments/rl_algorithms/residual_sac_mock
../../../envs/rl_smoke/bin/python run.py

# residual alpha / base 扫
BASE_MODE=strong ALPHA=0.1 ../../../envs/rl_smoke/bin/python run.py
BASE_MODE=weak ALPHA=0.5 ../../../envs/rl_smoke/bin/python run.py

# RecurrentPPO
cd experiments/rl_algorithms/smoke_recurrent_ppo
../../../envs/rl_contrib/bin/python run.py

# residual PPO on mock IVFC
cd experiments/rl_algorithms/residual_ppo_mock
BASE_MODE=strong ALPHA=0.25 ../../../envs/rl_smoke/bin/python run.py

# recurrent PPO residual on mock IVFC
cd experiments/rl_algorithms/recurrent_ppo_residual_mock
ALPHA=0.25 TAG=strong_a0.25 ../../../envs/rl_contrib/bin/python run.py

# Tianshou DiscreteCQL
cd experiments/rl_algorithms/smoke_tianshou_cql_cartpole
../../../envs/rl_tianshou/bin/python run.py

# Tianshou Continuous CQL
cd experiments/rl_algorithms/smoke_tianshou_cql_pendulum
../../../envs/rl_tianshou/bin/python run.py

# Tianshou TD3+BC
cd experiments/rl_algorithms/smoke_tianshou_td3bc_pendulum
../../../envs/rl_tianshou/bin/python run.py

# Tianshou continuous BCQ
cd experiments/rl_algorithms/smoke_tianshou_bcq_pendulum
../../../envs/rl_tianshou/bin/python run.py

# Tianshou DiscreteCRR + DiscreteBCQ
cd experiments/rl_algorithms/smoke_tianshou_discrete_crr_bcq_cartpole
../../../envs/rl_tianshou/bin/python run.py

# r16 转移构造器（合成数据）
cd experiments/rl_algorithms/r16_transitions
../../../envs/rl_smoke/bin/python build_transitions.py
../../../envs/rl_smoke/bin/python test_build.py

# MaskablePPO decision-token mock
cd experiments/rl_algorithms/maskable_ppo_token_mock
../../../envs/rl_contrib/bin/python run.py

# DAgger mock
cd experiments/rl_algorithms/dagger_mock
../../../envs/rl_smoke/bin/python run.py

# BC base + residual SAC
cd experiments/rl_algorithms/bc_residual_sac_mock
../../../envs/rl_smoke/bin/python run.py

# BC base + residual PPO
cd experiments/rl_algorithms/bc_residual_ppo_mock
ALPHA=0.25 TAG=a0.25 ../../../envs/rl_smoke/bin/python run.py

# BC base + zero-init residual SAC
cd experiments/rl_algorithms/bc_residual_zeroinit_sac_mock
../../../envs/rl_smoke/bin/python run.py

# BC base + penalty residual SAC
cd experiments/rl_algorithms/bc_residual_penalty_sac_mock
ALPHA=0.1 PENALTY=0.05 ../../../envs/rl_smoke/bin/python run.py
bash sweep.sh
../../../envs/rl_smoke/bin/python analyze_sweep.py

# BC base + smooth residual SAC
cd experiments/rl_algorithms/bc_residual_smooth_sac_mock
bash sweep.sh
../../../envs/rl_smoke/bin/python analyze_sweep.py

# BC base + residual EMA inference
cd experiments/rl_algorithms/bc_residual_ema_mock
bash sweep.sh
../../../envs/rl_smoke/bin/python analyze_sweep.py

# BC base + filter-aware residual SAC
cd experiments/rl_algorithms/bc_residual_filteraware_sac_mock
bash sweep.sh
../../../envs/rl_smoke/bin/python analyze_sweep.py

# BC base + physical jerk penalty
cd experiments/rl_algorithms/bc_residual_jerk_sac_mock
bash sweep.sh
../../../envs/rl_smoke/bin/python analyze_sweep.py

# r16 synthetic offline smoke（d3rlpy）
cd experiments/rl_algorithms/r16_offline_smoke
N_STEPS=2000 ../../../envs/rl_offline/bin/python run.py
N_STEPS=5000 ../../../envs/rl_offline/bin/python run.py

# r16 synthetic offline val smoke（IQL/TD3+BC/CQL/Cal-QL）
cd experiments/rl_algorithms/r16_offline_val_smoke
../../../envs/rl_offline/bin/python run.py

# r16 synthetic Q-ranking smoke（IQL/CQL）
cd experiments/rl_algorithms/r16_qrank_smoke
../../../envs/rl_offline/bin/python run.py

# r16 synthetic early-stopping smoke
cd experiments/rl_algorithms/r16_earlystop_smoke
../../../envs/rl_offline/bin/python run.py

# r16 synthetic action-chunk head smoke
cd experiments/rl_algorithms/r16_chunk_head_smoke
../../../envs/rl_smoke/bin/python run.py

# r16 synthetic chunk first-action loss smoke
cd experiments/rl_algorithms/r16_chunk_loss_smoke
../../../envs/rl_smoke/bin/python run.py

# r16 synthetic chunk temporal-ensembling smoke
cd experiments/rl_algorithms/r16_chunk_ensemble_smoke
for s in 0 1 2; do SEED=$s ../../../envs/rl_smoke/bin/python run.py > run_s${s}.log 2>&1; done

# r16 synthetic offline BCQ/CRR smoke
cd experiments/rl_algorithms/r16_offline_bcq_crr_smoke
../../../envs/rl_offline/bin/python run.py

# Residual PPO α=.15 + L2 penalty
cd experiments/rl_algorithms/residual_ppo_penalty_mock
for p in 0.01 0.05 0.1; do for s in 0 1 2; do SEED=$s ALPHA=0.15 PENALTY=$p ../../../envs/rl_smoke/bin/python run.py > seed_p${p}_s${s}.log 2>&1; done; done

# Residual PPO α=.15 + executed jerk penalty
cd experiments/rl_algorithms/residual_ppo_jerk_mock
for j in 0.01 0.05 0.1; do for s in 0 1 2; do SEED=$s ALPHA=0.15 JERK=$j ../../../envs/rl_smoke/bin/python run.py > seed_j${j}_s${s}.log 2>&1; done; done

# Residual PPO α=.15 + hard rate limits
cd experiments/rl_algorithms/residual_ppo_ratelimit_mock
for cfg in "0.1 0.15" "0.05 0.1"; do set -- $cfg; for s in 0 1 2; do SEED=$s ALPHA=0.15 STEER_LIMIT=$1 THROTTLE_LIMIT=$2 ../../../envs/rl_smoke/bin/python run.py > seed_sl$1_tl$2_s$s.log 2>&1; done; done

# Rule-based shield replay
cd experiments/rl_algorithms/shield_replay_mock
../../../envs/rl_smoke/bin/python run.py

# Rule-based shield on dangerous policies
cd experiments/rl_algorithms/shield_replay_dangerous_mock
../../../envs/rl_smoke/bin/python run.py

# Rule-based shield on weak residual PPO
cd experiments/rl_algorithms/shield_replay_weak_ppo_mock
../../../envs/rl_smoke/bin/python run.py

# skrl PPO Pendulum + SB3 对照（3 seeds）
cd experiments/rl_algorithms/smoke_skrl_ppo_pendulum
for s in 0 1 2; do
  SEED=$s ../../../envs/rl_smoke/bin/python run.py > seed_skrl_$s.log 2>&1
  SEED=$s ../../../envs/rl_smoke/bin/python sb3_baseline.py > seed_sb3_$s.log 2>&1
done

# residual PPO robustness: observation noise + action delay
cd experiments/rl_algorithms/residual_ppo_robustness_mock
SEEDS=0,1,2 ../../../envs/rl_smoke/bin/python run.py

# delay-aware training: train delay=2/3, eval delay 0-3
cd experiments/rl_algorithms/residual_ppo_delay_mock
SEEDS=0,1,2 TRAIN_DELAYS=2,3 ../../../envs/rl_smoke/bin/python run.py

# explicit pending-action queue + delay
cd experiments/rl_algorithms/residual_ppo_delay_queue_mock
SEEDS=0,1,2 TRAIN_DELAYS=2,3 ../../../envs/rl_smoke/bin/python run.py

# d3rlpy ReBRAC on r16-like synthetic split（actor_beta 扫描）
cd experiments/rl_algorithms/r16_rebrac_smoke
SEEDS=0,1 STEPS=2000,5000 ACTOR_BETA=1.0 ../../../envs/rl_offline/bin/python run.py

# ReBRAC 每 500 步验证曲线
cd experiments/rl_algorithms/r16_rebrac_curve
SEEDS=0,1 BETAS=0.1,1.0 N_STEPS=5000 EPOCH=500 ../../../envs/rl_offline/bin/python run.py

# ReBRAC 离线 -> 在线（专家 mock）
cd experiments/rl_algorithms/rebrac_o2o_expert_mock
SEEDS=0,1 OFFLINE_STEPS=5000 ONLINE_STEPS=5000 ACTOR_BETA=1.0 \
  ../../../envs/rl_offline/bin/python run.py

# ReBRAC 在线曲线（每 1k 评估）
cd experiments/rl_algorithms/rebrac_o2o_online_curve
SEEDS=0,1 OFFLINE_STEPS=5000 ONLINE_STEPS=5000 ACTOR_BETA=1.0 EVAL_EVERY=1000 \
  ../../../envs/rl_offline/bin/python run.py

# ReBRAC 离线 checkpoint 曲线（每 1k）
cd experiments/rl_algorithms/rebrac_offline_curve_expert_mock
SEEDS=0,1 BETAS=0.1,1.0 N_STEPS=5000 EPOCH=1000 \
  ../../../envs/rl_offline/bin/python run.py

# BC 专家策略 + 噪声/延迟
cd experiments/rl_algorithms/bc_noise_delay_mock
DATA_SEEDS=0,1 BC_SEEDS=0,1 EPOCHS=20 ../../../envs/rl_smoke/bin/python run.py

# ReBRAC 专家策略 + 噪声/延迟
cd experiments/rl_algorithms/rebrac_noise_delay_mock
SEEDS=0,1 N_STEPS=2000 ACTOR_BETA=1.0 ../../../envs/rl_offline/bin/python run.py

# 常值传感器偏置：PPO/BC（rl_smoke）+ ReBRAC（rl_offline）
cd experiments/rl_algorithms/sensor_bias_mock
SEEDS=0,1 ../../../envs/rl_smoke/bin/python run_sb3.py
SEEDS=0,1 N_STEPS=2000 ACTOR_BETA=1.0 ../../../envs/rl_offline/bin/python run_offline.py

# bias randomization 训练
cd experiments/rl_algorithms/bias_randomized_ppo_mock
SEEDS=0,1 ../../../envs/rl_smoke/bin/python run.py

# oracle bias-aware observation（12 维）
cd experiments/rl_algorithms/bias_aware_ppo_mock
SEEDS=0,1 ../../../envs/rl_smoke/bin/python run.py

# bias curriculum（clean → 小 bias → 大 bias）
cd experiments/rl_algorithms/bias_curriculum_ppo_mock
SEEDS=0,1 ../../../envs/rl_smoke/bin/python run.py

# SimBa-style critic（只换 critic trunk）
cd experiments/rl_algorithms/simba_critic_ppo_mock
SEEDS=0,1,2 ../../../envs/rl_smoke/bin/python run.py

# VecNormalize 观测归一化（RSNorm 组件）
cd experiments/rl_algorithms/vecnormalize_ppo_mock
SEEDS=0,1,2 ../../../envs/rl_smoke/bin/python run.py

# 分维度归一化（all / speed_only / speed_lathead / nongeom）
cd experiments/rl_algorithms/selective_vecnormalize_ppo_mock
SEEDS=0,1,2 ../../../envs/rl_smoke/bin/python run.py

# 固定尺度缩放（fixed_all / speed_only / geom / nongeom）
cd experiments/rl_algorithms/fixed_scale_ppo_mock
SEEDS=0,1,2 ../../../envs/rl_smoke/bin/python run.py

# reset 均值 bias 校准（K=1/3/10/30）
cd experiments/rl_algorithms/reset_bias_calibration_ppo_mock
SEEDS=0,1,2 ../../../envs/rl_smoke/bin/python run.py

# 起点不居中压力测试 + shrink
cd experiments/rl_algorithms/start_offset_bias_calibration_ppo_mock
SEEDS=0,1,2 ../../../envs/rl_smoke/bin/python run.py

# 已知起点 offset 的校准修复
cd experiments/rl_algorithms/known_offset_bias_calibration_ppo_mock
SEEDS=0,1,2 ../../../envs/rl_smoke/bin/python run.py

# 定位噪声下的 known-offset 校准（σ / K 扫描）
cd experiments/rl_algorithms/localization_noise_bias_calibration_ppo_mock
SEEDS=0,1,2 ../../../envs/rl_smoke/bin/python run.py

# 系统性定位 bias（常值 ε）
cd experiments/rl_algorithms/systematic_localization_bias_calibration_ppo_mock
SEEDS=0,1,2 ../../../envs/rl_smoke/bin/python run.py

# 组合 SimBa critic + 正交初始化 + VecNormalize
cd experiments/rl_algorithms/simba_norm_ppo_mock
SEEDS=0,1,2 ../../../envs/rl_smoke/bin/python run.py

# 组合版消融：去 input LN / residual zero-init
TRUNK=project_norm SEEDS=0 ../../../envs/rl_smoke/bin/python run.py
TRUNK=project_norm ZERO_INIT=1 SEEDS=0 ../../../envs/rl_smoke/bin/python run.py

# 差分观测（13 维）
cd experiments/rl_algorithms/delta_obs_ppo_mock
SEEDS=0,1,2 ../../../envs/rl_smoke/bin/python run.py

# SA-MDP policy KL 平滑（随机 δ）
cd experiments/rl_algorithms/sa_mdp_ppo_mock
SEEDS=0 BETAS=0,1,10,100 ../../../envs/rl_smoke/bin/python run.py
SEEDS=0,1,2 BETAS=10 ../../../envs/rl_smoke/bin/python run.py

# PGD 优化 δ（ATLA-lite）
cd experiments/rl_algorithms/pgd_sa_mdp_ppo_mock
SEEDS=0 BETAS=0.1,1,10 ../../../envs/rl_smoke/bin/python run.py
SEEDS=0,1,2 BETAS=0.1 ../../../envs/rl_smoke/bin/python run.py

# 规则 shield on/off × bias
cd experiments/rl_algorithms/shield_bias_mock
SEEDS=0,1,2 ../../../envs/rl_smoke/bin/python run.py

# shield lateral 阈值收紧
cd experiments/rl_algorithms/shield_bias_threshold_mock
SEEDS=0,1,2 ../../../envs/rl_smoke/bin/python run.py

# one-step CBF steer filter
cd experiments/rl_algorithms/cbf_shield_bias_mock
SEEDS=0,1,2 ../../../envs/rl_smoke/bin/python run.py
HALF=0.8 SEEDS=0 ../../../envs/rl_smoke/bin/python run.py
HALF=0.5 SEEDS=0 ../../../envs/rl_smoke/bin/python run.py

# EnvPool 吞吐对照（独立 venv）
cd experiments/rl_algorithms/envpool_throughput_smoke
../../../envs/rl_envpool312/bin/python run_envpool.py
../../../envs/rl_envpool312/bin/python bench_pendulum_envpool.py
../../../envs/rl_smoke/bin/python run_sb3.py
../../../envs/rl_smoke/bin/python bench_pendulum_sb3.py

# PufferLib 安装尝试（失败，见 install.log）
envs/rl_envpool312/bin/pip download --no-deps --dest /tmp/opencode/pufferlib_dl pufferlib

# reward 设计对照（shaped / simple / simple_mult）
cd experiments/rl_algorithms/reward_design_ppo_mock
SEEDS=0,1,2 ../../../envs/rl_smoke/bin/python run.py

# 收紧乘性软约束（mult_lat / mult_all）
cd experiments/rl_algorithms/reward_design_soft_ppo_mock
SEEDS=0,1,2 ../../../envs/rl_smoke/bin/python run.py

# additive comfort costs（add_lat / add_comfort）
cd experiments/rl_algorithms/reward_design_additive_ppo_mock
SEEDS=0,1,2 ../../../envs/rl_smoke/bin/python run.py

# add_comfort + speed cost（w=0.1/0.2/0.4）
cd experiments/rl_algorithms/reward_design_speed_ppo_mock
SEEDS=0,1,2 ../../../envs/rl_smoke/bin/python run.py

# history-based bias estimation（RMA-lite probe）
cd experiments/rl_algorithms/history_bias_estimation_mock
../../../envs/rl_smoke/bin/python run.py

# RMA-lite drag adaptation（200k；3 seeds）
cd experiments/rl_algorithms/rma_drag_adaptation_mock
NOMINAL_STEPS=200000 ORACLE_STEPS=200000 SEEDS=0,1,2 \
  ../../../envs/rl_smoke/bin/python run.py

# RMA-lite steer gain adaptation（200k；3 seeds；中性/负结果）
cd experiments/rl_algorithms/rma_steer_adaptation_mock
NOMINAL_STEPS=200000 ORACLE_STEPS=200000 SEEDS=0,1,2 \
  ../../../envs/rl_smoke/bin/python run.py

# 参数敏感性矩阵（50k nominal；3 seeds）
cd experiments/rl_algorithms/sensitivity_matrix_mock
SEEDS=0,1,2 ../../../envs/rl_smoke/bin/python run.py
../../../envs/rl_smoke/bin/python diag_brake.py

# brake-required stop 任务（200k；3 seeds）
cd experiments/rl_algorithms/brake_task_mock
TRAIN_STEPS=200000 SEEDS=0,1,2 ../../../envs/rl_smoke/bin/python run.py

# brake-gain RMA（200k；3 seeds；可辨识但不可执行）
cd experiments/rl_algorithms/brake_gain_rma_mock
NOMINAL_STEPS=200000 ORACLE_STEPS=200000 SEEDS=0,1,2 \
  ../../../envs/rl_smoke/bin/python run.py
../../../envs/rl_smoke/bin/python diag_gain_feature.py

# brake actionability（α_brake=.5；200k；3 seeds）
cd experiments/rl_algorithms/brake_actionability_mock
ALPHA_BRAKE=0.5 NOMINAL_STEPS=200000 ORACLE_STEPS=200000 SEEDS=0,1,2 \
  ../../../envs/rl_smoke/bin/python run.py
ALPHA_BRAKE=0.5 ../../../envs/rl_smoke/bin/python diag_gain_feature.py

# brake-required stop task with residual SAC（20k；3 seeds；CPU）
cd experiments/rl_algorithms/brake_task_sac_mock
TRAIN_STEPS=20000 SEEDS=0,1,2 ALPHA=0.25 \
  ../../../envs/rl_smoke/bin/python run.py

# brake-required stop task with residual PPO 20k（α=.15 vs .25；CPU）
cd experiments/rl_algorithms/brake_task_ppo20k_mock
SEEDS=0,1,2 ALPHA=0.15 TRAIN_STEPS=20000 ../../../envs/rl_smoke/bin/python run.py > run_a015.log 2>&1
SEEDS=0,1,2 ALPHA=0.25 TRAIN_STEPS=20000 ../../../envs/rl_smoke/bin/python run.py > run_a025.log 2>&1
SEEDS=3,4 ALPHA=0.25 TRAIN_STEPS=20000 ../../../envs/rl_smoke/bin/python run.py > run_a025_seed34.log 2>&1
SEEDS=0,1,2,3,4 ALPHA=0.25 TRAIN_STEPS=50000 ../../../envs/rl_smoke/bin/python run.py > run_a025_50k.log 2>&1
SEEDS=0,1,2,3,4 ALPHA=0.25 TRAIN_STEPS=100000 ../../../envs/rl_smoke/bin/python run.py > run_a025_100k.log 2>&1

# stop 后固定刹车先验 / 规则基线（CPU）
cd experiments/rl_algorithms/brake_task_brake_prior_mock
MODE=rule ../../../envs/rl_smoke/bin/python run.py > run_rule.log 2>&1
MODE=ppo BIAS=0.25 SEEDS=0,1,2,3,4 TRAIN_STEPS=20000 ../../../envs/rl_smoke/bin/python run.py > run_ppo_b025.log 2>&1
MODE=ppo BIAS=0.50 SEEDS=0,1,2,3,4 TRAIN_STEPS=20000 ../../../envs/rl_smoke/bin/python run.py > run_ppo_b050.log 2>&1

# 距离/物理刹车先验 + 舒适性指标（CPU）
cd experiments/rl_algorithms/brake_task_distance_prior_mock
MODE=rule ../../../envs/rl_smoke/bin/python run.py > run_rule.log 2>&1
MODE=ppo PRIOR=physics TARGET=60 ASSUMED=2.5 SEEDS=0,1,2,3,4 TRAIN_STEPS=20000 ../../../envs/rl_smoke/bin/python run.py > run_ppo_phys60.log 2>&1

# capped physics prior + comfort（CPU）
cd experiments/rl_algorithms/brake_task_capped_prior_mock
MODE=rule ../../../envs/rl_smoke/bin/python run.py > run_rule.log 2>&1
MODE=ppo PRIOR=physics TARGET=60 ASSUMED=2.5 CAP=0.40 SEEDS=0,1,2,3,4 TRAIN_STEPS=20000 ../../../envs/rl_smoke/bin/python run.py > run_ppo_cap040.log 2>&1

# adaptive effective-gain prior + throttle cut（规则 + PPO；CPU）
cd experiments/rl_algorithms/brake_task_adaptive_prior_mock
MODE=rule ../../../envs/rl_smoke/bin/python run.py > run_rule_raw.log 2>&1
MODE=cut ../../../envs/rl_smoke/bin/python run.py > run_cut.log 2>&1
MODE=ppo PRIOR=none CUT=1 SEEDS=0,1,2,3,4 TRAIN_STEPS=20000 ../../../envs/rl_smoke/bin/python run.py > run_ppo_none_cut.log 2>&1
MODE=ppo PRIOR=adaptive CUT=1 INIT_GAIN=4.0 CAP=0.50 SEEDS=0,1,2,3,4 TRAIN_STEPS=20000 ../../../envs/rl_smoke/bin/python run.py > run_ppo_adapt_cut.log 2>&1
MODE=ppo PRIOR=adaptive CUT=1 INIT_GAIN=4.0 CAP=0.50 SEEDS=0,1,2,3,4,5,6,7,8,9 TRAIN_STEPS=20000 ../../../envs/rl_smoke/bin/python run.py > run_ppo_adapt_cut_10seed.log 2>&1
MODE=delay ../../../envs/rl_smoke/bin/python run.py > run_delay.log 2>&1
MODE=ppo PRIOR=adaptive CUT=1 INIT_GAIN=4.0 CAP=0.50 DELAY_MAX=0 EVAL_DELAYS=0,2,5,10 SEEDS=0,1,2,3,4 TRAIN_STEPS=20000 ../../../envs/rl_smoke/bin/python run.py > run_ppo_delay0_eval.log 2>&1
MODE=ppo PRIOR=adaptive CUT=1 INIT_GAIN=4.0 CAP=0.50 DELAY_MAX=10 EVAL_DELAYS=0,2,5,10 SEEDS=0,1,2,3,4 TRAIN_STEPS=20000 ../../../envs/rl_smoke/bin/python run.py > run_ppo_delay10_eval.log 2>&1
MODE=early ../../../envs/rl_smoke/bin/python run.py > run_early.log 2>&1
MODE=ppo PRIOR=adaptive CUT=1 INIT_GAIN=4.0 CAP=0.50 EARLY_MARGIN=6.0 DELAY_MAX=0 EVAL_DELAYS=0,10 SEEDS=0,1,2,3,4 TRAIN_STEPS=20000 ../../../envs/rl_smoke/bin/python run.py > run_ppo_early6.log 2>&1
MODE=ppo PRIOR=adaptive CUT=1 INIT_GAIN=4.0 CAP=0.50 EARLY_MARGIN=6.0 DELAY_MAX=0 EVAL_DELAYS=0,10 SEEDS=0,1,2,3,4,5,6,7,8,9 TRAIN_STEPS=20000 ../../../envs/rl_smoke/bin/python run.py > run_ppo_early6_10seed.log 2>&1
MODE=speed ../../../envs/rl_smoke/bin/python run.py > run_speed.log 2>&1
MODE=speed_cap ../../../envs/rl_smoke/bin/python run.py > run_speed_cap.log 2>&1
MODE=speed_adapt ../../../envs/rl_smoke/bin/python run.py > run_speed_adapt.log 2>&1
MODE=ppo PRIOR=adaptive CUT=1 INIT_GAIN=4.0 CAP=0.70 EARLY_MARGIN=8.0 TARGET_SPEED=8.0 DELAY_MAX=0 EVAL_DELAYS=0,10 SEEDS=0,1,2,3,4 TRAIN_STEPS=20000 ../../../envs/rl_smoke/bin/python run.py > run_ppo_speed8.log 2>&1
MODE=ppo PRIOR=adaptive CUT=1 INIT_GAIN=4.0 CAP=0.75 EARLY_MARGIN=9.0 TARGET_SPEED=8.0 DELAY_MAX=0 EVAL_DELAYS=0,10 SEEDS=0,1,2,3,4 TRAIN_STEPS=20000 ../../../envs/rl_smoke/bin/python run.py > run_ppo_speed8_cap075.log 2>&1
MODE=ppo PRIOR=adaptive CUT=1 INIT_GAIN=4.0 CAP=0.75 EARLY_MARGIN=9.0 TARGET_SPEED=8.0 DELAY_MAX=0 EVAL_DELAYS=0,10 COMFORT_LAMBDA=0.5 COMFORT_THRESHOLD=3.0 SEEDS=0,1,2,3,4 TRAIN_STEPS=20000 ../../../envs/rl_smoke/bin/python run.py > run_ppo_speed8_comfort05.log 2>&1
MODE=ppo PRIOR=adaptive CUT=1 INIT_GAIN=4.0 CAP=0.75 EARLY_MARGIN=9.0 TARGET_SPEED=8.0 DELAY_MAX=0 EVAL_DELAYS=0,10 COMFORT_LAMBDA=2.0 COMFORT_THRESHOLD=3.0 SEEDS=0,1,2,3,4 TRAIN_STEPS=20000 ../../../envs/rl_smoke/bin/python run.py > run_ppo_speed8_comfort20.log 2>&1
MODE=speed8_pareto ../../../envs/rl_smoke/bin/python run.py > run_speed8_pareto.log 2>&1
MODE=ppo PRIOR=adaptive CUT=1 INIT_GAIN=4.0 CAP=0.60 EARLY_MARGIN=12.0 TARGET_SPEED=8.0 DELAY_MAX=0 EVAL_DELAYS=0,10 SEEDS=0,1,2,3,4 TRAIN_STEPS=20000 ../../../envs/rl_smoke/bin/python run.py > run_ppo_speed8_cap060_early12.log 2>&1
MODE=speed_adapt2 ../../../envs/rl_smoke/bin/python run.py > run_speed_adapt2.log 2>&1
MODE=envelope ../../../envs/rl_smoke/bin/python run.py > run_envelope.log 2>&1
MODE=ppo PRIOR=adaptive CUT=1 INIT_GAIN=4.0 CAP=0.60 EARLY_MARGIN=12.0 TARGET_SPEED=8.0 DELAY_MAX=0 EVAL_DELAYS=0,10 SEEDS=0,1,2,3,4,5,6,7,8,9 TRAIN_STEPS=20000 ../../../envs/rl_smoke/bin/python run.py > run_ppo_speed8_cap060_early12_10seed.log 2>&1

# gSDE / 平滑探索 smoke（50k；3 seeds；负结果）
cd experiments/rl_algorithms/sde_ppo_mock
SEEDS=0,1,2 ../../../envs/rl_smoke/bin/python run.py

# SBX (JAX) PPO smoke（CPU；独立 venv）
cd experiments/rl_algorithms/sbx_smoke
JAX_PLATFORMS=cpu CUDA_VISIBLE_DEVICES="" ../../../envs/rl_sbx/bin/python run.py

# RLlib 2.40 PPO CPU smoke（CartPole + Pendulum；独立 venv）
cd experiments/rl_algorithms/smoke_rllib_ppo
CUDA_VISIBLE_DEVICES="" RAY_USAGE_STATS_ENABLED=0 RAY_DISABLE_DASHBOARD=1 \
  OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 ENV=CartPole-v1 BATCH=4000 ITERS=5 \
  ../../../envs/rl_rllib/bin/python run.py
CUDA_VISIBLE_DEVICES="" RAY_USAGE_STATS_ENABLED=0 RAY_DISABLE_DASHBOARD=1 \
  OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 ENV=Pendulum-v1 BATCH=2000 ITERS=5 \
  ../../../envs/rl_rllib/bin/python run.py

# ElegantRL 0.3.6 PPO Pendulum smoke（CPU；独立 venv；旧 Gym API）
cd experiments/rl_algorithms/smoke_elegantrl_ppo_pendulum
CUDA_VISIBLE_DEVICES="" MPLBACKEND=Agg OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 \
  STEPS=8192 HORIZON=1024 ../../../envs/rl_elegant/bin/python run.py

# HRL-lite：高层 target speed + 固定 base（CPU；3 seeds）
cd experiments/rl_algorithms/hrl_highlevel_speed_mock
CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 \
  SEEDS=0,1,2 TOTAL_STEPS=50000 EVAL_EPISODES=20 \
  ../../../envs/rl_smoke/bin/python run.py

# OmniSafe 0.5.0 PPOLag smoke（CPU；SafetyPointGoal1；独立 venv）
cd experiments/rl_algorithms/smoke_omnisafe_ppolag
CUDA_VISIBLE_DEVICES="" MUJOCO_GL=osmesa OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 \
  ../../../envs/rl_omnisafe/bin/omnisafe train --algo PPOLag \
  --env-id SafetyPointGoal1-v0 --total-steps 40000 --device cpu \
  --vector-env-nums 1 --torch-threads 2 \
  --log-dir /tmp/opencode/omnisafe_smoke40

# residual 动作空间 2D vs 3D（50k；3 seeds）
cd experiments/rl_algorithms/action_space_ablation_mock
SEEDS=0,1,2 ../../../envs/rl_smoke/bin/python run.py

# CleanRL SAC/TD3 Pendulum 5k：命令见 smoke_cleanrl_*_pendulum/README.md
# 需要 PYTHONPATH=<cleanrl repo root> 和 --no-cuda

# CORL EDAC loss/ensemble smoke（随机 tensors；d3rlpy 无 EDAC）
cd experiments/rl_algorithms/edac_loss_smoke
../../../envs/rl_smoke/bin/python run.py

# FQL loss smoke（CPU；随机 tensor；非官方 JAX 实现）
cd experiments/rl_algorithms/fql_loss_smoke
../../../envs/rl_smoke/bin/python run.py

# FQL multimodal bandit smoke（CPU；3 seeds；非官方 JAX 实现）
cd experiments/rl_algorithms/fql_multimodal_smoke
CUDA_VISIBLE_DEVICES="" /home/husky/IdeaProjects/ivfc2026_data/envs/rl_research_envs/rl_smoke/bin/python run.py

# FQL normalize_q_loss smoke（CPU；3 seeds；非官方 JAX 实现）
cd experiments/rl_algorithms/fql_qnorm_smoke
CUDA_VISIBLE_DEVICES="" /home/husky/IdeaProjects/ivfc2026_data/envs/rl_research_envs/rl_smoke/bin/python run.py

# DQC loss smoke（CPU；随机 tensor；非官方 JAX 实现）
cd experiments/rl_algorithms/dqc_loss_smoke
CUDA_VISIBLE_DEVICES="" /home/husky/IdeaProjects/ivfc2026_data/envs/rl_research_envs/rl_smoke/bin/python run.py

# IQ-Learn tabular gridworld smoke（CPU；5×5；非官方实现）
cd experiments/rl_algorithms/iqlearn_gridworld_smoke
CUDA_VISIBLE_DEVICES="" /home/husky/IdeaProjects/ivfc2026_data/envs/rl_research_envs/rl_smoke/bin/python run.py

# DSRL latent-noise steering smoke（CPU；3 seeds；非官方实现）
cd experiments/rl_algorithms/dsrl_noise_steer_smoke
CUDA_VISIBLE_DEVICES="" /home/husky/IdeaProjects/ivfc2026_data/envs/rl_research_envs/rl_smoke/bin/python run.py

# HIQL loss smoke（CPU；随机 tensor；非官方 JAX 实现）
cd experiments/rl_algorithms/hiql_loss_smoke
CUDA_VISIBLE_DEVICES="" /home/husky/IdeaProjects/ivfc2026_data/envs/rl_research_envs/rl_smoke/bin/python run.py

# Risk/CVaR critic smoke（CPU；两臂 bandit；非官方 QR-DQN）
cd experiments/rl_algorithms/risk_cvar_bandit_smoke
CUDA_VISIBLE_DEVICES="" /home/husky/IdeaProjects/ivfc2026_data/envs/rl_research_envs/rl_smoke/bin/python run.py

# DPPO loss smoke（CPU；随机 tensor；非官方实现）
cd experiments/rl_algorithms/dppo_loss_smoke
CUDA_VISIBLE_DEVICES="" /home/husky/IdeaProjects/ivfc2026_data/envs/rl_research_envs/rl_smoke/bin/python run.py

# Preference reward model smoke（CPU；合成 pairwise 偏好；非 PbRL 策略训练）
cd experiments/rl_algorithms/preference_reward_model_smoke
CUDA_VISIBLE_DEVICES="" /home/husky/IdeaProjects/ivfc2026_data/envs/rl_research_envs/rl_smoke/bin/python run.py

# Exploration chain smoke（CPU；稀疏 12 状态链；非 RND/ICM）
cd experiments/rl_algorithms/exploration_chain_smoke
CUDA_VISIBLE_DEVICES="" /home/husky/IdeaProjects/ivfc2026_data/envs/rl_research_envs/rl_smoke/bin/python run.py

# MORL Pareto front smoke（CPU；4 动作 2 目标 bandit；非 SOA 实现）
cd experiments/rl_algorithms/morl_pareto_front_smoke
CUDA_VISIBLE_DEVICES="" /home/husky/IdeaProjects/ivfc2026_data/envs/rl_research_envs/rl_smoke/bin/python run.py

# BCO inverse dynamics smoke（CPU；2D point-mass；非官方 BCO/VPT/LAPO）
cd experiments/rl_algorithms/bco_inverse_dynamics_smoke
CUDA_VISIBLE_DEVICES="" /home/husky/IdeaProjects/ivfc2026_data/envs/rl_research_envs/rl_smoke/bin/python run.py

# OPE contextual bandit smoke（CPU；DM/IPS/SNIPS/DR；非顺序 RL OPE benchmark）
cd experiments/rl_algorithms/ope_contextual_bandit_smoke
CUDA_VISIBLE_DEVICES="" /home/husky/IdeaProjects/ivfc2026_data/envs/rl_research_envs/rl_smoke/bin/python run.py

# iLQR double integrator smoke（CPU；2D 软障碍；非 control-limited DDP）
cd experiments/rl_algorithms/ilqr_double_integrator_smoke
CUDA_VISIBLE_DEVICES="" /home/husky/IdeaProjects/ivfc2026_data/envs/rl_research_envs/rl_smoke/bin/python run.py

# rliable-style evaluation smoke（CPU；合成 score matrix；非官方 rliable 代码）
cd experiments/rl_algorithms/rliable_eval_smoke
CUDA_VISIBLE_DEVICES="" /home/husky/IdeaProjects/ivfc2026_data/envs/rl_research_envs/rl_smoke/bin/python run.py

# model-based MPC smoke（MLP dynamics + random shooting）
cd experiments/rl_algorithms/mb_mpc_mock
EVAL_EPISODES=10 ../../../envs/rl_smoke/bin/python run.py

# CEM vs random-shooting MPC
cd experiments/rl_algorithms/mb_mpc_cem_mock
EVAL_EPISODES=10 ../../../envs/rl_smoke/bin/python run.py

# ensemble CEM MPC
cd experiments/rl_algorithms/mb_mpc_ensemble_mock
EVAL_EPISODES=10 ../../../envs/rl_smoke/bin/python run.py

# ensemble dynamics uncertainty calibration（2 seeds；CPU）
cd experiments/rl_algorithms/mb_uncertainty_calibration_mock
CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 \
  ../../../envs/rl_smoke/bin/python run.py
CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 SEED=1 \
  ../../../envs/rl_smoke/bin/python run.py > run_seed1.log 2>&1

# offline cost critic（residual-only vs mixed failure data）
cd experiments/rl_algorithms/offline_cost_critic_mock
CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 \
  ../../../envs/rl_smoke/bin/python run.py
CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 DATA_MODE=mixed \
  ../../../envs/rl_smoke/bin/python run.py > run_mixed.log 2>&1
CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 DATA_MODE=mixed SEED=1 \
  ../../../envs/rl_smoke/bin/python run.py > run_mixed_seed1.log 2>&1

# cost-penalized offline CQL（λ=0/.5/1；负结果）
cd experiments/rl_algorithms/offline_cost_cql_mock
CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 \
  ../../../envs/rl_offline/bin/python run.py

# 一步 model-generated data augmentation + CQL（负/中性结果）
cd experiments/rl_algorithms/model_aug_cql_mock
CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 \
  ../../../envs/rl_offline/bin/python run.py

# Tianshou 2.1 online SAC smoke
cd experiments/rl_algorithms/smoke_tianshou_sac_pendulum
../../../envs/rl_tianshou/bin/python run.py

# Tianshou 2.1 SAC on mock residual
cd experiments/rl_algorithms/smoke_tianshou_sac_mock
../../../envs/rl_tianshou/bin/python run.py

# SB3 SAC 50k best-of-5（每 10k eval 20 episodes）
cd experiments/rl_algorithms/sb3_sac_bestof_mock
SEEDS=0,1,2,3,4 ../../../envs/rl_smoke/bin/python run.py

# PPO α=.15 strong base 5 seeds（50k，20 eval episodes）
cd experiments/rl_algorithms/ppo_strong_5seed_mock
for s in 0 1 2 3 4; do
  SEED=$s ALPHA=0.15 BASE_MODE=strong TAG=ppo_strong_s$s \
    ../../../envs/rl_smoke/bin/python run.py > run_seed$s.log 2>&1
done

# PPO α=.15 同 best-of-5 协议（5 × 10k，每 10k eval 20 ep）
cd experiments/rl_algorithms/ppo_strong_bestof_mock
SEEDS=0,1,2,3,4 ALPHA=0.15 BASE_MODE=strong \
  ../../../envs/rl_smoke/bin/python run.py

# weak base 统一协议（PPO α=.25；SAC 用 BASE_MODE=weak）
cd experiments/rl_algorithms/weak_base_unified_mock
for s in 0 1 2 3 4; do
  SEED=$s ALPHA=0.25 BASE_MODE=weak TAG=ppo_weak_s$s \
    ../../../envs/rl_smoke/bin/python run_ppo.py > ppo_seed$s.log 2>&1
done
SEEDS=0,1,2,3,4 ALPHA=0.25 BASE_MODE=weak \
  ../../../envs/rl_smoke/bin/python ../sb3_sac_bestof_mock/run.py > sac_weak.log 2>&1

# weak PPO 同 best-of-5 协议（公平对照 SAC best-of-5）
SEEDS=0,1,2,3,4 ALPHA=0.25 BASE_MODE=weak \
  ../../../envs/rl_smoke/bin/python ../ppo_strong_bestof_mock/run.py > ppo_bestof.log 2>&1

# offline Cal-QL -> online fine-tuning（base+噪声数据）
cd experiments/rl_algorithms/offline_to_online_calql_mock
SEEDS=0 ../../../envs/rl_offline/bin/python run.py

# 同一目录：strong PPO 专家数据收集（用 rl_smoke）
SEEDS=0,1 ../../../envs/rl_smoke/bin/python collect_expert.py

# 专家数据离线→在线（用 rl_offline；跳过 scratch 对照）
SEEDS=0,1 DATA_MODE=expert RUN_SCRATCH=0 ../../../envs/rl_offline/bin/python run.py

# imitation BC on expert data（用 rl_smoke；先装 imitation --no-deps）
cd experiments/rl_algorithms/smoke_imitation_bc_mock
DATA_SEEDS=0,1 BC_SEEDS=0,1,2 EPOCHS=20 ../../../envs/rl_smoke/bin/python run.py

# PPO 专家 + 手工 DAgger（3 轮）
cd experiments/rl_algorithms/dagger_ppo_mock
SEEDS=0,1 ROUNDS=3 INITIAL_EPISODES=10 ROUND_EPISODES=10 BC_EPOCHS=20 EXPLORE_NOISE=0.1 \
  ../../../envs/rl_smoke/bin/python run.py

# mock IVFC 环境
cd experiments/rl_algorithms/mock_ivfc_env
../../../envs/rl_smoke/bin/python test_env.py
../../../envs/rl_smoke/bin/python smoke_sb3_sac.py

# Tianshou 2.1 PPO
cd experiments/rl_algorithms/smoke_tianshou_ppo_cartpole
../../../envs/rl_tianshou/bin/python run.py

# Lagrangian PPO mock
cd experiments/rl_algorithms/lagrangian_ppo_mock
../../../envs/rl_smoke/bin/python run.py
TOTAL_STEPS=100000 ../../../envs/rl_smoke/bin/python run.py

# 双 critic PPO mock（3 seeds）
cd experiments/rl_algorithms/cost_critic_ppo_mock
SEEDS=0,1,2 ../../../envs/rl_smoke/bin/python run.py

# TorchRL PPO
cd experiments/rl_algorithms/smoke_torchrl_ppo_pendulum
../../../envs/rl_torchrl/bin/python run.py
TOTAL_FRAMES=102400 ../../../envs/rl_torchrl/bin/python run.py
```

## 4. 失败/不兼容记录

| 日期 | 问题 | 原因 | 处理 |
|---|---|---|---|
| 2026-12-11 | `pip install torch==2.4.1 --index-url .../cpu` 失败 | CPU index 缺 `flit_core`，pip 只用单 index 解析 build deps | 加 `--extra-index-url` 清华源 |
| 2026-12-11 | 首次 clone 卡住 | 全局 git 把 GitHub 重写到 `ghproxy.com`，代理不可用 | `GIT_CONFIG_GLOBAL=/dev/null` 绕过；不改全局配置 |
| 2026-12-11 | 安装 SB3 2.9.2 时 torch 被升到 2.14.1+cu130 | SB3 2.9.2 要求 torch>=2.8，pip 选了最新 CUDA 轮子 | 固定 `torch==2.8.0+cpu`，卸载未用 CUDA 包；venv 从 5.7G 降到 ~978M |
| 2026-12-11 | d3rlpy `len(dataset)` / `dataset.transitions` 报错 | 2.8.1 的 `MDPDataset` 用 `transition_count` / `episodes`，没有 `__len__` | 改用 `transition_count` |
| 2026-12-11 | d3rlpy 把 Pendulum 动作推断成 DISCRETE | `actions` 形状 `(N,1)` 且未显式指定 action_space | 构造 `MDPDataset(..., action_space=ActionSpace.CONTINUOUS, action_size=1)` |
| 2026-12-11 | Tianshou `test_in_training=True` 报错 | 2.1 要求同时设置 `test_collector` 和 `stop_fn` | 加 `stop_fn=lambda r: r >= 195` |
| 2026-12-11 | Tianshou 2.1 需要 Python 3.11+ | 当前 smoke venv 是 3.10 | 用 Python 3.12 新建 `envs/rl_tianshou` |
| 2026-12-11 | Lagrangian PPO mock 不稳定 | λ 棘轮 + fixed λ 过强 + 无 cost critic | 记为负结果；下一步双头 cost critic + λ warmup/上限 |
| 2026-12-11 | 双 critic PPO 约束未稳定达标 | `A_r`/`A_c` 未分别归一化；λ≈0.27 偏小；cost 阈值贴在目标速度附近 | 下一步分别归一化、扫 λ/budget、用稀疏碰撞/出界 cost |
| 2026-12-11 | TorchRL 0.15 装不上 | 0.15 要求 torch>=2.11.0a0，当前 CPU torch 2.8 | 固定 torchrl 0.14.1（torch>=2.1） |
| 2026-12-11 | TorchRL `ClipPPOLoss` 报 `KeyError: action_log_prob` | `ProbabilisticActor` 默认不写 log_prob | 加 `return_log_prob=True, log_prob_key="action_log_prob"` |
| 2026-12-11 | TorchRL PPO 100k 仍接近随机 | 配置未调/PPOTrainer experimental；不能据此评价框架 | 记录为“链路 smoke”，不作为算法结论 |
| 2026-12-11 | AWAC actor_loss 达 3e4（随机数据） | 默认 lam=1.0 + 随机数据 + 1k 更新；可能 advantage 权重过大 | 正式实验加权重裁剪/学习率扫描；先记为待查 |
| 2026-12-11 | DecisionTransformer `algo.predict(obs)` 报 `ndarray.length` | DT 的 `predict` 需要 `TransformerInput` 序列，不是单帧 ndarray | 用 `algo.as_stateful_wrapper(target_return=...)` 单步推理 |
| 2026-12-11 | DecisionTransformer `fit()` 返回 None | 2.8.1 的 DT 不返回 history | 不迭代 metrics；看 logger 输出 |
| 2026-12-11 | OmniStyle PPOLag 只压 speed cost，lateral cost 上升 | 只约束一个 cost；λ 过大时过度保守 | 加 collision/off-road 多 cost；扫 λ/budget；试 PID-Lag |
| 2026-12-11 | 多 cost PPOLag 过度保守崩溃 | 两个 λ 同时积分、预算过紧、cost 尺度未归一 | 先做单 cost 前沿/课程，再逐加 cost；分别归一化 A_c；试 PID-Lag |
| 2026-12-11 | 课程式 dual-cost 仍崩 | 50k 后才开 lateral，λ1 仍升到 1.6–2.4；预算/尺度未改 | 拉长单 cost 阶段 + 降 lateral 权重/eta；分别归一化 A_c |
| 2026-12-11 | CrossQ 不接受 TQC 的 `tau` 参数 | 两个算法 kwargs 不同 | 按算法分别构造 kwargs |
| 2026-12-11 | 未装 tensorboard 时 SB3 报错 | `tensorboard_log` 非空会 import TB | smoke 里不传 tensorboard_log |
| 2026-12-11 | CrossQ 10k 步耗时 240 s | batch norm/更新模式更重 | 正式实验单独算预算；10k 不能评价算法 |
| 2026-12-11 | Residual SAC strong α=0.1 反而变差 | 修正幅度太小/噪声；base 已到终点，天花板低 | 加 residual 惩罚/alpha schedule；weak base 上验证补救 |
| 2026-12-11 | Tianshou 手工 ReplayBuffer.add 报 n-step shape 错误 | 单步 Batch 的 n-step 索引不合法 | 用 Collector 采数据进 VectorReplayBuffer |
| 2026-12-11 | Tianshou collect 报 obs/info None | 未 reset | `reset_before_collect=True` |
| 2026-12-11 | Tianshou TD3BC action scaling 警告 | `max_action=2.0` + 默认 bound 不适合无界 actor | 正式实验用 `unbounded=True` 或关 scaling/bound |
| 2026-12-11 | Tianshou TD3BC actor warning | `max_action=2.0` + 默认 action scaling/bound 不适合无界 actor | 正式实验用 `unbounded=True` 或关 scaling/bound |
| 2026-12-11 | MaskablePPO token 策略塌缩 | mask 生效但 reward/token 映射只奖励前进，left/right/stop 不用 | 重新设计 token 奖励/语义；不要只看非法动作=0 |
| 2026-12-11 | DAgger mock 无提升 | 初始 expert 策略简单、BC loss 3e-4；学生很快到终点，分布差异小 | 换更弱初始数据/学生、看速度/舒适度，不只看 reward |
| 2026-12-11 | BC+residual SAC 无提升 | BC base 动作窄/确定，alpha=.25 residual 可能破坏细节；单 seed | 扫 alpha、加 residual 惩罚、试 residual PPO |
| 2026-12-11 | BC+residual PPO 更差 | residual 随机初始化，训练初期就推离 BC base；无 KL/行为正则 | 零初始化 residual 头 + alpha warmup + KL/惩罚 |
| 2026-12-11 | 零初始化 residual SAC 仍崩 | 零初始化只保证 t=0；SAC 均值仍漂移，无 KL/惩罚 | 加 KL/BC 正则/幅度惩罚/早停；不要只零初始化 |
| 2026-12-11 | penalty residual 评估口径 | wrapper reward 含 residual 惩罚，不能和 BC/expert 比 | 训练后改用 raw env 评估（81.2） |
| 2026-12-11 | penalty residual 参数不是越大约好 | α=.05 无提升（74.7），α=.2 77.6，penalty=.1 73.5；只有 α=.1/pen=.02–.05 有效 | 先小范围扫 α，penalty 保持 .05；扩 seed |
| 2026-12-11 | residual 平滑惩罚负结果 | γ=.02/.05/.10 都低于 L2-only；γ=.1 3 seeds 74.7±3.2 vs 81.7；env 已有动作速率惩罚 | 默认关闭平滑；改测物理动作 jerk/更小 γ；推理端 EMA 也已测负 |
| 2026-12-11 | 推理端 residual EMA 负结果 | κ 越小 reward 越低，res_abs/res_diff/act_diff 反而升高；训练/推理不一致 + 反馈滞后 | 不要训练后套 EMA；改为训练时滤波或物理 jerk 惩罚 |
| 2026-12-11 | filter-aware 训练仍负结果 | 滤波滞后 + 20k 步不足；κ=.5 seed 方差大（82.6/75.7/76.8）；comfort 未改善 | 延长训练/物理 jerk/更多 seed；不要只看 seed0 |
| 2026-12-11 | 物理 jerk 惩罚不稳健 | γ=.05 seed0 83.1，但 seed1/2 79.3/80.7；3-seed 81.0±1.9 < 81.7；env 已有速率惩罚 | 不要只看 seed0；试更小 γ 或把 jerk 作 cost/约束 |
| 2026-12-11 | 合成 r16 离线 5k 反而退化 | 只 1,180 条合成样本、动作退化、无验证集/早停；IQL 2k .00038→5k .357 | 加早停/按 case 验证；真实数据到位后再判断 |
| 2026-12-11 | 合成 r16 5k：IQL/TD3+BC 漂移，CQL/Cal-QL 稳定 | actor 漂移；CQL/Cal-QL 保守项更稳但慢 4–5×；仍单 seed/合成 | val checkpoint/早停；多 seed；真实数据前不选算法 |
| 2026-12-11 | action MSE 低 ≠ Q 可重排 | IQL Q 对专家/扰动 pair_acc .516、margin 0；CQL .902/.785 但 top1 .555 | 单独评估 Q 排序；真实候选/校准/多 seed；不要只看 actor loss |
| 2026-12-11 | 固定 5k 步不是最佳 | IQL 3k .00009 vs 5k .382；TD3+BC 2k .014 vs 5k .331；Cal-QL 4k .00037 vs 5k .00104 | 每 1k 评估 val，按 checkpoint/early stop 选模型 |
| 2026-12-11 | Tianshou BCQ 没有 `compute_action` | `BCQ` algorithm 层无此方法；第一次预测报 AttributeError | 用 `algorithm.policy.compute_action(obs)`；仅链路 smoke |
| 2026-12-11 | Tianshou DiscreteCritic 参数错误 | `DiscreteCritic` 不接收 `action_shape`，第一次报 TypeError | 用 `last_size=动作数`；DiscreteCRR/BCQ 已跑通 |
| 2026-12-11 | chunk head first-action 精度下降 | 玩具 MLP 把容量分给 10 步；无 temporal ensembling/first-action loss | 加 first-action loss/ensembling；真实数据再比较 |
| 2026-12-12 | first-action loss 仍追不平 per-step | λ=5 把 chunk first 从 .000944 降到 .000763，但 per-step .000463；λ 更大无改善 | 需要 temporal ensembling/Transformer/CVAE，不是简单加权 |
| 2026-12-12 | chunk 变体没有超过 per-step | per-step .000204；receding .000239 但方差大；ensemble .000246 更稳；open-loop .000367 最差 | 若用 chunk，选 receding+ensembling；但不要宣称替代 per-step |
| 2026-12-12 | CRR 2k 严重未收敛 | val MSE .7345；5k 才 .00434；短训练不可用 | 至少 5k/早停；多 seed；扫 beta/n_action_samples |
| 2026-12-12 | residual L2 penalty 不降低物理动作抖动 | β=.01 中性；β=.05/.1 伤 reward；`act_diff` 仍 ~.011 | 不要把 residual 平滑当动作平滑；改物理 jerk/速率限制 |
| 2026-12-12 | executed jerk penalty 也无 comfort 收益 | γ=.01/.05/.1 mean 91.9/92.3/92.4 vs 92.1；`act_diff` 仍 ~.011；env 已有速率惩罚 | 不做 reward penalty；用硬速率限制或 jerk-as-cost |
| 2026-12-12 | 更紧硬速率限制不降 jerk | medium/tight reward 90.9/88.8 vs 92.1；`act_diff` 仍 ~.011；base eval 也下降 | 硬限制只作安全闸，不假设 comfort 收益；真实闭环实测 |
| 2026-12-12 | shield 在 mock 上几乎不触发 | strong PPO 已安全；intervention 5.5% 全是 mutex，speed/lateral/hard 0；on/off 指标相同 | 用 weak/dangerous 策略或真实风险场景回放，不能把零违规当安全证据 |
| 2026-12-12 | random 策略上 shield 降 off-road 但 reward 更差 | random 100% 干预，reward -221.7→-386.7、progress 不升、off-road 17→1 | shield 不是免费午餐；必须同时看 reward/progress/arrival/off-road |
| 2026-12-12 | shield 可能变成隐形控制器 | weak PPO α=.5 上 shield 提升 reward（64.2/53.4→72.7/72.3），但 intervention 33.7/55.5%、几乎全是 speed/mutex；无 off-road 差异 | 区分“安全救场”和“限速 shaping”；记录 intervention reason/动作差 |
| 2026-12-12 | skrl 2.x API 断代 | `PPO_DEFAULT_CONFIG` 不存在；要 `PPO_CFG`；`compute(inputs, role)` 不是 `compute(states, role)` | 按 2.1.2 文档写模型；旧示例不要直接抄 |
| 2026-12-12 | skrl Gymnasium wrapper 不能 reset(seed=) | `GymnasiumWrapper.reset()` 只接受 self；传 seed 报 TypeError | 固定评估种子设 `env._seed`；正式实验自包 eval env |
| 2026-12-12 | skrl 50k Pendulum 高方差 | skrl 3 seeds -433.9±169.2，SB3 -358.8±161.7；单 seed 可能误判 | 只当链路 smoke；要比较算法至少 5–10 seeds/更长训练 |
| 2026-12-12 | 噪声/延迟增强没有收益 | clean 训练 noise 2.0 85.4 / delay 3 88.7；aug 训练 clean 91.9，所有条件低 0.2–1.0 | 先测真实噪声/延迟分布；50k 步内先 clean baseline，不要盲目 DR |
| 2026-12-12 | 噪声/延迟下任务仍全到终点 | 所有条件 arrivals 20/20、off-road 0；退化只在 reward/comfort | mock 太简单；真实 CARLA 要另看 collision/红灯/行人/TTC，不能只看 reward |
| 2026-12-12 | 训练时加动作延迟没有收益 | 3 seeds：clean 92.9/92.4/91.2/88.7；delay2 训练 91.7/91.3/90.5/88.5；delay3 训练 89.4/89.6/89.4/87.6 | 不要默认 delay-aware 训练会提升；先测真实延迟，再考虑显式 delay state/real-time RL |
| 2026-12-12 | 显式 queue 只对高延迟有一点帮助 | queue delay3 91.0/91.0/90.6/89.0，比 no-queue delay3 好 +1.2~1.6，但 eval0–2 仍低于 clean；queue delay2 基本无提升 | 真实延迟 >2 且 clean 明显退化再试；不要期望 queue 是免费提升 |
| 2026-12-12 | ReBRAC 默认 actor_beta 在小数据上塌缩 | β=.001 在 944 transitions 上 val .37–.92；β=.1/1.0 才到 .0003 量级 | 小数据必须扫 actor_beta/早停；不要直接用默认 |
| 2026-12-12 | ReBRAC 2k vs 5k 因 seed/β 而异 | β=.1 seed0 2k .00026、5k .01285；β=1.0 2k .00029/.00077、5k .00144/.00026 | 每 1k 验证/早停；固定 5k 不可靠 |
| 2026-12-12 | ReBRAC 固定 5k 不是最佳 | β=1.0 best mean 2.5k .000249/4k .000305，5k .000851；β=.1 best mean 3.5k .002031，5k .012091 | 每 500–1000 步评估 checkpoint；保存 best，而不是最后一个 |
| 2026-12-12 | ReBRAC 专家 mock 离线→在线反而略降 | offline 93.5；online 5k 93.2（-0.3）；BC 93.3、Cal-QL 92.9、PPO 93.6 | 专家数据已接近最优时，不要默认 online fine-tune 会涨；先扫 online 步数/学习率 |
| 2026-12-12 | ReBRAC 0.1 beta 在专家 mock 未测 | 本轮 expert mock 只用 β=1.0；r16-like 上 β=.1 波动大 | 真实 r16/专家数据仍要扫 β；不要用单点 |
| 2026-12-12 | ReBRAC online 1k 中性、2k+ 无收益 | offline 93.5；online 1k 93.5、2k 93.3、5k 93.15；seed 间小幅波动 | 优先保留离线策略；若必须 online，只做 1k 小步验证，不要固定 5k |
| 2026-12-12 | ReBRAC 离线 5k 也不是最佳 | β=.1 1k/2k 93.65/93.5，5k 92.75；β=1.0 1k 93.5、5k 93.4；seed1 在 β=.1 下下降明显 | 每 1k 验证并保存 best checkpoint；β=1.0 更稳 |
| 2026-12-12 | BC 没有比 PPO 更脆 | BC clean 93.05；noise 2.0 85.45；delay 3 88.73，与 PPO 92.9/85.4/88.7 几乎重合 | mock 未改变任务分布；真实 CARLA 仍需测；BC 可作鲁棒 baseline |
| 2026-12-12 | ReBRAC 也没有比 BC/PPO 更脆 | ReBRAC clean 93.15；noise 2.0 85.45；delay 3 89.0，略高但基本重合 | mock 未改变任务分布；真实 CARLA 仍需测；三种策略可同表评估 |
| 2026-12-12 | 常值传感器偏置比零均值噪声更危险 | lateral ±0.5 约 -15.5 reward；noise 2.0 只 -7.5；PPO/BC/ReBRAC 几乎同样敏感 | 先测真实标定偏置；做 bias-aware observation/校准层，不要只做噪声增强 |
| 2026-12-12 | 简单 bias randomization 负结果 | clean 90.65（clean PPO 93.2）；lat+0.5 75.25（77.65）；head+0.1 85.25（87.8）；仅 lat-0.5 略好 | 不要用随机化代替校准；试显式 bias 估计/状态 |
| 2026-12-12 | oracle bias 特征也不够 | clean 87.1；lat+0.5 79.85 但 seed 75.4/84.3；lat-0.5 74.65；head-0.1 83.25；seed 方差大 | 需要 bias curriculum/估计误差建模；不要只加观测 |
| 2026-12-12 | bias curriculum 只部分改善 | 正 lat/head bias 更好（lat+0.5 79.95、head+0.1 89.55），但 clean 89.3、lat-0.5 74.8、head-0.1 84.85；seed 方差大 | 需要对称课程/更多 seed/校准层；不要只看正 bias |
| 2026-12-12 | 简化 SimBa critic 没有提升 | clean 90.6 vs 92.9；noise 84.43 vs 85.4；delay 86.97 vs 88.7；seed2 clean 87.2 | 不是完整 SimBa；需 RSNorm/正交初始化/调参后再试，不要直接换主栈 |
| 2026-12-12 | VecNormalize 提升 clean 但伤鲁棒性 | clean 94.03（92.9）、delay 87.77（88.7）、lat+0.5 78.57（77.65），但 noise 2.0 78.63（85.4）、head+0.1 80.07（87.8） | 不要全维归一化；先只归一化速度/位置，或试 test-time 更新；clean 收益不能外推
| 2026-12-12 | 分维度归一化没有免费收益 | speed_only 92.77/84.80/89.00/77.07/87.23 与 baseline 持平；speed_lathead clean 93.30、delay 91.67 但 head 82.17；nongeom delay 64.43、25/60 off-road | clean 收益与几何 running norm 绑定、bias 退化同源；不要归一化 prev_action/progress；试固定尺度缩放/bias 校准 |
| 2026-12-13 | 固定缩放也没有免费收益 | fixed_speed_only 92.73/85.20/87.67/77.27/87.37 ≈baseline；fixed_geom seed0 93.1 但 3-seed 91.73；fixed_all delay 68.53、3/60 off-road | 单 seed 会误导；固定缩放未能同时保 clean/bias；停止扫归一化，转显式 bias 估计/校准 |
| 2026-12-13 | reset 均值校准有效但依赖起点零均值 | oracle 全恢复 92.93；reset3 92.07、reset30 92.40；lat+0.5 77.67→92+、both 70.90→92+；clean reset10 掉到 91.77 | 若起点稳定在车道中心，收集 10–30 次 reset 校准；起点系统性偏移/时变 bias 会失效，需冗余参考 |
| 2026-12-13 | 起点偏移会让 reset 校准过减/欠减 | +0.5 时完整校准 79.53（no_calib 76.53），shrink0.5 90.77；-0.5 时完整校准 75.13 < no_calib 77.63；head -0.1 84.63 < 87.10 | 先统计真实起步分布；不确定时用 shrink 0.5–0.8 并保留 no_calib；最好用独立定位/IMU/里程计 |
| 2026-12-13 | 已知起点 offset 能修复校准 | reset10_known 全场景 89.9–91.8，unknown 负偏移 75.1–85.3；both 负偏移 70.60→91.23 | 若起点 pose 可定位，先减 offset 再估 bias；定位误差需计入；否则用 shrink/独立传感器 |
| 2026-12-13 | 定位噪声下 K=10 比 K=3 稳 | K10 σ.1 mean/worst 90.48/89.43，σ.2 88.44/84.90；K3 σ.1 89.40/84.87，σ.2 87.66/83.50 | 定位 σ 目标 ≲0.1；有噪声至少 K=10；系统性定位 bias 另测 |
| 2026-12-13 | 系统性定位 bias 不会被平均掉 | lat ε 0.1/0.2/0.5 → 88.20/85.07/75.08；head ε 0.05/0.1 → 90.27/87.20；both (.2,.05)/(.5,.1) → 81.72/68.22 | 定位常值 bias 需单独估计；lat ε≲0.05、head ε≲0.02–0.05；保留 no_calib 兜底 |
| 2026-12-13 | SimBa+ortho+VecNorm 组合反而更差 | clean 78.27、noise 76.97、delay 77.70、lat 69.33、head 61.83；单 SimBa 90.6、单 VecNorm 94.03 | 组件不是加法；先做 input LayerNorm/残差缩放/zero-init 消融和 value loss 诊断，不要直接拼 |
| 2026-12-13 | SimBa 组合消融也没修好 | project_norm clean 80.0/head 72.9；+zero-init clean 75.1/head 62.4；current 74.4 | 不是 input LN/初始化单独造成；暂停 SimBa 组合，回到 PPO α=.15 + shield |
| 2026-12-13 | 差分观测不能补偿常值 bias | clean 91.77、noise 84.13、delay 88.10、lat 75.73、head 85.90、both 69.00，全部略低 0.6–1.9 | bias 在观测/控制器层校准，不要只改策略输入；residual ±0.15 权限不足 |
| 2026-12-13 | 随机 δ 的 SA-MDP 平滑不够 | β=10 3 seeds clean 92.83、lat 77.40、head 87.57、both 70.60，基本 neutral/略差；β=1 明显更差 | 需 learned adversary/PGD 优化 δ（ATLA 方向），或回到工程校准 + shield；随机扰动不是 worst-case |
| 2026-12-13 | PGD δ 也没有改善 | β=0.1 3 seeds clean 92.87、lat 77.37、head 87.53、both 70.60；与随机 δ 几乎一样 | 瓶颈是 base controller 仍用带 bias 绝对观测，不是 δ 采样；停止只改策略正则 |
| 2026-12-13 | 规则 shield 不是 bias 缓解手段 | shield on/off 完全一致：clean 92.93、lat 77.67、head 87.83、both 70.90；仅 mutex 触发，且 env 本就会做 | 要先去偏观测/状态估计；不能把 intervention rate 当安全收益 |
| 2026-12-13 | 收紧 shield 阈值也不能修 bias | standard/mid 与 off 一致；tight lat 76.6/both 70.6；very_tight lat 64.2/both 26.4、both 55/60 到终点 | 阈值基于带 bias lateral，越紧越过纠；bias-aware shield 必须先去偏 |
| 2026-12-13 | one-step CBF 不修 bias | half=1.5 全模式一致、无触发；half=0.5 大量 cbf_brake，lat -39.9（15/20）、both -93.2（13/20）、oracle both -241.4（2/20） | CBF 只保边界；过紧/模型不匹配会过刹车；需 QP、debiased 状态、联合 throttle/steer |
| 2026-12-13 | EnvPool 吞吐高，但轻量任务 env 越多越慢 | CartPole 16 envs 23.6k vs Dummy 11.2k vs Subproc 3.65k steps/s；Pendulum 8/16/32 EnvPool 38.1k/26.2k/14.9k vs Dummy 10.9k/5.67k/2.92k | 适合重环境/多实例；mock/CARLA 单实例不换栈；不能外推 CARLA |
| 2026-12-13 | EnvPool wheel 版本坑 | Python 3.10 只有 0.8.4；1.2.9 需 3.11/3.12 | 用独立 `envs/rl_envpool312`；step 返回 5-tuple，需 wrapper |
| 2026-12-13 | PufferLib 安装失败（网络/构建） | `pip download --no-deps pufferlib` 在 build wheel 阶段 `RemoteDisconnected`；未安装 | 可重试/指定 2.0.6/源码安装；当前不优先，IVFC 不含原生 Puffer 环境 |
| 2026-12-13 | 简单 progress reward 完成任务但控制变差 | shaped vs simple：arrival 60/60 都、off-road 0；simple 速度 6.65 vs 5.87、\|lat\| 0.129 vs 0.044、\|steer\| 0.028 vs 0.014 | CaRL 式简单 reward 需把 lateral/steer/comfort 纳入软约束；mult 阈值 1.0 未触发，需降到 0.3–0.5 |
| 2026-12-13 | 乘性软约束不保居中 | 收紧后 mult_lat \|lat\| 0.165、mult_all 0.351，均差于 simple 0.129、shaped 0.044；速度仍 ~6.65 | 用 additive cost（lateral/steer/jerk）或 Lagrangian；不要继续调乘性阈值 |
| 2026-12-13 | additive comfort cost 有效 | add_lat \|lat\| 0.065、add_comfort 0.054，接近 shaped 0.044；steer 0.016/0.018 vs shaped 0.014；速度 6.66 | 简单 progress + additive lateral/steer/Δsteer 是可行配方；再加 speed/accel/jerk cost |
| 2026-12-13 | speed cost w=0.2 最平衡 | 速度 6.66→5.88，lat 0.054、steer 0.014 不变；w=0.1 速度 6.25/reward 更低，w=0.4 无额外降速 | 推荐 reward：progress -0.2\|lat\| -0.05\|steer\| -0.05\|Δsteer\| -0.2\|speed-6\| + terminal；再扫 0.15/0.25 |
| 2026-12-13 | history 估计能学 heading，学不了 lateral bias | 20 步 MLP：heading MAE 0.0006（first_obs 0.0238），lateral 0.1341（first_obs 0.1415、shrink 0.1218）；闭环 history 82.2/60.2/81.9/72.6，lat+0.5 15/20 off-road；history_head≈first | lateral bias 与初始横向误差混叠，ego 历史不可辨识；RMA 只适合动力学参数；bias 用 reset/外部参考（车道线/地图/GNSS） |
| 2026-12-13 | RMA 50k oracle 是假负结果 | 50k oracle：0.05/0.15/0.35 reward 51.2/68.7/79.4（nominal 74.5/93.5/50.9）；200k oracle：76.9/93.1/81.5，history≈oracle | RMA 条件化样本饥饿；报告训练步数，至少 200k 或并行 env；不要用 50k 单 seed 否定 |
| 2026-12-13 | 可辨识 ≠ 值得适应（steer gain） | gain 0.6–1.4：history MAE 0.0341±0.0032（nominal 0.1898），但 200k 闭环仅 +0.1–0.4、逐 seed 不一致；60/60 arrival、0 off-road | 先做参数敏感性矩阵（±30%），只对掉得多的参数做 RMA；drag 高值掉 40+，steer gain 几乎不掉 |
| 2026-12-13 | 只看到达率会漏掉严重退化 | combo_worst reward -7.3±0.4、speed 3.95，但 60/60 arrival、0 off-road；max_accel 1.5 drop 36.6、drag .30 drop 31.5；decel 0（brake=0）、steer .70 drop 0.4 | 评测必须加 reward/speed/time/comfort；先做敏感性矩阵；brake 需 brake-required 场景 |
| 2026-12-13 | max_decel 零影响是任务依赖 | speed-tracking：2.5–7.5 全 0（策略 brake=0）；brake-required stop：2.5/3.5 0/20、≥5 20/20；base 0/20；0.3 全停 pilot 0/20 | 分场景评测；brake gain 放进 stop/急刹场景；全停需更长 stop zone/更大 residual/更多训练 |
| 2026-12-14 | SAC 在 brake stop 上更样本高效 | SAC α=.25 20k × 3 seeds：所有 gain 2.5–7.5 **60/60 success**、stop 63.8/61.3/58.9/57.4/56.6、brake_mean .085→.048；PPO α=.15 200k 低 gain 0/60 | 预算/α 未对齐，不能直接排序；需同 20k/α=.25 PPO 对照；0.75 是 rolling stop，不是全停 |
| 2026-12-14 | PPO 的 seed 双峰是预算/先验问题 | PPO α=.25 20k/50k/100k：200/380/500；100k 时 seed4 也恢复。加 stop 后固定 brake bias .25/.50，PPO 20k 直接 500/500（含 seed4）；固定规则 bias .5 单独也全 gain 20/20，bias .25 仅 2.5 失败 | 不要用 50k 的 380/500 当收敛上限；纯 PPO 无先验约需 100k。stop 任务优先规则/刹车先验 + residual 或 SAC 20k；先验触发要用 target=0/停止线/前车，而不是 progress；需补 jerk/comfort |
| 2026-12-14 | 距离先验“停得准 ≠ 停得舒服” | physics t58/60/62 assumed 2.5 都 100/100，stop 误差 <0.3 m；但 max decel 3.07–7.35、mean \|Δbrake\| .031，高于 fixed .5 的 2.20–4.69/.0048；physics assumed 5.0 全 0/100；PPO+physics 20k 500/500，但高 gain max decel 6.37 | 先验不是免费舒适性；加 peak decel/jerk/stop-window cost，保守 decel 估计 + brake cap；固定 .5 简单基线仍强；不要只看 success/stop 距离 |
| 2026-12-14 | brake cap 能降峰值减速度，但 cap 过低会欠刹 | physics t60 cap .30 在 2.5 80/100；cap .35/.40/.50 100/100；cap .40 max decel 1.95–3.94、stop 59.5–63.0；PPO+cap .40 500/500、max decel 1.83–3.90（mean 1.86–3.84）、reward -13.9..9.2；uncapped PPO max decel 6.37 | cap .40 是成功率/舒适性折中；cap=.35 低 gain stop 64.0 余量仅 1 m；cap 是命令上限不是 decel 约束；需自适应 cap + comfort cost，不能只看 success |
| 2026-12-14 | stop intent 不切 throttle，true-gain oracle 也会欠刹 | 不切 throttle：oracle_raw 仅 2.5 成功，adaptive g_hat 1.77–2.89；切 throttle 后 oracle 100/100、max decel 2.19–2.22、stop 60.1–61.4，adaptive g_hat 2.70–8.47 | 低速 base throttle（speed<1.8 时 >0）会压过小 brake，env 互斥把 brake 清零；stop intent 必须先 throttle=0/brake priority；不要只调 gain/cap |
| 2026-12-14 | cut 单独不够，prior+cut 才 500/500 | PPO 20k：no cut/no prior 200/500；cut/no prior 380/500（2.5 0/100）；cut/adaptive 500/500、max decel 1.78–3.13；no-cut cap .40 500/500、max decel 1.83–3.90 | cut 修低速互斥/低 gain 仍需 prior；cut+adaptive 更温和但 reward 更低；仍需 10 seeds、comfort cost、CARLA |
| 2026-12-14 | stop 触发延迟预算约 0.5 s | 规则 fixed .5 / adaptive+cut：延迟 0/2/5 步都 100/100；10 步仅高 gain 成功（整体 60/100）；15 步 adaptive 7/100、fixed 20/100；20 步 0/100 | 低 gain 对延迟最敏感；fixed/adaptive 曲线几乎一样，延迟是触发/控制器层问题；需要停止线/前车距离提前触发，预算 ≤0.5 s；延迟 sweep 是规则-only |
| 2026-12-14 | delay-aware 训练不能创造停车距离 | PPO 20k：立即触发训练 eval 10 步 382/500；delay_max=10 训练 eval 10 步 405/500；2.5 gain 2→25/100，3.5 仍 80/100，5+ 100/100；0/2/5 步都 500/500 | 1.0 s 延迟多走约 6 m，低 gain 剩余 ~9 m 物理上停不住；训练随机化只 +23/500，不能替代提前触发/降速/更大制动；需提前 0.5–1 s 触发或降速 |
| 2026-12-14 | early trigger 6 m 能补偿 1.0 s 延迟 | adaptive+cut：early 0 delay10 60/100；early3 delay10 92/100（2.5 12/20）；early6 delay0/10 都 100/100，delay0 max 1.35–1.68、delay10 max 2.08–3.45；fixed .5 early6 delay0 60/100（高 gain 停 <50 m）、delay10 100/100 | early 触发要配 distance-target prior；fixed bias + early margin 对延迟/速度很脆；6 m 按 6 m/s/1 s 选，真实需 v×latency 动态提前；early sweep 是规则-only |
| 2026-12-14 | PPO+early6 10 seeds + speed/cap 泛化 | PPO 20k × 10 seeds，adaptive+cut+early6：delay0/10 各 1000/1000、全 gain 200/200；max decel 1.08–2.72/1.69–3.41、stop 58.5/60.0、reward -2.5/-8.5；speed 4/6/8 × early none/fixed6/dynamic；speed8 cap .5/.6/.7 | PPO+early6 10 seeds 2000/2000；speed4/6 基本 100；**speed8 gain2.5 即使无延迟也 0/20，cap .5 不够；cap .70+early8 才 delay0/10 都 100/100** | PPO 10 seeds 97.5 s；speed ~10 s；speedcap ~3 s | `run_ppo_early6_10seed.log`, `run_speed.log`, `run_speed_cap.log` |
| 2026-12-14 | 速度自适应覆盖 4–8 m/s；PPO 8 m/s cap .75/early9 1000/1000 | speed-adapt 规则：cap .5/.5/.7 + early max(6,v×latency)；4/6/8 × delay0/5/10 全 900/900，8 m/s max 4.93；PPO 8 m/s：cap .70/early8 993/1000 max 5.29 reward -20.7；cap .75/early9 **1000/1000**、delay0/10 各 500/500、max 1.73–5.08、reward -11.6/-16.4 | cap .75/early9 补齐 8 m/s 低 gain 1 s 延迟，且比 cap .70/early8 更稳/更温和/reward 更高；8 m/s max decel 5.08 仍高，需 comfort cost；速度规则仍是 fallback | 规则 ~5 s；PPO 8 m/s .70/8 45.5 s、.75/9 56.1 s / 5 seeds | `run_speed_adapt.log`, `run_ppo_speed8.log`, `run_ppo_speed8_cap075.log` |
| 2026-12-14 | PPO 8 m/s decel penalty（负结果） | PPO 20k × 5 seeds，cap .75/early9，squared decel penalty threshold 3.0，λ=0.5/2.0 | λ=0.5/2.0 与 λ=0 的 success（1000/1000）、stop、max decel（1.73–5.08）、mean \|Δbrake\|、g_hat **逐位相同**；只有 reward 被 penalty 拉低（delay10 -16.4→-17.7/-21.5）；策略没变 | scalar decel penalty 无效；需硬约束/Lagrangian/cost critic/动作平滑；不能据此说舒适性不可优化 | λ0.5 60.4 s、λ2.0 58.5 s / 5 seeds | `run_ppo_speed8_comfort05.log`, `run_ppo_speed8_comfort20.log` |
| 2026-12-14 | 8 m/s 硬参数舒适 Pareto + PPO cap .60/early12 | 规则 8 m/s：cap .50–.70 × early8/10/12 × delay0/10；PPO 20k × 5 seeds cap .60/early12 | 规则 **cap .60/early12 delay0/10 都 100/100，delay10 max 2.44–3.57**（cap .75/early9 5.08）；PPO **1000/1000**、delay10 max 2.29–4.16、stop 58.2/60.4、reward -11.3/-17.8 | 硬参数（更早触发+较低 cap）比 scalar decel penalty 有效；8 m/s delay10 max 4.16 仍高于 4/6 m/s；PPO 5 seeds，规则 Pareto 20 episodes | 规则 ~10 s；PPO 45.6 s / 5 seeds | `run_speed8_pareto.log`, `run_ppo_speed8_cap060_early12.log` |
| 2026-12-14 | 速度自适应 v2 + PPO 8 m/s 10 seeds | 规则 4/6/8 m/s：cap .50/.50/.60，early 6/6/12，delay0/5/10；PPO 8 m/s cap .60/early12 10 seeds | 规则 **900/900**；max 4m/s 0.74–1.37、6m/s 1.35–3.45、8m/s 1.54–3.57（8m/s 从 v1 4.93 降到 3.57）；PPO 8 m/s **2000/2000**、delay10 max 2.29–4.68、reward -13.8/-18.4 | 规则 v2 是 4–8 m/s 最稳/最温和；PPO 10 seeds 仍 100%，但 delay10 max 4.68 > 规则 3.57，规则作舒适 fallback；early12 是 8 m/s 专用 | 规则 ~10 s；PPO 101.8 s / 10 seeds | `run_speed_adapt2.log`, `run_ppo_speed8_cap060_early12_10seed.log` |
| 2026-12-15 | 运行包络：10/12 m/s + 8 m/s 2 s 延迟 | 规则 adaptive/cut；10/12 m/s caps .70–1.0 × early1.0/1.5 s × delay0/10；8 m/s cap .60 × early12/18 × delay0/10/15/20 | 10 m/s delay10 early15 **100/100** max 4.86；12 m/s delay10 early18 + cap .90/1.0 才 **100/100** max 5.04；无延迟 10/12 都 100；8 m/s early18 delay20 **100/100** max 4.50；early12 delay15 87、delay20 60 | 延迟预算取决于预览距离，不是固定 0.5 s；early18 可覆盖 2.0 s，但需 18 m 预览；12 m/s 是当前边界；规则-only 20 episodes | 包络 ~20 s | `run_envelope.log` |
| 2026-12-13 | 可辨识但不可执行（brake-gain RMA） | history MAE 0.041/0.048/0.917，但 oracle/history≈nominal；2.5/3.5 0/60、≥5 60/60；feature ablation 2.5/5/7.5 行为相同 | RMA 准入=可辨识+可执行；先改 brake residual 权限/刹车时机/base 刹车；不要只加 gain feature |
| 2026-12-13 | actionability 首先是权限问题 | α=.15：2.5/3.5 0/60、reward -38.6/-38.5；α_brake=.5：全 gain 60/60、nominal 2.5 reward 8.2、3.5 18.1；oracle 只 +1.9/+0.6；history 低 gain 低于 nominal | 先修 action space/权限/base controller 再 RMA；权限足够时鲁棒 nominal 可能够用；加 jerk/comfort 评估 |
| 2026-12-14 | gSDE 没有确定性收益 | gaussian 94.1±0.7/lat .054/act_diff .0036/jerk .0009；gsde4 87.9±4.6/lat .23；gsde8 84.8±2.3/lat .31；60/60 arrival | gSDE 是训练期探索/磨损工具，不是最终策略提升；不要替换默认；要测 training continuity cost + 调 sde_sample_freq/full_std/log_std_init/use_expln |
| 2026-12-14 | HRL speed-option 塌缩 | 高层 PPO 选 {4,6,8}，低层固定 base；3 seeds reward 全 80.50，与固定 6 逐位一致；无动态切换 | 低层/目标太窄；规则高层+residual 低层优先；HRL 需 lane/route/换道/停车等更丰富 option |
| 2026-12-14 | OmniSafe CLI/依赖坑 | `--env_id` 报错，必须 `--env-id`；`--log-dir .` 被当 float；默认 `steps_per_epoch=20000`，2048 steps 会 epochs=0/progress 空；numpy 2.2 与 pandas 2.0.3 二进制不兼容；SafetyPointGoal1 40k/2 epochs 133s/308 FPS 仅链路 | 独立 `envs/rl_omnisafe`；numpy 1.26.4；绝对 log-dir；至少 40k steps；2 epochs 不作性能 |
| 2026-12-14 | ElegantRL 依赖/Gym 坑 | 直接装会拉 CUDA torch 2.14.1 + cuda-toolkit（数 GB）；metadata 要 gym 0.26.2，但代码 assert <=0.25.2；gym 0.25.2 需 numpy 1.26.4；旧 Gym reset/step API；eval_times=1 出 nan std；Pendulum 8k 2.6s 仅链路 | 独立 `envs/rl_elegant`；先 CPU torch + `--no-deps`；gym 0.25.2/numpy 1.26.4；eval_times=3；仍不作第一栈 |
| 2026-12-15 | FQL 不是 d3rlpy/官方 JAX 实现 | PyTorch 随机 tensor 200 updates：distill .534→.0062、Q -.010→.803、0.73 s；官方 `seohongpark/fql` 是 JAX+OGBench；d3rlpy 无 FQL | 只作 loss 链路；alpha 需按数据调；r16 无 reward/transitions；先 PyTorch 小数据对照 ReBRAC/CQL |
| 2026-12-14 | RLlib 2.40 安装/API 坑 | `ray[rllib]` 不装 torch，需先装 CPU torch；2.40 默认新 API stack，`episode_return_mean` 在 `result["env_runners"]`；dashboard/deprecation warning 多；CartPole 20k 82.2、Pendulum 10k -1308，仅链路 | 独立 `envs/rl_rllib`；先 torch CPU 再 ray；`num_env_runners=0` 单进程；仍不作第一栈 |
| 2026-12-14 | SBX 命名/依赖坑 | plain `pip install sbx` 是 StudyBox 0.1.1（无 PPO/SAC）；正确 `sbx-rl`；最新 0.28.0 需 tfp-nightly、装不上，0.24.0 可用；JAX_PLATFORMS=cpu；PPO Pendulum 5k 2.9 s、eval -1124（仅链路） | 用 `sbx-rl` + 独立 venv；强制 CPU 并确认 jax.devices()；不要用 5k Pendulum 评价算法 |
| 2026-12-14 | 动作空间别固定 3D | speed-tracking 2D 94.6±0.4/lat .042 vs 3D 94.1±0.7/lat .054，brake_mean=0；brake-required 仍 3D | 按任务裁剪；speed-tracking 2D，停车/急刹 3D，或 brake gate |
| 2026-12-14 | CleanRL 单文件脚本路径坑 | 从 repo 根跑需要 `PYTHONPATH`；默认 `--cuda`；`learning-starts` 大；5k SAC/TD3 不收敛 | 用 `PYTHONPATH` + `--no-cuda` + `learning-starts 1000`；5k 只链路；正式 50k–100k+多 seed |
| 2026-12-14 | EDAC 不在 d3rlpy，CORL 依赖旧 | d3rlpy 2.8.1 无 EDAC；CORL `edac.py` 需 d4rl/gym/pyrallis/wandb；stub 后随机 tensors 100 updates finite | 第一版 IQL/CQL/Cal-QL/ReBRAC；EDAC 二期；真实转移后再比较 uncertainty |
| 2026-12-14 | model-based MPC 只是玩具 | 32k transitions、MLP dynamics、H=3/N=128 random shooting；base 80.3→82.7，远低于 PPO 92.9；不是 TD-MPC2/Dreamer | 不作为 TD-MPC2/Dreamer 证据；需 ensemble/CEM/DAgger；model-based 仍 P3 |
| 2026-12-14 | ensemble uncertainty 只在同分布可用 | clean Spearman .70/.75、top/bottom 7–8×；lat+0.5 降到 .60/.40、~2×；head+0.1 逐 seed 翻转 -0.18/+0.72、~1×；noise0.1 数值爆炸 | 上 MOPO 前必须做 uncertainty-error 校准；head/lat 偏移下优先 COMBO 或 model-free；别用单 seed 下结论 |
| 2026-12-14 | cost 标签覆盖是 offline safe 第一瓶颈 | residual-only 30k cost step 0 → cost critic 退化；mixed cost step 13%、to-go 正样本 41% → cost R² .57/.65、Spearman .74/.83；reward critic 始终可学 | 先做 cost 标签审计/补 failure 数据；别用纯专家轨迹训 cost critic；mixed 分布不代表 r16 |
| 2026-12-14 | naive cost penalty 不是 safe offline | weak-base 19.7k transitions、CQL 3k、λ=0/.5/1：reward 15.20/18.47/19.19、cost 31.2/39.6/45.1、arrival 3/4/4；λ↑ reward/cost 同升 | cost 与 progress/speed 耦合；需要 cost critic + dual/COptiDICE，不是 `r-λc`；3k CQL 和 10 episodes 只作 smoke |
| 2026-12-14 | 一步 model augmentation 无可测收益 | 3-model dynamics 生成 20k 一步 transitions，CQL real-only vs real+model 指标逐位相同（37.79/33.4/84.8）；可能策略塌缩/数据无信息 | 不是 COMBO/MOPO；先做 dynamics holdout MSE/uncertainty；不要用一步增广当结论 |
| 2026-12-14 | CEM 不能弥补模型偏差 | base 80.3/random 82.7/CEM 83.2；CEM 只 +0.5、lat .053→.046；仍远低于 PPO 92.9 | CEM 不是瓶颈修复；需 ensemble/uncertainty/DAgger/TD-MPC2；toy MPC 不能代表 TD-MPC2 |
| 2026-12-14 | ensemble 均值有帮助，pessimism 没有 | base 80.3/single 83.2/ens_mean 85.5/ens_pess 85.1；ensemble +2.3，pess −0.4；仍远低于 PPO 92.9 | 误差更像 bias；需 PETS/MBPO/TD-MPC2/DAgger；不要只用 std penalty |
| 2026-12-14 | Tianshou 2.1 SAC trainer 坑 | `test_in_training=True` 需 `test_collector` + `stop_fn`；`show_progress=False` 仍打印 gradient tqdm；3k Pendulum best -1150，仅链路 | 用 `stop_fn`；3k 不作性能；Tianshou 仍作备选/离线对照 |
| 2026-12-14 | Tianshou SAC mock 3 seeds 86.32±0.45 | 50k/seed/5 epochs/20 test episodes；85.88/86.14/86.93；低于 SB3 SAC 90.38±1.23、PPO 92.28±1.04；Tianshou best-of-5，协议已对齐 | Tianshou 不是 SAC 优先备选；第一栈仍 PPO + shield |
| 2026-12-14 | SAC 旧 77.3 是 20k/10-episode | 50k/20ep best-of-5 5 seeds 90.38±1.23（3 seeds 时 91.08±0.95 偏乐观）；PPO 5 seeds 92.28±1.04；`residual_sac_mock` 实际 20k | 统一 50k/20ep；SAC 需 30k–50k；旧 77.3 不要和 50k 直接比 |
| 2026-12-14 | weak base 50k/20ep：SAC 85.83±0.92 vs PPO 59.12±9.31 | SAC 85.23/86.54/86.70/84.31/86.37（5/5 best 50k）；PPO 单次 58.42±10.75、best-of-5 59.12±9.31；base 28.0 | 50k 下 weak→SAC 成立；旧 weak PPO 54.8/SAC 75.5 是 20k/10ep；SAC 缺 lat/steer 指标 |
| 2026-12-13 | shield eval 双重叠加（已修复） | 初版把 raw action 又喂给 residual wrapper，clean 只有 78.8 | eval 用 `apply_residual=False`；结果与 baseline 对不上先查 wrapper |
| 2026-12-13 | clean 条件误标（已修复） | 初版 CONDITIONS 把 clean 设成 lat+0.5，β=0 clean 只有 77.6，与 baseline 93.5 不符 | 结果与 baseline 对不上时先查评估条件；无效日志不引用 |
| 2026-12-12 | 方差实现 bug（已修复） | 第一版 `var += delta*(x-mean)/count` 不是 Welford M2，方差随步数增长；buggy 版本 clean 72.9–76.4 | 自定义 running norm 必须用 M2 或 SB3 RunningMeanStd；buggy 日志不引用 |
| 2026-12-12 | Cal-QL 离线→在线没有明显提升 | offline 80.4 → offline+online 81.0（5k online）；scratch 79.0；离线数据是 base+噪声，≈base | 离线数据质量优先；加长 online/用专家数据/调离线在线比例；不要指望短时间在线超过 PPO |
| 2026-12-12 | d3rlpy fit_online 默认不保留离线数据 | 不传 buffer 会新建 FIFO；离线数据丢失 | 手动 `ReplayBuffer(InfiniteBuffer(), episodes=dataset.episodes, ...)`；记录采样比例 |
| 2026-12-12 | d3rlpy predict 需要 batch 维 | 单条 obs 直接 predict 报 “Input must have batch dimension” | `obs.reshape(1,-1)`；评估循环统一处理 |
| 2026-12-12 | 离线数据质量决定 Cal-QL 上限 | expert 数据 offline 91.8/online 92.9（PPO 93.6）；base+噪声只有 80.1/80.8 | 先清洗/覆盖统计 r16；不要用 base+噪声结果判断 Cal-QL 好坏 |
| 2026-12-12 | 专家数据收集/训练跨两个 venv | `collect_expert.py` 需要 SB3（rl_smoke）；`run.py` 需要 d3rlpy（rl_offline） | 先收集 `.npz`，再在 rl_offline 里 `DATA_MODE=expert` 训练 |
| 2026-12-12 | imitation Trajectory 长度错误 | `Trajectory` 要求 `len(obs)==len(acts)+1`；传 N/N 报 ValueError | obs 末尾复制最后一项，或改用 `Transitions(next_obs=...)` |
| 2026-12-12 | imitation 会降级 SB3 | imitation 1.0.1 钉 `stable-baselines3~=2.2.1`；正常安装会动 SB3 2.9.2 | 只用 BC 时 `--no-deps`；DAgger/GAIL 用独立 venv |
| 2026-12-12 | BC 在专家数据上非常强 | 2 个数据 seed × 3 BC seeds：93.6/93.1；高于 Cal-QL 离线 91.8/在线 92.9 | residual RL 必须把 BC/SFT 当 baseline；不要只和 base 比 |
| 2026-12-12 | BC 已接近专家时 DAgger 几乎不涨 | PPO 专家 93.8/93.3；BC 93.6/93.0；DAgger 3 轮只 +0.2/+0.3，且有波动 | 任务太简单/分布偏移小；真实 CARLA 偏差大再试 DAgger/HG-DAgger |
| 2026-12-12 | imitation 的 DAgger 类缺 datasets | `imitation.algorithms.dagger` 导入 `datasets` 失败；本轮改用手工 DAgger | 只用 BC 时 `--no-deps`；要试官方 DAgger 需装 datasets（建议独立 venv） |
| 2026-12-11 | PID-Lag cost 仍未达严格预算 | Kp/Ki/Kd + episode limit 未调；λ 非单调（seed 2 为 0） | 扫 PID 参数/limit，做 reward-cost 前沿；不要宣称已满足约束 |
| 2026-12-11 | PID cost_limit 前沿非单调 | 3 seeds 后仍非单调；limit 2/20 出现 lateral 转移，limit 5 seed2/limit 20 seed2 崩 | 联合扫 Kp/Ki/Kd/limit；不要用单 seed 选预算 |
| 2026-12-11 | PID 联合扫仍有 lateral 转移 | damped 修掉 limit2，但 lowgain limit5 的 seed2 lateral 0.388；limit20 仍崩 | 继续扫 Kd/limit20；不要只用“reward 恢复”判断安全 |

## 5. 下一轮

- 把 `mock_ivfc_env` 的观测换成 r16 采样的真实低维特征，做一致性检查。
- d3rlpy 的 IQL/TD3+BC/CQL/Cal-QL/DT 已 smoke 过；下一步在 r16 近似转移上跑 IQL/TD3+BC 小样本。
- Decision Transformer：先定义 return-to-go（progress/safety/comfort），再和 IQL/TD3+BC 对比。
- 双 critic PPO：分别归一化 `A_r`/`A_c`，扫 λ/budget，换成稀疏碰撞/出界 cost。
- OmniSafe-style PPOLag：加第二个 cost，做多约束/前沿扫描；λ 振荡时试 PID-Lag。
- 多 cost PPOLag：课程式仍崩；下一步拉长单 cost 阶段、降 lateral 权重/eta、分别归一化 `A_c`，不要只推迟开关。
- PID-Lag：damped(limit2)/lowgain(limit5) 仍需扩 seed/扫 Kd；limit20 单独诊断。
- 闭环 adapter 设计：不接 CARLA，先读 `controller.py` 的容器编排。
