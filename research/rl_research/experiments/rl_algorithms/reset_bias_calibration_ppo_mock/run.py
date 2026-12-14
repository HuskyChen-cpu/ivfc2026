"""CPU smoke: reset-based sensor-bias calibration for residual PPO.

Constant lateral/heading bias is not observable from the same channel alone.
This run tests a practical assumption: episodes start near lane center, so the
mean of the first measured lateral/heading over K resets estimates the bias.
Train clean PPO (3 seeds), then evaluate:
    no_calib / oracle / reset-calibration K=1,3,10,30
Conditions: clean, lat +0.5, head +0.1, both.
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

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "mock_ivfc_env"))
from ivfc_mock_env import IVFCBellEnv  # noqa: E402

ALPHA = 0.15
CONDITIONS = [
    ("clean", 0.0, 0.0),
    ("lat_+0.5", 0.5, 0.0),
    ("head_+0.1", 0.0, 0.1),
    ("both", 0.5, 0.1),
]
CALIB_KS = [1, 3, 10, 30]
EVAL_EPISODES = 20
EVAL_SEED0 = 123
CALIB_SEED0 = 9000


def base_action(obs):
    speed, lateral, heading, target_speed = obs[0], obs[1], obs[2], obs[3]
    throttle = float(np.clip(0.45 + 0.25 * (target_speed - speed), 0.0, 1.0))
    steer = float(np.clip(-0.4 * lateral - 0.8 * heading, -1.0, 1.0))
    return np.array([throttle, 0.0, steer], dtype=np.float32)


class BiasCalibWrapper(gym.Wrapper):
    def __init__(self, env, lat_bias=0.0, head_bias=0.0,
                 lat_est=0.0, head_est=0.0, seed=0):
        super().__init__(env)
        self.lat_bias = float(lat_bias)
        self.head_bias = float(head_bias)
        self.lat_est = float(lat_est)
        self.head_est = float(head_est)
        self.action_space = gym.spaces.Box(-1.0, 1.0, shape=(3,), dtype=np.float32)
        self._obs = None
        self._seed = seed

    def _measure(self, obs):
        obs = np.asarray(obs, dtype=np.float32).copy()
        obs[1] += self.lat_bias
        obs[2] += self.head_bias
        return obs

    def _correct(self, obs):
        obs = obs.copy()
        obs[1] -= self.lat_est
        obs[2] -= self.head_est
        return obs

    def reset(self, **kwargs):
        obs, info = self.env.reset(**kwargs)
        self._obs = self._correct(self._measure(obs))
        return self._obs, info

    def step(self, residual):
        base = base_action(self._obs)
        action = base + ALPHA * np.asarray(residual, dtype=np.float32)
        action[0] = np.clip(action[0], 0.0, 1.0)
        action[1] = np.clip(action[1], 0.0, 1.0)
        action[2] = np.clip(action[2], -1.0, 1.0)
        obs, reward, terminated, truncated, info = self.env.step(action)
        self._obs = self._correct(self._measure(obs))
        return self._obs, reward, terminated, truncated, info


def train_ppo(seed):
    np.random.seed(seed)
    vec = DummyVecEnv([lambda: BiasCalibWrapper(IVFCBellEnv(seed=seed), seed=seed)])
    model = PPO(
        "MlpPolicy", vec, verbose=0, seed=seed, device="cpu",
        n_steps=512, batch_size=256, n_epochs=10, gamma=0.98,
        gae_lambda=0.95, clip_range=0.2, ent_coef=0.01, learning_rate=3e-4,
    )
    model.learn(total_timesteps=50_000, progress_bar=False)
    return model


def estimate_bias(lat_bias, head_bias, k, seed0=CALIB_SEED0):
    """Assume true reset lateral/heading are zero-mean; average K resets."""
    lat_vals, head_vals = [], []
    for i in range(k):
        env = BiasCalibWrapper(IVFCBellEnv(seed=seed0 + i),
                               lat_bias=lat_bias, head_bias=head_bias,
                               seed=seed0 + i)
        obs, _ = env.reset(seed=seed0 + i)
        lat_vals.append(float(obs[1]))
        head_vals.append(float(obs[2]))
    return float(np.mean(lat_vals)), float(np.mean(head_vals))


def eval_policy(model, lat_bias, head_bias, lat_est, head_est,
                episodes=EVAL_EPISODES, seed0=EVAL_SEED0):
    rets, progresses = [], []
    arrivals = offroads = 0
    for ep in range(episodes):
        env = BiasCalibWrapper(IVFCBellEnv(seed=seed0 + ep),
                               lat_bias=lat_bias, head_bias=head_bias,
                               lat_est=lat_est, head_est=head_est,
                               seed=seed0 + ep)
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
    seeds = [int(s) for s in os.environ.get("SEEDS", "0,1,2").split(",")]
    for seed in seeds:
        model = train_ppo(seed)
        for cond, lat_bias, head_bias in CONDITIONS:
            methods = [("no_calib", 0.0, 0.0)]
            if lat_bias or head_bias:
                methods.append(("oracle", lat_bias, head_bias))
            for k in CALIB_KS:
                if cond == "clean" and k not in (10,):
                    continue
                lat_est, head_est = estimate_bias(lat_bias, head_bias, k)
                methods.append((f"reset{k}", lat_est, head_est))
                print(f"CALIB_EST seed={seed} cond={cond} k={k} "
                      f"lat_est={lat_est:.4f} head_est={head_est:.4f}", flush=True)
            for method, lat_est, head_est in methods:
                r, rs, p, arr, off = eval_policy(model, lat_bias, head_bias,
                                                 lat_est, head_est)
                print(f"BIAS_CALIB_RESULT seed={seed} cond={cond} method={method} "
                      f"lat_est={lat_est:.4f} head_est={head_est:.4f} "
                      f"reward={r:.1f} std={rs:.1f} progress={p:.1f} "
                      f"arrivals={arr} offroads={off}", flush=True)
        print(f"BIAS_CALIB_DONE seed={seed} wall_s={time.time()-t0:.1f}",
              flush=True)
    print(f"BIAS_CALIB_ALL_DONE wall_s={time.time()-t0:.1f}", flush=True)


if __name__ == "__main__":
    main()
