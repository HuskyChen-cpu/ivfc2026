"""S9 shoulder-bay detection and low-speed parallel-parking helpers.

The official S9 task exposes ``navigate_to_destination`` plus an injected
persistent camera-stream fault; the parking bays themselves are not in the
task payload.  This module therefore relies only on public sensor data:

* ``perception_monitor`` confirms the persistent fault;
* LiDAR points in the shoulder band are clustered along the nominal route to
  find an empty gap between parked vehicles (a legal parallel bay);
* ``parallel_park`` plans the entry/exit maneuvers in the bay-local frame.

All functions are pure Python/NumPy and side-effect free for offline tests.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any, Sequence

import numpy as np

from .parallel_park import Box2D, PathPoint


@dataclass
class BayEstimate:
    valid: bool = False
    reason: str = ''
    s_center: float = 0.0
    l_center: float = 0.0
    yaw: float = 0.0
    world_center: tuple[float, float] = (0.0, 0.0)
    gap_length: float = 0.0
    gap_start_s: float = 0.0
    gap_end_s: float = 0.0
    side: int = 0
    clusters: list[dict] = field(default_factory=list)
    obstacles: list[Box2D] = field(default_factory=list)
    debug: dict = field(default_factory=dict)


@dataclass
class S9Config:
    enabled: bool = False
    search_range_m: float = 30.0
    shoulder_min_m: float = 1.5
    shoulder_max_m: float = 4.5
    min_gap_m: float = 8.2
    max_gap_m: float = 11.5
    bin_m: float = 0.25
    min_bin_points: int = 2
    cluster_merge_gap_m: float = 0.85
    cluster_min_length_m: float = 1.2
    ground_margin_m: float = 0.30
    bay_ahead_margin_m: float = 8.0
    bay_ahead_max_m: float = 26.0
    obstacle_margin_m: float = 0.08
    # EgoStateEstimator x/y is the GNSS/rear-axle origin, while lidar_ego
    # points from sensor_to_ego are relative to the CARLA actor origin,
    # which sits reference_to_center ahead of the GNSS origin.
    lidar_origin_shift_m: float = 1.3936


# ---------------------------------------------------------------------------
# Route projection helpers
# ---------------------------------------------------------------------------
def _polyline_arcs(world: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    world = np.asarray(world, dtype=np.float64)
    if world.ndim != 2 or world.shape[0] < 2:
        return world, np.zeros(0), np.zeros(0)
    diffs = np.diff(world, axis=0)
    lens = np.hypot(diffs[:, 0], diffs[:, 1])
    arcs = np.concatenate(([0.0], np.cumsum(lens)))
    return world, diffs, arcs


def project_points_to_polyline(
    points_xy: np.ndarray,
    world: np.ndarray,
    s_window: tuple[float, float] | None = None,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Project points (N,2) onto polyline (M,2).

    Returns ``(s, lateral_left_positive, tangent_yaw)`` per point.
    ``s_window=(s0, s1)`` restricts candidates to route segments overlapping
    that full-route arc-length window; returned ``s`` is still measured from
    the start of the full polyline.
    """
    pts = np.asarray(points_xy, dtype=np.float64).reshape(-1, 2)
    if pts.shape[0] == 0:
        z = np.zeros(0)
        return z, z, z
    world = np.asarray(world, dtype=np.float64)
    if world.ndim != 2 or world.shape[0] < 2:
        z = np.zeros(pts.shape[0])
        return z, z, z
    _, _, arcs = _polyline_arcs(world)
    d_all = np.diff(world, axis=0)
    n_seg_all = d_all.shape[0]
    if s_window is None:
        i0, i1 = 0, n_seg_all - 1
    else:
        s0, s1 = float(s_window[0]), float(s_window[1])
        if s0 > s1:
            s0, s1 = s1, s0
        sel = np.flatnonzero((arcs[1:] >= s0) & (arcs[:-1] <= s1))
        if sel.size:
            i0, i1 = int(sel[0]), int(sel[-1])
        elif s1 < arcs[0]:
            i0 = i1 = 0
        else:
            i0 = i1 = n_seg_all - 1
    a = world[i0:i1 + 1]
    d = d_all[i0:i1 + 1]
    seg_arcs = arcs[i0:i1 + 1]
    ax = a[:, 0].copy()
    ay = a[:, 1].copy()
    dx = d[:, 0].copy()
    dy = d[:, 1].copy()
    d2 = np.maximum(1e-12, np.sum(d * d, axis=1))
    n_seg = d.shape[0]
    # Bound the (points, segments) broadcast workspace independent of N*M.
    pair_budget = 500_000
    chunk = max(1, min(1024, pair_budget // max(1, n_seg)))
    n_pts = pts.shape[0]
    s = np.empty(n_pts)
    lateral = np.empty(n_pts)
    tang = np.empty(n_pts)
    for start in range(0, n_pts, chunk):
        stop = min(n_pts, start + chunk)
        cpts = pts[start:stop]
        px = cpts[:, 0, None]
        py = cpts[:, 1, None]
        relx = px - ax[None, :]
        rely = py - ay[None, :]
        t = np.clip((relx * dx + rely * dy) / d2[None, :], 0.0, 1.0)
        projx = ax[None, :] + t * dx[None, :]
        projy = ay[None, :] + t * dy[None, :]
        dist2 = (px - projx) ** 2 + (py - projy) ** 2
        idx = np.argmin(dist2, axis=1)
        rows = np.arange(stop - start)
        seg_t = t[rows, idx]
        seg_d = d[idx]
        seg_proj = a[idx] + seg_t[:, None] * seg_d
        seg_len = np.sqrt(d2[idx])
        s[start:stop] = seg_arcs[idx] + seg_t * seg_len
        vec = cpts - seg_proj
        # left normal of segment = (-dy, dx); cross(d, vec) = len*left_component
        cross = seg_d[:, 0] * vec[:, 1] - seg_d[:, 1] * vec[:, 0]
        lateral[start:stop] = cross / np.maximum(1e-9, seg_len)
        tang[start:stop] = np.arctan2(seg_d[:, 1], seg_d[:, 0])
    return s, lateral, tang


def point_at_route_s(world: np.ndarray, s: float
                     ) -> tuple[float, float, float]:
    world = np.asarray(world, dtype=np.float64)
    if world.shape[0] < 2:
        return 0.0, 0.0, 0.0
    diffs = np.diff(world, axis=0)
    lens = np.hypot(diffs[:, 0], diffs[:, 1])
    arcs = np.concatenate(([0.0], np.cumsum(lens)))
    s = max(0.0, min(float(s), float(arcs[-1])))
    i = int(np.searchsorted(arcs, s, side='right') - 1)
    i = max(0, min(i, len(lens) - 1))
    seg_len = max(1e-9, float(lens[i]))
    t = (s - float(arcs[i])) / seg_len
    x = float(world[i, 0] + t * diffs[i, 0])
    y = float(world[i, 1] + t * diffs[i, 1])
    yaw = math.atan2(float(diffs[i, 1]), float(diffs[i, 0]))
    return x, y, yaw


# ---------------------------------------------------------------------------
# LiDAR shoulder-bay detection
# ---------------------------------------------------------------------------
def _lidar_to_world(lidar_ego: np.ndarray, ego_x: float, ego_y: float,
                    ego_yaw: float, origin_shift: float = 0.0) -> np.ndarray:
    pts = np.asarray(lidar_ego, dtype=np.float64)
    if pts.ndim != 2 or pts.shape[0] == 0 or pts.shape[1] < 3:
        return np.zeros((0, 3))
    pts = pts[np.all(np.isfinite(pts[:, :3]), axis=1)]
    c, s = math.cos(ego_yaw), math.sin(ego_yaw)
    # Actor/vehicle-centre origin (where lidar_ego is expressed) relative to
    # the GNSS rear-axle origin used by EgoStateEstimator.
    ox = ego_x + float(origin_shift) * c
    oy = ego_y + float(origin_shift) * s
    x = pts[:, 0]
    y = pts[:, 1]
    wx = ox + c * x - s * y
    wy = oy + s * x + c * y
    return np.column_stack((wx, wy, pts[:, 2]))


def detect_parking_bay(
    lidar_ego: np.ndarray,
    ego_x: float,
    ego_y: float,
    ego_yaw: float,
    route_world: np.ndarray,
    ego_s: float,
    config: S9Config | None = None,
) -> BayEstimate:
    cfg = config or S9Config()
    est = BayEstimate()
    world = np.asarray(route_world, dtype=np.float64)
    if world.ndim != 2 or world.shape[0] < 2:
        est.reason = 'no_route'
        return est
    world_pts = _lidar_to_world(lidar_ego, ego_x, ego_y, ego_yaw,
                                cfg.lidar_origin_shift_m)
    if world_pts.shape[0] < 40:
        est.reason = 'few_lidar'
        return est
    # Restrict to near-road points ahead/around the ego. The projection window
    # only needs a small margin around the search band, keeping long routes
    # cheap to evaluate.
    s_window = (max(0.0, ego_s - 12.0),
                ego_s + cfg.search_range_m + 12.0)
    s_all, l_all, yaw_all = project_points_to_polyline(
        world_pts[:, :2], world, s_window=s_window)
    near = ((s_all >= ego_s - 4.0)
            & (s_all <= ego_s + cfg.search_range_m))
    if int(np.count_nonzero(near)) < 30:
        est.reason = 'few_near_route'
        return est
    z = world_pts[:, 2]
    # Ground plane estimate from the lower quantile of near-road returns.
    zn = z[near]
    ground_z = float(np.percentile(zn, 10.0))
    height_ok = near & (z > ground_z + cfg.ground_margin_m)

    # Choose the shoulder side with more above-ground points in the band.
    side_counts = {}
    for side in (1, -1):
        lat = side * l_all
        mask = (height_ok
                & (lat >= cfg.shoulder_min_m)
                & (lat <= cfg.shoulder_max_m))
        side_counts[side] = int(np.count_nonzero(mask))
    side = 1 if side_counts[1] >= side_counts[-1] else -1
    est.side = side
    lat_abs = side * l_all
    mask = (height_ok
            & (lat_abs >= cfg.shoulder_min_m)
            & (lat_abs <= cfg.shoulder_max_m))
    n_road = int(np.count_nonzero(mask))
    est.debug = {
        'lidar_world_points': int(world_pts.shape[0]),
        'near_points': int(np.count_nonzero(near)),
        'ground_z': round(ground_z, 3),
        'side_counts': side_counts,
        'road_band_points': n_road,
    }
    if n_road < 30:
        est.reason = 'few_shoulder_points'
        return est

    s_band = s_all[mask]
    l_band = lat_abs[mask]
    bin_m = cfg.bin_m
    s0 = max(0.0, ego_s - 4.0)
    s1 = ego_s + cfg.search_range_m
    nb = max(1, int(math.ceil((s1 - s0) / bin_m)))
    counts, edges = np.histogram(
        np.clip(s_band, s0, s1 - 1e-6), bins=nb, range=(s0, s1))
    occ = counts >= cfg.min_bin_points
    # Build occupied clusters, merging small holes caused by LiDAR gaps.
    raw_runs = []
    i = 0
    while i < nb:
        if not occ[i]:
            i += 1
            continue
        j = i
        while j < nb and occ[j]:
            j += 1
        raw_runs.append([edges[i], edges[j], i, j])
        i = j
    merged: list[list[float]] = []
    merge_s = cfg.cluster_merge_gap_m
    for rs, re, _, _ in raw_runs:
        if merged and rs - merged[-1][1] <= merge_s:
            merged[-1][1] = re
        else:
            merged.append([rs, re])

    clusters = []
    for cs, ce in merged:
        length = ce - cs
        if length < cfg.cluster_min_length_m:
            continue
        in_c = ((s_band >= cs) & (s_band <= ce))
        if not np.any(in_c):
            continue
        lc = l_band[in_c]
        l_min = float(np.percentile(lc, 5.0))
        l_max = float(np.percentile(lc, 95.0))
        l_center = 0.5 * (l_min + l_max)
        half_width = max(0.88, 0.5 * (l_max - l_min))
        clusters.append({
            's_start': float(cs),
            's_end': float(ce),
            's_center': float(0.5 * (cs + ce)),
            'length': float(length),
            'l_center': float(l_center),
            'half_width': float(half_width),
            'points': int(np.count_nonzero(in_c)),
        })
    est.clusters = clusters
    if len(clusters) < 2:
        est.reason = 'few_clusters'
        return est

    # Find the first legal empty gap between parked vehicles ahead.
    best_gap = None
    for a, b in zip(clusters, clusters[1:]):
        if b['s_start'] <= a['s_end']:
            continue
        gstart, gend = a['s_end'], b['s_start']
        glen = gend - gstart
        if glen < cfg.min_gap_m or glen > cfg.max_gap_m:
            continue
        gcenter = 0.5 * (gstart + gend)
        if gcenter < ego_s + cfg.bay_ahead_margin_m:
            continue
        if gcenter > ego_s + cfg.bay_ahead_max_m:
            continue
        best_gap = (a, b, gstart, gend, gcenter, glen)
        break
    if best_gap is None:
        est.reason = 'no_gap'
        return est
    a, b, gstart, gend, gcenter, glen = best_gap
    # Lateral center: parked cars form a row whose outer envelope spans
    # roughly one car width (1.7-2.0 m).  Use the pooled near/far percentiles
    # when both sides are visible; if the far side is occluded, anchor on the
    # near side plus half a typical parked-car width.
    flank_l = [a['l_center'], b['l_center']]
    l_center_abs = float(np.median(flank_l))
    p_lo = float(np.percentile(l_band, 5.0))
    p_hi = float(np.percentile(l_band, 95.0))
    p_near = float(np.percentile(l_band, 1.0))
    p_min = float(np.min(l_band))
    span = p_hi - p_lo
    if 1.55 <= span <= 2.25:
        l_center_abs = 0.5 * (p_lo + p_hi)
    else:
        # Far side is often occluded by the near side of parked cars; in
        # that case anchor on the nearest visible side and add half the
        # known parked-car body width (Audi A2 ~1.76 m).  Prefer the true
        # minimum unless it looks like an isolated outlier.
        near_ref = p_min if (p_near - p_min) <= 0.12 else p_near
        l_center_abs = near_ref + 0.88
    l_center = side * l_center_abs
    bay_x, bay_y, bay_yaw = point_at_route_s(world, gcenter)
    # Move from lane centerline to the shoulder lateral offset.
    left_x, left_y = -math.sin(bay_yaw), math.cos(bay_yaw)
    bay_wx = bay_x + left_x * l_center
    bay_wy = bay_y + left_y * l_center

    # Transform detected vehicle clusters into the bay-local frame
    # (x along route tangent, y left, origin bay centre).
    c, s = math.cos(bay_yaw), math.sin(bay_yaw)
    obstacles = []
    for cl in clusters:
        if abs(cl['s_center'] - gcenter) > 22.0:
            continue
        cx0, cy0, cyaw = point_at_route_s(world, cl['s_center'])
        cx = cx0 + (-math.sin(cyaw)) * side * cl['l_center']
        cy = cy0 + math.cos(cyaw) * side * cl['l_center']
        dx, dy = cx - bay_wx, cy - bay_wy
        lx = c * dx + s * dy
        # All S9 parked vehicles sit in the same shoulder row as the bay:
        # keep the obstacle box lateral centre on the row centre rather than
        # the occlusion-biased per-cluster lateral percentile.
        ly = 0.0
        hx = max(1.92, 0.5 * cl['length'])
        hy = max(0.88, cl['half_width'])
        obstacles.append(Box2D(lx, ly, cyaw - bay_yaw, hx, hy))
    est.valid = True
    est.reason = 'ok'
    est.s_center = float(gcenter)
    est.l_center = float(l_center)
    est.yaw = float(bay_yaw)
    est.world_center = (float(bay_wx), float(bay_wy))
    est.gap_length = float(glen)
    est.gap_start_s = float(gstart)
    est.gap_end_s = float(gend)
    est.obstacles = obstacles
    est.debug.update({
        'gap': [round(gstart, 2), round(gend, 2)],
        'bay_s': round(gcenter, 2),
        'bay_l': round(l_center, 2),
        'bay_world': [round(bay_wx, 2), round(bay_wy, 2)],
        'lat_p5': round(p_lo, 3),
        'lat_p95': round(p_hi, 3),
        'lat_p1': round(p_near, 3),
        'lat_min': round(p_min, 3),
        'lat_span': round(span, 3),
        'side': int(side),
        'clusters': clusters,
    })
    return est


def world_path_from_local(
    local_path: Sequence[PathPoint],
    origin_x: float,
    origin_y: float,
    origin_yaw: float,
) -> list[PathPoint]:
    c, s = math.cos(origin_yaw), math.sin(origin_yaw)
    out = []
    for p in local_path:
        wx = origin_x + c * p.x - s * p.y
        wy = origin_y + s * p.x + c * p.y
        out.append(PathPoint(wx, wy,
                             wrap_angle(origin_yaw + p.yaw),
                             p.gear, p.steer))
    return out


def world_to_local_pose(x: float, y: float, yaw: float,
                        origin_x: float, origin_y: float,
                        origin_yaw: float) -> tuple[float, float, float]:
    c, s = math.cos(origin_yaw), math.sin(origin_yaw)
    dx, dy = x - origin_x, y - origin_y
    return (c * dx + s * dy, -s * dx + c * dy,
            wrap_angle(yaw - origin_yaw))


def wrap_angle(a: float) -> float:
    return (float(a) + math.pi) % (2.0 * math.pi) - math.pi


__all__ = [
    'BayEstimate', 'S9Config', 'detect_parking_bay',
    'project_points_to_polyline', 'point_at_route_s',
    'world_path_from_local', 'world_to_local_pose', 'wrap_angle',
]
