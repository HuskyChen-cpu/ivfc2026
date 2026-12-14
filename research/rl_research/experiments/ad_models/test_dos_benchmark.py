#!/usr/bin/env python3
"""CPU-only DOS benchmark parser/version/sensor compatibility check.

DOS = DriveOcclusionSim (opendilab/DOS, CVPR 2023 ReasonNet).
Runs the actual old DOS RouteParser with a minimal CARLA stub, checks all
4 XML + 4 JSON files, compares against new carla_garage parser schema, and
audits the old sensor limits vs S7 fixed-rig. No CARLA/GPU.
"""
from __future__ import annotations

import importlib.util
import json
import re
import sys
import types
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

DATA = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models")
DOS = DATA / "dos"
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

    for wname in (
        "ClearNoon", "ClearSunset", "CloudyNoon", "CloudySunset",
        "WetNoon", "WetSunset", "MidRainyNoon", "MidRainSunset",
        "WetCloudyNoon", "WetCloudySunset", "HardRainNoon", "HardRainSunset",
        "SoftRainNoon", "SoftRainSunset",
    ):
        setattr(WeatherParameters, wname, WeatherParameters())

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

    srunner = types.ModuleType("srunner")
    sc = types.ModuleType("srunner.scenarioconfigs")
    rsc = types.ModuleType("srunner.scenarioconfigs.route_scenario_configuration")
    scc = types.ModuleType("srunner.scenarioconfigs.scenario_configuration")

    class RouteScenarioConfiguration:
        pass

    class ScenarioConfiguration:
        def __init__(self):
            self.name = None
            self.type = None
            self.trigger_points = []
            self.other_actors = []
            self.other_parameters = {}

    class ActorConfigurationData:
        @staticmethod
        def parse_from_node(node, kind):
            return {"kind": kind}

    rsc.RouteScenarioConfiguration = RouteScenarioConfiguration
    scc.ScenarioConfiguration = ScenarioConfiguration
    scc.ActorConfigurationData = ActorConfigurationData
    scc.ActorConfiguration = ActorConfigurationData
    sys.modules["srunner"] = srunner
    sys.modules["srunner.scenarioconfigs"] = sc
    sys.modules["srunner.scenarioconfigs.route_scenario_configuration"] = rsc
    sys.modules["srunner.scenarioconfigs.scenario_configuration"] = scc


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


def main() -> None:
    facts = json.loads((DOS / "FACTS.json").read_text())
    audit = json.loads((DOS / "repo_audit.json").read_text())
    readme = (DOS / "README.md").read_text()
    license_text = (DOS / "LICENSE").read_text()

    assert facts["name"] == "DOS" and facts["arxiv"] == "2305.10507"
    assert facts["venue"] == "CVPR 2023" and facts["paper_license"] == "CC BY 4.0"
    assert facts["repo_license"] == "Apache-2.0"
    assert license_text.lstrip().startswith("Apache License")
    assert audit["github_license"] == "Apache-2.0"
    assert audit["commit"].startswith("59ffe335")
    assert audit["carla_versions"]["README"] == "0.9.10.1"
    assert audit["carla_versions"]["scenario_runner/CARLA_VER"] == "RELEASE=CARLA_0.9.9"
    assert "carla-0.9.10-py3.7-linux-x86_64.egg" in audit["carla_versions"]["leaderboard/scripts/run_evaluation.sh"]
    assert "Carla version: 0.9.10.1" in readme
    assert "CARLA_VER" in str(audit["carla_versions"])
    assert "RELEASE=CARLA_0.9.9" in (DOS / "scenario_runner/CARLA_VER").read_text()
    assert "carla-0.9.10-py3.7-linux-x86_64.egg" in (DOS / "leaderboard/scripts/run_evaluation.sh").read_text()

    # XML/JSON raw counts and old schema.
    xmls = sorted((DOS / "DOS_benchmark").glob("DOS_0*_town05.xml"))
    jsons = sorted((DOS / "DOS_benchmark").glob("DOS_0*_town05.json"))
    assert len(xmls) == 4 and len(jsons) == 4
    for xml in xmls:
        root = ET.parse(xml).getroot()
        routes = root.findall("route")
        assert len(routes) == 25
        assert all(len(r.findall("waypoint")) == 2 for r in routes)
        assert all(r.attrib["town"] == "Town05" for r in routes)
        assert all(r.find("waypoints") is None and r.find("scenarios") is None for r in routes)
        assert [r.attrib["id"] for r in routes] == [str(i) for i in range(25)]

    json_types = []
    json_cfg_counts = []
    for jf in jsons:
        d = json.loads(jf.read_text())
        av = d["available_scenarios"]
        assert len(av) == 1 and list(av[0].keys()) == ["Town05"]
        entries = av[0]["Town05"]
        assert len(entries) == 1
        json_types.append(entries[0]["scenario_type"])
        n = len(entries[0]["available_event_configurations"])
        json_cfg_counts.append(n)
        assert n == 25
    assert json_types == ["DOS_01", "DOS_02", "DOS_03", "DOS_04"]
    assert json_cfg_counts == [25, 25, 25, 25]

    # Mapping / custom scenario classes.
    route_scenario = (DOS / "leaderboard/leaderboard/scenarios/route_scenario.py").read_text()
    for k, cls in audit["scenario_mapping_in_route_scenario_py"].items():
        assert f'"{k}": {cls}' in route_scenario
    assert (DOS / "scenario_runner/srunner/scenarios/occluded_crossing_junction.py").exists()
    assert (DOS / "scenario_runner/srunner/scenarios/occluded_left_crossing_junction.py").exists()
    occ = (DOS / "scenario_runner/srunner/scenarios/occluded_crossing_junction.py").read_text()
    occ_left = (DOS / "scenario_runner/srunner/scenarios/occluded_left_crossing_junction.py").read_text()
    assert "class OccludedCrossingJunction" in occ
    assert "class OccludedLeftCrossingJunction" in occ_left

    # Old DOS RouteParser with stubs parses all 4 XML files (25 routes each).
    install_stubs()
    old_rp = load_module("dos_old_route_parser", DOS / "leaderboard/leaderboard/utils/route_parser.py")
    total_routes = 0
    total_kp = 0
    for xml in xmls:
        cfg = old_rp.RouteParser.parse_routes_file(str(xml), str(xml.with_suffix(".json")), False)
        assert len(cfg) == 25
        assert all(len(c.trajectory) == 2 for c in cfg)
        assert all(c.town == "Town05" for c in cfg)
        assert all(c.scenario_file.endswith(".json") for c in cfg)
        total_routes += len(cfg)
        total_kp += sum(len(c.trajectory) for c in cfg)
    assert total_routes == 100 and total_kp == 200
    for jf in jsons:
        ann = old_rp.RouteParser.parse_annotations_file(str(jf))
        assert "Town05" in ann and len(ann["Town05"]) == 1
        assert len(ann["Town05"][0]["available_event_configurations"]) == 25

    # New carla_garage 0.9.15 RouteParser schema is incompatible with old DOS XML.
    new_src = (CG / "leaderboard_autopilot/leaderboard/utils/route_parser.py").read_text()
    assert "route.find('waypoints').iter('position')" in new_src
    assert "route.find('scenarios').iter('scenario')" in new_src
    sys.path.insert(0, str(CG / "scenario_runner_autopilot"))
    sys.path.insert(0, str(CG / "leaderboard_autopilot"))
    new_rp = load_module("cg_new_route_parser", CG / "leaderboard_autopilot/leaderboard/utils/route_parser.py")
    failed = False
    try:
        new_rp.RouteParser.parse_routes_file(str(xmls[0]))
    except AttributeError:
        failed = True
    assert failed, "new RouteParser unexpectedly parsed old DOS XML"

    # Old sensor limits vs S7 fixed rig.
    wrapper = (DOS / "leaderboard/leaderboard/autoagents/agent_wrapper.py").read_text()
    for sensor, limit in audit["sensors_limits_old"].items():
        assert f"'{sensor}': {limit}" in wrapper, (sensor, limit)
    assert audit["sensors_limits_old"]["sensor.camera.rgb"] == 10
    assert audit["sensors_limits_old"]["sensor.lidar.ray_cast"] == 1
    assert audit["sensors_limits_old"]["sensor.other.radar"] == 2
    s7 = facts["s7_compatibility"]
    assert s7["fixed_rig_cameras"] == 6 <= 10
    assert s7["fixed_rig_lidar"] == 1 <= 1
    assert s7["fixed_rig_radar"] == 5 > 2
    assert s7["camera_pass"] is True and s7["lidar_pass"] is True and s7["radar_pass"] is False
    assert s7["direct_dropin"] is False
    assert facts["route_stats"]["total_routes"] == 100
    assert facts["route_stats"]["total_keypoints"] == 200
    assert facts["route_stats"]["total_scenario_configs"] == 100
    assert facts["carla_versions"]["inconsistent"] is True
    assert facts["no_carla_runtime_tested"] is True

    print("OK: DOS benchmark parser/version/sensor compatibility (CPU only).")
    print("  4 XML x 25 routes = 100 routes, 2 keypoints each = 200; all Town05")
    print("  4 JSON types DOS_01..04 x 25 configs = 100; custom scenario mapping verified")
    print("  old DOS RouteParser parses 100/100 with CARLA stub")
    print("  new carla_garage 0.9.15 RouteParser fails on old DOS XML schema (AttributeError)")
    print("  old CARLA refs inconsistent: README 0.9.10.1, CARLA_VER 0.9.9, py3.7 0.9.10 egg")
    print("  old sensor limits: cam 10/lidar 1/radar 2; S7 6cam+1lidar pass, 5radar FAIL")
    print("  stub CARLA only; no CARLA/GPU runtime")


if __name__ == "__main__":
    main()
