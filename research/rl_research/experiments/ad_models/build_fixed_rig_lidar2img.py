#!/usr/bin/env python3
"""Build fixed-rig-v1 lidar2img matrices (CPU only, no CARLA).

Reads the official rig JSON, converts each camera's CARLA sensor frame to the
standard OpenCV camera frame (x right, y down, z forward), and emits K @ T_cv_from_lidar.
Also runs projection sanity checks for each camera's optical axis and ego-forward/back points.

Usage:
  python3 build_fixed_rig_lidar2img.py \
    --rig /home/husky/IdeaProjects/ivfc2026/Open_Docker/sdk/ivfc_mkz_scene0061_rig.json \
    --out fixed_rig_lidar2img.json
"""
from __future__ import annotations

import argparse
import json
import math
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

# rig camera frame: +X optical, +Y image right, +Z image up
# OpenCV camera frame: +X right, +Y down, +Z forward
B_CV_FROM_CAMRIG = np.array(
    [[0.0, 1.0, 0.0],
     [0.0, 0.0, -1.0],
     [1.0, 0.0, 0.0]],
    dtype=np.float64,
)


def inv_t(T: np.ndarray) -> np.ndarray:
    R = T[:3, :3]
    t = T[:3, 3]
    out = np.eye(4, dtype=np.float64)
    out[:3, :3] = R.T
    out[:3, 3] = -R.T @ t
    return out


def build(rig: dict) -> dict:
    lidar = rig["sensors"]["LIDAR_TOP"]
    T_actor_lidar = np.asarray(lidar["T_actor_from_sensor_carla"], dtype=np.float64)
    T_lidar_from_actor = inv_t(T_actor_lidar)
    out = {}
    for name in ORDER:
        cam = rig["sensors"][name]
        K = np.asarray(cam["camera"]["fov_only"]["effective_k"], dtype=np.float64)
        T_actor_cam = np.asarray(cam["T_actor_from_sensor_carla"], dtype=np.float64)
        T_camrig_from_lidar = inv_t(T_actor_cam) @ T_actor_lidar
        T_cv_from_lidar = np.eye(4, dtype=np.float64)
        T_cv_from_lidar[:3, :3] = B_CV_FROM_CAMRIG @ T_camrig_from_lidar[:3, :3]
        T_cv_from_lidar[:3, 3] = B_CV_FROM_CAMRIG @ T_camrig_from_lidar[:3, 3]
        lidar2img = K @ T_cv_from_lidar[:3, :]

        # projection check: a point 10m along the camera optical axis in rig frame
        p_actor = T_actor_cam @ np.array([10.0, 0.0, 0.0, 1.0])
        p_lidar = T_lidar_from_actor @ p_actor
        h = lidar2img @ np.array([p_lidar[0], p_lidar[1], p_lidar[2], 1.0])
        u, v = h[0] / h[2], h[1] / h[2]
        assert abs(u - K[0, 2]) < 1e-3 and abs(v - K[1, 2]) < 1e-3, (name, u, v)

        out[name] = {
            "K": K.tolist(),
            "T_cv_from_lidar": T_cv_from_lidar.tolist(),
            "lidar2img": lidar2img.tolist(),
            "fov_from_k": math.degrees(2.0 * math.atan(1600.0 / (2.0 * K[0, 0]))),
            "optical_axis_projection": [float(u), float(v)],
        }
    return out


def project(mat: np.ndarray, p_actor: np.ndarray, rig: dict, name: str) -> tuple[float, float, float]:
    lidar = rig["sensors"]["LIDAR_TOP"]
    T_lidar_from_actor = inv_t(np.asarray(lidar["T_actor_from_sensor_carla"], dtype=np.float64))
    p = T_lidar_from_actor @ p_actor
    h = mat @ np.array([p[0], p[1], p[2], 1.0])
    return float(h[0] / h[2]), float(h[1] / h[2]), float(h[2])


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--rig",
        default="/home/husky/IdeaProjects/ivfc2026/Open_Docker/sdk/ivfc_mkz_scene0061_rig.json",
    )
    ap.add_argument("--out", default="fixed_rig_lidar2img.json")
    args = ap.parse_args()
    rig = json.loads(Path(args.rig).read_text())
    mats = build(rig)

    # ego-forward / ego-back projection checks
    print("name              fov    optical(u,v)      ego+10m(u,v)      ego-10m(u,v)")
    for name in ORDER:
        m = np.asarray(mats[name]["lidar2img"], dtype=np.float64)
        u0, v0, _ = project(m, np.array([10.0, 0.0, 1.5, 1.0]), rig, name)
        u1, v1, _ = project(m, np.array([-10.0, 0.0, 1.5, 1.0]), rig, name)
        print(f"{name:<17} {mats[name]['fov_from_k']:5.1f}  "
              f"({mats[name]['optical_axis_projection'][0]:7.2f},{mats[name]['optical_axis_projection'][1]:6.2f})  "
              f"({u0:8.2f},{v0:7.2f})  ({u1:8.2f},{v1:7.2f})")

    front = np.asarray(mats["CAM_FRONT"]["lidar2img"], dtype=np.float64)
    u, v, depth = project(front, np.array([10.0, 0.0, 1.5, 1.0]), rig, "CAM_FRONT")
    assert depth > 0 and 0 <= u < 1600 and 0 <= v < 900, (u, v, depth)
    back = np.asarray(mats["CAM_BACK"]["lidar2img"], dtype=np.float64)
    u, v, depth = project(back, np.array([-10.0, 0.0, 1.5, 1.0]), rig, "CAM_BACK")
    assert depth > 0 and 0 <= u < 1600 and 0 <= v < 900, (u, v, depth)
    print("\nOK: optical-axis and ego forward/back projections are finite/in-image.")

    Path(args.out).write_text(json.dumps(mats, indent=2))
    print("wrote", args.out)


if __name__ == "__main__":
    main()
