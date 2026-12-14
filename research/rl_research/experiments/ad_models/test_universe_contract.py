#!/usr/bin/env python3
"""CPU-only UNIVERSE code/checkpoint contract check.

UNIVERSE (arXiv 2607.05133, NeurIPS 2026) releases Apache-2.0 code and a
10 GB checkpoint. Its Bench2Drive evaluation is open-loop front-camera
zero-shot L2/collision, not closed-loop DS/SR. No weights/CARLA/GPU are used.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research")
REPO = ROOT / "repos/ad_models/universe"


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    hf = json.loads((REPO / "hf_model_metadata.json").read_text())
    cfg = (REPO / "bench2drive.yaml").read_text()
    abstract = (REPO / "ABSTRACT.md").read_text()

    assert d["arxiv"] == "2607.05133"
    assert d["model"] == "UNIVERSE"
    assert d["venue"] == "NeurIPS 2026"
    assert "Xiaomi EV" in d["affiliation"]
    assert d["license"]["code"] == "Apache-2.0"
    assert "no license card" in d["license"]["hf_checkpoint"]

    assert d["code"]["available"] is True
    assert d["code"]["license"] == "Apache-2.0"
    assert "xiaomi-research/universe" in d["code"]["migrated_to"]

    c = d["hf_checkpoint"]
    sib = {s["rfilename"]: s.get("size") for s in hf["siblings"]}
    assert hf["gated"] is False
    assert "cardData" not in hf or hf["cardData"] is None
    assert c["total_bytes"] == sum(v for v in sib.values() if v) == 10021751373
    assert c["main_file_bytes"] == sib["step-200-ema.safetensors"] == 10021749854
    assert abs(c["total_gib"] - 9.33) < 0.01
    assert "Wan2.2" in c["note"]

    s = d["sensors"]
    assert "CAM_FRONT" in s["bench2drive_input"]
    assert "480x832" in s["bench2drive_input"]
    assert "5 history" in s["bench2drive_input"]
    assert "2 Hz" in s["bench2drive_input"]
    assert s["lidar"] is False
    assert s["fixed_rig_6v"] is False

    b = d["bench2drive"]
    assert "open-loop" in b["evaluation_type"]
    assert "not closed-loop" in b["evaluation_type"]
    assert b["finetune"] is False
    assert b["l2_avg_m"] == 1.33
    assert b["collision_avg_pct"] == 1.19
    assert b["comparison"]["DriveVLA-W0"] == {"l2_avg_m": 3.00, "collision_avg_pct": 2.52}
    assert b["comparison"]["PWM"] == {"l2_avg_m": 2.80, "collision_avg_pct": 3.76}
    assert d["navsim"]["pdms"] == 91.0
    assert "4.3x" in d["speedup"]

    assert "HEIGHT: 480" in cfg and "WIDTH: 832" in cfg
    assert "NUM_HISTORY_FRAMES:" in cfg and "default: 5" in cfg
    assert "TARGET_FPS:" in cfg and "default: 2" in cfg
    assert "NUM_INFERENCE_STEPS:" in cfg and "default: 3" in cfg

    notes = " ".join(d["notes"])
    assert "open-loop zero-shot L2/collision" in notes
    assert "not fixed-rig 6V" in notes
    assert "no license card" in notes
    assert "No weights downloaded" in notes

    assert "Bench2Drive" in abstract
    assert "zero-shot" in abstract
    assert "4.3x" in abstract

    print("OK: UNIVERSE code/checkpoint contract (CPU only).")
    print("  NeurIPS 2026; Apache-2.0 code + 9.33 GiB checkpoint")
    print("  B2D is open-loop front-camera zero-shot: L2 1.33 m, collision 1.19%")
    print("  480x832, 5 history frames, 2 Hz, 3 sampling steps")
    print("  not closed-loop DS/SR; no weights downloaded; no CARLA/GPU")


if __name__ == "__main__":
    main()
