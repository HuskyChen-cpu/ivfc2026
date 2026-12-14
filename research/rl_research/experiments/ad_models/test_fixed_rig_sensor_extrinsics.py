#!/usr/bin/env python3
"""CPU-only check: fixed-rig sensor extrinsics vs SDK `sensor_to_ego`.

The rig JSON provides both:
  * `actor_location_m` + `carla_rotation_deg` (nested human-readable)
  * `T_actor_from_sensor_carla` (authoritative 4x4)

The SDK's `bev._spec_pose()` + `bev._carla_rotation_matrix()` support the nested
fields. `geometry.sensor_to_ego()` only supports **flat** `x/y/z/roll/pitch/yaw`
and silently uses zeros for nested specs. `bev.sensor_xyz_to_ego()` prefers
`geometry.sensor_to_ego()` and returns its result if the shape matches, so it
also returns identity for nested rig JSON instead of falling back.

This test:
  1. verifies all 14 authoritative matrices match `_spec_pose` +
     `_carla_rotation_matrix`;
  2. verifies the flat-spec path of `sensor_to_ego` matches the matrix;
  3. documents the nested-spec identity trap and the flatten workaround.

No CARLA, no GPU, no model weights.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker")
RIG = ROOT / "sdk/ivfc_mkz_scene0061_rig.json"
SDK_EXAMPLES = ROOT / "sdk/examples"
sys.path.insert(0, str(SDK_EXAMPLES))

from ivfc_agent.bev import (  # noqa: E402
    _carla_rotation_matrix,
    _spec_pose,
    sensor_xyz_to_ego,
)
from ivfc_agent.geometry import sensor_to_ego  # noqa: E402


def matrix_from_nested_spec(spec: dict) -> np.ndarray:
    x, y, z, roll, pitch, yaw = _spec_pose(spec)
    out = np.eye(4, dtype=np.float64)
    out[:3, :3] = _carla_rotation_matrix(roll, pitch, yaw)
    out[:3, 3] = [x, y, z]
    return out


def flat_spec(spec: dict) -> dict:
    loc = spec["actor_location_m"]
    rot = spec["carla_rotation_deg"]
    return {
        "x": float(loc[0]),
        "y": float(loc[1]),
        "z": float(loc[2]),
        "roll": float(rot.get("roll", 0.0)),
        "pitch": float(rot.get("pitch", 0.0)),
        "yaw": float(rot.get("yaw", 0.0)),
    }


def main() -> None:
    rig = json.loads(RIG.read_text())
    sensors = rig["sensors"]
    assert isinstance(sensors, dict) and sensors

    max_error = 0.0
    rows = []
    for sid, spec in sensors.items():
        authoritative = np.asarray(spec["T_actor_from_sensor_carla"], dtype=np.float64)
        reconstructed = matrix_from_nested_spec(spec)
        err = float(np.max(np.abs(authoritative - reconstructed)))
        max_error = max(max_error, err)
        rows.append((sid, spec.get("type", ""), err))
        assert err < 1e-9, (sid, err)

    # Correct path: flatten the rig spec before `geometry.sensor_to_ego`.
    lidar_spec = sensors["LIDAR_TOP"]
    lidar_T = np.asarray(lidar_spec["T_actor_from_sensor_carla"], dtype=np.float64)
    points = np.array(
        [
            [1.0, 0.0, 0.0, 11.0],
            [0.0, 1.0, 0.0, 22.0],
            [0.0, 0.0, 1.0, 33.0],
        ],
        dtype=np.float64,
    )
    expected = (lidar_T @ np.hstack([points[:, :3], np.ones((3, 1))]).T).T

    flat = flat_spec(lidar_spec)
    ego_flat = sensor_to_ego(points, flat)
    assert np.allclose(ego_flat[:, :3], expected[:, :3], atol=1e-9), (ego_flat, expected)
    assert np.allclose(ego_flat[:, 3], points[:, 3]), ego_flat[:, 3]

    # Trap: nested rig spec is silently treated as identity by shared geometry.
    ego_nested = sensor_to_ego(points, lidar_spec)
    assert np.allclose(ego_nested[:, :3], points[:, :3], atol=1e-12), ego_nested
    bev_nested = sensor_xyz_to_ego(points[:, :3], lidar_spec)
    assert np.allclose(bev_nested, points[:, :3], atol=1e-12), bev_nested

    # Flat path through the BEV helper also matches the matrix.
    bev_flat = sensor_xyz_to_ego(points[:, :3], flat)
    assert np.allclose(bev_flat, expected[:, :3], atol=1e-9), (bev_flat, expected)

    print("OK: fixed-rig sensor extrinsics (CPU only).")
    print(f"  sensors checked: {len(rows)}; max matrix error: {max_error:.3e}")
    for sid, kind, err in rows:
        print(f"  {sid:20s} {kind:12s} maxerr={err:.3e}")
    print("  flat sensor_to_ego maxerr:", float(np.max(np.abs(ego_flat[:, :3] - expected[:, :3]))))
    print("  nested LIDAR_TOP -> sensor_to_ego is IDENTITY (trap)")
    print("  nested LIDAR_TOP -> bev.sensor_xyz_to_ego is IDENTITY (same trap)")
    print("  workaround: flatten to x/y/z/roll/pitch/yaw before sensor_to_ego.")


if __name__ == "__main__":
    main()
