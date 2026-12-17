# -*- coding: utf-8 -*-
"""UKF opt-in 集成测试：默认关闭不改变行为，开启后 GPS/罗盘/速度计进入融合。"""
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

from ivfc_agent.contracts import Observation  # noqa: E402
from ivfc_agent.ego_state import EgoStateEstimator  # noqa: E402
from ivfc_agent.route import RouteTracker  # noqa: E402


def _navigation():
    world = [
        {'x': 0.0, 'y': 0.0, 'yaw': 0.0, 'command': 'LANEFOLLOW'},
        {'x': 20.0, 'y': 0.0, 'yaw': 0.0, 'command': 'LANEFOLLOW'},
        {'x': 40.0, 'y': 0.0, 'yaw': 0.0, 'command': 'LANEFOLLOW'},
    ]
    gps = [
        {'lat': 0.0, 'lon': 0.0}, {'lat': 0.0, 'lon': 0.0002},
        {'lat': 0.0, 'lon': 0.0004},
    ]
    return {'routes': {'dense': {'world': world, 'gps': gps}}}


def _obs(frame, lon, speed, lat=0.0):
    return Observation(
        frame_id=frame, simulation_time=frame * 0.05, dt=0.05,
        gps=np.array([lat, lon, 0.0]),
        imu=np.array([0.0, 0.0, 0.0, 0.0, 0.0, 0.0, math.pi / 2.0]),
        speed=float(speed), gps_valid=True, imu_valid=True, speed_valid=True,
    )


class TestUKFIntegration(unittest.TestCase):
    def test_ukf_disabled_by_default(self):
        route = RouteTracker(_navigation())
        estimator = EgoStateEstimator(SimpleNamespace(use_ukf=False), route)
        state = estimator.update(_obs(1, 0.0001, 2.0), route)
        self.assertIsNone(estimator._ukf)
        self.assertTrue(math.isfinite(state.x))

    def test_ukf_opt_in_fuses_and_advances(self):
        route = RouteTracker(_navigation())
        estimator = EgoStateEstimator(SimpleNamespace(use_ukf=True), route)
        first = estimator.update(
            _obs(1, 0.0001, 2.0), route,
            control={'steer': 0.0, 'throttle': 0.5, 'brake': False})
        self.assertTrue(estimator._ukf.initialized)
        second = estimator.update(
            _obs(2, 0.0003, 3.0), route,
            control={'steer': 0.0, 'throttle': 0.5, 'brake': False})
        self.assertGreaterEqual(second.x, first.x)
        self.assertGreater(second.speed, 0.0)
        self.assertTrue(math.isfinite(second.yaw))
        self.assertTrue(np.all(np.isfinite(estimator._ukf.P)))

    def test_ukf_bias_map_suppresses_lateral_drift(self):
        route = RouteTracker(_navigation())
        settings = SimpleNamespace(use_ukf=False, drift_mode='ukf_bias_map')
        estimator = EgoStateEstimator(settings, route)
        state = None
        for i in range(20):
            # 横向漂移约 2m：路线 y=0，GPS 的 lat 偏 0.00002
            state = estimator.update(
                _obs(i + 1, 0.0001 * (i + 1), 2.0, lat=0.00002),
                route,
                control={'steer': 0.0, 'throttle': 0.5, 'brake': False})
        self.assertIsNotNone(state)
        self.assertTrue(state.drift_debug['map_used'])
        self.assertLess(abs(state.y), 0.8)
        self.assertGreater(abs(state.drift_debug['bias_xy'][1]), 0.1)



    def test_raw_dead_reckoning_continues_without_gps(self):
        route = RouteTracker(_navigation())
        estimator = EgoStateEstimator(
            SimpleNamespace(use_ukf=False, drift_mode='raw'), route)
        obs = _obs(1, 0.0001, 2.0)
        first = estimator.update(obs, route)
        last_x = first.x
        for frame in range(2, 12):
            stale = _obs(frame, 0.0001, 2.0)
            stale.gps_valid = False
            state = estimator.update(stale, route)
            self.assertGreater(state.x, last_x + 0.05)
            last_x = state.x

if __name__ == '__main__':
    unittest.main()
