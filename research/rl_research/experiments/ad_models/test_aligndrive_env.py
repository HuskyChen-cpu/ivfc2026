#!/usr/bin/env python3
"""CPU-only AlignDrive environment compatibility check.

AlignDrive needs its own Python 3.8 env:
  * torch 1.13.0+cu116 / torchvision 0.14.0+cu116
  * mmcv-full 1.7.1 / mmdet 2.28.2
  * flash-attn 2.3.2 (cu116/torch1.13/abiFALSE wheel)
  * CUDA 11.6, CARLA 0.9.15

SparseDriveV2 uses torch 2.0.1+cu118 / torchvision 0.15.2 in the same
Python 3.8 / mmcv 1.7.1 family. They cannot share one env without rebuilding
the CUDA ops and FlashAttention.

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research/repos/ad_models")
ALIGN = ROOT / "aligndrive"
SPARSE = ROOT / "sparsedrivev2"


def main() -> None:
    env = json.loads((ALIGN / "reference-environment.json").read_text())
    train = env["training"]
    pkgs = train["packages"]
    install = (ALIGN / "docs/INSTALL.md").read_text()
    align_readme = (ALIGN / "README.md").read_text()
    sparse_quick = (SPARSE / "docs/quick_start.md").read_text()
    sparse_req = (SPARSE / "requirement.txt").read_text()

    assert train["python"] == "3.8.0"
    assert pkgs["torch"] == "1.13.0+cu116"
    assert pkgs["torchvision"] == "0.14.0+cu116"
    assert pkgs["mmcv-full"] == "1.7.1"
    assert pkgs["mmdet"] == "2.28.2"
    assert pkgs["flash-attn"] == "2.3.2"
    assert pkgs["numpy"] == "1.23.5"

    assert "torch==1.13.0+cu116" in install
    assert "torchvision==0.14.0+cu116" in install
    assert "mmcv-full==1.7.1" in install
    assert "flash_attn-2.3.2+cu116torch1.13cxx11abiFALSE-cp38-cp38-linux_x86_64.whl" in install
    assert "CUDA 11.6" in install
    assert "CARLA 0.9.15" in install
    assert "Python 3.8" in install

    assert "python=3.8" in sparse_quick
    assert "torch==2.0.1+cu118" in sparse_quick
    assert "torchvision==0.15.2+cu118" in sparse_quick
    assert "mmcv_full==1.7.1" in sparse_req

    # Same Python/mmcv family, but different torch/CUDA -> separate env.
    assert pkgs["torch"] != "2.0.1+cu118"
    assert "2.0.1+cu118" in sparse_quick
    assert "1.13.0+cu116" not in sparse_quick

    assert "Google Drive" in align_readme
    assert "checkpoint" in align_readme.lower()

    print("OK: AlignDrive environment contract (CPU only).")
    print("  Python 3.8 + torch 1.13.0+cu116 + torchvision 0.14.0+cu116")
    print("  mmcv-full 1.7.1 + mmdet 2.28.2 + flash-attn 2.3.2 (cu116/torch1.13)")
    print("  CUDA 11.6 + CARLA 0.9.15 + cp38 wheel")
    print("  SparseDriveV2: torch 2.0.1+cu118 / torchvision 0.15.2 -> separate env")
    print("  => do not co-install; rebuild ops + FlashAttention for the chosen torch")
    print("  checkpoint Google Drive size/VRAM/latency still unmeasured")


if __name__ == "__main__":
    main()
