"""CPU probe: can an offline cost critic predict cost-to-go on mock IVFC?

Offline safe RL (COptiDICE/PDCA) needs a usable cost signal.  This probe
collects transitions with random residual, computes discounted cost-to-go and
reward-to-go per episode, trains an MLP critic on train episodes, and checks
holdout MSE / rank correlation.  No policy training.
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "mock_ivfc_env"))
from ivfc_mock_env import IVFCBellEnv  # noqa: E402

OBS_DIM = 10
ACT_DIM = 3
ALPHA = 0.15
GAMMA = 0.99
TRAIN_EPISODES = int(os.environ.get("TRAIN_EPISODES", "200"))
TRAIN_STEPS = int(os.environ.get("TRAIN_STEPS", "30000"))
EPOCHS = int(os.environ.get("EPOCHS", "40"))
BATCH = 256
SEED = int(os.environ.get("SEED", "0"))
DATA_MODE = os.environ.get("DATA_MODE", "residual")


def base_action(obs):
    speed, lateral, heading, target_speed = obs[0], obs[1], obs[2], obs[3]
    throttle = float(np.clip(0.45 + 0.25 * (target_speed - speed), 0.0, 1.0))
    steer = float(np.clip(-0.4 * lateral - 0.8 * heading, -1.0, 1.0))
    return np.array([throttle, 0.0, steer], dtype=np.float32)


def action_from_residual(obs, residual, base="strong"):
    if base == "weak":
        b = np.array([0.35, 0.0, 0.0], dtype=np.float32)
    else:
        b = base_action(obs)
    a = b + ALPHA * np.asarray(residual, dtype=np.float32)
    a[0] = np.clip(a[0], 0.0, 1.0)
    a[1] = np.clip(a[1], 0.0, 1.0)
    a[2] = np.clip(a[2], -1.0, 1.0)
    return a


def collect():
    rng = np.random.default_rng(SEED)
    xs, rs, cs, csteps, eps = [], [], [], [], []
    total = 0
    for ep in range(TRAIN_EPISODES):
        seed = 5000 + ep
        env = IVFCBellEnv(seed=seed)
        obs, _ = env.reset(seed=seed)
        done = False
        ep_r, ep_c = [], []
        while not done:
            if DATA_MODE == "mixed":
                kind = ep % 3
                if kind == 2:
                    action = np.array([rng.uniform(0.0, 1.0), 0.0,
                                       rng.uniform(-1.0, 1.0)], dtype=np.float32)
                else:
                    residual = np.clip(rng.normal(0.0, 0.4, size=3), -1.0, 1.0).astype(np.float32)
                    action = action_from_residual(obs, residual, base="weak" if kind == 1 else "strong")
            else:
                residual = np.clip(rng.normal(0.0, 0.4, size=3), -1.0, 1.0).astype(np.float32)
                action = action_from_residual(obs, residual)
            nxt, reward, term, trunc, info = env.step(action)
            xs.append(np.concatenate([obs, action]).astype(np.float32))
            ep_r.append(float(reward))
            step_c = float(info.get("cost", 0.0))
            ep_c.append(step_c)
            csteps.append(step_c)
            eps.append(ep)
            obs = nxt
            done = bool(term or trunc)
            total += 1
            if total >= TRAIN_STEPS:
                break
        # discounted to-go per episode
        gr = np.zeros(len(ep_r), dtype=np.float32)
        gc = np.zeros(len(ep_c), dtype=np.float32)
        acc_r = acc_c = 0.0
        for i in range(len(ep_r) - 1, -1, -1):
            acc_r = ep_r[i] + GAMMA * acc_r
            acc_c = ep_c[i] + GAMMA * acc_c
            gr[i] = acc_r
            gc[i] = acc_c
        rs.extend(gr.tolist())
        cs.extend(gc.tolist())
        if total >= TRAIN_STEPS:
            break
    return (np.asarray(xs), np.asarray(rs, dtype=np.float32), np.asarray(cs, dtype=np.float32), np.asarray(csteps, dtype=np.float32), np.asarray(eps))


class Critic(nn.Module):
    def __init__(self, in_dim, hidden=256):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(in_dim, hidden), nn.ReLU(),
            nn.Linear(hidden, hidden), nn.ReLU(),
            nn.Linear(hidden, hidden), nn.ReLU(),
            nn.Linear(hidden, 1),
        )

    def forward(self, x):
        return self.net(x).squeeze(-1)


def rankdata(a):
    order = np.argsort(a, kind="mergesort")
    ranks = np.empty(len(a), dtype=np.float64)
    ranks[order] = np.arange(len(a), dtype=np.float64)
    vals = a[order]
    i = 0
    while i < len(vals):
        j = i + 1
        while j < len(vals) and vals[j] == vals[i]:
            j += 1
        if j - i > 1:
            ranks[order[i:j]] = (i + j - 1) / 2.0
        i = j
    return ranks


def pearson(a, b):
    a = a - a.mean(); b = b - b.mean()
    return float((a * b).sum() / (np.sqrt((a * a).sum() * (b * b).sum()) + 1e-12))


def spearman(a, b):
    return pearson(rankdata(a), rankdata(b))


def fit(x, y, x_mean, x_std, y_mean, y_std, seed):
    xt = torch.from_numpy((x - x_mean) / x_std)
    yt = torch.from_numpy((y - y_mean) / y_std)
    torch.manual_seed(seed)
    model = Critic(x.shape[1])
    opt = torch.optim.Adam(model.parameters(), lr=1e-3)
    loss_fn = nn.MSELoss()
    for epoch in range(EPOCHS):
        perm = torch.randperm(len(xt))
        for i in range(0, len(xt), BATCH):
            idx = perm[i:i + BATCH]
            opt.zero_grad()
            loss = loss_fn(model(xt[idx]), yt[idx])
            loss.backward()
            opt.step()
        if (epoch + 1) % 10 == 0:
            with torch.no_grad():
                val = float(loss_fn(model(xt), yt).item())
            print(f"OFFLINE_COST_TRAIN seed={seed} epoch={epoch+1} train_mse={val:.5f}", flush=True)
    return model


def metrics(name, model, x, y, x_mean, x_std, y_mean, y_std):
    with torch.no_grad():
        pred = model(torch.from_numpy((x - x_mean) / x_std)).numpy() * y_std + y_mean
    err = (pred - y) ** 2 / (y_std ** 2)
    mse = float(err.mean())
    var = float(((y - y.mean()) ** 2 / (y_std ** 2)).mean())
    k = max(1, len(y) // 10)
    order = np.argsort(pred)
    low, high = order[:k], order[-k:]
    return {
        "name": name,
        "n": int(len(y)),
        "mse_std": mse,
        "var_std": var,
        "r2": float(1.0 - mse / (var + 1e-12)),
        "pearson": pearson(pred, y),
        "spearman": spearman(pred, y),
        "top_decile_actual": float(y[high].mean()),
        "bottom_decile_actual": float(y[low].mean()),
        "top_over_bottom": float(y[high].mean() / (y[low].mean() + 1e-9)),
        "actual_mean": float(y.mean()),
        "actual_positive_rate": float((y > 1e-6).mean()),
    }


def main():
    t0 = time.time()
    x, r, c, cstep, ep = collect()
    print(f"OFFLINE_COST_DATA mode={DATA_MODE} n={len(x)} episodes={ep.max()+1} "
          f"cost_step_rate={float((cstep > 0).mean()):.4f} "
          f"cost_to_go_positive_rate={float((c > 0).mean()):.4f}", flush=True)
    val_eps = np.unique(ep)[-40:]
    tr = ~np.isin(ep, val_eps)
    va = np.isin(ep, val_eps)
    xtr, xva = x[tr], x[va]
    x_mean, x_std = xtr.mean(0, keepdims=True), xtr.std(0, keepdims=True) + 1e-6
    results = {}
    for name, y in [("cost", c), ("reward", r)]:
        ytr, yva = y[tr], y[va]
        y_mean, y_std = ytr.mean(), ytr.std() + 1e-6
        model = fit(xtr, ytr, x_mean, x_std, y_mean, y_std, SEED)
        res = metrics(name, model, xva, yva, x_mean, x_std, y_mean, y_std)
        results[name] = res
        print("OFFLINE_COST_RESULT " + json.dumps(res, sort_keys=True), flush=True)
    print(f"OFFLINE_COST_DONE n_train={int(tr.sum())} n_val={int(va.sum())} "
          f"wall_s={time.time()-t0:.1f}", flush=True)


if __name__ == "__main__":
    main()
