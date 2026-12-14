#!/usr/bin/env python3
"""CPU-only GeoAuto paper/contract check.

GeoAuto (arXiv 2612.15210) supervises geometry at the output level and stays
camera-only at inference. It reports B2D DS 79.69 / SR 50.91 on the official
220 routes (the paper does not pin old 220 vs 0.0.4 val), but has no public
code/weights and is below AlignDrive/SparseDriveV2.

This test only checks the recorded facts; no paper PDF, code, weights, CARLA,
or GPU is used.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research")
REPO = ROOT / "repos/ad_models/geoauto"


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())

    assert d["arxiv"] == "2612.15210"
    assert d["venue"].startswith("arXiv preprint")
    assert d["base_model"].startswith("Qwen3-VL-2B")
    assert "544x960" in d["input"]
    assert "camera-only at inference" in d["input"]
    assert "per-pixel metric point map" in d["method"]
    assert "class-agnostic occupancy" in d["method"]

    b2d = d["bench2drive"]
    assert b2d["avg_l2_m"] == 0.63
    assert b2d["ds"] == 79.69
    assert b2d["sr_pct"] == 50.91
    assert b2d["efficiency"] == 200.10
    assert b2d["comfort"] == 8.97
    assert "official 220" in b2d["protocol"]
    assert "does not pin" in b2d["protocol"]

    assert d["code"] is None and d["weights"] is None
    assert "no public code" in " ".join(d["notes"]).lower()
    assert "below SparseDriveV2" in " ".join(d["notes"])
    assert "does not pin" in " ".join(d["notes"])

    cmp = d["comparisons_in_paper_table"]
    assert cmp["UniDriveVLA"]["ds"] == 78.37
    assert cmp["ORION"]["sr_pct"] == 54.62
    assert cmp["SparseDriveV2"]["ds"] == 89.15
    assert cmp["AlignDrive"]["sr_pct"] == 73.18

    print("OK: GeoAuto paper contract (CPU only).")
    print("  arXiv 2612.15210; Qwen3-VL-2B; surround views 544x960; camera-only inference")
    print("  B2D official 220 (unpinned): DS 79.69 / SR 50.91 / L2 0.63 / Comf 8.97")
    print("  no public code/weights; below AlignDrive 89.07 and SparseDriveV2 89.15")
    print("  output-level geometry: no inference overhead; watchlist only")


if __name__ == "__main__":
    main()
