"""SB3 DummyVecEnv / SubprocVecEnv CartPole throughput smoke (CPU only)."""
import time
import numpy as np
import gymnasium as gym
from stable_baselines3.common.vec_env import DummyVecEnv, SubprocVecEnv


def bench(vec_cls, num_envs, steps=20_000, warmup=1_000):
    env = vec_cls([lambda: gym.make("CartPole-v1") for _ in range(num_envs)])
    env.reset()
    actions = np.zeros(num_envs, dtype=np.int64)
    for _ in range(warmup):
        env.step(actions)
    t0 = time.perf_counter()
    for _ in range(steps):
        env.step(actions)
    dt = time.perf_counter() - t0
    env.close()
    return steps / dt, dt


if __name__ == "__main__":
    for cls, name in [(DummyVecEnv, "DummyVecEnv"), (SubprocVecEnv, "SubprocVecEnv")]:
        for n in [16]:
            for rep in range(3):
                sps, dt = bench(cls, n)
                print(f"SB3_RESULT vec={name} num_envs={n} rep={rep} "
                      f"steps_per_s={sps:.0f} wall_s={dt:.3f}", flush=True)
