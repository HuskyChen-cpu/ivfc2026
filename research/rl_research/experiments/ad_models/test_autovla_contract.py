#!/usr/bin/env python3
"""CPU-only check of AutoVLA's public contract and license.

Source: `rl_research/repos/ad_models/autovla/` (README/LICENSE only, from
ucla-mobility/AutoVLA). AutoVLA is a NeurIPS 2025 Qwen2.5-VL-3B VLA with an
action codebook, CoT fast/slow reasoning, and GRPO RFT.

Key caveats:
  * license is the UCLA Academic Software License, not Apache/MIT; academic or
    nonprofit use only, no transfer/redistribution, commercial contact needed;
  * the repo snapshot has no CARLA/team_code agent or B2D evaluation code;
  * B2D DS 78.84/SR 57.73 is reported in the paper/comparison tables, not
    independently reproduced here.

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research/repos/ad_models/autovla")
README = REPO / "README.md"
LICENSE = REPO / "LICENSE"


def main() -> None:
    readme = README.read_text()
    license_text = LICENSE.read_text()

    assert "NeurIPS 2025" in readme
    assert "arXiv-2506.13757" in readme
    assert "Qwen2.5-VL-3B" in readme
    assert "action codebook" in readme.lower()
    assert "chain-of-thought" in readme.lower()
    assert "GRPO" in readme
    assert "CARLA" in readme
    assert "Bench2Drive" not in readme  # B2D result is external comparison, not repo code

    assert "Academic Software License" in license_text
    assert "academic or nonprofit" in license_text
    assert "prohibited from further transferring" in license_text
    assert "Commercial entities" in license_text

    # No CARLA agent/eval code in this minimal snapshot.
    files = {p.name for p in REPO.iterdir()}
    assert files == {"README.md", "LICENSE"}, files
    assert not (REPO / "team_code").exists()

    print("OK: AutoVLA contract/license (CPU only).")
    print("  NeurIPS 2025, arXiv 2506.13757; Qwen2.5-VL-3B")
    print("  action codebook + CoT fast/slow + GRPO RFT")
    print("  license: Academic Software License (academic/nonprofit only; no transfer)")
    print("  no CARLA/team_code/B2D eval code in this snapshot")
    print("  B2D 78.84/57.73 is external comparison, not reproduced")


if __name__ == "__main__":
    main()
