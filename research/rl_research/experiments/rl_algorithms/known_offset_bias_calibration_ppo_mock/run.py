"""CPU smoke: known start-offset correction for reset bias calibration.

Round 90 showed reset calibration fails when calibration starts are offset.
This run tests the fix: if the start pose is known (map/localization), subtract
it from calibration samples before estimating sensor bias. Then subtract only
the estimated bias.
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
SCENARIOS = [
    ("lat+0.5/off0", 0.5, 0.0, 0.0, 0.0),
    ("lat+0.5/off+0.2", 0.5, 0.0, 0.2, 0.0),
    ("lat+0.5/off-0.2", 0.5, 0.0, -0.2, 0.0),
    ("lat+0.5/off+0.5", 0.5, 0.0, 0.5, 0.0),
    ("lat+0.5/off-0.5", 0.5, 0.0, -0.5, 0.0),
    ("head+0.1/off0", 0.0, 0.1, 0.0, 0.0),
    ("head+0.1/off+0.05", 0.0, 0.1, 0.0, 0.05),
    ("head+0.1/off-0.05", 0.0, 0.1, 0.0, -0.05),
    ("head+0.1/off+0.1", 0.0, 0.1, 0.0, 0.1),
    ("head+0.1/off-0.1", 0.0, 0.1, 0.0, -0.1),
    ("both/off0", 0.5, 0.1, 0.0, 0.0),
    ("both/off+0.2+0.05", 0.5, 0.1, 0.2, 0.05),
    ("both/off-0.2-0.05", 0.5, 0.1, -0.2, -0.05),
]
CALIB_K = 10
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
                 lat_est=0.0, head_est=0.0,
                 start_lat=0.0, start_head=0.0, seed=0):
        super().__init__(env)
        self.lat_bias = float(lat_bias)
        self.head_bias = float(head_bias)
        self.lat_est = float(lat_est)
        self.head_est = float(head_est)
        self.start_lat = float(start_lat)
        self.start_head = float(start_head)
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
        if self.start_lat or self.start_head:
            state = self.env.unwrapped._state
            state["lateral"] += self.start_lat
            state["heading"] += self.start_head
            obs = self.env.unwrapped._obs()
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


def estimate_bias(lat_bias, head_bias, start_lat, start_head,
                  known_offset, k=CALIB_K, seed0=CALIB_SEED0):
    lat_vals, head_vals = [], []
    for i in range(k):
        env = BiasCalibWrapper(IVFCBellEnv(seed=seed0 + i),
                               lat_bias=lat_bias, head_bias=head_bias,
                               start_lat=start_lat, start_head=start_head,
                               seed=seed0 + i)
        obs, _ = env.reset(seed=seed0 + i)
        lat = float(obs[1])
        head = float(obs[2])
        if known_offset:
            lat -= start_lat
            head -= start_head
        lat_vals.append(lat)
        head_vals.append(head)
    return float(np.mean(lat_vals)), float(np.mean(head_vals))


def eval_policy(model, lat_bias, head_bias, start_lat, start_head,
                lat_est, head_est, episodes=EVAL_EPISODES, seed0=EVAL_SEED0):
    rets, progresses = [], []
    arrivals = offroads = 0
    for ep in range(episodes):
        env = BiasCalibWrapper(IVFCBellEnv(seed=seed0 + ep),
                               lat_bias=lat_bias, head_bias=head_bias,
                               lat_est=lat_est, head_est=head_est,
                               start_lat=start_lat, start_head=start_head,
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
        for name, lat_bias, head_bias, start_lat, start_head in SCENARIOS:
            unknown = estimate_bias(lat_bias, head_bias, start_lat, start_head,
                                    known_offset=False)
            known = estimate_bias(lat_bias, head_bias, start_lat, start_head,
                                  known_offset=True)
            methods = [
                ("no_calib", 0.0, 0.0),
                ("oracle", lat_bias, head_bias),
                ("reset10_unknown", *unknown),
                ("reset10_known", *known),
            ]
            print(f"KNOWN_OFFSET_EST seed={seed} scenario={name} "
                  f"unknown=({unknown[0]:.4f},{unknown[1]:.4f}) "
                  f"known=({known[0]:.4f},{known[1]:.4f})", flush=True)
            for method, lat_est, head_est in methods:
                r, rs, p, arr, off = eval_policy(
                    model, lat_bias, head_bias, start_lat, start_head,
                    lat_est, head_est)
                print(f"KNOWN_OFFSET_RESULT seed={seed} scenario={name} "
                      f"method={method} reward={r:.1f} std={rs:.1f} "
                      f"progress={p:.1f} arrivals={arr} offroads={off}",
                      flush=True)
        print(f"KNOWN_OFFSET_DONE seed={seed} wall_s={time.time()-t0:.1f}",
              flush=True)
    print(f"KNOWN_OFFSET_ALL_DONE wall_s={time.time()-t0:.1f}", flush=True)


if __name__ == "__main__":
    main()
