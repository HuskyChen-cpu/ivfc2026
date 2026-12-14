"""CPU smoke: Decoupled Q-Chunking (DQC) loss structure on random tensors.

Mirrors the four losses in ColinQiyangLi/dqc agents/dqc.py, simplified to a
standard MDP (no goal conditioning, no valid-mask edge cases):

  1) chunk critic:    Q_chunk(s, a_{t:t+h}) with full chunk h, BCE target
                      clip(r_h + gamma^h * V(s_{t+h}), 0, 1)
  2) action critic:   Q_act(s, a_{t:t+ha}) with short chunk ha, expectile
                      distillation from detach(sigmoid(Q_chunk))
  3) value network:   V(s) quantile implicit backup from target Q_act(s, a_short)
  4) flow actor:      flow matching on the short chunk a_{t:t+ha}

Random observations/actions only. Checks finite losses/shapes/ranges.
Not official JAX code; not OGBench; not a performance benchmark.
"""
from __future__ import annotations

import time

import torch
import torch.nn as nn
import torch.nn.functional as F


OBS_DIM = 10
ACT_DIM = 3
CHUNK_H = 10          # critic chunk h (full backup horizon)
POLICY_HA = 2         # policy chunk ha << h
BATCH = 256
STEPS = 200
FLOW_STEPS = 10
GAMMA = 0.999
KAPPA_D = 0.8         # expectile coefficient for distillation
KAPPA_B = 0.93        # quantile coefficient for implicit value backup
TAU = 0.005
LR = 3e-4


def bce_logits(logit, target):
    return F.binary_cross_entropy_with_logits(logit, target)


class ChunkCritic(nn.Module):
    def __init__(self, in_dim, hidden=128, heads=2):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(OBS_DIM + in_dim, hidden), nn.SiLU(),
            nn.Linear(hidden, hidden), nn.SiLU(),
            nn.Linear(hidden, heads),
        )

    def forward(self, obs, chunk):
        return self.net(torch.cat([obs, chunk], dim=-1))


class ActionCritic(nn.Module):
    def __init__(self, in_dim, hidden=128, heads=2):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(OBS_DIM + in_dim, hidden), nn.SiLU(),
            nn.Linear(hidden, hidden), nn.SiLU(),
            nn.Linear(hidden, heads),
        )

    def forward(self, obs, short_chunk):
        return self.net(torch.cat([obs, short_chunk], dim=-1))


class Value(nn.Module):
    def __init__(self, hidden=128):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(OBS_DIM, hidden), nn.SiLU(),
            nn.Linear(hidden, hidden), nn.SiLU(),
            nn.Linear(hidden, 1),
        )

    def forward(self, obs):
        return self.net(obs)


class FlowActor(nn.Module):
    def __init__(self, action_dim, hidden=128):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(OBS_DIM + action_dim + 1, hidden), nn.SiLU(),
            nn.Linear(hidden, hidden), nn.SiLU(),
            nn.Linear(hidden, action_dim),
        )

    def forward(self, obs, x, t):
        return self.net(torch.cat([obs, x, t], dim=-1))


def main():
    torch.manual_seed(0)
    torch.set_num_threads(2)
    full_dim = CHUNK_H * ACT_DIM
    short_dim = POLICY_HA * ACT_DIM

    chunk_critic = ChunkCritic(full_dim)
    action_critic = ActionCritic(short_dim)
    target_action_critic = ActionCritic(short_dim)
    target_action_critic.load_state_dict(action_critic.state_dict())
    for p in target_action_critic.parameters():
        p.requires_grad_(False)
    value = Value()
    actor = FlowActor(short_dim)

    params = (list(chunk_critic.parameters()) + list(action_critic.parameters()) +
              list(value.parameters()) + list(actor.parameters()))
    opt = torch.optim.Adam(params, lr=LR)
    t0 = time.time()

    for step in range(1, STEPS + 1):
        obs = torch.randn(BATCH, OBS_DIM)
        next_obs = obs + 0.05 * torch.randn_like(obs)
        full_chunk = torch.tanh(torch.randn(BATCH, full_dim))
        short_chunk = full_chunk[:, :short_dim]
        reward_h = torch.rand(BATCH, 1) * 0.2
        mask = (torch.rand(BATCH, 1) > 0.2).float()

        # 1) Chunk critic: full-chunk BCE target from V(s_{t+h}) (detached).
        with torch.no_grad():
            next_v = torch.sigmoid(value(next_obs))
            target_v = torch.clamp(reward_h + (GAMMA ** CHUNK_H) * mask * next_v, 0.0, 1.0)
        q_chunk_logits = chunk_critic(obs, full_chunk)
        chunk_loss = bce_logits(q_chunk_logits, target_v.expand_as(q_chunk_logits)).mean()

        # 2) Action critic: expectile distillation from full chunk critic.
        with torch.no_grad():
            chunk_target = torch.sigmoid(chunk_critic(obs, full_chunk)).mean(dim=1, keepdim=True)
        q_act_logits = action_critic(obs, short_chunk)
        q_act = torch.sigmoid(q_act_logits)
        w_d = torch.where(chunk_target >= q_act, KAPPA_D, 1.0 - KAPPA_D)
        distill_loss = (w_d * bce_logits(q_act_logits, chunk_target.expand_as(q_act_logits))).mean()

        # 3) Value: quantile implicit backup from target action critic on observed short chunk.
        with torch.no_grad():
            ex_q = torch.sigmoid(target_action_critic(obs, short_chunk)).mean(dim=1, keepdim=True)
            ex_q = torch.clamp(ex_q, 1e-5, 1.0 - 1e-5)
            ex_q_logit = torch.log(ex_q) - torch.log1p(-ex_q)
        v_logit = value(obs)
        v = torch.sigmoid(v_logit)
        w_b = torch.where(ex_q >= v, KAPPA_B, 1.0 - KAPPA_B)
        value_loss = (w_b * torch.abs(v_logit - ex_q_logit)).mean()

        # 4) Flow matching behavior actor on short chunk.
        x0 = torch.randn(BATCH, short_dim)
        t = torch.rand(BATCH, 1)
        xt = (1.0 - t) * x0 + t * short_chunk
        flow_loss = F.mse_loss(actor(obs, xt, t), short_chunk - x0)

        loss = chunk_loss + distill_loss + value_loss + flow_loss
        opt.zero_grad(set_to_none=True)
        loss.backward()
        opt.step()
        with torch.no_grad():
            for tp, p in zip(target_action_critic.parameters(), action_critic.parameters()):
                tp.mul_(1.0 - TAU).add_(p, alpha=TAU)

        if step in (1, 50, 100, 200):
            finite = all(torch.isfinite(x).all() for x in
                         (chunk_loss, distill_loss, value_loss, flow_loss))
            print(f"DQC_SMOKE step={step} chunk={chunk_loss.item():.5f} "
                  f"distill={distill_loss.item():.5f} value={value_loss.item():.5f} "
                  f"flow={flow_loss.item():.5f} q_chunk={torch.sigmoid(q_chunk_logits).mean().item():.4f} "
                  f"q_act={q_act.mean().item():.4f} v={v.mean().item():.4f} "
                  f"finite={finite} short_shape={tuple(short_chunk.shape)} "
                  f"full_shape={tuple(full_chunk.shape)}", flush=True)

    print(f"DQC_SMOKE_DONE wall_s={time.time()-t0:.2f}", flush=True)


if __name__ == "__main__":
    main()
