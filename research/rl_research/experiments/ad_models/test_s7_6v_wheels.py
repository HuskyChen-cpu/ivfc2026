#!/usr/bin/env python3
"""CPU-only wheel availability audit for the S7 6V environments.

Checks the exact prebuilt wheels (URLs/sizes recorded 2026-12-14):

  * SparseDriveV2: torch 2.0.1+cu118 / torchvision 0.15.2 / mmcv 1.7.1;
  * AlignDrive:   torch 1.13.0+cu116 / torchvision 0.14.0 / mmcv 1.7.1 /
                  flash-attn 2.3.2 (cu116/torch1.13/cp38) -> wheel exists;
  * HiP-AD:       torch 1.13.0+cu117 / mmcv 1.7.1 /
                  flash-attn 2.7.0.post2 -> **no torch1.13 prebuilt wheel**
                  (wheels start at torch2.1).

No downloads, no GPU, no CARLA.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research")
META = ROOT / "experiments/ad_models/s7_6v_wheel_metadata.json"
REPOS = ROOT / "repos/ad_models"


def main() -> None:
    d = json.loads(META.read_text())

    for group in ("torch", "torchvision"):
        for key, item in d[group].items():
            assert item["url"].startswith("https://download.pytorch.org/")
            assert item["size_bytes"] > 10 * 1024 * 1024, (group, key)

    for key, item in d["mmcv_full"].items():
        assert item["url"].startswith("https://download.openmmlab.com/mmcv/")
        assert 40_000_000 < item["size_bytes"] < 60_000_000, (key, item)

    fa232 = d["flash_attn"]["2.3.2-cu116-torch1.13-abiFALSE-cp38"]
    assert "cu116torch1.13cxx11abiFALSE-cp38" in fa232["url"]
    assert 25_000_000 < fa232["size_bytes"] < 35_000_000

    fa232_117 = d["flash_attn"]["2.3.2-cu117-torch1.13-abiFALSE-cp38"]
    assert "cu117torch1.13cxx11abiFALSE-cp38" in fa232_117["url"]
    assert fa232_117["size_bytes"] == 30408788

    fa27 = d["flash_attn"]["2.7.0.post2"]
    assert fa27["torch1_13_asset"] is False
    assert all(tag != "1.13" for tag in fa27["torch_tags"])
    assert min(float(t) for t in fa27["torch_tags"]) >= 2.1

    hipad_req = (REPOS / "hipad/requirements.txt").read_text()
    assert "flash-attn==2.7.0.post2" in hipad_req

    sd_req = (REPOS / "sparsedrivev2/requirement.txt").read_text()
    assert "flash" not in sd_req.lower()

    ad_env = (ROOT / "notes/ad_models/ALIGNDRIVE_ENV.md").read_text()
    assert "flash-attn 2.3.2" in ad_env
    assert "cu116/torch1.13" in ad_env

    print("OK: S7 6V wheel availability (CPU only).")
    print("  stack          torch              mmcv 1.7.1  flash-attn")
    print("  sparsedrivev2  2.0.1+cu118        yes         not required")
    print("  aligndrive     1.13.0+cu116       yes         2.3.2 cp38 wheel")
    print("  hipad          1.13.0+cu117       yes         2.7.0.post2: NO torch1.13 wheel;")
    print("                                                FA2.3.2 cu117/torch1.13 fallback API-compatible")
    print("  => HiP-AD: try FA2.3.2 fallback smoke; AlignDrive/SparseDriveV2 have wheels")


if __name__ == "__main__":
    main()
