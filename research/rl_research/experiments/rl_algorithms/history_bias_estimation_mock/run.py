"""CPU probe: can a history encoder identify constant sensor bias?

RMA-style question: given a window of ego observations and applied actions,
can we estimate the constant lateral/heading bias?  This matters because the
mock residual PPO is sensitive to bias, and reset calibration needs multiple
episodes.  We train a small MLP on privileged-bias rollouts, then compare:

  - offline bias MAE: zero / first-observation / first-obs linear shrink /
    history MLP / oracle
  - closed-loop reward under clean, lat +0.5, head +0.1, both

The mock is deterministic and the road is straight, so lateral bias is only
weakly identifiable from ego history; heading bias is identifiable from the
relationship between steer and observed heading change.  The experiment is a
probe, not a CARLA result.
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

ALPHA = 0.15
WINDOW = 20
STRIDE = 3
FEAT_DIM = 13
TRAIN_EPISODES = 180
VAL_EPISODES = 30
TEST_EPISODES = 30
EVAL_EPISODES = 20
EVAL_SEED0 = 123
DATA_SEED0 = 5000
BIAS_LAT_RANGE = 0.5
BIAS_HEAD_RANGE = 0.1
MODEL_PATH = HERE / "ppo_clean.zip"


def base_action(obs):
    speed, lateral, heading, target_speed = obs[0], obs[1], obs[2], obs[3]
    throttle = float(np.clip(0.45 + 0.25 * (target_speed - speed), 0.0, 1.0))
    steer = float(np.clip(-0.4 * lateral - 0.8 * heading, -1.0, 1.0))
    return np.array([throttle, 0.0, steer], dtype=np.float32)


class CleanResidualWrapper(gym.Wrapper):
    def __init__(self, env, alpha=ALPHA):
        super().__init__(env)
        self.alpha = float(alpha)
        self.action_space = gym.spaces.Box(-1.0, 1.0, shape=(3,), dtype=np.float32)
        self._obs = None

    def reset(self, **kwargs):
        obs, info = self.env.reset(**kwargs)
        self._obs = obs
        return obs, info

    def step(self, residual):
        base = base_action(self._obs)
        action = base + self.alpha * np.asarray(residual, dtype=np.float32)
        action[0] = np.clip(action[0], 0.0, 1.0)
        action[1] = np.clip(action[1], 0.0, 1.0)
        action[2] = np.clip(action[2], -1.0, 1.0)
        obs, reward, terminated, truncated, info = self.env.step(action)
        self._obs = obs
        return obs, reward, terminated, truncated, info


def train_or_load_ppo():
    if MODEL_PATH.exists():
        return PPO.load(str(MODEL_PATH), device="cpu")
    np.random.seed(0)
    torch.manual_seed(0)
    vec = DummyVecEnv([lambda: CleanResidualWrapper(IVFCBellEnv(seed=0))])
    model = PPO(
        "MlpPolicy", vec, verbose=0, seed=0, device="cpu",
        n_steps=512, batch_size=256, n_epochs=10, gamma=0.98,
        gae_lambda=0.95, clip_range=0.2, ent_coef=0.01, learning_rate=3e-4,
    )
    model.learn(total_timesteps=50_000, progress_bar=False)
    model.save(str(MODEL_PATH))
    return model


def measure(obs, lat_bias, head_bias):
    m = np.asarray(obs, dtype=np.float32).copy()
    m[1] += lat_bias
    m[2] += head_bias
    return m


def feature(meas, prev_meas, info):
    return np.array(
        [
            meas[0], meas[1], meas[2], meas[3],
            meas[6], meas[7], meas[8], meas[9],
            info["throttle"], info["brake"], info["steer"],
            meas[1] - prev_meas[1], meas[2] - prev_meas[2],
        ],
        dtype=np.float32,
    )


def collect_episode(model, rng, lat_bias, head_bias, ep_seed, random_policy=False):
    env = IVFCBellEnv(seed=ep_seed)
    obs, _ = env.reset(seed=ep_seed)
    meas = measure(obs, lat_bias, head_bias)
    prev_meas = meas.copy()
    window = deque(maxlen=WINDOW)
    rows, targets = [], []
    done = False
    t = 0
    while not done:
        if random_policy:
            residual = rng.normal(0.0, 0.45, size=3).astype(np.float32)
            residual = np.clip(residual, -1.0, 1.0)
        else:
            residual, _ = model.predict(meas, deterministic=True)
        base = base_action(meas)
        action = base + ALPHA * np.asarray(residual, dtype=np.float32)
        action[0] = np.clip(action[0], 0.0, 1.0)
        action[1] = np.clip(action[1], 0.0, 1.0)
        action[2] = np.clip(action[2], -1.0, 1.0)
        nxt, reward, terminated, truncated, info = env.step(action)
        f = feature(meas, prev_meas, info)
        window.append(f)
        if len(window) == WINDOW and t % STRIDE == 0:
            rows.append(np.concatenate(window, axis=0))
            targets.append([lat_bias, head_bias])
        prev_meas = meas
        meas = measure(nxt, lat_bias, head_bias)
        done = bool(terminated or truncated)
        t += 1
    return np.asarray(rows, dtype=np.float32), np.asarray(targets, dtype=np.float32)


class BiasNet(nn.Module):
    def __init__(self, in_dim):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(in_dim, 128), nn.ReLU(),
            nn.Linear(128, 128), nn.ReLU(),
            nn.Linear(128, 2),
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
    model = BiasNet(xt.shape[1])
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
            print(f"EST_TRAIN epoch={epoch+1} train_mse={total/n:.5f} "
                  f"val_mse={val_loss:.5f}", flush=True)
    stats = {
        "x_mean": x_mean, "x_std": x_std,
        "y_mean": y_mean, "y_std": y_std,
    }
    return model, stats


def predict_bias(model, stats, x):
    x = (x - stats["x_mean"]) / stats["x_std"]
    with torch.no_grad():
        y = model(torch.from_numpy(x.astype(np.float32))).numpy()
    return y * stats["y_std"] + stats["y_mean"]


class HistoryCalibWrapper(gym.Wrapper):
    """Apply bias correction from first obs or a trained history estimator."""

    def __init__(self, env, lat_bias, head_bias, mode="none",
                 model=None, stats=None, window=WINDOW, shrink_coef=None):
        super().__init__(env)
        self.lat_bias = float(lat_bias)
        self.head_bias = float(head_bias)
        self.mode = mode
        self.model = model
        self.stats = stats
        self.window_len = int(window)
        self.shrink_coef = shrink_coef
        self.action_space = gym.spaces.Box(-1.0, 1.0, shape=(3,), dtype=np.float32)
        self._meas = None
        self._prev_meas = None
        self._window = deque(maxlen=self.window_len)
        self._first_meas = None
        self._est = (0.0, 0.0)
        self._obs = None

    def _measure(self, obs):
        return measure(obs, self.lat_bias, self.head_bias)

    def _estimate(self):
        if self.mode == "none":
            return 0.0, 0.0
        if self.mode == "oracle":
            return self.lat_bias, self.head_bias
        first_lat, first_head = float(self._first_meas[1]), float(self._first_meas[2])
        if self.mode == "first":
            return first_lat, first_head
        if self.mode == "first_shrink":
            pred = np.asarray([first_lat, first_head, 1.0]) @ self.shrink_coef
            return float(pred[0]), float(pred[1])
        if self.mode in ("history", "history_head"):
            if len(self._window) < self.window_len:
                return first_lat, first_head
            x = np.concatenate(self._window, axis=0)[None, :]
            pred = predict_bias(self.model, self.stats, x)[0]
            if self.mode == "history_head":
                return first_lat, float(pred[1])
            return float(pred[0]), float(pred[1])
        raise ValueError(self.mode)

    def _correct(self, meas):
        out = meas.copy()
        out[1] -= self._est[0]
        out[2] -= self._est[1]
        return out

    def reset(self, **kwargs):
        obs, info = self.env.reset(**kwargs)
        self._meas = self._measure(obs)
        self._first_meas = self._meas.copy()
        self._prev_meas = self._meas.copy()
        self._window.clear()
        self._est = self._estimate()
        self._obs = self._correct(self._meas)
        return self._obs, info

    def step(self, residual):
        base = base_action(self._obs)
        action = base + ALPHA * np.asarray(residual, dtype=np.float32)
        action[0] = np.clip(action[0], 0.0, 1.0)
        action[1] = np.clip(action[1], 0.0, 1.0)
        action[2] = np.clip(action[2], -1.0, 1.0)
        obs, reward, terminated, truncated, info = self.env.step(action)
        f = feature(self._meas, self._prev_meas, info)
        self._window.append(f)
        self._prev_meas = self._meas
        self._meas = self._measure(obs)
        self._est = self._estimate()
        self._obs = self._correct(self._meas)
        return self._obs, reward, terminated, truncated, info


def eval_closed_loop(model, est_model, stats, lat_bias, head_bias, mode,
                     episodes=EVAL_EPISODES, seed0=EVAL_SEED0, shrink_coef=None):
    rets, progresses, speeds, lats, heads = [], [], [], [], []
    arrivals = offroads = 0
    for ep in range(episodes):
        env = HistoryCalibWrapper(
            IVFCBellEnv(seed=seed0 + ep), lat_bias, head_bias,
            mode=mode, model=est_model, stats=stats,
            shrink_coef=shrink_coef,
        )
        obs, _ = env.reset(seed=seed0 + ep)
        ret, done = 0.0, False
        ep_speed, ep_lat, ep_head = [], [], []
        while not done:
            action, _ = model.predict(obs, deterministic=True)
            obs, reward, terminated, truncated, info = env.step(action)
            ret += reward
            ep_speed.append(info["speed"])
            ep_lat.append(abs(info["lateral"]))
            ep_head.append(abs(info["heading"]))
            done = bool(terminated or truncated)
        rets.append(ret)
        progresses.append(info["progress"])
        speeds.append(np.mean(ep_speed))
        lats.append(np.mean(ep_lat))
        heads.append(np.mean(ep_head))
        arrivals += int(info["arrival"])
        offroads += int(info["off_road"])
    return (float(np.mean(rets)), float(np.mean(progresses)),
            arrivals, offroads, float(np.mean(speeds)),
            float(np.mean(lats)), float(np.mean(heads)))


def main():
    t0 = time.time()
    rng = np.random.default_rng(20261213)
    model = train_or_load_ppo()
    print("PPO_READY", flush=True)

    splits = [
        ("train", 0, TRAIN_EPISODES),
        ("val", TRAIN_EPISODES, TRAIN_EPISODES + VAL_EPISODES),
        ("test", TRAIN_EPISODES + VAL_EPISODES,
         TRAIN_EPISODES + VAL_EPISODES + TEST_EPISODES),
    ]
    data = {}
    ep_bias = {}
    for split, lo, hi in splits:
        xs, ys, eps = [], [], []
        for ep in range(lo, hi):
            ep_seed = DATA_SEED0 + ep
            b_rng = np.random.default_rng(ep_seed + 777)
            lat_b = float(b_rng.uniform(-BIAS_LAT_RANGE, BIAS_LAT_RANGE))
            head_b = float(b_rng.uniform(-BIAS_HEAD_RANGE, BIAS_HEAD_RANGE))
            random_policy = (ep % 5) < 2
            x, y = collect_episode(
                model, rng, lat_b, head_b, ep_seed,
                random_policy=random_policy,
            )
            if len(x):
                xs.append(x)
                ys.append(y)
                eps.append(np.full(len(x), ep, dtype=np.int32))
            ep_bias[ep] = (lat_b, head_b)
        data[split] = (np.concatenate(xs), np.concatenate(ys),
                       np.concatenate(eps)) if xs else (None, None, None)
        print(f"DATA {split} windows={len(data[split][0])} "
              f"wall_s={time.time()-t0:.1f}", flush=True)

    x_train, y_train, ep_train = data["train"]
    x_val, y_val, _ = data["val"]
    x_test, y_test, ep_test = data["test"]
    est_model, stats = fit_estimator(x_train, y_train, x_val, y_val)

    # Offline episode-level estimates.
    def episode_means(x, ep_ids):
        out = {}
        for ep in np.unique(ep_ids):
            pred = predict_bias(est_model, stats, x[ep_ids == ep])
            out[int(ep)] = pred.mean(axis=0)
        return out

    hist_test = episode_means(x_test, ep_test)
    first_test = {}
    for ep in range(TRAIN_EPISODES + VAL_EPISODES,
                    TRAIN_EPISODES + VAL_EPISODES + TEST_EPISODES):
        first_test[ep] = None
    # Recompute first measured obs cheaply from a reset (deterministic).
    for ep in first_test:
        env = IVFCBellEnv(seed=DATA_SEED0 + ep)
        obs, _ = env.reset(seed=DATA_SEED0 + ep)
        lat_b, head_b = ep_bias[ep]
        meas = measure(obs, lat_b, head_b)
        first_test[ep] = np.array([meas[1], meas[2]], dtype=np.float32)

    # Linear shrink from first observation to bias, fit on train episodes.
    f_train, b_train = [], []
    for ep in range(TRAIN_EPISODES):
        env = IVFCBellEnv(seed=DATA_SEED0 + ep)
        obs, _ = env.reset(seed=DATA_SEED0 + ep)
        lat_b, head_b = ep_bias[ep]
        meas = measure(obs, lat_b, head_b)
        f_train.append([meas[1], meas[2], 1.0])
        b_train.append([lat_b, head_b])
    coef, *_ = np.linalg.lstsq(np.asarray(f_train), np.asarray(b_train), rcond=None)

    methods = {
        "zero": lambda ep: np.zeros(2, dtype=np.float32),
        "first_obs": lambda ep: first_test[ep],
        "first_shrink": lambda ep: (np.asarray(
            [first_test[ep][0], first_test[ep][1], 1.0]) @ coef).astype(np.float32),
        "history_mlp": lambda ep: hist_test[ep],
        "oracle": lambda ep: np.asarray(ep_bias[ep], dtype=np.float32),
    }
    print("OFFLINE_BIAS_MAE", flush=True)
    for name, fn in methods.items():
        lat_err, head_err = [], []
        for ep in hist_test:
            pred = fn(ep)
            lat_b, head_b = ep_bias[ep]
            lat_err.append(abs(float(pred[0]) - lat_b))
            head_err.append(abs(float(pred[1]) - head_b))
        print(f"BIAS_MAE method={name} lat={np.mean(lat_err):.4f} "
              f"head={np.mean(head_err):.4f}", flush=True)

    # Closed-loop evaluation.
    conditions = [
        ("clean", 0.0, 0.0),
        ("lat_+0.5", 0.5, 0.0),
        ("head_+0.1", 0.0, 0.1),
        ("both", 0.5, 0.1),
    ]
    for cond, lat_b, head_b in conditions:
        for mode in ["none", "oracle", "first", "first_shrink",
                     "history", "history_head"]:
            r, p, arr, off, spd, lat_abs, head_abs = eval_closed_loop(
                model, est_model, stats, lat_b, head_b, mode,
                shrink_coef=coef,
            )
            print(f"BIAS_CLOSED_LOOP cond={cond} method={mode} reward={r:.1f} "
                  f"progress={p:.1f} arrivals={arr} offroads={off} "
                  f"speed={spd:.2f} abs_lat={lat_abs:.3f} "
                  f"abs_head={head_abs:.3f}", flush=True)
    print(f"BIAS_HISTORY_ALL_DONE wall_s={time.time()-t0:.1f}", flush=True)


if __name__ == "__main__":
    main()
