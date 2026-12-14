"""CPU smoke: Tianshou 2.1 DiscreteCQL on a random CartPole dataset.

Checks offline buffer -> DiscreteCQL -> training loop. NOT a benchmark; data is
random policy and only 1k updates.
"""
import time
import numpy as np
import torch
import gymnasium as gym

from tianshou.algorithm import DiscreteCQL
from tianshou.algorithm.modelfree.qrdqn import QRDQNPolicy
from tianshou.algorithm.optim import AdamOptimizerFactory
from tianshou.data import Collector, CollectStats, VectorReplayBuffer
from tianshou.env import DummyVectorEnv
from tianshou.trainer import OfflineTrainerParams
from tianshou.utils.net.common import Net
from tianshou.utils.space_info import SpaceInfo

t0 = time.time()
task = "CartPole-v1"
seed = 0
np.random.seed(seed)
torch.manual_seed(seed)
env = gym.make(task)
space_info = SpaceInfo.from_env(env)
state_shape = space_info.observation_info.obs_shape
action_shape = space_info.action_info.action_shape

net = Net(state_shape=state_shape, action_shape=action_shape, hidden_sizes=[64],
          softmax=False, num_atoms=200)
policy = QRDQNPolicy(model=net, action_space=env.action_space)
algorithm = DiscreteCQL(
    policy=policy, optim=AdamOptimizerFactory(lr=1e-3), gamma=0.99,
    num_quantiles=200, n_step_return_horizon=3, target_update_freq=500,
    min_q_weight=10.0,
).to("cpu")

# Collect a valid offline buffer with Tianshou's Collector (handles n-step/episode fields).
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
print(f"SMOKE_RESULT algo=DiscreteCQL env={task} transitions={len(buffer)} "
      f"updates=1000 best_reward={result.best_reward} wall_s={time.time()-t0:.1f}",
      flush=True)
