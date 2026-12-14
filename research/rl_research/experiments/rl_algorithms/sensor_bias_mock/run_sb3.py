"""CPU smoke: PPO / BC under constant lateral or heading sensor bias.

Synthetic mock only. Bias is added to the observation seen by both the base
controller and the residual/BC policy (calibration-error simulation).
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
sys.path.insert(0, str(HERE.parent / "offline_to_online_calql_mock"))
from ivfc_mock_env import IVFCBellEnv  # noqa: E402
from imitation.algorithms.bc import BC  # noqa: E402
from imitation.data.types import Trajectory  # noqa: E402

ALPHA = 0.15
DATA_DIR = HERE.parent / "offline_to_online_calql_mock"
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


def base_action(obs):
    speed, lateral, heading, target_speed = obs[0], obs[1], obs[2], obs[3]
    throttle = float(np.clip(0.45 + 0.25 * (target_speed - speed), 0.0, 1.0))
    steer = float(np.clip(-0.4 * lateral - 0.8 * heading, -1.0, 1.0))
    return np.array([throttle, 0.0, steer], dtype=np.float32)


class BiasResidualWrapper(gym.Wrapper):
    def __init__(self, env, lat_bias=0.0, head_bias=0.0):
        super().__init__(env)
        self.lat_bias = float(lat_bias)
        self.head_bias = float(head_bias)
        self.action_space = gym.spaces.Box(-1.0, 1.0, shape=(3,), dtype=np.float32)
        self._state_obs = None

    def _biased(self, obs):
        obs = np.asarray(obs, dtype=np.float32).copy()
        obs[1] += self.lat_bias
        obs[2] += self.head_bias
        return obs

    def reset(self, **kwargs):
        obs, info = self.env.reset(**kwargs)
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
    vec = DummyVecEnv([lambda: BiasResidualWrapper(IVFCBellEnv(seed=seed))])
    model = PPO(
        "MlpPolicy", vec, verbose=0, seed=seed, device="cpu",
        n_steps=512, batch_size=256, n_epochs=10, gamma=0.98,
        gae_lambda=0.95, clip_range=0.2, ent_coef=0.01, learning_rate=3e-4,
    )
    model.learn(total_timesteps=50_000, progress_bar=False)
    return model


def load_trajectories(seed):
    data = np.load(DATA_DIR / f"expert_seed{seed}.npz")
    obs = data["observations"].astype(np.float32)
    acts = data["actions"].astype(np.float32)
    terminals = data["terminals"].astype(bool)
    trajectories = []
    start = 0
    for i, terminal in enumerate(terminals):
        if terminal:
            traj_obs = np.concatenate([obs[start:i + 1], obs[i:i + 1]])
            trajectories.append(Trajectory(obs=traj_obs, acts=acts[start:i + 1],
                                           infos=None, terminal=True))
            start = i + 1
    return trajectories


def train_bc(seed):
    env = BiasResidualWrapper(IVFCBellEnv(seed=0))
    bc = BC(
        observation_space=env.observation_space,
        action_space=env.action_space,
        rng=np.random.default_rng(seed),
        demonstrations=load_trajectories(seed),
        batch_size=128, minibatch_size=64,
        optimizer_kwargs={"lr": 3e-4}, device="cpu",
    )
    bc.train(n_epochs=20, progress_bar=False)
    return bc


def eval_policy(predict_fn, lat_bias, head_bias, episodes=EVAL_EPISODES, seed0=EVAL_SEED0):
    rets, progresses = [], []
    arrivals = offroads = 0
    for ep in range(episodes):
        env = BiasResidualWrapper(IVFCBellEnv(seed=seed0 + ep),
                                  lat_bias=lat_bias, head_bias=head_bias)
        obs, _ = env.reset(seed=seed0 + ep)
        ret = 0.0
        done = False
        while not done:
            action = predict_fn(obs)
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
        ppo = train_ppo(seed)
        bc = train_bc(seed)
        for name, policy, fn in [
            ("PPO", ppo, lambda o, m=ppo: m.predict(o, deterministic=True)[0]),
            ("BC", bc, lambda o, m=bc: m.policy.predict(o, deterministic=True)[0]),
        ]:
            for cond, lat_bias, head_bias in CONDITIONS:
                r, rs, p, arr, off = eval_policy(fn, lat_bias, head_bias)
                print(f"BIAS_SB3_RESULT policy={name} seed={seed} cond={cond} "
                      f"reward={r:.1f} std={rs:.1f} progress={p:.1f} "
                      f"arrivals={arr} offroads={off}", flush=True)
        print(f"BIAS_SB3_DONE seed={seed} wall_s={time.time()-t0:.1f}", flush=True)
    print(f"BIAS_SB3_ALL_DONE wall_s={time.time()-t0:.1f}", flush=True)


if __name__ == "__main__":
    main()
