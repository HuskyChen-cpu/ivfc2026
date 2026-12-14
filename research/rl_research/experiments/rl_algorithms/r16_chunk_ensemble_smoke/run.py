"""CPU smoke: causal temporal ensembling for an action-chunk head.

Toy MLP on synthetic r16 data:
  - per-step head: 1 forward per step;
  - chunk open-loop: 1 forward per H steps, execute H actions;
  - chunk receding: 1 forward per step, execute first action;
  - chunk + temporal ensembling: one forward per step, aggregate past chunks.
Not ACT (no Transformer/CVAE), not a CARLA benchmark.
"""
import os
import sys
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "r16_transitions"))
from build_transitions import build_episodes  # noqa: E402

H = 10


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


def stack_all(episodes):
    states, actions = [], []
    for ep in episodes:
        states.append(np.stack([t.state for t in ep]))
        actions.append(np.stack([t.action for t in ep]))
    return states, actions


def build_chunks(episodes, horizon=H):
    states, chunks = [], []
    for ep in episodes:
        s = np.stack([t.state for t in ep]).astype(np.float32)
        a = np.stack([t.action for t in ep]).astype(np.float32)
        for i in range(len(a) - horizon + 1):
            states.append(s[i])
            chunks.append(a[i:i + horizon])
    return np.stack(states), np.stack(chunks)


class Head(nn.Module):
    def __init__(self, in_dim, horizon, hidden=128):
        super().__init__()
        self.horizon = horizon
        self.net = nn.Sequential(
            nn.Linear(in_dim, hidden), nn.ReLU(),
            nn.Linear(hidden, hidden), nn.ReLU(),
            nn.Linear(hidden, horizon * 3),
        )

    def forward(self, x):
        y = self.net(x).view(-1, self.horizon, 3)
        return torch.cat([torch.sigmoid(y[..., 0:1]), torch.sigmoid(y[..., 1:2]),
                          torch.tanh(y[..., 2:3])], dim=-1)


def train(model, states, targets, first_weight=0.0, epochs=300, batch=128, lr=1e-3):
    opt = torch.optim.Adam(model.parameters(), lr=lr, weight_decay=1e-4)
    x = torch.as_tensor(states)
    y = torch.as_tensor(targets)
    n = len(x)
    for _ in range(epochs):
        perm = torch.randperm(n)
        for i in range(0, n, batch):
            idx = perm[i:i + batch]
            pred = model(x[idx])
            loss = ((pred - y[idx]) ** 2).mean()
            if first_weight > 0:
                loss = loss + first_weight * ((pred[:, :1, :] - y[idx, :1, :]) ** 2).mean()
            opt.zero_grad(); loss.backward(); opt.step()


def predict_chunks(model, states):
    with torch.no_grad():
        return model(torch.as_tensor(states)).numpy()


def main():
    t0 = time.time()
    seed = int(os.environ.get("SEED", "0"))
    torch.manual_seed(seed); np.random.seed(seed)
    episodes = list(build_episodes(make_rows(), max_gap=5))
    train_eps, val_eps, val_cases = split_by_case(episodes, val_cases=4, seed=0)
    tr_s, tr_c = build_chunks(train_eps)
    tr_all_s, tr_all_a = stack_all(train_eps)
    tr_all_s = np.concatenate(tr_all_s); tr_all_a = np.concatenate(tr_all_a)

    # per-step head trained on all train transitions (deployment-like)
    torch.manual_seed(seed)
    step = Head(tr_s.shape[1], horizon=1)
    train(step, tr_all_s, tr_all_a[:, None, :])
    # chunk head with first-action weight=5 (best from previous smoke)
    torch.manual_seed(seed)
    chunk = Head(tr_s.shape[1], horizon=H)
    train(chunk, tr_s, tr_c, first_weight=5.0)

    per_step_err, open_loop_err = [], []
    receding_err = []
    ens = {0.0: [], 0.2: [], 0.5: []}

    for ep in val_eps:
        s = np.stack([t.state for t in ep]).astype(np.float32)
        a = np.stack([t.action for t in ep]).astype(np.float32)
        max_j = len(a) - H
        if max_j <= 0:
            continue
        chunk_preds = predict_chunks(chunk, s)  # (T,H,3), last starts unused

        # per-step
        with torch.no_grad():
            step_pred = step(torch.as_tensor(s)).numpy()[:, 0, :]
        per_step_err.append((step_pred[:max_j + 1] - a[:max_j + 1]) ** 2)

        # open-loop: one chunk per H steps, execute all H actions
        for start in range(0, max_j + 1, H):
            end = min(start + H, max_j + 1)
            open_loop_err.append((chunk_preds[start, :end - start, :] - a[start:end]) ** 2)

        # receding: one forward per step, first action
        receding_err.append((chunk_preds[:max_j + 1, 0, :] - a[:max_j + 1]) ** 2)

        # causal temporal ensembling: average past chunks for each step
        for j in range(max_j + 1):
            starts = range(max(0, j - H + 1), min(j, max_j) + 1)
            for decay in ens:
                num = np.zeros(3, dtype=np.float32)
                den = 0.0
                for i in starts:
                    w = np.exp(-decay * (j - i))
                    num += w * chunk_preds[i, j - i, :]
                    den += w
                pred = num / max(den, 1e-8)
                ens[decay].append((pred - a[j]) ** 2)

    def mse(parts):
        return float(np.mean(np.concatenate(parts)))

    print(f"ENSEMBLE_SPLIT seed={seed} train={len(tr_s)} val_cases={val_cases} horizon={H}", flush=True)
    print(f"ENSEMBLE_RESULT seed={seed} per_step_mse={mse(per_step_err):.6f} "
          f"open_loop_mse={mse(open_loop_err):.6f} "
          f"receding_first_mse={mse(receding_err):.6f} "
          f"ensemble_uniform_mse={mse(ens[0.0]):.6f} "
          f"ensemble_d0.2_mse={mse(ens[0.2]):.6f} "
          f"ensemble_d0.5_mse={mse(ens[0.5]):.6f} "
          f"wall_s={time.time()-t0:.1f}", flush=True)


if __name__ == "__main__":
    main()
