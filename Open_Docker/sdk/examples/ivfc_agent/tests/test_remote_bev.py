# -*- coding: utf-8 -*-
"""6ch BEV 预计算特征协议 + LoRA/BEV 权重开关的合成单测。

不联网、不连工作站、不加载 13GB checkpoint、不 import torch/peft 真模块；
所有重型依赖都用 fake/mock 注入。运行：

    python -m pytest ivfc_agent/tests/test_remote_bev.py -q
"""
from __future__ import annotations

import contextlib
import io
import json
import os
import sys
import tempfile
import types
import unittest
from unittest.mock import patch

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_EXAMPLES = os.path.dirname(os.path.dirname(_HERE))
for path in (_EXAMPLES, os.path.dirname(os.path.dirname(_EXAMPLES))):
    if path not in sys.path:
        sys.path.insert(0, path)

from ivfc_agent.contracts import (  # noqa: E402
    BackendUnavailable, ModelInput, TrajectoryPrediction,
)
from ivfc_agent.models import automot_backend as ab_module  # noqa: E402
from ivfc_agent.models.remote_backend import (  # noqa: E402
    IVFC_BEV_SHAPE, decode_model_input, encode_model_input,
    validate_ivfc_bev_grid,
)
import remote_model_service as service  # noqa: E402

CHANNELS = [
    'camera_occupancy', 'camera_depth', 'camera_valid',
    'lidar_occupancy', 'radar_occupancy', 'radar_velocity',
]


def make_input(with_grid: bool = True) -> ModelInput:
    """构造带/不带 6ch BEV 的合成 ModelInput（不依赖真实传感器）。"""
    rng = np.random.RandomState(7)
    return ModelInput(
        frame_idx=3,
        timestamp=1.5,
        rgb_sequence=[rng.randint(0, 256, (256, 512, 3)).astype(np.uint8)
                      for _ in range(2)],
        bev_rgb=np.zeros((900, 1600, 3), dtype=np.uint8),
        lidar_bev=np.full((1, 256, 256), 0.25, dtype=np.float32),
        ivfc_bev_grid=(rng.rand(6, 256, 256).astype(np.float32)
                       if with_grid else None),
        bev_channel_names=list(CHANNELS) if with_grid else None,
        target_point=np.array([10.0, 2.0], dtype=np.float32),
        speed=4.0,
        command='LANEFOLLOW',
        ego_pose=(1.0, 2.0, 0.3),
    )


def make_prediction() -> TrajectoryPrediction:
    return TrajectoryPrediction(
        traj=np.arange(12, dtype=np.float32).reshape(6, 2),
        route=np.arange(40, dtype=np.float32).reshape(20, 2),
        source='automot', frame_idx=3, timestamp=1.5,
        meta={'bev_shape': [6, 256, 256], 'bev_source': 'ivfc_bev_grid'},
    )


class TestBevProtocol(unittest.TestCase):
    """6ch BEV 编解码往返、老 payload 兼容与形状校验。"""

    def test_6ch_bev_roundtrip(self):
        mi = make_input(with_grid=True)
        payload = json.loads(json.dumps(encode_model_input(mi)))

        self.assertEqual(payload['ivfc_bev_grid']['format'], 'raw')
        self.assertEqual(payload['ivfc_bev_grid']['shape'], [6, 256, 256])
        self.assertEqual(payload['ivfc_bev_grid']['dtype'], 'float32')
        self.assertEqual(payload['bev_channel_names'], CHANNELS)

        out = decode_model_input(payload)
        self.assertEqual(out.ivfc_bev_grid.shape, IVFC_BEV_SHAPE)
        self.assertEqual(out.ivfc_bev_grid.dtype, np.float32)
        np.testing.assert_array_equal(out.ivfc_bev_grid, mi.ivfc_bev_grid)
        self.assertEqual(out.bev_channel_names, CHANNELS)

        # 新增字段不影响原有字段 / bev_pre_cropped 协议。
        self.assertTrue(out.bev_pre_cropped)
        self.assertEqual(out.bev_rgb.shape, (384, 1024, 3))
        np.testing.assert_allclose(out.lidar_bev, mi.lidar_bev)
        self.assertEqual(out.frame_idx, 3)
        self.assertEqual(out.ego_pose, (1.0, 2.0, 0.3))

    def test_no_bev_grid_encodes_none(self):
        payload = encode_model_input(make_input(with_grid=False))
        self.assertIsNone(payload['ivfc_bev_grid'])
        self.assertIsNone(payload['bev_channel_names'])
        out = decode_model_input(payload)
        self.assertIsNone(out.ivfc_bev_grid)
        self.assertIsNone(out.bev_channel_names)
        self.assertTrue(out.bev_pre_cropped)

    def test_legacy_payload_without_new_fields(self):
        """老客户端 payload（完全没有新键）解码行为不变。"""
        payload = encode_model_input(make_input(with_grid=True))
        payload.pop('ivfc_bev_grid')
        payload.pop('bev_channel_names')
        out = decode_model_input(payload)
        self.assertIsNone(out.ivfc_bev_grid)
        self.assertIsNone(out.bev_channel_names)
        self.assertTrue(out.bev_pre_cropped)
        np.testing.assert_allclose(out.lidar_bev, make_input().lidar_bev)
        self.assertEqual(out.command, 'LANEFOLLOW')
        self.assertEqual(out.ego_pose, (1.0, 2.0, 0.3))

    def test_bad_shape_rejected(self):
        mi = make_input(with_grid=True)
        mi.ivfc_bev_grid = np.zeros((1, 256, 256), dtype=np.float32)
        with self.assertRaisesRegex(ValueError, 'ivfc_bev_grid'):
            decode_model_input(encode_model_input(mi))
        with self.assertRaises(ValueError):
            validate_ivfc_bev_grid(np.zeros((6, 128, 128), dtype=np.float32))
        # 合法形状正常规范化为连续 float32。
        self.assertEqual(
            validate_ivfc_bev_grid(np.zeros(IVFC_BEV_SHAPE, dtype=np.float64)).dtype,
            np.float32,
        )

    def test_bad_channel_names_rejected(self):
        payload = encode_model_input(make_input(with_grid=True))
        payload['bev_channel_names'] = 'not-a-list'
        with self.assertRaisesRegex(ValueError, 'bev_channel_names'):
            decode_model_input(payload)


class FakeTensor:
    """最小 torch.Tensor 替身：只覆盖 automot_backend.infer 用到的方法。"""

    def __init__(self, data):
        self.data = np.asarray(data)

    def __getitem__(self, key):
        return FakeTensor(self.data[key])

    def to(self, *args, **kwargs):
        return self

    def unsqueeze(self, dim):
        return FakeTensor(np.expand_dims(self.data, axis=dim))

    def reshape(self, *shape):
        return self

    def float(self):
        return self

    def detach(self):
        return self

    def cpu(self):
        return self

    def numpy(self):
        return self.data


class FakeRuntime:
    """记录 BEV 分支实际收到的张量，验证走了 6ch 而不是旧 1ch。"""

    device = 'cpu'

    def __init__(self):
        self.bev_calls = []

    def bev_encoder(self, rgb=None, lidar_bev=None):
        self.bev_calls.append(np.array(lidar_bev.data, copy=True))
        return {'bev_feature': FakeTensor(np.zeros((1, 1512, 8, 8)))}

    def inferencer(self, **kwargs):
        return {
            'traj': FakeTensor(np.arange(12, dtype=np.float32).reshape(1, 6, 2)),
            'route': FakeTensor(np.arange(40, dtype=np.float32).reshape(1, 20, 2)),
            'text': 'ok',
        }


def fake_torch_module():
    return types.SimpleNamespace(
        tensor=lambda value, **kwargs: FakeTensor(value),
        from_numpy=lambda arr: FakeTensor(arr),
        no_grad=contextlib.nullcontext,
        float32=np.float32,
        bfloat16='bfloat16',
    )


class TestAutomotBevSource(unittest.TestCase):
    """服务端后端按字段存在与否选择 BEV 分支（灰度发布）。"""

    def setUp(self):
        self.runtime = FakeRuntime()
        self.backend = ab_module.AutomotBackend(types.SimpleNamespace())
        self.backend.runtime = self.runtime
        self.patcher = patch.dict(sys.modules, {'torch': fake_torch_module()})
        self.patcher.start()

    def tearDown(self):
        self.patcher.stop()

    def test_ivfc_grid_preferred_and_reported(self):
        mi = make_input(with_grid=True)
        pred = self.backend.infer(mi)
        self.assertEqual(pred.meta['bev_source'], 'ivfc_bev_grid')
        self.assertEqual(pred.meta['bev_shape'], [6, 256, 256])
        self.assertEqual(pred.meta['bev_channel_names'], CHANNELS)
        self.assertEqual(self.runtime.bev_calls[-1].shape, (1, 6, 256, 256))
        np.testing.assert_allclose(self.runtime.bev_calls[-1][0],
                                   mi.ivfc_bev_grid)

    def test_legacy_lidar_bev_fallback(self):
        mi = make_input(with_grid=False)
        pred = self.backend.infer(mi)
        self.assertEqual(pred.meta['bev_source'], 'lidar_bev')
        self.assertEqual(pred.meta['bev_shape'], [1, 256, 256])
        self.assertEqual(self.runtime.bev_calls[-1].shape, (1, 1, 256, 256))
        np.testing.assert_allclose(self.runtime.bev_calls[-1][0], mi.lidar_bev)

    def test_wrong_shape_raises(self):
        mi = make_input(with_grid=True)
        mi.ivfc_bev_grid = np.zeros((1, 256, 256), dtype=np.float32)
        with self.assertRaises(BackendUnavailable):
            self.backend.infer(mi)


class TestWeightsSwitch(unittest.TestCase):
    """权重 env 开关 / 日志 meta 行为（全部 mock，不加载真模型）。"""

    def setUp(self):
        service.set_weights_source('base')
        service.install_backend(None)

    def tearDown(self):
        service.set_weights_source('base')
        service.install_backend(None)

    def test_resolve_paths_env(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertEqual(service.resolve_adapter_paths(), ('', '', ''))
        with patch.dict(os.environ, {
            'IVFC_LORA_ADAPTER_DIR': '/tmp/lora-final',
            'IVFC_BEV_ADAPTER_PATH': '/tmp/out/bev_adapter.safetensors',
            'IVFC_HEAD_PARAMS_PATH': '/tmp/lora-final/head_params.safetensors',
        }, clear=True):
            self.assertEqual(service.resolve_adapter_paths(),
                             ('/tmp/lora-final', '/tmp/out/bev_adapter.safetensors',
                              '/tmp/lora-final/head_params.safetensors'))

    def test_no_env_keeps_base_and_logs(self):
        backend = types.SimpleNamespace(runtime=types.SimpleNamespace())
        with patch.object(service, '_load_lora_adapter') as lora, \
             patch.object(service, '_load_bev_adapter') as bev:
            source = service.apply_model_adapters(backend)
        self.assertEqual(source, 'base')
        self.assertEqual(service.get_weights_source(), 'base')
        lora.assert_not_called()
        bev.assert_not_called()
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            service.log_weights_source()
        self.assertIn('weights_source = base', buf.getvalue())
        self.assertNotIn('adapter_info', buf.getvalue())

    def test_both_adapters_applied_and_logged(self):
        runtime = types.SimpleNamespace(model='base', inferencer=None,
                                        bev_encoder='base-bev', device='cpu')
        backend = types.SimpleNamespace(runtime=runtime)
        with tempfile.TemporaryDirectory() as tmp:
            with open(os.path.join(tmp, 'sft_args.json'), 'w', encoding='utf-8') as fh:
                json.dump({'bev_channels': 7, 'use_ground_plane': True}, fh)
            bev_path = os.path.join(tmp, 'bev_adapter.safetensors')
            open(bev_path, 'wb').close()   # mock 加载器不读文件内容

            def fake_lora(rt, path):
                rt.model = 'lora-wrapped'
                return {'lora_tensors': 64}

            def fake_bev(rt, path, checkpoint_dir, bev_channels, use_ground_plane):
                rt.bev_encoder = 'bev6'
                return {'bev_in_channels': bev_channels,
                        'use_ground_plane': use_ground_plane}

            with patch.object(service, '_load_lora_adapter', side_effect=fake_lora) as lora, \
                 patch.object(service, '_load_bev_adapter', side_effect=fake_bev) as bev:
                source = service.apply_model_adapters(
                    backend, tmp, bev_path, checkpoint_dir='/ckpt')

        self.assertEqual(source, 'lora+bev_adapter')
        self.assertEqual(runtime.model, 'lora-wrapped')
        self.assertEqual(runtime.bev_encoder, 'bev6')
        lora.assert_called_once_with(runtime, tmp)
        self.assertEqual(bev.call_args.kwargs['bev_channels'], 7)
        self.assertIs(bev.call_args.kwargs['use_ground_plane'], True)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            service.log_weights_source()
        self.assertIn('weights_source = lora+bev_adapter', buf.getvalue())
        self.assertIn('lora_tensors', buf.getvalue())
        self.assertIn('bev_in_channels', buf.getvalue())

    def test_load_failure_propagates_without_silent_base(self):
        backend = types.SimpleNamespace(runtime=types.SimpleNamespace())
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(service, '_load_lora_adapter',
                              side_effect=RuntimeError('bad adapter')):
                with self.assertRaisesRegex(RuntimeError, 'bad adapter'):
                    service.apply_model_adapters(backend, tmp)
        self.assertEqual(service.get_weights_source(), 'base')

    def test_main_exits_on_broken_weights(self):
        cfg = types.SimpleNamespace(model=types.SimpleNamespace(
            automot_src='/src', automot_model_path='/ckpt',
            qwen3vl_path='/ckpt', device='cuda:0'))
        backend = types.SimpleNamespace(load=lambda: None, close=lambda: None)
        with patch.object(service.AgentConfig, 'from_env', return_value=cfg), \
             patch.object(service, 'AutomotBackend', return_value=backend), \
             patch.object(service, 'resolve_adapter_paths',
                          return_value=('/tmp/lora', '/tmp/bev.safetensors', '')), \
             patch.object(service, 'apply_model_adapters',
                          side_effect=RuntimeError('missing file')), \
             patch.object(service, 'ThreadingHTTPServer') as server:
            self.assertEqual(service.main(), 1)
        server.assert_not_called()

    def test_handler_meta_reports_weights_source(self):
        service.set_weights_source('lora+bev_adapter')
        backend = types.SimpleNamespace(
            name='automot', calls=0, infer=lambda mi: make_prediction())
        service.install_backend(backend)
        body = json.dumps(encode_model_input(make_input(with_grid=True))).encode('utf-8')

        handler = object.__new__(service.ModelServiceHandler)
        handler.path = '/infer'
        handler.headers = {'Content-Length': str(len(body))}
        handler.rfile = io.BytesIO(body)
        captured = {}
        handler._send_json = lambda status, obj: captured.update(
            status=status, obj=obj)

        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            handler.do_POST()

        self.assertEqual(captured['status'], 200)
        meta = captured['obj']['meta']
        self.assertEqual(meta['weights_source'], 'lora+bev_adapter')
        self.assertEqual(meta['bev_shape'], [6, 256, 256])
        self.assertEqual(meta['bev_source'], 'ivfc_bev_grid')
        self.assertTrue(meta['bev_pre_cropped'])
        self.assertIn('weights_source=lora+bev_adapter', buf.getvalue())


if __name__ == '__main__':
    unittest.main()
