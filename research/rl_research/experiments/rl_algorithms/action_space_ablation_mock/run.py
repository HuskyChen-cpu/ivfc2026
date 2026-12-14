"""CPU smoke: residual action space 2-D (throttle/steer) vs 3-D (+brake).

The sensitivity/stop experiments showed the nominal speed-tracking policy never
brakes (brake_mean=0).  This ablation removes the unused brake dimension:
2-D action = [res_throttle, res_steer], brake fixed to 0; 3-D is the baseline.
If 2-D matches/improves 3-D, the speed-tracking residual can use a simpler
action space; brake-required tasks still need 3-D.

Recommended comfort+speed reward, alpha=.15, 50k x 3 seeds, 20 eval episodes.
CPU-only; not CARLA.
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
VARIANTS = ["2d", "3d"]


def base_action(obs):
    speed, lateral, heading, target_speed = obs[0], obs[1], obs[2], obs[3]
    throttle = float(np.clip(0.45 + 0.25 * (target_speed - speed), 0.0, 1.0))
    steer = float(np.clip(-0.4 * lateral - 0.8 * heading, -1.0, 1.0))
    return np.array([throttle, 0.0, steer], dtype=np.float32)


class RewardWrapper(gym.Wrapper):
    def __init__(self, env, variant="3d"):
        super().__init__(env)
        self.variant = variant
        dim = 2 if variant == "2d" else 3
        self.action_space = gym.spaces.Box(-1.0, 1.0, shape=(dim,), dtype=np.float32)
        self._obs = None
        self._prev_progress = 0.0
        self._prev_steer = 0.0

    def reset(self, **kwargs):
        obs, info = self.env.reset(**kwargs)
        self._obs = obs
        self._prev_progress = float(info.get("progress", 0.0))
        self._prev_steer = 0.0
        return obs, info

    def step(self, residual):
        residual = np.asarray(residual, dtype=np.float32)
        if self.variant == "2d":
            res3 = np.array([residual[0], 0.0, residual[1]], dtype=np.float32)
        else:
            res3 = residual
        base = base_action(self._obs)
        action = base + ALPHA * res3
        action[0] = np.clip(action[0], 0.0, 1.0)
        action[1] = np.clip(action[1], 0.0, 1.0)
        action[2] = np.clip(action[2], -1.0, 1.0)
        obs, _, terminated, truncated, info = self.env.step(action)
        progress = float(info["progress"])
        dsteer = abs(float(info["steer"]) - self._prev_steer)
        dlg = progress - self._prev_progress
        self._prev_progress = progress
        self._prev_steer = float(info["steer"])
        terminal = -1.0 * float(info["off_road"]) + 1.0 * float(info["arrival"])
        reward = (dlg - 0.2 * abs(info["lateral"])
                  - 0.05 * abs(info["steer"]) - 0.05 * dsteer
                  - 0.2 * abs(info["speed"] - 6.0) + terminal)
        self._obs = obs
        return obs, float(reward), terminated, truncated, info


def train_ppo(seed, variant):
    np.random.seed(seed)
    vec = DummyVecEnv([lambda: RewardWrapper(IVFCBellEnv(seed=seed), variant)])
    model = PPO(
        "MlpPolicy", vec, verbose=0, seed=seed, device="cpu",
        n_steps=512, batch_size=256, n_epochs=10, gamma=0.98,
        gae_lambda=0.95, clip_range=0.2, ent_coef=0.01, learning_rate=3e-4,
    )
    model.learn(total_timesteps=TRAIN_STEPS, progress_bar=False)
    return model


def eval_policy(model, variant, episodes=EVAL_EPISODES, seed0=EVAL_SEED0):
    rets, progresses, speeds, lats, steers = [], [], [], [], []
    brakes, act_diffs = [], []
    arrivals = offroads = 0
    for ep in range(episodes):
        env = RewardWrapper(IVFCBellEnv(seed=seed0 + ep), variant)
        obs, _ = env.reset(seed=seed0 + ep)
        ret, done = 0.0, False
        ep_speed, ep_lat, ep_steer = [], [], []
        prev_a = None
        while not done:
            action, _ = model.predict(obs, deterministic=True)
            obs, reward, terminated, truncated, info = env.step(action)
            ret += reward
            a = np.array([info["throttle"], info["brake"], info["steer"]],
                         dtype=np.float32)
            if prev_a is not None:
                act_diffs.append(float(np.mean(np.abs(a - prev_a))))
            prev_a = a
            brakes.append(info["brake"])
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
            float(np.mean(lats)), float(np.mean(steers)),
            float(np.mean(brakes)), float(np.mean(act_diffs)))


def main():
    t0 = time.time()
    seeds = [int(s) for s in os.environ.get("SEEDS", "0,1,2").split(",")]
    for seed in seeds:
        for variant in VARIANTS:
            model = train_ppo(seed, variant)
            r, p, arr, off, spd, lat, steer, brake, ad = eval_policy(model, variant)
            print(f"ACTION_RESULT seed={seed} variant={variant} reward={r:.1f} "
                  f"progress={p:.1f} arrivals={arr} offroads={off} "
                  f"speed={spd:.2f} abs_lat={lat:.3f} abs_steer={steer:.3f} "
                  f"brake_mean={brake:.4f} act_diff={ad:.4f}", flush=True)
        print(f"ACTION_SEED_DONE seed={seed} wall_s={time.time()-t0:.1f}",
              flush=True)
    print(f"ACTION_ALL_DONE wall_s={time.time()-t0:.1f}", flush=True)


if __name__ == "__main__":
    main()
