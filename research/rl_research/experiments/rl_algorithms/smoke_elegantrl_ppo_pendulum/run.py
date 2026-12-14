"""CPU-only ElegantRL 0.3.6 PPO Pendulum smoke.

Plumbing only: 8 x 1024 steps, CPU (gpu_id=-1), old Gym API (0.25.2).
"""
import os
import time
from pathlib import Path

import gym

from elegantrl.agents import AgentPPO
from elegantrl.train.config import Config
from elegantrl.train.run import train_agent

HERE = Path(__file__).resolve().parent
STEPS = int(os.environ.get("STEPS", "8192"))
HORIZON = int(os.environ.get("HORIZON", "1024"))


def main():
    t0 = time.time()
    env_args = dict(
        env_name="Pendulum-v1",
        num_envs=1,
        max_step=200,
        state_dim=3,
        action_dim=1,
        if_discrete=False,
    )
    args = Config(agent_class=AgentPPO, env_class=gym.make, env_args=env_args)
    args.gpu_id = -1
    args.learner_gpus = -1
    args.num_workers = 1
    args.num_threads = 2
    args.net_dims = (64, 32)
    args.horizon_len = HORIZON
    args.batch_size = 128
    args.repeat_times = 4.0
    args.break_step = STEPS
    args.eval_per_step = HORIZON
    args.eval_times = 3
    args.save_gap = 999
    args.if_keep_save = False
    args.if_over_write = True
    args.if_remove = True
    args.random_seed = 0
    args.cwd = str(HERE / "run_dir")
    train_agent(args)
    print(f"ELEGANTRL_PPO_DONE steps={STEPS} wall_s={time.time()-t0:.1f}", flush=True)


if __name__ == "__main__":
    main()
