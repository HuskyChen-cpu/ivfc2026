"""CPU smoke: can an offline Q rank expert actions above perturbations?

Synthetic r16-like data, 16 train / 4 val cases. Train IQL/CQL for 2k steps,
then compare Q(s, expert_action) with Q(s, expert_action + noise) on val.
This is NOT a real r16 result: action/reward are proxies and there are no
collision labels. It only tests the Q-as-reranker plumbing.
"""
import sys
import time
from pathlib import Path

import numpy as np
import torch
from d3rlpy.constants import ActionSpace
from d3rlpy.dataset import MDPDataset
from d3rlpy.algos import IQLConfig, CQLConfig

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


def q_values(algo, observations, actions):
    """Use d3rlpy's Q forwarder directly (internal API, smoke only)."""
    obs = torch.as_tensor(observations, dtype=torch.float32)
    act = torch.as_tensor(actions, dtype=torch.float32)
    with torch.no_grad():
        q = algo._impl._q_func_forwarder.compute_expected_q(obs, act, "min")
    return q.detach().cpu().numpy().reshape(-1)


def perturb(actions, k=8, sigma=0.05, seed=0):
    rng = np.random.default_rng(seed)
    noise = rng.normal(0.0, sigma, size=(len(actions), k, actions.shape[1]))
    cand = actions[:, None, :] + noise.astype(np.float32)
    cand[..., 0] = np.clip(cand[..., 0], 0.0, 1.0)
    cand[..., 1] = np.clip(cand[..., 1], 0.0, 1.0)
    cand[..., 2] = np.clip(cand[..., 2], -1.0, 1.0)
    # Keep throttle/brake mutually exclusive, matching the env post-processing.
    take_throttle = cand[..., 0] >= cand[..., 1]
    cand[..., 1] = np.where(take_throttle, 0.0, cand[..., 1])
    cand[..., 0] = np.where(take_throttle, cand[..., 0], 0.0)
    return cand.astype(np.float32)


def rank_metrics(algo, states, actions, k=8, sigma=0.05):
    cand = perturb(actions, k=k, sigma=sigma, seed=0)
    q_exp = q_values(algo, states, actions)
    q_pert = np.stack([q_values(algo, states, cand[:, j, :]) for j in range(k)], axis=1)
    pair_acc = float(np.mean(q_exp[:, None] > q_pert))
    top1_acc = float(np.mean(q_exp > q_pert.max(axis=1)))
    margin = float(np.mean(q_exp - q_pert.mean(axis=1)))
    return pair_acc, top1_acc, margin, float(q_exp.mean()), float(q_pert.mean()), \
        bool(np.isfinite(q_exp).all() and np.isfinite(q_pert).all())


def main():
    t0 = time.time()
    rows = make_rows()
    episodes = list(build_episodes(rows, max_gap=5))
    train_eps, val_eps, val_cases = split_by_case(episodes, val_cases=4, seed=0)
    train = stack(train_eps)
    val = stack(val_eps)
    dataset = make_dataset(*train)
    print(f"QRANK_SPLIT train_episodes={len(train_eps)} train_transitions={len(train[0])} "
          f"val_episodes={len(val_eps)} val_transitions={len(val[0])} val_cases={val_cases}",
          flush=True)

    algos = [
        ("IQL", IQLConfig(batch_size=128, gamma=0.99, expectile=0.8, weight_temp=3.0)),
        ("CQL", CQLConfig(batch_size=128, actor_learning_rate=3e-4,
                          critic_learning_rate=3e-4, conservative_weight=5.0,
                          n_action_samples=10)),
    ]
    for name, cfg in algos:
        try:
            np.random.seed(0); torch.manual_seed(0)
            t1 = time.time()
            algo = cfg.create(device="cpu:0")
            algo.fit(dataset, n_steps=2000, n_steps_per_epoch=500,
                     show_progress=False, save_interval=10_000)
            pair_acc, top1_acc, margin, q_exp, q_pert, finite = rank_metrics(
                algo, val[0], val[1], k=8, sigma=0.05)
            print(f"QRANK_RESULT algo={name} n_steps=2000 k=8 sigma=0.05 "
                  f"pair_acc={pair_acc:.3f} top1_acc={top1_acc:.3f} "
                  f"q_margin={margin:.4f} mean_q_expert={q_exp:.4f} "
                  f"mean_q_pert={q_pert:.4f} finite={finite} "
                  f"wall_s={time.time()-t1:.1f}", flush=True)
        except Exception as exc:
            print(f"QRANK_FAIL algo={name} error={type(exc).__name__}: {exc}", flush=True)

    print(f"QRANK_DONE total_wall_s={time.time()-t0:.1f}", flush=True)


if __name__ == "__main__":
    main()
