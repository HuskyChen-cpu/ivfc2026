# -*- coding: utf-8 -*-
"""Unified SafetyLayer tests after removing official duplicates.

Kept rules: input validity (GPS/prediction), TTC/AEB, cone emergency,
front corridor. Removed: red light, creep, stuck reverse, 12m/s speed limit
(official ParkingEscape + 35km/h live in the official control path).
"""
from __future__ import annotations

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

from ivfc_agent.safety_layer import SafetyLayer  # noqa: E402
from ivfc_agent.safety_trace import SafetyTraceLogger  # noqa: E402


def _control():
    return {
        'throttle': 0.8,
        'brake': 0.0,
        'steer': 0.2,
        'reverse': False,
        'hand_brake': False,
    }


def _request(**kwargs):
    request = {
        'frame_id': 42,
        'simulation_time': 12.5,
        'speed': 0.0,
        'sensors': {},
        'task': {},
    }
    request.update(kwargs)
    return request


EGO_FRONT_X = 2.465  # MKZ 前保险杠在 ego 系 x 的位置


def _pole(x=1.5, y=0.0, z=1.2, count=8):
    """x 是保险杠前 gap；换算成 ego 系原始坐标。"""
    x = EGO_FRONT_X + x
    rows = [[x + 0.05 * i, 0.9, 0.0] for i in range(4)]
    rows += [[x + 0.02 * i, y, z] for i in range(count)]
    return np.asarray(rows, dtype=np.float32)


class TestUnifiedSafety(unittest.TestCase):
    def test_gps_invalid_stops(self):
        layer = SafetyLayer()
        control = layer(_request(gps_valid=False, gps_age=20.0), _control(), None)
        self.assertEqual(control['brake'], 1.0)
        self.assertIn('gps_invalid', layer.last_telemetry['reasons'])

    def test_prediction_stale_stops(self):
        layer = SafetyLayer()
        control = layer(_request(prediction_valid=False, prediction_age=2.0),
                        _control(), None)
        self.assertEqual(control['brake'], 1.0)
        self.assertIn('prediction_stale', layer.last_telemetry['reasons'])

    def test_trace_is_non_intrusive_and_has_timeline_fields(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, 'safety_trace.jsonl')
            logger = SafetyTraceLogger(path=path, episode_id='ep-test', enabled=True)
            traced = SafetyLayer()
            traced.set_trace_logger(logger)
            request = _request(speed=2.0, lidar_ego=None)
            traced_control = traced(request, _control(), None)
            logger.close()

            plain = SafetyLayer()
            plain_control = plain(request, _control(), None)

            self.assertEqual(traced_control, plain_control)
            with open(path, encoding='utf-8') as fh:
                rows = [json.loads(line) for line in fh if line.strip()]
            self.assertEqual(len(rows), 1)
            row = rows[0]
            self.assertEqual(row['schema'], 'ivfc_safety_trace_v1')
            self.assertEqual(row['frame_id'], 42)
            self.assertEqual(row['simulation_time'], 12.5)
            self.assertEqual(row['episode_id'], 'ep-test')
            self.assertEqual(row['decision']['control'], plain_control)
            self.assertIn('fixed_corridor_would_brake', row['shadow'])

    def test_trace_write_failure_does_not_change_control(self):
        with tempfile.TemporaryDirectory() as tmp:
            logger = SafetyTraceLogger(path=tmp, enabled=True)
            layer = SafetyLayer()
            layer.set_trace_logger(logger)
            control = layer(_request(speed=2.0), _control(), None)
            self.assertEqual(control['brake'], 0.0)
            logger.close()

    def test_parking_escape_yields_static_safety(self):
        layer = SafetyLayer({'emergency_brake_distance': 2.5})
        request = _request(lidar_ego=_pole(1.5), parking={'active': True})
        control = layer(request, _control(), None)
        self.assertEqual(control['brake'], 0.0)
        self.assertFalse(layer.applied)
        self.assertTrue(layer.last_telemetry['safety_yielded_to_parking'])
        # 没有 parking 时同一个障碍必须触发 emergency。
        layer2 = SafetyLayer({'emergency_brake_distance': 2.5})
        control2 = layer2(_request(lidar_ego=_pole(1.5)), _control(), None)
        self.assertEqual(control2['brake'], 1.0)
        self.assertTrue(layer2.applied)

    def test_official_35kmh_speed_limit(self):
        from ivfc_agent.models.automot_agent_backend import AutomotAgentBackend
        throttle, brake = AutomotAgentBackend.apply_official_speed_limit(
            10.0, 0.7, False)  # 36 km/h
        self.assertEqual(throttle, 0.0)
        self.assertTrue(brake)
        throttle, brake = AutomotAgentBackend.apply_official_speed_limit(
            9.0, 0.7, False)   # 32.4 km/h
        self.assertEqual(throttle, 0.7)
        self.assertFalse(brake)

    def test_radar_ego_removes_front_mount_bias(self):
        layer = SafetyLayer()
        raw = {'sensors': {'radar_front': {
            'data': np.array([[6.0, 0.0, 0.0, -8.0]], np.float32),
            'valid': True}}}
        req = _request(speed=8.0, **raw)
        control = layer(req, _control(), None)
        self.assertEqual(control['brake'], 1.0)  # raw 6m / 8m/s = 0.75s

        layer2 = SafetyLayer()
        req2 = _request(
            speed=8.0,
            **raw,
            # ego 系原始 x = 保险杠 2.465m + 8m gap。
            radar_ego=np.array([[10.465, 0.0, 1.0, -8.0]], np.float32),
        )
        control2 = layer2(req2, _control(), None)
        self.assertEqual(control2['brake'], 0.0)  # gap 8m / 8m/s = 1.0s

    def test_official_speed_limit_can_be_disabled_for_ab(self):
        from ivfc_agent.models.automot_agent_backend import AutomotAgentBackend
        os.environ['IVFC_OFFICIAL_SPEED_LIMIT'] = '0'
        try:
            throttle, brake = AutomotAgentBackend.apply_official_speed_limit(
                10.0, 0.7, False)  # 36 km/h
        finally:
            os.environ.pop('IVFC_OFFICIAL_SPEED_LIMIT', None)
        self.assertEqual(throttle, 0.7)
        self.assertFalse(brake)


if __name__ == '__main__':
    unittest.main()


class TestRadarStaticClutter(unittest.TestCase):
    def _radar(self, count=2, depth=5.0):
        # columns depth, altitude, azimuth, velocity (receding=positive)
        rows = []
        for i in range(count):
            rows.append([depth + 0.05 * i, 0.0, 0.01 * i, -4.0])
        return np.asarray(rows, dtype=np.float32)

    def test_sparse_radar_static_clutter_ignored(self):
        layer = SafetyLayer()
        settings = layer.config
        # Transform places the radar returns ~2.5m ahead of the bumper.
        spec = {'x': 2.0184, 'y': 0.0, 'z': 0.4665, 'yaw': 0.0,
                'pitch': 0.0, 'roll': 0.0}
        request = _request(
            speed=4.0,
            radar_ego=__import__('ivfc_agent.radar', fromlist=['RadarBEVBuilder'])
            .RadarBEVBuilder(__import__('ivfc_agent.config', fromlist=['AgentConfig']).AgentConfig().bev)
            .radar_to_ego(self._radar(count=2, depth=3.0), spec),
        )
        control = layer(request, _control(), None)
        self.assertEqual(control['brake'], 0.0)
        self.assertFalse(layer.applied)

    def test_dense_radar_static_still_brakes(self):
        layer = SafetyLayer({'ttc_threshold': 0.8, 'static_ttc_margin': 0.1})
        spec = {'x': 2.0184, 'y': 0.0, 'z': 0.4665, 'yaw': 0.0,
                'pitch': 0.0, 'roll': 0.0}
        from ivfc_agent.radar import RadarBEVBuilder
        from ivfc_agent.config import AgentConfig
        radar = RadarBEVBuilder(AgentConfig().bev).radar_to_ego(
            self._radar(count=40, depth=3.0), spec)
        request = _request(speed=4.0, radar_ego=radar)
        control = layer(request, _control(), None)
        self.assertEqual(control['brake'], 1.0)
        self.assertIn('ttc_brake', layer.last_telemetry.get('reasons', []))
        self.assertEqual(layer.last_telemetry['obstacle_kind'], 'static')
