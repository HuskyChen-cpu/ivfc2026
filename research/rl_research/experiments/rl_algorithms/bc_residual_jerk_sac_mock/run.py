"""CPU smoke: BC base + residual SAC with an executed-action jerk penalty.

Training reward:
    r' = r_env - penalty * ||r||^2 - jerk * ||a_exec_t - a_exec_{t-1}||_1

`a_exec` is the post-processed throttle/brake/steer reported by the env, so the
penalty targets physical action jerk, not residual diff. Smoke only.
"""
import os, sys, time
from pathlib import Path
import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
import gymnasium as gym
from stable_baselines3 import SAC
from stable_baselines3.common.vec_env import DummyVecEnv

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "mock_ivfc_env"))
from ivfc_mock_env import IVFCBellEnv  # noqa: E402


def expert_action(obs):
    speed, lateral, heading, target_speed = obs[0], obs[1], obs[2], obs[3]
    return np.array([float(np.clip(0.45 + 0.25 * (target_speed - speed), 0, 1)), 0.0,
                     float(np.clip(-0.4 * lateral - 0.8 * heading, -1, 1))], dtype=np.float32)


class Student(nn.Module):
    def __init__(self, obs_dim=10, hidden=64):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(obs_dim, hidden), nn.Tanh(),
                                 nn.Linear(hidden, hidden), nn.Tanh(), nn.Linear(hidden, 3))

    def forward(self, x):
        y = self.net(x)
        return torch.cat([torch.sigmoid(y[:, 0:1]), torch.sigmoid(y[:, 1:2]),
                          torch.tanh(y[:, 2:3])], -1)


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


def train_bc(states, actions, epochs=300):
    model = Student()
    opt = optim.Adam(model.parameters(), lr=1e-3)
    x = torch.as_tensor(states); y = torch.as_tensor(actions)
    for _ in range(epochs):
        loss = ((model(x) - y) ** 2).mean()
        opt.zero_grad(); loss.backward(); opt.step()
    return model, float(loss.detach())


def bc_action(model, obs):
    with torch.no_grad():
        return model(torch.as_tensor(obs, dtype=torch.float32).unsqueeze(0)).squeeze(0).numpy()


def exec_action(info):
    return np.array([info["throttle"], info["brake"], info["steer"]], dtype=np.float32)


class BCResidual(gym.Wrapper):
    def __init__(self, env, model, alpha=0.1, penalty=0.05, jerk=0.1):
        super().__init__(env)
        self.model = model
        self.alpha = alpha
        self.penalty = penalty
        self.jerk = jerk
        self.action_space = gym.spaces.Box(-1.0, 1.0, shape=(3,), dtype=np.float32)
        self._obs = None
        self._prev_exec = None

    def reset(self, **kwargs):
        obs, info = self.env.reset(**kwargs)
        self._obs = obs
        self._prev_exec = None
        return obs, info

    def step(self, residual):
        base = bc_action(self.model, self._obs)
        rvec = np.asarray(residual, dtype=np.float32)
        a = base + self.alpha * rvec
        a[0] = np.clip(a[0], 0, 1)
        a[1] = np.clip(a[1], 0, 1)
        a[2] = np.clip(a[2], -1, 1)
        obs, r, term, trunc, info = self.env.step(a)
        pen = self.penalty * float(np.sum(rvec ** 2))
        cur_exec = exec_action(info)
        if self._prev_exec is not None:
            pen += self.jerk * float(np.sum(np.abs(cur_exec - self._prev_exec)))
        self._prev_exec = cur_exec
        r = float(r) - pen
        self._obs = obs
        return obs, r, term, trunc, info


def eval_residual(model, bc_model, alpha, episodes=10, seed=123):
    env = IVFCBellEnv(seed=seed)
    rets, progs, abs_l1, res_diff_l1, act_diff_l1 = [], [], [], [], []
    for ep in range(episodes):
        obs, _ = env.reset(seed=seed + ep)
        done = False
        ret = 0.0
        steps = 0
        prev_r = None
        prev_exec = None
        abs_sum = 0.0
        rdiff_sum = 0.0
        rdiff_n = 0
        act_sum = 0.0
        act_n = 0
        while not done:
            base = bc_action(bc_model, obs)
            residual, _ = model.predict(obs, deterministic=True)
            rvec = np.asarray(residual, dtype=np.float32)
            steps += 1
            abs_sum += float(np.sum(np.abs(rvec)))
            if prev_r is not None:
                rdiff_sum += float(np.sum(np.abs(rvec - prev_r)))
                rdiff_n += 1
            prev_r = rvec.copy()
            a = base + alpha * rvec
            a[0] = np.clip(a[0], 0, 1)
            a[1] = np.clip(a[1], 0, 1)
            a[2] = np.clip(a[2], -1, 1)
            obs, r, term, trunc, info = env.step(a)
            cur_exec = exec_action(info)
            if prev_exec is not None:
                act_sum += float(np.sum(np.abs(cur_exec - prev_exec)))
                act_n += 1
            prev_exec = cur_exec
            ret += r
            done = term or trunc
        rets.append(ret)
        progs.append(info["progress"])
        abs_l1.append(abs_sum / max(steps, 1))
        res_diff_l1.append(rdiff_sum / max(rdiff_n, 1))
        act_diff_l1.append(act_sum / max(act_n, 1))
    return (float(np.mean(rets)), float(np.std(rets)), float(np.mean(progs)),
            float(np.mean(abs_l1)), float(np.mean(res_diff_l1)),
            float(np.mean(act_diff_l1)))


def evaluate(policy_fn, episodes=10, seed=123):
    env = IVFCBellEnv(seed=seed)
    rets, progs = [], []
    for ep in range(episodes):
        obs, _ = env.reset(seed=seed + ep)
        done = False
        ret = 0.0
        while not done:
            obs, r, term, trunc, info = env.step(policy_fn(obs))
            ret += r
            done = term or trunc
        rets.append(ret)
        progs.append(info["progress"])
    return float(np.mean(rets)), float(np.mean(progs))


def main():
    t0 = time.time()
    seed = int(os.environ.get("SEED", "0"))
    np.random.seed(seed); torch.manual_seed(seed)
    alpha = float(os.environ.get("ALPHA", "0.1"))
    penalty = float(os.environ.get("PENALTY", "0.05"))
    jerk = float(os.environ.get("JERK", "0.1"))
    tag = os.environ.get("TAG", f"s{seed}_j{jerk}")

    expert_r, _ = evaluate(expert_action)
    states, actions = collect_expert(seed=seed)
    model, loss = train_bc(states, actions)
    bc_r, bc_prog = evaluate(lambda o: bc_action(model, o))

    vec = DummyVecEnv([lambda: BCResidual(IVFCBellEnv(seed=seed), model,
                                          alpha=alpha, penalty=penalty, jerk=jerk)])
    sac = SAC("MlpPolicy", vec, verbose=0, seed=seed, device="cpu",
              learning_rate=3e-4, buffer_size=100_000, learning_starts=1_000,
              batch_size=256, gamma=0.98, tau=0.005, train_freq=1, gradient_steps=1)
    sac.learn(total_timesteps=20_000, progress_bar=False)

    res_r, res_std, res_prog, res_abs, res_diff, act_diff = eval_residual(
        sac, model, alpha, episodes=10, seed=123)
    print(f"JERK_RESULT tag={tag} seed={seed} alpha={alpha} penalty={penalty} "
          f"jerk={jerk} expert={expert_r:.1f} bc={bc_r:.1f} bc_loss={loss:.5f} "
          f"residual_raw={res_r:.1f}±{res_std:.1f} bc_progress={bc_prog:.1f} "
          f"res_progress={res_prog:.1f} res_abs_l1={res_abs:.3f} "
          f"res_diff_l1={res_diff:.3f} act_diff_l1={act_diff:.3f} "
          f"wall_s={time.time()-t0:.1f}", flush=True)


if __name__ == "__main__":
    main()
