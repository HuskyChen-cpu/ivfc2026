#!/usr/bin/env python3
"""CPU-only S7 camera-FOV mismatch check.

Fixed-rig front/side cameras are ~64.3-65.0 deg horizontal FOV; the back
camera is ~89.3 deg. Several S7 candidates were trained with much wider FOV:

  * SafeDriveVLA / SimLingo: single front 110 deg;
  * SparseDriveV2 / ORION / MindDrive / Orion-Lite: 6V, front/side 70 deg,
    back 110 deg.

Resizing/cropping cannot widen FOV. At 20 m, a 110 deg front camera sees about
2.26x the horizontal width of the fixed-rig 64.56 deg front camera; a 70 deg
camera sees only about 1.11x. This is a distribution-shift risk, not a format
issue.

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026")
RIG = ROOT / "Open_Docker/sdk/ivfc_mkz_scene0061_rig.json"
SAFEDRIVE = ROOT / "Open_Docker/rl_research/repos/ad_models/safedrive_vla/team_code/config.py"
SIMLINGO = ROOT / "PCLA/pcla_agents/simlingo/config_simlingo_base.py"
SDV2 = ROOT / "Open_Docker/rl_research/repos/ad_models/sparsedrivev2/team_code/sparsedrive_b2d_agent.py"
ORION = ROOT / "PCLA/pcla_agents/orion/orion_agent.py"
MINDD = ROOT / "PCLA/pcla_agents/minddrive/minddrive_agent.py"
ORION_LITE = ROOT / "Open_Docker/rl_research/repos/ad_models/orion_lite/team_code/orion_b2d_agent.py"


def width_at(distance_m: float, fov_deg: float) -> float:
    return 2.0 * distance_m * math.tan(math.radians(fov_deg) / 2.0)


def main() -> None:
    rig = json.loads(RIG.read_text())
    cam = rig["sensors"]["CAM_FRONT"]["camera"]
    fixed_front = float(cam["fov_only"]["attributes"]["fov"])
    fixed_back = float(rig["sensors"]["CAM_BACK"]["camera"]["fov_only"]["attributes"]["fov"])
    fixed_side = [
        float(rig["sensors"][name]["camera"]["fov_only"]["attributes"]["fov"])
        for name in ("CAM_FRONT_LEFT", "CAM_FRONT_RIGHT", "CAM_BACK_LEFT", "CAM_BACK_RIGHT")
    ]

    assert 64.0 < fixed_front < 65.0
    assert 89.0 < fixed_back < 90.0
    assert all(64.0 < f < 65.5 for f in fixed_side)

    safedrive = SAFEDRIVE.read_text()
    simlingo = SIMLINGO.read_text()
    sdv2 = SDV2.read_text()
    orion = ORION.read_text()
    mindd = MINDD.read_text()
    orion_lite = ORION_LITE.read_text()

    assert "camera_fov = 110" in safedrive
    assert "self.camera_fov_0 = 110" in simlingo
    assert "'fov': 70" in sdv2 and "'fov': 110" in sdv2
    assert "'fov': 70" in orion and "'fov': 110" in orion
    assert "'fov': 70" in mindd and "'fov': 110" in mindd
    assert "'fov': 70" in orion_lite and "'fov': 110" in orion_lite

    d = 20.0
    w_fixed = width_at(d, fixed_front)
    w_110 = width_at(d, 110.0)
    w_70 = width_at(d, 70.0)
    w_back_fixed = width_at(d, fixed_back)

    assert w_110 / w_fixed > 2.2
    assert 1.05 < w_70 / w_fixed < 1.2
    assert 1.35 < w_110 / w_back_fixed < 1.55

    print("OK: S7 FOV mismatch check (CPU only).")
    print(f"  fixed-rig front/side: {fixed_front:.2f} deg (sides {min(fixed_side):.2f}-{max(fixed_side):.2f})")
    print(f"  fixed-rig back:       {fixed_back:.2f} deg")
    print("  front coverage at 20 m:")
    print(f"    110 deg (SafeDriveVLA/SimLingo): {w_110:6.2f} m  ({w_110/w_fixed:.2f}x fixed)")
    print(f"     70 deg (SparseDriveV2/ORION/MindDrive/Orion-Lite): {w_70:6.2f} m  ({w_70/w_fixed:.2f}x fixed)")
    print(f"     fixed: {w_fixed:6.2f} m")
    print(f"  back 110 deg vs fixed 89.34: {w_110:.2f} m vs {w_back_fixed:.2f} m ({w_110/w_back_fixed:.2f}x)")
    print("  => resize cannot widen FOV; 110-deg models face a large fixed-rig distribution shift")


if __name__ == "__main__":
    main()
