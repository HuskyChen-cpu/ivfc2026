"""CPU smoke: model-generated data augmentation for offline CQL (mock).

Not COMBO/MOPO: one-step ensemble dynamics augmentation, then d3rlpy CQL.
Compare real-only vs real + model transitions.  Weak-base mock data.
"""
from __future__ import annotations

import os
import sys
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
from d3rlpy.algos import CQLConfig
from d3rlpy.constants import ActionSpace
from d3rlpy.dataset import MDPDataset

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "mock_ivfc_env"))
from ivfc_mock_env import IVFCBellEnv  # noqa: E402

ALPHA = 0.25
EPISODES = int(os.environ.get("EPISODES", "160"))
TRAIN_STEPS = int(os.environ.get("TRAIN_STEPS", "20000"))
N_MODEL = int(os.environ.get("N_MODEL", "20000"))
N_STEPS = int(os.environ.get("N_STEPS", "3000"))
EVAL_EPISODES = int(os.environ.get("EVAL_EPISODES", "10"))
SEED = int(os.environ.get("SEED", "0"))


def base_action(obs):
    return np.array([0.35, 0.0, 0.0], dtype=np.float32)


def act(obs, residual):
    a = base_action(obs) + ALPHA * np.asarray(residual, dtype=np.float32)
    a[0] = np.clip(a[0], 0.0, 1.0)
    a[1] = np.clip(a[1], 0.0, 1.0)
    a[2] = np.clip(a[2], -1.0, 1.0)
    return a


def collect():
    rng = np.random.default_rng(SEED)
    obs_l, act_l, rew_l, done_l, ep_l = [], [], [], [], []
    total = 0
    for ep in range(EPISODES):
        env = IVFCBellEnv(seed=8000 + ep)
        obs, _ = env.reset(seed=8000 + ep)
        done = False
        while not done:
            residual = np.clip(rng.normal(0.0, 0.4, size=3), -1.0, 1.0).astype(np.float32)
            nxt, reward, term, trunc, info = env.step(act(obs, residual))
            obs_l.append(obs.astype(np.float32))
            act_l.append(residual)
            rew_l.append(float(reward))
            done_l.append(float(bool(term or trunc)))
            ep_l.append(ep)
            obs = nxt
            done = bool(term or trunc)
            total += 1
            if total >= TRAIN_STEPS:
                break
        if total >= TRAIN_STEPS:
            break
    return (np.stack(obs_l), np.stack(act_l), np.asarray(rew_l, np.float32),
            np.asarray(done_l, np.float32), np.asarray(ep_l))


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


def fit_dynamics(obs, act, rew, nxt, train_mask, n_models=3, epochs=30):
    x = np.concatenate([obs, act], axis=1)
    y = np.concatenate([nxt - obs, rew[:, None]], axis=1)
    xtr, ytr = x[train_mask], y[train_mask]
    xm, xs = xtr.mean(0, keepdims=True), xtr.std(0, keepdims=True) + 1e-6
    ym, ys = ytr.mean(0, keepdims=True), ytr.std(0, keepdims=True) + 1e-6
    xt = torch.from_numpy((xtr - xm) / xs)
    yt = torch.from_numpy((ytr - ym) / ys)
    models = []
    for m in range(n_models):
        torch.manual_seed(SEED + m)
        model = Dynamics(x.shape[1], y.shape[1])
        opt = torch.optim.Adam(model.parameters(), lr=1e-3)
        loss_fn = nn.MSELoss()
        for epoch in range(epochs):
            perm = torch.randperm(len(xt))
            for i in range(0, len(xt), 256):
                idx = perm[i:i + 256]
                opt.zero_grad()
                loss = loss_fn(model(xt[idx]), yt[idx])
                loss.backward()
                opt.step()
        models.append(model)
    return models, xm, xs, ym, ys


def gen_model_data(models, xm, xs, ym, ys, obs, act, n):
    rng = np.random.default_rng(SEED + 999)
    idx = rng.choice(len(obs), size=n, replace=True)
    x = np.concatenate([obs[idx], act[idx]], axis=1)
    xb = torch.from_numpy((x - xm) / xs)
    preds = []
    with torch.no_grad():
        for model in models:
            preds.append(model(xb).numpy())
    pred = np.mean(preds, axis=0) * ys + ym
    nxt = obs[idx] + pred[:, :10]
    rew = pred[:, 10]
    return nxt.astype(np.float32), act[idx].astype(np.float32), rew.astype(np.float32)


def eval_policy(algo, seed0=123):
    rets, costs, progs = [], [], []
    for ep in range(EVAL_EPISODES):
        env = IVFCBellEnv(seed=seed0 + ep)
        obs, _ = env.reset(seed=seed0 + ep)
        done = False
        ret = cost = 0.0
        while not done:
            residual = np.asarray(algo.predict(obs[None].astype(np.float32))[0], dtype=np.float32)
            obs, reward, term, trunc, info = env.step(act(obs, residual))
            ret += reward
            cost += float(info.get("cost", 0.0))
            done = bool(term or trunc)
        rets.append(ret)
        costs.append(cost)
        progs.append(float(info.get("progress", 0.0)))
    return dict(reward=float(np.mean(rets)), cost=float(np.mean(costs)),
                progress=float(np.mean(progs)))


def train_cql(obs, act, rew, done, tag):
    ds = MDPDataset(observations=obs, actions=act, rewards=rew, terminals=done,
                    action_space=ActionSpace.CONTINUOUS, action_size=3)
    torch.manual_seed(SEED)
    np.random.seed(SEED)
    algo = CQLConfig(batch_size=256, actor_learning_rate=3e-4,
                     critic_learning_rate=3e-4, temp_learning_rate=3e-4,
                     gamma=0.98, conservative_weight=5.0).create(device="cpu:0")
    t0 = time.time()
    algo.fit(ds, n_steps=N_STEPS, n_steps_per_epoch=max(500, N_STEPS // 5),
             show_progress=False)
    m = eval_policy(algo)
    print(f"MODEL_AUG_RESULT tag={tag} n={len(obs)} train_wall_s={time.time()-t0:.1f} {m}",
          flush=True)


def main():
    t0 = time.time()
    obs, act, rew, done, ep = collect()
    print(f"MODEL_AUG_DATA n={len(obs)} episodes={ep.max()+1}", flush=True)
    val_eps = np.unique(ep)[-20:]
    tr = ~np.isin(ep, val_eps)
    nxt = np.zeros_like(obs)
    for i in range(len(obs) - 1):
        if ep[i] == ep[i + 1]:
            nxt[i] = obs[i + 1]
    models, xm, xs, ym, ys = fit_dynamics(obs, act, rew, nxt, tr)
    m_obs, m_act, m_rew = gen_model_data(models, xm, xs, ym, ys, obs[tr], act[tr], N_MODEL)
    print(f"MODEL_AUG_GEN n_model={len(m_obs)}", flush=True)
    train_cql(obs[tr], act[tr], rew[tr], done[tr], "real")
    train_cql(np.concatenate([obs[tr], m_obs]), np.concatenate([act[tr], m_act]),
              np.concatenate([rew[tr], m_rew]),
              np.concatenate([done[tr], np.zeros(len(m_obs), np.float32)]), "real_model")
    print(f"MODEL_AUG_DONE wall_s={time.time()-t0:.1f}", flush=True)


if __name__ == "__main__":
    main()
