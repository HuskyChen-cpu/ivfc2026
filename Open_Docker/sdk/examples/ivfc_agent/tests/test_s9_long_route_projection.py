"""Regression tests for long-route S9 polyline projection and bay search."""

import math
import time
import tracemalloc
import unittest

import numpy as np

from ivfc_agent.s9_parking import (
    S9Config, detect_parking_bay, point_at_route_s,
    project_points_to_polyline)


def _curved_route(n_points=4500, length=13000.0,
                  yaw_fn=None):
    s = np.linspace(0.0, length, n_points)
    if yaw_fn is None:
        yaw = 0.35 * np.sin(s / 1700.0) + 0.15 * np.sin(s / 430.0)
    else:
        yaw = yaw_fn(s)
    ds = s[1] - s[0]
    x = np.concatenate(([0.0], np.cumsum(np.cos(yaw[:-1]) * ds)))
    y = np.concatenate(([0.0], np.cumsum(np.sin(yaw[:-1]) * ds)))
    return np.column_stack((x, y))


def _brute_force_project(points_xy, world):
    """Global reference matching the original full-route projection."""
    pts = np.asarray(points_xy, dtype=np.float64).reshape(-1, 2)
    world = np.asarray(world, dtype=np.float64)
    a = world[:-1]
    d = world[1:] - a
    d2 = np.maximum(1e-12, np.sum(d * d, axis=1))
    seg_len = np.sqrt(d2)
    arcs = np.concatenate(([0.0], np.cumsum(
        np.hypot(d[:, 0], d[:, 1]))))
    out_s = np.empty(pts.shape[0])
    out_l = np.empty(pts.shape[0])
    out_y = np.empty(pts.shape[0])
    for k, p in enumerate(pts):
        rel = p[None, :] - a
        t = np.clip(np.sum(rel * d, axis=1) / d2, 0.0, 1.0)
        proj = a + t[:, None] * d
        dist2 = np.sum((p[None, :] - proj) ** 2, axis=1)
        i = int(np.argmin(dist2))
        out_s[k] = arcs[i] + t[i] * seg_len[i]
        vec = p - proj[i]
        out_l[k] = ((d[i, 0] * vec[1] - d[i, 1] * vec[0])
                    / max(1e-9, seg_len[i]))
        out_y[k] = math.atan2(d[i, 1], d[i, 0])
    return out_s, out_l, out_y


def _point_at_s_lat(world, s, lat=0.0):
    x, y, yaw = point_at_route_s(world, s)
    return (x - math.sin(yaw) * lat,
            y + math.cos(yaw) * lat, yaw)


def _box_surface_points(cx, cy, yaw, length, width, z_vals):
    hx, hy = length / 2.0, width / 2.0
    c, s = math.cos(yaw), math.sin(yaw)
    pts = []
    n_len = max(3, int(length / 0.15))
    n_wid = max(2, int(width / 0.15))
    for z in z_vals:
        for u in np.linspace(-hx, hx, n_len):
            for v in (-hy, hy):
                pts.append((cx + c * u - s * v,
                            cy + s * u + c * v, z))
        for v in np.linspace(-hy, hy, n_wid):
            for u in (-hx, hx):
                pts.append((cx + c * u - s * v,
                            cy + s * u + c * v, z))
    return pts


def _world_to_lidar(world_pts, ego_x, ego_y, ego_yaw,
                    origin_shift=1.3936):
    c, s = math.cos(ego_yaw), math.sin(ego_yaw)
    ox = ego_x + origin_shift * c
    oy = ego_y + origin_shift * s
    dx = world_pts[:, 0] - ox
    dy = world_pts[:, 1] - oy
    lx = c * dx + s * dy
    ly = -s * dx + c * dy
    return np.column_stack((lx, ly, world_pts[:, 2],
                            np.zeros(len(world_pts))))


class TestS9LongRouteProjection(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.long_route = _curved_route()

    def test_default_two_arg_call_on_small_route(self):
        world = np.asarray([[0.0, 0.0], [10.0, 0.0], [10.0, 10.0]])
        pts = np.asarray([[4.0, 2.0], [10.0, 4.0], [13.0, 7.0],
                          [-2.0, 1.0]])
        s, lat, tang = project_points_to_polyline(pts, world)
        np.testing.assert_allclose(s, [4.0, 14.0, 17.0, 0.0],
                                   atol=1e-9)
        np.testing.assert_allclose(lat, [2.0, 0.0, -3.0, 1.0],
                                   atol=1e-9)
        np.testing.assert_allclose(
            tang, [0.0, math.pi / 2.0, math.pi / 2.0, 0.0],
            atol=1e-9)

        curved = _curved_route(n_points=160, length=120.0,
                               yaw_fn=lambda s: 0.25 * np.sin(s / 40.0))
        rng = np.random.default_rng(7)
        test_pts = (curved[rng.integers(0, len(curved), 40)]
                    + rng.normal(0.0, 2.0, (40, 2)))
        s_ref, lat_ref, yaw_ref = _brute_force_project(test_pts, curved)
        s_new, lat_new, yaw_new = project_points_to_polyline(
            test_pts, curved)
        np.testing.assert_allclose(s_new, s_ref, atol=1e-9)
        np.testing.assert_allclose(lat_new, lat_ref, atol=1e-9)
        np.testing.assert_allclose(yaw_new, yaw_ref, atol=1e-9)

    def test_windowed_projection_matches_global_on_long_route(self):
        route = self.long_route
        self.assertEqual(route.shape, (4500, 2))
        total_len = float(np.sum(np.hypot(
            np.diff(route[:, 0]), np.diff(route[:, 1]))))
        self.assertAlmostEqual(total_len, 13000.0, delta=50.0)

        target_s = 12000.0
        pts = []
        for ds in (-38.0, -15.0, 0.0, 12.5, 36.0):
            for lat in (-4.0, -1.5, 0.0, 2.2, 4.5):
                x, y, _ = _point_at_s_lat(route, target_s + ds, lat)
                pts.append((x, y))
        pts = np.asarray(pts, dtype=np.float64)

        s_ref, lat_ref, yaw_ref = _brute_force_project(pts, route)
        self.assertTrue(np.all(np.abs(s_ref - target_s) < 45.0))

        s_win, lat_win, yaw_win = project_points_to_polyline(
            pts, route, s_window=(target_s - 50.0, target_s + 50.0))
        np.testing.assert_allclose(s_win, s_ref, atol=1e-8)
        np.testing.assert_allclose(lat_win, lat_ref, atol=1e-8)
        np.testing.assert_allclose(yaw_win, yaw_ref, atol=1e-8)
        # s stays absolute from the full route, not window-local.
        self.assertGreater(float(np.min(s_win)), target_s - 45.0)
        self.assertGreater(float(np.mean(s_win)), 11000.0)

        s_full, lat_full, yaw_full = project_points_to_polyline(pts, route)
        np.testing.assert_allclose(s_full, s_ref, atol=1e-9)
        np.testing.assert_allclose(lat_full, lat_ref, atol=1e-9)
        np.testing.assert_allclose(yaw_full, yaw_ref, atol=1e-9)

    def test_window_outside_points_clip_like_cropped_polyline(self):
        route = _curved_route(n_points=241, length=120.0,
                              yaw_fn=lambda s: 0.2 * np.sin(s / 50.0))
        pts = np.asarray([[-10.0, 0.5], [60.0, -2.0],
                          [130.0, 1.0]])
        win = (50.0, 70.0)
        s_win, lat_win, yaw_win = project_points_to_polyline(
            pts, route, s_window=win)
        arcs = np.concatenate(([0.0], np.cumsum(np.hypot(
            np.diff(route[:, 0]), np.diff(route[:, 1])))))
        sel = np.flatnonzero((arcs[1:] >= win[0]) & (arcs[:-1] <= win[1]))
        i0, i1 = int(sel[0]), int(sel[-1])
        crop = route[i0:i1 + 2]
        s_crop, lat_crop, yaw_crop = _brute_force_project(pts, crop)
        s_crop += arcs[i0]
        np.testing.assert_allclose(s_win, s_crop, atol=1e-9)
        np.testing.assert_allclose(lat_win, lat_crop, atol=1e-9)
        np.testing.assert_allclose(yaw_win, yaw_crop, atol=1e-9)
        # Outside points clip to cropped endpoints, not global route.
        self.assertGreater(float(s_win[0]), 45.0)
        self.assertLess(float(s_win[2]), 75.0)

    def test_many_points_against_long_route_is_bounded(self):
        route = self.long_route
        rng = np.random.default_rng(3)
        idx = rng.integers(0, len(route), 17280)
        pts = route[idx] + rng.normal(0.0, 6.0, (17280, 2))
        tracemalloc.start()
        t0 = time.perf_counter()
        s, lat, yaw = project_points_to_polyline(pts, route)
        elapsed = time.perf_counter() - t0
        _cur, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        self.assertEqual(s.shape, (17280,))
        self.assertTrue(np.all(np.isfinite(s)))
        self.assertTrue(np.all(np.isfinite(lat)))
        self.assertTrue(np.all(np.isfinite(yaw)))
        self.assertLess(elapsed, 5.0,
                        f"full projection took {elapsed:.2f}s")
        self.assertLess(peak, 256 * 1024 * 1024,
                        f"projection peak {peak / 1e6:.1f}MB")
        # Windowed path on the same data is cheap and keeps absolute s.
        t0 = time.perf_counter()
        s_w, lat_w, yaw_w = project_points_to_polyline(
            pts, route, s_window=(11950.0, 12050.0))
        self.assertLess(time.perf_counter() - t0, 5.0)
        self.assertEqual(s_w.shape, (17280,))
        self.assertTrue(np.all(np.isfinite(lat_w)))
        self.assertTrue(np.all(np.isfinite(yaw_w)))

    def test_detects_bay_on_curved_three_slot_layout(self):
        route = _curved_route(n_points=281, length=140.0,
                              yaw_fn=lambda s: 0.25 * np.sin(s / 55.0))
        ego_s = 25.0
        ego_x, ego_y, ego_yaw = point_at_route_s(route, ego_s)
        shoulder_y = 2.967
        # Three empty slots between four parked vehicles on the left side.
        parked_s = [31.2, 44.4, 57.6, 70.8]
        world_pts = []
        for s_ground in np.linspace(ego_s - 4.0, ego_s + 35.0, 200):
            for lat in (-2.0, 0.0, 1.0, 2.0, 3.5, 4.5):
                x, y, _ = _point_at_s_lat(route, s_ground, lat)
                world_pts.append((x, y, -1.70))
        for ps in parked_s:
            cx, cy, cyaw = _point_at_s_lat(route, ps, shoulder_y)
            world_pts.extend(_box_surface_points(
                cx, cy, cyaw, 3.84, 1.76, (-1.2, -0.6, 0.0, 0.2)))
        # Roadside obstacle points outside the shoulder parking band.
        for obs_s, obs_lat in ((34.0, 6.3), (48.0, 6.4), (42.0, -6.0)):
            ox, oy, _ = _point_at_s_lat(route, obs_s, obs_lat)
            for z in np.linspace(-1.4, 1.4, 12):
                world_pts.append((ox, oy, z))
        world_pts = np.asarray(world_pts, dtype=np.float64)
        lidar = _world_to_lidar(world_pts, ego_x, ego_y, ego_yaw)

        est = detect_parking_bay(
            lidar, ego_x, ego_y, ego_yaw, route, ego_s=ego_s,
            config=S9Config())
        self.assertTrue(est.valid, est.reason)
        self.assertEqual(est.reason, 'ok')
        self.assertEqual(est.side, 1)
        self.assertAlmostEqual(est.s_center, 37.8, delta=0.8)
        self.assertAlmostEqual(est.l_center, shoulder_y, delta=0.3)
        self.assertGreaterEqual(est.gap_length, 8.2)
        self.assertLessEqual(est.gap_length, 11.5)
        self.assertGreaterEqual(len(est.obstacles), 2)
        neg = [b for b in est.obstacles if b.cx < 0.0]
        pos = [b for b in est.obstacles if b.cx > 0.0]
        self.assertTrue(neg and pos)


if __name__ == '__main__':
    unittest.main()
