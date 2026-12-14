"""Aggregate seed_*.log SMOKE_RESULT lines for RecurrentPPO residual."""
import glob
import re
import statistics
from pathlib import Path

here = Path(__file__).resolve().parent
pat = re.compile(
    r"SMOKE_RESULT tag=(\S+) seed=(\d+) .*?alpha=([\d.]+) "
    r"base_mode=(\w+) steps=(\d+) .*?residual_eval=([\d.]+)±([\d.]+)"
)
rows = []
for log in sorted(here.glob("seed_*.log")):
    for m in pat.finditer(log.read_text(errors="ignore")):
        tag, seed, alpha, mode, steps, mean, std = m.groups()
        rows.append(dict(tag=tag, seed=int(seed), alpha=float(alpha), mode=mode,
                         steps=int(steps), mean=float(mean), std=float(std)))

if not rows:
    raise SystemExit("no SMOKE_RESULT lines found")

print(f"{'alpha':>5s} {'mode':>6s} {'n':>2s} {'mean':>7s} {'sd_seeds':>9s}  seeds")
for alpha in sorted({r["alpha"] for r in rows}):
    for mode in sorted({r["mode"] for r in rows if r["alpha"] == alpha}):
        group = [r for r in rows if r["alpha"] == alpha and r["mode"] == mode]
        means = [r["mean"] for r in group]
        sd = statistics.stdev(means) if len(means) > 1 else 0.0
        print(f"{alpha:5.2f} {mode:>6s} {len(group):2d} {statistics.mean(means):7.1f} "
              f"{sd:9.2f}  {means}")
