"""CPU smoke: Flow Q-Learning (FQL) loss structure on random tensors.

This is NOT the official JAX implementation and NOT an RL benchmark.  It
mirrors the FQL actor/critic losses from arXiv:2502.02538 / agents/fql.py:

  L_flow    = E || v_theta(s, x_t, t) - (a - x_0) ||^2
  L_distill = E || mu_omega(s, z) - flow_euler(s, z) ||^2
  L_actor   = L_flow + alpha * L_distill - Q(s, mu_omega(s, z))
  L_critic  = E (Q(s,a) - (r + gamma * Q_target(s', mu_omega(s', z'))))^2

Random observations/actions only; checks finite losses, shapes, and Euler
flow target.  CPU-only.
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
FLOW_STEPS = 10
ALPHA = 10.0
GAMMA = 0.99
TAU = 0.005
LR = 3e-4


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
    """Official FQL uses Euler steps from t=0 to 1; target is detached."""
    x = z
    for i in range(FLOW_STEPS):
        t = torch.full((obs.shape[0], 1), i / FLOW_STEPS)
        x = x + flow(obs, x, t) / FLOW_STEPS
    return torch.clamp(x, -1.0, 1.0)


def main():
    torch.manual_seed(0)
    torch.set_num_threads(2)
    flow = FlowField()
    onestep = OneStep()
    critic = Critic()
    target_critic = Critic()
    target_critic.load_state_dict(critic.state_dict())
    for p in target_critic.parameters():
        p.requires_grad_(False)

    params = list(flow.parameters()) + list(onestep.parameters()) + list(critic.parameters())
    opt = torch.optim.Adam(params, lr=LR)
    t0 = time.time()

    for step in range(1, STEPS + 1):
        obs = torch.randn(BATCH, OBS_DIM)
        act = torch.tanh(torch.randn(BATCH, ACT_DIM))
        next_obs = obs + 0.05 * torch.randn_like(obs)
        reward = torch.randn(BATCH, 1) * 0.1

        # BC flow matching.
        x0 = torch.randn(BATCH, ACT_DIM)
        t = torch.rand(BATCH, 1)
        xt = (1 - t) * x0 + t * act
        vel = act - x0
        flow_loss = F.mse_loss(flow(obs, xt, t), vel)

        # One-step distillation from the current BC flow (detached target).
        with torch.no_grad():
            z = torch.randn(BATCH, ACT_DIM)
            target_flow_act = flow_euler(flow, obs, z)
        one_act = onestep(obs, z)
        distill_loss = F.mse_loss(one_act, target_flow_act)

        # Q maximization on the one-step policy.
        q = critic(obs, torch.clamp(one_act, -1, 1)).mean(dim=1)
        q_loss = -q.mean()
        actor_loss = flow_loss + ALPHA * distill_loss + q_loss

        # Critic with one-step next action.
        with torch.no_grad():
            z_next = torch.randn(BATCH, ACT_DIM)
            next_act = onestep(next_obs, z_next)
            next_q = target_critic(next_obs, next_act).mean(dim=1, keepdim=True)
            target_q = reward + GAMMA * next_q
        q_pred = critic(obs, act)
        critic_loss = F.mse_loss(q_pred, target_q.expand_as(q_pred))

        opt.zero_grad(set_to_none=True)
        (actor_loss + critic_loss).backward()
        opt.step()

        with torch.no_grad():
            for tp, p in zip(target_critic.parameters(), critic.parameters()):
                tp.mul_(1 - TAU).add_(p, alpha=TAU)

        if step in (1, 50, 100, 200):
            finite = all(torch.isfinite(x).all() for x in
                         (flow_loss, distill_loss, q_loss, critic_loss))
            print(f"FQL_SMOKE step={step} flow={flow_loss.item():.6f} "
                  f"distill={distill_loss.item():.6f} q={q.mean().item():.4f} "
                  f"q_loss={q_loss.item():.4f} critic={critic_loss.item():.6f} "
                  f"finite={finite} flow_steps={FLOW_STEPS} "
                  f"act_shape={tuple(one_act.shape)}", flush=True)

    print(f"FQL_SMOKE_DONE wall_s={time.time()-t0:.2f}", flush=True)


if __name__ == "__main__":
    main()
