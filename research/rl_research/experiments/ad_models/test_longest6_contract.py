#!/usr/bin/env python3
"""CPU-only Longest6 v2 route/schema check.

Longest6 v2 has 36 long routes in Town01-06. The split files use the standard
Leaderboard-2 <position> schema; the combined longest6.xml uses a legacy
<waypoint> schema and has no scenarios. No CARLA/GPU is used.
"""
from __future__ import annotations

import json
import math
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research")
REPO = ROOT / "repos/ad_models/longest6"
PARSER = ROOT / "repos/ad_models/carla_garage/leaderboard_autopilot/leaderboard/utils/route_parser.py"


def main() -> None:
    facts = json.loads((REPO / "FACTS.json").read_text())
    index = json.loads((REPO / "route_index.json").read_text())
    parser = PARSER.read_text()

    files = sorted((REPO / "longest6_split").glob("*.xml"))
    assert len(files) == 36
    towns = Counter()
    types = Counter()
    ids = []
    lengths = []
    waypoints = []
    weathers = 0
    for f in files:
        route = ET.parse(f).getroot().find("route")
        assert route is not None
        towns[route.get("town")] += 1
        ids.append(int(route.get("id")))
        if route.find("weathers") is not None:
            weathers += 1
        pts = [(float(p.get("x")), float(p.get("y"))) for p in route.findall("./waypoints/position")]
        waypoints.append(len(pts))
        lengths.append(sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)))
        for s in route.findall("./scenarios/scenario"):
            types[s.get("type")] += 1

    assert towns == Counter({f"Town{i:02d}": 6 for i in range(1, 7)})
    assert sorted(ids) == list(range(36))
    assert weathers == 36
    assert min(waypoints) == 14 and max(waypoints) == 75
    assert abs(min(lengths) - 685.67) < 1.0
    assert abs(max(lengths) - 2842.31) < 1.0
    assert abs(sum(lengths) - 55618.09) < 5.0
    assert len(types) == facts["routes"]["scenario_type_count_observed"] == 6
    for t in (
        "DynamicObjectCrossing",
        "SignalizedJunctionLeftTurn",
        "ControlLoss",
        "SignalizedJunctionRightTurn",
        "OppositeVehicleRunningRedLight",
        "VehicleTurningRoute",
    ):
        assert types[t] > 0, t
    assert facts["routes"]["scenario_type_count_readme"] == 7

    # Split-file schema is the standard one; combined XML is legacy.
    assert "iter('position')" in parser
    assert "iter('waypoint')" not in parser
    combined = ET.parse(REPO / "longest6.xml").getroot().findall("route")
    assert len(combined) == 36
    assert combined[0][0].tag == "waypoint"
    assert combined[0].find("weathers") is None
    assert combined[0].find("waypoints") is None
    assert combined[0].find("scenarios") is None
    assert len(combined[0].findall("waypoint")) > 0
    assert len(combined[0].findall("weather")) == 1

    assert index["total_routes"] == 36
    assert index["towns"] == {f"Town{i:02d}": 6 for i in range(1, 7)}
    assert index["weathers_present"] == 36
    assert index["scenario_type_count"] == 6
    assert abs(index["length_m"]["total"] - 55618.09) < 1.0

    cmp = facts["comparison_b2d_0_0_4_val"]
    assert cmp["b2d_routes"] == 220
    assert cmp["b2d_total_km"] == 24.061
    assert cmp["b2d_median_m"] == 129.225
    assert cmp["longest6_total_km"] == 55.618
    assert cmp["longest6_median_m"] == 1556.47
    assert cmp["longest6_median_m"] > 10 * cmp["b2d_median_m"]

    assert "MIT" in facts["license"]["code"]
    assert "training" in facts["license"]["route_data"].lower()
    notes = " ".join(facts["notes"])
    assert "combined longest6.xml" in notes
    assert "not a held-out" in notes
    assert "No CARLA/GPU run" in notes

    print("OK: Longest6 v2 route/schema contract (CPU only).")
    print("  36 routes; Town01-Town06 x6; 14-75 waypoints")
    print("  median 1.556 km; total 55.618 km; 6 scenario types observed")
    print("  split files use <position>; combined longest6.xml uses legacy <waypoint>")
    print("  use longest6_split/*.xml; no CARLA/GPU")


if __name__ == "__main__":
    main()
