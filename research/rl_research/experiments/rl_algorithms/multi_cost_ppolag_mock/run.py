"""CPU smoke: multi-cost PPOLag on the mock IVFC env.

Two costs:
  c0 = speed > 6.0 m/s
  c1 = |lateral| > 1.0 m (shoulder band)

Advantage follows the OmniSafe PPOLag idea, generalized to multiple costs:
  A = (A_r - sum_i lambda_i A_ci) / (1 + sum_i lambda_i)
Each lambda_i is updated from mean EPISODE cost vs an episode cost limit.

Toy env; smoke only.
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


class TwoCostWrapper(gym.Wrapper):
    def step(self, action):
        obs, reward, terminated, truncated, info = self.env.step(action)
        info = dict(info)
        c0 = float(info["speed"] > 6.0)
        c1 = float(abs(info["lateral"]) > 1.0)
        info["costs"] = np.array([c0, c1], dtype=np.float32)
        info["speed_cost"] = c0
        info["lateral_cost"] = c1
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
        std = torch.clamp(self.log_std, LOG_STD_MIN, LOG_STD_MAX).exp().expand_as(mean)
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


def gae(rewards, values, next_values, terminals, gamma, lam):
    adv = np.zeros_like(rewards, dtype=np.float32)
    last = 0.0
    for t in reversed(range(len(rewards))):
        mask = 1.0 - terminals[t]
        delta = rewards[t] + gamma * next_values[t] * mask - values[t]
        last = delta + gamma * lam * mask * last
        adv[t] = last
    return adv, adv + values


def collect(env, actor, critics, obs, steps, gamma, device):
    keys = ["obs", "u", "a_norm", "logp", "r", "term", "vr", "nvr", "c0", "c1", "vc0", "vc1", "nvc0", "nvc1"]
    data = {k: [] for k in keys}
    ep_costs = [[], []]
    ep_c = [0.0, 0.0]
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
            vr = critics[0](obs_t)
            vc0, vc1 = critics[1](obs_t), critics[2](obs_t)
        next_obs, reward, terminated, truncated, info = env.step(action.squeeze(0).cpu().numpy())
        next_t = torch.as_tensor(next_obs, dtype=torch.float32, device=device).unsqueeze(0)
        with torch.no_grad():
            nvr = torch.zeros(1, device=device) if terminated else critics[0](next_t)
            nvc0 = torch.zeros(1, device=device) if terminated else critics[1](next_t)
            nvc1 = torch.zeros(1, device=device) if terminated else critics[2](next_t)
        c0, c1 = float(info["speed_cost"]), float(info["lateral_cost"])
        data["obs"].append(obs)
        data["u"].append(u.squeeze(0).cpu().numpy())
        data["a_norm"].append(a_norm.squeeze(0).cpu().numpy())
        data["logp"].append(logp.squeeze(0).cpu().numpy())
        data["r"].append(float(reward))
        data["term"].append(float(terminated))
        data["vr"].append(vr.item())
        data["nvr"].append(nvr.item())
        data["c0"].append(c0)
        data["c1"].append(c1)
        data["vc0"].append(vc0.item())
        data["vc1"].append(vc1.item())
        data["nvc0"].append(nvc0.item())
        data["nvc1"].append(nvc1.item())
        ep_c[0] += c0
        ep_c[1] += c1
        obs = next_obs
        if terminated or truncated:
            ep_costs[0].append(ep_c[0])
            ep_costs[1].append(ep_c[1])
            ep_c = [0.0, 0.0]
            obs, _ = env.reset()
    return data, obs, ep_costs


def update(actor, critics, opt, data, lambdas, args, device):
    def cat(key, dtype=torch.float32):
        return torch.as_tensor(np.asarray(data[key]), dtype=dtype)

    obs, u, a_norm, old_logp = cat("obs").to(device), cat("u").to(device), cat("a_norm").to(device), cat("logp").to(device)
    rew, term = np.asarray(data["r"]), np.asarray(data["term"])
    vr, nvr = np.asarray(data["vr"]), np.asarray(data["nvr"])
    c0, c1 = np.asarray(data["c0"]), np.asarray(data["c1"])
    vc0, vc1 = np.asarray(data["vc0"]), np.asarray(data["vc1"])
    nvc0, nvc1 = np.asarray(data["nvc0"]), np.asarray(data["nvc1"])

    adv_r, ret_r = gae(rew, vr, nvr, term, args.gamma, args.gae_lambda)
    adv_c0, ret_c0 = gae(c0, vc0, nvc0, term, args.gamma, args.gae_lambda)
    adv_c1, ret_c1 = gae(c1, vc1, nvc1, term, args.gamma, args.gae_lambda)
    l0, l1 = lambdas
    adv = (adv_r - l0 * adv_c0 - l1 * adv_c1) / (1.0 + l0 + l1)
    adv = (adv - adv.mean()) / (adv.std() + 1e-8)
    adv = torch.as_tensor(adv, dtype=torch.float32, device=device)
    ret_r = torch.as_tensor(ret_r, dtype=torch.float32, device=device)
    ret_c0 = torch.as_tensor(ret_c0, dtype=torch.float32, device=device)
    ret_c1 = torch.as_tensor(ret_c1, dtype=torch.float32, device=device)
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
            v_loss = ((critics[0](obs[mb]) - ret_r[mb]) ** 2).mean()
            c0_loss = ((critics[1](obs[mb]) - ret_c0[mb]) ** 2).mean()
            c1_loss = ((critics[2](obs[mb]) - ret_c1[mb]) ** 2).mean()
            entropy = dist.entropy().sum(-1).mean()
            loss = policy_loss + 0.5 * v_loss + 0.5 * c0_loss + 0.5 * c1_loss - 0.01 * entropy
            opt.zero_grad()
            loss.backward()
            nn.utils.clip_grad_norm_(list(actor.parameters()) + [p for c in critics for p in c.parameters()], 0.5)
            opt.step()
    return float(np.mean(rew))


def evaluate(actor, episodes=10, seed=123):
    env = IVFCBellEnv(seed=seed)
    rewards, c0s, c1s, speeds, progresses = [], [], [], [], []
    for ep in range(episodes):
        obs, _ = env.reset(seed=seed + ep)
        done = False
        ep_r = ep_c0 = ep_c1 = 0.0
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
            ep_c0 += float(info["speed"] > 6.0)
            ep_c1 += float(abs(info["lateral"]) > 1.0)
            speeds.append(info["speed"])
            progresses.append(info["progress"])
            n += 1
            done = term or trunc
        rewards.append(ep_r)
        c0s.append(ep_c0 / max(n, 1))
        c1s.append(ep_c1 / max(n, 1))
    return dict(reward=float(np.mean(rewards)), c0=float(np.mean(c0s)), c1=float(np.mean(c1s)),
                speed=float(np.mean(speeds)), progress=float(np.mean(progresses)))


def train(mode="baseline", steps=None, seed=0):
    args = type("Args", (), dict(
        gamma=0.99, gae_lambda=0.95, clip=0.2, epochs=6, minibatch=64,
        rollout=2048, lr=3e-4, limits=(10.0, 2.0), eta=0.01, warmup=5, lam_max=10.0,
        switch_update=int(os.environ.get("SWITCH_UPDATE", "24")),
    ))()
    steps = steps or int(os.environ.get("TOTAL_STEPS", "100000"))
    torch.manual_seed(seed)
    device = torch.device("cpu")
    env = TwoCostWrapper(IVFCBellEnv(seed=seed))
    obs, _ = env.reset(seed=seed)
    obs_dim, act_dim = env.observation_space.shape[0], env.action_space.shape[0]
    actor = Actor(obs_dim, act_dim).to(device)
    critics = [Critic(obs_dim).to(device) for _ in range(3)]  # reward + c0 + c1
    opt = optim.Adam(list(actor.parameters()) + [p for c in critics for p in c.parameters()],
                     lr=args.lr, eps=1e-5)
    lambdas = np.zeros(2, dtype=np.float32)
    n_updates = max(1, steps // args.rollout)
    t0 = time.time()
    for it in range(n_updates):
        data, obs, ep_costs = collect(env, actor, critics, obs, args.rollout, args.gamma, device)
        mean_r = update(actor, critics, opt, data, tuple(lambdas), args, device)
        mean_ep = [float(np.mean(x)) if x else 0.0 for x in ep_costs]
        if mode in ("multi", "curriculum") and it >= args.warmup:
            n_active = 1 if (mode == "curriculum" and it < args.switch_update) else 2
            for i in range(n_active):
                lambdas[i] = float(np.clip(lambdas[i] + args.eta * (mean_ep[i] - args.limits[i]),
                                           0.0, args.lam_max))
        if it % 5 == 0:
            print(f"[{mode}] it={it:3d}/{n_updates} r={mean_r:+.3f} ep_c0={mean_ep[0]:.2f} "
                  f"ep_c1={mean_ep[1]:.2f} lam={lambdas.round(3)}", flush=True)
    ev = evaluate(actor, episodes=10)
    wall = time.time() - t0
    print(f"SMOKE_RESULT mode={mode} steps={steps} reward={ev['reward']:.1f} "
          f"c0={ev['c0']:.3f} c1={ev['c1']:.3f} speed={ev['speed']:.2f} "
          f"progress={ev['progress']:.1f} lam0={lambdas[0]:.3f} lam1={lambdas[1]:.3f} wall_s={wall:.1f}",
          flush=True)
    return dict(mode=mode, lam0=float(lambdas[0]), lam1=float(lambdas[1]), wall=wall, **ev)


if __name__ == "__main__":
    seeds = [int(x) for x in os.environ.get("SEEDS", "0").split(",") if x.strip()]
    results = []
    modes = [m for m in os.environ.get("MODES", "baseline,multi").split(",") if m]
    for seed in seeds:
        for mode in modes:
            results.append(train(mode, seed=seed))
    print("SUMMARY", results, flush=True)
