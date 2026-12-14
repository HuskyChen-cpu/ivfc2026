"""CPU smoke: does FQL's normalize_q_loss fix Q drift on a multimodal bandit?

Same synthetic contextual bandit as fql_multimodal_smoke: 50% good mode /
50% bad mode, reward only rewards the good mode.  Previous run found alpha=10
peaks at step 500 and then Q drifts/explodes, degrading success and Q ranking.

This script adds the official FQL option `normalize_q_loss`:
    lam = stop_gradient(1 / |q.mean|)
    q_loss = lam * (-q.mean())
and compares baseline vs normalized Q loss over identical data/seeds.

Not official JAX code; not r16/CARLA; not a benchmark.
"""
from __future__ import annotations

import time

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F


OBS_DIM = 10
ACT_DIM = 3
BATCH = 256
STEPS = 2000
FLOW_STEPS = 10
GAMMA = 0.99
TAU = 0.005
LR = 3e-4


def good_action(s):
    return 0.7 * torch.tanh(s[:, :3])


class FlowField(nn.Module):
    def __init__(self, hidden=128):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(OBS_DIM + ACT_DIM + 1, hidden), nn.SiLU(),
            nn.Linear(hidden, hidden), nn.SiLU(),
            nn.Linear(hidden, ACT_DIM),
        )

    def forward(self, obs, x, t):
        return self.net(torch.cat([obs, x, t], dim=-1))


class OneStep(nn.Module):
    def __init__(self, hidden=128):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(OBS_DIM + ACT_DIM, hidden), nn.SiLU(),
            nn.Linear(hidden, hidden), nn.SiLU(),
            nn.Linear(hidden, ACT_DIM),
        )

    def forward(self, obs, z):
        return torch.tanh(self.net(torch.cat([obs, z], dim=-1)))


class Critic(nn.Module):
    def __init__(self, hidden=128):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(OBS_DIM + ACT_DIM, hidden), nn.SiLU(),
            nn.Linear(hidden, hidden), nn.SiLU(),
            nn.Linear(hidden, 2),
        )

    def forward(self, obs, act):
        return self.net(torch.cat([obs, act], dim=-1))


def flow_euler(flow, obs, z):
    x = z
    for i in range(FLOW_STEPS):
        t = torch.full((obs.shape[0], 1), i / FLOW_STEPS)
        x = x + flow(obs, x, t) / FLOW_STEPS
    return torch.clamp(x, -1.0, 1.0)


def make_dataset(n=10000, seed=0):
    g = torch.Generator().manual_seed(seed)
    obs = torch.randn(n, OBS_DIM, generator=g)
    good = good_action(obs)
    mode = torch.rand(n, 1, generator=g) < 0.5
    act = torch.where(mode, good, -good) + 0.08 * torch.randn(n, ACT_DIM, generator=g)
    act = torch.clamp(act, -1.0, 1.0)
    reward = 1.0 - ((act - good) ** 2).sum(dim=1, keepdim=True)
    next_obs = obs + 0.05 * torch.randn(n, OBS_DIM, generator=g)
    done = torch.ones(n, 1)
    return obs, act, reward, next_obs, done


def rankdata(x):
    order = np.argsort(np.argsort(x))
    return order.astype(np.float64)


def spearman(x, y):
    rx, ry = rankdata(np.asarray(x)), rankdata(np.asarray(y))
    rx -= rx.mean()
    ry -= ry.mean()
    denom = np.sqrt((rx * rx).sum() * (ry * ry).sum())
    return float((rx * ry).sum() / denom) if denom > 0 else float("nan")


@torch.no_grad()
def evaluate(flow, onestep, critic, n=2000, seed=123):
    g = torch.Generator().manual_seed(seed)
    obs = torch.randn(n, OBS_DIM, generator=g)
    good = good_action(obs)
    bad = -good
    z = torch.randn(n, ACT_DIM, generator=g)
    bc_act = flow_euler(flow, obs, z)
    fql_act = onestep(obs, z)
    bc_success = ((bc_act - good) ** 2).sum(1) < ((bc_act - bad) ** 2).sum(1)
    fql_success = ((fql_act - good) ** 2).sum(1) < ((fql_act - bad) ** 2).sum(1)
    bc_mse = ((bc_act - good) ** 2).sum(1).mean()
    fql_mse = ((fql_act - good) ** 2).sum(1).mean()

    q_obs = torch.randn(2048, OBS_DIM, generator=g)
    q_act = torch.empty(2048, ACT_DIM).uniform_(-1, 1, generator=g)
    q = critic(q_obs, q_act).mean(1).numpy()
    q_good = good_action(q_obs)
    true_r = (1.0 - ((q_act - q_good) ** 2).sum(1)).numpy()
    return (float(bc_success.float().mean()), float(fql_success.float().mean()),
            float(bc_mse), float(fql_mse), spearman(q, true_r),
            float(critic(q_obs, q_good).mean()), float(critic(q_obs, -q_good).mean()))


def train_fql(alpha, normalize_q_loss, steps=STEPS, seed=0):
    torch.manual_seed(seed)
    obs, act, reward, next_obs, done = make_dataset(seed=seed)
    flow, onestep, critic = FlowField(), OneStep(), Critic()
    target_critic = Critic()
    target_critic.load_state_dict(critic.state_dict())
    for p in target_critic.parameters():
        p.requires_grad_(False)
    opt = torch.optim.Adam(
        list(flow.parameters()) + list(onestep.parameters()) + list(critic.parameters()),
        lr=LR)
    t0 = time.time()
    for step in range(1, steps + 1):
        idx = torch.randint(0, obs.shape[0], (BATCH,))
        s, a, r, ns, d = obs[idx], act[idx], reward[idx], next_obs[idx], done[idx]

        x0 = torch.randn(BATCH, ACT_DIM)
        t = torch.rand(BATCH, 1)
        xt = (1 - t) * x0 + t * a
        flow_loss = F.mse_loss(flow(s, xt, t), a - x0)

        with torch.no_grad():
            z = torch.randn(BATCH, ACT_DIM)
            target_flow = flow_euler(flow, s, z)
        one_a = onestep(s, z)
        distill = F.mse_loss(one_a, target_flow)

        q = critic(s, one_a).mean(dim=1)
        q_mean = q.mean()
        raw_q_loss = -q_mean
        if normalize_q_loss:
            lam = 1.0 / q_mean.abs().detach().clamp_min(1e-6)
            q_loss = lam * raw_q_loss
        else:
            q_loss = raw_q_loss
        actor_loss = flow_loss + alpha * distill + q_loss

        with torch.no_grad():
            z_next = torch.randn(BATCH, ACT_DIM)
            next_a = onestep(ns, z_next)
            next_q = target_critic(ns, next_a).mean(dim=1, keepdim=True)
            target_q = r + GAMMA * (1 - d) * next_q
        q_pred = critic(s, a)
        critic_loss = F.mse_loss(q_pred, target_q.expand_as(q_pred))

        opt.zero_grad(set_to_none=True)
        (actor_loss + critic_loss).backward()
        opt.step()
        with torch.no_grad():
            for tp, p in zip(target_critic.parameters(), critic.parameters()):
                tp.mul_(1 - TAU).add_(p, alpha=TAU)

        tag = f"alpha={alpha:.1f} qnorm={int(normalize_q_loss)}"
        if step in (1, 500, 1000, 1500, 2000):
            print(f"FQL_QN_TRAIN {tag} step={step} "
                  f"flow={flow_loss.item():.5f} distill={distill.item():.5f} "
                  f"q={q_mean.item():.4f} raw_q_loss={raw_q_loss.item():.4f} "
                  f"q_loss={q_loss.item():.4f} critic={critic_loss.item():.5f}",
                  flush=True)
        if step in (500, 1000, 1500, 2000):
            m = evaluate(flow, onestep, critic)
            print(f"FQL_QN_EVAL {tag} step={step} "
                  f"bc_success={m[0]:.3f} fql_success={m[1]:.3f} "
                  f"bc_mse_good={m[2]:.4f} fql_mse_good={m[3]:.4f} "
                  f"q_spearman={m[4]:.3f} q_good={m[5]:.3f} q_bad={m[6]:.3f}",
                  flush=True)

    m = evaluate(flow, onestep, critic)
    print(f"FQL_QN_RESULT {tag} steps={steps} "
          f"bc_success={m[0]:.3f} fql_success={m[1]:.3f} "
          f"bc_mse_good={m[2]:.4f} fql_mse_good={m[3]:.4f} "
          f"q_spearman={m[4]:.3f} q_good={m[5]:.3f} q_bad={m[6]:.3f} "
          f"wall_s={time.time()-t0:.2f}", flush=True)


def main():
    torch.set_num_threads(2)
    configs = [(10.0, False), (10.0, True), (1.0, True)]
    for seed in (0, 1, 2):
        for alpha, qnorm in configs:
            train_fql(alpha, qnorm, seed=seed)
    print("FQL_QN_DONE", flush=True)


if __name__ == "__main__":
    main()
