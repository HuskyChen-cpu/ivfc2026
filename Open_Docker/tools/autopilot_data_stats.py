# -*- coding: utf-8 -*-
"""统计 SFT JSONL 的数据质量，方便对比 autopilot 与规则专家产物。

输出：决策分布、traj 转角/曲率分布、速度覆盖、case 覆盖。支持一次传入多个
JSONL（例如 autopilot 数据与 227 条规则专家数据），逐文件打印报告。
不依赖 torch / numpy，纯标准库即可运行。
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import sys
from collections import Counter

_SPEED_RE = re.compile(r'velocity is\s*([-+]?\d+(?:\.\d+)?)\s*m/s')
_ANGLE_BINS = ((2.0, '0-2'), (5.0, '2-5'), (10.0, '5-10'), (20.0, '10-20'),
               (45.0, '20-45'), (90.0, '45-90'), (180.1, '90-180'))
_CURV_BINS = ((1.0, '0-1'), (5.0, '1-5'), (10.0, '5-10'),
              (30.0, '10-30'), (60.0, '30-60'), (float('inf'), '60+'))
_SPEED_BINS = ((2.0, '0-2'), (5.0, '2-5'), (10.0, '5-10'), (15.0, '10-15'),
               (20.0, '15-20'), (30.0, '20-30'), (60.1, '30-60'))


def load_jsonl(path: str) -> tuple[list[dict], int]:
    """读取 JSONL，返回 (行列表, 无法解析的行数)。"""
    rows: list[dict] = []
    bad = 0
    with open(path, encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                row = json.loads(line)
            except ValueError:
                bad += 1
                continue
            if isinstance(row, dict):
                rows.append(row)
            else:
                bad += 1
    return rows, bad


def percentile(values: list[float], q: float) -> float:
    """线性插值分位数，q 取 0~1。"""
    if not values:
        return 0.0
    ordered = sorted(values)
    if len(ordered) == 1:
        return ordered[0]
    pos = (len(ordered) - 1) * q
    low = int(math.floor(pos))
    high = min(low + 1, len(ordered) - 1)
    return ordered[low] + (ordered[high] - ordered[low]) * (pos - low)


def _bucket(value: float, bins) -> str:
    for upper, label in bins:
        if value < upper:
            return label
    return 'other'


def _histogram(values: list[float], bins, labels: list[str]) -> dict:
    counter = Counter(_bucket(v, bins) for v in values)
    return {label: counter.get(label, 0) for label in labels}


def _angle_between(v1: tuple[float, float], v2: tuple[float, float]) -> float:
    """两个 ego 系位移向量的夹角（度），带左右符号。"""
    cross = v1[0] * v2[1] - v1[1] * v2[0]
    dot = v1[0] * v2[0] + v1[1] * v2[1]
    return math.degrees(math.atan2(cross, dot))


def curvature_stats(rows: list[dict]) -> dict:
    """用连续航点算转角与曲率（|转角| / 平均段长，deg/m）。"""
    angles: list[float] = []
    curvatures: list[float] = []
    bad_traj = 0
    straight = 0
    valid_traj = 0
    per_traj_max: list[float] = []

    for row in rows:
        traj = row.get('traj')
        if (not isinstance(traj, list) or len(traj) != 6
                or any(not isinstance(p, (list, tuple)) or len(p) != 2 for p in traj)):
            bad_traj += 1
            continue
        try:
            points = [(float(p[0]), float(p[1])) for p in traj]
        except (TypeError, ValueError):
            bad_traj += 1
            continue
        vectors = [(points[i + 1][0] - points[i][0],
                    points[i + 1][1] - points[i][1]) for i in range(5)]
        traj_angles: list[float] = []
        for i in range(1, 5):
            turn = _angle_between(vectors[i - 1], vectors[i])
            length = (math.hypot(*vectors[i - 1]) + math.hypot(*vectors[i])) / 2.0
            traj_angles.append(turn)
            angles.append(turn)
            if length > 1e-6:
                curvatures.append(abs(turn) / length)
        valid_traj += 1
        max_turn = max((abs(a) for a in traj_angles), default=0.0)
        per_traj_max.append(max_turn)
        if max_turn < 2.0:
            straight += 1

    abs_angles = [abs(a) for a in angles]
    angle_labels = [label for _, label in _ANGLE_BINS]
    curv_labels = [label for _, label in _CURV_BINS]
    return {
        'valid_traj': valid_traj,
        'bad_traj': bad_traj,
        'straight_ratio': (100.0 * straight / valid_traj) if valid_traj else 0.0,
        'turn_count': len(abs_angles),
        'abs_turn_mean': sum(abs_angles) / len(abs_angles) if abs_angles else 0.0,
        'abs_turn_p50': percentile(abs_angles, 0.5),
        'abs_turn_p90': percentile(abs_angles, 0.9),
        'abs_turn_p99': percentile(abs_angles, 0.99),
        'abs_turn_max': max(abs_angles) if abs_angles else 0.0,
        'turn_hist': _histogram(abs_angles, _ANGLE_BINS, angle_labels),
        'per_traj_max_p50': percentile(per_traj_max, 0.5),
        'per_traj_max_p90': percentile(per_traj_max, 0.9),
        'curv_mean': sum(curvatures) / len(curvatures) if curvatures else 0.0,
        'curv_p90': percentile(curvatures, 0.9),
        'curv_max': max(curvatures) if curvatures else 0.0,
        'curv_hist': _histogram(curvatures, _CURV_BINS, curv_labels),
    }


def speed_stats(rows: list[dict]) -> dict:
    """从 prompt（或行内 speed 字段）抽取速度，覆盖区间与分位数。"""
    speeds: list[float] = []
    for row in rows:
        value = row.get('speed')
        if value is None:
            prompt = row.get('prompt', '')
            match = _SPEED_RE.search(prompt) if isinstance(prompt, str) else None
            value = match.group(1) if match else None
        try:
            speed = float(value)
        except (TypeError, ValueError):
            continue
        if 0.0 <= speed <= 60.0:
            speeds.append(speed)
    labels = [label for _, label in _SPEED_BINS]
    return {
        'count': len(speeds),
        'missing': len(rows) - len(speeds),
        'min': min(speeds) if speeds else 0.0,
        'max': max(speeds) if speeds else 0.0,
        'mean': sum(speeds) / len(speeds) if speeds else 0.0,
        'p10': percentile(speeds, 0.1),
        'p50': percentile(speeds, 0.5),
        'p90': percentile(speeds, 0.9),
        'hist': _histogram(speeds, _SPEED_BINS, labels),
        'zero_low_ratio': (100.0 * sum(1 for s in speeds if s < 0.5) / len(speeds))
        if speeds else 0.0,
    }


def summarize(path: str) -> dict:
    """汇总一个 SFT JSONL 的全部统计项。"""
    rows, bad = load_jsonl(path)
    decisions = Counter(str(row.get('decision_token')) for row in rows)
    cases = Counter(str(row.get('case_id')) for row in rows)
    sources = Counter(str(row.get('source')) for row in rows)
    return {
        'path': path,
        'rows': len(rows),
        'bad_json_lines': bad,
        'decisions': dict(decisions),
        'sources': dict(sources),
        'cases': dict(cases),
        'case_count': len(cases),
        'curvature': curvature_stats(rows),
        'speed': speed_stats(rows),
    }


def _print_counter(title: str, counter: dict, total: int) -> None:
    print(title)
    if not counter:
        print('  (empty)')
        return
    for key, count in sorted(counter.items(), key=lambda item: (-item[1], item[0])):
        print('  %-42s %6d (%5.1f%%)' % (key, count, 100.0 * count / max(total, 1)))


def _print_hist(title: str, hist: dict, denom: int) -> None:
    print(title)
    for key, count in hist.items():
        print('  %-10s %6d (%5.1f%%)' % (key, count, 100.0 * count / max(denom, 1)))


def print_summary(summary: dict) -> None:
    """把 summarize() 的结果打印成易读报告。"""
    print('=' * 72)
    print('SFT JSONL: %s' % summary['path'])
    print('rows: %d  bad_json_lines: %d  cases: %d'
          % (summary['rows'], summary['bad_json_lines'], summary['case_count']))
    _print_counter('source distribution:', summary['sources'], summary['rows'])
    _print_counter('decision distribution:', summary['decisions'], summary['rows'])

    curv = summary['curvature']
    print('trajectory curvature:')
    print('  valid_traj=%d bad_traj=%d straight(<2deg)=%.1f%%'
          % (curv['valid_traj'], curv['bad_traj'], curv['straight_ratio']))
    print('  abs turn deg: mean=%.2f p50=%.2f p90=%.2f p99=%.2f max=%.2f (n=%d)'
          % (curv['abs_turn_mean'], curv['abs_turn_p50'], curv['abs_turn_p90'],
             curv['abs_turn_p99'], curv['abs_turn_max'], curv['turn_count']))
    print('  per-traj max turn deg: p50=%.2f p90=%.2f'
          % (curv['per_traj_max_p50'], curv['per_traj_max_p90']))
    print('  curvature deg/m: mean=%.2f p90=%.2f max=%.2f'
          % (curv['curv_mean'], curv['curv_p90'], curv['curv_max']))
    _print_hist('  abs turn histogram (deg):', curv['turn_hist'], curv['turn_count'])
    _print_hist('  curvature histogram (deg/m):', curv['curv_hist'], curv['turn_count'])

    speed = summary['speed']
    print('speed coverage (m/s):')
    print('  count=%d missing=%d min=%.2f p10=%.2f p50=%.2f mean=%.2f p90=%.2f '
          'max=%.2f near_zero(<0.5)=%.1f%%'
          % (speed['count'], speed['missing'], speed['min'], speed['p10'],
             speed['p50'], speed['mean'], speed['p90'], speed['max'],
             speed['zero_low_ratio']))
    _print_hist('  speed histogram (m/s):', speed['hist'], speed['count'])

    print('case coverage (%d):' % summary['case_count'])
    for case, count in sorted(summary['cases'].items(),
                              key=lambda item: (-item[1], item[0])):
        print('  %-42s %6d' % (case, count))


def main() -> None:
    p = argparse.ArgumentParser(description='SFT JSONL 数据质量统计（决策/曲率/速度/case）。')
    p.add_argument('input', nargs='+', help='一个或多个 SFT JSONL')
    p.add_argument('--json', default='', help='可选：把统计结果写成 JSON 文件')
    a = p.parse_args()

    summaries = []
    for path in a.input:
        if not os.path.isfile(path):
            print('warning: file not found: %s' % path, file=sys.stderr)
            continue
        summary = summarize(path)
        summaries.append(summary)
        print_summary(summary)
    if a.json:
        out_dir = os.path.dirname(os.path.abspath(a.json))
        if out_dir:
            os.makedirs(out_dir, exist_ok=True)
        with open(a.json, 'w', encoding='utf-8') as f:
            json.dump(summaries, f, ensure_ascii=False, indent=2)
        print('wrote statistics -> %s' % a.json)


if __name__ == '__main__':
    main()
