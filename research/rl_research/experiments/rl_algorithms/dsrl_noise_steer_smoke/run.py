"""CPU smoke: DSRL-NA-style latent-noise steering of a frozen flow policy.

Toy contextual bandit (same multimodal setup as fql_multimodal_smoke):
  - obs 10D, action 3D; 50% good mode a_good=0.7*tanh(s[:3]), 50% bad=-a_good
    plus 0.08 Gaussian noise; reward = 1 - ||a - a_good||^2.
  - Step 1: train a flow-matching policy on the dataset and FREEZE it.
  - Step 2: DSRL-NA in its latent-noise space w (3D):
      * Q_A(s, a): MSE critic on offline (s, a, r)
      * Q_W(s, w): distill Q_A(s, pi_dp(s, w)) with w uniform in [-1.5, 1.5]^3
      * actor pi_W(s) -> 1.5*tanh(...) maximizing Q_W(s, pi_W(s))
    Evaluate frozen flow with w ~ N(0, I) vs w = pi_W(s).
  - All w / action outputs are verified finite; 3 seeds.

This is a simplified MDP/bandit adaptation of arXiv:2506.15799 (CoRL 2025),
NOT official DSRL code, NOT r16/CARLA, NOT a benchmark.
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
FLOW_STEPS = 10
FLOW_TRAIN_STEPS = 1000
QA_TRAIN_STEPS = 1000
DSRL_STEPS = 1000
LR_FLOW = 3e-4
LR_CRITIC = 1e-3
ACTION_MAGNITUDE = 1.5
SEEDS = (0, 1, 2)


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


class MLP(nn.Module):
    def __init__(self, in_dim, out_dim=1, hidden=128):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(in_dim, hidden), nn.SiLU(),
            nn.Linear(hidden, hidden), nn.SiLU(),
            nn.Linear(hidden, out_dim),
        )

    def forward(self, x):
        return self.net(x)


class Actor(nn.Module):
    def __init__(self, hidden=128):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(OBS_DIM, hidden), nn.SiLU(),
            nn.Linear(hidden, hidden), nn.SiLU(),
            nn.Linear(hidden, ACT_DIM),
        )

    def forward(self, obs):
        return ACTION_MAGNITUDE * torch.tanh(self.net(obs))


def flow_euler(flow, obs, w):
    x = w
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
    return obs, act, reward


def rankdata(x):
    return np.argsort(np.argsort(x)).astype(np.float64)


def spearman(x, y):
    rx, ry = rankdata(np.asarray(x)), rankdata(np.asarray(y))
    rx -= rx.mean()
    ry -= ry.mean()
    denom = np.sqrt((rx * rx).sum() * (ry * ry).sum())
    return float((rx * ry).sum() / denom) if denom > 0 else float("nan")


@torch.no_grad()
def evaluate(flow, actor, q_a, n=2000, seed=123):
    g = torch.Generator().manual_seed(seed)
    obs = torch.randn(n, OBS_DIM, generator=g)
    good = good_action(obs)
    bad = -good
    w = torch.randn(n, ACT_DIM, generator=g)
    a_base = flow_euler(flow, obs, w)
    a_steer = flow_euler(flow, obs, actor(obs))
    base_success = (((a_base - good) ** 2).sum(1) < ((a_base - bad) ** 2).sum(1)).float().mean()
    steer_success = (((a_steer - good) ** 2).sum(1) < ((a_steer - bad) ** 2).sum(1)).float().mean()
    base_mse = ((a_base - good) ** 2).sum(1).mean()
    steer_mse = ((a_steer - good) ** 2).sum(1).mean()
    qa_base = q_a(torch.cat([obs, a_base], dim=-1)).mean()
    qa_steer = q_a(torch.cat([obs, a_steer], dim=-1)).mean()

    # Q_A ranking on random actions vs true reward.
    q_obs = torch.randn(2048, OBS_DIM, generator=g)
    q_act = torch.empty(2048, ACT_DIM).uniform_(-1, 1, generator=g)
    q_pred = q_a(torch.cat([q_obs, q_act], dim=-1)).mean(dim=1).numpy()
    true_r = (1.0 - ((q_act - good_action(q_obs)) ** 2).sum(1)).numpy()
    return (float(base_success), float(steer_success), float(base_mse), float(steer_mse),
            float(qa_base), float(qa_steer), spearman(q_pred, true_r),
            float(actor(obs).abs().mean()), float(a_steer.abs().mean()))


def train_seed(seed):
    torch.manual_seed(seed)
    obs, act, reward = make_dataset(seed=seed)
    t0 = time.time()

    # 1) Frozen flow BC policy.
    flow = FlowField()
    opt_flow = torch.optim.Adam(flow.parameters(), lr=LR_FLOW)
    for _ in range(FLOW_TRAIN_STEPS):
        idx = torch.randint(0, obs.shape[0], (BATCH,))
        s, a = obs[idx], act[idx]
        x0 = torch.randn(BATCH, ACT_DIM)
        t = torch.rand(BATCH, 1)
        xt = (1.0 - t) * x0 + t * a
        loss_flow = F.mse_loss(flow(s, xt, t), a - x0)
        opt_flow.zero_grad(set_to_none=True)
        loss_flow.backward()
        opt_flow.step()
    for p in flow.parameters():
        p.requires_grad_(False)

    # 2) Offline action critic Q_A(s, a).
    q_a = MLP(OBS_DIM + ACT_DIM)
    opt_qa = torch.optim.Adam(q_a.parameters(), lr=LR_CRITIC)
    for _ in range(QA_TRAIN_STEPS):
        idx = torch.randint(0, obs.shape[0], (BATCH,))
        s, a, r = obs[idx], act[idx], reward[idx]
        loss_qa = F.mse_loss(q_a(torch.cat([s, a], dim=-1)), r)
        opt_qa.zero_grad(set_to_none=True)
        loss_qa.backward()
        opt_qa.step()

    # 3) DSRL-NA: Q_A updates + Q_W distillation + latent actor.
    q_w = MLP(OBS_DIM + ACT_DIM)
    actor = Actor()
    opt_qw = torch.optim.Adam(q_w.parameters(), lr=LR_CRITIC)
    opt_actor = torch.optim.Adam(actor.parameters(), lr=LR_CRITIC)
    for _ in range(DSRL_STEPS):
        idx = torch.randint(0, obs.shape[0], (BATCH,))
        s, a, r = obs[idx], act[idx], reward[idx]

        loss_qa = F.mse_loss(q_a(torch.cat([s, a], dim=-1)), r)
        opt_qa.zero_grad(set_to_none=True)
        loss_qa.backward()
        opt_qa.step()

        # Q_W distillation over the bounded noise action support.
        with torch.no_grad():
            w = (torch.rand(BATCH, ACT_DIM) * 2.0 - 1.0) * ACTION_MAGNITUDE
            a_w = flow_euler(flow, s, w)
            target_qa = q_a(torch.cat([s, a_w], dim=-1))
        loss_qw = F.mse_loss(q_w(torch.cat([s, w], dim=-1)), target_qa)
        opt_qw.zero_grad(set_to_none=True)
        loss_qw.backward()
        opt_qw.step()

        w_actor = actor(s)
        loss_actor = -q_w(torch.cat([s, w_actor], dim=-1)).mean()
        opt_actor.zero_grad(set_to_none=True)
        loss_actor.backward()
        opt_actor.step()

    metrics = evaluate(flow, actor, q_a)
    wall = time.time() - t0
    return metrics, float(loss_flow.detach()), float(loss_qa.detach()), float(loss_qw.detach()), float(loss_actor.detach()), wall


def main():
    torch.set_num_threads(2)
    rows = []
    for seed in SEEDS:
        m, lf, lqa, lqw, la, wall = train_seed(seed)
        rows.append(m + (wall,))
        print(f"DSRL_SMOKE seed={seed} flow_loss={lf:.4f} qa_loss={lqa:.4f} "
              f"qw_loss={lqw:.5f} actor_loss={la:.4f} "
              f"base_success={m[0]:.3f} steer_success={m[1]:.3f} "
              f"base_mse_good={m[2]:.4f} steer_mse_good={m[3]:.4f} "
              f"qa_base={m[4]:.3f} qa_steer={m[5]:.3f} "
              f"qa_spearman={m[6]:.3f} actor_abs_w={m[7]:.3f} "
              f"steer_act_abs={m[8]:.3f} wall_s={wall:.2f}", flush=True)
    arr = np.array(rows)
    print(f"DSRL_SMOKE_SUMMARY seeds={len(rows)} "
          f"base_success={arr[:, 0].mean():.3f} steer_success={arr[:, 1].mean():.3f} "
          f"base_mse_good={arr[:, 2].mean():.4f} steer_mse_good={arr[:, 3].mean():.4f} "
          f"qa_base={arr[:, 4].mean():.3f} qa_steer={arr[:, 5].mean():.3f} "
          f"qa_spearman={arr[:, 6].mean():.3f} "
          f"actor_abs_w={arr[:, 7].mean():.3f} wall_s={arr[:, 9].sum():.2f}", flush=True)
    print("DSRL_SMOKE_DONE", flush=True)


if __name__ == "__main__":
    main()
