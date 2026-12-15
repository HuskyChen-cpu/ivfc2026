"""CPU smoke: rliable-style robust evaluation on synthetic RL benchmark scores.

Synthetic score matrix: 3 methods x 20 tasks x 10 seeds, 3 independent worlds.
Per-run scores in [0,1]:
  - spiky_high: 85% N(0.84, 0.06^2), 15% N(0.08, 0.04^2)  -> high IQM, 15% crashes
  - consistent: N(0.78, 0.05^2)                           -> lower IQM, no crashes
  - low:        N(0.55, 0.08^2)
Compute: mean, median, IQM (interquartile mean), stratified bootstrap 95% CI
(2000 resamples; stratified by resampling seeds within each task), catastrophic
rate (score < 0.2), score survival at 0.8, and probability of improvement
(IQM_spiky_high > IQM_consistent) via paired bootstrap.

Synthetic scores only; CPU. Reimplements rliable-style metrics in numpy;
not the official google-research/rliable code; not IVFC/CARLA.
"""
from __future__ import annotations

import time

import numpy as np


NUM_TASKS = 20
NUM_SEEDS = 10
WORLD_SEEDS = (0, 1, 2)
BOOTSTRAP = 2000
CATASTROPHIC = 0.2
HIGH_THRESHOLD = 0.8


def iqm(scores):
    x = np.sort(np.asarray(scores).reshape(-1))
    n = len(x)
    lo = int(np.floor(0.25 * n))
    hi = int(np.ceil(0.75 * n))
    return float(x[lo:hi].mean())


def stratified_bootstrap_scores(scores, rng, n_boot=BOOTSTRAP):
    """scores: (T, S). Return (B, T*S) bootstrap resampled scores."""
    t, s = scores.shape
    idx = rng.integers(0, s, size=(n_boot, t, s))
    # gather with task-dependent indices via broadcasting
    task_idx = np.arange(t)[None, :, None]
    return scores[task_idx, idx].reshape(n_boot, t * s)


def make_scores(method, rng, tasks=NUM_TASKS, seeds=NUM_SEEDS):
    if method == "spiky_high":
        crash = rng.random((tasks, seeds)) < 0.15
        normal = rng.normal(0.84, 0.06, size=(tasks, seeds))
        low = rng.normal(0.08, 0.04, size=(tasks, seeds))
        scores = np.where(crash, low, normal)
    elif method == "consistent":
        scores = rng.normal(0.78, 0.05, size=(tasks, seeds))
    elif method == "low":
        scores = rng.normal(0.55, 0.08, size=(tasks, seeds))
    else:
        raise ValueError(method)
    return np.clip(scores, 0.0, 1.0)


def evaluate_world(world_seed):
    rng = np.random.default_rng(world_seed)
    methods = ("spiky_high", "consistent", "low")
    score_mats = {m: make_scores(m, rng) for m in methods}
    boot_rng = np.random.default_rng(10000 + world_seed)
    stats = {}
    for m in methods:
        mat = score_mats[m]
        flat = mat.reshape(-1)
        boot_flat = stratified_bootstrap_scores(mat, boot_rng)
        boot_means = boot_flat.mean(axis=1)
        # vectorized IQM on bootstrap samples
        boot_sorted = np.sort(boot_flat, axis=1)
        n = boot_sorted.shape[1]
        lo = int(np.floor(0.25 * n))
        hi = int(np.ceil(0.75 * n))
        boot_iqms = boot_sorted[:, lo:hi].mean(axis=1)
        stats[m] = {
            "mean": float(flat.mean()),
            "mean_ci": (float(np.percentile(boot_means, 2.5)),
                        float(np.percentile(boot_means, 97.5))),
            "median": float(np.median(flat)),
            "iqm": iqm(flat),
            "iqm_ci": (float(np.percentile(boot_iqms, 2.5)),
                       float(np.percentile(boot_iqms, 97.5))),
            "catastrophic": float((flat < CATASTROPHIC).mean()),
            "survive_0.8": float((flat >= HIGH_THRESHOLD).mean()),
        }

    # Paired stratified bootstrap for IQM difference (A=spiky_high, B=consistent).
    a = score_mats["spiky_high"]
    b = score_mats["consistent"]
    t, s = a.shape
    pair_rng = np.random.default_rng(20000 + world_seed)
    idx = pair_rng.integers(0, s, size=(BOOTSTRAP, t, s))
    task_idx = np.arange(t)[None, :, None]
    a_boot = np.sort(a[task_idx, idx].reshape(BOOTSTRAP, -1), axis=1)
    b_boot = np.sort(b[task_idx, idx].reshape(BOOTSTRAP, -1), axis=1)
    n = a_boot.shape[1]
    lo = int(np.floor(0.25 * n))
    hi = int(np.ceil(0.75 * n))
    iqm_a = a_boot[:, lo:hi].mean(axis=1)
    iqm_b = b_boot[:, lo:hi].mean(axis=1)
    pi_iqm = float((iqm_a > iqm_b).mean())

    return stats, pi_iqm


def main():
    t0 = time.time()
    worlds = []
    for seed in WORLD_SEEDS:
        stats, pi = evaluate_world(seed)
        worlds.append((stats, pi))
        for m in ("spiky_high", "consistent", "low"):
            s = stats[m]
            print(
                f"RLIABLE_SMOKE world={seed} method={m} "
                f"mean={s['mean']:.4f} mean_ci=[{s['mean_ci'][0]:.4f},{s['mean_ci'][1]:.4f}] "
                f"median={s['median']:.4f} iqm={s['iqm']:.4f} "
                f"iqm_ci=[{s['iqm_ci'][0]:.4f},{s['iqm_ci'][1]:.4f}] "
                f"catastrophic={s['catastrophic']:.3f} survive_0.8={s['survive_0.8']:.3f}",
                flush=True,
            )
        print(f"RLIABLE_SMOKE world={seed} prob_improvement_iqm_spiky_vs_consistent={pi:.3f}",
              flush=True)

    for m in ("spiky_high", "consistent", "low"):
        vals = [w[0][m] for w in worlds]
        print(
            f"RLIABLE_SUMMARY method={m} mean={np.mean([v['mean'] for v in vals]):.4f} "
            f"median={np.mean([v['median'] for v in vals]):.4f} "
            f"iqm={np.mean([v['iqm'] for v in vals]):.4f} "
            f"catastrophic={np.mean([v['catastrophic'] for v in vals]):.3f} "
            f"survive_0.8={np.mean([v['survive_0.8'] for v in vals]):.3f}",
            flush=True,
        )
    print(
        f"RLIABLE_SUMMARY prob_improvement_iqm_spiky_vs_consistent="
        f"{np.mean([w[1] for w in worlds]):.3f} worlds={len(worlds)} "
        f"tasks={NUM_TASKS} seeds={NUM_SEEDS} bootstrap={BOOTSTRAP}",
        flush=True,
    )
    print(f"RLIABLE_SMOKE_DONE wall_s={time.time()-t0:.2f}", flush=True)


if __name__ == "__main__":
    main()
