"""CPU smoke: train residual PPO with action delay, evaluate across delays.

Clean-trained results are in residual_ppo_robustness_mock (Round 65). Here we
only train delay=2 and delay=3 policies and compare them at eval delays 0-3.
Synthetic mock only; not CARLA.
"""
import os
import sys
import time
from collections import deque
from pathlib import Path

import gymnasium as gym
import numpy as np
from stable_baselines3 import PPO
from stable_baselines3.common.vec_env import DummyVecEnv

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "mock_ivfc_env"))
from ivfc_mock_env import IVFCBellEnv  # noqa: E402

ALPHA = 0.15
EVAL_DELAYS = [0, 1, 2, 3]
EVAL_EPISODES = 20
EVAL_SEED0 = 123


def base_action(obs):
    speed, lateral, heading, target_speed = obs[0], obs[1], obs[2], obs[3]
    throttle = float(np.clip(0.45 + 0.25 * (target_speed - speed), 0.0, 1.0))
    steer = float(np.clip(-0.4 * lateral - 0.8 * heading, -1.0, 1.0))
    return np.array([throttle, 0.0, steer], dtype=np.float32)


class DelayResidualWrapper(gym.Wrapper):
    """Residual action delay; warmup executes the current action."""

    def __init__(self, env, delay=0):
        super().__init__(env)
        self.delay = int(delay)
        self.action_space = gym.spaces.Box(-1.0, 1.0, shape=(3,), dtype=np.float32)
        self._obs = None
        self._buf = deque()

    def reset(self, **kwargs):
        obs, info = self.env.reset(**kwargs)
        self._obs = obs
        self._buf.clear()
        return obs, info

    def step(self, residual):
        base = base_action(self._obs)
        action = base + ALPHA * np.asarray(residual, dtype=np.float32)
        action[0] = np.clip(action[0], 0.0, 1.0)
        action[1] = np.clip(action[1], 0.0, 1.0)
        action[2] = np.clip(action[2], -1.0, 1.0)
        self._buf.append(action.astype(np.float32))
        if len(self._buf) > self.delay:
            exec_action = self._buf.popleft()
        else:
            exec_action = action
        obs, reward, terminated, truncated, info = self.env.step(exec_action)
        self._obs = obs
        return obs, reward, terminated, truncated, info


def eval_policy(model, delay, episodes=EVAL_EPISODES, seed0=EVAL_SEED0):
    rets, progresses = [], []
    arrivals = offroads = 0
    for ep in range(episodes):
        env = DelayResidualWrapper(IVFCBellEnv(seed=seed0 + ep), delay=delay)
        obs, _ = env.reset(seed=seed0 + ep)
        ret = 0.0
        done = False
        while not done:
            action, _ = model.predict(obs, deterministic=True)
            obs, reward, terminated, truncated, info = env.step(action)
            ret += reward
            done = bool(terminated or truncated)
        rets.append(ret)
        progresses.append(info["progress"])
        arrivals += int(info["arrival"])
        offroads += int(info["off_road"])
    return (float(np.mean(rets)), float(np.std(rets)), float(np.mean(progresses)),
            arrivals, offroads)


def train_one(seed, delay):
    np.random.seed(seed)
    vec = DummyVecEnv([lambda: DelayResidualWrapper(IVFCBellEnv(seed=seed), delay=delay)])
    model = PPO(
        "MlpPolicy", vec, verbose=0, seed=seed, device="cpu",
        n_steps=512, batch_size=256, n_epochs=10, gamma=0.98,
        gae_lambda=0.95, clip_range=0.2, ent_coef=0.01, learning_rate=3e-4,
    )
    model.learn(total_timesteps=50_000, progress_bar=False)
    return model


def main():
    t0 = time.time()
    seeds = [int(s) for s in os.environ.get("SEEDS", "0,1,2").split(",")]
    train_delays = [int(d) for d in os.environ.get("TRAIN_DELAYS", "2,3").split(",")]
    for train_delay in train_delays:
        for seed in seeds:
            model = train_one(seed, train_delay)
            for eval_delay in EVAL_DELAYS:
                r, rs, p, arr, off = eval_policy(model, eval_delay)
                print(f"DELAY_RESULT train_delay={train_delay} seed={seed} "
                      f"eval_delay={eval_delay} reward={r:.1f} std={rs:.1f} "
                      f"progress={p:.1f} arrivals={arr} offroads={off}",
                      flush=True)
            print(f"DELAY_TRAIN_DONE train_delay={train_delay} seed={seed} "
                  f"wall_s={time.time()-t0:.1f}", flush=True)
    print(f"DELAY_ALL_DONE wall_s={time.time()-t0:.1f}", flush=True)


if __name__ == "__main__":
    main()
