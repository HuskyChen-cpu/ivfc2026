#!/usr/bin/env python3
"""CPU-only Safe2Drive (S2D) contract check.

Safe2Drive (arXiv 2606.00191) is a 100-scenario safety benchmark aligned with
the Bench2Drive evaluator: 75 work-zone + 10 jaywalking + 15 occluded-VRU
routes. Code/videos are not released. No CARLA/GPU is used.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research")
REPO = ROOT / "repos/ad_models/safe2drive"


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()

    assert d["arxiv"] == "2606.00191"
    assert d["benchmark"] == "Safe2Drive (S2D)"
    assert "Carnegie Mellon" in d["affiliation"]
    assert "perpetual non-exclusive" in d["license"]

    s = d["scenarios"]
    assert s["total"] == 100
    assert s["work_zones"] == 75
    assert s["pedestrian_jaywalking"] == 10
    assert s["occluded_vru"] == 15
    assert s["work_zones"] + s["pedestrian_jaywalking"] + s["occluded_vru"] == 100
    assert s["towns"] == "CARLA Town01-Town10"
    assert s["weather"] == ["clear day", "foggy dusk", "storm night"]
    assert "Bench2Drive" in s["evaluator"] and "Leaderboard 2.0" in s["evaluator"]
    assert s["custom_scenario"] == "StaticWorkzoneRoute (managed background traffic)"
    assert "not fixed-rig 6V" in s["note"]

    m = d["metric"]
    assert m["name"] == "SafeDriving Score (SDS)"
    assert m["formula"] == "SDS = DSsafe x Comfort"
    for component in ("pre-crash braking", "work-zone object contact", "lane-corridor", "smoothness"):
        assert any(component in c for c in m["components"]), component
    assert "not a replacement" in m["purpose"]

    r = d["results"]
    lead = r["lead"]
    assert lead["bench2drive"] == {"ds": 94.70, "sr_pct": 82.10}
    assert lead["s2d"] == {"ds": 39.95, "sr_pct": 37.00, "ds_safe": 36.88, "comfort": 0.321, "sds": 11.85}
    assert lead["work_zones"] == {"ds": 39.11, "sr_pct": 34.67, "collision_pct": 36.00}
    sim = r["simlingo"]
    assert sim["bench2drive"] == {"ds": 85.07, "sr_pct": 67.27}
    assert sim["s2d"] == {"ds": 41.00, "sr_pct": 48.00, "ds_safe": 37.58, "comfort": 0.406, "sds": 15.27}
    assert sim["work_zones"] == {"ds": 33.29, "sr_pct": 40.00, "collision_pct": 45.33}

    br = r["s2d_breakdown"]
    assert br["work_zones"]["routes"] == 75
    assert br["jaywalking"]["routes"] == 10
    assert br["occluded_vru"]["routes"] == 15
    assert br["jaywalking"]["lead_ds"] == 40.64 and br["jaywalking"]["simlingo_ds"] == 55.76
    assert br["occluded_vru"]["lead_ds"] == 43.66 and br["occluded_vru"]["simlingo_ds"] == 69.71

    assert d["code"]["available"] is False
    assert "plan to release" in d["code"]["status"]
    notes = " ".join(d["notes"])
    assert "not a driving model" in notes
    assert "complementary to Fail2Drive" in notes
    assert "B2D aggregate DS hides" in notes
    assert "No code/data released" in notes

    assert "100 common but challenging scenarios" in abstract
    assert "SafeDriving Score" in abstract
    assert "39.95" in abstract and "41.00" in abstract

    print("OK: Safe2Drive contract (CPU only).")
    print("  100 scenarios: 75 work-zone + 10 jaywalking + 15 occluded-VRU")
    print("  B2D-aligned evaluator / CARLA Leaderboard 2.0; SDS metric")
    print("  LEAD 94.70/82.10 -> 39.95/37.00; SimLingo 85.07/67.27 -> 41.00/48.00")
    print("  code/videos not released; no CARLA/GPU")


if __name__ == "__main__":
    main()
