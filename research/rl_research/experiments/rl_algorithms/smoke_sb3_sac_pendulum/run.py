"""CPU smoke test: SB3 SAC on Pendulum-v1. Not a benchmark."""
import time
from stable_baselines3 import SAC
from stable_baselines3.common.evaluation import evaluate_policy

t0 = time.time()
model = SAC("MlpPolicy", "Pendulum-v1", verbose=1, seed=0, device="cpu",
            learning_rate=3e-4, buffer_size=100_000, learning_starts=1_000,
            batch_size=256, gamma=0.98, tau=0.005, train_freq=1,
            gradient_steps=1, tensorboard_log="tb")
model.learn(total_timesteps=10_000, progress_bar=False)
mean_r, std_r = evaluate_policy(model, model.get_env(), n_eval_episodes=5, deterministic=True)
print(f"SMOKE_RESULT algo=SAC env=Pendulum-v1 timesteps=10000 eval_mean={mean_r:.1f} eval_std={std_r:.1f} wall_s={time.time()-t0:.1f}")
