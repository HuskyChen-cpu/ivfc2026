#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从 IVFC controller 的 run 目录汇总训练/测试评估指标。

输入：一个或多个 run 目录、case 目录、session.json，或包含多个 run 的父目录。
输出：table / json / csv，包含 case_id、status、driving_status、success、
      DS/RC/IS/SR（若官方产物提供）、碰撞、车道偏离、控制 jerk、steps、fps 等。

重要原则：
  * run 产物（report.json / summary.json）不包含官方 DS/RC/IS/SR、碰撞、
    车道偏离、路线完成度分数，一律写 null 并给出 warning，不编造数值。
  * success 只由 driving_status 决定；timeout / cancelled / 环境错误不会被
    判定为模型失败（success=null 或 failure_category=infrastructure）。
  * jerk 是控制空间的二阶差分包络（control-space jerk proxy），不是物理
    m/s^3 的 jerk；时间基准取 simulation_time，缺失时回退 0.05s / 20Hz。

复用：jsonl 读取与有限数转换直接 import sdk/examples/ivfc_agent/tools/
      dataflow_report.py 的 _load / _finite，不重复实现其数据流检查逻辑。
"""
from __future__ import annotations

import argparse
import csv
import importlib.util
import io
import json
import math
import os
import re
import sys
from pathlib import Path
from typing import Any, Iterable

ROOT = Path(__file__).resolve().parents[1]
DATAFLOW_PATH = (
    ROOT / 'sdk' / 'examples' / 'ivfc_agent' / 'tools' / 'dataflow_report.py'
)

CONTROL_AXES = ('throttle', 'brake', 'steer')
DEFAULT_DT = 0.05  # 20 Hz，与 report.interface.simulation_dt 一致


def _load_dataflow() -> Any:
    """加载已有的 dataflow_report 模块，复用其 jsonl 读取 / 数值转换。"""
    if not DATAFLOW_PATH.is_file():
        return None
    try:
        spec = importlib.util.spec_from_file_location(
            'ivfc_dataflow_report', str(DATAFLOW_PATH)
        )
        if spec is None or spec.loader is None:
            return None
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module
    except Exception:  # pragma: no cover - 仅在 SDK 文件损坏时发生
        return None


DATAFLOW = _load_dataflow()


# --------------------------------------------------------------------------- #
# 通用小工具（jsonl / json / 数值）
# --------------------------------------------------------------------------- #
def read_jsonl(path: Path) -> list[dict]:
    """直接复用 dataflow_report._load；缺失时给出等价的 stdlib 回退。"""
    if DATAFLOW is not None:
        return DATAFLOW._load(str(path))
    rows: list[dict] = []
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


def as_float(value: Any) -> float | None:
    """复用 dataflow_report._finite，但把缺失值保留为 None（不伪造 0）。"""
    if DATAFLOW is not None:
        out = DATAFLOW._finite(value, float('nan'))
    else:
        try:
            out = float(value)
        except (TypeError, ValueError):
            out = float('nan')
    return out if math.isfinite(out) else None


def as_int(value: Any) -> int | None:
    out = as_float(value)
    if out is None or out != int(out):
        return None
    return int(out)


def read_json(path: Path, warnings: list[str] | None = None,
              label: str | None = None) -> dict:
    try:
        with open(path, encoding='utf-8') as fh:
            obj = json.load(fh)
    except FileNotFoundError:
        return {}
    except (OSError, ValueError) as exc:
        if warnings is not None:
            warnings.append('%s 解析失败：%s' % (label or path, exc))
        return {}
    if not isinstance(obj, dict):
        if warnings is not None:
            warnings.append('%s 不是 JSON 对象' % (label or path))
        return {}
    return obj


def relpath(path: Path, base: Path) -> str:
    try:
        return os.path.relpath(str(path), str(base)).replace(os.sep, '/')
    except ValueError:
        return str(path)


def percentile(values: list[float], q: float) -> float | None:
    """线性插值百分位数（与 numpy.percentile 默认行为一致），无第三方依赖。"""
    if not values:
        return None
    ordered = sorted(values)
    pos = (len(ordered) - 1) * q
    lo, hi = int(math.floor(pos)), int(math.ceil(pos))
    if lo == hi:
        return ordered[lo]
    return ordered[lo] + (ordered[hi] - ordered[lo]) * (pos - lo)


# --------------------------------------------------------------------------- #
# 控制序列 / jerk / fps
# --------------------------------------------------------------------------- #
def _extract_series(rows: Iterable[dict], control_key: str) -> list[tuple]:
    """返回 [(simulation_time|None, frame_id|None, (throttle, brake, steer))]。"""
    series: list[tuple] = []
    for row in rows:
        ctrl = row.get(control_key)
        if not isinstance(ctrl, dict):
            continue
        values = tuple(as_float(ctrl.get(axis)) for axis in CONTROL_AXES)
        if any(v is None for v in values):
            continue
        series.append((
            as_float(row.get('simulation_time')),
            as_int(row.get('frame_id')),
            values,
        ))
    if series and all(item[0] is not None for item in series):
        series.sort(key=lambda item: item[0])
    elif series and all(item[1] is not None for item in series):
        series.sort(key=lambda item: item[1])
    return series


def load_control_series(case_dir: Path, agent_rows: list[dict] | None = None,
                        files: set[str] | None = None) -> tuple[list[tuple], str | None, str]:
    """按优先级读取控制序列：controls.jsonl -> delivery.jsonl -> agent_events。

    返回 (series, 相对路径, 控制来源说明)。series 为空表示没有可用控制记录。
    """
    if agent_rows is None:
        agent_rows = []
    candidates = (
        ('evaluation/case/controls.jsonl', 'requested_control'),
        ('controls.jsonl', 'requested_control'),
        ('evaluation/case/delivery.jsonl', 'applied_control'),
        ('delivery.jsonl', 'applied_control'),
    )
    loaded: list[tuple[str, list[tuple], str]] = []
    for rel, key in candidates:
        path = case_dir / rel
        if not path.is_file():
            continue
        if files is not None:
            files.add(rel)
        rows = read_jsonl(path)
        series = _extract_series(rows, key)
        if series:
            loaded.append((rel, series, key))
    if loaded:
        # 长度优先；等长时 candidates 顺序保证 requested_control 胜出。
        loaded.sort(key=lambda item: -len(item[1]))
        rel, series, key = loaded[0]
        return series, rel, key

    if agent_rows:
        series = _extract_series(
            [r for r in agent_rows if r.get('type') == 'step'], 'control'
        )
        if series:
            return series, 'algorithm_output/agent_events.jsonl', 'step.control'
    return [], None, ''


def compute_control_jerk(series: list[tuple], fallback_dt: float = DEFAULT_DT
                         ) -> dict:
    """控制 jerk 包络：每个中间步的三轴二阶时间差分的 L2 范数。

    对轴 c：rate_prev = (c[i]-c[i-1])/dt_prev, rate_next = (c[i+1]-c[i])/dt_next
            jerk_axis = (rate_next - rate_prev) / ((dt_prev+dt_next)/2)
    dt 取 simulation_time 差分，非正/缺失时按 fallback_dt（默认 20Hz）回退。
    单位是控制量/s^2（控制空间代理指标），不是物理 m/s^3。
    """
    result = {'mean': None, 'p95': None, 'max': None, 'n': 0,
              'used_dt_fallback': False}
    if len(series) < 3:
        return result
    magnitudes: list[float] = []
    for i in range(1, len(series) - 1):
        t_prev, t_cur, t_next = series[i - 1][0], series[i][0], series[i + 1][0]
        dt_prev = t_cur - t_prev if None not in (t_prev, t_cur) else 0.0
        dt_next = t_next - t_cur if None not in (t_cur, t_next) else 0.0
        if dt_prev <= 0 or dt_next <= 0:
            dt_prev = dt_next = fallback_dt
            result['used_dt_fallback'] = True
        dt_mid = 0.5 * (dt_prev + dt_next)
        if dt_mid <= 0:
            continue
        acc = 0.0
        for axis in range(len(CONTROL_AXES)):
            prev = series[i - 1][2][axis]
            cur = series[i][2][axis]
            nxt = series[i + 1][2][axis]
            rate_prev = (cur - prev) / dt_prev
            rate_next = (nxt - cur) / dt_next
            axis_jerk = (rate_next - rate_prev) / dt_mid
            acc += axis_jerk ** 2
        magnitudes.append(math.sqrt(acc))
    if not magnitudes:
        return result
    result['mean'] = sum(magnitudes) / len(magnitudes)
    result['p95'] = percentile(magnitudes, 0.95)
    result['max'] = max(magnitudes)
    result['n'] = len(magnitudes)
    return result


def compute_fps(series: list[tuple], fallback_dt: float = DEFAULT_DT
                ) -> tuple[float | None, bool]:
    """由 simulation_time 正差分求仿真步频（Hz），返回 (fps, 是否回退默认值)。"""
    if len(series) < 2:
        return None, False
    dts: list[float] = []
    for prev, cur in zip(series, series[1:]):
        if prev[0] is None or cur[0] is None:
            continue
        dt = cur[0] - prev[0]
        if dt > 0:
            dts.append(dt)
    if dts:
        return len(dts) / sum(dts), False
    return (1.0 / fallback_dt) if fallback_dt > 0 else None, True


# --------------------------------------------------------------------------- #
# 单个 case 的评估
# --------------------------------------------------------------------------- #
METRIC_KEYS = {
    'ds': ('ds', 'DS', 'driving_score', 'driving_score_raw'),
    'rc': ('rc', 'RC', 'route_completion', 'route_completion_pct',
           'route_completion_percent'),
    'is': ('is', 'IS', 'infraction_score'),
    'sr': ('sr', 'SR', 'success_rate'),
    'route_completion': ('route_completion', 'route_completion_pct',
                         'route_completion_percent'),
    'collisions': ('collisions', 'collision_count', 'num_collisions'),
    'lane_departures': ('lane_departures', 'lane_departure_count',
                        'off_lane_count', 'lane_violation_count'),
}
MODEL_STATUSES = {'task_failed', 'agent_error'}
INFRA_STATUSES = {'infrastructure_error', 'validation_failed',
                  'environment_error', 'infrastructure_failure'}


def _note(warnings: list[str], message: str) -> None:
    if message not in warnings:
        warnings.append(message)


def evaluate_case(case_dir: Path, run_dir: Path | None = None,
                  session_case: dict | None = None) -> dict:
    """评估一个 0001-<case> 目录；所有不可得字段均为 None 并写入 warnings。"""
    case_dir = Path(case_dir).resolve()
    run_dir = Path(run_dir).resolve() if run_dir is not None else case_dir.parent
    result: dict[str, Any] = {
        'case_id': None,
        'status': None,
        'driving_status': None,
        'failure_category': None,
        'ds': None, 'rc': None, 'is': None, 'sr': None,
        'route_completion': None,
        'success': None,
        'collisions': None,
        'lane_departures': None,
        'jerk_mean': None, 'jerk_p95': None, 'jerk_max': None, 'jerk_n': None,
        'steps': None, 'fps': None,
        'source': '',
        'sources': {},
        'warnings': [],
    }
    warnings: list[str] = result['warnings']
    sources: dict[str, str] = result['sources']
    files: set[str] = set()

    def load(rel: str) -> dict:
        path = case_dir / rel
        if not path.is_file():
            return {}
        files.add(rel)
        return read_json(path, warnings, rel)

    report = load('report.json')
    summary = load('evaluation/case/summary.json')
    case_meta = load('evaluation/case/case.json')
    manifest = load('evaluation/case/run_manifest.json')
    if session_case:
        files.add(relpath(run_dir / 'session.json', run_dir))

    if not report:
        _note(warnings, 'report.json 缺失或不可解析；状态字段仅能从 session.json/summary.json 补全')
    if not summary:
        _note(warnings, 'evaluation/case/summary.json 缺失（官方评测摘要不可用）')

    # ---- 标识与状态 ------------------------------------------------------- #
    driving_obj = report.get('driving') if isinstance(report.get('driving'), dict) else {}
    for obj, label in ((summary, 'evaluation/case/summary.json'),
                       (driving_obj, 'report.json:driving'),
                       (report, 'report.json'),
                       (case_meta, 'evaluation/case/case.json')):
        value = obj.get('case_id') or obj.get('case')
        if value:
            result['case_id'] = str(value)
            sources['case_id'] = label + ':case_id'
            break
    if result['case_id'] is None:
        match = re.match(r'^\d+-(.+)$', case_dir.name)
        if match:
            result['case_id'] = match.group(1)
            sources['case_id'] = 'directory:' + case_dir.name
        elif session_case and session_case.get('case'):
            result['case_id'] = str(session_case['case'])
            sources['case_id'] = 'session.json:cases[].case'

    status = report.get('status')
    if status is not None:
        sources['status'] = 'report.json:status'
    elif session_case and session_case.get('status') is not None:
        status = session_case.get('status')
        sources['status'] = 'session.json:cases[].status'
    result['status'] = status

    driving_status = driving_obj.get('status')
    if driving_status is not None:
        sources['driving_status'] = 'report.json:driving.status'
    elif summary.get('status') is not None:
        driving_status = summary.get('status')
        sources['driving_status'] = 'evaluation/case/summary.json:status'
        _note(warnings, 'driving_status 取自 summary.json（report.json 未提供 driving.status）')
    result['driving_status'] = driving_status
    summary_source = str(summary.get('source') or '')
    error_text = ' '.join(str(obj.get('error') or '') for obj in
                          (report, summary, session_case or {}))
    has_timeout = bool(re.search(r'timeout|timed[ -]?out|超时', error_text, re.I))

    # ---- 官方指标：只在产物直接提供时透传 --------------------------------- #
    metric_dicts = (
        (summary, 'evaluation/case/summary.json'),
        (driving_obj, 'report.json:driving'),
        (report, 'report.json'),
    )
    for field, keys in METRIC_KEYS.items():
        for obj, label in metric_dicts:
            found_key = next((k for k in keys if obj.get(k) is not None), None)
            if found_key is None:
                continue
            number = as_float(obj.get(found_key))
            if number is None:
                _note(warnings, '官方字段 %s.%s 非数值，已置 null' % (label, found_key))
            else:
                result[field] = number
                sources[field] = '%s:%s' % (label, found_key)
            break
    # RC 与 route_completion 是同一官方口径；只给出 rc 时也透传到 route_completion。
    if result['route_completion'] is None and result['rc'] is not None:
        result['route_completion'] = result['rc']
        sources['route_completion'] = sources['rc'] + ' (= rc)'

    missing_official = [f for f in ('ds', 'rc', 'is', 'sr') if result[f] is None]
    if missing_official:
        _note(warnings,
              'DS/RC/IS/SR 需要主办方/评测器提供；缺失 %s，已置 null，不编造数值'
              % ', '.join(missing_official))
    if result['route_completion'] is None:
        _note(warnings,
              'route_completion 需要主办方/评测器提供；已置 null'
              '（agent_events 的 ego.route_s 只能作内部进度参考，不等同官方 RC）')
    if result['collisions'] is None:
        _note(warnings, 'collisions 需要主办方/评测器提供；run 产物无碰撞事件，已置 null')
    if result['lane_departures'] is None:
        _note(warnings, 'lane_departures 需要主办方/评测器提供；run 产物无车道越界判定，已置 null')

    # ---- success / failure_category：timeout 不归咎于模型 ------------------ #
    if driving_status == 'passed':
        result['success'] = True
    elif driving_status in MODEL_STATUSES:
        result['success'] = False
        result['failure_category'] = 'model'
    elif driving_status in INFRA_STATUSES:
        result['success'] = False
        result['failure_category'] = 'infrastructure'
        _note(warnings,
              'driving_status=%s（source=%s），属于环境/基础设施错误，不是模型失败'
              % (driving_status, summary_source or 'unknown'))
    elif driving_status == 'not_run':
        result['failure_category'] = 'not_run'
        _note(warnings, 'driving_status=not_run；success=null（场景未执行，不是模型失败）')
    elif driving_status is None:
        status_norm = str(status or '').lower()
        if 'cancel' in status_norm:
            result['failure_category'] = 'cancelled'
        elif status_norm in ('running', 'in_progress', 'pending'):
            result['failure_category'] = 'incomplete'
        elif status_norm in ('failed', 'validation_failed'):
            result['failure_category'] = 'infrastructure_or_unknown'
        else:
            result['failure_category'] = 'undetermined'
        _note(warnings,
              'driving_status 缺失（status=%s）；success=null，不能判定为模型失败'
              % (status_norm or 'unknown'))
    else:
        result['failure_category'] = 'unknown'
        _note(warnings, '未知 driving_status=%r；success=null，不做模型失败判定' % driving_status)

    if has_timeout:
        if result['failure_category'] in (None, 'undetermined', 'infrastructure',
                                          'infrastructure_or_unknown', 'incomplete',
                                          'cancelled'):
            result['failure_category'] = 'timeout'
            _note(warnings,
                  '检测到 timeout/超时；failure_category=timeout，不应判定为模型失败')
        elif result['failure_category'] == 'model':
            _note(warnings,
                  '检测到 timeout 关键字，但 driving_status=%s 是官方模型失败判定；'
                  '保留官方结论并建议复核' % driving_status)
    if summary_source == 'environment_supervisor' and driving_status is not None:
        _note(warnings, 'summary.source=environment_supervisor：由环境监管方上报，非模型判定')

    # ---- 控制序列：steps / fps / jerk -------------------------------------- #
    agent_path = case_dir / 'algorithm_output' / 'agent_events.jsonl'
    if not agent_path.is_file():
        agent_path = case_dir / 'agent_events.jsonl'
    agent_rows: list[dict] = []
    agent_rel: str | None = None
    if agent_path.is_file():
        agent_rel = relpath(agent_path, case_dir)
        files.add(agent_rel)
        agent_rows = read_jsonl(agent_path)

    series, series_rel, control_key = load_control_series(
        case_dir, agent_rows=agent_rows, files=files
    )
    if series_rel and control_key == 'applied_control':
        _note(warnings,
              'controls.jsonl 不可用；控制统计回退到 %s:%s'
              % (series_rel, control_key))
    elif series_rel and control_key == 'step.control':
        _note(warnings,
              'controls.jsonl / delivery.jsonl 不可用；控制统计回退到 %s:%s'
              % (series_rel, control_key))

    dt_value = as_float(manifest.get('simulation_dt'))
    if dt_value is None or dt_value <= 0:
        interface = report.get('interface')
        interface = interface if isinstance(interface, dict) else {}
        dt_value = as_float(interface.get('simulation_dt'))
    if dt_value is None or dt_value <= 0:
        dt_value = DEFAULT_DT
        if series:
            _note(warnings,
                  'simulation_dt 缺失，jerk/fps 时间基准回退为 0.05s (20Hz)')

    if series:
        result['steps'] = len(series)
        sources['steps'] = '%s:rows' % series_rel
        fps, fps_fallback = compute_fps(series, dt_value)
        if fps is not None:
            result['fps'] = fps
            sources['fps'] = ('%s:simulation_time' % series_rel) if not fps_fallback \
                else ('simulation_dt=%s (配置值)' % dt_value)
            if fps_fallback:
                _note(warnings, 'simulation_time 不可用；fps 回退为 1/simulation_dt')
        jerk = compute_control_jerk(series, dt_value)
        if jerk['n']:
            result['jerk_mean'] = jerk['mean']
            result['jerk_p95'] = jerk['p95']
            result['jerk_max'] = jerk['max']
            result['jerk_n'] = jerk['n']
            sources['jerk_mean'] = '%s:%s' % (series_rel, control_key)
            sources['jerk_p95'] = sources['jerk_mean']
            if jerk['used_dt_fallback']:
                _note(warnings,
                      'jerk 时间差分部分/全部回退为 0.05s (20Hz)：simulation_time 缺失或非正')
        else:
            _note(warnings,
                  'jerk 缺失：连续控制样本不足（需要 >=3 个有效控制样本）')
    else:
        if agent_rows:
            steps = sum(1 for r in agent_rows if r.get('type') == 'step')
            if steps:
                result['steps'] = steps
                sources['steps'] = '%s:type=step' % agent_rel
        if result['steps'] is None:
            _note(warnings,
                  'steps 缺失：controls.jsonl / delivery.jsonl / agent_events step 均不可用')
        _note(warnings, 'fps 与 jerk 缺失：无可用控制序列（实测仿真步频不可得）')

    result['source'] = ','.join(sorted(files)) or '(none)'
    return result


# --------------------------------------------------------------------------- #
# 批量发现与汇总
# --------------------------------------------------------------------------- #
def case_dirs(run_dir: Path) -> list[Path]:
    if not run_dir.is_dir():
        return []
    found = []
    for child in sorted(run_dir.iterdir()):
        if not child.is_dir() or not re.match(r'^\d+-', child.name):
            continue
        if (child / 'report.json').is_file() or (child / 'evaluation' / 'case').is_dir():
            found.append(child)
    return found


def discover_cases(paths: Iterable[str | Path], warnings: list[str] | None = None
                   ) -> list[tuple[Path, Path, dict | None]]:
    """展开输入为 (case_dir, run_dir, session_case) 列表，按真实路径去重。"""
    discovered: list[tuple[Path, Path, dict | None]] = []
    seen: set[str] = set()

    def add(case_dir: Path, run_dir: Path, session_case: dict | None) -> None:
        key = str(case_dir.resolve())
        if key in seen:
            return
        seen.add(key)
        discovered.append((case_dir, run_dir, session_case))

    for raw in paths:
        path = Path(raw).expanduser().resolve()
        if not path.exists():
            if warnings is not None:
                _note(warnings, '输入路径不存在：%s' % path)
            continue
        if path.is_file() and path.name == 'session.json':
            run_dir = path.parent
            session = read_json(path, warnings, str(path))
            found = False
            for entry in session.get('cases') or []:
                if not isinstance(entry, dict):
                    continue
                out = entry.get('output')
                candidate: Path | None = None
                if out:
                    guessed = Path(out)
                    if guessed.is_dir():
                        candidate = guessed
                    elif (run_dir / guessed.name).is_dir():
                        candidate = run_dir / guessed.name
                if candidate is None and entry.get('case'):
                    for child in sorted(run_dir.iterdir()):
                        if child.is_dir() and child.name.endswith('-' + str(entry['case'])):
                            candidate = child
                            break
                if candidate is not None:
                    add(candidate, run_dir, entry)
                    found = True
            if not found:
                for child in case_dirs(run_dir):
                    add(child, run_dir, None)
        elif path.is_dir():
            if (path / 'report.json').is_file() and not case_dirs(path):
                add(path, path.parent, None)  # 直接传入 case 目录
            elif (path / 'session.json').is_file():
                for child in case_dirs(path):
                    add(child, path, None)
            else:
                # 父目录：其下每个含 session.json / case 目录的子目录视为一个 run
                for child in sorted(path.iterdir()):
                    if not child.is_dir():
                        continue
                    for case in case_dirs(child):
                        add(case, child, None)
                if not discovered:
                    for case in case_dirs(path):
                        add(case, path, None)
    return discovered


DEFINITIONS = {
    'success': '仅由 driving_status 决定：passed=true；task_failed/agent_error/'
               'infrastructure_error=false；缺失=null（timeout/取消不算模型失败）',
    'fps': '由 simulation_time 差分得到的仿真步频（Hz），不是墙钟吞吐帧率',
    'jerk_mean/jerk_p95': '控制 jerk 代理：throttle/brake/steer 二阶时间差分的 L2 包络，'
                          '单位 s^-2；非物理 m/s^3 jerk',
    'DS/RC/IS/SR': 'run 产物不含官方分数字段，一律 null；需要主办方/评测器提供',
}


def build_report(paths: Iterable[str | Path]) -> dict:
    warnings: list[str] = []
    discovered = discover_cases(paths, warnings)
    cases = [evaluate_case(case, run, sess) for case, run, sess in discovered]
    if not cases:
        _note(warnings, '未从输入路径发现任何 case 目录')

    outcomes = {'passed': 0, 'model_failure': 0, 'infrastructure': 0,
                'cancelled': 0, 'undetermined': 0}
    for item in cases:
        category = item['failure_category']
        if item['success'] is True:
            outcomes['passed'] += 1
        elif item['success'] is False and category == 'model':
            outcomes['model_failure'] += 1
        elif item['success'] is False or category in ('infrastructure', 'timeout'):
            outcomes['infrastructure'] += 1
        elif category == 'cancelled':
            outcomes['cancelled'] += 1
        else:
            outcomes['undetermined'] += 1
    determinable = sum(1 for item in cases if item['success'] is not None)
    success_rate = (sum(1 for item in cases if item['success'] is True) / determinable
                    if determinable else None)
    return {
        'inputs': [str(p) for p in paths],
        'definitions': DEFINITIONS,
        'summary': {
            'cases_total': len(cases),
            'outcomes': outcomes,
            'determinable_cases': determinable,
            'success_rate_internal': success_rate,
            'success_rate_note': '仅基于 driving_status 可判定的场景计算；不是官方 SR',
        },
        'cases': cases,
        'warnings': warnings,
    }


# --------------------------------------------------------------------------- #
# 输出格式
# --------------------------------------------------------------------------- #
TABLE_FIELDS = (
    'case_id', 'status', 'driving_status', 'failure_category',
    'ds', 'rc', 'is', 'sr', 'route_completion', 'success',
    'collisions', 'lane_departures', 'jerk_mean', 'jerk_p95',
    'steps', 'fps', 'source', 'warnings',
)
CSV_FIELDS = TABLE_FIELDS + ('jerk_max', 'jerk_n')


def _display(value: Any) -> str:
    if value is None:
        return 'null'
    if isinstance(value, bool):
        return 'true' if value else 'false'
    if isinstance(value, float):
        return ('%.4f' % value).rstrip('0').rstrip('.')
    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False, sort_keys=True)
    return str(value)


def format_table(report: dict) -> str:
    rows = [[_display(item.get(field)) for field in TABLE_FIELDS]
            for item in report['cases']]
    header = list(TABLE_FIELDS)
    widths = [len(name) for name in header]
    for row in rows:
        for idx, cell in enumerate(row):
            widths[idx] = max(widths[idx], len(cell))
    lines = ['  '.join(name.ljust(widths[i]) for i, name in enumerate(header)).rstrip()]
    for row in rows:
        lines.append('  '.join(cell.ljust(widths[i]) for i, cell in enumerate(row)).rstrip())
    return '\n'.join(lines)


def format_csv(report: dict) -> str:
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(CSV_FIELDS)
    for item in report['cases']:
        row = []
        for field in CSV_FIELDS:
            value = item.get(field)
            if isinstance(value, list):
                value = ' | '.join(str(v) for v in value)
            elif isinstance(value, dict):
                value = json.dumps(value, ensure_ascii=False, sort_keys=True)
            row.append(_display(value))
        writer.writerow(row)
    return buf.getvalue()


def format_json(report: dict) -> str:
    return json.dumps(report, ensure_ascii=False, indent=2)


# --------------------------------------------------------------------------- #
# CLI / 自检
# --------------------------------------------------------------------------- #
def _selftest() -> int:
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        case = root / 'fake-run' / '0001-S1-0001'
        (case / 'evaluation' / 'case').mkdir(parents=True)
        (case.parent / 'session.json').write_text(json.dumps({
            'status': 'completed',
            'cases': [{'index': 1, 'case': 'S1-0001',
                       'output': str(case), 'status': 'completed'}],
        }), encoding='utf-8')
        (case / 'report.json').write_text(json.dumps({
            'status': 'completed', 'case': 'S1-0001',
            'driving': {'case_id': 'S1-0001', 'status': 'passed'},
            'interface': {'simulation_dt': 0.05},
        }), encoding='utf-8')
        (case / 'evaluation' / 'case' / 'summary.json').write_text(
            json.dumps({'case_id': 'S1-0001', 'status': 'passed'}), encoding='utf-8')
        controls = []
        for idx, throttle in enumerate((0.0, 0.1, 0.3, 0.6, 1.0)):
            controls.append({
                'frame_id': idx, 'simulation_time': idx * 0.05,
                'requested_control': {'throttle': throttle, 'brake': 0.0,
                                      'steer': 0.0},
            })
        (case / 'evaluation' / 'case' / 'controls.jsonl').write_text(
            '\n'.join(json.dumps(row) for row in controls) + '\n', encoding='utf-8')
        report = build_report([case.parent / 'session.json'])
    item = report['cases'][0]
    assert item['success'] is True, item
    assert item['steps'] == 5, item
    assert abs(item['fps'] - 20.0) < 1e-6, item
    assert abs(item['jerk_mean'] - 40.0) < 1e-6, item
    assert item['ds'] is None and item['rc'] is None, item
    assert any('需要主办方/评测器提供' in w for w in item['warnings']), item
    print('selftest: PASS')
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument('paths', nargs='*',
                        help='run 目录 / case 目录 / session.json / 含多个 run 的目录')
    parser.add_argument('--format', choices=('table', 'json', 'csv'), default='table',
                        help='输出格式（默认 table）')
    parser.add_argument('-o', '--output', help='写出到文件（默认 stdout）')
    parser.add_argument('--show-warnings', action='store_true',
                        help='table 模式在表格后打印完整 warnings')
    parser.add_argument('--selftest', action='store_true', help='内置自检后退出')
    args = parser.parse_args(argv)
    if args.selftest:
        return _selftest()
    if not args.paths:
        parser.print_help()
        return 1

    report = build_report(args.paths)
    if args.format == 'json':
        text = format_json(report)
    elif args.format == 'csv':
        text = format_csv(report)
    else:
        text = format_table(report)
        if args.show_warnings:
            for item in report['cases']:
                if item['warnings']:
                    text += '\n\n[%s] warnings:' % (item['case_id'] or '?')
                    for warning in item['warnings']:
                        text += '\n  - ' + warning
            if report['warnings']:
                text += '\n\nglobal warnings:'
                for warning in report['warnings']:
                    text += '\n  - ' + warning
    if args.output:
        with open(args.output, 'w', encoding='utf-8') as fh:
            fh.write(text + '\n')
        print('written: %s' % args.output)
    else:
        print(text)
    return 0 if report['cases'] else 1


if __name__ == '__main__':
    sys.exit(main())
