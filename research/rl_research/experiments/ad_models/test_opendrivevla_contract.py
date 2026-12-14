#!/usr/bin/env python3
"""CPU-only OpenDriveVLA contract check (open-loop watchlist).

OpenDriveVLA (AAAI 2026, Apache-2.0) has inference code and a 0.5B checkpoint,
but it is **nuScenes open-loop only**: the repo tree has no CARLA/Bench2Drive/
team_code. It is not an S7/S5 candidate; this test only checks the recorded
facts and checkpoint metadata.

No CARLA, GPU, weights, or network.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research/repos/ad_models/opendrivevla")


def main() -> None:
    d = json.loads((ROOT / "FACTS.json").read_text())
    hf = json.loads((ROOT / "hf_model_metadata.json").read_text())
    readme = (ROOT / "README.md").read_text()

    assert d["venue"] == "AAAI 2026"
    assert d["arxiv"] == "2503.23463"
    assert d["license"] == "Apache-2.0"
    assert "nuScenes open-loop" in d["dataset"]
    assert "no CARLA/Bench2Drive/team_code" in d["dataset"]
    assert "training scripts" in d["code_status"] and "unchecked" in d["code_status"]

    ck = d["checkpoint"]
    assert ck["repo"] == "OpenDriveVLA/OpenDriveVLA-0.5B"
    assert ck["gated"] == "auto"
    assert ck["size_bytes"] == 1466080342
    blobs = {s.get("rfilename"): s.get("size") for s in (hf.get("siblings") or [])}
    assert blobs.get("model.safetensors") == ck["size_bytes"]

    m = d["metrics"]
    assert m["0.5B_ST-P3"] == {"avg_l2_m": 0.35, "avg_collision_pct": 0.09}
    assert m["0.5B_UniAD"] == {"avg_l2_m": 0.68, "avg_collision_pct": 0.26}
    assert m["3B_7B_ST-P3_avg_l2_m"] == 0.33

    assert "AAAI 2026" in readme
    assert "OpenDriveVLA-0.5B" in readme
    assert "Release training scripts" in readme

    print("OK: OpenDriveVLA contract (CPU only).")
    print("  AAAI 2026, Apache-2.0; 0.5B checkpoint 1,466,080,342 B (gated auto)")
    print("  inference code + checkpoint released; training scripts unchecked")
    print("  nuScenes open-loop only; no CARLA/Bench2Drive/team_code")
    print("  ST-P3 0.5B: L2 0.35 m / collision 0.09%; UniAD: 0.68 / 0.26%")
    print("  => watchlist reference; not S7/S5")


if __name__ == "__main__":
    main()
