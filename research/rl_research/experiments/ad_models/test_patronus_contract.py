#!/usr/bin/env python3
"""CPU-only Patronus architecture/audit contract check.

Patronus (arXiv 2611.38400) is a hybrid neuro-symbolic architecture: TONY
deterministic safety layer + asynchronous 10B Alpamayo 1.5 VLA. The paper
reports a 36-episode CARLA audit, not Bench2Drive metrics. No code/weights.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research")
REPO = ROOT / "repos/ad_models/patronus"


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()

    assert d["arxiv"] == "2611.38400"
    assert "Patronus" in d["architecture"]
    assert "Texas A&M" in d["affiliation"]
    assert d["authors"] == ["Meghna Pal"]
    assert "perpetual non-exclusive" in d["license"]
    assert d["code"]["available"] is False
    assert "no public GitHub" in d["code"]["status"]

    c = d["components"]
    assert "TONY" in c and "deterministic" in c["TONY"]
    assert "JARVIS" in c and "Alpamayo 1.5" in c["JARVIS"]
    assert "Dr_STRANGE" in c and "under development" in c["Dr_STRANGE"]
    assert "six tiers" in c["safety_hierarchy"]
    assert "deadlock" in c["escalation_controller"]

    v = d["vla"]
    assert "10B" in v["model"]
    assert "4-bit NF4" in v["quantization"]
    assert v["trajectory_horizon_s"] == 6.4
    assert v["latency_s"] == {"min": 8.4, "max": 24.0, "median": 10.9, "mean": 10.9}

    a = d["carla_audit"]
    assert a["carla"] == "0.9.15, synchronous mode, 0.05 s step (20 Hz)"
    assert a["map_weather"] == "Town01, clear noon"
    assert a["episodes"] == 36
    assert a["control_ticks"] == 39207
    assert a["tier1_activations"] == 4 and a["tier1_ticks"] == 11
    assert a["tier2_activations"] == 1 and a["tier2_ticks"] == 213
    assert a["simulated_time_min"] == 32.7
    assert a["real_time_factor"] == 0.49
    assert a["episodes_with_collision"] == 4
    assert a["menu_candidates"]["MAINTAIN"] == {"ticks": 35607, "pct": 90.8}
    assert a["menu_candidates"]["EMERGENCY_STOP"] == {"ticks": 2537, "pct": 6.5}
    assert a["escalations"] == 8 and a["escalations_executing"] == 3
    assert a["requesting_ticks_pct"] == 22.9
    assert a["veto_requests"] == 0
    assert a["gpu"].startswith("NVIDIA RTX 5080 16 GB")
    assert "not a benchmark result" in a["note"]
    assert "no Bench2Drive DS/SR" in a["note"]

    notes = " ".join(d["notes"])
    assert "architecture/safety paper" in notes
    assert "8.4-24 s per call" in notes
    assert "veto never triggered" in notes
    assert "No CARLA/GPU run" in notes

    assert "IRONMAN" in abstract
    assert "10B" in abstract
    assert "39,207" in abstract

    print("OK: Patronus architecture/audit contract (CPU only).")
    print("  TONY deterministic safety + asynchronous Alpamayo 1.5 10B")
    print("  4-bit NF4, ~7.6 GB, 8.4-24.0 s/call (median 10.9 s)")
    print("  36 episodes / 39,207 ticks; 4 collisions; MAINTAIN 90.8%")
    print("  no code/weights; no Bench2Drive DS/SR; no CARLA/GPU")


if __name__ == "__main__":
    main()
