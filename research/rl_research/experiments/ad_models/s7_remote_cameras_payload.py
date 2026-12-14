#!/usr/bin/env python3
"""JSON-safe S7 6-camera payload for the remote model service (CPU only).

Round 106's `add_cameras_to_payload` put the raw `IVFCAM1` bytes into the
payload. That is fine in-process, but `json.dumps` cannot serialize `bytes`,
while the real `RemoteBackend` sends `json.dumps(encode_model_input(...))`.
This module adds the missing transport envelope:

    "cameras": {
      "format": "ivfc_cam1",
      "encoding": "base64",
      "frame_idx": 9,
      "timestamp": 2.0,
      "camera_order": ["CAM_FRONT", ...],
      "blob": "<base64 of IVFCAM1...>"
    }

It also provides the inverse decoder and a client-side helper that starts from
the SDK's own `encode_model_input`, so the official encoder is reused verbatim.

The SDK and the remote service are NOT modified.

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

import base64
from typing import Any

from sparsedrivev2_camera_bundle import CameraBundle, decode_camera_bundle, encode_camera_bundle

CAMERAS_FORMAT = "ivfc_cam1"
CAMERAS_ENCODING = "base64"


def encode_cameras_json(bundle: CameraBundle) -> dict[str, Any]:
    """Encode a camera bundle as a JSON-safe envelope."""
    blob = encode_camera_bundle(bundle)
    return {
        "format": CAMERAS_FORMAT,
        "encoding": CAMERAS_ENCODING,
        "frame_idx": int(bundle.frame_idx),
        "timestamp": float(bundle.timestamp),
        "camera_order": [c.name for c in bundle.cameras],
        "blob": base64.b64encode(blob).decode("ascii"),
    }


def decode_cameras_json(obj: Any) -> CameraBundle:
    """Decode and validate the JSON envelope; raises `ValueError` on mismatch."""
    if not isinstance(obj, dict):
        raise ValueError("cameras payload must be a JSON object")
    if obj.get("format") != CAMERAS_FORMAT:
        raise ValueError(f"unexpected cameras format: {obj.get('format')!r}")
    if obj.get("encoding") != CAMERAS_ENCODING:
        raise ValueError(f"unexpected cameras encoding: {obj.get('encoding')!r}")
    raw = base64.b64decode(str(obj.get("blob", "")), validate=True)
    bundle = decode_camera_bundle(raw)

    order = list(obj.get("camera_order") or [])
    expected = [c.name for c in bundle.cameras]
    if order != expected:
        raise ValueError(f"camera_order mismatch: {order} != {expected}")
    if int(obj.get("frame_idx", bundle.frame_idx)) != bundle.frame_idx:
        raise ValueError("cameras frame_idx mismatch")
    if abs(float(obj.get("timestamp", bundle.timestamp)) - bundle.timestamp) > 1e-9:
        raise ValueError("cameras timestamp mismatch")
    return bundle


def add_cameras_to_payload_json(payload: dict[str, Any], bundle: CameraBundle) -> dict[str, Any]:
    """Return a copy of `payload` with a JSON-safe `cameras` envelope."""
    out = dict(payload)
    out["cameras"] = encode_cameras_json(bundle)
    return out


def encode_model_input_with_cameras(model_input: Any, bundle: CameraBundle) -> dict[str, Any]:
    """Client glue: official `encode_model_input` + JSON-safe cameras envelope."""
    from ivfc_agent.models.remote_backend import encode_model_input

    return add_cameras_to_payload_json(encode_model_input(model_input), bundle)
