"""CPU smoke: Lagrangian PPO on the mock IVFC env.

The "safety cost" is speeding > 8 m/s (mock env info["cost"]). Three variants:
  baseline : reward only
  fixed    : reward - 1.0 * cost
  adaptive : reward - lambda * cost, lambda updated by a Lagrangian callback

This is a toy experiment to verify the cost/reward/lambda plumbing, NOT a
benchmark of constrained RL.
"""
import os, sys, time
from pathlib import Path
import numpy as np
import gymnasium as gym
from stable_baselines3 import PPO
from stable_baselines3.common.callbacks import BaseCallback
from stable_baselines3.common.vec_env import DummyVecEnv

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "mock_ivfc_env"))
from ivfc_mock_env import IVFCBellEnv  # noqa: E402


class CostPenaltyWrapper(gym.Wrapper):
    def __init__(self, env, lambda_=0.0):
        super().__init__(env)
        self.lambda_ = float(lambda_)

    def set_lambda(self, value):
        self.lambda_ = float(value)

    def step(self, action):
        obs, reward, terminated, truncated, info = self.env.step(action)
        cost = float(info.get("cost", 0.0))
        info = dict(info)
        info["raw_reward"] = float(reward)
        info["cost"] = cost
        info["lambda"] = self.lambda_
        return obs, float(reward - self.lambda_ * cost), terminated, truncated, info


class LagrangianCallback(BaseCallback):
    def __init__(self, eta=0.05, budget=0.05, verbose=0):
        super().__init__(verbose)
        self.eta = float(eta)
        self.budget = float(budget)
        self.lambda_ = 0.0
        self._cost_sum = 0.0
        self._n = 0
        self.history = []

    def _on_step(self):
        for info in self.locals.get("infos", []):
            self._cost_sum += float(info.get("cost", 0.0))
            self._n += 1
        return True

    def _on_rollout_end(self):
        if self._n == 0:
            return
        mean_cost = self._cost_sum / self._n
        self.lambda_ = max(0.0, self.lambda_ + self.eta * (mean_cost - self.budget))
        self.training_env.env_method("set_lambda", self.lambda_)
        self.history.append((int(self.num_timesteps), mean_cost, self.lambda_))
        self.logger.record("train/mean_cost", mean_cost)
        self.logger.record("train/lambda", self.lambda_)
        self._cost_sum = 0.0
        self._n = 0


def make_env(lambda_=0.0):
    return CostPenaltyWrapper(IVFCBellEnv(seed=0), lambda_=lambda_)


def evaluate(model, episodes=5):
    env = IVFCBellEnv(seed=123)
    rewards, costs, speeds, progresses = [], [], [], []
    for ep in range(episodes):
        obs, _ = env.reset(seed=123 + ep)
        done = False
        ep_r = 0.0
        ep_c = 0.0
        n = 0
        while not done:
            action, _ = model.predict(obs, deterministic=True)
            obs, r, term, trunc, info = env.step(action)
            ep_r += r
            ep_c += info.get("cost", 0.0)
            speeds.append(info["speed"])
            progresses.append(info["progress"])
            n += 1
            done = term or trunc
        rewards.append(ep_r)
        costs.append(ep_c / max(n, 1))
    return float(np.mean(rewards)), float(np.mean(costs)), float(np.mean(speeds)), float(np.mean(progresses))


def train(mode, total_steps=None, seed=0):
    if total_steps is None:
        total_steps = int(os.environ.get("TOTAL_STEPS", "20000"))
    t0 = time.time()
    lam = 0.0 if mode != "fixed" else 1.0
    vec = DummyVecEnv([lambda: make_env(lam), lambda: make_env(lam)])
    model = PPO(
        "MlpPolicy", vec, verbose=0, seed=seed, device="cpu",
        n_steps=256, batch_size=256, n_epochs=5, gamma=0.98,
        learning_rate=3e-4, ent_coef=0.01, clip_range=0.2,
    )
    callback = LagrangianCallback(eta=0.05, budget=0.05) if mode == "adaptive" else None
    model.learn(total_timesteps=total_steps, callback=callback, progress_bar=False)
    eval_r, eval_c, eval_speed, eval_prog = evaluate(model)
    lam_final = callback.lambda_ if callback else lam
    print(f"SMOKE_RESULT mode={mode} steps={total_steps} eval_reward={eval_r:.1f} "
          f"eval_cost_per_step={eval_c:.3f} eval_speed={eval_speed:.2f} "
          f"eval_progress={eval_prog:.1f} lambda={lam_final:.3f} wall_s={time.time()-t0:.1f}",
          flush=True)
    return dict(mode=mode, reward=eval_r, cost=eval_c, speed=eval_speed,
                progress=eval_prog, lam=lam_final, wall=time.time() - t0)


if __name__ == "__main__":
    results = []
    for mode in ["baseline", "fixed", "adaptive"]:
        results.append(train(mode))
    print("SUMMARY", results, flush=True)
