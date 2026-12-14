"""CPU smoke: SB3 SAC residual with best-of-5 checkpoints (50k).

Fair-ish comparison to Tianshou SAC (best-of-5 x 20 test episodes):
train 50k, evaluate 20 episodes after every 10k, take best.  Strong base by
default (alpha=.25); BASE_MODE=weak / ALPHA=... for the weak-base comparison.
CPU-only.
"""
import os
import sys
import time
from pathlib import Path

import gymnasium as gym
import numpy as np
from stable_baselines3 import SAC
from stable_baselines3.common.vec_env import DummyVecEnv

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "mock_ivfc_env"))
from ivfc_mock_env import IVFCBellEnv  # noqa: E402

ALPHA = 0.25
EVAL_EPISODES = 20
EVAL_SEED0 = 123
CHUNK = 10_000
CHUNKS = 5


def base_action(obs, mode="strong"):
    if mode == "weak":
        # Deliberately poor base: no steering, fixed low throttle.
        return np.array([0.35, 0.0, 0.0], dtype=np.float32)
    speed, lateral, heading, target_speed = obs[0], obs[1], obs[2], obs[3]
    throttle = float(np.clip(0.45 + 0.25 * (target_speed - speed), 0.0, 1.0))
    steer = float(np.clip(-0.4 * lateral - 0.8 * heading, -1.0, 1.0))
    return np.array([throttle, 0.0, steer], dtype=np.float32)


class ResidualWrapper(gym.Wrapper):
    def __init__(self, env, alpha=ALPHA, base_mode="strong"):
        super().__init__(env)
        self.alpha = float(alpha)
        self.base_mode = base_mode
        self.action_space = gym.spaces.Box(-1.0, 1.0, shape=(3,), dtype=np.float32)
        self._obs = None

    def reset(self, **kwargs):
        obs, info = self.env.reset(**kwargs)
        self._obs = obs
        return obs, info

    def step(self, residual):
        base = base_action(self._obs, self.base_mode)
        action = base + self.alpha * np.asarray(residual, dtype=np.float32)
        action[0] = np.clip(action[0], 0.0, 1.0)
        action[1] = np.clip(action[1], 0.0, 1.0)
        action[2] = np.clip(action[2], -1.0, 1.0)
        obs, reward, terminated, truncated, info = self.env.step(action)
        self._obs = obs
        return obs, reward, terminated, truncated, info


def eval_policy(model, alpha=ALPHA, base_mode="strong", episodes=EVAL_EPISODES, seed0=EVAL_SEED0):
    rets, progresses = [], []
    for ep in range(episodes):
        env = ResidualWrapper(IVFCBellEnv(seed=seed0 + ep), alpha=alpha, base_mode=base_mode)
        obs, _ = env.reset(seed=seed0 + ep)
        done = False
        ret = 0.0
        while not done:
            action, _ = model.predict(obs, deterministic=True)
            obs, reward, terminated, truncated, info = env.step(action)
            ret += reward
            done = bool(terminated or truncated)
        rets.append(ret)
        progresses.append(info["progress"])
    return float(np.mean(rets)), float(np.std(rets)), float(np.mean(progresses))


def main():
    t0 = time.time()
    seeds = [int(s) for s in os.environ.get("SEEDS", "0,1,2,3,4").split(",")]
    alpha = float(os.environ.get("ALPHA", str(ALPHA)))
    base_mode = os.environ.get("BASE_MODE", "strong")
    for seed in seeds:
        np.random.seed(seed)
        vec = DummyVecEnv([lambda: ResidualWrapper(IVFCBellEnv(seed=seed), alpha=alpha, base_mode=base_mode)])
        model = SAC(
            "MlpPolicy", vec, verbose=0, seed=seed, device="cpu",
            learning_rate=3e-4, buffer_size=100_000, learning_starts=1_000,
            batch_size=256, gamma=0.98, tau=0.005, train_freq=1,
            gradient_steps=1,
        )
        best = -1e9
        best_step = 0
        for i in range(CHUNKS):
            model.learn(total_timesteps=CHUNK, reset_num_timesteps=False,
                        progress_bar=False)
            mean, std, prog = eval_policy(model, alpha=alpha, base_mode=base_mode)
            step = (i + 1) * CHUNK
            if mean > best:
                best, best_step = mean, step
            print(f"SB3_SAC_BEST_SEED base={base_mode} alpha={alpha} seed={seed} step={step} eval={mean:.1f} "
                  f"std={std:.1f} progress={prog:.1f}", flush=True)
        print(f"SB3_SAC_BEST_RESULT base={base_mode} alpha={alpha} seed={seed} best_reward={best:.2f} "
              f"best_step={best_step} wall_s={time.time()-t0:.1f}", flush=True)
    print(f"SB3_SAC_BEST_ALL_DONE base={base_mode} alpha={alpha} wall_s={time.time()-t0:.1f}", flush=True)


if __name__ == "__main__":
    main()
