#!/usr/bin/env python3
"""Apply ORION/MindDrive test-time image resize/crop to fixed-rig calibration.

ORION/MindDrive use ResizeCropFlipRotImage(training=False) with:
  H,W = 900,1600; final_dim = (320,640)
  resize = max(320/900, 640/1600) = 0.4
  resize_dims = (640,360)
  crop = (0,40,640,360)  # bottom 40 px removed

This script applies the same ida_mat to the fixed-rig K/lidar2img and writes a
320x640-ready calibration. CPU only, no CARLA/model.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

ORDER = [
    "CAM_FRONT",
    "CAM_FRONT_LEFT",
    "CAM_FRONT_RIGHT",
    "CAM_BACK",
    "CAM_BACK_LEFT",
    "CAM_BACK_RIGHT",
]


def ida_matrix(resize: float, crop: tuple[int, int, int, int]) -> np.ndarray:
    m = np.eye(3, dtype=np.float64)
    m[0, 0] = resize
    m[1, 1] = resize
    m[0, 2] = -float(crop[0])
    m[1, 2] = -float(crop[1])
    return m


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--calib", default="orion_fixed_rig_calibration.json")
    ap.add_argument("--out", default="orion_fixed_rig_calibration_320x640.json")
    ap.add_argument(
        "--rig",
        default="/home/husky/IdeaProjects/ivfc2026/Open_Docker/sdk/ivfc_mkz_scene0061_rig.json",
    )
    args = ap.parse_args()

    calib = json.loads(Path(args.calib).read_text())
    rig = json.loads(Path(args.rig).read_text())
    T_lidar_from_actor = np.linalg.inv(
        np.asarray(rig["sensors"]["LIDAR_TOP"]["T_actor_from_sensor_carla"], dtype=np.float64)
    )

    resize = 0.4
    crop = (0, 40, 640, 360)
    ida = ida_matrix(resize, crop)
    out = {}
    for name in ORDER:
        K4 = np.asarray(calib[name]["cam_intrinsic"], dtype=np.float64)
        l2c = np.asarray(calib[name]["lidar2cam"], dtype=np.float64)
        K4_pre = K4.copy()
        K4_pre[:3, :3] = ida @ K4[:3, :3]
        l2i_pre = K4_pre @ l2c
        out[name] = {
            "K": K4_pre.tolist(),
            "lidar2cam": l2c.tolist(),
            "lidar2img": l2i_pre.tolist(),
        }
        assert abs(K4_pre[0, 0] - K4[0, 0] * resize) < 1e-9, (name, K4_pre[0, 0])
        assert abs(K4_pre[1, 0] - K4[1, 0] * resize) < 1e-9, (name, K4_pre[1, 0])
        assert abs(K4_pre[0, 2] - K4[0, 2] * resize) < 1e-9, (name, K4_pre[0, 2])
        assert abs(K4_pre[1, 2] - (K4[1, 2] * resize - crop[1])) < 1e-9, (name, K4_pre[1, 2])

    for name in ["CAM_FRONT", "CAM_BACK"]:
        l2i = np.asarray(out[name]["lidar2img"], dtype=np.float64)
        p_actor = np.array([10.0, 0.0, 1.5, 1.0] if name == "CAM_FRONT" else [-10.0, 0.0, 1.5, 1.0])
        p = T_lidar_from_actor @ p_actor
        h = l2i @ np.array([p[0], p[1], p[2], 1.0])
        u, v, depth = h[0] / h[2], h[1] / h[2], h[2]
        assert depth > 0 and 0 <= u < 640 and 0 <= v < 320, (name, u, v, depth)
        print(f"{name}: 320x640 preprocessed -> ({u:.2f},{v:.2f}) depth={depth:.2f}")

    print("OK: 320x640 resize/crop applied; per-camera fx=0.4*K, cy=0.4*450-40=140; 6 cameras.")
    Path(args.out).write_text(json.dumps(out, indent=2))
    print("wrote", args.out)


if __name__ == "__main__":
    main()
