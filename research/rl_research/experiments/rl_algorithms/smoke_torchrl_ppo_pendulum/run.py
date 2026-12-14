"""CPU smoke: TorchRL 0.14 PPO on Pendulum-v1.

Uses TorchRL's GymEnv + Collector + ClipPPOLoss + PPOTrainer. This is a
plumbing smoke only; 20k frames is far from convergence.
"""
import os
import time
import numpy as np
import torch
import torch.nn as nn
from tensordict.nn import TensorDictModule
from torchrl.collectors import Collector
from torchrl.envs import GymEnv
from torchrl.modules import MLP, NormalParamExtractor, ProbabilisticActor, TanhNormal, ValueOperator
from torchrl.objectives import ClipPPOLoss
from torchrl.trainers.algorithms import PPOTrainer

t0 = time.time()
total_frames = int(os.environ.get("TOTAL_FRAMES", "20480"))
frames_per_batch = int(os.environ.get("FRAMES_PER_BATCH", "1024"))
optim_steps = int(os.environ.get("OPTIM_STEPS", "4"))
torch.manual_seed(0)
device = torch.device("cpu")
env = GymEnv("Pendulum-v1", device=device)
obs_dim = env.observation_spec["observation"].shape[-1]
act_dim = env.action_spec.shape[-1]
print("env", env, "obs_dim", obs_dim, "act_dim", act_dim, flush=True)

actor_net = nn.Sequential(
    MLP(in_features=obs_dim, out_features=2 * act_dim, num_cells=[64, 64],
        activation_class=nn.Tanh),
    NormalParamExtractor(),
)
actor_module = TensorDictModule(actor_net, in_keys=["observation"], out_keys=["loc", "scale"])
actor = ProbabilisticActor(
    module=actor_module,
    in_keys=["loc", "scale"],
    out_keys=["action"],
    return_log_prob=True,
    log_prob_key="action_log_prob",
    distribution_class=TanhNormal,
    distribution_kwargs={"low": env.action_spec.space.low, "high": env.action_spec.space.high},
    spec=env.action_spec,
)
critic = ValueOperator(
    MLP(in_features=obs_dim, out_features=1, num_cells=[64, 64], activation_class=nn.Tanh),
    in_keys=["observation"],
    out_keys=["state_value"],
)
loss = ClipPPOLoss(
    actor_network=actor,
    critic_network=critic,
    clip_epsilon=0.2,
    entropy_coeff=0.01,
    critic_coeff=0.5,
    normalize_advantage=True,
)
collector = Collector(
    env, policy=actor, frames_per_batch=frames_per_batch, total_frames=total_frames,
    device=device, storing_device=device,
)
trainer = PPOTrainer(
    collector=collector,
    total_frames=total_frames,
    frame_skip=1,
    optim_steps_per_batch=optim_steps,
    loss_module=loss,
    optimizer=torch.optim.Adam(loss.parameters(), lr=3e-4),
    gamma=0.99,
    lmbda=0.95,
    enable_logging=False,
    progress_bar=False,
)
trainer.train()

# Tiny deterministic-ish evaluation (3 episodes); not a benchmark.
actor.eval()
rets = []
for ep in range(3):
    env.set_seed(100 + ep)
    with torch.no_grad():
        td = env.rollout(max_steps=200, policy=actor, break_when_any_done=True)
    rets.append(float(td["next", "reward"].sum().item()))
print(f"SMOKE_RESULT framework=torchrl algo=PPO env=Pendulum-v1 frames={total_frames} "
      f"eval_return_mean={np.mean(rets):.1f} eval_return_std={np.std(rets):.1f} "
      f"wall_s={time.time()-t0:.1f}", flush=True)
