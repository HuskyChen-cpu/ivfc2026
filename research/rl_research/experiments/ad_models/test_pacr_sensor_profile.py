#!/usr/bin/env python3
"""CPU-only Bench2Drive-PACR vehicle/sensor profile compatibility check.

Compares Bench2Drive-PACR's four vehicle profiles with the IVFC fixed-rig
(6 cameras + 1 LiDAR + 5 radar + IMU/GPS). No CARLA/GPU.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import yaml

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/research/rl_research")
PACR = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/pacr")
SNAP = PACR / "bench2drive_pacr"
RIG = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/sdk/ivfc_mkz_scene0061_rig.json")


def main() -> None:
    profiles = yaml.safe_load((SNAP / "vehicles.yaml").read_text())
    weather = yaml.safe_load((SNAP / "weather_friction.yaml").read_text())
    vehicles_py = (SNAP / "vehicles.py").read_text()
    wrapper = (SNAP / "agent_wrapper.py").read_text()
    rig = json.loads(RIG.read_text())
    sensors = rig["sensors"]

    assert set(profiles) == {"passenger", "micro", "performance", "van"}
    assert profiles["passenger"]["blueprint"] == "vehicle.lincoln.mkz_2020"
    assert profiles["passenger"]["sensors"] == {}
    expected_bp = {
        "micro": "vehicle.micro.microlino",
        "performance": "vehicle.mercedes.coupe_2020",
        "van": "vehicle.mercedes.sprinter",
    }
    cam_ids = {
        "CAM_FRONT", "CAM_FRONT_LEFT", "CAM_FRONT_RIGHT",
        "CAM_BACK", "CAM_BACK_LEFT", "CAM_BACK_RIGHT",
    }
    for name, bp in expected_bp.items():
        assert profiles[name]["blueprint"] == bp
        mounts = profiles[name]["sensors"]
        assert set(mounts) == cam_ids | {"IMU", "GPS"}
        assert not any("LIDAR" in k or "RADAR" in k for k in mounts)
        assert len([k for k in mounts if k.startswith("CAM_")]) == 6

    # Fixed-rig: 6 cameras + 5 radar + 1 lidar + IMU/GPS.
    assert set(sensors) == (
        cam_ids
        | {"RADAR_FRONT", "RADAR_FRONT_LEFT", "RADAR_FRONT_RIGHT", "RADAR_BACK_LEFT", "RADAR_BACK_RIGHT"}
        | {"LIDAR_TOP", "IMU", "GPS"}
    )
    # S7 camera/LiDAR/radar mounts are not the PACR body mounts.
    assert "Replace the translation only" in vehicles_py
    assert "Keeping agent mount" in vehicles_py and "warnings.warn" in vehicles_py
    assert "AXES = (\"x\", \"y\", \"z\")" in vehicles_py
    assert "sensor_id not in mounts" in vehicles_py

    # Challenge-mode sensor limits in agent_wrapper.py.
    assert "'sensor.camera.rgb': 4" in wrapper
    assert "'sensor.lidar.ray_cast': 1" in wrapper
    assert "'sensor.other.radar': 2" in wrapper
    assert "'sensor.camera.rgb': 8" in wrapper
    assert "'sensor.lidar.ray_cast': 2" in wrapper
    assert "'sensor.other.radar': 4" in wrapper
    assert "MAX_ALLOWED_RADIUS_SENSOR = 100.0" in wrapper
    assert "MAX_ALLOWED_RADIUS_SENSOR = 3.0" in wrapper
    assert "Too many {} used!" in wrapper

    # S7 fixed-rig counts exceed radar limits (5 > 4 in SENSORS; 5 > 2 in qualifier).
    assert len([k for k in sensors if k.startswith("RADAR_")]) == 5
    assert len([k for k in sensors if k.startswith("CAM_")]) == 6
    assert len([k for k in sensors if k.startswith("LIDAR_")]) == 1
    s7 = {"camera": 6, "lidar": 1, "radar": 5}
    assert s7["camera"] <= 8 and s7["lidar"] <= 2 and s7["radar"] > 4
    assert s7["camera"] > 4 and s7["radar"] > 2

    # Fixed-rig radii are below 3 m; PACR van front camera exceeds 3 m.
    def radius(points):
        return math.sqrt(sum(float(v) ** 2 for v in points))
    s7_radii = []
    for v in sensors.values():
        p = v.get("actor_location_m")
        if p is not None:
            s7_radii.append(radius(p))
    assert max(s7_radii) < 3.0
    assert radius(profiles["van"]["sensors"]["CAM_FRONT"]) > 3.0

    # Weather friction table.
    table = weather["precipitation_table"]
    assert table == [
        {"rain": 0, "scale": 1.0},
        {"rain": 30, "scale": 0.75},
        {"rain": 60, "scale": 0.55},
        {"rain": 100, "scale": 0.35},
    ]
    assert profiles["passenger"]["sensors"] == {}

    print("OK: PACR vehicle/sensor profile compatibility (CPU only).")
    print("  4 profiles; passenger native, 3 bodies mount 6 cameras + IMU/GPS")
    print("  no LiDAR/radar in micro/performance/van profiles")
    print("  S7 6V+1L+5R: radar 5 > SENSORS max 4; cameras 6 > qualifier 4")
    print("  remap_sensor moves known camera x/y/z only; unknown LiDAR/radar kept")
    print("  weather friction 0/30/60/100 -> 1.00/0.75/0.55/0.35")


if __name__ == "__main__":
    main()
