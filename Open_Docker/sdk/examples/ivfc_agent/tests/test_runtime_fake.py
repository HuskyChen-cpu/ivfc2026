# -*- coding: utf-8 -*-
"""End-to-end synthetic request test for the official Agent contract.

This test does not need CARLA or Docker.  It builds a minimal `fixed-rig-v1`
request, runs reset + several steps, and checks that the full data path
(sensors -> ego -> BEV -> policy -> control -> telemetry) stays healthy.
"""
import json
import os
import sys
import tempfile
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_EXAMPLES = os.path.dirname(os.path.dirname(_HERE))
if _EXAMPLES not in sys.path:
    sys.path.insert(0, _EXAMPLES)

from ivfc_agent.runtime import DrivingAgent  # noqa: E402


def _camera_spec(sid='front'):
    return {
        'id': sid, 'type': 'sensor.camera.rgb',
        'x': 0.3, 'y': 0.0, 'z': 1.5, 'roll': 0.0, 'pitch': 0.0, 'yaw': 0.0,
        'width': 1600, 'height': 900, 'fov': 60.0,
    }


def _lidar_spec():
    return {
        'id': 'lidar', 'type': 'sensor.lidar.ray_cast',
        'x': 0.0, 'y': 0.0, 'z': 2.5, 'roll': 0.0, 'pitch': 0.0, 'yaw': 0.0,
        'range': 60.0, 'channels': 32, 'points_per_second': 200000,
        'upper_fov': 10.0, 'lower_fov': -30.0,
        'rotation_frequency': 20.0, 'horizontal_fov': 360.0,
    }


def _route():
    world = [
        {'x': 0.0, 'y': 0.0, 'z': 0.0, 'yaw': 0.0, 'command': 'LANEFOLLOW'},
        {'x': 20.0, 'y': 0.0, 'z': 0.0, 'yaw': 0.0, 'command': 'LANEFOLLOW'},
        {'x': 40.0, 'y': 0.0, 'z': 0.0, 'yaw': 0.0, 'command': 'LANEFOLLOW'},
    ]
    gps = [
        {'lat': 0.0, 'lon': 0.0, 'z': 0.0, 'command': 'LANEFOLLOW'},
        {'lat': 0.0, 'lon': 0.0002, 'z': 0.0, 'command': 'LANEFOLLOW'},
        {'lat': 0.0, 'lon': 0.0004, 'z': 0.0, 'command': 'LANEFOLLOW'},
    ]
    return {'routes': {'dense': {'kind': 'dense', 'point_count': 3,
                                 'world': world, 'gps': gps}},
            'default_route': 'dense'}


def _reset_request(episode='test-episode'):
    return {
        'api_version': '2', 'sensor_profile': 'fixed-rig-v1',
        'sensor_configuration_id': 'test', 'episode_id': episode,
        'simulation_dt': 0.05,
        'sensors': [
            _camera_spec(), _lidar_spec(),
            {'id': 'gps', 'type': 'sensor.other.gnss'},
            {'id': 'imu', 'type': 'sensor.other.imu'},
            {'id': 'speed', 'type': 'sensor.speedometer'},
        ],
        'navigation': _route(),
        'map': {'content': '<OpenDRIVE/>', 'format': 'OpenDRIVE'},
        'history': {'max_frames': 2, 'order': 'oldest_to_newest', 'warmup': 'partial'},
        'task': {'instruction': 'follow the route'},
    }


def _step_request(frame=1):
    bgra = np.zeros((900, 1600, 4), np.uint8)
    bgra[..., 0] = 10
    bgra[..., 1] = 20
    bgra[..., 2] = 30
    bgra[..., 3] = 255
    lidar = np.array([[10.0, 0.0, 1.0, 0.5],
                      [20.0, 2.0, 0.5, 0.2]], np.float32)
    return {
        'episode_id': 'test-episode', 'frame_id': frame,
        'simulation_time': frame * 0.05,
        'sensors': {
            'front': {'data': bgra, 'valid': True, 'frame_id': frame,
                      'timestamp': frame * 0.05},
            'lidar': {'data': lidar, 'valid': True, 'frame_id': frame,
                      'timestamp': frame * 0.05},
            'gps': {'data': np.array([0.0, 0.0, 0.0]), 'valid': True,
                    'frame_id': frame, 'timestamp': frame * 0.05},
            'imu': {'data': np.array([0.0, 0.0, 0.0, 0.0, 0.0, 0.0, np.pi / 2]),
                    'valid': True, 'frame_id': frame, 'timestamp': frame * 0.05},
            'speed': {'data': np.array([0.0]), 'valid': True, 'frame_id': frame,
                      'timestamp': frame * 0.05},
        },
        'history': [], 'history_requested': 2, 'history_available': 0,
        'task': {'instruction': 'follow the route'},
    }


class TestRuntimeContract(unittest.TestCase):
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
                    'IVFC_MODEL_PERIOD_STEPS', 'IVFC_PRINT_EVERY_N',
                    'IVFC_USE_LIDAR_FUSION', 'IVFC_USE_PARKING_ESCAPE',
                    'IVFC_PARKING_ASSIST', 'IVFC_STUCK_REQUIRE_BLOCKAGE'):
            os.environ.pop(key, None)

    def test_reset_step_close(self):
        agent = DrivingAgent()
        agent.reset(_reset_request())
        controls = []
        for frame in range(1, 7):
            control = agent.run_step(_step_request(frame))
            controls.append(control)
            self.assertEqual(set(control), {'throttle', 'brake', 'steer',
                                            'reverse', 'hand_brake'})
            self.assertGreaterEqual(control['throttle'], 0.0)
            self.assertLessEqual(control['throttle'], 1.0)
            self.assertGreaterEqual(control['brake'], 0.0)
            self.assertLessEqual(control['brake'], 1.0)
            self.assertGreaterEqual(control['steer'], -1.0)
            self.assertLessEqual(control['steer'], 1.0)
            self.assertIsInstance(control['reverse'], bool)
            self.assertIsInstance(control['hand_brake'], bool)
            # 官方 validate_control 要求普通 Python 标量，不能是 numpy 类型。
            self.assertIs(type(control['throttle']), float)
            self.assertIs(type(control['brake']), float)
            self.assertIs(type(control['steer']), float)
            self.assertIs(type(control['reverse']), bool)
            self.assertIs(type(control['hand_brake']), bool)
        self.assertTrue(any(c['throttle'] > 0.0 for c in controls))
        agent.close()

        events = os.path.join(self.tmp.name, 'agent_events.jsonl')
        self.assertTrue(os.path.isfile(events))
        with open(events, encoding='utf-8') as fh:
            rows = [json.loads(line) for line in fh]
        self.assertTrue(any(r['type'] == 'reset' for r in rows))
        steps = [r for r in rows if r['type'] == 'step']
        self.assertEqual(len(steps), 6)
        self.assertTrue(all('bev' in r for r in steps))
        self.assertTrue(any((r.get('bev') or {}).get('nonzero', 0) > 0 for r in steps))

    def test_reset_twice_reuses_agent(self):
        """同一进程内 Reset 两次必须释放旧 logger/backend 并重新工作。"""
        agent = DrivingAgent()
        agent.reset(_reset_request('episode-a'))
        agent.run_step(_step_request(1))
        agent.reset(_reset_request('episode-b'))
        control = agent.run_step(_step_request(1))
        self.assertIn('throttle', control)
        self.assertEqual(agent.logger.episode_id, 'episode-b')
        agent.close()

    def test_official_validate_control(self):
        """直接用 SDK 的 validate_control 校验 run_step 返回值。"""
        from sdk.public_contract import validate_control
        agent = DrivingAgent()
        agent.reset(_reset_request('contract-episode'))
        control = agent.run_step(_step_request(1))
        reply = {'episode_id': 'contract-episode', 'frame_id': 1,
                 'control': control}
        validated = validate_control(reply, 'contract-episode', 1)
        self.assertEqual(set(validated), set(control))
        agent.close()

    def test_close_then_reset(self):
        """官方生命周期：Close 后同一进程还能重新 Reset 并继续 Step。"""
        agent = DrivingAgent()
        agent.reset(_reset_request('episode-a'))
        agent.run_step(_step_request(1))
        agent.close()
        agent.reset(_reset_request('episode-b'))
        control = agent.run_step(_step_request(1))
        self.assertIn('throttle', control)
        agent.close()

    def test_parking_escape_opt_in_keeps_control_contract(self):
        os.environ['IVFC_USE_PARKING_ESCAPE'] = '1'
        agent = DrivingAgent()
        agent.reset(_reset_request())
        for frame in (1, 2):
            control = agent.run_step(_step_request(frame))
            self.assertEqual(set(control), {'throttle', 'brake', 'steer',
                                            'reverse', 'hand_brake'})
        self.assertIsNotNone(agent._parking)
        agent.close()

    def test_decision_logging_for_stuck_creep_and_modules(self):
        """所有模块判定写入 type=decision；蠕动逐帧日志可对齐。"""
        os.environ['IVFC_USE_PARKING_ESCAPE'] = '1'
        os.environ['IVFC_STUCK_REQUIRE_BLOCKAGE'] = '0'
        agent = DrivingAgent()
        agent.reset(_reset_request('decision-parking'))
        agent._parking.stuck_threshold = 2
        agent._parking.creep_duration = 3
        for frame in range(1, 9):
            agent.run_step(_step_request(frame))
        agent.close()
        with open(os.path.join(self.tmp.name, 'agent_events.jsonl'),
                  encoding='utf-8') as fh:
            rows = [json.loads(line) for line in fh]
        decisions = [r for r in rows if r.get('type') == 'decision']
        sources = {r.get('source') for r in decisions}
        self.assertIn('policy', sources)
        self.assertIn('controller', sources)
        parking = [r for r in decisions
                   if r.get('source') == 'parking_escape']
        seq = [(r['decision'], r['frame_id']) for r in parking
               if r['decision'] in ('stuck_detected', 'creep_start',
                                    'creep_end')]
        self.assertEqual(seq, [('stuck_detected', 3), ('creep_start', 4),
                               ('creep_end', 7)])
        detected = next(r for r in parking
                        if r['decision'] == 'stuck_detected')
        self.assertEqual(detected['threshold'], 2)
        self.assertTrue(detected['allow_creep'])
        self.assertTrue(any(r['decision'] == 'accelerate'
                            for r in decisions
                            if r.get('source') == 'controller'))

    def test_lidar_fusion_opt_in_keeps_raw_cache(self):
        """开启两帧融合后：缓存的是本帧原始点云，BEV 用融合点云。"""
        os.environ['IVFC_USE_LIDAR_FUSION'] = '1'
        agent = DrivingAgent()
        agent.reset(_reset_request())
        agent.run_step(_step_request(1))
        raw_count = len(agent._last_raw_lidar_ego)
        agent.run_step(_step_request(2))
        self.assertEqual(len(agent._last_raw_lidar_ego), raw_count)
        self.assertGreaterEqual(len(agent.last_lidar_ego), 2 * raw_count)
        agent.close()

    def test_task_change_replans_dense_route(self):
        """S6 任务改变：Step 中用请求的 navigation.dense 重建路线，控制仍合法。"""
        agent = DrivingAgent()
        agent.reset(_reset_request())
        agent.run_step(_step_request(1))
        old_length = agent.route.route_length

        request = _step_request(2)
        request['task'] = {'instruction': 'find_legal_parking'}
        navigation = _route()
        navigation['routes']['dense']['world'][2]['x'] = 80.0
        request['navigation'] = navigation
        control = agent.run_step(request)

        self.assertEqual(agent._task_change_count, 1)
        self.assertGreater(agent.route.route_length, old_length)
        self.assertIs(agent.ego_estimator.route, agent.route)
        self.assertEqual(set(control), {'throttle', 'brake', 'steer',
                                        'reverse', 'hand_brake'})
        agent.close()

    def test_explicit_parking_destination_extends_route(self):
        """S6 P0→P1 redirect: destination beyond route end rebuilds route."""
        os.environ['IVFC_PARKING_ASSIST'] = '1'
        agent = DrivingAgent()
        agent.reset(_reset_request())
        request = _step_request(1)
        request['task'] = {
            'task_id': 'S6-test', 'active': True,
            'type': 'park_at_destination',
            'destination': {'id': 'P1', 'x': 50.0, 'y': 5.0, 'z': 0.0},
        }
        control = agent.run_step(request)
        self.assertEqual(agent._parking_route_key, (50.0, 5.0))
        self.assertGreater(agent.route.route_length, 40.0)
        dmin = min(((p[0] - 50.0) ** 2 + (p[1] - 5.0) ** 2) ** 0.5
                   for p in agent.route.world)
        self.assertLessEqual(dmin, 0.7)
        self.assertEqual(set(control), {'throttle', 'brake', 'steer',
                                        'reverse', 'hand_brake'})
        agent.close()

    def test_gps_invalid_brakes(self):
        agent = DrivingAgent()
        agent.reset(_reset_request())
        request = _step_request(1)
        request['sensors']['gps']['valid'] = False
        request['sensors']['gps']['data'] = None
        request['sensors']['gps']['timestamp'] = -30.0  # 过期 GPS 才触发安全刹车
        control = agent.run_step(request)
        self.assertGreaterEqual(control['brake'], 0.5)
        agent.close()

    @staticmethod
    def _stale_front_request(task_id, gap=3.0, age=0.783):
        """延迟 0.783s 的 front/lidar 包 + 前方 gap 米的静态障碍。"""
        request = _step_request(200)
        request['task'] = {'task_id': task_id, 'instruction': 'follow the route'}
        now = 10.0
        request['simulation_time'] = now
        request['frame_id'] = 200
        # runtime 用 lidar_builder.to_ego；_reset_request 的 lidar spec 为
        # (x=0,z=2.5) 平移，这里给传感器局部坐标（地面 z=-2.5，障碍 z=-1.3）。
        x = 2.465 + gap
        rows = [[x + 0.05 * i, 0.9, -2.5] for i in range(4)]
        rows += [[x + 0.02 * i, 0.0, -1.3] for i in range(8)]
        lidar = np.asarray(rows, dtype=np.float32)
        bgra = np.zeros((900, 1600, 4), np.uint8)
        bgra[..., 2] = 30
        bgra[..., 3] = 255
        delayed = {
            'valid': True, 'frame_id': 185, 'timestamp': now - age,
            'stale': 1, 'delivery_frame_id': 200, 'delivery_timestamp': now,
        }
        sensors = request['sensors']
        sensors['front'] = dict(delayed, data=bgra)
        sensors['lidar'] = dict(delayed, data=lidar)
        sensors['gps'].update({'timestamp': now, 'frame_id': 200})
        sensors['imu'].update({'timestamp': now, 'frame_id': 200})
        sensors['speed'].update({
            'data': np.array([4.72]), 'timestamp': now, 'frame_id': 200})
        return request

    def test_news8_stale_sensor_age_in_safety_request_and_brakes(self):
        from unittest import mock
        from ivfc_agent.safety_layer import SafetyLayer

        captured = {}
        orig_call = SafetyLayer.__call__

        def spy_call(self, request, proposed_control, prediction=None):
            captured.update(request)
            return orig_call(self, request, proposed_control, prediction)

        agent = DrivingAgent()
        agent.reset(_reset_request())
        with mock.patch.object(SafetyLayer, '__call__', spy_call):
            control = agent.run_step(
                self._stale_front_request('news8-0137-navigation'))
        self.assertEqual(captured.get('task_id'), 'news8-0137-navigation')
        self.assertTrue(captured.get('sensor_delay_compensation'))
        self.assertAlmostEqual(captured.get('lidar_age'), 0.783, places=3)
        self.assertAlmostEqual(captured.get('front_age'), 0.783, places=3)
        self.assertAlmostEqual(
            captured.get('sensor_ages', {}).get('lidar'), 0.783, places=3)
        self.assertEqual(control['brake'], 1.0)
        tel = agent.safety_layer.last_telemetry
        self.assertTrue(agent.safety_layer.applied)
        self.assertIn(tel['reason'], ('emergency_brake', 'ttc_brake'))
        self.assertAlmostEqual(tel['lidar_age_s'], 0.783, places=3)
        self.assertGreater(tel['delay_compensation_m'], 1.0)
        self.assertLess(tel['obstacle_distance'], 2.0)
        agent.close()

        # 相同延迟数据在 S7 下不启用 age 补偿，保持原有 front_corridor
        # 部分减速（runtime front_obstacle_distance=5m），不会升级为硬刹。
        plain = DrivingAgent()
        plain.reset(_reset_request())
        control_s7 = plain.run_step(
            self._stale_front_request('S7-0057-navigation'))
        tel_s7 = plain.safety_layer.last_telemetry
        self.assertEqual(tel_s7['delay_compensation_m'], 0.0)
        self.assertEqual(tel_s7['lidar_age_s'], 0.0)
        self.assertEqual(tel_s7['reason'], 'front_corridor')
        self.assertAlmostEqual(tel_s7['obstacle_distance'], 3.0, places=2)
        self.assertLess(control_s7['brake'], 1.0)
        plain.close()


if __name__ == '__main__':
    unittest.main()
