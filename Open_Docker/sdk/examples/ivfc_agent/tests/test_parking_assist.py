"""Unit tests for the low-speed parking assist."""

import math
import unittest

from ivfc_agent.parking_assist import ParkingAssist, ParkingConfig


def _control():
    return {'throttle': 0.7, 'brake': 0.0, 'steer': 0.1,
            'reverse': False, 'hand_brake': False}


def _task(x, y, kind='park_at_destination'):
    return {'type': kind, 'destination': {'x': x, 'y': y, 'z': 0.0}}


_GNSS_OFFSET_M = 1.3936


def _bay_pose(along_bay, cross_bay=0.0, yaw_err=0.0):
    """Pose for dest (0, 0), target_yaw 0 with bay-frame errors."""
    yaw = -yaw_err
    ax, ay = -along_bay, -cross_bay
    return (ax - _GNSS_OFFSET_M * math.cos(yaw),
            ay - _GNSS_OFFSET_M * math.sin(yaw),
            yaw)


def _kinematic_step(speed, control, dt=0.05):
    """Simple MKZ-like longitudinal model for unit simulations."""
    throttle = float(control.get('throttle', 0.0) or 0.0)
    brake = float(control.get('brake', 0.0) or 0.0)
    if brake > 0.0:
        accel = -min(4.0, 0.6 + 3.0 * brake)
    elif throttle > 0.17:
        accel = ((0.61 + 3.0 * (throttle - 0.18))
                 - (0.6 + 0.35 * speed))
    else:
        accel = -(0.6 + 0.35 * speed)
    next_speed = max(0.0, speed + accel * dt)
    return next_speed, 0.5 * (speed + next_speed) * dt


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

    def test_route_follow_reverse_aligns_yaw_when_stopped(self):
        # S6-0169 stopped at bay centre with ~10 deg yaw error.  Reverse
        # alignment must turn the wheel correctly instead of freezing.
        assist = ParkingAssist(ParkingConfig(enabled=True))
        yaw = math.radians(10.0)
        ax, ay = 0.06, -0.05
        pose = (ax - _GNSS_OFFSET_M * math.cos(yaw),
                ay - _GNSS_OFFSET_M * math.sin(yaw), yaw)
        out = assist.apply(_control(), _task(0.0, 0.0), pose,
                           0.0, 0.0, route_follow=True, dt=0.05)
        self.assertEqual(assist.last_telemetry.get('reason'), 'reverse_align')
        self.assertTrue(out.get('reverse'))
        self.assertGreater(out.get('throttle', 0.0), 0.0)
        self.assertGreater(out.get('steer', 0.0), 0.2)

    def test_route_follow_reverse_maneuver_converges_into_window(self):
        assist = ParkingAssist(ParkingConfig(enabled=True))
        yaw = math.radians(10.0)
        ax, ay = 0.06, -0.05
        speed = 0.0  # signed around the bay axis: negative = reverse
        dt = 0.05
        reason = ''
        for _ in range(600):
            pose = (ax - _GNSS_OFFSET_M * math.cos(yaw),
                    ay - _GNSS_OFFSET_M * math.sin(yaw), yaw)
            out = assist.apply(_control(), _task(0.0, 0.0), pose,
                               0.0, abs(speed), route_follow=True, dt=dt)
            reason = str(assist.last_telemetry.get('reason') or '')
            if reason == 'parked':
                break
            brake = float(out.get('brake', 0.0) or 0.0)
            throttle = float(out.get('throttle', 0.0) or 0.0)
            if brake > 0.0:
                if abs(speed) > 1e-9:
                    speed = math.copysign(
                        max(0.0, abs(speed) - 2.5 * dt), speed)
            elif throttle > 0.0:
                target = -0.45 if out.get('reverse') else 0.45
                delta = target - speed
                speed += max(-0.8 * dt, min(0.8 * dt, delta))
            else:
                speed *= 0.96
            steer = float(out.get('steer', 0.0) or 0.0)
            yaw += speed / 2.85 * math.tan(steer) * dt
            ax += speed * math.cos(yaw) * dt
            ay += speed * math.sin(yaw) * dt
        self.assertEqual(reason, 'parked')
        self.assertLessEqual(abs(ax), 0.22 + 1e-6)
        self.assertLessEqual(abs(ay), 0.10 + 1e-6)
        self.assertLessEqual(abs(math.degrees(yaw)), 2.5 + 1e-3)

    def test_route_follow_coast_does_not_pin_low_speed_throttle(self):
        assist = ParkingAssist(ParkingConfig(enabled=True))
        task = _task(0.0, 0.0)
        # Warm up a drive frame with the bay 2 m ahead so the low-speed
        # deadband floor would previously force throttle to 0.32.
        out = assist.apply(_control(), task, _bay_pose(2.0), 0.0, 0.0,
                           route_follow=True, route_steer=0.0, dt=0.05)
        self.assertGreater(out['throttle'], 0.2)
        # At 1.2 m/s the desired speed (~0.9 m/s) puts the controller in
        # coast; the deadband floor must not pin throttle at 0.32.
        out = assist.apply(_control(), task, _bay_pose(2.0), 0.0, 1.2,
                           route_follow=True, route_steer=0.0, dt=0.05)
        self.assertEqual(out['brake'], 0.0)
        self.assertLess(out['throttle'], 0.2)
        for _ in range(20):
            out = assist.apply(_control(), task, _bay_pose(2.0), 0.0, 1.2,
                               route_follow=True, route_steer=0.0, dt=0.05)
        self.assertLess(out['throttle'], 0.01)

    def test_route_follow_high_speed_close_approach_stops_in_window(self):
        assist = ParkingAssist(ParkingConfig(enabled=True))
        task = _task(0.0, 0.0)
        along, speed = 1.5, 1.2
        dt = 0.05
        parked = False
        trace = []
        for _ in range(400):
            out = assist.apply(_control(), task, _bay_pose(along), 0.0,
                               speed, route_follow=True, route_steer=0.0,
                               dt=dt)
            reason = assist.last_telemetry.get('reason')
            trace.append((along, out))
            if reason == 'parked':
                parked = True
                self.assertEqual(out['throttle'], 0.0)
                self.assertEqual(out['brake'], 1.0)
            speed, travelled = _kinematic_step(speed, out, dt)
            along -= travelled
            if parked and speed <= 1e-4:
                break
        self.assertTrue(parked)
        self.assertLessEqual(abs(along), 0.22)
        for sample_along, sample_out in trace:
            if sample_along < -0.05:
                self.assertEqual(sample_out['throttle'], 0.0)
                self.assertGreater(sample_out['brake'], 0.0)

    def test_route_follow_close_approach_with_yaw_error_stops_centered(self):
        # Even when yaw error keeps the car from parking, it must stop at
        # the bay centre rather than driving past it and circling away.
        assist = ParkingAssist(ParkingConfig(enabled=True))
        task = _task(0.0, 0.0)
        speed = 1.2
        dt = 0.05
        yaw = -math.radians(6.8)
        ax, ay = -1.5, 0.0
        min_along = 1.5
        out = None
        for _ in range(300):
            pose = (ax - _GNSS_OFFSET_M * math.cos(yaw),
                    ay - _GNSS_OFFSET_M * math.sin(yaw), yaw)
            out = assist.apply(_control(), task, pose, 0.0, abs(speed),
                               route_follow=True, route_steer=0.0, dt=dt)
            along = -ax
            min_along = min(min_along, along)
            brake = float(out.get('brake', 0.0) or 0.0)
            throttle = float(out.get('throttle', 0.0) or 0.0)
            if brake > 0.0:
                if abs(speed) > 1e-9:
                    speed = math.copysign(
                        max(0.0, abs(speed) - 2.5 * dt), speed)
            elif throttle > 0.0:
                target = -0.45 if out.get('reverse') else 0.45
                speed += max(-0.8 * dt, min(0.8 * dt, target - speed))
            else:
                speed *= 0.96
            steer = float(out.get('steer', 0.0) or 0.0)
            yaw += speed / 2.85 * math.tan(steer) * dt
            ax += speed * math.cos(yaw) * dt
            ay += speed * math.sin(yaw) * dt
        self.assertGreaterEqual(min_along, -0.08)
        self.assertLessEqual(abs(-ax), 0.22)
        self.assertLess(abs(speed), 0.02)
        self.assertEqual(out['throttle'], 0.0)
        self.assertGreater(out['brake'], 0.0)

    def test_route_follow_overshoot_brakes_instead_of_driving_away(self):
        assist = ParkingAssist(ParkingConfig(enabled=True))
        task = _task(0.0, 0.0)
        out = assist.apply(_control(), task, _bay_pose(-0.6), 0.0, 0.6,
                           route_follow=True, route_steer=0.3, dt=0.05)
        self.assertEqual(assist.last_telemetry.get('reason'),
                         'route_approach')
        self.assertEqual(out['throttle'], 0.0)
        self.assertGreater(out['brake'], 0.0)
        self.assertEqual(out['steer'], 0.0)
        for _ in range(20):
            out = assist.apply(_control(), task, _bay_pose(-0.6), 0.0,
                               0.6, route_follow=True, route_steer=0.3,
                               dt=0.05)
        self.assertEqual(out['throttle'], 0.0)
        self.assertGreater(out['brake'], 0.2)

    def test_route_follow_keeps_route_steer_until_terminal_window(self):
        assist = ParkingAssist(ParkingConfig(enabled=True))
        task = _task(0.0, 0.0)
        # ~1.55 m from the bay centre: still follow the rebuilt route.
        out = assist.apply(_control(), task, _bay_pose(1.5, 0.4), 0.0, 0.5,
                           route_follow=True, route_steer=0.33, dt=0.05)
        self.assertAlmostEqual(out['steer'], 0.33)
        # ~0.58 m out: terminal direct bay-centre alignment takes over.
        out = assist.apply(_control(), task, _bay_pose(0.5, 0.3), 0.0, 0.2,
                           route_follow=True, route_steer=0.33, dt=0.05)
        self.assertNotAlmostEqual(out['steer'], 0.33)

    def test_route_follow_tight_window_full_stop_contract(self):
        assist = ParkingAssist(ParkingConfig(enabled=True))
        pose = _bay_pose(0.20, 0.09, yaw_err=math.radians(2.2))
        out = assist.apply(_control(), _task(0.0, 0.0), pose, 0.0, 0.15,
                           route_follow=True, route_steer=0.0, dt=0.05)
        self.assertEqual(assist.last_telemetry.get('reason'), 'parked')
        self.assertEqual(out, {'throttle': 0.0, 'brake': 1.0, 'steer': 0.0,
                               'reverse': False, 'hand_brake': False})


if __name__ == '__main__':
    unittest.main()
