#!/usr/bin/env python3
"""CPU-only delay robustness smoke for AutoMoT `TrajectoryController`.

Uses the official SDK controller (pure numpy) and a simple kinematic bicycle
model. No CARLA, no GPU, no model. Applies FIFO control delay (0/100/200/500ms)
on a circular route and reports max cross-track error.

This is a controller-level stress test, not a model or closed-loop CARLA result.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

# Import official SDK controller without CARLA (only numpy + dataclasses).
SDK_EXAMPLES = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/sdk/examples")
sys.path.insert(0, str(SDK_EXAMPLES))

from ivfc_agent.config import ControlSettings  # noqa: E402
from ivfc_agent.controller import TrajectoryController  # noqa: E402

from deployment_perturbations import FIFOActionBuffer  # noqa: E402

DT = 0.05
STEPS = 300
RADIUS = 20.0
SPEED0 = 4.0
WHEELBASE = 2.7
MAX_STEER = 0.55
MAX_ACCEL = 3.0
MAX_DECEL = 5.0


def route_world(s: float) -> np.ndarray:
    """Circle route; s is arc length from start."""
    theta = s / RADIUS
    return np.array([[RADIUS * math.sin(theta), RADIUS * (1.0 - math.cos(theta))]])


def ego_route(pose: tuple[float, float, float], s_ego: float, n: int = 80) -> np.ndarray:
    x, y, yaw = pose
    c, s = math.cos(yaw), math.sin(yaw)
    out = []
    for ds in np.linspace(0.0, 30.0, n):
        wx, wy = route_world(s_ego + ds)[0]
        dx, dy = wx - x, wy - y
        out.append([c * dx + s * dy, -s * dx + c * dy])
    return np.asarray(out, dtype=np.float64)


def traj_for_speed(speed: float) -> np.ndarray:
    d = max(speed, 0.0) * 0.5
    return np.asarray([[d * i, 0.0] for i in range(1, 7)], dtype=np.float64)


def simulate(delay_steps: int) -> dict:
    settings = ControlSettings()
    ctrl = TrajectoryController(settings)
    fifo = FIFOActionBuffer(delay_steps)
    pose = (0.0, 0.0, 0.0)
    speed = SPEED0
    s_ego = 0.0
    max_err = 0.0
    for _ in range(STEPS):
        route = ego_route(pose, s_ego)
        traj = traj_for_speed(speed)
        action = ctrl.control(route, traj, speed, DT)
        delayed = fifo.push(action)
        if delayed is not None:
            action = delayed
        # kinematic bicycle
        accel = MAX_ACCEL * float(action["throttle"]) - MAX_DECEL * float(action["brake"])
        speed = max(0.0, speed + accel * DT)
        yaw_rate = speed / WHEELBASE * math.tan(MAX_STEER * float(action["steer"]))
        x, y, yaw = pose
        yaw += yaw_rate * DT
        x += speed * math.cos(yaw) * DT
        y += speed * math.sin(yaw) * DT
        pose = (x, y, yaw)
        s_ego += speed * DT
        err = abs(math.hypot(x, y - RADIUS) - RADIUS)
        max_err = max(max_err, err)
    return {"delay_ms": delay_steps * int(DT * 1000), "max_cross_track_m": max_err,
            "final_cross_track_m": err, "speed": speed}


def main() -> None:
    print("delay_ms  max_cross_track_m  final_cross_track_m  speed")
    for delay_steps in [0, 2, 4, 10]:
        r = simulate(delay_steps)
        print(f"{r['delay_ms']:>8}  {r['max_cross_track_m']:>17.3f}  "
              f"{r['final_cross_track_m']:>19.3f}  {r['speed']:>5.2f}")
    print("\nNote: controller-level smoke only; not a CARLA/model result.")


if __name__ == "__main__":
    main()
