"""EnvPool CartPole throughput smoke (CPU only)."""
import time
import numpy as np
import envpool


def bench(num_envs, steps=20_000, warmup=1_000):
    env = envpool.make("CartPole-v1", env_type="gymnasium", num_envs=num_envs, seed=0)
    env.reset()
    actions = np.zeros(num_envs, dtype=np.int32)
    for _ in range(warmup):
        env.step(actions)
    t0 = time.perf_counter()
    for _ in range(steps):
        env.step(actions)
    dt = time.perf_counter() - t0
    return steps / dt, dt


if __name__ == "__main__":
    print(f"ENVPOOL_VERSION {envpool.__version__}")
    for n in [16, 32, 64]:
        for rep in range(3):
            sps, dt = bench(n)
            print(f"ENVPOOL_RESULT num_envs={n} rep={rep} steps_per_s={sps:.0f} wall_s={dt:.3f}")
