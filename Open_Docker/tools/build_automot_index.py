# -*- coding: utf-8 -*-
"""把 CARLA Autopilot 采集产物格式化为 AutoMoT「索引式」JSONL。

设计依据（均来自 AutoMoT 官方仓库，不凭空造字段）
------------------------------------------------
1. ``Automot/mot/data/automot/create_pdm_lite_bev_encoder_jsonl.py``：
   官方索引转换只做两件事——按 ``front`` 路径推导 ``bev_encoder_feature``
   与 ``bev_encoder_feature_frame``，并把 human turn 的 ``<front>`` 替换为
   ``<bev>``。本工具沿用同样的字段，另按用户要求额外写 ``transfuser_feature``
   / ``transfuser_feature_frame``（同一份 .pt 的别名，方便对接我们的 SFT 侧）。
2. ``Automot/mot/data/automot/pdm_lite_bev_encoder_dataset.py``：
   loader 实际读取 ``bev_encoder_feature``（相对 image_dir 的路径）、
   ``bev_encoder_feature_frame``（按 ``str(frame).zfill(4)`` 匹配 pt 内
   ``frame_nums``）、``front`` / ``image``（历史前视 RGB）、``conversations``
   中的 ``<image>`` / ``<bev>`` 标记、扁平 ``trajectory``（12 个数 = 6x2），
   以及从 prompt 文本里正则解析的 ``velocity is ... m/s`` 和
   ``target point is (...), (...)``。这些都按官方真实格式产出。
3. ``train/ivfc_sft.py::SFTJsonlDataset``：必须含 ``prompt`` /
   ``decision_token`` / ``traj``（严格 6x2），``bev_feature`` 只是引用。
   ``parse_decision_sequence()``（leaderboard/team_code/automot_utils.py）
   把决策 token 解析成 ``now, +1s, +2s`` 三个槽位，因此本工具复用
   ``convert_collect_sft.decision_token`` 的三段式字符串，并额外把未来
   +1s/+2s/+3s 三个采样点的动作写进 ``meta_action_tokens``（有真实后续帧才写，
   否则为 null，不编造）。

采样约定
--------
采集是 20Hz，--stride 默认 10 → 2Hz（0.5s/帧）。默认 --history-frames=4
表示窗口取 [t-1.5s, t-1.0s, t-0.5s, t] 四帧历史前视 RGB；轨迹 traj 直接取
expert 自带的未来 3s 6x2 路点，不另造标签。

特征文件
--------
本工具**不写 .pt**；它只创建特征目录并按 ``--feature-glob``（默认扫描特征目录）
用文件名里的帧号 / case 匹配已有 .pt，写相对路径。缺失时字段写 null 并在
stdout 打印 [WARN]，绝不生成占位 .pt。预计算真实 .pt 请用
``precompute_automot_features.py``。
"""
from __future__ import annotations

import argparse
import glob
import hashlib
import json
import os
import re
import sys
from collections import Counter
from contextlib import ExitStack
from typing import Any, Iterable

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

from convert_collect_sft import build_prompt, decision_token  # noqa: E402
from convert_autopilot_sft import (  # noqa: E402
    _find_key, load_context, resolve_inputs, validate_row,
)

SOURCE_NAME = 'carla_autopilot'
MANIFEST_NAMES = ('manifest.json', 'case.json', 'summary.json',
                  'run_manifest.json', 'report.json')
META_ALIASES = {
    'scene': ('scene', 'scene_type', 'scenario', 'scenario_type'),
    'weather': ('weather', 'weather_name', 'weather_condition', 'condition'),
    'traffic_light': ('traffic_light', 'traffic_light_state',
                      'trafficlight', 'tl_state'),
    'pedestrian': ('pedestrian', 'pedestrian_count', 'ped', 'walker', 'walkers'),
    'case_id': ('case_id', 'case', 'route_id'),
    'route_sha256': ('route_sha256', 'route_hash'),
    'path': ('path', 'case_path', 'route_path'),  # 内部用：解析天气/灯/行人词元
}
_WEATHER_TOKENS = ('clear_day', 'clear_night', 'wet_day', 'wet_night',
                   'cloudy', 'rain', 'rainy', 'fog', 'foggy', 'snow', 'storm')
_CASE_RE = re.compile(r'(?<![A-Za-z0-9])([A-Za-z]\d+-\d+)(?![A-Za-z0-9])')
_FRAME_NAMED_RE = re.compile(r'frame[_-]?(\d+)', re.I)


# ---------------------------------------------------------------------------
# 元数据
# ---------------------------------------------------------------------------
def _as_int(value: Any) -> int | None:
    """把 frame_id 转成整数；无法转换时返回 None。"""
    if isinstance(value, bool):
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _parse_path_metadata(ctx: dict) -> None:
    """从 case.json 的 ``path`` 字段补充 weather / traffic_light / pedestrian。

    只取真实清单里出现的词元（例如 ``.../L1/clear_day/none/seed_0000``），
    解析不到的字段保持 None，不猜测。
    """
    raw = ctx.get('path')
    if not isinstance(raw, str):
        return
    parts = [part for part in re.split(r'[\\/]+', raw) if part]
    if ctx.get('weather') is None:
        for part in parts:
            low = part.lower()
            if any(token in low for token in _WEATHER_TOKENS):
                ctx['weather'] = part
                break
    for part in parts:
        low = part.lower()
        if ctx.get('traffic_light') is None and (
                low.startswith(('tl_', 'traffic_light_', 'light_'))):
            ctx['traffic_light'] = part
        if ctx.get('pedestrian') is None and (
                low.startswith(('ped_', 'pedestrian_', 'walker_'))):
            ctx['pedestrian'] = part


def load_metadata(path: str) -> dict:
    """从 expert.jsonl 附近的清单里收集 case / scene / weather 等元数据。"""
    ctx: dict = {}
    directory = os.path.dirname(os.path.abspath(path))
    search_dirs = [directory]
    parent = directory
    for _ in range(4):  # autopilot -> evaluation/case -> case 目录 -> run 目录
        parent = os.path.dirname(parent)
        if not parent or parent in search_dirs:
            break
        search_dirs.append(parent)

    for directory in search_dirs:
        for name in MANIFEST_NAMES:
            manifest = os.path.join(directory, name)
            if not os.path.isfile(manifest):
                continue
            try:
                with open(manifest, encoding='utf-8') as f:
                    data = json.load(f)
            except (OSError, ValueError):
                continue
            for field, aliases in META_ALIASES.items():
                if ctx.get(field) is not None:
                    continue
                for alias in aliases:
                    value = _find_key(data, alias)
                    if value is not None:
                        ctx[field] = value
                        break
            _parse_path_metadata(ctx)

    ctx.update({k: v for k, v in load_context(path).items() if v is not None})
    _parse_path_metadata(ctx)
    return ctx


# ---------------------------------------------------------------------------
# 特征匹配
# ---------------------------------------------------------------------------
def _frame_from_name(path: str) -> int | None:
    """按文件名提取帧号：优先 ``frame_<n>``，否则取最后一段纯数字。"""
    stem = os.path.splitext(os.path.basename(path))[0]
    match = _FRAME_NAMED_RE.search(stem)
    if match:
        return int(match.group(1))
    groups = re.findall(r'\d+', stem)
    return int(groups[-1]) if groups else None


class FeatureMatcher:
    """把 .pt 按「case + 帧号」或「帧号」匹配到样本。"""

    def __init__(self, patterns: Iterable[str], feature_dir: str) -> None:
        found: set[str] = set()
        all_patterns = list(patterns) + [os.path.join(feature_dir, '**', '*.pt')]
        for pattern in all_patterns:
            for match in glob.glob(pattern, recursive=True):
                if os.path.isfile(match):
                    found.add(os.path.normpath(os.path.abspath(match)))
        self.paths = sorted(found)
        self.by_frame: dict[int, list[str]] = {}
        self.by_case_frame: dict[tuple[str, int], str] = {}
        for path in self.paths:
            frame = _frame_from_name(path)
            if frame is None:
                continue
            self.by_frame.setdefault(frame, []).append(path)
            for case in _CASE_RE.findall(path.replace(os.sep, '/')):
                self.by_case_frame.setdefault((case, frame), path)

    def match(self, case_id: str | None, frame: int) -> tuple[str | None, bool]:
        """返回 ``(路径, 是否帧号歧义)``；找不到时路径为 None。"""
        if case_id and (case_id, frame) in self.by_case_frame:
            return self.by_case_frame[(case_id, frame)], False
        candidates = self.by_frame.get(frame, [])
        if not candidates:
            return None, False
        return candidates[0], len(candidates) > 1


def _relative(path: str, root: str) -> str:
    """转成 POSIX 相对路径，便于交给 loader 与 ``image_dir`` 拼接。"""
    try:
        return os.path.relpath(os.path.abspath(path), os.path.abspath(root)).replace(os.sep, '/')
    except ValueError:  # 跨盘符（Windows）时退回绝对路径
        return path.replace(os.sep, '/')


# ---------------------------------------------------------------------------
# 样本构造
# ---------------------------------------------------------------------------
def _camera_path(autopilot_dir: str, frame: int, camera_id: str,
                 image_root: str) -> str | None:
    """仅当真实 jpg 存在时返回相对 image_root 的路径。"""
    path = os.path.join(autopilot_dir, 'cameras', camera_id, '%09d.jpg' % frame)
    if os.path.isfile(path):
        return _relative(path, image_root)
    return None


def _meta_action_word(row: dict) -> str:
    """从一行 expert 的控制量取单时间点动作词（复用官方三段式 token）。"""
    return decision_token(row.get('control') or {}).split(',')[0].strip()


def build_samples(files: list[str], *, stride: int, history_frames: int,
                  matcher: FeatureMatcher, feature_root: str, image_root: str,
                  camera_id: str, case_id: str | None,
                  route_sha256: str | None, max_samples: int,
                  stats: dict) -> Iterable[dict]:
    """按 2Hz 抽帧并生成 4 帧历史窗口样本（流式产出）。"""
    for path in files:
        ctx = load_metadata(path)
        autopilot_dir = os.path.dirname(os.path.abspath(path))
        with open(path, encoding='utf-8') as fin:
            rows: list[dict] = []
            for line in fin:
                line = line.strip()
                if not line:
                    continue
                stats['total'] += 1
                try:
                    row = json.loads(line)
                except ValueError:
                    stats['skipped']['bad_json'] += 1
                    continue
                if not isinstance(row, dict):
                    stats['skipped']['bad_json'] += 1
                    continue
                reason = validate_row(row)
                if reason:
                    stats['skipped'][reason] += 1
                    continue
                frame = _as_int(row.get('frame_id'))
                if frame is None:
                    stats['skipped']['bad_frame_id'] += 1
                    continue
                rows.append(row)

        sampled = rows[::stride]
        stats['sampled'] += len(sampled)
        if len(sampled) < history_frames:
            stats['skipped']['short_history'] += len(sampled)
            continue

        row_case = ctx.get('case_id') or case_id
        row_route = ctx.get('route_sha256') or route_sha256
        for anchor_pos in range(history_frames - 1, len(sampled)):
            if max_samples and stats['kept'] >= max_samples:
                stats['skipped']['max_samples'] += 1
                continue
            window = sampled[anchor_pos - history_frames + 1:anchor_pos + 1]
            anchor = window[-1]
            frame = _as_int(anchor['frame_id'])
            assert frame is not None

            feature_abs, ambiguous = matcher.match(row_case, frame)
            if feature_abs is None:
                print('[WARN] no .pt feature for case=%s frame=%s; write null' % (
                    row_case, frame))
                stats['missing_features'] += 1
            else:
                if ambiguous:
                    stats['ambiguous_features'] += 1
                stats['matched_features'] += 1
            feature_rel = _relative(feature_abs, feature_root) if feature_abs else None

            speed = float(anchor['ego']['speed'])
            tp = anchor.get('target_point') or [0.0, 0.0]
            ntp = anchor.get('next_target_point') or [10.0, 0.0]
            token = decision_token(anchor['control'])
            history_ids = [_as_int(row['frame_id']) for row in window]
            images = [p for p in (
                _camera_path(autopilot_dir, fid, camera_id, image_root)
                for fid in history_ids if fid is not None
            ) if p]
            front = images[-1:]  # 当前帧前视，供 loader 的在线 BEV fallback 使用

            # 未来 +1s/+2s/+3s 三个采样点（2Hz 下分别是 +2/+4/+6 步）。
            meta_tokens: list[str | None] = []
            for step in (2, 4, 6):
                target = anchor_pos + step
                meta_tokens.append(
                    _meta_action_word(sampled[target]) if target < len(sampled) else None
                )

            future = [float(value) for point in anchor['traj'] for value in point]
            item = {
                # SFTJsonlDataset 的真实必填字段
                'prompt': build_prompt(speed, tp, ntp),
                'decision_token': token,
                'traj': anchor['traj'],
                'bev_feature': feature_rel,
                # AutoMoT 官方 PDM-Lite loader 的真实索引字段
                'bev_encoder_feature': feature_rel,
                'bev_encoder_feature_frame': '%04d' % frame,
                'front': front,
                'image': images,
                'conversations': [
                    {
                        'from': 'human',
                        'value': '<image>' * len(images) + '<bev>'
                                 + build_prompt(speed, tp, ntp),
                    },
                    {'from': 'gpt', 'value': token},
                ],
                'trajectory': future,
                'id': '%s/%d' % (row_case, frame),
                # 用户要求的别名：同一份 .pt 与帧索引
                'transfuser_feature': feature_rel,
                'transfuser_feature_frame': frame,
                # 场景 / 天气 / 信号灯 / 行人等元数据（缺失保持 null）
                'case_id': row_case,
                'scene': ctx.get('scene'),
                'weather': ctx.get('weather'),
                'traffic_light': ctx.get('traffic_light'),
                'pedestrian': ctx.get('pedestrian'),
                'route_sha256': row_route,
                'source': SOURCE_NAME,
                'source_frame': frame,
                'history_frames': history_ids,
                'meta_action_tokens': meta_tokens,
            }
            stats['kept'] += 1
            stats['decisions'][token] += 1
            stats['scenes'][str(ctx.get('scene'))] += 1
            yield item


# ---------------------------------------------------------------------------
# 输出（主索引 + split + 按 scene 分组）
# ---------------------------------------------------------------------------
def _split_name(seed: int, case_id: str | None, frame: int,
                ratios: dict[str, float]) -> str:
    """用稳定哈希分 split，避免文件顺序 / 并行写导致漂移。"""
    digest = hashlib.sha256(
        ('%d:%s:%d' % (seed, case_id, frame)).encode('utf-8')
    ).hexdigest()
    value = int(digest[:8], 16) / float(0x100000000)
    cum = 0.0
    for name in ('train', 'val', 'test'):
        cum += ratios.get(name, 0.0)
        if value < cum:
            return name
    return 'train'


def _safe_name(value: Any) -> str:
    return re.sub(r'[^A-Za-z0-9_.-]+', '_', str(value)).strip('_') or 'unknown'


class JsonlWriters:
    """按需打开并写入主索引 / split / scene 分组文件。"""

    def __init__(self, out_path: str, *, group_by_scene: bool,
                 ratios: dict[str, float]) -> None:
        self.out_path = os.path.abspath(out_path)
        self.group_by_scene = group_by_scene
        self.ratios = ratios
        self._stack = ExitStack()
        self._handles: dict[str, Any] = {}
        self.paths: list[str] = []

    def _handle(self, path: str) -> Any:
        key = os.path.abspath(path)
        if key not in self._handles:
            os.makedirs(os.path.dirname(key) or '.', exist_ok=True)
            self._handles[key] = self._stack.enter_context(
                open(key, 'w', encoding='utf-8'))
            self.paths.append(key)
        return self._handles[key]

    def write(self, row: dict, *, scene: Any, split: str | None) -> None:
        base = self.out_path[:-6] if self.out_path.endswith('.jsonl') else self.out_path
        targets = [self.out_path]
        if split:
            targets.append('%s.%s.jsonl' % (base, split))
        if self.group_by_scene:
            scene_name = _safe_name(scene)
            targets.append('%s.%s.jsonl' % (base, scene_name))
            if split:
                targets.append('%s.%s.%s.jsonl' % (base, scene_name, split))
        line = json.dumps(row, ensure_ascii=False) + '\n'
        for path in targets:
            self._handle(path).write(line)

    def close(self) -> None:
        self._stack.close()


def convert(inputs: list[str], out_path: str, *, stride: int = 10,
            history_frames: int = 4, feature_dir: str | None = None,
            feature_root: str | None = None, image_root: str | None = None,
            feature_globs: Iterable[str] = (), camera_id: str = 'front',
            train_ratio: float = 0.9, val_ratio: float = 0.1,
            test_ratio: float = 0.0, group_by_scene: bool = False,
            seed: int = 42, max_samples: int = 0, case_id: str | None = None,
            route_sha256: str | None = None) -> dict:
    """主入口：读取所有输入并写出索引 JSONL，返回统计信息。"""
    if stride < 1:
        raise ValueError('stride 必须 >= 1')
    if history_frames < 1:
        raise ValueError('history_frames 必须 >= 1')
    if max_samples < 0:
        raise ValueError('max_samples 必须 >= 0')
    ratios = {'train': train_ratio, 'val': val_ratio, 'test': test_ratio}
    if any(value < 0 for value in ratios.values()):
        raise ValueError('split 比例不能为负')
    if abs(sum(ratios.values()) - 1.0) > 1e-6:
        raise ValueError('train/val/test 比例之和必须为 1')

    files = resolve_inputs(list(inputs))
    if not files:
        raise FileNotFoundError('没有找到任何 expert.jsonl')

    out_path = os.path.abspath(out_path)
    out_parent = os.path.dirname(out_path)
    if feature_root is None:
        feature_root = out_parent
    if feature_dir is None:
        feature_dir = os.path.join(out_parent, 'automot_features')
    if image_root is None:
        image_root = feature_root
    os.makedirs(feature_dir, exist_ok=True)  # 只建目录，绝不生成占位 .pt

    matcher = FeatureMatcher(feature_globs, feature_dir)
    stats: dict = {
        'inputs': files, 'total': 0, 'sampled': 0, 'kept': 0,
        'skipped': Counter(), 'decisions': Counter(), 'scenes': Counter(),
        'matched_features': 0, 'missing_features': 0, 'ambiguous_features': 0,
        'feature_dir': feature_dir, 'feature_root': feature_root,
        'outputs': [], 'splits': Counter(),
    }
    writers = JsonlWriters(out_path, group_by_scene=group_by_scene, ratios=ratios)
    try:
        for item in build_samples(
            files, stride=stride, history_frames=history_frames,
            matcher=matcher, feature_root=feature_root, image_root=image_root,
            camera_id=camera_id, case_id=case_id, route_sha256=route_sha256,
            max_samples=max_samples, stats=stats,
        ):
            split = None
            if any(value > 0 for value in ratios.values()):
                split = _split_name(seed, item.get('case_id'),
                                    int(item['transfuser_feature_frame']), ratios)
                stats['splits'][split] += 1
            writers.write(item, scene=item.get('scene'), split=split)
    finally:
        writers.close()
    stats['outputs'] = writers.paths
    stats['skipped'] = dict(stats['skipped'])
    stats['decisions'] = dict(stats['decisions'])
    stats['scenes'] = dict(stats['scenes'])
    stats['splits'] = dict(stats['splits'])

    print('inputs: %d file(s)' % len(files))
    print('total frames: %d, sampled @stride=%d: %d, kept: %d'
          % (stats['total'], stride, stats['sampled'], stats['kept']))
    print('features: matched=%d missing=%d ambiguous=%d -> %s'
          % (stats['matched_features'], stats['missing_features'],
             stats['ambiguous_features'], feature_dir))
    print('outputs: ' + ', '.join(stats['outputs']))
    if stats['skipped']:
        print('skipped: ' + ', '.join('%s=%d' % (k, v)
                                     for k, v in sorted(stats['skipped'].items())))
    return stats


def main() -> None:
    parser = argparse.ArgumentParser(
        description='CARLA Autopilot expert.jsonl -> AutoMoT indexed JSONL.')
    parser.add_argument('input', nargs='+',
                        help='expert.jsonl / glob / runs 根目录（可多个）')
    parser.add_argument('-o', '--out', required=True, help='输出索引 JSONL 路径')
    parser.add_argument('--feature-dir', default=None,
                        help='预计算 .pt 目录（默认 <out 目录>/automot_features）')
    parser.add_argument('--feature-root', default=None,
                        help='索引中 .pt 相对路径的基准目录（默认 <out 目录>）')
    parser.add_argument('--image-root', default=None,
                        help='索引中 jpg 相对路径的基准目录（默认同 --feature-root）')
    parser.add_argument('--feature-glob', action='append', default=[],
                        help='已有 .pt 的 glob（可重复；默认扫描 feature-dir）')
    parser.add_argument('--camera-id', default='front', help='历史前视相机的 sensor id')
    parser.add_argument('--stride', type=int, default=10,
                        help='每 N 个 20Hz 帧取 1 帧（默认 10 = 2Hz）')
    parser.add_argument('--history-frames', type=int, default=4,
                        help='历史窗口帧数（默认 4，覆盖约 1.5s）')
    parser.add_argument('--train-ratio', type=float, default=0.9)
    parser.add_argument('--val-ratio', type=float, default=0.1)
    parser.add_argument('--test-ratio', type=float, default=0.0)
    parser.add_argument('--group-by-scene', action='store_true',
                        help='额外按 scene type 分组写文件')
    parser.add_argument('--seed', type=int, default=42)
    parser.add_argument('--max-samples', type=int, default=0, help='0=不限')
    parser.add_argument('--case-id', default=None, help='清单缺失时使用的 case_id')
    parser.add_argument('--route-sha256', default=None,
                        help='清单缺失时使用的 route_sha256')
    args = parser.parse_args()
    convert(args.input, args.out, stride=args.stride,
            history_frames=args.history_frames, feature_dir=args.feature_dir,
            feature_root=args.feature_root, image_root=args.image_root,
            feature_globs=args.feature_glob, camera_id=args.camera_id,
            train_ratio=args.train_ratio, val_ratio=args.val_ratio,
            test_ratio=args.test_ratio, group_by_scene=args.group_by_scene,
            seed=args.seed, max_samples=args.max_samples,
            case_id=args.case_id, route_sha256=args.route_sha256)


if __name__ == '__main__':
    main()
