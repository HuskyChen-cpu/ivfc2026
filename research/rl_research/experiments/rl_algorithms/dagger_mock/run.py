"""CPU smoke: DAgger on the mock IVFC env.

Expert = fixed strong rule policy (same as residual_sac_mock). Student = MLP
3-D control. Compares expert, behavior cloning (BC), and 3 DAgger iterations.
Smoke only.
"""
import sys
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
import gymnasium as gym

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "mock_ivfc_env"))
from ivfc_mock_env import IVFCBellEnv  # noqa: E402


def expert_action(obs):
    speed, lateral, heading, target_speed = obs[0], obs[1], obs[2], obs[3]
    throttle = float(np.clip(0.45 + 0.25 * (target_speed - speed), 0.0, 1.0))
    steer = float(np.clip(-0.4 * lateral - 0.8 * heading, -1.0, 1.0))
    return np.array([throttle, 0.0, steer], dtype=np.float32)


class Student(nn.Module):
    def __init__(self, obs_dim=10, hidden=64):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(obs_dim, hidden), nn.Tanh(),
            nn.Linear(hidden, hidden), nn.Tanh(),
            nn.Linear(hidden, 3),
        )

    def forward(self, x):
        y = self.net(x)
        throttle = torch.sigmoid(y[:, 0:1])
        brake = torch.sigmoid(y[:, 1:2])
        steer = torch.tanh(y[:, 2:3])
        return torch.cat([throttle, brake, steer], dim=-1)


def rollout(policy_fn, episodes=10, seed=0, noise=0.0):
    env = IVFCBellEnv(seed=seed)
    rets, progs, states = [], [], []
    for ep in range(episodes):
        obs, _ = env.reset(seed=seed + ep)
        done = False
        ret = 0.0
        while not done:
            a = np.asarray(policy_fn(obs), dtype=np.float32)
            a = a + noise * np.random.randn(3).astype(np.float32)
            a[0] = np.clip(a[0], 0, 1); a[1] = np.clip(a[1], 0, 1); a[2] = np.clip(a[2], -1, 1)
            states.append(obs)
            obs, r, term, trunc, info = env.step(a)
            ret += r
            done = term or trunc
        rets.append(ret); progs.append(info["progress"])
    return float(np.mean(rets)), float(np.mean(progs)), np.asarray(states, dtype=np.float32)


def train_bc(states, actions, epochs=300, lr=1e-3):
    model = Student()
    opt = optim.Adam(model.parameters(), lr=lr)
    x = torch.as_tensor(states, dtype=torch.float32)
    y = torch.as_tensor(actions, dtype=torch.float32)
    for _ in range(epochs):
        pred = model(x)
        loss = ((pred - y) ** 2).mean()
        opt.zero_grad(); loss.backward(); opt.step()
    return model, float(loss)


def policy_from_model(model):
    def fn(obs):
        with torch.no_grad():
            x = torch.as_tensor(obs, dtype=torch.float32).unsqueeze(0)
            return model(x).squeeze(0).numpy()
    return fn


def collect_expert(episodes=20, seed=0):
    states, actions = [], []
    env = IVFCBellEnv(seed=seed)
    for ep in range(episodes):
        obs, _ = env.reset(seed=seed + ep)
        done = False
        while not done:
            a = expert_action(obs)
            states.append(obs); actions.append(a)
            obs, r, term, trunc, info = env.step(a)
            done = term or trunc
    return np.asarray(states, np.float32), np.asarray(actions, np.float32)


def main():
    t0 = time.time()
    np.random.seed(0); torch.manual_seed(0)
    expert_r, expert_prog, _ = rollout(expert_action, episodes=10, seed=123)
    states, actions = collect_expert(episodes=20, seed=0)
    print(f"expert_data states={len(states)} expert_eval={expert_r:.1f}", flush=True)
    rows = []
    for it in range(4):  # it=0 is BC; then 3 DAgger iterations
        model, loss = train_bc(states, actions, epochs=300)
        eval_r, eval_prog, _ = rollout(policy_from_model(model), episodes=10, seed=123)
        rows.append((it, len(states), loss, eval_r, eval_prog))
        print(f"iter={it} data={len(states)} bc_loss={loss:.4f} eval={eval_r:.1f} prog={eval_prog:.1f}", flush=True)
        if it < 3:
            _, _, visited = rollout(policy_from_model(model), episodes=10, seed=777 + it, noise=0.15)
            new_actions = np.asarray([expert_action(s) for s in visited], dtype=np.float32)
            states = np.concatenate([states, visited], axis=0)
            actions = np.concatenate([actions, new_actions], axis=0)
    print(f"SMOKE_RESULT algo=DAgger env=mock_ivfc expert_eval={expert_r:.1f} "
          f"bc_eval={rows[0][3]:.1f} dagger_final={rows[-1][3]:.1f} "
          f"bc_prog={rows[0][4]:.1f} dagger_prog={rows[-1][4]:.1f} "
          f"data={rows[-1][1]} wall_s={time.time()-t0:.1f}", flush=True)


if __name__ == "__main__":
    main()
