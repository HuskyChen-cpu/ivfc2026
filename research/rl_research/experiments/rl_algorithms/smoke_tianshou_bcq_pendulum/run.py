"""CPU smoke: Tianshou 2.1 continuous BCQ on random Pendulum data.

Pipeline only: random policy buffer -> BCQ (VAE + perturbation + double critic)
-> OfflineTrainer -> predict. No benchmark, random data, 1k updates.
"""
import time

import gymnasium as gym
import numpy as np
import torch

from tianshou.algorithm import BCQ
from tianshou.algorithm.algorithm_base import Policy
from tianshou.algorithm.imitation.bcq import BCQPolicy
from tianshou.algorithm.optim import AdamOptimizerFactory
from tianshou.data import Batch, Collector, CollectStats, VectorReplayBuffer
from tianshou.env import DummyVectorEnv
from tianshou.trainer import OfflineTrainerParams
from tianshou.utils.net.common import MLP, Net
from tianshou.utils.net.continuous import VAE, ContinuousCritic, Perturbation
from tianshou.utils.space_info import SpaceInfo


class RandomPolicy(Policy):
    def __init__(self, action_space):
        super().__init__(action_space=action_space)

    def forward(self, batch, state=None, **kwargs):
        actions = np.stack([self.action_space.sample() for _ in range(len(batch.obs))])
        return Batch(act=actions)


def main():
    t0 = time.time()
    task = "Pendulum-v1"
    seed = 0
    np.random.seed(seed); torch.manual_seed(seed)

    env = gym.make(task)
    space_info = SpaceInfo.from_env(env)
    state_shape = space_info.observation_info.obs_shape
    action_shape = space_info.action_info.action_shape
    state_dim = space_info.observation_info.obs_dim
    action_dim = space_info.action_info.action_dim
    max_action = space_info.action_info.max_action

    envs = DummyVectorEnv([lambda: gym.make(task)])
    buffer = VectorReplayBuffer(20_000, 1)
    random_policy = RandomPolicy(env.action_space)
    collector = Collector[CollectStats](random_policy, envs, buffer, exploration_noise=False)
    collector.collect(n_step=5_000, reset_before_collect=True)
    print(f"dataset transitions={len(buffer)}", flush=True)

    net_a = MLP(input_dim=state_dim + action_dim, output_dim=action_dim,
                hidden_sizes=[64])
    actor_perturbation = Perturbation(preprocess_net=net_a, max_action=float(max_action),
                                      phi=0.05)
    actor_optim = AdamOptimizerFactory(lr=1e-3)

    net_c = Net(state_shape=state_shape, action_shape=action_shape,
                hidden_sizes=[64], concat=True)
    critic = ContinuousCritic(preprocess_net=net_c)
    critic_optim = AdamOptimizerFactory(lr=1e-3)

    vae_encoder = MLP(input_dim=state_dim + action_dim, hidden_sizes=[32, 32])
    latent_dim = action_dim * 2
    vae_decoder = MLP(input_dim=state_dim + latent_dim, output_dim=action_dim,
                      hidden_sizes=[32, 32])
    vae = VAE(encoder=vae_encoder, decoder=vae_decoder, hidden_dim=32,
              latent_dim=latent_dim, max_action=float(max_action))
    vae_optim = AdamOptimizerFactory(lr=1e-3)

    policy = BCQPolicy(actor_perturbation=actor_perturbation, critic=critic,
                       vae=vae, action_space=env.action_space)
    algorithm = BCQ(policy=policy, actor_perturbation_optim=actor_optim,
                    critic_optim=critic_optim, vae_optim=vae_optim,
                    gamma=0.99, tau=0.005, lmbda=0.75)

    result = algorithm.run_training(
        OfflineTrainerParams(
            buffer=buffer, max_epochs=2, epoch_num_steps=500,
            batch_size=64, show_progress=False, verbose=False,
        )
    )

    obs = np.asarray([buffer[i].obs for i in range(8)], dtype=np.float32)
    pred = np.asarray([algorithm.policy.compute_action(o) for o in obs], dtype=np.float32)
    print(f"SMOKE_RESULT algo=BCQ env={task} transitions={len(buffer)} updates=1000 "
          f"pred_shape={pred.shape} pred_finite={np.isfinite(pred).all()} "
          f"best_reward={result.best_reward} wall_s={time.time()-t0:.1f}", flush=True)


if __name__ == "__main__":
    main()
