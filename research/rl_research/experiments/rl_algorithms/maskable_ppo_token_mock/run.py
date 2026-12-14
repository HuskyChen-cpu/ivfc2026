"""CPU smoke: MaskablePPO on a discrete decision-token mock env.

The underlying env is the IVFC mock (3-D control). This wrapper exposes 5
decision tokens with action masks:
  0 accelerate, 1 constant, 2 left, 3 right, 4 stop
Masks are toy constraints (e.g. no accelerate near max speed). Smoke only.
"""
import sys
import time
from pathlib import Path

import gymnasium as gym
import numpy as np
from sb3_contrib import MaskablePPO
from sb3_contrib.common.wrappers import ActionMasker

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "mock_ivfc_env"))
from ivfc_mock_env import IVFCBellEnv  # noqa: E402

TOKEN_NAMES = ["accelerate", "constant", "left", "right", "stop"]
CONTROL = {
    0: np.array([0.85, 0.0, 0.0], dtype=np.float32),
    1: np.array([0.45, 0.0, 0.0], dtype=np.float32),
    2: np.array([0.40, 0.0, 0.6], dtype=np.float32),
    3: np.array([0.40, 0.0, -0.6], dtype=np.float32),
    4: np.array([0.0, 1.0, 0.0], dtype=np.float32),
}


class TokenEnv(gym.ActionWrapper):
    def __init__(self, env):
        super().__init__(env)
        self.action_space = gym.spaces.Discrete(5)
        self._obs = None

    def reset(self, **kwargs):
        obs, info = self.env.reset(**kwargs)
        self._obs = obs
        return obs, info

    def action_masks(self):
        speed, lateral = float(self._obs[0]), float(self._obs[1])
        return np.array([
            speed < 10.5,   # accelerate
            True,           # constant
            lateral < 1.5,  # left
            lateral > -1.5, # right
            speed > 0.5,    # stop
        ], dtype=bool)

    def step(self, token):
        obs, reward, terminated, truncated, info = self.env.step(CONTROL[int(token)])
        self._obs = obs
        info = dict(info)
        info["token"] = int(token)
        return obs, reward, terminated, truncated, info


def evaluate(model, episodes=10, seed=123):
    env = TokenEnv(IVFCBellEnv(seed=seed))
    rets, progs, invalid = [], [], 0
    counts = np.zeros(5, dtype=int)
    for ep in range(episodes):
        obs, _ = env.reset(seed=seed + ep)
        done = False
        ret = 0.0
        while not done:
            mask = env.action_masks()
            action, _ = model.predict(obs, action_masks=mask, deterministic=True)
            action = int(action)
            if not mask[action]:
                invalid += 1
            counts[action] += 1
            obs, r, term, trunc, info = env.step(action)
            ret += r
            done = term or trunc
        rets.append(ret)
        progs.append(info["progress"])
    return float(np.mean(rets)), float(np.mean(progs)), invalid, counts


def main():
    t0 = time.time()
    env = ActionMasker(TokenEnv(IVFCBellEnv(seed=0)), lambda e: e.action_masks())
    model = MaskablePPO(
        "MlpPolicy", env, verbose=0, seed=0, device="cpu",
        n_steps=512, batch_size=128, n_epochs=10, gamma=0.98,
        gae_lambda=0.95, clip_range=0.2, ent_coef=0.01, learning_rate=3e-4,
    )
    model.learn(total_timesteps=30_000, progress_bar=False)
    mean_r, mean_prog, invalid, counts = evaluate(model, 10)
    print(f"SMOKE_RESULT algo=MaskablePPO env=token_mock steps=30000 "
          f"eval_mean={mean_r:.1f} eval_progress={mean_prog:.1f} invalid_actions={invalid} "
          f"counts={counts.tolist()} wall_s={time.time()-t0:.1f}", flush=True)


if __name__ == "__main__":
    main()
