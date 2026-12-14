"""CPU smoke: DAgger with a strong PPO expert on the mock IVFC env.

Manual DAgger (not imitation.algorithms.DAgger):
  1. train strong PPO expert (alpha=.15, 50k);
  2. collect a small initial expert dataset (10 episodes);
  3. BC on it;
  4. 3 DAgger rounds: student rollouts with exploration noise, expert labels
     visited states, aggregate and retrain BC from scratch;
  5. evaluate BC after each round on fixed episodes.

Synthetic mock only; not CARLA.
"""
import os
import sys
import time
from pathlib import Path

import numpy as np
from stable_baselines3 import PPO
from stable_baselines3.common.vec_env import DummyVecEnv

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "offline_to_online_calql_mock"))
sys.path.insert(0, str(HERE.parent / "mock_ivfc_env"))

from collect_expert import ResidualWrapper  # noqa: E402
from ivfc_mock_env import IVFCBellEnv  # noqa: E402
from imitation.algorithms.bc import BC  # noqa: E402
from imitation.data.types import Trajectory  # noqa: E402

ALPHA = 0.15
INITIAL_EPISODES = int(os.environ.get("INITIAL_EPISODES", "10"))
ROUND_EPISODES = int(os.environ.get("ROUND_EPISODES", "10"))
ROUNDS = int(os.environ.get("ROUNDS", "3"))
EVAL_EPISODES = 10
EVAL_SEED0 = 2000
BC_EPOCHS = int(os.environ.get("BC_EPOCHS", "20"))
EXPLORE_NOISE = float(os.environ.get("EXPLORE_NOISE", "0.1"))


def train_expert(seed):
    np.random.seed(seed)
    vec = DummyVecEnv([lambda: ResidualWrapper(IVFCBellEnv(seed=seed))])
    model = PPO(
        "MlpPolicy", vec, verbose=0, seed=seed, device="cpu",
        n_steps=512, batch_size=256, n_epochs=10, gamma=0.98,
        gae_lambda=0.95, clip_range=0.2, ent_coef=0.01, learning_rate=3e-4,
    )
    model.learn(total_timesteps=50_000, progress_bar=False)
    return model


def eval_policy(predict_fn, episodes=EVAL_EPISODES, seed0=EVAL_SEED0):
    rets, progresses = [], []
    arrivals = offroads = 0
    for ep in range(episodes):
        env = ResidualWrapper(IVFCBellEnv(seed=seed0 + ep))
        obs, _ = env.reset(seed=seed0 + ep)
        ret = 0.0
        done = False
        while not done:
            action = predict_fn(obs)
            obs, reward, terminated, truncated, info = env.step(action)
            ret += reward
            done = bool(terminated or truncated)
        rets.append(ret)
        progresses.append(info["progress"])
        arrivals += int(info["arrival"])
        offroads += int(info["off_road"])
    return float(np.mean(rets)), float(np.std(rets)), float(np.mean(progresses)), arrivals, offroads


def collect_initial(expert, seed, episodes=INITIAL_EPISODES):
    observations, actions, terminals = [], [], []
    for ep in range(episodes):
        env = ResidualWrapper(IVFCBellEnv(seed=seed * 10_000 + ep))
        obs, _ = env.reset(seed=seed * 10_000 + ep)
        rng = np.random.default_rng(seed * 10_000 + ep)
        done = False
        while not done:
            expert_action, _ = expert.predict(obs, deterministic=True)
            if rng.random() < 0.7:
                action = np.asarray(expert_action, dtype=np.float32)
            else:
                action = np.clip(np.asarray(expert_action, dtype=np.float32)
                                 + rng.normal(0.0, 0.1, size=3), -1.0, 1.0).astype(np.float32)
            next_obs, reward, terminated, truncated, info = env.step(action)
            observations.append(obs)
            actions.append(action)
            done = bool(terminated or truncated)
            terminals.append(done)
            obs = next_obs
    return np.stack(observations), np.stack(actions), np.asarray(terminals)


def dagger_round(bc, expert, seed, round_idx, episodes=ROUND_EPISODES):
    observations, actions, terminals = [], [], []
    for ep in range(episodes):
        env = ResidualWrapper(IVFCBellEnv(seed=seed * 20_000 + round_idx * 1000 + ep))
        obs, _ = env.reset(seed=seed * 20_000 + round_idx * 1000 + ep)
        rng = np.random.default_rng(seed * 20_000 + round_idx * 1000 + ep)
        done = False
        while not done:
            student_action, _ = bc.policy.predict(obs, deterministic=True)
            expert_action, _ = expert.predict(obs, deterministic=True)
            # Expert labels the state visited by the student; execute noisy
            # student action to create a broader state distribution.
            exec_action = np.clip(
                np.asarray(student_action, dtype=np.float32)
                + rng.normal(0.0, EXPLORE_NOISE, size=3), -1.0, 1.0
            ).astype(np.float32)
            next_obs, reward, terminated, truncated, info = env.step(exec_action)
            observations.append(obs)
            actions.append(np.asarray(expert_action, dtype=np.float32))
            done = bool(terminated or truncated)
            terminals.append(done)
            obs = next_obs
    return np.stack(observations), np.stack(actions), np.asarray(terminals)


def make_trajectories(obs, acts, terms):
    trajectories = []
    start = 0
    for i, terminal in enumerate(terms.astype(bool)):
        if terminal:
            traj_obs = np.concatenate([obs[start:i + 1], obs[i:i + 1]])
            trajectories.append(Trajectory(obs=traj_obs, acts=acts[start:i + 1],
                                           infos=None, terminal=True))
            start = i + 1
    return trajectories


def train_bc(obs, acts, terms, seed):
    env = ResidualWrapper(IVFCBellEnv(seed=0))
    bc = BC(
        observation_space=env.observation_space,
        action_space=env.action_space,
        rng=np.random.default_rng(seed),
        demonstrations=make_trajectories(obs, acts, terms),
        batch_size=128,
        minibatch_size=64,
        optimizer_kwargs={"lr": 3e-4},
        device="cpu",
    )
    bc.train(n_epochs=BC_EPOCHS, progress_bar=False)
    return bc


def main():
    t0 = time.time()
    seeds = [int(s) for s in os.environ.get("SEEDS", "0,1").split(",")]
    for seed in seeds:
        expert = train_expert(seed)
        expert_eval = eval_policy(lambda o: expert.predict(o, deterministic=True)[0])
        obs, acts, terms = collect_initial(expert, seed)
        bc = train_bc(obs, acts, terms, seed)
        bc_eval = eval_policy(lambda o: bc.policy.predict(o, deterministic=True)[0])
        print(f"DAGGER_RESULT seed={seed} round=0 expert={expert_eval[0]:.1f} "
              f"bc={bc_eval[0]:.1f} transitions={len(obs)} "
              f"arrivals={bc_eval[3]} offroads={bc_eval[4]} "
              f"wall_s={time.time()-t0:.1f}", flush=True)
        for r in range(1, ROUNDS + 1):
            new_obs, new_acts, new_terms = dagger_round(bc, expert, seed, r)
            obs = np.concatenate([obs, new_obs])
            acts = np.concatenate([acts, new_acts])
            terms = np.concatenate([terms, new_terms])
            bc = train_bc(obs, acts, terms, seed + r * 100)
            ev = eval_policy(lambda o: bc.policy.predict(o, deterministic=True)[0])
            print(f"DAGGER_RESULT seed={seed} round={r} expert={expert_eval[0]:.1f} "
                  f"bc={ev[0]:.1f} transitions={len(obs)} "
                  f"arrivals={ev[3]} offroads={ev[4]} wall_s={time.time()-t0:.1f}", flush=True)
    print(f"DAGGER_ALL_DONE wall_s={time.time()-t0:.1f}", flush=True)


if __name__ == "__main__":
    main()
