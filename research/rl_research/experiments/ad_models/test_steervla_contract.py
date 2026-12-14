#!/usr/bin/env python3
"""CPU-only SteerVLA / Bench2Drive-LongTail contract check.

SteerVLA (arXiv 2602.08440) is a hierarchical VLM->language->VLA system:
B2D 90.71/73.64, long-tail 91.91 vs SimLingo 83.87. No code/weights.
No CARLA/GPU.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research")
REPO = ROOT / "repos/ad_models/steervla"


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()

    assert d["arxiv"] == "2602.08440"
    assert d["model"] == "SteerVLA"
    assert any("Stanford" in a for a in d["affiliations"])
    assert any("Berkeley" in a for a in d["affiliations"])
    assert "perpetual non-exclusive" in d["license"]
    assert d["code"]["available"] is False
    assert "no code/checkpoint" in d["code"]["status"]

    a = d["architecture"]
    assert "InternVL2-1B" in a["high_level"] and "reasoning" in a["high_level"]
    assert "InternVL2-1B" in a["low_level"] and "waypoint" in a["low_level"]
    assert "language" in a["interface"]

    s = d["sensors"]
    assert s["inputs"][0] == "front-view camera"
    assert s["lidar"] is False
    assert s["fixed_rig_6v"] is False

    b = d["bench2drive"]
    assert b["ds"] == 90.71 and b["sr_pct"] == 73.64
    assert b["simlingo"] == {"ds": 85.94, "sr_pct": 66.82}
    assert b["delta_ds"] == 4.77

    lt = d["bench2drive_longtail"]
    assert lt["categories"] == 11
    assert lt["routes"] == 80
    assert lt["steervla_ds"] == 91.91 and lt["simlingo_ds"] == 83.87
    assert lt["delta_ds"] == 8.04
    assert lt["per_category_ds"]["Construction Zone"] == {"routes": 10, "simlingo": 62.66, "steervla": 96.50}
    assert lt["per_category_ds"]["Traffic Accident"] == {"routes": 10, "simlingo": 68.91, "steervla": 86.33}
    assert lt["per_category_ds"]["Blocked Intersection"] == {"routes": 5, "simlingo": 76.86, "steervla": 100.00}
    assert sum(v["routes"] for v in lt["per_category_ds"].values()) == 80

    lat = d["latency"]
    assert lat["gpu"] == "NVIDIA L40"
    assert lat["inference_latency_s"] == 2.51
    assert lat["control_hz"] == 20

    notes = " ".join(d["notes"])
    assert "hierarchical VLM->language->VLA" in notes
    assert "Construction zone 96.50" in notes
    assert "No code/weights" in notes
    assert "No CARLA/GPU run" in notes

    assert "SteerVLA" in abstract
    assert "4.77" in abstract and "8.04" in abstract

    print("OK: SteerVLA / Bench2Drive-LongTail contract (CPU only).")
    print("  hierarchical InternVL2-1B VLM -> language -> VLA")
    print("  B2D 90.71/73.64; long-tail 91.91 vs 83.87 (+8.04)")
    print("  80 routes/11 categories; construction 96.50 vs 62.66")
    print("  2.51 s L40; 20 Hz claim; no code/weights; no CARLA/GPU")


if __name__ == "__main__":
    main()
