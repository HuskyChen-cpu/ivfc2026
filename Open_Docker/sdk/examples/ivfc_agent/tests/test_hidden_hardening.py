# -*- coding: utf-8 -*-
"""Offline regression tests for hidden-evaluation hardening paths.

Covers S6 face-visible gap centering and lane-hold origin retention,
S5-AUTO perception lane-shift fallback, S4 hard safety precedence, and
nonzero-heading parking route origin override.
"""
import math
import os
import sys
import unittest
from types import SimpleNamespace

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_EXAMPLES = os.path.dirname(os.path.dirname(_HERE))
if _EXAMPLES not in sys.path:
    sys.path.insert(0, _EXAMPLES)

from ivfc_agent.detour import ConstructionDetour, DetourConfig  # noqa: E402
from ivfc_agent.route import RouteTracker  # noqa: E402
from ivfc_agent.runtime import DrivingAgent  # noqa: E402


def _straight_route(length=50.0, step=1.0, with_gps=False):
    world = [{'x': float(x), 'y': 0.0, 'z': 0.0, 'yaw': 0.0,
              'command': 'LANEFOLLOW'}
             for x in np.arange(0.0, length + 1e-6, step)]
    data = {'world': world}
    if with_gps:
        data['gps'] = [{'lon': x / 111000.0, 'lat': 0.0, 'z': 0.0,
                        'command': 'LANEFOLLOW'}
                       for x in range(0, int(length) + 1)]
    return RouteTracker({'routes': {'dense': data}})


def _lidar_from_world(world_pts, ego_x, ego_y, yaw=0.0):
    """Inverse of runtime's _lidar_to_world with its 1.3936 m shift."""
    pts = np.asarray(world_pts, dtype=float)
    c, s = math.cos(yaw), math.sin(yaw)
    ox, oy = ego_x + 1.3936 * c, ego_y + 1.3936 * s
    dx, dy = pts[:, 0] - ox, pts[:, 1] - oy
    lx = c * dx + s * dy
    ly = -s * dx + c * dy
    return np.column_stack((lx, ly, pts[:, 2]))


def _car_points(s_vals, l0=-1.6, l1=-0.5, z=1.0):
    s_vals = np.asarray(s_vals, dtype=float)
    lat = np.linspace(l0, l1, s_vals.size)
    return np.column_stack((s_vals, lat, np.full(s_vals.size, z)))


def _ground_points(s0, s1, n=60):
    s_vals = np.linspace(s0, s1, n)
    lat = np.linspace(-2.0, 2.0, n)
    return np.column_stack((s_vals, lat, np.zeros(n)))


def _rear_face_cluster(start, length=2.6):
    return np.concatenate((np.full(10, start),
                           np.linspace(start + 0.5, start + length, 10)))


def _detect_auto_bay(route_len, ego_x, world_points):
    agent = object.__new__(DrivingAgent)
    agent.route = _straight_route(route_len)
    agent._auto_parking_debug = None
    ego = SimpleNamespace(x=ego_x, y=0.0, yaw=0.0, route_s=ego_x)
    lidar = _lidar_from_world(world_points, ego_x, 0.0)
    dest = DrivingAgent._detect_s6_auto_bay(agent, ego, lidar)
    return dest, agent._auto_parking_debug


def _grid(x0, x1, y0, y1, z=-0.8, step=0.35):
    xs = np.arange(x0, x1 + 1e-6, step)
    ys = np.arange(y0, y1 + 1e-6, step)
    xx, yy = np.meshgrid(xs, ys)
    zz = np.full_like(xx, z)
    return np.stack([xx.ravel(), yy.ravel(), zz.ravel()], axis=1)


def _control():
    return {'throttle': 0.0, 'brake': 1.0, 'steer': 0.27,
            'reverse': False, 'hand_brake': False}


class TestS6FaceGapAndLaneHold(unittest.TestCase):
    def test_passed_front_face_and_ahead_rear_face_center_p1(self):
        s_front = np.concatenate((np.linspace(61.9, 65.2, 12),
                                  np.full(12, 65.735)))
        s_rear = np.concatenate((np.full(8, 80.05),
                                 np.linspace(80.5, 82.6, 10)))
        front_a = DrivingAgent._s6_cluster_face_s(
            s_front, float(s_front.min()), float(s_front.max()), high=True)
        rear_b = DrivingAgent._s6_cluster_face_s(
            s_rear, float(s_rear.min()), float(s_rear.max()), high=False)
        self.assertAlmostEqual(front_a, 65.735, delta=0.15)
        self.assertAlmostEqual(rear_b, 80.05, places=2)
        center = DrivingAgent._s6_gap_center_s(
            {'face_s': front_a}, {'face_s': rear_b})
        self.assertAlmostEqual(center, 73.638, delta=0.08)

        # Full auto-bay selection with ego between the passed and ahead cars.
        world = np.vstack((_car_points(s_front),
                           _car_points(s_rear, l0=-1.5, l1=-0.4),
                           _ground_points(52.0, 95.0)))
        dest, debug = _detect_auto_bay(50.0, 70.0, world)
        self.assertIsNotNone(dest)
        self.assertEqual(debug.get('reason'), 'ok')
        self.assertAlmostEqual(debug['target_s'], 73.638, delta=0.08)

    def test_wrong_face_visibility_direction_never_selects_gap(self):
        # Both cars ahead: both expose rear faces (face_high False), so the
        # earlier cluster cannot act as the passed boundary `a`.
        world_ahead = np.vstack((
            _car_points(_rear_face_cluster(48.05)),
            _car_points(_rear_face_cluster(62.05)),
            _ground_points(21.0, 90.0)))
        dest, debug = _detect_auto_bay(20.0, 40.0, world_ahead)
        self.assertIsNone(dest)
        self.assertEqual(debug.get('reason'), 'no_gap')
        self.assertEqual(len(debug.get('clusters', [])), 2)
        a_face = debug['clusters'][0][3]
        b_face = debug['clusters'][1][3]
        center = DrivingAgent._s6_gap_center_s(
            {'face_s': a_face}, {'face_s': b_face})
        # Gap geometry alone would pass the remaining checks.
        self.assertGreater(center, 40.0 + 3.0)

        # Both cars passed: both expose front faces (face_high True), so the
        # later cluster cannot act as the ahead boundary `b`.
        world_passed = np.vstack((
            _car_points(_rear_face_cluster(40.05)),
            _car_points(_rear_face_cluster(58.05)),
            _ground_points(21.0, 90.0)))
        dest2, debug2 = _detect_auto_bay(20.0, 70.0, world_passed)
        self.assertIsNone(dest2)
        self.assertEqual(debug2.get('reason'), 'no_gap')
        self.assertEqual(len(debug2.get('clusters', [])), 2)

    def test_lane_hold_origin_survives_explicit_destination(self):
        agent = object.__new__(DrivingAgent)
        agent._auto_parking_dest = {'id': 'AUTO'}
        agent._auto_parking_debug = {'valid': True}
        agent._s6_search_origin = (1.0, 2.0)
        agent._s6_search_yaw = 0.0
        agent._s6_search_stop_along = 50.0
        task = {'type': 'park_at_destination',
                'destination': {'id': 'P1', 'x': 4.0, 'y': 5.0}}
        out = DrivingAgent._auto_s6_parking_task(
            agent, task, None, None, {}, None)
        self.assertIs(out, task)
        self.assertEqual(out['destination']['id'], 'P1')
        self.assertIsNone(agent._auto_parking_dest)
        self.assertIsNone(agent._auto_parking_debug)
        self.assertEqual(agent._s6_search_origin, (1.0, 2.0))
        self.assertEqual(agent._s6_search_yaw, 0.0)
        self.assertEqual(agent._s6_search_stop_along, 50.0)
        # Later search ticks keep tracking from the preserved origin.
        ego = SimpleNamespace(x=10.0, y=2.0, yaw=0.0, speed=1.0)
        ctl = agent._s6_search_control(ego, {})
        self.assertEqual(agent._s6_search_origin, (1.0, 2.0))
        self.assertEqual(agent._s6_search_yaw, 0.0)
        self.assertAlmostEqual(ctl['steer'], 0.0, places=3)


class TestS5AutoPerceptionFallback(unittest.TestCase):
    def test_wall_shift_ramp_hold_and_40m_clear(self):
        detour = ConstructionDetour(DetourConfig(enabled=False))
        wall = _grid(8.0, 30.0, -1.0, -0.4)
        base = _control()
        common = dict(episode_id='ep-hs5', task_id='S5-AUTO',
                      route_yaw=0.0, ego_yaw=0.0)
        safety = {'obstacle_kind': 'static'}

        detour.apply(base, wall, 1.5, safety, right_offset=0.0,
                     route_s=10.0, **common)
        tele = detour.last_telemetry
        self.assertTrue(tele.get('active'))
        self.assertEqual(tele.get('mode'), 's5_lane')
        self.assertTrue(tele.get('perception_obstacle'))
        self.assertEqual(tele.get('target_offset'), 0.0)

        # Ramp completes over 12 m from first detection.
        detour.apply(base, wall, 1.5, safety, right_offset=0.0,
                     route_s=16.0, **common)
        half_target = detour.last_telemetry['target_offset']
        self.assertGreater(half_target, 0.2)
        detour.apply(base, wall, 1.5, safety, right_offset=0.0,
                     route_s=22.0, **common)
        target = detour.last_telemetry['target_offset']
        self.assertAlmostEqual(half_target, 0.5 * target, delta=0.05)
        # Wall is on the nominal left (-y): free side is right (+offset).
        self.assertGreater(target, 0.5)

        # Ego has moved right by target; wall coordinates shift left by target.
        wall_shifted = wall.copy()
        wall_shifted[:, 1] -= target
        detour.apply(base, wall_shifted, 1.5, safety, right_offset=target,
                     route_s=30.0, **common)
        tele = detour.last_telemetry
        self.assertTrue(tele.get('active'))
        self.assertAlmostEqual(tele.get('target_offset'), target, delta=0.03)
        self.assertFalse(tele.get('path_blocked'))

        # Wall gone -> smooth return over 40 m of route progress.
        empty = np.zeros((0, 3))
        detour.apply(base, empty, 1.5, safety, right_offset=target,
                     route_s=40.0, **common)
        self.assertTrue(detour.last_telemetry.get('active'))
        self.assertAlmostEqual(
            detour.last_telemetry.get('target_offset'), target, delta=0.03)
        detour.apply(base, empty, 1.5, safety, right_offset=target,
                     route_s=60.0, **common)
        self.assertTrue(detour.last_telemetry.get('active'))
        self.assertAlmostEqual(
            detour.last_telemetry.get('target_offset'), 0.5 * target,
            delta=0.05)
        detour.apply(base, empty, 1.5, safety, right_offset=target,
                     route_s=79.0, **common)
        self.assertTrue(detour.last_telemetry.get('active'))
        self.assertGreater(detour.last_telemetry['target_offset'], 0.0)
        self.assertLess(detour.last_telemetry['target_offset'], 0.05 * target)
        detour.apply(base, empty, 1.5, safety, right_offset=target,
                     route_s=80.0, **common)
        tele = detour.last_telemetry
        self.assertFalse(tele.get('active'))
        self.assertEqual(tele.get('reason'), 's5_work_zone_clear')
        self.assertEqual(tele.get('target_offset'), 0.0)

    def test_free_side_follows_wall_lateral_side(self):
        base = _control()
        for y0, y1, sign in ((-1.0, -0.4, 1.0), (0.4, 1.0, -1.0)):
            detour = ConstructionDetour(DetourConfig(enabled=False))
            wall = _grid(8.0, 30.0, y0, y1)
            common = dict(episode_id='ep-side', task_id='S5-AUTO',
                          route_yaw=0.0, ego_yaw=0.0,
                          right_offset=0.0,
                          safety={'obstacle_kind': 'static'})
            detour.apply(base, wall, 1.5, route_s=10.0, **common)
            detour.apply(base, wall, 1.5, route_s=22.0, **common)
            tele = detour.last_telemetry
            self.assertTrue(tele.get('active'))
            self.assertEqual(tele.get('mode'), 's5_lane')
            self.assertGreater(sign * tele.get('target_offset'), 0.5)

    def test_no_obstacle_does_not_activate(self):
        detour = ConstructionDetour(DetourConfig(enabled=False))
        out = detour.apply(
            _control(), np.zeros((0, 3)), 1.5,
            {'obstacle_kind': 'static'}, 'ep-hs5-clear',
            task_id='S5-AUTO', right_offset=0.0, route_yaw=0.0,
            ego_yaw=0.0, route_s=10.0)
        tele = detour.last_telemetry
        self.assertFalse(tele.get('active'))
        self.assertEqual(tele.get('reason'), 'lane_clear')
        self.assertFalse(tele.get('perception_obstacle'))
        self.assertEqual(out.get('brake'), 1.0)


class TestS4HardSafetyAndRouteOrigin(unittest.TestCase):
    def test_s4_hard_safety_requires_applied_hard_reason(self):
        for reason in ('ttc_brake', 'aeb_brake', 'emergency_brake'):
            self.assertTrue(DrivingAgent._s4_hard_safety_active(
                {'safety_layer': {'applied': True, 'reason': reason}}))
            self.assertFalse(DrivingAgent._s4_hard_safety_active(
                {'safety_layer': {'applied': False, 'reason': reason}}))
        self.assertFalse(DrivingAgent._s4_hard_safety_active(
            {'safety_layer': {'applied': True, 'reason': 'front_corridor'}}))
        self.assertFalse(DrivingAgent._s4_hard_safety_active({}))
        self.assertFalse(DrivingAgent._s4_hard_safety_active({'safety_layer': None}))

    def test_origin_yaw_override_rebuilds_along_live_heading(self):
        route = _straight_route(40.0, with_gps=True)
        yaw = math.radians(90.0)
        extended = route.extended_to_parking_point(
            55.0, 25.0, 0.0, 55.0, 2.0,
            stop_margin_m=0.4, straight_overshoot_m=2.0,
            gps_offset_m=1.3936, step_m=0.5,
            origin_xy=(55.0, 2.0), origin_yaw=yaw)
        self.assertIsNotNone(extended)
        self.assertAlmostEqual(float(extended.world[0][0]), 55.0, places=2)
        self.assertAlmostEqual(float(extended.world[0][1]), 2.0, places=2)
        # Route follows origin_yaw (north) instead of stale +x route heading.
        self.assertTrue(np.allclose(extended.world[:, 0], 55.0, atol=1e-6))
        self.assertAlmostEqual(float(extended.world[-1][1]),
                               25.0 + 2.0 - 1.3936, places=2)
        self.assertAlmostEqual(float(extended.world_yaw[-1]), yaw, places=3)
        self.assertEqual(len(extended.gps), len(extended.world))


if __name__ == '__main__':
    unittest.main()
