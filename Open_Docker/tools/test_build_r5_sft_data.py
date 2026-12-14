# -*- coding: utf-8 -*-
"""build_r5_sft_data.py 单测：合成 index/expert/假 .pt 验证字段与过滤。

不依赖 PyTorch：假 .pt 直接按 torch.save 的 zip + pickle(BINPERSID) 格式
写出，因此同时覆盖轻量 payload 解析器的 storage 还原分支。
"""
from __future__ import annotations

import io
import json
import os
import pickle
import sys
import tempfile
import types
import unittest
import zipfile
from pathlib import Path
from unittest import mock

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import build_r5_sft_data as builder  # noqa: E402
import convert_collect_sft  # noqa: E402
import meta_action_tokens  # noqa: E402

FEATURE_BASE = '../data/precomputed/S1-0001'
SFT_KEYS = {'prompt', 'decision_token', 'traj', 'bev_feature',
            'source_frame', 'case_id', 'route_sha256', 'source'}
GOOD_TRAJ = [[0.75, 0.0], [1.5, 0.0], [2.25, 0.0],
             [3.0, 0.0], [3.75, 0.0], [4.5, 0.0]]


# --------------------------------------------------------------------------------------
# 合成 torch 风格 .pt（只为制造可被轻量 reader 解析的 zip/pickle 结构）
# --------------------------------------------------------------------------------------

class _FakeStorageBase:
    """storage 替身的标记基类；真正的类会被注册成 torch.<X>Storage。"""


class _FakeTensor:
    def __init__(self, storage: _FakeStorageBase, shape: tuple[int, ...]):
        self.storage = storage
        self.shape = tuple(shape)

    def __reduce__(self):
        # torch 存的 stride 以“元素”为单位，不是字节（reader 会乘 itemsize）
        strides = tuple(
            int(np.prod(self.shape[i + 1:]))
            for i in range(len(self.shape))
        )
        return _rebuild_tensor_v2, (self.storage, 0, tuple(self.shape), strides,
                                    False, None, None)


def _rebuild_tensor_v2(storage, offset, size, stride, *rest):
    """占位函数：只需 pickle 记录 torch._utils._rebuild_tensor_v2 这个全局名。"""
    return None


class _PersistentPickler(pickle.Pickler):
    def persistent_id(self, obj):
        if isinstance(obj, _FakeStorageBase):
            return ('storage', obj.__class__, obj.key, 'cpu', obj.size)
        return None


def _make_storage_class(name: str, dtype: np.dtype):
    """造一个 __module__='torch' 的 storage 类，模拟 torch.save 的 pickle 全局名。"""
    def __init__(self, key, size):
        self.key = str(key)
        self.size = int(size)
        self.dtype = dtype

    cls = type(name, (_FakeStorageBase,), {'__init__': __init__})
    cls.__module__ = 'torch'
    cls.__qualname__ = name
    return cls


def _dump_fake_payload(payload: dict, storage_classes: dict) -> bytes:
    """按 torch 风格序列化：全局名走 fake torch 模块，storage 走 BINPERSID。"""
    fake_torch = types.ModuleType('torch')
    for name, cls in storage_classes.items():
        setattr(fake_torch, name, cls)
    fake_utils = types.ModuleType('torch._utils')
    _rebuild_tensor_v2.__module__ = 'torch._utils'
    _rebuild_tensor_v2.__qualname__ = '_rebuild_tensor_v2'
    fake_utils._rebuild_tensor_v2 = _rebuild_tensor_v2
    with mock.patch.dict(sys.modules, {
            'torch': fake_torch, 'torch._utils': fake_utils}):
        stream = io.BytesIO()
        _PersistentPickler(stream, protocol=2).dump(payload)
        return stream.getvalue()


def _write_fake_pt(path: Path, *, frame_id: int,
                   bev_shape=(6, 256, 256), case_id='S1-0001',
                   names=None) -> None:
    """写一个最小的 torch.save 兼容 zip：data.pkl + data/<storage key>。"""
    path.parent.mkdir(parents=True, exist_ok=True)
    float_cls = _make_storage_class('FloatStorage', np.dtype('float32'))
    byte_cls = _make_storage_class('ByteStorage', np.dtype('uint8'))
    storages: dict[str, tuple[np.dtype, bytes]] = {}
    counter = [0]

    def make_storage(shape, dtype, cls):
        numel = int(np.prod(shape))
        key = str(counter[0])
        counter[0] += 1
        storages[key] = (dtype, b'\x01' * (numel * dtype.itemsize))
        return cls(key, numel)

    bev = _FakeTensor(
        make_storage(bev_shape, np.dtype('float32'), float_cls), bev_shape)
    rgb_shape = (4, 3, 256, 512)
    rgb = _FakeTensor(
        make_storage(rgb_shape, np.dtype('uint8'), byte_cls), rgb_shape)
    payload = {
        'frame_id': int(frame_id),
        'frame_nums': ['%04d' % int(frame_id)],
        'bev_grid': bev,
        'bev_channel_names': list(names or builder.EXPECTED_CHANNELS),
        'history_rgb': rgb,
        'history_frames': [frame_id - 30, frame_id - 20, frame_id - 10, frame_id],
        'case_id': case_id,
        'source': 'carla_autopilot',
    }
    blob = _dump_fake_payload(payload, {
        'FloatStorage': float_cls, 'ByteStorage': byte_cls})

    prefix = path.stem
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as archive:
        archive.writestr('%s/data.pkl' % prefix, blob)
        archive.writestr('%s/byteorder' % prefix, 'little')
        for key, (_dtype, data) in storages.items():
            archive.writestr('%s/data/%s' % (prefix, key), data)


class BuildR5SftDataTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.sft = self.root / 'sft'
        self.feat = self.root / 'data' / 'precomputed' / 'S1-0001'
        self.sft.mkdir()
        self.feat.mkdir(parents=True)

    def tearDown(self):
        self.tmp.cleanup()

    def _write_pt(self, frame: int, *, name=None, **kwargs) -> str:
        filename = name or 'S1-0001_frame_%09d.pt' % frame
        path = self.feat / filename
        _write_fake_pt(path, frame_id=frame, **kwargs)
        return filename

    def _expert_row(self, frame: int, *, traj=None, speed=1.0) -> dict:
        return {
            'frame_id': frame,
            'control': {'throttle': 0.5, 'brake': 0.0, 'steer': 0.0},
            'ego': {'speed': speed},
            'traj': GOOD_TRAJ if traj is None else traj,
            'target_point': [10.0, 0.1],
            'next_target_point': [20.0, 0.2],
            'source': 'carla_autopilot',
        }

    def _write_jsonl(self, path: Path, rows) -> None:
        with open(path, 'w', encoding='utf-8') as fout:
            for row in rows:
                fout.write((row if isinstance(row, str) else json.dumps(row)) + '\n')

    def test_payload_reader_extracts_frame_id_and_grid(self):
        filename = self._write_pt(199)
        payload = builder.load_bev_payload(str(self.feat / filename))
        self.assertEqual(payload['frame_id'], 199)
        self.assertEqual(tuple(payload['bev_grid'].shape), (6, 256, 256))
        self.assertEqual(payload['bev_grid'].dtype, np.dtype('float32'))
        self.assertEqual(list(payload['bev_channel_names']),
                         builder.EXPECTED_CHANNELS)
        self.assertEqual(tuple(payload['history_rgb'].shape), (4, 3, 256, 512))

    def test_convert_fields_path_and_filtering(self):
        # 6 行：1 条合法；其余分别坏 JSON / 缺 .pt / BEV 形状错 / 缺专家帧 / traj 非法
        good_name = self._write_pt(199)
        self._write_pt(219, bev_shape=(3, 256, 256))
        self._write_pt(229)
        self._write_pt(239)
        index = self.feat / 'index.jsonl'  # 真实布局：索引与 .pt 同目录
        self._write_jsonl(index, [
            '{not json',
            {'feature': good_name, 'label_id': 0, 'frame_window': [169, 179, 189, 199]},
            {'feature': 'S1-0001_frame_000000209.pt', 'label_id': 0},
            {'feature': 'S1-0001_frame_000000219.pt', 'label_id': 0},
            {'feature': 'S1-0001_frame_000000229.pt', 'label_id': 0},
            {'feature': 'S1-0001_frame_000000239.pt', 'label_id': 0},
        ])
        expert = self.root / 'expert.jsonl'
        row199 = self._expert_row(199, speed=1.234)
        self._write_jsonl(expert, [
            row199,
            self._expert_row(239, traj=GOOD_TRAJ[:5]),
        ])
        out = self.root / 'out.jsonl'

        stats = builder.convert(str(index), str(expert), str(out),
                                feature_base=FEATURE_BASE, sft_root=str(self.sft))

        self.assertEqual(stats['index_rows'], 6)
        self.assertEqual(stats['written'], 1)
        self.assertEqual(stats['skipped'], 5)
        for reason in ('bad_index_row', 'missing_feature', 'bad_payload',
                       'missing_expert', 'bad_traj'):
            self.assertEqual(stats[reason], 1, reason)
        self.assertEqual(stats['path_unresolved'], 0)

        with open(out, encoding='utf-8') as fin:
            lines = [json.loads(line) for line in fin if line.strip()]
        self.assertEqual(len(lines), 1)
        item = lines[0]
        self.assertEqual(set(item), SFT_KEYS)

        expected_prompt = convert_collect_sft.build_prompt(
            1.234, np.asarray([10.0, 0.1]), np.asarray([20.0, 0.2]))
        expected_token = meta_action_tokens.decision_token(
            GOOD_TRAJ, 1.234, row199['control'])
        self.assertEqual(item['prompt'], expected_prompt)
        self.assertEqual(item['decision_token'], expected_token)
        self.assertEqual(item['traj'], GOOD_TRAJ)
        self.assertEqual(len(item['traj']), 6)
        self.assertTrue(all(len(point) == 2 for point in item['traj']))
        self.assertEqual(item['source_frame'], 199)
        self.assertEqual(item['case_id'], 'S1-0001')
        self.assertEqual(item['source'], 'carla_autopilot')
        self.assertIsNone(item['route_sha256'])
        self.assertIsNotNone(item['bev_feature'])
        self.assertTrue(item['bev_feature'].startswith(FEATURE_BASE + '/'))
        self.assertEqual(item['bev_feature'],
                         '%s/%s' % (FEATURE_BASE, good_name))
        item['prompt'].encode('utf-8')

        resolved = os.path.normpath(os.path.join(
            str(self.sft), FEATURE_BASE, good_name))
        self.assertTrue(os.path.isfile(resolved))
        self.assertTrue(os.path.samefile(resolved, str(self.feat / good_name)))

    def test_unresolvable_feature_path_is_skipped(self):
        name = self._write_pt(199)
        index = self.feat / 'index.jsonl'
        expert = self.root / 'expert.jsonl'
        self._write_jsonl(index, [{'feature': name}])
        self._write_jsonl(expert, [self._expert_row(199)])
        out = self.root / 'out.jsonl'

        stats = builder.convert(str(index), str(expert), str(out),
                                feature_base=FEATURE_BASE,
                                sft_root=str(self.root / 'other' / 'deep'))
        self.assertEqual(stats['written'], 0)
        self.assertEqual(stats['path_unresolved'], 1)
        self.assertEqual(out.read_text(encoding='utf-8'), '')

    def test_parser_defaults(self):
        parser = builder.build_parser()
        args = parser.parse_args(['--out', 'x.jsonl'])
        self.assertTrue(args.index.endswith(
            os.path.join('data', 'precomputed', 'S1-0001', 'index.jsonl')))
        self.assertTrue(args.expert.endswith('expert.jsonl'))
        self.assertEqual(args.feature_base, FEATURE_BASE)
        self.assertTrue(args.sft_root.endswith('sft_data'))


if __name__ == '__main__':
    unittest.main()
