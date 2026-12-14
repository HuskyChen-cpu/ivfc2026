#!/usr/bin/env python3
"""CPU-only check of the actual SimLingo speed-waypoint contract.

The earlier notes said "11 speed waypoints"; the source says otherwise:
  * `DrivingAdaptor.future_speed_waypoints = 10`
  * `speed_wps_head` produces `(B, 10, 2)` in `speed_wps_mode='2d'`
  * dataset `waypoints[1:-1]` drops the current and last frame
  * `control_pid` uses indices 0 and 2 spaced by
    `one_second//2 = 4//2 = 2` steps -> 0.5 s at 0.25 s spacing

So `pred_speed_wps` is **10x2**, not 11x2. It is a 2D waypoint sequence, not a
scalar speed array. This test parses the local source with `ast` and checks the
`control_pid` desired-speed formula on a synthetic 10x2 sequence.

No CARLA, no GPU, no model weights.
"""
from __future__ import annotations

import ast
from pathlib import Path

import numpy as np

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/PCLA/pcla_agents/simlingo")
ADAPTOR = ROOT / "simlingo_training/models/adaptors/adaptors.py"
DATASET = ROOT / "simlingo_training/dataloader/dataset_base.py"
AGENT = ROOT / "agent_simlingo.py"


def int_assignment(path: Path, attr: str) -> int:
    tree = ast.parse(path.read_text())
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if (
                    isinstance(target, ast.Attribute)
                    and target.attr == attr
                    and isinstance(node.value, ast.Constant)
                    and isinstance(node.value.value, int)
                ):
                    return int(node.value.value)
    raise AssertionError(f"{attr} not found in {path}")


def main() -> None:
    future_speed = int_assignment(ADAPTOR, "future_speed_waypoints")
    future_route = int_assignment(ADAPTOR, "future_waypoints")
    assert future_speed == 10, future_speed
    assert future_route == 20, future_route

    # Dataset: waypoints[1:-1]; with pred_len=11 + hist_len=1 this yields 10.
    dataset_src = DATASET.read_text()
    assert "data['waypoints'] = np.array(waypoints[1:-1])" in dataset_src

    # control_pid: one_second=4, half_second=2; uses wp[0] and wp[2].
    agent_src = AGENT.read_text()
    assert "one_second = int(self.config.carla_fps //" in agent_src
    assert "half_second = one_second // 2" in agent_src
    assert "speed_waypoints[half_second - 2]" in agent_src
    assert "speed_waypoints[one_second - 2]" in agent_src

    # Synthetic 10x2: 2 m per 0.25 s step -> 8 m/s.
    speed_wps = np.stack(
        [np.arange(10, dtype=np.float64) * 2.0, np.zeros(10, dtype=np.float64)],
        axis=1,
    )
    desired_speed = float(np.linalg.norm(speed_wps[2] - speed_wps[0]) * 2.0)
    assert np.isclose(desired_speed, 8.0), desired_speed

    print("OK: SimLingo speed-waypoint contract (CPU only).")
    print("  future_speed_waypoints:", future_speed, "(10x2, not 11x2)")
    print("  future_route_points:", future_route)
    print("  dataset waypoints[1:-1]: present")
    print("  control_pid uses wp[0] and wp[2] ->", desired_speed, "m/s")
    print("  time spacing: 0.25 s; AutoMoT 6x2 @0.5 s needs resampling/extrapolation")


if __name__ == "__main__":
    main()
