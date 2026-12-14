#!/usr/bin/env python3
"""CPU-only Longest6 v2 parser integration check.

Runs the actual carla_garage leaderboard RouteParser with a minimal CARLA stub:
- 36 split files should parse (keypoints, scenarios, weather)
- combined longest6.xml should fail because it lacks <waypoints>/<scenarios>

No CARLA/GPU.
"""
from __future__ import annotations

import sys
import types
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/research/rl_research")
REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models")
CG = REPO / "carla_garage"
L6 = REPO / "longest6"


def install_stubs() -> None:
    carla = types.ModuleType("carla")

    class Location:
        def __init__(self, x=0.0, y=0.0, z=0.0):
            self.x, self.y, self.z = float(x), float(y), float(z)

    class Rotation:
        def __init__(self, pitch=0.0, yaw=0.0, roll=0.0):
            self.pitch, self.yaw, self.roll = float(pitch), float(yaw), float(roll)

    class Transform:
        def __init__(self, location=None, rotation=None):
            self.location = location or Location()
            self.rotation = rotation or Rotation()

    class WeatherParameters:
        def __init__(self, **kwargs):
            self.sun_altitude_angle = kwargs.get("sun_altitude_angle", 70)
            self.cloudiness = kwargs.get("cloudiness", 50)
            for k in (
                "precipitation", "precipitation_deposits", "wetness",
                "wind_intensity", "sun_azimuth_angle", "fog_density",
                "fog_distance", "fog_falloff", "scattering_intensity",
                "mie_scattering_scale",
            ):
                setattr(self, k, 0.0)
            for k, v in kwargs.items():
                setattr(self, k, v)

    carla.Location = Location
    carla.Rotation = Rotation
    carla.Transform = Transform
    carla.WeatherParameters = WeatherParameters
    sys.modules["carla"] = carla

    agents = types.ModuleType("agents")
    nav = types.ModuleType("agents.navigation")
    lp = types.ModuleType("agents.navigation.local_planner")

    class RoadOption:
        LEFT = 1
        RIGHT = 2
        STRAIGHT = 3
        LANEFOLLOW = 4
        CHANGELANELEFT = 5
        CHANGELANERIGHT = 6

    lp.RoadOption = RoadOption
    sys.modules["agents"] = agents
    sys.modules["agents.navigation"] = nav
    sys.modules["agents.navigation.local_planner"] = lp


def main() -> None:
    install_stubs()
    sys.path.insert(0, str(CG / "scenario_runner_autopilot"))
    sys.path.insert(0, str(CG / "leaderboard_autopilot"))
    from leaderboard.utils.route_parser import RouteParser

    split_files = sorted((L6 / "longest6_split").glob("*.xml"))
    assert len(split_files) == 36
    total_keypoints = 0
    total_scenarios = 0
    for f in split_files:
        configs = RouteParser.parse_routes_file(str(f))
        assert len(configs) == 1, (f.name, len(configs))
        cfg = configs[0]
        rt = ET.parse(f).getroot().find("route")
        expected_pos = len(rt.findall("./waypoints/position"))
        expected_scen = len(rt.findall("./scenarios/scenario"))
        assert len(cfg.keypoints) == expected_pos, (f.name, len(cfg.keypoints), expected_pos)
        assert len(cfg.scenario_configs) == expected_scen, (f.name, len(cfg.scenario_configs), expected_scen)
        assert len(cfg.weather) >= 1
        assert cfg.town == rt.get("town")
        total_keypoints += len(cfg.keypoints)
        total_scenarios += len(cfg.scenario_configs)

    # Combined legacy XML must fail with this parser (no <waypoints>/<scenarios>).
    failed = False
    try:
        RouteParser.parse_routes_file(str(L6 / "longest6.xml"))
    except Exception as exc:
        failed = True
        err = f"{type(exc).__name__}: {exc}"
    assert failed, "combined longest6.xml unexpectedly parsed"

    print("OK: Longest6 v2 parser integration (CPU only).")
    print(f"  split files parsed: 36/36; keypoints={total_keypoints}; scenarios={total_scenarios}")
    print("  combined longest6.xml failed as expected:", err[:90])
    print("  stub CARLA only; no GPU/CARLA")


if __name__ == "__main__":
    main()
