#!/usr/bin/env python3
"""CPU-only DriveSuprim contract check.

DriveSuprim (AAAI 2026, Apache-2.0) is a strong NAVSIM planner. Its paper also
reports Bench2Drive DS 83.02 / SR 60.00, but the official repo is NAVSIM-only:
no `bench2drive/`, `team_code/`, or `carla/` agent, and the checkpoints are
NAVSIM. It is a watchlist/reranking idea, not an S7/S5 candidate.

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research/repos/ad_models/drivesuprim")


def main() -> None:
    readme = (ROOT / "README.md").read_text()
    license_text = (ROOT / "LICENSE").read_text()
    tree = (ROOT / "tree_paths.txt").read_text()
    metrics = (ROOT / "PAPER_METRICS.md").read_text()

    assert "AAAI" in readme
    assert "2506.06659" in readme
    assert "Apache 2.0" in readme or "Apache License" in license_text
    assert "83.1" in readme
    assert "86.0" in readme
    assert "87.1" in readme

    assert "navsim/agents/drivesuprim" in tree
    lower = tree.lower()
    assert "bench2drive" not in lower
    assert "team_code" not in lower
    assert "carla" not in lower

    assert "83.02" in metrics
    assert "60.00" in metrics
    assert "NAVSIM-only" in metrics or "NAVSIM" in metrics

    print("OK: DriveSuprim contract (CPU only).")
    print("  AAAI 2026, Apache-2.0; NAVSIM v1 PDMS 93.5 / v2 EPDMS 87.1")
    print("  paper B2D DS 83.02 / SR 60.00, but repo has no B2D/CARLA agent")
    print("  checkpoints HF alkaid-2000/DriveSuprim (NAVSIM)")
    print("  => watchlist only; not S7/S5; only coarse-to-fine selection idea")


if __name__ == "__main__":
    main()
