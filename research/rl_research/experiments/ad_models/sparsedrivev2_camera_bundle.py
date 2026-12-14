#!/usr/bin/env python3
"""Prototype 6-camera bundle for S7 / SparseDriveV2 (CPU only).

The SDK already has `Observation.cameras` (dict of RGB uint8 arrays), but
`ModelInput` / the remote protocol only carry the front view. This module is an
isolated reference container for the missing 6V path:

  * `CameraFrame`: name, size, K (3x3), lidar2img (3x4), JPEG bytes;
  * `CameraBundle`: frame_idx, timestamp, ordered cameras;
  * `encode_camera_bundle` / `decode_camera_bundle`: length-prefixed binary
    container (metadata JSON + per-camera JPEG), no base64 overhead.

It does not modify the SDK. The future `ModelInput.cameras` field can reuse this
layout, or the remote backend can send the same binary blob.

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

import json
import struct
from dataclasses import dataclass, field

import numpy as np

MAGIC = b"IVFCAM1\n"
HEADER = struct.Struct("<8sIdII")  # magic, frame_idx, timestamp, n_cams, meta_len
LEN = struct.Struct("<I")


@dataclass(frozen=True)
class CameraFrame:
    name: str
    width: int
    height: int
    K: np.ndarray          # (3,3) float64
    lidar2img: np.ndarray  # (3,4) float64
    jpeg: bytes
    timestamp: float = 0.0

    def __post_init__(self) -> None:
        k = np.asarray(self.K, dtype=np.float64)
        l = np.asarray(self.lidar2img, dtype=np.float64)
        if k.shape != (3, 3):
            raise ValueError(f"{self.name}: K must be (3,3), got {k.shape}")
        if l.shape != (3, 4):
            raise ValueError(f"{self.name}: lidar2img must be (3,4), got {l.shape}")
        if not self.jpeg:
            raise ValueError(f"{self.name}: empty JPEG")


@dataclass
class CameraBundle:
    frame_idx: int
    timestamp: float
    cameras: list[CameraFrame] = field(default_factory=list)

    def __post_init__(self) -> None:
        names = [c.name for c in self.cameras]
        if len(names) != len(set(names)):
            raise ValueError(f"duplicate camera names: {names}")


def encode_camera_bundle(bundle: CameraBundle) -> bytes:
    meta = [
        {
            "name": c.name,
            "width": int(c.width),
            "height": int(c.height),
            "K": np.asarray(c.K, dtype=np.float64).tolist(),
            "lidar2img": np.asarray(c.lidar2img, dtype=np.float64).tolist(),
            "timestamp": float(c.timestamp),
        }
        for c in bundle.cameras
    ]
    meta_bytes = json.dumps(meta, separators=(",", ":")).encode("utf-8")
    out = bytearray(
        HEADER.pack(
            MAGIC,
            int(bundle.frame_idx),
            float(bundle.timestamp),
            len(bundle.cameras),
            len(meta_bytes),
        )
    )
    out += meta_bytes
    for c in bundle.cameras:
        out += LEN.pack(len(c.jpeg))
        out += c.jpeg
    return bytes(out)


def decode_camera_bundle(data: bytes) -> CameraBundle:
    if len(data) < HEADER.size:
        raise ValueError("truncated camera bundle header")
    magic, frame_idx, timestamp, n_cams, meta_len = HEADER.unpack_from(data, 0)
    if magic != MAGIC:
        raise ValueError(f"bad camera bundle magic: {magic!r}")
    pos = HEADER.size
    if pos + meta_len > len(data):
        raise ValueError("truncated camera bundle metadata")
    meta = json.loads(data[pos:pos + meta_len].decode("utf-8"))
    pos += meta_len
    if len(meta) != n_cams:
        raise ValueError(f"metadata has {len(meta)} cameras, header says {n_cams}")
    cameras: list[CameraFrame] = []
    for m in meta:
        if pos + LEN.size > len(data):
            raise ValueError("truncated camera JPEG length")
        (jpeg_len,) = LEN.unpack_from(data, pos)
        pos += LEN.size
        if pos + jpeg_len > len(data):
            raise ValueError(f"truncated JPEG for {m.get('name')}")
        jpeg = data[pos:pos + jpeg_len]
        pos += jpeg_len
        cameras.append(
            CameraFrame(
                name=str(m["name"]),
                width=int(m["width"]),
                height=int(m["height"]),
                K=np.asarray(m["K"], dtype=np.float64),
                lidar2img=np.asarray(m["lidar2img"], dtype=np.float64),
                jpeg=jpeg,
                timestamp=float(m.get("timestamp", 0.0)),
            )
        )
    if pos != len(data):
        raise ValueError(f"trailing bytes: {len(data) - pos}")
    return CameraBundle(frame_idx=int(frame_idx), timestamp=float(timestamp), cameras=cameras)
