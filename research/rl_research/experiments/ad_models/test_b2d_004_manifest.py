#!/usr/bin/env python3
"""CPU-only Bench2Drive 0.0.4 training-manifest/naming check.

The 0.0.4 *training* set is 44 scenarios x 25 routes = 1100 clips. This is
separate from the 220 evaluation routes. Filenames use

    ScenarioName_TownID_RouteID_WeatherID_TimeStamp.tar.gz

Two compatibility traps:

  * 6 clips are in ``Town10HD``; a ``Town(\\d+)`` regex silently drops them;
  * the route number alone is not globally unique (22 clips repeat a route
    number), so it cannot be a manifest key.

Metadata only (HF dataset API + README); no downloads, CARLA, or GPU.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research")
META = ROOT / "experiments/ad_models/b2d004_manifest_summary.json"
README = ROOT / "repos/ad_models/b2d_004_README.md"

TOWN10HD = [
    "InvadingTurn_Town10HD_Route24350_Weather18_02-07-03-27-03.tar.gz",
    "OppositeVehicleRunningRedLight_Town10HD_Route24450_Weather16_02-08-17-24-39.tar.gz",
    "SequentialLaneChange_Town10HD_Route24200_Weather14_02-06-15-22-16.tar.gz",
    "T_Junction_Town10HD_Route28152_Weather5_02-06-05-36-23.tar.gz",
    "T_Junction_Town10HD_Route28153_Weather20_02-07-04-52-57.tar.gz",
    "T_Junction_Town10HD_Route28156_Weather10_02-07-05-26-53.tar.gz",
]

GOOD = re.compile(
    r"^(.+)_Town(10HD|\d+)_Route(\d+)_Weather(\d+)_"
    r"(\d{2}-\d{2}-\d{2}-\d{2}-\d{2})\.tar\.gz$"
)
NAIVE = re.compile(r"^(.+)_Town(\d+)_Route(\d+)_Weather(\d+)\.tar\.gz$")


def main() -> None:
    d = json.loads(META.read_text())
    readme = README.read_text()

    assert d["repo"] == "rethinklab/Bench2Drive-V0.0.4"
    assert d["hf_card_license"] == "apache-2.0"
    assert d["official_github_license"] == "CC BY-NC-ND 4.0"
    assert d["license_conflict"] is True
    assert d["clips"] == 1100
    assert d["scenes"] == 44
    assert d["per_scene_counts"] == [25]
    assert d["uniform_44x25"] is True
    assert sum(d["town_counts"].values()) == 1100
    assert d["town_counts"]["10HD"] == 6
    assert d["timestamped_clips"] == 1100
    assert d["unique_route_ids"] == 1078
    assert d["duplicate_route_id_clips"] == 22
    assert d["naming"] == "ScenarioName_TownID_RouteID_WeatherID_TimeStamp.tar.gz"

    for name in TOWN10HD:
        assert GOOD.match(name), name
        assert not NAIVE.match(name), name
    assert len(TOWN10HD) == d["town_counts"]["10HD"]

    assert "44 scenarios × 25 routes = 1,100 routes" in readme
    assert "Each clip named by: ScenarioName_TownID_RouteID_WeatherID_TimeStamp.tar.gz." in readme
    assert "220 short routes" in readme
    assert "old base1000 set" in readme
    assert "Apache 2.0 license" in readme

    print("OK: B2D 0.0.4 training manifest/naming (CPU only).")
    print("  1100 clips = 44 scenarios x 25 routes (uniform)")
    print("  HF card license Apache-2.0, but GitHub LICENSE is CC BY-NC-ND 4.0")
    print("  naming: Scenario_Town_Route_Weather_Timestamp.tar.gz")
    print("  6 Town10HD clips need Town(10HD|\\d+), not Town(\\d+)")
    print("  route number alone is not unique: 1078 unique / 22 repeated clips")
    print("  220 evaluation routes are separate from this 1100-clip training set")


if __name__ == "__main__":
    main()
