#!/usr/bin/env python3
"""CPU-only GeRo contract check (paper-only watchlist).

GeRo (NeurIPS 2026, arXiv 2601.11475) has no public code/weights found and a
CC BY-NC-ND 4.0 paper license. It is not an S7/S5 candidate. This test only
checks the recorded facts and the B2D/latency comparison; it does not run any
model.

No CARLA, GPU, weights, or network.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research/repos/ad_models/gero")
FACTS = ROOT / "FACTS.json"


def main() -> None:
    d = json.loads(FACTS.read_text())

    assert d["method"] == "GeRo"
    assert d["venue"] == "NeurIPS 2026"
    assert d["arxiv"] == "2601.11475"
    assert "CC BY-NC-ND" in d["license"]
    assert "no public code" in d["code_status"]

    b2d = d["b2d"]
    off = b2d["GeRo (ORION)"]
    on = b2d["GeRo (ORION) + inference rollout"]
    assert off["ds"] == 81.90 and off["sr"] == 60.10
    assert on["ds"] == 85.70 and on["sr"] == 63.90
    assert on["ds"] > off["ds"] and on["sr"] > off["sr"]
    assert on["s_per_frame"] / off["s_per_frame"] > 3.0
    assert on["s_per_frame"] > 0.1  # 10 Hz budget is 0.1 s/frame

    comp = d["comparison"]
    for name in ("SparseDriveV2", "AlignDrive", "HiP-AD"):
        assert comp[name]["ds"] > off["ds"]
        assert comp[name]["sr"] > off["sr"]

    dd = b2d["GeRo (ORION) double-dagger"]
    assert dd["ds"] == 87.20 and dd["sr"] == 68.80
    assert "verif" in dd["note"].lower()

    print("OK: GeRo paper contract (CPU only).")
    print("  NeurIPS 2026, arXiv 2601.11475; license CC BY-NC-ND 4.0")
    print("  no public code/weights found; paper-only watchlist")
    print(f"  B2D GeRo (ORION): {off['ds']:.2f}/{off['sr']:.2f}, {off['s_per_frame']:.3f} s/frame")
    print(f"  B2D + rollout:    {on['ds']:.2f}/{on['sr']:.2f}, {on['s_per_frame']:.3f} s/frame")
    print("  rollout latency is 3.1x and >100 ms/frame -> not 10 Hz")
    print("  below SparseDriveV2/AlignDrive/HiP-AD in DS and SR")
    print("  => watchlist only; not S7/S5")


if __name__ == "__main__":
    main()
