#!/usr/bin/env python3
"""CPU-only AgentMoT paper/contract check.

AgentMoT (arXiv 2611.30389) reports strong B2D v0.0.3/v0.0.4 results with an
agentic Mixture-of-Transformers, but no code/weights and a 5090 latency estimate.

No code, weights, CARLA, or GPU is used.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research")
REPO = ROOT / "repos/ad_models/agentmot"


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())

    assert d["arxiv"] == "2611.30389"
    assert d["venue"].startswith("arXiv preprint")
    assert d["code"] is None and d["weights"] is None
    assert "code/weights not declared" in d["license"]
    assert "Qwen3-VL-2B" in d["architecture"]
    assert "Mixture-of-Transformers" in d["architecture"]
    assert "front RGB + LiDAR" in d["inputs"]

    b = d["bench2drive"]
    assert b["v0_0_3"] == {"ds": 94.48, "sr_pct": 85.45}
    assert b["v0_0_4"] == {"ds": 92.33, "sr_pct": 82.73}
    assert "PDM-Lite-trained" in b["note"]
    assert "new 220" in b["note"]

    c = d["compute"]
    assert c["router_parameters"] == 837790
    assert c["estimated_ms_per_tick"] == 103.57
    assert c["estimated_from_ms_per_tick"] == 209.25
    assert c["reduction_pct"] == 50.51
    assert "RTX 5090" in c["profile_gpu"]
    assert "excludes" in c["profile_gpu"]

    comparisons = d["comparisons"]
    assert comparisons["LinkVLA_v003"]["ds"] == 91.01
    assert comparisons["LEAD_v004"]["ds"] == 95.59
    assert comparisons["LEAD_v004"]["sr_pct"] == 87.28

    notes = " ".join(d["notes"])
    assert "no public code/weights" in notes
    assert "not fixed-rig 6V" in notes
    assert "RTX 5090" in notes
    assert "PDM-Lite-trained" in notes

    print("OK: AgentMoT paper contract (CPU only).")
    print("  arXiv 2611.30389; Qwen3-VL-2B + world/action experts; no code/weights")
    print("  B2D v0.0.3: 94.48/85.45; v0.0.4: 92.33/82.73")
    print("  LEAD v0.0.4 95.59/87.28 is higher; AgentMoT claim is PDM-Lite subset")
    print("  front RGB+LiDAR+rear RGB; 103.57 ms/tick on RTX 5090, not 3090")
    print("  paper-only watchlist; not S7-deployable")


if __name__ == "__main__":
    main()
