#!/usr/bin/env python3
"""CPU-only WZPlanner / WorkZonePlan contract check.

WZPlanner (arXiv 2609.19393) introduces a work-zone dataset and 228
Bench2Drive-format routes. Its advertised code/dataset link is currently 404.
No weights, simulator, CARLA or GPU are used.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research")
REPO = ROOT / "repos/ad_models/wzplanner"


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()

    assert d["arxiv"] == "2609.19393"
    assert "WZPlanner" in d["model"] and "BoundaryFormer" in d["model"]
    assert "Carnegie Mellon" in d["affiliation"]
    assert "perpetual non-exclusive" in d["license"]
    assert "WorkZonePlan" in d["dataset"]

    s = d["dataset_stats"]
    assert s["synthetic_samples"] == 149478
    assert s["real_samples"] == 5178
    assert set(s["annotations"]) == {
        "lane boundaries",
        "work zone boundaries",
        "driving trajectory options",
    }
    assert set(s["modalities"]) == {"camera", "LiDAR"}

    c = d["closed_loop"]
    assert c["scenarios"] == 76
    assert c["weathers"] == 3
    assert c["scenarios"] * c["weathers"] == c["routes"] == 228
    assert c["common_routes"] == 211
    assert "Bench2Drive-format" in c["format"]
    assert "not the official B2D 220" in c["format"]

    r = d["results_211"]
    assert r["BF++_Camera"] == {"DS": 63.0, "RC": 87.3, "SR_pct": 31.3, "collisions": 45}
    assert r["BF++_Camera_LiDAR"] == {"DS": 64.4, "RC": 87.0, "SR_pct": 34.3, "collisions": 47}
    assert r["SimLingo"]["DS"] == 59.3 and r["SimLingo"]["SR_pct"] == 37.4
    assert r["TF++"]["DS"] == 26.1 and r["TF++"]["SR_pct"] == 1.5

    e = d["efficiency"]
    assert e["hardware"] == "NVIDIA RTX 5070 Ti"
    assert e["BF++_Camera"] == {"params_M": 33.5, "latency_ms": 9.6, "fps": 104.5}
    assert e["BF++_Camera_LiDAR"] == {"params_M": 34.77, "latency_ms": 11.3, "fps": 88.2}

    assert d["sensors"]["fixed_rig_6v"] is False
    assert "25.3 x 17.3" in d["sensors"]["real_camera"]
    assert d["code"]["available"] is False
    assert "404" in d["code"]["status"]
    assert "GitHub repository search 0" in d["code"]["status"]

    notes = " ".join(d["notes"])
    assert "not the official B2D 220" in notes
    assert "lower SR" in notes
    assert "404" in notes
    assert "No simulator run" in notes

    assert "149K+" in abstract
    assert "5K+" in abstract
    assert "228 Bench2Drive-format" in abstract

    print("OK: WZPlanner / WorkZonePlan contract (CPU only).")
    print("  work zones; 149,478 synthetic + 5,178 real samples")
    print("  76 scenarios x 3 weather = 228 B2D-format routes; 211 common")
    print("  BF++ 63.0/64.4 DS vs SimLingo 59.3, TF++ 26.1")
    print("  code/dataset link 404; no weights; no CARLA/GPU")


if __name__ == "__main__":
    main()
