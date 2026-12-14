#!/usr/bin/env python3
"""CPU-only ReCogDrive contract check.

ReCogDrive (ICLR 2026, Apache-2.0) is a 2B/8B VLM + diffusion planner with
DiffGRPO. NAVSIM code/weights are public, but the README explicitly says the
Bench2Drive training/closed-loop pipeline is **unreleased**. B2D 71.36/45.45 is
paper-only. It is a watchlist model, not an S7/S5 candidate.

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research/repos/ad_models/recogdrive")


def main() -> None:
    readme = (ROOT / "README.md").read_text()
    license_text = (ROOT / "LICENSE").read_text()
    tree = (ROOT / "tree_paths.txt").read_text()
    metrics = (ROOT / "PAPER_METRICS.md").read_text()

    assert "ICLR" in readme and "2026" in readme
    assert "2506.08052" in readme
    assert "Apache License" in license_text
    assert "90.8" in readme
    assert "71.36" in readme and "45.45" in readme
    assert "Bench2Drive training and closed-loop evaluation pipeline remains unreleased" in readme

    assert "navsim/agents/recogdrive" in tree
    lower = tree.lower()
    assert "bench2drive" not in lower
    assert "team_code" not in lower
    assert "carla" not in lower

    assert "71.36" in metrics and "45.45" in metrics
    assert "unreleased" in metrics.lower()
    assert "NAVSIM" in metrics

    print("OK: ReCogDrive contract (CPU only).")
    print("  ICLR 2026, Apache-2.0; 2B/8B VLM + diffusion planner + DiffGRPO")
    print("  NAVSIM RL PDMS 90.8 (2B) / 90.4 (8B); IL 86.5")
    print("  paper B2D DS 71.36 / SR 45.45, but B2D pipeline is unreleased")
    print("  no bench2drive/team_code/carla; only NAVSIM code/weights")
    print("  => watchlist only; not S7/S5")


if __name__ == "__main__":
    main()
