# -*- coding: utf-8 -*-
"""Phase 1 Task 1.3 的轻量辅助工具：estimate / slim / report。

三个子命令都不依赖 torch、不读大文件、不碰原始采集数据：

* ``estimate``：只读 expert.jsonl，按 stride / history-frames 规划样本数并估算
  .pt 与轻量 JSONL 的磁盘占用（供 preprocess_stream.sh 的 DRY_RUN 使用）。
* ``slim``：把 build_automot_index.py 产出的完整索引压成只含
  ``feature`` / ``label_id`` / ``frame_window`` 三个字段的轻量 JSONL。
* ``report``：根据实际（或预估）字节数打印磁盘统计、压缩比与 PASS/WARN 验收。

label_id 复用 ``convert_collect_sft.build_decision_vocab()`` 的 5^3=125 词表，
不为未知 token 编造 id（直接跳过并计数）。
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from typing import Any

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

from convert_collect_sft import build_decision_vocab  # noqa: E402

# 单个 .pt 的粗略 torch.save 容器开销；仅用于 DRY_RUN 预估，不参与真实统计
TORCH_SAVE_OVERHEAD_BYTES = 2048
# 轻量索引每行约 3 个小字段（feature 路径 + int + 4 个帧号）
JSONL_BYTES_PER_ROW = 192
# 验收阈值：特征目录必须小于原始目录的 10%（瘦身 90%）
MAX_FEATURE_RATIO = 0.10


# ---------------------------------------------------------------------------
# estimate：只读规划
# ---------------------------------------------------------------------------
def count_expert_rows(path: str, *, stride: int = 10,
                      history_frames: int = 4) -> dict[str, int]:
    """统计有效帧、抽样帧与可生成的 4 帧窗口数（与两个现有工具口径一致）。"""
    if stride < 1 or history_frames < 1:
        raise ValueError('stride / history_frames 必须 >= 1')
    rows = 0
    with open(path, encoding='utf-8') as fin:
        for line in fin:
            line = line.strip()
            if not line:
                continue
            try:
                record = json.loads(line)
            except ValueError:
                continue
            if not isinstance(record, dict) or record.get('frame_id') is None:
                continue
            rows += 1
    sampled = (rows + stride - 1) // stride  # len(rows[::stride])
    windows = max(0, sampled - history_frames + 1)
    return {'rows': rows, 'sampled': sampled, 'windows': windows}


def estimate(expert_jsonl: str, *, stride: int = 10, history_frames: int = 4,
             bev_size: int = 256, history_h: int = 256,
             history_w: int = 512, bev_channels: int = 1) -> dict[str, Any]:
    """DRY_RUN 预估：返回样本数、单特征字节数与目录总字节数。"""
    counts = count_expert_rows(expert_jsonl, stride=stride,
                               history_frames=history_frames)
    # bev_grid: [C, bev_size, bev_size] float32；history_rgb: [4, 3, h, w] uint8
    per_feature = (int(bev_channels) * bev_size * bev_size * 4
                   + 4 * 3 * history_h * history_w
                   + TORCH_SAVE_OVERHEAD_BYTES)
    windows = counts['windows']
    result: dict[str, Any] = dict(counts)
    result.update({
        'stride': stride,
        'history_frames': history_frames,
        'bev_size': bev_size,
        'bev_channels': int(bev_channels),
        'history_size': [history_h, history_w],
        'bytes_per_feature': per_feature,
        'feature_bytes': windows * per_feature,
        'jsonl_lines': windows,
        'jsonl_bytes': windows * JSONL_BYTES_PER_ROW,
        'estimated_total_bytes': windows * (per_feature + JSONL_BYTES_PER_ROW),
    })
    return result


# ---------------------------------------------------------------------------
# slim：完整索引 -> 轻量索引
# ---------------------------------------------------------------------------
def slim_rows(input_jsonl: str, output_jsonl: str) -> dict[str, int]:
    """写出只含 feature / label_id / frame_window 的 JSONL，返回剔除统计。

    没有匹配 .pt、token 不在词表、frame_window 非法的行直接跳过，绝不写
    null 特征或伪造 label，保证下游拿到的一定是可直接加载的样本。
    """
    vocab = build_decision_vocab()
    if not isinstance(vocab, dict):
        raise TypeError('decision vocab 不是 dict')
    parent = os.path.dirname(os.path.abspath(output_jsonl))
    os.makedirs(parent, exist_ok=True)
    stats = {'kept': 0, 'bad_json': 0, 'missing_feature': 0,
             'unknown_label': 0, 'bad_frame_window': 0}
    with open(input_jsonl, encoding='utf-8') as fin, \
            open(output_jsonl, 'w', encoding='utf-8') as fout:
        for line in fin:
            line = line.strip()
            if not line:
                continue
            try:
                row = json.loads(line)
            except ValueError:
                stats['bad_json'] += 1
                continue
            if not isinstance(row, dict):
                stats['bad_json'] += 1
                continue

            # build_automot_index.py 的主字段是 bev_feature；兼容 feature 别名。
            feature = row.get('bev_feature') or row.get('feature')
            if not isinstance(feature, str) or not feature:
                stats['missing_feature'] += 1
                continue
            label_id = vocab.get(row.get('decision_token'))
            if label_id is None:
                stats['unknown_label'] += 1
                continue
            window = row.get('frame_window')
            if window is None:
                window = row.get('history_frames')
            if (not isinstance(window, list) or not window
                    or any(not isinstance(value, int) for value in window)):
                stats['bad_frame_window'] += 1
                continue

            fout.write(json.dumps({
                'feature': feature,
                'label_id': int(label_id),
                'frame_window': [int(value) for value in window],
            }, ensure_ascii=False) + '\n')
            stats['kept'] += 1
    return stats


# ---------------------------------------------------------------------------
# report：统计 + 验收
# ---------------------------------------------------------------------------
def human_bytes(value: float) -> str:
    """按 GiB/MiB/KiB 打印，保持与 du -h 接近的可读性。"""
    value = float(value)
    for unit, power in (('GiB', 3), ('MiB', 2), ('KiB', 1)):
        factor = 1024.0 ** power
        if value >= factor:
            return '%.2f %s' % (value / factor, unit)
    return '%.0f B' % max(value, 0.0)


def ratio_stats(original_bytes: int, feature_bytes: int,
                jsonl_lines: int) -> dict[str, Any]:
    """压缩比与是否达标的纯函数，便于单测。"""
    if original_bytes <= 0:
        raise ValueError('original_bytes 必须 > 0')
    if feature_bytes < 0:
        raise ValueError('feature_bytes 不能为负')
    percent = 100.0 * feature_bytes / original_bytes
    ratio = (original_bytes / feature_bytes) if feature_bytes > 0 else float('inf')
    return {
        'original_bytes': int(original_bytes),
        'feature_bytes': int(feature_bytes),
        'jsonl_lines': int(jsonl_lines),
        'percent': percent,
        'ratio': ratio,
        'pass': percent < 100.0 * MAX_FEATURE_RATIO,
        'threshold_percent': 100.0 * MAX_FEATURE_RATIO,
    }


def report(original_bytes: int, feature_bytes: int, jsonl_lines: int,
           *, estimated: bool = False, original_path: str = '',
           feature_path: str = '', jsonl_path: str = '') -> dict[str, Any]:
    """打印磁盘统计与 PASS/WARN；返回结构化结果供调用方检查。"""
    stats = ratio_stats(original_bytes, feature_bytes, jsonl_lines)
    tag = 'estimated' if estimated else 'actual'
    print('[stats:%s] original dir: %s (%d bytes)%s'
          % (tag, human_bytes(original_bytes), original_bytes,
             ' <- ' + original_path if original_path else ''))
    ratio_text = ('%.1fx' % stats['ratio']) if stats['ratio'] != float('inf') else 'n/a'
    print('[stats:%s] feature dir: %s (%d bytes)%s'
          % (tag, human_bytes(feature_bytes), feature_bytes,
             ' <- ' + feature_path if feature_path else ''))
    print('[stats:%s] lightweight JSONL: %d line(s)%s'
          % (tag, jsonl_lines, ' <- ' + jsonl_path if jsonl_path else ''))
    print('[stats:%s] compression: %s smaller; feature = %.2f%% of original'
          % (tag, ratio_text, stats['percent']))
    if stats['pass']:
        print('[PASS] feature dir < 10% of original (数据瘦身 90% 达标)')
    else:
        print('[WARN] feature dir >= 10% of original (未达到瘦身 90%)')
    return stats


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------
def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest='command', required=True)

    est = sub.add_parser('estimate', help='只读估算 .pt / 轻量索引大小')
    est.add_argument('--expert', required=True, help='expert.jsonl 路径')
    est.add_argument('--stride', type=int, default=10)
    est.add_argument('--history-frames', type=int, default=4)
    est.add_argument('--bev-size', type=int, default=256)
    est.add_argument('--bev-channels', type=int, default=1,
                     help='official1ch=1；旧 ivfc6ch=6')
    est.add_argument('--history-h', type=int, default=256)
    est.add_argument('--history-w', type=int, default=512)
    est.add_argument('--field', default=None,
                     help='只输出某个估计值（如 feature_bytes），供 shell 读取')

    slim = sub.add_parser('slim', help='完整索引 -> 轻量索引')
    slim.add_argument('--input', required=True)
    slim.add_argument('--output', required=True)

    rep = sub.add_parser('report', help='打印统计 + PASS/WARN')
    rep.add_argument('--original-bytes', type=int, required=True)
    rep.add_argument('--feature-bytes', type=int, required=True)
    rep.add_argument('--jsonl-lines', type=int, default=0)
    rep.add_argument('--estimated', action='store_true')
    rep.add_argument('--original-path', default='')
    rep.add_argument('--feature-path', default='')
    rep.add_argument('--jsonl-path', default='')
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)
    if args.command == 'estimate':
        result = estimate(args.expert, stride=args.stride,
                          history_frames=args.history_frames,
                          bev_size=args.bev_size,
                          history_h=args.history_h, history_w=args.history_w,
                          bev_channels=args.bev_channels)
        if args.field:
            if args.field not in result:
                raise SystemExit('未知估计字段: %s' % args.field)
            print(result[args.field])
            return 0
        print('[estimate] expert=%s' % args.expert)
        print('[estimate] frames=%d sampled@stride=%d windows=%d'
              % (result['rows'], result['sampled'], result['windows']))
        print('[estimate] per .pt ~= %d bytes (bev %dx%dx%d f32 + history 4x3x%dx%d u8)'
              % (result['bytes_per_feature'], result['bev_size'],
                 result['bev_size'], result['bev_channels'],
                 result['history_size'][0], result['history_size'][1]))
        print('[estimate] projected .pt bytes=%d, JSONL lines=%d (~%d bytes)'
              % (result['feature_bytes'], result['jsonl_lines'],
                 result['jsonl_bytes']))
    elif args.command == 'slim':
        stats = slim_rows(args.input, args.output)
        print('slim: kept=%d skipped(missing_feature=%d unknown_label=%d '
              'bad_frame_window=%d bad_json=%d) -> %s'
              % (stats['kept'], stats['missing_feature'], stats['unknown_label'],
                 stats['bad_frame_window'], stats['bad_json'], args.output))
    else:
        report(args.original_bytes, args.feature_bytes, args.jsonl_lines,
               estimated=args.estimated, original_path=args.original_path,
               feature_path=args.feature_path, jsonl_path=args.jsonl_path)
    return 0


if __name__ == '__main__':
    sys.exit(main())
