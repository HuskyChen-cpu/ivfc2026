#!/usr/bin/env python3
"""Build a SparseDriveV2-format fixed-rig calibration package.

Output:
  * cam_intrinsic: 3x3 K per camera;
  * lidar2cam:     4x4 T_cv_from_lidar per camera;
  * lidar2img:     3x4 K @ T_cv_from_lidar;
  * lidar2ego:     4x4 rig T_actor_from_sensor_carla for LIDAR_TOP.

This does not include the 512x512 RGB `bev` camera (not present in the rig).
No CARLA, no GPU, no weights.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker")
CAL = ROOT / "rl_research/experiments/ad_models/fixed_rig_lidar2img.json"
RIG = ROOT / "sdk/ivfc_mkz_scene0061_rig.json"
OUT = ROOT / "rl_research/experiments/ad_models/sparsedrivev2_fixed_rig_calib.json"

ORDER = ["CAM_FRONT", "CAM_FRONT_RIGHT", "CAM_FRONT_LEFT",
         "CAM_BACK", "CAM_BACK_LEFT", "CAM_BACK_RIGHT"]


def main() -> None:
    cal = json.loads(CAL.read_text())
    rig = json.loads(RIG.read_text())

    cameras = {}
    for name in ORDER:
        k = np.asarray(cal[name]["K"], dtype=np.float64)
        t = np.asarray(cal[name]["T_cv_from_lidar"], dtype=np.float64)
        lidar2img = np.asarray(cal[name]["lidar2img"], dtype=np.float64)
        k4 = np.eye(4, dtype=np.float64)
        k4[:3, :3] = k
        assert np.allclose((k4 @ t)[:3], lidar2img, atol=1e-9)
        cameras[name] = {
            "cam_intrinsic": k.tolist(),
            "lidar2cam": t.tolist(),
            "lidar2img": lidar2img.tolist(),
        }

    lidar2ego = np.asarray(rig["sensors"]["LIDAR_TOP"]["T_actor_from_sensor_carla"], dtype=np.float64)
    payload = {
        "source": "sdk/ivfc_mkz_scene0061_rig.json + fixed_rig_lidar2img.json",
        "camera_order": ORDER,
        "cameras": cameras,
        "lidar2ego": lidar2ego.tolist(),
        "notes": [
            "cam_intrinsic is 3x3; lidar2cam is 4x4; lidar2img is 3x4",
            "lidar2img = K4 @ lidar2cam (top 3 rows)",
            "fixed-rig front/side FOV ~64.3-65.0 vs SparseDriveV2 70; back ~89.3 vs 110",
            "512x512 RGB bev is NOT included; it is not present in the rig",
        ],
    }
    OUT.write_text(json.dumps(payload, indent=2))
    print(f"wrote {OUT}")
    print(f"  cameras={len(cameras)} lidar2ego={lidar2ego.shape}")


if __name__ == "__main__":
    main()
