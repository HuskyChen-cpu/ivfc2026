"""CPU smoke: one-step CBF-style steer filter under constant sensor bias.

Train clean residual PPO alpha=.15 (3 seeds). Evaluate no shield / rule shield /
CBF filter with biased obs / CBF filter with oracle-debiased obs.
CBF predicts lateral_next from the known mock dynamics and projects steer.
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
DT = 0.1
HALF = float(os.environ.get("HALF", "1.5"))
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


def rule_shield(action, obs):
    throttle, brake, steer = [float(v) for v in action]
    speed, lateral, heading, target_speed = obs[0], obs[1], obs[2], obs[3]
    reasons = []
    if speed > target_speed + 0.5:
        throttle, brake = min(throttle, 0.25), max(brake, 0.05)
        reasons.append("speed")
    if abs(lateral) > 1.2:
        steer = float(np.clip(steer - 0.4 * np.sign(lateral), -1.0, 1.0))
        throttle = min(throttle, 0.4)
        reasons.append("lateral")
    if abs(lateral) > 1.7:
        throttle, brake = 0.0, 1.0
        steer = float(np.clip(-0.8 * np.sign(lateral), -1.0, 1.0))
        reasons.append("hard")
    if throttle >= brake:
        brake = 0.0
    else:
        throttle = 0.0
    return np.array([throttle, brake, steer], dtype=np.float32), reasons


def cbf_filter(action, obs, half=HALF):
    """One-step lateral barrier: choose closest steer keeping |lateral_next|<=half."""
    out = np.asarray(action, dtype=np.float32).copy()
    speed, lateral, heading = float(obs[0]), float(obs[1]), float(obs[2])
    steer = float(out[2])
    cands = np.linspace(-1.0, 1.0, 201, dtype=np.float32)
    head_next = np.clip(heading + 0.6 * cands * DT, -0.8, 0.8)
    lat_next = lateral + speed * np.sin(head_next) * DT
    safe = np.abs(lat_next) <= half
    if abs(lateral + speed * np.sin(np.clip(heading + 0.6 * steer * DT, -0.8, 0.8)) * DT) <= half:
        return out, []
    if safe.any():
        safe_cands = cands[safe]
        best = float(safe_cands[np.argmin(np.abs(safe_cands - steer))])
        out[2] = best
        return out, ["cbf"]
    # no safe steer: brake and steer away from current lateral
    out[0], out[1] = 0.0, 1.0
    out[2] = float(np.clip(-np.sign(lateral), -1.0, 1.0))
    return out, ["cbf_brake"]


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


def eval_policy(model, lat_bias, head_bias, mode,
                episodes=EVAL_EPISODES, seed0=EVAL_SEED0):
    rets, progresses = [], []
    arrivals = offroads = 0
    interventions = total_steps = 0
    reasons = {"rule": 0, "cbf": 0, "cbf_brake": 0}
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
            if mode == "none":
                action = raw
            elif mode == "rule":
                action, rs = rule_shield(raw, obs)
                if rs:
                    reasons["rule"] += 1
                    interventions += 1
            elif mode == "cbf_biased":
                action, rs = cbf_filter(raw, obs)
                if rs:
                    reasons[rs[0]] += 1
                    interventions += 1
            elif mode == "cbf_oracle":
                debiased = obs.copy()
                debiased[1] -= lat_bias
                debiased[2] -= head_bias
                action, rs = cbf_filter(raw, debiased)
                if rs:
                    reasons[rs[0]] += 1
                    interventions += 1
            else:
                raise ValueError(mode)
            total_steps += 1
            obs, reward, terminated, truncated, info = env.step(action)
            ret += reward
            done = bool(terminated or truncated)
        rets.append(ret)
        progresses.append(info["progress"])
        arrivals += int(info["arrival"])
        offroads += int(info["off_road"])
    return (float(np.mean(rets)), float(np.std(rets)), float(np.mean(progresses)),
            arrivals, offroads, interventions / max(total_steps, 1), reasons)


def main():
    t0 = time.time()
    seeds = [int(s) for s in os.environ.get("SEEDS", "0,1,2").split(",")]
    modes = ["none", "rule", "cbf_biased", "cbf_oracle"]
    for seed in seeds:
        model = train_ppo(seed)
        for cond, lat_bias, head_bias in CONDITIONS:
            for mode in modes:
                r, rs, p, arr, off, rate, reasons = eval_policy(
                    model, lat_bias, head_bias, mode)
                print(f"CBF_RESULT seed={seed} cond={cond} mode={mode} "
                      f"reward={r:.1f} std={rs:.1f} progress={p:.1f} "
                      f"arrivals={arr} offroads={off} intervention={rate:.3f} "
                      f"reasons={reasons}", flush=True)
        print(f"CBF_DONE seed={seed} wall_s={time.time()-t0:.1f}", flush=True)
    print(f"CBF_ALL_DONE wall_s={time.time()-t0:.1f}", flush=True)


if __name__ == "__main__":
    main()
