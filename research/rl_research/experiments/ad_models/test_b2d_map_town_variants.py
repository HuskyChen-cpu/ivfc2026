#!/usr/bin/env python3
"""CPU-only B2D map variants: Town02 / Town10HD schema + B2D-Plan parser caveat.

Verifies the recorded object-array counts, 0.0.4 dedup, and the StopSign
trigger-volume issue: B2D-Plan treats any non-TrafficLight Trigger_Volumes
as crosswalk polygons, but Town10HD has 3 StopSign triggers.

No map files committed; no CARLA/GPU/MapStore execution.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research")
META = ROOT / "experiments/ad_models/b2d_map_town_variants.json"
PARSER = ROOT / "repos/ad_models/bench2drive_plan/map_processing.py"


def main() -> None:
    d = json.loads(META.read_text())
    m = d["maps"]
    parser = PARSER.read_text()

    t02b = m["rethinklab/Bench2Drive-Map/Town02_HD_map.npz"]
    t02n = m["rethinklab/Bench2Drive-Map-V0.0.4/Town02_HD_map.npz"]
    t10b = m["rethinklab/Bench2Drive-Map/Town10HD_HD_map.npz"]
    t10n = m["rethinklab/Bench2Drive-Map-V0.0.4/Town10HD_HD_map.npz"]
    t03n = m["rethinklab/Bench2Drive-Map-V0.0.4/Town03_HD_map.npz"]
    t07n = m["rethinklab/Bench2Drive-Map-V0.0.4/Town07_HD_map.npz"]
    t04n = m["rethinklab/Bench2Drive-Map-V0.0.4/Town04_HD_map.npz"]
    t06n = m["rethinklab/Bench2Drive-Map-V0.0.4/Town06_HD_map.npz"]
    t05n = m["rethinklab/Bench2Drive-Map-V0.0.4/Town05_HD_map.npz"]
    t15n = m["rethinklab/Bench2Drive-Map-V0.0.4/Town15_HD_map.npz"]

    assert t02b["size_bytes"] == 3402020 and t02n["size_bytes"] == 2483888
    assert t10b["size_bytes"] == 7088557 and t10n["size_bytes"] == 6154195
    assert t02b["lane_keys"] == {"-1": 44, "1": 44}
    assert t10b["lane_keys"] == {"-2": 28, "-1": 54, "1": 51, "2": 23, "4": 6, "5": 6}

    assert t02b["triggers"] == {"TrafficLight": 24}
    assert t02n["triggers"] == {"TrafficLight": 24}
    assert t10b["triggers"] == {"TrafficLight": 15, "StopSign": 3}
    assert t10n["triggers"] == {"TrafficLight": 15, "StopSign": 3}
    assert t03n["triggers"] == {"TrafficLight": 38, "StopSign": 20}
    assert t07n["triggers"] == {"TrafficLight": 17, "StopSign": 19}
    assert t04n["triggers"] == {"TrafficLight": 43, "StopSign": 8}
    assert t06n["triggers"] == {"TrafficLight": 19, "StopSign": 1}
    assert t05n["triggers"] == {"TrafficLight": 54, "StopSign": 33}
    assert t15n["triggers"] == {"TrafficLight": 25, "StopSign": 7}

    assert t02b["segments"] == 421 and t02b["points"] == 247494
    assert t02n["segments"] == 348 and t02n["points"] == 175306
    assert t10b["segments"] == 859 and t10b["points"] == 414884
    assert t10n["segments"] == 758 and t10n["points"] == 357313
    assert t03n["segments"] == 1895 and t03n["points"] == 837185
    assert t07n["segments"] == 1054 and t07n["points"] == 429974
    assert t04n["segments"] == 1886 and t04n["points"] == 2017612
    assert t06n["segments"] == 1907 and t06n["points"] == 1571812
    assert t05n["segments"] == 2219 and t05n["points"] == 1436254
    assert t15n["segments"] == 3475 and t15n["points"] == 3260005

    for x in (t02b, t02n, t10b, t10n, t03n, t07n, t04n, t06n, t05n, t15n):
        assert x["lanes_without_center"] == 0
        assert x["missing_topology"] == 0
        assert x["missing_points"] == 0

    assert "Triggers_Volumes" not in parser  # guard against typo
    assert "lane_id != 'Trigger_Volumes'" in parser
    assert "if single_lane['Type'] != 'TrafficLight'" in parser
    issue = d["parser_issue"]
    assert "StopSign" in issue["finding"]
    assert "crosswalk" in issue["finding"]
    assert "semantically wrong" in issue["finding"]
    assert "Town10HD" in issue["affected"]
    assert "Town03" in issue["affected"] and "Town07" in issue["affected"]
    assert "Town04" in issue["affected"] and "Town06" in issue["affected"]
    assert "Town05" in issue["affected"] and "Town15" in issue["affected"]
    assert "Town03" in issue["finding"] and "Town07" in issue["finding"]

    assert "StopSign" in " ".join(d["notes"])
    assert "no CARLA/GPU/MapStore execution" in " ".join(d["notes"])

    print("OK: B2D map Town02/03/04/05/06/07/10HD/15 variants (CPU only).")
    print("  Town02: 68 items/88 lanes/24 TrafficLight triggers")
    print("  Town10HD: 88 items/168 lanes/15 TrafficLight + 3 StopSign triggers")
    print("  Town03:20, Town04:8, Town05:33, Town06:1, Town07:19, Town15:7 StopSign")
    print("  7/9 sampled towns have StopSign; B2D-Plan treats them as crosswalks")
    print("  no MapStore execution; StopSign semantic impact unverified")


if __name__ == "__main__":
    main()
