"""CPU smoke: d3rlpy IQL/TD3+BC on a random Pendulum-v1 dataset.

This is NOT a benchmark: the dataset is random-policy, rewards are the raw
Pendulum reward, and 1k gradient steps is far from convergence. It only proves
that the offline data -> MDPDataset -> fit -> predict/save/load chain works.
"""
import time
import numpy as np
import gymnasium as gym
from d3rlpy.constants import ActionSpace
from d3rlpy.dataset import MDPDataset
from d3rlpy.algos import IQLConfig, TD3PlusBCConfig

rng = np.random.default_rng(0)
env = gym.make("Pendulum-v1")
obs_list, act_list, rew_list, term_list = [], [], [], []
for ep in range(30):
    obs, _ = env.reset(seed=1000 + ep)
    for t in range(200):
        act = rng.uniform(-2.0, 2.0, size=(1,)).astype(np.float32)
        next_obs, rew, terminated, truncated, _ = env.step(act)
        obs_list.append(obs.astype(np.float32))
        act_list.append(act)
        rew_list.append(np.float32(rew))
        term_list.append(np.float32(terminated or truncated))
        obs = next_obs
        if terminated or truncated:
            break

dataset = MDPDataset(
    observations=np.asarray(obs_list, dtype=np.float32),
    actions=np.asarray(act_list, dtype=np.float32),
    rewards=np.asarray(rew_list, dtype=np.float32),
    terminals=np.asarray(term_list, dtype=np.float32),
    action_space=ActionSpace.CONTINUOUS,
    action_size=1,
)
print(f"dataset transitions={dataset.transition_count} episodes={len(dataset.episodes)}", flush=True)

for name, cfg in [
    ("IQL", IQLConfig(batch_size=256, gamma=0.99, expectile=0.8, weight_temp=3.0)),
    ("TD3+BC", TD3PlusBCConfig(batch_size=256, gamma=0.99, alpha=2.5)),
]:
    t0 = time.time()
    algo = cfg.create(device="cpu:0")
    history = algo.fit(dataset, n_steps=1000, n_steps_per_epoch=500,
                       show_progress=False, save_interval=10_000)
    pred = algo.predict(np.asarray(obs_list[:8], dtype=np.float32))
    finite = all(np.isfinite(v) for _, metrics in history for v in metrics.values())
    last = history[-1][1] if history else {}
    print(f"SMOKE_RESULT algo={name} pred_shape={pred.shape} pred_finite={np.isfinite(pred).all()} "
          f"history_finite={finite} wall_s={time.time()-t0:.1f} last={last}", flush=True)

# save/load round-trip (IQL only)
from d3rlpy import load_learnable
algo = IQLConfig().create(device="cpu:0")
algo.fit(dataset, n_steps=100, n_steps_per_epoch=100, show_progress=False, save_interval=10_000)
algo.save("iql_smoke.d3")
loaded = load_learnable("iql_smoke.d3", device="cpu:0")
pred2 = loaded.predict(np.asarray(obs_list[:4], dtype=np.float32))
print(f"SMOKE_SAVE_LOAD_OK pred_shape={pred2.shape} finite={np.isfinite(pred2).all()}", flush=True)
