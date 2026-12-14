"""CPU smoke: ReBRAC expert policy under observation noise / action delay.

Train ReBRAC (beta=1.0, 2k) on expert_seed*.npz, evaluate with the same
noise/delay conditions as residual_ppo_robustness_mock (Round 65) and
bc_noise_delay_mock (Round 78).
"""
import os
import sys
import time
from collections import deque
from pathlib import Path

import gymnasium as gym
import numpy as np
from d3rlpy.algos import ReBRACConfig
from d3rlpy.constants import ActionSpace
from d3rlpy.dataset import MDPDataset
from d3rlpy.logging import NoopAdapterFactory
from d3rlpy.models.encoders import VectorEncoderFactory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "mock_ivfc_env"))
from ivfc_mock_env import IVFCBellEnv  # noqa: E402

DATA_DIR = HERE.parent / "offline_to_online_calql_mock"
ALPHA = 0.15
NOISE_SIGMAS = np.array([0.3, 0.15, 0.03, 0.0, 0.0, 0.0, 0.05, 0.05, 0.05, 0.0],
                        dtype=np.float32)
CONDITIONS = [
    ("clean", 0.0, 0),
    ("noise_low", 0.5, 0),
    ("noise_med", 1.0, 0),
    ("noise_high", 2.0, 0),
    ("delay_1", 0.0, 1),
    ("delay_2", 0.0, 2),
    ("delay_3", 0.0, 3),
]
EVAL_EPISODES = 20
EVAL_SEED0 = 123
N_STEPS = int(os.environ.get("N_STEPS", "2000"))
ACTOR_BETA = float(os.environ.get("ACTOR_BETA", "1.0"))


def base_action(obs):
    speed, lateral, heading, target_speed = obs[0], obs[1], obs[2], obs[3]
    throttle = float(np.clip(0.45 + 0.25 * (target_speed - speed), 0.0, 1.0))
    steer = float(np.clip(-0.4 * lateral - 0.8 * heading, -1.0, 1.0))
    return np.array([throttle, 0.0, steer], dtype=np.float32)


class RobustResidualWrapper(gym.Wrapper):
    def __init__(self, env, noise_scale=0.0, delay=0, seed=0):
        super().__init__(env)
        self.noise_scale = float(noise_scale)
        self.delay = int(delay)
        self.action_space = gym.spaces.Box(-1.0, 1.0, shape=(3,), dtype=np.float32)
        self._obs = None
        self._buf = deque()
        self._rng = np.random.default_rng(seed + 10_000)
        self._seed = seed

    def _noisy(self, obs):
        obs = np.asarray(obs, dtype=np.float32).copy()
        if self.noise_scale <= 0.0:
            return obs
        noise = self._rng.normal(0.0, 1.0, size=10).astype(np.float32)
        obs = obs + self.noise_scale * NOISE_SIGMAS * noise
        obs[0] = max(0.0, float(obs[0]))
        obs[6] = float(np.clip(obs[6], -1.0, 1.0))
        obs[7] = float(np.clip(obs[7], 0.0, 1.0))
        obs[8] = float(np.clip(obs[8], 0.0, 1.0))
        return obs

    def reset(self, **kwargs):
        obs, info = self.env.reset(**kwargs)
        seed = kwargs.get("seed", self._seed)
        self._rng = np.random.default_rng(int(seed) + 10_000)
        self._buf.clear()
        self._obs = self._noisy(obs)
        return self._obs, info

    def step(self, residual):
        base = base_action(self._obs)
        action = base + ALPHA * np.asarray(residual, dtype=np.float32)
        action[0] = np.clip(action[0], 0.0, 1.0)
        action[1] = np.clip(action[1], 0.0, 1.0)
        action[2] = np.clip(action[2], -1.0, 1.0)
        self._buf.append(action.astype(np.float32))
        if len(self._buf) > self.delay:
            exec_action = self._buf.popleft()
        else:
            exec_action = action
        obs, reward, terminated, truncated, info = self.env.step(exec_action)
        self._obs = self._noisy(obs)
        return self._obs, reward, terminated, truncated, info


def load_dataset(seed):
    data = np.load(DATA_DIR / f"expert_seed{seed}.npz")
    return MDPDataset(
        observations=data["observations"].astype(np.float32),
        actions=data["actions"].astype(np.float32),
        rewards=data["rewards"].astype(np.float32),
        terminals=data["terminals"].astype(np.float32),
        action_space=ActionSpace.CONTINUOUS,
        action_size=3,
    )


def make_algo():
    encoder = VectorEncoderFactory(
        hidden_units=[256, 256, 256], activation="relu", use_layer_norm=True,
    )
    return ReBRACConfig(
        batch_size=256, gamma=0.999,
        actor_learning_rate=1e-3, critic_learning_rate=1e-3,
        actor_beta=ACTOR_BETA, critic_beta=0.01,
        update_actor_interval=2, n_critics=2,
        actor_encoder_factory=encoder, critic_encoder_factory=encoder,
    ).create(device="cpu:0")


def eval_algo(algo, noise, delay, episodes=EVAL_EPISODES, seed0=EVAL_SEED0):
    rets, progresses = [], []
    arrivals = offroads = 0
    for ep in range(episodes):
        env = RobustResidualWrapper(IVFCBellEnv(seed=seed0 + ep),
                                    noise_scale=noise, delay=delay,
                                    seed=seed0 + ep)
        obs, _ = env.reset(seed=seed0 + ep)
        ret = 0.0
        done = False
        while not done:
            action = algo.predict(obs.reshape(1, -1))[0]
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
        dataset = load_dataset(seed)
        np.random.seed(seed)
        algo = make_algo()
        algo.fit(dataset, n_steps=N_STEPS,
                 n_steps_per_epoch=max(1000, N_STEPS // 2),
                 show_progress=False, save_interval=10_000,
                 logger_adapter=NoopAdapterFactory())
        for cond, noise, delay in CONDITIONS:
            r, rs, p, arr, off = eval_algo(algo, noise, delay)
            print(f"REBRAC_ROBUST_RESULT seed={seed} cond={cond} reward={r:.1f} "
                  f"std={rs:.1f} progress={p:.1f} arrivals={arr} "
                  f"offroads={off}", flush=True)
        print(f"REBRAC_ROBUST_DONE seed={seed} wall_s={time.time()-t0:.1f}",
              flush=True)
    print(f"REBRAC_ROBUST_ALL_DONE wall_s={time.time()-t0:.1f}", flush=True)


if __name__ == "__main__":
    main()
