"""CPU smoke: off-policy evaluation estimators on a contextual bandit.

Context x ~ N(0,1); logged action a ~ Bernoulli(p_b), independent of x
(behavior policy propensities known: P(a=1)=p_b, P(a=0)=1-p_b).
Reward: r(x,a) = 0.2 + 0.4*x + a*(0.3 + 0.7*x) + N(0, 0.2^2)
Target policy: pi_e(a=1 | x) = 1[x > 0], else a=0.
True policy value is estimated by a large Monte Carlo sample (2M).

Estimators on n=2000 logged samples:
  - DM: ridge/OLS reward model on [1, x, a] (MISSPECIFIED: omits a*x), plug in pi_e
  - IPS: importance sampling with known propensities
  - SNIPS: self-normalized IPS
  - DR: doubly robust with the same misspecified DM model + known propensities
Behavior p_b in {0.5, 0.1, 0.05} -> decreasing support for target action 1.
200 replications x 3 seeds per p_b; report bias/std/RMSE vs true value.
Random synthetic contextual bandit only; CPU. Not sequential RL OPE benchmark.
"""
from __future__ import annotations

import time

import numpy as np


N_LOGGED = 2000
REPS = 200
SEEDS = (0, 1, 2)
P_BEHAVIOR = (0.5, 0.1, 0.05)
REWARD_NOISE = 0.2


def mean_reward(x, a):
    a = np.asarray(a, dtype=float)
    return 0.2 + 0.4 * x + a * (0.3 + 0.7 * x)


def target_policy(x):
    return (x > 0.0).astype(int)


def true_value():
    rng = np.random.default_rng(123)
    x = rng.normal(size=2_000_000)
    a = target_policy(x)
    return float(mean_reward(x, a).mean())


def run_batch(p_b, seed, truth):
    rng = np.random.default_rng(seed)
    est = np.zeros((REPS, 4))  # DM, IPS, SNIPS, DR
    for rep in range(REPS):
        x = rng.normal(size=N_LOGGED)
        a = (rng.random(N_LOGGED) < p_b).astype(int)
        r = mean_reward(x, a) + REWARD_NOISE * rng.normal(size=N_LOGGED)

        # DM model misspecified: linear in [1, x, a], no interaction a*x.
        design = np.column_stack([np.ones(N_LOGGED), x, a])
        coef = np.linalg.lstsq(design, r, rcond=None)[0]
        a_target = target_policy(x)
        r_hat_target = coef[0] + coef[1] * x + coef[2] * a_target
        dm = float(r_hat_target.mean())

        # Known behavior propensities; target is deterministic.
        prop = np.where(a == 1, p_b, 1.0 - p_b)
        match = (a == a_target).astype(float)
        w = match / prop
        ips = float((w * r).mean())
        w_sum = w.sum()
        snips = float((w * r).sum() / w_sum) if w_sum > 0 else 0.0
        r_hat_obs = coef[0] + coef[1] * x + coef[2] * a
        dr = float((r_hat_target + w * (r - r_hat_obs)).mean())
        est[rep] = (dm, ips, snips, dr)
    return est


def main():
    t0 = time.time()
    truth = true_value()
    all_rows = {}
    for p_b in P_BEHAVIOR:
        batches = []
        for seed in SEEDS:
            est = run_batch(p_b, 1000 + seed, truth)
            batches.append(est)
            finite = bool(np.isfinite(est).all())
            dm_bias = float(est[:, 0].mean() - truth)
            print(
                f"OPE_SMOKE p_b={p_b:.2f} seed={seed} truth={truth:.4f} "
                f"reps={REPS} n={N_LOGGED} DM_bias={dm_bias:+.4f} "
                f"finite={finite}",
                flush=True,
            )
        est = np.concatenate(batches, axis=0)
        all_rows[p_b] = est
        for name, col in zip(("DM", "IPS", "SNIPS", "DR"), range(4)):
            e = est[:, col]
            bias = float(e.mean() - truth)
            std = float(e.std(ddof=0))
            rmse = float(np.sqrt(((e - truth) ** 2).mean()))
            print(
                f"OPE_EST p_b={p_b:.2f} est={name:5s} mean={e.mean():.4f} "
                f"bias={bias:+.4f} std={std:.4f} rmse={rmse:.4f}",
                flush=True,
            )

    print("OPE_SUMMARY p_b | DM_bias DM_rmse | IPS_std IPS_rmse | SNIPS_std SNIPS_rmse | DR_bias DR_std DR_rmse", flush=True)
    for p_b in P_BEHAVIOR:
        est = all_rows[p_b]
        def stats(col):
            e = est[:, col]
            return e.mean() - truth, e.std(ddof=0), np.sqrt(((e - truth) ** 2).mean())
        dm_b, dm_s, dm_r = stats(0)
        ip_b, ip_s, ip_r = stats(1)
        sn_b, sn_s, sn_r = stats(2)
        dr_b, dr_s, dr_r = stats(3)
        print(
            f"OPE_SUMMARY p_b={p_b:.2f} | {dm_b:+.4f} {dm_r:.4f} | "
            f"{ip_s:.4f} {ip_r:.4f} | {sn_s:.4f} {sn_r:.4f} | "
            f"{dr_b:+.4f} {dr_s:.4f} {dr_r:.4f}",
            flush=True,
        )
    print(f"OPE_SMOKE_DONE truth={truth:.4f} wall_s={time.time()-t0:.2f}", flush=True)


if __name__ == "__main__":
    main()
