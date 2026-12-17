"""Unit tests for the low-speed parking assist."""

import math
import unittest

from ivfc_agent.parking_assist import ParkingAssist, ParkingConfig


def _control():
    return {'throttle': 0.7, 'brake': 0.0, 'steer': 0.1,
            'reverse': False, 'hand_brake': False}


def _task(x, y, kind='park_at_destination'):
    return {'type': kind, 'destination': {'x': x, 'y': y, 'z': 0.0}}


class TestParkingAssist(unittest.TestCase):
    def test_disabled_passthrough(self):
        assist = ParkingAssist(ParkingConfig(enabled=False))
        out = assist.apply(_control(), _task(10, 0), (0, 0, 0), 0, 0.0)
        self.assertEqual(out, _control())
        self.assertFalse(assist.last_telemetry.get('active'))

    def test_non_parking_task_passthrough(self):
        assist = ParkingAssist(ParkingConfig(enabled=True))
        out = assist.apply(_control(), {'type': 'navigate_to_destination'},
                           (0, 0, 0), 0, 0.0)
        self.assertEqual(out, _control())

    def test_far_destination_inactive(self):
        assist = ParkingAssist(ParkingConfig(enabled=True, activate_distance=5))
        out = assist.apply(_control(), _task(10, 0), (0, 0, 0), 0, 0.0)
        self.assertEqual(out, _control())
        self.assertFalse(assist.last_telemetry.get('active'))

    def test_approach_accelerates_and_steers_to_goal(self):
        assist = ParkingAssist(ParkingConfig(enabled=True))
        out = assist.apply(_control(), _task(10, 0), (0, 0, 0), 0, 0.0)
        self.assertTrue(assist.last_telemetry.get('active'))
        self.assertEqual(assist.last_telemetry['reason'], 'approach')
        self.assertGreater(out['throttle'], 0.0)
        self.assertEqual(out['brake'], 0.0)
        self.assertAlmostEqual(out['steer'], 0.0, places=3)

    def test_positive_cross_steers_right(self):
        assist = ParkingAssist(ParkingConfig(enabled=True))
        out = assist.apply(_control(), _task(10, 1), (0, 0, 0), 0, 0.0)
        self.assertGreater(out['steer'], 0.0)

    def test_yaw_error_steers(self):
        assist = ParkingAssist(ParkingConfig(enabled=True))
        out = assist.apply(_control(), _task(10, 0), (0, 0, 0), 0.2, 0.0)
        self.assertGreater(out['steer'], 0.0)

    def test_inside_window_brakes(self):
        assist = ParkingAssist(ParkingConfig(enabled=True))
        out = assist.apply(_control(), _task(0.2, 0.1), (0, 0, 0), 0.0, 0.1)
        self.assertEqual(assist.last_telemetry['reason'], 'parked')
        self.assertEqual(out['brake'], 1.0)
        self.assertEqual(out['throttle'], 0.0)

    def test_dynamic_obstacle_without_safety_override_keeps_assist_control(self):
        assist = ParkingAssist(ParkingConfig(enabled=True))
        safety = {'obstacle_kind': 'dynamic', 'obstacle_distance': 3.0,
                  'applied': False}
        out = assist.apply(_control(), _task(10, 0), (0, 0, 0), 0, 0.0, safety)
        # Without a real safety-layer override the assist must keep shaping
        # the low-speed control instead of passing base throttle 0.7 through.
        self.assertTrue(assist.last_telemetry.get('active'))
        self.assertEqual(assist.last_telemetry.get('reason'), 'approach')
        self.assertNotEqual(out, _control())
        self.assertLess(out['throttle'], 0.45)
        self.assertEqual(out['brake'], 0.0)

    def test_dynamic_obstacle_yields_only_when_safety_applied(self):
        assist = ParkingAssist(ParkingConfig(enabled=True))
        assist.apply(_control(), _task(10, 0), (0, 0, 0), 0, 0.0)
        self.assertTrue(assist.last_telemetry.get('active'))
        safety_ctrl = dict(_control())
        safety_ctrl.update({'throttle': 0.0, 'brake': 1.0})
        safety = {'obstacle_kind': 'dynamic', 'obstacle_distance': 3.0,
                  'applied': True}
        out = assist.apply(safety_ctrl, _task(10, 0), (0, 0, 0), 0, 0.0,
                           safety)
        self.assertEqual(out, safety_ctrl)
        self.assertFalse(assist.last_telemetry.get('active'))
        self.assertEqual(assist.last_telemetry.get('reason'), 'yield_dynamic')

    def test_missing_destination_after_active_coasts_not_base_throttle(self):
        assist = ParkingAssist(ParkingConfig(enabled=True))
        base = dict(_control())
        task = _task(20, 0)
        for _ in range(20):
            out = assist.apply(base, task, (10, 0, 0), 0.0, 5.0,
                               route_follow=True)
        self.assertGreater(out['brake'], 0.2)
        # Destination disappears for a step: update telemetry and decay the
        # previous brake instead of dropping base throttle 0.7 in one frame.
        out = assist.apply(base, {'type': 'park_at_destination'},
                           (10, 0, 0), 0.0, 5.0, route_follow=True)
        self.assertFalse(assist.last_telemetry.get('active'))
        self.assertEqual(assist.last_telemetry.get('reason'), 'no_destination')
        self.assertEqual(out['throttle'], 0.0)
        self.assertLess(out['brake'], 1.0)

    def test_route_follow_preserves_steer_and_slows(self):
        assist = ParkingAssist(ParkingConfig(enabled=True))
        base = dict(_control())
        base['steer'] = 0.27
        out = assist.apply(base, _task(20, 0), (10, 0, 0), 0.0, 5.0,
                           route_follow=True)
        self.assertTrue(assist.last_telemetry.get('active'))
        self.assertEqual(assist.last_telemetry.get('reason'), 'route_approach')
        self.assertAlmostEqual(out['steer'], 0.27)
        self.assertEqual(out['throttle'], 0.0)
        self.assertGreater(out['brake'], 0.0)

    def test_route_follow_stops_within_radius(self):
        assist = ParkingAssist(ParkingConfig(enabled=True))
        out = assist.apply(_control(), _task(20, 0), (18.7, 0.05, 0.0),
                           0.0, 0.1, route_follow=True)
        self.assertEqual(assist.last_telemetry.get('reason'), 'parked')
        self.assertEqual(out['brake'], 1.0)
        self.assertEqual(out['throttle'], 0.0)

    def test_route_follow_rejects_loose_radius_outside_bay(self):
        # Official special metrics require the full footprint inside the
        # slot: a 0.6 m offset / 4.8 deg yaw is no longer treated as parked.
        assist = ParkingAssist(ParkingConfig(enabled=True))
        yaw = 0.083  # ~4.76 deg
        x = 0.6 - 1.3936 * math.cos(yaw)
        y = -1.3936 * math.sin(yaw)
        out = assist.apply(_control(), _task(0.0, 0.0), (x, y, yaw),
                           0.0, 0.6, route_follow=True)
        self.assertEqual(assist.last_telemetry.get('reason'), 'route_approach')
        self.assertGreaterEqual(out.get('brake', 0.0), 0.0)

    def test_route_follow_parks_inside_tight_bay_window(self):
        assist = ParkingAssist(ParkingConfig(enabled=True))
        yaw = 0.02
        # Actor centre sits 0.08 m ahead / 0.04 m lateral from the bay centre.
        ax, ay = 0.08, 0.04
        x = ax - 1.3936 * math.cos(yaw)
        y = ay - 1.3936 * math.sin(yaw)
        out = assist.apply(_control(), _task(0.0, 0.0), (x, y, yaw),
                           0.0, 0.0, route_follow=True, dt=0.05)
        self.assertEqual(assist.last_telemetry.get('reason'), 'parked')
        self.assertEqual(out.get('brake'), 1.0)
        self.assertEqual(out.get('throttle'), 0.0)
        self.assertEqual(out['brake'], 1.0)
        self.assertEqual(out['throttle'], 0.0)


if __name__ == '__main__':
    unittest.main()
