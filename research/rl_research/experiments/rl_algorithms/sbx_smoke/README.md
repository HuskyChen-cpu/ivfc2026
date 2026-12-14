# SBX CPU smoke（Stable-Baselines Jax）

**CPU、Pendulum 5k；只证明 SBX/JAX 链路可跑，不是性能结论。**  
SBX 是 SB3 的 JAX proof-of-concept，支持 PPO/SAC/TQC/DQN/TD3/DDPG/CrossQ/SimBa；本轮在独立 venv 做最小 smoke。

## 1. 安装/命名坑

```bash
# 正确包名是 sbx-rl；plain `pip install sbx` 会装成 StudyBox（Terminal Flashcards）
python -m venv envs/rl_sbx
envs/rl_sbx/bin/pip install "jax[cpu]" flax optax distrax \
  "stable-baselines3==2.9.2" "gymnasium==0.29.1" sbx-rl
```

- PyPI 最新 `sbx-rl` 是 **0.28.0**，但它依赖 `tfp-nightly>=0.26.0.dev20250831`，普通 PyPI 解析失败：
  `ERROR: Could not find a version that satisfies the requirement tfp-nightly...`
- 实际安装到 **0.24.0**（Python 3.10 环境可用的最近版本），API 正常。
- `pip install sbx`（不带 `-rl`）会装 `StudyBox (SBX) - Terminal Flashcards 0.1.1`，`import sbx` 里没有 PPO/SAC；这是命名冲突，不是 SBX 本身。
- `jax[cpu]` 仍可能拉入 CUDA wheels；必须显式：
  ```bash
  JAX_PLATFORMS=cpu CUDA_VISIBLE_DEVICES="" envs/rl_sbx/bin/python ...
  ```
  并确认 `jax.devices()` 是 `[CpuDevice(id=0)]`。

## 2. 运行

```bash
cd experiments/rl_algorithms/sbx_smoke
JAX_PLATFORMS=cpu CUDA_VISIBLE_DEVICES="" \
  ../../../envs/rl_sbx/bin/python run.py
```

日志：`run.log`。

## 3. 结果

```text
SBX_SMOKE_RESULT algo=PPO env=Pendulum-v1 steps=5000 eval_mean=-1124.2 eval_std=85.1 wall_s=2.9 jax_platforms=cpu
```

- 训练/评估/`predict` 链路正常，5k 步 2.9 s CPU。
- Pendulum 5k 远未收敛（eval -1124），**不能当算法效果**；只证明 SBX API/JAX 编译/训练循环可用。
- `jax.devices()` 为 CPU；未占 GPU。

## 4. API/坑

1. SBX API 接近 SB3：`from sbx import PPO`，`PPO("MlpPolicy", env, device="cpu", ...)`，`model.learn`/`model.predict` 同名。
2. SBX 是 proof-of-concept，功能/文档少于 SB3；不要直接替换主训练栈。
3. 版本/依赖漂移快：0.28.0 需要 nightly TFP，0.24.0 可装；正式用要锁版本/源码 commit。
4. JAX 默认可能看到 GPU；必须 `JAX_PLATFORMS=cpu` 或 `CUDA_VISIBLE_DEVICES=""` 才能保证 CPU-only。
5. 5k 步 Pendulum 不学习；若要性能对照，至少 50k–100k + 多 seed，且与 SB3 同预算。

## 5. 对 IVFC 的结论

- **SBX 可作为 JAX/CrossQ/SimBa 对照**，但第一版仍 SB3（工程稳定、CPU/GPU 生态成熟）。
- 若以后 CARLA wrapper 固定、需要 JAX 编译加速，再在独立 venv 用 SBX；不要动主训练环境。
- 本轮只做链路 smoke，不改变“SB3 首选、SAC/PPO residual + shield”的结论。
