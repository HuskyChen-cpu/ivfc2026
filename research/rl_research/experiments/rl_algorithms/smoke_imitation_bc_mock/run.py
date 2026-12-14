"""CPU smoke: imitation 1.0.1 BC on strong-PPO expert residual data.

This is a framework/link smoke, not a benchmark:
  - expert data comes from offline_to_online_calql_mock/expert_seed*.npz
    (strong PPO alpha=.15, 10-D mock observations, 3-D residual actions);
  - BC is trained with the `imitation` library and evaluated in the same
    ResidualWrapper/mock env as the PPO/Cal-QL experiments.
"""
import os
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "offline_to_online_calql_mock"))
sys.path.insert(0, str(HERE.parent / "mock_ivfc_env"))

from collect_expert import ResidualWrapper  # noqa: E402
from ivfc_mock_env import IVFCBellEnv  # noqa: E402
from imitation.algorithms.bc import BC  # noqa: E402
from imitation.data.types import Trajectory  # noqa: E402

DATA_DIR = HERE.parent / "offline_to_online_calql_mock"
EVAL_EPISODES = 10
EVAL_SEED0 = 2000
EPOCHS = int(os.environ.get("EPOCHS", "20"))


def load_trajectories(seed):
    data = np.load(DATA_DIR / f"expert_seed{seed}.npz")
    obs = data["observations"].astype(np.float32)
    acts = data["actions"].astype(np.float32)
    terminals = data["terminals"].astype(bool)
    trajectories = []
    start = 0
    for i, terminal in enumerate(terminals):
        if terminal:
            # Trajectory needs len(obs) == len(acts) + 1; duplicate the final
            # observation only for the terminal next_obs slot.
            traj_obs = np.concatenate([obs[start:i + 1], obs[i:i + 1]])
            trajectories.append(Trajectory(obs=traj_obs, acts=acts[start:i + 1],
                                           infos=None, terminal=True))
            start = i + 1
    return trajectories, len(obs)


def eval_bc(bc, episodes=EVAL_EPISODES, seed0=EVAL_SEED0):
    rets, progresses = [], []
    arrivals = offroads = 0
    for ep in range(episodes):
        env = ResidualWrapper(IVFCBellEnv(seed=seed0 + ep))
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
    bc_seeds = [int(s) for s in os.environ.get("BC_SEEDS", "0,1,2").split(",")]
    for data_seed in data_seeds:
        trajectories, n_trans = load_trajectories(data_seed)
        for bc_seed in bc_seeds:
            t1 = time.time()
            env = ResidualWrapper(IVFCBellEnv(seed=0))
            bc = BC(
                observation_space=env.observation_space,
                action_space=env.action_space,
                rng=np.random.default_rng(bc_seed),
                demonstrations=trajectories,
                batch_size=128,
                minibatch_size=64,
                optimizer_kwargs={"lr": 3e-4},
                device="cpu",
            )
            bc.train(n_epochs=EPOCHS, progress_bar=False)
            r, rs, p, arr, off = eval_bc(bc)
            print(f"BC_RESULT data_seed={data_seed} bc_seed={bc_seed} "
                  f"transitions={n_trans} epochs={EPOCHS} reward={r:.1f} "
                  f"std={rs:.1f} progress={p:.1f} arrivals={arr} "
                  f"offroads={off} wall_s={time.time()-t1:.1f}", flush=True)
        print(f"BC_DATA_DONE data_seed={data_seed} trans={n_trans} "
              f"wall_s={time.time()-t0:.1f}", flush=True)
    print(f"BC_ALL_DONE wall_s={time.time()-t0:.1f}", flush=True)


if __name__ == "__main__":
    main()
