#!/usr/bin/env python3
"""CPU-only test for the isolated `ModelInputCameras` field proposal.

This validates the next step after the wrapper: adding `cameras` as a field on a
*subclass* of the SDK `ModelInput`, without touching the SDK:

  * `isinstance(x, ModelInput)` stays true;
  * every original `ModelInput` field is copied;
  * `dataclasses.replace(x, ...)` keeps the subclass and the cameras;
  * `cameras=None` keeps legacy `ModelInput` behavior.

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

import json
import sys
from dataclasses import fields, replace
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from s7_model_input_cameras_field import ModelInputCameras  # noqa: E402
from s7_camera_model_input import CameraInput  # noqa: E402
from sparsedrivev2_camera_bundle import CameraBundle, CameraFrame  # noqa: E402

from contracts import ModelInput  # noqa: E402

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker")
CAL = ROOT / "rl_research/experiments/ad_models/sparsedrivev2_fixed_rig_calib.json"
ORDER = ["CAM_FRONT", "CAM_FRONT_RIGHT", "CAM_FRONT_LEFT",
         "CAM_BACK", "CAM_BACK_LEFT", "CAM_BACK_RIGHT"]


def make_jpeg(seed: int) -> bytes:
    rng = np.random.default_rng(seed)
    img = rng.integers(0, 256, (900, 1600, 3), dtype=np.uint8)
    ok, buf = cv2.imencode(".jpg", img, [int(cv2.IMWRITE_JPEG_QUALITY), 20])
    assert ok
    return buf.tobytes()


def make_bundle() -> CameraBundle:
    cal = json.loads(CAL.read_text())
    frames = [
        CameraFrame(
            name=name,
            width=1600,
            height=900,
            K=np.asarray(cal["cameras"][name]["cam_intrinsic"], dtype=np.float64),
            lidar2img=np.asarray(cal["cameras"][name]["lidar2img"], dtype=np.float64),
            jpeg=make_jpeg(i),
            timestamp=5.5,
        )
        for i, name in enumerate(ORDER)
    ]
    return CameraBundle(frame_idx=23, timestamp=5.5, cameras=frames)


def make_base() -> ModelInput:
    route = np.stack([np.arange(30, dtype=np.float32), np.linspace(0, 2, 30, dtype=np.float32)], axis=-1)
    return ModelInput(
        frame_idx=23,
        timestamp=5.5,
        speed=4.25,
        command="LEFT",
        target_point=np.array([9.0, 1.5], dtype=np.float32),
        next_target_point=np.array([18.0, 2.5], dtype=np.float32),
        route_ego=route,
        ego_pose=(100.5, -20.25, 0.7),
        remaining_distance=321.0,
        task={"route_id": "unit-test"},
    )


def assert_same(a: object, b: object, label: str) -> None:
    if isinstance(a, np.ndarray) or isinstance(b, np.ndarray):
        assert np.array_equal(a, b), label
    else:
        assert a == b, (label, a, b)


def main() -> None:
    base = make_base()
    bundle = make_bundle()

    x = ModelInputCameras.from_model_input(base, bundle)

    assert isinstance(x, ModelInputCameras)
    assert isinstance(x, ModelInput)
    assert not hasattr(base, "cameras"), "base ModelInput must stay unchanged"

    for f in fields(ModelInput):
        assert_same(getattr(x, f.name), getattr(base, f.name), f"field {f.name}")

    assert [c.name for c in x.cameras] == ORDER
    assert len(x.cameras) == 6
    for cam, frame in zip(x.cameras, bundle.cameras):
        assert isinstance(cam, CameraInput)
        assert cam.name == frame.name
        assert cam.image.shape == (900, 1600, 3)
        assert cam.image.dtype == np.uint8
        assert cam.K.shape == (3, 3)
        assert cam.lidar2img.shape == (3, 4)
        assert np.array_equal(cam.K, frame.K)
        assert np.array_equal(cam.lidar2img, frame.lidar2img)

    y = replace(x, speed=6.0, command="RIGHT")
    assert isinstance(y, ModelInputCameras)
    assert y.speed == 6.0 and y.command == "RIGHT"
    assert y.frame_idx == base.frame_idx
    assert y.cameras is x.cameras
    assert np.array_equal(y.route_ego, base.route_ego)

    z = ModelInputCameras(frame_idx=1, timestamp=2.0)
    assert isinstance(z, ModelInput)
    assert z.cameras is None
    assert z.route_ego.shape == (0, 2)
    assert z.remaining_distance == 1e9

    expected = [f.name for f in fields(ModelInput)] + ["cameras"]
    assert [f.name for f in fields(ModelInputCameras)] == expected

    print("OK: S7 ModelInputCameras field prototype (CPU only).")
    print("  isinstance(ModelInputCameras, ModelInput) == True")
    print(f"  cameras={len(x.cameras)} order={ORDER}")
    print("  K 3x3 / lidar2img 3x4 / BGR 900x1600 all preserved")
    print("  replace(speed=6.0) keeps subclass + cameras + route")
    print("  cameras=None keeps legacy ModelInput behavior")
    print("  => `cameras` can be added as a subclass field; SDK unchanged")


if __name__ == "__main__":
    main()
