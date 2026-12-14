#!/usr/bin/env python3
"""CPU-only MCL-VLA contract check.

MCL-VLA (arXiv 2612.17896) is a single-front-camera image-only VLA with
multiple-choice trajectory queries. Code/checkpoints are not released.
No weights, simulator, CARLA or GPU are used.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research")
REPO = ROOT / "repos/ad_models/mclvla"


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()

    assert d["arxiv"] == "2612.17896"
    assert d["model"] == "MCL-VLA"
    assert "Valeo.ai" in d["affiliation"]
    assert "perpetual non-exclusive" in d["license"]

    b = d["bench2drive"]
    assert b["ds"] == 92.59 and b["sr_pct"] == 80.76
    assert b["ds_std"] == 0.49 and b["sr_std"] == 2.23
    assert b["protocol"] == "220 routes"
    assert "highest DS/SR among image-only VLAs" in b["note"]

    f = d["fail2drive"]
    assert f["in_distribution"] == {"ds": 86.4, "sr_pct": 83.0, "hm": 84.7}
    assert f["generalization"] == {"ds": 78.5, "sr_pct": 67.0, "hm": 72.3}
    assert f["delta_pct"] == {"ds": -9.2, "sr_pct": -19.3, "hm": -14.6}

    s = d["sensors"]
    assert "1024x512" in s["front_rgb"] and "110" in s["front_rgb"]
    assert s["lidar"] is False
    assert s["fixed_rig_6v"] is False

    assert "644M" in d["architecture"]
    assert "150M" in d["architecture"]
    assert "K=3" in d["architecture"]

    lat = d["latency"]
    assert lat["single_hypothesis_s_per_tick"] == 1.58
    assert lat["k3_s_per_tick"] == 1.64
    assert lat["k3_overhead_pct"] == 3.8
    assert "8x NVIDIA H100" in lat["hardware"]
    assert "far above 1 s" in lat["note"]

    assert d["code"]["available"] is False
    assert "will be released" in d["code"]["status"]
    notes = " ".join(d["notes"])
    assert "not fixed-rig 6V" in notes
    assert "over the 1 s AsyncPolicy age limit" in notes
    assert "No simulator run" in notes

    assert "highest driving score" in abstract
    assert "Fail2Drive" in abstract

    print("OK: MCL-VLA contract (CPU only).")
    print("  B2D 92.59/80.76 image-only; F2D Gen 78.5/67.0")
    print("  single front camera 1024x512 FOV110; 644M params")
    print("  1.58/1.64 s per tick; code/checkpoints unreleased")
    print("  no weights; no CARLA/GPU")


if __name__ == "__main__":
    main()
