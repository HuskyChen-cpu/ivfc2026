#!/usr/bin/env python3
"""生成跨场景混合采集计划：S1/S3/S4/S5/S6/S7/S8/S9/news8 各取一小批，
然后接上剩余 S2。前 17 行与 s2_expand.tsv 完全一致（已跑/在跑），
保证 RESUME_FROM=18 能无缝续跑。

用法：python3 tools/build_mixed_expand.py
"""
from __future__ import annotations
import csv
import json
import os
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
S2 = os.path.join(ROOT, 'autopilot_collect', 's2_expand.tsv')
# 全量 case 目录（外部导出，不在仓库里）；缺失会直接抛异常，不静默降级。
CATALOG = '/tmp/ivfc_catalog.tsv'
VAL = os.path.join(ROOT, 'tools', 'autopilot_validation_set.json')
OUT = os.path.join(ROOT, 'autopilot_collect', 'mixed_expand.tsv')
# 保留 S2 计划里前 18 行原样（001..018）；018 是写本计划时正在跑的那条，
# 保留它是为了让 RESUME_FROM=18 续跑时序号/内容完全对齐，不重跑已完成项。
KEEP_S2_ROWS = 18  # 已完成的 001..018（018 为在跑）

# 场景 -> 数据类别。category 会写进输出 tsv，供后端/统计按类别聚合；
# S2/S7 属 cut_in_merge，S6 单独 traffic_light，其余归天气/光照挑战。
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

# scene -> 目标数量。S1 实际会拆成左转 5 + 直行 3 两批，合计仍为 8。
WANT = {
    'S1': 8, 'S3': 8, 'S4': 6, 'S5': 8, 'S6': 6,
    'S7': 6, 'S8': 8, 'S9': 8, 'news8': 6,
}


def load_catalog():
    """读取 /tmp/ivfc_catalog.tsv，返回 case_id -> 目录行（dict）。

    turn_deg 提前转成 float/None：S1 挑左转/直行时要用它比较，
    放在这里统一容错，避免每个筛选 lambda 里重复 try。
    """
    rows = {}
    with open(CATALOG, encoding='utf-8') as fh:
        for row in csv.DictReader(fh, delimiter='\t'):
            try:
                row['turn'] = float(row['turn_deg']) if row['turn_deg'] else None
            except ValueError:
                row['turn'] = None
            rows[row['case_id']] = row
    return rows


def pick(rows, scene, n, pred=None, backend='basic_agent'):
    """从 catalog 里挑 n 个指定 scene 的 case，按天气轮转覆盖。

    参数:
        rows: load_catalog() 的结果（case_id -> 行）。
        scene: 'S1'..'S9'/'news8'。
        n: 目标数量；候选不足时返回实际能拿到的数量（可能 < n）。
        pred: 额外的行级过滤（如 S1 的左转角度）。
        backend: 写进该批行的执行后端；S1 左转/S6 用 pure_pursuit。
    返回:
        list[dict]；每个 dict 是 catalog 行并补了 'backend' 键。
    边界:
        只接受 L1/L2/L3；L0 等未分级 case 不进入采集计划。
    """
    cands = [r for r in rows.values() if r['scene'] == scene and r['level'] in ('L1', 'L2', 'L3')]
    if pred:
        cands = [r for r in cands if pred(r)]
    # 按天气轮转，尽量覆盖不同天气/城镇
    by_weather = defaultdict(list)
    # 先按 (town, case_id) 排序，使同一天气内的取样顺序稳定、可复现。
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
    """生成混合场景采集计划 mixed_expand.tsv（幂等、可重复运行）。

    流程：
      1. 原样保留 S2 计划前 KEEP_S2_ROWS 行，保证 RESUME_FROM 续跑对齐；
      2. 跨场景各取 WANT[scene] 个，跳过重复 case 与验证集 case；
      3. 剩余 S2 追加到末尾。
    边界:
        * 验证集 case 一律排除，防止训练集泄漏评测样本。
        * 跨场景阶段可能因候选不足而少取，最终行数会少于名义总和。
    """
    with open(S2, encoding='utf-8') as fh:
        s2 = list(csv.DictReader(fh, delimiter='\t'))
    catalog = load_catalog()
    with open(VAL, encoding='utf-8') as fh:
        val_ids = {str(c.get('case_id') or '') for c in json.load(fh).get('cases', [])}

    keep = s2[:KEEP_S2_ROWS]
    used = {r['case_id'] for r in keep}

    chosen = []
    for scene, n in WANT.items():
        if scene == 'S1':
            # 左转 -30 度以上 5 条 + 近似直行 3 条：只取左转会让 S1 样本
            # 全是打方向帧，缺直行参照；turn 以度为单位、左负右正。
            left = pick(catalog, 'S1', 5, lambda r: r['turn'] is not None and r['turn'] < -30,
                        backend='pure_pursuit')
            straight = pick(catalog, 'S1', 3, lambda r: r['turn'] is not None and abs(r['turn']) <= 15)
            batch = left + straight
        elif scene == 'S6':
            # 红绿灯场景必须用 pure_pursuit，basic_agent 不会在停止线前停车。
            batch = pick(catalog, 'S6', n, backend='pure_pursuit')
        else:
            batch = pick(catalog, scene, n)
        for r in batch:
            if r['case_id'] in used or r['case_id'] in val_ids:
                continue
            used.add(r['case_id'])
            chosen.append(r)

    rows = []
    for r in keep:
        rows.append(dict(case_id=r['case_id'], scene=r['scene'], level=r['level'],
                         town=r['town'], category=r['category'], tags=r['tags'],
                         path=r['path'], backend='basic_agent'))
    for r in chosen:
        scene = r['scene']
        rows.append(dict(case_id=r['case_id'], scene=scene, level=r['level'],
                         town=r['town'], category=CATEGORY[scene],
                         tags='scene:%s|weather:%s|mixed_expand' % (scene, r['weather']),
                         path=r['path'], backend=r['backend']))
    # 剩余 S2 接在后面
    for r in s2[KEEP_S2_ROWS:]:
        if r['case_id'] in used or r['case_id'] in val_ids:
            continue
        used.add(r['case_id'])
        rows.append(dict(case_id=r['case_id'], scene=r['scene'], level=r['level'],
                         town=r['town'], category=r['category'], tags=r['tags'],
                         path=r['path'], backend='basic_agent'))

    with open(OUT, 'w', encoding='utf-8', newline='') as fh:
        w = csv.writer(fh, delimiter='\t', lineterminator='\n')
        w.writerow(['idx', 'case_id', 'scene', 'level', 'town', 'category', 'tags', 'path', 'backend'])
        for i, r in enumerate(rows, 1):
            w.writerow(['%03d' % i, r['case_id'], r['scene'], r['level'], r['town'],
                        r['category'], r['tags'], r['path'], r['backend']])

    print('wrote', OUT, 'rows', len(rows))
    print('by scene', dict(Counter(r['scene'] for r in rows)))
    print('mixed block', dict(Counter(r['scene'] for r in chosen)))
    print('backend', dict(Counter(r['backend'] for r in rows)))
    print('first 17 tail:', [r['case_id'] for r in rows[:KEEP_S2_ROWS]][-4:])
    print('row 18..25:', [r['case_id'] for r in rows[17:25]])


if __name__ == '__main__':
    main()
