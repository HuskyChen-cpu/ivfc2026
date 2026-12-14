#!/usr/bin/env python3
"""CPU-only BridgeDrive code/weight contract check.

BridgeDrive (ICLR 2026, arXiv 2509.23589) releases code, checkpoints and a LEAD
adaptation with B2D 96.34/89.25. Its LEAD config is 3-camera + LiDAR + 4 radar,
not fixed-rig 6V. No weights/CARLA/GPU are used.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research")
REPO = ROOT / "repos/ad_models/bridgedrive"


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    hf = json.loads((REPO / "hf_model_metadata.json").read_text())
    cfg = (REPO / "config_training.py").read_text()

    assert d["arxiv"] == "2509.23589"
    assert d["venue"] == "ICLR 2026"
    assert "missing/null" in d["license"]["github_root"]
    assert "no license card" in d["license"]["hf_weights"]

    sib = {s["rfilename"]: s.get("size") for s in hf["siblings"]}
    w = d["hf_weights"]
    assert hf["gated"] is False
    assert w["total_bytes"] == sum(v for v in sib.values() if v) == 1256470052
    for name, size in w["checkpoints"].items():
        assert sib[name] == size == 628229498
    assert sib["config.json"] > 0

    b = d["bench2drive"]
    assert b["pdm_lite"] == {"ds": 87.99, "sr_pct": 74.99, "effi": 236.49, "comfort": 20.98}
    assert b["lead"]["ds"] == 96.34 and b["lead"]["sr_pct"] == 89.25
    assert b["lead"]["ds_std"] == 0.55 and b["lead"]["sr_std"] == 0.50
    assert "does not pin" in b["protocol"]

    s = d["sensors"]
    assert s["fixed_rig_6v"] is False
    assert "3-camera" in s["lead_adaptation"]
    assert "4 radar" in s["lead_adaptation"]
    assert "CARLA_LEADERBOARD2_3CAMERAS" in cfg
    assert "num_radar_sensors = 4" in cfg

    notes = " ".join(d["notes"])
    assert "96.34/89.25" in notes
    assert "3V+LiDAR+4R" in notes
    assert "GitHub root LICENSE missing" in notes
    assert "no weights downloaded" in notes

    print("OK: BridgeDrive code/weight contract (CPU only).")
    print("  ICLR 2026; code + 2x 628 MB checkpoints + LEAD/Fail2Drive adaptations")
    print("  B2D PDM-Lite 87.99/74.99; LEAD 96.34/89.25")
    print("  LEAD config: 3 cameras + LiDAR + 4 radar; not fixed-rig 6V")
    print("  GitHub root LICENSE missing; HF weights no license card")
    print("  3090 inference/VRAM untested; no weights/CARLA/GPU")


if __name__ == "__main__":
    main()
