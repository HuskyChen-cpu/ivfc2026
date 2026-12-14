"""CPU smoke: Tianshou 2.1 TD3+BC on a random Pendulum dataset.

Collector-generated buffer -> TD3BC -> OfflineTrainer. Smoke only.
"""
import time
import numpy as np
import torch
import gymnasium as gym

from tianshou.algorithm import TD3BC
from tianshou.algorithm.modelfree.ddpg import ContinuousDeterministicPolicy
from tianshou.algorithm.optim import AdamOptimizerFactory
from tianshou.data import Collector, CollectStats, VectorReplayBuffer
from tianshou.env import DummyVectorEnv
from tianshou.exploration import GaussianNoise
from tianshou.trainer import OfflineTrainerParams
from tianshou.utils.net.common import Net
from tianshou.utils.net.continuous import ContinuousActorDeterministic, ContinuousCritic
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
actor = ContinuousActorDeterministic(
    preprocess_net=net_a, action_shape=action_shape, max_action=max_action
).to("cpu")
net_c1 = Net(state_shape=state_shape, action_shape=action_shape, hidden_sizes=[64, 64], concat=True)
net_c2 = Net(state_shape=state_shape, action_shape=action_shape, hidden_sizes=[64, 64], concat=True)
critic1 = ContinuousCritic(preprocess_net=net_c1).to("cpu")
critic2 = ContinuousCritic(preprocess_net=net_c2).to("cpu")
policy = ContinuousDeterministicPolicy(
    actor=actor, action_space=env.action_space, exploration_noise=GaussianNoise(sigma=0.1)
)
algorithm = TD3BC(
    policy=policy,
    policy_optim=AdamOptimizerFactory(lr=1e-3),
    critic=critic1,
    critic_optim=AdamOptimizerFactory(lr=1e-3),
    critic2=critic2,
    critic2_optim=AdamOptimizerFactory(lr=1e-3),
    tau=0.005, gamma=0.99, policy_noise=0.2, update_actor_freq=2,
    noise_clip=0.5, alpha=2.5, n_step_return_horizon=3,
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
print(f"SMOKE_RESULT algo=TD3BC env={task} transitions={len(buffer)} updates=1000 "
      f"best_reward={result.best_reward} wall_s={time.time()-t0:.1f}", flush=True)
