#!/usr/bin/env python3
"""CPU-only B2D 0.9.15 asset/disk budget check.

Metadata only (HEAD/HF API); no downloads, no CARLA/GPU.

  * CARLA 0.9.15 simulator + AdditionalMaps sizes;
  * Bench2Drive base HF repo file count/total;
  * 0.0.4 metadata fetch was reset -> unknown;
  * checkpoint weights for reference.
"""
from __future__ import annotations

import json
from pathlib import Path

META = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research/experiments/ad_models/b2d_asset_metadata.json")
GIB = 1024 ** 3


def main() -> None:
    d = json.loads(META.read_text())

    carla = d["carla"]
    assert carla["CARLA_0.9.15.tar.gz"]["size_bytes"] == 8386636048
    assert carla["AdditionalMaps_0.9.15.tar.gz"]["size_bytes"] == 7375946087
    carla_total = sum(v["size_bytes"] for v in carla.values())
    assert carla_total == 15762582135

    b2d = d["bench2drive_base"]
    assert b2d["files"] == 1002
    assert b2d["total_bytes"] == 334866900094
    b2d_gib = b2d["total_bytes"] / GIB
    assert b2d_gib > 300.0

    b2d004 = d["bench2drive_004"]
    assert b2d004["files"] == 1102
    assert b2d004["total_bytes"] == 415362203051
    b2d004_gib = b2d004["total_bytes"] / GIB
    assert b2d004_gib > 380.0

    assert d["weights"]["sparsedrivev2_stage2"] == 887103732
    assert d["weights"]["hipad_stage2"] == 1173535966
    assert d["weights"]["aligndrive"] is None

    print("OK: B2D 0.9.15 asset/disk budget (CPU only, metadata).")
    print(f"  CARLA 0.9.15 tar:       {carla['CARLA_0.9.15.tar.gz']['size_bytes']/GIB:7.2f} GiB")
    print(f"  AdditionalMaps 0.9.15:  {carla['AdditionalMaps_0.9.15.tar.gz']['size_bytes']/GIB:7.2f} GiB")
    print(f"  CARLA total:            {carla_total/GIB:7.2f} GiB")
    print(f"  Bench2Drive base:       {b2d_gib:7.2f} GiB ({b2d['files']} files)")
    print(f"  Bench2Drive 0.0.4:      {b2d004_gib:7.2f} GiB ({b2d004['files']} files)")
    print(f"  base + CARLA (routes only):  {b2d_gib + carla_total/GIB:7.2f} GiB")
    print(f"  0.0.4 + CARLA (routes only): {b2d004_gib + carla_total/GIB:7.2f} GiB")
    print(f"  both + CARLA (routes only):  {(carla_total+b2d['total_bytes']+b2d004['total_bytes'])/GIB:7.2f} GiB")
    print("  => add 7.74 GiB maps for a usable tree; see test_b2d_map_budget.py; no download yet")


if __name__ == "__main__":
    main()
