# DPPO loss smoke（随机 tensor，CPU）

**不是官方 DPPO 实现，不是 Robomimic/Gym 性能评估。** 只验证 DPPO（arXiv:2409.00588v3）核心 loss 结构可跑通：Gaussian denoising-step 策略的 PPO clipped surrogate + denoising discount `γ_denoise^k` + state-only value loss。

## 1. 设计

- 随机 tensor：obs 10 维、action 3 维；K=4 个 denoising steps；batch 256；200 updates；hidden 128；PPO clip ε=.2；`γ_denoise=.9`；lr 3e-3；CPU。
- 简化：
  - **Gaussian denoising-step policy**：输入 `[s, a^k, k/K]` 输出均值 μ（3 维），每个 k 固定 `σ_k`（`log_std` 从 -1.5 到 -0.5）；对采样的 next action `a^{k-1}` 计算 diagonal Gaussian log-prob；
  - 旧策略 `old_policy` 每 20 步同步一次以模拟 PPO 更新周期；old logp 来自旧策略，new logp 来自当前策略；
  - ratio `exp(logp_new - logp_old)`，PPO clipped surrogate loss `-min(ratio·A, clip(ratio,1-ε,1+ε)·A)`；
  - advantage `A = (return - V(s)) · γ_denoise^k`，随机 return；
  - value net 只看环境 state（不看 denoised action），MSE loss；总 loss = policy + 0.5·value。
- 没有真实环境 rollout、没有 diffusion 训练、没有 DDIM/DDPM schedule/网络结构复现；纯 loss 链路 smoke。

## 2. 运行

```bash
cd /home/husky/IdeaProjects/ivfc2026/research/rl_research/experiments/rl_algorithms/dppo_loss_smoke
CUDA_VISIBLE_DEVICES="" \
  /home/husky/IdeaProjects/ivfc2026_data/envs/rl_research_envs/rl_smoke/bin/python run.py
```

日志：`run.log`。

## 3. 结果

| step | total loss | policy | value | ratio mean | abs log ratio | clip frac | finite |
|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | 0.54346 | 0.06940 | 0.94813 | 1.0000 | 0.0000 | 0.0000 | True |
| 50 | 0.42114 | -0.07676 | 0.99579 | 1.0105 | 0.1311 | 0.1797 | True |
| 100 | 0.46385 | -0.06337 | 1.05444 | 0.9923 | 0.1215 | 0.1680 | True |
| 200 | 0.44391 | -0.04725 | 0.98232 | 0.9922 | 0.1245 | 0.1875 | True |

- 全部 finite；action shape `(256,3)`；wall **0.46 s** CPU。
- step 50+ ratio 偏离 1、clip_frac ~.17–.19，说明 clipped PPO 分支/梯度链路被触发；总 loss 平稳。
- 这是随机 tensor loss smoke，不能说明 DPPO 在扩散策略微调/IVFC 上有效。

## 4. 不是什么 / 坑

- 不是官方 `irom-princeton/dppo`（MIT）实现；官方依赖 GPU/Nvidia、diffusion checkpoints、多个环境（Gym/Kitchen/Robomimic/Furniture-Bench）。
- 没有实现两层 Diffusion MDP 的环境转移、DDIM/DDPM noise schedule、fine-tune last K' steps、state-only value 的完整 GAE、σ clipping 等 best practices；只有 PPO clipped loss + denoising discount。
- 本 smoke 没有 PPO 多 epoch 重用同一 batch；old policy 每 20 步同步只是为了让 ratio 偏离、触发 clipping。
- 没有 r16 数据、没有 AutoMoT/CARLA、没有 GPU。
