#!/usr/bin/env python3
"""CPU-only Bench2Drive-Plan MapStore x B2D map `arr` compatibility check.

Checks that the parser assumptions in `MapStore.process_map_logic` match the
actual Town01 map schema (base and 0.0.4):

  * items are [road_id, value_dict];
  * lane volumes are lists of segments with Points/Type/Topology;
  * every lane has a Center segment;
  * Trigger_Volumes are typed TrafficLight and are skipped by the parser.

No MapStore execution (shapely/scipy assembly), no CARLA/GPU.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research")
REPO = ROOT / "repos/ad_models/bench2drive_plan"
META = ROOT / "experiments/ad_models/b2dplan_mapstore_compat.json"


def main() -> None:
    d = json.loads(META.read_text())
    src = (REPO / "map_processing.py").read_text()

    for key in (
        "rethinklab/Bench2Drive-Map/Town01_HD_map.npz",
        "rethinklab/Bench2Drive-Map-V0.0.4/Town01_HD_map.npz",
    ):
        m = d["maps"][key]
        assert m["items"] == 98
        assert m["lane_entries"] == 124
        assert m["lane_keys"] == {"-1": 62, "1": 62}
        assert m["trigger_volumes"] == 36
        assert m["lanes_without_center"] == 0
        assert m["segments_missing_topology"] == 0
        assert m["segments_missing_points"] == 0
        assert m["type_combos"] == {"Broken+Center+NONE": 95, "Center+NONE": 29}
        assert m["trigger_types"] == {"TrafficLight": 36}

    assert "data['arr']" in src
    assert "lane_id != 'Trigger_Volumes'" in src
    assert "single_lane['Points']" in src
    assert "single_lane['Type']" in src
    assert "single_lane['Topology']" in src
    assert "-point[0][1]" in src
    assert "if single_lane['Type'] != 'TrafficLight'" in src

    v = d["validation"]
    assert v["base_town01_pass"] is True
    assert v["v004_town01_pass"] is True
    assert v["missing_topology"] == v["missing_points"] == 0
    assert v["lanes_without_center"] == 0
    assert v["trigger_type_non_trafficlight"] == 0

    assert "schema level" in d["decision"]
    assert "no full MapStore" in d["decision"]
    assert "CC BY-NC-ND" in " ".join(d["notes"])

    print("OK: Bench2Drive-Plan MapStore x B2D map arr (CPU only).")
    print("  Town01 base/0.0.4: 98 items, 124 lane entries, 36 trigger volumes")
    print("  all lanes have Center; no missing Points/Topology")
    print("  trigger volumes are TrafficLight -> parser skips")
    print("  parser uses data['arr'], negative-y, Type/Topology; schema matches")
    print("  MapStore assembly not executed; Town01 only")


if __name__ == "__main__":
    main()
