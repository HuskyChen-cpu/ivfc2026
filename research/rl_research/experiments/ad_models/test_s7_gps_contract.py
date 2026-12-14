#!/usr/bin/env python3
"""CPU-only S7 route/GPS contract check.

fixed-rig SDK `ModelInput` provides:
  route_ego (N,2), route_world (N,2), ego_pose (x,y,yaw), speed, command str
but ORION/MindDrive agents read CARLA-like `input_data['GPS']` (lat,lon),
`input_data['IMU']` (compass), `input_data['SPEED']` and solve `lat_ref/lon_ref`
from a GPS global plan + world plan.

This script demonstrates that a synthetic GPS route can be generated from local
world coordinates with the **same** Mercator formula used by ORION/MindDrive
`gps_to_location()`, so a fixed-rig -> PCLA bridge adapter is possible. It does
not run CARLA or a model.
"""
from __future__ import annotations

import math

import numpy as np

R = 6378137.0


def gps_to_location(lat: float, lon: float, lat_ref: float, lon_ref: float) -> tuple[float, float]:
    scale = math.cos(lat_ref * math.pi / 180.0)
    my = math.log(math.tan((lat + 90.0) * math.pi / 360.0)) * (R * scale)
    mx = (lon * (math.pi * R * scale)) / 180.0
    y = scale * R * math.log(math.tan((90.0 + lat_ref) * math.pi / 360.0)) - my
    x = mx - scale * lon_ref * math.pi * R / 180.0
    return x, y


def location_to_gps(x: float, y: float, lat_ref: float, lon_ref: float) -> tuple[float, float]:
    scale = math.cos(lat_ref * math.pi / 180.0)
    my = scale * R * math.log(math.tan((90.0 + lat_ref) * math.pi / 360.0)) - y
    mx = x + scale * lon_ref * math.pi * R / 180.0
    lat = 2.0 * math.atan(math.exp(my / (scale * R))) * 180.0 / math.pi - 90.0
    lon = mx * 180.0 / (math.pi * R * scale)
    return lat, lon


def main() -> None:
    lat_ref, lon_ref = 42.0, 2.0
    world = np.array([[0.0, 0.0], [10.0, 0.0], [20.0, 2.0], [30.0, 5.0]])
    gps = [location_to_gps(x, y, lat_ref, lon_ref) for x, y in world]
    back = np.array([gps_to_location(lat, lon, lat_ref, lon_ref) for lat, lon in gps])
    err = np.max(np.linalg.norm(back - world, axis=1))
    print("world -> GPS -> world max error (m):", err)
    assert err < 1e-6

    # Representative command mapping; ORION/MindDrive command2hot expects an int,
    # while fixed-rig ModelInput.command is a string.
    # Actual CARLA RoadOption: LEFT=1, RIGHT=2, STRAIGHT=3, LANEFOLLOW=4,
    # CHANGELANELEFT=5, CHANGELANERIGHT=6. See test_command_mapping.py.
    command_map = {
        "LEFT": 1,
        "RIGHT": 2,
        "STRAIGHT": 3,
        "LANEFOLLOW": 4,
        "CHANGELANELEFT": 5,
        "CHANGELANERIGHT": 6,
    }
    assert command_map["LANEFOLLOW"] == 4
    print("command mapping example:", command_map)
    print("\nOK: synthetic GPS route round-trips through agent gps_to_location(); "
          "fixed-rig ModelInput.command needs string->int mapping.")


if __name__ == "__main__":
    main()
