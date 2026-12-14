"""CPU smoke: d3rlpy BCQ / CRR on synthetic r16-like data with case-level val.

Pipeline only: synthetic proxy transitions, 16 train / 4 val cases, 2k/5k steps.
No real r16, no closed-loop claim.
"""
import sys
import time
from pathlib import Path

import numpy as np
import torch
from d3rlpy.constants import ActionSpace
from d3rlpy.dataset import MDPDataset
from d3rlpy.algos import BCQConfig, CRRConfig

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "r16_transitions"))
from build_transitions import build_episodes  # noqa: E402


def make_rows(cases=20, frames=60, seed=0):
    rng = np.random.default_rng(seed)
    tokens = ["constant+straight", "constant+left", "constant+right",
              "accelerate+straight", "decelerate+straight"]
    rows = []
    for c in range(cases):
        curvature = float(rng.uniform(-0.35, 0.35))
        speed_scale = float(rng.uniform(0.8, 1.2))
        token = tokens[c % len(tokens)]
        for f in range(frames):
            lat0 = 0.25 * curvature + float(rng.uniform(-0.05, 0.05))
            traj = np.zeros((6, 2), dtype=np.float32)
            traj[:, 0] = np.arange(1, 7) * (1.0 + 0.02 * f) * speed_scale
            traj[:, 1] = np.linspace(
                lat0, lat0 + curvature * (0.5 + f / frames) + 0.05 * np.sin(f / 5.0), 6)
            route = np.zeros((20, 2), dtype=np.float32)
            route[:, 0] = np.arange(1, 21) * 2.0
            route[:, 1] = np.linspace(0.0, curvature * 2.0 + 0.2 * np.sin(f / 7.0 + c), 20)
            rows.append({
                "case_id": f"S{c}", "frame_id": f, "decision_token": token,
                "traj": traj.tolist(), "spatial_route_points": route.tolist(),
            })
    return rows


def split_by_case(episodes, val_cases=4, seed=0):
    cases = sorted({ep[0].case_id for ep in episodes if ep})
    rng = np.random.default_rng(seed)
    rng.shuffle(cases)
    val_set = set(cases[:val_cases])
    train = [ep for ep in episodes if ep and ep[0].case_id not in val_set]
    val = [ep for ep in episodes if ep and ep[0].case_id in val_set]
    return train, val, sorted(val_set)


def stack(episodes):
    transitions = [t for ep in episodes for t in ep]
    states = np.stack([t.state for t in transitions]).astype(np.float32)
    actions = np.stack([t.action for t in transitions]).astype(np.float32)
    rewards = np.asarray([t.reward for t in transitions], dtype=np.float32)
    terminals = np.asarray([t.done for t in transitions], dtype=np.float32)
    return states, actions, rewards, terminals


def make_dataset(data):
    return MDPDataset(observations=data[0], actions=data[1], rewards=data[2],
                      terminals=data[3], action_space=ActionSpace.CONTINUOUS,
                      action_size=3)


def metrics(algo, states, actions):
    pred = np.asarray(algo.predict(states), dtype=np.float32)
    return (float(np.mean((pred - actions) ** 2)),
            float(np.mean(np.abs(pred - actions))),
            bool(np.isfinite(pred).all()))


def main():
    t0 = time.time()
    episodes = list(build_episodes(make_rows(), max_gap=5))
    train_eps, val_eps, val_cases = split_by_case(episodes, val_cases=4, seed=0)
    train = stack(train_eps); val = stack(val_eps)
    dataset = make_dataset(train)
    print(f"BCQ_CRR_SPLIT train={len(train[0])} val={len(val[0])} "
          f"val_cases={val_cases} state_dim={train[0].shape[1]}", flush=True)

    algos = [
        ("BCQ", BCQConfig(batch_size=128, gamma=0.99, n_action_samples=10,
                          action_flexibility=0.05, lam=0.75)),
        ("CRR", CRRConfig(batch_size=128, gamma=0.99, beta=1.0,
                          n_action_samples=4, advantage_type="mean",
                          weight_type="exp")),
    ]
    for name, cfg in algos:
        for n_steps in (2000, 5000):
            try:
                np.random.seed(0); torch.manual_seed(0)
                t1 = time.time()
                algo = cfg.create(device="cpu:0")
                history = algo.fit(dataset, n_steps=n_steps,
                                   n_steps_per_epoch=max(500, n_steps // 5),
                                   show_progress=False, save_interval=10_000)
                tr_mse, tr_mae, tr_fin = metrics(algo, train[0], train[1])
                va_mse, va_mae, va_fin = metrics(algo, val[0], val[1])
                hist_fin = all(np.isfinite(v) for _, ms in history for v in ms.values())
                print(f"BCQ_CRR_RESULT algo={name} n_steps={n_steps} "
                      f"train_mse={tr_mse:.5f} train_mae={tr_mae:.5f} "
                      f"val_mse={va_mse:.5f} val_mae={va_mae:.5f} "
                      f"pred_finite={tr_fin and va_fin} history_finite={hist_fin} "
                      f"wall_s={time.time()-t1:.1f}", flush=True)
            except Exception as exc:
                print(f"BCQ_CRR_FAIL algo={name} n_steps={n_steps} "
                      f"error={type(exc).__name__}: {exc}", flush=True)
    print(f"BCQ_CRR_DONE total_wall_s={time.time()-t0:.1f}", flush=True)


if __name__ == "__main__":
    main()
