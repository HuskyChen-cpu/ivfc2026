#!/usr/bin/env python3
"""CPU-only DRIFT contract check.

DRIFT (arXiv 2611.24719) is a 255M/120M runtime-flexible front-camera model
with B2D 97.03/89.39. Its repo currently has only a README; no code/weights.
No CARLA/GPU is used.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research")
REPO = ROOT / "repos/ad_models/drift"


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    gh = json.loads((REPO / "github_repo_metadata.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    readme = (REPO / "README.md").read_text()

    assert d["arxiv"] == "2611.24719"
    assert d["model"] == "DRIFT"
    assert "Technical University of Munich" in d["affiliation"]
    assert "BMW" in d["affiliation"]
    assert "no LICENSE file" in d["license"]["repo"]
    assert gh.get("license") is None
    assert d["code"]["available"] is False
    assert "only a short README" in d["code"]["status"]
    assert len(readme) < 300

    a = d["architecture"]
    assert a["params_with_lm_M"] == 255
    assert a["params_without_lm_M"] == 120
    assert "SmolLM2-135M" in a["lm"]
    assert "surrogate" in a["surrogate_reasoning"]
    assert "RR=2" in a["runtime_reasoning_rate"]
    assert "8x NVIDIA H100" in a["training"]

    s = d["sensors"]
    assert s["bench2drive"] == "front camera only"
    assert s["lidar"] is False
    assert s["fixed_rig_6v"] is False
    assert "front camera" in s["inputs"]

    b = d["bench2drive"]
    assert b["with_lm"] == {"ds": 97.03, "ds_std": 0.09, "sr_pct": 89.39, "sr_std": 0.95}
    assert b["without_lm"] == {"ds": 95.97, "ds_std": 0.65, "sr_pct": 86.52, "sr_std": 1.60}
    assert b["reasoning_rate_best"] == 2
    assert b["mean_over_runs"] == 3
    assert "LinkVLA 91.01/74.55" in b["note"]

    n = d["navsim"]
    assert n["without_lm"] == {"params_M": 125, "pdms": 87.4, "epdms": 32.5, "alpasim": 89.5}
    assert n["with_lm"] == {"params_M": 260, "pdms": 87.3, "epdms": 32.8, "alpasim": 89.5}

    lat = d["latency_jetson_agx_orin"]
    assert lat["without_lm"] == {"params_M": 120, "latency_ms": 35.07, "fps": 28.52, "gpu_mem_gib": 0.48, "gflops": 150.6, "ds": 96.07}
    assert lat["with_lm_rr1"] == {"params_M": 255, "latency_ms": 172.03, "fps": 5.81, "gpu_mem_gib": 1.69, "gflops": 308.5, "ds": 96.03}
    assert lat["runtime_switching_gib"] == 1.69

    notes = " ".join(d["notes"])
    assert "strong 1V candidate" in notes
    assert "not released" in notes
    assert "No weights downloaded" in notes

    assert "Bench2Drive" in abstract or "Bench2Drive" in abstract
    assert "97.03" in abstract and "89.39" in abstract
    assert "runtime" in abstract.lower()

    print("OK: DRIFT contract (CPU only).")
    print("  255M with LM / 120M without; SmolLM2-135M; front camera only")
    print("  B2D 97.03/89.39 with LM; 95.97/86.52 without LM")
    print("  Jetson AGX Orin 35.07 ms/28.52 FPS without LM")
    print("  repo README only; no code/weights; no CARLA/GPU")


if __name__ == "__main__":
    main()
