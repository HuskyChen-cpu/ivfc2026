#!/usr/bin/env python3
"""CPU-only S5 construction-type proxy check.

S5 uses `static.prop.trafficcone01` + `static.prop.streetbarrier`, while LEAD
`distance_to_construction_site` only counts `static.prop.constructioncone` +
`static.prop.trafficwarning`. This test implements the proposed teacher-side
proxy mapping and checks the 25-50 m slowdown branch.

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

import math

CONE_TYPES = {"static.prop.constructioncone", "static.prop.trafficcone01", "static.prop.trafficcone02"}
WARNING_TYPES = {"static.prop.trafficwarning", "static.prop.streetbarrier"}


def distance_to_construction_site(types: list[str], distances: list[float]) -> float:
    cones = [d for t, d in zip(types, distances) if t in CONE_TYPES]
    warnings = [d for t, d in zip(types, distances) if t in WARNING_TYPES]
    if cones and warnings:
        return float(sum(cones + warnings) / len(cones + warnings))
    return math.inf


def target_speed(speed_limit: float, distance: float) -> float:
    if speed_limit > 25 and 25 < distance < 50:
        return min(speed_limit, 10.0)
    return speed_limit


def main() -> None:
    s5_types = ["static.prop.trafficcone01", "static.prop.streetbarrier"]
    s5_dist = [30.0, 40.0]
    d = distance_to_construction_site(s5_types, s5_dist)
    assert d == 35.0
    assert target_speed(50.0, d) == 10.0
    assert target_speed(20.0, d) == 20.0  # speed limit <= 25 -> no 25-50 branch

    # Native LEAD types still work.
    native = ["static.prop.constructioncone", "static.prop.trafficwarning"]
    assert distance_to_construction_site(native, [30.0, 40.0]) == 35.0

    # Missing one class -> inf -> no slowdown.
    assert distance_to_construction_site(["static.prop.trafficcone01"], [35.0]) == math.inf
    assert target_speed(50.0, math.inf) == 50.0

    # Outside the 25-50 m window -> no slowdown.
    assert target_speed(50.0, 20.0) == 50.0
    assert target_speed(50.0, 60.0) == 50.0
    assert target_speed(50.0, 25.0) == 50.0
    assert target_speed(50.0, 50.0) == 50.0

    print("OK: S5 construction proxy (CPU only).")
    print("  S5 types: trafficcone01 + streetbarrier")
    print("  mean 35m -> speed_limit 50 -> target 10")
    print("  only cones -> inf -> no slowdown")
    print("  20m/60m/25m/50m outside open interval (25,50) -> no slowdown")
    print("  => teacher-side type mapping is sufficient for distance/slowdown; CARLA still needed")


if __name__ == "__main__":
    main()
