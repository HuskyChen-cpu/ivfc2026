#!/usr/bin/env python3
"""CPU-only PACR code/benchmark contract check.

PACR (arXiv 2612.03194) is an Apache-2.0 plug-and-play loss plus the
Bench2Drive-PACR 880-episode vehicle/friction benchmark. No weights or
CARLA/GPU are used.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research")
REPO = ROOT / "repos/ad_models/pacr"


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    hf = json.loads((REPO / "hf_model_metadata.json").read_text())
    loss = (REPO / "pacr_loss.py").read_text()
    readme = (REPO / "README.md").read_text()
    bench = (REPO / "Bench2Drive-PACR_README.md").read_text()

    assert d["arxiv"] == "2612.03194"
    assert "Physics-Aware" in d["method"]
    assert "University of Macau" in d["affiliation"]
    assert d["license"] == {
        "pacr_repo": "Apache-2.0",
        "benchmark_repo": "Apache-2.0",
        "hf_weights": "Apache-2.0 (card license apache-2.0)",
    }
    assert d["code"]["available"] is True
    assert "lensfa-lzd/PACR" in d["code"]["pacr_repo"]
    assert "lensfa-lzd/Bench2Drive-PACR" in d["code"]["benchmark_repo"]

    api = d["loss_api"]
    assert "pacr_loss" in api["function"]
    assert "[..., P, 2]" in api["input"]
    assert "P >= 4" in api["input"]
    assert "omit current pose" in api["input"]
    assert "six future waypoints" in api["diffad_usage"]

    assert "def pacr_loss" in loss
    assert "[..., P, 2]" in loss or "P, 2" in loss
    assert "at least four future points" in loss
    assert "vehicle=\"passenger\"" in loss or "vehicle=\"passenger\"" in readme
    assert "pacr_loss(xy" in readme
    assert "at least four equally spaced points" in readme

    w = d["hf_weights"]
    sib = {s["rfilename"]: s.get("size") for s in hf["siblings"]}
    assert hf["cardData"]["license"] == "apache-2.0"
    assert hf["gated"] is False
    assert w["total_bytes"] == sum(v for v in sib.values() if v) == 4370952585
    assert abs(w["total_gib"] - 4.07) < 0.01
    assert w["checkpoints"]["DiffAD/diffad-fm.pt"] == sib["DiffAD/diffad-fm.pt"] == 2185466682
    assert w["checkpoints"]["DiffAD/diffad-fm-pacr.pt"] == sib["DiffAD/diffad-fm-pacr.pt"] == 2185470852

    b = d["benchmark"]
    assert b["episodes_per_model"] == 880
    assert b["episode_formula"] == "220 routes x 4 vehicle platforms"
    assert b["vehicles"] == [
        "micro (Microlino)",
        "passenger (Lincoln MKZ)",
        "performance (Mercedes Coupe)",
        "van (Mercedes Sprinter)",
    ]
    assert b["friction_multipliers"] == {
        "clear": 1.00,
        "light_rain": 0.75,
        "light_moderate_rain": 0.55,
        "heavy_rain": 0.35,
    }
    assert b["friction_multipliers"]["heavy_rain"] == 0.35
    assert "not the official" in b["note"]
    assert "220 routes" in bench and "four ego vehicles" in bench
    assert "0.9.15" in bench
    assert "RTX 3090" in bench

    env = d["environment"]
    assert env["python"] == "3.8.20"
    assert env["torch"] == "2.4.1+cu118"
    assert env["torchvision"] == "0.19.1+cu118"
    assert env["cuda"] == "11.8"
    assert env["carla"] == "0.9.15"
    assert env["reference_gpu"] == "RTX 3090 24 GiB"

    r = d["results_diffad"]
    assert r["van"]["baseline"]["ds"] == 38.11 and r["van"]["pacr"]["ds"] == 43.33
    assert r["van"]["baseline"]["sr_pct"] == 8.2 and r["van"]["pacr"]["sr_pct"] == 16.4
    assert r["micro"]["baseline"]["ds"] == 68.09 and r["micro"]["pacr"]["ds"] == 70.36
    assert r["passenger"]["pacr"]["pvr"] == 58.0
    assert r["performance"]["pacr"]["pvr"] == 36.0

    notes = " ".join(d["notes"])
    assert "plug-and-play loss" in notes
    assert "not the standard B2D 0.0.4 220 leaderboard" in notes
    assert "RTX 3090 24 GiB" in notes
    assert "No weights downloaded" in notes

    print("OK: PACR code/benchmark contract (CPU only).")
    print("  Apache-2.0 loss + Bench2Drive-PACR; 880 episodes = 220 x 4 vehicles")
    print("  pacr_loss: [...,P,2], P>=4; 6 waypoints in DiffAD; CPU/GPU")
    print("  CARLA 0.9.15; Python 3.8.20; torch 2.4.1+cu118; RTX 3090")
    print("  DiffAD Van 38.11/8.2 -> 43.33/16.4; no CARLA/GPU run")


if __name__ == "__main__":
    main()
