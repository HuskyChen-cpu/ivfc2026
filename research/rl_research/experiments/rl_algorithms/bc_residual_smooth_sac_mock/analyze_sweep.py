"""Parse bc_residual_smooth_sac_mock/sweep_*.log into a table.

CPU-only, no training. Run after sweep.sh finishes.
"""
import glob
import re
from pathlib import Path

here = Path(__file__).resolve().parent
pat = re.compile(
    r"SMOKE_RESULT tag=(\S+) seed=(\d+) .*?alpha=([\d.]+) penalty=([\d.]+) smooth=([\d.]+) "
    r"expert=([\d.]+) bc=([\d.]+) bc_loss=([\d.eE+-]+) residual_raw=([\d.]+)±([\d.]+) "
    r"bc_progress=([\d.]+) res_progress=([\d.]+) res_abs_l1=([\d.]+) "
    r"res_diff_l1=([\d.]+) wall_s=([\d.]+)"
)
rows = []
for log in sorted(here.glob("sweep_*.log")):
    m = pat.search(log.read_text(errors="ignore"))
    if not m:
        continue
    (tag, seed, alpha, penalty, smooth, expert, bc, loss, mean, std,
     bcp, resp, abs_l1, diff_l1, wall) = m.groups()
    rows.append(dict(tag=tag, seed=int(seed), alpha=float(alpha), penalty=float(penalty),
                     smooth=float(smooth), bc=float(bc), mean=float(mean), std=float(std),
                     resp=float(resp), abs_l1=float(abs_l1), diff_l1=float(diff_l1),
                     wall=float(wall)))

if not rows:
    raise SystemExit("no SMOKE_RESULT lines found")

print(f"{'tag':28s} {'seed':>4s} {'smooth':>7s} {'bc':>6s} {'residual':>12s} "
      f"{'res_abs':>8s} {'res_diff':>9s} {'wall_s':>7s}")
for r in sorted(rows, key=lambda x: (x["smooth"], x["seed"])):
    print(f"{r['tag']:28s} {r['seed']:4d} {r['smooth']:7.3f} {r['bc']:6.1f} "
          f"{r['mean']:7.1f}±{r['std']:<4.1f} {r['abs_l1']:8.3f} "
          f"{r['diff_l1']:9.3f} {r['wall']:7.1f}")

base = 81.67  # 3-seed mean of the L2-only penalty residual config
print(f"\nL2-only baseline (3 seeds, from previous round): {base:.2f}")
