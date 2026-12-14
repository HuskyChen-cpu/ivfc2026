#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""严格筛选：只保留官方 driving_status=passed 且速度达标的 SFT 行。

规则（2026-12-01 r12 口径）：
1. case 必须来自 session.json 的 driving_status == "passed"；
2. 行速度 >= --min-speed（默认 0.5 m/s）；
3. 例外：
   - S6 停车/让行帧；
   - passed 且 decision 含 stop/brake、speed 低，并且对应帧在采集
     pure_pursuit.jsonl 里 hazard.light.state == "Red"（合法等红灯）；
   - passed 且 decision 含 stop/brake 的其它合法停止帧（S1-0093 等旧数据
     没有 pure_pursuit hazard，不能因为缺 hazard 就把红灯起步样本删掉）；
   - 可选 --allow-left-aux：source=left_aux 的辅助 ego 左转数据不要求官方
     driving_status=passed，但仍会单独计数，不与官方 passed 混在一起。
4. 其余 task_failed / infrastructure_error / 未知状态全部剔除。

用法：
  python3 tools/filter_passed_moving.py \
    --runs-root autopilot_collect/runs \
    --input data/sft/r8_34cases_clean.jsonl data/sft/r12_s2.jsonl \
    --output data/sft/r12_mixed.jsonl
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from clean_sft_data import decision_has_stop, extract_speed  # noqa: E402


def status_maps(runs_root: str) -> tuple:
    """扫描所有 session.json，返回两级 case 状态映射。

    参数:
        runs_root: 采集根目录；既支持指向 runs/（内含多个 high-quality-*），
                   也支持直接指向单个 run 目录。
    返回:
        (by_case, by_key)
          by_case: case_id（如 S1-0093）-> driving_status
          by_key : 运行目录名（如 003_S1-0093）-> driving_status
    边界:
        * 两种 glob 会命中同一文件，用 seen 去重，避免重复读。
        * 「passed 优先」：同一 case 在多次 run 里可能一次 passed、一次 failed，
          只用一次失败就否定会误删已经跑通的数据，所以已有 passed 时不再覆盖。
    """
    by_case, by_key = {}, {}
    # high-quality-* 是正式采集；第二组兼容高频重跑/单 run 目录的平铺结构。
    patterns = [
        os.path.join(runs_root, 'high-quality-*', '*', 'session.json'),
        os.path.join(runs_root, '*', 'session.json'),
    ]
    seen = set()
    for pattern in patterns:
        for path in glob.glob(pattern):
            if path in seen:
                continue
            seen.add(path)
            try:
                data = json.load(open(path, encoding='utf-8'))
                case = (data.get('cases') or [{}])[0]
                cid, status = case.get('case'), case.get('driving_status')
            except Exception:
                continue
            key = os.path.basename(os.path.dirname(path))
            # key 形如 003_S1-0093，正好是 features/<case_key> 的目录名，供后面按 bev_feature 反查。
            if cid and by_case.get(cid) != 'passed':
                by_case[cid] = status
            if key and by_key.get(key) != 'passed':
                by_key[key] = status
    return by_case, by_key


def redlight_frames(runs_root: str) -> set:
    """收集「合法等红灯」帧，返回 {(case_id, frame_id), ...}。

    参数:
        runs_root: 同 status_maps，支持 runs/ 或单个 run。
    返回:
        元组集合；只有 pure_pursuit.jsonl 里 hazard.light.state == "red" 的帧
        才入集合。空集合表示该批 run 没有 hazard 记录（旧数据），
        调用方要靠 --keep-passed-stops 兜底，不能因为「查不到」就全删。
    边界:
        * 行解析失败/缺字段直接跳过，不抛异常。
        * frame_id 缺失记 -1，永远不会和真实帧号（>=0）误配。
    """
    out = set()
    # pure_pursuit.jsonl 埋得很深（run/case/0001-*/evaluation/case/autopilot/），
    # 两种 glob 覆盖 high-quality-* 与平铺 run。
    patterns = [
        os.path.join(runs_root, 'high-quality-*', '*', '*', 'evaluation', 'case',
                     'autopilot', 'pure_pursuit.jsonl'),
        os.path.join(runs_root, '*', '*', 'evaluation', 'case', 'autopilot', 'pure_pursuit.jsonl'),
    ]
    seen = set()
    for pattern in patterns:
        for path in glob.glob(pattern):
            if path in seen:
                continue
            seen.add(path)
            case_key = os.path.basename(os.path.dirname(os.path.dirname(
                os.path.dirname(os.path.dirname(os.path.dirname(path))))))
            # 目录名 003_S1-0093 -> case_id S1-0093；与 status/filter 的 case_id 口径一致。
            cid = case_key.split('_', 1)[-1] if '_' in case_key else case_key
            for line in open(path, encoding='utf-8', errors='replace'):
                try:
                    row = json.loads(line)
                    light = (row.get('hazard') or {}).get('light') or {}
                    state = str(light.get('state') or '').lower()
                    if state == 'red':
                        out.add((cid, int(row.get('frame_id', -1))))
                except Exception:
                    continue
    return out


def main(argv=None):
    """按「官方 passed + 速度达标 + 合法停车例外」规则过滤 SFT JSONL。

    参数:
        argv: 命令行参数列表；None 时取 sys.argv[1:]，便于测试注入。
    返回:
        进程退出码，正常 0；--dry-run 只打印统计、不写文件。
    副作用:
        把保留行原样（不改字段/顺序）写到 --output，按输入顺序拼接。
    边界:
        * 速度字段缺失（speed_unknown）直接丢弃，不做 0 假设，
          否则慢速/未知帧会被误判为静止而混进正样本。
        * --drop-* 可显式关闭对应豁免；默认全开是为了不误删红灯起步 / S6 停车。
    """
    p = argparse.ArgumentParser()
    p.add_argument('--runs-root', required=True,
                   help='采集 run 根目录（含 high-quality-* 子目录）或单个 run')
    p.add_argument('--input', action='append', required=True,
                   help='输入 SFT JSONL；可重复，按出现顺序拼接')
    p.add_argument('--output', required=True)
    # 0.5 m/s 是「确实在动」的下限：低于它多半是等灯/让行/蠕行，需要走例外分支。
    p.add_argument('--min-speed', type=float, default=0.5)
    p.add_argument('--keep-s6-stops', action='store_true', default=True,
                   help='保留 S6 停车/慢行帧（默认开启）')
    p.add_argument('--drop-s6-stops', dest='keep_s6_stops', action='store_false')
    p.add_argument('--keep-redlight-stops', action='store_true', default=True,
                   help='保留 pure_pursuit hazard.light=Red 的合法红灯帧（默认开启）')
    p.add_argument('--drop-redlight-stops', dest='keep_redlight_stops', action='store_false')
    p.add_argument('--keep-passed-stops', action='store_true', default=True,
                   help='保留 passed case 中 decision 含 stop/brake 的合法停止帧（默认开启）')
    p.add_argument('--drop-passed-stops', dest='keep_passed_stops', action='store_false')
    p.add_argument('--allow-left-aux', action='store_true',
                   help='允许 source=left_aux 的辅助左转数据（不要求官方 passed）')
    p.add_argument('--dry-run', action='store_true')
    a = p.parse_args(argv)

    status, key_status = status_maps(a.runs_root)
    red = redlight_frames(a.runs_root) if a.keep_redlight_stops else set()
    print('status map: %d cases, passed=%d; %d feature keys, passed=%d; red frames=%d' % (
        len(status), sum(1 for v in status.values() if v == 'passed'),
        len(key_status), sum(1 for v in key_status.values() if v == 'passed'), len(red)),
        file=sys.stderr)

    kept, dropped = [], Counter()
    kept_reason = Counter()
    per_case = Counter()
    tokens = Counter()
    aux_rows = 0
    for path in a.input:
        for line in open(path, encoding='utf-8'):
            if not line.strip():
                continue
            row = json.loads(line)
            cid = str(row.get('case_id') or '')
            source = str(row.get('source') or '')
            feature = str(row.get('bev_feature') or '')
            key = ''
            # bev_feature 路径里带 /high_quality/<case_key>/...，用 case_key 反查运行状态，
            # 比只靠 case_id 更精确：同名 case 在不同 run 里的结果可能不同。
            if '/high_quality/' in feature:
                key = feature.split('/high_quality/', 1)[1].split('/', 1)[0]
            state = key_status.get(key) if key else None
            if state is None:
                state = status.get(cid)
            if source == 'left_aux' and a.allow_left_aux:
                pass  # 辅助左转单独验收，不要求官方 passed
            elif state != 'passed':
                dropped['case_not_passed'] += 1
                continue
            speed = extract_speed(row)
            token = str(row.get('decision_token') or '')
            # stop_like 覆盖 stop/brake 以及 slow，因为这些决策本身就会让车停下来。
            stop_like = decision_has_stop(token) or any(
                k in token.lower() for k in ('slow', 'brake'))
            if speed is None:
                dropped['speed_unknown'] += 1
                continue
            if speed < a.min_speed:
                # 慢速帧只有在命中下面某个「合法停车」理由时才保留；
                # 判定顺序有讲究：辅助左转 > S6 > 红灯 > passed 停车，
                # 命中即止，保证 kept_reason 统计互斥、能解释每条保留的来源。
                reason = ''
                if source == 'left_aux' and a.allow_left_aux:
                    reason = 'left_aux'
                elif cid.startswith('S6') and a.keep_s6_stops and stop_like:
                    reason = 's6_stop'
                elif (a.keep_redlight_stops and stop_like
                      and (cid, int(row.get('source_frame', -1))) in red):
                    # 只有采集时 hazard 明写红灯才算；missing hazard 不会被当成红灯。
                    reason = 'redlight_stop'
                elif a.keep_passed_stops and stop_like:
                    # 兜底：passed case 里的 stop/brake 决策本身就是合法行为，
                    # 旧数据没有 pure_pursuit hazard 也照样保留。
                    reason = 'passed_stop'
                if not reason:
                    dropped['too_slow'] += 1
                    continue
                kept_reason[reason] += 1
            if source == 'left_aux':
                aux_rows += 1
            kept.append(row)
            per_case[cid] += 1
            # 仅为控制台观测用：统计保留行里各决策方向出现次数，不参与过滤。
            for key in ('left', 'right', 'stop', 'slow'):
                if key in token.lower():
                    tokens[key] += 1

    print('input rows=%d kept=%d aux_left=%d dropped=%s' % (
        # kept 走 per_case 统计，dropped 走 Counter；两者相加即输入有效行数。
        sum(per_case.values()) + sum(dropped.values()), len(kept), aux_rows, dict(dropped)),
        file=sys.stderr)
    print('kept_stop_reasons=%s tokens=%s' % (dict(kept_reason), dict(tokens)), file=sys.stderr)
    for cid in sorted(per_case):
        print('  %-10s %5d' % (cid, per_case[cid]), file=sys.stderr)
    if a.dry_run:
        return 0
    # 逐行原样写回：不做字段重排/裁剪，保证下游 diff 与统计口径稳定。
    os.makedirs(os.path.dirname(os.path.abspath(a.output)), exist_ok=True)
    with open(a.output, 'w', encoding='utf-8') as fh:
        for row in kept:
            fh.write(json.dumps(row, ensure_ascii=False) + '\n')
    print('wrote %d -> %s' % (len(kept), a.output), file=sys.stderr)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
