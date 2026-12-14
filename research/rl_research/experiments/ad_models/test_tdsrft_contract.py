#!/usr/bin/env python3
"""CPU-only TD-SRFT contract check.

TD-SRFT (arXiv 2612.17955) is a takeover-driven single-stage post-training
method; SimLingo improves to B2D 91.41/77.78. No code/weights are released.
No CARLA/GPU is used.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research")
REPO = ROOT / "repos/ad_models/tdsrft"


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()

    assert d["arxiv"] == "2612.17955"
    assert d["method"] == "TD-SRFT"
    assert d["venue"] == "AAAI 2027 (per PDF copyright notice)"
    assert "Institute of Automation" in d["affiliation"]
    assert "AAAI 2027" in d["license"]["paper"]
    assert d["code"]["available"] is False
    assert "no public GitHub" in d["code"]["status"]

    m = d["method_summary"]
    for term in ("Takeover-triggered collector", "expert-anchored SFT", "pseudo-simulation", "CODA", "iterative curriculum"):
        assert term in m, term

    b = d["bench2drive"]
    assert b["simlingo_base"] == {"ds": 86.06, "sr_pct": 68.52}
    assert b["simlingo_tdsrft"] == {"ds": 91.41, "sr_pct": 77.78}
    assert b["tfv5_base"] == {"ds": 79.04, "sr_pct": 67.58}
    assert b["tfv5_tdsrft"] == {"ds": 85.01, "sr_pct": 68.98}
    assert b["multi_round_ds"] == [86.06, 89.94, 90.80, 91.21, 91.41]
    assert b["multi_round_sr_pct"] == [68.52, 75.00, 78.70, 77.78]

    assert d["longest6_v2"]["simlingo_base"] == {"ds": 29, "rc_pct": 65}
    assert d["longest6_v2"]["simlingo_tdsrft"] == {"ds": 36, "rc_pct": 76}

    c = d["coda_ablation"]
    assert c["no_gate_no_sampling"] == {"ds": 87.54, "sr_pct": 71.30}
    assert c["gate_only"] == {"ds": 89.13, "sr_pct": 74.07}
    assert c["sampling_only"] == {"ds": 88.68, "sr_pct": 73.61}
    assert c["both"] == {"ds": 89.94, "sr_pct": 75.00}

    comp = d["compute"]
    assert comp["gpus"] == "8x NVIDIA H20"
    assert comp["one_round_gpu_hours"] == 146.93
    assert "3090 feasibility untested" in comp["note"]

    notes = " ".join(d["notes"])
    assert "post-training method" in notes
    assert "DRIFT 97.03/89.39 is higher" in notes
    assert "No code/weights" in notes

    assert "TD-SRFT" in abstract
    assert "91.41" in abstract or "state-of-the-art" in abstract
    assert "Bench2Drive" in abstract

    print("OK: TD-SRFT contract (CPU only).")
    print("  AAAI 2027; takeover-driven single-stage post-training")
    print("  SimLingo 86.06/68.52 -> 91.41/77.78; TFv5 79.04/67.58 -> 85.01/68.98")
    print("  Longest6 SimLingo 29/65 -> 36/76")
    print("  8x H20, 146.93 GPU-hours/round; no code/weights; no CARLA/GPU")


if __name__ == "__main__":
    main()
