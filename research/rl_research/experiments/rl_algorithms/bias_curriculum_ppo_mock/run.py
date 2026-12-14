"""CPU smoke: bias curriculum for residual PPO.

Stage 1: 10k clean; stage 2: 20k small bias (lat ±.25, head ±.05);
stage 3: 20k full bias (lat ±.5, head ±.1). Evaluate fixed bias grid.
Synthetic mock only; not CARLA.
"""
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

ALPHA = 0.15
CONDITIONS = [
    ("clean", 0.0, 0.0),
    ("lat_+0.2", 0.2, 0.0),
    ("lat_+0.5", 0.5, 0.0),
    ("lat_-0.5", -0.5, 0.0),
    ("head_+0.05", 0.0, 0.05),
    ("head_+0.10", 0.0, 0.10),
    ("head_-0.10", 0.0, -0.10),
]
EVAL_EPISODES = 20
EVAL_SEED0 = 123
STAGES = [(10_000, 0.0, 0.0), (20_000, 0.25, 0.05), (20_000, 0.5, 0.1)]


def base_action(obs):
    speed, lateral, heading, target_speed = obs[0], obs[1], obs[2], obs[3]
    throttle = float(np.clip(0.45 + 0.25 * (target_speed - speed), 0.0, 1.0))
    steer = float(np.clip(-0.4 * lateral - 0.8 * heading, -1.0, 1.0))
    return np.array([throttle, 0.0, steer], dtype=np.float32)


class BiasCurriculumWrapper(gym.Wrapper):
    def __init__(self, env, lat_bias=0.0, head_bias=0.0,
                 randomize=False, lat_range=0.0, head_range=0.0, seed=0):
        super().__init__(env)
        self.lat_bias = float(lat_bias)
        self.head_bias = float(head_bias)
        self.randomize = bool(randomize)
        self.lat_range = float(lat_range)
        self.head_range = float(head_range)
        self._rng = np.random.default_rng(seed + 24680)
        self.action_space = gym.spaces.Box(-1.0, 1.0, shape=(3,), dtype=np.float32)
        self._state_obs = None

    def set_ranges(self, lat_range, head_range):
        self.lat_range = float(lat_range)
        self.head_range = float(head_range)

    def _biased(self, obs):
        obs = np.asarray(obs, dtype=np.float32).copy()
        obs[1] += self.lat_bias
        obs[2] += self.head_bias
        return obs

    def reset(self, **kwargs):
        obs, info = self.env.reset(**kwargs)
        if self.randomize:
            self.lat_bias = float(self._rng.uniform(-self.lat_range, self.lat_range))
            self.head_bias = float(self._rng.uniform(-self.head_range, self.head_range))
        self._state_obs = obs
        return self._biased(obs), info

    def step(self, residual):
        biased = self._biased(self._state_obs)
        base = base_action(biased)
        action = base + ALPHA * np.asarray(residual, dtype=np.float32)
        action[0] = np.clip(action[0], 0.0, 1.0)
        action[1] = np.clip(action[1], 0.0, 1.0)
        action[2] = np.clip(action[2], -1.0, 1.0)
        obs, reward, terminated, truncated, info = self.env.step(action)
        self._state_obs = obs
        return self._biased(obs), reward, terminated, truncated, info


def train_ppo(seed):
    np.random.seed(seed)
    vec = DummyVecEnv([lambda: BiasCurriculumWrapper(
        IVFCBellEnv(seed=seed), randomize=True, seed=seed)])
    model = PPO(
        "MlpPolicy", vec, verbose=0, seed=seed, device="cpu",
        n_steps=512, batch_size=256, n_epochs=10, gamma=0.98,
        gae_lambda=0.95, clip_range=0.2, ent_coef=0.01, learning_rate=3e-4,
    )
    first = True
    for steps, lat_range, head_range in STAGES:
        for env in vec.envs:
            env.set_ranges(lat_range, head_range)
        model.learn(total_timesteps=steps, reset_num_timesteps=first,
                    progress_bar=False)
        first = False
    return model


def eval_policy(model, lat_bias, head_bias, episodes=EVAL_EPISODES, seed0=EVAL_SEED0):
    rets, progresses = [], []
    arrivals = offroads = 0
    for ep in range(episodes):
        env = BiasCurriculumWrapper(IVFCBellEnv(seed=seed0 + ep),
                                    lat_bias=lat_bias, head_bias=head_bias)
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


def main():
    t0 = time.time()
    seeds = [int(s) for s in os.environ.get("SEEDS", "0,1").split(",")]
    for seed in seeds:
        model = train_ppo(seed)
        for cond, lat_bias, head_bias in CONDITIONS:
            r, rs, p, arr, off = eval_policy(model, lat_bias, head_bias)
            print(f"BIAS_CURR_RESULT seed={seed} cond={cond} reward={r:.1f} "
                  f"std={rs:.1f} progress={p:.1f} arrivals={arr} "
                  f"offroads={off}", flush=True)
        print(f"BIAS_CURR_DONE seed={seed} wall_s={time.time()-t0:.1f}", flush=True)
    print(f"BIAS_CURR_ALL_DONE wall_s={time.time()-t0:.1f}", flush=True)


if __name__ == "__main__":
    main()
