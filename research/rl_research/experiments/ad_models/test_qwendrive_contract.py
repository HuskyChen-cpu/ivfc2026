#!/usr/bin/env python3
"""CPU-only Qwen-Drive-1.0 model/asset check.

Qwen-Drive-1.0-4B is an Apache-2.0 VLA with code + HF weights, but no B2D/CARLA
closed-loop agent (NAVSIM/Waymo/open-loop only). This test records the facts;
no weights downloaded, no CARLA/GPU.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research")
REPO = ROOT / "repos/ad_models/qwendrive"


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    hf = json.loads((REPO / "hf_model_metadata.json").read_text())
    readme = (REPO / "README.md").read_text().lower()

    assert d["model"] == "Qwen-Drive-1.0-4B"
    assert d["arxiv"] == "2609.00111"
    assert d["license"] == "Apache-2.0"
    assert hf["cardData"]["license"] == "apache-2.0"
    assert hf["gated"] is False

    sib = {s["rfilename"]: s.get("size") for s in hf["siblings"]}
    f = d["hf_files"]
    assert f["total_bytes"] == sum(v for v in sib.values() if v) == 13779476625
    assert f["base_vlm_bytes"] == sib["model.safetensors"] == 9078630512
    assert f["planner_sft_bytes"] == sib["planner-sft/model.safetensors"] == 2079739550
    assert f["planner_rl_bytes"] == sib["planner-rl/model.safetensors"] == 2079739550
    assert f["perception_bytes"] == sib["perception/model.safetensors"] == 500368384
    assert abs(f["total_gib"] - 12.83) < 0.01

    m = d["metrics"]
    assert m["navsim_v1_1_sft_pdms"] == 88.2
    assert m["navsim_v1_1_rl_pdms"] == 90.7
    assert m["waymo_rfs_sft"] == 7.78
    assert m["waymo_rfs_rl"] == 7.91
    assert m["physicalai_minade_3s_sft_m"] == 0.34

    assert "bench2drive" not in readme
    assert "carla" not in readme
    assert "no Bench2Drive/CARLA agent" in d["b2d_support"]
    assert "~11.66 GB" in d["s7_estimate"]
    assert "best-of-6" in " ".join(d["notes"])
    assert "no weights downloaded" in " ".join(d["notes"])

    print("OK: Qwen-Drive-1.0 model/asset contract (CPU only).")
    print("  Apache-2.0 code+weights; 13.78 GB repo (12.83 GiB)")
    print("  base VLM 9.08 GB + planner 2.08 GB + perception 0.50 GB")
    print("  NAVSIM 88.2/90.7 PDMS; Waymo RFS 7.78/7.91")
    print("  no B2D/CARLA agent; watchlist/reference only")


if __name__ == "__main__":
    main()
