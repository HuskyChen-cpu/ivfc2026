#!/usr/bin/env python3
"""Build ORION/MindDrive-compatible fixed-rig calibration dicts (CPU only).

ORION/MindDrive store `lidar2img` and `lidar2cam` as 4x4 numpy arrays keyed by
CAM_* names. `experiments/ad_models/fixed_rig_lidar2img.json` is 3x4, so this
script:
  * pads lidar2img to 4x4 ([0,0,0,1] bottom row);
  * uses fixed-rig T_cv_from_lidar as lidar2cam (4x4);
  * computes cam_intrinsic = lidar2img @ inv(lidar2cam);
  * checks 6-camera keys/shapes and the front/back projection.

Usage:
  python3 build_orion_fixed_rig_calibration.py \
    --lidar2img fixed_rig_lidar2img.json \
    --out orion_fixed_rig_calibration.json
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


def pad4(m3x4: np.ndarray) -> np.ndarray:
    out = np.eye(4, dtype=np.float64)
    out[:3, :] = m3x4
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lidar2img", default="fixed_rig_lidar2img.json")
    ap.add_argument(
        "--rig",
        default="/home/husky/IdeaProjects/ivfc2026/Open_Docker/sdk/ivfc_mkz_scene0061_rig.json",
    )
    ap.add_argument("--out", default="orion_fixed_rig_calibration.json")
    args = ap.parse_args()

    src = json.loads(Path(args.lidar2img).read_text())
    rig = json.loads(Path(args.rig).read_text())
    T_actor_lidar = np.asarray(
        rig["sensors"]["LIDAR_TOP"]["T_actor_from_sensor_carla"], dtype=np.float64
    )
    T_lidar_from_actor = np.linalg.inv(T_actor_lidar)
    out = {}
    for name in ORDER:
        item = src[name]
        l2i = pad4(np.asarray(item["lidar2img"], dtype=np.float64))
        l2c = np.asarray(item["T_cv_from_lidar"], dtype=np.float64)
        assert l2c.shape == (4, 4), (name, l2c.shape)
        assert np.allclose(l2c[3], [0, 0, 0, 1]), (name, l2c[3])
        K4 = l2i @ np.linalg.inv(l2c)
        assert K4.shape == (4, 4)
        # top-left 3x3 should be the rig K
        K = np.asarray(item["K"], dtype=np.float64)
        assert np.allclose(K4[:3, :3], K, atol=1e-9), (name, K4[:3, :3], K)
        out[name] = {
            "lidar2img": l2i.tolist(),
            "lidar2cam": l2c.tolist(),
            "cam_intrinsic": K4.tolist(),
        }

    # projection sanity: ego front/back points -> lidar -> image
    for name in ORDER:
        l2i = np.asarray(out[name]["lidar2img"], dtype=np.float64)
        if name == "CAM_FRONT":
            p_actor = np.array([10.0, 0.0, 1.5, 1.0])
        elif name == "CAM_BACK":
            p_actor = np.array([-10.0, 0.0, 1.5, 1.0])
        else:
            continue
        p = T_lidar_from_actor @ p_actor
        h = l2i @ np.array([p[0], p[1], p[2], 1.0])
        u, v, depth = h[0] / h[2], h[1] / h[2], h[2]
        assert depth > 0 and 0 <= u < 1600 and 0 <= v < 900, (name, u, v, depth)
        print(f"{name}: ego point -> ({u:.2f},{v:.2f}) depth={depth:.2f}")

    print("OK: 6 cameras, lidar2img/lidar2cam/cam_intrinsic 4x4; K consistency passed.")
    Path(args.out).write_text(json.dumps(out, indent=2))
    print("wrote", args.out)


if __name__ == "__main__":
    main()
