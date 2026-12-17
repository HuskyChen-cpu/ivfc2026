# -*- coding: utf-8 -*-
"""框架核心模块的合成单元测试（无需 CARLA / Docker / torch）。"""
import math
import os
import sys
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_EXAMPLES = os.path.dirname(os.path.dirname(_HERE))
if _EXAMPLES not in sys.path:
    sys.path.insert(0, _EXAMPLES)

from ivfc_agent.bev import LidarBEVBuilder  # noqa: E402
from ivfc_agent.config import ControlSettings  # noqa: E402
from ivfc_agent.contracts import (  # noqa: E402
    BEVConfig, EgoState, ModelInput, Observation,
)
from ivfc_agent.controller import TrajectoryController  # noqa: E402
from ivfc_agent.ego_state import EgoStateEstimator  # noqa: E402
from ivfc_agent.geometry import (  # noqa: E402
    ego_to_world, sensor_to_ego, transform_points, wrap_angle, world_to_ego,
)
from ivfc_agent.models.factory import create_backend  # noqa: E402
from ivfc_agent.models.rule_backend import RuleBackend  # noqa: E402
from ivfc_agent.policy import AsyncPolicy  # noqa: E402
from ivfc_agent.radar import RadarBEVBuilder, RadarFusion  # noqa: E402
from ivfc_agent.route import RouteTracker  # noqa: E402
from ivfc_agent.sensors import SensorRegistry, decode_observation, resize_rgb  # noqa: E402


class FakeModelSettings:
    backend = 'rule'
    warmup_steps = 0
    model_period_steps = 1
    fallback_on_error = True
    max_consecutive_errors = 3


def _navigation():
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


def _settings():
    class S:
        camera_ids = ('front',)
        radar_ids = ()
        max_sensor_age = 0.5
        max_gps_age = 1.0
        model_image_size = (512, 256)
    return S()


class TestGeometry(unittest.TestCase):
    def test_world_ego_roundtrip(self):
        pts = np.array([[10.0, 2.0], [-3.0, 7.0]])
        for yaw in (0.0, 0.7, -1.2):
            ego = world_to_ego(pts, 5.0, -2.0, yaw)
            back = ego_to_world(ego, 5.0, -2.0, yaw)
            np.testing.assert_allclose(back, pts, atol=1e-9)

    def test_transform_points(self):
        src, dst = (1.0, 2.0, 0.5), (3.0, -1.0, -0.3)
        ego = np.array([[5.0, 1.0]])
        out = transform_points(ego, src, dst)
        np.testing.assert_allclose(out, world_to_ego(ego_to_world(ego, *src), *dst), atol=1e-9)

    def test_sensor_to_ego_matches_carla_calibration(self):
        spec = {'x': -0.4498847, 'y': 0.0, 'z': 1.8067544,
                'pitch': -1.3883758, 'yaw': -0.1246927, 'roll': 0.3381263}
        local = np.array([[1.0, 0.0, 0.0]])
        out = sensor_to_ego(local, spec)
        expected = np.array([0.5498194, -0.0021757, 1.7825250])
        np.testing.assert_allclose(out[0], expected, atol=1e-5)

    def test_wrap_angle(self):
        self.assertAlmostEqual(wrap_angle(2.5 * math.pi), 0.5 * math.pi)


class TestSensors(unittest.TestCase):
    def test_bgra_to_rgb(self):
        registry = SensorRegistry([{'id': 'front', 'type': 'sensor.camera.rgb'}])
        bgra = np.zeros((32, 32, 4), np.uint8)
        bgra[..., 0], bgra[..., 1], bgra[..., 2], bgra[..., 3] = 10, 20, 30, 255
        req = {'simulation_time': 0.05, 'frame_id': 1,
               'sensors': {'front': {'data': bgra, 'valid': True,
                                     'frame_id': 1, 'timestamp': 0.05}}}
        obs = decode_observation(req, registry, _settings())
        np.testing.assert_array_equal(obs.cameras['front'][0, 0], [30, 20, 10])
        self.assertEqual(obs.cameras['front'].shape, (32, 32, 3))

    def test_invalid_camera(self):
        registry = SensorRegistry([{'id': 'front', 'type': 'sensor.camera.rgb'}])
        req = {'simulation_time': 0.05, 'frame_id': 1,
               'sensors': {'front': {'data': None, 'valid': False}}}
        obs = decode_observation(req, registry, _settings())
        self.assertNotIn('front', obs.cameras)

    def test_stale_sample_age_and_flag_are_decoded(self):
        registry = SensorRegistry([
            {'id': 'front', 'type': 'sensor.camera.rgb'},
            {'id': 'lidar', 'type': 'sensor.lidar.ray_cast'},
            {'id': 'radar_front', 'type': 'sensor.radar.ray_cast'},
            {'id': 'speed', 'type': 'sensor.speedometer'},
        ])

        class S:
            camera_ids = ('front',)
            radar_ids = ('radar_front',)
            max_sensor_age = 0.5
            max_gps_age = 1.0
            model_image_size = (512, 256)

        now = 10.0
        age = 0.783
        bgra = np.zeros((32, 32, 4), np.uint8)
        bgra[..., 2] = 30
        bgra[..., 3] = 255
        lidar = np.tile(np.array([[8.0, 0.0, 1.0, 0.5]], np.float32), (8, 1))
        radar = np.array([[9.0, 0.0, 0.0, -4.72]], np.float32)
        delayed = {
            'valid': True, 'frame_id': 184, 'timestamp': now - age,
            'stale': 1, 'delivery_frame_id': 200, 'delivery_timestamp': now,
        }
        req = {
            'simulation_time': now, 'frame_id': 200,
            'sensors': {
                'front': dict(delayed, data=bgra),
                'lidar': dict(delayed, data=lidar),
                'radar_front': dict(delayed, data=radar),
                'speed': {'data': np.array([4.72]), 'valid': True,
                          'frame_id': 200, 'timestamp': now},
            },
        }
        obs = decode_observation(req, registry, S())
        self.assertTrue(obs.stale)
        self.assertTrue(obs.lidar_valid)
        self.assertIn('front', obs.cameras)
        self.assertIn('radar_front', obs.radars)
        for sid in ('front', 'lidar', 'radar_front'):
            sample = obs.sensor_samples[sid]
            self.assertTrue(sample.valid)
            self.assertTrue(sample.stale)
            self.assertAlmostEqual(sample.age, age, places=3)
        self.assertFalse(obs.sensor_samples['speed'].stale)
        self.assertAlmostEqual(obs.sensor_samples['speed'].age, 0.0, places=6)

        # timestamp 缺失时用 delivery_frame_id - frame_id 推算年龄。
        req['sensors']['lidar'].pop('timestamp')
        obs2 = decode_observation(req, registry, S())
        self.assertAlmostEqual(
            obs2.sensor_samples['lidar'].age, 16 * 0.05, places=3)
        self.assertTrue(obs2.sensor_samples['lidar'].stale)

    def test_resize(self):
        out = resize_rgb(np.zeros((100, 200, 3), np.uint8), (512, 256))
        self.assertEqual(out.shape, (256, 512, 3))


class TestRouteEgo(unittest.TestCase):
    def test_route_and_ego_state(self):
        route = RouteTracker(_navigation())
        self.assertAlmostEqual(route.route_length, 40.0)
        state = EgoState(0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.05, True, 0, 0.0, None)
        ego_route = route.ego_route(state)
        self.assertGreater(len(ego_route), 10)
        np.testing.assert_allclose(ego_route[0], [0.0, 0.0], atol=1e-6)
        near, far = route.target_points(state)
        self.assertLess(near[0], far[0])
        estimator = EgoStateEstimator(_settings(), route)
        obs = Observation(1, 0.05, 0.05, gps=np.array([0.0, 0.0, 0.0]), gps_valid=True,
                          speed=1.0, imu=np.array([0, 0, 0, 0, 0, 0, math.pi / 2]),
                          imu_valid=True, speed_valid=True)
        fused = estimator.update(obs, route)
        self.assertTrue(fused.valid)
        self.assertEqual(estimator.features(fused).shape, (17,))


class TestBEVRadar(unittest.TestCase):
    def test_lidar_bev(self):
        cfg = BEVConfig()
        builder = LidarBEVBuilder(cfg)
        bev = builder.build(np.array([[10.0, 0.0, 1.0]], np.float32))
        self.assertEqual(bev.shape, (1, 256, 256))
        self.assertEqual(bev.dtype, np.float32)
        self.assertGreater(np.count_nonzero(bev), 0)
        empty = builder.build(np.zeros((0, 4), np.float32))
        self.assertEqual(np.count_nonzero(empty), 0)

    def test_radar_fusion_identity(self):
        cfg = BEVConfig()
        lidar = np.ones((1, 256, 256), np.float32)
        radar = np.zeros((2, 256, 256), np.float32)
        np.testing.assert_array_equal(RadarFusion(0.0).fuse(lidar, radar), lidar)
        self.assertEqual(RadarBEVBuilder(cfg).build({}).shape, (2, 256, 256))


class TestControlPolicy(unittest.TestCase):
    def test_controller_straight(self):
        route = np.array([[i * 0.5, 0.0] for i in range(40)], np.float32)
        traj = np.array([[1.5, 0.0], [3.0, 0.0], [4.5, 0.0],
                         [6.0, 0.0], [7.5, 0.0], [9.0, 0.0]], np.float32)
        c = TrajectoryController(ControlSettings()).control(route, traj, 0.0, 0.05)
        self.assertGreater(c['throttle'], 0.0)
        self.assertLess(abs(c['steer']), 0.05)
        self.assertTrue(TrajectoryController(ControlSettings()).control(
            np.zeros((0, 2)), traj, 0.0, 0.05)['brake'] >= 0.99)

    def test_min_target_speed_escapes_low_speed_but_keeps_stop(self):
        route = np.array([[i * 0.5, 0.0] for i in range(40)], np.float32)
        slow = np.array([[0.15 * (i + 1), 0.0] for i in range(6)], np.float32)
        settings = ControlSettings(min_target_speed=2.5)
        ctrl = TrajectoryController(settings).control(route, slow, 0.0, 0.05)
        self.assertGreater(ctrl['throttle'], 0.0)
        self.assertEqual(ctrl['brake'], 0.0)
        # 真停车（轨迹全 0）不能被下限覆盖，仍要能刹停；舒适控制器按
        # jerk 限制渐进建立制动力，不再首帧立刻 0.2 硬刹。
        stop = np.zeros((6, 2), np.float32)
        tc = TrajectoryController(settings)
        v = 0.5
        saw_brake = False
        for _ in range(30):
            ctrl = tc.control(route, stop, v, 0.05)
            if ctrl['brake'] > 0.0:
                saw_brake = True
            v = max(0.0, v - float(ctrl['brake']) * 6.0 * 0.05)
        self.assertTrue(saw_brake)
        self.assertLess(v, 0.15)

    def test_factory(self):
        self.assertIsInstance(create_backend(FakeModelSettings()), RuleBackend)

    def test_automot_loader_missing_paths(self):
        from ivfc_agent.contracts import BackendUnavailable
        from ivfc_agent.models.automot_loader import load_automot

        class Settings:
            automot_src = '/nonexistent/automot_src'
            automot_model_path = '/nonexistent/weights'
            qwen3vl_path = '/nonexistent/weights'
            device = 'cuda:0'
            max_num_tokens = 16384

        with self.assertRaises(BackendUnavailable):
            load_automot(Settings())

    def test_rule_backend_stops_near_destination(self):
        route = np.array([[i * 0.5, 0.0] for i in range(40)], np.float32)
        backend = RuleBackend()
        near = ModelInput(0, 0.05, route_ego=route, remaining_distance=0.4,
                          ego_pose=(0, 0, 0))
        pred = backend.infer(near)
        np.testing.assert_allclose(pred.traj, 0.0)
        self.assertEqual(pred.meta['target_speed'], 0.0)
        far = ModelInput(0, 0.05, route_ego=route, remaining_distance=50.0,
                         ego_pose=(0, 0, 0))
        self.assertGreater(backend.infer(far).meta['target_speed'], 1.0)

    def test_safety_ignores_ground_points(self):
        from ivfc_agent.safety_layer import SafetyLayer
        layer = SafetyLayer()
        ground = np.zeros((200, 3), np.float32)
        ground[:, 0] = np.linspace(1.0, 4.0, 200)
        ground[:, 2] = 1.2  # 地面回波的 ego 系高度
        request = {
            'frame_id': 1, 'simulation_time': 0.05, 'speed': 2.0,
            'gps_valid': True, 'prediction_valid': True,
            'lidar_ego': ground,
        }
        proposed = {'throttle': 0.3, 'brake': 0.0, 'steer': 0.0,
                    'reverse': False, 'hand_brake': False}
        layer(request, proposed, None)
        self.assertFalse(layer.applied)
        obstacle = ground.copy()
        # 2.465m 是自车前保险杠在 ego 系的 x；障碍必须放在保险杠之外，
        # 否则会被「自车足迹内点」过滤掉（1.001m 机盖点回归的同一逻辑）。
        obstacle[:20, 0] = np.linspace(3.0, 3.5, 20)
        obstacle[:20, 2] = 2.2  # 高出地面 1 m 的障碍物
        request['lidar_ego'] = obstacle
        control2 = layer(request, proposed, None)
        self.assertTrue(layer.applied)
        self.assertGreaterEqual(control2['brake'], 0.5)

    def test_policy_fallback(self):
        route = np.array([[i * 0.5, 0.0] for i in range(40)], np.float32)

        class BadBackend:
            name = 'bad'
            def infer(self, _):
                raise RuntimeError('boom')
            def close(self):
                pass

        ego = EgoState(0, 0, 0, 0, 0.0, 0, 0, 0.05, True, 0, 0.0, None)
        mi = ModelInput(0, 0.05, target_point=np.array([10.0, 0.0]),
                        next_target_point=np.array([20.0, 0.0]),
                        route_ego=route, ego_pose=(0, 0, 0))
        policy = AsyncPolicy(BadBackend(), TrajectoryController(ControlSettings()),
                             None, FakeModelSettings(),
                             ControlSettings())
        control, tele = policy.step(mi, ego, Observation(1, 0.05, 0.05), None, 0.05)
        self.assertIn('throttle', control)
        self.assertTrue(tele['degraded'])
        self.assertEqual(tele['source'], 'rule')

    def test_permanent_fallback_keeps_inferring(self):
        """连续失败后永久切 rule，但每个周期仍要更新缓存轨迹。"""
        route = np.array([[i * 0.5, 0.0] for i in range(40)], np.float32)

        class BadBackend:
            name = 'bad'
            def infer(self, _):
                raise RuntimeError('boom')
            def close(self):
                pass

        class Settings(FakeModelSettings):
            max_consecutive_errors = 2
            model_period_steps = 2

        policy = AsyncPolicy(BadBackend(), TrajectoryController(ControlSettings()),
                             None, Settings(),
                             ControlSettings())
        ego = EgoState(0, 0, 0, 0, 0.0, 0, 0, 0.05, True, 0, 0.0, None)
        obs = Observation(1, 0.05, 0.05, gps_valid=True, gps=np.array([0, 0, 0]))
        last_ts = -1.0
        for i in range(8):
            ts = i * 0.05
            mi = ModelInput(i, ts, route_ego=route, ego_pose=(0, 0, 0),
                            target_point=np.array([10.0, 0.0]),
                            next_target_point=np.array([20.0, 0.0]))
            control, tele = policy.step(mi, ego, obs, None, 0.05)
            self.assertIn('throttle', control)
            if policy._permanent_fallback:
                self.assertEqual(policy.backend.name, 'rule')
            if policy._prediction is not None:
                self.assertGreaterEqual(policy._prediction.timestamp, last_ts)
                last_ts = policy._prediction.timestamp
        self.assertTrue(policy._permanent_fallback)
        self.assertEqual(policy.backend.name, 'rule')


if __name__ == '__main__':
    unittest.main()
