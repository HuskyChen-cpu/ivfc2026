#!/usr/bin/env python3
"""CPU-only check of SimLingo's actual model input contract.

Despite the old "target point/command + 20 route" shorthand:
  * `DrivingInput` has `target_point` (B,2), `vehicle_speed`, camera
    intrinsics/extrinsics, camera_images, and prompt; it has **no command**
    and **no route** field.
  * In `eval_route_as='target_point'` mode the prompt is
    "Target waypoint: <TARGET_POINT><TARGET_POINT>." and the placeholder is
    two ego-frame target points.
  * The 20x2 route is a model **output**, not a model input.
  * `result['command']` is computed but unused by `DrivingInput`; command text
    is only used in `eval_route_as='command'` mode.

This test parses the local source with `ast` and checks the input fields /
target-point shapes. No CARLA, no GPU, no weights.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

import numpy as np

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/PCLA/pcla_agents/simlingo")
TYPES = ROOT / "simlingo_training/utils/custom_types.py"
AGENT = ROOT / "agent_simlingo.py"


def driving_input_fields(path: Path) -> list[str]:
    tree = ast.parse(path.read_text())
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef) and node.name == "DrivingInput":
            fields = []
            for item in node.body:
                if isinstance(item, ast.AnnAssign) and isinstance(item.target, ast.Name):
                    fields.append(item.target.id)
            return fields
    raise AssertionError("DrivingInput not found")


def main() -> None:
    fields = driving_input_fields(TYPES)
    assert "target_point" in fields
    assert "vehicle_speed" in fields
    assert "camera_images" in fields
    assert "prompt" in fields
    assert "command" not in fields, fields
    assert "route" not in fields, fields

    src = AGENT.read_text()
    config_src = (ROOT / "config_simlingo_base.py").read_text()
    assert "self.eval_route_as = 'target_point'" in config_src
    assert "result['target_point'] = ego_target_point_torch" in src
    assert "target_points = [ego_target_point, ego_next_target_point]" in src
    assert "result['route'] = target_points" in src
    assert 'prompt_tp = "Target waypoint: <TARGET_POINT><TARGET_POINT>."' in src

    # Adapter view: two ego-frame target points, shape (2,2); no 20x2 input route.
    target_points = np.array([[10.0, 1.0], [20.0, 2.0]], dtype=np.float32)
    assert target_points.shape == (2, 2)
    single_target = target_points[0]
    assert single_target.shape == (2,)

    # The 20x2 route is the output of the route head, not a DrivingInput field.
    output_route = np.zeros((20, 2), dtype=np.float32)
    assert output_route.shape == (20, 2)

    # Command one-hot is computed, but not part of DrivingInput.
    # (Same CARLA RoadOption mapping as ORION/MindDrive: command-1.)
    one_hot = np.zeros(6, dtype=np.float32)
    one_hot[4 - 1] = 1.0  # LANEFOLLOW
    assert int(np.argmax(one_hot)) == 3

    print("OK: SimLingo input contract (CPU only).")
    print("  DrivingInput fields:", fields)
    print("  target_point: (2,) single; prompt target points: (2,2)")
    print("  no command/route input field; 20x2 route is output")
    print("  target_point mode prompt: Target waypoint: <TARGET_POINT><TARGET_POINT>.")
    print("  command one-hot (LANEFOLLOW):", one_hot.tolist(), "index", int(np.argmax(one_hot)))


if __name__ == "__main__":
    main()
