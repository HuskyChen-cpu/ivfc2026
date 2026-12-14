"""CPU smoke: tabular IQ-Learn (offline chi-square objective) on a 5x5 gridworld.

Implements Eq. (12) of arXiv:2106.12142v4 (offline IL / IRL):
    min_Q  -E_expert[Q(s,a) - V(s)] + 1/(4*alpha) E_expert[(Q(s,a) - gamma V(s'))^2]
    V(s) = logsumexp_a Q(s, a)
with a tabular Q table (25 states x 4 actions), expert data generated from the
optimal gridworld policy (with optional epsilon noise).  Recovers implicit
transition reward r_hat(s,a,s') = Q(s,a) - gamma V(s').

Checks: finite loss, greedy policy success from all non-goal states, implicit
reward rank correlation (AUC) with the true "enter/stay at goal" reward.

Not official IQ-Learn code, not IVFC/CARLA, not a benchmark.
"""
from __future__ import annotations

import time

import numpy as np
import torch


N = 5
S = N * N
A = 4
GOAL = S - 1
GAMMA = 0.95
HORIZON = 12
EPISODES = 400
TRAIN_STEPS = 2000
LR = 0.03
ALPHAS = (0.5, 1.0, 5.0)
DATA_MODES = (("clean", 0.0), ("noisy_eps0.1", 0.1))
SEEDS = (0, 1, 2)

MOVES = [(-1, 0), (1, 0), (0, -1), (0, 1)]  # up, down, left, right


def build_gridworld():
    trans = np.zeros((S, A), dtype=int)
    for s in range(S):
        r, c = divmod(s, N)
        for a, (dr, dc) in enumerate(MOVES):
            nr = min(max(r + dr, 0), N - 1)
            nc = min(max(c + dc, 0), N - 1)
            trans[s, a] = nr * N + nc
    # Reward 1 if next state is the goal cell, else 0.
    reward = np.array([[1.0 if trans[s, a] == GOAL else 0.0
                        for a in range(A)] for s in range(S)])
    v = np.zeros(S)
    q_star = np.zeros((S, A))
    for _ in range(500):
        q_star = reward + GAMMA * v[trans]
        v_new = q_star.max(axis=1)
        if np.max(np.abs(v_new - v)) < 1e-10:
            break
        v = v_new
    return trans, reward, q_star.argmax(axis=1)


def make_data(trans, reward, opt_policy, eps, seed):
    rng = np.random.default_rng(seed)
    ss, aa, s2s, rs = [], [], [], []
    for _ in range(EPISODES):
        s = int(rng.integers(0, S))
        for _ in range(HORIZON):
            if rng.random() < eps:
                a = int(rng.integers(0, A))
            else:
                a = int(opt_policy[s])
            s2 = int(trans[s, a])
            ss.append(s)
            aa.append(a)
            s2s.append(s2)
            rs.append(float(reward[s, a]))
            s = s2
    return (np.array(ss), np.array(aa), np.array(s2s), np.array(rs))


def eval_policy(trans, policy):
    success = 0
    steps = []
    for src in range(S):
        if src == GOAL:
            continue
        cur = src
        hit = False
        for t in range(20):
            if cur == GOAL:
                hit = True
                steps.append(t)
                break
            cur = int(trans[cur, int(policy[cur])])
        if not hit and cur == GOAL:
            hit = True
            steps.append(20)
        success += int(hit)
    return success / (S - 1), float(np.mean(steps)) if steps else float("nan")


def bc_policy(ss, aa, seed):
    policy = np.zeros(S, dtype=int)
    rng = np.random.default_rng(seed)
    for s in range(S):
        acts = aa[ss == s]
        if len(acts) == 0:
            policy[s] = rng.integers(0, A)
        else:
            vals, counts = np.unique(acts, return_counts=True)
            policy[s] = vals[counts.argmax()]
    return policy


def auc_rank(scores, labels):
    scores = np.asarray(scores, dtype=float)
    labels = np.asarray(labels, dtype=int)
    order = np.argsort(scores, kind="mergesort")
    sorted_scores = scores[order]
    ranks = np.empty(len(scores), dtype=float)
    i = 0
    while i < len(scores):
        j = i
        while j + 1 < len(scores) and sorted_scores[j + 1] == sorted_scores[i]:
            j += 1
        avg_rank = (i + j) / 2.0 + 1.0
        ranks[order[i:j + 1]] = avg_rank
        i = j + 1
    pos = labels == 1
    n1 = int(pos.sum())
    n0 = len(labels) - n1
    if n1 == 0 or n0 == 0:
        return float("nan")
    return float((ranks[pos].sum() - n1 * (n1 + 1) / 2.0) / (n1 * n0))


def train_iq(data, alpha, seed):
    ss, aa, s2s, rs = data
    st = torch.tensor(ss, dtype=torch.long)
    at = torch.tensor(aa, dtype=torch.long)
    s2t = torch.tensor(s2s, dtype=torch.long)
    torch.manual_seed(seed)
    q = torch.zeros(S, A, requires_grad=True)
    opt = torch.optim.Adam([q], lr=LR)
    for _ in range(TRAIN_STEPS):
        v = torch.logsumexp(q, dim=1)
        qa = q[st, at]
        loss = (-torch.mean(qa - v[st]) +
                (1.0 / (4.0 * alpha)) * torch.mean((qa - GAMMA * v[s2t]) ** 2))
        opt.zero_grad(set_to_none=True)
        loss.backward()
        opt.step()
    with torch.no_grad():
        v = torch.logsumexp(q, dim=1)
        qn = q.numpy()
        vn = v.numpy()
        r_hat = qn[ss, aa] - GAMMA * vn[s2s]
        corr = float(np.corrcoef(r_hat, rs)[0, 1]) if r_hat.std() > 1e-12 else float("nan")
        auc = auc_rank(r_hat, rs.astype(int))
        gap = float(r_hat[rs == 1].mean() - r_hat[rs == 0].mean())
        return qn.argmax(axis=1), r_hat, float(loss.item()), corr, auc, gap


def main():
    torch.set_num_threads(2)
    trans, reward, opt_policy = build_gridworld()
    t0 = time.time()
    summary = {}
    for mode_name, eps in DATA_MODES:
        for seed in SEEDS:
            data = make_data(trans, reward, opt_policy, eps, seed)
            ss, aa, _, rs = data
            bc_policy_arr = bc_policy(ss, aa, seed)
            bc_succ, _ = eval_policy(trans, bc_policy_arr)
            for alpha in ALPHAS:
                policy, r_hat, loss, corr, auc, gap = train_iq(data, alpha, seed)
                succ, avg_steps = eval_policy(trans, policy)
                print(f"IQ_GRID mode={mode_name} alpha={alpha:.1f} seed={seed} "
                      f"transitions={len(ss)} goal_frac={rs.mean():.3f} "
                      f"bc_success={bc_succ:.3f} iq_success={succ:.3f} "
                      f"avg_steps={avg_steps:.2f} loss={loss:.4f} "
                      f"reward_pearson={corr:.3f} reward_auc={auc:.3f} "
                      f"goal_gap={gap:.4f}", flush=True)
                summary.setdefault((mode_name, alpha), []).append(
                    (bc_succ, succ, avg_steps, corr, auc, gap, loss))

    for (mode_name, alpha), vals in summary.items():
        arr = np.array(vals)
        print(f"IQ_GRID_SUMMARY mode={mode_name} alpha={alpha:.1f} seeds={len(vals)} "
              f"bc_success={arr[:, 0].mean():.3f} "
              f"iq_success={arr[:, 1].mean():.3f} "
              f"avg_steps={arr[:, 2].mean():.2f} "
              f"reward_pearson={arr[:, 3].mean():.3f} "
              f"reward_auc={arr[:, 4].mean():.3f} "
              f"goal_gap={arr[:, 5].mean():.4f} "
              f"loss={arr[:, 6].mean():.4f}", flush=True)
    print(f"IQ_GRID_DONE wall_s={time.time()-t0:.2f}", flush=True)


if __name__ == "__main__":
    main()
