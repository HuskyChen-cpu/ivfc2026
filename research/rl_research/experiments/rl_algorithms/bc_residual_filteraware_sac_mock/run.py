"""CPU smoke: filter-aware residual SAC on the mock IVFC env.

The residual is low-pass filtered *during training* and the policy observes
the previous filtered residual, so it can compensate for the filter lag.

    f_t = (1-kappa) f_{t-1} + kappa * r_t
    obs_aug = [env_obs, f_{t-1}]
    a_t = clip(a_BC + alpha * f_t)

L2 residual penalty is unchanged. Smoke only.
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


class FilteredBCResidual(gym.Wrapper):
    """Augment obs with previous filtered residual; apply EMA to residual."""

    def __init__(self, env, model, alpha=0.1, penalty=0.05, kappa=0.5):
        super().__init__(env)
        self.model = model
        self.alpha = alpha
        self.penalty = penalty
        self.kappa = kappa
        self.action_space = gym.spaces.Box(-1.0, 1.0, shape=(3,), dtype=np.float32)
        obs_dim = int(np.prod(env.observation_space.shape))
        self.observation_space = gym.spaces.Box(
            -np.inf, np.inf, shape=(obs_dim + 3,), dtype=np.float32)
        self._obs = None
        self._f = None

    def _aug(self, obs):
        return np.concatenate([np.asarray(obs, dtype=np.float32),
                               self._f.astype(np.float32)], dtype=np.float32)

    def reset(self, **kwargs):
        obs, info = self.env.reset(**kwargs)
        self._obs = obs
        self._f = np.zeros(3, dtype=np.float32)
        return self._aug(obs), info

    def step(self, residual):
        base = bc_action(self.model, self._obs)
        rvec = np.asarray(residual, dtype=np.float32)
        self._f = (1.0 - self.kappa) * self._f + self.kappa * rvec
        a = base + self.alpha * self._f
        a[0] = np.clip(a[0], 0, 1)
        a[1] = np.clip(a[1], 0, 1)
        a[2] = np.clip(a[2], -1, 1)
        obs, r, term, trunc, info = self.env.step(a)
        r = float(r) - self.penalty * float(np.sum(rvec ** 2))
        self._obs = obs
        return self._aug(obs), r, term, trunc, info


def eval_filtered(model, bc_model, alpha, kappa, episodes=10, seed=123):
    env = IVFCBellEnv(seed=seed)
    rets, progs, abs_l1, diff_l1, act_diff_l1 = [], [], [], [], []
    for ep in range(episodes):
        obs, _ = env.reset(seed=seed + ep)
        done = False
        ret = 0.0
        steps = 0
        f = np.zeros(3, dtype=np.float32)
        prev_f = None
        prev_a = None
        abs_sum = 0.0
        diff_sum = 0.0
        diff_n = 0
        act_diff_sum = 0.0
        act_diff_n = 0
        while not done:
            aug = np.concatenate([np.asarray(obs, dtype=np.float32), f], dtype=np.float32)
            residual, _ = model.predict(aug, deterministic=True)
            rvec = np.asarray(residual, dtype=np.float32)
            f = (1.0 - kappa) * f + kappa * rvec
            steps += 1
            abs_sum += float(np.sum(np.abs(f)))
            if prev_f is not None:
                diff_sum += float(np.sum(np.abs(f - prev_f)))
                diff_n += 1
            prev_f = f.copy()
            base = bc_action(bc_model, obs)
            a = base + alpha * f
            a[0] = np.clip(a[0], 0, 1)
            a[1] = np.clip(a[1], 0, 1)
            a[2] = np.clip(a[2], -1, 1)
            if prev_a is not None:
                act_diff_sum += float(np.sum(np.abs(a - prev_a)))
                act_diff_n += 1
            prev_a = a.copy()
            obs, r, term, trunc, info = env.step(a)
            ret += r
            done = term or trunc
        rets.append(ret)
        progs.append(info["progress"])
        abs_l1.append(abs_sum / max(steps, 1))
        diff_l1.append(diff_sum / max(diff_n, 1))
        act_diff_l1.append(act_diff_sum / max(act_diff_n, 1))
    return (float(np.mean(rets)), float(np.std(rets)), float(np.mean(progs)),
            float(np.mean(abs_l1)), float(np.mean(diff_l1)), float(np.mean(act_diff_l1)))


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
    kappa = float(os.environ.get("KAPPA", "0.5"))
    tag = os.environ.get("TAG", f"s{seed}_k{kappa}")

    expert_r, _ = evaluate(expert_action)
    states, actions = collect_expert(seed=seed)
    model, loss = train_bc(states, actions)
    bc_r, bc_prog = evaluate(lambda o: bc_action(model, o))

    vec = DummyVecEnv([lambda: FilteredBCResidual(
        IVFCBellEnv(seed=seed), model, alpha=alpha, penalty=penalty, kappa=kappa)])
    sac = SAC("MlpPolicy", vec, verbose=0, seed=seed, device="cpu",
              learning_rate=3e-4, buffer_size=100_000, learning_starts=1_000,
              batch_size=256, gamma=0.98, tau=0.005, train_freq=1, gradient_steps=1)
    sac.learn(total_timesteps=20_000, progress_bar=False)

    res_r, res_std, res_prog, res_abs, res_diff, act_diff = eval_filtered(
        sac, model, alpha, kappa, episodes=10, seed=123)
    print(f"FILTER_RESULT tag={tag} seed={seed} kappa={kappa:.1f} alpha={alpha} "
          f"penalty={penalty} expert={expert_r:.1f} bc={bc_r:.1f} bc_loss={loss:.5f} "
          f"residual_raw={res_r:.1f}±{res_std:.1f} bc_progress={bc_prog:.1f} "
          f"res_progress={res_prog:.1f} res_abs_l1={res_abs:.3f} "
          f"res_diff_l1={res_diff:.3f} act_diff_l1={act_diff:.3f} "
          f"wall_s={time.time()-t0:.1f}", flush=True)


if __name__ == "__main__":
    main()
