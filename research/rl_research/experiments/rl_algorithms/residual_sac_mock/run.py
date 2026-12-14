"""CPU smoke: residual SAC on the mock IVFC env.

A fixed rule-based base policy produces throttle/brake/steer. SAC learns a
bounded residual: a = clip(a_base + alpha * tanh-like residual). This is a
plumbing test for the residual-RL route, not a benchmark.
"""
import os
import sys
import time
from pathlib import Path

import gymnasium as gym
import numpy as np
from stable_baselines3 import SAC
from stable_baselines3.common.evaluation import evaluate_policy
from stable_baselines3.common.vec_env import DummyVecEnv

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "mock_ivfc_env"))
from ivfc_mock_env import IVFCBellEnv  # noqa: E402


def base_action(obs, mode="strong"):
    if mode == "weak":
        # Deliberately poor base: no steering, fixed low throttle.
        return np.array([0.35, 0.0, 0.0], dtype=np.float32)
    speed, lateral, heading, target_speed = obs[0], obs[1], obs[2], obs[3]
    throttle = float(np.clip(0.45 + 0.25 * (target_speed - speed), 0.0, 1.0))
    steer = float(np.clip(-0.4 * lateral - 0.8 * heading, -1.0, 1.0))
    brake = 0.0
    return np.array([throttle, brake, steer], dtype=np.float32)


class ResidualWrapper(gym.Wrapper):
    def __init__(self, env, alpha=0.25, base_mode="strong"):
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
        info = dict(info)
        info["base_action"] = base
        info["residual_action"] = np.asarray(residual, dtype=np.float32)
        self._obs = obs
        return obs, reward, terminated, truncated, info


def eval_base(episodes=10, base_mode="strong"):
    env = IVFCBellEnv(seed=123)
    rets, progresses = [], []
    for ep in range(episodes):
        obs, _ = env.reset(seed=123 + ep)
        done = False
        ret = 0.0
        while not done:
            obs, r, term, trunc, info = env.step(base_action(obs, base_mode))
            ret += r
            done = term or trunc
        rets.append(ret)
        progresses.append(info["progress"])
    return float(np.mean(rets)), float(np.mean(progresses))


def eval_residual(model, episodes=10, alpha=0.25, base_mode="strong"):
    rets, progresses = [], []
    for ep in range(episodes):
        env = ResidualWrapper(IVFCBellEnv(seed=123 + ep), alpha=alpha, base_mode=base_mode)
        obs, _ = env.reset(seed=123 + ep)
        done = False
        ret = 0.0
        while not done:
            action, _ = model.predict(obs, deterministic=True)
            obs, r, term, trunc, info = env.step(action)
            ret += r
            done = term or trunc
        rets.append(ret)
        progresses.append(info["progress"])
    return float(np.mean(rets)), float(np.std(rets)), float(np.mean(progresses))


def main():
    t0 = time.time()
    seed = int(os.environ.get("SEED", "0"))
    np.random.seed(seed)
    alpha = float(os.environ.get("ALPHA", "0.25"))
    base_mode = os.environ.get("BASE_MODE", "strong")
    tag = os.environ.get("TAG", f"{base_mode}_a{alpha}_s{seed}")
    vec = DummyVecEnv([lambda: ResidualWrapper(IVFCBellEnv(seed=seed), alpha=alpha, base_mode=base_mode)])
    model = SAC(
        "MlpPolicy", vec, verbose=0, seed=seed, device="cpu",
        learning_rate=3e-4, buffer_size=100_000, learning_starts=1_000,
        batch_size=256, gamma=0.98, tau=0.005, train_freq=1,
        gradient_steps=1,
    )
    model.learn(total_timesteps=20_000, progress_bar=False)
    residual_mean, residual_std, residual_progress = eval_residual(model, 10, alpha=alpha, base_mode=base_mode)
    base_mean, base_progress = eval_base(10, base_mode=base_mode)
    print(f"SMOKE_RESULT tag={tag} seed={seed} algo=SAC-residual env=mock_ivfc alpha={alpha} "
          f"base_mode={base_mode} steps=20000 base_eval={base_mean:.1f} "
          f"residual_eval={residual_mean:.1f}±{residual_std:.1f} "
          f"base_progress={base_progress:.1f} residual_progress={residual_progress:.1f} "
          f"wall_s={time.time()-t0:.1f}", flush=True)


if __name__ == "__main__":
    main()
