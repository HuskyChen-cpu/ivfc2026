"""CPU smoke: mean critic vs quantile (CVaR) critic on a two-arm bandit.

Offline two-action contextual bandit (state is 10D N(0,I), rewards do not
depend on state in this toy):
  action 0 (safe):  r ~ N(0.45, 0.05^2)
  action 1 (risky): r = +1.0 with prob 0.92, -4.0 with prob 0.08
  true mean: safe 0.45 < risky 0.60
  true CVaR_0.8 (mean of worst 20%): safe ~0.38, risky ~ -1.01
A risk-neutral mean critic picks risky; a QR-DQN-style quantile critic
estimates the distribution and CVaR_0.8 picks safe.

Random/synthetic bandit only; CPU. Not official QR-DQN/CVaR code;
not IVFC/CARLA; not a benchmark.
"""
from __future__ import annotations

import time

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F


OBS_DIM = 10
ACTIONS = 2
BATCH = 256
STEPS = 1000
LR = 1e-3
K = 51
CONFIDENCE = 0.8       # CVaR_alpha = mean of worst (1-alpha) tail
TAIL_TAU = 1.0 - CONFIDENCE
N_DATA = 20000
SEEDS = (0, 1, 2)


class MeanCritic(nn.Module):
    def __init__(self, hidden=128):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(OBS_DIM + ACTIONS, hidden), nn.SiLU(),
            nn.Linear(hidden, hidden), nn.SiLU(),
            nn.Linear(hidden, 1),
        )

    def forward(self, obs, action):
        return self.net(torch.cat([obs, F.one_hot(action, ACTIONS).float()], dim=-1)).squeeze(-1)


class QuantileCritic(nn.Module):
    def __init__(self, hidden=128):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(OBS_DIM, hidden), nn.SiLU(),
            nn.Linear(hidden, hidden), nn.SiLU(),
            nn.Linear(hidden, ACTIONS * K),
        )

    def forward(self, obs):
        return self.net(obs).view(-1, ACTIONS, K)


def make_data(seed, n=N_DATA):
    g = torch.Generator().manual_seed(seed)
    obs = torch.randn(n, OBS_DIM, generator=g)
    action = torch.randint(0, ACTIONS, (n,), generator=g)
    safe = 0.45 + 0.05 * torch.randn(n, generator=g)
    risky = torch.where(torch.rand(n, generator=g) < 0.08,
                        torch.full((n,), -4.0), torch.full((n,), 1.0))
    reward = torch.where(action == 0, safe, risky)
    return obs, action, reward


def quantile_huber_loss(pred, target, taus, kappa=1.0):
    # pred: (B, K), target: (B, 1)
    u = target - pred
    abs_u = u.abs()
    huber = torch.where(abs_u <= kappa, 0.5 * u * u, kappa * (abs_u - 0.5 * kappa))
    weights = torch.abs(taus.unsqueeze(0) - (u < 0).float())
    return (weights * huber).mean()


def empirical_cvar(x, tail_fraction):
    ordered = torch.sort(x).values
    n = max(1, int(len(x) * tail_fraction))
    return float(ordered[:n].mean())


def train_seed(seed):
    torch.manual_seed(seed)
    torch.set_num_threads(2)
    obs, action, reward = make_data(seed)
    taus = (torch.arange(K, dtype=torch.float32) + 0.5) / K

    mean_critic = MeanCritic()
    opt_mean = torch.optim.Adam(mean_critic.parameters(), lr=LR)
    quantile_critic = QuantileCritic()
    opt_quant = torch.optim.Adam(quantile_critic.parameters(), lr=LR)
    t0 = time.time()

    for _ in range(STEPS):
        idx = torch.randint(0, obs.shape[0], (BATCH,))
        s, a, r = obs[idx], action[idx], reward[idx]

        loss_mean = F.mse_loss(mean_critic(s, a), r)
        opt_mean.zero_grad(set_to_none=True)
        loss_mean.backward()
        opt_mean.step()

        pred_q = quantile_critic(s)[torch.arange(BATCH), a]  # (B, K)
        loss_quant = quantile_huber_loss(pred_q, r.unsqueeze(-1), taus)
        opt_quant.zero_grad(set_to_none=True)
        loss_quant.backward()
        opt_quant.step()

    with torch.no_grad():
        g = torch.Generator().manual_seed(999)
        eval_obs = torch.randn(4096, OBS_DIM, generator=g)
        q_mean_safe = mean_critic(eval_obs, torch.zeros(4096, dtype=torch.long)).mean().item()
        q_mean_risky = mean_critic(eval_obs, torch.ones(4096, dtype=torch.long)).mean().item()
        pred = quantile_critic(eval_obs).mean(0)  # (2, K)
        pred_mean = pred.mean(dim=-1)
        tail_mask = taus <= TAIL_TAU
        pred_cvar = pred[:, tail_mask].mean(dim=-1)

        emp_g = torch.Generator().manual_seed(1000)
        safe_emp = 0.45 + 0.05 * torch.randn(200000, generator=emp_g)
        risky_emp = torch.where(torch.rand(200000, generator=emp_g) < 0.08,
                                torch.full((200000,), -4.0), torch.full((200000,), 1.0))
        true_cvar_safe = empirical_cvar(safe_emp, TAIL_TAU)
        true_cvar_risky = empirical_cvar(risky_emp, TAIL_TAU)
        finite = all(torch.isfinite(x).all() for x in (loss_mean, loss_quant, pred))

    wall = time.time() - t0
    return {
        "seed": seed,
        "q_mean_critic_safe": q_mean_safe,
        "q_mean_critic_risky": q_mean_risky,
        "mean_choice": "risky" if q_mean_risky > q_mean_safe else "safe",
        "pred_mean_safe": float(pred_mean[0]),
        "pred_mean_risky": float(pred_mean[1]),
        "pred_cvar_safe": float(pred_cvar[0]),
        "pred_cvar_risky": float(pred_cvar[1]),
        "cvar_choice": "risky" if pred_cvar[1] > pred_cvar[0] else "safe",
        "true_cvar_safe": true_cvar_safe,
        "true_cvar_risky": true_cvar_risky,
        "loss_mean": float(loss_mean.detach()),
        "loss_quant": float(loss_quant.detach()),
        "finite": finite,
        "wall": wall,
    }


def main():
    rows = [train_seed(s) for s in SEEDS]
    for r in rows:
        print(
            f"CVAR_SMOKE seed={r['seed']} mean_q safe={r['q_mean_critic_safe']:.3f} "
            f"risky={r['q_mean_critic_risky']:.3f} pick={r['mean_choice']} "
            f"q_dist_mean safe={r['pred_mean_safe']:.3f} risky={r['pred_mean_risky']:.3f} "
            f"cvar{CONFIDENCE:g} pred safe={r['pred_cvar_safe']:.3f} risky={r['pred_cvar_risky']:.3f} "
            f"pick={r['cvar_choice']} true_cvar safe={r['true_cvar_safe']:.3f} "
            f"risky={r['true_cvar_risky']:.3f} finite={r['finite']} "
            f"loss_mean={r['loss_mean']:.4f} loss_quant={r['loss_quant']:.4f} "
            f"wall_s={r['wall']:.2f}",
            flush=True,
        )
    print(
        f"CVAR_SMOKE_SUMMARY seeds={len(rows)} "
        f"mean_choice_risky={sum(r['mean_choice']=='risky' for r in rows)}/{len(rows)} "
        f"cvar_choice_safe={sum(r['cvar_choice']=='safe' for r in rows)}/{len(rows)} "
        f"mean_q_safe={np.mean([r['q_mean_critic_safe'] for r in rows]):.3f} "
        f"mean_q_risky={np.mean([r['q_mean_critic_risky'] for r in rows]):.3f} "
        f"pred_cvar_safe={np.mean([r['pred_cvar_safe'] for r in rows]):.3f} "
        f"pred_cvar_risky={np.mean([r['pred_cvar_risky'] for r in rows]):.3f} "
        f"true_cvar_safe={rows[0]['true_cvar_safe']:.3f} "
        f"true_cvar_risky={rows[0]['true_cvar_risky']:.3f} "
        f"wall_s={sum(r['wall'] for r in rows):.2f}",
        flush=True,
    )
    print("CVAR_SMOKE_DONE", flush=True)


if __name__ == "__main__":
    main()
