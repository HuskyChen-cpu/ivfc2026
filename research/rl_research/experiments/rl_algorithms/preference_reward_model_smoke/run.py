"""CPU smoke: reward learning from synthetic pairwise preferences.

Each trajectory segment has 4 features:
  phi = [progress, comfort, safety, smoothness] ~ N(0.5, 0.2^2) clipped [0,1]
Hidden ground-truth reward: r* = 1.0*progress + 0.4*comfort + 0.8*safety + 0.3*smoothness.
Pairwise labels use Bradley-Terry: P(i > j) = sigmoid(beta * (r*_i - r*_j)), beta=8.
Three annotator modes (3 seeds each):
  - clean: no label noise
  - symmetric_flip0.2: 20% random label flips
  - comfort_bias0.2: 20% of queries answered by a biased annotator who prefers
    higher comfort regardless of the true reward
Reward model: 4->64->64->1 MLP, BCE on (R(i)-R(j)) vs label, Adam lr 1e-3, 800 steps.
Evaluate: deterministic pair accuracy (|r_i-r_j|>0.02), reward Pearson/Spearman,
best-of-10 selection regret, and linear-probe feature weights.

Random synthetic data only; CPU. Not a PbRL policy benchmark; not official code;
not IVFC/CARLA.
"""
from __future__ import annotations

import time

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F


FEAT_DIM = 4
TRUE_W = torch.tensor([1.0, 0.4, 0.8, 0.3])
BETA = 8.0
N_TRAIN_PAIRS = 3000
N_EVAL_SEG = 2000
STEPS = 800
BATCH = 256
LR = 1e-3
MODES = (
    ("clean", 0.0, 0.0),
    ("symmetric_flip0.2", 0.2, 0.0),
    ("comfort_bias0.2", 0.0, 0.2),
)
SEEDS = (0, 1, 2)


class RewardModel(nn.Module):
    def __init__(self, hidden=64):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(FEAT_DIM, hidden), nn.SiLU(),
            nn.Linear(hidden, hidden), nn.SiLU(),
            nn.Linear(hidden, 1),
        )

    def forward(self, phi):
        return self.net(phi).squeeze(-1)


def sample_segments(n, gen):
    phi = 0.5 + 0.2 * torch.randn(n, FEAT_DIM, generator=gen)
    return phi.clamp(0.0, 1.0)


def true_reward(phi):
    return (phi * TRUE_W).sum(dim=-1)


def rankdata(x):
    return np.argsort(np.argsort(x)).astype(np.float64)


def spearman(x, y):
    rx, ry = rankdata(np.asarray(x)), rankdata(np.asarray(y))
    rx -= rx.mean()
    ry -= ry.mean()
    denom = np.sqrt((rx * rx).sum() * (ry * ry).sum())
    return float((rx * ry).sum() / denom) if denom > 0 else float("nan")


def make_training_pairs(seed, flip_prob, bias_prob):
    g = torch.Generator().manual_seed(1000 + seed)
    phi_i = sample_segments(N_TRAIN_PAIRS, g)
    phi_j = sample_segments(N_TRAIN_PAIRS, g)
    r_i = true_reward(phi_i)
    r_j = true_reward(phi_j)
    p_i = torch.sigmoid(BETA * (r_i - r_j))
    labels = (torch.rand(N_TRAIN_PAIRS, generator=g) < p_i).float()
    if flip_prob > 0.0:
        flips = (torch.rand(N_TRAIN_PAIRS, generator=g) < flip_prob).float()
        labels = torch.where(flips > 0.5, 1.0 - labels, labels)
    if bias_prob > 0.0:
        bias_mask = (torch.rand(N_TRAIN_PAIRS, generator=g) < bias_prob).float()
        # biased annotator prefers the segment with higher comfort feature (index 1)
        biased_labels = (phi_i[:, 1] > phi_j[:, 1]).float()
        labels = torch.where(bias_mask > 0.5, biased_labels, labels)
    return phi_i, phi_j, labels


def train_one(seed, mode, flip_prob, bias_prob):
    torch.manual_seed(seed)
    torch.set_num_threads(2)
    phi_i, phi_j, labels = make_training_pairs(seed, flip_prob, bias_prob)
    model = RewardModel()
    opt = torch.optim.Adam(model.parameters(), lr=LR)
    t0 = time.time()
    for _ in range(STEPS):
        idx = torch.randint(0, N_TRAIN_PAIRS, (BATCH,))
        logits = model(phi_i[idx]) - model(phi_j[idx])
        loss = F.binary_cross_entropy_with_logits(logits, labels[idx])
        opt.zero_grad(set_to_none=True)
        loss.backward()
        opt.step()

    with torch.no_grad():
        # Pair accuracy against deterministic true reward ordering (exclude near-ties).
        tg = torch.Generator().manual_seed(5000 + seed)
        ti = sample_segments(2000, tg)
        tj = sample_segments(2000, tg)
        ri = true_reward(ti)
        rj = true_reward(tj)
        mask = (ri - rj).abs() > 0.02
        pred_pref = (model(ti) - model(tj)) > 0
        true_pref = ri > rj
        pair_acc = ((pred_pref == true_pref)[mask]).float().mean().item()

        eg = torch.Generator().manual_seed(9000 + seed)
        phi = sample_segments(N_EVAL_SEG, eg)
        r_true = true_reward(phi)
        r_hat = model(phi)
        pearson = float(np.corrcoef(r_hat.numpy(), r_true.numpy())[0, 1])
        spr = spearman(r_hat.numpy(), r_true.numpy())

        groups = r_true.view(-1, 10)
        picks = r_hat.view(-1, 10).argmax(dim=-1)
        selected = groups.gather(1, picks.unsqueeze(1)).squeeze(1)
        best = groups.max(dim=1).values
        regret = float((best - selected).mean())

        # Linear probe of learned reward on features (monotone scale is arbitrary).
        design = torch.cat([phi, torch.ones(len(phi), 1)], dim=1)
        coef = torch.linalg.lstsq(design, r_hat[:, None]).solution.squeeze()[:FEAT_DIM]
        coef_norm = coef / coef[0].clamp_min(1e-6)
        finite = all(torch.isfinite(x).all() for x in (loss, r_hat, coef))

    return {
        "mode": mode, "seed": seed, "pair_acc": pair_acc,
        "pearson": pearson, "spearman": spr, "regret10": regret,
        "coef": coef.tolist(), "coef_norm": coef_norm.tolist(),
        "loss": float(loss.detach()), "finite": finite,
        "wall": time.time() - t0,
    }


def main():
    rows = []
    for mode, flip_prob, bias_prob in MODES:
        for seed in SEEDS:
            r = train_one(seed, mode, flip_prob, bias_prob)
            rows.append(r)
            print(
                f"PREF_RM mode={mode} seed={seed} pair_acc={r['pair_acc']:.3f} "
                f"reward_pearson={r['pearson']:.3f} reward_spearman={r['spearman']:.3f} "
                f"regret_best_of_10={r['regret10']:.4f} "
                f"coef_norm={[round(float(x), 2) for x in r['coef_norm']]} "
                f"finite={r['finite']} wall_s={r['wall']:.2f}",
                flush=True,
            )
    for mode, _, _ in MODES:
        sel = [r for r in rows if r["mode"] == mode]
        mean_coef = np.mean([r["coef_norm"] for r in sel], axis=0)
        print(
            f"PREF_RM_SUMMARY mode={mode} seeds={len(sel)} "
            f"pair_acc={np.mean([r['pair_acc'] for r in sel]):.3f} "
            f"reward_pearson={np.mean([r['pearson'] for r in sel]):.3f} "
            f"reward_spearman={np.mean([r['spearman'] for r in sel]):.3f} "
            f"regret_best_of_10={np.mean([r['regret10'] for r in sel]):.4f} "
            f"coef_norm={[round(float(x), 2) for x in mean_coef]}",
            flush=True,
        )
    print(f"PREF_RM_DONE wall_s={sum(r['wall'] for r in rows):.2f}", flush=True)


if __name__ == "__main__":
    main()
