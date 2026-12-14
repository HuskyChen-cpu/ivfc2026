"""CPU smoke: RMA-lite adaptation to a dynamics parameter (drag).

Contrast with Round 114 (history cannot identify lateral sensor bias):
drag is a dynamics parameter and should be identifiable from the speed
response to throttle/brake.  We train:

  - nominal residual PPO at drag=0.15, 10-D obs
  - oracle residual PPO with true drag appended, 11-D obs, drag randomized
  - history MLP that predicts drag from a 20-step (obs, action) window

and evaluate nominal / oracle / history policies on a drag grid.

Synthetic mock only; not CARLA.  CPU-only.
"""
from __future__ import annotations

import os
import sys
import time
from collections import deque
from pathlib import Path

import gymnasium as gym
import numpy as np
import torch
from torch import nn
from stable_baselines3 import PPO
from stable_baselines3.common.vec_env import DummyVecEnv

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "mock_ivfc_env"))
from ivfc_mock_env import IVFCBellEnv  # noqa: E402

ALPHA = float(os.environ.get("ALPHA", "0.15"))
NOMINAL_STEPS = int(os.environ.get("NOMINAL_STEPS", "50000"))
ORACLE_STEPS = int(os.environ.get("ORACLE_STEPS", "50000"))
DRAG_NOMINAL = 0.15
DRAG_MIN = 0.05
DRAG_MAX = 0.35
DRAG_SCALE = 0.2
GRID = [0.05, 0.10, 0.15, 0.25, 0.35]
WINDOW = 20
STRIDE = 3
FEAT_DIM = 14
TRAIN_EPISODES = 180
VAL_EPISODES = 30
TEST_EPISODES = 30
EVAL_EPISODES = 20
EVAL_SEED0 = 123
DATA_SEED0 = 7000


def base_action(obs):
    speed, lateral, heading, target_speed = obs[0], obs[1], obs[2], obs[3]
    throttle = float(np.clip(0.45 + 0.25 * (target_speed - speed), 0.0, 1.0))
    steer = float(np.clip(-0.4 * lateral - 0.8 * heading, -1.0, 1.0))
    return np.array([throttle, 0.0, steer], dtype=np.float32)


def drag_norm(drag):
    return (float(drag) - DRAG_NOMINAL) / DRAG_SCALE


def set_drag(env, drag):
    env.cfg.drag = float(drag)


def feature(obs, prev_obs, info):
    return np.array(
        [
            obs[0], obs[1], obs[2], obs[3],
            obs[6], obs[7], obs[8], obs[9],
            info["throttle"], info["brake"], info["steer"],
            obs[0] - prev_obs[0], obs[1] - prev_obs[1], obs[2] - prev_obs[2],
        ],
        dtype=np.float32,
    )


class NominalResidualWrapper(gym.Wrapper):
    def __init__(self, env, drag=DRAG_NOMINAL):
        super().__init__(env)
        self.drag = float(drag)
        set_drag(env, self.drag)
        self.action_space = gym.spaces.Box(-1.0, 1.0, shape=(3,), dtype=np.float32)
        self._obs = None

    def reset(self, **kwargs):
        set_drag(self.env, self.drag)
        obs, info = self.env.reset(**kwargs)
        self._obs = obs
        return obs, info

    def step(self, residual):
        base = base_action(self._obs)
        action = base + ALPHA * np.asarray(residual, dtype=np.float32)
        action[0] = np.clip(action[0], 0.0, 1.0)
        action[1] = np.clip(action[1], 0.0, 1.0)
        action[2] = np.clip(action[2], -1.0, 1.0)
        obs, reward, terminated, truncated, info = self.env.step(action)
        self._obs = obs
        return obs, reward, terminated, truncated, info


class ParamResidualWrapper(gym.Wrapper):
    """Append true drag (oracle) or estimated drag (history) to policy obs."""

    def __init__(self, env, drag=DRAG_NOMINAL, randomize=False, seed=0,
                 mode="oracle", estimator=None, stats=None):
        super().__init__(env)
        self.fixed_drag = float(drag)
        self.randomize = bool(randomize)
        self.rng = np.random.default_rng(seed + 12345)
        self.mode = mode
        self.estimator = estimator
        self.stats = stats
        self.action_space = gym.spaces.Box(-1.0, 1.0, shape=(3,), dtype=np.float32)
        self.observation_space = gym.spaces.Box(
            low=-np.inf, high=np.inf, shape=(11,), dtype=np.float32)
        self.drag = self.fixed_drag
        self._raw = None
        self._prev_raw = None
        self._window = deque(maxlen=WINDOW)
        self._est_drag = DRAG_NOMINAL
        self._obs = None

    def _sample_drag(self):
        if self.randomize:
            return float(self.rng.uniform(DRAG_MIN, DRAG_MAX))
        return self.fixed_drag

    def _policy_obs(self, raw):
        d = self._est_drag if self.mode == "history" else self.drag
        return np.concatenate([raw, np.array([drag_norm(d)], dtype=np.float32)])

    def reset(self, **kwargs):
        self.drag = self._sample_drag()
        set_drag(self.env, self.drag)
        obs, info = self.env.reset(**kwargs)
        self._raw = obs
        self._prev_raw = obs.copy()
        self._window.clear()
        self._est_drag = DRAG_NOMINAL
        self._obs = self._policy_obs(obs)
        return self._obs, info

    def step(self, residual):
        base = base_action(self._raw)
        action = base + ALPHA * np.asarray(residual, dtype=np.float32)
        action[0] = np.clip(action[0], 0.0, 1.0)
        action[1] = np.clip(action[1], 0.0, 1.0)
        action[2] = np.clip(action[2], -1.0, 1.0)
        obs, reward, terminated, truncated, info = self.env.step(action)
        f = feature(self._raw, self._prev_raw, info)
        self._window.append(f)
        if self.mode == "history" and len(self._window) == WINDOW:
            x = np.concatenate(self._window, axis=0)[None, :]
            self._est_drag = float(predict_drag(self.estimator, self.stats, x)[0, 0])
        self._prev_raw = self._raw
        self._raw = obs
        self._obs = self._policy_obs(obs)
        return self._obs, reward, terminated, truncated, info


def train_ppo(seed, mode):
    np.random.seed(seed)
    torch.manual_seed(seed)
    if mode == "nominal":
        vec = DummyVecEnv([lambda: NominalResidualWrapper(IVFCBellEnv(seed=seed))])
    elif mode == "oracle":
        vec = DummyVecEnv([lambda: ParamResidualWrapper(
            IVFCBellEnv(seed=seed), randomize=True, seed=seed)])
    else:
        raise ValueError(mode)
    model = PPO(
        "MlpPolicy", vec, verbose=0, seed=seed, device="cpu",
        n_steps=512, batch_size=256, n_epochs=10, gamma=0.98,
        gae_lambda=0.95, clip_range=0.2, ent_coef=0.01, learning_rate=3e-4,
    )
    model.learn(total_timesteps=(NOMINAL_STEPS if mode == "nominal" else ORACLE_STEPS),
                progress_bar=False)
    return model


def collect_episode(model, rng, drag, ep_seed, random_policy=False):
    env = IVFCBellEnv(seed=ep_seed)
    set_drag(env, drag)
    obs, _ = env.reset(seed=ep_seed)
    prev_obs = obs.copy()
    window = deque(maxlen=WINDOW)
    xs, ys = [], []
    done = False
    t = 0
    while not done:
        if random_policy:
            residual = rng.normal(0.0, 0.45, size=3).astype(np.float32)
            residual = np.clip(residual, -1.0, 1.0)
        else:
            policy_obs = np.concatenate(
                [obs, np.array([drag_norm(drag)], dtype=np.float32)])
            residual, _ = model.predict(policy_obs, deterministic=True)
        base = base_action(obs)
        action = base + ALPHA * np.asarray(residual, dtype=np.float32)
        action[0] = np.clip(action[0], 0.0, 1.0)
        action[1] = np.clip(action[1], 0.0, 1.0)
        action[2] = np.clip(action[2], -1.0, 1.0)
        nxt, reward, terminated, truncated, info = env.step(action)
        f = feature(obs, prev_obs, info)
        window.append(f)
        if len(window) == WINDOW and t % STRIDE == 0:
            xs.append(np.concatenate(window, axis=0))
            ys.append([drag])
        prev_obs = obs
        obs = nxt
        done = bool(terminated or truncated)
        t += 1
    return np.asarray(xs, dtype=np.float32), np.asarray(ys, dtype=np.float32)


class DragNet(nn.Module):
    def __init__(self, in_dim):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(in_dim, 128), nn.ReLU(),
            nn.Linear(128, 128), nn.ReLU(),
            nn.Linear(128, 1),
        )

    def forward(self, x):
        return self.net(x)


def fit_estimator(x_train, y_train, x_val, y_val):
    x_mean = x_train.mean(axis=0, keepdims=True)
    x_std = x_train.std(axis=0, keepdims=True) + 1e-6
    y_mean = y_train.mean(axis=0, keepdims=True)
    y_std = y_train.std(axis=0, keepdims=True) + 1e-6
    xt = torch.from_numpy((x_train - x_mean) / x_std)
    yt = torch.from_numpy((y_train - y_mean) / y_std)
    xv = torch.from_numpy((x_val - x_mean) / x_std)
    yv = torch.from_numpy((y_val - y_mean) / y_std)
    torch.manual_seed(0)
    model = DragNet(xt.shape[1])
    opt = torch.optim.Adam(model.parameters(), lr=1e-3)
    loss_fn = nn.MSELoss()
    n = len(xt)
    bs = 256
    for epoch in range(60):
        perm = torch.randperm(n)
        total = 0.0
        for i in range(0, n, bs):
            idx = perm[i:i + bs]
            opt.zero_grad()
            loss = loss_fn(model(xt[idx]), yt[idx])
            loss.backward()
            opt.step()
            total += float(loss.item()) * len(idx)
        if (epoch + 1) % 10 == 0:
            with torch.no_grad():
                val_loss = float(loss_fn(model(xv), yv).item())
            print(f"DRAG_EST_TRAIN epoch={epoch+1} train_mse={total/n:.5f} "
                  f"val_mse={val_loss:.5f}", flush=True)
    stats = {"x_mean": x_mean, "x_std": x_std,
             "y_mean": y_mean, "y_std": y_std}
    return model, stats


def predict_drag(model, stats, x):
    x = (x - stats["x_mean"]) / stats["x_std"]
    with torch.no_grad():
        y = model(torch.from_numpy(x.astype(np.float32))).numpy()
    return y * stats["y_std"] + stats["y_mean"]


def eval_policy(model, drag, mode, estimator=None, stats=None,
                episodes=EVAL_EPISODES, seed0=EVAL_SEED0):
    rets, progresses, speeds, lats, steers = [], [], [], [], []
    arrivals = offroads = 0
    for ep in range(episodes):
        if mode == "nominal":
            env = NominalResidualWrapper(IVFCBellEnv(seed=seed0 + ep), drag=drag)
        else:
            env = ParamResidualWrapper(
                IVFCBellEnv(seed=seed0 + ep), drag=drag, randomize=False,
                mode=mode, estimator=estimator, stats=stats)
        obs, _ = env.reset(seed=seed0 + ep)
        ret, done = 0.0, False
        ep_speed, ep_lat, ep_steer = [], [], []
        while not done:
            action, _ = model.predict(obs, deterministic=True)
            obs, reward, terminated, truncated, info = env.step(action)
            ret += reward
            ep_speed.append(info["speed"])
            ep_lat.append(abs(info["lateral"]))
            ep_steer.append(abs(info["steer"]))
            done = bool(terminated or truncated)
        rets.append(ret)
        progresses.append(info["progress"])
        speeds.append(np.mean(ep_speed))
        lats.append(np.mean(ep_lat))
        steers.append(np.mean(ep_steer))
        arrivals += int(info["arrival"])
        offroads += int(info["off_road"])
    return (float(np.mean(rets)), float(np.mean(progresses)),
            arrivals, offroads, float(np.mean(speeds)),
            float(np.mean(lats)), float(np.mean(steers)))


def main():
    t0 = time.time()
    seeds = [int(s) for s in os.environ.get("SEEDS", "0").split(",")]
    for seed in seeds:
        print(f"DRAG_SEED_START seed={seed}", flush=True)
        nominal = train_ppo(seed, "nominal")
        oracle = train_ppo(seed, "oracle")
        print(f"DRAG_PPO_DONE seed={seed} wall_s={time.time()-t0:.1f}", flush=True)

        rng = np.random.default_rng(20261213 + seed)
        splits = [
            ("train", 0, TRAIN_EPISODES),
            ("val", TRAIN_EPISODES, TRAIN_EPISODES + VAL_EPISODES),
            ("test", TRAIN_EPISODES + VAL_EPISODES,
             TRAIN_EPISODES + VAL_EPISODES + TEST_EPISODES),
        ]
        data = {}
        ep_drag = {}
        test_ep_x = {}
        for split, lo, hi in splits:
            xs, ys = [], []
            for ep in range(lo, hi):
                ep_seed = DATA_SEED0 + ep
                d_rng = np.random.default_rng(ep_seed + 999)
                drag = float(d_rng.uniform(DRAG_MIN, DRAG_MAX))
                random_policy = (ep % 5) < 1
                x, y = collect_episode(
                    oracle, rng, drag, ep_seed, random_policy=random_policy)
                if len(x):
                    xs.append(x)
                    ys.append(y)
                    if split == "test":
                        test_ep_x[ep] = x
                ep_drag[ep] = drag
            data[split] = (np.concatenate(xs), np.concatenate(ys))
            print(f"DRAG_DATA seed={seed} split={split} "
                  f"windows={len(data[split][0])} wall_s={time.time()-t0:.1f}",
                  flush=True)

        x_train, y_train = data["train"]
        x_val, y_val = data["val"]
        est_model, stats = fit_estimator(x_train, y_train, x_val, y_val)

        # Offline episode-level MAE using the test windows collected above.
        hist_pred = {}
        for ep, x in test_ep_x.items():
            if len(x):
                hist_pred[ep] = float(predict_drag(est_model, stats, x).mean())
        nom_err, hist_err = [], []
        for ep, pred in hist_pred.items():
            true_d = ep_drag[ep]
            nom_err.append(abs(DRAG_NOMINAL - true_d))
            hist_err.append(abs(pred - true_d))
        print(f"DRAG_MAE seed={seed} nominal={np.mean(nom_err):.4f} "
              f"history={np.mean(hist_err):.4f} oracle=0.0000", flush=True)

        for drag in GRID:
            for mode, model in [("nominal", nominal), ("oracle", oracle),
                                ("history", oracle)]:
                r, p, arr, off, spd, lat, steer = eval_policy(
                    model, drag, mode,
                    estimator=est_model if mode == "history" else None,
                    stats=stats if mode == "history" else None,
                )
                print(f"DRAG_RESULT seed={seed} drag={drag:.2f} method={mode} "
                      f"reward={r:.1f} progress={p:.1f} arrivals={arr} "
                      f"offroads={off} speed={spd:.2f} abs_lat={lat:.3f} "
                      f"abs_steer={steer:.3f}", flush=True)
        print(f"DRAG_SEED_DONE seed={seed} wall_s={time.time()-t0:.1f}",
              flush=True)
    print(f"DRAG_ALL_DONE wall_s={time.time()-t0:.1f}", flush=True)


if __name__ == "__main__":
    main()
