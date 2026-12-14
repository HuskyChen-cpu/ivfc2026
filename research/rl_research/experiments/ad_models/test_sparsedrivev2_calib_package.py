#!/usr/bin/env python3
"""CPU-only check of the SparseDriveV2 fixed-rig calibration package.

Verifies:
  * 6 cameras in SparseDriveV2 order;
  * cam_intrinsic 3x3, lidar2cam 4x4, lidar2img 3x4;
  * lidar2img == K4 @ lidar2cam;
  * lidar2ego == rig LIDAR_TOP T_actor_from_sensor_carla;
  * no fake `bev` camera is included.

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker")
PKG = ROOT / "rl_research/experiments/ad_models/sparsedrivev2_fixed_rig_calib.json"
RIG = ROOT / "sdk/ivfc_mkz_scene0061_rig.json"
ORDER = ["CAM_FRONT", "CAM_FRONT_RIGHT", "CAM_FRONT_LEFT",
         "CAM_BACK", "CAM_BACK_LEFT", "CAM_BACK_RIGHT"]


def main() -> None:
    pkg = json.loads(PKG.read_text())
    rig = json.loads(RIG.read_text())

    assert pkg["camera_order"] == ORDER
    assert set(pkg["cameras"]) == set(ORDER)
    assert len(pkg["cameras"]) == 6

    max_diff = 0.0
    for name in ORDER:
        cam = pkg["cameras"][name]
        k = np.asarray(cam["cam_intrinsic"])
        t = np.asarray(cam["lidar2cam"])
        l = np.asarray(cam["lidar2img"])
        assert k.shape == (3, 3)
        assert t.shape == (4, 4)
        assert l.shape == (3, 4)
        k4 = np.eye(4)
        k4[:3, :3] = k
        diff = float(np.max(np.abs((k4 @ t)[:3] - l)))
        max_diff = max(max_diff, diff)
        assert diff < 1e-9

    lidar2ego = np.asarray(pkg["lidar2ego"])
    rig_lidar2ego = np.asarray(rig["sensors"]["LIDAR_TOP"]["T_actor_from_sensor_carla"])
    assert lidar2ego.shape == (4, 4)
    assert np.allclose(lidar2ego, rig_lidar2ego)
    assert "bev" not in pkg["cameras"]
    assert any("512x512 RGB bev" in n for n in pkg["notes"])

    print("OK: SparseDriveV2 fixed-rig calibration package (CPU only).")
    print(f"  cameras={len(pkg['cameras'])}; cam_intrinsic 3x3, lidar2cam 4x4, lidar2img 3x4")
    print(f"  K4 @ lidar2cam == lidar2img (max diff {max_diff:.2e})")
    print("  lidar2ego == rig LIDAR_TOP T_actor_from_sensor_carla")
    print("  no fake bev camera; bev is visualization-only (not needed for planning)")


if __name__ == "__main__":
    main()
