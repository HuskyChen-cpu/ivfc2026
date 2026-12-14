#!/usr/bin/env python3
"""CPU-only check: Bench2Drive 0.0.4 validation is not the old 220 routes.

Bench2Drive 0.0.4 (2026-08-06) introduced:
  * a new 1,100-route uniform training set (44 scenarios x 25);
  * a separate 220-route validation XML (`bench2drive_0.0.4_val.xml`);
  * 3D occupancy and data/map fixes.

The old `bench2drive220.xml` also has 220 routes, but the route IDs and
scenario distribution are different. Only 2/220 route IDs overlap, so DS/SR
from the old set and the 0.0.4 table must not be compared directly.

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

from collections import Counter
from pathlib import Path
import xml.etree.ElementTree as ET

REPO = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research/repos/ad_models/bench2drive_004")
OLD = REPO / "bench2drive220.xml"
NEW = REPO / "bench2drive_0.0.4_val.xml"
README = REPO / "README_0.0.4.md"
V004 = REPO / "v004_update.md"


def parse(path: Path):
    routes = ET.parse(path).getroot().findall("route")
    ids = [r.get("id") for r in routes]
    towns = Counter(r.get("town") for r in routes)
    scenarios = Counter()
    for r in routes:
        scenarios.update(s.get("type") for s in r.findall(".//scenario"))
    return routes, ids, towns, scenarios


def main() -> None:
    old_routes, old_ids, old_towns, old_scen = parse(OLD)
    new_routes, new_ids, new_towns, new_scen = parse(NEW)

    assert len(old_routes) == 220
    assert len(new_routes) == 220
    assert len(set(old_ids)) == 220
    assert len(set(new_ids)) == 220

    overlap = set(old_ids) & set(new_ids)
    assert len(overlap) == 2, sorted(overlap)
    assert overlap == {"4183", "26990"}

    # Old set: 44 scenario types, exactly 5 routes each.
    assert len(old_scen) == 44
    assert set(old_scen.values()) == {5}

    # New 0.0.4 set: 42 types, uneven counts (1..12).
    assert len(new_scen) == 42
    assert min(new_scen.values()) == 1
    assert max(new_scen.values()) == 12
    assert new_scen["ConstructionObstacle"] == 12

    # Town mix also changed.
    assert old_towns["Town12"] == 104 and old_towns["Town13"] == 47
    assert new_towns["Town12"] == 130 and new_towns["Town13"] == 41

    readme = README.read_text()
    v004 = V004.read_text()
    assert "Bench2Drive 0.0.4 is released" in readme
    assert "44 scenarios × 25 routes = 1,100 routes" in readme
    assert "Separate validation set** of 220 routes" in readme
    assert "bench2drive_0.0.4_val.xml" in v004
    assert "new evaluation set with 220 routes" in v004
    assert "exactly 220 routes" in readme

    print("OK: Bench2Drive 0.0.4 validation-set overlap (CPU only).")
    print(f"  old bench2drive220.xml: {len(old_routes)} routes, {len(old_scen)} scenarios x5")
    print(f"  new bench2drive_0.0.4_val.xml: {len(new_routes)} routes, {len(new_scen)} scenarios (1..12)")
    print(f"  route-id overlap: {len(overlap)}/220 -> {sorted(overlap)}")
    print(f"  Town12/Town13: old {old_towns['Town12']}/{old_towns['Town13']} -> new {new_towns['Town12']}/{new_towns['Town13']}")
    print("  => old-220 DS/SR and 0.0.4 DS/SR are NOT directly comparable; pin the XML.")


if __name__ == "__main__":
    main()
