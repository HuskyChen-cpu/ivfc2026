"""CPU smoke: d3rlpy Decision Transformer on random Pendulum data.

Checks the offline sequence-model path: MDPDataset -> DecisionTransformer ->
fit -> predict -> save/load. NOT a benchmark.
"""
import time
import numpy as np
import gymnasium as gym
from d3rlpy.constants import ActionSpace
from d3rlpy.dataset import MDPDataset
from d3rlpy.algos import DecisionTransformerConfig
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

t0 = time.time()
cfg = DecisionTransformerConfig(
    batch_size=64, context_size=20, max_timestep=1000,
    num_heads=4, num_layers=2, learning_rate=1e-4,
)
algo = cfg.create(device="cpu:0")
history_raw = algo.fit(dataset, n_steps=500, n_steps_per_epoch=250,
                       show_progress=False, save_interval=10_000)
history = history_raw or []
wrapper = algo.as_stateful_wrapper(target_return=-500.0)
pred = wrapper.predict(np.asarray(obs_list[0], dtype=np.float32), 0.0)
finite = None if history_raw is None else all(
    np.isfinite(v) for _, metrics in history if metrics for v in metrics.values()
)
last = next((m for _, m in reversed(history) if m), {})
algo.save("dt_smoke.d3")
loaded = load_learnable("dt_smoke.d3", device="cpu:0")
wrapper2 = loaded.as_stateful_wrapper(target_return=-500.0)
pred2 = wrapper2.predict(np.asarray(obs_list[0], dtype=np.float32), 0.0)
print(f"SMOKE_RESULT algo=DecisionTransformer pred_shape={pred.shape} "
      f"pred_finite={np.isfinite(pred).all()} history_finite={finite} "
      f"save_load_finite={np.isfinite(pred2).all()} wall_s={time.time()-t0:.1f} last={last}",
      flush=True)
