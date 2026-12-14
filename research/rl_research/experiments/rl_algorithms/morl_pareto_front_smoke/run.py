"""CPU smoke: multi-objective Pareto front vs linear scalarization / epsilon-constraint.

Synthetic 4-action multi-objective bandit with 2 objectives
(progress, comfort):
  A fast:       (1.00, 0.20)
  B balanced:   (0.55, 0.55)   -> non-dominated, but unsupported by linear weights
  C comfort:    (0.20, 1.00)
  D dominated:  (0.30, 0.30)
Offline data: 6000 samples of random actions with noisy observed 2D rewards.
Train a small MLP to predict the 2D mean reward vector from action one-hot.
Then compare:
  - linear scalarization w*progress + (1-w)*comfort over a weight grid
  - epsilon-constraint: max progress s.t. comfort >= t over a target grid
  - Pareto set coverage and 2D hypervolume (reference point (0,0))

Random synthetic data only; CPU. Not an official MORL algorithm; not IVFC/CARLA.
"""
from __future__ import annotations

import time

import numpy as np
import torch
import torch.nn as nn


ACTIONS = 4
OBJ = 2
TRUE_R = torch.tensor([
    [1.00, 0.20],  # A fast
    [0.55, 0.55],  # B balanced (unsupported by linear scalarization)
    [0.20, 1.00],  # C comfort
    [0.30, 0.30],  # D dominated
])
N_DATA = 6000
STEPS = 800
BATCH = 256
LR = 1e-3
NOISE = 0.05
SEEDS = (0, 1, 2)
WEIGHTS = np.linspace(0.0, 1.0, 21)
COMFORT_TARGETS = np.linspace(0.15, 1.00, 18)


class VectorQ(nn.Module):
    def __init__(self, hidden=64):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(ACTIONS, hidden), nn.SiLU(),
            nn.Linear(hidden, hidden), nn.SiLU(),
            nn.Linear(hidden, OBJ),
        )

    def forward(self, a_onehot):
        return self.net(a_onehot)


def pareto_mask(points):
    n = len(points)
    keep = np.ones(n, dtype=bool)
    for i in range(n):
        for j in range(n):
            if i != j and all(points[j] >= points[i]) and any(points[j] > points[i]):
                keep[i] = False
                break
    return keep


def hypervolume_2d(points):
    # maximize both objectives; reference point (0,0); points non-dominated & > 0.
    pts = [tuple(p) for p in points if p[0] > 0 and p[1] > 0]
    if not pts:
        return 0.0
    # keep non-dominated
    pts = np.array(pts)
    order = np.argsort(-pts[:, 0])
    pts = pts[order]
    hv = 0.0
    prev_y = 0.0
    # sweep from high x to low x; sort by x descending, keep increasing y frontier
    best_y = 0.0
    xs = pts[:, 0]
    ys = pts[:, 1]
    # restrict to frontier (y strictly increasing as x decreases)
    front = []
    for x, y in zip(xs, ys):
        if y > best_y:
            front.append((x, y))
            best_y = y
    # compute rectangles: scan front from left (largest x) to right (smallest x)
    prev_x = front[0][0]
    for idx in range(len(front)):
        x, y = front[idx]
        next_x = front[idx + 1][0] if idx + 1 < len(front) else 0.0
        hv += (x - next_x) * y
    return float(hv)


def select_linear(q_values):
    chosen = []
    for w in WEIGHTS:
        scores = w * q_values[:, 0] + (1.0 - w) * q_values[:, 1]
        chosen.append(int(np.argmax(scores)))
    return sorted(set(chosen))


def select_epsilon(q_values):
    chosen = []
    for t in COMFORT_TARGETS:
        feasible = [i for i in range(len(q_values)) if q_values[i, 1] >= t - 1e-9]
        if feasible:
            best = max(feasible, key=lambda i: (q_values[i, 0], q_values[i, 1]))
            chosen.append(int(best))
    return sorted(set(chosen))


def run_seed(seed):
    torch.manual_seed(seed)
    torch.set_num_threads(2)
    g = torch.Generator().manual_seed(100 + seed)
    actions = torch.randint(0, ACTIONS, (N_DATA,), generator=g)
    onehot = torch.nn.functional.one_hot(actions, ACTIONS).float()
    targets = TRUE_R[actions] + NOISE * torch.randn(N_DATA, OBJ, generator=g)
    model = VectorQ()
    opt = torch.optim.Adam(model.parameters(), lr=LR)
    t0 = time.time()
    for _ in range(STEPS):
        idx = torch.randint(0, N_DATA, (BATCH,))
        pred = model(onehot[idx])
        loss = torch.nn.functional.mse_loss(pred, targets[idx])
        opt.zero_grad(set_to_none=True)
        loss.backward()
        opt.step()
    with torch.no_grad():
        pred_all = model(torch.eye(ACTIONS)).numpy()
    true_all = TRUE_R.numpy()
    mae = float(np.abs(pred_all - true_all).mean())
    true_front = true_all[pareto_mask(true_all)]
    lin_actions = select_linear(pred_all)
    eps_actions = select_epsilon(pred_all)
    # Hypervolume evaluated on the true reward vectors of selected actions.
    lin_front = true_all[lin_actions]
    eps_front = true_all[eps_actions]
    return {
        "seed": seed, "mae": mae, "pred_all": pred_all.tolist(),
        "true_front_size": len(true_front),
        "lin_actions": lin_actions, "lin_coverage": len(lin_actions) / len(true_front),
        "eps_actions": eps_actions, "eps_coverage": len(eps_actions) / len(true_front),
        "true_hv": hypervolume_2d(true_front),
        "lin_hv": hypervolume_2d(lin_front),
        "eps_hv": hypervolume_2d(eps_front),
        "loss": float(loss.detach()), "wall": time.time() - t0,
    }


def main():
    rows = [run_seed(s) for s in SEEDS]
    for r in rows:
        print(
            f"MORL_SMOKE seed={r['seed']} mae={r['mae']:.4f} "
            f"true_front_size={r['true_front_size']} "
            f"linear_actions={r['lin_actions']} linear_cover={r['lin_coverage']:.2f} "
            f"eps_actions={r['eps_actions']} eps_cover={r['eps_coverage']:.2f} "
            f"hv_true={r['true_hv']:.4f} hv_linear={r['lin_hv']:.4f} "
            f"hv_eps={r['eps_hv']:.4f} loss={r['loss']:.4f} "
            f"wall_s={r['wall']:.2f}",
            flush=True,
        )
    print(
        f"MORL_SMOKE_SUMMARY seeds={len(rows)} "
        f"mae={np.mean([r['mae'] for r in rows]):.4f} "
        f"linear_cover={np.mean([r['lin_coverage'] for r in rows]):.2f} "
        f"eps_cover={np.mean([r['eps_coverage'] for r in rows]):.2f} "
        f"hv_true={np.mean([r['true_hv'] for r in rows]):.4f} "
        f"hv_linear={np.mean([r['lin_hv'] for r in rows]):.4f} "
        f"hv_eps={np.mean([r['eps_hv'] for r in rows]):.4f} "
        f"linear_B_selected={sum(1 in r['lin_actions'] for r in rows)}/{len(rows)} "
        f"eps_B_selected={sum(1 in r['eps_actions'] for r in rows)}/{len(rows)} "
        f"wall_s={sum(r['wall'] for r in rows):.2f}",
        flush=True,
    )
    print("MORL_SMOKE_DONE", flush=True)


if __name__ == "__main__":
    main()
