#!/usr/bin/env python3
"""Pure-numpy check for the *actual* SimLingo output contract.

Findings from team_code/agent_simlingo.py (read-only):
  * pred_route: 20x2 equally spaced route points
  * pred_speed_wps: 10x2 speed/waypoint branch (not 11x2)
  * control_pid uses pred_route for steering and pred_speed_wps for desired speed

This script checks a possible IVFC adapter:
  route (20x2) + speed waypoints (10x2) -> 6x2 temporal trajectory at 0.5 s.

No CARLA, no GPU, no model weights. It is a design/shape check only.
"""
from __future__ import annotations

import numpy as np


def route_arc(route: np.ndarray) -> np.ndarray:
    d = np.linalg.norm(np.diff(route, axis=0), axis=1)
    return np.concatenate([[0.0], np.cumsum(d)])


def sample_route_by_arc(route: np.ndarray, arc: np.ndarray, distances: np.ndarray) -> np.ndarray:
    out = np.empty((len(distances), 2), dtype=np.float64)
    for k in range(2):
        out[:, k] = np.interp(distances, arc, route[:, k])
    return out


def desired_speed_from_simlingo(speed_wps: np.ndarray) -> float:
    """Same spirit as SimLingo control_pid: norm(wp[2]-wp[0]) * 2."""
    return float(np.linalg.norm(speed_wps[2] - speed_wps[0]) * 2.0)


def main() -> None:
    # 20 route points at 1 m spacing (ego x forward).
    route = np.stack([np.arange(20, dtype=np.float64), np.zeros(20)], axis=1)

    # 10 speed waypoints at 0.25 s spacing, 2 m per step -> desired speed 8 m/s
    # (only a synthetic shape check; not a real model output).
    speed_wps = np.stack([np.arange(10, dtype=np.float64) * 2.0, np.zeros(10)], axis=1)
    assert speed_wps.shape == (10, 2)
    desired_speed = desired_speed_from_simlingo(speed_wps)
    assert np.isfinite(desired_speed) and desired_speed > 0

    arc = route_arc(route)
    times = np.arange(1, 7, dtype=np.float64) * 0.5  # 0.5 .. 3.0 s
    distances = desired_speed * times
    # Clamp to route horizon; the real adapter should handle short routes.
    distances = np.minimum(distances, arc[-1])
    traj = sample_route_by_arc(route, arc, distances)

    assert traj.shape == (6, 2), traj.shape
    assert np.isfinite(traj).all()
    assert np.all(np.diff(traj[:, 0]) >= -1e-9)

    # Intrinsics sanity: FOV 110 vs fixed-rig 64.56 at 1024x512.
    def focal(w: int, fov_deg: float) -> float:
        return w / (2.0 * np.tan(np.radians(fov_deg) / 2.0))

    f_sim = focal(1024, 110.0)
    f_fixed = focal(1024, 64.56)
    assert f_fixed > f_sim

    print("OK")
    print("desired_speed_mps:", desired_speed)
    print("traj_6x2:", np.round(traj, 3).tolist())
    print("focal_simlingo_fov110:", round(f_sim, 2))
    print("focal_fixedrig_fov64.56:", round(f_fixed, 2))
    print("note: intrinsics differ; adapter must override get_camera_intrinsics/extrinsics")


if __name__ == "__main__":
    main()
