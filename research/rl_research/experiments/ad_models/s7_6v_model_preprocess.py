#!/usr/bin/env python3
"""S7 6V model-specific preprocessing dispatcher (CPU only).

The three candidates disagree on three things that are easy to mix up:

  * camera order: HiP-AD lists front-left before front-right; SparseDriveV2 and
    AlignDrive list front-right first;
  * K scale/crop: SparseDriveV2 scales K by 0.44 inside the agent and crops 12
    to 704x384; AlignDrive/HiP-AD leave K native and the pipeline scales 0.4 and
    crops 8 to 640x352;
  * lidar2cam form: SparseDriveV2/AlignDrive store the transpose; HiP-AD uses
    the standard 4x4 `K4 @ L` form.

This module resolves a fixed-rig calibration package by **camera name** and
returns the model-ready K / lidar2cam / lidar2img for each spec. It does not
modify the SDK or any model code.

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

from typing import Any

import numpy as np

from sparsedrivev2_fixed_rig_preprocess import (
    build_lidar2img,
    crop_intrinsic_top,
    intrinsic4,
    scale_intrinsic,
    to_b2d_lidar,
)

MODEL_SPECS: dict[str, dict[str, Any]] = {
    "sparsedrivev2": {
        "camera_order": [
            "CAM_FRONT", "CAM_FRONT_RIGHT", "CAM_FRONT_LEFT",
            "CAM_BACK", "CAM_BACK_LEFT", "CAM_BACK_RIGHT",
        ],
        "agent_k_scale": 0.44,   # applied inside the agent constructor
        "pipeline_scale": 1.0,
        "final_dim": (384, 704),  # (H, W)
        "crop_h": 12,
        "lidar2cam_transpose": True,
        "lidar2img_4x4": False,
    },
    "aligndrive": {
        "camera_order": [
            "CAM_FRONT", "CAM_FRONT_RIGHT", "CAM_FRONT_LEFT",
            "CAM_BACK", "CAM_BACK_LEFT", "CAM_BACK_RIGHT",
        ],
        "agent_k_scale": 1.0,
        "pipeline_scale": 0.4,
        "final_dim": (352, 640),
        "crop_h": 8,
        "lidar2cam_transpose": True,
        "lidar2img_4x4": False,
    },
    "hipad": {
        "camera_order": [
            "CAM_FRONT", "CAM_FRONT_LEFT", "CAM_FRONT_RIGHT",
            "CAM_BACK", "CAM_BACK_LEFT", "CAM_BACK_RIGHT",
        ],
        "agent_k_scale": 1.0,
        "pipeline_scale": 0.4,
        "final_dim": (352, 640),
        "crop_h": 8,
        "lidar2cam_transpose": False,
        "lidar2img_4x4": True,
    },
}


def _projection(K: np.ndarray, lidar2cam_b2d: np.ndarray, four_by_four: bool) -> np.ndarray:
    if four_by_four:
        return intrinsic4(K) @ lidar2cam_b2d
    return build_lidar2img(K, lidar2cam_b2d)


def preprocess_camera(model: str, cam: dict[str, Any]) -> dict[str, np.ndarray]:
    spec = MODEL_SPECS[model]
    K_native = np.asarray(cam["cam_intrinsic"], dtype=np.float64)
    K_agent = scale_intrinsic(K_native, spec["agent_k_scale"])
    K_final = crop_intrinsic_top(
        scale_intrinsic(K_agent, spec["pipeline_scale"]),
        spec["crop_h"],
    )

    lidar2cam_b2d = to_b2d_lidar(np.asarray(cam["lidar2cam"], dtype=np.float64))
    lidar2cam_agent = (
        lidar2cam_b2d.T if spec["lidar2cam_transpose"] else lidar2cam_b2d
    )
    return {
        "cam_intrinsic_native": K_native,
        "cam_intrinsic_agent": K_agent,
        "cam_intrinsic_final": K_final,
        "lidar2cam_standard": lidar2cam_b2d,
        "lidar2cam_agent": lidar2cam_agent,
        "lidar2img_agent": _projection(K_agent, lidar2cam_b2d, spec["lidar2img_4x4"]),
        "lidar2img_final": _projection(K_final, lidar2cam_b2d, spec["lidar2img_4x4"]),
    }


def preprocess_package(model: str, pkg: dict[str, Any]) -> dict[str, Any]:
    """Resolve cameras by name into the model's expected order."""
    spec = MODEL_SPECS[model]
    source_order = list(pkg["camera_order"])
    missing = [n for n in spec["camera_order"] if n not in pkg["cameras"]]
    if missing:
        raise ValueError(f"{model}: missing cameras {missing}")

    cameras = {
        name: preprocess_camera(model, pkg["cameras"][name])
        for name in spec["camera_order"]
    }
    order_map = [source_order.index(name) for name in spec["camera_order"]]
    return {
        "model": model,
        "camera_order": list(spec["camera_order"]),
        "source_order": source_order,
        "order_map": order_map,
        "cameras": cameras,
        "lidar2ego": to_b2d_lidar(np.asarray(pkg["lidar2ego"], dtype=np.float64)),
        "final_dim": spec["final_dim"],
        "agent_k_scale": spec["agent_k_scale"],
        "pipeline_scale": spec["pipeline_scale"],
        "crop_h": spec["crop_h"],
        "lidar2cam_transpose": spec["lidar2cam_transpose"],
        "lidar2img_4x4": spec["lidar2img_4x4"],
    }
