"""Unit tests for S9 LiDAR shoulder-bay detection helpers."""

import math
import unittest

import numpy as np

from ivfc_agent.parallel_park import Box2D
from ivfc_agent.s9_parking import (
    S9Config, detect_parking_bay, point_at_route_s,
    project_points_to_polyline, world_path_from_local, world_to_local_pose)


def _straight_route(length=120.0, step=1.0):
    xs = np.arange(0.0, length + 1e-6, step)
    return np.column_stack((xs, np.zeros_like(xs)))


def _box_surface_points(cx, cy, length, width, z_vals):
    hx, hy = length / 2.0, width / 2.0
    pts = []
    n_len = max(3, int(length / 0.15))
    n_wid = max(2, int(width / 0.15))
    for z in z_vals:
        for t in np.linspace(-hx, hx, n_len):
            pts.append((cx + t, cy - hy, z))
            pts.append((cx + t, cy + hy, z))
        for t in np.linspace(-hy, hy, n_wid):
            pts.append((cx - hx, cy + t, z))
            pts.append((cx + hx, cy + t, z))
    return pts


def _synthetic_lidar(ego_x, ego_y, ego_yaw, parked_centers,
                     road_x_range=(0.0, 120.0), shoulder_y=2.967):
    world_pts = []
    # Dense ground returns along the approach lane and shoulder.
    for x in np.linspace(road_x_range[0], road_x_range[1], 240):
        for y in (-2.0, 0.0, 1.0, 2.0, 3.5, 4.5):
            world_pts.append((x, y, -1.70))
    for cx in parked_centers:
        world_pts.extend(_box_surface_points(
            cx, shoulder_y, 3.84, 1.76, (-1.2, -0.6, 0.0, 0.2)))
    arr = np.asarray(world_pts, dtype=np.float64)
    c, s = math.cos(ego_yaw), math.sin(ego_yaw)
    # lidar_ego is expressed in the vehicle actor frame (1.3936 m ahead of
    # the GNSS rear-axle origin used by EgoStateEstimator).
    ox = ego_x + 1.3936 * c
    oy = ego_y + 1.3936 * s
    dx = arr[:, 0] - ox
    dy = arr[:, 1] - oy
    # world -> ego (x forward, y left)
    lx = c * dx + s * dy
    ly = -s * dx + c * dy
    return np.column_stack((lx, ly, arr[:, 2], np.zeros(len(arr))))


class TestS9BayDetection(unittest.TestCase):
    def test_route_projection_and_interpolation(self):
        world = _straight_route()
        pts = np.asarray([[10.0, 0.5], [20.0, -1.0], [30.0, 0.0]])
        s, lat, tang = project_points_to_polyline(pts, world)
        np.testing.assert_allclose(s, [10.0, 20.0, 30.0], atol=0.03)
        np.testing.assert_allclose(lat, [0.5, -1.0, 0.0], atol=0.03)
        np.testing.assert_allclose(tang, 0.0, atol=1e-6)
        x, y, yaw = point_at_route_s(world, 37.75)
        self.assertAlmostEqual(x, 37.75, places=2)
        self.assertAlmostEqual(y, 0.0, places=5)
        self.assertAlmostEqual(yaw, 0.0, places=5)

    def test_detects_empty_bay_between_parked_cars(self):
        world = _straight_route()
        # Parked row in route/local coordinates (separators at 31.2/44.3 etc).
        parked = [18.175, 31.202, 44.287, 50.841, 57.395, 70.496]
        ego = (25.0, 0.0, 0.0)
        lidar = _synthetic_lidar(ego[0], ego[1], ego[2], parked)
        est = detect_parking_bay(
            lidar, ego[0], ego[1], ego[2], world, ego_s=25.0, config=S9Config())
        self.assertTrue(est.valid, est.reason)
        self.assertAlmostEqual(est.s_center, 37.744, delta=0.6)
        self.assertAlmostEqual(est.l_center, 2.967, delta=0.25)
        self.assertGreaterEqual(est.gap_length, 8.2)
        # Flanking parked vehicles become bay-local obstacles.
        self.assertGreaterEqual(len(est.obstacles), 2)
        neg = [b for b in est.obstacles if b.cx < -2.0]
        pos = [b for b in est.obstacles if b.cx > 2.0]
        self.assertTrue(neg and pos)
        self.assertAlmostEqual(min(b.cx for b in neg), -6.543, delta=0.5)
        self.assertAlmostEqual(min(b.cx for b in pos), 6.543, delta=0.5)
        self.assertAlmostEqual(est.yaw, 0.0, places=3)
        # Bay-local transform round-trip.
        lx, ly, lyaw = world_to_local_pose(
            est.world_center[0], est.world_center[1], est.yaw,
            est.world_center[0], est.world_center[1], est.yaw)
        self.assertAlmostEqual(lx, 0.0, places=6)
        self.assertAlmostEqual(ly, 0.0, places=6)
        self.assertAlmostEqual(lyaw, 0.0, places=6)

    def test_detects_short_l5_bay_with_7m_min_gap(self):
        world = _straight_route()
        # 7.25-7.5 m free gap (L5 bay length 7.0 m) must no longer be rejected.
        parked = [18.175, 29.515, 40.855, 52.195]
        lidar = _synthetic_lidar(25.0, 0.0, 0.0, parked)
        est = detect_parking_bay(
            lidar, 25.0, 0.0, 0.0, world, ego_s=25.0, config=S9Config())
        self.assertTrue(est.valid, est.reason)
        self.assertGreaterEqual(est.gap_length, 7.0)
        self.assertLessEqual(est.gap_length, 7.6)

    def test_works_on_right_shoulder_too(self):
        world = _straight_route()
        parked = [18.175, 31.202, 44.287, 50.841, 57.395]
        # Mirror parked row to the right side (negative lateral).
        world_neg = []
        for x in parked:
            world_neg.extend(_box_surface_points(
                x, -2.967, 3.84, 1.76, (-1.2, -0.6, 0.0, 0.2)))
        lidar = _synthetic_lidar(25.0, 0.0, 0.0, [])
        # Build mirrored lidar directly in ego frame (ego at 25,0,0).
        arr = np.asarray(world_neg)
        arr[:, 0] -= (25.0 + 1.3936)
        lidar = np.column_stack((arr, np.zeros(len(arr))))
        est = detect_parking_bay(
            lidar, 25.0, 0.0, 0.0, world, ego_s=25.0, config=S9Config())
        self.assertTrue(est.valid, est.reason)
        self.assertEqual(est.side, -1)
        self.assertAlmostEqual(est.l_center, -2.967, delta=0.25)

    def test_world_local_path_roundtrip(self):
        from ivfc_agent.parallel_park import PathPoint
        local = [PathPoint(-7.5, 0.0, 0.0, 1, 0.0),
                 PathPoint(-1.3936, 0.0, 0.0, -1, 0.0)]
        origin = (37.745, 2.967)
        yaw = math.radians(89.84)
        world = world_path_from_local(local, origin[0], origin[1], yaw)
        self.assertEqual(len(world), 2)
        lx, ly, lyaw = world_to_local_pose(
            world[0].x, world[0].y, world[0].yaw,
            origin[0], origin[1], yaw)
        self.assertAlmostEqual(lx, -7.5, places=5)
        self.assertAlmostEqual(ly, 0.0, places=5)
        self.assertAlmostEqual(lyaw, 0.0, places=5)


if __name__ == '__main__':
    unittest.main()
