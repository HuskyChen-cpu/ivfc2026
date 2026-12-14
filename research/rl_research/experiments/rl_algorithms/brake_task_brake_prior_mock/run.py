"""CPU smoke: brake prior / fixed rule for the brake-required stop task.

Round 147 showed PPO is seed-bimodal: at 20k only 2/5 seeds learn to brake,
at 50k seed4 still never brakes (brake_mean=0).  This probe asks two questions:

1. Rule-only: if after 50 m we simply add a fixed brake command (no RL), can
   the task be solved across brake gains?  If yes, seed4's failure is mostly
   exploration/action-prior, and a rule fallback is a strong baseline.
2. PPO with brake prior: does adding the same fixed brake after 50 m make PPO
   reliable at 20k, or does the policy just cancel the prior?

Synthetic mock only; CPU-only.  Not CARLA.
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

ALPHA = float(os.environ.get("ALPHA", "0.25"))
TRAIN_STEPS = int(os.environ.get("TRAIN_STEPS", "20000"))
EVAL_EPISODES = 20
EVAL_SEED0 = 123
STOP_START = 50.0
STOP_LIMIT = float(os.environ.get("STOP_LIMIT", "65.0"))
STOP_SPEED = float(os.environ.get("STOP_SPEED", "0.75"))
BRAKE_GRID = [2.5, 3.5, 5.0, 6.5, 7.5]
BIAS_GRID = [0.0, 0.1, 0.25, 0.5, 0.75]


def base_action(obs):
    speed, lateral, heading, target_speed = obs[0], obs[1], obs[2], obs[3]
    throttle = float(np.clip(0.45 + 0.25 * (target_speed - speed), 0.0, 1.0))
    steer = float(np.clip(-0.4 * lateral - 0.8 * heading, -1.0, 1.0))
    return np.array([throttle, 0.0, steer], dtype=np.float32)


class BrakeTaskWrapper(gym.Wrapper):
    def __init__(self, env, brake_gain=5.0, brake_bias=0.0,
                 stop_start=STOP_START, stop_limit=STOP_LIMIT,
                 stop_speed=STOP_SPEED):
        super().__init__(env)
        self.brake_gain = float(brake_gain)
        self.brake_bias = float(brake_bias)
        self.stop_start = float(stop_start)
        self.stop_limit = float(stop_limit)
        self.stop_speed = float(stop_speed)
        self.action_space = gym.spaces.Box(-1.0, 1.0, shape=(3,), dtype=np.float32)
        self._obs = None
        self._prev_progress = 0.0
        self._prev_steer = 0.0
        self._done = False

    def _set_cfg(self):
        self.env.cfg.max_decel = self.brake_gain

    def _modify_obs(self, obs):
        obs = np.asarray(obs, dtype=np.float32).copy()
        if self._prev_progress >= self.stop_start:
            obs[3] = 0.0
        return obs

    def reset(self, **kwargs):
        self._set_cfg()
        obs, info = self.env.reset(**kwargs)
        self._prev_progress = 0.0
        self._prev_steer = 0.0
        self._done = False
        self._obs = self._modify_obs(obs)
        return self._obs, info

    def step(self, residual):
        base = base_action(self._obs)
        action = base + ALPHA * np.asarray(residual, dtype=np.float32)
        action[0] = np.clip(action[0], 0.0, 1.0)
        action[1] = np.clip(action[1], 0.0, 1.0)
        action[2] = np.clip(action[2], -1.0, 1.0)
        if self._prev_progress >= self.stop_start and self.brake_bias > 0.0:
            action[1] = np.clip(action[1] + self.brake_bias, 0.0, 1.0)
        obs, reward, terminated, truncated, info = self.env.step(action)
        progress = float(info["progress"])
        speed = float(info["speed"])
        success = (progress >= self.stop_start and speed <= self.stop_speed
                   and not info["off_road"])
        overshoot = (progress > self.stop_limit and not success)
        if progress >= self.stop_start:
            dsteer = abs(float(info["steer"]) - self._prev_steer)
            reward = (0.1 * (progress - self._prev_progress)
                      - 0.5 * speed
                      - 0.2 * abs(info["lateral"])
                      - 0.05 * abs(info["steer"])
                      - 0.05 * dsteer)
        if success:
            reward += 5.0
            terminated = True
        elif overshoot:
            reward -= 5.0
            terminated = True
        elif (terminated or truncated) and not success:
            if info["off_road"] or info["arrival"]:
                reward -= 5.0
        self._prev_progress = progress
        self._prev_steer = float(info["steer"])
        self._done = bool(terminated or truncated)
        self._obs = self._modify_obs(obs)
        info["success"] = success
        info["overshoot"] = overshoot
        info["stop_success"] = success
        info["done"] = self._done
        return self._obs, float(reward), terminated, truncated, info


def eval_policy(policy, brake_gain, brake_bias, episodes=EVAL_EPISODES,
                seed0=EVAL_SEED0):
    rewards, progresses, final_speeds = [], [], []
    brake_means, speed_means = [], []
    success = overshoot = timeout = offroad = 0
    for ep in range(episodes):
        env = BrakeTaskWrapper(IVFCBellEnv(seed=seed0 + ep),
                               brake_gain=brake_gain, brake_bias=brake_bias)
        obs, _ = env.reset(seed=seed0 + ep)
        ret, done = 0.0, False
        brakes, speeds = [], []
        info = {}
        while not done:
            action, _ = policy.predict(obs, deterministic=True)
            obs, reward, terminated, truncated, info = env.step(action)
            ret += reward
            brakes.append(info["brake"])
            speeds.append(info["speed"])
            done = bool(terminated or truncated)
        rewards.append(ret)
        progresses.append(info["progress"])
        final_speeds.append(info["speed"])
        brake_means.append(np.mean(brakes))
        speed_means.append(np.mean(speeds))
        success += int(info.get("success", False))
        overshoot += int(info.get("overshoot", False))
        offroad += int(info.get("off_road", False))
        timeout += int(bool(info.get("done", False))
                       and not info.get("success", False)
                       and not info.get("overshoot", False)
                       and not info.get("off_road", False))
    return (float(np.mean(rewards)), float(np.mean(progresses)),
            success, overshoot, timeout, offroad,
            float(np.mean(final_speeds)), float(np.mean(brake_means)),
            float(np.mean(speed_means)))


class ZeroResidual:
    def predict(self, obs, deterministic=True):
        return np.zeros(3, dtype=np.float32), None


def train_ppo(seed, brake_bias):
    np.random.seed(seed)
    vec = DummyVecEnv([lambda: BrakeTaskWrapper(
        IVFCBellEnv(seed=seed), brake_bias=brake_bias)])
    model = PPO(
        "MlpPolicy", vec, verbose=0, seed=seed, device="cpu",
        n_steps=512, batch_size=256, n_epochs=10, gamma=0.98,
        gae_lambda=0.95, clip_range=0.2, ent_coef=0.01, learning_rate=3e-4,
    )
    model.learn(total_timesteps=TRAIN_STEPS, progress_bar=False)
    return model


def run_rule():
    t0 = time.time()
    zero = ZeroResidual()
    for bias in BIAS_GRID:
        for gain in BRAKE_GRID:
            r, p, suc, over, tout, off, fs, bm, sm = eval_policy(
                zero, gain, bias)
            print(f"BRAKE_PRIOR_RULE bias={bias:.2f} gain={gain:.2f} "
                  f"success={suc} overshoot={over} timeout={tout} offroad={off} "
                  f"reward={r:.1f} progress={p:.1f} final_speed={fs:.2f} "
                  f"brake_mean={bm:.4f} speed_mean={sm:.2f}", flush=True)
    print(f"BRAKE_PRIOR_RULE_DONE wall_s={time.time()-t0:.1f}", flush=True)


def run_ppo(bias):
    t0 = time.time()
    seeds = [int(s) for s in os.environ.get("SEEDS", "0,1,2,3,4").split(",")]
    for seed in seeds:
        model = train_ppo(seed, bias)
        print(f"BRAKE_PRIOR_PPO_TRAIN bias={bias:.2f} seed={seed} "
              f"steps={TRAIN_STEPS} alpha={ALPHA} wall_s={time.time()-t0:.1f}",
              flush=True)
        for gain in BRAKE_GRID:
            r, p, suc, over, tout, off, fs, bm, sm = eval_policy(
                model, gain, bias)
            print(f"BRAKE_PRIOR_PPO bias={bias:.2f} seed={seed} gain={gain:.2f} "
                  f"success={suc} overshoot={over} timeout={tout} offroad={off} "
                  f"reward={r:.1f} progress={p:.1f} final_speed={fs:.2f} "
                  f"brake_mean={bm:.4f} speed_mean={sm:.2f}", flush=True)
        print(f"BRAKE_PRIOR_PPO_SEED_DONE bias={bias:.2f} seed={seed} "
              f"wall_s={time.time()-t0:.1f}", flush=True)
    print(f"BRAKE_PRIOR_PPO_ALL_DONE bias={bias:.2f} "
          f"wall_s={time.time()-t0:.1f}", flush=True)


def main():
    mode = os.environ.get("MODE", "rule").lower()
    if mode == "rule":
        run_rule()
    elif mode == "ppo":
        run_ppo(float(os.environ.get("BIAS", "0.5")))
    else:
        raise SystemExit(f"unknown MODE={mode}")


if __name__ == "__main__":
    main()
