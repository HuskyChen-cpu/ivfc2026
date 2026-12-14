"""CPU smoke: PPO vs generalized State-Dependent Exploration (gSDE).

Paper: Raffin, Kober, Stulp, "Smooth Exploration for Robotic Reinforcement
Learning", CoRL 2021, arXiv:2005.05719.  gSDE replaces unstructured Gaussian
noise with state-dependent noise resampled every n steps, aiming for smoother
exploration and less wear-and-tear.

We compare PPO-Gaussian / PPO-gSDE(4) / PPO-gSDE(8) on the residual mock with
the recommended additive comfort+speed reward.  Metrics include reward,
speed/lateral/steer, applied-action difference and jerk.  Deterministic eval
of gSDE may look similar to Gaussian because gSDE changes exploration, not
the mean policy; the smoke tests that directly.  CPU-only; not CARLA.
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
VARIANTS = ["gaussian", "gsde4", "gsde8"]


def base_action(obs):
    speed, lateral, heading, target_speed = obs[0], obs[1], obs[2], obs[3]
    throttle = float(np.clip(0.45 + 0.25 * (target_speed - speed), 0.0, 1.0))
    steer = float(np.clip(-0.4 * lateral - 0.8 * heading, -1.0, 1.0))
    return np.array([throttle, 0.0, steer], dtype=np.float32)


class RewardWrapper(gym.Wrapper):
    def __init__(self, env, seed=0):
        super().__init__(env)
        self.action_space = gym.spaces.Box(-1.0, 1.0, shape=(3,), dtype=np.float32)
        self._obs = None
        self._prev_progress = 0.0
        self._prev_steer = 0.0
        self._rng = np.random.default_rng(seed + 999)

    def reset(self, **kwargs):
        obs, info = self.env.reset(**kwargs)
        self._obs = obs
        self._prev_progress = float(info.get("progress", 0.0))
        self._prev_steer = 0.0
        return obs, info

    def step(self, residual):
        base = base_action(self._obs)
        action = base + ALPHA * np.asarray(residual, dtype=np.float32)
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
    vec = DummyVecEnv([lambda: RewardWrapper(IVFCBellEnv(seed=seed), seed=seed)])
    kwargs = {}
    if variant.startswith("gsde"):
        kwargs["use_sde"] = True
        kwargs["sde_sample_freq"] = int(variant[-1])
    model = PPO(
        "MlpPolicy", vec, verbose=0, seed=seed, device="cpu",
        n_steps=512, batch_size=256, n_epochs=10, gamma=0.98,
        gae_lambda=0.95, clip_range=0.2, ent_coef=0.01, learning_rate=3e-4,
        **kwargs,
    )
    model.learn(total_timesteps=TRAIN_STEPS, progress_bar=False)
    return model


def eval_policy(model, episodes=EVAL_EPISODES, seed0=EVAL_SEED0):
    rets, progresses, speeds, lats, steers = [], [], [], [], []
    act_diffs, jerk = [], []
    arrivals = offroads = 0
    for ep in range(episodes):
        env = RewardWrapper(IVFCBellEnv(seed=seed0 + ep), seed=seed0 + ep)
        obs, _ = env.reset(seed=seed0 + ep)
        ret, done = 0.0, False
        ep_speed, ep_lat, ep_steer = [], [], []
        prev_a, prev2_a = None, None
        while not done:
            action, _ = model.predict(obs, deterministic=True)
            obs, reward, terminated, truncated, info = env.step(action)
            ret += reward
            a = np.array([info["throttle"], info["brake"], info["steer"]],
                         dtype=np.float32)
            if prev_a is not None:
                act_diffs.append(float(np.mean(np.abs(a - prev_a))))
            if prev2_a is not None:
                jerk.append(float(np.mean(np.abs(a - 2.0 * prev_a + prev2_a))))
            prev2_a, prev_a = prev_a, a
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
            float(np.mean(act_diffs)), float(np.mean(jerk)))


def main():
    t0 = time.time()
    seeds = [int(s) for s in os.environ.get("SEEDS", "0,1,2").split(",")]
    for seed in seeds:
        for variant in VARIANTS:
            model = train_ppo(seed, variant)
            r, p, arr, off, spd, lat, steer, ad, jk = eval_policy(model)
            print(f"SDE_RESULT seed={seed} variant={variant} reward={r:.1f} "
                  f"progress={p:.1f} arrivals={arr} offroads={off} "
                  f"speed={spd:.2f} abs_lat={lat:.3f} abs_steer={steer:.3f} "
                  f"act_diff={ad:.4f} jerk={jk:.4f}", flush=True)
        print(f"SDE_SEED_DONE seed={seed} wall_s={time.time()-t0:.1f}",
              flush=True)
    print(f"SDE_ALL_DONE wall_s={time.time()-t0:.1f}", flush=True)


if __name__ == "__main__":
    main()
