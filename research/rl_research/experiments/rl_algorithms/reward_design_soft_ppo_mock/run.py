"""CPU smoke: CaRL-style simple reward with tighter soft constraints.

Compare shaped / simple / mult_lat (threshold .5) / mult_all (lat .5, speed 6.5,
steer .05). Train clean residual PPO alpha=.15, 3 seeds; evaluate task and
comfort metrics. Synthetic mock only; not CARLA.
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
MODES = ["shaped", "simple", "mult_lat", "mult_all"]
EVAL_EPISODES = 20
EVAL_SEED0 = 123


def base_action(obs):
    speed, lateral, heading, target_speed = obs[0], obs[1], obs[2], obs[3]
    throttle = float(np.clip(0.45 + 0.25 * (target_speed - speed), 0.0, 1.0))
    steer = float(np.clip(-0.4 * lateral - 0.8 * heading, -1.0, 1.0))
    return np.array([throttle, 0.0, steer], dtype=np.float32)


class RewardWrapper(gym.Wrapper):
    def __init__(self, env, mode="shaped"):
        super().__init__(env)
        self.mode = mode
        self.action_space = gym.spaces.Box(-1.0, 1.0, shape=(3,), dtype=np.float32)
        self._obs = None
        self._prev_progress = 0.0

    def reset(self, **kwargs):
        obs, info = self.env.reset(**kwargs)
        self._obs = obs
        self._prev_progress = float(info.get("progress", 0.0))
        return obs, info

    def _rewrite(self, reward, info):
        if self.mode == "shaped":
            return reward
        progress = float(info["progress"])
        delta = progress - self._prev_progress
        self._prev_progress = progress
        terminal = -1.0 * float(info["off_road"]) + 1.0 * float(info["arrival"])
        if self.mode == "simple":
            return delta + terminal
        lat_v = float(np.clip((abs(info["lateral"]) - 0.5) / 1.5, 0.0, 1.0))
        if self.mode == "mult_lat":
            return delta * (1.0 - 0.5 * lat_v) + terminal
        if self.mode == "mult_all":
            speed_v = float(np.clip((info["speed"] - 6.5) / 3.0, 0.0, 1.0))
            steer_v = float(np.clip((abs(info["steer"]) - 0.05) / 0.2, 0.0, 1.0))
            return (delta * (1.0 - 0.5 * lat_v - 0.2 * speed_v - 0.2 * steer_v)
                    + terminal)
        raise ValueError(self.mode)

    def step(self, residual):
        base = base_action(self._obs)
        action = base + ALPHA * np.asarray(residual, dtype=np.float32)
        action[0] = np.clip(action[0], 0.0, 1.0)
        action[1] = np.clip(action[1], 0.0, 1.0)
        action[2] = np.clip(action[2], -1.0, 1.0)
        obs, reward, terminated, truncated, info = self.env.step(action)
        self._obs = obs
        return obs, self._rewrite(reward, info), terminated, truncated, info


def train_ppo(seed, mode):
    np.random.seed(seed)
    vec = DummyVecEnv([lambda: RewardWrapper(IVFCBellEnv(seed=seed), mode)])
    model = PPO(
        "MlpPolicy", vec, verbose=0, seed=seed, device="cpu",
        n_steps=512, batch_size=256, n_epochs=10, gamma=0.98,
        gae_lambda=0.95, clip_range=0.2, ent_coef=0.01, learning_rate=3e-4,
    )
    model.learn(total_timesteps=50_000, progress_bar=False)
    return model


def eval_policy(model, mode, episodes=EVAL_EPISODES, seed0=EVAL_SEED0):
    rets, progresses, speeds, lats, steers = [], [], [], [], []
    arrivals = offroads = 0
    for ep in range(episodes):
        env = RewardWrapper(IVFCBellEnv(seed=seed0 + ep), mode)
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
    return (float(np.mean(rets)), float(np.mean(progresses)), arrivals, offroads,
            float(np.mean(speeds)), float(np.mean(lats)), float(np.mean(steers)))


def main():
    t0 = time.time()
    seeds = [int(s) for s in os.environ.get("SEEDS", "0,1,2").split(",")]
    for seed in seeds:
        for mode in MODES:
            model = train_ppo(seed, mode)
            r, p, arr, off, spd, lat, steer = eval_policy(model, mode)
            print(f"SOFT_REWARD_RESULT seed={seed} mode={mode} reward={r:.1f} "
                  f"progress={p:.1f} arrivals={arr} offroads={off} "
                  f"speed={spd:.2f} abs_lat={lat:.3f} abs_steer={steer:.3f}",
                  flush=True)
        print(f"SOFT_REWARD_DONE seed={seed} wall_s={time.time()-t0:.1f}",
              flush=True)
    print(f"SOFT_REWARD_ALL_DONE wall_s={time.time()-t0:.1f}", flush=True)


if __name__ == "__main__":
    main()
