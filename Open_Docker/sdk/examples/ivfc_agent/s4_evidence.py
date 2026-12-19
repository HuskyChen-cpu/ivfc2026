"""Lightweight S4 work-zone field-evidence detector (camera orange band).

The S4 closure is a full-width row of orange/white street barriers across the
nominal road.  The detector looks for a persistent horizontal orange band in
the road-ahead region of the front camera.  Thresholds are intentionally
conservative and configurable; the runtime only triggers a route replan after
``confirm_frames`` consecutive detections.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

import numpy as np

from .geometry import project_point_to_polyline


@dataclass
class S4EvidenceConfig:
    enabled: bool = True
    min_orange_pixels: int = 80
    min_band_width_px: int = 100
    # Real streetbarrier rows are thin horizontal bands; large orange terrain
    # patches (e.g. dry verges) fill tens of rows and hundreds of pixels.
    max_band_height_px: int = 22
    max_band_width_px: int = 520
    # Broaden the road-ahead ROI so different camera pitches / road slopes
    # and foggy, overcast or heavy-rain barrier renderings still land inside.
    roi_top: float = 0.44
    roi_bottom: float = 0.68
    roi_left: float = 0.24
    roi_right: float = 0.78
    # RGB warm/orange barrier mask thresholds (covers light tan/terracotta
    # streetbarrier faces under clear/overcast/fog/rain daylight).
    min_r: int = 90
    min_r_minus_b: int = 18
    min_r_minus_g: int = 2
    # contiguous horizontal run may tolerate small gaps (fence/pole pixels)
    max_run_gap_px: int = 5
    confirm_frames: int = 3


class S4ClosureDetector:
    def __init__(self, config: S4EvidenceConfig | None = None) -> None:
        self.config = config or S4EvidenceConfig()
        self.reset()

    def reset(self) -> None:
        self.streak = 0
        self.triggered = False
        self.last_telemetry: dict[str, Any] = {'enabled': self.config.enabled}

    def update(self, image_rgb: np.ndarray | None) -> tuple[bool, dict[str, Any]]:
        cfg = self.config
        if not cfg.enabled or image_rgb is None:
            return False, {'enabled': bool(cfg.enabled), 'available': False}
        arr = np.asarray(image_rgb)
        if arr.ndim != 3 or arr.shape[2] < 3 or arr.shape[0] < 32:
            return False, {'enabled': True, 'available': False}
        h, w = arr.shape[:2]
        r = arr[..., 0].astype(np.int16)
        g = arr[..., 1].astype(np.int16)
        b = arr[..., 2].astype(np.int16)
        mask = ((r >= cfg.min_r)
                & ((r - b) >= cfg.min_r_minus_b)
                & ((r - g) >= cfg.min_r_minus_g))
        y0 = max(0, int(h * cfg.roi_top))
        y1 = min(h, int(h * cfg.roi_bottom))
        x0 = max(0, int(w * cfg.roi_left))
        x1 = min(w, int(w * cfg.roi_right))
        roi = mask[y0:y1, x0:x1]
        total = int(np.count_nonzero(roi))
        best_len = 0
        best_row = y0
        best_span = (x0, x0)
        long_rows = 0
        if roi.size:
            for iy in range(roi.shape[0]):
                xs = np.flatnonzero(roi[iy])
                if xs.size == 0:
                    continue
                start = prev = int(xs[0])
                best_for_row = (0, start, prev)
                for xv in xs[1:]:
                    xi = int(xv)
                    if xi - prev <= max(1, cfg.max_run_gap_px):
                        prev = xi
                    else:
                        if prev - start + 1 > best_for_row[0]:
                            best_for_row = (prev - start + 1, start, prev)
                        start = prev = xi
                if prev - start + 1 > best_for_row[0]:
                    best_for_row = (prev - start + 1, start, prev)
                length = best_for_row[0]
                if length > best_len:
                    best_len = length
                    best_row = y0 + iy
                    best_span = (x0 + best_for_row[1], x0 + best_for_row[2])
                if length >= max(20, cfg.min_band_width_px // 2):
                    long_rows += 1
        band_h = 0
        # vertical thickness of rows whose own max run is at least half the
        # global best run (barrier row is a multi-pixel tall band).
        if best_len > 0 and roi.size:
            rows_ok = []
            for iy in range(roi.shape[0]):
                xs = np.flatnonzero(roi[iy])
                if xs.size == 0:
                    rows_ok.append(0)
                    continue
                start = prev = int(xs[0])
                mx = 0
                for xv in xs[1:]:
                    xi = int(xv)
                    if xi - prev <= max(1, cfg.max_run_gap_px):
                        prev = xi
                    else:
                        mx = max(mx, prev - start + 1)
                        start = prev = xi
                mx = max(mx, prev - start + 1)
                rows_ok.append(mx)
            rows_ok = np.asarray(rows_ok)
            peak = int(rows_ok.max())
            ip = int(rows_ok.argmax())
            thr = max(20, int(0.5 * peak))
            lo = ip
            while lo - 1 >= 0 and rows_ok[lo - 1] >= thr:
                lo -= 1
            hi = ip
            while hi + 1 < rows_ok.size and rows_ok[hi + 1] >= thr:
                hi += 1
            band_h = int(hi - lo + 1)
        center_x = 0.5 * w
        covers_center = bool(best_len > 0
                             and best_span[0] <= center_x <= best_span[1])
        cond = (total >= cfg.min_orange_pixels
                and best_len >= cfg.min_band_width_px
                and covers_center
                and band_h >= 2
                and band_h <= cfg.max_band_height_px
                and best_len <= cfg.max_band_width_px)
        if cond:
            self.streak += 1
        else:
            self.streak = 0
        triggered = self.streak >= max(1, int(cfg.confirm_frames))
        if triggered:
            self.triggered = True
        tel = {
            'enabled': True, 'available': True,
            'orange_pixels': total, 'best_run_px': best_len,
            'best_row': best_row, 'span_px': best_span,
            'band_height_px': band_h, 'long_rows': long_rows,
            'streak': self.streak, 'triggered': self.triggered,
        }
        self.last_telemetry = tel
        return triggered, tel


def lidar_closure_row_distance(lidar_ego: Any, *,
                               min_points: int = 16,
                               min_width_m: float = 2.4,
                               min_range_m: float = 5.0,
                               max_range_m: float = 52.0,
                               min_height_m: float = 0.30,
                               max_height_m: float = 1.3,
                               center_half_width_m: float = 1.5,
                               min_center_points: int = 2,
                               route_world: Any = None,
                               ego_x: float | None = None,
                               ego_y: float | None = None,
                               ego_yaw: float | None = None,
                               route_s: float | None = None) -> float | None:
    """Return forward ego-x of a full-width static row in LiDAR points.

    S4 closures are rows of street barriers spanning the whole road.  The
    camera detector can miss them under fog/rain or unusual pitch; the LiDAR
    row is a geometric fallback: many elevated points concentrated in a thin
    longitudinal slab while spanning laterally across the ego corridor.
    """
    try:
        arr = np.asarray(lidar_ego, dtype=np.float64)
    except (TypeError, ValueError):
        return None
    if arr.ndim != 2 or arr.shape[0] < min_points or arr.shape[1] < 3:
        return None
    arr = arr[np.isfinite(arr[:, :3]).all(axis=1)]
    if arr.shape[0] < min_points:
        return None
    x, y, z = arr[:, 0], arr[:, 1], arr[:, 2]
    # On curved roads a straight ego-frame corridor shifts a distant 3 m
    # barrier row laterally by over 1 m.  When the route is supplied, express
    # the cloud in route arc/lateral coordinates so the row stays centred.
    if (route_world is not None and ego_x is not None and ego_y is not None
            and ego_yaw is not None and route_s is not None):
        try:
            rw = np.asarray(route_world, dtype=np.float64)
            ex, ey = float(ego_x), float(ego_y)
            eyaw, es = float(ego_yaw), float(route_s)
            if (rw.ndim == 2 and rw.shape[0] >= 2 and rw.shape[1] >= 2
                    and math.isfinite(ex) and math.isfinite(ey)
                    and math.isfinite(eyaw) and math.isfinite(es)):
                from .s9_parking import project_points_to_polyline
                ce, se = math.cos(eyaw), math.sin(eyaw)
                wx = ex + ce * x - se * y
                wy = ey + se * x + ce * y
                sp, lp, _ = project_points_to_polyline(
                    np.column_stack((wx, wy)), rw[:, :2],
                    s_window=(es - 10.0, es + max_range_m + 15.0))
                x = sp - es
                y = lp
        except Exception:
            pass
    near = (x > 2.4) & (x < 60.0) & (np.abs(y) < 8.0)
    if not np.any(near):
        return None
    ground = float(np.percentile(z[near], 20))
    hi = (near & (z > ground + min_height_m) & (z < ground + max_height_m)
          & (x > min_range_m) & (x <= max_range_m))
    if int(np.count_nonzero(hi)) < min_points:
        return None
    xs, ys = x[hi], y[hi]
    best = None
    for x0 in np.arange(min_range_m, max_range_m - 1.0, 0.75):
        slab = (xs >= x0) & (xs < x0 + 2.0)
        n = int(np.count_nonzero(slab))
        if n < min_points:
            continue
        sy = ys[slab]
        if float(sy.max() - sy.min()) < min_width_m:
            continue
        lo, hiq = np.percentile(sy, [10, 90])
        if lo > -1.0 or hiq < 1.0:
            continue
        # Reject roadside clusters/sidewalk curbs that only pass on the
        # extremes: a full-width barrier must cover the ego corridor too.
        if int(np.count_nonzero(
                np.abs(sy) <= center_half_width_m)) < min_center_points:
            continue
        if float(np.std(xs[slab])) > 1.2:
            continue
        if best is None or n > best[0]:
            best = (n, float(np.mean(xs[slab])))
    return None if best is None else best[1]


def lidar_row_route_consistent(route: Any, ego: Any, row_x: float, *,
                               max_lateral_m: float = 2.5,
                               max_yaw_diff_rad: float = math.radians(25.0),
                               ) -> bool:
    """Check that an ego-frame LiDAR row point lies on the route ahead."""
    try:
        yaw = float(ego.yaw)
        ex, ey = float(ego.x), float(ego.y)
        world = np.asarray(route.world, dtype=np.float64)
        if world.ndim != 2 or world.shape[0] < 2:
            return False
        eg, _, _, _ = project_point_to_polyline(
            np.array([ex, ey], dtype=np.float64), world)
        wx = ex + math.cos(yaw) * float(row_x)
        wy = ey + math.sin(yaw) * float(row_x)
        proj = route.project_world(wx, wy, hint_index=int(eg))
        if proj is None:
            return False
        if float(proj.distance) > float(max_lateral_m):
            return False
        diff = (float(proj.tangent_yaw) - yaw + math.pi) % (
            2.0 * math.pi) - math.pi
        return abs(diff) <= float(max_yaw_diff_rad)
    except Exception:
        return False


__all__ = ['S4EvidenceConfig', 'S4ClosureDetector',
           'lidar_closure_row_distance', 'lidar_row_route_consistent']
