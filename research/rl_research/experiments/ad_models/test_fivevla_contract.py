#!/usr/bin/env python3
"""CPU-only FIVE-VLA contract check.

FIVE-VLA (arXiv 2609.18623, NeurIPS 2026) reports B2D 90.95/77.27 with a
641M single-front-camera model, but its repo currently has no code/weights
and the checkpoint is "Coming soon". No CARLA/GPU is used.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research")
REPO = ROOT / "repos/ad_models/fivevla"


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    gh = json.loads((REPO / "github_repo_metadata.json").read_text())
    readme = (REPO / "README.md").read_text()
    abstract = (REPO / "ABSTRACT.md").read_text()

    assert d["arxiv"] == "2609.18623"
    assert d["model"] == "FIVE-VLA"
    assert d["venue"] == "NeurIPS 2026"
    assert "Robert Bosch" in d["affiliation"] and "Five AI" in d["affiliation"]
    assert "no LICENSE file" in d["license"]["repo"]
    assert gh.get("license") is None
    assert "Coming soon" in d["license"]["checkpoint"]

    assert d["code"]["available"] is False
    assert "README.md and one asset" in d["code"]["status"]
    assert "Coming soon" in readme

    a = d["architecture"]
    assert a["total_params_M"] == 641
    assert "98 tokens" in a["vision_encoder"]
    assert a["ram_M"] == 17
    assert a["path_decoder_M"] == 0.6 and a["speed_decoder_M"] == 0.2
    assert "no text/CoT" in a["efficient_mode"]

    s = d["sensors"]
    assert s["bench2drive"] == "front camera only"
    assert s["resolution"] == "448x896"
    assert s["supported_views"] == [1, 4]
    assert s["lidar"] is False
    assert s["fixed_rig_6v"] is False

    o = d["output"]
    assert "1 m" in o["format"] and "0.1 s" in o["format"]
    assert "20 path + 10 speed" in o["b2d_action_queries"]

    b = d["bench2drive"]
    assert b["ds"] == 90.95 and b["sr_pct"] == 77.27
    assert b["mean_ability"] == 78.75
    assert b["ds_gain_vs_simlingo"] == 5.88
    assert b["sr_gain_vs_simlingo"] == 10.0
    assert "LinkVLA 91.01" in b["note"]

    f = d["fail2drive"]
    assert f["in_distribution"] == {"ds": 86.0, "sr_pct": 83.7, "hm": 84.8}
    assert f["generalization"] == {"ds": 77.5, "sr_pct": 67.0, "hm": 71.9}
    assert f["delta_pct"] == {"ds": -9.9, "sr_pct": -20.0, "hm": -15.3}

    e = d["efficiency"]
    assert e["a100_fps"] == 29.96
    assert e["t4_bf16_fps"] == 3.89
    assert e["t4_fp16_fps"] == 14.2
    assert "8-30x" in e["speedup_vs_previous"]

    notes = " ".join(d["notes"])
    assert "77.27" in notes and "73.18" in notes and "70.00" in notes
    assert "slightly below LinkVLA 91.01" in notes
    assert "not fixed-rig 6V" in notes
    assert "No weights downloaded" in notes

    assert "Bench2Drive" in abstract
    assert "641M" in abstract
    assert "98 tokens" in abstract

    print("OK: FIVE-VLA contract (CPU only).")
    print("  641M; 448x896 -> 98 tokens; RAM 17M; single front camera")
    print("  B2D 90.95/77.27; F2D Gen 77.5/67.0")
    print("  29.96 fps A100; 3.89/14.2 fps T4 BF16/FP16")
    print("  no code/weights; checkpoint coming soon; no CARLA/GPU")


if __name__ == "__main__":
    main()
