#!/usr/bin/env python3
"""CPU-only check of LEAD S5 target-speed branches.

The S5 construction patch makes `distance_to_scenario_obstacle` finite, but the
target speed depends on `speed_limit`, which LEAD stores in **m/s** (CARLA
`get_speed_limit()` is km/h and is divided by 3.6):

  * speed_limit > 25 m/s (>90 km/h): 25-50 m -> 10.0 m/s
  * speed_limit > 20 m/s (>72 km/h): 25-45 m -> 7.5 m/s
  * otherwise (urban 30-50 km/h):    25-40 m -> 6.75 m/s

So S5 urban scenes (30/50 km/h) should expect **6.75 m/s**, not 10.0 m/s.
The 10.0 branch is highway-only (>90 km/h).

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/PCLA/pcla_agents/transfuserv6/lead/expert")
EXPERT = ROOT / "expert.py"
BASE = ROOT / "expert_base.py"
CONFIG = ROOT / "config_expert.py"


def target_speed(speed_limit_mps: float, distance_m: float) -> float:
    """Reference copy of expert.py's ConstructionObstacle/Accident branch."""
    if speed_limit_mps > 25:
        if 25 < distance_m < 50:
            return 10.0
    elif speed_limit_mps > 20:
        if 25 < distance_m < 45:
            return 7.5
    else:
        if 25 < distance_m < 40:
            return 6.75
    return 30.0  # arbitrary base target, unchanged


def main() -> None:
    expert = EXPERT.read_text()
    base = BASE.read_text()
    cfg = CONFIG.read_text()

    # speed_limit is m/s: CARLA km/h is divided by 3.6.
    assert "ret /= 3.6" in base
    assert "return max(speed_limits) / 3.6" in base
    assert "min_target_speed_limit = 6.75" in cfg

    # Three bands in expert.py.
    assert "if self.speed_limit > 25:" in expert
    assert "if 25 < self.distance_to_scenario_obstacle < 50:" in expert
    assert "target_speed = min(target_speed, 10.0)" in expert
    assert "elif self.speed_limit > 20:" in expert
    assert "if 25 < self.distance_to_scenario_obstacle < 45:" in expert
    assert "target_speed = min(target_speed, 7.5)" in expert
    assert "if 25 < self.distance_to_scenario_obstacle < 40:" in expert
    assert "self.config_expert.min_target_speed_limit" in expert

    # S5 urban 30/50 km/h -> m/s.
    assert target_speed(30 / 3.6, 35.0) == 6.75
    assert target_speed(50 / 3.6, 35.0) == 6.75
    assert target_speed(50 / 3.6, 45.0) == 30.0  # outside 25-40
    assert target_speed(50 / 3.6, 25.0) == 30.0  # open interval
    assert target_speed(50 / 3.6, 40.0) == 30.0  # open interval

    # Highway / high-speed bands.
    assert target_speed(30.0, 35.0) == 10.0  # >25 m/s (108 km/h)
    assert target_speed(30.0, 55.0) == 30.0  # outside 25-50
    assert target_speed(30.0, 25.0) == 30.0  # open interval
    assert target_speed(30.0, 50.0) == 30.0  # open interval
    assert target_speed(22.0, 35.0) == 7.5  # >20 m/s (79 km/h)
    assert target_speed(22.0, 46.0) == 30.0  # outside 25-45

    print("OK: LEAD S5 target-speed branch check (CPU only).")
    print("  speed_limit is m/s (get_speed_limit km/h / 3.6)")
    print("  >25 m/s: 25-50m -> 10.0; >20 m/s: 25-45m -> 7.5")
    print("  urban 30/50 km/h: 25-40m -> 6.75 (min_target_speed_limit)")
    print("  S5 50 km/h + 35m -> 6.75, not 10.0")
    print("  => runtime must print speed_limit/distance/target_speed; 10.0 is highway-only")


if __name__ == "__main__":
    main()
