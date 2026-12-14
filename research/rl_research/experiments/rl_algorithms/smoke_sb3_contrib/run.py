"""CPU smoke: SB3-Contrib TQC and CrossQ on Pendulum-v1.

Two independent runs, 10k steps each. This is a plumbing smoke, not a
benchmark; 10k steps is far from convergence.
"""
import time
import numpy as np
from stable_baselines3.common.evaluation import evaluate_policy
from sb3_contrib import TQC, CrossQ


def run(algo_cls, name, steps=10_000):
    t0 = time.time()
    kwargs = dict(
        learning_rate=3e-4, buffer_size=100_000, learning_starts=1_000,
        batch_size=256, gamma=0.98, train_freq=1, gradient_steps=1,
    )
    if name == "TQC":
        kwargs["tau"] = 0.005
    model = algo_cls("MlpPolicy", "Pendulum-v1", verbose=0, seed=0,
                     device="cpu", **kwargs)
    model.learn(total_timesteps=steps, progress_bar=False)
    mean_r, std_r = evaluate_policy(model, model.get_env(), n_eval_episodes=5, deterministic=True)
    print(f"SMOKE_RESULT framework=sb3-contrib algo={name} env=Pendulum-v1 "
          f"timesteps={steps} eval_mean={mean_r:.1f} eval_std={std_r:.1f} "
          f"wall_s={time.time()-t0:.1f}", flush=True)


if __name__ == "__main__":
    run(TQC, "TQC")
    run(CrossQ, "CrossQ")
