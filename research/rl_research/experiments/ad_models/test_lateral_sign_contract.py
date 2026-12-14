#!/usr/bin/env python3
"""CPU-only check of ego lateral sign conventions used by S7 adapters.

AutoMoT SDK:
  * `world_to_ego()` uses the official `inverse_conversion_2d` rotation.
  * In CARLA (x forward, y right), a point on the ego's right has +y.
  * `TrajectoryController` steers + for +y (right) and - for -y (left).
  * `contracts.py` docstrings say `[forward, left]`, but the executable
    convention is `[forward, lateral]` with +y = CARLA right. This is a
    docstring mismatch, not a controller bug.

ORION/MindDrive:
  * B2D raw uses a left-handed ego/lidar frame (x forward, y right).
  * Drivetransformer's preprocess applies an explicit `left2right` flip;
    ORION/MindDrive dataset code does not, so their future waypoints are
    also y-right-positive.
  * Their `pid_controller.py` uses
    `angle = 0 if aim[1] <= 0.02 else degrees(pi/2 - atan2(y,x))/90`,
    which is asymmetric and zeroes left steering for y <= 0.02.
    This is why S7 should bypass their PID and use AutoMoT's controller.

No CARLA, no torch, no model weights.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

SDK_EXAMPLES = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/sdk/examples")
sys.path.insert(0, str(SDK_EXAMPLES))

from ivfc_agent.config import ControlSettings  # noqa: E402
from ivfc_agent.controller import TrajectoryController  # noqa: E402
from ivfc_agent.geometry import world_to_ego  # noqa: E402


TRAJ = np.array(
    [[2.0, 0.0], [4.0, 0.0], [6.0, 0.0], [8.0, 0.0], [10.0, 0.0], [12.0, 0.0]],
    dtype=np.float64,
)


def orion_pid_angle(y: float, x: float = 3.0) -> float:
    """Replicate ORION/MindDrive `pid_controller.py` angle formula."""
    if y <= 0.02:
        return 0.0
    return math.degrees(math.pi / 2.0 - math.atan2(y, x)) / 90.0


def fresh_steer(route: np.ndarray) -> float:
    controller = TrajectoryController(ControlSettings())
    return float(controller.control(route, TRAJ, speed=5.0, dt=0.05)['steer'])


def main() -> None:
    # 1. CARLA world point on the right (+y) must stay +y in ego frame.
    right_world = np.array([[10.0, 2.0]], dtype=np.float64)
    left_world = np.array([[10.0, -2.0]], dtype=np.float64)
    right_ego = world_to_ego(right_world, 0.0, 0.0, 0.0)[0]
    left_ego = world_to_ego(left_world, 0.0, 0.0, 0.0)[0]
    assert np.allclose(right_ego, [10.0, 2.0]), right_ego
    assert np.allclose(left_ego, [10.0, -2.0]), left_ego

    # 2. AutoMoT controller: +y => positive steer (right), -y => negative.
    right_route = np.array([[0.0, 0.0], [10.0, 2.0], [20.0, 2.0]])
    left_route = np.array([[0.0, 0.0], [10.0, -2.0], [20.0, -2.0]])
    straight_route = np.array([[0.0, 0.0], [10.0, 0.0], [20.0, 0.0]])
    steer_right = fresh_steer(right_route)
    steer_left = fresh_steer(left_route)
    steer_straight = fresh_steer(straight_route)
    assert steer_right > 0.01, steer_right
    assert steer_left < -0.01, steer_left
    assert abs(steer_straight) < 1e-6, steer_straight

    # 3. ORION/MindDrive PID formula is asymmetric: left y is zeroed.
    angle_right = orion_pid_angle(+2.0)
    angle_left = orion_pid_angle(-2.0)
    assert angle_right > 0.0, angle_right
    assert angle_left == 0.0, angle_left

    print("OK: lateral sign contract (CPU only).")
    print("  world right -> ego", right_ego.tolist(), "-> steer", round(steer_right, 4))
    print("  world left  -> ego", left_ego.tolist(), "-> steer", round(steer_left, 4))
    print("  straight -> steer", round(steer_straight, 4))
    print("  ORION/MindDrive PID angle: right", round(angle_right, 4),
          "left", angle_left, "(left is zeroed by 'aim[1] <= 0.02')")
    print("  -> keep B2D y-right as-is; do NOT flip for AutoMoT; bypass their PID.")


if __name__ == "__main__":
    main()
