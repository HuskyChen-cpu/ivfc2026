#!/usr/bin/env python3
"""Reference S7 wrapper: carry 6 cameras alongside the SDK ModelInput.

The SDK already has `Observation.cameras`, but `ModelInput` / the remote protocol
only carry the front view. This module is an isolated prototype:

  * `CameraInput`: name, size, K (3x3), lidar2img (3x4), decoded BGR image;
  * `ModelInputWithCameras`: wraps an SDK `ModelInput` + ordered cameras;
  * `wrap_model_input`: builds the wrapper from a `CameraBundle`;
  * `add_cameras_to_payload`: adds the binary camera blob to an existing
    remote payload, preserving all original keys.

It does NOT modify the SDK. The future `ModelInput.cameras` field can reuse this
shape, and the remote backend can send the binary blob.

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import cv2
import numpy as np

SDK = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/sdk/examples/ivfc_agent")
if str(SDK) not in sys.path:
    sys.path.insert(0, str(SDK))

from contracts import ModelInput  # noqa: E402

from sparsedrivev2_camera_bundle import CameraBundle, encode_camera_bundle  # noqa: E402


@dataclass(frozen=True)
class CameraInput:
    name: str
    width: int
    height: int
    K: np.ndarray          # (3,3)
    lidar2img: np.ndarray  # (3,4)
    image: np.ndarray      # HxWx3 uint8, BGR (JPEG decode)


@dataclass
class ModelInputWithCameras:
    base: ModelInput
    cameras: list[CameraInput]


def wrap_model_input(base: ModelInput, bundle: CameraBundle) -> ModelInputWithCameras:
    cameras: list[CameraInput] = []
    for frame in bundle.cameras:
        image = cv2.imdecode(np.frombuffer(frame.jpeg, dtype=np.uint8), cv2.IMREAD_COLOR)
        if image is None or image.shape != (frame.height, frame.width, 3):
            raise ValueError(f"{frame.name}: JPEG decode shape mismatch")
        cameras.append(
            CameraInput(
                name=frame.name,
                width=frame.width,
                height=frame.height,
                K=np.asarray(frame.K, dtype=np.float64),
                lidar2img=np.asarray(frame.lidar2img, dtype=np.float64),
                image=image,
            )
        )
    return ModelInputWithCameras(base=base, cameras=cameras)


def add_cameras_to_payload(payload: dict[str, Any], bundle: CameraBundle) -> dict[str, Any]:
    """Return a copy of payload with a `cameras` binary field added."""
    out = dict(payload)
    out["cameras"] = {
        "format": "ivfc_cam1",
        "camera_order": [c.name for c in bundle.cameras],
        "blob": encode_camera_bundle(bundle),
    }
    return out
