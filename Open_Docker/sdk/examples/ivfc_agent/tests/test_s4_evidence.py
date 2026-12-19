"""Unit tests for the S4 camera work-zone band detector."""
import math
import unittest
from types import SimpleNamespace

import numpy as np

from ivfc_agent.route import RouteTracker
from ivfc_agent.s4_evidence import (
    S4ClosureDetector, S4EvidenceConfig, lidar_closure_row_distance,
    lidar_row_route_consistent)


class TestS4Evidence(unittest.TestCase):
    def test_orange_barrier_band_triggers_after_confirmation(self):
        det = S4ClosureDetector(S4EvidenceConfig(confirm_frames=3))
        img = np.zeros((900, 1600, 3), dtype=np.uint8)
        img[:, :, 2] = 40  # dark bluish background
        img[480:490, 620:980] = (230, 120, 30)  # orange barrier band
        trig = []
        for _ in range(4):
            t, tel = det.update(img)
            trig.append(t)
        self.assertEqual(trig, [False, False, True, True])
        self.assertTrue(tel['triggered'])
        self.assertGreaterEqual(tel['best_run_px'], 200)

    def test_orange_terrain_band_does_not_trigger_closure(self):
        det = S4ClosureDetector(S4EvidenceConfig(confirm_frames=1))
        img = np.zeros((900, 1600, 3), dtype=np.uint8)
        # Broad orange verge/terrain patch (33 rows tall, 590 px wide).
        img[570:603, 390:980] = (220, 125, 30)
        t, tel = det.update(img)
        self.assertFalse(t)
        self.assertFalse(tel['triggered'])
        self.assertGreater(tel['band_height_px'], 22)

    def test_small_orange_object_and_empty_road_do_not_trigger(self):
        det = S4ClosureDetector(S4EvidenceConfig(confirm_frames=1))
        img = np.zeros((900, 1600, 3), dtype=np.uint8)
        img[480:490, 720:760] = (220, 110, 20)  # too-short object
        t, tel = det.update(img)
        self.assertFalse(t)
        self.assertFalse(tel['triggered'])
        t2, _ = det.update(None)
        self.assertFalse(t2)



    def test_lidar_full_width_row_detects_closure_but_single_car_does_not(self):
        rng = np.random.default_rng(7)
        ground = np.column_stack([
            rng.uniform(2, 60, 1200), rng.uniform(-8, 8, 1200),
            np.full(1200, -1.5)])
        row = np.column_stack([
            rng.normal(25.0, 0.2, 90), rng.uniform(-4.5, 4.5, 90),
            rng.uniform(-0.8, 0.2, 90)])
        dist = lidar_closure_row_distance(np.vstack([ground, row]))
        self.assertIsNotNone(dist)
        self.assertAlmostEqual(float(dist), 25.0, delta=0.8)
        car = np.column_stack([
            rng.normal(15.0, 0.25, 70), rng.uniform(-1.0, 1.0, 70),
            rng.uniform(-0.8, 0.2, 70)])
        self.assertIsNone(lidar_closure_row_distance(np.vstack([ground, car])))

    def test_lidar_detects_final_three_metre_lane_barrier_row(self):
        rng = np.random.default_rng(13)
        ground = np.column_stack([
            rng.uniform(2, 60, 1200), rng.uniform(-8, 8, 1200),
            np.full(1200, -1.5)])
        # Final S4 barriers span lateral [-1.5, 1.5] (3.0 m wide).
        row = np.column_stack([
            rng.normal(19.0, 0.2, 90), rng.uniform(-1.5, 1.5, 90),
            rng.uniform(-0.8, 0.2, 90)])
        dist = lidar_closure_row_distance(np.vstack([ground, row]))
        self.assertIsNotNone(dist)
        self.assertAlmostEqual(float(dist), 19.0, delta=0.8)

    def test_lidar_rejects_high_slab_and_roadside_edge_clusters(self):
        rng = np.random.default_rng(11)
        ground = np.column_stack([
            rng.uniform(2, 60, 1200), rng.uniform(-8, 8, 1200),
            np.full(1200, -1.5)])
        # Overpass/bridge surface well above the barrier height ceiling.
        high = np.column_stack([
            rng.normal(25.0, 0.2, 90), rng.uniform(-4.5, 4.5, 90),
            rng.uniform(0.4, 0.8, 90)])
        self.assertIsNone(lidar_closure_row_distance(np.vstack([ground, high])))
        # Two roadside curb/sidewalk clusters spanning full width on paper
        # but leaving the ego corridor empty must not count as a barrier.
        edges = np.vstack([
            np.column_stack([
                rng.normal(25.0, 0.2, 60), rng.uniform(-6.5, -4.5, 60),
                rng.uniform(-0.8, -0.4, 60)]),
            np.column_stack([
                rng.normal(25.0, 0.2, 60), rng.uniform(4.5, 6.5, 60),
                rng.uniform(-0.8, -0.4, 60)]),
        ])
        self.assertIsNone(lidar_closure_row_distance(np.vstack([ground, edges])))

    def test_lidar_barrier_row_on_curved_route_uses_route_frame(self):
        rng = np.random.default_rng(17)
        # Curved route turning left ~7 deg at the barrier; ego at s=0 heading 0.
        world = []
        x = y = 0.0
        for k in range(81):
            ang = 0.02 * k
            world.append((x, y, ang))
            x += math.cos(ang) * 1.0
            y += math.sin(ang) * 1.0
        rw = np.array([[p[0], p[1]] for p in world])
        # Barrier at route s=19, lateral +/-1.5 m -> shifted ~1.1 m in ego frame.
        i = 19
        cx, cy, ang = world[i]
        lat_dir = (-math.sin(ang), math.cos(ang))
        pts = []
        for s in np.linspace(-1.5, 1.5, 7):
            for l in np.linspace(-1.5, 1.5, 7):
                wx = cx + s * math.cos(ang) + l * lat_dir[0]
                wy = cy + s * math.sin(ang) + l * lat_dir[1]
                pts.append((wx, wy, rng.uniform(0.5, 0.9)))
        # Transform world -> ego lidar frame (origin at route s=0 ego pose).
        px0, py0 = rw[0]
        ci, si = 1.0, 0.0
        ox, oy = px0, py0
        ego_pts = []
        for wx, wy, wz in pts:
            dx, dy = wx - ox, wy - oy
            ego_pts.append((ci * dx + si * dy, -si * dx + ci * dy, wz))
        cloud = np.array(ego_pts)
        ground = np.column_stack([
            rng.uniform(2, 60, 400), rng.uniform(-8, 8, 400),
            np.full(400, -0.1)])
        data = np.vstack([ground, cloud])
        dist = lidar_closure_row_distance(
            data, route_world=rw, ego_x=px0, ego_y=py0,
            ego_yaw=0.0, route_s=0.0)
        self.assertIsNotNone(dist)
        self.assertAlmostEqual(float(dist), 19.0, delta=1.2)

    def test_lidar_row_route_consistency(self):
        world = [{'x': float(x), 'y': 2.0, 'yaw': 0.0,
                  'command': 'LANEFOLLOW'} for x in range(0, 101, 5)]
        route = RouteTracker({'routes': {'dense': {'world': world}}})
        ego = SimpleNamespace(x=10.0, y=2.0, yaw=0.0)
        self.assertTrue(lidar_row_route_consistent(route, ego, 20.0))
        # Yaw differs by ~34 deg while lateral error stays small.
        self.assertFalse(lidar_row_route_consistent(
            route, SimpleNamespace(x=10.0, y=2.0, yaw=0.6), 2.0))
        # Lateral error 3.0m exceeds the 2.5m route corridor.
        self.assertFalse(lidar_row_route_consistent(
            route, SimpleNamespace(x=10.0, y=5.0, yaw=0.0), 10.0))
        # Opposite heading across the +-pi wrap is still consistent.
        west = [{'x': float(x), 'y': 2.0, 'yaw': 180.0,
                 'command': 'LANEFOLLOW'} for x in range(100, -1, -5)]
        route_w = RouteTracker({'routes': {'dense': {'world': west}}})
        self.assertTrue(lidar_row_route_consistent(
            route_w, SimpleNamespace(x=80.0, y=2.0, yaw=-math.pi), 10.0))


if __name__ == '__main__':
    unittest.main()
