#!/usr/bin/env python3
"""CPU-only B2D map `arr` schema check (Town01 base vs 0.0.4).

Maps were downloaded only for schema inspection (not committed). This test
checks the recorded object-array structure and the 0.0.4 dedup deltas.

No CARLA/GPU/model inference.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research")
META = ROOT / "experiments/ad_models/b2d_map_arr_schema.json"


def main() -> None:
    d = json.loads(META.read_text())

    f = d["files"]
    assert f["rethinklab/Bench2Drive-Map/Town01_HD_map.npz"]["size_bytes"] == 7613637
    assert f["rethinklab/Bench2Drive-Map-V0.0.4/Town01_HD_map.npz"]["size_bytes"] == 5124306
    assert f["rethinklab/Bench2Drive-Map/Town01_HD_map.npz"]["sha256"].startswith("a9c5b76c")
    assert f["rethinklab/Bench2Drive-Map-V0.0.4/Town01_HD_map.npz"]["sha256"].startswith("cff69355")

    s = d["schema"]
    assert s["npz_key"] == "arr"
    assert s["arr_shape"] == [98, 2]
    assert s["arr_dtype"] == "object"
    assert "dict(arr) works" in s["dict_construction"]
    assert s["lane_ids"] == {"count": 98, "min": 0, "max": 355}
    assert s["value_keys"] == {"-1": 62, "1": 62, "Trigger_Volumes": 20}
    assert s["segment_keys"] == ["Points", "Type", "Color", "Topology"]
    assert s["point_format"] == "((x, y, z), (roll, pitch, yaw))"
    assert s["coord_range"]["z"] == [0.0, 0.0]

    b = d["base_vs_004"]
    assert b["base"]["segments"] == 563 and b["base"]["points"] == 587574
    assert b["v004"]["segments"] == 455 and b["v004"]["points"] == 384477
    assert b["segment_delta_pct"] == -19.2
    assert b["point_delta_pct"] == -34.6
    assert b["lane_ids_same"] is True
    assert b["coord_range_same"] is True
    assert b["v004"]["types"]["TrafficLight"] == 36
    assert "duplicate/overlapping" in b["interpretation"]

    notes = " ".join(d["loader_notes"])
    assert "legacy_repairs=True" in notes
    assert "0.0.4 likely does not" in notes
    assert "undeclared" in d["license"]

    print("OK: B2D map arr schema (CPU only, Town01).")
    print("  arr: object (98, 2); dict keys are lane IDs 0..355")
    print("  value keys: -1, 1, Trigger_Volumes; segment keys: Points/Type/Color/Topology")
    print("  base 563 segments / 587,574 points")
    print("  0.0.4 455 segments / 384,477 points (-19.2% / -34.6%)")
    print("  lane IDs/coord range unchanged; 0.0.4 dedup confirmed")


if __name__ == "__main__":
    main()
