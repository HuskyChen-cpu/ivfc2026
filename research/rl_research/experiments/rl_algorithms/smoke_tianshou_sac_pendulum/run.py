"""CPU smoke: Tianshou 2.1 SAC on Pendulum.

This validates Tianshou's online SAC API/trainer on CPU; not a performance
benchmark.
"""
import time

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

t0 = time.time()
task = "Pendulum-v1"
seed = 0
np.random.seed(seed)
torch.manual_seed(seed)
env = gym.make(task)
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
    policy_optim=AdamOptimizerFactory(lr=1e-3),
    critic=critic1,
    critic_optim=AdamOptimizerFactory(lr=1e-3),
    critic2=critic2,
    critic2_optim=AdamOptimizerFactory(lr=1e-3),
    tau=0.005, gamma=0.99, alpha=0.2,
)

train_envs = DummyVectorEnv([lambda: gym.make(task)])
test_envs = DummyVectorEnv([lambda: gym.make(task)])
buffer = VectorReplayBuffer(20_000, 1)
train_collector = Collector[CollectStats](
    algorithm, train_envs, buffer, exploration_noise=True)
test_collector = Collector[CollectStats](
    algorithm, test_envs, exploration_noise=False)
train_collector.collect(n_step=1000, reset_before_collect=True)
print(f"Tianshou_SAC_BUFFER transitions={len(buffer)}", flush=True)

result = algorithm.run_training(
    OffPolicyTrainerParams(
        training_collector=train_collector,
        test_collector=test_collector,
        max_epochs=2,
        epoch_num_steps=1000,
        collection_step_num_env_steps=500,
        batch_size=64,
        test_step_num_episodes=3,
        test_in_training=True,
        stop_fn=lambda _: False,
        show_progress=False,
        verbose=False,
    )
)
print(f"TIANSHOU_SAC_RESULT algo=SAC env={task} transitions={len(buffer)} "
      f"best_reward={result.best_reward} wall_s={time.time()-t0:.1f}", flush=True)
