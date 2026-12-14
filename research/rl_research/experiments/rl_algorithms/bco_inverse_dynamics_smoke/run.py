"""CPU smoke: BCO-style inverse dynamics + BC from observation-only demos.

Synthetic 2D point-mass tracking:
  state s = [x, y, vx, vy], action a = [ax, ay] in [-1, 1]
  pos' = pos + 0.1 * vel
  vel' = 0.9 * vel + 0.5 * tanh(a) [+ process noise sigma * N(0,1)]
Expert: PD controller a = clip(1.5*(0 - pos) - 1.0*vel, -1, 1) (fixed target 0).
Phase 1: collect action-labeled random exploration transitions, train IDM(s, s') -> a.
Phase 2: observation-only expert trajectories (only s, s'); infer actions a_hat with IDM,
         train BC(s) -> a_hat and evaluate vs BC on true expert actions and closed-loop
         final distance to target.
Modes: deterministic dynamics (noise=0.0) and stochastic dynamics (noise=0.05).
Random synthetic toy only; CPU. Not official BCO/VPT/LAPO; not IVFC/CARLA.
"""
from __future__ import annotations

import time

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F


OBS = 4
ACT = 2
DT = 0.1
LR = 1e-3
N_EXPLORE = 20000
IDM_STEPS = 1200
BC_STEPS = 800
BATCH = 256
SEEDS = (0, 1, 2)
NOISE_MODES = (0.0, 0.05)


def step(s, a, noise=0.0, g=None):
    pos = s[..., :2]
    vel = s[..., 2:]
    pos2 = pos + DT * vel
    vel2 = 0.9 * vel + 0.5 * torch.tanh(a)
    if noise > 0.0 and g is not None:
        vel2 = vel2 + noise * torch.randn(vel2.shape, generator=g)
    return torch.cat([pos2, vel2], dim=-1)


def expert_action(s):
    pos = s[..., :2]
    vel = s[..., 2:]
    return torch.clamp(-1.5 * pos - 1.0 * vel, -1.0, 1.0)


def mlp(in_dim, out_dim, hidden=128):
    return nn.Sequential(
        nn.Linear(in_dim, hidden), nn.SiLU(),
        nn.Linear(hidden, hidden), nn.SiLU(),
        nn.Linear(hidden, out_dim),
    )


def gen_explore(n=N_EXPLORE, seed=0, noise=0.0):
    g = torch.Generator().manual_seed(seed)
    s = torch.randn(n, OBS, generator=g) * torch.tensor([2.0, 2.0, 1.0, 1.0])
    a = torch.empty(n, ACT).uniform_(-1.0, 1.0, generator=g)
    s2 = step(s, a, noise, g)
    return s, a, s2


def gen_expert(episodes=300, horizon=20, seed=1, noise=0.0):
    g = torch.Generator().manual_seed(seed)
    ss, aa, s2s = [], [], []
    for _ in range(episodes):
        s = torch.randn(OBS, generator=g) * torch.tensor([2.0, 2.0, 1.0, 1.0])
        for _ in range(horizon):
            a = expert_action(s)
            s2 = step(s, a, noise, g)
            ss.append(s)
            aa.append(a)
            s2s.append(s2)
            s = s2
    return torch.stack(ss), torch.stack(aa), torch.stack(s2s)


@torch.no_grad()
def rollout(policy, episodes=100, horizon=30, seed=2):
    g = torch.Generator().manual_seed(seed)
    dists = []
    for _ in range(episodes):
        s = torch.randn(OBS, generator=g) * torch.tensor([2.0, 2.0, 1.0, 1.0])
        for _ in range(horizon):
            a = policy(s.unsqueeze(0)).squeeze(0) if policy is not None else expert_action(s)
            s = step(s, a)
        dists.append(float(s[:2].norm()))
    return float(np.mean(dists))


def train_seed(seed, noise):
    torch.manual_seed(seed)
    torch.set_num_threads(2)
    tr_s, tr_a, tr_s2 = gen_explore(seed=seed, noise=noise)
    idm = mlp(2 * OBS, ACT)
    opt_idm = torch.optim.Adam(idm.parameters(), lr=LR)
    t0 = time.time()
    for _ in range(IDM_STEPS):
        idx = torch.randint(0, len(tr_s), (BATCH,))
        pred = idm(torch.cat([tr_s[idx], tr_s2[idx]], dim=-1))
        loss_idm = F.mse_loss(pred, tr_a[idx])
        opt_idm.zero_grad(set_to_none=True)
        loss_idm.backward()
        opt_idm.step()

    ho_s, ho_a, ho_s2 = gen_explore(4000, seed=100 + seed, noise=noise)
    with torch.no_grad():
        idm_rand_mse = F.mse_loss(idm(torch.cat([ho_s, ho_s2], dim=-1)), ho_a).item()
    ex_s, ex_a, ex_s2 = gen_expert(seed=200 + seed, noise=noise)
    with torch.no_grad():
        a_hat = idm(torch.cat([ex_s, ex_s2], dim=-1))
        idm_expert_mse = F.mse_loss(a_hat, ex_a).item()

    def train_bc(targets):
        bc = mlp(OBS, ACT)
        opt = torch.optim.Adam(bc.parameters(), lr=LR)
        for _ in range(BC_STEPS):
            idx = torch.randint(0, len(ex_s), (BATCH,))
            pred = bc(ex_s[idx])
            loss = F.mse_loss(pred, targets[idx])
            opt.zero_grad(set_to_none=True)
            loss.backward()
            opt.step()
        with torch.no_grad():
            eval_mse = F.mse_loss(bc(ex_s), ex_a).item()
        return bc, eval_mse, float(loss.detach())

    bc_true, bc_true_mse, _ = train_bc(ex_a)
    bc_inf, bc_inf_mse, _ = train_bc(a_hat.detach())
    rollout_bc_inf = rollout(bc_inf)
    rollout_expert = rollout(None)
    return {
        "seed": seed, "noise": noise, "idm_rand_mse": idm_rand_mse,
        "idm_expert_mse": idm_expert_mse, "bc_true_mse": bc_true_mse,
        "bc_inf_mse": bc_inf_mse, "rollout_bc_inf": rollout_bc_inf,
        "rollout_expert": rollout_expert,
        "finite": bool(torch.isfinite(loss_idm).all()),
        "wall": time.time() - t0,
    }


def main():
    rows = []
    for noise in NOISE_MODES:
        for seed in SEEDS:
            r = train_seed(seed, noise)
            rows.append(r)
            print(
                f"BCO_SMOKE noise={noise:.2f} seed={seed} "
                f"idm_rand_mse={r['idm_rand_mse']:.4f} "
                f"idm_expert_mse={r['idm_expert_mse']:.4f} "
                f"bc_true_mse={r['bc_true_mse']:.4f} "
                f"bc_inferred_mse={r['bc_inf_mse']:.4f} "
                f"rollout_bc_inf={r['rollout_bc_inf']:.3f} "
                f"rollout_expert={r['rollout_expert']:.3f} "
                f"finite={r['finite']} wall_s={r['wall']:.2f}",
                flush=True,
            )
    for noise in NOISE_MODES:
        sel = [r for r in rows if r["noise"] == noise]
        print(
            f"BCO_SMOKE_SUMMARY noise={noise:.2f} seeds={len(sel)} "
            f"idm_rand_mse={np.mean([r['idm_rand_mse'] for r in sel]):.4f} "
            f"idm_expert_mse={np.mean([r['idm_expert_mse'] for r in sel]):.4f} "
            f"bc_true_mse={np.mean([r['bc_true_mse'] for r in sel]):.4f} "
            f"bc_inferred_mse={np.mean([r['bc_inf_mse'] for r in sel]):.4f} "
            f"rollout_bc_inf={np.mean([r['rollout_bc_inf'] for r in sel]):.3f} "
            f"rollout_expert={np.mean([r['rollout_expert'] for r in sel]):.3f}",
            flush=True,
        )
    print(f"BCO_SMOKE_DONE wall_s={sum(r['wall'] for r in rows):.2f}", flush=True)


if __name__ == "__main__":
    main()
