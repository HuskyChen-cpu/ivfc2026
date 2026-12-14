"""CPU smoke: Tianshou 2.1 DiscreteCRR + DiscreteBCQ on random CartPole data.

Pipeline only: random policy buffer -> offline algorithm -> 1k updates -> predict.
No test collector, no performance claim.
"""
import time

import gymnasium as gym
import numpy as np
import torch

from tianshou.algorithm import DiscreteBCQ, DiscreteCRR
from tianshou.algorithm.algorithm_base import Policy
from tianshou.algorithm.imitation.discrete_bcq import DiscreteBCQPolicy
from tianshou.algorithm.modelfree.reinforce import DiscreteActorPolicy
from tianshou.algorithm.optim import AdamOptimizerFactory
from tianshou.data import Batch, Collector, CollectStats, VectorReplayBuffer
from tianshou.env import DummyVectorEnv
from tianshou.trainer import OfflineTrainerParams
from tianshou.utils.net.common import Net
from tianshou.utils.net.discrete import DiscreteActor, DiscreteCritic
from tianshou.utils.space_info import SpaceInfo


class RandomPolicy(Policy):
    def __init__(self, action_space):
        super().__init__(action_space=action_space)

    def forward(self, batch, state=None, **kwargs):
        actions = np.asarray([self.action_space.sample() for _ in range(len(batch.obs))])
        return Batch(act=actions)


def main():
    t00 = time.time()
    task = "CartPole-v1"
    seed = 0
    np.random.seed(seed); torch.manual_seed(seed)

    env = gym.make(task)
    space_info = SpaceInfo.from_env(env)
    state_shape = space_info.observation_info.obs_shape
    action_shape = space_info.action_info.action_shape

    envs = DummyVectorEnv([lambda: gym.make(task)])
    buffer = VectorReplayBuffer(20_000, 1)
    random_policy = RandomPolicy(env.action_space)
    collector = Collector[CollectStats](random_policy, envs, buffer, exploration_noise=False)
    collector.collect(n_step=5_000, reset_before_collect=True)
    print(f"dataset transitions={len(buffer)}", flush=True)

    obs8 = np.asarray([buffer[i].obs for i in range(8)], dtype=np.float32)

    # DiscreteCRR
    np.random.seed(seed); torch.manual_seed(seed)
    t0 = time.time()
    net = Net(state_shape=state_shape, action_shape=64)
    actor = DiscreteActor(preprocess_net=net, action_shape=action_shape,
                          hidden_sizes=[64], softmax_output=False)
    action_dim = int(np.prod(action_shape))
    critic = DiscreteCritic(preprocess_net=net, hidden_sizes=[64],
                            last_size=action_dim)
    policy = DiscreteActorPolicy(actor=actor, action_space=env.action_space)
    crr = DiscreteCRR(policy=policy, critic=critic,
                      optim=AdamOptimizerFactory(lr=7e-4),
                      gamma=0.99, target_update_freq=320)
    crr.run_training(OfflineTrainerParams(
        buffer=buffer, max_epochs=2, epoch_num_steps=500,
        batch_size=64, show_progress=False, verbose=False))
    pred = np.asarray([crr.policy.compute_action(o) for o in obs8])
    print(f"SMOKE_RESULT algo=DiscreteCRR env={task} transitions={len(buffer)} "
          f"updates=1000 pred_shape={pred.shape} pred_finite={np.isfinite(pred).all()} "
          f"wall_s={time.time()-t0:.1f}", flush=True)

    # DiscreteBCQ
    np.random.seed(seed); torch.manual_seed(seed)
    t0 = time.time()
    net = Net(state_shape=state_shape, action_shape=64)
    policy_net = DiscreteActor(preprocess_net=net, action_shape=action_shape,
                               hidden_sizes=[64])
    imitation_net = DiscreteActor(preprocess_net=net, action_shape=action_shape,
                                  hidden_sizes=[64])
    bcq_policy = DiscreteBCQPolicy(
        model=policy_net, imitator=imitation_net, action_space=env.action_space,
        unlikely_action_threshold=0.6, eps_inference=0.001,
    )
    bcq = DiscreteBCQ(policy=bcq_policy, optim=AdamOptimizerFactory(lr=3e-4),
                      gamma=0.99, n_step_return_horizon=3,
                      target_update_freq=320, imitation_logits_penalty=0.01)
    bcq.run_training(OfflineTrainerParams(
        buffer=buffer, max_epochs=2, epoch_num_steps=500,
        batch_size=64, show_progress=False, verbose=False))
    pred = np.asarray([bcq.policy.compute_action(o) for o in obs8])
    print(f"SMOKE_RESULT algo=DiscreteBCQ env={task} transitions={len(buffer)} "
          f"updates=1000 pred_shape={pred.shape} pred_finite={np.isfinite(pred).all()} "
          f"wall_s={time.time()-t0:.1f}", flush=True)

    print(f"SMOKE_DONE total_wall_s={time.time()-t00:.1f}", flush=True)


if __name__ == "__main__":
    main()
