"""CPU smoke: Tianshou 2.1 SAC on the mock IVFC residual task.

This is a framework-on-task smoke, not a tuned benchmark:
  - residual action = base controller + 0.25 * SAC action;
  - 50k env steps, one seed, 20 test episodes per epoch;
  - compare only loosely to the SB3 SAC residual baseline (~77.3 at 50k).
"""
from __future__ import annotations

import os
import sys
import time
from pathlib import Path

import gymnasium as gym
import numpy as np
import torch

from tianshou.algorithm import SAC
from tianshou.algorithm.modelfree.sac import SACPolicy
from tianshou.algorithm.optim import AdamOptimizerFactory
from tianshou.data import Collector, CollectStats, VectorReplayBuffer
from tianshou.env import DummyVectorEnv
from tianshou.trainer import OffPolicyTrainerParams
from tianshou.utils.net.common import Net
from tianshou.utils.net.continuous import ContinuousActorProbabilistic, ContinuousCritic
from tianshou.utils.space_info import SpaceInfo

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "mock_ivfc_env"))
from ivfc_mock_env import IVFCBellEnv  # noqa: E402

ALPHA = 0.25
TRAIN_STEPS = 50_000
EVAL_EPISODES = 20


def base_action(obs):
    speed, lateral, heading, target_speed = obs[0], obs[1], obs[2], obs[3]
    throttle = float(np.clip(0.45 + 0.25 * (target_speed - speed), 0.0, 1.0))
    steer = float(np.clip(-0.4 * lateral - 0.8 * heading, -1.0, 1.0))
    return np.array([throttle, 0.0, steer], dtype=np.float32)


class ResidualWrapper(gym.Wrapper):
    def __init__(self, env, alpha=ALPHA):
        super().__init__(env)
        self.alpha = float(alpha)
        self.action_space = gym.spaces.Box(-1.0, 1.0, shape=(3,), dtype=np.float32)
        self._obs = None

    def reset(self, **kwargs):
        obs, info = self.env.reset(**kwargs)
        self._obs = obs
        return obs, info

    def step(self, residual):
        base = base_action(self._obs)
        action = base + self.alpha * np.asarray(residual, dtype=np.float32)
        action[0] = np.clip(action[0], 0.0, 1.0)
        action[1] = np.clip(action[1], 0.0, 1.0)
        action[2] = np.clip(action[2], -1.0, 1.0)
        obs, reward, terminated, truncated, info = self.env.step(action)
        self._obs = obs
        return obs, reward, terminated, truncated, info


def make_env(seed):
    def thunk():
        return ResidualWrapper(IVFCBellEnv(seed=seed))
    return thunk


def main():
    t0 = time.time()
    task = "mock_ivfc_residual"
    seed = int(os.environ.get("SEED", "0"))
    np.random.seed(seed)
    torch.manual_seed(seed)
    env = ResidualWrapper(IVFCBellEnv(seed=seed))
    space_info = SpaceInfo.from_env(env)
    state_shape = space_info.observation_info.obs_shape
    action_shape = space_info.action_info.action_shape
    max_action = space_info.action_info.max_action

    net_a = Net(state_shape=state_shape, hidden_sizes=[64, 64])
    actor = ContinuousActorProbabilistic(
        preprocess_net=net_a, action_shape=action_shape, max_action=max_action
    ).to("cpu")
    net_c1 = Net(state_shape=state_shape, action_shape=action_shape,
                 hidden_sizes=[64, 64], concat=True)
    net_c2 = Net(state_shape=state_shape, action_shape=action_shape,
                 hidden_sizes=[64, 64], concat=True)
    critic1 = ContinuousCritic(preprocess_net=net_c1).to("cpu")
    critic2 = ContinuousCritic(preprocess_net=net_c2).to("cpu")
    policy = SACPolicy(
        actor=actor, action_space=env.action_space, deterministic_eval=True)
    algorithm = SAC(
        policy=policy,
        policy_optim=AdamOptimizerFactory(lr=3e-4),
        critic=critic1,
        critic_optim=AdamOptimizerFactory(lr=3e-4),
        critic2=critic2,
        critic2_optim=AdamOptimizerFactory(lr=3e-4),
        tau=0.005, gamma=0.99, alpha=0.2,
    )

    train_envs = DummyVectorEnv([make_env(seed)])
    test_envs = DummyVectorEnv([make_env(123)])
    buffer = VectorReplayBuffer(100_000, 1)
    train_collector = Collector[CollectStats](
        algorithm, train_envs, buffer, exploration_noise=True)
    test_collector = Collector[CollectStats](
        algorithm, test_envs, exploration_noise=False)
    train_collector.collect(n_step=1000, reset_before_collect=True)
    print(f"Tianshou_SAC_MOCK_BUFFER transitions={len(buffer)}", flush=True)

    result = algorithm.run_training(
        OffPolicyTrainerParams(
            training_collector=train_collector,
            test_collector=test_collector,
            max_epochs=5,
            epoch_num_steps=TRAIN_STEPS // 5,
            collection_step_num_env_steps=1000,
            batch_size=256,
            test_step_num_episodes=EVAL_EPISODES,
            test_in_training=True,
            stop_fn=lambda _: False,
            show_progress=False,
            verbose=False,
        )
    )
    print(f"TIANSHOU_SAC_MOCK_RESULT algo=SAC task={task} transitions={len(buffer)} "
          f"best_reward={result.best_reward} wall_s={time.time()-t0:.1f}",
          flush=True)


if __name__ == "__main__":
    main()
