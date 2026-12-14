"""CPU smoke: residual PPO α=.15 with tighter hard action rate limits.

The env already applies rate limits; this smoke tightens them at the env level
(steer/throttle) and trains/evaluates under the same limits.
Synthetic mock only.
"""
import os
import sys
import time
from pathlib import Path

import gymnasium as gym
import numpy as np
from stable_baselines3 import PPO
from stable_baselines3.common.vec_env import DummyVecEnv

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "mock_ivfc_env"))
from ivfc_mock_env import IVFCBellEnv, IVFCConfig  # noqa: E402


def base_action(obs, mode="strong"):
    if mode == "weak":
        return np.array([0.35, 0.0, 0.0], dtype=np.float32)
    speed, lateral, heading, target_speed = obs[0], obs[1], obs[2], obs[3]
    throttle = float(np.clip(0.45 + 0.25 * (target_speed - speed), 0.0, 1.0))
    steer = float(np.clip(-0.4 * lateral - 0.8 * heading, -1.0, 1.0))
    return np.array([throttle, 0.0, steer], dtype=np.float32)


def make_env(seed, steer_limit=0.2, throttle_limit=0.25):
    cfg = IVFCConfig()
    cfg.steer_rate_limit = float(steer_limit)
    cfg.throttle_rate_limit = float(throttle_limit)
    return IVFCBellEnv(config=cfg, seed=seed)


class ResidualWrapper(gym.Wrapper):
    def __init__(self, env, alpha=0.15, base_mode="strong"):
        super().__init__(env)
        self.alpha = float(alpha)
        self.base_mode = base_mode
        self.action_space = gym.spaces.Box(-1.0, 1.0, shape=(3,), dtype=np.float32)
        self._obs = None

    def reset(self, **kwargs):
        obs, info = self.env.reset(**kwargs)
        self._obs = obs
        return obs, info

    def step(self, residual):
        base = base_action(self._obs, self.base_mode)
        rvec = np.asarray(residual, dtype=np.float32)
        action = base + self.alpha * rvec
        action[0] = np.clip(action[0], 0.0, 1.0)
        action[1] = np.clip(action[1], 0.0, 1.0)
        action[2] = np.clip(action[2], -1.0, 1.0)
        obs, reward, terminated, truncated, info = self.env.step(action)
        info = dict(info)
        info["residual_action"] = rvec
        info["base_action"] = base
        info["exec_action"] = np.array(
            [info["throttle"], info["brake"], info["steer"]], dtype=np.float32)
        self._obs = obs
        return obs, reward, terminated, truncated, info


def eval_base(episodes=10, base_mode="strong", steer_limit=0.2, throttle_limit=0.25):
    rets, progresses = [], []
    for ep in range(episodes):
        env = make_env(123 + ep, steer_limit, throttle_limit)
        obs, _ = env.reset(seed=123 + ep)
        done = False
        ret = 0.0
        while not done:
            obs, r, term, trunc, info = env.step(base_action(obs, base_mode))
            ret += r
            done = term or trunc
        rets.append(ret)
        progresses.append(info["progress"])
    return float(np.mean(rets)), float(np.mean(progresses))


def eval_residual(model, episodes=10, alpha=0.15, base_mode="strong",
                  steer_limit=0.2, throttle_limit=0.25):
    rets, progresses = [], []
    abs_l1, res_diff_l1, act_diff_l1 = [], [], []
    for ep in range(episodes):
        env = ResidualWrapper(make_env(123 + ep, steer_limit, throttle_limit),
                              alpha=alpha, base_mode=base_mode)
        obs, _ = env.reset(seed=123 + ep)
        done = False
        ret = 0.0
        prev_res = None
        prev_exec = None
        abs_sum = 0.0
        diff_sum = 0.0
        diff_n = 0
        act_sum = 0.0
        act_n = 0
        steps = 0
        while not done:
            action, _ = model.predict(obs, deterministic=True)
            obs, r, term, trunc, info = env.step(action)
            res = info["residual_action"]
            exec_a = info["exec_action"]
            steps += 1
            abs_sum += float(np.sum(np.abs(res)))
            if prev_res is not None:
                diff_sum += float(np.sum(np.abs(res - prev_res)))
                diff_n += 1
            prev_res = res.copy()
            if prev_exec is not None:
                act_sum += float(np.sum(np.abs(exec_a - prev_exec)))
                act_n += 1
            prev_exec = exec_a.copy()
            ret += r
            done = term or trunc
        rets.append(ret)
        progresses.append(info["progress"])
        abs_l1.append(abs_sum / max(steps, 1))
        res_diff_l1.append(diff_sum / max(diff_n, 1))
        act_diff_l1.append(act_sum / max(act_n, 1))
    return (float(np.mean(rets)), float(np.std(rets)), float(np.mean(progresses)),
            float(np.mean(abs_l1)), float(np.mean(res_diff_l1)),
            float(np.mean(act_diff_l1)))


def main():
    t0 = time.time()
    seed = int(os.environ.get("SEED", "0"))
    np.random.seed(seed)
    alpha = float(os.environ.get("ALPHA", "0.15"))
    steer_limit = float(os.environ.get("STEER_LIMIT", "0.1"))
    throttle_limit = float(os.environ.get("THROTTLE_LIMIT", "0.15"))
    base_mode = os.environ.get("BASE_MODE", "strong")
    tag = os.environ.get("TAG", f"{base_mode}_a{alpha}_sl{steer_limit}_tl{throttle_limit}_s{seed}")
    vec = DummyVecEnv([lambda: ResidualWrapper(
        make_env(seed, steer_limit, throttle_limit), alpha=alpha, base_mode=base_mode)])
    model = PPO(
        "MlpPolicy", vec, verbose=0, seed=seed, device="cpu",
        n_steps=512, batch_size=256, n_epochs=10, gamma=0.98,
        gae_lambda=0.95, clip_range=0.2, ent_coef=0.01, learning_rate=3e-4,
    )
    model.learn(total_timesteps=50_000, progress_bar=False)
    (res_mean, res_std, res_progress,
     res_abs, res_diff, act_diff) = eval_residual(
        model, 10, alpha=alpha, base_mode=base_mode,
        steer_limit=steer_limit, throttle_limit=throttle_limit)
    base_mean, base_progress = eval_base(
        10, base_mode=base_mode, steer_limit=steer_limit,
        throttle_limit=throttle_limit)
    print(f"SMOKE_RESULT tag={tag} seed={seed} algo=PPO-residual-ratelimit "
          f"env=mock_ivfc alpha={alpha} steer_limit={steer_limit} "
          f"throttle_limit={throttle_limit} base_mode={base_mode} steps=50000 "
          f"base_eval={base_mean:.1f} residual_eval={res_mean:.1f}±{res_std:.1f} "
          f"base_progress={base_progress:.1f} residual_progress={res_progress:.1f} "
          f"res_abs_l1={res_abs:.3f} res_diff_l1={res_diff:.3f} "
          f"act_diff_l1={act_diff:.3f} wall_s={time.time()-t0:.1f}", flush=True)


if __name__ == "__main__":
    main()
