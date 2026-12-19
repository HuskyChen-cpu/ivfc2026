# -*- coding: utf-8 -*-
"""Unit tests for the generic S5 work-zone detector (anonymized task_id)."""

import math
import os
import sys
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_EXAMPLES = os.path.dirname(os.path.dirname(_HERE))
if _EXAMPLES not in sys.path:
    sys.path.insert(0, _EXAMPLES)

from ivfc_agent.detour import (  # noqa: E402
    ConstructionDetour,
    DetourConfig,
    detect_narrow_aisle,
    detect_s5_work_zone,
)


def _control():
    return {
        'throttle': 0.0,
        'brake': 0.0,
        'steer': 0.0,
        'reverse': False,
        'hand_brake': False,
    }


def _scene_cloud(inner, outer, x0=10.0, length=15.0, cone_step=7.0):
    """Synthetic LiDAR cloud in route coordinates: wall + outer cones + gates."""
    pts = []
    for x in np.arange(x0, x0 + length + 1e-6, 0.35):
        for dy in (-0.08, 0.0, 0.08):
            for z in (0.2, 0.5, 0.8):
                pts.append([x, inner + dy, z])
    for cx in np.arange(x0, x0 + length + 1e-6, cone_step):
        for dx in (-0.06, 0.0, 0.06):
            for dy in (-0.06, 0.0, 0.06):
                for z in (0.15, 0.4):
                    pts.append([cx + dx, outer + dy, z])
    for y in np.linspace(outer, inner, 12):
        pts.append([x0, y, 0.4])
        pts.append([x0 + length, y, 0.4])
    return np.asarray(pts, dtype=np.float32)


def _cloud_at(ego_s, right, work_start, work_end, inner, outer,
              cone_step=7.0):
    """Place the physical work zone relative to ego progress and lateral offset."""
    pts = _scene_cloud(inner, outer, work_start, work_end - work_start,
                       cone_step=cone_step)
    pts = pts.copy()
    pts[:, 0] -= ego_s
    pts[:, 1] -= right
    return pts.astype(np.float32)


def _route_to_ego(pts, right, route_yaw, ego_yaw):
    """Inverse of the detector's route-frame rotation convention."""
    pts = np.asarray(pts, dtype=np.float32).copy()
    dyaw = ego_yaw - route_yaw
    cy, sy = math.cos(dyaw), math.sin(dyaw)
    rx = pts[:, 0].astype(np.float64)
    lat = pts[:, 1].astype(np.float64) - (right + 1.3936 * sy)
    x = rx * cy + lat * sy
    y = -rx * sy + lat * cy
    pts[:, 0] = x.astype(np.float32)
    pts[:, 1] = y.astype(np.float32)
    return pts


class TestS5WorkZoneDetect(unittest.TestCase):
    def test_right_shift_final_like(self):
        # FINAL-0009-like: direction +1, offset 2.0.
        pts = _scene_cloud(inner=0.5, outer=-2.85)
        det = detect_s5_work_zone(pts, 0.0, 0.0, 0.0)
        self.assertIsNotNone(det)
        self.assertEqual(det['direction'], 1.0)
        self.assertAlmostEqual(det['offset'], 2.0, delta=0.1)
        self.assertAlmostEqual(det['target'], 2.0, delta=0.1)
        self.assertGreater(det['target'], 0.0)
        self.assertAlmostEqual(det['inner'], 0.5, delta=0.1)
        self.assertAlmostEqual(det['outer'], -2.85, delta=0.1)
        self.assertGreater(det['wall_count'], 20)
        self.assertGreater(det['outer_count'], 2)
        self.assertGreater(det['near_x'], 8.0)
        self.assertLess(det['near_x'], 11.0)
        self.assertGreater(det['far_x'], 23.0)
        self.assertLess(det['far_x'], 26.5)

    def test_left_shift_final_like(self):
        # FINAL-0010-like: direction -1, offset 2.8.
        pts = _scene_cloud(inner=-1.3, outer=2.85)
        det = detect_s5_work_zone(pts, 0.0, 0.0, 0.0)
        self.assertIsNotNone(det)
        self.assertEqual(det['direction'], -1.0)
        self.assertAlmostEqual(det['offset'], 2.8, delta=0.1)
        self.assertAlmostEqual(det['target'], -2.8, delta=0.1)
        self.assertLess(det['target'], 0.0)
        self.assertAlmostEqual(det['inner'], -1.3, delta=0.1)
        self.assertAlmostEqual(det['outer'], 2.85, delta=0.1)
        # apply() activates on persistent evidence and keeps the left sign.
        detour = ConstructionDetour(DetourConfig(enabled=False))
        for s_val in (10.0, 12.0, 30.0):
            detour.apply(
                _control(), pts, 2.0, {'obstacle_kind': 'static'},
                'ep-left', task_id='S5-FINAL', right_offset=0.0,
                route_yaw=0.0, ego_yaw=0.0, route_s=s_val)
        tele = detour.last_telemetry
        self.assertTrue(tele.get('active'))
        self.assertEqual(tele.get('mode'), 's5_lane')
        self.assertAlmostEqual(tele.get('target_offset'), -2.86, delta=0.1)
        self.assertLess(tele.get('target_offset'), 0.0)

    def test_small_and_large_offsets(self):
        cases = (
            (-0.7, -2.85, 1.0, 0.8, 0.8),
            (-2.0, 2.85, -1.0, 3.5, -3.5),
            (2.0, -2.85, 1.0, 3.5, 3.5),
            (0.7, 2.85, -1.0, 0.8, -0.8),
        )
        for inner, outer, direction, offset, target in cases:
            det = detect_s5_work_zone(
                _scene_cloud(inner, outer), 0.0, 0.0, 0.0)
            self.assertIsNotNone(det, (inner, outer))
            self.assertEqual(det['direction'], direction, (inner, outer))
            self.assertAlmostEqual(det['offset'], offset, delta=0.1)
            self.assertAlmostEqual(det['target'], target, delta=0.1)

    def test_yaw_and_ego_lateral_offset_conversion(self):
        route_pts = _scene_cloud(inner=-1.3, outer=2.85)
        right = 1.1
        route_yaw = 0.25
        ego_yaw = 0.38
        ego_pts = _route_to_ego(route_pts, right, route_yaw, ego_yaw)
        det = detect_s5_work_zone(ego_pts, right, route_yaw, ego_yaw)
        self.assertIsNotNone(det)
        self.assertAlmostEqual(det['target'], -2.8, delta=0.12)

    def test_raw_ground_plane_and_negative_cases(self):
        self.assertIsNone(detect_s5_work_zone(None, 0.0, 0.0, 0.0))
        self.assertIsNone(detect_s5_work_zone(
            np.zeros((0, 3), dtype=np.float32), 0.0, 0.0, 0.0))
        # Raw flat ground-only road sheet.
        xs = np.arange(2.0, 35.0, 0.4)
        ys = np.arange(-5.0, 5.0 + 1e-6, 0.4)
        xx, yy = np.meshgrid(xs, ys)
        ground = np.stack(
            (xx.ravel(), yy.ravel(), np.zeros(xx.size)), axis=1
        ).astype(np.float32)
        self.assertIsNone(detect_s5_work_zone(ground, 0.0, 0.0, 0.0))

        # Single lead vehicle ~4.5 m long (wide cluster and narrow variant).
        car = []
        for x in np.arange(8.0, 12.5 + 1e-6, 0.3):
            for y in np.arange(-1.5, 1.5 + 1e-6, 0.3):
                car.append([x, y, 0.6])
        self.assertIsNone(detect_s5_work_zone(
            np.asarray(car, dtype=np.float32), 0.0, 0.0, 0.0))
        narrow = []
        for x in np.arange(8.0, 12.5 + 1e-6, 0.3):
            for y in np.linspace(-0.9, 0.9, 7):
                narrow.append([x, y, 0.7])
        self.assertIsNone(detect_s5_work_zone(
            np.asarray(narrow, dtype=np.float32), 0.0, 0.0, 0.0))

        # Roadside building/pole outside the corridor.
        bld = []
        for x in np.arange(5.0, 40.0, 0.4):
            for y in (4.6, 4.8, 5.0):
                for z in (0.5, 1.5, 3.0):
                    bld.append([x, y, z])
        for y in (3.8, 3.9):
            for x in (10.0, 15.0, 20.0):
                bld.append([x, y, 0.6])
        self.assertIsNone(detect_s5_work_zone(
            np.asarray(bld, dtype=np.float32), 0.0, 0.0, 0.0))

        # Sparse random noise.
        for seed, count in ((0, 80), (1, 120)):
            rng = np.random.default_rng(seed)
            noise = np.column_stack((
                rng.uniform(2.0, 40.0, count),
                rng.uniform(-5.0, 5.0, count),
                rng.uniform(0.1, 1.2, count),
            )).astype(np.float32)
            self.assertIsNone(detect_s5_work_zone(noise, 0.0, 0.0, 0.0))

    def test_raised_sidewalk_and_tall_canopy_are_not_a_work_zone(self):
        pts = []
        for x in np.arange(2.0, 40.0, 1.0):
            for y in np.arange(-5.0, 5.01, 1.0):
                pts.append([x, y, 0.0])
        # Raised sidewalk slab (~0.47 m) along one side mimics a long wall.
        for x in np.arange(2.0, 30.0, 0.8):
            for y in np.arange(-5.0, -1.0 + 1e-6, 0.4):
                pts.append([x, y, 0.47])
        # Tall sparse canopy/tree points on the opposite side mimic cones.
        for x in (30.0, 34.0, 38.0):
            for y in (2.7, 2.9, 3.1):
                pts.append([x, y, 5.0])
        det = detect_s5_work_zone(
            np.asarray(pts, dtype=np.float32), 0.0, 0.0, 0.0)
        self.assertIsNone(det)

    def test_car_plus_roadside_fence_is_not_a_work_zone(self):
        # Regression: an S8 lead car stopped ~5 m ahead next to a roadside
        # fence must not be mistaken for the S5 barrier wall + outer cones.
        pts = []
        for x in np.arange(4.5, 9.5 + 1e-6, 0.3):
            for y in np.linspace(-0.95, 0.95, 9):
                for z in (0.5, 0.9):
                    pts.append([x, y, z])
        for x in np.arange(2.0, 35.0 + 1e-6, 0.15):
            for y in (2.75, 2.85, 2.95):
                for z in (0.4, 0.7, 1.0):
                    pts.append([x, y, z])
        self.assertIsNone(detect_s5_work_zone(
            np.asarray(pts, dtype=np.float32), 0.0, 0.0, 0.0))

    def test_fence_plus_real_workzone_picks_workzone(self):
        # Dense continuous roadside fence on the right must not shadow the
        # sparser real barrier (left) and outer cone row (right).
        pts = []
        for x in np.arange(2.0, 25.0 + 1e-6, 0.15):
            for y in np.linspace(1.45, 1.8, 3):
                for z in (0.4, 0.7, 1.0):
                    pts.append([x, y, z])
        pts = np.vstack([pts, _scene_cloud(-1.3, 2.85, x0=8.0,
                                           length=18.0, cone_step=8.0)])
        det = detect_s5_work_zone(
            np.asarray(pts, dtype=np.float32), 0.0, 0.0, 0.0)
        self.assertIsNotNone(det)
        self.assertEqual(det['direction'], -1.0)
        self.assertAlmostEqual(det['target'], -2.8, delta=0.1)

    def test_fence_without_outer_cone_row_is_rejected(self):
        pts = []
        for x in np.arange(2.0, 25.0 + 1e-6, 0.15):
            for y in np.linspace(1.45, 1.8, 3):
                for z in (0.4, 0.7, 1.0):
                    pts.append([x, y, z])
        # A lone compact object on the opposite side is not a cone row.
        for x in np.linspace(10.0, 12.0, 6):
            for y in (-2.9, -2.8):
                pts.append([x, y, 0.5])
        self.assertIsNone(detect_s5_work_zone(
            np.asarray(pts, dtype=np.float32), 0.0, 0.0, 0.0))

    def test_final_workzone_overrides_misclassified_dynamic_aeb(self):
        detour = ConstructionDetour(DetourConfig(enabled=False))
        pts = _scene_cloud(inner=-1.3, outer=2.85)
        common = dict(
            episode_id='ep-aeb', task_id='S5-FINAL',
            right_offset=0.0, route_yaw=0.0, ego_yaw=0.0, route_s=10.0)
        base = _control()
        base['brake'] = 1.0
        safety = {'obstacle_kind': 'dynamic', 'applied': True,
                  'reason': 'aeb_brake'}
        # Inactive probe must leave the safety brake untouched.
        out = detour.apply(base, np.zeros((0, 3), dtype=np.float32),
                           2.0, safety, **common)
        self.assertEqual(out['brake'], 1.0)
        self.assertEqual(out['throttle'], 0.0)
        # Two detections latch the work-zone and override the false AEB.
        detour.apply(base, pts, 2.0, safety, **common)
        out = detour.apply(base, pts, 2.0, safety, **common)
        self.assertTrue(detour.last_telemetry.get('active'))
        self.assertAlmostEqual(detour._s5_percep_target, -2.86, delta=0.05)
        self.assertGreater(out['throttle'], 0.0)
        self.assertEqual(out['brake'], 0.0)

    def test_narrow_aisle_between_parked_rows(self):
        rng = np.random.default_rng(19)
        pts = []
        # Two parked rows: right at +0.56, left at -3.56, compact half-width
        # 0.75 leaves a centred 2.6 m aisle at lateral -1.5.
        for side in (0.56, -3.56):
            for x in np.arange(8.0, 34.0, 0.6):
                for y in np.linspace(side - 0.75, side + 0.75, 8):
                    for z in (0.5, 0.8, 1.1):
                        pts.append([x, y, z])
        ground = []
        for x in np.arange(2.0, 36.0, 0.5):
            for y in np.arange(-4.8, 2.5, 0.5):
                ground.append([x, y, 0.0])
        cloud = np.asarray(pts + ground, dtype=np.float32)
        det = detect_narrow_aisle(cloud, 0.0, 0.0, 0.0)
        self.assertIsNotNone(det)
        self.assertAlmostEqual(det['target'], -1.5, delta=0.2)
        self.assertGreater(det['width'], 2.0)
        self.assertLess(det['width'], 3.4)

    def test_close_obstacle_blocks_s5_activation(self):
        detour = ConstructionDetour(DetourConfig(enabled=False))
        pts = _scene_cloud(inner=-1.3, outer=2.85)
        common = dict(
            episode_id='ep-close', task_id='S5-FINAL',
            right_offset=0.0, route_yaw=0.0, ego_yaw=0.0, route_s=10.0)
        safety = {'obstacle_kind': 'dynamic', 'applied': False,
                  'obstacle_distance': 1.0}
        for _ in range(4):
            detour.apply(_control(), pts, 1.0, safety, **common)
        self.assertFalse(detour.last_telemetry.get('active'))
        safety['obstacle_distance'] = 14.0
        detour.apply(_control(), pts, 2.0, safety, **common)
        detour.apply(_control(), pts, 2.0, safety, **common)
        self.assertTrue(detour.last_telemetry.get('active'))

    def test_raw_cloud_with_ground_plane_still_detects(self):
        scene = _scene_cloud(inner=0.5, outer=-2.85)
        xs = np.arange(2.0, 35.0, 0.5)
        ys = np.arange(-5.0, 5.0 + 1e-6, 0.5)
        xx, yy = np.meshgrid(xs, ys)
        ground = np.stack(
            (xx.ravel(), yy.ravel(), np.zeros(xx.size)), axis=1
        ).astype(np.float32)
        raw = np.vstack([ground, scene]).astype(np.float32)
        det = detect_s5_work_zone(raw, 0.0, 0.0, 0.0)
        self.assertIsNotNone(det)
        self.assertAlmostEqual(det['target'], 2.0, delta=0.1)

    def test_multi_frame_persistence_filters_single_frame(self):
        detour = ConstructionDetour(DetourConfig(enabled=False))
        wall = _scene_cloud(inner=0.5, outer=-2.85, x0=10.0, length=15.0)
        common = dict(
            episode_id='ep-persist', task_id='S5-FINAL',
            right_offset=0.0, route_yaw=0.0, ego_yaw=0.0,
            route_s=5.0)
        safety = {'obstacle_kind': 'static'}
        base = _control()

        # One frame alone is not enough.
        out = detour.apply(base, wall, 2.0, safety, **common)
        self.assertFalse(detour.last_telemetry.get('active'))
        self.assertEqual(detour.last_telemetry.get('reason'), 'lane_clear')
        self.assertEqual(out, base)
        # A clear frame resets persistence.
        detour.apply(base, np.zeros((0, 3), dtype=np.float32),
                     2.0, safety, **common)
        self.assertFalse(detour.last_telemetry.get('active'))
        detour.apply(base, wall, 2.0, safety, **common)
        self.assertFalse(detour.last_telemetry.get('active'))
        # Second consecutive detection activates and starts at zero ramp.
        detour.apply(base, wall, 2.0, safety, **common)
        tele = detour.last_telemetry
        self.assertTrue(tele.get('active'))
        self.assertEqual(tele.get('mode'), 's5_lane')
        self.assertEqual(tele.get('reason'), 'construction_detour')
        self.assertTrue(tele.get('perception_obstacle'))
        self.assertAlmostEqual(tele.get('target_offset'), 0.0, delta=0.05)
        self.assertGreater(detour._s5_percep_target, 1.8)

    def test_apply_negative_clouds_stay_inactive(self):
        detour = ConstructionDetour(DetourConfig(enabled=False))
        safety = {'obstacle_kind': 'static'}
        base = _control()
        car = []
        for x in np.arange(8.0, 12.5 + 1e-6, 0.3):
            for y in np.arange(-1.5, 1.5 + 1e-6, 0.3):
                car.append([x, y, 0.6])
        car = np.asarray(car, dtype=np.float32)
        rng = np.random.default_rng(7)
        noise = np.column_stack((
            rng.uniform(2.0, 40.0, 100),
            rng.uniform(-5.0, 5.0, 100),
            rng.uniform(0.1, 1.2, 100),
        )).astype(np.float32)
        for name, pts in (('car', car), ('noise', noise)):
            for i in range(3):
                out = detour.apply(
                    base, pts, 2.0, safety, 'ep-neg-' + name,
                    task_id='S5-FINAL', right_offset=0.0,
                    route_yaw=0.0, ego_yaw=0.0, route_s=5.0 + i)
                self.assertFalse(
                    detour.last_telemetry.get('active'), name)
                self.assertEqual(
                    detour.last_telemetry.get('reason'), 'lane_clear', name)
                self.assertEqual(out, base, name)

    def test_ramp_hold_and_return_trajectory(self):
        work_start = 35.0
        work_end = 65.0
        inner = 0.5
        outer = -2.85
        target = 2.0
        detour = ConstructionDetour(DetourConfig(enabled=False))
        safety = {'obstacle_kind': 'static'}
        base = _control()

        def step(s_val, right, pts):
            detour.apply(
                dict(base), pts, 2.0, safety, 'ep-traj',
                task_id='S5-FINAL', right_offset=right,
                route_yaw=0.0, ego_yaw=0.0, route_s=s_val)
            return detour.last_telemetry

        def wall_at(s_val, right=0.0):
            return _cloud_at(
                s_val, right, work_start, work_end, inner, outer)

        empty = np.zeros((0, 3), dtype=np.float32)

        # Persistence: first valid frame does not activate.
        tele = step(5.0, 0.0, wall_at(5.0))
        self.assertFalse(tele.get('active'))
        tele = step(6.0, 0.0, wall_at(6.0))
        self.assertTrue(tele.get('active'))
        self.assertAlmostEqual(tele.get('target_offset'), 0.0, delta=0.05)
        self.assertIsNotNone(detour._s5_work_start_s)
        self.assertAlmostEqual(detour._s5_work_start_s, work_start, delta=1.0)

        # Ramp progresses during approach and reaches the temp center before
        # the work zone starts.
        tele = step(15.0, 0.0, wall_at(15.0))
        self.assertTrue(tele.get('active'))
        self.assertGreater(tele.get('target_offset'), 0.3)
        self.assertLess(tele.get('target_offset'), target - 0.2)
        tele = step(30.0, 0.0, wall_at(30.0))
        self.assertAlmostEqual(tele.get('target_offset'), target, delta=0.2)
        tele = step(34.0, 0.0, wall_at(34.0))
        self.assertAlmostEqual(tele.get('target_offset'), target, delta=0.2)

        # Hold the shifted lane through the wall and until its visible end.
        for s_val in (40.0, 45.0, 50.0, 55.0):
            tele = step(s_val, target, wall_at(s_val, target))
            self.assertTrue(tele.get('active'))
            self.assertAlmostEqual(
                tele.get('target_offset'), target, delta=0.2)
        self.assertIsNotNone(detour._s5_work_end_s)
        self.assertAlmostEqual(detour._s5_work_end_s, work_end, delta=1.5)

        # No wall ahead: target holds through work_end, then returns over
        # ~10-12 m and finishes with a single done episode.
        tele = step(60.0, target, wall_at(60.0, target))
        self.assertTrue(tele.get('active'))
        self.assertAlmostEqual(tele.get('target_offset'), target, delta=0.2)
        tele = step(65.0, target, empty)
        self.assertTrue(tele.get('active'))
        self.assertAlmostEqual(tele.get('target_offset'), target, delta=0.2)
        tele = step(66.0, target, empty)
        self.assertEqual(tele.get('active'), True)
        self.assertGreater(tele.get('target_offset'), target * 0.9)
        tele = step(71.0, target, empty)
        self.assertTrue(tele.get('active'))
        self.assertAlmostEqual(
            tele.get('target_offset'), target * 0.5, delta=0.30)
        tele = step(75.0, target, empty)
        self.assertTrue(tele.get('active'))
        self.assertLess(abs(tele.get('target_offset')), 0.9)
        tele = step(78.0, target, empty)
        self.assertFalse(tele.get('active'))
        self.assertEqual(tele.get('reason'), 's5_work_zone_clear')
        self.assertEqual(tele.get('target_offset'), 0.0)
        self.assertTrue(detour._s5_done)


if __name__ == '__main__':
    unittest.main()
