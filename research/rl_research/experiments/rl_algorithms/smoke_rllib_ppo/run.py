"""CPU-only RLlib 2.40 PPO CartPole smoke.

API/plumbing only: 5 training iterations, local env runner, no GPU, no eval.
"""
import os
import time

import ray
from ray.rllib.algorithms.ppo import PPOConfig

RAY_ITERS = int(os.environ.get("ITERS", "5"))
BATCH = int(os.environ.get("BATCH", "4000"))
ENV = os.environ.get("ENV", "CartPole-v1")


def main():
    t0 = time.time()
    ray.init(num_cpus=2, include_dashboard=False, log_to_driver=False)
    config = (
        PPOConfig()
        .environment(ENV)
        .env_runners(num_env_runners=0)
        .training(
            train_batch_size=BATCH,
            minibatch_size=512,
            num_epochs=5,
            lr=3e-4,
            gamma=0.99,
        )
        .evaluation(evaluation_interval=None)
        .debugging(seed=0)
    )
    algo = config.build()
    for i in range(RAY_ITERS):
        result = algo.train()
        env_metrics = result.get("env_runners", {}) or {}
        ret = env_metrics.get("episode_return_mean", result.get("episode_return_mean"))
        steps = result.get("num_env_steps_sampled_lifetime", result.get("timesteps_total"))
        print(
            f"RLIBB_PPO_ITER env={ENV} iter={result.get('training_iteration', i+1)} "
            f"return_mean={ret} steps={steps} wall_s={time.time()-t0:.1f}",
            flush=True,
        )
    algo.stop()
    ray.shutdown()
    print(f"RLIBB_PPO_DONE wall_s={time.time()-t0:.1f}", flush=True)


if __name__ == "__main__":
    main()
