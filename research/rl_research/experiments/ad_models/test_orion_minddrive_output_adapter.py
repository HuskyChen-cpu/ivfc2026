#!/usr/bin/env python3
"""CPU-only output adapter contract for ORION/MindDrive -> AutoMoT.

ORION:
  ego_fut_preds: (6,2) cumulative ego [forward, left] future waypoints
MindDrive:
  ego_fut_preds: (6,2) cumulative speed/trajectory waypoints
  pw_ego_fut_pred: (21,2) cumulative path (0..20m at 1m spacing)

AutoMoT `TrajectoryPrediction`:
  traj:  (6,2) cumulative [forward, left], 0.5s spacing
  route: (20,2) cumulative [forward, left]

This script builds synthetic model outputs, resamples the path to 20 points,
and checks shapes/finite/monotonicity. No CARLA/model.
"""
from __future__ import annotations

import numpy as np


def resample_polyline(points: np.ndarray, n: int = 20) -> np.ndarray:
    pts = np.asarray(points, dtype=np.float64).reshape(-1, 2)
    if pts.shape[0] == 0:
        return np.zeros((n, 2), dtype=np.float32)
    if pts.shape[0] == 1:
        return np.tile(pts.astype(np.float32), (n, 1))
    seg = np.linalg.norm(np.diff(pts, axis=0), axis=1)
    arc = np.concatenate(([0.0], np.cumsum(seg)))
    total = float(arc[-1])
    if total < 1e-9:
        return np.tile(pts[:1].astype(np.float32), (n, 1))
    q = np.linspace(0.0, total, n)
    out = np.empty((n, 2), dtype=np.float32)
    out[:, 0] = np.interp(q, arc, pts[:, 0])
    out[:, 1] = np.interp(q, arc, pts[:, 1])
    out[0] = pts[0]
    return out


def adapt(ego_fut_preds: np.ndarray, path: np.ndarray, command: int) -> dict:
    traj = np.asarray(ego_fut_preds, dtype=np.float32).reshape(6, 2)
    route = resample_polyline(path, 20)
    assert traj.shape == (6, 2)
    assert route.shape == (20, 2)
    assert np.isfinite(traj).all() and np.isfinite(route).all()
    # AutoMoT route convention: first point at ego origin, arc increasing.
    assert np.linalg.norm(route[0]) < 1e-4
    arc = np.concatenate(([0.0], np.cumsum(np.linalg.norm(np.diff(route, axis=0), axis=1))))
    assert np.all(np.diff(arc) >= -1e-6)
    decision = {1: "straight", 2: "left", 3: "right", 4: "straight"}.get(command, "straight")
    return {
        "traj": traj,
        "route": route,
        "decision": decision,
        "source": "orion_minddrive",
        "ego_pose": (0.0, 0.0, 0.0),
        "latency_s": 0.0,
        "meta": {},
    }


def main() -> None:
    # Synthetic 6 future waypoints at 0.5s (roughly straight, slight left)
    t = np.arange(1, 7, dtype=np.float64) * 0.5
    ego_fut_preds = np.stack([t * 4.0, -0.1 * t * t], axis=1)
    # MindDrive path: 21 points, 1m spacing, slight left curve
    s = np.arange(0, 21, dtype=np.float64)
    path = np.stack([s, -0.02 * s * s], axis=1)

    pred = adapt(ego_fut_preds, path, command=1)
    print("traj", pred["traj"].shape, "first", pred["traj"][0], "last", pred["traj"][-1])
    print("route", pred["route"].shape, "first", pred["route"][0], "last", pred["route"][-1])
    print("decision", pred["decision"])
    # ORION/MindDrive: frame_rate=10, sample_interval=5 -> 0.5s; controller *2.
    est_speed = float(np.linalg.norm(pred["traj"][1] - pred["traj"][0]) * 2.0)
    assert abs(est_speed - 4.0) < 0.2, est_speed
    print("estimated speed from 0.5s traj spacing:", round(est_speed, 3), "m/s")
    print("OK: ORION/MindDrive 6x2 + 21x2 path -> AutoMoT 6x2 traj + 20x2 route.")


if __name__ == "__main__":
    main()
