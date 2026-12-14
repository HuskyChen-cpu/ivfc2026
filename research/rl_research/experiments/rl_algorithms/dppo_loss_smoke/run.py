"""CPU smoke: DPPO-style PPO-on-denoising-MDP loss structure on random tensors.

Mirrors the core DPPO loss elements (arXiv:2409.00588v3):
  - a Gaussian denoising-step policy pi(a^{k-1} | a^k, s) with fixed sigma_k
  - PPO clipped surrogate over (s, a^{k-1}, k) pairs
  - denoising discount gamma_denoise^k weighting the advantage
  - value loss V(s) -> return (state-only value net)
Random tensors only; no diffusion training / environment / rollout.
Not official DPPO code; not a benchmark.
"""
from __future__ import annotations

import time

import torch
import torch.nn as nn
import torch.nn.functional as F


OBS_DIM = 10
ACT_DIM = 3
K_STEPS = 4
BATCH = 256
STEPS = 200
CLIP_EPS = 0.2
GAMMA_DENOISE = 0.9
LR = 3e-3


class DenoisePolicy(nn.Module):
    def __init__(self, hidden=128):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(OBS_DIM + ACT_DIM + 1, hidden), nn.SiLU(),
            nn.Linear(hidden, hidden), nn.SiLU(),
            nn.Linear(hidden, ACT_DIM),
        )

    def forward(self, obs, x, k):
        kf = torch.full((obs.shape[0], 1), float(k) / K_STEPS)
        return self.net(torch.cat([obs, x, kf], dim=-1))


class ValueNet(nn.Module):
    def __init__(self, hidden=128):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(OBS_DIM, hidden), nn.SiLU(),
            nn.Linear(hidden, hidden), nn.SiLU(),
            nn.Linear(hidden, 1),
        )

    def forward(self, obs):
        return self.net(obs)


def gaussian_log_prob(x, mean, log_std):
    # diagonal Gaussian; log_std shape (B, ACT_DIM)
    var = torch.exp(2.0 * log_std)
    return (-0.5 * ((x - mean) ** 2) / var - log_std - 0.9189385332046727).sum(dim=-1)


def main():
    torch.manual_seed(0)
    torch.set_num_threads(2)
    policy = DenoisePolicy()
    old_policy = DenoisePolicy()
    old_policy.load_state_dict(policy.state_dict())
    for p in old_policy.parameters():
        p.requires_grad_(False)
    value = ValueNet()
    opt = torch.optim.Adam(list(policy.parameters()) + list(value.parameters()), lr=LR)
    t0 = time.time()

    # Fixed per-denoising-step sigma (DDPM-like schedule); high k = noisier.
    base_log_std = torch.linspace(-1.5, -0.5, K_STEPS).view(K_STEPS, 1).expand(K_STEPS, ACT_DIM)

    for step in range(1, STEPS + 1):
        obs = torch.randn(BATCH, OBS_DIM)
        x_k = torch.randn(BATCH, ACT_DIM)            # noisy action a^k
        k_idx = torch.randint(0, K_STEPS, (BATCH,))   # denoising step index k in 0..K-1
        log_std = base_log_std[k_idx]                 # (B, ACT_DIM)

        # Old policy samples the target next denoised action and gives old log prob.
        with torch.no_grad():
            old_mean = torch.zeros(BATCH, ACT_DIM)
            for k in range(K_STEPS):
                mask = k_idx == k
                if mask.any():
                    old_mean[mask] = old_policy(obs[mask], x_k[mask], k)
            noise = torch.randn(BATCH, ACT_DIM)
            a_next = old_mean + torch.exp(log_std) * noise
            old_logp = gaussian_log_prob(a_next, old_mean, log_std)

        new_mean = torch.zeros(BATCH, ACT_DIM)
        for k in range(K_STEPS):
            mask = k_idx == k
            if mask.any():
                new_mean[mask] = policy(obs[mask], x_k[mask], k)
        new_logp = gaussian_log_prob(a_next, new_mean, log_std)
        log_ratio = new_logp - old_logp
        ratio = torch.exp(log_ratio)

        # Return/advantage: random state return + denoising discount by k.
        ret = torch.randn(BATCH, 1)
        adv = (ret.squeeze(-1) - value(obs).squeeze(-1).detach())
        adv = adv * (GAMMA_DENOISE ** k_idx.float())
        adv = adv / adv.abs().mean().clamp_min(1e-6)

        surr1 = ratio * adv
        surr2 = torch.clamp(ratio, 1.0 - CLIP_EPS, 1.0 + CLIP_EPS) * adv
        policy_loss = -torch.min(surr1, surr2).mean()
        value_loss = F.mse_loss(value(obs), ret)
        loss = policy_loss + 0.5 * value_loss

        opt.zero_grad(set_to_none=True)
        loss.backward()
        opt.step()
        # Keep old policy synced to pre-update? In PPO it's updated each epoch;
        # for this single-epoch smoke we update every 20 steps to exercise clipping.
        if step % 20 == 0:
            old_policy.load_state_dict(policy.state_dict())

        if step in (1, 50, 100, 200):
            finite = all(torch.isfinite(x).all() for x in (loss, policy_loss, value_loss, ratio))
            clip_frac = ((ratio < 1.0 - CLIP_EPS) | (ratio > 1.0 + CLIP_EPS)).float().mean()
            print(f"DPPO_SMOKE step={step} loss={loss.item():.5f} "
                  f"policy={policy_loss.item():.5f} value={value_loss.item():.5f} "
                  f"ratio_mean={ratio.mean().item():.4f} "
                  f"abs_log_ratio={log_ratio.abs().mean().item():.4f} "
                  f"clip_frac={clip_frac.item():.4f} "
                  f"finite={finite} act_shape={tuple(a_next.shape)}", flush=True)

    print(f"DPPO_SMOKE_DONE wall_s={time.time()-t0:.2f}", flush=True)


if __name__ == "__main__":
    main()
