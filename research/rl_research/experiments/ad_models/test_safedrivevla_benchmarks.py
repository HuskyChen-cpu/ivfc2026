#!/usr/bin/env python3
"""CPU-only check of SafeDriveVLA's benchmark suite.

Checks:
  * CARLA-F / B2D-C / B2D-Adv route counts in the local snapshot;
  * the benchmark metric reuses the local B2D comfort script (and therefore
    inherits its 0.1s/20Hz, yaw-acc, phase-unwrap issues);
  * CARLA-F generation constants (130 m horizon, 3 m step, 10 m lane-change
    prep, max 3 chained instructions, >=30 m between triggers);
  * license/data caveat (B2D data CC BY-NC-ND).

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

import re
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research/repos/ad_models/safedrive_vla")
DATA = REPO / "benchmark/data"
METRICS = REPO / "benchmark/metrics/bench2drive_metrics.py"
GEN_README = REPO / "benchmark/generation/README.md"


def main() -> None:
    counts = {
        name: len(list((DATA / name).glob("*.xml")))
        for name in ("carla_f", "b2d_c", "b2d_adv")
    }
    assert counts["carla_f"] == 210, counts
    assert counts["b2d_c"] == 150, counts
    assert counts["b2d_adv"] == 15, counts

    metrics = METRICS.read_text()
    assert "from efficiency_smoothness_benchmark import seg_compute_comfort_metric" in metrics
    assert "comfortness(" in metrics

    gen = " ".join(GEN_README.read_text().split())
    for needle in ("130 m route horizon", "3 m waypoint step", "10 m lane-change preparation",
                   "at most 3 chained navigation instructions", "at least 30 m between chained triggers"):
        assert needle in gen, needle

    readme = (REPO / "README.md").read_text()
    assert "CC BY-NC-ND" in readme or "CC-BY-NC-ND" in readme
    assert "Apache" in readme

    print("OK: SafeDriveVLA benchmarks (CPU only).")
    print("  routes:", counts)
    print("  benchmark metrics reuse efficiency_smoothness_benchmark.seg_compute_comfort_metric")
    print("  -> comfort scores inherit the B2D 0.1s/20Hz + yaw-acc + phase-unwrap issues")
    print("  CARLA-F: 130m horizon, 3m step, 10m lane-change prep, max 3 instructions, >=30m triggers")
    print("  data: Bench2Drive CC BY-NC-ND; SafeDriveVLA code Apache-2.0")


if __name__ == "__main__":
    main()
