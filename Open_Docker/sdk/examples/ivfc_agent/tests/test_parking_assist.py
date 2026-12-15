"""Unit tests for the low-speed parking assist."""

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

    def test_dynamic_obstacle_yields(self):
        assist = ParkingAssist(ParkingConfig(enabled=True))
        safety = {'obstacle_kind': 'dynamic', 'obstacle_distance': 3.0}
        out = assist.apply(_control(), _task(10, 0), (0, 0, 0), 0, 0.0, safety)
        self.assertEqual(out, _control())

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


if __name__ == '__main__':
    unittest.main()
