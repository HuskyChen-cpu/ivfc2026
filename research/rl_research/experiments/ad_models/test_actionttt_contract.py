#!/usr/bin/env python3
"""CPU-only ActionTTT contract check.

ActionTTT (arXiv 2612.11112) is a geometry-grounded test-time training plug-in
for driving action models. It reports B2D 97.07/89.6 with a BridgeDrive
backbone, but has no public code/weights. No CARLA/GPU is used.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research")
REPO = ROOT / "repos/ad_models/actionttt"


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()

    assert d["arxiv"] == "2612.11112"
    assert d["method"] == "ActionTTT"
    assert "Bosch Research" in d["affiliation"]
    assert "perpetual non-exclusive" in d["license"]

    b = d["bench2drive"]
    assert b["protocol"] == "220 closed-loop routes"
    assert b["backbone"] == "BridgeDrive"
    assert b["modalities"] == "camera + LiDAR"
    assert b["ds"] == 97.07 and b["sr_pct"] == 89.6
    assert b["latency_ms"] == 256.2
    assert b["hardware"] == "one NVIDIA B300"
    assert b["reproduced_baselines"]["TFv6"] == {"ds": 95.70, "sr_pct": 87.4}
    assert b["reproduced_baselines"]["BridgeDrive"] == {"ds": 95.83, "sr_pct": 87.9}

    assert d["navsim"] == {"camera_lidar_pdms": 94.8, "camera_only_pdms": 94.2}
    for backbone in ("DiffusionDrive", "DrivoR", "Qwen-Drive-1.0-RL", "SimWAM-RL", "BridgeDrive"):
        assert backbone in d["backbones"]
    assert "gradient step per frame" in d["method_summary"]
    assert "DepthTTT" in d["method_summary"] and "PointAhead" in d["method_summary"]

    assert d["code"]["available"] is False
    assert "no public GitHub" in d["code"]["status"]
    notes = " ".join(d["notes"])
    assert "not a standalone driving model" in notes
    assert "below privileged LEAD" in notes
    assert "3090 latency/VRAM untested" in notes
    assert "No CARLA/GPU run" in notes

    assert "state-of-the-art performance" in abstract
    assert "Bench2Drive" in abstract
    assert "test-time training" in abstract

    print("OK: ActionTTT contract (CPU only).")
    print("  B2D 220 closed-loop: 97.07/89.6 (BridgeDrive backbone)")
    print("  256.2 ms/frame on one B300; camera+LiDAR")
    print("  test-time trajectory head; 5 backbones")
    print("  no code/weights; no CARLA/GPU")


if __name__ == "__main__":
    main()
