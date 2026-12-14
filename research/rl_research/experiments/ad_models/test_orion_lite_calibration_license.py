#!/usr/bin/env python3
"""CPU-only check: Orion-Lite calibration shape contract + license status.

Orion-Lite's agent hardcodes 4x4 `lidar2img` and `lidar2cam` for 6 cameras.
Our fixed-rig calibration JSON also provides 4x4 matrices for the same 6 keys,
so it is shape-compatible. This test parses the source arrays, compares keys
with `orion_fixed_rig_calibration.json`, and computes `cam_intrinsic` shape.

License: the local snapshot has no LICENSE file; setup.py has an Apache
classifier but GitHub API reports `license: null` and `/license` is 404. This
is a compliance blocker, not a code-shape issue.

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

import ast
import json
import re
from pathlib import Path

import numpy as np

REPO = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research/repos/ad_models/orion_lite")
AGENT = REPO / "team_code/orion_b2d_agent.py"
CAL = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research/experiments/ad_models/orion_fixed_rig_calibration.json")
CAMS = [
    "CAM_FRONT", "CAM_FRONT_LEFT", "CAM_FRONT_RIGHT",
    "CAM_BACK", "CAM_BACK_LEFT", "CAM_BACK_RIGHT",
]


def arrays_in(block: str) -> dict[str, list]:
    out = {}
    for m in re.finditer(r"'(CAM_[A-Z_]+)':\s*np\.array\((\[\[.*?\]\])\)", block, re.S):
        out[m.group(1)] = ast.literal_eval(m.group(2))
    return out


def main() -> None:
    src = AGENT.read_text()
    i2i = src.index("self.lidar2img = {")
    i2c = src.index("self.lidar2cam = {")
    i2e = src.index("self.lidar2ego")
    lidar2img = arrays_in(src[i2i:i2c])
    lidar2cam = arrays_in(src[i2c:i2e])
    assert set(lidar2img) == set(CAMS), lidar2img.keys()
    assert set(lidar2cam) == set(CAMS), lidar2cam.keys()
    for cam in CAMS:
        assert np.asarray(lidar2img[cam]).shape == (4, 4), (cam, np.asarray(lidar2img[cam]).shape)
        assert np.asarray(lidar2cam[cam]).shape == (4, 4), (cam, np.asarray(lidar2cam[cam]).shape)

    cal = json.loads(CAL.read_text())
    assert set(cal) == set(CAMS), cal.keys()
    for cam in CAMS:
        assert np.asarray(cal[cam]["lidar2img"]).shape == (4, 4)
        assert np.asarray(cal[cam]["lidar2cam"]).shape == (4, 4)
        k = np.asarray(lidar2img[cam]) @ np.linalg.inv(np.asarray(lidar2cam[cam]))
        assert k.shape == (4, 4)

    # License status in the local snapshot.
    assert not (REPO / "LICENSE").exists()
    assert "License :: OSI Approved :: Apache Software License" in (REPO / "setup.py").read_text()

    print("OK: Orion-Lite calibration shape + license status (CPU only).")
    print("  lidar2img/lidar2cam: 6 cameras, all 4x4")
    print("  fixed-rig calibration keys: match", CAMS)
    print("  cam_intrinsic (lidar2img @ inv(lidar2cam)): 4x4")
    print("  license: no root LICENSE; setup.py Apache classifier only")
    print("  GitHub API (checked this round): license=null; /license=404")


if __name__ == "__main__":
    main()
