#!/usr/bin/env python3
"""CPU-only LVDrive contract check (paper-only watchlist).

LVDrive (arXiv 2605.22089) is a camera-only VLA built on ORION stage-1 weights.
It reports B2D 80.71/58.26 but has no public code/weights and is below the
deployable 6V candidates. This test only checks the recorded facts; it does not
run a model.

No CARLA, GPU, weights, or network.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research/repos/ad_models/lvdrive")
FACTS = ROOT / "FACTS.json"


def main() -> None:
    d = json.loads(FACTS.read_text())

    assert d["method"] == "LVDrive"
    assert d["arxiv"] == "2605.22089"
    assert "no public code/weights" in d["code_status"]
    assert "unknown" in d["license"]

    b = d["b2d"]
    assert b["ds"] == 80.71 and b["sr"] == 58.26
    assert b["modality"] == "C (camera-only)" and b["scheme"] == "IL"
    assert b["efficiency"] == 155.77 and b["comfort"] == 14.34
    assert b["mean_ability"] == 54.90

    assert d["training"]["gpus"].startswith("32x NVIDIA H20")
    assert "ORION" in d["training"]["init"]

    comp = d["comparison"]
    assert b["ds"] > comp["ORION"]["ds"] and b["sr"] > comp["ORION"]["sr"]
    assert b["ds"] > comp["MindDrive"]["ds"] and b["sr"] > comp["MindDrive"]["sr"]
    for name in ("HiP-AD", "AlignDrive", "SparseDriveV2"):
        assert comp[name]["ds"] > b["ds"]
        assert comp[name]["sr"] > b["sr"]

    print("OK: LVDrive paper contract (CPU only).")
    print("  arXiv 2605.22089; camera-only VLA; ORION stage-1 init")
    print(f"  B2D: {b['ds']:.2f}/{b['sr']:.2f}, efficiency {b['efficiency']:.2f}, comfort {b['comfort']:.2f}")
    print(f"  mean ability {b['mean_ability']:.2f}; trained on {d['training']['gpus']}")
    print("  no public code/weights; exact FOV/camera pose not released")
    print("  below SparseDriveV2/AlignDrive/HiP-AD; watchlist only")


if __name__ == "__main__":
    main()
