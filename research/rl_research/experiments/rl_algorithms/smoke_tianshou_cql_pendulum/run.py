"""CPU smoke: Tianshou 2.1 continuous CQL on a random Pendulum dataset.

Collector-generated buffer -> CQL (SACPolicy) -> OfflineTrainer.
Smoke only: random data, 1k updates.
"""
import time
import numpy as np
import torch
import gymnasium as gym

from tianshou.algorithm import CQL
from tianshou.algorithm.modelfree.sac import AutoAlpha, SACPolicy
from tianshou.algorithm.optim import AdamOptimizerFactory
from tianshou.data import Collector, CollectStats, VectorReplayBuffer
from tianshou.env import DummyVectorEnv
from tianshou.trainer import OfflineTrainerParams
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
state_dim = space_info.observation_info.obs_dim
action_dim = space_info.action_info.action_dim

net_a = Net(state_shape=state_shape, hidden_sizes=[64, 64])
actor = ContinuousActorProbabilistic(
    preprocess_net=net_a, action_shape=action_shape, unbounded=True, conditioned_sigma=True
).to("cpu")
actor_optim = AdamOptimizerFactory(lr=1e-3)
net_c = Net(state_shape=state_shape, action_shape=action_shape, hidden_sizes=[64, 64], concat=True)
critic = ContinuousCritic(preprocess_net=net_c).to("cpu")
critic_optim = AdamOptimizerFactory(lr=1e-3)
alpha = AutoAlpha(float(-np.prod(action_shape)), 0.0, AdamOptimizerFactory(lr=1e-3))
policy = SACPolicy(actor=actor, action_space=env.action_space)
algorithm = CQL(
    policy=policy, policy_optim=actor_optim, critic=critic, critic_optim=critic_optim,
    cql_alpha_lr=1e-3, cql_weight=5.0, tau=0.005, gamma=0.99, alpha=alpha,
    temperature=1.0, with_lagrange=True, lagrange_threshold=10.0,
)

envs = DummyVectorEnv([lambda: gym.make(task)])
buffer = VectorReplayBuffer(20_000, 1)
collector = Collector[CollectStats](algorithm, envs, buffer, exploration_noise=True)
collector.collect(n_step=5_000, reset_before_collect=True)
print(f"dataset transitions={len(buffer)}", flush=True)

result = algorithm.run_training(
    OfflineTrainerParams(
        buffer=buffer, max_epochs=2, epoch_num_steps=500,
        batch_size=64, show_progress=False, verbose=False,
    )
)
print(f"SMOKE_RESULT algo=CQL env={task} transitions={len(buffer)} updates=1000 "
      f"best_reward={result.best_reward} wall_s={time.time()-t0:.1f}", flush=True)
