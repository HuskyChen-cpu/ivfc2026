"""CPU smoke: offline Cal-QL -> online fine-tuning on the mock IVFC env.

Pipeline:
  1. collect residual transitions from strong base + mixed base/noise behavior;
  2. offline Cal-QL (3k steps);
  3. online fine-tune from the offline weights with the offline buffer retained;
  4. online-from-scratch control (5k steps).

Synthetic mock only; not CARLA and not a performance benchmark.
"""
import os
import sys
import time
from pathlib import Path

import gymnasium as gym
import numpy as np
from d3rlpy.algos import CalQLConfig
from d3rlpy.algos.qlearning.explorers import NormalNoise
from d3rlpy.constants import ActionSpace
from d3rlpy.dataset import MDPDataset, ReplayBuffer
from d3rlpy.dataset.buffers import InfiniteBuffer
from d3rlpy.logging import NoopAdapterFactory

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "mock_ivfc_env"))
from ivfc_mock_env import IVFCBellEnv  # noqa: E402

ALPHA = 0.15
OFFLINE_STEPS = int(os.environ.get("OFFLINE_STEPS", "3000"))
ONLINE_STEPS = int(os.environ.get("ONLINE_STEPS", "5000"))
DATA_EPISODES = int(os.environ.get("DATA_EPISODES", "30"))
EVAL_EPISODES = 10
EVAL_SEED0 = 2000
DATA_MODE = os.environ.get("DATA_MODE", "base_noise")
RUN_SCRATCH = os.environ.get("RUN_SCRATCH", "1") == "1"


def base_action(obs):
    speed, lateral, heading, target_speed = obs[0], obs[1], obs[2], obs[3]
    throttle = float(np.clip(0.45 + 0.25 * (target_speed - speed), 0.0, 1.0))
    steer = float(np.clip(-0.4 * lateral - 0.8 * heading, -1.0, 1.0))
    return np.array([throttle, 0.0, steer], dtype=np.float32)


class ResidualWrapper(gym.Wrapper):
    """Residual action wrapper used by collection, offline eval and online fit."""

    def __init__(self, seed=0):
        super().__init__(IVFCBellEnv(seed=seed))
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


def collect_dataset(seed=0, episodes=DATA_EPISODES):
    observations, actions, rewards, terminals = [], [], [], []
    for ep in range(episodes):
        env = ResidualWrapper(seed=seed * 10_000 + ep)
        obs, _ = env.reset(seed=seed * 10_000 + ep)
        rng = np.random.default_rng(seed * 10_000 + ep)
        done = False
        while not done:
            # 70% base (zero residual), 30% exploratory residual.
            if rng.random() < 0.7:
                residual = np.zeros(3, dtype=np.float32)
            else:
                residual = np.clip(rng.normal(0.0, 0.3, size=3), -0.6, 0.6).astype(np.float32)
            next_obs, reward, terminated, truncated, info = env.step(residual)
            observations.append(obs)
            actions.append(residual)
            rewards.append(reward)
            done = bool(terminated or truncated)
            terminals.append(done)
            obs = next_obs
    return MDPDataset(
        observations=np.stack(observations).astype(np.float32),
        actions=np.stack(actions).astype(np.float32),
        rewards=np.asarray(rewards, dtype=np.float32),
        terminals=np.asarray(terminals, dtype=np.float32),
        action_space=ActionSpace.CONTINUOUS,
        action_size=3,
    )


def load_expert_dataset(seed):
    path = Path(__file__).resolve().parent / f"expert_seed{seed}.npz"
    data = np.load(path)
    return MDPDataset(
        observations=data["observations"].astype(np.float32),
        actions=data["actions"].astype(np.float32),
        rewards=data["rewards"].astype(np.float32),
        terminals=data["terminals"].astype(np.float32),
        action_space=ActionSpace.CONTINUOUS,
        action_size=3,
    )


def make_algo():
    cfg = CalQLConfig(
        batch_size=128, gamma=0.99,
        actor_learning_rate=3e-4, critic_learning_rate=3e-4,
        conservative_weight=5.0, n_action_samples=10,
    )
    return cfg.create(device="cpu:0")


def eval_algo(algo, episodes=EVAL_EPISODES, seed0=EVAL_SEED0):
    rets, progresses = [], []
    arrivals = offroads = 0
    for ep in range(episodes):
        env = ResidualWrapper(seed=seed0 + ep)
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
        np.random.seed(seed)
        if DATA_MODE == "expert":
            dataset = load_expert_dataset(seed)
        elif DATA_MODE == "base_noise":
            dataset = collect_dataset(seed=seed)
        else:
            raise ValueError(f"unknown DATA_MODE: {DATA_MODE}")
        print(f"O2O_DATA data={DATA_MODE} seed={seed} episodes={len(dataset.episodes)} "
              f"transitions={dataset.transition_count} wall_s={time.time()-t0:.1f}", flush=True)

        # 1) offline Cal-QL
        t1 = time.time()
        offline = make_algo()
        offline.fit(dataset, n_steps=OFFLINE_STEPS,
                    n_steps_per_epoch=max(1000, OFFLINE_STEPS // 3),
                    show_progress=False, save_interval=10_000,
                    logger_adapter=NoopAdapterFactory())
        r, rs, p, arr, off = eval_algo(offline)
        print(f"O2O_RESULT data={DATA_MODE} seed={seed} mode=offline_{OFFLINE_STEPS} "
              f"reward={r:.1f} std={rs:.1f} progress={p:.1f} "
              f"arrivals={arr} offroads={off} wall_s={time.time()-t1:.1f}", flush=True)

        # 2) offline -> online fine-tune, retaining offline buffer
        t2 = time.time()
        buffer = ReplayBuffer(InfiniteBuffer(), episodes=dataset.episodes,
                              action_space=ActionSpace.CONTINUOUS, action_size=3)
        online_env = ResidualWrapper(seed=seed + 500)
        offline.fit_online(
            online_env, buffer=buffer, explorer=NormalNoise(std=0.1),
            n_steps=ONLINE_STEPS, n_steps_per_epoch=max(1000, ONLINE_STEPS // 5),
            random_steps=0, show_progress=False,
            experiment_name=f"o2o_{DATA_MODE}_offline_online_{seed}",
            logger_adapter=NoopAdapterFactory(),
        )
        r, rs, p, arr, off = eval_algo(offline)
        print(f"O2O_RESULT data={DATA_MODE} seed={seed} mode=offline_online_{ONLINE_STEPS} "
              f"reward={r:.1f} std={rs:.1f} progress={p:.1f} "
              f"arrivals={arr} offroads={off} wall_s={time.time()-t2:.1f}", flush=True)

        # 3) online-from-scratch control (optional; same for all data modes)
        if RUN_SCRATCH:
            t3 = time.time()
            scratch = make_algo()
            scratch.fit_online(
                ResidualWrapper(seed=seed + 700), buffer=None,
                explorer=NormalNoise(std=0.1),
                n_steps=ONLINE_STEPS, n_steps_per_epoch=max(1000, ONLINE_STEPS // 5),
                random_steps=0, show_progress=False,
                experiment_name=f"o2o_scratch_{seed}",
                logger_adapter=NoopAdapterFactory(),
            )
            r, rs, p, arr, off = eval_algo(scratch)
            print(f"O2O_RESULT data={DATA_MODE} seed={seed} mode=scratch_online_{ONLINE_STEPS} "
                  f"reward={r:.1f} std={rs:.1f} progress={p:.1f} "
                  f"arrivals={arr} offroads={off} wall_s={time.time()-t3:.1f}", flush=True)
        else:
            print(f"O2O_SKIP data={DATA_MODE} seed={seed} mode=scratch_online", flush=True)

    print(f"O2O_ALL_DONE wall_s={time.time()-t0:.1f}", flush=True)


if __name__ == "__main__":
    main()
