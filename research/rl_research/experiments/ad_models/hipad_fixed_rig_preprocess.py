#!/usr/bin/env python3
"""HiP-AD fixed-rig preprocessing: 4x4 lidar2img, 640x352, standard lidar2cam.

HiP-AD differs from SparseDriveV2/AlignDrive in three ways:

  * it consumes a full 4x4 ``LIDAR2IMG`` (``CAM2IMG @ LIDAR2CAM``), not a
    3x4 K@[R|t] rebuild inside the agent;
  * its ``LIDAR2CAM`` is the standard column-vector form (no ``.T``);
  * it has no LiDAR sensor, but still uses ``LIDAR2EGO`` for ``lidar2global``.

The image pipeline is 1600x900 -> x0.4 -> 640x360 -> crop 8 -> 640x352
(same final size as AlignDrive, but a different input contract).

The current 6V bundle carries K 3x3 + ``lidar2img`` 3x4. Because the missing
4th row is [0,0,0,1], ``lidar2cam`` can be recovered as
``inv(K4) @ [P3; 0,0,0,1]``; this module also verifies that path so HiP-AD can
consume the existing bundle without a new camera field.

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

from typing import Any

import numpy as np

from sparsedrivev2_fixed_rig_preprocess import (
    B2D_LIDAR_FROM_CARLA,
    build_lidar2img,
    crop_intrinsic_top,
    intrinsic4,
    scale_intrinsic,
    to_b2d_lidar,
)

AUG_SCALE = 0.4
FINAL_DIM = (352, 640)  # (H, W)
CROP_H = 8              # 360 - 352


def build_lidar2img4(K: np.ndarray, lidar2cam_standard: np.ndarray) -> np.ndarray:
    """Full 4x4 `lidar2img = K4 @ lidar2cam` (standard column-vector)."""
    return intrinsic4(K) @ np.asarray(lidar2cam_standard, dtype=np.float64)


def recover_lidar2cam(K: np.ndarray, lidar2img_3x4: np.ndarray) -> np.ndarray:
    """Recover standard `lidar2cam` from K + 3x4 `lidar2img`."""
    P4 = np.vstack([
        np.asarray(lidar2img_3x4, dtype=np.float64),
        np.array([[0.0, 0.0, 0.0, 1.0]]),
    ])
    return np.linalg.inv(intrinsic4(K)) @ P4


def prepare_camera(cam: dict[str, Any]) -> dict[str, np.ndarray]:
    K_native = np.asarray(cam["cam_intrinsic"], dtype=np.float64)
    lidar2cam_carla = np.asarray(cam["lidar2cam"], dtype=np.float64)
    lidar2cam_b2d = to_b2d_lidar(lidar2cam_carla)

    K_resized = scale_intrinsic(K_native, AUG_SCALE)
    K_final = crop_intrinsic_top(K_resized, CROP_H)
    P4_native = build_lidar2img4(K_native, lidar2cam_b2d)
    return {
        "cam_intrinsic_native": K_native,
        "cam_intrinsic_resized": K_resized,
        "cam_intrinsic_final": K_final,
        "lidar2cam_standard": lidar2cam_b2d,
        "lidar2img_native": P4_native,
        "lidar2img_native_3x4": P4_native[:3, :],
        "lidar2img_final": build_lidar2img4(K_final, lidar2cam_b2d),
    }


def prepare_package(pkg: dict[str, Any]) -> dict[str, Any]:
    return {
        "camera_order": list(pkg["camera_order"]),
        "cameras": {
            name: prepare_camera(pkg["cameras"][name])
            for name in pkg["camera_order"]
        },
        "lidar2ego": to_b2d_lidar(np.asarray(pkg["lidar2ego"], dtype=np.float64)),
        "aug_scale": AUG_SCALE,
        "final_dim": FINAL_DIM,
        "crop_h": CROP_H,
    }
