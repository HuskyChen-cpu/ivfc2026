"""Collect strong-PPO expert residual transitions for Cal-QL offline-to-online.

Run with envs/rl_smoke (SB3). Saves expert_seed{0,1}.npz for
offline_to_online_calql_mock/run.py DATA_MODE=expert.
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
DATA_EPISODES = 30
EVAL_EPISODES = 10


def base_action(obs):
    speed, lateral, heading, target_speed = obs[0], obs[1], obs[2], obs[3]
    throttle = float(np.clip(0.45 + 0.25 * (target_speed - speed), 0.0, 1.0))
    steer = float(np.clip(-0.4 * lateral - 0.8 * heading, -1.0, 1.0))
    return np.array([throttle, 0.0, steer], dtype=np.float32)


class ResidualWrapper(gym.Wrapper):
    def __init__(self, env):
        super().__init__(env)
        self.action_space = gym.spaces.Box(-1.0, 1.0, shape=(3,), dtype=np.float32)
        self._obs = None

    def reset(self, **kwargs):
        obs, info = self.env.reset(**kwargs)
        self._obs = obs
        return obs, info

    def step(self, residual):
        base = base_action(self._obs)
        action = base + ALPHA * np.asarray(residual, dtype=np.float32)
        action[0] = np.clip(action[0], 0.0, 1.0)
        action[1] = np.clip(action[1], 0.0, 1.0)
        action[2] = np.clip(action[2], -1.0, 1.0)
        obs, reward, terminated, truncated, info = self.env.step(action)
        self._obs = obs
        return obs, reward, terminated, truncated, info


def train_expert(seed):
    np.random.seed(seed)
    vec = DummyVecEnv([lambda: ResidualWrapper(IVFCBellEnv(seed=seed))])
    model = PPO(
        "MlpPolicy", vec, verbose=0, seed=seed, device="cpu",
        n_steps=512, batch_size=256, n_epochs=10, gamma=0.98,
        gae_lambda=0.95, clip_range=0.2, ent_coef=0.01, learning_rate=3e-4,
    )
    model.learn(total_timesteps=50_000, progress_bar=False)
    return model


def eval_expert(model, episodes=EVAL_EPISODES, seed0=2000):
    rets, progresses = [], []
    arrivals = offroads = 0
    for ep in range(episodes):
        env = ResidualWrapper(IVFCBellEnv(seed=seed0 + ep))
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
    return float(np.mean(rets)), float(np.mean(progresses)), arrivals, offroads


def collect(model, seed, episodes=DATA_EPISODES):
    observations, actions, rewards, terminals = [], [], [], []
    for ep in range(episodes):
        env = ResidualWrapper(IVFCBellEnv(seed=seed * 10_000 + ep))
        obs, _ = env.reset(seed=seed * 10_000 + ep)
        rng = np.random.default_rng(seed * 10_000 + ep)
        done = False
        while not done:
            expert_action, _ = model.predict(obs, deterministic=True)
            if rng.random() < 0.7:
                residual = np.asarray(expert_action, dtype=np.float32)
            else:
                residual = np.clip(
                    np.asarray(expert_action, dtype=np.float32)
                    + rng.normal(0.0, 0.1, size=3), -1.0, 1.0
                ).astype(np.float32)
            next_obs, reward, terminated, truncated, info = env.step(residual)
            observations.append(obs)
            actions.append(residual)
            rewards.append(reward)
            done = bool(terminated or truncated)
            terminals.append(done)
            obs = next_obs
    return (np.stack(observations).astype(np.float32),
            np.stack(actions).astype(np.float32),
            np.asarray(rewards, dtype=np.float32),
            np.asarray(terminals, dtype=np.float32))


def main():
    t0 = time.time()
    seeds = [int(s) for s in os.environ.get("SEEDS", "0,1").split(",")]
    for seed in seeds:
        t1 = time.time()
        model = train_expert(seed)
        expert_ret, expert_prog, arr, off = eval_expert(model)
        obs, acts, rews, terms = collect(model, seed)
        np.savez_compressed(HERE / f"expert_seed{seed}.npz",
                            observations=obs, actions=acts,
                            rewards=rews, terminals=terms)
        print(f"EXPERT_RESULT seed={seed} expert_eval={expert_ret:.1f} "
              f"expert_progress={expert_prog:.1f} arrivals={arr} offroads={off} "
              f"transitions={len(obs)} wall_s={time.time()-t1:.1f}", flush=True)
    print(f"EXPERT_ALL_DONE wall_s={time.time()-t0:.1f}", flush=True)


if __name__ == "__main__":
    main()
