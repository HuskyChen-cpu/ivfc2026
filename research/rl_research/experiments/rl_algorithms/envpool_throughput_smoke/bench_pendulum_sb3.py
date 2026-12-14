import time, numpy as np, gymnasium as gym
from stable_baselines3.common.vec_env import DummyVecEnv
for n in [8,16,32]:
    env=DummyVecEnv([lambda: gym.make('Pendulum-v1') for _ in range(n)]); env.reset()
    a=np.zeros((n,1),dtype=np.float32)
    for _ in range(500): env.step(a)
    t0=time.perf_counter()
    for _ in range(10000): env.step(a)
    dt=time.perf_counter()-t0
    env.close()
    print(f'PENDULUM_SB3 num_envs={n} steps_per_s={10000/dt:.0f}')
