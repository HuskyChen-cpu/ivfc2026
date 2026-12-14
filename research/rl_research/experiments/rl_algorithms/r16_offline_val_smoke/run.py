"""CPU smoke: synthetic r16 offline IQL/TD3+BC/CQL/Cal-QL with case-level val.

This is a pipeline/early-stopping smoke, NOT an r16 benchmark:
  - data is synthetic (same transition logic as r16_transitions);
  - action/reward are proxies, no collision/red-light labels;
  - 20 cases, 16 train / 4 val by case, not random frames.
It checks train/val action MSE at 2k/5k steps and whether longer training is
actually better. No closed-loop claim.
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
                "case_id": f"S{c}",
                "frame_id": f,
                "decision_token": token,
                "traj": traj.tolist(),
                "spatial_route_points": route.tolist(),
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


def metrics(algo, states, actions):
    pred = np.asarray(algo.predict(states), dtype=np.float32)
    mse = float(np.mean((pred - actions) ** 2))
    mae = float(np.mean(np.abs(pred - actions)))
    return pred, mse, mae


def main():
    t0 = time.time()
    rows = make_rows()
    episodes = list(build_episodes(rows, max_gap=5))
    train_eps, val_eps, val_cases = split_by_case(episodes, val_cases=4, seed=0)
    train = stack(train_eps)
    val = stack(val_eps)
    dataset = make_dataset(*train)
    print(f"SPLIT train_episodes={len(train_eps)} train_transitions={len(train[0])} "
          f"val_episodes={len(val_eps)} val_transitions={len(val[0])} "
          f"val_cases={val_cases} state_dim={train[0].shape[1]}", flush=True)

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
        for n_steps in (2000, 5000):
            try:
                np.random.seed(0)
                torch.manual_seed(0)
                t1 = time.time()
                algo = cfg.create(device="cpu:0")
                history = algo.fit(dataset, n_steps=n_steps,
                                   n_steps_per_epoch=max(500, n_steps // 5),
                                   show_progress=False, save_interval=10_000)
                _, train_mse, train_mae = metrics(algo, train[0], train[1])
                pred_val, val_mse, val_mae = metrics(algo, val[0], val[1])
                finite = bool(np.isfinite(pred_val).all())
                hist_finite = all(np.isfinite(v) for _, ms in history for v in ms.values())
                print(f"R16_VAL_RESULT algo={name} n_steps={n_steps} "
                      f"train_mse={train_mse:.5f} train_mae={train_mae:.5f} "
                      f"val_mse={val_mse:.5f} val_mae={val_mae:.5f} "
                      f"pred_finite={finite} history_finite={hist_finite} "
                      f"wall_s={time.time()-t1:.1f}", flush=True)
            except Exception as exc:  # record failures, continue other algos
                print(f"R16_VAL_FAIL algo={name} n_steps={n_steps} "
                      f"error={type(exc).__name__}: {exc}", flush=True)

    print(f"R16_VAL_DONE total_wall_s={time.time()-t0:.1f}", flush=True)


if __name__ == "__main__":
    main()
