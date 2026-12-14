# -*- coding: utf-8 -*-
"""读取 agent_events.jsonl，生成数据流完整性报告。

用法：
    python dataflow_report.py <run_dir 或 agent_events.jsonl>

检查项：事件数量、帧号连续、传感器形状与有效性、BEV 非零率、ego 有限、
控制范围、最高速度、后端来源与平均推理延迟。

退出码：0 通过；1 硬错误；2 仅有警告。
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
from typing import Any


def _load(path: str) -> list[dict]:
    if os.path.isdir(path):
        candidates = [
            os.path.join(path, 'algorithm_output', 'agent_events.jsonl'),
            os.path.join(path, 'agent_events.jsonl'),
        ]
        path = next((p for p in candidates if os.path.isfile(p)), '')
    if not path or not os.path.isfile(path):
        raise FileNotFoundError('agent_events.jsonl not found under %s' % path)
    rows = []
    with open(path, encoding='utf-8') as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return rows


def _finite(value: Any, default: float = 0.0) -> float:
    try:
        out = float(value)
    except (TypeError, ValueError):
        return default
    return out if math.isfinite(out) else default


def analyse(rows: list[dict]) -> tuple[int, list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    steps = [r for r in rows if r.get('type') == 'step']
    resets = [r for r in rows if r.get('type') == 'reset']
    errors_ev = [r for r in rows if r.get('type') == 'error']

    print('events: total=%d reset=%d step=%d error=%d'
          % (len(rows), len(resets), len(steps), len(errors_ev)))
    if not resets:
        errors.append('no reset event')
    if not steps:
        errors.append('no step events')
        return 1, errors, warnings

    frames = [int(r.get('frame_id', -1)) for r in steps]
    gaps = [b - a for a, b in zip(frames, frames[1:]) if b - a != 1]
    print('frames: %d .. %d, gaps=%d' % (frames[0], frames[-1], len(gaps)))
    if gaps:
        warnings.append('non-consecutive frames: %s' % gaps[:5])

    # 传感器首帧形状
    first_sensors = steps[0].get('sensors') or {}
    print('sensors (%d):' % len(first_sensors))
    for sid, info in sorted(first_sensors.items()):
        print('  %-18s valid=%s shape=%s points=%s'
              % (sid, info.get('valid'), info.get('shape'), info.get('points')))
    if not first_sensors:
        errors.append('no sensor summaries')

    # BEV / ego / 控制
    nonzero = [_finite((r.get('bev') or {}).get('nonzero')) for r in steps]
    mean_nonzero = sum(nonzero) / max(1, len(nonzero))
    print('bev: mean_nonzero=%.4f max=%.4f' % (mean_nonzero, max(nonzero)))
    if mean_nonzero <= 0:
        warnings.append('BEV all zero (empty LiDAR or transform problem)')

    speeds = [_finite((r.get('ego') or {}).get('speed')) for r in steps]
    max_speed = max(speeds)
    invalid_ego = sum(1 for r in steps
                      if not all(math.isfinite(_finite((r.get('ego') or {}).get(k)))
                                 for k in ('x', 'y', 'yaw', 'speed')))
    print('ego: max_speed=%.2f m/s invalid=%d' % (max_speed, invalid_ego))
    if invalid_ego:
        errors.append('non-finite ego state in %d steps' % invalid_ego)
    if max_speed <= 0.05:
        warnings.append('vehicle never moved')

    throttle_ok = brake_ok = steer_ok = True
    for r in steps:
        c = r.get('control') or {}
        if not (0.0 <= _finite(c.get('throttle')) <= 1.0):
            throttle_ok = False
        if not (0.0 <= _finite(c.get('brake')) <= 1.0):
            brake_ok = False
        if not (-1.0 <= _finite(c.get('steer')) <= 1.0):
            steer_ok = False
    print('control ranges: throttle=%s brake=%s steer=%s'
          % (throttle_ok, brake_ok, steer_ok))
    if not (throttle_ok and brake_ok and steer_ok):
        errors.append('control out of range')

    backends = {}
    latencies = []
    for r in steps:
        tele = r.get('telemetry') or {}
        src = str(tele.get('source') or (r.get('prediction') or {}).get('source') or '?')
        backends[src] = backends.get(src, 0) + 1
        latency = _finite(tele.get('latency_s'))
        if latency > 0:
            latencies.append(latency)
    print('backend sources:', backends)
    if latencies:
        print('inference: mean=%.1f ms max=%.1f ms'
              % (sum(latencies) / len(latencies) * 1000,
                 max(latencies) * 1000))
    if errors_ev:
        warnings.append('runtime errors logged: %d' % len(errors_ev))
        print('first error:', errors_ev[0].get('error'))

    if errors:
        return 1, errors, warnings
    if warnings:
        return 2, errors, warnings
    return 0, errors, warnings


def _selftest() -> None:
    """内置两行临时 jsonl 自测。"""
    import tempfile
    sample = [
        {'type': 'reset', 'frame_id': 0, 'sensor_ids': ['front']},
        {'type': 'step', 'frame_id': 1, 'sensors': {'front': {'valid': True, 'shape': [900, 1600, 3]}},
         'bev': {'nonzero': 0.01},
         'ego': {'x': 0, 'y': 0, 'yaw': 0, 'speed': 1.0, 'valid': True},
         'control': {'throttle': 0.2, 'brake': 0.0, 'steer': 0.0},
         'telemetry': {'source': 'rule', 'latency_s': 0.001}},
    ]
    with tempfile.NamedTemporaryFile('w', suffix='.jsonl', delete=False, encoding='utf-8') as fh:
        for row in sample:
            fh.write(json.dumps(row) + '\n')
        name = fh.name
    code, errors, warnings = analyse(_load(name))
    os.remove(name)
    assert code == 0, (code, errors, warnings)
    print('selftest: PASS')


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('path', nargs='?', help='run 目录或 agent_events.jsonl')
    parser.add_argument('--selftest', action='store_true')
    args = parser.parse_args()
    if args.selftest or not args.path:
        _selftest()
        return 0
    try:
        rows = _load(args.path)
    except FileNotFoundError as exc:
        print('ERROR:', exc)
        return 1
    # 同一个 algorithm_output 目录可能被 check-only 与真实场景复用；
    # 只分析最后一个 reset 之后的事件，避免帧号出现假跳变。
    resets = [i for i, r in enumerate(rows) if r.get('type') == 'reset']
    if resets:
        rows = rows[resets[-1]:]
    code, errors, warnings = analyse(rows)
    for msg in errors:
        print('ERROR:', msg)
    for msg in warnings:
        print('WARN:', msg)
    print('result:', {0: 'PASS', 1: 'FAIL', 2: 'WARN'}[code])
    return code


if __name__ == '__main__':
    sys.exit(main())
