#!/usr/bin/env python3
"""CPU-only Bench2Drive HD-map asset/disk budget check.

Adds the map repos that the earlier route-only budget missed:

  * rethinklab/Bench2Drive-Map:          4.81 GiB (12 towns)
  * rethinklab/Bench2Drive-Map-V0.0.4:   2.93 GiB (12 towns)
  * combined maps:                       7.74 GiB

This cross-checks CARLA + route sizes against b2d_asset_metadata.json, then
recomputes the full disk totals. Both map repos have no declared license.

Metadata only; no map data downloaded, no CARLA/GPU.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research")
META = ROOT / "experiments/ad_models/b2d_map_metadata.json"
ROUTES = ROOT / "experiments/ad_models/b2d_asset_metadata.json"
GIB = 1024 ** 3

TOWNS = {
    "Town01", "Town02", "Town03", "Town04", "Town05", "Town06",
    "Town07", "Town10HD", "Town11", "Town12", "Town13", "Town15",
}


def main() -> None:
    d = json.loads(META.read_text())
    routes = json.loads(ROUTES.read_text())

    base = d["repos"]["rethinklab/Bench2Drive-Map"]
    new = d["repos"]["rethinklab/Bench2Drive-Map-V0.0.4"]

    assert base["files_maps"] == 12
    assert new["files_maps"] == 12
    assert base["total_bytes"] == 5166864475
    assert new["total_bytes"] == 3146327686
    assert base["map_bytes"] == 5166862168
    assert new["map_bytes"] == 3146325182
    assert set(d["towns"]) == TOWNS

    for repo in (base, new):
        names = {m["file"] for m in repo["maps"]}
        assert names == {f"{t}_HD_map.npz" for t in TOWNS}
        assert sum(m["size_bytes"] for m in repo["maps"]) == repo["map_bytes"]
        assert "undeclared" in repo["license"]

    dt = d["disk_totals"]
    carla = routes["carla"]["CARLA_0.9.15.tar.gz"]["size_bytes"] + routes["carla"][
        "AdditionalMaps_0.9.15.tar.gz"
    ]["size_bytes"]
    assert dt["carla_bytes"] == carla == 15762582135
    assert dt["base_routes_bytes"] == routes["bench2drive_base"]["total_bytes"] == 334866900094
    assert dt["new_routes_bytes"] == routes["bench2drive_004"]["total_bytes"] == 415362203051

    assert dt["base_routes_carla_maps_bytes"] == 355796346704
    assert dt["new_routes_carla_maps_bytes"] == 434271112872
    assert dt["both_routes_carla_maps_bytes"] == 774304877441

    assert abs(dt["base_routes_carla_maps_bytes"] / GIB - 331.36) < 0.01
    assert abs(dt["new_routes_carla_maps_bytes"] / GIB - 404.45) < 0.01
    assert abs(dt["both_routes_carla_maps_bytes"] / GIB - 721.13) < 0.01

    print("OK: B2D HD-map asset/disk budget (CPU only, metadata).")
    print(f"  base maps:   {base['total_bytes']/GIB:6.2f} GiB (12 towns)")
    print(f"  0.0.4 maps:  {new['total_bytes']/GIB:6.2f} GiB (12 towns)")
    print(f"  both maps:   {(base['total_bytes']+new['total_bytes'])/GIB:6.2f} GiB")
    print(f"  base+CARLA+maps:  {dt['base_routes_carla_maps_bytes']/GIB:6.2f} GiB")
    print(f"  0.0.4+CARLA+maps: {dt['new_routes_carla_maps_bytes']/GIB:6.2f} GiB")
    print(f"  both+CARLA+maps:  {dt['both_routes_carla_maps_bytes']/GIB:6.2f} GiB")
    print("  map license undeclared -> keep restrictive; no download yet")


if __name__ == "__main__":
    main()
