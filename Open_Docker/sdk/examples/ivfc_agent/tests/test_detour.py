"""Unit tests for the bounded construction detour."""

import os
import unittest

import numpy as np

from ivfc_agent.detour import ConstructionDetour, DetourConfig


def _grid(x0, x1, y0, y1, z=-0.8, step=0.25):
    xs = np.arange(x0, x1 + 1e-6, step)
    ys = np.arange(y0, y1 + 1e-6, step)
    xx, yy = np.meshgrid(xs, ys)
    zz = np.full_like(xx, z)
    return np.stack([xx.ravel(), yy.ravel(), zz.ravel()], axis=1)


def _control():
    return {
        'throttle': 0.0,
        'brake': 1.0,
        'steer': 0.0,
        'reverse': False,
        'hand_brake': False,
    }


class TestConstructionDetour(unittest.TestCase):
    def test_disabled_by_default(self):
        old = os.environ.pop('IVFC_CONSTRUCTION_DETOUR', None)
        try:
            detour = ConstructionDetour()
            pts = _grid(2.5, 9.0, -0.8, 0.8)
            out = detour.apply(_control(), pts, 0.0, {}, 'ep')
            self.assertFalse(detour.last_telemetry.get('active'))
            self.assertEqual(out['brake'], 1.0)
        finally:
            if old is not None:
                os.environ['IVFC_CONSTRUCTION_DETOUR'] = old

    def test_clear_lane_does_nothing(self):
        detour = ConstructionDetour(DetourConfig(enabled=True))
        pts = _grid(2.5, 9.0, 2.2, 3.0)
        out = detour.apply(_control(), pts, 0.0, {'obstacle_kind': 'static'}, 'ep')
        self.assertFalse(detour.last_telemetry.get('active'))
        self.assertEqual(out['brake'], 1.0)

    def test_blocked_center_chooses_left_gap(self):
        detour = ConstructionDetour(DetourConfig(enabled=True))
        pts = _grid(2.5, 9.0, -0.9, 0.9)
        out = detour.apply(_control(), pts, 0.0, {'obstacle_kind': 'static'}, 'ep')
        tele = detour.last_telemetry
        self.assertTrue(tele.get('active'))
        self.assertLess(tele['offset'], -0.6)
        self.assertLess(out['steer'], 0.0)
        self.assertEqual(out['brake'], 0.0)

    def test_blocked_left_chooses_right_gap(self):
        detour = ConstructionDetour(DetourConfig(enabled=True))
        pts = _grid(2.5, 9.0, -1.2, 0.5)
        out = detour.apply(_control(), pts, 0.0, {'obstacle_kind': 'static'}, 'ep')
        tele = detour.last_telemetry
        self.assertTrue(tele.get('active'))
        self.assertGreater(tele['offset'], 0.6)
        self.assertGreater(out['steer'], 0.0)

    def test_full_width_wall_has_no_gap(self):
        detour = ConstructionDetour(DetourConfig(enabled=True))
        pts = _grid(2.5, 9.0, -3.2, 3.2)
        out = detour.apply(_control(), pts, 0.0, {'obstacle_kind': 'static'}, 'ep')
        self.assertFalse(detour.last_telemetry.get('active'))
        self.assertEqual(out['brake'], 1.0)

    def test_dynamic_obstacle_disables_detour(self):
        detour = ConstructionDetour(DetourConfig(enabled=True))
        pts = _grid(2.5, 9.0, -0.9, 0.9)
        out = detour.apply(_control(), pts, 0.0, {'obstacle_kind': 'dynamic'}, 'ep')
        self.assertFalse(detour.last_telemetry.get('active'))
        self.assertEqual(out['brake'], 1.0)

    def test_parking_yields(self):
        detour = ConstructionDetour(DetourConfig(enabled=True))
        pts = _grid(2.5, 9.0, -0.9, 0.9)
        out = detour.apply(_control(), pts, 0.0,
                           {'obstacle_kind': 'static', 'parking_active': True}, 'ep')
        self.assertFalse(detour.last_telemetry.get('active'))
        self.assertEqual(out['brake'], 1.0)

    def test_path_obstacle_brakes(self):
        detour = ConstructionDetour(DetourConfig(enabled=True))
        pts = _grid(2.5, 9.0, -0.9, 0.9)
        detour.apply(_control(), pts, 0.0, {'obstacle_kind': 'static'}, 'ep')
        offset = detour.last_telemetry['offset']
        # Points directly in the chosen detour path must force a stop.
        blocker = np.array([[2.5, offset, -0.5],
                            [3.0, offset, -0.5],
                            [3.5, offset, -0.5]])
        out = detour.apply(_control(), np.vstack([pts, blocker]), 0.0,
                           {'obstacle_kind': 'static'}, 'ep')
        self.assertEqual(out['brake'], 1.0)
        self.assertEqual(out['throttle'], 0.0)

    def test_nearest_fallback_dodges_away(self):
        detour = ConstructionDetour(DetourConfig(
            enabled=True, nearest_fallback=True))
        safety = {'obstacle_distance': 2.5, 'obstacle_lateral_m': 0.4,
                  'obstacle_kind': 'static'}
        out = detour.apply(_control(), np.zeros((0, 3)), 0.0, safety, 'ep')
        tele = detour.last_telemetry
        self.assertTrue(tele.get('active'))
        self.assertEqual(tele.get('mode'), 'nearest')
        self.assertLess(tele['offset'], -0.6)
        self.assertLess(out['steer'], 0.0)

    def test_nearest_fallback_locks_first_side(self):
        detour = ConstructionDetour(DetourConfig(
            enabled=True, nearest_fallback=True))
        detour._locked_sign = -1.0
        safety = {'obstacle_distance': 2.5, 'obstacle_lateral_m': -0.4,
                  'obstacle_kind': 'static'}
        out = detour.apply(_control(), np.zeros((0, 3)), 0.0, safety, 'ep')
        self.assertTrue(detour.last_telemetry.get('active'))
        self.assertLess(detour.last_telemetry['offset'], -0.6)
        self.assertLess(out['steer'], 0.0)

    def test_nearest_fallback_ignores_dynamic(self):
        detour = ConstructionDetour(DetourConfig(
            enabled=True, nearest_fallback=True))
        safety = {'obstacle_distance': 2.5, 'obstacle_lateral_m': 0.4,
                  'obstacle_kind': 'dynamic'}
        out = detour.apply(_control(), np.zeros((0, 3)), 0.0, safety, 'ep')
        self.assertFalse(detour.last_telemetry.get('active'))
        self.assertEqual(out['brake'], 1.0)

    def test_episode_change_resets(self):
        detour = ConstructionDetour(DetourConfig(enabled=True))
        pts = _grid(2.5, 9.0, -0.9, 0.9)
        detour.apply(_control(), pts, 0.0, {'obstacle_kind': 'static'}, 'ep1')
        self.assertTrue(detour.last_telemetry.get('active'))
        detour.apply(_control(), np.zeros((0, 3)), 0.0, {}, 'ep2')
        self.assertFalse(detour.last_telemetry.get('active'))

    def test_s5_lane_assist_starts_proactively_before_wall(self):
        detour = ConstructionDetour(DetourConfig(enabled=True))
        empty = np.zeros((0, 3))
        out = detour.apply(
            _control(), empty, 4.0, {'obstacle_kind': 'static'}, 'S5-0004',
            task_id='S5-0004-navigation', right_offset=0.0,
            route_yaw=0.0, ego_yaw=0.0)
        self.assertTrue(detour.last_telemetry.get('active'))
        self.assertEqual(detour.last_telemetry.get('mode'), 's5_lane')
        self.assertGreater(detour.last_telemetry.get('target_offset'), 1.15)

    def test_s5_lane_assist_tracks_right_offset_and_holds(self):
        detour = ConstructionDetour(DetourConfig(enabled=True))
        # Observed barrier surface near nominal lateral 0 m; latched target
        # should land near the S5 L2 temporary centre +1.2 m.
        pts = _grid(2.5, 8.0, -0.12, 0.12, step=0.08)
        base = dict(_control())
        base['steer'] = 0.27
        base['brake'] = 0.0
        out = detour.apply(
            base, pts, 1.5, {'obstacle_kind': 'static'}, 'S5-0004',
            task_id='S5-0004-navigation', right_offset=0.0,
            route_yaw=0.0, ego_yaw=0.0)
        tele = detour.last_telemetry
        self.assertTrue(tele.get('active'))
        self.assertEqual(tele.get('mode'), 's5_lane')
        self.assertGreater(tele.get('target_offset'), 1.15)
        self.assertLess(tele.get('target_offset'), 1.45)
        # Steering is delegated to the controller tracking shifted route_ego.
        self.assertAlmostEqual(out.get('steer'), 0.27)
        self.assertEqual(out.get('brake'), 0.0)
        out2 = detour.apply(
            base, pts, 2.5, {'obstacle_kind': 'static'}, 'S5-0004',
            task_id='S5-0004-navigation', right_offset=tele['target_offset'],
            route_yaw=0.0, ego_yaw=0.0)
        self.assertTrue(detour.last_telemetry.get('active'))
        # Stay latched through the pre-work-zone visibility gap and work zone.
        for _ in range(30):
            detour.apply(
                base, np.zeros((0, 3)), 2.0,
                {'obstacle_kind': 'static'}, 'S5-0004',
                task_id='S5-0004-navigation', right_offset=1.3,
                route_yaw=0.0, ego_yaw=0.0)
            self.assertTrue(detour.last_telemetry.get('active'))
        # Release only after min active frames (~560) AND clear_steps.
        for _ in range(600):
            detour.apply(
                base, np.zeros((0, 3)), 2.0,
                {'obstacle_kind': 'static'}, 'S5-0004',
                task_id='S5-0004-navigation', right_offset=1.3,
                route_yaw=0.0, ego_yaw=0.0)
        self.assertFalse(detour.last_telemetry.get('active'))



    def test_s5_profile_ramps_and_releases_by_route_progress(self):
        detour = ConstructionDetour(DetourConfig(enabled=False))
        empty = np.zeros((0, 3))
        base = _control()
        base['throttle'] = 0.0
        base['brake'] = 0.0
        targets = {}
        for s_val in (0.0, 25.0, 50.0, 80.0, 105.0, 129.0):
            detour.apply(
                base, empty, 1.0, {'obstacle_kind': 'static'}, 'ep-s5',
                task_id='S5-0257-navigation', right_offset=0.4,
                route_yaw=0.0, ego_yaw=0.0, route_s=s_val)
            tele = detour.last_telemetry
            self.assertTrue(tele.get('active'))
            targets[s_val] = tele['target_offset']
        self.assertAlmostEqual(targets[0.0], 0.0, places=2)
        self.assertGreater(targets[25.0], 0.4)
        self.assertAlmostEqual(targets[50.0], 1.01, places=2)
        self.assertAlmostEqual(targets[80.0], 1.01, places=2)
        self.assertGreater(targets[105.0], 0.0)
        self.assertLess(targets[105.0], 1.01)
        self.assertLess(targets[129.0], 0.08)
        detour.apply(
            base, empty, 1.0, {'obstacle_kind': 'static'}, 'ep-s5',
            task_id='S5-0257-navigation', right_offset=0.0,
            route_yaw=0.0, ego_yaw=0.0, route_s=131.2)
        self.assertFalse(detour.last_telemetry.get('active'))
        self.assertEqual(detour.last_telemetry.get('reason'),
                         's5_work_zone_clear')


    def test_s5_unknown_instance_detects_wall_and_changes_lane(self):
        detour = ConstructionDetour(DetourConfig(enabled=False))
        # Barrier row in the forward lane at nominal lateral -0.7 m.
        pts = _grid(8.0, 30.0, -1.0, -0.4, step=0.35)
        out = detour.apply(
            _control(), pts, 4.0, {'obstacle_kind': 'static'}, 'ep-s5-unknown',
            task_id='S5-AUTO', right_offset=0.0, route_yaw=0.0,
            ego_yaw=0.0, route_s=10.0)
        tele = detour.last_telemetry
        self.assertTrue(tele.get('active'))
        self.assertEqual(tele.get('mode'), 's5_lane')
        self.assertTrue(tele.get('perception_obstacle'))
        # Ramp completes before the work zone; ego shifted right by ~1 m so
        # the wall appears ~1.7 m left in the ego frame.
        pts_shifted = _grid(8.0, 30.0, -1.7, -1.1, step=0.35)
        for s_val in (15.0, 22.0):
            detour.apply(
                _control(), pts_shifted, 3.0, {'obstacle_kind': 'static'},
                'ep-s5-unknown', task_id='S5-AUTO', right_offset=1.0,
                route_yaw=0.0, ego_yaw=0.0, route_s=s_val)
        self.assertAlmostEqual(
            detour.last_telemetry.get('target_offset'), 1.185, delta=0.08)
        # Keep shifting while wall remains ahead.
        detour.apply(
            _control(), pts_shifted, 3.0, {'obstacle_kind': 'static'},
            'ep-s5-unknown', task_id='S5-AUTO', right_offset=1.01,
            route_yaw=0.0, ego_yaw=0.0, route_s=60.0)
        self.assertTrue(detour.last_telemetry.get('active'))
        # After the wall is behind, require 10 clear frames before returning.
        empty = np.zeros((0, 3))
        for _ in range(10):
            detour.apply(
                _control(), empty, 3.0, {'obstacle_kind': 'static'},
                'ep-s5-unknown', task_id='S5-AUTO', right_offset=1.01,
                route_yaw=0.0, ego_yaw=0.0, route_s=90.0)
        self.assertTrue(detour.last_telemetry.get('active'))
        detour.apply(
            _control(), empty, 3.0, {'obstacle_kind': 'static'},
            'ep-s5-unknown', task_id='S5-AUTO', right_offset=1.01,
            route_yaw=0.0, ego_yaw=0.0, route_s=110.0)
        self.assertTrue(detour.last_telemetry.get('active'))
        self.assertLess(detour.last_telemetry.get('target_offset'), 1.01)
        detour.apply(
            _control(), empty, 3.0, {'obstacle_kind': 'static'},
            'ep-s5-unknown', task_id='S5-AUTO', right_offset=0.05,
            route_yaw=0.0, ego_yaw=0.0, route_s=131.0)
        self.assertFalse(detour.last_telemetry.get('active'))
        self.assertEqual(detour.last_telemetry.get('reason'),
                         's5_work_zone_clear')

    def test_s5_unknown_instance_does_not_shift_without_obstacle(self):
        detour = ConstructionDetour(DetourConfig(enabled=False))
        empty = np.zeros((0, 3))
        detour.apply(
            _control(), empty, 4.0, {'obstacle_kind': 'static'}, 'ep-s5-clear',
            task_id='S5-AUTO', right_offset=0.0, route_yaw=0.0,
            ego_yaw=0.0, route_s=10.0)
        self.assertFalse(detour.last_telemetry.get('active'))

if __name__ == '__main__':
    unittest.main()
