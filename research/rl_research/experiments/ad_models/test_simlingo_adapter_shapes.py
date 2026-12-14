#!/usr/bin/env python3
"""Pure-numpy shape smoke for the SimLingo -> IVFC adapter design.

No CARLA, no GPU, no model weights. It only checks the geometric/array
contracts described in notes/ad_models/AUTOMOT_ALIGNMENT.md:
  * 1600x900 front RGB -> center crop/resize 1024x512
  * route_ego (20,2) -> target point
  * 11 waypoints (0.5 s spacing) -> 6x2 at 0.5 s
  * speed clamp

This is a design check, not a model/closed-loop result.
"""
from __future__ import annotations

import numpy as np


def center_crop_resize_nn(image: np.ndarray, out_h: int, out_w: int) -> np.ndarray:
    """Nearest-neighbour center crop to out aspect, then resize. Shape check only."""
    h, w = image.shape[:2]
    target_aspect = out_w / out_h
    if w / h > target_aspect:
        crop_w = int(round(h * target_aspect))
        x0 = (w - crop_w) // 2
        image = image[:, x0:x0 + crop_w]
    else:
        crop_h = int(round(w / target_aspect))
        y0 = (h - crop_h) // 2
        image = image[y0:y0 + crop_h, :]
    h, w = image.shape[:2]
    ys = np.linspace(0, h - 1, out_h).astype(np.int64)
    xs = np.linspace(0, w - 1, out_w).astype(np.int64)
    return image[ys][:, xs]


def resample_waypoints(waypoints: np.ndarray, src_dt: float, dst_dt: float,
                       n_dst: int) -> np.ndarray:
    """Linear resample (N,2) waypoints from src_dt to n_dst points at dst_dt."""
    if waypoints.ndim != 2 or waypoints.shape[1] != 2:
        raise ValueError("waypoints must be (N,2)")
    src_t = np.arange(len(waypoints), dtype=np.float64) * src_dt
    dst_t = np.arange(n_dst, dtype=np.float64) * dst_dt
    if dst_t[-1] > src_t[-1] + 1e-9:
        raise ValueError("destination horizon exceeds source waypoints")
    out = np.empty((n_dst, 2), dtype=np.float64)
    for k in range(2):
        out[:, k] = np.interp(dst_t, src_t, waypoints[:, k])
    return out


def target_point_from_route(route: np.ndarray, lookahead_m: float = 8.0) -> np.ndarray:
    """Pick first route point at/after lookahead arc length (ego frame)."""
    if route.ndim != 2 or route.shape[1] != 2:
        raise ValueError("route must be (N,2)")
    d = np.linalg.norm(np.diff(route, axis=0), axis=1)
    arc = np.concatenate([[0.0], np.cumsum(d)])
    idx = int(np.searchsorted(arc, lookahead_m))
    idx = min(idx, len(route) - 1)
    return route[idx].copy()


def main() -> None:
    front = np.zeros((900, 1600, 3), dtype=np.uint8)
    front[:, :, 0] = 128  # non-trivial content

    img = center_crop_resize_nn(front, 512, 1024)
    assert img.shape == (512, 1024, 3), img.shape

    route = np.stack([np.linspace(0.0, 19.0, 20), np.zeros(20)], axis=1)
    tp = target_point_from_route(route, lookahead_m=8.0)
    assert np.isfinite(tp).all() and tp[0] > 0, tp

    # SimLingo-style 11 waypoints at 0.5 s; take 6 at 0.5 s.
    src = np.stack([np.linspace(0.0, 27.5, 11), np.linspace(0.0, 1.0, 11)], axis=1)
    traj = resample_waypoints(src, src_dt=0.5, dst_dt=0.5, n_dst=6)
    assert traj.shape == (6, 2), traj.shape
    assert np.isfinite(traj).all()
    assert np.all(np.diff(traj[:, 0]) >= -1e-9), "x must be monotonic for this synthetic case"

    speed = float(np.clip(7.5, 0.0, 8.0))
    assert 0.0 <= speed <= 8.0

    print("OK")
    print("front_crop_resize:", img.shape, img.dtype)
    print("target_point:", tp.tolist())
    print("traj_6x2:", traj.tolist())
    print("speed:", speed)


if __name__ == "__main__":
    main()
