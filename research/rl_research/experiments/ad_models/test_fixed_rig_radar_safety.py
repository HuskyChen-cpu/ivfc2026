#!/usr/bin/env python3
"""CPU-only check: fixed-rig front radar vs safety-layer approximation.

`SafetyLayer._radar_front()` converts CARLA radar spherical returns
(depth, altitude, azimuth, velocity) to Cartesian **sensor-frame** XYZ and
returns them as if they were ego-frame points. The fixed-rig front radar is
mounted at x=+2.0184 m with yaw=-0.2 deg, so this is a conservative
approximation: radar depth is measured from the front bumper, not the ego
origin. The safety layer therefore under-estimates ego-frame distance by
about 2.02 m.

This test:
  1. synthesizes radar returns for known ego-frame targets;
  2. calls the real `SafetyLayer._radar_front()`;
  3. compares it with `geometry.sensor_to_ego()` using the flat radar spec;
  4. quantifies the distance bias.

No CARLA, no GPU, no model weights.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker")
SDK_EXAMPLES = ROOT / "sdk/examples"
sys.path.insert(0, str(SDK_EXAMPLES))

from ivfc_agent.geometry import sensor_to_ego  # noqa: E402
from ivfc_agent.safety_layer import SafetyLayer  # noqa: E402


def flat_radar_spec() -> dict:
    # Use the fixed-rig JSON directly; flatten the nested fields.
    rig = json.loads((ROOT / "sdk/ivfc_mkz_scene0061_rig.json").read_text())
    s = rig["sensors"]["RADAR_FRONT"]
    loc = s["actor_location_m"]
    rot = s["carla_rotation_deg"]
    return {
        "x": float(loc[0]),
        "y": float(loc[1]),
        "z": float(loc[2]),
        "roll": float(rot.get("roll", 0.0)),
        "pitch": float(rot.get("pitch", 0.0)),
        "yaw": float(rot.get("yaw", 0.0)),
    }


def radar_returns_for_ego_target(p_ego: np.ndarray, spec: dict) -> np.ndarray:
    """Invert sensor_to_ego for pitch=roll=0 (front radar only)."""
    yaw = math.radians(spec["yaw"])
    c, s = math.cos(yaw), math.sin(yaw)
    rot = np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]])
    t = np.array([spec["x"], spec["y"], spec["z"]])
    p_sensor = rot.T @ (np.asarray(p_ego, dtype=np.float64) - t)
    depth = float(np.linalg.norm(p_sensor))
    altitude = float(math.asin(p_sensor[2] / depth))
    azimuth = float(math.atan2(p_sensor[1], p_sensor[0]))
    # Radial velocity -5 m/s = approaching; sign is not the subject here.
    return np.array([[depth, altitude, azimuth, -5.0]], dtype=np.float64)


def main() -> None:
    spec = flat_radar_spec()
    assert abs(spec["x"] - 2.0184) < 1e-3
    assert abs(spec["yaw"] - (-0.2)) < 1e-3

    targets = [
        (np.array([10.0, 0.0, 0.4665]), "10m ahead, center"),
        (np.array([10.0, 2.0, 0.4665]), "10m ahead, 2m right"),
        (np.array([20.0, 0.0, 0.4665]), "20m ahead, center"),
    ]

    print("OK: fixed-rig front radar vs safety-layer approximation (CPU only).")
    print(f"  radar mount: x={spec['x']:.4f} m, z={spec['z']:.4f} m, yaw={spec['yaw']:.3f} deg")
    for p_ego, label in targets:
        raw = radar_returns_for_ego_target(p_ego, spec)
        request = {"sensors": {"radar_front": {"data": raw, "valid": True}}}
        pts_sensor, vel = SafetyLayer._radar_front(request)
        assert pts_sensor is not None and pts_sensor.shape == (1, 3)
        pts_ego = sensor_to_ego(pts_sensor, spec)
        dx = float(p_ego[0] - pts_sensor[0, 0])
        dy = float(p_ego[1] - pts_sensor[0, 1])
        assert dx > 1.9, (label, dx)
        print(
            f"  {label:24s} raw_depth={raw[0,0]:7.3f} "
            f"safety_xyz=({pts_sensor[0,0]:7.3f},{pts_sensor[0,1]:6.3f}) "
            f"ego_xyz=({pts_ego[0,0]:7.3f},{pts_ego[0,1]:6.3f}) "
            f"bias_dx={dx:5.2f}m dy={dy:5.2f}m"
        )

    print("  -> radar distance is conservative (under-estimates ego distance).")
    print("  -> if radar-only AEB/TTC needs ego distance, apply this flat spec")
    print("     or the 4x4 T_actor_from_sensor_carla before corridor filtering.")


if __name__ == "__main__":
    main()
