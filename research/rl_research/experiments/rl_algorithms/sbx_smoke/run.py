"""CPU smoke: SBX (Stable-Baselines Jax) PPO on Pendulum.

Notes:
  - PyPI package is ``sbx-rl`` (0.24.0); plain ``sbx`` is an unrelated
    StudyBox package.
  - Force CPU with JAX_PLATFORMS=cpu (the venv may contain CUDA wheels).
This only checks the SBX API/JAX training path, not algorithm quality.
"""
from __future__ import annotations

import os
import time

import gymnasium as gym
import numpy as np
from sbx import PPO


def eval_policy(model, episodes=5, seed0=100):
    env = gym.make("Pendulum-v1")
    rets = []
    for ep in range(episodes):
        obs, _ = env.reset(seed=seed0 + ep)
        done = False
        ret = 0.0
        while not done:
            action, _ = model.predict(obs, deterministic=True)
            obs, reward, terminated, truncated, _ = env.step(action)
            ret += reward
            done = bool(terminated or truncated)
        rets.append(ret)
    env.close()
    return float(np.mean(rets)), float(np.std(rets))


def main():
    t0 = time.time()
    env = gym.make("Pendulum-v1")
    model = PPO(
        "MlpPolicy", env, verbose=0, seed=0, device="cpu",
        n_steps=256, batch_size=64, n_epochs=5,
        gamma=0.98, gae_lambda=0.95, learning_rate=3e-4,
    )
    model.learn(total_timesteps=5000, progress_bar=False)
    mean, std = eval_policy(model)
    print(f"SBX_SMOKE_RESULT algo=PPO env=Pendulum-v1 steps=5000 "
          f"eval_mean={mean:.1f} eval_std={std:.1f} "
          f"wall_s={time.time()-t0:.1f} jax_platforms={os.environ.get('JAX_PLATFORMS')}",
          flush=True)


if __name__ == "__main__":
    main()
