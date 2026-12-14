"""CPU smoke: sparse-reward exploration on a 12-state chain (tabular Q-learning).

State s in {0,...,11}, actions: 0=left, 1=right (boundaries clamp/stay).
Start s=0, goal s=11, reward +1 on reaching goal, 0 otherwise; max 30 steps.
Q-learning: gamma=0.99, alpha=0.3, epsilon=0.1, 500 episodes, 3 seeds.

Methods:
  - baseline: epsilon-greedy with deterministic tie-break (argmax -> action 0)
  - random_tie: epsilon-greedy with random tie-break among equal Q values
  - ucb_count: action = argmax_a [Q(s,a) + beta / sqrt(1 + N(s,a))], beta=0.5

Evaluate deterministic greedy policy from state 0 at checkpoints.
Not a benchmark; not ICM/RND; CPU only.
"""
from __future__ import annotations

import time

import numpy as np


N = 12
START = 0
GOAL = N - 1
MAX_STEPS = 30
GAMMA = 0.99
ALPHA = 0.3
EPS = 0.1
EPISODES = 500
UCB_BETA = 0.5
CHECKPOINTS = (25, 50, 100, 200, 500)
SEEDS = (0, 1, 2)
METHODS = ("baseline", "random_tie", "ucb_count")


def transition(s, a):
    if a == 0:
        return max(0, s - 1)
    return min(N - 1, s + 1)


def run_method(method, seed, beta=UCB_BETA):
    rng = np.random.default_rng(seed)
    q = np.zeros((N, 2))
    counts = np.zeros((N, 2))

    def choose(s):
        if rng.random() < EPS:
            return int(rng.integers(0, 2))
        if method == "ucb_count":
            values = q[s] + beta / np.sqrt(1.0 + counts[s])
            return int(np.argmax(values))
        if method == "random_tie":
            best = q[s].max()
            return int(rng.choice(np.flatnonzero(q[s] == best)))
        return int(np.flatnonzero(q[s] == q[s].max())[0])

    def train_episode():
        s = START
        for _ in range(MAX_STEPS):
            a = choose(s)
            s2 = transition(s, a)
            done = (s2 == GOAL)
            r = 1.0 if done else 0.0
            target = r + (0.0 if done else GAMMA * q[s2].max())
            q[s, a] += ALPHA * (target - q[s, a])
            counts[s, a] += 1.0
            s = s2
            if done:
                return True
        return False

    def eval_greedy():
        s = START
        for _ in range(MAX_STEPS):
            a = int(np.argmax(q[s]))
            s2 = transition(s, a)
            if s2 == GOAL:
                return True
            s = s2
        return False

    results = {}
    for ep in range(1, EPISODES + 1):
        train_episode()
        if ep in CHECKPOINTS:
            results[ep] = eval_greedy()
    return results


def main():
    t0 = time.time()
    rows = []
    for method in METHODS:
        for seed in SEEDS:
            res = run_method(method, seed)
            rows.append((method, seed, res))
            print(
                f"EXPLORE_CHAIN method={method} seed={seed} "
                + " ".join(f"ep{ep}={int(res[ep])}" for ep in CHECKPOINTS)
                + " finite=True",
                flush=True,
            )
    for method in METHODS:
        sel = [r[2] for r in rows if r[0] == method]
        summary = " ".join(
            f"succ@{ep}={np.mean([int(x[ep]) for x in sel]):.2f}"
            for ep in CHECKPOINTS
        )
        print(f"EXPLORE_CHAIN_SUMMARY method={method} seeds={len(sel)} {summary}", flush=True)
    print(f"EXPLORE_CHAIN_DONE wall_s={time.time()-t0:.2f}", flush=True)


if __name__ == "__main__":
    main()
