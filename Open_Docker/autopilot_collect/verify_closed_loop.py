# -*- coding: utf-8 -*-
"""闭环冒烟测试的只读自动验收脚本。

用途：在 `run_closed_loop.sh` 跑完之后，对输出目录做**只读分析**，打印一张
验收表，并把判定结果写到 `<run-dir>/closed_loop_verdict.json`。

设计约束：

* 不启动仿真、不连工作站；``--health-url`` 只在显式给出时做一次只读 GET，
  失败/不可达一律写 null 并告警，不伪造服务端 meta。
* 官方指标 DS/RC/IS/SR 本地产物通常没有；拿不到写 null + warning。
* PASS 判据（三条硬条件，全部满足）：
  1. ``report.json:driving.status == 'passed'``，或至少 runner 正常
     （``driving.runner_return is True`` 且状态不是显式失败状态）；
  2. ``bev_source == 'ivfc_bev_live'``；
  3. 控制记录全部合法（恰好 5 键、类型正确、数值在范围内）。
  ``weights_source`` / 安全层次数 / 步数 fps 为 informational：缺失只告警，
  不作为硬门禁（health 是可选查询，不能因为没查就判 FAIL）。

Python 3.10，标准库实现，无第三方依赖。退出码：0=PASS，1=FAIL，2=参数/IO 错误。
"""
from __future__ import annotations

import argparse
import glob
import json
import math
import os
import re
import sys
import unicodedata
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

CONTROL_KEYS = ('throttle', 'brake', 'steer', 'reverse', 'hand_brake')
EXPECTED_BEV_SOURCE = 'ivfc_bev_live'
EXPECTED_WEIGHTS_SOURCE = 'lora+bev_adapter'
EXPECTED_BEV_SHAPE = [6, 256, 256]
OFFICIAL_METRIC_KEYS = ('DS', 'RC', 'IS', 'SR')
# 显式失败状态：即使 runner_return=True 也不能算「runner 正常」。
BAD_DRIVING_STATUSES = frozenset({
    'failed', 'error', 'infrastructure_error', 'crash', 'aborted',
})
MAX_VIOLATION_EXAMPLES = 5


# ---------------------------------------------------------------------------
# 通用小工具
# ---------------------------------------------------------------------------
def _jget(obj: Any, *keys: str) -> Any:
    """逐层取字典字段，任一层不是 dict 就返回 None。"""
    for key in keys:
        obj = obj.get(key) if isinstance(obj, dict) else None
    return obj


def _is_number(value: Any) -> bool:
    """有限实数判定；刻意排除 bool（Python 中 bool 是 int 子类）。"""
    return (isinstance(value, (int, float)) and not isinstance(value, bool)
            and math.isfinite(value))


def _read_json(path: str | None) -> dict[str, Any] | None:
    """读单个 JSON 对象；不存在/损坏返回 None，不抛异常。"""
    if not path or not os.path.isfile(path):
        return None
    try:
        with open(path, encoding='utf-8') as handle:
            data = json.load(handle)
        return data if isinstance(data, dict) else None
    except (OSError, ValueError, UnicodeError):
        return None


def _read_jsonl(path: str | None) -> list[dict[str, Any]]:
    """逐行读 JSONL；跳过坏行，保留能解析的对象。"""
    rows: list[dict[str, Any]] = []
    if not path or not os.path.isfile(path):
        return rows
    try:
        with open(path, encoding='utf-8', errors='replace') as handle:
            for line in handle:
                line = line.strip()
                if not line:
                    continue
                try:
                    obj = json.loads(line)
                except (ValueError, TypeError):
                    continue
                if isinstance(obj, dict):
                    rows.append(obj)
    except OSError:
        return rows
    return rows


def _first_existing(paths: list[Path]) -> str | None:
    """返回第一个存在且可读的文件路径字符串。"""
    for path in paths:
        try:
            if path.is_file() and os.access(str(path), os.R_OK):
                return str(path)
        except OSError:
            continue
    return None


def _fmt(value: Any) -> str:
    """表格/文本里的统一空值表示：null，绝不填 0 或假值。"""
    return 'null' if value is None else str(value)


def _display_width(text: str) -> int:
    """按东亚字符宽度计算显示宽度，让中文表格对齐。"""
    return sum(2 if unicodedata.east_asian_width(ch) in ('W', 'F') else 1
               for ch in text)


def _pad(text: str, width: int) -> str:
    return text + ' ' * max(0, width - _display_width(text))


def _safe_str(value: Any, limit: int = 200) -> str:
    text = str(value)
    return text if len(text) <= limit else text[:limit] + '...'


# ---------------------------------------------------------------------------
# 产物发现（只读）
# ---------------------------------------------------------------------------
def discover(run_dir: Path) -> dict[str, Any]:
    """在 run-dir 里定位 report / controls / agent_events / agent.log。

    兼容两种布局：``<run-dir>/0001-*/report.json`` 与
    ``<run-dir>/<session>/0001-*/report.json``；找不到时用受限的 rglob 兜底。
    """
    report_path: str | None = None
    for pattern in (
        run_dir / '*' / '0001-*' / 'report.json',
        run_dir / '0001-*' / 'report.json',
        run_dir / '*' / '*' / '0001-*' / 'report.json',
    ):
        hits = sorted(glob.glob(str(pattern)))
        if hits:
            report_path = hits[0]
            break
    if report_path is None:
        hits = sorted(str(p) for p in run_dir.rglob('report.json'))
        report_path = hits[0] if hits else None

    case_dir = Path(report_path).parent if report_path else None
    controls_candidates: list[Path] = []
    events_candidates: list[Path] = []
    log_candidates: list[Path] = []
    if case_dir is not None:
        controls_candidates = [
            case_dir / 'evaluation' / 'case' / 'controls.jsonl',
            case_dir / 'controls.jsonl',
            case_dir / 'evaluation' / 'controls.jsonl',
        ]
        events_candidates = [
            case_dir / 'algorithm_output' / 'agent_events.jsonl',
            case_dir / 'agent_events.jsonl',
            case_dir / 'evaluation' / 'agent_events.jsonl',
        ]
        log_candidates = [
            case_dir / 'agent.log',
            case_dir / 'algorithm_output' / 'agent.log',
            run_dir / 'agent.log',
        ]
    else:
        # report 缺失时仍尽力找控制/事件，避免把可读取证信号误报成 null。
        controls_candidates = [run_dir / 'evaluation' / 'case' / 'controls.jsonl']
        events_candidates = [run_dir / 'algorithm_output' / 'agent_events.jsonl']
        log_candidates = [run_dir / 'agent.log']

    controls_path = _first_existing(controls_candidates)
    if controls_path is None:
        hits = sorted(str(p) for p in run_dir.rglob('controls.jsonl'))
        controls_path = hits[0] if hits else None
    events_path = _first_existing(events_candidates)
    if events_path is None:
        hits = sorted(str(p) for p in run_dir.rglob('agent_events.jsonl'))
        events_path = hits[0] if hits else None
    telemetry_path = _first_existing([
        case_dir / 'telemetry.jsonl',
        run_dir / 'telemetry.jsonl',
    ]) if case_dir is not None else _first_existing([run_dir / 'telemetry.jsonl'])

    return {
        'report': report_path,
        'case_dir': str(case_dir) if case_dir is not None else None,
        'controls': controls_path,
        'events': events_path,
        'telemetry': telemetry_path,
        'agent_log': _first_existing(log_candidates),
        'summary': _first_existing([run_dir / 'closed_loop_summary.json']),
    }


# ---------------------------------------------------------------------------
# 各项信号提取
# ---------------------------------------------------------------------------
def validate_control(control: Any) -> list[str]:
    """校验一条控制：恰好 5 键、类型正确、数值在合法区间。

    返回问题描述列表；空列表表示合法。bool 不被当作数值。
    """
    if not isinstance(control, dict):
        return ['control_not_object']
    problems: list[str] = []
    keys = set(control.keys())
    expected = set(CONTROL_KEYS)
    if keys != expected:
        missing = sorted(expected - keys)
        extra = sorted(keys - expected)
        parts = []
        if missing:
            parts.append('missing=' + ','.join(missing))
        if extra:
            parts.append('extra=' + ','.join(extra))
        problems.append('keys[' + ';'.join(parts) + ']')
    for name, low, high in (('throttle', 0.0, 1.0), ('brake', 0.0, 1.0),
                            ('steer', -1.0, 1.0)):
        value = control.get(name)
        if not _is_number(value):
            problems.append('%s:type' % name)
        elif not (low <= float(value) <= high):
            problems.append('%s:range' % name)
    for name in ('reverse', 'hand_brake'):
        if not isinstance(control.get(name), bool):
            problems.append('%s:type' % name)
    return problems


def _analyze_controls(path: str | None) -> dict[str, Any]:
    """从 controls.jsonl 统计步数、fps 和 5 字段控制合法性。"""
    rows = _read_jsonl(path)
    result: dict[str, Any] = {
        'steps': None,
        'fps': None,
        'control_fields_valid': None,
        'control_invalid': None,
        'control_rows': None,
        'control_violations': [],
    }
    if not rows:
        return result

    result['steps'] = len(rows)
    result['control_rows'] = len(rows)
    times = [float(r['simulation_time']) for r in rows
             if _is_number(r.get('simulation_time'))]
    if len(times) >= 2 and times[-1] > times[0]:
        result['fps'] = round((len(times) - 1) / (times[-1] - times[0]), 2)

    invalid = 0
    seen_control = False
    examples: list[dict[str, Any]] = []
    for index, row in enumerate(rows):
        control = row.get('requested_control')
        if not isinstance(control, dict):
            control = row.get('control')
        if not isinstance(control, dict):
            continue  # 没有控制字段的行单独在 reason 中提示，不算「类型错误」。
        seen_control = True
        problems = validate_control(control)
        if problems:
            invalid += 1
            if len(examples) < MAX_VIOLATION_EXAMPLES:
                examples.append({
                    'row': index,
                    'frame_id': row.get('frame_id'),
                    'problems': problems,
                })
    result['control_violations'] = examples
    if seen_control:
        result['control_fields_valid'] = (invalid == 0)
        result['control_invalid'] = invalid
    return result


def _analyze_events(events_path: str | None, telemetry_path: str | None,
                    agent_log: str | None) -> dict[str, Any]:
    """从 agent_events.jsonl / 遥测 / agent.log 提取 bev、安全层与步数。"""
    events = _read_jsonl(events_path)
    step_events = [e for e in events if e.get('type') == 'step']

    source_list: list[str] = []
    for event in step_events:
        value = event.get('bev_source')
        if isinstance(value, str) and value.strip():
            source_list.append(value.strip())
    for event in events:
        value = _jget(event, 'telemetry', 'bev_source')
        if isinstance(value, str) and value.strip() and value.strip() not in source_list:
            source_list.append(value.strip())

    bev_source = source_list[-1] if source_list else None
    bev_source_source = 'agent_events' if source_list else None
    if bev_source is None and agent_log and os.path.isfile(agent_log):
        try:
            with open(agent_log, encoding='utf-8', errors='replace') as handle:
                found = re.findall(r'\bbev=([A-Za-z0-9_]+)', handle.read())
            if found:
                bev_source = found[-1]
                bev_source_source = 'agent.log'
        except OSError:
            pass

    # bev_shape：health/meta 优先；本地事件只能作为旁证（ivfc_bev 的实际 shape）。
    bev_shape: Any = None
    bev_shape_source: str | None = None
    for event in reversed(events):
        shape = _jget(event, 'ivfc_bev', 'shape')
        if isinstance(shape, list) and len(shape) == 3:
            bev_shape = shape
            bev_shape_source = 'agent_events.ivfc_bev'
            break

    dedicated_events = [e for e in events if e.get('type') == 'safety_layer'
                        and e.get('source') in ('safety_layer', None)]
    dedicated_applied = sum(1 for e in dedicated_events if e.get('applied') is True)
    step_applied = 0
    for event in step_events:
        tel = event.get('telemetry')
        if not isinstance(tel, dict):
            continue
        if tel.get('safety_source') == 'safety_layer':
            step_applied += 1
        elif _jget(tel, 'safety_layer', 'applied') is True:
            step_applied += 1

    safety_count: int | None = None
    safety_source: str | None = None
    if events_path is not None:
        if dedicated_events:
            safety_count = dedicated_applied
            safety_source = 'agent_events.safety_layer'
        else:
            safety_count = step_applied
            safety_source = 'agent_events.step.telemetry'
    elif telemetry_path is not None:
        tel_rows = _read_jsonl(telemetry_path)
        safety_count = sum(1 for row in tel_rows
                           if row.get('source') == 'safety_layer'
                           and row.get('applied') is True)
        safety_source = 'telemetry.jsonl'

    steps: int | None = None
    fps: float | None = None
    if step_events:
        steps = len(step_events)
        times = [float(e['simulation_time']) for e in step_events
                 if _is_number(e.get('simulation_time'))]
        if len(times) >= 2 and times[-1] > times[0]:
            fps = round((len(times) - 1) / (times[-1] - times[0]), 2)

    return {
        'bev_source': bev_source,
        'bev_sources_seen': sorted(set(source_list)),
        'bev_source_source': bev_source_source,
        'bev_shape': bev_shape,
        'bev_shape_source': bev_shape_source,
        'safety_layer_interventions': safety_count,
        'safety_count_source': safety_source,
        'event_steps': steps,
        'event_fps': fps,
        'events_found': bool(events_path),
    }


def _extract_official_metrics(report: dict[str, Any] | None) -> dict[str, Any]:
    """只从 report 中真实存在的字段读取官方指标；缺失一律 None。"""
    metrics: dict[str, Any] = {key: None for key in OFFICIAL_METRIC_KEYS}
    if not isinstance(report, dict):
        return metrics
    driving = report.get('driving')
    containers = [report, report.get('metrics'), driving,
                  _jget(driving, 'metrics')]
    for container in containers:
        if not isinstance(container, dict):
            continue
        for key in OFFICIAL_METRIC_KEYS:
            if metrics[key] is not None:
                continue
            for candidate in (key, key.lower(), key.upper()):
                if candidate in container and _is_number(container[candidate]):
                    metrics[key] = container[candidate]
                    break
    return metrics


def _query_health(url: str | None, timeout: float,
                  warnings: list[str]) -> dict[str, Any]:
    """可选只读 GET /health；不重试、不写工作站，失败写 null + 告警。"""
    result: dict[str, Any] = {
        'weights_source': None,
        'bev_shape': None,
        'bev_source': None,
        'health_reachable': None,
    }
    if not url:
        return result
    parsed = urlparse(url)
    if parsed.scheme not in ('http', 'https') or not parsed.netloc:
        warnings.append('health-url 非法（仅允许 http/https）：%s' % _safe_str(url))
        return result
    try:
        with urllib.request.urlopen(url, timeout=timeout) as response:
            payload = json.loads(response.read().decode('utf-8'))
        if not isinstance(payload, dict):
            warnings.append('health 返回不是 JSON 对象，weights_source=null')
            return result
        result['health_reachable'] = bool(payload.get('ok', True))
        for key in ('weights_source', 'bev_shape', 'bev_source'):
            if key in payload:
                result[key] = payload[key]
    except Exception as exc:  # noqa: BLE001 - 任何网络/解析失败都只告警
        warnings.append('health 查询失败（%s: %s），weights_source=null'
                        % (type(exc).__name__, _safe_str(exc, 120)))
    return result


# ---------------------------------------------------------------------------
# 主分析入口
# ---------------------------------------------------------------------------
def analyze(run_dir: Path, health_url: str | None = None,
            health_timeout: float = 3.0) -> dict[str, Any]:
    """只读分析 run-dir，返回可直接 JSON 序列化并判定的结果字典。

    本函数不写任何文件；写 verdict 由 :func:`write_verdict` / :func:`main` 完成。
    """
    run_dir = Path(run_dir).expanduser().resolve()
    found = discover(run_dir)
    warnings: list[str] = []
    reasons: list[str] = []

    report = _read_json(found['report'])
    driving = report.get('driving') if isinstance(report, dict) else None
    driving_status = _jget(driving, 'status')
    runner_return = _jget(driving, 'runner_return')

    control_info = _analyze_controls(found['controls'])
    event_info = _analyze_events(found['events'], found['telemetry'],
                                 found['agent_log'])

    steps = control_info['steps']
    fps = control_info['fps']
    if steps is None:
        steps = event_info['event_steps']
        if steps is not None:
            warnings.append('controls.jsonl 缺失，步数退回 agent_events 计数')
    if fps is None:
        fps = event_info['event_fps']

    health = _query_health(health_url, health_timeout, warnings)
    weights_source = health['weights_source']
    weights_source_source = 'health' if health_url and weights_source is not None else None
    if not health_url:
        summary = _read_json(found['summary'])
        recorded = _jget(summary, 'weights_source')
        if recorded is not None:
            weights_source = recorded
            weights_source_source = 'closed_loop_summary.json'
        else:
            warnings.append('未提供 --health-url 且本地无历史 meta，weights_source=null')
    if weights_source is None and health_url:
        warnings.append('服务端 health 未给出 weights_source，写 null（不伪造）')
    if weights_source is not None and weights_source != EXPECTED_WEIGHTS_SOURCE:
        warnings.append('weights_source=%s（期望 %s）'
                        % (weights_source, EXPECTED_WEIGHTS_SOURCE))

    official = _extract_official_metrics(report)
    if any(value is None for value in official.values()):
        warnings.append('官方 DS/RC/IS/SR 本地产物中没有对应字段，写 null（不伪造）')

    status_text = str(driving_status).strip().lower() if driving_status is not None else None
    runner_ok = (runner_return is True)
    status_ok = (status_text == 'passed')
    driving_ok = status_ok or (runner_ok and status_text not in BAD_DRIVING_STATUSES)
    if driving_status is None:
        warnings.append('report.json:driving.status 缺失，写 null'
                        + ('；仅以 runner_return=true 作为兜底' if runner_ok else ''))
    elif status_text in BAD_DRIVING_STATUSES:
        warnings.append('driving.status=%s 为显式失败状态，runner_return 不能兜底'
                        % driving_status)
    elif not status_ok and runner_ok:
        warnings.append('driving.status=%s（非 passed），仅 runner_return=true 兜底'
                        % driving_status)

    bev_source = event_info['bev_source']
    bev_ok = (bev_source == EXPECTED_BEV_SOURCE)
    if bev_source is None:
        warnings.append('bev_source 无可读取证信号，写 null（不伪造）')
    elif not bev_ok:
        warnings.append('bev_source=%s（期望 %s）' % (bev_source, EXPECTED_BEV_SOURCE))
    if any(src in ('ivfc_bev_pt', 'lidar_bev')
           for src in event_info['bev_sources_seen'] if src != bev_source):
        warnings.append('历史帧出现过降级 BEV 来源：%s'
                        % ','.join(src for src in event_info['bev_sources_seen']
                                   if src in ('ivfc_bev_pt', 'lidar_bev')))

    control_ok = (control_info['control_fields_valid'] is True)
    if control_info['control_fields_valid'] is None:
        warnings.append('没有可解析的 5 字段控制记录，合法性写 null')
    elif not control_ok:
        warnings.append('控制字段不合法：invalid=%d'
                        % int(control_info['control_invalid'] or 0))

    if not driving_ok:
        reasons.append('driving.status=%s 且 runner_return=%s，不满足通过条件'
                       % (_fmt(driving_status), _fmt(runner_return)))
    if not bev_ok:
        reasons.append('bev_source=%s，期望 %s' % (_fmt(bev_source), EXPECTED_BEV_SOURCE))
    if not control_ok:
        reasons.append('控制字段校验未通过（合法=%s，invalid=%s）'
                       % (_fmt(control_info['control_fields_valid']),
                          _fmt(control_info['control_invalid'])))

    passed = driving_ok and bev_ok and control_ok

    metrics: dict[str, Any] = {
        'driving_status': driving_status,
        'runner_return': runner_return,
        'steps': steps,
        'fps': fps,
        'bev_source': bev_source,
        'bev_sources_seen': event_info['bev_sources_seen'],
        'bev_source_source': event_info['bev_source_source'],
        'bev_shape': health['bev_shape'] if health['bev_shape'] is not None
                     else event_info['bev_shape'],
        'bev_shape_source': ('health' if health['bev_shape'] is not None
                             else event_info['bev_shape_source']),
        'weights_source': weights_source,
        'weights_source_source': weights_source_source,
        'control_fields_valid': control_info['control_fields_valid'],
        'control_invalid': control_info['control_invalid'],
        'control_rows': control_info['control_rows'],
        'control_violations': control_info['control_violations'],
        'safety_layer_interventions': event_info['safety_layer_interventions'],
        'safety_count_source': event_info['safety_count_source'],
        'official_metrics': official,
    }
    if event_info['safety_layer_interventions'] is None:
        warnings.append('安全层介入次数无遥测/事件来源，写 null')
    if steps is None or fps is None:
        warnings.append('步数或 fps 无法从 simulation_time 计算，写 null')

    check_details = {
        'driving': {'ok': driving_ok, 'status': driving_status,
                    'runner_return': runner_return},
        'bev_source': {'ok': bev_ok, 'observed': bev_source,
                       'expected': EXPECTED_BEV_SOURCE},
        'controls': {'ok': control_ok, 'valid': control_info['control_fields_valid'],
                     'invalid': control_info['control_invalid'],
                     'expected_keys': list(CONTROL_KEYS)},
    }

    return {
        'verdict': 'PASS' if passed else 'FAIL',
        'passed': passed,
        'run_dir': str(run_dir),
        'generated_at': datetime.now(timezone.utc).isoformat(),
        'health_url': health_url,
        'health_reachable': health['health_reachable'],
        'checks': check_details,
        'metrics': metrics,
        'reasons': reasons,
        'warnings': warnings,
        'artifacts': dict(found),
    }


def write_verdict(run_dir: Path, result: dict[str, Any]) -> Path:
    """把判定结果写到 run-dir/closed_loop_verdict.json（唯一写入点）。"""
    path = Path(run_dir).expanduser().resolve() / 'closed_loop_verdict.json'
    with open(path, 'w', encoding='utf-8') as handle:
        json.dump(result, handle, ensure_ascii=False, indent=2)
        handle.write('\n')
    return path


# ---------------------------------------------------------------------------
# 打印验收表
# ---------------------------------------------------------------------------
def print_report(result: dict[str, Any]) -> None:
    """在标准输出打印中文验收表 + 告警 + FAIL 原因。"""
    m = result['metrics']
    control_text = ('null' if m['control_fields_valid'] is None else
                    ('合法（invalid=%d）' % m['control_invalid']
                     if m['control_fields_valid'] else
                     '不合法（invalid=%d）' % m['control_invalid']))
    official_text = '/'.join(_fmt(m['official_metrics'][k])
                             for k in OFFICIAL_METRIC_KEYS)
    rows = [
        ('driving.status', _fmt(m['driving_status']), 'passed 或 runner 正常',
         'OK' if result['checks']['driving']['ok'] else 'FAIL'),
        ('runner_return', _fmt(m['runner_return']), 'true', '-'),
        ('步数', _fmt(m['steps']), 'controls.jsonl', '-'),
        ('fps', _fmt(m['fps']), 'simulation_time', '-'),
        ('bev_source', _fmt(m['bev_source']), EXPECTED_BEV_SOURCE,
         'OK' if result['checks']['bev_source']['ok'] else 'FAIL'),
        ('bev_shape', _fmt(m['bev_shape']), str(EXPECTED_BEV_SHAPE), '-'),
        ('weights_source', _fmt(m['weights_source']), EXPECTED_WEIGHTS_SOURCE,
         'OK' if m['weights_source'] == EXPECTED_WEIGHTS_SOURCE else 'WARN'),
        ('控制字段合法性', control_text, '恰好5键/范围/类型',
         'OK' if result['checks']['controls']['ok'] else 'FAIL'),
        ('安全层介入次数', _fmt(m['safety_layer_interventions']),
         str(m['safety_count_source'] or '-'), '-'),
        ('DS/RC/IS/SR', official_text, '官方指标（拿不到写 null）', 'WARN'),
    ]
    print('==================== 闭环冒烟自动验收 ====================')
    print('run_dir : %s' % result['run_dir'])
    print('report  : %s' % _fmt(result['artifacts']['report']))
    print('-' * 78)
    print('%s  %s  %s  %s' % (_pad('项目', 24), _pad('值', 24),
                            _pad('期望/来源', 24), '判定'))
    print('-' * 78)
    for name, value, expected, flag in rows:
        print('%s  %s  %s  %s' % (_pad(name, 24), _pad(_safe_str(value), 24),
                                _pad(_safe_str(expected), 24), flag))
    print('-' * 78)
    print('判定 : %s' % result['verdict'])
    if result['reasons']:
        for reason in result['reasons']:
            print('原因 : %s' % reason)
    if result['warnings']:
        for warning in result['warnings']:
            print('告警 : %s' % warning)
    print('=' * 78)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------
def main(argv: list[str] | None = None) -> int:
    """命令行入口；返回 0=PASS / 1=FAIL / 2=参数或 IO 错误。"""
    parser = argparse.ArgumentParser(
        description='闭环冒烟只读验收（不跑仿真、不写现有产物）')
    parser.add_argument('--run-dir', required=True,
                        help='run_closed_loop.sh 的输出目录')
    parser.add_argument('--health-url', default=None,
                        help='可选只读探活地址，如 http://192.168.50.2:50052/health')
    parser.add_argument('--health-timeout', type=float, default=3.0,
                        help='health GET 超时秒数（默认 3）')
    args = parser.parse_args(argv)

    run_dir = Path(args.run_dir).expanduser()
    if not run_dir.is_dir():
        print('[verify][ERROR] run-dir 不是目录：%s' % run_dir, file=sys.stderr)
        return 2
    if args.health_timeout <= 0:
        print('[verify][ERROR] --health-timeout 必须为正数', file=sys.stderr)
        return 2

    result = analyze(run_dir, args.health_url, args.health_timeout)
    print_report(result)
    try:
        verdict_path = write_verdict(run_dir, result)
    except OSError as exc:
        print('[verify][ERROR] 无法写 verdict：%s' % exc, file=sys.stderr)
        return 2
    print('verdict : %s' % verdict_path)
    return 0 if result['passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
