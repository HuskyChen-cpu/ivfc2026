"""CPU smoke: selective observation normalization for residual PPO.

Round 86 showed full VecNormalize improves clean but hurts noise/head bias.
This run tests normalization on only non-geometric scale dims, leaving
lateral/heading raw:
    variant A "speed_progress": dims [0, 9]
    variant B "nongeom":         dims [0, 6, 7, 8, 9]
Evaluate clean / noise 2.0 / delay 3 / lat +0.5 / head +0.1.
Synthetic mock only; not CARLA.
"""
import os
import sys
import time
from collections import deque
from pathlib import Path

import gymnasium as gym
import numpy as np
from stable_baselines3 import PPO
from stable_baselines3.common.vec_env import DummyVecEnv

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "mock_ivfc_env"))
from ivfc_mock_env import IVFCBellEnv  # noqa: E402

ALPHA = 0.15
NOISE_SIGMAS = np.array([0.3, 0.15, 0.03, 0.0, 0.0, 0.0, 0.05, 0.05, 0.05, 0.0],
                        dtype=np.float32)
VARIANTS = {
    "all": list(range(10)),
    "speed_only": [0],
    "speed_lathead": [0, 1, 2],
    "nongeom": [0, 6, 7, 8, 9],
}
CONDITIONS = [
    ("clean", 0.0, 0, 0.0, 0.0),
    ("noise_2.0", 2.0, 0, 0.0, 0.0),
    ("delay_3", 0.0, 3, 0.0, 0.0),
    ("lat_+0.5", 0.0, 0, 0.5, 0.0),
    ("head_+0.1", 0.0, 0, 0.0, 0.1),
]
EVAL_EPISODES = 20
EVAL_SEED0 = 123
CLIP = 10.0


def base_action(obs):
    speed, lateral, heading, target_speed = obs[0], obs[1], obs[2], obs[3]
    throttle = float(np.clip(0.45 + 0.25 * (target_speed - speed), 0.0, 1.0))
    steer = float(np.clip(-0.4 * lateral - 0.8 * heading, -1.0, 1.0))
    return np.array([throttle, 0.0, steer], dtype=np.float32)


class SelectiveNorm:
    """Running mean/var for selected dims; other dims stay raw."""

    def __init__(self, dims, eps=1e-8):
        self.dims = np.asarray(dims, dtype=np.int64)
        self.eps = float(eps)
        self.mean = np.zeros(len(self.dims), dtype=np.float64)
        self.var = np.ones(len(self.dims), dtype=np.float64)
        self.m2 = np.zeros(len(self.dims), dtype=np.float64)
        self.count = 0

    def update(self, obs):
        x = np.asarray(obs, dtype=np.float64)[self.dims]
        self.count += 1
        delta = x - self.mean
        self.mean += delta / self.count
        self.m2 += delta * (x - self.mean)
        self.var = self.m2 / self.count

    def transform(self, obs):
        out = np.asarray(obs, dtype=np.float32).copy()
        scaled = (out[self.dims] - self.mean) / np.sqrt(self.var + self.eps)
        out[self.dims] = np.clip(scaled, -CLIP, CLIP).astype(np.float32)
        return out


class StressResidualWrapper(gym.Wrapper):
    def __init__(self, env, norm_dims, noise_scale=0.0, delay=0, lat_bias=0.0,
                 head_bias=0.0, seed=0, training=True, stats=None):
        super().__init__(env)
        self.noise_scale = float(noise_scale)
        self.delay = int(delay)
        self.lat_bias = float(lat_bias)
        self.head_bias = float(head_bias)
        self.action_space = gym.spaces.Box(-1.0, 1.0, shape=(3,), dtype=np.float32)
        self._obs = None
        self._buf = deque()
        self._rng = np.random.default_rng(seed + 10_000)
        self._seed = seed
        self.training_stats = bool(training)
        if stats is None:
            self.norm = SelectiveNorm(norm_dims)
        else:
            self.norm = stats

    def _noisy(self, obs):
        obs = np.asarray(obs, dtype=np.float32).copy()
        obs[1] += self.lat_bias
        obs[2] += self.head_bias
        if self.noise_scale <= 0.0:
            return obs
        noise = self._rng.normal(0.0, 1.0, size=10).astype(np.float32)
        obs = obs + self.noise_scale * NOISE_SIGMAS * noise
        obs[0] = max(0.0, float(obs[0]))
        obs[6] = float(np.clip(obs[6], -1.0, 1.0))
        obs[7] = float(np.clip(obs[7], 0.0, 1.0))
        obs[8] = float(np.clip(obs[8], 0.0, 1.0))
        return obs

    def _observe(self, obs):
        if self.training_stats:
            self.norm.update(obs)
        return self.norm.transform(obs)

    def reset(self, **kwargs):
        obs, info = self.env.reset(**kwargs)
        seed = kwargs.get("seed", self._seed)
        self._rng = np.random.default_rng(int(seed) + 10_000)
        self._buf.clear()
        self._obs = self._noisy(obs)
        return self._observe(self._obs), info

    def step(self, residual):
        base = base_action(self._obs)
        action = base + ALPHA * np.asarray(residual, dtype=np.float32)
        action[0] = np.clip(action[0], 0.0, 1.0)
        action[1] = np.clip(action[1], 0.0, 1.0)
        action[2] = np.clip(action[2], -1.0, 1.0)
        self._buf.append(action.astype(np.float32))
        if len(self._buf) > self.delay:
            exec_action = self._buf.popleft()
        else:
            exec_action = action
        obs, reward, terminated, truncated, info = self.env.step(exec_action)
        self._obs = self._noisy(obs)
        return self._observe(self._obs), reward, terminated, truncated, info


def train_ppo(seed, dims):
    np.random.seed(seed)
    holder = {}

    def make_env():
        env = StressResidualWrapper(IVFCBellEnv(seed=seed), dims,
                                    seed=seed, training=True)
        holder["stats"] = env.norm
        return env

    vec = DummyVecEnv([make_env])
    model = PPO(
        "MlpPolicy", vec, verbose=0, seed=seed, device="cpu",
        n_steps=512, batch_size=256, n_epochs=10, gamma=0.98,
        gae_lambda=0.95, clip_range=0.2, ent_coef=0.01, learning_rate=3e-4,
    )
    model.learn(total_timesteps=50_000, progress_bar=False)
    return model, holder["stats"]


def eval_policy(model, stats, dims, noise, delay, lat_bias, head_bias,
                episodes=EVAL_EPISODES, seed0=EVAL_SEED0):
    rets, progresses = [], []
    arrivals = offroads = 0
    for ep in range(episodes):
        env = StressResidualWrapper(IVFCBellEnv(seed=seed0 + ep), dims,
                                    noise_scale=noise, delay=delay,
                                    lat_bias=lat_bias, head_bias=head_bias,
                                    seed=seed0 + ep, training=False,
                                    stats=stats)
        obs, _ = env.reset(seed=seed0 + ep)
        ret = 0.0
        done = False
        while not done:
            action, _ = model.predict(obs, deterministic=True)
            obs, reward, terminated, truncated, info = env.step(action)
            ret += reward
            done = bool(terminated or truncated)
        rets.append(ret)
        progresses.append(info["progress"])
        arrivals += int(info["arrival"])
        offroads += int(info["off_road"])
    return (float(np.mean(rets)), float(np.std(rets)), float(np.mean(progresses)),
            arrivals, offroads)


def main():
    t0 = time.time()
    seeds = [int(s) for s in os.environ.get("SEEDS", "0,1,2").split(",")]
    for seed in seeds:
        for variant, dims in VARIANTS.items():
            model, stats = train_ppo(seed, dims)
            print(f"SELECTIVE_NORM_STATS seed={seed} variant={variant} "
                  f"dims={dims} mean={np.round(stats.mean, 3).tolist()} "
                  f"var={np.round(stats.var, 4).tolist()}", flush=True)
            for cond, noise, delay, lat_bias, head_bias in CONDITIONS:
                r, rs, p, arr, off = eval_policy(model, stats, dims, noise, delay,
                                                 lat_bias, head_bias)
                print(f"SELECTIVE_NORM_RESULT seed={seed} variant={variant} "
                      f"cond={cond} reward={r:.1f} std={rs:.1f} progress={p:.1f} "
                      f"arrivals={arr} offroads={off}", flush=True)
        print(f"SELECTIVE_NORM_DONE seed={seed} wall_s={time.time()-t0:.1f}",
              flush=True)
    print(f"SELECTIVE_NORM_ALL_DONE wall_s={time.time()-t0:.1f}", flush=True)


if __name__ == "__main__":
    main()
