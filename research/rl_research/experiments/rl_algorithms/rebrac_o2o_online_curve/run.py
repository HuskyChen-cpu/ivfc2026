"""CPU smoke: ReBRAC online fine-tuning curve on expert mock IVFC data.

Offline 5k from expert_seed*.npz, then fit_online 5k while evaluating every
1000 online steps. This tests whether any short online phase beats the offline
policy; synthetic mock only, not CARLA.
"""
import os
import sys
import time
from pathlib import Path

import gymnasium as gym
import numpy as np
from d3rlpy.algos import ReBRACConfig
from d3rlpy.algos.qlearning.explorers import NormalNoise
from d3rlpy.constants import ActionSpace
from d3rlpy.dataset import MDPDataset, ReplayBuffer
from d3rlpy.dataset.buffers import InfiniteBuffer
from d3rlpy.logging import NoopAdapterFactory
from d3rlpy.models.encoders import VectorEncoderFactory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "offline_to_online_calql_mock"))
sys.path.insert(0, str(HERE.parent / "mock_ivfc_env"))
from ivfc_mock_env import IVFCBellEnv  # noqa: E402

DATA_DIR = HERE.parent / "offline_to_online_calql_mock"
ALPHA = 0.15
EVAL_EPISODES = 10
EVAL_SEED0 = 2000
OFFLINE_STEPS = int(os.environ.get("OFFLINE_STEPS", "5000"))
ONLINE_STEPS = int(os.environ.get("ONLINE_STEPS", "5000"))
ACTOR_BETA = float(os.environ.get("ACTOR_BETA", "1.0"))
EVAL_EVERY = int(os.environ.get("EVAL_EVERY", "1000"))


def base_action(obs):
    speed, lateral, heading, target_speed = obs[0], obs[1], obs[2], obs[3]
    throttle = float(np.clip(0.45 + 0.25 * (target_speed - speed), 0.0, 1.0))
    steer = float(np.clip(-0.4 * lateral - 0.8 * heading, -1.0, 1.0))
    return np.array([throttle, 0.0, steer], dtype=np.float32)


class ResidualWrapper(gym.Wrapper):
    def __init__(self, env):
        super().__init__(env)
        self.action_space = gym.spaces.Box(-1.0, 1.0, shape=(3,), dtype=np.float32)
        self._obs = None

    def reset(self, **kwargs):
        obs, info = self.env.reset(**kwargs)
        self._obs = obs
        return obs, info

    def step(self, residual):
        base = base_action(self._obs)
        action = base + ALPHA * np.asarray(residual, dtype=np.float32)
        action[0] = np.clip(action[0], 0.0, 1.0)
        action[1] = np.clip(action[1], 0.0, 1.0)
        action[2] = np.clip(action[2], -1.0, 1.0)
        obs, reward, terminated, truncated, info = self.env.step(action)
        self._obs = obs
        return obs, reward, terminated, truncated, info


def load_dataset(seed):
    data = np.load(DATA_DIR / f"expert_seed{seed}.npz")
    return MDPDataset(
        observations=data["observations"].astype(np.float32),
        actions=data["actions"].astype(np.float32),
        rewards=data["rewards"].astype(np.float32),
        terminals=data["terminals"].astype(np.float32),
        action_space=ActionSpace.CONTINUOUS,
        action_size=3,
    )


def make_algo():
    encoder = VectorEncoderFactory(
        hidden_units=[256, 256, 256], activation="relu", use_layer_norm=True,
    )
    return ReBRACConfig(
        batch_size=256, gamma=0.999,
        actor_learning_rate=1e-3, critic_learning_rate=1e-3,
        actor_beta=ACTOR_BETA, critic_beta=0.01,
        update_actor_interval=2, n_critics=2,
        actor_encoder_factory=encoder, critic_encoder_factory=encoder,
    ).create(device="cpu:0")


def eval_algo(algo, episodes=EVAL_EPISODES, seed0=EVAL_SEED0):
    rets, progresses = [], []
    arrivals = offroads = 0
    for ep in range(episodes):
        env = ResidualWrapper(IVFCBellEnv(seed=seed0 + ep))
        obs, _ = env.reset(seed=seed0 + ep)
        ret = 0.0
        done = False
        while not done:
            action = algo.predict(obs.reshape(1, -1))[0]
            obs, reward, terminated, truncated, info = env.step(action)
            ret += reward
            done = bool(terminated or truncated)
        rets.append(ret)
        progresses.append(info["progress"])
        arrivals += int(info["arrival"])
        offroads += int(info["off_road"])
    return (float(np.mean(rets)), float(np.std(rets)), float(np.mean(progresses)),
            arrivals, offroads)


def main():
    t0 = time.time()
    seeds = [int(s) for s in os.environ.get("SEEDS", "0,1").split(",")]
    for seed in seeds:
        dataset = load_dataset(seed)
        print(f"REBRAC_ONLINE DATA seed={seed} transitions={dataset.transition_count}",
              flush=True)

        t1 = time.time()
        algo = make_algo()
        algo.fit(dataset, n_steps=OFFLINE_STEPS,
                 n_steps_per_epoch=max(1000, OFFLINE_STEPS // 5),
                 show_progress=False, save_interval=10_000,
                 logger_adapter=NoopAdapterFactory())
        r, rs, p, arr, off = eval_algo(algo)
        print(f"REBRAC_ONLINE_CURVE seed={seed} step=0 mode=offline "
              f"reward={r:.1f} std={rs:.1f} progress={p:.1f} "
              f"arrivals={arr} offroads={off} wall_s={time.time()-t1:.1f}",
              flush=True)

        t2 = time.time()
        buffer = ReplayBuffer(InfiniteBuffer(), episodes=dataset.episodes,
                              action_space=ActionSpace.CONTINUOUS, action_size=3)

        def callback(current_algo, epoch, total_step):
            if total_step % EVAL_EVERY != 0:
                return
            cr, crs, cp, carr, coff = eval_algo(current_algo)
            print(f"REBRAC_ONLINE_CURVE seed={seed} step={total_step} mode=online "
                  f"reward={cr:.1f} std={crs:.1f} progress={cp:.1f} "
                  f"arrivals={carr} offroads={coff} "
                  f"wall_s={time.time()-t2:.1f}", flush=True)

        algo.fit_online(
            ResidualWrapper(IVFCBellEnv(seed=seed + 500)),
            buffer=buffer, explorer=NormalNoise(std=0.1),
            n_steps=ONLINE_STEPS, n_steps_per_epoch=EVAL_EVERY,
            random_steps=0, show_progress=False,
            experiment_name=f"rebrac_online_curve_{seed}",
            logger_adapter=NoopAdapterFactory(),
            callback=callback,
        )
    print(f"REBRAC_ONLINE_ALL_DONE wall_s={time.time()-t0:.1f}", flush=True)


if __name__ == "__main__":
    main()
