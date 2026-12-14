#!/usr/bin/env python3
"""CPU-only AutoMoT code/weight contract check.

AutoMoT (ICML 2026, arXiv 2603.14851) has a released B2D agent, checkpoint and
training code, but it is 1V front RGB FOV110 + LiDAR, not fixed-rig 6V.

No weights downloaded, no CARLA/GPU.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research")
REPO = ROOT / "repos/ad_models/automot"


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    hf = json.loads((REPO / "hf_model_metadata.json").read_text())
    agent = (REPO / "mot_b2d_agent.py").read_text()

    assert d["arxiv"] == "2603.14851"
    assert d["venue"] == "ICML 2026"
    assert "missing/null" in d["license"]["github_root"]
    assert d["license"]["hf_weights"] == "apache-2.0"
    assert "undeclared" in d["license"]["nusync_dataset"]

    sib = {s["rfilename"]: s.get("size") for s in hf["siblings"]}
    w = d["hf_weights"]
    assert hf["cardData"]["license"] == "apache-2.0"
    assert hf["gated"] is False
    assert w["model_safetensors_bytes"] == sib["model.safetensors"] == 13441415278
    assert w["total_bytes"] == sum(v for v in sib.values() if v) == 13453009155
    assert abs(w["total_gib"] - 12.53) < 0.01
    for req in ("config.json", "preprocessor_config.json", "bev_config.json"):
        assert req in sib

    s = d["sensors"]
    assert "1024x512" in s["front_rgb"] and "FOV110" in s["front_rgb"]
    assert "LiDAR" in s["lidar"] or "ray_cast" in s["lidar"]
    assert s["fixed_rig_6v"] is False
    assert "1024" in agent and "512" in agent and "110" in agent
    assert "sensor.lidar.ray_cast" in agent

    b = d["bench2drive"]
    assert b["official"] == {"ds": 87.34, "sr_pct": 70.00}
    assert b["agentmot_table_automot_plus"] == {"ds": 89.42, "sr_pct": 74.09, "note": "different AutoMoT+ variant; not the official AutoMoT result"}
    assert "does not pin" in b["protocol"]

    assert "torch 2.7.1" in d["environment"]
    assert "single 80GB" in d["environment"]
    notes = " ".join(d["notes"])
    assert "not the 89.42/74.09" in notes
    assert "1V 1024x512 FOV110" in notes
    assert "13.44 GB" in notes
    assert "no weights downloaded" in notes

    print("OK: AutoMoT code/weight contract (CPU only).")
    print("  ICML 2026; B2D agent + 13.44 GB checkpoint + training code")
    print("  official B2D 87.34/70.00; AutoMoT+ 89.42/74.09 is a different row")
    print("  1x front RGB 1024x512 FOV110 + LiDAR; not fixed-rig 6V")
    print("  HF weights Apache-2.0; GitHub root LICENSE missing; NuSync license undeclared")
    print("  3090 VRAM/activation untested; no weights/CARLA/GPU")


if __name__ == "__main__":
    main()
