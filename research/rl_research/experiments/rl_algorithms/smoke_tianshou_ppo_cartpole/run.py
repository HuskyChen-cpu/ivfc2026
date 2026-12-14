"""CPU smoke: Tianshou 2.1 PPO on CartPole-v1.

Adapted from tianshou test/discrete/test_ppo_discrete.py, reduced to a tiny
2-epoch run. This is NOT a benchmark.
"""
import time
import numpy as np
import torch
import gymnasium as gym

from tianshou.algorithm import PPO
from tianshou.algorithm.modelfree.reinforce import DiscreteActorPolicy
from tianshou.algorithm.optim import AdamOptimizerFactory
from tianshou.data import Collector, CollectStats, VectorReplayBuffer
from tianshou.env import DummyVectorEnv
from tianshou.trainer import OnPolicyTrainerParams
from tianshou.utils.net.common import ActorCritic, Net
from tianshou.utils.net.discrete import DiscreteActor, DiscreteCritic
from tianshou.utils.space_info import SpaceInfo

t0 = time.time()
task = "CartPole-v1"
seed = 0
num_train_envs, num_test_envs = 2, 2
epoch, epoch_steps = 10, 2000
collect_steps, update_reps, batch_size = 500, 4, 64

env = gym.make(task)
space_info = SpaceInfo.from_env(env)
state_shape = space_info.observation_info.obs_shape
action_shape = space_info.action_info.action_shape
train_envs = DummyVectorEnv([lambda: gym.make(task) for _ in range(num_train_envs)])
test_envs = DummyVectorEnv([lambda: gym.make(task) for _ in range(num_test_envs)])
np.random.seed(seed)
torch.manual_seed(seed)
train_envs.seed(seed)
test_envs.seed(seed)

net = Net(state_shape=state_shape, hidden_sizes=[64, 64])
actor = DiscreteActor(preprocess_net=net, action_shape=action_shape)
critic = DiscreteCritic(preprocess_net=net)
actor_critic = ActorCritic(actor, critic)
for m in actor_critic.modules():
    if isinstance(m, torch.nn.Linear):
        torch.nn.init.orthogonal_(m.weight)
        torch.nn.init.zeros_(m.bias)

policy = DiscreteActorPolicy(
    actor=actor, dist_fn=torch.distributions.Categorical,
    action_space=env.action_space, deterministic_eval=True,
)
algorithm = PPO(
    policy=policy, critic=critic, optim=AdamOptimizerFactory(lr=3e-4),
    gamma=0.99, eps_clip=0.2, vf_coef=0.5, ent_coef=0.01,
    max_grad_norm=0.5, gae_lambda=0.95,
)
train_collector = Collector[CollectStats](
    algorithm, train_envs, VectorReplayBuffer(20_000, num_train_envs)
)
test_collector = Collector[CollectStats](algorithm, test_envs)

result = algorithm.run_training(
    OnPolicyTrainerParams(
        training_collector=train_collector,
        test_collector=test_collector,
        max_epochs=epoch,
        epoch_num_steps=epoch_steps,
        collection_step_num_env_steps=collect_steps,
        update_step_num_repetitions=update_reps,
        batch_size=batch_size,
        test_step_num_episodes=num_test_envs,
        test_in_training=True,
        stop_fn=lambda mean_reward: mean_reward >= 195.0,
        show_progress=False,
        verbose=False,
    )
)
print(f"SMOKE_RESULT algo=PPO env={task} epochs={epoch} epoch_steps={epoch_steps} "
      f"best_reward={result.best_reward:.1f} wall_s={time.time()-t0:.1f}")
