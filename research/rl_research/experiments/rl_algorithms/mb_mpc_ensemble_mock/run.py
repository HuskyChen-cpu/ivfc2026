"""CPU smoke: ensemble dynamics + uncertainty-penalized CEM MPC (mock).

This is a minimal model-based control probe, not TD-MPC2/Dreamer/PETS:
  1. collect transitions with base controller + random residual;
  2. fit 1 MLP and a 3-model bootstrap ensemble to predict (delta_obs, reward);
  3. at eval, CEM (N=64, 2 iters, elite=8, H=3) with
     - single model,
     - ensemble mean (beta=0),
     - ensemble pessimistic (beta=1, penalize cross-model std).

Compare base controller (zero residual) vs single vs ensemble.  Synthetic mock
only; CPU-only.
"""
from __future__ import annotations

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

ALPHA = 0.15
OBS_DIM = 10
ACT_DIM = 3
HORIZON = 3
NUM_SAMPLES = 128
RESIDUAL_STD = 0.30
TRAIN_EPISODES = 200
TRAIN_STEPS = int(os.environ.get("TRAIN_STEPS", "60000"))
EPOCHS = 50
BATCH = 256
EVAL_EPISODES = int(os.environ.get("EVAL_EPISODES", "5"))
EVAL_SEED0 = 123


def base_action(obs):
    speed, lateral, heading, target_speed = obs[0], obs[1], obs[2], obs[3]
    throttle = float(np.clip(0.45 + 0.25 * (target_speed - speed), 0.0, 1.0))
    steer = float(np.clip(-0.4 * lateral - 0.8 * heading, -1.0, 1.0))
    return np.array([throttle, 0.0, steer], dtype=np.float32)


def base_action_batch(obs):
    speed = obs[:, 0]
    lateral = obs[:, 1]
    heading = obs[:, 2]
    target = obs[:, 3]
    throttle = torch.clamp(0.45 + 0.25 * (target - speed), 0.0, 1.0)
    steer = torch.clamp(-0.4 * lateral - 0.8 * heading, -1.0, 1.0)
    zeros = torch.zeros_like(speed)
    return torch.stack([throttle, zeros, steer], dim=1)


def clip_obs(obs):
    obs = obs.clone()
    obs[:, 0] = obs[:, 0].clamp(0.0, 12.0)
    obs[:, 1] = obs[:, 1].clamp(-3.0, 3.0)
    obs[:, 2] = obs[:, 2].clamp(-0.8, 0.8)
    obs[:, 3] = obs[:, 3].clamp(0.0, 12.0)
    obs[:, 4] = obs[:, 4].clamp(0.0, 20.0)
    obs[:, 5] = obs[:, 5].clamp(-3.0, 3.0)
    obs[:, 6] = obs[:, 6].clamp(-1.0, 1.0)
    obs[:, 7] = obs[:, 7].clamp(0.0, 1.0)
    obs[:, 8] = obs[:, 8].clamp(0.0, 1.0)
    obs[:, 9] = obs[:, 9].clamp(0.0, 120.0)
    return obs


def action_from_residual(obs, residual):
    base = base_action(obs)
    action = base + ALPHA * np.asarray(residual, dtype=np.float32)
    action[0] = np.clip(action[0], 0.0, 1.0)
    action[1] = np.clip(action[1], 0.0, 1.0)
    action[2] = np.clip(action[2], -1.0, 1.0)
    return action


def collect_data(rng):
    xs, ys = [], []
    total = 0
    for ep in range(TRAIN_EPISODES):
        seed = 5000 + ep
        env = IVFCBellEnv(seed=seed)
        obs, _ = env.reset(seed=seed)
        done = False
        while not done:
            residual = rng.normal(0.0, 0.4, size=3).astype(np.float32)
            residual = np.clip(residual, -1.0, 1.0)
            action = action_from_residual(obs, residual)
            nxt, reward, terminated, truncated, _ = env.step(action)
            delta = nxt - obs
            xs.append(np.concatenate([obs, action]).astype(np.float32))
            ys.append(np.concatenate([delta, [reward]]).astype(np.float32))
            obs = nxt
            done = bool(terminated or truncated)
            total += 1
            if total >= TRAIN_STEPS:
                break
        if total >= TRAIN_STEPS:
            break
    return np.asarray(xs), np.asarray(ys)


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


def fit_models(x, y, n_models=1, bootstrap=False, seed=0):
    n = len(x)
    perm = np.random.default_rng(0).permutation(n)
    val_n = max(1, n // 10)
    val_idx, train_idx = perm[:val_n], perm[val_n:]
    x_train, y_train = x[train_idx], y[train_idx]
    x_val, y_val = x[val_idx], y[val_idx]
    x_mean = x_train.mean(0, keepdims=True)
    x_std = x_train.std(0, keepdims=True) + 1e-6
    y_mean = y_train.mean(0, keepdims=True)
    y_std = y_train.std(0, keepdims=True) + 1e-6
    xv = torch.from_numpy((x_val - x_mean) / x_std)
    yv = torch.from_numpy((y_val - y_mean) / y_std)
    models = []
    for m in range(n_models):
        if bootstrap:
            idx = np.random.default_rng(seed + 100 + m).choice(
                train_idx, size=len(train_idx), replace=True)
            xb, yb = x[idx], y[idx]
        else:
            xb, yb = x_train, y_train
        xt = torch.from_numpy((xb - x_mean) / x_std)
        yt = torch.from_numpy((yb - y_mean) / y_std)
        torch.manual_seed(seed + m)
        model = Dynamics(x.shape[1], y.shape[1])
        opt = torch.optim.Adam(model.parameters(), lr=1e-3)
        loss_fn = nn.MSELoss()
        n_train = len(xt)
        for epoch in range(EPOCHS):
            perm2 = torch.randperm(n_train)
            total = 0.0
            for i in range(0, n_train, BATCH):
                bidx = perm2[i:i + BATCH]
                opt.zero_grad()
                loss = loss_fn(model(xt[bidx]), yt[bidx])
                loss.backward()
                opt.step()
                total += float(loss.item()) * len(bidx)
            if (epoch + 1) % 10 == 0:
                with torch.no_grad():
                    val = float(loss_fn(model(xv), yv).item())
                print(f"MB_MPC_ENS_TRAIN model={m} epoch={epoch+1} "
                      f"train_mse={total/n_train:.5f} val_mse={val:.5f}",
                      flush=True)
        models.append(model)
    stats = dict(x_mean=x_mean, x_std=x_std, y_mean=y_mean, y_std=y_std)
    return models, stats


def score_sequences(models, stats, obs, seqs):
    n = len(seqs)
    totals = []
    for model in models:
        obs_t = torch.from_numpy(np.repeat(obs[None, :], n, axis=0)).float()
        total = torch.zeros(n)
        for h in range(HORIZON):
            base = base_action_batch(obs_t)
            action = base + ALPHA * torch.from_numpy(seqs[:, h, :])
            action[:, 0] = action[:, 0].clamp(0.0, 1.0)
            action[:, 1] = action[:, 1].clamp(0.0, 1.0)
            action[:, 2] = action[:, 2].clamp(-1.0, 1.0)
            x = torch.cat([obs_t, action], dim=1)
            x = (x - torch.from_numpy(stats["x_mean"]).float()) / torch.from_numpy(stats["x_std"]).float()
            with torch.no_grad():
                y = model(x)
            y = y * torch.from_numpy(stats["y_std"]).float() + torch.from_numpy(stats["y_mean"]).float()
            obs_t = clip_obs(obs_t + y[:, :OBS_DIM])
            total += y[:, OBS_DIM]
            terminal = (obs_t[:, 1].abs() > 2.0) | (obs_t[:, 9] >= 100.0)
            total = total - 1.0 * terminal.float()
        totals.append(total.numpy())
    arr = np.stack(totals, axis=0)
    return arr.mean(axis=0), arr.std(axis=0)


def cem_action(models, stats, obs, rng, beta=0.0):
    n, elite, iters = 64, 8, 2
    mean = np.zeros((HORIZON, ACT_DIM), dtype=np.float32)
    std = np.full((HORIZON, ACT_DIM), RESIDUAL_STD, dtype=np.float32)
    for _ in range(iters):
        seqs = rng.normal(mean, std, size=(n, HORIZON, ACT_DIM)).astype(np.float32)
        seqs = np.clip(seqs, -1.0, 1.0)
        seqs[0, :, :] = 0.0
        mean_score, std_score = score_sequences(models, stats, obs, seqs)
        scores = mean_score - beta * std_score
        elite_idx = np.argsort(scores)[-elite:]
        mean = seqs[elite_idx].mean(axis=0)
        std = np.clip(seqs[elite_idx].std(axis=0) + 0.05, 0.05, 0.6)
    return mean[0]


def eval_mpc(models, stats, episodes, seed0, method="base", beta=0.0):
    rng = np.random.default_rng(999)
    rets, progresses, speeds, lats = [], [], [], []
    arrivals = offroads = 0
    for ep in range(episodes):
        env = IVFCBellEnv(seed=seed0 + ep)
        obs, _ = env.reset(seed=seed0 + ep)
        done = False
        ret = 0.0
        ep_speed, ep_lat = [], []
        while not done:
            if method == "base":
                residual = np.zeros(3, dtype=np.float32)
            else:
                residual = cem_action(models, stats, obs, rng, beta=beta)
            action = action_from_residual(obs, residual)
            obs, reward, terminated, truncated, info = env.step(action)
            ret += reward
            ep_speed.append(info["speed"])
            ep_lat.append(abs(info["lateral"]))
            done = bool(terminated or truncated)
        rets.append(ret)
        progresses.append(info["progress"])
        speeds.append(np.mean(ep_speed))
        lats.append(np.mean(ep_lat))
        arrivals += int(info["arrival"])
        offroads += int(info["off_road"])
    return (float(np.mean(rets)), float(np.mean(progresses)),
            arrivals, offroads, float(np.mean(speeds)), float(np.mean(lats)))


def main():
    t0 = time.time()
    rng = np.random.default_rng(0)
    x, y = collect_data(rng)
    print(f"MB_MPC_DATA transitions={len(x)} x_dim={x.shape[1]} "
          f"wall_s={time.time()-t0:.1f}", flush=True)
    single, stats = fit_models(x, y, n_models=1, bootstrap=False, seed=0)
    ensemble, _ = fit_models(x, y, n_models=3, bootstrap=True, seed=1)
    print(f"MB_MPC_MODEL_READY wall_s={time.time()-t0:.1f}", flush=True)
    runs = [
        ("base", single, 0.0),
        ("single_cem", single, 0.0),
        ("ens_mean", ensemble, 0.0),
        ("ens_pess", ensemble, 1.0),
    ]
    for name, models, beta in runs:
        r, p, arr, off, spd, lat = eval_mpc(
            models, stats, EVAL_EPISODES, EVAL_SEED0, method=name, beta=beta)
        print(f"MB_MPC_ENS_RESULT method={name} reward={r:.1f} progress={p:.1f} "
              f"arrivals={arr}/{EVAL_EPISODES} offroads={off} "
              f"speed={spd:.2f} abs_lat={lat:.3f}", flush=True)
    print(f"MB_MPC_ENS_ALL_DONE wall_s={time.time()-t0:.1f}", flush=True)


if __name__ == "__main__":
    main()
