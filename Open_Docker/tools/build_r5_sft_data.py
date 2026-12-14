# -*- coding: utf-8 -*-
"""构造 AutoMoT r5 SFT 数据：把真实预计算 BEV 特征接入 JSONL。

与 r4（``bev_feature=null`` 全零占位）不同，本工具按
``data/precomputed/<case>/index.jsonl`` 逐行取 ``feature`` 指向的 .pt，
读取其中的 ``frame_id``，再从原始专家 ``expert.jsonl`` 找到同帧真值，
生成 ``SFTJsonlDataset`` 可直接消费的 JSONL。

关键约定
--------
* ``prompt`` / ``decision_token`` 直接复用现有
  ``convert_collect_sft.py`` / ``meta_action_tokens.py``，不重新造词元。
* ``bev_feature`` 是 **相对 sft 数据目录的路径字符串**（默认
  ``../data/precomputed/S1-0001/<feature>.pt``），必须指向真实存在的 .pt；
  训练侧 ``ivfc_sft.py`` 把它原样放进 ``bev_ref``，
  ``ivfc_model_adapter.py --bev-real-forward --bev-field bev_feature``
  会据此读取 ``bev_grid (6,256,256)`` 并前向得到 ``[B,1512,8,8]``。
* 缺 .pt、payload 坏、找不到专家帧、轨迹非法、路径无法解析的行一律跳过
  并计数；不伪造任何标签或特征。
* 不连工作站、不跑训练、不加载 torch 模型。校验 .pt 用的是只读的轻量
  torch-zip/pickle 解析器（只解 tensor 元数据），本机没有 PyTorch 也能跑。

用法示例::

    python3 tools/build_r5_sft_data.py \
        --out data/sft/autopilot_r5_real_bev.jsonl
"""
from __future__ import annotations

import argparse
import io
import json
import os
import pickle
import sys
import zipfile
from collections import OrderedDict
from pathlib import Path
from typing import Any, Iterable

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_OPEN_DOCKER = os.path.dirname(_HERE)
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import convert_collect_sft  # noqa: E402  (复用 build_prompt)
import meta_action_tokens  # noqa: E402  (复用 decision_token / parse_traj)

# 所有默认路径都相对脚本所在仓库推导，换机器也能直接运行。
DEFAULT_INDEX = os.path.join(
    _OPEN_DOCKER, 'data', 'precomputed', 'S1-0001', 'index.jsonl')
DEFAULT_EXPERT = os.path.join(
    _OPEN_DOCKER, 'autopilot_collect', 'runs', 'full-20261130T031720',
    '0001-S1-0001', 'evaluation', 'case', 'autopilot', 'expert.jsonl')
DEFAULT_FEATURE_BASE = '../data/precomputed/S1-0001'
# 只作为“相对路径解析锚点”，不要求本机存在该目录：工作站训练时 cwd/数据根
# 是 Open_Docker/sft_data/，故 ../data/precomputed/... 从它出发解析。
DEFAULT_SFT_ROOT = os.path.join(_OPEN_DOCKER, 'sft_data')

EXPECTED_BEV_SHAPE = (6, 256, 256)
EXPECTED_BEV_DTYPE = np.dtype('float32')
EXPECTED_CHANNELS = [
    'camera_occupancy', 'camera_depth', 'camera_valid',
    'lidar_occupancy', 'radar_occupancy', 'radar_velocity',
]

# torch.save 的 zip 归档里只解这些 Storage / 重建函数，别的东西一律拒绝，
# 避免对不可信 .pt 执行任意 pickle 代码。
_STORAGE_DTYPES = {
    'FloatStorage': np.dtype('float32'),
    'DoubleStorage': np.dtype('float64'),
    'HalfStorage': np.dtype('float16'),
    'ByteStorage': np.dtype('uint8'),
    'CharStorage': np.dtype('int8'),
    'ShortStorage': np.dtype('int16'),
    'IntStorage': np.dtype('int32'),
    'LongStorage': np.dtype('int64'),
    'BoolStorage': np.dtype('bool'),
}


# --------------------------------------------------------------------------------------
# 轻量 .pt 读取（只读张量元数据，不 import torch）
# --------------------------------------------------------------------------------------

def _make_storage_class(dtype: np.dtype, lookup: dict[str, bytes]):
    """构造``torch.<X>Storage``的替身类，供 pickle NEWOBJ 调用。"""

    class _StorageRef:
        _dtype = dtype  # 供 persistent_load 识别 dtype

        def __new__(cls, key, location, size):
            obj = object.__new__(cls)
            obj.key = str(key)
            obj.dtype = dtype
            obj.numel = int(size)
            return obj

    return _StorageRef


def _rebuild_tensor(args: tuple, lookup: dict[str, bytes]) -> np.ndarray:
    """复刻 ``_rebuild_tensor_v2`` 的 shape/stride，映射为 numpy 视图。"""
    storage, storage_offset, size, stride = args[:4]
    raw = lookup.get(storage.key)
    if raw is None:
        raise KeyError('缺少 tensor storage: %s' % storage.key)
    itemsize = storage.dtype.itemsize
    shape = tuple(int(v) for v in size)
    offset = int(storage_offset) * itemsize
    strides = tuple(int(v) * itemsize for v in stride)
    if offset < 0 or offset + int(np.prod(shape)) * itemsize > len(raw):
        raise ValueError('storage 越界: key=%s shape=%s' % (storage.key, shape))
    return np.ndarray(shape=shape, dtype=storage.dtype, buffer=raw,
                      offset=offset, strides=strides)


class _PtUnpickler(pickle.Unpickler):
    """只允许 torch storage / tensor 重建 / OrderedDict 的最小 Unpickler。"""

    def __init__(self, stream: io.BytesIO, lookup: dict[str, bytes]):
        super().__init__(stream)
        self._lookup = lookup

    def find_class(self, module: str, name: str):
        if module == 'torch._utils' and name == '_rebuild_tensor_v2':
            lookup = self._lookup
            return lambda *args: _rebuild_tensor(args, lookup)
        if module == 'torch' and name in _STORAGE_DTYPES:
            return _make_storage_class(_STORAGE_DTYPES[name], self._lookup)
        if module == 'collections' and name == 'OrderedDict':
            return OrderedDict
        raise pickle.UnpicklingError('不允许反序列化: %s.%s' % (module, name))

    def persistent_load(self, pid):
        """torch.save 用 BINPERSID 引用 zip 里的 storage，这里重建替身对象。"""
        if isinstance(pid, tuple) and pid and pid[0] == 'storage':
            pid = pid[1:]
        if (isinstance(pid, tuple) and len(pid) >= 3
                and hasattr(pid[0], '_dtype')):
            storage_cls, key, _location = pid[:3]
            size = pid[3] if len(pid) > 3 else 0
            return storage_cls(key, _location, size)
        raise pickle.UnpicklingError('不支持的 persistent id: %r' % (pid,))


def load_bev_payload(path: str) -> dict[str, Any]:
    """只读解析 .pt payload；本机有 torch 时优先走 torch.load 兜底。

    ``torch.load`` 在这里只解预计算缓存（dict + tensor），不构造/加载任何模型。
    """
    if not os.path.isfile(path):
        raise FileNotFoundError(path)
    try:
        with zipfile.ZipFile(path) as archive:
            names = archive.namelist()
            pkl = [n for n in names if n.endswith('/data.pkl')]
            if len(pkl) != 1:
                raise ValueError('.pt 中 data.pkl 数量异常: %d' % len(pkl))
            prefix = pkl[0][:-len('/data.pkl')]
            lookup = {
                n.rsplit('/', 1)[-1]: archive.read(n)
                for n in names
                if n.startswith(prefix + '/data/') and not n.endswith('.pkl')
            }
            payload = _PtUnpickler(
                io.BytesIO(archive.read(pkl[0])), lookup).load()
    except Exception as light_exc:
        try:
            import torch  # noqa: F401  仅在轻量解析失败时兜底
        except ImportError:
            raise light_exc
        payload = torch.load(path, map_location='cpu', weights_only=False)
    if not isinstance(payload, dict):
        raise ValueError('BEV payload 必须是 dict，实际 %s' % type(payload).__name__)
    return payload


# --------------------------------------------------------------------------------------
# 数据构造与校验
# --------------------------------------------------------------------------------------

def _as_int(value: Any) -> int | None:
    """把 frame_id 之类的值安全转成 int，失败返回 None。"""
    if value is None or isinstance(value, bool):
        return None
    try:
        return int(value)
    except (TypeError, ValueError, OverflowError):
        return None


def _shape(value: Any) -> tuple[int, ...]:
    """取 tensor / ndarray 的 shape；非张量返回空元组。"""
    shape = getattr(value, 'shape', None)
    if shape is None:
        return ()
    try:
        return tuple(int(v) for v in shape)
    except (TypeError, ValueError):
        return ()


def load_expert_by_frame(path: str) -> dict[int, dict]:
    """按 frame_id 索引专家 JSONL；同帧重复只保留第一行。"""
    by_frame: dict[int, dict] = {}
    with open(path, encoding='utf-8') as fin:
        for line in fin:
            line = line.strip()
            if not line:
                continue
            try:
                row = json.loads(line)
            except ValueError:
                continue
            if not isinstance(row, dict):
                continue
            frame = _as_int(row.get('frame_id'))
            if frame is not None and frame not in by_frame:
                by_frame[frame] = row
    return by_frame


def iter_index(path: str) -> Iterable[tuple[int, dict]]:
    """逐行读取预计算索引，返回 (行号, row)。非法 JSON 也交出去由调用方跳过。"""
    with open(path, encoding='utf-8') as fin:
        for lineno, line in enumerate(fin, 1):
            line = line.strip()
            if not line:
                continue
            try:
                row = json.loads(line)
            except ValueError:
                yield lineno, {}
                continue
            yield lineno, row if isinstance(row, dict) else {}


def _relative_feature(feature_base: str, filename: str) -> str:
    """拼出交给训练侧的 POSIX 相对路径字符串。"""
    base = str(feature_base).replace(os.sep, '/').rstrip('/')
    name = os.path.basename(str(filename)).replace(os.sep, '/')
    return '%s/%s' % (base, name) if base else name


def convert(index_path: str, expert_path: str, out_path: str, *,
            feature_base: str = DEFAULT_FEATURE_BASE,
            sft_root: str | None = DEFAULT_SFT_ROOT) -> dict:
    """生成 r5 SFT JSONL，返回逐类跳过原因与写入数量的统计 dict。"""
    stats: dict[str, int] = {
        'index_rows': 0, 'written': 0, 'skipped': 0,
        'bad_index_row': 0, 'missing_feature': 0, 'bad_payload': 0,
        'missing_frame_id': 0, 'missing_expert': 0, 'bad_traj': 0,
        'bad_speed': 0, 'bad_prompt': 0, 'path_unresolved': 0,
    }
    experts = load_expert_by_frame(expert_path)
    feat_dir = os.path.dirname(os.path.abspath(index_path))
    out_dir = os.path.dirname(os.path.abspath(out_path))
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)

    def skip(reason: str, lineno: int) -> None:
        stats[reason] += 1
        stats['skipped'] += 1
        print('[WARN] 跳过 index 第 %d 行: %s' % (lineno, reason),
              file=sys.stderr)

    with open(out_path, 'w', encoding='utf-8') as fout:
        for lineno, row in iter_index(index_path):
            stats['index_rows'] += 1
            if not row:
                skip('bad_index_row', lineno)
                continue

            name = os.path.basename(str(row.get('feature') or ''))
            if not name:
                skip('missing_feature', lineno)
                continue
            pt_path = os.path.join(feat_dir, name)
            if not os.path.isfile(pt_path):
                skip('missing_feature', lineno)
                continue

            try:
                payload = load_bev_payload(pt_path)
            except Exception as exc:
                print('[WARN] 读取 %s 失败: %s' % (name, exc), file=sys.stderr)
                skip('bad_payload', lineno)
                continue

            grid = payload.get('bev_grid')
            if (_shape(grid) != EXPECTED_BEV_SHAPE
                    or getattr(grid, 'dtype', EXPECTED_BEV_DTYPE) != EXPECTED_BEV_DTYPE):
                skip('bad_payload', lineno)
                continue

            frame = _as_int(payload.get('frame_id'))
            if frame is None:
                skip('missing_frame_id', lineno)
                continue
            expert = experts.get(frame)
            if expert is None:
                skip('missing_expert', lineno)
                continue

            traj_raw = expert.get('traj', expert.get('future_3s_waypoints'))
            traj_arr = meta_action_tokens.parse_traj(traj_raw)
            if traj_arr is None:
                skip('bad_traj', lineno)
                continue
            traj = traj_arr.tolist()

            ego = expert.get('ego') if isinstance(expert.get('ego'), dict) else {}
            try:
                speed = float(ego.get('speed', 0.0))
            except (TypeError, ValueError):
                skip('bad_speed', lineno)
                continue
            if not np.isfinite(speed) or speed < 0.0:
                skip('bad_speed', lineno)
                continue

            tp = np.asarray(expert.get('target_point', [0.0, 0.0]), dtype=np.float32)
            ntp = np.asarray(expert.get('next_target_point', [10.0, 0.0]), dtype=np.float32)
            prompt = convert_collect_sft.build_prompt(speed, tp, ntp)
            try:
                prompt.encode('utf-8')
            except (UnicodeError, AttributeError):
                skip('bad_prompt', lineno)
                continue

            control = expert.get('control') if isinstance(expert.get('control'), dict) else {}
            token = meta_action_tokens.decision_token(traj, speed, control)
            try:
                token.encode('utf-8')
            except (UnicodeError, AttributeError):
                skip('bad_prompt', lineno)
                continue

            rel = _relative_feature(feature_base, name)
            if sft_root:
                resolved = os.path.normpath(os.path.join(
                    os.path.abspath(sft_root), feature_base, name))
                if (not os.path.isfile(resolved)
                        or not os.path.samefile(resolved, pt_path)):
                    print('[WARN] 相对路径无法解析到真实 .pt: %s -> %s'
                          % (rel, resolved), file=sys.stderr)
                    skip('path_unresolved', lineno)
                    continue

            case_id = (payload.get('case_id') or expert.get('case_id')
                       or Path(index_path).parent.name)
            fout.write(json.dumps({
                'prompt': prompt,
                'decision_token': token,
                'traj': traj,
                'bev_feature': rel,
                'source_frame': frame,
                'case_id': case_id,
                'route_sha256': expert.get('route_sha256'),
                'source': expert.get('source') or 'carla_autopilot',
            }, ensure_ascii=False) + '\n')
            stats['written'] += 1

    return stats


def print_stats(stats: dict) -> None:
    """打印人类可读的校验统计。"""
    print('index_rows=%d written=%d skipped=%d' % (
        stats['index_rows'], stats['written'], stats['skipped']))
    reasons = ['bad_index_row', 'missing_feature', 'bad_payload',
               'missing_frame_id', 'missing_expert', 'bad_traj', 'bad_speed',
               'bad_prompt', 'path_unresolved']
    print('  ' + ' '.join('%s=%d' % (key, stats[key]) for key in reasons))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    parser.add_argument('--out', required=True, help='r5 SFT JSONL 输出路径')
    parser.add_argument('--index', default=DEFAULT_INDEX,
                        help='预计算索引 index.jsonl（默认 S1-0001）')
    parser.add_argument('--expert', default=DEFAULT_EXPERT,
                        help='原始专家 expert.jsonl')
    parser.add_argument('--feature-base', default=DEFAULT_FEATURE_BASE,
                        help='写进 bev_feature 的相对路径前缀（相对 sft 数据目录）')
    parser.add_argument('--sft-root', default=DEFAULT_SFT_ROOT,
                        help='相对路径解析锚点（工作站为 Open_Docker/sft_data）；'
                             '校验 bev_feature 能解析到真实 .pt，目录本身无需存在')
    return parser


def main() -> None:
    args = build_parser().parse_args()
    stats = convert(args.index, args.expert, args.out,
                    feature_base=args.feature_base, sft_root=args.sft_root)
    print_stats(stats)
    print('wrote %d samples -> %s' % (stats['written'], args.out))


if __name__ == '__main__':
    main()
