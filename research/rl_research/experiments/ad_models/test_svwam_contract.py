#!/usr/bin/env python3
"""CPU-only SV-WAM contract check.

SV-WAM (arXiv 2609.03602) is a 6V NAVSIMv2 world-action model with training-only
future-video supervision and action-only inference. No code/weights; no CARLA.
"""
from __future__ import annotations

import json
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/svwam")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()

    assert d["arxiv"] == "2609.03602"
    assert d["model"] == "SV-WAM"
    assert "Chinese Academy of Sciences" in d["affiliation"]
    assert "Changan" in d["affiliation"]
    assert "perpetual non-exclusive" in d["license"]
    assert d["code"]["available"] is False
    assert "no public code/checkpoint" in d["code"]["status"]

    a = d["architecture"]
    assert "surround-view" in a["type"]
    assert "training supervision" in a["video_supervision"]
    assert "action-centered causal mask" in a["causal_mask"]
    assert "video branch discarded" in a["inference"]
    assert "Wan2.2-TI2V-5B" in a["backbone"]
    assert "drivable-area" in a["regularizer"]

    s = d["sensors"]
    assert s["views"] == 6
    assert "448x224" in s["resolution"]
    assert "4-frame" in s["history"]
    assert s["lidar"] is False
    assert s["fixed_rig_6v"] is False

    n = d["navsimv2"]
    assert n["epdms_c6"] == 91.0
    assert n["epdms_c3"] == 90.5
    assert n["epdms_c1"] == 89.3
    assert n["latency_ms_h20"] == 342

    assert d["nuscenes"]["zero_shot"] is True
    assert d["nuscenes"]["average_l2_m"] == 0.89
    assert d["nuscenes"]["average_collision_pct"] == 0.16

    notes = " ".join(d["notes"])
    assert "6V NAVSIMv2" in notes
    assert "342 ms on H20" in notes
    assert "No code/weights" in notes
    assert "No CARLA/GPU run" in notes

    assert "six-camera" in abstract
    assert "action-centered causal mask" in abstract
    assert "drivable-area" in abstract

    print("OK: SV-WAM contract (CPU only).")
    print("  6V NAVSIMv2; training-only future video; action-only inference")
    print("  EPDMS 91.0 (C×6); 342 ms H20; nuScenes 0.89 m/0.16%")
    print("  no code/weights; not CARLA/B2D; no GPU")


if __name__ == "__main__":
    main()
