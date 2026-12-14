"""CPU smoke test: SB3 PPO on CartPole-v1. Not a benchmark."""
import time
from stable_baselines3 import PPO
from stable_baselines3.common.env_util import make_vec_env
from stable_baselines3.common.evaluation import evaluate_policy

t0 = time.time()
env = make_vec_env("CartPole-v1", n_envs=4, seed=0)
model = PPO("MlpPolicy", env, verbose=1, seed=0, n_steps=128, batch_size=256,
            learning_rate=2.5e-4, n_epochs=4, gamma=0.99, device="cpu",
            tensorboard_log="tb")
model.learn(total_timesteps=20_000, progress_bar=False)
mean_r, std_r = evaluate_policy(model, env, n_eval_episodes=5, deterministic=True)
print(f"SMOKE_RESULT algo=PPO env=CartPole-v1 timesteps=20000 eval_mean={mean_r:.1f} eval_std={std_r:.1f} wall_s={time.time()-t0:.1f}")
