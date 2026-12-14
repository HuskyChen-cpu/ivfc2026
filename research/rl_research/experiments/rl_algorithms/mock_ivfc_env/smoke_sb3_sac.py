"""CPU smoke: SB3 SAC on the mock IVFC env (10 Hz, 3-D control)."""
import time
import numpy as np
from stable_baselines3 import SAC
from stable_baselines3.common.vec_env import DummyVecEnv
from stable_baselines3.common.evaluation import evaluate_policy
from ivfc_mock_env import IVFCBellEnv

t0 = time.time()
vec = DummyVecEnv([lambda: IVFCBellEnv(seed=0)])
model = SAC(
    "MlpPolicy", vec, verbose=0, seed=0, device="cpu",
    learning_rate=3e-4, buffer_size=50_000, learning_starts=500,
    batch_size=256, gamma=0.98, tau=0.005, train_freq=1,
    gradient_steps=1, tensorboard_log="tb",
)
model.learn(total_timesteps=5_000, progress_bar=False)
mean_r, std_r = evaluate_policy(model, vec, n_eval_episodes=3, deterministic=True)
print(f"SMOKE_RESULT algo=SAC env=mock_ivfc timesteps=5000 eval_mean={mean_r:.1f} eval_std={std_r:.1f} wall_s={time.time()-t0:.1f}")
