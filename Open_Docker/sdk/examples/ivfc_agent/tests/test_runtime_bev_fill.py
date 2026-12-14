# -*- coding: utf-8 -*-
"""runtime 构造 ``ModelInput.ivfc_bev_grid`` 的闭环缺口测试。

全部使用合成 Step request（6V + 5R + 1L 小数组），不连工作站、不跑仿真、
不加载 13 GB 模型。覆盖：实时 6ch 构造、默认 1ch 兼容、缺模态/import 失败
降级、预计算 ``.pt`` 按 frame_id 回退。
"""
from __future__ import annotations

import os
import sys
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_EXAMPLES = os.path.dirname(os.path.dirname(_HERE))
if _EXAMPLES not in sys.path:
    sys.path.insert(0, _EXAMPLES)

from ivfc_agent import ivfc_bev as bev6  # noqa: E402
from ivfc_agent.contracts import ModelInput  # noqa: E402
from ivfc_agent.models.remote_backend import encode_model_input  # noqa: E402
from ivfc_agent.runtime import DrivingAgent  # noqa: E402

CAMERA_IDS = (
    'front', 'front_right', 'rear_right', 'rear', 'rear_left', 'front_left',
)
RADAR_IDS = (
    'radar_front', 'radar_front_left', 'radar_front_right',
    'radar_rear_left', 'radar_rear_right',
)


def _camera_spec(sid, yaw=0.0):
    """160x90 的小相机：内参显式给出，front 视线朝 ego +X。"""
    return {
        'id': sid, 'type': 'sensor.camera.rgb',
        'x': 0.0, 'y': 0.0, 'z': 1.5,
        'roll': 0.0, 'pitch': 0.0, 'yaw': yaw,
        'width': 160, 'height': 90, 'fov': 90.0,
        'intrinsic': [[80.0, 0.0, 80.0],
                      [0.0, 80.0, 45.0],
                      [0.0, 0.0, 1.0]],
    }


def _radar_spec(sid, yaw=0.0):
    return {
        'id': sid, 'type': 'sensor.other.radar',
        'x': 2.0, 'y': 0.0, 'z': 1.2,
        'roll': 0.0, 'pitch': 0.0, 'yaw': yaw,
    }


def _reset_request(case_id='S1-0001'):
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
    specs = [_camera_spec(sid, yaw=(i * 60.0))
             for i, sid in enumerate(CAMERA_IDS)]
    specs += [_radar_spec(sid, yaw=(i * 30.0))
              for i, sid in enumerate(RADAR_IDS)]
    specs += [
        {'id': 'lidar', 'type': 'sensor.lidar.ray_cast',
         'x': 0.0, 'y': 0.0, 'z': 2.5, 'yaw': 0.0},
        {'id': 'gps', 'type': 'sensor.other.gnss'},
        {'id': 'imu', 'type': 'sensor.other.imu'},
        {'id': 'speed', 'type': 'sensor.speedometer'},
    ]
    return {
        'episode_id': case_id, 'case_id': case_id,
        'simulation_dt': 0.05, 'sensors': specs,
        'navigation': {'routes': {'dense': {
            'kind': 'dense', 'point_count': 3,
            'world': world, 'gps': gps,
        }}, 'default_route': 'dense'},
        'map': {'content': '<OpenDRIVE/>', 'format': 'OpenDRIVE'},
        'task': {'instruction': 'follow the route'},
    }


def _step_request(frame=1, *, drop_camera=None):
    sensors = {}
    for sid in CAMERA_IDS:
        if sid == drop_camera:
            continue
        bgra = np.zeros((90, 160, 4), dtype=np.uint8)
        bgra[..., 0] = 10
        bgra[..., 1] = 20
        bgra[..., 2] = 200
        bgra[45:, :, 2] = 230       # 下半幅地面纹理，保证相机 BEV 非零
        bgra[..., 3] = 255
        sensors[sid] = {'data': bgra, 'valid': True,
                        'frame_id': frame, 'timestamp': frame * 0.05}
    radar = np.array([[10.0, 0.0, 0.0, 5.0]], dtype=np.float32)
    for sid in RADAR_IDS:
        sensors[sid] = {'data': radar.copy(), 'valid': True,
                        'frame_id': frame, 'timestamp': frame * 0.05}
    sensors['lidar'] = {
        'data': np.array([[10.0, 0.0, 0.0, 0.5],
                          [12.0, 1.0, 0.0, 0.5]], dtype=np.float32),
        'valid': True, 'frame_id': frame, 'timestamp': frame * 0.05,
    }
    sensors['gps'] = {'data': np.array([0.0, 0.0, 0.0]), 'valid': True,
                      'frame_id': frame, 'timestamp': frame * 0.05}
    sensors['imu'] = {'data': np.array([0.0, 0.0, 0.0, 0.0, 0.0, 0.0,
                                        np.pi / 2]),
                      'valid': True, 'frame_id': frame,
                      'timestamp': frame * 0.05}
    sensors['speed'] = {'data': np.array([0.0]), 'valid': True,
                        'frame_id': frame, 'timestamp': frame * 0.05}
    return {'frame_id': frame, 'simulation_time': frame * 0.05,
            'sensors': sensors, 'history': [], 'history_available': 0,
            'task': {'instruction': 'follow the route'}}


class _BevFillTestBase(unittest.TestCase):
    """统一环境变量与 ModelInput 捕获。"""

    env_keys = (
        'IVFC_BACKEND', 'IVFC_LOG_DIR', 'IVFC_WARMUP_STEPS',
        'IVFC_MODEL_PERIOD_STEPS', 'IVFC_PRINT_EVERY_N',
        'IVFC_CAMERA_IDS', 'IVFC_BEV_MODE', 'IVFC_BEV_PT_DIR',
        'IVFC_BEV_ENCODER_DIR', 'IVFC_AUTOMOT_SRC', 'AUTOMOT_SRC',
    )

    def setUp(self):
        self._saved = {key: os.environ.get(key) for key in self.env_keys}
        self.tmp = tempfile.TemporaryDirectory()
        os.environ['IVFC_BACKEND'] = 'rule'
        os.environ['IVFC_LOG_DIR'] = self.tmp.name
        os.environ['IVFC_WARMUP_STEPS'] = '0'
        os.environ['IVFC_MODEL_PERIOD_STEPS'] = '1'
        os.environ['IVFC_PRINT_EVERY_N'] = '1000'
        os.environ['IVFC_CAMERA_IDS'] = ','.join(CAMERA_IDS)
        os.environ.pop('IVFC_BEV_PT_DIR', None)
        os.environ.pop('IVFC_BEV_ENCODER_DIR', None)
        os.environ.pop('IVFC_AUTOMOT_SRC', None)
        os.environ.pop('AUTOMOT_SRC', None)
        bev6.reset_adapter_cache()

    def tearDown(self):
        self.tmp.cleanup()
        for key, value in self._saved.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value
        bev6.reset_adapter_cache()

    def _run(self, frame=1, **step_kwargs):
        """返回 ``(ModelInput, telemetry, agent)``。"""
        agent = DrivingAgent()
        agent.reset(_reset_request())
        captured = {}
        original = agent.policy.step

        def step(model_input, *args, **kwargs):
            captured['model_input'] = model_input
            return original(model_input, *args, **kwargs)

        with patch.object(agent.policy, 'step', side_effect=step):
            control = agent.run_step(_step_request(frame, **step_kwargs))
        self.assertIn('throttle', control)
        telemetry = {
            'bev_source': agent.last_bev_source,
            'ivfc_bev': agent.last_ivfc_bev,
        }
        return captured['model_input'], telemetry, agent


class TestRuntimeBevFill(_BevFillTestBase):
    """6ch 构造与旧路径向后兼容。"""

    def test_live_6ch_grid_filled(self):
        os.environ['IVFC_BEV_MODE'] = '6ch'
        mi, telemetry, agent = self._run()
        self.assertIsInstance(mi, ModelInput)
        grid = mi.ivfc_bev_grid
        self.assertIsNotNone(grid)
        self.assertEqual(grid.shape, (6, 256, 256))
        self.assertEqual(grid.dtype, np.float32)
        self.assertGreater(int(np.count_nonzero(grid)), 0)
        self.assertEqual(mi.bev_channel_names,
                         list(bev6.IVFC_BEV_CHANNEL_NAMES))
        self.assertEqual(telemetry['bev_source'], 'ivfc_bev_live')
        self.assertIs(telemetry['ivfc_bev'], grid)

        # 协议编码保持严格形状，服务端会优先消费该字段。
        payload = encode_model_input(mi)
        self.assertEqual(payload['ivfc_bev_grid']['shape'], [6, 256, 256])
        # 旧的 lidar_bev 仍保留，便于老服务端 gracefully fallback。
        self.assertIsNotNone(mi.lidar_bev)
        agent.close()

    def test_default_1ch_keeps_none(self):
        os.environ['IVFC_BEV_MODE'] = '1ch'
        mi, telemetry, agent = self._run()
        self.assertIsNone(mi.ivfc_bev_grid)
        self.assertIsNone(mi.bev_channel_names)
        self.assertIn(telemetry['bev_source'], ('lidar_bev', 'unavailable'))
        self.assertIsNone(encode_model_input(mi)['ivfc_bev_grid'])
        agent.close()

    def test_missing_modality_falls_back(self):
        os.environ['IVFC_BEV_MODE'] = '6ch'
        with self.assertWarns(RuntimeWarning):
            mi, telemetry, agent = self._run(drop_camera='front_left')
        self.assertIsNone(mi.ivfc_bev_grid)
        self.assertIsNone(mi.bev_channel_names)
        self.assertEqual(telemetry['bev_source'], 'lidar_bev')
        agent.close()

    def test_import_failure_falls_back(self):
        os.environ['IVFC_BEV_MODE'] = '6ch'
        with patch.object(bev6, 'load_adapter',
                          side_effect=ImportError('no adapter')), \
                self.assertWarns(RuntimeWarning):
            mi, telemetry, agent = self._run()
        self.assertIsNone(mi.ivfc_bev_grid)
        self.assertEqual(telemetry['bev_source'], 'lidar_bev')
        agent.close()


class TestPtFallback(_BevFillTestBase):
    """预计算 .pt 按 frame_id 回退（纯 numpy 读取）。"""

    def test_pt_loaded_by_frame_id(self):
        grids = {}
        for frame, value in ((199, 0.3), (209, 0.7)):
            grid = np.full((6, 256, 256), value, dtype=np.float32)
            grid[0, 100, 100] = 1.0
            grids[frame] = grid
            bev6.write_torch_pt(
                os.path.join(
                    self.tmp.name, 'S1-0001_frame_%09d.pt' % frame),
                {'frame_id': frame, 'bev_grid': grid,
                 'bev_channel_names': list(bev6.IVFC_BEV_CHANNEL_NAMES)})

        os.environ['IVFC_BEV_MODE'] = '1ch'
        os.environ['IVFC_BEV_PT_DIR'] = self.tmp.name
        mi199, tel199, agent199 = self._run(frame=199)
        mi209, tel209, agent209 = self._run(frame=209)

        for mi, tel, expected in ((mi199, tel199, grids[199]),
                                  (mi209, tel209, grids[209])):
            self.assertIsNotNone(mi.ivfc_bev_grid)
            self.assertEqual(mi.ivfc_bev_grid.shape, (6, 256, 256))
            self.assertEqual(mi.ivfc_bev_grid.dtype, np.float32)
            np.testing.assert_array_equal(mi.ivfc_bev_grid, expected)
            self.assertEqual(mi.bev_channel_names,
                             list(bev6.IVFC_BEV_CHANNEL_NAMES))
            self.assertEqual(tel['bev_source'], 'ivfc_bev_pt')
        # 两帧必须取到不同文件，证明按 frame_id 查找而不是固定首帧。
        self.assertFalse(np.array_equal(mi199.ivfc_bev_grid,
                                        mi209.ivfc_bev_grid))
        agent199.close()
        agent209.close()

    def test_missing_pt_frame_warns_and_falls_back(self):
        os.environ['IVFC_BEV_MODE'] = '1ch'
        os.environ['IVFC_BEV_PT_DIR'] = self.tmp.name
        with self.assertWarns(RuntimeWarning):
            mi, telemetry, agent = self._run(frame=7)
        self.assertIsNone(mi.ivfc_bev_grid)
        self.assertIn(telemetry['bev_source'], ('lidar_bev', 'unavailable'))
        agent.close()

    def test_live_precedes_pt(self):
        grid = np.full((6, 256, 256), 0.9, dtype=np.float32)
        bev6.write_torch_pt(
            os.path.join(self.tmp.name, 'S1-0001_frame_000000001.pt'),
            {'frame_id': 1, 'bev_grid': grid,
             'bev_channel_names': list(bev6.IVFC_BEV_CHANNEL_NAMES)})
        os.environ['IVFC_BEV_MODE'] = '6ch'
        os.environ['IVFC_BEV_PT_DIR'] = self.tmp.name
        mi, telemetry, agent = self._run(frame=1)
        self.assertEqual(telemetry['bev_source'], 'ivfc_bev_live')
        self.assertFalse(np.array_equal(mi.ivfc_bev_grid, grid))
        agent.close()


if __name__ == '__main__':
    unittest.main()
