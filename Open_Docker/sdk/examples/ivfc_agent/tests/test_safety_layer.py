# -*- coding: utf-8 -*-
"""规则安全层的合成单测：无需 CARLA / Docker / torch。

覆盖：TTC 刹车、红灯拦截、前视走廊减速、A/B 关闭直通、五字段合法性、
覆盖原因写入 telemetry/日志，以及“拿不到信号灯时不伪造”。
"""
import json
import math
import os
import sys
import tempfile
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_EXAMPLES = os.path.dirname(os.path.dirname(_HERE))
if _EXAMPLES not in sys.path:
    sys.path.insert(0, _EXAMPLES)

from ivfc_agent.controller import CONTROL_KEYS  # noqa: E402
from ivfc_agent.runtime import DrivingAgent  # noqa: E402
from ivfc_agent.safety_layer import SOURCE, SafetyLayer  # noqa: E402


class _Logger:
    """最小 EventLogger 替身，记录写入事件。"""

    def __init__(self):
        self.rows = []

    def write(self, event):
        self.rows.append(dict(event))


class _Prediction:
    def __init__(self, meta=None):
        self.meta = meta if meta is not None else {}


def _proposed(**overrides):
    control = {
        'throttle': 0.9,
        'brake': 0.0,
        'steer': 0.35,
        'reverse': False,
        'hand_brake': False,
    }
    control.update(overrides)
    return control


def _request(**kwargs):
    request = {
        'frame_id': 7,
        'simulation_time': 0.35,
        'sensors': {},
        'task': {},
    }
    request.update(kwargs)
    return request


def _speed(value):
    return {'sensors': {'speed': {'data': np.array([value]), 'valid': True}}}


EGO_FRONT_X = 2.465  # MKZ 前保险杠在 ego 系 x 的位置


def _obstacle_points(x, y=0.0, z=1.2, count=8):
    """合成保险杠前 x 米处的障碍 + 地面回波。

    安全层的距离阈值都按“保险杠前 gap”解释；这里把 gap 换算成
    ego 系原始 x，保证测试语义与线上 lidar_ego 一致。
    """
    x = EGO_FRONT_X + x
    rows = [[x + 0.05 * i, 0.9, 0.0] for i in range(4)]
    rows += [[x + 0.02 * i, y, z] for i in range(count)]
    return np.asarray(rows, dtype=np.float32)


def _assert_legal(testcase, control):
    testcase.assertEqual(set(control), set(CONTROL_KEYS))
    for key in ('throttle', 'brake', 'steer'):
        testcase.assertIs(type(control[key]), float)
        testcase.assertTrue(math.isfinite(control[key]))
    for key in ('reverse', 'hand_brake'):
        testcase.assertIs(type(control[key]), bool)
    testcase.assertGreaterEqual(control['throttle'], 0.0)
    testcase.assertLessEqual(control['throttle'], 1.0)
    testcase.assertGreaterEqual(control['brake'], 0.0)
    testcase.assertLessEqual(control['brake'], 1.0)
    testcase.assertGreaterEqual(control['steer'], -1.0)
    testcase.assertLessEqual(control['steer'], 1.0)


class TestSafetyLayer(unittest.TestCase):
    def setUp(self):
        self._old_flag = os.environ.pop('IVFC_SAFETY_LAYER', None)

    def tearDown(self):
        os.environ.pop('IVFC_SAFETY_LAYER', None)
        if self._old_flag is not None:
            os.environ['IVFC_SAFETY_LAYER'] = self._old_flag

    # ------------------------------------------------------------------
    # TTC / 紧急刹车
    # ------------------------------------------------------------------
    def test_ttc_triggers_full_brake(self):
        layer = SafetyLayer()
        req = _request(lidar_ego=_obstacle_points(6.0), **_speed(8.0))
        control = layer(req, _proposed(), None)
        _assert_legal(self, control)
        self.assertEqual(control['brake'], 1.0)
        self.assertEqual(control['throttle'], 0.0)
        self.assertEqual(control['steer'], 0.0)  # 全力刹车回正方向
        self.assertFalse(control['reverse'])
        self.assertFalse(control['hand_brake'])
        self.assertTrue(layer.applied)
        self.assertEqual(layer.last_telemetry['reason'], 'ttc_brake')
        self.assertIn('ttc_brake', layer.last_telemetry['reasons'])
        self.assertLess(layer.last_telemetry['ttc'], layer.config.ttc_threshold)

    def test_emergency_distance_full_brake_at_zero_speed(self):
        layer = SafetyLayer()
        req = _request(lidar_ego=_obstacle_points(1.5), **_speed(0.0))
        control = layer(req, _proposed(), None)
        self.assertEqual(control['brake'], 1.0)
        self.assertEqual(control['throttle'], 0.0)
        self.assertIsNone(layer.last_telemetry['ttc'])  # 静止时不做 TTC
        self.assertIn('emergency_brake', layer.last_telemetry['reasons'])

    def test_far_obstacle_no_override(self):
        layer = SafetyLayer()
        req = _request(lidar_ego=_obstacle_points(30.0), **_speed(8.0))
        control = layer(req, _proposed(), None)
        self.assertEqual(control['brake'], 0.0)
        self.assertEqual(control['throttle'], 0.9)
        self.assertFalse(layer.applied)

    def test_radar_closing_speed_drives_ttc(self):
        layer = SafetyLayer()
        # depth=4m, altitude=0, azimuth=0, radial velocity=-6 (接近)。
        radar = np.array([[4.0, 0.0, 0.0, -6.0],
                          [4.1, 0.0, 0.01, -6.0]], dtype=np.float32)
        req = _request(sensors={
            'speed': {'data': np.array([0.0]), 'valid': True},
            'radar_front': {'data': radar, 'valid': True},
        })
        control = layer(req, _proposed(), None)
        self.assertEqual(control['brake'], 1.0)
        self.assertEqual(layer.last_telemetry['reason'], 'ttc_brake')
        self.assertGreater(layer.last_telemetry['closing_speed'], 0.0)

    def test_radar_out_of_corridor_offset_does_not_index_error(self):
        """回归：走廊外回波在前时，旧实现的全局 nearest_index 会越界。

        旧包 remote-v4 中 ``velocity`` 已按 corridor 过滤，但 ``nearest_index``
        用的是全量数组下标；当第一个点在走廊外、最近点在第二个时，
        ``velocity[1]`` 对长度 1 的数组越界 -> safety_layer_error:IndexError。
        """
        layer = SafetyLayer()
        # 第一条：depth=10, azimuth=0.5rad -> lateral≈4.79m（走廊外）；
        # 第二条：depth=4, azimuth=0 -> 走廊内最近点。
        radar = np.array([
            [10.0, 0.0, 0.5, -5.0],
            [4.0, 0.0, 0.0, -5.0],
        ], dtype=np.float32)
        req = _request(sensors={
            'speed': {'data': np.array([8.0]), 'valid': True},
            'radar_front': {'data': radar, 'valid': True},
        }, simulation_time=0.0)
        control = layer(req, _proposed(), None)
        _assert_legal(self, control)
        self.assertNotIn('safety_layer_error:IndexError',
                         layer.last_telemetry['warnings'])
        self.assertAlmostEqual(layer.last_telemetry['obstacle_distance'],
                               4.0, places=3)
        self.assertEqual(layer.last_telemetry['obstacle_points'], 1)

    # ------------------------------------------------------------------
    # 交通灯
    # ------------------------------------------------------------------
    def test_corridor_obstacle_slows_down(self):
        # 把 TTC 阈值调低，单独验证走廊减速分支（不触发全力刹车）。
        layer = SafetyLayer({'ttc_threshold': 0.5, 'front_obstacle_distance': 8.0,
                             'corridor_slow_brake': 0.4})
        req = _request(lidar_ego=_obstacle_points(5.0), **_speed(3.0))
        control = layer(req, _proposed(), None)
        _assert_legal(self, control)
        self.assertAlmostEqual(control['brake'], 0.4)
        self.assertEqual(control['throttle'], 0.0)
        self.assertEqual(control['steer'], 0.35)  # 部分刹车保留转向
        self.assertEqual(layer.last_telemetry['reason'], 'front_corridor')

    def test_obstacle_outside_corridor_ignored(self):
        layer = SafetyLayer({'ttc_threshold': 0.5, 'front_obstacle_distance': 8.0})
        req = _request(lidar_ego=_obstacle_points(3.0, y=4.0), **_speed(3.0))
        control = layer(req, _proposed(), None)
        self.assertEqual(control['brake'], 0.0)
        self.assertFalse(layer.applied)

    def test_parallel_wall_outside_cone_ignored(self):
        """并行墙在 x≈0 处 |y|=1.5m，不能被当成 0m 正前方障碍。"""
        layer = SafetyLayer({'ttc_threshold': 0.5, 'front_obstacle_distance': 8.0})
        wall = [[x, 1.5, 1.2] for x in np.linspace(0.0, 12.0, 120)]
        ground = [[x, 0.0, 0.0] for x in np.linspace(1.0, 12.0, 40)]
        pts = np.asarray(wall + ground, dtype=np.float32)
        req = _request(lidar_ego=pts, **_speed(0.0))
        control = layer(req, _proposed(), None)
        self.assertEqual(control['brake'], 0.0)
        self.assertNotIn('emergency_brake', layer.last_telemetry['reasons'])
        # 最近的“在锥内”点应在 5m 外，而不是 0m。
        self.assertGreater(layer.last_telemetry['obstacle_distance'], 2.5)

    def test_ego_body_points_near_origin_ignored(self):
        """车顶雷达自车点 x≈0，不能触发 emergency_brake。"""
        layer = SafetyLayer()
        pts = np.asarray(
            [[0.001 + 0.001 * i, 0.0, 1.2] for i in range(900)],
            dtype=np.float32)
        req = _request(lidar_ego=pts, **_speed(0.0))
        control = layer(req, _proposed(), None)
        self.assertEqual(control['brake'], 0.0)
        self.assertNotIn('emergency_brake', layer.last_telemetry['reasons'])
        self.assertIsNone(layer.last_telemetry['obstacle_distance'])

    def test_ego_hood_points_at_1m_ignored(self):
        """闭环日志回归：车顶 LiDAR 自车机盖点 x≈1.001m。

        S1/S2/S5 的 safety_trace 里该点恒在 1.001m、lateral -0.11m，
        旧 1.0m 门限只差 1mm 让它通过，导致 21%–64% 的帧 emergency_brake，
        整车被压到 0.28m/s。现在按前保险杠 2.465m 过滤，必须完全忽略。
        """
        layer = SafetyLayer()
        pts = np.asarray(
            [[1.001 + 0.004 * i, -0.11, 1.2] for i in range(120)],
            dtype=np.float32)
        req = _request(lidar_ego=pts, **_speed(0.3))
        control = layer(req, _proposed(), None)
        self.assertEqual(control['brake'], 0.0)
        self.assertNotIn('emergency_brake', layer.last_telemetry['reasons'])
        self.assertIsNone(layer.last_telemetry['obstacle_distance'])

    def test_near_pole_in_swept_width_still_brakes(self):
        """锥内真实杆子仍必须触发紧急刹车。"""
        layer = SafetyLayer({'emergency_brake_distance': 2.5})
        req = _request(lidar_ego=_obstacle_points(2.4, y=-0.9), **_speed(0.0))
        control = layer(req, _proposed(), None)
        self.assertEqual(control['brake'], 1.0)
        self.assertIn('emergency_brake', layer.last_telemetry['reasons'])

    # ------------------------------------------------------------------
    # A/B 开关、合法性、遥测
    # ------------------------------------------------------------------
    def test_disabled_env_passthrough(self):
        os.environ['IVFC_SAFETY_LAYER'] = '0'
        layer = SafetyLayer()
        req = _request(lidar_ego=_obstacle_points(3.0), **_speed(9.0))
        proposed = _proposed()
        control = layer(req, proposed, None)
        self.assertEqual(control, proposed)
        self.assertFalse(layer.applied)
        self.assertFalse(layer.last_telemetry['enabled'])
        os.environ['IVFC_SAFETY_LAYER'] = '1'
        control = layer(req, proposed, None)
        self.assertEqual(control['brake'], 1.0)  # 开关可即时恢复

    def test_output_always_legal_for_malformed_inputs(self):
        layer = SafetyLayer()
        red_request = _request(task={'traffic_light_state': 'red'})
        ttc_request = _request(lidar_ego=_obstacle_points(4.0), **_speed(8.0))
        malformed = [
            {'throttle': np.float64(0.5), 'brake': np.float32(0.1),
             'steer': np.float64(-0.2), 'reverse': np.bool_(False),
             'hand_brake': np.bool_(True)},
            {'throttle': float('nan'), 'brake': float('inf'), 'steer': 9.0},
            {'throttle': 0.3},
            {'throttle': '0.4', 'brake': 0.2, 'steer': 'x',
             'reverse': 1, 'hand_brake': 0, 'unknown': 1},
            None,
            [],
        ]
        for request in (_request(), red_request, ttc_request):
            for proposed in malformed:
                control = layer(request, proposed, None)
                _assert_legal(self, control)

    def test_override_reasons_recorded_in_telemetry_and_log(self):
        logger = _Logger()
        layer = SafetyLayer(logger=logger)
        req = _request(lidar_ego=_obstacle_points(4.0), **_speed(8.0))
        layer(req, _proposed(), None)
        telemetry = layer.last_telemetry
        self.assertEqual(telemetry['source'], SOURCE)
        self.assertEqual(telemetry['type'], 'safety_layer')
        self.assertTrue(telemetry['applied'])
        self.assertEqual(telemetry['reason'], 'ttc_brake')
        self.assertIn('ttc_brake', telemetry['reasons'])
        self.assertTrue(telemetry['details'])
        self.assertEqual(layer.events[-1]['reason'], 'ttc_brake')
        overrides = [row for row in logger.rows if row['applied']]
        self.assertEqual(len(overrides), 1)
        self.assertEqual(overrides[0]['source'], SOURCE)
        self.assertEqual(overrides[0]['reason'], 'ttc_brake')

    def test_multiple_reasons_recorded_with_priority(self):
        layer = SafetyLayer()
        req = _request(lidar_ego=_obstacle_points(1.5), **_speed(8.0))
        layer(req, _proposed(), None)
        telemetry = layer.last_telemetry
        self.assertIn('ttc_brake', telemetry['reasons'])
        self.assertIn('emergency_brake', telemetry['reasons'])
        self.assertEqual(telemetry['reason'], 'ttc_brake')  # 最高优先级

    def test_official_validate_control(self):
        try:
            from sdk.public_contract import validate_control
        except ImportError:
            self.skipTest('sdk package not importable from this test path')
        layer = SafetyLayer()
        req = _request(lidar_ego=_obstacle_points(4.0), **_speed(8.0))
        control = layer(req, _proposed(), None)
        reply = {'episode_id': 'e', 'frame_id': req['frame_id'], 'control': control}
        self.assertEqual(validate_control(reply, 'e', req['frame_id']), control)


class TestRuntimeIntegration(unittest.TestCase):
    """验证安全层确实挂在 run_step 的模型输出之后。"""

    def test_runtime_applies_safety_layer_and_logs(self):
        tmp = tempfile.TemporaryDirectory()
        keys = ('IVFC_BACKEND', 'IVFC_LOG_DIR', 'IVFC_WARMUP_STEPS',
                'IVFC_MODEL_PERIOD_STEPS', 'IVFC_PRINT_EVERY_N', 'IVFC_SAFETY_LAYER')
        old = {key: os.environ.get(key) for key in keys}
        os.environ.update(
            IVFC_BACKEND='rule', IVFC_LOG_DIR=tmp.name, IVFC_WARMUP_STEPS='0',
            IVFC_MODEL_PERIOD_STEPS='1', IVFC_PRINT_EVERY_N='1000')
        os.environ.pop('IVFC_SAFETY_LAYER', None)
        try:
            world = [
                {'x': 0.0, 'y': 0.0, 'z': 0.0, 'yaw': 0.0, 'command': 'LANEFOLLOW'},
                {'x': 20.0, 'y': 0.0, 'z': 0.0, 'yaw': 0.0, 'command': 'LANEFOLLOW'},
                {'x': 40.0, 'y': 0.0, 'z': 0.0, 'yaw': 0.0, 'command': 'LANEFOLLOW'},
            ]
            reset = {
                'episode_id': 'safety-layer-integration', 'simulation_dt': 0.05,
                'sensors': [
                    {'id': 'front', 'type': 'sensor.camera.rgb', 'x': 0.0,
                     'y': 0.0, 'z': 1.5, 'roll': 0, 'pitch': 0, 'yaw': 0},
                    {'id': 'lidar', 'type': 'sensor.lidar.ray_cast', 'x': 0.0,
                     'y': 0.0, 'z': 2.5, 'roll': 0, 'pitch': 0, 'yaw': 0},
                    {'id': 'gps', 'type': 'sensor.other.gnss'},
                    {'id': 'imu', 'type': 'sensor.other.imu'},
                    {'id': 'speed', 'type': 'sensor.speedometer'},
                ],
                'navigation': {'routes': {'dense': {
                    'kind': 'dense', 'point_count': 3, 'world': world, 'gps': [],
                }}, 'default_route': 'dense'},
                'map': {'content': '<OpenDRIVE/>'},
                'history': {'max_frames': 2},
                'task': {'type': 'navigate_to_destination'},
            }
            # 1.5m gap = 保险杠 2.465m + ego 系 x。
            pts = [[1.5 + 2.465 + 0.02 * i, 0.9, 0.0] for i in range(4)]
            pts += [[1.5 + 2.465 + 0.02 * i, 0.0, 1.0] for i in range(8)]
            step = {
                'episode_id': 'safety-layer-integration', 'frame_id': 1,
                'simulation_time': 0.05,
                'sensors': {
                    'front': {'data': np.zeros((32, 32, 4), np.uint8),
                              'valid': True, 'frame_id': 1, 'timestamp': 0.05},
                    'lidar': {'data': np.asarray(pts, np.float32),
                              'valid': True, 'frame_id': 1, 'timestamp': 0.05},
                    'gps': {'data': np.array([0.0, 0.0, 0.0]), 'valid': True,
                            'frame_id': 1, 'timestamp': 0.05},
                    'imu': {'data': np.zeros(7), 'valid': True,
                            'frame_id': 1, 'timestamp': 0.05},
                    'speed': {'data': np.array([5.0]), 'valid': True,
                              'frame_id': 1, 'timestamp': 0.05},
                },
                'history': [], 'history_available': 0,
                'task': {'type': 'navigate_to_destination'},
            }
            agent = DrivingAgent()
            agent.reset(reset)
            control = agent.run_step(step)
            _assert_legal(self, control)
            self.assertEqual(control['brake'], 1.0)
            with open(os.path.join(tmp.name, 'agent_events.jsonl'), encoding='utf-8') as fh:
                rows = [json.loads(line) for line in fh]
            events = [row for row in rows if row.get('source') == SOURCE]
            self.assertTrue(events)
            self.assertIn('ttc_brake', events[0]['reasons'])
            agent.close()
        finally:
            tmp.cleanup()
            for key, value in old.items():
                os.environ.pop(key, None)
                if value is not None:
                    os.environ[key] = value


class TestSafetyLayerTuning(unittest.TestCase):
    """闭环安全层调优回归：TTC 0.8s、刹车迟滞、动静区分、双重刹车。"""

    _ENV_KEYS = (
        'IVFC_SAFETY_LAYER', 'IVFC_TTC_THRESHOLD', 'IVFC_TTC_MIN_SPEED',
        'IVFC_STATIC_TTC_MARGIN', 'IVFC_DYNAMIC_CLOSING_MIN',
        'IVFC_DYNAMIC_AEB_DISTANCE', 'IVFC_DYNAMIC_AEB_MIN_TTC',
        'IVFC_DYNAMIC_SPEED_EPS',
        'IVFC_VEHICLE_MIN_WIDTH', 'IVFC_VEHICLE_MIN_HEIGHT',
        'IVFC_VEHICLE_MAX_LENGTH', 'IVFC_BRAKE_HYSTERESIS',
        'IVFC_STUCK_RELEASE_TIME', 'IVFC_STUCK_RELEASE_RAMP',
        'IVFC_STUCK_SPEED', 'IVFC_ALREADY_BRAKE_THRESHOLD',
    )

    def setUp(self):
        self._old_env = {key: os.environ.pop(key, None) for key in self._ENV_KEYS}

    def tearDown(self):
        for key, value in self._old_env.items():
            os.environ.pop(key, None)
            if value is not None:
                os.environ[key] = value

    @staticmethod
    def _vehicle_points(x=6.0, count=12):
        """车辆形状 LiDAR 簇：宽 1.8m / 高 1.5m，另混 4 个地面点。"""
        rows = [[x + 0.02 * i, 0.9, 0.0] for i in range(4)]
        for i in range(count):
            rows.append([
                x + 0.5 * (i % 3),
                -0.9 + 1.8 * (i % 5) / 4.0,
                0.6 + 1.5 * (i % 4) / 3.0,
            ])
        return np.asarray(rows, dtype=np.float32)

    @staticmethod
    def _radar_request(distance, velocity, speed=0.0, t=0.0):
        """合成单目标前雷达：depth/altitude/azimuth/radial_velocity。"""
        return _request(simulation_time=t, sensors={
            'speed': {'data': np.array([speed]), 'valid': True},
            'radar_front': {
                'data': np.array([[distance, 0.0, 0.0, velocity]], dtype=np.float32),
                'valid': True,
            },
        })

    def test_default_tuning_thresholds(self):
        from ivfc_agent.config import AgentConfig

        layer = SafetyLayer()
        self.assertEqual(layer.config.ttc_threshold, 0.8)
        self.assertEqual(layer.config.dynamic_closing_min, 2.0)
        cfg = AgentConfig.from_env()
        self.assertEqual(cfg.safety.ttc_threshold, 0.8)
        self.assertEqual(cfg.safety.dynamic_closing_min, 2.0)

    def test_same_speed_following_does_not_intervene(self):
        # 同速前车 30m：雷达速度≈0，距离也远，安全层完全不介入。
        layer = SafetyLayer()
        control = layer(self._radar_request(30.0, 0.0, speed=8.0), _proposed(), None)
        _assert_legal(self, control)
        self.assertEqual(control['brake'], 0.0)
        self.assertEqual(control['throttle'], 0.9)
        self.assertFalse(layer.applied)

        # 同速跟车：LiDAR 簇为车辆形状，即使 TTC=0.75s 也不触发 AEB。
        # 距离 6m 在前视走廊（5m）之外，因此也不应触发走廊减速。
        layer = SafetyLayer()
        request = _request(
            lidar_ego=self._vehicle_points(6.0), simulation_time=0.0,
            sensors={
                'speed': {'data': np.array([8.0]), 'valid': True},
                'radar_front': {
                    'data': np.array([[6.0, 0.0, 0.0, 0.0]], dtype=np.float32),
                    'valid': True,
                },
            },
        )
        control = layer(request, _proposed(), None)
        self.assertEqual(control['brake'], 0.0)
        self.assertEqual(layer.last_telemetry['obstacle_kind'], 'dynamic')
        self.assertFalse(layer.applied)

    def test_stationary_radar_target_not_misclassified_dynamic(self):
        """静止目标的径向速度≈-ego_speed；扣除自车分量后不能判 dynamic。"""
        layer = SafetyLayer()
        control = layer(self._radar_request(15.0, -4.0, speed=4.0),
                        _proposed(), None)
        self.assertEqual(control['brake'], 0.0)
        self.assertFalse(layer.applied)
        self.assertEqual(layer.last_telemetry['obstacle_kind'], 'static')

        # 真实接近目标：raw=-8，扣除自车 -4 后 excess=-4，仍判 dynamic。
        layer = SafetyLayer()
        control = layer(self._radar_request(15.0, -8.0, speed=4.0),
                        _proposed(), None)
        self.assertEqual(layer.last_telemetry['obstacle_kind'], 'dynamic')
        self.assertEqual(control['brake'], 1.0)

    def test_high_closing_dynamic_vehicle_takes_over(self):
        # 前车急刹：径向速度 -5m/s（接近 5m/s），距离 20m → AEB 接管。
        layer = SafetyLayer()
        control = layer(self._radar_request(20.0, -5.0, speed=0.0),
                        _proposed(), None)
        _assert_legal(self, control)
        self.assertEqual(control['brake'], 1.0)
        self.assertEqual(control['throttle'], 0.0)
        self.assertTrue(layer.applied)
        self.assertEqual(layer.last_telemetry['reason'], 'aeb_brake')
        self.assertEqual(layer.last_telemetry['obstacle_kind'], 'dynamic')
        self.assertEqual(layer.last_telemetry['closing_speed'], 5.0)

        # 同向低速接近（1m/s < 2m/s）不触发 AEB。
        layer = SafetyLayer()
        control = layer(self._radar_request(10.0, -1.0, speed=8.0),
                        _proposed(), None)
        self.assertEqual(control['brake'], 0.0)
        self.assertFalse(layer.applied)

    def test_radar_mixed_targets_use_nearest_velocity(self):
        """走廊外回波不得使最近目标的速度取错索引。"""
        layer = SafetyLayer()
        request = _request(simulation_time=0.0, sensors={
            'speed': {'data': np.array([0.0]), 'valid': True},
            'radar_front': {
                'data': np.array([
                    [2.0, 0.0, 1.5, -9.0],   # 方位角在走廊外，必须忽略
                    [20.0, 0.0, 0.0, -5.0],  # 走廊内最近目标
                ], dtype=np.float32),
                'valid': True,
            },
        })
        control = layer(request, _proposed(), None)
        self.assertEqual(control['brake'], 1.0)
        self.assertEqual(layer.last_telemetry['obstacle_distance'], 20.0)
        self.assertEqual(layer.last_telemetry['closing_speed'], 5.0)

    def test_ttc_threshold_0_8_seconds(self):
        # TTC=1.0s：大于 0.8s（含静态余量 0.1s）不刹车。
        layer = SafetyLayer()
        far = _request(lidar_ego=_obstacle_points(10.0), simulation_time=0.0,
                       **_speed(10.0))
        control = layer(far, _proposed(), None)
        self.assertEqual(control['brake'], 0.0)
        self.assertAlmostEqual(layer.last_telemetry['ttc'], 1.0, places=3)
        self.assertFalse(layer.applied)

        # TTC=0.6s：小于 0.8s 全力刹车。
        layer = SafetyLayer()
        near = _request(lidar_ego=_obstacle_points(6.0), simulation_time=0.0,
                        **_speed(10.0))
        control = layer(near, _proposed(), None)
        _assert_legal(self, control)
        self.assertEqual(control['brake'], 1.0)
        self.assertEqual(layer.last_telemetry['reason'], 'ttc_brake')
        self.assertAlmostEqual(layer.last_telemetry['ttc'], 0.6, places=3)

    def test_dynamic_aeb_min_ttc_env_guard(self):
        """可选 env：只在 TTC 窗口之外提前 AEB；默认 0 表示不限制。"""
        os.environ['IVFC_DYNAMIC_AEB_MIN_TTC'] = '2.0'
        layer = SafetyLayer()
        control = layer(self._radar_request(10.0, -10.0, speed=0.0),
                        _proposed(), None)
        self.assertEqual(control['brake'], 0.0)  # TTC=1.0s，未到提前门限
        self.assertNotIn(layer.last_telemetry['reason'], ('ttc_brake', 'aeb_brake'))

        layer = SafetyLayer()
        control = layer(self._radar_request(6.0, -10.0, speed=0.0),
                        _proposed(), None)
        self.assertEqual(control['brake'], 1.0)  # TTC=0.6s，0.8s 阈值生效
        self.assertEqual(layer.last_telemetry['reason'], 'ttc_brake')

    def test_hazard_clear_releases_brake_immediately(self):
        """危险消失后立即放行：不保留迟滞锁存，避免远处静态障碍把车锁死。"""
        layer = SafetyLayer()
        hazard = _request(lidar_ego=_obstacle_points(4.0), simulation_time=0.0,
                          **_speed(8.0))
        clear = _request(simulation_time=1.0, **_speed(8.0))

        self.assertEqual(layer(hazard, _proposed(), None)['brake'], 1.0)
        control = layer(clear, _proposed(), None)
        self.assertEqual(control['brake'], 0.0)  # 危险消失立即释放
        self.assertEqual(control['throttle'], 0.9)
        self.assertFalse(layer.applied)
        self.assertFalse(layer.last_telemetry.get('hysteresis', False))

    def test_hysteresis_release_when_speed_data_missing(self):
        """没有速度遥测时不能把“不知道车速”误当成“停车”而一直刹车。"""
        layer = SafetyLayer()
        hazard = _request(lidar_ego=_obstacle_points(4.0), simulation_time=0.0,
                          **_speed(8.0))
        self.assertEqual(layer(hazard, _proposed(), None)['brake'], 1.0)
        control = layer(_request(simulation_time=1.6), _proposed(), None)
        self.assertEqual(control['brake'], 0.0)
        self.assertIsNone(layer.last_telemetry['speed'])

    def test_static_obstacle_vs_dynamic_vehicle(self):
        # 非车辆形状的静态簇：按距离/车速算 TTC，0.8s 内刹车。
        layer = SafetyLayer()
        control = layer(_request(lidar_ego=_obstacle_points(6.0),
                                 simulation_time=0.0, **_speed(8.0)),
                        _proposed(), None)
        self.assertEqual(control['brake'], 1.0)
        self.assertEqual(layer.last_telemetry['obstacle_kind'], 'static')

        # 车辆形状簇：识别为动态目标，同速时不刹车。
        layer = SafetyLayer()
        control = layer(_request(lidar_ego=self._vehicle_points(6.0),
                                 simulation_time=0.0, **_speed(8.0)),
                        _proposed(), None)
        self.assertEqual(control['brake'], 0.0)
        self.assertEqual(layer.last_telemetry['obstacle_kind'], 'dynamic')

        # 雷达径向速度显著：识别为动态车辆，高接近速度触发 AEB。
        layer = SafetyLayer()
        control = layer(self._radar_request(6.0, -5.0, speed=0.0),
                        _proposed(), None)
        self.assertEqual(control['brake'], 1.0)
        self.assertEqual(layer.last_telemetry['obstacle_kind'], 'dynamic')

    def test_no_double_brake_when_model_already_braking(self):
        layer = SafetyLayer()
        request = _request(lidar_ego=_obstacle_points(4.0), simulation_time=0.0,
                           **_speed(8.0))
        proposed = _proposed(throttle=0.7, brake=0.9)
        control = layer(request, proposed, None)
        _assert_legal(self, control)
        self.assertEqual(control['brake'], 0.9)  # 不叠加到 1.0
        self.assertEqual(control['throttle'], 0.7)  # 保留模型原输出
        self.assertEqual(control['steer'], 0.35)
        self.assertTrue(layer.last_telemetry['already_braking'])
        self.assertFalse(layer.applied)
        self.assertIn('already_braking', layer.last_telemetry['reasons'])

        # 模型刹车量低于阈值时仍允许安全层覆盖。
        layer = SafetyLayer()
        control = layer(request, _proposed(brake=0.5), None)
        self.assertEqual(control['brake'], 1.0)
        self.assertTrue(layer.applied)
        self.assertFalse(layer.last_telemetry['already_braking'])

    def test_env_overrides_are_backward_compatible(self):
        os.environ.update(
            IVFC_TTC_THRESHOLD='1.5',
            IVFC_DYNAMIC_CLOSING_MIN='3.0',
            IVFC_ALREADY_BRAKE_THRESHOLD='0.6',
        )
        layer = SafetyLayer()
        self.assertEqual(layer.config.ttc_threshold, 1.5)
        self.assertEqual(layer.config.dynamic_closing_min, 3.0)
        self.assertEqual(layer.config.already_brake_threshold, 0.6)
        # 覆盖后行为随 env 变化：TTC=1.0s 现在会触发刹车。
        control = layer(_request(lidar_ego=_obstacle_points(10.0),
                                 simulation_time=0.0, **_speed(10.0)),
                        _proposed(), None)
        self.assertEqual(control['brake'], 1.0)

    def test_new_scenarios_keep_five_native_fields(self):
        layer = SafetyLayer()
        requests = (
            self._radar_request(20.0, -5.0, speed=0.0, t=0.0),
            _request(lidar_ego=self._vehicle_points(4.0), simulation_time=0.1,
                     **_speed(8.0)),
            _request(simulation_time=0.2, **_speed(0.0)),
        )
        for request in requests:
            control = layer(request, _proposed(brake=0.9), None)
            _assert_legal(self, control)
            for key in ('throttle', 'brake', 'steer'):
                self.assertIs(type(control[key]), float)
            for key in ('reverse', 'hand_brake'):
                self.assertIs(type(control[key]), bool)


    def test_radar_only_static_clutter_is_suppressed_beyond_old_limits(self):
        """8-15 点雷达静态杂波（S6/S7 常见）和 4.22m 静态点不得触发 TTC 硬刹。"""
        layer = SafetyLayer()
        # 12 个雷达静态点（车辆静止目标速度匹配：raw=-speed）
        rows = [[2.5, 0.0, 0.0, -4.0] for _ in range(12)]
        req = _request(sensors={
            'speed': {'data': np.array([4.0]), 'valid': True},
            'radar_front': {'data': np.array(rows, dtype=np.float32), 'valid': True},
        })
        control = layer(req, _proposed(), None)
        self.assertEqual(control['brake'], 0.0)
        self.assertFalse(layer.applied)
        self.assertIsNone(layer.last_telemetry['ttc'])

        # 4.22m 附近 1-2 点静态回波同样抑制（旧实现上界 4.2m 恰好漏放）
        layer = SafetyLayer()
        rows = [[4.22, 0.0, 0.0, -4.8], [4.23, 0.0, 0.0, -4.8]]
        req = _request(sensors={
            'speed': {'data': np.array([4.8]), 'valid': True},
            'radar_front': {'data': np.array(rows, dtype=np.float32), 'valid': True},
        })
        control = layer(req, _proposed(), None)
        self.assertEqual(control['brake'], 0.0)
        self.assertFalse(layer.applied)

        # 超密集雷达静态回波（>=32 点）仍保留 TTC 保护
        layer = SafetyLayer()
        rows = [[2.5, 0.0, 0.0, -4.0] for _ in range(40)]
        req = _request(sensors={
            'speed': {'data': np.array([4.0]), 'valid': True},
            'radar_front': {'data': np.array(rows, dtype=np.float32), 'valid': True},
        })
        control = layer(req, _proposed(), None)
        self.assertEqual(control['brake'], 1.0)
        self.assertEqual(layer.last_telemetry['reason'], 'ttc_brake')


    def test_dense_radar_only_static_is_suppressed_when_lidar_is_online(self):
        """LiDAR 在线且未确认静态障碍时，100 点雷达 static 也不得触发 TTC 硬刹。"""
        layer = SafetyLayer()
        rows = [[2.9, 0.0, 0.0, -4.8] for _ in range(100)]
        ground = np.asarray([[4.0 + 0.2 * i, 0.0, 0.0] for i in range(10)],
                            dtype=np.float32)
        req = _request(
            lidar_ego=ground,
            sensors={
                'speed': {'data': np.array([4.8]), 'valid': True},
                'radar_front': {'data': np.array(rows, dtype=np.float32),
                                'valid': True},
            })
        control = layer(req, _proposed(), None)
        self.assertEqual(control['brake'], 0.0)
        self.assertFalse(layer.applied)
        self.assertIsNone(layer.last_telemetry['ttc'])
        self.assertEqual(layer.last_telemetry['obstacle_kind'], 'static')
        self.assertEqual(layer.last_telemetry['obstacle_source'], 'radar')

    def test_radar_static_ghost_ignored_when_lidar_sees_other_range_object(self):
        """S7 pattern: dense radar static at 2.9m while LiDAR sees lead at 5m."""
        layer = SafetyLayer()
        rows = [[2.9, 0.0, 0.0, -4.8] for _ in range(45)]
        req = _request(
            lidar_ego=_obstacle_points(5.0, count=12),
            sensors={
                'speed': {'data': np.array([4.8]), 'valid': True},
                'radar_front': {'data': np.array(rows, dtype=np.float32),
                                'valid': True},
            },
        )
        control = layer(req, _proposed(), None)
        self.assertEqual(control['brake'], 0.0)
        self.assertFalse(layer.applied)
        self.assertIsNone(layer.last_telemetry['ttc'])
        self.assertEqual(layer.last_telemetry['obstacle_source'], 'radar')

        # S7 real case: radar ghost at 3.6m vs LiDAR lead at 4.2m (0.6m
        # apart) must still be suppressed; the old 1.5m band confirmed it.
        layer = SafetyLayer()
        rows = [[3.6, 0.0, 0.0, -4.8] for _ in range(45)]
        req = _request(
            lidar_ego=_obstacle_points(4.2, count=12),
            sensors={
                'speed': {'data': np.array([4.8]), 'valid': True},
                'radar_front': {'data': np.array(rows, dtype=np.float32),
                                'valid': True},
            },
        )
        control = layer(req, _proposed(), None)
        self.assertEqual(control['brake'], 0.0)
        self.assertFalse(layer.applied)
        self.assertIsNone(layer.last_telemetry['ttc'])

        # If LiDAR sees the same static obstacle at a comparable range
        # (difference <=0.5m), radar static remains a real TTC hazard.
        layer = SafetyLayer()
        rows = [[3.9, 0.0, 0.0, -4.8] for _ in range(45)]
        req = _request(
            lidar_ego=_obstacle_points(4.2, count=12),
            sensors={
                'speed': {'data': np.array([4.8]), 'valid': True},
                'radar_front': {'data': np.array(rows, dtype=np.float32),
                                'valid': True},
            },
        )
        control = layer(req, _proposed(), None)
        self.assertEqual(control['brake'], 1.0)
        self.assertTrue(layer.applied)
        self.assertIn('ttc_brake', layer.last_telemetry['reasons'])


class TestSafetyLayerDelayCompensation(unittest.TestCase):
    """news8 延迟观测补偿：只对 news8- 生效，其它 task_id 行为不变。"""

    def setUp(self):
        self._old_flag = os.environ.pop('IVFC_SAFETY_LAYER', None)

    def tearDown(self):
        os.environ.pop('IVFC_SAFETY_LAYER', None)
        if self._old_flag is not None:
            os.environ['IVFC_SAFETY_LAYER'] = self._old_flag

    def test_lidar_age_shrinks_gap_and_triggers_brake(self):
        layer = SafetyLayer()
        age = 0.783
        speed = 4.72
        req = _request(
            lidar_ego=_obstacle_points(6.0), simulation_time=10.0,
            speed=speed, task_id='news8-0137-navigation',
            lidar_age=age, front_age=age,
            sensor_ages={'lidar': age, 'front': age},
        )
        control = layer(req, _proposed(), None)
        _assert_legal(self, control)
        self.assertEqual(control['brake'], 1.0)
        self.assertEqual(layer.last_telemetry['reason'], 'ttc_brake')
        comp = speed * age
        self.assertAlmostEqual(layer.last_telemetry['delay_compensation_m'],
                               comp, places=2)
        self.assertAlmostEqual(layer.last_telemetry['obstacle_distance_raw'],
                               6.0, places=2)
        self.assertAlmostEqual(layer.last_telemetry['obstacle_distance'],
                               6.0 - comp, places=2)
        self.assertAlmostEqual(layer.last_telemetry['lidar_age_s'], age,
                               places=3)

        # 同一组数据在 S7/S1 下不启用延迟补偿，6m 远未到 TTC 阈值。
        for task_id in ('S7-0057-navigation', 'S1-0032-navigation'):
            plain = SafetyLayer()
            req_other = dict(req, task_id=task_id)
            control_other = plain(req_other, _proposed(), None)
            self.assertEqual(control_other['brake'], 0.0)
            self.assertFalse(plain.applied)
            self.assertEqual(plain.last_telemetry['delay_compensation_m'], 0.0)
            self.assertAlmostEqual(plain.last_telemetry['obstacle_distance'],
                                   6.0, places=2)

    def test_radar_age_compensation_uses_ego_motion(self):
        layer = SafetyLayer()
        age = 0.783
        speed = 4.72
        gap = 7.0
        # 静态目标径向速度≈-speed；用 40 点避免雷达-only 静态杂波过滤。
        radar_ego = np.tile(np.array(
            [[EGO_FRONT_X + gap, 0.0, 1.0, -speed]], np.float32), (40, 1))
        req = _request(
            simulation_time=10.0, speed=speed, radar_ego=radar_ego,
            task_id='news8-0137-navigation', radar_age=age,
            sensor_ages={'radar_front': age},
        )
        control = layer(req, _proposed(), None)
        self.assertEqual(control['brake'], 1.0)
        self.assertEqual(layer.last_telemetry['reason'], 'ttc_brake')
        self.assertAlmostEqual(layer.last_telemetry['delay_compensation_m'],
                               speed * age, places=2)
        self.assertAlmostEqual(layer.last_telemetry['obstacle_distance'],
                               gap - speed * age, places=2)

        plain = SafetyLayer()
        control_other = plain(
            dict(req, task_id='S7-0057-navigation'), _proposed(), None)
        self.assertEqual(control_other['brake'], 0.0)
        self.assertFalse(plain.applied)
        self.assertAlmostEqual(plain.last_telemetry['obstacle_distance'],
                               gap, places=2)

    def test_raw_sensor_timestamp_fallback_for_news8(self):
        layer = SafetyLayer()
        req = _request(
            lidar_ego=_obstacle_points(7.0), simulation_time=10.0,
            speed=4.72, task_id='news8-0137-navigation',
            sensors={'lidar': {'valid': True, 'timestamp': 10.0 - 0.783}},
        )
        control = layer(req, _proposed(), None)
        self.assertEqual(control['brake'], 1.0)
        self.assertAlmostEqual(layer.last_telemetry['lidar_age_s'], 0.783,
                               places=3)


if __name__ == '__main__':
    unittest.main()
