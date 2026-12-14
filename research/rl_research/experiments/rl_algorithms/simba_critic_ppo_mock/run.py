"""CPU smoke: SimBa-style critic trunk for residual PPO on mock IVFC.

Only the critic trunk is replaced (LayerNorm + residual blocks + post-LayerNorm);
actor stays SB3 default. Evaluate clean / noise 2.0 / delay 3.
Synthetic mock only; not CARLA.
"""
import os
import sys
import time
from collections import deque
from pathlib import Path

import gymnasium as gym
import numpy as np
import torch
import torch.nn as nn
from stable_baselines3 import PPO
from stable_baselines3.common.policies import ActorCriticPolicy
from stable_baselines3.common.vec_env import DummyVecEnv

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "mock_ivfc_env"))
from ivfc_mock_env import IVFCBellEnv  # noqa: E402

ALPHA = 0.15
NOISE_SIGMAS = np.array([0.3, 0.15, 0.03, 0.0, 0.0, 0.0, 0.05, 0.05, 0.05, 0.0],
                        dtype=np.float32)
EVAL_CONDITIONS = [("clean", 0.0, 0), ("noise_2.0", 2.0, 0), ("delay_3", 0.0, 3)]
EVAL_EPISODES = 20
EVAL_SEED0 = 123


def base_action(obs):
    speed, lateral, heading, target_speed = obs[0], obs[1], obs[2], obs[3]
    throttle = float(np.clip(0.45 + 0.25 * (target_speed - speed), 0.0, 1.0))
    steer = float(np.clip(-0.4 * lateral - 0.8 * heading, -1.0, 1.0))
    return np.array([throttle, 0.0, steer], dtype=np.float32)


class ResidualWrapper(gym.Wrapper):
    def __init__(self, env, noise_scale=0.0, delay=0, seed=0):
        super().__init__(env)
        self.noise_scale = float(noise_scale)
        self.delay = int(delay)
        self.action_space = gym.spaces.Box(-1.0, 1.0, shape=(3,), dtype=np.float32)
        self._obs = None
        self._buf = deque()
        self._rng = np.random.default_rng(seed + 10_000)
        self._seed = seed

    def _noisy(self, obs):
        obs = np.asarray(obs, dtype=np.float32).copy()
        if self.noise_scale <= 0.0:
            return obs
        noise = self._rng.normal(0.0, 1.0, size=10).astype(np.float32)
        obs = obs + self.noise_scale * NOISE_SIGMAS * noise
        obs[0] = max(0.0, float(obs[0]))
        obs[6] = float(np.clip(obs[6], -1.0, 1.0))
        obs[7] = float(np.clip(obs[7], 0.0, 1.0))
        obs[8] = float(np.clip(obs[8], 0.0, 1.0))
        return obs

    def reset(self, **kwargs):
        obs, info = self.env.reset(**kwargs)
        seed = kwargs.get("seed", self._seed)
        self._rng = np.random.default_rng(int(seed) + 10_000)
        self._buf.clear()
        self._obs = self._noisy(obs)
        return self._obs, info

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
        return self._obs, reward, terminated, truncated, info


class SimbaBlock(nn.Module):
    def __init__(self, hidden):
        super().__init__()
        self.norm = nn.LayerNorm(hidden)
        self.mlp = nn.Sequential(
            nn.Linear(hidden, 4 * hidden), nn.ReLU(),
            nn.Linear(4 * hidden, hidden),
        )

    def forward(self, x):
        return x + self.mlp(self.norm(x))


class SimbaTrunk(nn.Module):
    def __init__(self, in_dim, out_dim, hidden=128, blocks=2):
        super().__init__()
        self.in_norm = nn.LayerNorm(in_dim)
        self.in_proj = nn.Linear(in_dim, hidden)
        self.blocks = nn.ModuleList([SimbaBlock(hidden) for _ in range(blocks)])
        self.out_norm = nn.LayerNorm(hidden)
        self.out = nn.Linear(hidden, out_dim)

    def forward(self, x):
        x = self.in_norm(x)
        x = self.in_proj(x)
        for block in self.blocks:
            x = block(x)
        return self.out(self.out_norm(x))


class SimbaCriticPolicy(ActorCriticPolicy):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.mlp_extractor.value_net = SimbaTrunk(
            self.features_dim, self.mlp_extractor.latent_dim_vf,
            hidden=128, blocks=2,
        ).to(self.device)


def train_ppo(seed):
    np.random.seed(seed)
    torch.manual_seed(seed)
    vec = DummyVecEnv([lambda: ResidualWrapper(IVFCBellEnv(seed=seed), seed=seed)])
    model = PPO(
        SimbaCriticPolicy, vec, verbose=0, seed=seed, device="cpu",
        n_steps=512, batch_size=256, n_epochs=10, gamma=0.98,
        gae_lambda=0.95, clip_range=0.2, ent_coef=0.01, learning_rate=3e-4,
        policy_kwargs={"net_arch": {"pi": [64, 64], "vf": [64, 64]}},
    )
    model.learn(total_timesteps=50_000, progress_bar=False)
    return model


def eval_policy(model, noise, delay, episodes=EVAL_EPISODES, seed0=EVAL_SEED0):
    rets, progresses = [], []
    arrivals = offroads = 0
    for ep in range(episodes):
        env = ResidualWrapper(IVFCBellEnv(seed=seed0 + ep),
                              noise_scale=noise, delay=delay, seed=seed0 + ep)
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
        model = train_ppo(seed)
        for cond, noise, delay in EVAL_CONDITIONS:
            r, rs, p, arr, off = eval_policy(model, noise, delay)
            print(f"SIMBA_CRITIC_RESULT seed={seed} cond={cond} reward={r:.1f} "
                  f"std={rs:.1f} progress={p:.1f} arrivals={arr} "
                  f"offroads={off}", flush=True)
        print(f"SIMBA_CRITIC_DONE seed={seed} wall_s={time.time()-t0:.1f}",
              flush=True)
    print(f"SIMBA_CRITIC_ALL_DONE wall_s={time.time()-t0:.1f}", flush=True)


if __name__ == "__main__":
    main()
