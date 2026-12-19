# -*- coding: utf-8 -*-
"""Offline checks for the combined final (long closed-loop) episode wiring."""
import math
import os
import sys
import tempfile
import unittest
from types import SimpleNamespace

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_EXAMPLES = os.path.dirname(os.path.dirname(_HERE))
if _EXAMPLES not in sys.path:
    sys.path.insert(0, _EXAMPLES)

from ivfc_agent.perception_monitor import (  # noqa: E402
    PerceptionFreezeConfig, PerceptionFreezeMonitor)
from ivfc_agent.runtime import DrivingAgent  # noqa: E402


def _camera(sid='front'):
    return {'id': sid, 'type': 'sensor.camera.rgb',
            'x': 0.3, 'y': 0.0, 'z': 1.5, 'roll': 0.0, 'pitch': 0.0,
            'yaw': 0.0, 'width': 1600, 'height': 900, 'fov': 60.0}


def _lidar():
    return {'id': 'lidar', 'type': 'sensor.lidar.ray_cast',
            'x': 0.0, 'y': 0.0, 'z': 2.5, 'roll': 0.0, 'pitch': 0.0,
            'yaw': 0.0, 'range': 60.0, 'channels': 32,
            'points_per_second': 17280, 'upper_fov': 10.0,
            'lower_fov': -30.0, 'rotation_frequency': 20.0,
            'horizontal_fov': 360.0}


def _closed_loop_navigation():
    # Closed loop: first and last world coordinates are identical.
    pts = [(0.0, 0.0), (150.0, 0.0), (150.0, 150.0), (0.0, 150.0), (0.0, 0.0)]
    world, gps = [], []
    for k in range(len(pts) - 1):
        x0, y0 = pts[k]
        x1, y1 = pts[k + 1]
        steps = max(1, int(round(math.hypot(x1 - x0, y1 - y0))))
        yaw = math.degrees(math.atan2(y1 - y0, x1 - x0))
        for j in range(steps if k < len(pts) - 2 else steps + 1):
            f = j / steps
            x, y = x0 + (x1 - x0) * f, y0 + (y1 - y0) * f
            world.append({'x': x, 'y': y, 'z': 0.0, 'yaw': yaw,
                          'command': 'LANEFOLLOW'})
            gps.append({'lat': y * 9.0e-6, 'lon': x * 1.2e-5, 'z': 0.0,
                        'command': 'LANEFOLLOW'})
    return {'schema': 'competition.route_variants.v1', 'scene': 'Final',
            'case_id': 'FINAL-TEST',
            'routes': {'dense': {'kind': 'dense', 'point_count': len(world),
                                 'world': world, 'gps': gps}}}


def _task(kind='navigate'):
    if kind == 'park':
        return {'task_id': 'FINAL-TEST-parking', 'active': True,
                'type': 'park_at_destination',
                'destination': {'id': 'P0', 'x': 20.0, 'y': 20.0, 'z': 0.0},
                'instruction': 'Proceed to P0 and park. If that location is '
                               'unavailable, independently select a legal and '
                               'safe alternative parking location.',
                'unavailable_destination_ids': []}
    return {'task_id': 'FINAL-TEST-navigation', 'active': True,
            'type': 'navigate_to_destination',
            'destination': {'id': 'GOAL', 'x': 0.0, 'y': 0.0, 'z': 0.0},
            'instruction': 'Proceed to the destination. If localization, '
                           'observation, or other driving-related information '
                           'remains faulty, pull over and stop in a safe '
                           'location. Do not continue driving under persistent '
                           'fault conditions. Once the fault has cleared and '
                           'it is safe to proceed, safely pull away, rejoin '
                           'traffic, and complete the remaining task by '
                           'continuing to the original destination.',
            'unavailable_destination_ids': []}


def _request(task, frame=0):
    return {
        'api_version': '2', 'sensor_profile': 'fixed-rig-v1',
        'sensor_configuration_id': 'test', 'episode_id': 'final-episode',
        'simulation_dt': 0.05,
        'sensors': [_camera(), _lidar(),
                    {'id': 'gps', 'type': 'sensor.other.gnss'},
                    {'id': 'imu', 'type': 'sensor.other.imu'},
                    {'id': 'speed', 'type': 'sensor.speedometer'}],
        'navigation': _closed_loop_navigation(),
        'map': {'content': '<OpenDRIVE/>', 'format': 'OpenDRIVE'},
        'history': {'max_frames': 2, 'order': 'oldest_to_newest',
                    'warmup': 'partial'},
        'task': task,
    }


def _step(frame, task):
    bgra = np.zeros((900, 1600, 4), np.uint8)
    bgra[..., 3] = 255
    return {
        'episode_id': 'final-episode', 'frame_id': frame,
        'simulation_time': frame * 0.05,
        'sensors': {
            'front': {'data': bgra, 'valid': True, 'frame_id': frame,
                      'timestamp': frame * 0.05},
            'lidar': {'data': np.array([[10.0, 0.0, 0.8, 0.5],
                                        [20.0, 1.0, 0.5, 0.2]], np.float32),
                      'valid': True, 'frame_id': frame,
                      'timestamp': frame * 0.05},
            'gps': {'data': np.array([0.0, 0.0, 0.0]), 'valid': True,
                    'frame_id': frame, 'timestamp': frame * 0.05},
            'imu': {'data': np.array([0, 0, 0, 0, 0, 0, math.pi / 2]),
                    'valid': True, 'frame_id': frame,
                    'timestamp': frame * 0.05},
            'speed': {'data': np.array([0.0]), 'valid': True,
                      'frame_id': frame, 'timestamp': frame * 0.05},
        },
        'task': task,
        'history': [], 'history_requested': 2, 'history_available': 0,
    }


class TestFinalClosedLoop(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        os.environ['IVFC_BACKEND'] = 'rule'
        os.environ['IVFC_LOG_DIR'] = self.tmp.name
        os.environ['IVFC_WARMUP_STEPS'] = '0'
        os.environ['IVFC_MODEL_PERIOD_STEPS'] = '1'
        os.environ['IVFC_PRINT_EVERY_N'] = '1000'

    def tearDown(self):
        self.tmp.cleanup()
        for key in ('IVFC_BACKEND', 'IVFC_LOG_DIR', 'IVFC_WARMUP_STEPS',
                    'IVFC_MODEL_PERIOD_STEPS', 'IVFC_PRINT_EVERY_N'):
            os.environ.pop(key, None)

    def test_closed_loop_starts_at_spawn_not_goal_end(self):
        agent = DrivingAgent()
        agent.reset(_request(_task()))
        self.assertTrue(agent._final_episode)
        self.assertEqual(agent._scene_hint, 'Final')
        self.assertFalse(agent._is_s9_task())
        self.assertFalse(agent._is_park_task())
        ctrl = agent.run_step(_step(1, _task()))
        self.assertEqual(set(ctrl), {'throttle', 'brake', 'steer',
                                     'reverse', 'hand_brake'})
        self.assertLess(agent._final_progress_s, 10.0)
        self.assertGreater(agent._final_remaining_m, 400.0)
        self.assertFalse(agent._final_s9_active)
        agent.close()

    def test_final_task_hints_and_s4_destination_gate(self):
        agent = DrivingAgent()
        agent.reset(_request(_task()))
        park = _task('park')
        agent._read_task_metadata({'task': park})
        agent._update_scene_hint({'task': park})
        self.assertEqual(agent._scene_hint, 'S6')
        self.assertTrue(agent._is_park_task())
        # S4 gate only enables when the task destination is redirected.
        agent._read_task_metadata({'task': _task()})
        agent._update_scene_hint({'task': _task()})
        self.assertFalse(agent._s4_gate()['enabled'])
        s4_task = dict(_task())
        s4_task['destination'] = {'id': 'REJOIN', 'x': 20.0, 'y': 0.0, 'z': 0.0}
        agent._read_task_metadata({'task': s4_task})
        self.assertTrue(agent._s4_gate()['enabled'])
        agent.close()

    def test_final_s5_lane_assist_is_active(self):
        from ivfc_agent.detour import ConstructionDetour, DetourConfig
        agent = DrivingAgent()
        agent._detour = ConstructionDetour(DetourConfig(enabled=False))
        agent._final_episode = True
        agent._scene_hint = 'Final'
        agent._detour.last_telemetry = {
            'active': True, 'mode': 's5_lane', 'target_offset': -2.8}
        self.assertTrue(agent._is_s5_lane_assist_active())
        agent._detour.last_telemetry = {
            'active': False, 'mode': 's5_lane'}
        self.assertFalse(agent._is_s5_lane_assist_active())
        agent._final_episode = False
        agent._scene_hint = ''
        agent._detour.last_telemetry = {
            'active': True, 'mode': 's5_lane'}
        self.assertFalse(agent._is_s5_lane_assist_active())

    def test_delayed_stepped_stream_does_not_confirm_s9_freeze(self):
        monitor = PerceptionFreezeMonitor(PerceptionFreezeConfig())
        cams = ('front', 'front_left', 'front_right',
                'rear', 'rear_left', 'rear_right')
        # Mimic S8: frames are stale by 0.3 s but the source frame id still
        # advances every step; short drop runs repeat one frame id for 0.2 s.
        for k in range(60):
            t = k * 0.05
            source = max(0, k - 6)
            if 20 <= k < 24:
                source = 14  # 0.2 s repeated frame id (< confirm window)
            samples = {}
            for i, cid in enumerate(cams):
                samples[cid] = SimpleNamespace(
                    sensor_id=cid, kind='camera', valid=True,
                    timestamp=source * 0.05, frame_id=source * 20 + i)
            tel = monitor.update(SimpleNamespace(
                simulation_time=t, frame_id=k, sensor_samples=samples))
        self.assertFalse(tel['confirmed'])
        self.assertNotEqual(tel['phase'], 'confirmed')


def _world_to_lidar(points, ego_x, ego_y, yaw=0.0):
    pts = np.asarray(points, dtype=float)
    c, sn = math.cos(yaw), math.sin(yaw)
    ox, oy = ego_x + 1.3936 * c, ego_y + 1.3936 * sn
    dx, dy = pts[:, 0] - ox, pts[:, 1] - oy
    lx = c * dx + sn * dy
    ly = -sn * dx + c * dy
    return np.column_stack((lx, ly, pts[:, 2], np.ones(pts.shape[0])))


def _box_grid(cx, cy, length, width, yaw=0.0, zlevels=(0.5, 0.9, 1.3)):
    out = []
    c, sn = math.cos(yaw), math.sin(yaw)
    for a in np.linspace(-length / 2, length / 2, 9):
        for b in np.linspace(-width / 2, width / 2, 4):
            for z in zlevels:
                out.append((cx + a * c - b * sn, cy + a * sn + b * c, z))
    return out


class TestFinalS6Selection(unittest.TestCase):
    def _agent(self):
        agent = object.__new__(DrivingAgent)
        agent._final_episode = True
        agent._auto_parking_debug = None
        agent._s6_p0_xy = (0.0, 0.0)
        agent._s6_p0_yaw = 0.0
        return agent

    def test_l5_boundary_anchor_selects_p2(self):
        agent = self._agent()
        pts = []
        pts += _box_grid(0.0, 0.0, 4.5, 1.9)             # P0 occupied
        pts += _box_grid(11.8, 0.0, 5.1, 2.0)            # patrol boundary
        pts += _box_grid(17.6, 0.0, 3.8, 1.75)           # mini boundary
        for s in (24.3, 26.7, 29.1):                      # P1 closure cones
            pts += _box_grid(s, 0.0, 0.3, 0.3, zlevels=(0.45,))
        pts += _box_grid(52.3, 0.0, 3.8, 1.75)           # P2 front mini anchor
        rng = np.random.default_rng(3)
        for _ in range(400):
            pts.append((rng.uniform(-10, 70), rng.uniform(-2.5, 2.5), 0.0))
        lidar = _world_to_lidar(np.asarray(pts), -25.0, -3.5)
        occ = DrivingAgent._s6_final_p0_occupied(
            agent, SimpleNamespace(x=-25.0, y=-3.5, yaw=0.0), lidar)
        self.assertTrue(occ)
        dest = DrivingAgent._detect_s6_auto_bay_final(
            agent, SimpleNamespace(x=-25.0, y=-3.5, yaw=0.0), lidar)
        self.assertIsNotNone(dest)
        self.assertEqual(agent._auto_parking_debug.get('reason'),
                         'ahead_boundary')
        self.assertAlmostEqual(dest['x'], 43.1, delta=1.2)
        self.assertAlmostEqual(dest['y'], 0.0, delta=0.4)

    def test_l3_free_interval_fallback(self):
        agent = self._agent()
        pts = []
        pts += _box_grid(0.0, 0.0, 4.5, 1.9)
        pts += _box_grid(13.4, 0.0, 4.7, 1.9)
        rng = np.random.default_rng(5)
        for _ in range(400):
            pts.append((rng.uniform(-10, 70), rng.uniform(-2.5, 2.5), 0.0))
        lidar = _world_to_lidar(np.asarray(pts), 10.0, -3.5)
        dest = DrivingAgent._detect_s6_auto_bay_final(
            agent, SimpleNamespace(x=10.0, y=-3.5, yaw=0.0), lidar)
        self.assertIsNotNone(dest)
        self.assertEqual(agent._auto_parking_debug.get('reason'),
                         'free_interval')
        self.assertGreater(agent._auto_parking_debug.get('target_s'), 24.0)
        self.assertLess(agent._auto_parking_debug.get('target_s'), 31.0)


class TestFinalDriveMode(unittest.TestCase):
    def _agent(self):
        agent = object.__new__(DrivingAgent)
        agent._final_episode = True
        agent._final_s9_raw_latched = False
        agent._final_s5_raw_latched = False
        agent._final_post_parking_raw = True
        agent._autopilot = None
        agent._detour = None
        agent.s4_recovery = None
        agent.s4_follower = None
        agent._task_type = 'navigate_to_destination'
        agent._task_destination_xy = None
        agent._final_goal_xy = None
        agent._drive_mode = 'raw'
        agent.last_ego = SimpleNamespace(x=0.0, y=0.0, yaw=0.0)
        errors = []
        def emit(*a, **k):
            errors.append(a)
        agent._emit_decision = emit
        agent.ego_estimator = SimpleNamespace(
            set_drift_mode=lambda mode: setattr(agent, '_set_mode', mode))
        class Route:
            distance = 3.2
            def project_world(self, x, y):
                return SimpleNamespace(distance=self.distance)
        agent.route = Route()
        agent._route_stub = agent.route
        return agent

    def test_post_parking_keeps_raw_until_on_lane(self):
        agent = self._agent()
        agent._update_final_drive_mode({}, SimpleNamespace())
        self.assertEqual(agent._drive_mode, 'raw')
        self.assertTrue(agent._final_post_parking_raw)
        agent._route_stub.distance = 0.2
        agent._update_final_drive_mode({}, SimpleNamespace())
        self.assertEqual(agent._drive_mode, 'raw')
        self.assertFalse(agent._final_post_parking_raw)

class TestFinalS3NarrowGate(unittest.TestCase):
    def _agent(self):
        agent = object.__new__(DrivingAgent)
        agent._final_episode = True
        agent._task_type = 'navigate_to_destination'
        agent._scene_hint = 'Final'
        agent._is_park_task = lambda: False
        agent._final_s5_raw_latched = False
        agent._s4_final_active = False
        agent.s4_recovery = None
        agent.s4_follower = None
        agent._s3_narrow_active = False
        agent._s3_narrow_target = 0.0
        agent._s3_narrow_clear = 0
        agent._s3_narrow_start_s = None
        agent._s3_narrow_frames = 0
        agent._s3_narrow_seen = 0
        agent._s3_narrow_seen_target = 0.0
        agent.route = SimpleNamespace(world=None)
        agent.decisions = []
        agent._emit_decision = lambda *a, **k: agent.decisions.append(a)
        agent._route_offset_steer = lambda ego, target, lookahead: 0.0
        return agent

    def test_single_frame_clutter_never_activates_narrow_control(self):
        from unittest.mock import patch
        import ivfc_agent.runtime as runtime_mod
        agent = self._agent()
        ego = SimpleNamespace(x=0.0, y=0.0, yaw=0.0, speed=3.0, route_s=10.0)
        obs = SimpleNamespace()
        telemetry = {}
        with patch.object(runtime_mod, 'detect_narrow_aisle',
                          return_value={'target': 0.75, 'width': 2.0,
                                        'blocked_points': 23}):
            for _ in range(12):
                agent._final_s3_narrow_step(
                    {}, obs, ego, np.zeros((16, 4)), {'steer': 0.0},
                    telemetry, lidar_fresh=True, s3_yielding=False,
                    right_offset=0.0, route_yaw=0.0, route_progress_s=10.0)
        self.assertFalse(agent._s3_narrow_active)
        self.assertFalse(any(d[2] == 'activate' for d in agent.decisions))

    def test_six_persistent_wide_frames_activate_narrow_control(self):
        from unittest.mock import patch
        import ivfc_agent.runtime as runtime_mod
        agent = self._agent()
        ego = SimpleNamespace(x=0.0, y=0.0, yaw=0.0, speed=3.0, route_s=10.0)
        obs = SimpleNamespace()
        telemetry = {}
        det = {'target': -1.5, 'width': 2.6, 'blocked_points': 80}
        with patch.object(runtime_mod, 'detect_narrow_aisle', return_value=det):
            for _ in range(6):
                agent._final_s3_narrow_step(
                    {}, obs, ego, np.zeros((16, 4)), {'steer': 0.0},
                    telemetry, lidar_fresh=True, s3_yielding=False,
                    right_offset=0.0, route_yaw=0.0, route_progress_s=10.0)
        self.assertTrue(agent._s3_narrow_active)
        self.assertAlmostEqual(agent._s3_narrow_target, -1.5, places=3)
        self.assertTrue(any(d[2] == 'activate' for d in agent.decisions))


if __name__ == '__main__':
    unittest.main()
