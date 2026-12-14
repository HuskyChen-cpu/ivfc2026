#!/usr/bin/env python3
"""CPU-only B2D-Plan StopSign skip patch check.

B2D-Plan MapStore treats every non-TrafficLight Trigger_Volumes entry as a
crosswalk. Town03/04/05/06/07/10HD/15 have StopSign triggers, so this creates
bogus crosswalk polygons. The proposed one-line patch excludes StopSign.

This test checks the patch text and the boolean behavior; it does not run
MapStore (shapely/scipy) or CARLA/GPU.
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research")
REPO = ROOT / "repos/ad_models/bench2drive_plan"
SRC = REPO / "map_processing.py"
PATCH = REPO / "patches/stopsign_skip.patch"

OLD = "if single_lane['Type'] != 'TrafficLight':"
NEW = "if single_lane['Type'] not in ('TrafficLight', 'StopSign'):"


def crosswalk(trigger_type: str) -> bool:
    """Patched branch: only non-TrafficLight/non-StopSign triggers are crosswalks."""
    return trigger_type not in ("TrafficLight", "StopSign")


def main() -> None:
    src = SRC.read_text()
    patch = PATCH.read_text()

    assert OLD in src
    assert NEW not in src
    assert OLD in patch
    assert NEW in patch
    assert patch.count("-") >= 1 and patch.count("+") >= 1
    assert "crs_info" in patch

    patched = src.replace(OLD, NEW, 1)
    assert NEW in patched
    assert OLD not in patched

    assert crosswalk("TrafficLight") is False
    assert crosswalk("StopSign") is False
    assert crosswalk("Crosswalk") is True

    print("OK: B2D-Plan StopSign skip patch (CPU only).")
    print("  old: if Type != 'TrafficLight' -> StopSign becomes crosswalk")
    print("  new: if Type not in ('TrafficLight','StopSign') -> StopSign skipped")
    print("  Crosswalk/other non-traffic types still handled")
    print("  static text/boolean check only; no MapStore execution")


if __name__ == "__main__":
    main()
