"""CPU smoke: observation noise / action delay robustness of residual PPO.

Strong base + residual PPO alpha=.15 (same as residual_ppo_mock), trained either
clean or with noise+delay augmentation, then evaluated on fixed episodes under:
clean, observation noise (low/med/high), and action delay (1/2/3 steps).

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
BASE_MODE = "strong"
EVAL_EPISODES = 20
EVAL_SEED0 = 123

# scale=1.0 sigmas: speed .3 m/s, lateral .15 m, heading .03 rad,
# prev_steer .05, prev_throttle/brake .05.
NOISE_SIGMAS = np.array([0.3, 0.15, 0.03, 0.0, 0.0, 0.0, 0.05, 0.05, 0.05, 0.0],
                        dtype=np.float32)

CONDITIONS = [
    ("clean", 0.0, 0),
    ("noise_low", 0.5, 0),
    ("noise_med", 1.0, 0),
    ("noise_high", 2.0, 0),
    ("delay_1", 0.0, 1),
    ("delay_2", 0.0, 2),
    ("delay_3", 0.0, 3),
]

TRAIN_MODES = {
    "clean": (0.0, 0),
    "aug_noise_delay": (1.0, 1),
}


def base_action(obs):
    speed, lateral, heading, target_speed = obs[0], obs[1], obs[2], obs[3]
    throttle = float(np.clip(0.45 + 0.25 * (target_speed - speed), 0.0, 1.0))
    steer = float(np.clip(-0.4 * lateral - 0.8 * heading, -1.0, 1.0))
    return np.array([throttle, 0.0, steer], dtype=np.float32)


class RobustResidualWrapper(gym.Wrapper):
    """Noisy observations + delayed executed actions (warmup uses current action)."""

    def __init__(self, env, alpha=ALPHA, noise_scale=0.0, delay=0, seed=0):
        super().__init__(env)
        self.alpha = float(alpha)
        self.noise_scale = float(noise_scale)
        self.delay = int(delay)
        self.action_space = gym.spaces.Box(-1.0, 1.0, shape=(3,), dtype=np.float32)
        self._obs = None
        self._buf = deque()
        self._rng = np.random.default_rng(seed + 10_000)
        self._seed = seed

    def _noisy(self, obs):
        obs = np.asarray(obs, dtype=np.float32).copy()
        if self.noise_scale <= 0.0:
            return obs
        noise = self._rng.normal(0.0, 1.0, size=10).astype(np.float32)
        obs = obs + self.noise_scale * NOISE_SIGMAS * noise
        obs[0] = max(0.0, float(obs[0]))
        obs[6] = float(np.clip(obs[6], -1.0, 1.0))
        obs[7] = float(np.clip(obs[7], 0.0, 1.0))
        obs[8] = float(np.clip(obs[8], 0.0, 1.0))
        return obs

    def reset(self, **kwargs):
        obs, info = self.env.reset(**kwargs)
        seed = kwargs.get("seed", self._seed)
        self._rng = np.random.default_rng(int(seed) + 10_000)
        self._buf.clear()
        self._obs = self._noisy(obs)
        return self._obs, info

    def step(self, residual):
        base = base_action(self._obs)
        action = base + self.alpha * np.asarray(residual, dtype=np.float32)
        action[0] = np.clip(action[0], 0.0, 1.0)
        action[1] = np.clip(action[1], 0.0, 1.0)
        action[2] = np.clip(action[2], -1.0, 1.0)

        self._buf.append(action.astype(np.float32))
        if len(self._buf) > self.delay:
            exec_action = self._buf.popleft()
        else:
            exec_action = action

        obs, reward, terminated, truncated, info = self.env.step(exec_action)
        self._obs = self._noisy(obs)
        return self._obs, reward, terminated, truncated, info


def eval_policy(model, noise_scale, delay, episodes=EVAL_EPISODES, seed0=EVAL_SEED0):
    rets, progresses = [], []
    arrivals = offroads = 0
    for ep in range(episodes):
        env = RobustResidualWrapper(IVFCBellEnv(seed=seed0 + ep), alpha=ALPHA,
                                    noise_scale=noise_scale, delay=delay,
                                    seed=seed0 + ep)
        obs, _ = env.reset(seed=seed0 + ep)
        ret = 0.0
        done = False
        while not done:
            action, _ = model.predict(obs, deterministic=True)
            obs, reward, terminated, truncated, info = env.step(action)
            ret += reward
            done = terminated or truncated
        rets.append(ret)
        progresses.append(info["progress"])
        arrivals += int(info["arrival"])
        offroads += int(info["off_road"])
    return (float(np.mean(rets)), float(np.std(rets)), float(np.mean(progresses)),
            arrivals, offroads)


def eval_base(noise_scale, delay, episodes=EVAL_EPISODES, seed0=EVAL_SEED0):
    rets, progresses = [], []
    arrivals = offroads = 0
    for ep in range(episodes):
        env = RobustResidualWrapper(IVFCBellEnv(seed=seed0 + ep), alpha=ALPHA,
                                    noise_scale=noise_scale, delay=delay,
                                    seed=seed0 + ep)
        obs, _ = env.reset(seed=seed0 + ep)
        ret = 0.0
        done = False
        while not done:
            obs, reward, terminated, truncated, info = env.step(np.zeros(3, dtype=np.float32))
            ret += reward
            done = terminated or truncated
        rets.append(ret)
        progresses.append(info["progress"])
        arrivals += int(info["arrival"])
        offroads += int(info["off_road"])
    return (float(np.mean(rets)), float(np.std(rets)), float(np.mean(progresses)),
            arrivals, offroads)


def train_one(seed, noise_scale, delay):
    np.random.seed(seed)
    vec = DummyVecEnv([lambda: RobustResidualWrapper(
        IVFCBellEnv(seed=seed), alpha=ALPHA, noise_scale=noise_scale,
        delay=delay, seed=seed)])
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
    mode_names = [m.strip() for m in os.environ.get("TRAIN_MODES", "clean,aug_noise_delay").split(",")]

    print("ROBUST_BASE_BEGIN", flush=True)
    base = {}
    for cond, noise, delay in CONDITIONS:
        base[cond] = eval_base(noise, delay)
        r, rs, p, arr, off = base[cond]
        print(f"ROBUST_BASE cond={cond} reward={r:.1f} std={rs:.1f} "
              f"progress={p:.1f} arrivals={arr} offroads={off}", flush=True)
    print("ROBUST_BASE_END", flush=True)

    for mode in mode_names:
        if mode not in TRAIN_MODES:
            raise ValueError(f"unknown train mode: {mode}")
        noise, delay = TRAIN_MODES[mode]
        for seed in seeds:
            model = train_one(seed, noise, delay)
            for cond, cnoise, cdelay in CONDITIONS:
                r, rs, p, arr, off = eval_policy(model, cnoise, cdelay)
                print(f"ROBUST_RESULT train={mode} seed={seed} cond={cond} "
                      f"reward={r:.1f} std={rs:.1f} progress={p:.1f} "
                      f"arrivals={arr} offroads={off}", flush=True)
            print(f"ROBUST_TRAIN_DONE train={mode} seed={seed} wall_s={time.time()-t0:.1f}",
                  flush=True)
    print(f"ROBUST_ALL_DONE wall_s={time.time()-t0:.1f}", flush=True)


if __name__ == "__main__":
    main()
