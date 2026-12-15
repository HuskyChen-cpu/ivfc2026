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

    def test_s5_lane_assist_tracks_right_offset_and_holds(self):
        detour = ConstructionDetour(DetourConfig(enabled=True))
        # Observed barrier surface near nominal lateral 0 m; latched target
        # should land near the S5 L2 temporary centre +1.2 m.
        pts = _grid(2.5, 8.0, -0.12, 0.12, step=0.08)
        out = detour.apply(
            _control(), pts, 1.5, {'obstacle_kind': 'static'}, 'S5-0004',
            task_id='S5-0004-navigation', right_offset=0.0,
            route_yaw=0.0, ego_yaw=0.0)
        tele = detour.last_telemetry
        self.assertTrue(tele.get('active'))
        self.assertEqual(tele.get('mode'), 's5_lane')
        self.assertGreater(tele.get('target_offset'), 1.15)
        self.assertLess(tele.get('target_offset'), 1.45)
        self.assertGreater(out.get('steer'), 0.0)
        self.assertEqual(out.get('brake'), 0.0)
        # Once near target and aligned, steering should stay near zero.
        out2 = detour.apply(
            _control(), pts, 2.5, {'obstacle_kind': 'static'}, 'S5-0004',
            task_id='S5-0004-navigation', right_offset=tele['target_offset'],
            route_yaw=0.0, ego_yaw=0.0)
        self.assertTrue(detour.last_telemetry.get('active'))
        self.assertLess(abs(out2.get('steer')), 0.12)
        # Stay latched while wall points remain visible ahead (even if lane
        # no longer blocked after the shift), then release after clear_steps.
        for _ in range(5):
            detour.apply(
                _control(), np.zeros((0, 3)), 2.0,
                {'obstacle_kind': 'static'}, 'S5-0004',
                task_id='S5-0004-navigation', right_offset=1.3,
                route_yaw=0.0, ego_yaw=0.0)
            self.assertTrue(detour.last_telemetry.get('active'))
        for _ in range(25):
            detour.apply(
                _control(), np.zeros((0, 3)), 2.0,
                {'obstacle_kind': 'static'}, 'S5-0004',
                task_id='S5-0004-navigation', right_offset=1.3,
                route_yaw=0.0, ego_yaw=0.0)
        self.assertFalse(detour.last_telemetry.get('active'))


if __name__ == '__main__':
    unittest.main()
