#!/usr/bin/env python3
"""CPU-only check of Bench2Drive-VL's closed-loop interface.

Bench2Drive-VL (arXiv 2604.01259) is a full-stack VLM4AD benchmark:
  * CARLA 0.9.15 (Python 3.7/3.8) + VLM environment (Python 3.9+);
  * decoupled web protocol, base64 config, port 7023;
  * `USE_ALL_CAMERAS`, `USE_BEV`, `FRAME_PER_SEC=10`;
  * DriveCommenter / graph-based CoT / closed-loop evaluation / Docker.

License: CC BY-NC-ND 4.0 (root LICENSE), so evaluation only; no derivatives,
no commercial use, no mixing into training/submission assets.

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research/repos/ad_models/bench2drive_vl")
README = REPO / "README.md"
LICENSE = REPO / "LICENSE"
CONFIG = REPO / "B2DVL_Adapter/infer_configure.py"
SAMPLE = REPO / "B2DVL_Adapter/infer_configs/config.json"


def main() -> None:
    readme = README.read_text()
    license_text = LICENSE.read_text()
    cfg = CONFIG.read_text()
    sample = SAMPLE.read_text()

    assert "CARLA_0.9.15" in readme
    assert "python3.7" in readme or "Python 3.7" in readme
    assert "web-based APIs" in readme
    assert "VLM4AD" in readme

    assert "Attribution-NonCommercial-NoDerivatives 4.0 International" in license_text
    assert "NoDerivatives" in license_text

    assert "DEFAULT_PORT = 7023" in cfg
    assert "'USE_ALL_CAMERAS': False" in cfg  # default; docs/config can set True
    assert "'USE_BEV': True" in cfg
    assert '"FRAME_PER_SEC": 10' in cfg
    assert "self.use_base64" in cfg
    assert '"USE_ALL_CAMERAS": true' in sample

    print("OK: Bench2Drive-VL interface/license (CPU only).")
    print("  CARLA 0.9.15 + decoupled VLM web protocol (port 7023)")
    print("  6 cameras/BEV configurable; FRAME_PER_SEC=10; base64 option")
    print("  license: CC BY-NC-ND 4.0 -> evaluation only, no derivatives/commercial")
    print("  not a deployment backend / not S5 teacher")


if __name__ == "__main__":
    main()
