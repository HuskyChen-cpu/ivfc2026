"""CPU smoke: does more brake authority make brake-gain RMA actionable?

Round 119 showed brake gain is identifiable but not actionable: oracle and
nominal both failed at max_decel 2.5/3.5, and the policy ignored the gain
feature.  This run retrains nominal/oracle with a larger brake residual
authority (ALPHA_BRAKE default 0.5 vs ALPHA 0.15) in the same stop task.

Question: can the policy now stop at low brake gain?  And if yes, does the
oracle use the gain feature to brake earlier/harder?  Synthetic mock only;
CPU-only.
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
ALPHA_BRAKE = float(os.environ.get("ALPHA_BRAKE", "0.5"))
NOMINAL_STEPS = int(os.environ.get("NOMINAL_STEPS", "200000"))
ORACLE_STEPS = int(os.environ.get("ORACLE_STEPS", "200000"))
GAIN_NOMINAL = 5.0
GAIN_MIN = 2.5
GAIN_MAX = 7.5
GAIN_SCALE = 2.5
GRID = [2.5, 3.5, 5.0, 6.5, 7.5]
STOP_START = 50.0
STOP_LIMIT = 65.0
STOP_SPEED = 0.75
WINDOW = 10
STRIDE = 2
TRAIN_EPISODES = 180
VAL_EPISODES = 30
TEST_EPISODES = 30
EVAL_EPISODES = 20
EVAL_SEED0 = 123
DATA_SEED0 = 9000


def base_action(obs):
    speed, lateral, heading, target_speed = obs[0], obs[1], obs[2], obs[3]
    throttle = float(np.clip(0.45 + 0.25 * (target_speed - speed), 0.0, 1.0))
    steer = float(np.clip(-0.4 * lateral - 0.8 * heading, -1.0, 1.0))
    return np.array([throttle, 0.0, steer], dtype=np.float32)


def gain_norm(gain):
    return (float(gain) - GAIN_NOMINAL) / GAIN_SCALE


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


class BrakeGainWrapper(gym.Wrapper):
    def __init__(self, env, gain=GAIN_NOMINAL, randomize=False, seed=0,
                 mode="oracle", estimator=None, stats=None, record=False):
        super().__init__(env)
        self.fixed_gain = float(gain)
        self.randomize = bool(randomize)
        self.rng = np.random.default_rng(seed + 12345)
        self.mode = mode
        self.estimator = estimator
        self.stats = stats
        self.record = bool(record)
        self.feature_gain_override = None
        obs_dim = 10 if mode == "nominal" else 11
        self.action_space = gym.spaces.Box(-1.0, 1.0, shape=(3,), dtype=np.float32)
        self.observation_space = gym.spaces.Box(
            low=-np.inf, high=np.inf, shape=(obs_dim,), dtype=np.float32)
        self.gain = self.fixed_gain
        self._est_gain = GAIN_NOMINAL
        self._raw = None
        self._prev_raw = None
        self._window = deque(maxlen=WINDOW)
        self._obs = None
        self._prev_progress = 0.0
        self._prev_steer = 0.0
        self._t = 0
        self.samples = []
        self.targets = []

    def _sample_gain(self):
        if self.randomize:
            return float(self.rng.uniform(GAIN_MIN, GAIN_MAX))
        return self.fixed_gain

    def _control_obs(self, raw):
        obs = np.asarray(raw, dtype=np.float32).copy()
        if self._prev_progress >= STOP_START:
            obs[3] = 0.0
        return obs

    def _policy_obs(self, raw):
        ctrl = self._control_obs(raw)
        if self.mode == "nominal":
            return ctrl
        g = self._est_gain if self.mode == "history" else self.gain
        if self.feature_gain_override is not None:
            g = self.feature_gain_override
        return np.concatenate([ctrl, np.array([gain_norm(g)], dtype=np.float32)])

    def _set_cfg(self):
        self.env.cfg.max_decel = self.gain

    def reset(self, **kwargs):
        self.gain = self._sample_gain()
        self._set_cfg()
        obs, info = self.env.reset(**kwargs)
        self._raw = obs
        self._prev_raw = obs.copy()
        self._window.clear()
        self._est_gain = GAIN_NOMINAL
        self._prev_progress = 0.0
        self._prev_steer = 0.0
        self._t = 0
        self.samples = []
        self.targets = []
        self._obs = self._policy_obs(obs)
        return self._obs, info

    def step(self, residual):
        base = base_action(self._control_obs(self._raw))
        action = base + np.array(
            [ALPHA * residual[0], ALPHA_BRAKE * residual[1], ALPHA * residual[2]],
            dtype=np.float32)
        action[0] = np.clip(action[0], 0.0, 1.0)
        action[1] = np.clip(action[1], 0.0, 1.0)
        action[2] = np.clip(action[2], -1.0, 1.0)
        obs, reward, terminated, truncated, info = self.env.step(action)
        progress = float(info["progress"])
        speed = float(info["speed"])
        success = (progress >= STOP_START and speed <= STOP_SPEED
                   and not info["off_road"])
        overshoot = (progress > STOP_LIMIT and not success)
        if progress >= STOP_START:
            dsteer = abs(float(info["steer"]) - self._prev_steer)
            reward = (0.1 * (progress - self._prev_progress)
                      - 0.5 * speed
                      - 0.2 * abs(info["lateral"])
                      - 0.05 * abs(info["steer"])
                      - 0.05 * dsteer)
        if success:
            reward += 5.0
            terminated = True
        elif overshoot:
            reward -= 5.0
            terminated = True
        elif (terminated or truncated) and not success:
            if info["off_road"] or info["arrival"]:
                reward -= 5.0

        f = feature(self._raw, self._prev_raw, info)
        self._window.append(f)
        if self.record and len(self._window) == WINDOW and self._t % STRIDE == 0:
            self.samples.append(np.concatenate(self._window, axis=0))
            self.targets.append([self.gain])
        if self.mode == "history" and len(self._window) == WINDOW:
            x = np.concatenate(self._window, axis=0)[None, :]
            self._est_gain = float(predict_gain(self.estimator, self.stats, x)[0, 0])

        self._prev_progress = progress
        self._prev_steer = float(info["steer"])
        self._prev_raw = self._raw
        self._raw = obs
        self._t += 1
        self._obs = self._policy_obs(obs)
        info["success"] = success
        info["overshoot"] = overshoot
        info["stop_success"] = success
        return self._obs, float(reward), terminated, truncated, info


def train_ppo(seed, mode):
    np.random.seed(seed)
    torch.manual_seed(seed)
    if mode == "nominal":
        vec = DummyVecEnv([lambda: BrakeGainWrapper(
            IVFCBellEnv(seed=seed), gain=GAIN_NOMINAL, mode="nominal")])
    elif mode == "oracle":
        vec = DummyVecEnv([lambda: BrakeGainWrapper(
            IVFCBellEnv(seed=seed), randomize=True, seed=seed, mode="oracle")])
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


def collect_episode(model, ep_seed):
    env = BrakeGainWrapper(
        IVFCBellEnv(seed=ep_seed), randomize=True, seed=ep_seed,
        mode="oracle", record=True)
    obs, _ = env.reset(seed=ep_seed)
    done = False
    while not done:
        residual, _ = model.predict(obs, deterministic=True)
        obs, _, terminated, truncated, info = env.step(residual)
        done = bool(terminated or truncated)
    return (np.asarray(env.samples, dtype=np.float32),
            np.asarray(env.targets, dtype=np.float32), float(env.gain))


class GainNet(nn.Module):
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
    model = GainNet(xt.shape[1])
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
            print(f"BRAKE_GAIN_EST_TRAIN epoch={epoch+1} train_mse={total/n:.5f} "
                  f"val_mse={val_loss:.5f}", flush=True)
    stats = {"x_mean": x_mean, "x_std": x_std,
             "y_mean": y_mean, "y_std": y_std}
    return model, stats


def predict_gain(model, stats, x):
    x = (x - stats["x_mean"]) / stats["x_std"]
    with torch.no_grad():
        y = model(torch.from_numpy(x.astype(np.float32))).numpy()
    return y * stats["y_std"] + stats["y_mean"]


def eval_policy(model, gain, mode, estimator=None, stats=None,
                episodes=EVAL_EPISODES, seed0=EVAL_SEED0):
    rewards, progresses, final_speeds, brake_means, speed_means = [], [], [], [], []
    success = overshoot = timeout = offroad = 0
    for ep in range(episodes):
        env = BrakeGainWrapper(
            IVFCBellEnv(seed=seed0 + ep), gain=gain, randomize=False,
            mode=mode, estimator=estimator, stats=stats)
        obs, _ = env.reset(seed=seed0 + ep)
        ret, done = 0.0, False
        brakes, speeds = [], []
        info = {}
        while not done:
            action, _ = model.predict(obs, deterministic=True)
            obs, reward, terminated, truncated, info = env.step(action)
            ret += reward
            brakes.append(info["brake"])
            speeds.append(info["speed"])
            done = bool(terminated or truncated)
        rewards.append(ret)
        progresses.append(info["progress"])
        final_speeds.append(info["speed"])
        brake_means.append(np.mean(brakes))
        speed_means.append(np.mean(speeds))
        success += int(info.get("success", False))
        overshoot += int(info.get("overshoot", False))
        offroad += int(info.get("off_road", False))
        timeout += int(bool(done) and not info.get("success", False)
                       and not info.get("overshoot", False)
                       and not info.get("off_road", False))
    return (float(np.mean(rewards)), float(np.mean(progresses)),
            success, overshoot, timeout, offroad,
            float(np.mean(final_speeds)), float(np.mean(brake_means)),
            float(np.mean(speed_means)))


def main():
    t0 = time.time()
    seeds = [int(s) for s in os.environ.get("SEEDS", "0,1,2").split(",")]
    for seed in seeds:
        nominal = train_ppo(seed, "nominal")
        oracle = train_ppo(seed, "oracle")
        print(f"BRAKE_GAIN_PPO seed={seed} wall_s={time.time()-t0:.1f}", flush=True)

        rng = np.random.default_rng(20261215 + seed)
        splits = [
            ("train", 0, TRAIN_EPISODES),
            ("val", TRAIN_EPISODES, TRAIN_EPISODES + VAL_EPISODES),
            ("test", TRAIN_EPISODES + VAL_EPISODES,
             TRAIN_EPISODES + VAL_EPISODES + TEST_EPISODES),
        ]
        data = {}
        test_ep_x = {}
        ep_gain = {}
        for split, lo, hi in splits:
            xs, ys = [], []
            for ep in range(lo, hi):
                ep_seed = DATA_SEED0 + ep
                x, y, gain = collect_episode(oracle, ep_seed)
                if len(x):
                    xs.append(x)
                    ys.append(y)
                    if split == "test":
                        test_ep_x[ep] = x
                ep_gain[ep] = gain
            data[split] = (np.concatenate(xs), np.concatenate(ys))
            print(f"BRAKE_GAIN_DATA seed={seed} split={split} "
                  f"windows={len(data[split][0])} wall_s={time.time()-t0:.1f}",
                  flush=True)

        x_train, y_train = data["train"]
        x_val, y_val = data["val"]
        est_model, stats = fit_estimator(x_train, y_train, x_val, y_val)

        hist_pred = {}
        for ep, x in test_ep_x.items():
            if len(x):
                hist_pred[ep] = float(predict_gain(est_model, stats, x).mean())
        nom_err, hist_err = [], []
        for ep, pred in hist_pred.items():
            true_g = ep_gain[ep]
            nom_err.append(abs(GAIN_NOMINAL - true_g))
            hist_err.append(abs(pred - true_g))
        print(f"BRAKE_GAIN_MAE seed={seed} nominal={np.mean(nom_err):.4f} "
              f"history={np.mean(hist_err):.4f} oracle=0.0000", flush=True)

        for gain in GRID:
            for mode, model in [("nominal", nominal), ("oracle", oracle),
                                ("history", oracle)]:
                r, p, suc, over, tout, off, fs, bm, sm = eval_policy(
                    model, gain, mode,
                    estimator=est_model if mode == "history" else None,
                    stats=stats if mode == "history" else None,
                )
                print(f"BRAKE_GAIN_RESULT seed={seed} gain={gain:.2f} "
                      f"method={mode} success={suc} overshoot={over} "
                      f"timeout={tout} offroad={off} reward={r:.1f} "
                      f"progress={p:.1f} final_speed={fs:.2f} "
                      f"brake_mean={bm:.4f} speed_mean={sm:.2f}", flush=True)
        print(f"BRAKE_GAIN_SEED_DONE seed={seed} wall_s={time.time()-t0:.1f}",
              flush=True)
    print(f"BRAKE_GAIN_ALL_DONE wall_s={time.time()-t0:.1f}", flush=True)


if __name__ == "__main__":
    main()
