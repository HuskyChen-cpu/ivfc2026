"""CPU smoke: dynamics-parameter sensitivity matrix for nominal residual PPO.

Train a nominal residual PPO (alpha=.15, 50k) at the mock defaults, then
evaluate it under one-parameter-at-a-time changes:

  - drag         0.15 -> {0.075, 0.105, 0.15, 0.195, 0.30}
  - max_accel    3.0  -> {1.5, 2.1, 3.0, 3.9, 4.5}
  - max_decel    5.0  -> {2.5, 3.5, 5.0, 6.5, 7.5}
  - steer_gain   1.0  -> {0.7, 0.85, 1.0, 1.15, 1.3}

Also test three combined conditions (low / high / worst).  The goal is a
sensitivity ranking: which parameters actually deserve RMA adaptation?
Synthetic mock only; not CARLA.  CPU-only.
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

ALPHA = 0.15
TRAIN_STEPS = int(os.environ.get("TRAIN_STEPS", "50000"))
EVAL_EPISODES = 20
EVAL_SEED0 = 123
NOMINAL = dict(drag=0.15, max_accel=3.0, max_decel=5.0, steer_gain=1.0)

PARAMS = {
    "drag": [0.075, 0.105, 0.150, 0.195, 0.300],
    "accel": [1.5, 2.1, 3.0, 3.9, 4.5],
    "decel": [2.5, 3.5, 5.0, 6.5, 7.5],
    "steer": [0.70, 0.85, 1.00, 1.15, 1.30],
}
KEY_MAP = {
    "drag": "drag",
    "accel": "max_accel",
    "decel": "max_decel",
    "steer": "steer_gain",
}
COMBOS = {
    "combo_low": dict(drag=0.105, max_accel=2.1, max_decel=3.5, steer_gain=0.85),
    "combo_high": dict(drag=0.195, max_accel=3.9, max_decel=6.5, steer_gain=1.15),
    "combo_worst": dict(drag=0.300, max_accel=1.5, max_decel=2.5, steer_gain=1.30),
}


def base_action(obs):
    speed, lateral, heading, target_speed = obs[0], obs[1], obs[2], obs[3]
    throttle = float(np.clip(0.45 + 0.25 * (target_speed - speed), 0.0, 1.0))
    steer = float(np.clip(-0.4 * lateral - 0.8 * heading, -1.0, 1.0))
    return np.array([throttle, 0.0, steer], dtype=np.float32)


class SensitivityWrapper(gym.Wrapper):
    def __init__(self, env, drag=0.15, max_accel=3.0, max_decel=5.0,
                 steer_gain=1.0):
        super().__init__(env)
        self.drag = float(drag)
        self.max_accel = float(max_accel)
        self.max_decel = float(max_decel)
        self.steer_gain = float(steer_gain)
        self.action_space = gym.spaces.Box(-1.0, 1.0, shape=(3,), dtype=np.float32)
        self._obs = None

    def _apply_cfg(self):
        cfg = self.env.cfg
        cfg.drag = self.drag
        cfg.max_accel = self.max_accel
        cfg.max_decel = self.max_decel

    def reset(self, **kwargs):
        self._apply_cfg()
        obs, info = self.env.reset(**kwargs)
        self._obs = obs
        return obs, info

    def step(self, residual):
        base = base_action(self._obs)
        action = base + ALPHA * np.asarray(residual, dtype=np.float32)
        action[0] = np.clip(action[0], 0.0, 1.0)
        action[1] = np.clip(action[1], 0.0, 1.0)
        action[2] = np.clip(action[2], -1.0, 1.0)
        action[2] = float(np.clip(action[2] * self.steer_gain, -1.0, 1.0))
        obs, reward, terminated, truncated, info = self.env.step(action)
        self._obs = obs
        return obs, reward, terminated, truncated, info


def train_nominal(seed):
    np.random.seed(seed)
    vec = DummyVecEnv([lambda: SensitivityWrapper(IVFCBellEnv(seed=seed))])
    model = PPO(
        "MlpPolicy", vec, verbose=0, seed=seed, device="cpu",
        n_steps=512, batch_size=256, n_epochs=10, gamma=0.98,
        gae_lambda=0.95, clip_range=0.2, ent_coef=0.01, learning_rate=3e-4,
    )
    model.learn(total_timesteps=TRAIN_STEPS, progress_bar=False)
    return model


def eval_policy(model, params, episodes=EVAL_EPISODES, seed0=EVAL_SEED0):
    rets, progresses, speeds, lats, steers = [], [], [], [], []
    arrivals = offroads = 0
    for ep in range(episodes):
        env = SensitivityWrapper(IVFCBellEnv(seed=seed0 + ep), **params)
        obs, _ = env.reset(seed=seed0 + ep)
        ret, done = 0.0, False
        ep_speed, ep_lat, ep_steer = [], [], []
        while not done:
            action, _ = model.predict(obs, deterministic=True)
            obs, reward, terminated, truncated, info = env.step(action)
            ret += reward
            ep_speed.append(info["speed"])
            ep_lat.append(abs(info["lateral"]))
            ep_steer.append(abs(info["steer"]))
            done = bool(terminated or truncated)
        rets.append(ret)
        progresses.append(info["progress"])
        speeds.append(np.mean(ep_speed))
        lats.append(np.mean(ep_lat))
        steers.append(np.mean(ep_steer))
        arrivals += int(info["arrival"])
        offroads += int(info["off_road"])
    return (float(np.mean(rets)), float(np.mean(progresses)),
            arrivals, offroads, float(np.mean(speeds)),
            float(np.mean(lats)), float(np.mean(steers)))


def conditions():
    out = []
    for name, values in PARAMS.items():
        key = KEY_MAP[name]
        for v in values:
            params = dict(NOMINAL)
            params[key] = v
            out.append((f"{name}_{v:.3f}", params))
    for label, params in COMBOS.items():
        out.append((label, params))
    return out


def main():
    t0 = time.time()
    seeds = [int(s) for s in os.environ.get("SEEDS", "0,1,2").split(",")]
    models = {}
    for seed in seeds:
        models[seed] = train_nominal(seed)
        print(f"SENS_PPO seed={seed} wall_s={time.time()-t0:.1f}", flush=True)

    conds = conditions()
    for seed in seeds:
        model = models[seed]
        for label, params in conds:
            r, p, arr, off, spd, lat, steer = eval_policy(model, params)
            print(f"SENS_RESULT seed={seed} cond={label} reward={r:.1f} "
                  f"progress={p:.1f} arrivals={arr} offroads={off} "
                  f"speed={spd:.2f} abs_lat={lat:.3f} "
                  f"abs_steer={steer:.3f}", flush=True)
        print(f"SENS_SEED_DONE seed={seed} wall_s={time.time()-t0:.1f}",
              flush=True)
    print(f"SENS_ALL_DONE wall_s={time.time()-t0:.1f}", flush=True)


if __name__ == "__main__":
    main()
