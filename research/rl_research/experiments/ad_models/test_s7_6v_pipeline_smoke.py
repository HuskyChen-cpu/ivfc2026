#!/usr/bin/env python3
"""CPU-only S7 6V pipeline smoke: ModelInput -> 6 cameras -> backend -> controller.

This is a plumbing test, not a model/CARLA run:
  * build an SDK `ModelInput` with route/target/ego pose;
  * attach 6 fixed-rig cameras via `ModelInputWithCameras`;
  * a mock 6V backend validates the cameras and returns a 6x2 trajectory;
  * feed the trajectory to the official `TrajectoryController` and check the
    control dict is finite/in-bounds.

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import cv2
import numpy as np

EXAMPLES = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/sdk/examples")
if str(EXAMPLES) not in sys.path:
    sys.path.insert(0, str(EXAMPLES))

from ivfc_agent.config import ControlSettings  # noqa: E402
from ivfc_agent.contracts import ModelInput, TrajectoryPrediction  # noqa: E402
from ivfc_agent.controller import CONTROL_KEYS, TrajectoryController  # noqa: E402

from s7_camera_model_input import wrap_model_input  # noqa: E402
from sparsedrivev2_camera_bundle import CameraBundle, CameraFrame  # noqa: E402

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


class Mock6VBackend:
    name = "mock6v"

    def __init__(self) -> None:
        self.calls = 0

    def load(self) -> None:
        pass

    def infer(self, wrapped) -> TrajectoryPrediction:
        assert [c.name for c in wrapped.cameras] == ORDER
        assert len(wrapped.cameras) == 6
        for c in wrapped.cameras:
            assert c.K.shape == (3, 3)
            assert c.lidar2img.shape == (3, 4)
            assert c.image.shape == (900, 1600, 3)
        base = wrapped.base
        self.calls += 1
        # 5 m/s * 0.5 s = 2.5 m per point, straight.
        traj = np.stack([np.arange(1, 7) * 2.5, np.zeros(6)], axis=-1)
        return TrajectoryPrediction(
            traj=traj,
            route=base.route_ego,
            decision="mock6v",
            source="mock6v",
            frame_idx=base.frame_idx,
            timestamp=base.timestamp,
            ego_pose=base.ego_pose,
        )


def main() -> None:
    cal = json.loads(CAL.read_text())
    frames = [
        CameraFrame(
            name=name,
            width=1600,
            height=900,
            K=np.asarray(cal["cameras"][name]["cam_intrinsic"], dtype=np.float64),
            lidar2img=np.asarray(cal["cameras"][name]["lidar2img"], dtype=np.float64),
            jpeg=make_jpeg(i),
            timestamp=3.0,
        )
        for i, name in enumerate(ORDER)
    ]
    bundle = CameraBundle(frame_idx=11, timestamp=3.0, cameras=frames)

    route = np.stack([np.arange(20, dtype=np.float32), np.zeros(20, np.float32)], axis=-1)
    base = ModelInput(
        frame_idx=11,
        timestamp=3.0,
        speed=4.0,
        command="LANEFOLLOW",
        target_point=np.array([10.0, 0.0], dtype=np.float32),
        route_ego=route,
        ego_pose=(10.0, 20.0, 0.0),
    )
    wrapped = wrap_model_input(base, bundle)
    pred = Mock6VBackend().infer(wrapped)
    assert pred.traj.shape == (6, 2)
    assert pred.route.shape == (20, 2)
    assert pred.frame_idx == 11
    assert pred.ego_pose == (10.0, 20.0, 0.0)

    controller = TrajectoryController(ControlSettings())
    control = controller.control(pred.route, pred.traj, speed=4.0, dt=0.05)
    assert set(control) == set(CONTROL_KEYS)
    for key in ("throttle", "brake", "steer"):
        assert np.isfinite(control[key]), (key, control[key])
    assert 0.0 <= control["throttle"] <= 1.0
    assert 0.0 <= control["brake"] <= 1.0
    assert -1.0 <= control["steer"] <= 1.0
    assert isinstance(control["reverse"], bool)
    assert isinstance(control["hand_brake"], bool)

    print("OK: S7 6V pipeline smoke (CPU only).")
    print("  ModelInput -> 6 cameras (K 3x3/lidar2img 3x4/BGR 900x1600) -> mock6v")
    print("  mock6v returns 6x2 @0.5s (straight 5 m/s) + 20x2 route")
    print(f"  controller: throttle={control['throttle']:.3f} brake={control['brake']:.3f} steer={control['steer']:.3f}")
    print("  => S7 6V plumbing works without CARLA; real model/FOV smoke still needed")


if __name__ == "__main__":
    main()
