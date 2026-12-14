import time, numpy as np, envpool
for n in [8,16,32]:
    env=envpool.make('Pendulum-v1', env_type='gymnasium', num_envs=n, seed=0); env.reset()
    a=np.zeros((n,1),dtype=np.float32)
    for _ in range(500): env.step(a)
    t0=time.perf_counter()
    for _ in range(10000): env.step(a)
    dt=time.perf_counter()-t0
    print(f'PENDULUM_ENVPOOL num_envs={n} steps_per_s={10000/dt:.0f}')
