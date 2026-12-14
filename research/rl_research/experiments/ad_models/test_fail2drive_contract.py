#!/usr/bin/env python3
"""CPU-only Fail2Drive benchmark/route contract check.

Fail2Drive (IROS 2026, arXiv 2604.08535) is a 200-route held-out generalization
benchmark, not a driving model. It uses CARLA 0.9.15 / Leaderboard2 and ships a
plugin branch for existing Bench2Drive projects.

No simulator download, no weights, no CARLA/GPU.
"""
from __future__ import annotations

import json
import re
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research")
REPO = ROOT / "repos/ad_models/fail2drive"
B2D_VAL = ROOT / "repos/ad_models/bench2drive_004/bench2drive_0.0.4_val.xml"


def main() -> None:
    facts = json.loads((REPO / "FACTS.json").read_text())
    index = json.loads((REPO / "route_index.json").read_text())
    hf = json.loads((REPO / "hf_dataset_metadata.json").read_text())
    req = (REPO / "team_code_requirements.txt").read_text()
    cfg = (REPO / "team_code_config.py").read_text()
    plugin = (REPO / "README_plugin.md").read_text()
    parser = (REPO / "f2d_result_parser.py").read_text()
    license_text = (REPO / "LICENSE").read_text()

    assert facts["arxiv"] == "2604.08535"
    assert facts["venue"] == "IROS 2026"
    assert "MIT" in facts["license"]["repo"]
    assert "MIT License" in license_text
    assert "cardData None" in facts["license"]["hf_simulator_card"]
    assert "cardData" not in hf or hf["cardData"] is None
    assert not any(str(t).startswith("license:") for t in hf.get("tags", []))
    assert hf["gated"] is False
    assert facts["simulator"]["total_bytes"] == 12783415657
    assert abs(facts["simulator"]["total_gib"] - 11.91) < 0.01

    routes = sorted((REPO / "fail2drive_split").glob("*.xml"))
    assert len(routes) == facts["benchmark_routes"]["total"] == index["total_routes"] == 200
    assert len(list((REPO / "fail2drive_split").glob("Base_*.xml"))) == 100
    assert len(list((REPO / "fail2drive_split").glob("Generalization_*.xml"))) == 100

    towns = Counter()
    families = Counter()
    types = Counter()
    waypoint_counts = Counter()
    geom = set()
    base = {}
    parsed = {}
    for f in routes:
        route = ET.parse(f).getroot().find("route")
        assert route is not None
        towns[route.get("town")] += 1
        m = re.match(r"^(Base|Generalization)_(.+)_(\d{4})\.xml$", f.name)
        assert m, f.name
        split, family, rid = m.group(1), m.group(2), int(m.group(3))
        families[(split, family)] += 1
        wps = tuple(
            (w.get("x"), w.get("y"), w.get("z"))
            for w in route.findall("./waypoints/position")
        )
        waypoint_counts[len(wps)] += 1
        geom.add((route.get("town"), wps))
        assert route.find("weathers") is not None, f.name
        scenario_types = tuple(
            s.get("type") for s in route.findall("./scenarios/scenario")
        )
        for t in scenario_types:
            types[(split, t)] += 1
        parsed[f.name] = (split, family, rid, route.get("town"), wps, scenario_types)
        if split == "Base":
            base[(family, rid)] = parsed[f.name]

    assert towns == Counter({"Town13": 200})
    assert waypoint_counts == Counter({2: 200})
    assert len(geom) == 99
    assert set(index["towns"]) == {"Town13"}
    assert index["waypoints_per_route"] == {"2": 200}

    # 17 scenario families; 14 x 5 + 3 x 10 per split.
    family_names = {k for (_, k) in families}
    assert len(family_names) == 17
    for split in ("Base", "Generalization"):
        counts = Counter({k: v for (s, k), v in families.items() if s == split})
        assert len(counts) == 17
        assert sum(counts.values()) == 100
        assert counts["Animals"] == 10
        assert counts["BadParking"] == 10
        assert counts["CustomObstacles"] == 10
        assert counts["ConstructionPedestrian"] == 5
        assert counts["RightConstruction"] == 5
        assert counts["OppositeConstruction"] == 5

    # 100 paired routes: same town/waypoints, aligned id+1000.
    pairs_ok = 0
    for (family, rid), (_, _, _, town, wps, _) in base.items():
        gf = f"Generalization_{family}_{rid + 1000:04d}.xml"
        assert gf in parsed, gf
        gsplit, gfamily, grid, gtown, gwps, _ = parsed[gf]
        assert (gsplit, gfamily, grid) == ("Generalization", family, rid + 1000)
        assert (gtown, gwps) == (town, wps), gf
        pairs_ok += 1
    assert pairs_ok == 100

    assert len({t for (_, t) in types}) == 31
    for need in (
        "ConstructionObstaclePedestrian",
        "ConstructionObstacleRightLane",
        "ConstructionObstacleOppositeLane",
        "RoadBlocked",
        "ObscuredStopSign",
        "ImageOnObject",
        "PedestriansOnRoad",
    ):
        assert any(t == need for (_, t) in types), need

    # B2D 0.0.4 val schema comparison.
    b2d_routes = ET.parse(B2D_VAL).getroot().findall("route")
    assert len(b2d_routes) == 220
    b2d_types = {
        s.get("type")
        for route in b2d_routes
        for s in route.findall("./scenarios/scenario")
    }
    f2d_types = {t for (_, t) in types}
    assert len(b2d_types) == 42
    assert len(f2d_types & b2d_types) == 13
    assert len(f2d_types - b2d_types) == 18
    b2d_wp = [len(route.findall("./waypoints/position")) for route in b2d_routes]
    assert min(b2d_wp) == 17 and max(b2d_wp) == 68
    assert sum(1 for route in b2d_routes if route.get("road_id")) == 211
    assert sum(1 for route in b2d_routes if route.find("weathers") is not None) == 216
    assert facts["b2d_val_comparison"]["shared_scenario_types"] == 13
    assert facts["benchmark_routes"]["scenario_types_f2d_only"] == 18

    # Environment and baseline sensor rig.
    assert "python=3.10.15" in req or "python=3.10.15" in (REPO / "environment.yml").read_text()
    assert "torch==2.5.0" in req
    assert "torchvision==0.20.0" in req
    assert "carla==0.9.15" in req
    assert "camera_width = 1024" in cfg
    assert "camera_height = 512" in cfg
    assert "camera_fov = 110" in cfg
    assert "lidar_pos = [0.0, 0.0, 2.5]" in cfg
    assert facts["environment"]["fixed_rig_6v"] is False

    # Integration path and metric contract.
    assert "Bench2Drive" in plugin
    assert "LEADERBOARD_ROOT" in plugin and "SCENARIO_RUNNER_ROOT" in plugin
    assert "get_metric_info" in plugin
    assert "Generalization_PedestriansOnRoad_185.xml" in plugin
    assert (REPO / "fail2drive_split/Generalization_PedestriansOnRoad_1085.xml").exists()
    assert not (REPO / "fail2drive_split/Generalization_PedestriansOnRoad_185.xml").exists()
    assert "id+1000 offset" in facts["integration"]["doc_caveat"]
    assert 'IGNORED_INFRACTIONS_FOR_SUCCESS = {"min_speed_infractions", "outside_route_lanes"}' in parser
    assert "score_composed" in parser and "score_route" in parser
    assert facts["metrics"]["paper_average_sr_drop_pct"] == 22.8
    assert facts["integration"]["supports_existing_bench2drive"] is True
    assert facts["integration"]["not_tested_locally"] is True

    pub = facts["published_fail2drive_results"]
    assert "BridgeDrive README" in pub["source"]
    assert pub["rows"]["HiP-AD"] == [74.1, 70.7, 72.4, 67.1, 56.7, 61.5]
    assert pub["rows"]["SimLingo"][4] == 55.0
    assert pub["rows"]["TFv6"][4] == 70.7
    assert pub["rows"]["BridgeDrive"][3] == 81.9

    assert any("not a deployable driving model" in n for n in facts["notes"])
    assert any("held out" in n for n in facts["notes"])
    assert any("No weights downloaded" in n for n in facts["notes"])

    print("OK: Fail2Drive benchmark/route contract (CPU only).")
    print("  IROS 2026; 200 routes = 100 Base + 100 Generalization; all Town13")
    print("  17 families; 31 scenario types; 13 shared with B2D val, 18 F2D-only")
    print("  100/100 pairs share town+waypoints; each route has 2 keypoints")
    print("  custom CARLA 0.9.15 simulator 12.78 GB; HF card has no license")
    print("  plugin supports existing Bench2Drive/leaderboard; not run locally")


if __name__ == "__main__":
    main()
