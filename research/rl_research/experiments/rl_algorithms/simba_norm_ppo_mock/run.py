"""CPU smoke: combined SimBa critic + orthogonal init + VecNormalize (RSNorm).

Round 85 (SimBa critic only) and Round 86 (VecNormalize only) were both
negative/partial. This run combines the components as suggested by the survey:
  - SimBa-style critic trunk (LayerNorm + residual blocks + post-LayerNorm)
  - orthogonal initialization for the SimBa trunk
  - VecNormalize(norm_obs=True) outside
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
import torch
import torch.nn as nn
from stable_baselines3 import PPO
from stable_baselines3.common.policies import ActorCriticPolicy
from stable_baselines3.common.vec_env import DummyVecEnv, VecNormalize

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "mock_ivfc_env"))
from ivfc_mock_env import IVFCBellEnv  # noqa: E402

ALPHA = 0.15
NOISE_SIGMAS = np.array([0.3, 0.15, 0.03, 0.0, 0.0, 0.0, 0.05, 0.05, 0.05, 0.0],
                        dtype=np.float32)
CONDITIONS = [
    ("clean", 0.0, 0, 0.0, 0.0),
    ("noise_2.0", 2.0, 0, 0.0, 0.0),
    ("delay_3", 0.0, 3, 0.0, 0.0),
    ("lat_+0.5", 0.0, 0, 0.5, 0.0),
    ("head_+0.1", 0.0, 0, 0.0, 0.1),
]
EVAL_EPISODES = 20
EVAL_SEED0 = 123
USE_ORTHO = os.environ.get("ORTHO", "1") == "1"
TRUNK = os.environ.get("TRUNK", "current")
ZERO_INIT = os.environ.get("ZERO_INIT", "0") == "1"


def base_action(obs):
    speed, lateral, heading, target_speed = obs[0], obs[1], obs[2], obs[3]
    throttle = float(np.clip(0.45 + 0.25 * (target_speed - speed), 0.0, 1.0))
    steer = float(np.clip(-0.4 * lateral - 0.8 * heading, -1.0, 1.0))
    return np.array([throttle, 0.0, steer], dtype=np.float32)


class StressResidualWrapper(gym.Wrapper):
    def __init__(self, env, noise_scale=0.0, delay=0, lat_bias=0.0,
                 head_bias=0.0, seed=0):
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


def ortho_init(module, gain=1.0):
    for m in module.modules():
        if isinstance(m, nn.Linear):
            nn.init.orthogonal_(m.weight, gain=gain)
            if m.bias is not None:
                nn.init.zeros_(m.bias)


class SimbaBlock(nn.Module):
    def __init__(self, hidden):
        super().__init__()
        self.norm = nn.LayerNorm(hidden)
        self.mlp = nn.Sequential(
            nn.Linear(hidden, 4 * hidden), nn.ReLU(),
            nn.Linear(4 * hidden, hidden),
        )
        if USE_ORTHO:
            ortho_init(self.mlp, gain=np.sqrt(2))
        if ZERO_INIT:
            nn.init.zeros_(self.mlp[2].weight)
            nn.init.zeros_(self.mlp[2].bias)

    def forward(self, x):
        return x + self.mlp(self.norm(x))


class SimbaTrunk(nn.Module):
    def __init__(self, in_dim, out_dim, hidden=128, blocks=2):
        super().__init__()
        self.in_norm = nn.LayerNorm(in_dim) if TRUNK == "current" else nn.Identity()
        self.in_proj = nn.Linear(in_dim, hidden)
        self.post_proj_norm = (nn.Identity() if TRUNK == "current"
                              else nn.LayerNorm(hidden))
        self.blocks = nn.ModuleList([SimbaBlock(hidden) for _ in range(blocks)])
        self.out_norm = nn.LayerNorm(hidden)
        self.out = nn.Linear(hidden, out_dim)
        if USE_ORTHO:
            ortho_init(self.in_proj, gain=np.sqrt(2))
            ortho_init(self.out, gain=1.0)

    def forward(self, x):
        x = self.in_norm(x)
        x = self.in_proj(x)
        x = self.post_proj_norm(x)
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
    vec = DummyVecEnv([lambda: StressResidualWrapper(
        IVFCBellEnv(seed=seed), seed=seed)])
    vec = VecNormalize(vec, norm_obs=True, norm_reward=False, clip_obs=10.0)
    model = PPO(
        SimbaCriticPolicy, vec, verbose=0, seed=seed, device="cpu",
        n_steps=512, batch_size=256, n_epochs=10, gamma=0.98,
        gae_lambda=0.95, clip_range=0.2, ent_coef=0.01, learning_rate=3e-4,
        policy_kwargs={"net_arch": {"pi": [64, 64], "vf": [64, 64]}},
    )
    model.learn(total_timesteps=50_000, progress_bar=False)
    return model, vec.obs_rms


def normalize(obs, rms):
    return np.clip((obs - rms.mean) / np.sqrt(rms.var + 1e-8),
                   -10.0, 10.0).astype(np.float32)


def eval_policy(model, rms, noise, delay, lat_bias, head_bias,
                episodes=EVAL_EPISODES, seed0=EVAL_SEED0):
    rets, progresses = [], []
    arrivals = offroads = 0
    for ep in range(episodes):
        env = StressResidualWrapper(IVFCBellEnv(seed=seed0 + ep),
                                    noise_scale=noise, delay=delay,
                                    lat_bias=lat_bias, head_bias=head_bias,
                                    seed=seed0 + ep)
        obs, _ = env.reset(seed=seed0 + ep)
        ret = 0.0
        done = False
        while not done:
            action, _ = model.predict(normalize(obs, rms), deterministic=True)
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
        model, rms = train_ppo(seed)
        for cond, noise, delay, lat_bias, head_bias in CONDITIONS:
            r, rs, p, arr, off = eval_policy(model, rms, noise, delay,
                                             lat_bias, head_bias)
            print(f"SIMBA_NORM_RESULT seed={seed} cond={cond} reward={r:.1f} "
                  f"std={rs:.1f} progress={p:.1f} arrivals={arr} "
                  f"offroads={off}", flush=True)
        print(f"SIMBA_NORM_DONE seed={seed} wall_s={time.time()-t0:.1f}",
              flush=True)
    print(f"SIMBA_NORM_ALL_DONE wall_s={time.time()-t0:.1f}", flush=True)


if __name__ == "__main__":
    main()
