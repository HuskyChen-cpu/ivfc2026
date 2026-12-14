#!/usr/bin/env python3
"""SparseDriveV2 fixed-rig preprocessing: native CARLA calib -> B2D agent fields.

The B2D agent is not a plain "replace K/lidar2img" target:

  * it renders 1600x900 cameras at ``resize_scale=0.44`` (704x396) and then
    crops ``final_dim=(384,704)`` (12 px off the bottom);
  * ``self.cam_intrinsic`` is scaled *inside* ``__init__``; assigning the
    native 1600x900 K afterwards is a 1/0.44 projection error;
  * ``self.lidar2ego`` is in the B2D LiDAR frame (x=left, y=forward), not the
    CARLA LiDAR frame (x=forward, y=right); the hardcoded B2D matrix contains a
    +90 deg axis conversion. Raw fixed-rig ``lidar2ego`` must be right-multiplied
    by that conversion before use;
  * ``self.lidar2cam`` is the *transpose* of the standard (column-vector)
    ``lidar2cam``; the native calibration JSON stores the standard form.

This module derives the correct agent fields from
``sparsedrivev2_fixed_rig_calib.json``. It does not modify the SDK or the model.

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

from typing import Any

import numpy as np

RESIZE_SCALE = 0.44
FINAL_DIM = (384, 704)  # (H, W)
CROP_H = 12             # 396 - 384

# B2D LiDAR frame -> CARLA LiDAR frame. B2D x=left, y=forward; CARLA x=forward,
# y=right. This is exactly the rotation of `lefthand_ego_to_lidar @ left2right`
# in `team_code/sparsedrive_b2d_agent.py`.
B2D_LIDAR_FROM_CARLA = np.array([
    [0.0, 1.0, 0.0, 0.0],
    [-1.0, 0.0, 0.0, 0.0],
    [0.0, 0.0, 1.0, 0.0],
    [0.0, 0.0, 0.0, 1.0],
])


def scale_intrinsic(K: np.ndarray, scale: float = RESIZE_SCALE) -> np.ndarray:
    """Scale a 3x3 K for a uniform image resize (fx, fy, cx, cy)."""
    out = np.asarray(K, dtype=np.float64).copy()
    out[:2, :] *= float(scale)
    return out


def crop_intrinsic_top(K: np.ndarray, crop_h: int = CROP_H) -> np.ndarray:
    """Adjust K after cropping `crop_h` rows from the top."""
    out = np.asarray(K, dtype=np.float64).copy()
    out[1, 2] -= float(crop_h)
    return out


def intrinsic4(K: np.ndarray) -> np.ndarray:
    out = np.eye(4)
    out[:3, :3] = np.asarray(K, dtype=np.float64)
    return out


def build_lidar2img(K: np.ndarray, lidar2cam_standard: np.ndarray) -> np.ndarray:
    """Column-vector `lidar2img = K4 @ lidar2cam` (top 3 rows)."""
    return (intrinsic4(K) @ np.asarray(lidar2cam_standard, dtype=np.float64))[:3, :]


def to_b2d_lidar(T_carla: np.ndarray) -> np.ndarray:
    """Convert a CARLA-LiDAR-frame transform to the B2D LiDAR frame."""
    return np.asarray(T_carla, dtype=np.float64) @ B2D_LIDAR_FROM_CARLA


def prepare_camera(cam: dict[str, Any]) -> dict[str, np.ndarray]:
    """Derive the exact fields the B2D agent needs for one camera."""
    K_native = np.asarray(cam["cam_intrinsic"], dtype=np.float64)
    lidar2cam_carla = np.asarray(cam["lidar2cam"], dtype=np.float64)
    lidar2cam_b2d = to_b2d_lidar(lidar2cam_carla)

    K_resized = scale_intrinsic(K_native)
    K_final = crop_intrinsic_top(K_resized)
    return {
        # Patch before the agent's __init__ scale loop, not after it.
        "cam_intrinsic_native": K_native,
        # The agent's `self.cam_intrinsic` value after its internal 0.44 scale.
        "cam_intrinsic_resized": K_resized,
        # Final model input after the 12 px bottom crop.
        "cam_intrinsic_final": K_final,
        # The agent stores the transpose of the standard lidar2cam.
        "lidar2cam_agent": lidar2cam_b2d.T,
        # Standard column-vector form, for tests / non-agent consumers.
        "lidar2cam_standard": lidar2cam_b2d,
        "lidar2img_resized": build_lidar2img(K_resized, lidar2cam_b2d),
        "lidar2img_final": build_lidar2img(K_final, lidar2cam_b2d),
    }


def prepare_package(pkg: dict[str, Any]) -> dict[str, Any]:
    cameras = {
        name: prepare_camera(pkg["cameras"][name])
        for name in pkg["camera_order"]
    }
    return {
        "camera_order": list(pkg["camera_order"]),
        "cameras": cameras,
        # Agent expects `lidar2ego` in the B2D LiDAR frame.
        "lidar2ego": to_b2d_lidar(np.asarray(pkg["lidar2ego"], dtype=np.float64)),
        "resize_scale": RESIZE_SCALE,
        "final_dim": FINAL_DIM,
        "crop_h": CROP_H,
    }
