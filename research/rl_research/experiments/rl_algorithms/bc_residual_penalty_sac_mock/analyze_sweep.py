"""Parse bc_residual_penalty_sac_mock/sweep_*.log into a small table.

CPU-only, no training. Run after sweep.sh finishes.
"""
import glob
import re
import statistics
from pathlib import Path

here = Path(__file__).resolve().parent
rows = []
pat = re.compile(
    r"SMOKE_RESULT tag=(\S+) seed=(\d+) .*?alpha=([\d.]+) penalty=([\d.]+) "
    r"expert=([\d.]+) bc=([\d.]+) residual_raw=([\d.]+)±([\d.]+) "
    r"bc_progress=([\d.]+) res_progress=([\d.]+) wall_s=([\d.]+)"
)
for log in sorted(here.glob("sweep_*.log")):
    txt = log.read_text(errors="ignore")
    m = pat.search(txt)
    if not m:
        continue
    tag, seed, alpha, penalty, expert, bc, mean, std, bcp, resp, wall = m.groups()
    rows.append(dict(tag=tag, seed=int(seed), alpha=float(alpha), penalty=float(penalty),
                     expert=float(expert), bc=float(bc), mean=float(mean), std=float(std),
                     bcp=float(bcp), resp=float(resp), wall=float(wall)))

if not rows:
    raise SystemExit("no SMOKE_RESULT lines found")

print(f"{'tag':22s} {'seed':>4s} {'alpha':>5s} {'pen':>5s} {'bc':>6s} {'residual':>12s} {'res_prog':>8s} {'wall_s':>7s}")
for r in sorted(rows, key=lambda x: (x["alpha"], x["penalty"], x["seed"])):
    print(f"{r['tag']:22s} {r['seed']:4d} {r['alpha']:5.2f} {r['penalty']:5.2f} "
          f"{r['bc']:6.1f} {r['mean']:7.1f}±{r['std']:<4.1f} {r['resp']:8.1f} {r['wall']:7.1f}")

best = [r for r in rows if r["alpha"] == 0.1 and r["penalty"] == 0.05]
if len(best) >= 2:
    means = [r["mean"] for r in best]
    print(f"\nbest config 3 seeds: n={len(means)} mean={statistics.mean(means):.2f} "
          f"sd_across_seeds={statistics.stdev(means):.2f} values={means}")
