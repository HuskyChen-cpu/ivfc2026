#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""固定验证集上的逐轮回归检测（增量训练后每轮跑一次）。

输入：某一轮的 run 输出目录（可多个 case / 多个 run，交给 evaluate_ivfc.py
汇总），或 --from-report 直接读已有的 evaluate_ivfc.json 报告；以及
baseline 指标 JSON（可以是上一轮的 round_metrics.json、evaluate_ivfc 报告，
或 {case_id: metrics} 映射）。

输出：round_metrics.json，包含
  * 每个验证 case 的 DS/SR（官方产物有才填，缺失一律 null + warning）、
    违规计数（碰撞 / 闯红灯 / 车道偏离，本地产物有才填）、FPS、步数、
    driving.status（即 report.json:driving.status）；
  * 与 baseline 的逐 case + 全局对比，任何旧场景指标下降超过阈值
    （默认 DS -0.05 / SR -0.05 / 违规率 +0.05）→ regression=true，并给出
    “提高 replay 比例”的建议；
  * 多轮趋势（--baseline 传多轮文件，或 --history 自动累积）。

原则：官方 DS/RC/IS/SR、碰撞/闯红灯/车道偏离不可伪造；拿不到就 null +
warning。success_rate_internal 不是官方 SR，只作为诊断字段单独列出。

用法示例：
    python tools/evaluate_round.py runs/round2 --round round-2 \
        --baseline round1_metrics.json --output round2_metrics.json
    python tools/evaluate_round.py --from-report eval2.json --baseline eval1.json \
        --history rounds_history.json --output round2_metrics.json
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import autopilot_validation_set as vs  # noqa: E402
import evaluate_ivfc as ev  # noqa: E402

DEFAULT_THRESHOLDS = {'ds': 0.05, 'sr': 0.05, 'violation_rate': 0.05}
DEFAULT_OUTPUT = 'round_metrics.json'
DEFAULT_VALIDATION_SET = vs.DEFAULT_SET_PATH

# 只接受明确的计数键，不把 "red_light_rate" 之类的比率误当次数。
RED_LIGHT_KEYS = (
    'red_light', 'red_light_violations', 'red_light_count',
    'red_light_violation_count', 'traffic_light_violation',
    'traffic_light_violations', 'ran_red_light',
)
OFFICIAL_MISSING_NOTE = (
    'DS/SR 需要主办方/评测器提供；run 产物不可得时置 null，不编造数值')
VIOLATION_RATE_NOTE = (
    'violation_rate = 出现至少一次违规（碰撞/闯红灯/车道偏离）的 case 占比；'
    '任一计数不可得时不据此伪造，缺失 case 不参与均值')


# --------------------------------------------------------------------------- #
# 通用小工具
# --------------------------------------------------------------------------- #
def as_float(value: Any) -> float | None:
    return ev.as_float(value)


def as_count(value: Any) -> int | None:
    """计数必须是非负整数；否则返回 None（不伪造 0）。"""
    number = as_float(value)
    if number is None or number < 0 or number != int(number):
        return None
    return int(number)


def mean_or_none(values: Iterable[float | None]) -> float | None:
    usable = [v for v in values if v is not None]
    return sum(usable) / len(usable) if usable else None


def _sum_or_none(values: Iterable[int | float]) -> int | float | None:
    usable = list(values)
    return sum(usable) if usable else None


def round_float(value: float | None) -> float | None:
    return round(value, 6) if value is not None else None


def note(warnings: list[str], message: str) -> None:
    if message not in warnings:
        warnings.append(message)


def extract_counts(item: dict) -> dict[str, int | None]:
    """从任意 evaluate 结果 dict 抽取三种违规计数（缺失为 None）。"""
    return {
        'collisions': as_count(item.get('collisions')),
        'red_light': as_count(item.get('red_light')),
        'lane_departures': as_count(item.get('lane_departures')),
    }


def violation_flag(counts: dict[str, int | None]) -> bool | None:
    values = [v for v in counts.values() if v is not None]
    if not values:
        return None
    return any(v > 0 for v in values)


def _find_red_light(obj: dict) -> int | None:
    """在 dict 顶层及一层嵌套 dict 中找明确的闯红灯计数字段。"""
    for key in RED_LIGHT_KEYS:
        if obj.get(key) is not None:
            value = as_count(obj[key])
            if value is not None:
                return value
    for value in obj.values():
        if isinstance(value, dict):
            for key in RED_LIGHT_KEYS:
                if value.get(key) is not None:
                    found = as_count(value[key])
                    if found is not None:
                        return found
    return None


def red_light_from_case(case_dir: Path | None) -> tuple[int | None, str | None]:
    """从本地 run 产物读闯红灯计数；没有就 (None, None)，绝不推测。"""
    if case_dir is None:
        return None, None
    for rel, label in (('evaluation/case/summary.json', 'summary.json'),
                       ('report.json', 'report.json')):
        obj = ev.read_json(Path(case_dir) / rel)
        value = _find_red_light(obj)
        if value is not None:
            return value, label
    return None, None


def discover_case_dirs(paths: Iterable[str | Path]) -> dict[str, Path]:
    """把 case_id 映射到 case 目录，供闯红灯计数补采。"""
    discovered = ev.discover_cases(paths)
    by_id: dict[str, Path] = {}
    for case_dir, _run_dir, _session in discovered:
        match = re.match(r'^\d+-(.+)$', case_dir.name)
        if match:
            by_id.setdefault(match.group(1), case_dir)
    return by_id


# --------------------------------------------------------------------------- #
# case 指标归一化（当前轮 / baseline 共用）
# --------------------------------------------------------------------------- #
def normalize_case(item: dict, case_dir: Path | None = None,
                   warnings: list[str] | None = None) -> dict:
    """把 evaluate_ivfc 的结果或上一轮 round_metrics case 转成统一指标。"""
    local_warnings: list[str] = []
    counts = extract_counts(item)
    red_light, red_source = red_light_from_case(case_dir)
    if counts['red_light'] is None:
        counts['red_light'] = red_light
    if counts['collisions'] is None and item.get('collision') is not None:
        counts['collisions'] = as_count(item['collision'])

    flag = violation_flag(counts)
    if item.get('violation_flag') is not None:
        flag = bool(item['violation_flag'])
    explicit_rate = as_float(item.get('violation_rate'))
    rate = explicit_rate if (explicit_rate is not None and flag is not None) else (
        1.0 if flag is True else 0.0 if flag is False else None)

    for field in ('collisions', 'red_light', 'lane_departures'):
        if counts[field] is None:
            note(local_warnings,
                 '%s 需要主办方/评测器提供；本地产物不可得，已置 null' % field)
    if rate is None:
        note(local_warnings, '违规率不可得（无可用违规计数），已置 null，不伪造 0')
    for field in ('ds', 'sr'):
        if as_float(item.get(field)) is None:
            note(local_warnings, '%s：%s 缺失，已置 null'
                 % (OFFICIAL_MISSING_NOTE, field.upper()))

    driving = item.get('driving')
    driving_status = (item.get('driving_status') or item.get('driving.status')
                      or (driving.get('status') if isinstance(driving, dict) else None))
    if warnings is not None:
        for message in local_warnings:
            note(warnings, message)
    return {
        'case_id': item.get('case_id'),
        'ds': as_float(item.get('ds')),
        'sr': as_float(item.get('sr')),
        'rc': as_float(item.get('rc')),
        'is': as_float(item.get('is')),
        'success': item.get('success'),
        'driving_status': driving_status,
        'status': item.get('status'),
        'violations': counts,
        'violation_flag': flag,
        'violation_rate': round_float(rate),
        'red_light_source': red_source,
        'fps': as_float(item.get('fps')),
        'steps': as_count(item.get('steps')),
        'jerk_mean': as_float(item.get('jerk_mean')),
        'official_sources': item.get('sources', {}) if isinstance(item.get('sources'), dict) else {},
        'warnings': list(item.get('warnings') or []) + local_warnings,
    }


def load_baseline(paths: Iterable[str | Path],
                  warnings: list[str] | None = None) -> tuple[dict[str, dict],
                                                              dict, list[dict]]:
    """读 baseline 文件；支持 round_metrics.json / evaluate_ivfc.json / 映射。

    返回 (by_case, aggregate, rounds)；多个文件按给定顺序覆盖，后写的优先。
    rounds 记录各文件自带的轮次摘要，供趋势对比。
    """
    by_case: dict[str, dict] = {}
    aggregate: dict = {}
    rounds: list[dict] = []
    for raw in paths:
        path = Path(raw).expanduser().resolve()
        try:
            obj = json.loads(path.read_text(encoding='utf-8'))
        except (OSError, ValueError) as exc:
            if warnings is not None:
                note(warnings, 'baseline 读取失败：%s（%s）' % (path, exc))
            continue
        if not isinstance(obj, dict):
            if warnings is not None:
                note(warnings, 'baseline 不是 JSON 对象，已忽略：%s' % path)
            continue

        file_cases: dict[str, dict] = {}
        cases = obj.get('cases')
        if isinstance(cases, list):
            for item in cases:
                if not isinstance(item, dict) or not item.get('case_id'):
                    continue
                cid = str(item['case_id'])
                file_cases[cid] = normalize_case(item, None, warnings)
        elif isinstance(cases, dict):
            for cid, item in cases.items():
                if isinstance(item, dict):
                    data = dict(item)
                    data.setdefault('case_id', cid)
                    file_cases[str(cid)] = normalize_case(data, None, warnings)
        else:
            for cid, item in obj.items():
                if isinstance(item, dict):
                    data = dict(item)
                    data.setdefault('case_id', cid)
                    file_cases[str(cid)] = normalize_case(data, None, warnings)
        by_case.update(file_cases)

        summary = obj.get('aggregate') if isinstance(obj.get('aggregate'), dict) else {}
        if not summary and file_cases:
            # evaluate_ivfc 报告没有 aggregate 时，从其真实 case 值派生，不填充假数据。
            summary = {
                'ds': round_float(mean_or_none(c['ds'] for c in file_cases.values())),
                'sr': round_float(mean_or_none(c['sr'] for c in file_cases.values())),
                'violation_rate': round_float(
                    mean_or_none(c['violation_rate'] for c in file_cases.values())),
            }
        rounds.append({
            'round': obj.get('round') or path.stem,
            'source': str(path),
            'summary': summary,
            'cases': {cid: compact_baseline(item) for cid, item in file_cases.items()},
        })
        if summary:
            aggregate = dict(summary)
    return by_case, aggregate, rounds


def compact_baseline(item: dict) -> dict:
    return {key: item.get(key) for key in (
        'ds', 'sr', 'violation_flag', 'violation_rate', 'driving_status',
        'fps', 'steps')}


# --------------------------------------------------------------------------- #
# 回归判定
# --------------------------------------------------------------------------- #
def compare(current: dict, baseline: dict | None, thresholds: dict,
            label: str, warnings: list[str] | None = None) -> dict:
    """DS/SR 下降 > 阈值 或 违规率上升 > 阈值 → regression。缺失跳过。"""
    deltas: dict[str, float | None] = {}
    regressions: list[str] = []
    local_warnings: list[str] = []
    if baseline is None:
        for key in ('ds', 'sr', 'violation_rate'):
            deltas[key] = None
        local_warnings.append('%s：无 baseline，跳过回归判定' % label)
    else:
        specs = (
            ('ds', 'DS 下降', -1.0, thresholds['ds']),
            ('sr', 'SR 下降', -1.0, thresholds['sr']),
            ('violation_rate', '违规率上升', 1.0, thresholds['violation_rate']),
        )
        for key, text, sign, threshold in specs:
            cur = current.get(key)
            base = baseline.get(key)
            if cur is None or base is None:
                deltas[key] = None
                local_warnings.append(
                    '%s：%s 无法比较（current=%s baseline=%s；官方指标缺失不伪造）'
                    % (label, key, _show(cur), _show(base)))
                continue
            delta = cur - base
            deltas[key] = round_float(delta)
            if sign * delta > threshold:
                regressions.append('%s %s %.4f（阈值 %.2f）'
                                   % (label, text, sign * delta, threshold))
    if warnings is not None:
        for message in local_warnings:
            note(warnings, message)
    return {'deltas': deltas, 'regressions': regressions,
            'regression': bool(regressions), 'warnings': local_warnings}


def _show(value: Any) -> str:
    return 'null' if value is None else str(value)


def recommendation(regressed: bool, count: int) -> str:
    if regressed:
        return ('建议提高 replay 比例：检测到 %d 项指标回退（DS/SR 下降或违规率上升'
                '超过阈值）。下一轮增量训练请将 replay 比例上调（建议绝对值 +10%%~20%%，'
                '或至少恢复到上一轮水平），之后在同一固定验证集复测。' % count)
    return ('未检测到超过阈值的回退；保持当前 replay 比例，继续逐轮记录固定验证集趋势。')


# --------------------------------------------------------------------------- #
# 主流程
# --------------------------------------------------------------------------- #
def build_round(report: dict, validation: dict, baseline_by_case: dict[str, dict],
                baseline_aggregate: dict | None, prior_rounds: list[dict],
                thresholds: dict, round_id: str,
                warnings: list[str] | None = None) -> dict:
    """核心：把 evaluate 报告 + baseline 变成 round_metrics。"""
    top_warnings: list[str] = [] if warnings is None else warnings
    thresholds = {key: float(value) for key, value in thresholds.items()}
    validation_cases = {str(c.get('case_id')): c for c in vs.iter_cases(validation)}
    case_dirs = discover_case_dirs(report.get('inputs') or []) if report.get('inputs') else {}

    case_results: list[dict] = []
    found_ids: set[str] = set()
    for item in report.get('cases', []):
        if not isinstance(item, dict):
            continue
        cid = str(item.get('case_id') or '')
        if cid in validation_cases:
            if cid in found_ids:
                note(top_warnings, '验证集 case %s 在 run 产物中重复出现，取第一条' % cid)
                continue
            found_ids.add(cid)
        meta = validation_cases.get(cid, {})
        # 非验证集 case 只做记录，不让它把全局 warnings 冲淡。
        metrics = normalize_case(item, case_dirs.get(cid),
                                 top_warnings if cid in validation_cases else None)
        metrics.update({
            'scene': meta.get('scene'),
            'level': meta.get('level'),
            'town': meta.get('town'),
            'stratum': meta.get('stratum'),
            'expected_tags': list(meta.get('expected_tags') or []),
            'in_validation_set': cid in validation_cases,
            'found': True,
        })
        case_results.append(metrics)

    # 验证集中缺失的 case 不能静默忽略。
    for cid, meta in validation_cases.items():
        if cid in found_ids:
            continue
        missing = normalize_case({'case_id': cid}, None, top_warnings)
        missing.update({
            'scene': meta.get('scene'), 'level': meta.get('level'),
            'town': meta.get('town'), 'stratum': meta.get('stratum'),
            'expected_tags': list(meta.get('expected_tags') or []),
            'in_validation_set': True, 'found': False,
        })
        note(top_warnings, '验证集 case %s 未出现在本次 run 产物中；'
                           '已写 null，不视为通过，也不参与均值' % cid)
        case_results.append(missing)
    case_results.sort(key=lambda c: (
        0 if c.get('in_validation_set') else 1,
        str(c.get('stratum') or ''), str(c.get('case_id') or '')))

    non_validation = [c['case_id'] for c in case_results if not c['in_validation_set']]
    if non_validation:
        note(top_warnings, '以下 case 不在固定验证集中，不参与汇总：%s'
             % ', '.join(str(cid) for cid in non_validation))
    tracked = [c for c in case_results if c['in_validation_set'] and c['found']]

    # ---- 全局汇总（只统计验证集中实际跑到的 case） -------------------------- #
    status_counts = Counter(str(c.get('driving_status') or 'unknown') for c in tracked)
    internal_determinable = sum(1 for c in tracked if c.get('success') is not None)
    internal_passed = sum(1 for c in tracked if c.get('success') is True)
    aggregate = {
        'cases_total': len(validation_cases),
        'cases_evaluated': len(tracked),
        'cases_missing': len(validation_cases) - len(tracked),
        'coverage': round_float(len(tracked) / len(validation_cases))
                    if validation_cases else None,
        'ds': round_float(mean_or_none(c['ds'] for c in tracked)),
        'sr': round_float(mean_or_none(c['sr'] for c in tracked)),
        'violation_rate': round_float(mean_or_none(c['violation_rate'] for c in tracked)),
        'violation_counts': {
            key: _sum_or_none(c['violations'][key] for c in tracked
                              if c['violations'][key] is not None)
            for key in ('collisions', 'red_light', 'lane_departures')
        },
        'fps': round_float(mean_or_none(c['fps'] for c in tracked)),
        'steps': _sum_or_none(c['steps'] for c in tracked if c['steps'] is not None),
        'driving_status_counts': dict(status_counts),
        'success_rate_internal': round_float(internal_passed / internal_determinable)
                                 if internal_determinable else None,
        'success_rate_note': '仅基于 driving_status 可得的 case；不是官方 SR',
    }
    for field in ('ds', 'sr'):
        if aggregate[field] is None:
            note(top_warnings, '%s 全部缺失：%s' % (field.upper(), OFFICIAL_MISSING_NOTE))
    if aggregate['violation_rate'] is None:
        note(top_warnings, '违规率全部缺失：不做 0 填充，回归检测不覆盖违规率')

    # ---- 逐 case 与 baseline 对比 ------------------------------------------ #
    reasons: list[str] = []
    for case in case_results:
        base = baseline_by_case.get(str(case['case_id']))
        comparison = compare(case, base, thresholds, str(case['case_id']), top_warnings)
        case['baseline'] = compact_baseline(base) if base else None
        case['deltas'] = comparison['deltas']
        case['regressions'] = comparison['regressions']
        case['regression'] = comparison['regression']
        reasons.extend(comparison['regressions'])

    if baseline_aggregate:
        agg_comparison = compare(aggregate, baseline_aggregate, thresholds,
                                 'aggregate', top_warnings)
    else:
        agg_comparison = compare(aggregate, None, thresholds, 'aggregate', top_warnings)
    reasons.extend(agg_comparison['regressions'])

    # ---- 趋势 --------------------------------------------------------------- #
    trend: list[dict] = []
    for prior in prior_rounds:
        summary = prior.get('summary') if isinstance(prior.get('summary'), dict) else {}
        trend.append({
            'round': prior.get('round'),
            'ds': summary.get('ds'), 'sr': summary.get('sr'),
            'violation_rate': summary.get('violation_rate'),
            'fps': summary.get('fps'), 'steps': summary.get('steps'),
            'regression': summary.get('regression'),
        })
    trend.append({
        'round': round_id,
        'ds': aggregate['ds'], 'sr': aggregate['sr'],
        'violation_rate': aggregate['violation_rate'],
        'fps': aggregate['fps'], 'steps': aggregate['steps'],
        'regression': bool(reasons),
    })

    regressed = bool(reasons)
    note(top_warnings, VIOLATION_RATE_NOTE)
    result = {
        'tool': 'evaluate_round',
        'version': 1,
        'round': round_id,
        'generated_at': datetime.now(timezone.utc).isoformat(timespec='seconds'),
        'validation_set': {
            'name': validation.get('name'),
            'version': validation.get('version'),
            'cases_total': len(validation_cases),
            'strata': dict(Counter(str(c.get('stratum')) for c in
                                   vs.iter_cases(validation))),
        },
        'inputs': list(report.get('inputs') or []),
        'from_report': report.get('from_report'),
        'thresholds': thresholds,
        'definitions': {
            'ds': '官方 Driving Score；缺失 null（不伪造）',
            'sr': '官方 Success Rate；缺失 null（不伪造）',
            'driving_status': 'report.json:driving.status（唯一官方通过依据）',
            'violations': '碰撞/闯红灯/车道偏离次数；仅当本地产物明确给出时填写，否则 null',
            'violation_rate': VIOLATION_RATE_NOTE,
            'success_rate_internal': '派生诊断字段，不是官方 SR',
        },
        'aggregate': aggregate,
        'aggregate_deltas': agg_comparison['deltas'],
        'cases': case_results,
        'regression': regressed,
        'regression_reasons': reasons,
        'recommendation': recommendation(regressed, len(reasons)),
        'trend': trend,
        'warnings': top_warnings,
    }
    return result


# --------------------------------------------------------------------------- #
# 历史 / 输入加载
# --------------------------------------------------------------------------- #
def load_report(paths: list[str], from_report: str | None) -> dict:
    if from_report:
        path = Path(from_report).expanduser().resolve()
        obj = json.loads(path.read_text(encoding='utf-8'))
        if isinstance(obj, dict) and isinstance(obj.get('cases'), list):
            cases = obj['cases']
        elif isinstance(obj, list):
            cases = obj
        else:
            raise ValueError('--from-report 需要 evaluate_ivfc JSON 报告（cases 列表）')
        return {'cases': cases, 'inputs': [], 'from_report': str(path)}
    if not paths:
        raise ValueError('需要至少一个 run 目录，或 --from-report')
    report = ev.build_report(paths)
    report['from_report'] = None
    return report


def history_rounds(path: Path | str) -> list[dict]:
    path = Path(path)
    if not path.is_file():
        return []
    try:
        obj = json.loads(path.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return []
    if isinstance(obj, dict) and isinstance(obj.get('rounds'), list):
        return [r for r in obj['rounds'] if isinstance(r, dict)]
    if isinstance(obj, list):
        return [r for r in obj if isinstance(r, dict)]
    return []


def append_history(path: Path | str, current: dict) -> list[dict]:
    rounds = history_rounds(path)
    rounds = [r for r in rounds if r.get('round') != current['round']]
    rounds.append(current)
    payload = {
        'version': 1,
        'description': '逐轮固定验证集指标历史；由 evaluate_round.py 自动累积',
        'rounds': rounds,
    }
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(payload, ensure_ascii=False, indent=2) + '\n',
                          encoding='utf-8')
    return rounds


def baseline_from_history(rounds: list[dict], current_round: str
                          ) -> tuple[dict[str, dict], dict | None]:
    """取历史中最后一轮（非当前轮）作为 baseline。"""
    usable = [r for r in rounds if r.get('round') != current_round]
    if not usable:
        return {}, None
    last = usable[-1]
    cases: dict[str, dict] = {}
    raw_cases = last.get('cases') or {}
    if isinstance(raw_cases, dict):
        for cid, item in raw_cases.items():
            data = dict(item) if isinstance(item, dict) else {}
            data.setdefault('case_id', cid)
            cases[str(cid)] = normalize_case(data)
    summary = last.get('summary') if isinstance(last.get('summary'), dict) else None
    return cases, summary


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #
def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument('paths', nargs='*',
                        help='本轮 run 输出目录 / case 目录 / session.json（可多个）')
    parser.add_argument('--from-report',
                        help='直接读取已有 evaluate_ivfc JSON 报告（不跑 evaluate_ivfc）')
    parser.add_argument('--baseline', action='append', default=[],
                        help='baseline 指标文件，可重复传多轮（后者覆盖前者）')
    parser.add_argument('--history', help='逐轮历史 JSON；读取并追加本轮，供趋势对比')
    parser.add_argument('--round', dest='round_id',
                        help='本轮标识（默认从输出目录名或时间戳生成）')
    parser.add_argument('--validation-set', default=str(DEFAULT_VALIDATION_SET),
                        help='固定验证集 JSON（默认随工具自带）')
    parser.add_argument('-o', '--output', default=DEFAULT_OUTPUT,
                        help='输出 round_metrics.json 路径')
    parser.add_argument('--threshold-ds', type=float, default=DEFAULT_THRESHOLDS['ds'],
                        help='DS 最大可接受下降（默认 0.05）')
    parser.add_argument('--threshold-sr', type=float, default=DEFAULT_THRESHOLDS['sr'],
                        help='SR 最大可接受下降（默认 0.05）')
    parser.add_argument('--threshold-violation', type=float,
                        default=DEFAULT_THRESHOLDS['violation_rate'],
                        help='违规率最大可接受上升（默认 0.05）')
    args = parser.parse_args(argv)

    warnings: list[str] = []
    try:
        validation = vs.load_set(args.validation_set)
        report = load_report(args.paths, args.from_report)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print('ERROR: %s' % exc, file=sys.stderr)
        return 2

    round_id = args.round_id
    if not round_id:
        if args.paths:
            names = [Path(p).name for p in args.paths if Path(p).name]
            round_id = names[0]
        elif args.from_report:
            round_id = Path(args.from_report).stem
        else:
            round_id = datetime.now(timezone.utc).strftime('round-%Y%m%dT%H%M%SZ')

    prior_rounds: list[dict] = []
    if args.history:
        prior_rounds = history_rounds(args.history)
    baseline_by_case, baseline_aggregate, rounds = load_baseline(args.baseline, warnings)
    prior_rounds.extend(rounds)
    if not args.baseline and prior_rounds:
        baseline_by_case, baseline_aggregate = baseline_from_history(
            prior_rounds, round_id)

    result = build_round(
        report=report,
        validation=validation,
        baseline_by_case=baseline_by_case,
        baseline_aggregate=baseline_aggregate,
        prior_rounds=prior_rounds,
        thresholds={'ds': args.threshold_ds, 'sr': args.threshold_sr,
                    'violation_rate': args.threshold_violation},
        round_id=round_id,
        warnings=warnings,
    )

    if args.history:
        history_entry = {
            'round': round_id,
            'summary': result['aggregate'] | {'regression': result['regression']},
            'cases': {str(c['case_id']): compact_baseline(c)
                      for c in result['cases'] if c['in_validation_set']},
        }
        append_history(args.history, history_entry)

    out_path = Path(args.output).expanduser().resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n',
                        encoding='utf-8')

    agg = result['aggregate']
    print('round=%s regression=%s' % (round_id, str(result['regression']).lower()))
    print('aggregate ds=%s sr=%s violation_rate=%s coverage=%s/%s'
          % (_show(agg['ds']), _show(agg['sr']), _show(agg['violation_rate']),
             agg['cases_evaluated'], agg['cases_total']))
    if result['regression_reasons']:
        print('regressions:')
        for reason in result['regression_reasons']:
            print('  - ' + reason)
    print(result['recommendation'])
    print('warnings: %d（详见 JSON）' % len(result['warnings']))
    print('written: %s' % out_path)
    return 0


if __name__ == '__main__':
    sys.exit(main())
