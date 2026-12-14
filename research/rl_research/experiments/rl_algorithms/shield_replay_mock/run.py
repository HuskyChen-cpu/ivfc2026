"""CPU smoke: rule-based shield replay on a strong residual PPO policy.

Train residual PPO α=.15 once (no shield), then evaluate the same policy with
shield off/on over fixed episodes. Shield is a simple speed/lateral rule layer;
env rate limits remain active. Synthetic mock only.
"""
import sys
import time
from pathlib import Path

import gymnasium as gym
import numpy as np
from stable_baselines3 import PPO
from stable_baselines3.common.vec_env import DummyVecEnv

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "mock_ivfc_env"))
from ivfc_mock_env import IVFCBellEnv  # noqa: E402

ALPHA = 0.15


def base_action(obs):
    speed, lateral, heading, target_speed = obs[0], obs[1], obs[2], obs[3]
    throttle = float(np.clip(0.45 + 0.25 * (target_speed - speed), 0.0, 1.0))
    steer = float(np.clip(-0.4 * lateral - 0.8 * heading, -1.0, 1.0))
    return np.array([throttle, 0.0, steer], dtype=np.float32)


class ResidualWrapper(gym.Wrapper):
    def __init__(self, env, alpha=ALPHA):
        super().__init__(env)
        self.alpha = alpha
        self.action_space = gym.spaces.Box(-1.0, 1.0, shape=(3,), dtype=np.float32)
        self._obs = None

    def reset(self, **kwargs):
        obs, info = self.env.reset(**kwargs)
        self._obs = obs
        return obs, info

    def step(self, residual):
        base = base_action(self._obs)
        rvec = np.asarray(residual, dtype=np.float32)
        action = base + self.alpha * rvec
        action[0] = np.clip(action[0], 0.0, 1.0)
        action[1] = np.clip(action[1], 0.0, 1.0)
        action[2] = np.clip(action[2], -1.0, 1.0)
        obs, reward, terminated, truncated, info = self.env.step(action)
        self._obs = obs
        return obs, reward, terminated, truncated, info


def raw_policy_action(model, obs):
    residual, _ = model.predict(obs, deterministic=True)
    base = base_action(obs)
    action = base + ALPHA * np.asarray(residual, dtype=np.float32)
    action[0] = np.clip(action[0], 0.0, 1.0)
    action[1] = np.clip(action[1], 0.0, 1.0)
    action[2] = np.clip(action[2], -1.0, 1.0)
    return action


def shield_action(action, obs):
    """Speed/lateral rule shield. Returns (action, reasons)."""
    throttle, brake, steer = [float(v) for v in action]
    speed, lateral, heading, target_speed = obs[0], obs[1], obs[2], obs[3]
    reasons = []
    if speed > target_speed + 0.5:
        new_t = min(throttle, 0.25)
        new_b = max(brake, 0.05)
        if new_t != throttle or new_b != brake:
            reasons.append("speed")
        throttle, brake = new_t, new_b
    if abs(lateral) > 1.2:
        new_s = float(np.clip(steer - 0.4 * np.sign(lateral), -1.0, 1.0))
        new_t = min(throttle, 0.4)
        if new_s != steer or new_t != throttle:
            reasons.append("lateral")
        steer, throttle = new_s, new_t
    if abs(lateral) > 1.7:
        new_t, new_b = 0.0, 1.0
        new_s = float(np.clip(-0.8 * np.sign(lateral), -1.0, 1.0))
        if (new_t, new_b, new_s) != (throttle, brake, steer):
            reasons.append("hard")
        throttle, brake, steer = new_t, new_b, new_s
    # Keep throttle/brake mutually exclusive, as the env would.
    pre_t, pre_b = throttle, brake
    if throttle >= brake:
        brake = 0.0
    else:
        throttle = 0.0
    if (throttle, brake) != (pre_t, pre_b):
        reasons.append("mutex")
    return np.array([throttle, brake, steer], dtype=np.float32), reasons


def eval_policy(model, use_shield, episodes=20, seed0=123):
    rets, progresses = [], []
    arrivals, offroads = 0, 0
    intervention_steps, total_steps = 0, 0
    action_deltas = []
    reason_counts = {"speed": 0, "lateral": 0, "hard": 0, "mutex": 0}
    for ep in range(episodes):
        env = IVFCBellEnv(seed=seed0 + ep)
        obs, _ = env.reset(seed=seed0 + ep)
        done = False
        ret = 0.0
        while not done:
            raw = raw_policy_action(model, obs)
            if use_shield:
                shielded, reasons = shield_action(raw, obs)
                delta = float(np.sum(np.abs(shielded - raw)))
                if delta > 1e-6:
                    intervention_steps += 1
                    action_deltas.append(delta)
                for r in reasons:
                    reason_counts[r] += 1
            else:
                shielded = raw
            total_steps += 1
            obs, r, term, trunc, info = env.step(shielded)
            ret += r
            done = term or trunc
        rets.append(ret)
        progresses.append(info["progress"])
        arrivals += int(info["arrival"])
        offroads += int(info["off_road"])
    return (float(np.mean(rets)), float(np.mean(progresses)),
            arrivals, offroads, intervention_steps / max(total_steps, 1),
            float(np.mean(action_deltas)) if action_deltas else 0.0,
            reason_counts)


def main():
    t0 = time.time()
    np.random.seed(0)
    vec = DummyVecEnv([lambda: ResidualWrapper(IVFCBellEnv(seed=0))])
    model = PPO(
        "MlpPolicy", vec, verbose=0, seed=0, device="cpu",
        n_steps=512, batch_size=256, n_epochs=10, gamma=0.98,
        gae_lambda=0.95, clip_range=0.2, ent_coef=0.01, learning_rate=3e-4,
    )
    model.learn(total_timesteps=50_000, progress_bar=False)
    off = eval_policy(model, use_shield=False)
    on = eval_policy(model, use_shield=True)
    print(f"SHIELD_RESULT off_reward={off[0]:.1f} off_progress={off[1]:.1f} "
          f"off_arrivals={off[2]} off_offroads={off[3]} "
          f"on_reward={on[0]:.1f} on_progress={on[1]:.1f} "
          f"on_arrivals={on[2]} on_offroads={on[3]} "
          f"intervention_rate={on[4]:.3f} mean_abs_delta={on[5]:.3f} "
          f"reasons={on[6]} wall_s={time.time()-t0:.1f}", flush=True)


if __name__ == "__main__":
    main()
