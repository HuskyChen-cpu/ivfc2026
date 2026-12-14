#!/usr/bin/env python3
"""CPU-only B2D 0.0.4 + Fail2Drive route-parser compatibility check.

Runs the actual carla_garage RouteParser with a minimal CARLA stub:
- B2D 0.0.4 val: 220 routes in one XML
- Fail2Drive: 200 split XMLs (100 Base + 100 Generalization)

No CARLA/GPU.
"""
from __future__ import annotations

import sys
import types
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/research/rl_research")
DATA = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models")
B2D = DATA / "bench2drive_004/bench2drive_0.0.4_val.xml"
F2D = DATA / "fail2drive/fail2drive_split"
CG = DATA / "carla_garage"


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

    # B2D 0.0.4 val: 220 routes in one file.
    b2d_configs = RouteParser.parse_routes_file(str(B2D))
    assert len(b2d_configs) == 220
    b2d_kp = [len(c.keypoints) for c in b2d_configs]
    b2d_scen = [len(c.scenario_configs) for c in b2d_configs]
    b2d_towns = Counter(c.town for c in b2d_configs)
    assert min(b2d_kp) == 17 and max(b2d_kp) == 68
    assert all(k > 0 for k in b2d_kp)
    assert all(s >= 0 for s in b2d_scen)

    # F2D: 200 split files; one route each, 2 keypoints.
    f2d_files = sorted(F2D.glob("*.xml"))
    assert len(f2d_files) == 200
    f2d_kp = []
    f2d_scen = []
    f2d_types = Counter()
    f2d_weathers = []
    splits = Counter()
    for f in f2d_files:
        configs = RouteParser.parse_routes_file(str(f))
        assert len(configs) == 1, f.name
        cfg = configs[0]
        f2d_kp.append(len(cfg.keypoints))
        f2d_scen.append(len(cfg.scenario_configs))
        f2d_weathers.append(len(cfg.weather))
        for s in cfg.scenario_configs:
            f2d_types[s.type] += 1
        splits[f.name.split("_")[0]] += 1

    assert set(f2d_kp) == {2}
    assert Counter(f2d_scen) == Counter({1: 159, 0: 31, 2: 10})
    assert splits == Counter({"Base": 100, "Generalization": 100})
    assert len(f2d_types) == 31
    assert f2d_types["ConstructionObstaclePedestrian"] == 5
    assert f2d_types["RoadBlocked"] == 10
    assert f2d_types["ObscuredStopSign"] == 10
    assert all(w >= 1 for w in f2d_weathers)

    # 31 Base routes have empty <scenarios/>; their Gen counterparts add a scenario.
    zero_base = []
    for f in f2d_files:
        if not f.name.startswith("Base_"):
            continue
        cfg = RouteParser.parse_routes_file(str(f))[0]
        if len(cfg.scenario_configs) == 0:
            zero_base.append(f.name)
            gf = F2D / f.name.replace("Base_", "Generalization_", 1).replace(
                f.name.split("_")[-1].split(".")[0],
                str(int(f.name.split("_")[-1].split(".")[0]) + 1000).zfill(4),
            )
            assert gf.exists(), gf
            gcfg = RouteParser.parse_routes_file(str(gf))[0]
            assert len(gcfg.scenario_configs) >= 1, gf
    assert len(zero_base) == 31
    assert all(f.startswith("Base_") for f in zero_base)

    print("OK: B2D 0.0.4 + Fail2Drive parser compatibility (CPU only).")
    print("  B2D val: 220 routes; keypoints", (min(b2d_kp), max(b2d_kp)), "total", sum(b2d_kp))
    print("  B2D scenarios total", sum(b2d_scen), "towns", dict(b2d_towns))
    print("  F2D: 200 routes; keypoints all 2; scenario counts", dict(Counter(f2d_scen)))
    print("  F2D 31 Base empty scenarios; Gen counterparts add scenario")
    print("  F2D split", dict(splits), "types", len(f2d_types), "weathers >=1", all(w >= 1 for w in f2d_weathers))
    print("  stub CARLA only; no GPU/CARLA")


if __name__ == "__main__":
    main()
