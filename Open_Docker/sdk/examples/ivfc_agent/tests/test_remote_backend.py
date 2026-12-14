# -*- coding: utf-8 -*-
"""RemoteBackend / 序列化协议的合成单元测试（不联网、不加载模型）。"""
import io
import json
import os
import sys
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_EXAMPLES = os.path.dirname(os.path.dirname(_HERE))
if _EXAMPLES not in sys.path:
    sys.path.insert(0, _EXAMPLES)

from ivfc_agent.config import AgentConfig  # noqa: E402
from ivfc_agent.contracts import (  # noqa: E402
    BackendUnavailable, ModelInput, TrajectoryPrediction,
)
from ivfc_agent.models.factory import create_backend  # noqa: E402
from ivfc_agent.models.remote_backend import (  # noqa: E402
    BEV_CROP_HEIGHT, BEV_CROP_WIDTH, RemoteBackend,
    crop_bev_rgb, decode_array, decode_model_input, decode_prediction,
    encode_array, encode_model_input, encode_prediction,
    validate_pre_cropped_bev,
)


class FakeResponse(io.BytesIO):
    """urlopen() 返回值的轻量替身：支持 with 语句、status 和 read()。"""

    def __init__(self, body: bytes, status: int = 200) -> None:
        super().__init__(body)
        self.status = status

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()
        return False


class Settings:
    backend = 'remote'
    remote_endpoint = 'http://192.168.50.2:50052/infer'
    remote_timeout = 12.5
    fallback_on_error = True


def model_input() -> ModelInput:
    rgb = [np.full((256, 512, 3), 80 + 12 * i, dtype=np.uint8)
           for i in range(4)]
    lidar = np.zeros((1, 256, 256), dtype=np.float32)
    lidar[0, 100:110, 120:130] = 0.2
    return ModelInput(
        frame_idx=7,
        timestamp=1.25,
        rgb_sequence=rgb,
        bev_rgb=np.zeros((900, 1600, 3), dtype=np.uint8),
        lidar_bev=lidar,
        target_point=np.array([12.0, 3.0], dtype=np.float32),
        next_target_point=np.array([22.0, 5.0], dtype=np.float32),
        speed=5.0,
        route_ego=np.array([[i * 0.5, 0.0] for i in range(20)], dtype=np.float32),
        command='LANEFOLLOW',
        task={'instruction': 'follow the route'},
        ego_pose=(1.0, 2.0, 0.3),
        remaining_distance=42.0,
    )


def prediction() -> TrajectoryPrediction:
    return TrajectoryPrediction(
        traj=np.arange(12, dtype=np.float32).reshape(6, 2),
        route=np.arange(40, dtype=np.float32).reshape(20, 2),
        decision='follow lane',
        source='automot',
        frame_idx=4,
        timestamp=1.25,
        ego_pose=(1.0, 2.0, 0.3),
        latency_s=0.012,
        meta={'prompt': 'long prompt ' * 500, 'bev_shape': [1, 256, 256]},
    )


class TestCodec(unittest.TestCase):
    def test_image_and_raw_roundtrip(self):
        rng = np.random.RandomState(0)
        img = rng.randint(0, 256, (256, 512, 3)).astype(np.uint8)
        decoded = decode_array(encode_array(img, image=True))
        np.testing.assert_array_equal(decoded, img)
        self.assertEqual(decoded.dtype, np.uint8)

        arr = np.linspace(-1, 1, 256 * 256, dtype=np.float32).reshape(1, 256, 256)
        restored = decode_array(encode_array(arr), dtype=np.float32)
        np.testing.assert_array_equal(restored, arr)
        self.assertEqual(restored.shape, (1, 256, 256))

    def test_model_input_roundtrip(self):
        mi = model_input()
        payload = json.loads(json.dumps(encode_model_input(mi)))
        self.assertEqual(len(payload['rgb_sequence']), 4)
        # 有 Pillow 时用 PNG；无 Pillow 的轻量环境回退到无损 raw。
        self.assertIn(payload['rgb_sequence'][0]['format'], ('PNG', 'raw'))
        self.assertEqual(payload['lidar_bev']['format'], 'raw')
        self.assertEqual(payload['lidar_bev']['dtype'], 'float32')
        self.assertEqual(payload['lidar_bev']['shape'], [1, 256, 256])
        # 客户端提前裁剪：信封里只发模型输入尺寸的 BEV，并带兼容标记。
        self.assertIs(payload['bev_pre_cropped'], True)
        self.assertEqual(payload['bev_rgb']['shape'],
                         [BEV_CROP_HEIGHT, BEV_CROP_WIDTH, 3])
        self.assertEqual(payload['ego_pose'], [1.0, 2.0, 0.3])
        self.assertEqual(payload['target_point'], [12.0, 3.0])

        out = decode_model_input(payload)
        self.assertEqual(out.frame_idx, 7)
        self.assertAlmostEqual(out.timestamp, 1.25)
        self.assertAlmostEqual(out.speed, 5.0)
        self.assertAlmostEqual(out.remaining_distance, 42.0)
        self.assertEqual(out.command, 'LANEFOLLOW')
        self.assertEqual(out.task, {'instruction': 'follow the route'})
        self.assertEqual(out.ego_pose, (1.0, 2.0, 0.3))
        for a, b in zip(mi.rgb_sequence, out.rgb_sequence):
            np.testing.assert_array_equal(a, b)
        expected_bev = crop_bev_rgb(mi.bev_rgb)
        self.assertEqual(out.bev_rgb.shape, (BEV_CROP_HEIGHT, BEV_CROP_WIDTH, 3))
        np.testing.assert_array_equal(expected_bev, out.bev_rgb)
        self.assertTrue(out.bev_pre_cropped)
        np.testing.assert_allclose(mi.lidar_bev, out.lidar_bev, rtol=1e-6)
        np.testing.assert_allclose(mi.target_point, out.target_point)
        np.testing.assert_allclose(mi.route_ego, out.route_ego)

    def test_bev_full_frame_pre_cropped_exact_pixels(self):
        """900x1600 -> 信封 384x1024，像素与官方裁剪窗口逐点一致。"""
        full = np.zeros((900, 1600, 3), dtype=np.uint8)
        full[:, :] = (17, 29, 41)
        full[100, 800] = (200, 10, 20)   # 裁剪窗口内，必须保留
        full[500, 800] = (1, 2, 3)       # 顶部 384 行之外，必须丢弃
        full[100, 100] = (4, 5, 6)       # 居中 1024 列之外，必须丢弃

        mi = model_input()
        mi.bev_rgb = full
        payload = json.loads(json.dumps(encode_model_input(mi)))

        self.assertEqual(mi.bev_rgb.shape, (900, 1600, 3))  # 不原地改调用方数据
        self.assertIs(payload['bev_pre_cropped'], True)
        self.assertEqual(payload['bev_rgb']['shape'], [384, 1024, 3])

        out = decode_model_input(payload)
        self.assertTrue(out.bev_pre_cropped)
        self.assertEqual(out.bev_rgb.shape, (384, 1024, 3))
        np.testing.assert_array_equal(out.bev_rgb, full[:384, 288:1312])
        np.testing.assert_array_equal(out.bev_rgb[100, 800 - 288], (200, 10, 20))

    def test_bev_already_cropped_is_not_cropped_again(self):
        """输入已是 384x1024 时原样发送，不重复裁剪，仍标记 true。"""
        ready = np.zeros((BEV_CROP_HEIGHT, BEV_CROP_WIDTH, 3), dtype=np.uint8)
        ready[10, 20] = (9, 8, 7)
        self.assertIs(crop_bev_rgb(ready), ready)

        mi = model_input()
        mi.bev_rgb = ready
        payload = encode_model_input(mi)
        self.assertIs(payload['bev_pre_cropped'], True)
        self.assertEqual(payload['bev_rgb']['shape'], [384, 1024, 3])

        out = decode_model_input(payload)
        self.assertTrue(out.bev_pre_cropped)
        np.testing.assert_array_equal(out.bev_rgb, ready)

    def test_bev_missing_flag_keeps_legacy_behavior(self):
        """旧协议（无 bev_pre_cropped）：全图原样解码，其他字段不受影响。"""
        mi = model_input()
        payload = encode_model_input(mi)
        payload.pop('bev_pre_cropped')
        payload['bev_rgb'] = encode_array(mi.bev_rgb, image=True)

        out = decode_model_input(payload)
        self.assertFalse(out.bev_pre_cropped)
        self.assertEqual(out.bev_rgb.shape, (900, 1600, 3))
        np.testing.assert_array_equal(out.bev_rgb, mi.bev_rgb)
        self.assertEqual(out.frame_idx, 7)
        self.assertEqual(out.command, 'LANEFOLLOW')
        self.assertEqual(out.ego_pose, (1.0, 2.0, 0.3))

    def test_validate_pre_cropped_bev_shape(self):
        """服务端 shape 校验：true 必须恰为 384x1024x3，false 不校验。"""
        good = np.zeros((BEV_CROP_HEIGHT, BEV_CROP_WIDTH, 3), dtype=np.uint8)
        validate_pre_cropped_bev(good, True)       # 合法，不抛异常
        validate_pre_cropped_bev(None, False)      # 旧行为，不校验
        for bad in (None,
                    np.zeros((900, 1600, 3), dtype=np.uint8),
                    np.zeros((384, 1024, 1), dtype=np.uint8)):
            with self.assertRaises(ValueError):
                validate_pre_cropped_bev(bad, True)

    def test_prediction_meta_truncated(self):
        pred = prediction()
        payload = encode_prediction(pred)
        self.assertLess(len(payload['meta']['prompt']), 2200)
        self.assertTrue(payload['meta']['prompt'].endswith('<truncated>'))
        restored = decode_prediction(payload)
        np.testing.assert_allclose(restored.traj, pred.traj)
        np.testing.assert_allclose(restored.route, pred.route)

    def test_short_prediction_is_padded(self):
        pred = decode_prediction({
            'traj': [[1.0, 2.0]], 'route': [[3.0, 4.0]], 'source': 'automot',
        })
        self.assertEqual(pred.traj.shape, (6, 2))
        self.assertEqual(pred.route.shape, (20, 2))
        np.testing.assert_allclose(pred.traj[3], [1.0, 2.0])
        np.testing.assert_allclose(pred.route[-1], [3.0, 4.0])


class TestRemoteBackend(unittest.TestCase):
    def test_infer_parses_prediction(self):
        expected = prediction()
        body = json.dumps(encode_prediction(expected)).encode('utf-8')
        backend = RemoteBackend(Settings())
        backend.load()
        with patch('urllib.request.urlopen',
                   return_value=FakeResponse(body)) as urlopen:
            result = backend.infer(model_input())

        self.assertEqual(backend.calls, 1)
        self.assertEqual(result.source, 'automot')
        self.assertEqual(result.decision, 'follow lane')
        self.assertEqual(result.frame_idx, 4)
        self.assertAlmostEqual(result.timestamp, 1.25)
        self.assertAlmostEqual(result.latency_s, 0.012)
        self.assertEqual(result.ego_pose, (1.0, 2.0, 0.3))
        np.testing.assert_allclose(result.traj, expected.traj)
        np.testing.assert_allclose(result.route, expected.route)
        self.assertEqual(result.traj.shape, (6, 2))
        self.assertEqual(result.route.shape, (20, 2))
        self.assertEqual(result.traj.dtype, np.float32)

        request = urlopen.call_args.args[0]
        self.assertEqual(request.get_method(), 'POST')
        self.assertEqual(request.full_url, Settings.remote_endpoint)
        self.assertIn('application/json', str(request.headers))
        self.assertEqual(urlopen.call_args.kwargs['timeout'], 12.5)

    def test_http_error_raises_backend_unavailable(self):
        err = HTTPError(Settings.remote_endpoint, 500, 'Internal', {},
                        io.BytesIO(json.dumps({'error': 'model boom'}).encode()))
        with patch('urllib.request.urlopen', side_effect=err):
            with self.assertRaises(BackendUnavailable) as ctx:
                RemoteBackend(Settings()).infer(model_input())
        self.assertIn('model boom', str(ctx.exception))
        self.assertIn('500', str(ctx.exception))

    def test_error_field_in_200_response_raises(self):
        body = json.dumps({'error': 'bad input'}).encode()
        with patch('urllib.request.urlopen', return_value=FakeResponse(body)):
            with self.assertRaises(BackendUnavailable) as ctx:
                RemoteBackend(Settings()).infer(model_input())
        self.assertIn('bad input', str(ctx.exception))

    def test_invalid_json_raises(self):
        with patch('urllib.request.urlopen',
                   return_value=FakeResponse(b'not json')):
            with self.assertRaises(BackendUnavailable) as ctx:
                RemoteBackend(Settings()).infer(model_input())
        self.assertIn('invalid JSON', str(ctx.exception))

    def test_closed_backend_raises(self):
        backend = RemoteBackend(Settings())
        backend.load()
        backend.close()
        backend.close()  # 幂等
        with self.assertRaises(BackendUnavailable):
            backend.infer(model_input())

    def test_defaults_and_env_fallback(self):
        backend = RemoteBackend(None)
        self.assertEqual(backend.endpoint, 'http://127.0.0.1:50052/infer')
        self.assertEqual(backend.timeout, 60.0)
        with patch.dict(os.environ, {
            'IVFC_MODEL_ENDPOINT': 'http://example:9999/infer',
            'IVFC_MODEL_TIMEOUT': '3',
        }):
            env_backend = RemoteBackend(None)
        self.assertEqual(env_backend.endpoint, 'http://example:9999/infer')
        self.assertEqual(env_backend.timeout, 3.0)


class TestFactoryAndConfig(unittest.TestCase):
    def test_factory_remote(self):
        backend = create_backend(Settings())
        self.assertIsInstance(backend, RemoteBackend)
        self.assertEqual(backend.name, 'remote')
        self.assertEqual(backend.endpoint, Settings.remote_endpoint)

    def test_factory_rule_unchanged(self):
        class S:
            backend = 'rule'
        self.assertEqual(create_backend(S()).name, 'rule')

    def test_config_from_env(self):
        with patch.dict(os.environ, {
            'IVFC_MODEL_ENDPOINT': 'http://192.168.50.2:50052/infer',
            'IVFC_MODEL_TIMEOUT': '7.5',
        }):
            cfg = AgentConfig.from_env()
        self.assertEqual(cfg.model.remote_endpoint,
                         'http://192.168.50.2:50052/infer')
        self.assertEqual(cfg.model.remote_timeout, 7.5)


if __name__ == '__main__':
    unittest.main()
