#!/usr/bin/env python3
"""CPU-only check: SimLingo model forward only consumes camera + prompt.

Static analysis of `simlingo_training/models` shows the model reads only:
  * `driving_input.camera_images`
  * `driving_input.prompt` / `driving_input.prompt_inference`

It does **not** read `target_point`, `vehicle_speed`, `camera_intrinsics`,
`camera_extrinsics`, or `image_sizes`. Target point and speed enter through the
prompt placeholders/string, not through those tensor fields.

A second latent issue: `agent_simlingo.py` unpacks H/W from the dynamic-preprocess
tiles (448x448) and then calls `get_camera_intrinsics(W, H, 110)`, while the
training datamodule calls it with the original image H/W. The model currently
ignores intrinsics, but any projection/visualization or future model use would
see a very different focal length.

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

import ast
import math
from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/PCLA/pcla_agents/simlingo")
MODELS = ROOT / "simlingo_training/models"
AGENT = ROOT / "agent_simlingo.py"
DATAMODULE = ROOT / "simlingo_training/dataloader/datamodule.py"
TYPES = ROOT / "simlingo_training/utils/custom_types.py"


def driving_input_uses(path: Path) -> set[str]:
    uses: set[str] = set()
    tree = ast.parse(path.read_text())
    for node in ast.walk(tree):
        if (
            isinstance(node, ast.Attribute)
            and isinstance(node.value, ast.Name)
            and node.value.id == "driving_input"
        ):
            uses.add(node.attr)
    return uses


def driving_input_fields(path: Path) -> list[str]:
    tree = ast.parse(path.read_text())
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef) and node.name == "DrivingInput":
            return [
                item.target.id
                for item in node.body
                if isinstance(item, ast.AnnAssign) and isinstance(item.target, ast.Name)
            ]
    raise AssertionError("DrivingInput not found")


def focal(width: int, fov_deg: float = 110.0) -> float:
    return width / (2.0 * math.tan(math.radians(fov_deg) / 2.0))


def main() -> None:
    fields = driving_input_fields(TYPES)
    assert "target_point" in fields
    assert "vehicle_speed" in fields
    assert "camera_intrinsics" in fields

    uses: set[str] = set()
    for path in MODELS.rglob("*.py"):
        uses |= driving_input_uses(path)
    assert uses == {"camera_images", "prompt", "prompt_inference"}, uses
    for unused in ("target_point", "vehicle_speed", "camera_intrinsics",
                   "camera_extrinsics", "image_sizes"):
        assert unused not in uses, unused

    agent_src = AGENT.read_text()
    assert "B, T, num_patches, C, H, W = processed_image.shape" in agent_src
    assert "get_camera_intrinsics(W, H, 110)" in agent_src
    assert "Current speed: {speed} m/s" in agent_src
    assert "Target waypoint: <TARGET_POINT><TARGET_POINT>." in agent_src

    data_src = DATAMODULE.read_text()
    assert "T, C, H, W = img_tmp.shape" in data_src
    assert "get_camera_intrinsics(W, H, 110)" in data_src

    f_448 = focal(448)
    f_1024 = focal(1024)
    assert f_448 < f_1024

    print("OK: SimLingo actual input usage (CPU only).")
    print("  DrivingInput fields:", fields)
    print("  model reads:", sorted(uses))
    print("  unused tensor fields: target_point, vehicle_speed,",
          "camera_intrinsics, camera_extrinsics, image_sizes")
    print("  prompt carries speed + target points: present")
    print(f"  agent intrinsics uses 448 -> fx={f_448:.1f}; training uses 1024 -> fx={f_1024:.1f}")
    print("  model currently ignores intrinsics; fixed-rig adapter should override K.")


if __name__ == "__main__":
    main()
