"""CPU smoke: learned high-level speed option + fixed low-level controller.

HRL-lite, not Option-Critic/HIRO:
  - low level: fixed base controller (throttle/steer from speed/lateral/heading);
  - high level: PPO chooses target speed {4,6,8} every H=10 steps.
Compare fixed target 4/6/8 and learned high-level. CPU only.
"""
from __future__ import annotations

import os
import sys
import time
from pathlib import Path

import gymnasium as gym
import numpy as np
from stable_baselines3 import PPO
from stable_baselines3.common.vec_env import DummyVecEnv

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "mock_ivfc_env"))
from ivfc_mock_env import IVFCBellEnv  # noqa: E402

TARGETS = np.array([4.0, 6.0, 8.0], dtype=np.float32)
H = 10
TOTAL_STEPS = int(os.environ.get("TOTAL_STEPS", "50000"))
EVAL_EPISODES = int(os.environ.get("EVAL_EPISODES", "20"))
SEEDS = [int(s) for s in os.environ.get("SEEDS", "0,1,2").split(",")]


def base_action(obs, target):
    speed, lateral, heading = obs[0], obs[1], obs[2]
    throttle = float(np.clip(0.45 + 0.25 * (target - speed), 0.0, 1.0))
    steer = float(np.clip(-0.4 * lateral - 0.8 * heading, -1.0, 1.0))
    return np.array([throttle, 0.0, steer], dtype=np.float32)


class HighLevelSpeed(gym.Wrapper):
    def __init__(self, env, h=H):
        super().__init__(env)
        self.h = h
        self.action_space = gym.spaces.Discrete(len(TARGETS))
        self._target = 6.0
        self._left = 0

    def reset(self, **kwargs):
        obs, info = self.env.reset(**kwargs)
        self._obs = obs
        self._target = 6.0
        self._left = 0
        return obs, info

    def step(self, action):
        self._target = float(TARGETS[int(action)])
        total_r = 0.0
        obs = None
        info = {}
        done = False
        for _ in range(self.h):
            obs, r, term, trunc, info = self.env.step(base_action(self._obs, self._target))
            self._obs = obs
            total_r += r
            done = bool(term or trunc)
            if done:
                break
        return obs, total_r, done, False, info


def eval_policy(model=None, fixed=None, episodes=EVAL_EPISODES, seed0=123):
    rets, progs, speeds, lats = [], [], [], []
    fixed_a = None if fixed is None else int(np.argmin(np.abs(TARGETS - fixed)))
    for ep in range(episodes):
        env = HighLevelSpeed(IVFCBellEnv(seed=seed0 + ep))
        obs, _ = env.reset(seed=seed0 + ep)
        done = False
        ret = 0.0
        while not done:
            if model is None:
                action = fixed_a
            else:
                action = int(model.predict(obs, deterministic=True)[0])
            obs, r, term, trunc, info = env.step(action)
            ret += r
            done = bool(term or trunc)
        rets.append(ret)
        progs.append(float(info.get("progress", 0.0)))
        speeds.append(float(info.get("speed", 0.0)))
        lats.append(abs(float(info.get("lateral", 0.0))))
    return dict(reward=float(np.mean(rets)), progress=float(np.mean(progs)),
                speed=float(np.mean(speeds)), lat=float(np.mean(lats)))


def make_env(seed=0):
    return HighLevelSpeed(IVFCBellEnv(seed=seed))


def main():
    t0 = time.time()
    for target in [4.0, 6.0, 8.0]:
        m = eval_policy(fixed=target)
        print(f"HRL_FIXED target={target} {m}", flush=True)

    results = []
    for seed in SEEDS:
        np.random.seed(seed)
        vec = DummyVecEnv([lambda: make_env(seed)])
        model = PPO("MlpPolicy", vec, verbose=0, seed=seed, device="cpu",
                    n_steps=512, batch_size=256, n_epochs=10, gamma=0.98,
                    gae_lambda=0.95, clip_range=0.2, ent_coef=0.01,
                    learning_rate=3e-4)
        model.learn(total_timesteps=TOTAL_STEPS, progress_bar=False)
        m = eval_policy(model=model)
        results.append(m["reward"])
        print(f"HRL_HIGH_RESULT seed={seed} {m} wall_s={time.time()-t0:.1f}", flush=True)
    print(f"HRL_HIGH_DONE mean_reward={float(np.mean(results)):.2f} "
          f"n={len(results)} wall_s={time.time()-t0:.1f}", flush=True)


if __name__ == "__main__":
    main()
