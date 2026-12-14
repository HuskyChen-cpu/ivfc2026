#!/usr/bin/env python3
"""CPU-only CurbDrive paper/contract check.

CurbDrive (arXiv 2612.01597) is a lightweight plug-in safety adaptation for a
frozen Orion-Lite planner. It reports B2D 220-route gains, but code/weights are
not released and the base Orion-Lite license is undeclared.

No code, weights, CARLA, or GPU is used.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research")
REPO = ROOT / "repos/ad_models/curbdrive"


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())

    assert d["arxiv"] == "2612.01597"
    assert d["venue"].startswith("arXiv preprint")
    assert "University of Science and Technology Beijing" in d["authors_affiliations"]
    assert d["code"] is None and d["weights"] is None
    assert "code/weights not declared" in d["license"]
    assert d["base"].startswith("Orion-Lite")
    assert "freeze layers 1-4" in d["method"]
    assert "15% relative norm cap" in d["method"]

    b = d["bench2drive"]
    assert "does not pin" in b["protocol"]
    assert b["traffic_seed"] == 0
    assert b["eval_seed"] == 90017
    assert b["orion_lite_reported"] == {"ds": 80.6, "sr_pct": 55.5}
    assert b["orion_lite_paired_strict"] == {"ds": 78.34, "strict_sr_pct": 50.45}

    c = b["curbdrive"]
    assert c["ds"] == 82.49
    assert c["strict_sr_pct"] == 58.18
    assert c["ds_gain"] == 4.15
    assert c["strict_sr_gain_pp"] == 7.73
    assert (c["collisions_before"], c["collisions_after"]) == (104, 81)
    assert c["collision_reduction_pct"] == 22.1

    o = d["overhead"]
    assert o == {"extra_params_pct": 0.995, "latency_pct": 2.32, "peak_memory_pct": 1.28}
    assert "54-route" in d["ablation"]
    assert "no repo/link found now" in " ".join(d["notes"])
    assert "Orion-Lite" in " ".join(d["notes"])

    print("OK: CurbDrive paper contract (CPU only).")
    print("  arXiv 2612.01597; Orion-Lite plug-in; code/weights not released")
    print("  B2D official 220 (unpinned): Orion-Lite 78.34/50.45 -> 82.49/58.18 Strict SR")
    print("  +4.15 DS / +7.73 pp SR / collisions 104->81 / +2.32% latency")
    print("  base Orion-Lite license undeclared; fixed-rig compatibility unverified")
    print("  watchlist / future safety plug-in only")


if __name__ == "__main__":
    main()
