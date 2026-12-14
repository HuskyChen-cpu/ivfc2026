"""CPU smoke: HIQL loss/update structure on random tensors.

Mirrors HIQL (arXiv:2307.11949v4) loss structure (state-based, without the
optional goal-representation bottleneck):

  action-free IQL value:
      L_V = L_tau^2( r(s,g) + gamma * V_target(s', g) - V(s, g) )
  high-level AWR policy (state as action / subgoal):
      w_h = exp(beta * (V(s_sub, g) - V(s, g)))
      L_h = - w_h * log pi_h(s_sub | s, g)
  low-level AWR policy:
      w_l = exp(beta * (V(s', s_sub) - V(s, s_sub)))
      L_l = - w_l * log pi_l(a | s, s_sub)

Random observations/goals/actions only. Checks finite losses/gradients/shapes.
Not official JAX code; not OGBench; not a performance benchmark.
"""
from __future__ import annotations

import time

import torch
import torch.nn as nn
import torch.nn.functional as F


OBS_DIM = 10
ACT_DIM = 3
BATCH = 256
STEPS = 200
GAMMA = 0.99
TAU = 0.7          # IQL expectile
BETA = 1.0         # AWR inverse temperature
TAU_TARGET = 0.005
LR = 3e-4


class ValueNet(nn.Module):
    def __init__(self, hidden=128):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(2 * OBS_DIM, hidden), nn.SiLU(),
            nn.Linear(hidden, hidden), nn.SiLU(),
            nn.Linear(hidden, 1),
        )

    def forward(self, s, g):
        return self.net(torch.cat([s, g], dim=-1))


class GaussianPolicy(nn.Module):
    def __init__(self, out_dim, hidden=128):
        super().__init__()
        self.out_dim = out_dim
        self.net = nn.Sequential(
            nn.Linear(2 * OBS_DIM, hidden), nn.SiLU(),
            nn.Linear(hidden, hidden), nn.SiLU(),
            nn.Linear(hidden, 2 * out_dim),
        )

    def forward(self, x, y):
        out = self.net(torch.cat([x, y], dim=-1))
        mean, log_std = out.split(self.out_dim, dim=-1)
        log_std = torch.clamp(log_std, -5.0, 2.0)
        return mean, log_std


def gaussian_nll(target, mean, log_std):
    inv_var = torch.exp(-2.0 * log_std)
    return 0.5 * (((target - mean) ** 2) * inv_var + 2.0 * log_std + 1.8378770664093453)


def expectile_loss(diff, tau):
    weight = torch.where(diff >= 0, tau, 1.0 - tau)
    return (weight * diff * diff).mean()


def main():
    torch.manual_seed(0)
    torch.set_num_threads(2)
    value = ValueNet()
    target_value = ValueNet()
    target_value.load_state_dict(value.state_dict())
    for p in target_value.parameters():
        p.requires_grad_(False)
    high = GaussianPolicy(OBS_DIM)   # subgoal is a state-sized vector
    low = GaussianPolicy(ACT_DIM)    # primitive action

    params = list(value.parameters()) + list(high.parameters()) + list(low.parameters())
    opt = torch.optim.Adam(params, lr=LR)
    t0 = time.time()

    for step in range(1, STEPS + 1):
        s = torch.randn(BATCH, OBS_DIM)
        s_next = s + 0.05 * torch.randn_like(s)
        s_sub = s + 0.2 * torch.randn_like(s)      # future state / subgoal
        g = torch.randn(BATCH, OBS_DIM)
        a = torch.tanh(torch.randn(BATCH, ACT_DIM))
        r = -torch.rand(BATCH, 1)                  # toy goal-cost style reward [-1, 0]

        # Action-free IQL value loss.
        with torch.no_grad():
            v_next = target_value(s_next, g)
            target = r + GAMMA * v_next
        v = value(s, g)
        loss_v = expectile_loss(target - v, TAU)

        # High-level AWR (state as action: predict subgoal s_sub from (s, g)).
        with torch.no_grad():
            adv_h = target_value(s_sub, g) - target_value(s, g)
            w_h = torch.exp(torch.clamp(BETA * adv_h, -5.0, 5.0))
            w_h = w_h / w_h.mean().clamp_min(1e-6)
        mean_h, log_std_h = high(s, g)
        nll_h = gaussian_nll(s_sub, mean_h, log_std_h).mean(dim=-1)
        loss_h = (w_h.squeeze(-1) * nll_h).mean()

        # Low-level AWR (predict action a to reach s_sub).
        with torch.no_grad():
            adv_l = target_value(s_next, s_sub) - target_value(s, s_sub)
            w_l = torch.exp(torch.clamp(BETA * adv_l, -5.0, 5.0))
            w_l = w_l / w_l.mean().clamp_min(1e-6)
        mean_l, log_std_l = low(s, s_sub)
        nll_l = gaussian_nll(a, mean_l, log_std_l).mean(dim=-1)
        loss_l = (w_l.squeeze(-1) * nll_l).mean()

        loss = loss_v + loss_h + loss_l
        opt.zero_grad(set_to_none=True)
        loss.backward()
        opt.step()
        with torch.no_grad():
            for tp, p in zip(target_value.parameters(), value.parameters()):
                tp.mul_(1.0 - TAU_TARGET).add_(p, alpha=TAU_TARGET)

        if step in (1, 50, 100, 200):
            finite = all(torch.isfinite(x).all() for x in (loss_v, loss_h, loss_l))
            print(f"HIQL_SMOKE step={step} value={loss_v.item():.5f} "
                  f"high={loss_h.item():.5f} low={loss_l.item():.5f} "
                  f"mean_wh={w_h.mean().item():.3f} v_mean={v.mean().item():.4f} "
                  f"finite={finite} subgoal_shape={tuple(mean_h.shape)} "
                  f"act_shape={tuple(mean_l.shape)}", flush=True)

    print(f"HIQL_SMOKE_DONE wall_s={time.time()-t0:.2f}", flush=True)


if __name__ == "__main__":
    main()
