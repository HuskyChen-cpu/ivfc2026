"""CPU smoke: skrl 2.1.2 PPO on Pendulum-v1.

Link-check only: verifies skrl installs and trains on CPU, not a benchmark.
"""
import os
import time

import gymnasium as gym
import torch
import torch.nn as nn

from skrl.agents.torch.ppo import PPO, PPO_CFG
from skrl.envs.wrappers.torch import wrap_env
from skrl.memories.torch import RandomMemory
from skrl.models.torch import DeterministicMixin, GaussianMixin, Model
from skrl.resources.preprocessors.torch import RunningStandardScaler
from skrl.resources.schedulers.torch import KLAdaptiveLR
from skrl.trainers.torch import SequentialTrainer
from skrl.utils import set_seed

SEED = int(os.environ.get("SEED", "0"))
TOTAL_TIMESTEPS = 50_000
EVAL_EPISODES = 10


class Policy(GaussianMixin, Model):
    def __init__(self, observation_space, state_space, action_space, device):
        Model.__init__(self, observation_space=observation_space, state_space=state_space,
                       action_space=action_space, device=device)
        GaussianMixin.__init__(self, clip_actions=False, clip_log_std=True,
                               min_log_std=-20.0, max_log_std=2.0, reduction="sum")
        self.net = nn.Sequential(
            nn.Linear(self.num_observations, 64), nn.ReLU(),
            nn.Linear(64, 64), nn.ReLU(),
            nn.Linear(64, self.num_actions), nn.Tanh(),
        )
        self.log_std_parameter = nn.Parameter(torch.zeros(self.num_actions))

    def compute(self, inputs, role):
        return 2.0 * self.net(inputs["observations"]), {"log_std": self.log_std_parameter}


class Value(DeterministicMixin, Model):
    def __init__(self, observation_space, state_space, action_space, device):
        Model.__init__(self, observation_space=observation_space, state_space=state_space,
                       action_space=action_space, device=device)
        DeterministicMixin.__init__(self)
        self.net = nn.Sequential(
            nn.Linear(self.num_observations, 64), nn.ReLU(),
            nn.Linear(64, 64), nn.ReLU(),
            nn.Linear(64, 1),
        )

    def compute(self, inputs, role):
        return self.net(inputs["observations"]), {}


def main():
    t0 = time.time()
    set_seed(SEED)
    env = wrap_env(gym.make("Pendulum-v1"))
    device = env.device

    memory = RandomMemory(memory_size=1024, num_envs=env.num_envs, device=device)
    models = {
        "policy": Policy(env.observation_space, env.state_space, env.action_space, device),
        "value": Value(env.observation_space, env.state_space, env.action_space, device),
    }

    cfg = PPO_CFG()
    cfg.rollouts = 1024
    cfg.learning_epochs = 10
    cfg.mini_batches = 32
    cfg.discount_factor = 0.9
    cfg.gae_lambda = 0.95
    cfg.learning_rate = 1e-3
    cfg.learning_rate_scheduler = KLAdaptiveLR
    cfg.learning_rate_scheduler_kwargs = {"kl_threshold": 0.008}
    cfg.grad_norm_clip = 0.5
    cfg.ratio_clip = 0.2
    cfg.value_clip = 0.2
    cfg.entropy_loss_scale = 0.0
    cfg.value_loss_scale = 0.5
    cfg.observation_preprocessor = RunningStandardScaler
    cfg.observation_preprocessor_kwargs = {"size": env.observation_space, "device": device}
    cfg.value_preprocessor = RunningStandardScaler
    cfg.value_preprocessor_kwargs = {"size": 1, "device": device}
    cfg.experiment.write_interval = 0
    cfg.experiment.checkpoint_interval = 0
    cfg.experiment.directory = ""

    agent = PPO(models=models, memory=memory, cfg=cfg,
                observation_space=env.observation_space, state_space=env.state_space,
                action_space=env.action_space, device=device)

    trainer = SequentialTrainer(cfg={"timesteps": TOTAL_TIMESTEPS, "headless": True},
                                env=env, agents=agent)
    trainer.train()
    train_s = time.time() - t0

    returns = []
    for ep in range(EVAL_EPISODES):
        # skrl's Gymnasium wrapper takes the seed via the private _seed attribute
        env._seed = 1000 + ep
        obs, _ = env.reset()
        ret = 0.0
        done = False
        while not done:
            with torch.no_grad():
                actions, _ = agent.act(obs, states=None, timestep=0, timesteps=0)
            obs, reward, terminated, truncated, _ = env.step(actions)
            ret += float(reward.item() if hasattr(reward, "item") else reward)
            done = bool(terminated.any() if hasattr(terminated, "any") else terminated) or \
                   bool(truncated.any() if hasattr(truncated, "any") else truncated)
        returns.append(ret)

    mean_ret = sum(returns) / len(returns)
    print(f"SKRL_RESULT algo=PPO env=Pendulum-v1 timesteps={TOTAL_TIMESTEPS} "
          f"eval_episodes={EVAL_EPISODES} mean_return={mean_ret:.1f} "
          f"min_return={min(returns):.1f} max_return={max(returns):.1f} "
          f"train_s={train_s:.1f} wall_s={time.time()-t0:.1f}", flush=True)


if __name__ == "__main__":
    main()
