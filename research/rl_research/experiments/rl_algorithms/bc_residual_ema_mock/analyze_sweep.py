"""Aggregate bc_residual_ema_mock/run_*.log by kappa (3 seeds)."""
import glob
import re
import statistics
from pathlib import Path

here = Path(__file__).resolve().parent
pat = re.compile(
    r"EMA_RESULT tag=(\S+) seed=(\d+) kappa=([\d.]+) residual_raw=([\d.]+)±([\d.]+) "
    r"res_progress=([\d.]+) res_abs_l1=([\d.]+) res_diff_l1=([\d.]+) "
    r"act_diff_l1=([\d.]+)"
)
rows = []
for log in sorted(here.glob("run_seed*.log")):
    for m in pat.finditer(log.read_text(errors="ignore")):
        tag, seed, kappa, mean, std, prog, abs_l1, diff_l1, act_diff = m.groups()
        rows.append(dict(tag=tag, seed=int(seed), kappa=float(kappa), mean=float(mean),
                         std=float(std), prog=float(prog), abs_l1=float(abs_l1),
                         diff_l1=float(diff_l1), act_diff=float(act_diff)))

if not rows:
    raise SystemExit("no EMA_RESULT lines found")

print("per-run:")
print(f"{'seed':>4s} {'kappa':>6s} {'reward':>12s} {'res_abs':>8s} {'res_diff':>9s} {'act_diff':>9s}")
for r in sorted(rows, key=lambda x: (x["kappa"], x["seed"])):
    print(f"{r['seed']:4d} {r['kappa']:6.1f} {r['mean']:7.1f}±{r['std']:<4.1f} "
          f"{r['abs_l1']:8.3f} {r['diff_l1']:9.3f} {r['act_diff']:9.3f}")

print("\nby kappa (3 seeds):")
print(f"{'kappa':>6s} {'reward_mean':>12s} {'sd_seeds':>9s} {'res_abs':>8s} {'res_diff':>9s} {'act_diff':>9s}")
for kappa in sorted({r["kappa"] for r in rows}):
    group = [r for r in rows if r["kappa"] == kappa]
    means = [r["mean"] for r in group]
    sd = statistics.stdev(means) if len(means) > 1 else 0.0
    print(f"{kappa:6.1f} {statistics.mean(means):12.2f} {sd:9.2f} "
          f"{statistics.mean(r['abs_l1'] for r in group):8.3f} "
          f"{statistics.mean(r['diff_l1'] for r in group):9.3f} "
          f"{statistics.mean(r['act_diff'] for r in group):9.3f}")
