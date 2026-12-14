#!/usr/bin/env python3
"""CPU-only test for the 6-camera bundle prototype.

Verifies:
  * fixed-rig calibration loads 6 cameras in SparseDriveV2 order;
  * JPEG20 roundtrip preserves names, sizes, K (3x3), lidar2img (3x4);
  * binary container has no base64 overhead (metadata + JPEG only);
  * no `bev` camera is included;
  * corrupt/truncated/duplicate inputs are rejected.

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

import json
from pathlib import Path

import cv2
import numpy as np

from sparsedrivev2_camera_bundle import (
    CameraBundle,
    CameraFrame,
    decode_camera_bundle,
    encode_camera_bundle,
)

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker")
CAL = ROOT / "rl_research/experiments/ad_models/sparsedrivev2_fixed_rig_calib.json"
ORDER = ["CAM_FRONT", "CAM_FRONT_RIGHT", "CAM_FRONT_LEFT",
         "CAM_BACK", "CAM_BACK_LEFT", "CAM_BACK_RIGHT"]


def make_jpeg(width: int = 1600, height: int = 900, seed: int = 0) -> bytes:
    rng = np.random.default_rng(seed)
    img = rng.integers(0, 256, (height, width, 3), dtype=np.uint8)
    ok, buf = cv2.imencode(".jpg", img, [int(cv2.IMWRITE_JPEG_QUALITY), 20])
    assert ok
    return buf.tobytes()


def main() -> None:
    cal = json.loads(CAL.read_text())
    assert cal["camera_order"] == ORDER

    frames = []
    for i, name in enumerate(ORDER):
        cam = cal["cameras"][name]
        frames.append(
            CameraFrame(
                name=name,
                width=1600,
                height=900,
                K=np.asarray(cam["cam_intrinsic"], dtype=np.float64),
                lidar2img=np.asarray(cam["lidar2img"], dtype=np.float64),
                jpeg=make_jpeg(seed=i),
                timestamp=1.5,
            )
        )
    bundle = CameraBundle(frame_idx=42, timestamp=1.5, cameras=frames)
    blob = encode_camera_bundle(bundle)
    assert blob.startswith(b"IVFCAM1\n")

    back = decode_camera_bundle(blob)
    assert back.frame_idx == 42
    assert back.timestamp == 1.5
    assert [c.name for c in back.cameras] == ORDER
    assert len(back.cameras) == 6
    assert all("bev" not in c.name.lower() for c in back.cameras)

    jpeg_total = 0
    for a, b in zip(frames, back.cameras):
        assert a.name == b.name
        assert (a.width, a.height) == (b.width, b.height)
        assert np.array_equal(a.K, b.K)
        assert np.array_equal(a.lidar2img, b.lidar2img)
        assert a.jpeg == b.jpeg
        jpeg_total += len(a.jpeg)
        img = cv2.imdecode(np.frombuffer(b.jpeg, dtype=np.uint8), cv2.IMREAD_COLOR)
        assert img is not None and img.shape == (900, 1600, 3)

    overhead = len(blob) - jpeg_total
    assert 0 < overhead < 20_000, overhead
    assert len(blob) < 10 * 1024 * 1024

    # Reject duplicate names.
    try:
        CameraBundle(frame_idx=0, timestamp=0.0, cameras=[frames[0], frames[0]])
    except ValueError:
        pass
    else:
        raise AssertionError("duplicate names accepted")

    # Reject bad K/lidar2img.
    for bad_k, bad_l in (
        (np.zeros((2, 3)), np.zeros((3, 4))),
        (np.zeros((3, 3)), np.zeros((4, 4))),
    ):
        try:
            CameraFrame("X", 1, 1, bad_k, bad_l, b"x")
        except ValueError:
            pass
        else:
            raise AssertionError("bad calibration accepted")

    # Reject bad magic / truncation / trailing bytes.
    for bad in (b"BADMAGIC" + blob[8:], blob[:20], blob + b"x"):
        try:
            decode_camera_bundle(bad)
        except ValueError:
            pass
        else:
            raise AssertionError("corrupt bundle accepted")

    print("OK: S7 6-camera bundle prototype (CPU only).")
    print(f"  cameras={len(back.cameras)} order={ORDER}")
    print(f"  K=3x3, lidar2img=3x4, JPEG20 roundtrip preserved")
    print(f"  payload={len(blob)/1024:.1f} KiB, JPEG={jpeg_total/1024:.1f} KiB, overhead={overhead} B")
    print("  no bev camera; duplicate/corrupt/truncated inputs rejected")
    print("  => reference for ModelInput.cameras + remote binary payload (SDK unchanged)")


if __name__ == "__main__":
    main()
