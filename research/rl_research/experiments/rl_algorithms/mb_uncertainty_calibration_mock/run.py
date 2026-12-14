"""CPU probe: is ensemble uncertainty correlated with dynamics error?

MOPO/MOReL need a useful uncertainty signal: high ensemble disagreement should
mean high prediction error, especially on shifted/OOD observations.  This is a
dynamics-only probe (no policy training), using mock IVFC transitions.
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
TRAIN_EPISODES = int(os.environ.get("TRAIN_EPISODES", "200"))
TRAIN_STEPS = int(os.environ.get("TRAIN_STEPS", "30000"))
N_MODELS = int(os.environ.get("N_MODELS", "5"))
EPOCHS = int(os.environ.get("EPOCHS", "30"))
BATCH = 256
SEED = int(os.environ.get("SEED", "0"))


def base_action(obs):
    speed, lateral, heading, target_speed = obs[0], obs[1], obs[2], obs[3]
    throttle = float(np.clip(0.45 + 0.25 * (target_speed - speed), 0.0, 1.0))
    steer = float(np.clip(-0.4 * lateral - 0.8 * heading, -1.0, 1.0))
    return np.array([throttle, 0.0, steer], dtype=np.float32)


def action_from_residual(obs, residual):
    a = base_action(obs) + ALPHA * np.asarray(residual, dtype=np.float32)
    a[0] = np.clip(a[0], 0.0, 1.0)
    a[1] = np.clip(a[1], 0.0, 1.0)
    a[2] = np.clip(a[2], -1.0, 1.0)
    return a


def collect():
    rng = np.random.default_rng(SEED)
    xs, ys, eps = [], [], []
    total = 0
    for ep in range(TRAIN_EPISODES):
        seed = 5000 + ep
        env = IVFCBellEnv(seed=seed)
        obs, _ = env.reset(seed=seed)
        done = False
        while not done:
            residual = np.clip(rng.normal(0.0, 0.4, size=3), -1.0, 1.0).astype(np.float32)
            action = action_from_residual(obs, residual)
            nxt, reward, term, trunc, _ = env.step(action)
            xs.append(np.concatenate([obs, action]).astype(np.float32))
            ys.append(np.concatenate([nxt - obs, [reward]]).astype(np.float32))
            eps.append(ep)
            obs = nxt
            done = bool(term or trunc)
            total += 1
            if total >= TRAIN_STEPS:
                break
        if total >= TRAIN_STEPS:
            break
    return np.asarray(xs), np.asarray(ys), np.asarray(eps)


class Dynamics(nn.Module):
    def __init__(self, in_dim, out_dim, hidden=256):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(in_dim, hidden), nn.ReLU(),
            nn.Linear(hidden, hidden), nn.ReLU(),
            nn.Linear(hidden, hidden), nn.ReLU(),
            nn.Linear(hidden, out_dim),
        )

    def forward(self, x):
        return self.net(x)


def rankdata(a):
    order = np.argsort(a, kind="mergesort")
    ranks = np.empty(len(a), dtype=np.float64)
    ranks[order] = np.arange(len(a), dtype=np.float64)
    # average ties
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
    a = a - a.mean()
    b = b - b.mean()
    den = np.sqrt((a * a).sum() * (b * b).sum()) + 1e-12
    return float((a * b).sum() / den)


def spearman(a, b):
    return pearson(rankdata(a), rankdata(b))


def metrics(name, preds, y, y_std):
    # preds: [M, N, D]; y: [N, D]
    mean_pred = preds.mean(0)
    err = np.abs(mean_pred - y) / y_std  # dimensionless per-dim error
    std = preds.std(0) / y_std
    err_tot = err.mean(1)
    std_tot = std.mean(1)
    err_d = err[:, :OBS_DIM].mean(1)
    std_d = std[:, :OBS_DIM].mean(1)
    err_r = err[:, OBS_DIM]
    std_r = std[:, OBS_DIM]
    # top/bottom decile by uncertainty
    k = max(1, len(std_tot) // 10)
    order = np.argsort(std_tot)
    low, high = order[:k], order[-k:]
    mse = float(((mean_pred - y) ** 2 / (y_std ** 2)).mean())
    single_mse = float(np.mean([((p - y) ** 2 / (y_std ** 2)).mean() for p in preds]))
    out = {
        "name": name,
        "n": int(len(y)),
        "mse_std": mse,
        "single_mse_std": single_mse,
        "mean_std": float(std_tot.mean()),
        "pearson_std_err": pearson(std_tot, err_tot),
        "spearman_std_err": spearman(std_tot, err_tot),
        "pearson_std_err_delta": pearson(std_d, err_d),
        "spearman_std_err_delta": spearman(std_d, err_d),
        "pearson_std_err_reward": pearson(std_r, err_r),
        "spearman_std_err_reward": spearman(std_r, err_r),
        "top_decile_err": float(err_tot[high].mean()),
        "bottom_decile_err": float(err_tot[low].mean()),
        "top_over_bottom_err": float(err_tot[high].mean() / (err_tot[low].mean() + 1e-12)),
    }
    return out


def main():
    t0 = time.time()
    x, y, ep = collect()
    print(f"MB_UNCERT_DATA n={len(x)} episodes={ep.max()+1}", flush=True)
    val_eps = np.unique(ep)[-40:]
    train_mask = ~np.isin(ep, val_eps)
    val_mask = np.isin(ep, val_eps)
    x_train, y_train = x[train_mask], y[train_mask]
    x_val, y_val = x[val_mask], y[val_mask]
    ep_train = ep[train_mask]

    x_mean = x_train.mean(0, keepdims=True)
    x_std = x_train.std(0, keepdims=True) + 1e-6
    y_mean = y_train.mean(0, keepdims=True)
    y_std = y_train.std(0, keepdims=True) + 1e-6
    xt = torch.from_numpy((x_train - x_mean) / x_std)
    yt = torch.from_numpy((y_train - y_mean) / y_std)
    xv = torch.from_numpy((x_val - x_mean) / x_std)
    yv = torch.from_numpy((y_val - y_mean) / y_std)

    models = []
    train_eps_unique = np.unique(ep_train)
    for m in range(N_MODELS):
        rng = np.random.default_rng(SEED + 100 + m)
        boot_eps = rng.choice(train_eps_unique, size=len(train_eps_unique), replace=True)
        boot_mask = np.isin(ep_train, boot_eps)
        xb, yb = xt[boot_mask], yt[boot_mask]
        torch.manual_seed(SEED + m)
        model = Dynamics(x.shape[1], y.shape[1])
        opt = torch.optim.Adam(model.parameters(), lr=1e-3)
        loss_fn = nn.MSELoss()
        for epoch in range(EPOCHS):
            perm = torch.randperm(len(xb))
            for i in range(0, len(xb), BATCH):
                idx = perm[i:i + BATCH]
                opt.zero_grad()
                loss = loss_fn(model(xb[idx]), yb[idx])
                loss.backward()
                opt.step()
            if (epoch + 1) % 10 == 0:
                with torch.no_grad():
                    val = float(loss_fn(model(xv), yv).item())
                print(f"MB_UNCERT_TRAIN model={m} epoch={epoch+1} val_mse={val:.5f}", flush=True)
        models.append(model)

    def predict_all(x_in):
        xb = torch.from_numpy((x_in - x_mean) / x_std)
        outs = []
        with torch.no_grad():
            for model in models:
                p = model(xb).numpy() * y_std + y_mean
                outs.append(p)
        return np.stack(outs, axis=0)

    results = []
    preds = predict_all(x_val)
    results.append(metrics("clean", preds, y_val, y_std))

    x_lat = x_val.copy(); x_lat[:, 1] += 0.5
    preds_lat = predict_all(x_lat)
    results.append(metrics("lat+0.5", preds_lat, y_val, y_std))

    x_head = x_val.copy(); x_head[:, 2] += 0.1
    preds_head = predict_all(x_head)
    results.append(metrics("head+0.1", preds_head, y_val, y_std))

    x_noise = x_val.copy()
    rng = np.random.default_rng(123)
    x_noise[:, :4] += rng.normal(0.0, 0.1, size=(len(x_noise), 4))
    preds_noise = predict_all(x_noise)
    results.append(metrics("noise0.1", preds_noise, y_val, y_std))

    for r in results:
        print("MB_UNCERT_RESULT " + json.dumps(r, sort_keys=True), flush=True)
    print(f"MB_UNCERT_DONE n_train={len(x_train)} n_val={len(x_val)} "
          f"models={N_MODELS} wall_s={time.time()-t0:.1f}", flush=True)


if __name__ == "__main__":
    main()
