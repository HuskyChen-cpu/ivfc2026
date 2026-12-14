"""CPU smoke: fixed-scale observation scaling for residual PPO.

Round 87 showed running normalization gains clean only when lateral/heading are
normalized, but that also amplifies constant bias. This run replaces running
stats with fixed divisors (no adaptation):
    fixed_all:        speed/6, lat/0.5, head/0.1, target/6, target_x/10,
                      prev_steer/0.2, progress/50
    fixed_speed_only: speed/6
    fixed_geom:       speed/6, lat/0.5, head/0.1
    fixed_nongeom:    speed/6, prev_steer/0.2, progress/50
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
    "fixed_all": {0: 6.0, 1: 0.5, 2: 0.1, 3: 6.0, 4: 10.0, 6: 0.2, 9: 50.0},
    "fixed_speed_only": {0: 6.0},
    "fixed_geom": {0: 6.0, 1: 0.5, 2: 0.1},
    "fixed_nongeom": {0: 6.0, 6: 0.2, 9: 50.0},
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


def base_action(obs):
    speed, lateral, heading, target_speed = obs[0], obs[1], obs[2], obs[3]
    throttle = float(np.clip(0.45 + 0.25 * (target_speed - speed), 0.0, 1.0))
    steer = float(np.clip(-0.4 * lateral - 0.8 * heading, -1.0, 1.0))
    return np.array([throttle, 0.0, steer], dtype=np.float32)


class FixedScale:
    def __init__(self, divisors):
        self.dims = np.asarray(sorted(divisors.keys()), dtype=np.int64)
        self.div = np.asarray([divisors[int(d)] for d in self.dims],
                              dtype=np.float32)

    def transform(self, obs):
        out = np.asarray(obs, dtype=np.float32).copy()
        out[self.dims] = out[self.dims] / self.div
        return out


class StressResidualWrapper(gym.Wrapper):
    def __init__(self, env, scaler, noise_scale=0.0, delay=0, lat_bias=0.0,
                 head_bias=0.0, seed=0):
        super().__init__(env)
        self.noise_scale = float(noise_scale)
        self.delay = int(delay)
        self.lat_bias = float(lat_bias)
        self.head_bias = float(head_bias)
        self.scaler = scaler
        self.action_space = gym.spaces.Box(-1.0, 1.0, shape=(3,), dtype=np.float32)
        self._obs = None
        self._buf = deque()
        self._rng = np.random.default_rng(seed + 10_000)
        self._seed = seed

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
        return self.scaler.transform(obs)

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


def train_ppo(seed, scaler):
    np.random.seed(seed)
    vec = DummyVecEnv([lambda: StressResidualWrapper(
        IVFCBellEnv(seed=seed), scaler, seed=seed)])
    model = PPO(
        "MlpPolicy", vec, verbose=0, seed=seed, device="cpu",
        n_steps=512, batch_size=256, n_epochs=10, gamma=0.98,
        gae_lambda=0.95, clip_range=0.2, ent_coef=0.01, learning_rate=3e-4,
    )
    model.learn(total_timesteps=50_000, progress_bar=False)
    return model


def eval_policy(model, scaler, noise, delay, lat_bias, head_bias,
                episodes=EVAL_EPISODES, seed0=EVAL_SEED0):
    rets, progresses = [], []
    arrivals = offroads = 0
    for ep in range(episodes):
        env = StressResidualWrapper(IVFCBellEnv(seed=seed0 + ep), scaler,
                                    noise_scale=noise, delay=delay,
                                    lat_bias=lat_bias, head_bias=head_bias,
                                    seed=seed0 + ep)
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
        for variant, divisors in VARIANTS.items():
            scaler = FixedScale(divisors)
            model = train_ppo(seed, scaler)
            for cond, noise, delay, lat_bias, head_bias in CONDITIONS:
                r, rs, p, arr, off = eval_policy(model, scaler, noise, delay,
                                                 lat_bias, head_bias)
                print(f"FIXED_SCALE_RESULT seed={seed} variant={variant} "
                      f"cond={cond} reward={r:.1f} std={rs:.1f} progress={p:.1f} "
                      f"arrivals={arr} offroads={off}", flush=True)
        print(f"FIXED_SCALE_DONE seed={seed} wall_s={time.time()-t0:.1f}",
              flush=True)
    print(f"FIXED_SCALE_ALL_DONE wall_s={time.time()-t0:.1f}", flush=True)


if __name__ == "__main__":
    main()
