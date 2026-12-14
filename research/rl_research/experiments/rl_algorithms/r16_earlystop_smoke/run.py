"""CPU smoke: checkpoint selection / early stopping on synthetic r16 offline data.

Train IQL/TD3+BC/CQL/Cal-QL once for 5k steps with 1k-step epochs; after each
epoch evaluate val action MSE, then pick the best checkpoint. This tests whether
early stopping recovers the IQL/TD3+BC 5k drift seen previously.

Synthetic proxy data only; NOT an r16 benchmark.
"""
import sys
import time
from pathlib import Path

import numpy as np
import torch
from d3rlpy.constants import ActionSpace
from d3rlpy.dataset import MDPDataset
from d3rlpy.algos import IQLConfig, TD3PlusBCConfig, CQLConfig, CalQLConfig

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
    train_eps = [ep for ep in episodes if ep and ep[0].case_id not in val_set]
    val_eps = [ep for ep in episodes if ep and ep[0].case_id in val_set]
    return train_eps, val_eps, sorted(val_set)


def stack(episodes):
    transitions = [t for ep in episodes for t in ep]
    states = np.stack([t.state for t in transitions]).astype(np.float32)
    actions = np.stack([t.action for t in transitions]).astype(np.float32)
    rewards = np.asarray([t.reward for t in transitions], dtype=np.float32)
    terminals = np.asarray([t.done for t in transitions], dtype=np.float32)
    return states, actions, rewards, terminals


def make_dataset(states, actions, rewards, terminals):
    return MDPDataset(
        observations=states, actions=actions, rewards=rewards, terminals=terminals,
        action_space=ActionSpace.CONTINUOUS, action_size=3,
    )


def main():
    t0 = time.time()
    rows = make_rows()
    episodes = list(build_episodes(rows, max_gap=5))
    train_eps, val_eps, val_cases = split_by_case(episodes, val_cases=4, seed=0)
    train = stack(train_eps)
    val = stack(val_eps)
    dataset = make_dataset(*train)
    print(f"ES_SPLIT train_episodes={len(train_eps)} train_transitions={len(train[0])} "
          f"val_episodes={len(val_eps)} val_transitions={len(val[0])} val_cases={val_cases}",
          flush=True)

    algos = [
        ("IQL", IQLConfig(batch_size=128, gamma=0.99, expectile=0.8, weight_temp=3.0)),
        ("TD3+BC", TD3PlusBCConfig(batch_size=128, gamma=0.99, alpha=2.5)),
        ("CQL", CQLConfig(batch_size=128, actor_learning_rate=3e-4,
                          critic_learning_rate=3e-4, conservative_weight=5.0,
                          n_action_samples=10)),
        ("Cal-QL", CalQLConfig(batch_size=128, actor_learning_rate=3e-4,
                               critic_learning_rate=3e-4, conservative_weight=5.0,
                               n_action_samples=10)),
    ]

    for name, cfg in algos:
        try:
            np.random.seed(0); torch.manual_seed(0)
            t1 = time.time()
            algo = cfg.create(device="cpu:0")
            curve = {}

            def cb(_algo, _epoch, total_step, curve=curve):
                pred = np.asarray(_algo.predict(val[0]), dtype=np.float32)
                curve[int(total_step)] = float(np.mean((pred - val[1]) ** 2))

            algo.fit(dataset, n_steps=5000, n_steps_per_epoch=1000,
                     show_progress=False, save_interval=10_000,
                     epoch_callback=cb)
            best_step = min(curve, key=curve.get)
            curve_str = ",".join(f"{k}:{v:.5f}" for k, v in sorted(curve.items()))
            fixed_2k = curve.get(2000, float("nan"))
            fixed_5k = curve.get(5000, float("nan"))
            print(f"EARLYSTOP_RESULT algo={name} curve={{{curve_str}}} "
                  f"best_step={best_step} best_val_mse={curve[best_step]:.5f} "
                  f"fixed_2k={fixed_2k:.5f} fixed_5k={fixed_5k:.5f} "
                  f"gain_vs_5k={fixed_5k - curve[best_step]:.5f} "
                  f"wall_s={time.time()-t1:.1f}", flush=True)
        except Exception as exc:
            print(f"EARLYSTOP_FAIL algo={name} error={type(exc).__name__}: {exc}", flush=True)

    print(f"EARLYSTOP_DONE total_wall_s={time.time()-t0:.1f}", flush=True)


if __name__ == "__main__":
    main()
