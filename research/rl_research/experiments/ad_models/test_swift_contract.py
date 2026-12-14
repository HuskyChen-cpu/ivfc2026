#!/usr/bin/env python3
"""CPU-only SWIFT async world-action contract check.

SWIFT (arXiv 2611.23813) is a two-GPU asynchronous world-action system:
B2D 80.30/56.36 at 109.9 ms foreground latency with six 288x512 cameras.
No code/weights; no CARLA/GPU.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research")
REPO = ROOT / "repos/ad_models/swift"


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()

    assert d["arxiv"] == "2611.23813"
    assert d["model"] == "SWIFT"
    assert "Hello Robotaxi" in d["affiliation"]
    assert "Zhejiang" in d["affiliation"]
    assert "perpetual non-exclusive" in d["license"]
    assert d["code"]["available"] is False
    assert "no public GitHub" in d["code"]["status"]

    a = d["architecture"]
    assert "two-GPU" in a["type"]
    assert "2B Video DiT" in a["background"]
    assert "0.3B Action DiT" in a["foreground"]
    assert "16.97-19.23 ms" in a["freshness_carrier"]
    assert "5.2M" in a["scorer"]
    assert "4.7x" in a["speedup"]
    assert "2x NVIDIA H20" in a["gpus"]

    s = d["sensors"]
    assert "six cameras" in s["bench2drive"]
    assert "288x512" in s["bench2drive"]
    assert "seven cameras" in s["navsim"]
    assert s["lidar"] is False
    assert s["fixed_rig_6v"] is False

    b = d["bench2drive"]
    assert b["ds"] == 80.30 and b["ds_std"] == 0.32
    assert b["sr_pct"] == 56.36 and b["sr_std"] == 0.79
    assert b["emergency_brake_pct"] == 88.33
    assert b["give_way_pct"] == 60.00
    assert b["foreground_latency_ms"] == 109.9
    assert "highest DS among compared camera-only world-action" in b["note"]

    assert d["navsim"]["pdms"] == 94.2
    assert d["navsim"]["latency_ms"] == 198.4
    assert d["transfer"]["waymo_hidden_rfs"] == 8.0050
    assert d["transfer"]["nuscenes_endpoint_error_m"] == 0.54
    assert d["transfer"]["nuscenes_collision_pct"] == 0.03

    notes = " ".join(d["notes"])
    assert "async two-GPU architecture" in notes
    assert "DS is below AlignDrive/SparseDriveV2" in notes
    assert "Two H20 GPUs required" in notes
    assert "No code/weights" in notes

    assert "SWIFT" in abstract
    assert "80.30" in abstract and "109.9" in abstract
    assert "94.2" in abstract

    print("OK: SWIFT async world-action contract (CPU only).")
    print("  2B background Video DiT + 0.3B foreground Action DiT")
    print("  B2D 80.30/56.36 at 109.9 ms; six 288x512 cameras")
    print("  NAVSIM 94.2 PDMS; two H20 GPUs; no code/weights")
    print("  no CARLA/GPU")


if __name__ == "__main__":
    main()
