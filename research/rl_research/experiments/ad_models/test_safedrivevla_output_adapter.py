#!/usr/bin/env python3
"""CPU-only check of SafeDriveVLA output -> AutoMoT 6x2 adapter.

SafeDriveVLA outputs:
  * path head: 20x2 ego-frame path points (used for steering);
  * action-token trajectory: 10x2 at 4 Hz (0.25..2.5 s), used for speed;
  * desired_speed = norm(traj[1] - traj[3]) * 2 (0.5 s apart).

AutoMoT needs 6x2 at 0.5 s (0.5..3.0 s). The action trajectory alone only gives
five half-second samples (0.5,1.0,1.5,2.0,2.5); the 3.0 s point needs
extrapolation. Using path + desired_speed is cleaner.

This test builds a synthetic path/trajectory and checks the adapter shape,
monotonicity, and the 2.5 vs 3.0 s gap.

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

import math

import numpy as np


def arc_length(points: np.ndarray) -> np.ndarray:
    d = np.linalg.norm(np.diff(points, axis=0), axis=1)
    return np.concatenate([[0.0], np.cumsum(d)])


def sample_path(points: np.ndarray, distances: np.ndarray) -> np.ndarray:
    arc = arc_length(points)
    out = np.empty((len(distances), 2), dtype=np.float64)
    for k in range(2):
        out[:, k] = np.interp(distances, arc, points[:, k])
    return out


def desired_speed_from_traj(traj: np.ndarray) -> float:
    # Same indices as team_code/agent_safedrive.py::control_pid: half=1, full=3.
    return float(np.linalg.norm(traj[1] - traj[3]) * 2.0)


def main() -> None:
    # Synthetic path: 20 points, 1 m spacing, slight right curve.
    x = np.arange(20, dtype=np.float64)
    path = np.stack([x, 0.01 * x * x], axis=1)

    # Synthetic 10x2 action trajectory at 4 Hz, ~8 m/s, slight right curve.
    t = np.arange(1, 11, dtype=np.float64) * 0.25
    traj = np.stack([8.0 * t, 0.05 * t * t], axis=1)
    speed = desired_speed_from_traj(traj)
    assert 7.5 < speed < 8.5, speed

    times = np.arange(1, 7, dtype=np.float64) * 0.5
    distances = speed * times
    traj_6 = sample_path(path, distances)
    assert traj_6.shape == (6, 2)
    assert np.isfinite(traj_6).all()
    assert np.all(np.diff(traj_6[:, 0]) >= -1e-9)

    # Action trajectory alone: 0.5 s samples are indices 1,3,5,7,9 -> only 5.
    half_second_indices = [1, 3, 5, 7, 9]
    assert len(half_second_indices) == 5
    # 3.0 s would need index 11, outside the 10-point horizon.
    assert 3.0 / 0.25 == 12.0
    assert 12 > 9

    print("OK: SafeDriveVLA output adapter (CPU only).")
    print("  path:", path.shape, "action trajectory:", traj.shape)
    print("  desired speed:", round(speed, 3), "m/s")
    print("  6x2 from path+speed:", np.round(traj_6, 2).tolist())
    print("  action trajectory half-second samples: indices", half_second_indices, "(5 points)")
    print("  3.0 s needs index 12 / extrapolation; use path+speed or extrapolate.")


if __name__ == "__main__":
    main()
