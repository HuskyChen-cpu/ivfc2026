"""CPU smoke: BC expert policy under observation noise / action delay.

Train BC on expert_seed*.npz, then evaluate with the same RobustResidualWrapper
used by residual_ppo_robustness_mock (Round 65). Compares BC robustness against
the clean-trained PPO reference.
"""
import os
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROBUST_DIR = HERE.parent / "residual_ppo_robustness_mock"
DATA_DIR = HERE.parent / "offline_to_online_calql_mock"
sys.path.insert(0, str(ROBUST_DIR))
sys.path.insert(0, str(HERE.parent / "mock_ivfc_env"))

from run import RobustResidualWrapper  # noqa: E402
from ivfc_mock_env import IVFCBellEnv  # noqa: E402
from imitation.algorithms.bc import BC  # noqa: E402
from imitation.data.types import Trajectory  # noqa: E402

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
EPOCHS = 20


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


def train_bc(data_seed, bc_seed):
    env = RobustResidualWrapper(IVFCBellEnv(seed=0))
    bc = BC(
        observation_space=env.observation_space,
        action_space=env.action_space,
        rng=np.random.default_rng(bc_seed),
        demonstrations=load_trajectories(data_seed),
        batch_size=128,
        minibatch_size=64,
        optimizer_kwargs={"lr": 3e-4},
        device="cpu",
    )
    bc.train(n_epochs=EPOCHS, progress_bar=False)
    return bc


def eval_bc(bc, noise, delay, episodes=EVAL_EPISODES, seed0=EVAL_SEED0):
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
            action, _ = bc.policy.predict(obs, deterministic=True)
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
    data_seeds = [int(s) for s in os.environ.get("DATA_SEEDS", "0,1").split(",")]
    bc_seeds = [int(s) for s in os.environ.get("BC_SEEDS", "0,1").split(",")]
    for data_seed in data_seeds:
        for bc_seed in bc_seeds:
            bc = train_bc(data_seed, bc_seed)
            for cond, noise, delay in CONDITIONS:
                r, rs, p, arr, off = eval_bc(bc, noise, delay)
                print(f"BC_ROBUST_RESULT data_seed={data_seed} bc_seed={bc_seed} "
                      f"cond={cond} reward={r:.1f} std={rs:.1f} "
                      f"progress={p:.1f} arrivals={arr} offroads={off}",
                      flush=True)
            print(f"BC_ROBUST_DONE data_seed={data_seed} bc_seed={bc_seed} "
                  f"wall_s={time.time()-t0:.1f}", flush=True)
    print(f"BC_ROBUST_ALL_DONE wall_s={time.time()-t0:.1f}", flush=True)


if __name__ == "__main__":
    main()
