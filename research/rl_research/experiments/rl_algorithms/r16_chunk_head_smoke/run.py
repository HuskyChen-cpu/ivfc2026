"""CPU smoke: per-step regression vs action-chunk head on synthetic r16 data.

Toy MLP experiment, NOT ACT and NOT a CARLA benchmark:
  - synthetic 53-D state and proxy 3-D actions;
  - per-step head: state -> one action;
  - chunk head: state -> H=10 future actions (one forward);
  - compare first-action MSE and CPU latency per action.
"""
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
        throttle = torch.sigmoid(y[..., 0:1])
        brake = torch.sigmoid(y[..., 1:2])
        steer = torch.tanh(y[..., 2:3])
        return torch.cat([throttle, brake, steer], dim=-1)


def train(model, states, targets, epochs=300, batch=128, lr=1e-3):
    opt = torch.optim.Adam(model.parameters(), lr=lr, weight_decay=1e-4)
    x = torch.as_tensor(states)
    y = torch.as_tensor(targets)
    n = len(x)
    for ep in range(epochs):
        perm = torch.randperm(n)
        for i in range(0, n, batch):
            idx = perm[i:i + batch]
            loss = ((model(x[idx]) - y[idx]) ** 2).mean()
            opt.zero_grad(); loss.backward(); opt.step()
    return float(loss.detach())


def mse(model, states, targets):
    with torch.no_grad():
        pred = model(torch.as_tensor(states))
    return float(torch.mean((pred - torch.as_tensor(targets)) ** 2))


def latency_ms(model, state, repeats=100):
    model.eval()
    x = torch.as_tensor(state[None, :], dtype=torch.float32)
    with torch.no_grad():
        for _ in range(10):
            model(x)
        t0 = time.perf_counter()
        for _ in range(repeats):
            model(x)
        return (time.perf_counter() - t0) * 1000.0 / repeats


def main():
    t0 = time.time()
    torch.manual_seed(0); np.random.seed(0)
    episodes = list(build_episodes(make_rows(), max_gap=5))
    train_eps, val_eps, val_cases = split_by_case(episodes, val_cases=4, seed=0)
    tr_s, tr_c = build_chunks(train_eps)
    va_s, va_c = build_chunks(val_eps)
    print(f"CHUNK_SPLIT train={len(tr_s)} val={len(va_s)} horizon={H} "
          f"state_dim={tr_s.shape[1]} val_cases={val_cases}", flush=True)

    # per-step head: train on the first action of each chunk (fair 1-forward comparison)
    step = Head(tr_s.shape[1], horizon=1)
    train(step, tr_s, tr_c[:, :1, :])
    step_first = mse(step, va_s, va_c[:, :1, :])

    # chunk head: predict H actions in one forward
    chunk = Head(tr_s.shape[1], horizon=H)
    train(chunk, tr_s, tr_c)
    chunk_first = mse(chunk, va_s, va_c[:, :1, :])
    chunk_all = mse(chunk, va_s, va_c)

    lat_step = latency_ms(step, va_s[0])
    lat_chunk = latency_ms(chunk, va_s[0])

    print(f"CHUNK_RESULT per_step_first_mse={step_first:.6f} "
          f"chunk_first_mse={chunk_first:.6f} chunk_all_mse={chunk_all:.6f} "
          f"latency_step_ms={lat_step:.3f} latency_chunk_ms={lat_chunk:.3f} "
          f"latency_chunk_per_action_ms={lat_chunk/H:.3f} "
          f"wall_s={time.time()-t0:.1f}", flush=True)


if __name__ == "__main__":
    main()
