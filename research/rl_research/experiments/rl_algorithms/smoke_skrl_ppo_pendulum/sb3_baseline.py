"""CPU baseline: SB3 PPO on Pendulum-v1, same 50k budget and eval seeds.

Rough comparison for the skrl PPO smoke; implementations differ, not a benchmark.
"""
import os
import time

import gymnasium as gym
import numpy as np
from stable_baselines3 import PPO

SEED = int(os.environ.get("SEED", "0"))
TOTAL_TIMESTEPS = 50_000
EVAL_EPISODES = 10


def main():
    t0 = time.time()
    np.random.seed(SEED)
    env = gym.make("Pendulum-v1")
    model = PPO(
        "MlpPolicy", env, verbose=0, seed=SEED, device="cpu",
        n_steps=1024, batch_size=32, n_epochs=10, gamma=0.9,
        gae_lambda=0.95, learning_rate=1e-3, clip_range=0.2,
        ent_coef=0.0, policy_kwargs={"net_arch": [64, 64]},
    )
    model.learn(total_timesteps=TOTAL_TIMESTEPS, progress_bar=False)
    train_s = time.time() - t0

    returns = []
    for ep in range(EVAL_EPISODES):
        obs, _ = env.reset(seed=1000 + ep)
        ret = 0.0
        done = False
        while not done:
            action, _ = model.predict(obs, deterministic=True)
            obs, reward, terminated, truncated, _ = env.step(action)
            ret += float(reward)
            done = terminated or truncated
        returns.append(ret)
    print(f"SB3_BASELINE algo=PPO env=Pendulum-v1 timesteps={TOTAL_TIMESTEPS} "
          f"eval_episodes={EVAL_EPISODES} mean_return={np.mean(returns):.1f} "
          f"min_return={np.min(returns):.1f} max_return={np.max(returns):.1f} "
          f"train_s={train_s:.1f} wall_s={time.time()-t0:.1f}", flush=True)


if __name__ == "__main__":
    main()
