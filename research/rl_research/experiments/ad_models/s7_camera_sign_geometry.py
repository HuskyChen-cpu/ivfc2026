#!/usr/bin/env python3
"""S7 camera x-sign geometry: no image flip, only ego-y sign conversion.

The B2D agents use an ego frame with y=left; CARLA/fixed-rig uses y=right.
For the same physical point 10 m forward and 2 m right:

  * fixed-rig front: u > center (right side of image);
  * B2D front with y-left conversion: u > center (right side);
  * B2D front fed with raw CARLA y=+2: u < center (wrong side).

So the camera x axis is consistent; do not horizontally flip the images. The
only conversion needed is the ego-y sign for targets/routes/commands (and the
already-documented B2D LiDAR axis C).

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np

B2D_LIDAR2EGO = np.array([
    [0.0, 1.0, 0.0, -0.39],
    [-1.0, 0.0, 0.0, 0.0],
    [0.0, 0.0, 1.0, 1.84],
    [0.0, 0.0, 0.0, 1.0],
])

B2D_CAM2IMG_FRONT = np.array([
    [1142.51841, 0.0, 800.0, 0.0],
    [0.0, 1142.51841, 450.0, 0.0],
    [0.0, 0.0, 1.0, 0.0],
    [0.0, 0.0, 0.0, 1.0],
])

B2D_LIDAR2CAM_FRONT = np.array([
    [1.0, 0.0, 0.0, 0.0],
    [0.0, 0.0, -1.0, -0.24],
    [0.0, 1.0, 0.0, -1.19],
    [0.0, 0.0, 0.0, 1.0],
])

B2D_LIDAR2IMG_FRONT = B2D_CAM2IMG_FRONT @ B2D_LIDAR2CAM_FRONT


def project(P: np.ndarray, X: np.ndarray) -> np.ndarray:
    q = P @ X
    return q[:2] / q[2]


def check_camera(
    pkg: dict[str, Any],
    name: str,
    b2d_lidar2ego: np.ndarray,
    b2d_lidar2cam: np.ndarray,
    b2d_lidar2img: np.ndarray,
    b2d_cx: float,
) -> dict[str, float]:
    """Check one camera with a camera-frame point 20 m ahead, 2 m right/left."""
    fixed_l2e = np.asarray(pkg["lidar2ego"], dtype=np.float64)
    fixed_P = np.asarray(pkg["cameras"][name]["lidar2img"], dtype=np.float64)
    fixed_cx = float(np.asarray(pkg["cameras"][name]["cam_intrinsic"])[0, 2])
    inv_l2c = np.linalg.inv(np.asarray(b2d_lidar2cam, dtype=np.float64))
    inv_fixed = np.linalg.inv(fixed_l2e)

    def one(side_x: float) -> tuple[float, float]:
        p_cam = np.array([side_x, 0.0, 20.0, 1.0])
        p_b2d = inv_l2c @ p_cam
        p_ego_b2d = np.asarray(b2d_lidar2ego, dtype=np.float64) @ p_b2d
        p_ego_carla = p_ego_b2d * np.array([1.0, -1.0, 1.0, 1.0])
        p_fixed = inv_fixed @ p_ego_carla
        return (
            float(project(np.asarray(b2d_lidar2img, dtype=np.float64), p_b2d)[0]),
            float(project(fixed_P, p_fixed)[0]),
        )

    b2d_right, fixed_right = one(2.0)
    b2d_left, fixed_left = one(-2.0)
    return {
        "b2d_cx": float(b2d_cx),
        "fixed_cx": fixed_cx,
        "b2d_right_u": b2d_right,
        "b2d_left_u": b2d_left,
        "fixed_right_u": fixed_right,
        "fixed_left_u": fixed_left,
    }


def check_all_cameras(pkg: dict[str, Any], b2d: dict[str, Any]) -> dict[str, dict[str, float]]:
    """Check all 6 fixed-rig cameras against the B2D hardcoded matrices."""
    return {
        name: check_camera(
            pkg,
            name,
            b2d["lidar2ego"],
            b2d["lidar2cam"][name],
            b2d["lidar2img"][name],
            float(b2d["cam2img"][name][0, 2]),
        )
        for name in pkg["camera_order"]
    }


def check_front(pkg: dict[str, Any]) -> dict[str, float]:
    """Project the same physical right/left points in fixed-rig and B2D frames."""
    fixed_l2e = np.asarray(pkg["lidar2ego"], dtype=np.float64)
    fixed_P = np.asarray(pkg["cameras"]["CAM_FRONT"]["lidar2img"], dtype=np.float64)
    b2d_inv = np.linalg.inv(B2D_LIDAR2EGO)

    # Physical point: 10 m forward, 2 m right, ground level (z=0).
    p_right_carla = np.array([10.0, 2.0, 0.0, 1.0])
    p_left_carla = np.array([10.0, -2.0, 0.0, 1.0])

    fixed_right = project(fixed_P, np.linalg.inv(fixed_l2e) @ p_right_carla)
    fixed_left = project(fixed_P, np.linalg.inv(fixed_l2e) @ p_left_carla)

    # B2D ego y=left: physical right is y=-2, physical left is y=+2.
    b2d_right = project(B2D_LIDAR2IMG_FRONT, b2d_inv @ (p_right_carla * [1, -1, 1, 1]))
    b2d_left = project(B2D_LIDAR2IMG_FRONT, b2d_inv @ (p_left_carla * [1, -1, 1, 1]))

    # Deliberate mistake: feed CARLA y=+2 as "right" into the B2D frame.
    b2d_wrong = project(B2D_LIDAR2IMG_FRONT, b2d_inv @ p_right_carla)

    return {
        "fixed_right_u": float(fixed_right[0]),
        "fixed_left_u": float(fixed_left[0]),
        "b2d_right_u": float(b2d_right[0]),
        "b2d_left_u": float(b2d_left[0]),
        "b2d_wrong_right_u": float(b2d_wrong[0]),
        "center_u": float(B2D_CAM2IMG_FRONT[0, 2]),
    }
