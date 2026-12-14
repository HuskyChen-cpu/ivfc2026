#!/usr/bin/env python3
"""CPU-only validation of the S5 bridge plan (no CARLA/GPU).

Runs `plan_s5_bridge.plan_one()` on the existing 7 S5 runtime routes and checks
the LEAD / PDM-Lite field contracts against the source-level rules:

  * obstacle=left  -> InvadingTurn (3-element tuple, fixed right shift)
  * obstacle=right -> ConstructionObstacle (7-element tuple, direction="right")
  * first/last actors are traffic cones
  * first gate is within the 50 m process threshold
  * LEAD InvadingTurn meta keys: first_cone/last_cone/offset/obstacle_rolenames
  * LEAD ConstructionObstacle keys: first_actor/last_actor/direction

Usage:
  python3 test_s5_bridge_plan.py
"""
from __future__ import annotations

import glob
from pathlib import Path

import plan_s5_bridge as plan

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/autopilot_collect/runs/high-quality-s2-expand")
GLOB = str(ROOT / "*" / "0001-S5-*" / "evaluation" / "case" / "runtime_route.xml")


def main() -> None:
    paths = sorted(Path(p) for p in glob.glob(GLOB))
    assert paths, f"no S5 routes under {GLOB}"
    rows = [plan.plan_one(p) for p in paths]
    for r in rows:
        case = r["runtime_route"].split("/")[-5]
        obstacle = r["obstacle_direction"]
        expected = "InvadingTurn" if obstacle == "left" else "ConstructionObstacle"
        assert r["recommended_bridge"] == expected, (case, r["recommended_bridge"], expected)
        assert r["first_last_are_cones"], (case, r["first_model"], r["last_model"])
        assert r["first_arc_margin_to_process_m"] > 0, (case, r["first_arc_margin_to_process_m"])

        inv = r["invading_turn_active_scenario_fields"]
        assert inv["name"] == "InvadingTurn"
        assert inv["first_cone"] and inv["last_cone"]
        assert "offset_m" in inv and "obstacle_rolenames" in inv
        assert inv["applicable"] == (obstacle == "left"), (case, inv["applicable"])
        assert len(r["pdm_lite_invading_turn_tuple"]) == 2
        assert r["pdm_lite_invading_turn_tuple"][0] == "InvadingTurn"
        assert len(r["pdm_lite_invading_turn_tuple"][1]) == 3
        assert r["pdm_lite_invading_turn_applicable"] == (obstacle == "left")

        lead = r["lead_active_scenario_fields"]
        assert lead["name"] == "ConstructionObstacle"
        assert lead["first_actor"] and lead["last_actor"]
        assert lead["direction"] == obstacle
        assert len(r["pdm_lite_tuple"]) == 2
        assert len(r["pdm_lite_tuple"][1]) == 7
        print(f"{case}: obstacle={obstacle} -> {expected}; "
              f"first={r['first_actor']['rolename']} last={r['last_actor']['rolename']} "
              f"margin={r['first_arc_margin_to_process_m']:.2f}m")

    print(f"\nOK: {len(rows)} S5 bridge plans match LEAD/PDM-Lite field contracts.")


if __name__ == "__main__":
    main()
