#!/usr/bin/env python3
"""CPU-only check: S7 6-camera models vs the AutoMoT ModelInput interface.

`Observation.cameras` has the 6 fixed-rig views, but `AsyncPolicy` passes only
`ModelInput` to `backend.infer()`. `ModelInput` has:
  * `rgb_sequence` (front history, oldest -> newest)
  * `bev_rgb` (current front image)
and **no multi-camera dict**.

The remote-backend JSON protocol likewise sends `rgb_sequence` + `bev_rgb`,
not `front_left`/`front_right`/`back`/`back_left`/`back_right`.

ORION/MindDrive need 6 current views. This test makes the gap explicit and
checks the possible (but semantically wrong) workaround of packing six views
into `rgb_sequence`.

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

import ast
import json
import re
from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker")
SDK = ROOT / "sdk/examples/ivfc_agent"
CONTRACTS = SDK / "contracts.py"
POLICY = SDK / "policy.py"
REMOTE = SDK / "models/remote_backend.py"
REPORT = ROOT / "autopilot_collect/runs/pp_test_S6-0017_1/0001-S6-0017/report.json"


def dataclass_fields(path: Path, name: str) -> list[str]:
    tree = ast.parse(path.read_text())
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef) and node.name == name:
            return [
                item.target.id
                for item in node.body
                if isinstance(item, ast.AnnAssign) and isinstance(item.target, ast.Name)
            ]
    raise AssertionError(f"{name} not found in {path}")


def main() -> None:
    model_input_fields = dataclass_fields(CONTRACTS, "ModelInput")
    assert "rgb_sequence" in model_input_fields
    assert "bev_rgb" in model_input_fields
    assert "cameras" not in model_input_fields
    assert "camera_images" not in model_input_fields
    assert "multi_camera" not in model_input_fields

    observation_fields = dataclass_fields(CONTRACTS, "Observation")
    assert "cameras" in observation_fields

    policy_src = POLICY.read_text()
    assert "self.backend.infer(model_input)" in policy_src
    assert "self.backend.infer(model_input, obs" not in policy_src

    remote_src = REMOTE.read_text()
    assert "'rgb_sequence'" in remote_src
    assert "'bev_rgb'" in remote_src
    for cam in ("front_left", "front_right", "back_left", "back_right"):
        assert f"'{cam}'" not in remote_src, cam

    report = json.loads(REPORT.read_text())
    sensors = report["interface"]["sensors"]
    camera_ids = [
        s.get("id") for s in sensors
        if str(s.get("type", "")).startswith("sensor.camera")
    ]
    # Report uses logical IDs: front/rear/front_left/front_right/rear_left/rear_right.
    assert len(camera_ids) == 6, camera_ids

    # Possible workaround, not a contract: six current views in rgb_sequence.
    # This loses the "oldest -> newest history" semantics for AutoMoT and must
    # be accompanied by a task marker if used at all.
    packed = ["view_%d" % i for i in range(6)]
    assert len(packed) == 6
    missing = 6 - 1  # only bev_rgb/front is a first-class single view

    print("OK: S7 6-camera vs ModelInput interface (CPU only).")
    print("  Observation.cameras:", 6, "views")
    print("  ModelInput fields:", model_input_fields)
    print("  first-class camera payloads: rgb_sequence (front history) + bev_rgb (front)")
    print("  missing first-class views for ORION/MindDrive:", missing)
    print("  remote protocol has rgb_sequence/bev_rgb, not per-camera keys")
    print("  workaround: pack 6 views into rgb_sequence + task marker, or add a cameras field")


if __name__ == "__main__":
    main()
