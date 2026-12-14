#!/usr/bin/env python3
"""AlignDrive fixed-rig preprocessing: native 1600x900 -> 640x352.

AlignDrive is *not* SparseDriveV2's 704x384 pipeline:

  * ``resize_scale = 1`` -> cameras render at 1600x900 and the agent keeps
    native K;
  * the test pipeline resizes by ``max(352/900, 640/1600) = 0.4`` to 640x360,
    then crops 8 px off the top to 640x352;
  * therefore native K must be patched *before* the pipeline (the constructor
    does not scale it), and the same B2D LiDAR axis conversion ``C`` and
    ``lidar2cam.T`` convention as SparseDriveV2 still apply;
  * pre-scaling K by SparseDriveV2's 0.44 before the pipeline double-scales
    (0.44 * 0.4 = 0.176) and is wrong.

This module derives the AlignDrive agent fields from
``sparsedrivev2_fixed_rig_calib.json``. It does not modify the SDK or model.

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

from typing import Any

import numpy as np

from sparsedrivev2_fixed_rig_preprocess import (
    B2D_LIDAR_FROM_CARLA,
    build_lidar2img,
    crop_intrinsic_top,
    scale_intrinsic,
    to_b2d_lidar,
)

RENDER_SCALE = 1.0
AUG_SCALE = 0.4
FINAL_DIM = (352, 640)  # (H, W)
CROP_H = 8              # 360 - 352


def prepare_camera(cam: dict[str, Any]) -> dict[str, np.ndarray]:
    K_native = np.asarray(cam["cam_intrinsic"], dtype=np.float64)
    lidar2cam_carla = np.asarray(cam["lidar2cam"], dtype=np.float64)
    lidar2cam_b2d = to_b2d_lidar(lidar2cam_carla)

    K_resized = scale_intrinsic(K_native, AUG_SCALE)
    K_final = crop_intrinsic_top(K_resized, CROP_H)
    return {
        "cam_intrinsic_native": K_native,
        "cam_intrinsic_resized": K_resized,
        "cam_intrinsic_final": K_final,
        "lidar2cam_agent": lidar2cam_b2d.T,
        "lidar2cam_standard": lidar2cam_b2d,
        "lidar2img_final": build_lidar2img(K_final, lidar2cam_b2d),
    }


def prepare_package(pkg: dict[str, Any]) -> dict[str, Any]:
    return {
        "camera_order": list(pkg["camera_order"]),
        "cameras": {
            name: prepare_camera(pkg["cameras"][name])
            for name in pkg["camera_order"]
        },
        "lidar2ego": to_b2d_lidar(np.asarray(pkg["lidar2ego"], dtype=np.float64)),
        "render_scale": RENDER_SCALE,
        "aug_scale": AUG_SCALE,
        "final_dim": FINAL_DIM,
        "crop_h": CROP_H,
    }
