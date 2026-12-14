#!/usr/bin/env python3
"""CPU-only test for the S7 6-camera ModelInput wrapper.

Verifies:
  * an SDK `ModelInput` is preserved unchanged;
  * 6 ordered cameras are attached with K (3x3) / lidar2img (3x4);
  * JPEG decodes to HxWx3 BGR;
  * the remote payload keeps existing keys and adds a binary `cameras` blob;
  * no `bev` camera is included.

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

import json
from pathlib import Path

import cv2
import numpy as np

from s7_camera_model_input import add_cameras_to_payload, wrap_model_input
from sparsedrivev2_camera_bundle import CameraBundle, CameraFrame, decode_camera_bundle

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
                timestamp=2.0,
            )
        )
    bundle = CameraBundle(frame_idx=9, timestamp=2.0, cameras=frames)

    from contracts import ModelInput

    base = ModelInput(
        frame_idx=9,
        timestamp=2.0,
        speed=3.5,
        command="LANEFOLLOW",
        target_point=np.array([10.0, 0.0], dtype=np.float32),
        route_ego=np.zeros((20, 2), dtype=np.float32),
        ego_pose=(1.0, 2.0, 0.3),
    )
    wrapped = wrap_model_input(base, bundle)
    assert wrapped.base is base
    assert wrapped.base.frame_idx == 9
    assert wrapped.base.timestamp == 2.0
    assert wrapped.base.speed == 3.5
    assert wrapped.base.command == "LANEFOLLOW"
    assert np.allclose(wrapped.base.target_point, [10.0, 0.0])

    assert [c.name for c in wrapped.cameras] == ORDER
    assert len(wrapped.cameras) == 6
    for a, c in zip(frames, wrapped.cameras):
        assert c.width == 1600 and c.height == 900
        assert c.K.shape == (3, 3)
        assert c.lidar2img.shape == (3, 4)
        assert np.array_equal(c.K, a.K)
        assert np.array_equal(c.lidar2img, a.lidar2img)
        assert c.image.shape == (900, 1600, 3)
    assert all("bev" not in c.name.lower() for c in wrapped.cameras)

    payload = {"frame_idx": 9, "timestamp": 2.0, "speed": 3.5, "command": "LANEFOLLOW"}
    merged = add_cameras_to_payload(payload, bundle)
    assert merged["frame_idx"] == 9
    assert merged["timestamp"] == 2.0
    assert merged["speed"] == 3.5
    assert merged["command"] == "LANEFOLLOW"
    cameras = merged["cameras"]
    assert cameras["format"] == "ivfc_cam1"
    assert cameras["camera_order"] == ORDER
    assert cameras["blob"].startswith(b"IVFCAM1\n")
    back = decode_camera_bundle(cameras["blob"])
    assert [c.name for c in back.cameras] == ORDER

    print("OK: S7 6-camera ModelInput wrapper (CPU only).")
    print("  SDK ModelInput fields preserved: frame_idx/timestamp/speed/command/target/route")
    print("  6 cameras attached: K 3x3, lidar2img 3x4, JPEG -> 900x1600x3 BGR")
    print("  remote payload keeps existing keys + binary cameras blob (ivfc_cam1)")
    print("  no bev camera; SDK unchanged (wrapper only)")
    print(f"  cameras blob={len(cameras['blob'])/1024:.1f} KiB")


if __name__ == "__main__":
    main()
