#!/usr/bin/env python3
"""CPU-only static check of the Orion-Lite agent contract.

Source snapshot: `rl_research/repos/ad_models/orion_lite/` (tue-mps/Orion-Lite,
CVPRW 2026). The code is ORION-derived and uses:
  * 6 cameras (CAM_FRONT/BACK/LEFT/RIGHT), 1600x900, FOV70/110,
  * JPEG quality 20,
  * a `bev` pseudo-camera read unconditionally in `tick()`,
  * `ego_fut_preds` 6x2 + the same ORION PID (`aim[1] <= 0.02`),
  * the same `command2hot` mapping.

No CARLA, no torch, no weights.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research/repos/ad_models/orion_lite")
AGENT = REPO / "team_code/orion_b2d_agent.py"
PID = REPO / "team_code/pid_controller.py"
SETUP = REPO / "setup.py"


def main() -> None:
    agent_src = AGENT.read_text()
    pid_src = PID.read_text()
    setup_src = SETUP.read_text()

    cams = re.findall(r"'id':\s*'(CAM_[A-Z_]+)'", agent_src)
    assert len(cams) == 6, cams
    assert set(cams) == {
        "CAM_FRONT", "CAM_FRONT_LEFT", "CAM_FRONT_RIGHT",
        "CAM_BACK", "CAM_BACK_LEFT", "CAM_BACK_RIGHT",
    }, cams

    assert "cv2.IMWRITE_JPEG_QUALITY), 20" in agent_src
    assert "input_data['bev']" in agent_src
    assert "ego_fut_preds" in agent_src
    assert "def command2hot" in agent_src
    assert "def control_pid" in pid_src
    assert "if aim[1] <= 0.02" in pid_src

    # License: no root LICENSE; setup.py claims Apache classifier; code header is Xiaomi.
    assert not (REPO / "LICENSE").exists()
    assert "License :: OSI Approved :: Apache Software License" in setup_src
    assert "Copyright (c) Xiaomi" in agent_src

    # Model config: 6-layer decoder, 0.1B reasoning.
    cfg = (REPO / "configs/orion_lite.json").read_text()
    assert '"num_layers": 6' in cfg

    print("OK: Orion-Lite contract (CPU only).")
    print("  cameras:", cams)
    print("  JPEG20: present; bev unconditional: present; ego_fut_preds: present")
    print("  PID aim[1] <= 0.02: present (same ORION left-turn quirk)")
    print("  config num_layers=6")
    print("  license: no root LICENSE; setup.py Apache classifier; Xiaomi header")


if __name__ == "__main__":
    main()
