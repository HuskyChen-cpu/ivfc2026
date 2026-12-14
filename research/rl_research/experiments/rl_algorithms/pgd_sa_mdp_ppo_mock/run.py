"""CPU smoke: PGD SA-MDP policy smoothness regularization for residual PPO.

Adds a KL penalty between pi(.|s) and pi(.|s+delta) for bounded observation
perturbations delta_lat in [-0.5, 0.5], delta_head in [-0.1, 0.1].
Train clean; evaluate clean / lat +0.5 / head +0.1 / both.
Synthetic mock only; not CARLA.
"""
import os
import sys
import time
from collections import deque
from pathlib import Path

import gymnasium as gym
import numpy as np
import torch as th
import torch.nn.functional as F
from stable_baselines3 import PPO
from stable_baselines3.common.utils import explained_variance
from stable_baselines3.common.vec_env import DummyVecEnv
from torch import nn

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
    def __init__(self, env, lat_bias=0.0, head_bias=0.0, seed=0):
        super().__init__(env)
        self.lat_bias = float(lat_bias)
        self.head_bias = float(head_bias)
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
        base = base_action(self._obs)
        action = base + ALPHA * np.asarray(residual, dtype=np.float32)
        action[0] = np.clip(action[0], 0.0, 1.0)
        action[1] = np.clip(action[1], 0.0, 1.0)
        action[2] = np.clip(action[2], -1.0, 1.0)
        obs, reward, terminated, truncated, info = self.env.step(action)
        self._obs = self._biased(obs)
        return self._obs, reward, terminated, truncated, info


class SAPPO(PPO):
    def __init__(self, *args, sa_beta=0.0, sa_lat=0.5, sa_head=0.1,
                 sa_steps=3, sa_alpha=0.05, **kwargs):
        super().__init__(*args, **kwargs)
        self.sa_beta = float(sa_beta)
        self.sa_lat = float(sa_lat)
        self.sa_head = float(sa_head)
        self.sa_steps = int(sa_steps)
        self.sa_alpha = float(sa_alpha)

    def train(self) -> None:
        self.policy.set_training_mode(True)
        self._update_learning_rate(self.policy.optimizer)
        clip_range = self.clip_range(self._current_progress_remaining)
        if self.clip_range_vf is not None:
            clip_range_vf = self.clip_range_vf(self._current_progress_remaining)

        entropy_losses, pg_losses, value_losses, clip_fractions = [], [], [], []
        sa_losses = []
        continue_training = True
        for epoch in range(self.n_epochs):
            approx_kl_divs = []
            for rollout_data in self.rollout_buffer.get(self.batch_size):
                actions = rollout_data.actions
                values, log_prob, entropy = self.policy.evaluate_actions(
                    rollout_data.observations, actions)
                values = values.flatten()
                advantages = rollout_data.advantages
                if self.normalize_advantage and len(advantages) > 1:
                    advantages = (advantages - advantages.mean()) / (advantages.std() + 1e-8)

                ratio = th.exp(log_prob - rollout_data.old_log_prob)
                policy_loss = -th.min(
                    advantages * ratio,
                    advantages * th.clamp(ratio, 1 - clip_range, 1 + clip_range),
                ).mean()
                pg_losses.append(policy_loss.item())
                clip_fraction = th.mean((th.abs(ratio - 1) > clip_range).float()).item()
                clip_fractions.append(clip_fraction)

                if self.clip_range_vf is None:
                    values_pred = values
                else:
                    values_pred = rollout_data.old_values + th.clamp(
                        values - rollout_data.old_values, -clip_range_vf, clip_range_vf)
                value_loss = F.mse_loss(rollout_data.returns, values_pred)
                value_losses.append(value_loss.item())

                if entropy is None:
                    entropy_loss = -th.mean(-log_prob)
                else:
                    entropy_loss = -th.mean(entropy)
                entropy_losses.append(entropy_loss.item())

                loss = policy_loss + self.ent_coef * entropy_loss + self.vf_coef * value_loss

                if self.sa_beta > 0.0:
                    obs = rollout_data.observations
                    delta = th.zeros_like(obs)
                    delta[:, 1].uniform_(-self.sa_lat, self.sa_lat)
                    delta[:, 2].uniform_(-self.sa_head, self.sa_head)
                    for _ in range(self.sa_steps):
                        delta.requires_grad_(True)
                        dist = self.policy.get_distribution(obs).distribution
                        dist_pert = self.policy.get_distribution(obs + delta).distribution
                        kl = th.distributions.kl_divergence(dist, dist_pert).mean()
                        grad = th.autograd.grad(kl, delta)[0]
                        with th.no_grad():
                            delta = delta + self.sa_alpha * grad.sign()
                            delta[:, 1].clamp_(-self.sa_lat, self.sa_lat)
                            delta[:, 2].clamp_(-self.sa_head, self.sa_head)
                            delta[:, 0] = 0.0
                            delta[:, 3:] = 0.0
                        delta = delta.detach()
                    dist = self.policy.get_distribution(obs).distribution
                    dist_pert = self.policy.get_distribution(obs + delta).distribution
                    sa_loss = th.distributions.kl_divergence(dist, dist_pert).mean()
                    loss = loss + self.sa_beta * sa_loss
                    sa_losses.append(sa_loss.item())

                with th.no_grad():
                    log_ratio = log_prob - rollout_data.old_log_prob
                    approx_kl_div = th.mean(
                        (th.exp(log_ratio) - 1) - log_ratio).cpu().numpy()
                    approx_kl_divs.append(approx_kl_div)

                if self.target_kl is not None and approx_kl_div > 1.5 * self.target_kl:
                    continue_training = False
                    break

                self.policy.optimizer.zero_grad()
                loss.backward()
                th.nn.utils.clip_grad_norm_(self.policy.parameters(), self.max_grad_norm)
                self.policy.optimizer.step()

            self._n_updates += 1
            if not continue_training:
                break

        explained_var = explained_variance(
            self.rollout_buffer.values.flatten(),
            self.rollout_buffer.returns.flatten())
        self.logger.record("train/entropy_loss", np.mean(entropy_losses))
        self.logger.record("train/policy_gradient_loss", np.mean(pg_losses))
        self.logger.record("train/value_loss", np.mean(value_losses))
        self.logger.record("train/approx_kl", np.mean(approx_kl_divs))
        self.logger.record("train/clip_fraction", np.mean(clip_fractions))
        self.logger.record("train/loss", loss.item())
        self.logger.record("train/explained_variance", explained_var)
        if sa_losses:
            self.logger.record("train/sa_kl", np.mean(sa_losses))
        if hasattr(self.policy, "log_std"):
            self.logger.record("train/std", th.exp(self.policy.log_std).mean().item())
        self.logger.record("train/n_updates", self._n_updates, exclude="tensorboard")
        self.logger.record("train/clip_range", clip_range)
        if self.clip_range_vf is not None:
            self.logger.record("train/clip_range_vf", clip_range_vf)


def train_ppo(seed, beta):
    np.random.seed(seed)
    th.manual_seed(seed)
    vec = DummyVecEnv([lambda: BiasResidualWrapper(IVFCBellEnv(seed=seed), seed=seed)])
    model = SAPPO(
        "MlpPolicy", vec, verbose=0, seed=seed, device="cpu",
        n_steps=512, batch_size=256, n_epochs=10, gamma=0.98,
        gae_lambda=0.95, clip_range=0.2, ent_coef=0.01, learning_rate=3e-4,
        sa_beta=beta,
        sa_steps=int(os.environ.get("SA_STEPS", "3")),
        sa_alpha=float(os.environ.get("SA_ALPHA", "0.05")),
    )
    model.learn(total_timesteps=50_000, progress_bar=False)
    return model


def eval_policy(model, lat_bias, head_bias, episodes=EVAL_EPISODES,
                seed0=EVAL_SEED0):
    rets, progresses = [], []
    arrivals = offroads = 0
    for ep in range(episodes):
        env = BiasResidualWrapper(IVFCBellEnv(seed=seed0 + ep),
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
    betas = [float(s) for s in os.environ.get("BETAS", "10,100,1000").split(",")]
    for seed in seeds:
        for beta in betas:
            model = train_ppo(seed, beta)
            for cond, lat_bias, head_bias in CONDITIONS:
                r, rs, p, arr, off = eval_policy(model, lat_bias, head_bias)
                print(f"PGD_SA_RESULT seed={seed} beta={beta:g} cond={cond} "
                      f"reward={r:.1f} std={rs:.1f} progress={p:.1f} "
                      f"arrivals={arr} offroads={off}", flush=True)
        print(f"PGD_SA_DONE seed={seed} wall_s={time.time()-t0:.1f}", flush=True)
    print(f"PGD_SA_ALL_DONE wall_s={time.time()-t0:.1f}", flush=True)


if __name__ == "__main__":
    main()
