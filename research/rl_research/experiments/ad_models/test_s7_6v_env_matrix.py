#!/usr/bin/env python3
"""CPU-only 6V model environment matrix (SparseDriveV2 / AlignDrive / HiP-AD).

All three are Python 3.8 + CARLA 0.9.15 + mmcv-full 1.7.1 + mmdet 2.28.2 +
numpy 1.23.5, but they need different torch/CUDA/FlashAttention stacks:

  * SparseDriveV2: torch 2.0.1+cu118 / torchvision 0.15.2 (no flash-attn req)
  * AlignDrive:    torch 1.13.0+cu116 / torchvision 0.14.0 / flash-attn 2.3.2
  * HiP-AD:        torch 1.13.0+cu117 / torchvision 0.14.0 / flash-attn 2.7.0.post2

They cannot share one conda env. This is a deployment-planning check only.

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research/repos/ad_models")


def main() -> None:
    sparse_quick = (ROOT / "sparsedrivev2/docs/quick_start.md").read_text()
    sparse_req = (ROOT / "sparsedrivev2/requirement.txt").read_text()

    align_env = json.loads((ROOT / "aligndrive/reference-environment.json").read_text())
    align_pkgs = align_env["training"]["packages"]
    align_install = (ROOT / "aligndrive/docs/INSTALL.md").read_text()

    hipad_readme = (ROOT / "hipad/README.md").read_text()
    hipad_req = (ROOT / "hipad/requirements.txt").read_text()

    # Common base.
    for text in (sparse_quick, align_install, hipad_readme):
        assert "python=3.8" in text or "python 3.8" in text.lower() or "Python 3.8" in text
    assert "CARLA 0.9.15" in align_install or "CARLA_0.9.15" in align_install
    assert "CARLA 0.9.15" in hipad_readme
    assert "Bench2Drive" in sparse_quick
    for req in (sparse_req, hipad_req):
        assert "mmcv_full==1.7.1" in req or "mmcv-full==1.7.1" in req
        assert "mmdet==2.28.2" in req
        assert "numpy==1.23.5" in req
    assert align_pkgs["mmcv-full"] == "1.7.1"
    assert align_pkgs["mmdet"] == "2.28.2"
    assert align_pkgs["numpy"] == "1.23.5"

    # SparseDriveV2.
    assert "torch==2.0.1+cu118" in sparse_quick
    assert "torchvision==0.15.2+cu118" in sparse_quick
    assert "flash" not in sparse_req.lower()

    # AlignDrive.
    assert align_pkgs["torch"] == "1.13.0+cu116"
    assert align_pkgs["torchvision"] == "0.14.0+cu116"
    assert align_pkgs["flash-attn"] == "2.3.2"
    assert "CUDA 11.6" in align_install

    # HiP-AD.
    assert "torch==1.13.0+cu117" in hipad_readme
    assert "torchvision==0.14.0+cu117" in hipad_readme
    assert "flash-attn==2.7.0.post2" in hipad_req
    assert "CARLA 0.9.15" in hipad_readme

    # Three different torch/CUDA stacks.
    stacks = {
        "SparseDriveV2": ("2.0.1+cu118", "0.15.2+cu118", None),
        "AlignDrive": ("1.13.0+cu116", "0.14.0+cu116", "2.3.2"),
        "HiP-AD": ("1.13.0+cu117", "0.14.0+cu117", "2.7.0.post2"),
    }
    assert len({v[0] for v in stacks.values()}) == 3
    assert len({v[1] for v in stacks.values()}) == 3
    assert stacks["AlignDrive"][2] != stacks["HiP-AD"][2]
    assert stacks["SparseDriveV2"][2] is None

    print("OK: S7 6V environment matrix (CPU only).")
    print("  common: Python3.8 + CARLA0.9.15 + mmcv1.7.1 + mmdet2.28.2 + numpy1.23.5")
    print("  SparseDriveV2: torch2.0.1+cu118 / torchvision0.15.2 / no flash-attn")
    print("  AlignDrive:    torch1.13.0+cu116 / torchvision0.14.0 / flash-attn2.3.2")
    print("  HiP-AD:        torch1.13.0+cu117 / torchvision0.14.0 / flash-attn2.7.0.post2")
    print("  => three separate conda envs; do not co-install or downgrade torch")
    print("  checkpoint/VRAM/latency still unmeasured")


if __name__ == "__main__":
    main()
