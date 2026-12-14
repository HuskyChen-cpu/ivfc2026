"""CPU smoke: residual PPO α=.15 with an executed-action jerk penalty.

Training reward:
    r' = r_env - jerk * ||a_exec_t - a_exec_{t-1}||_1
Evaluation uses the raw env (no penalty). Synthetic mock only.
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
from ivfc_mock_env import IVFCBellEnv  # noqa: E402


def base_action(obs, mode="strong"):
    if mode == "weak":
        return np.array([0.35, 0.0, 0.0], dtype=np.float32)
    speed, lateral, heading, target_speed = obs[0], obs[1], obs[2], obs[3]
    throttle = float(np.clip(0.45 + 0.25 * (target_speed - speed), 0.0, 1.0))
    steer = float(np.clip(-0.4 * lateral - 0.8 * heading, -1.0, 1.0))
    return np.array([throttle, 0.0, steer], dtype=np.float32)


class ResidualWrapper(gym.Wrapper):
    def __init__(self, env, alpha=0.15, base_mode="strong", jerk=0.0):
        super().__init__(env)
        self.alpha = float(alpha)
        self.base_mode = base_mode
        self.jerk = float(jerk)
        self.action_space = gym.spaces.Box(-1.0, 1.0, shape=(3,), dtype=np.float32)
        self._obs = None
        self._prev_exec = None

    def reset(self, **kwargs):
        obs, info = self.env.reset(**kwargs)
        self._obs = obs
        self._prev_exec = None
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
        exec_a = np.array([info["throttle"], info["brake"], info["steer"]],
                          dtype=np.float32)
        r = float(reward)
        if self._prev_exec is not None:
            r -= self.jerk * float(np.sum(np.abs(exec_a - self._prev_exec)))
        self._prev_exec = exec_a
        info["residual_action"] = rvec
        info["base_action"] = base
        info["exec_action"] = exec_a
        self._obs = obs
        return obs, r, terminated, truncated, info


def eval_base(episodes=10, base_mode="strong"):
    rets, progresses = [], []
    for ep in range(episodes):
        env = IVFCBellEnv(seed=123 + ep)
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


def eval_residual(model, episodes=10, alpha=0.15, base_mode="strong"):
    rets, progresses = [], []
    abs_l1, res_diff_l1, act_diff_l1 = [], [], []
    for ep in range(episodes):
        env = ResidualWrapper(IVFCBellEnv(seed=123 + ep), alpha=alpha,
                              base_mode=base_mode, jerk=0.0)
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
    jerk = float(os.environ.get("JERK", "0.05"))
    base_mode = os.environ.get("BASE_MODE", "strong")
    tag = os.environ.get("TAG", f"{base_mode}_a{alpha}_j{jerk}_s{seed}")
    vec = DummyVecEnv([lambda: ResidualWrapper(
        IVFCBellEnv(seed=seed), alpha=alpha, base_mode=base_mode, jerk=jerk)])
    model = PPO(
        "MlpPolicy", vec, verbose=0, seed=seed, device="cpu",
        n_steps=512, batch_size=256, n_epochs=10, gamma=0.98,
        gae_lambda=0.95, clip_range=0.2, ent_coef=0.01, learning_rate=3e-4,
    )
    model.learn(total_timesteps=50_000, progress_bar=False)
    (res_mean, res_std, res_progress,
     res_abs, res_diff, act_diff) = eval_residual(
        model, 10, alpha=alpha, base_mode=base_mode)
    base_mean, base_progress = eval_base(10, base_mode=base_mode)
    print(f"SMOKE_RESULT tag={tag} seed={seed} algo=PPO-residual-jerk "
          f"env=mock_ivfc alpha={alpha} jerk={jerk} base_mode={base_mode} "
          f"steps=50000 base_eval={base_mean:.1f} "
          f"residual_eval={res_mean:.1f}±{res_std:.1f} "
          f"base_progress={base_progress:.1f} residual_progress={res_progress:.1f} "
          f"res_abs_l1={res_abs:.3f} res_diff_l1={res_diff:.3f} "
          f"act_diff_l1={act_diff:.3f} wall_s={time.time()-t0:.1f}", flush=True)


if __name__ == "__main__":
    main()
