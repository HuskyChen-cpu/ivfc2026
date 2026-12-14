"""Parse bc_residual_jerk_sac_mock/run_*.log into a table."""
import glob
import re
from pathlib import Path

here = Path(__file__).resolve().parent
pat = re.compile(
    r"JERK_RESULT tag=(\S+) seed=(\d+) alpha=([\d.]+) penalty=([\d.]+) jerk=([\d.]+) "
    r"expert=([\d.]+) bc=([\d.]+) bc_loss=([\d.eE+-]+) residual_raw=([\d.]+)±([\d.]+) "
    r"bc_progress=([\d.]+) res_progress=([\d.]+) res_abs_l1=([\d.]+) "
    r"res_diff_l1=([\d.]+) act_diff_l1=([\d.]+) wall_s=([\d.]+)"
)
rows = []
for log in sorted(here.glob("run_*.log")):
    m = pat.search(log.read_text(errors="ignore"))
    if not m:
        continue
    (tag, seed, alpha, penalty, jerk, expert, bc, loss, mean, std,
     bcp, resp, abs_l1, diff_l1, act_diff, wall) = m.groups()
    rows.append(dict(tag=tag, seed=int(seed), jerk=float(jerk), bc=float(bc),
                     mean=float(mean), std=float(std), resp=float(resp),
                     abs_l1=float(abs_l1), diff_l1=float(diff_l1),
                     act_diff=float(act_diff), wall=float(wall)))

if not rows:
    raise SystemExit("no JERK_RESULT lines found")

print(f"{'tag':18s} {'seed':>4s} {'jerk':>6s} {'bc':>6s} {'residual':>12s} "
      f"{'res_abs':>8s} {'res_diff':>9s} {'act_diff':>9s} {'wall_s':>7s}")
for r in sorted(rows, key=lambda x: (x["jerk"], x["seed"])):
    print(f"{r['tag']:18s} {r['seed']:4d} {r['jerk']:6.2f} {r['bc']:6.1f} "
          f"{r['mean']:7.1f}±{r['std']:<4.1f} {r['abs_l1']:8.3f} "
          f"{r['diff_l1']:9.3f} {r['act_diff']:9.3f} {r['wall']:7.1f}")

print("\nreference: L2-only seed0 81.2; 3-seed 81.7; act_diff ~0.010")
