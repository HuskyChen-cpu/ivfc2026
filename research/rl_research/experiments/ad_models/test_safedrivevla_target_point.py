#!/usr/bin/env python3
"""CPU-only check: SafeDriveVLA target-point source vs AutoMoT target_points.

SafeDriveVLA's `RoutePlanner(7.5, 50)` pops route points and then uses:
  target_point     = route[1]
  next_target_point = route[2]
i.e. two adjacent remaining route points, not fixed 10 m / 20 m distances.

AutoMoT's `RouteTracker.target_points(near_m=10, far_m=20)` samples by arc
length at 10 m / 20 m. If an S7 adapter feeds AutoMoT's 10/20 m points to
SafeDriveVLA, the prompt/target-point distribution differs from training.

This test uses the real SafeDriveVLA `RoutePlanner.run_step()` with synthetic
routes at 1 m / 2 m spacing and reports the actual target/next distances.

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

import importlib.util
from collections import deque
from pathlib import Path

import numpy as np

REPO = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research/repos/ad_models/safedrive_vla")
NAV = REPO / "team_code/nav_planner.py"


def load_planner():
    spec = importlib.util.spec_from_file_location("sdvla_nav_planner", NAV)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.RoutePlanner


def run_case(RoutePlanner, spacing: float):
    planner = RoutePlanner(7.5, 50.0)
    n = int(60 / spacing) + 2
    planner.route = deque(
        (np.array([i * spacing, 0.0, 0.0]), 4) for i in range(n)
    )
    planner.route_distances = deque([0.0] + [spacing] * (n - 1))
    remaining = planner.run_step(np.array([0.0, 0.0, 0.0]))
    target = float(remaining[1][0][0])
    next_target = float(remaining[2][0][0])
    return target, next_target


def main() -> None:
    RoutePlanner = load_planner()
    target_1m, next_1m = run_case(RoutePlanner, 1.0)
    target_2m, next_2m = run_case(RoutePlanner, 2.0)

    # They are adjacent remaining route points, not 10/20 m samples.
    assert next_1m - target_1m == 1.0, (target_1m, next_1m)
    assert next_2m - target_2m == 2.0, (target_2m, next_2m)
    assert next_1m < 20.0 and next_2m < 20.0

    print("OK: SafeDriveVLA target-point source (CPU only).")
    print(f"  1 m route: target={target_1m:.1f} m, next={next_1m:.1f} m")
    print(f"  2 m route: target={target_2m:.1f} m, next={next_2m:.1f} m")
    print("  AutoMoT RouteTracker default: near=10 m, far=20 m")
    print("  => do not blindly feed AutoMoT 10/20 m points to SafeDriveVLA;")
    print("     reproduce its RoutePlanner pop/adjacent-point logic or align explicitly.")


if __name__ == "__main__":
    main()
