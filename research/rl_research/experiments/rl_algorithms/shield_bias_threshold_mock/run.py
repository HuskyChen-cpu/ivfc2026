"""CPU smoke: shield lateral thresholds under constant sensor bias.

Train clean residual PPO alpha=.15 (3 seeds), then evaluate the same policy with
several lateral thresholds under clean, lat +0.5, head +0.1, both.
Synthetic mock only; not CARLA.
"""
import os
import sys
import time
from pathlib import Path

import gymnasium as gym
import numpy as np
from stable_baselines3 import PPO
from stable_baselines3.common.vec_env import DummyVecEnv

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "mock_ivfc_env"))
from ivfc_mock_env import IVFCBellEnv  # noqa: E402

ALPHA = 0.15
CONDITIONS = [
    ("clean", 0.0, 0.0),
    ("lat_+0.5", 0.5, 0.0),
    ("head_+0.1", 0.0, 0.1),
    ("both", 0.5, 0.1),
]
EVAL_EPISODES = 20
EVAL_SEED0 = 123


def base_action(obs):
    speed, lateral, heading, target_speed = obs[0], obs[1], obs[2], obs[3]
    throttle = float(np.clip(0.45 + 0.25 * (target_speed - speed), 0.0, 1.0))
    steer = float(np.clip(-0.4 * lateral - 0.8 * heading, -1.0, 1.0))
    return np.array([throttle, 0.0, steer], dtype=np.float32)


class BiasResidualWrapper(gym.Wrapper):
    def __init__(self, env, lat_bias=0.0, head_bias=0.0, seed=0,
                 apply_residual=True):
        super().__init__(env)
        self.lat_bias = float(lat_bias)
        self.head_bias = float(head_bias)
        self.apply_residual = bool(apply_residual)
        self.action_space = gym.spaces.Box(-1.0, 1.0, shape=(3,), dtype=np.float32)
        self._obs = None
        self._seed = seed

    def _biased(self, obs):
        obs = np.asarray(obs, dtype=np.float32).copy()
        obs[1] += self.lat_bias
        obs[2] += self.head_bias
        return obs

    def reset(self, **kwargs):
        obs, info = self.env.reset(**kwargs)
        self._obs = self._biased(obs)
        return self._obs, info

    def step(self, residual):
        if self.apply_residual:
            base = base_action(self._obs)
            action = base + ALPHA * np.asarray(residual, dtype=np.float32)
        else:
            action = np.asarray(residual, dtype=np.float32).copy()
        action[0] = np.clip(action[0], 0.0, 1.0)
        action[1] = np.clip(action[1], 0.0, 1.0)
        action[2] = np.clip(action[2], -1.0, 1.0)
        obs, reward, terminated, truncated, info = self.env.step(action)
        self._obs = self._biased(obs)
        return self._obs, reward, terminated, truncated, info


def shield_action(action, obs, warn=1.2, hard=1.7):
    throttle, brake, steer = [float(v) for v in action]
    speed, lateral, heading, target_speed = obs[0], obs[1], obs[2], obs[3]
    reasons = []
    if speed > target_speed + 0.5:
        new_t = min(throttle, 0.25)
        new_b = max(brake, 0.05)
        if new_t != throttle or new_b != brake:
            reasons.append("speed")
        throttle, brake = new_t, new_b
    if abs(lateral) > warn:
        new_s = float(np.clip(steer - 0.4 * np.sign(lateral), -1.0, 1.0))
        new_t = min(throttle, 0.4)
        if new_s != steer or new_t != throttle:
            reasons.append("lateral")
        steer, throttle = new_s, new_t
    if abs(lateral) > hard:
        new_t, new_b = 0.0, 1.0
        new_s = float(np.clip(-0.8 * np.sign(lateral), -1.0, 1.0))
        if (new_t, new_b, new_s) != (throttle, brake, steer):
            reasons.append("hard")
        throttle, brake, steer = new_t, new_b, new_s
    pre_t, pre_b = throttle, brake
    if throttle >= brake:
        brake = 0.0
    else:
        throttle = 0.0
    if (throttle, brake) != (pre_t, pre_b):
        reasons.append("mutex")
    return np.array([throttle, brake, steer], dtype=np.float32), reasons


def train_ppo(seed):
    np.random.seed(seed)
    vec = DummyVecEnv([lambda: BiasResidualWrapper(IVFCBellEnv(seed=seed), seed=seed)])
    model = PPO(
        "MlpPolicy", vec, verbose=0, seed=seed, device="cpu",
        n_steps=512, batch_size=256, n_epochs=10, gamma=0.98,
        gae_lambda=0.95, clip_range=0.2, ent_coef=0.01, learning_rate=3e-4,
    )
    model.learn(total_timesteps=50_000, progress_bar=False)
    return model


def eval_policy(model, lat_bias, head_bias, thresholds,
                episodes=EVAL_EPISODES, seed0=EVAL_SEED0):
    rets, progresses = [], []
    arrivals = offroads = 0
    intervention_steps = total_steps = 0
    reason_counts = {"speed": 0, "lateral": 0, "hard": 0, "mutex": 0}
    for ep in range(episodes):
        env = BiasResidualWrapper(IVFCBellEnv(seed=seed0 + ep),
                                  lat_bias=lat_bias, head_bias=head_bias,
                                  seed=seed0 + ep, apply_residual=False)
        obs, _ = env.reset(seed=seed0 + ep)
        ret = 0.0
        done = False
        while not done:
            residual, _ = model.predict(obs, deterministic=True)
            base = base_action(obs)
            raw = base + ALPHA * np.asarray(residual, dtype=np.float32)
            raw[0] = np.clip(raw[0], 0.0, 1.0)
            raw[1] = np.clip(raw[1], 0.0, 1.0)
            raw[2] = np.clip(raw[2], -1.0, 1.0)
            if thresholds is not None:
                action, reasons = shield_action(raw, obs, *thresholds)
                if np.sum(np.abs(action - raw)) > 1e-6:
                    intervention_steps += 1
                for r in reasons:
                    reason_counts[r] += 1
            else:
                action = raw
            total_steps += 1
            obs, reward, terminated, truncated, info = env.step(action)
            ret += reward
            done = bool(terminated or truncated)
        rets.append(ret)
        progresses.append(info["progress"])
        arrivals += int(info["arrival"])
        offroads += int(info["off_road"])
    return (float(np.mean(rets)), float(np.std(rets)), float(np.mean(progresses)),
            arrivals, offroads, intervention_steps / max(total_steps, 1),
            reason_counts)


MODES = [
    ("off", None),
    ("standard", (1.2, 1.7)),
    ("mid", (0.8, 1.3)),
    ("tight", (0.5, 1.0)),
    ("very_tight", (0.3, 0.7)),
]


def main():
    t0 = time.time()
    seeds = [int(s) for s in os.environ.get("SEEDS", "0,1,2").split(",")]
    for seed in seeds:
        model = train_ppo(seed)
        for cond, lat_bias, head_bias in CONDITIONS:
            for mode, thresholds in MODES:
                r, rs, p, arr, off, rate, reasons = eval_policy(
                    model, lat_bias, head_bias, thresholds)
                print(f"SHIELD_THRESH_RESULT seed={seed} cond={cond} "
                      f"mode={mode} reward={r:.1f} std={rs:.1f} "
                      f"progress={p:.1f} arrivals={arr} offroads={off} "
                      f"intervention={rate:.3f} reasons={reasons}", flush=True)
        print(f"SHIELD_THRESH_DONE seed={seed} wall_s={time.time()-t0:.1f}",
              flush=True)
    print(f"SHIELD_THRESH_ALL_DONE wall_s={time.time()-t0:.1f}", flush=True)


if __name__ == "__main__":
    main()
