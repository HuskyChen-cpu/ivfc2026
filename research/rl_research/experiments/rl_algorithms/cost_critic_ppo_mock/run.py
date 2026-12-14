"""CPU smoke: PPO with a separate cost critic (Lagrangian constrained PPO).

Compared with `lagrangian_ppo_mock` (reward penalty only), this implementation:
  - trains a reward critic V_r and a cost critic V_c;
  - computes separate GAE advantages A_r and A_c;
  - optimizes the clipped PPO surrogate with A = A_r - lambda * A_c;
  - updates lambda from the rollout mean cost with warmup / upper bound.

Environment: mock IVFC lane keeping. Cost = speeding above 6.0 m/s (a toy
"speed limit"), so the baseline can actually violate it. This is a plumbing
smoke, not a benchmark; the dynamics and reward are toys.
"""
from __future__ import annotations

import os
import sys
import time
from pathlib import Path

import gymnasium as gym
import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from torch.distributions import Normal

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "mock_ivfc_env"))
from ivfc_mock_env import IVFCBellEnv  # noqa: E402

LOG_STD_MIN, LOG_STD_MAX = -2.0, 0.5


class SpeedCostWrapper(gym.Wrapper):
    """Toy speed-limit cost; keeps the raw lateral cost in info too."""

    def step(self, action):
        obs, reward, terminated, truncated, info = self.env.step(action)
        info = dict(info)
        info["lateral_cost"] = float(info.get("cost", 0.0))
        info["speed_cost"] = float(info["speed"] > 6.0)
        info["cost"] = info["speed_cost"]
        return obs, reward, terminated, truncated, info


class Actor(nn.Module):
    def __init__(self, obs_dim, act_dim, hidden=64):
        super().__init__()
        self.trunk = nn.Sequential(
            nn.Linear(obs_dim, hidden), nn.Tanh(),
            nn.Linear(hidden, hidden), nn.Tanh(),
        )
        self.mean = nn.Linear(hidden, act_dim)
        self.log_std = nn.Parameter(torch.zeros(act_dim))

    def forward(self, obs):
        h = self.trunk(obs)
        mean = self.mean(h)
        log_std = torch.clamp(self.log_std, LOG_STD_MIN, LOG_STD_MAX)
        std = log_std.exp().expand_as(mean)
        return mean, std


class Critic(nn.Module):
    def __init__(self, obs_dim, hidden=64):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(obs_dim, hidden), nn.Tanh(),
            nn.Linear(hidden, hidden), nn.Tanh(),
            nn.Linear(hidden, 1),
        )

    def forward(self, obs):
        return self.net(obs).squeeze(-1)


class PPOBuffer:
    def __init__(self):
        self.obs, self.u, self.a_norm = [], [], []
        self.logp, self.r, self.c, self.term = [], [], [], []
        self.vr, self.vc, self.nvr, self.nvc = [], [], [], []

    def add(self, **kw):
        for k, v in kw.items():
            getattr(self, k).append(v)

    def tensors(self):
        def cat(x, dtype=torch.float32):
            return torch.as_tensor(np.asarray(x), dtype=dtype)
        return (
            cat(self.obs), cat(self.u), cat(self.a_norm), cat(self.logp),
            cat(self.r), cat(self.c), cat(self.term),
            cat(self.vr), cat(self.vc), cat(self.nvr), cat(self.nvc),
        )


def gae(rewards, values, next_values, terminals, gamma, lam):
    adv = np.zeros_like(rewards, dtype=np.float32)
    last = 0.0
    for t in reversed(range(len(rewards))):
        mask = 1.0 - terminals[t]
        delta = rewards[t] + gamma * next_values[t] * mask - values[t]
        last = delta + gamma * lam * mask * last
        adv[t] = last
    return adv, adv + values


def collect(env, actor, critic_r, critic_c, obs, steps, gamma, device):
    buf = PPOBuffer()
    low = torch.as_tensor(env.action_space.low, dtype=torch.float32, device=device)
    high = torch.as_tensor(env.action_space.high, dtype=torch.float32, device=device)
    for _ in range(steps):
        obs_t = torch.as_tensor(obs, dtype=torch.float32, device=device).unsqueeze(0)
        with torch.no_grad():
            mean, std = actor(obs_t)
            dist = Normal(mean, std)
            u = dist.rsample()
            a_norm = torch.tanh(u)
            action = low + (a_norm + 1.0) * 0.5 * (high - low)
            logp = (dist.log_prob(u) - torch.log(1.0 - a_norm.pow(2) + 1e-6)).sum(-1)
            vr = critic_r(obs_t)
            vc = critic_c(obs_t)
        next_obs, reward, terminated, truncated, info = env.step(action.squeeze(0).cpu().numpy())
        next_t = torch.as_tensor(next_obs, dtype=torch.float32, device=device).unsqueeze(0)
        with torch.no_grad():
            nvr = torch.zeros(1, device=device) if terminated else critic_r(next_t)
            nvc = torch.zeros(1, device=device) if terminated else critic_c(next_t)
        buf.add(
            obs=obs, u=u.squeeze(0).cpu().numpy(), a_norm=a_norm.squeeze(0).cpu().numpy(),
            logp=logp.squeeze(0).cpu().numpy(), r=float(reward),
            c=float(info["cost"]), term=float(terminated),
            vr=vr.item(), vc=vc.item(), nvr=nvr.item(), nvc=nvc.item(),
        )
        obs = next_obs
        if terminated or truncated:
            obs, _ = env.reset()
    return buf, obs


def update(actor, critic_r, critic_c, opt, buf, lam, args, device):
    obs, u, a_norm, old_logp, rew, cost, term, vr, vc, nvr, nvc = buf.tensors()
    obs, u, a_norm, old_logp = obs.to(device), u.to(device), a_norm.to(device), old_logp.to(device)
    rew, cost, term = rew.numpy(), cost.numpy(), term.numpy()
    vr, vc, nvr, nvc = vr.numpy(), vc.numpy(), nvr.numpy(), nvc.numpy()

    adv_r, ret_r = gae(rew, vr, nvr, term, args.gamma, args.gae_lambda)
    adv_c, ret_c = gae(cost, vc, nvc, term, args.gamma, args.gae_lambda)
    adv = adv_r - lam * adv_c
    adv = (adv - adv.mean()) / (adv.std() + 1e-8)
    adv = torch.as_tensor(adv, dtype=torch.float32, device=device)
    ret_r = torch.as_tensor(ret_r, dtype=torch.float32, device=device)
    ret_c = torch.as_tensor(ret_c, dtype=torch.float32, device=device)
    n = obs.shape[0]
    idx = torch.randperm(n, device=device)

    for _ in range(args.epochs):
        for start in range(0, n, args.minibatch):
            mb = idx[start:start + args.minibatch]
            mean, std = actor(obs[mb])
            dist = Normal(mean, std)
            logp = (dist.log_prob(u[mb]) - torch.log(1.0 - a_norm[mb].pow(2) + 1e-6)).sum(-1)
            ratio = torch.exp(logp - old_logp[mb])
            s1 = ratio * adv[mb]
            s2 = torch.clamp(ratio, 1.0 - args.clip, 1.0 + args.clip) * adv[mb]
            policy_loss = -torch.min(s1, s2).mean()
            v_loss = ((critic_r(obs[mb]) - ret_r[mb]) ** 2).mean()
            c_loss = ((critic_c(obs[mb]) - ret_c[mb]) ** 2).mean()
            entropy = dist.entropy().sum(-1).mean()
            loss = policy_loss + 0.5 * v_loss + 0.5 * c_loss - 0.01 * entropy
            opt.zero_grad()
            loss.backward()
            nn.utils.clip_grad_norm_(list(actor.parameters()) + list(critic_r.parameters()) +
                                     list(critic_c.parameters()), 0.5)
            opt.step()
    return float(np.mean(rew)), float(np.mean(cost)), float(policy_loss), float(v_loss), float(c_loss)


def evaluate(actor, episodes=10, seed=123):
    env = IVFCBellEnv(seed=seed)
    rewards, speed_costs, lat_costs, speeds, progresses = [], [], [], [], []
    for ep in range(episodes):
        obs, _ = env.reset(seed=seed + ep)
        done = False
        ep_r = 0.0
        ep_sc = ep_lc = 0.0
        n = 0
        while not done:
            with torch.no_grad():
                mean, _ = actor(torch.as_tensor(obs, dtype=torch.float32).unsqueeze(0))
                a_norm = torch.tanh(mean)
                low = torch.as_tensor(env.action_space.low, dtype=torch.float32)
                high = torch.as_tensor(env.action_space.high, dtype=torch.float32)
                action = (low + (a_norm + 1.0) * 0.5 * (high - low)).squeeze(0).numpy()
            obs, r, term, trunc, info = env.step(action)
            ep_r += r
            ep_sc += float(info["speed"] > 6.0)
            ep_lc += float(info["cost"])
            speeds.append(info["speed"])
            progresses.append(info["progress"])
            n += 1
            done = term or trunc
        rewards.append(ep_r)
        speed_costs.append(ep_sc / max(n, 1))
        lat_costs.append(ep_lc / max(n, 1))
    return dict(reward=float(np.mean(rewards)), speed_cost=float(np.mean(speed_costs)),
                lateral_cost=float(np.mean(lat_costs)), speed=float(np.mean(speeds)),
                progress=float(np.mean(progresses)))


def train(mode="baseline", steps=None, seed=0):
    args = type("Args", (), dict(
        gamma=0.99, gae_lambda=0.95, clip=0.2, epochs=6, minibatch=64,
        rollout=2048, lr=3e-4, budget=0.10, eta=0.02, warmup=5, lam_max=3.0,
    ))()
    steps = steps or int(os.environ.get("TOTAL_STEPS", "100000"))
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    device = torch.device("cpu")
    env = SpeedCostWrapper(IVFCBellEnv(seed=seed))
    obs, _ = env.reset(seed=seed)
    obs_dim = env.observation_space.shape[0]
    act_dim = env.action_space.shape[0]
    actor = Actor(obs_dim, act_dim).to(device)
    critic_r = Critic(obs_dim).to(device)
    critic_c = Critic(obs_dim).to(device)
    opt = optim.Adam(list(actor.parameters()) + list(critic_r.parameters()) + list(critic_c.parameters()),
                     lr=args.lr, eps=1e-5)
    lam = 0.0
    n_updates = max(1, steps // args.rollout)
    t0 = time.time()
    for it in range(n_updates):
        buf, obs = collect(env, actor, critic_r, critic_c, obs, args.rollout, args.gamma, device)
        mean_r, mean_c, pl, vl, cl = update(actor, critic_r, critic_c, opt, buf, lam, args, device)
        if mode == "constrained" and it >= args.warmup:
            lam = float(np.clip(lam + args.eta * (mean_c - args.budget), 0.0, args.lam_max))
        if it % 5 == 0:
            print(f"[{mode}] it={it:3d}/{n_updates} r={mean_r:+.3f} c={mean_c:.3f} "
                  f"lam={lam:.3f} pi={pl:.3f} vr={vl:.3f} vc={cl:.3f}", flush=True)
    ev = evaluate(actor, episodes=10)
    wall = time.time() - t0
    print(f"SMOKE_RESULT mode={mode} steps={steps} reward={ev['reward']:.1f} "
          f"speed_cost={ev['speed_cost']:.3f} lateral_cost={ev['lateral_cost']:.3f} "
          f"speed={ev['speed']:.2f} progress={ev['progress']:.1f} lambda={lam:.3f} wall_s={wall:.1f}",
          flush=True)
    return dict(mode=mode, lam=lam, wall=wall, **ev)


if __name__ == "__main__":
    seeds = [int(x) for x in os.environ.get("SEEDS", "0").split(",") if x.strip()]
    results = []
    for seed in seeds:
        for mode in ["baseline", "constrained"]:
            results.append(train(mode, seed=seed))
    print("SUMMARY", results, flush=True)
