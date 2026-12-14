#!/usr/bin/env python3
"""CPU-only B2D 0.0.4 train/val route-key overlap check.

Compares the 0.0.4 1100-clip training manifest (HF filenames) with the
0.0.4 220-route validation XML and the old 220-route XML:

  * 0.0.4 train vs 0.0.4 val: 0 overlapping (town, route id) keys;
  * old 220 vs 0.0.4 train: 19 overlapping keys -> possible contamination,
    but waypoint/geometry equality is NOT verified here;
  * 0.0.4 val routes 4/12/24/28 have no <weathers> element;
  * 0.0.4 val has 42 scenario types, all covered by the 44-scene training
    manifest; HighwayExit and InterurbanAdvancedActorFlow are train-only.

Keys are (town, route id), because route id alone is not globally unique.
No CARLA, GPU, weights, or downloads.
"""
from __future__ import annotations

import json
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research")
META = ROOT / "experiments/ad_models/b2d_train_val_overlap.json"
XML_DIR = ROOT / "repos/ad_models/bench2drive_004"


def parse_xml(name: str) -> list[dict]:
    out = []
    for route in ET.parse(XML_DIR / name).getroot().findall("route"):
        scen = route.find("scenarios")
        types = [] if scen is None else [s.attrib["type"] for s in scen.findall("scenario")]
        out.append(
            {
                "id": route.attrib["id"],
                "town": route.attrib["town"],
                "scenario_types": types,
                "has_weathers": route.find("weathers") is not None,
            }
        )
    return out


def main() -> None:
    d = json.loads(META.read_text())
    new = parse_xml("bench2drive_0.0.4_val.xml")
    old = parse_xml("bench2drive220.xml")

    assert d["train"]["clips"] == 1100
    assert d["train"]["unique_keys"] == 1078
    assert d["train"]["scenes"] == 44

    assert len(new) == 220 == d["b2d_004_val"]["routes"]
    assert len(old) == 220 == d["old_220"]["routes"]
    assert len({(r["town"], r["id"]) for r in new}) == 220
    assert len({(r["town"], r["id"]) for r in old}) == 220

    new_types = {t for r in new for t in r["scenario_types"]}
    old_types = {t for r in old for t in r["scenario_types"]}
    assert len(new_types) == 42 == d["b2d_004_val"]["scenario_types"]
    assert len(old_types) == 44 == d["old_220"]["scenario_types"]

    new_no_w = sorted((r["id"] for r in new if not r["has_weathers"]), key=int)
    old_no_w = [r["id"] for r in old if not r["has_weathers"]]
    assert new_no_w == ["4", "12", "24", "28"] == d["b2d_004_val"]["routes_without_weathers"]
    assert old_no_w == [] == d["old_220"]["routes_without_weathers"]

    assert d["b2d_004_val"]["train_key_overlap_count"] == 0
    assert d["b2d_004_val"]["train_key_overlap"] == []
    assert d["b2d_004_val"]["eval_scenes_missing_from_train"] == []

    assert d["old_220"]["train_key_overlap_count"] == 19
    old_ids = {x["id"] for x in d["old_220"]["train_key_overlap"]}
    assert {"2668", "2802", "3514", "3813", "23659", "26401"} <= old_ids
    assert d["old_220"]["eval_scenes_missing_from_train"] == []

    assert d["new_vs_old_val"]["key_overlap_count"] == 2
    assert {(x["town"], x["id"]) for x in d["new_vs_old_val"]["key_overlap"]} == {
        ("Town12", "4183"),
        ("Town03", "26990"),
    }

    assert d["train_extra_scenes_vs_004_val"] == [
        "HighwayExit",
        "InterurbanAdvancedActorFlow",
    ]
    assert "geometry/waypoint check required" in " ".join(d["notes"])

    # Official leaderboard and B2D-vendored parsers tolerate missing <weathers>:
    # they return an empty weather list instead of calling find(...).iter(...).
    for rel in (
        "repos/ad_models/leaderboard_0916/leaderboard/utils/route_parser.py",
        "repos/ad_models/safedrive_vla/third_party/bench2drive/leaderboard/leaderboard/utils/route_parser.py",
    ):
        parser = (ROOT / rel).read_text()
        assert 'weathers_elem = route.find("weathers")' in parser
        assert "if weathers_elem is None:" in parser
        assert "return weathers" in parser

    print("OK: B2D 0.0.4 train/val route-key overlap (CPU only).")
    print("  train: 1100 clips, 44 scenes, 1078 unique (town, id) keys")
    print("  0.0.4 val: 220 routes, 42 scenarios, 0 train key overlap")
    print("  old 220: 220 routes, 44 scenarios, 19 train key overlaps (geometry unverified)")
    print("  0.0.4 val routes 4/12/24/28 have no <weathers> element")
    print("  official/B2D parser tolerates missing weathers -> empty weather list")
    print("  train-only scenes: HighwayExit, InterurbanAdvancedActorFlow")


if __name__ == "__main__":
    main()
