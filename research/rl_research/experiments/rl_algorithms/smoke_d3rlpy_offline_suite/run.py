"""CPU smoke: d3rlpy offline algorithms on a random Pendulum-v1 dataset.

Algorithms: BC, AWAC, CQL, Cal-QL. This verifies the offline data -> fit ->
predict -> save/load chain for each config. NOT a benchmark: random data,
1k updates, no hyperparameter tuning.
"""
import time
import numpy as np
import gymnasium as gym
from d3rlpy.constants import ActionSpace
from d3rlpy.dataset import MDPDataset
from d3rlpy.algos import BCConfig, AWACConfig, CQLConfig, CalQLConfig
from d3rlpy import load_learnable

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

configs = [
    ("BC", BCConfig(batch_size=256, learning_rate=3e-4)),
    ("AWAC", AWACConfig(batch_size=256, actor_learning_rate=3e-4,
                        critic_learning_rate=3e-4, lam=1.0)),
    ("CQL", CQLConfig(batch_size=256, actor_learning_rate=3e-4,
                      critic_learning_rate=3e-4, conservative_weight=5.0,
                      n_action_samples=10)),
    ("Cal-QL", CalQLConfig(batch_size=256, actor_learning_rate=3e-4,
                           critic_learning_rate=3e-4, conservative_weight=5.0,
                           n_action_samples=10)),
]

for name, cfg in configs:
    t0 = time.time()
    algo = cfg.create(device="cpu:0")
    history = algo.fit(dataset, n_steps=1000, n_steps_per_epoch=500,
                       show_progress=False, save_interval=10_000)
    pred = algo.predict(np.asarray(obs_list[:8], dtype=np.float32))
    finite = all(np.isfinite(v) for _, metrics in history for v in metrics.values())
    last = history[-1][1] if history else {}
    path = f"{name.lower().replace('+', '_')}_smoke.d3"
    algo.save(path)
    loaded = load_learnable(path, device="cpu:0")
    pred2 = loaded.predict(np.asarray(obs_list[:4], dtype=np.float32))
    print(f"SMOKE_RESULT algo={name} pred_shape={pred.shape} pred_finite={np.isfinite(pred).all()} "
          f"history_finite={finite} save_load_finite={np.isfinite(pred2).all()} "
          f"wall_s={time.time()-t0:.1f} last={last}", flush=True)
