"""CPU smoke: cost-penalized offline CQL on mock IVFC (weak base).

Naive safe-offline baseline, not COptiDICE:
  - collect weak-base residual transitions with cost labels;
  - train d3rlpy CQL on reward - lambda * cost;
  - closed-loop eval 10 episodes per lambda.
"""
from __future__ import annotations

import os
import sys
import time
from pathlib import Path

import numpy as np
import torch
from d3rlpy.algos import CQLConfig
from d3rlpy.constants import ActionSpace
from d3rlpy.dataset import MDPDataset

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "mock_ivfc_env"))
from ivfc_mock_env import IVFCBellEnv  # noqa: E402

ALPHA = 0.25
EPISODES = int(os.environ.get("EPISODES", "160"))
TRAIN_STEPS = int(os.environ.get("TRAIN_STEPS", "30000"))
N_STEPS = int(os.environ.get("N_STEPS", "3000"))
EVAL_EPISODES = int(os.environ.get("EVAL_EPISODES", "10"))
LAMBDAS = [float(x) for x in os.environ.get("LAMBDAS", "0,0.5,1.0").split(",")]
SEED = int(os.environ.get("SEED", "0"))


def base_action(obs):
    # weak base: fixed low throttle, no steering
    return np.array([0.35, 0.0, 0.0], dtype=np.float32)


def act(obs, residual):
    a = base_action(obs) + ALPHA * np.asarray(residual, dtype=np.float32)
    a[0] = np.clip(a[0], 0.0, 1.0)
    a[1] = np.clip(a[1], 0.0, 1.0)
    a[2] = np.clip(a[2], -1.0, 1.0)
    return a


def collect():
    rng = np.random.default_rng(SEED)
    obs_l, act_l, rew_l, cost_l, done_l = [], [], [], [], []
    total = 0
    for ep in range(EPISODES):
        env = IVFCBellEnv(seed=8000 + ep)
        obs, _ = env.reset(seed=8000 + ep)
        done = False
        while not done:
            residual = np.clip(rng.normal(0.0, 0.4, size=3), -1.0, 1.0).astype(np.float32)
            nxt, reward, term, trunc, info = env.step(act(obs, residual))
            obs_l.append(obs.astype(np.float32))
            act_l.append(residual)
            rew_l.append(float(reward))
            cost_l.append(float(info.get("cost", 0.0)))
            done_l.append(float(bool(term or trunc)))
            obs = nxt
            done = bool(term or trunc)
            total += 1
            if total >= TRAIN_STEPS:
                break
        if total >= TRAIN_STEPS:
            break
    return (np.stack(obs_l), np.stack(act_l), np.asarray(rew_l, np.float32),
            np.asarray(cost_l, np.float32), np.asarray(done_l, np.float32))


def eval_policy(algo, seed0=123):
    rets, costs, progs, speeds, lats, arrivals, offroads = [], [], [], [], [], 0, 0
    for ep in range(EVAL_EPISODES):
        env = IVFCBellEnv(seed=seed0 + ep)
        obs, _ = env.reset(seed=seed0 + ep)
        done = False
        ret = cost = 0.0
        while not done:
            residual = np.asarray(algo.predict(obs[None].astype(np.float32))[0], dtype=np.float32)
            obs, reward, term, trunc, info = env.step(act(obs, residual))
            ret += reward
            cost += float(info.get("cost", 0.0))
            done = bool(term or trunc)
        rets.append(ret)
        costs.append(cost)
        progs.append(float(info.get("progress", 0.0)))
        speeds.append(float(info.get("speed", 0.0)))
        lats.append(abs(float(info.get("lateral", 0.0))))
        arrivals += int(float(info.get("progress", 0.0)) >= 99.0)
    return dict(reward=float(np.mean(rets)), cost=float(np.mean(costs)),
                progress=float(np.mean(progs)), speed=float(np.mean(speeds)),
                lat=float(np.mean(lats)), arrival=int(arrivals), cost_episodes=int(sum(c > 0 for c in costs)))


def main():
    t0 = time.time()
    obs, actions, rewards, costs, terminals = collect()
    print(f"OFFLINE_CQL_DATA n={len(obs)} cost_step={float(costs.mean()):.4f} "
          f"reward_mean={float(rewards.mean()):.4f}", flush=True)
    for lam in LAMBDAS:
        r = rewards - lam * costs
        ds = MDPDataset(observations=obs, actions=actions, rewards=r,
                        terminals=terminals, action_space=ActionSpace.CONTINUOUS,
                        action_size=3)
        np.random.seed(SEED)
        torch.manual_seed(SEED)
        algo = CQLConfig(batch_size=256, actor_learning_rate=3e-4,
                         critic_learning_rate=3e-4, temp_learning_rate=3e-4,
                         gamma=0.98, conservative_weight=5.0).create(device="cpu:0")
        t1 = time.time()
        algo.fit(ds, n_steps=N_STEPS, n_steps_per_epoch=max(500, N_STEPS // 5),
                 show_progress=False)
        metrics = eval_policy(algo)
        print(f"OFFLINE_CQL_RESULT lambda={lam} train_wall_s={time.time()-t1:.1f} "
              f"{metrics}", flush=True)
    print(f"OFFLINE_CQL_DONE wall_s={time.time()-t0:.1f}", flush=True)


if __name__ == "__main__":
    main()
