#!/usr/bin/env python3
"""CPU-only AnchorVLA contract check.

AnchorVLA (arXiv 2607.03182) reports B2D 89.92/77.28 at 74 ms latency with
a single front-view camera. No code/weights are released. No CARLA/GPU.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research")
REPO = ROOT / "repos/ad_models/anchorvla"


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()

    assert d["arxiv"] == "2607.03182"
    assert d["model"] == "AnchorVLA"
    assert "Tsinghua" in d["affiliation"]
    assert "Meituan" in d["affiliation"]
    assert "perpetual non-exclusive" in d["license"]
    assert d["code"]["available"] is False
    assert "no public GitHub" in d["code"]["status"]

    a = d["architecture"]
    assert "InternVL2-1B" in a["backbone"]
    assert "InternViT-300M" in a["backbone"] and "Qwen2-0.5B" in a["backbone"]
    assert "K=100" in a["DAAR"] and "M=6" in a["DAAR"]
    assert "2 Euler steps" in a["DARF"]
    assert "20 spatial waypoints" in a["direction_output"]
    assert "10 future ego waypoints" in a["velocity_output"]
    assert a["latency_ms"] == 74
    assert "251.14 is efficiency" in a["latency_note"]

    s = d["sensors"]
    assert "front-view camera" in s["inputs"][0]
    assert s["lidar"] is False
    assert s["fixed_rig_6v"] is False

    b = d["bench2drive"]
    assert b["ds"] == 89.92 and b["sr_pct"] == 77.28
    assert b["efficiency"] == 251.14 and b["comfort"] == 28.94
    assert b["latency_ms"] == 74
    assert b["comparison"]["LinkVLA"] == {"ds": 91.01, "sr_pct": 74.55}
    assert b["comparison"]["BridgeDrive"] == {"ds": 87.99, "sr_pct": 74.99}
    assert b["comparison"]["SimLingo"] == {"ds": 85.07, "sr_pct": 67.27}
    assert b["comparison"]["SimLingo_AR"] == {"ds": 89.57, "sr_pct": 73.18, "latency_ms": 361}

    assert "8x A100" in d["training"]["DAAR"]
    assert "4x A100" in d["training"]["DARF"]

    notes = " ".join(d["notes"])
    assert "strong 1V candidate" in notes
    assert "20 direction waypoints + 10 velocity" in notes
    assert "not fixed-rig 6V" in notes
    assert "No code/weights" in notes
    assert "No CARLA/GPU run" in notes

    assert "AnchorVLA" in abstract
    assert "89.92" in abstract and "77.28" in abstract
    assert "77.28" in abstract

    print("OK: AnchorVLA contract (CPU only).")
    print("  InternVL2-1B; DAAR K=100/M=6; DARF 2 Euler steps")
    print("  B2D 89.92/77.28; latency 74 ms; output 20+10 waypoints")
    print("  single front camera; not fixed-rig 6V")
    print("  no code/weights; no CARLA/GPU")


if __name__ == "__main__":
    main()
