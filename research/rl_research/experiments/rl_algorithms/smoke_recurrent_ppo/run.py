"""CPU smoke: SB3-Contrib RecurrentPPO on CartPole-v1.

Smoke only: 30k steps, no hyperparameter search. Tests the LSTM policy /
sequence handling path, which is relevant to IVFC's 4-frame history.
"""
import time
import numpy as np
from stable_baselines3.common.evaluation import evaluate_policy
from sb3_contrib import RecurrentPPO

t0 = time.time()
model = RecurrentPPO(
    "MlpLstmPolicy", "CartPole-v1", verbose=0, seed=0, device="cpu",
    n_steps=128, batch_size=128, n_epochs=10, gamma=0.99,
    learning_rate=3e-4, gae_lambda=0.95, clip_range=0.2,
)
model.learn(total_timesteps=30_000, progress_bar=False)
mean_r, std_r = evaluate_policy(model, model.get_env(), n_eval_episodes=10, deterministic=True)
print(f"SMOKE_RESULT framework=sb3-contrib algo=RecurrentPPO env=CartPole-v1 "
      f"timesteps=30000 eval_mean={mean_r:.1f} eval_std={std_r:.1f} "
      f"wall_s={time.time()-t0:.1f}", flush=True)
