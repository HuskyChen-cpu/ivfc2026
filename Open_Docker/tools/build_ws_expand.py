#!/usr/bin/env python3
"""生成工作站采集计划，与本地 mixed_expand.tsv 完全不重叠。

本地负责 S2 + S1 直道 + S6 摸底；工作站负责其余场景的“分科刷题”：
S3/S4/S5/S7/S8/S9/news8 为主，S1 取本地没用的直道/左转，S6 取不同 site。
输出 autopilot_collect/ws_expand.tsv，9 列（含 backend）。
"""
from __future__ import annotations
import csv
import json
import os
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LOCAL = os.path.join(ROOT, 'autopilot_collect', 'mixed_expand.tsv')
CATALOG = '/tmp/ivfc_catalog.tsv'
VAL = os.path.join(ROOT, 'tools', 'autopilot_validation_set.json')
OUT = os.path.join(ROOT, 'autopilot_collect', 'ws_expand.tsv')

CATEGORY = {
    'S1': 'unprotected_left_turn',
    'S2': 'cut_in_merge',
    'S3': 'weather_lighting_challenge',
    'S4': 'weather_lighting_challenge',
    'S5': 'weather_lighting_challenge',
    'S6': 'traffic_light',
    'S7': 'cut_in_merge',
    'S8': 'weather_lighting_challenge',
    'S9': 'weather_lighting_challenge',
    'news8': 'weather_lighting_challenge',
}
# 工作站配额：天气/长尾场景为主，S4 通过率低所以少放
WANT = {'S1': 6, 'S3': 16, 'S4': 8, 'S5': 16, 'S6': 8, 'S7': 8,
        'S8': 16, 'S9': 16, 'news8': 12}


def load_catalog():
    rows = {}
    with open(CATALOG, encoding='utf-8') as fh:
        for row in csv.DictReader(fh, delimiter='\t'):
            try:
                row['turn'] = float(row['turn_deg']) if row['turn_deg'] else None
            except ValueError:
                row['turn'] = None
            rows[row['case_id']] = row
    return rows


def pick(rows, scene, n, used, pred=None, backend='basic_agent', levels=('L1', 'L2', 'L3')):
    cands = [r for r in rows.values()
             if r['scene'] == scene and r['level'] in levels and r['case_id'] not in used]
    if pred:
        cands = [r for r in cands if pred(r)]
    by_weather = defaultdict(list)
    for r in sorted(cands, key=lambda x: (x['town'], x['case_id'])):
        by_weather[r['weather']].append(r)
    order = sorted(by_weather)
    out = []
    while len(out) < n and any(by_weather.values()):
        for w in order:
            if by_weather[w] and len(out) < n:
                out.append(by_weather[w].pop(0))
    for r in out:
        r['backend'] = backend
    return out


def main():
    used = set()
    with open(LOCAL, encoding='utf-8') as fh:
        for row in csv.DictReader(fh, delimiter='\t'):
            used.add(row['case_id'])
    with open(VAL, encoding='utf-8') as fh:
        val_ids = {str(c.get('case_id') or '') for c in json.load(fh).get('cases', [])}
    used |= val_ids

    rows = load_catalog()
    chosen = []
    for scene, n in WANT.items():
        if scene == 'S1':
            batch = pick(rows, 'S1', 4, used, lambda r: r['turn'] is not None and r['turn'] < -30,
                         backend='basic_agent')
            batch += pick(rows, 'S1', n - len(batch), used | {r['case_id'] for r in batch},
                          lambda r: r['turn'] is not None and abs(r['turn']) <= 15)
        elif scene == 'S6':
            batch = pick(rows, 'S6', n, used, backend='pure_pursuit')
        else:
            batch = pick(rows, scene, n, used)
        for r in batch:
            if r['case_id'] in used:
                continue
            used.add(r['case_id'])
            chosen.append(r)

    with open(OUT, 'w', encoding='utf-8', newline='') as fh:
        w = csv.writer(fh, delimiter='\t', lineterminator='\n')
        w.writerow(['idx', 'case_id', 'scene', 'level', 'town', 'category', 'tags', 'path', 'backend'])
        for i, r in enumerate(chosen, 1):
            w.writerow(['%03d' % i, r['case_id'], r['scene'], r['level'], r['town'],
                        CATEGORY[r['scene']],
                        'scene:%s|weather:%s|ws_expand' % (r['scene'], r['weather']),
                        r['path'], r['backend']])

    print('wrote', OUT, 'rows', len(chosen))
    print('by scene', dict(Counter(r['scene'] for r in chosen)))
    print('by level', dict(Counter(r['level'] for r in chosen)))
    print('backend', dict(Counter(r['backend'] for r in chosen)))
    print('first', [r['case_id'] for r in chosen[:10]])


if __name__ == '__main__':
    main()
