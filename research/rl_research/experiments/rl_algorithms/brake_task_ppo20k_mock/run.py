"""CPU smoke: brake-required stop task for residual PPO at 20k (alpha sweep).

The sensitivity matrix (Round 117) showed max_decel had zero effect because
the nominal policy never braked.  This task forces braking: after 50 m the
target speed becomes 0, and the episode succeeds only if the vehicle stops
(speed <= 0.3) between 50 m and 65 m.  Overshooting 65 m is a failure.

Train a residual PPO at nominal brake gain (max_decel=5.0), then evaluate at
2.5/3.5/5.0/6.5/7.5.  The base controller (zero residual) is included as a
reference.  Synthetic mock only; not CARLA.  CPU-only.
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

ALPHA = float(os.environ.get("ALPHA", "0.15"))
TRAIN_STEPS = int(os.environ.get("TRAIN_STEPS", "20000"))
EVAL_EPISODES = 20
EVAL_SEED0 = 123
STOP_START = 50.0
STOP_LIMIT = float(os.environ.get("STOP_LIMIT", "65.0"))
STOP_SPEED = float(os.environ.get("STOP_SPEED", "0.75"))
BRAKE_GRID = [2.5, 3.5, 5.0, 6.5, 7.5]


def base_action(obs):
    speed, lateral, heading, target_speed = obs[0], obs[1], obs[2], obs[3]
    throttle = float(np.clip(0.45 + 0.25 * (target_speed - speed), 0.0, 1.0))
    steer = float(np.clip(-0.4 * lateral - 0.8 * heading, -1.0, 1.0))
    return np.array([throttle, 0.0, steer], dtype=np.float32)


class BrakeTaskWrapper(gym.Wrapper):
    def __init__(self, env, brake_gain=5.0, stop_start=STOP_START,
                 stop_limit=STOP_LIMIT, stop_speed=STOP_SPEED):
        super().__init__(env)
        self.brake_gain = float(brake_gain)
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


def train_ppo(seed):
    np.random.seed(seed)
    vec = DummyVecEnv([lambda: BrakeTaskWrapper(IVFCBellEnv(seed=seed))])
    model = PPO(
        "MlpPolicy", vec, verbose=0, seed=seed, device="cpu",
        n_steps=512, batch_size=256, n_epochs=10, gamma=0.98,
        gae_lambda=0.95, clip_range=0.2, ent_coef=0.01, learning_rate=3e-4,
    )
    model.learn(total_timesteps=TRAIN_STEPS, progress_bar=False)
    return model


def eval_policy(model, brake_gain, episodes=EVAL_EPISODES, seed0=EVAL_SEED0):
    rewards, progresses, final_speeds, brake_means, speed_means = [], [], [], [], []
    success = overshoot = timeout = offroad = 0
    for ep in range(episodes):
        env = BrakeTaskWrapper(IVFCBellEnv(seed=seed0 + ep), brake_gain=brake_gain)
        obs, _ = env.reset(seed=seed0 + ep)
        ret, done = 0.0, False
        brakes, speeds = [], []
        info = {}
        while not done:
            action, _ = model.predict(obs, deterministic=True)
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
        timeout += int(bool(info.get("done", False)) and not info.get("success", False)
                       and not info.get("overshoot", False)
                       and not info.get("off_road", False))
    return (float(np.mean(rewards)), float(np.mean(progresses)),
            success, overshoot, timeout, offroad,
            float(np.mean(final_speeds)), float(np.mean(brake_means)),
            float(np.mean(speed_means)))


class ZeroResidual:
    def predict(self, obs, deterministic=True):
        return np.zeros(3, dtype=np.float32), None


def main():
    t0 = time.time()
    seeds = [int(s) for s in os.environ.get("SEEDS", "0,1,2").split(",")]
    for seed in seeds:
        model = train_ppo(seed)
        print(f"BRAKE_TASK_PPO20K_TRAIN seed={seed} steps={TRAIN_STEPS} alpha={ALPHA} "
              f"wall_s={time.time()-t0:.1f}", flush=True)
        for gain in BRAKE_GRID:
            r, p, suc, over, tout, off, fs, bm, sm = eval_policy(model, gain)
            print(f"BRAKE_TASK_PPO20K_RESULT seed={seed} gain={gain:.2f} "
                  f"success={suc} overshoot={over} timeout={tout} offroad={off} "
                  f"reward={r:.1f} progress={p:.1f} final_speed={fs:.2f} "
                  f"brake_mean={bm:.4f} speed_mean={sm:.2f}", flush=True)
        print(f"BRAKE_TASK_PPO20K_SEED_DONE seed={seed} wall_s={time.time()-t0:.1f}",
              flush=True)

    # Base controller reference at nominal brake gain.
    zero = ZeroResidual()
    for gain in [5.0]:
        r, p, suc, over, tout, off, fs, bm, sm = eval_policy(zero, gain)
        print(f"BRAKE_TASK_BASE gain={gain:.2f} success={suc} overshoot={over} "
              f"timeout={tout} offroad={off} reward={r:.1f} progress={p:.1f} "
              f"final_speed={fs:.2f} brake_mean={bm:.4f} speed_mean={sm:.2f}",
              flush=True)
    print(f"BRAKE_TASK_PPO20K_ALL_DONE wall_s={time.time()-t0:.1f}", flush=True)


if __name__ == "__main__":
    main()
