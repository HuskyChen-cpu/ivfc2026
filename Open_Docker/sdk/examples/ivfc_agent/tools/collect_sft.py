# -*- coding: utf-8 -*-
"""把一个 run 目录切成 AutoMoT SFT 样本 JSONL（离线，不联网、不跑仿真）。

输入（一次 run 的 case 目录，或包含多个 case 的 controller-* 会话目录）：

* ``evaluation/case/published_navigation.json`` -> dense world/GPS 折线
* ``evaluation/case/controls.jsonl``            -> frame_id 对齐的控制（交叉校验）
* ``algorithm_output/agent_events.jsonl``       -> ego / control / 传感器摘要 /
                                                   prediction 摘要 / telemetry.source

**已有字段直接复用，不重新实现采集**：frame_id、simulation_time、ego、control、
prediction 摘要、route_points、telemetry.source 都从 agent_events.jsonl 读。
本工具只补缺口：

1. 用 :class:`~ivfc_agent.route.RouteTracker` 从 published_navigation + ego 位姿
   重建 ``route_ego``（20 点，ego 系 [forward, lateral]）与 target point；
2. 按弧长每 0.5 s 取一点，得到 ``future_3s_waypoints``（6 点 = 3 s）；
3. 大数组（6V+5R+1L）**不内联 JSONL**，只写 sensor_meta 与可选 npz 相对路径。

如果跑过 ``sdk/examples/expert_agent.py`` 并设置了 ``IVFC_SFT_DUMP_DIR``，用
``--dump-labels <dir>/sft_labels.jsonl`` 可以直接用算内专家的真实预测
（route/traj），并带上原始数组 npz 的索引；否则用规则后端的几何重建，
并在 ``label_source`` 字段标明。

用法：

    python sdk/examples/ivfc_agent/tools/collect_sft.py \\
        runs/controller-.../0001-S1-0001 --out data/sft/train.jsonl

TODO（未实现，明确列出）：
- 非 rule 专家（AutoMoT）在只有 run 日志时无法恢复真实轨迹；必须开 dump。
- 场景语义标签（交叉口 / 行人 / 换道）未自动识别，只透传 case_id / route_sha256。
- 未做 train/val 自动划分脚本，见 docs/SFT_DATA_PIPELINE.md 的分组规则。
"""
from __future__ import annotations

import argparse
import glob
import json
import math
import os
import sys
from typing import Any

import numpy as np

_EXAMPLES = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if _EXAMPLES not in sys.path:
    sys.path.insert(0, _EXAMPLES)

from ivfc_agent.contracts import EgoState  # noqa: E402
from ivfc_agent.models.rule_backend import (  # noqa: E402
    _MIN_SPEED, _arc_length, _interpolate, _resample_route,
)
from ivfc_agent.route import RouteTracker  # noqa: E402

try:  # 包内运行：复用已有的 JSONL 读取器（含坏行跳过）。
    from .dataflow_report import _load as _load_events
except ImportError:  # 直接运行脚本时按模块名导入
    _TOOLS = os.path.dirname(os.path.abspath(__file__))
    if _TOOLS not in sys.path:
        sys.path.insert(0, _TOOLS)
    from dataflow_report import _load as _load_events  # type: ignore[no-redef]

# 与 runtime._make_model_input / rule_backend 的默认参数一致。
ROUTE_HORIZON_M = 35.0
ROUTE_STEP_M = 1.0
N_ROUTE = 20
N_FUTURE = 6
FUTURE_DT_S = 0.5
CONTROL_KEYS = ('throttle', 'brake', 'steer', 'reverse', 'hand_brake')


def read_jsonl(path: str) -> list[dict]:
    """读一行一个 JSON 对象的小工具（controls / dump labels）。"""
    rows: list[dict] = []
    with open(path, encoding='utf-8') as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                continue
            if isinstance(obj, dict):
                rows.append(obj)
    return rows


def resolve_case_dir(run_dir: str, case_name: str | None = None) -> str:
    """接受 case 目录、session 目录，或在 session 中选择一个 case。"""
    run_dir = os.path.abspath(run_dir)
    required = os.path.join('evaluation', 'case', 'published_navigation.json')
    if os.path.isfile(os.path.join(run_dir, required)):
        return run_dir
    if os.path.isfile(os.path.join(run_dir, 'published_navigation.json')):
        return run_dir
    pattern = os.path.join(run_dir, '*', 'evaluation', 'case',
                           'published_navigation.json')
    matches = sorted(glob.glob(pattern))
    if case_name:
        matches = [p for p in matches
                   if os.path.basename(os.path.dirname(os.path.dirname(
                       os.path.dirname(p)))) == case_name]
    if not matches:
        raise FileNotFoundError(
            'published_navigation.json not found under %s' % run_dir)
    return os.path.dirname(os.path.dirname(os.path.dirname(matches[0])))


def find_run_files(case_dir: str) -> dict[str, str]:
    """定位三份输入；缺 controls 时允许降级为只用事件日志的控制。"""
    case = os.path.join(case_dir, 'evaluation', 'case')
    events = os.path.join(case_dir, 'algorithm_output', 'agent_events.jsonl')
    if not os.path.isfile(events):
        events = os.path.join(case_dir, 'agent_events.jsonl')
    if not os.path.isfile(events):
        raise FileNotFoundError('agent_events.jsonl not found under %s' % case_dir)
    return {
        'events': events,
        'navigation': os.path.join(case, 'published_navigation.json'),
        'controls': os.path.join(case, 'controls.jsonl'),
        'case': os.path.join(case, 'case.json'),
    }


def last_episode_events(rows: list[dict]) -> list[dict]:
    """与 dataflow_report 一致：只取最后一个 reset 之后的事件。"""
    starts = [i for i, row in enumerate(rows) if row.get('type') == 'reset']
    return rows[starts[-1]:] if starts else rows


def _finite(value: Any, default: float = 0.0) -> float:
    try:
        out = float(value)
    except (TypeError, ValueError):
        return default
    return out if math.isfinite(out) else default


def _as_ego(event: dict, sim_time: float) -> EgoState | None:
    raw = event.get('ego') or {}
    if not isinstance(raw, dict):
        return None
    keys = ('x', 'y', 'yaw', 'speed')
    if not all(math.isfinite(_finite(raw.get(k), math.nan)) for k in keys):
        return None
    return EgoState(
        x=_finite(raw.get('x')), y=_finite(raw.get('y')),
        z=_finite(raw.get('z')), yaw=_finite(raw.get('yaw')),
        speed=max(0.0, _finite(raw.get('speed'))),
        yaw_rate=_finite(raw.get('yaw_rate')), accel=_finite(raw.get('accel')),
        timestamp=sim_time, valid=bool(raw.get('valid', True)),
        route_index=int(raw.get('route_index', 0) or 0),
        route_s=_finite(raw.get('route_s')),
    )


def sample_future_waypoints(
    route_ego: Any, speed: float, dt: float = FUTURE_DT_S,
    count: int = N_FUTURE,
) -> list[list[float]]:
    """从 route_ego 按弧长每 ``dt`` 秒取一点（默认 0.5s × 6 = 3s）。

    复用 rule_backend 的弧长/插值原语；默认参数等价于
    ``RuleBackend._sample_trajectory``（含 1.5 m/s 最低速度、越界外推）。
    """
    points = np.asarray([[float(p[0]), float(p[1])] for p in route_ego],
                        dtype=np.float64).reshape(-1, 2)
    if len(points) < 2 or count <= 0 or dt <= 0:
        return [[0.0, 0.0] for _ in range(max(0, count))]
    arc = _arc_length(points)
    v = max(float(speed), _MIN_SPEED)
    queries = [v * dt * step for step in range(1, count + 1)]
    return [[float(x), float(y)] for x, y in _interpolate(points, arc, queries)]


def _sensor_meta(event: dict) -> dict[str, dict]:
    """直接搬运 agent_events 里已有的传感器摘要，不重新解码数组。"""
    out: dict[str, dict] = {}
    for sid, raw in (event.get('sensors') or {}).items():
        if not isinstance(raw, dict):
            continue
        out[sid] = {
            'shape': raw.get('shape'),
            'dtype': raw.get('dtype'),
            'valid': bool(raw.get('valid', False)),
            'timestamp': raw.get('timestamp'),
            'frame_id': raw.get('frame_id'),
        }
        if raw.get('points') is not None:
            out[sid]['points'] = int(raw['points'])
    return out


def _control(event: dict, controls: dict[int, dict]) -> tuple[dict, str]:
    raw = event.get('control')
    source = 'agent_events'
    if not isinstance(raw, dict) or not all(k in raw for k in CONTROL_KEYS):
        raw = controls.get(int(event.get('frame_id', -1)), {}).get('requested_control')
        source = 'controls_jsonl'
    raw = raw if isinstance(raw, dict) else {}
    out = {k: raw.get(k) for k in CONTROL_KEYS}
    # 保持 public_contract 的类型/范围语义；缺失时给安全停车值。
    for key in ('throttle', 'brake', 'steer'):
        out[key] = min(1.0, max(-1.0 if key == 'steer' else 0.0,
                               _finite(out[key])))
    for key in ('reverse', 'hand_brake'):
        out[key] = bool(out[key])
    return out, source


def _degraded(event: dict) -> bool:
    tele = event.get('telemetry') or {}
    source = str(tele.get('source') or
                 (event.get('prediction') or {}).get('source') or '')
    return bool(tele.get('degraded', False)) or source in (
        'warmup', 'error', 'no_prediction')


def _dump_labels(path: str | None) -> dict[int, dict]:
    if not path:
        return {}
    out: dict[int, dict] = {}
    for row in read_jsonl(path):
        try:
            out[int(row['frame_id'])] = row
        except (KeyError, TypeError, ValueError):
            continue
    return out


def _label_from_dump(row: dict, dump_root: str, event: dict) -> dict | None:
    route = row.get('route_ego')
    traj = row.get('future_3s_waypoints')
    if not isinstance(route, list) or len(route) != N_ROUTE:
        return None
    if not isinstance(traj, list) or len(traj) != N_FUTURE:
        traj = sample_future_waypoints(route, _finite((event.get('ego') or {}).get('speed')))
    raw_npz = row.get('raw_npz')
    if raw_npz:
        candidate = raw_npz if os.path.isabs(raw_npz) else os.path.join(
            dump_root, raw_npz)
        raw_npz = candidate if os.path.isfile(candidate) else None
    return {
        'route_ego': route,
        'future_3s_waypoints': traj,
        'target_point': row.get('target_point', [0.0, 0.0]),
        'next_target_point': row.get('next_target_point', [0.0, 0.0]),
        'expert_source': row.get('expert_source') or 'unknown',
        'raw_npz': raw_npz,
        'raw_npz_arrays': row.get('raw_npz_arrays') or [],
        'sensor_meta': row.get('sensor_meta'),
        'label_source': 'expert_agent_dump',
    }


def _label_from_run_logs(
    tracker: RouteTracker, ego: EgoState, tele: dict, event: dict,
) -> dict | None:
    """从闭环日志**重建**标签（不是直接拿专家模型输出）。

    ⚠️ 重要缺口：这里用官方 dense route 做几何投影 + 用 telemetry 里的
    target_speed 反推 6 个未来点，等于把任何专家（PDM-Lite / AutoMoT）
    都近似成 rule 后端。若直接用它处理 PDM 采集日志，得到的是
    `rule_approximation_non_rule_expert_TODO`，**不是 PDM 专家的真实绕障轨迹**。
    要保留 PDM 标签，必须让 agent_events 里落盘 prediction 的 route/traj 数组，
    并优先读取它们（见下面 collect() 里的说明）。
    """
    # 优先使用专家真实输出（PDM-Lite / AutoMoT 写到 telemetry.prediction 的数组）。
    # 这样标签就是专家原本的绕障弧线，而不是几何重建的近似值。
    pred = (tele.get('prediction') or {}) if isinstance(tele, dict) else {}
    expert_route = pred.get('route_ego')
    expert_traj = pred.get('future_3s_waypoints')
    if expert_route and expert_traj:
        target, next_target = tracker.target_points(ego, near_m=10.0, far_m=20.0)
        return {
            'route_ego': [[float(x), float(y)] for x, y in expert_route],
            'future_3s_waypoints': [[float(x), float(y)] for x, y in expert_traj],
            'target_point': [float(x) for x in target],
            'next_target_point': [float(x) for x in next_target],
            'expert_source': str(pred.get('source') or tele.get('source') or 'unknown'),
            'raw_npz': None,
            'raw_npz_arrays': [],
            'sensor_meta': None,
            'label_source': 'expert_prediction_arrays',
        }

    if tracker.world.shape[0] < 2:
        return None
    # 复用框架 RouteTracker：ego 系 36 点 -> 规则后端 20 点等弧长重采样。
    dense = tracker.ego_route(ego, horizon_m=ROUTE_HORIZON_M, step_m=ROUTE_STEP_M)
    route = _resample_route(dense, N_ROUTE)
    target, next_target = tracker.target_points(ego, near_m=10.0, far_m=20.0)
    speed = _finite(tele.get('target_speed'), _finite(ego.speed))
    future = sample_future_waypoints(route, speed)
    # 与 rule_backend 终点停车行为一致（终点 0.6m 内给零速轨迹）。
    if tracker.remaining_distance(ego.route_s) < 0.6:
        future = [[0.0, 0.0] for _ in range(N_FUTURE)]
    expert = str(tele.get('source') or 'unknown')
    source = ('rule_reconstructed_from_run_logs'
              if expert in ('rule', 'unknown')
              else 'rule_approximation_non_rule_expert_TODO')
    return {
        'route_ego': [[float(x), float(y)] for x, y in route],
        'future_3s_waypoints': future,
        'target_point': [float(x) for x in target],
        'next_target_point': [float(x) for x in next_target],
        'expert_source': expert,
        'raw_npz': None,
        'raw_npz_arrays': [],
        'sensor_meta': None,
        'label_source': source,
    }


def collect(
    run_dir: str,
    out_path: str | None = None,
    stride: int = 1,
    max_samples: int | None = None,
    keep_degraded: bool = False,
    dump_labels: str | None = None,
    case_name: str | None = None,
) -> list[dict]:
    """解析 run 并返回样本列表；``out_path`` 非空时同时写 JSONL。"""
    case_dir = resolve_case_dir(run_dir, case_name)
    files = find_run_files(case_dir)
    with open(files['navigation'], encoding='utf-8') as fh:
        navigation = json.load(fh)
    events = last_episode_events(_load_events(files['events']))
    controls: dict[int, dict] = {}
    if os.path.isfile(files['controls']):
        for row in read_jsonl(files['controls']):
            try:
                controls[int(row['frame_id'])] = row
            except (KeyError, TypeError, ValueError):
                continue
    case_meta: dict = {}
    if os.path.isfile(files['case']):
        with open(files['case'], encoding='utf-8') as fh:
            case_meta = json.load(fh)

    dumps = _dump_labels(dump_labels)
    dump_root = os.path.dirname(os.path.abspath(dump_labels)) if dump_labels else ''
    tracker = RouteTracker(navigation)
    tracker.reset()
    samples: list[dict] = []
    stride = max(1, int(stride))

    kept_idx = 0
    for event in events:
        if event.get('type') != 'step':
            continue
        frame_id = int(event.get('frame_id', -1))
        sim_time = _finite(event.get('simulation_time'))
        ego = _as_ego(event, sim_time)
        if ego is None:
            continue
        if not keep_degraded and _degraded(event):
            continue
        use = (kept_idx % stride == 0)
        kept_idx += 1
        if not use:
            continue
        tele = event.get('telemetry') or {}
        dump = dumps.get(frame_id)
        label = (_label_from_dump(dump, dump_root, event) if dump else None)
        if label is None:
            label = _label_from_run_logs(tracker, ego, tele, event)
        if label is None:
            continue
        control, control_source = _control(event, controls)
        sensor_meta = _sensor_meta(event)
        if isinstance(label.get('sensor_meta'), dict) and label['sensor_meta']:
            sensor_meta = label['sensor_meta']  # dump 里有全 6V+5R+1L 口径
        # ---------- 一条 SFT 样本的最终结构 ----------
        # 后续 r13_build_dataset.py 会把它拍平成训练行：
        #   prompt            ← target_point / next_target_point / ego.speed
        #   decision_token    ← traj 推算出的离散决策（直/左/右 + 加减速）
        #   traj              ← future_3s_waypoints（6 点，0.5s 间隔）
        #   spatial_route_points ← route_ego（20 点）
        #   bev_feature       ← raw_npz / BEV 缓存路径
        # 因此这里的 route_ego / future_3s_waypoints 必须来自专家真实输出，
        # 否则训练出来的是规则近似而不是 PDM 绕障专家。
        sample = {
            'schema_version': 1,
            'frame_id': frame_id,
            'simulation_time': sim_time,
            'episode_id': event.get('episode_id'),
            'case_id': case_meta.get('case_id') or os.path.basename(case_dir),
            'route_sha256': case_meta.get('route_sha256'),
            'ego': {'x': ego.x, 'y': ego.y, 'yaw': ego.yaw, 'speed': ego.speed},
            'control': control,
            'control_source': control_source,
            'route_ego': label['route_ego'],
            'target_point': label['target_point'],
            'next_target_point': label['next_target_point'],
            'future_3s_waypoints': label['future_3s_waypoints'],
            'future_dt_s': FUTURE_DT_S,
            'sensor_meta': sensor_meta,
            'expert_source': label['expert_source'],
            'degraded': _degraded(event),
            'label_source': label['label_source'],
            'raw_npz': label['raw_npz'],
            'raw_npz_arrays': label['raw_npz_arrays'],
        }
        samples.append(sample)
        if max_samples is not None and len(samples) >= max(0, int(max_samples)):
            break

    if out_path:
        parent = os.path.dirname(os.path.abspath(out_path))
        os.makedirs(parent, exist_ok=True)
        with open(out_path, 'w', encoding='utf-8') as fh:
            for sample in samples:
                fh.write(json.dumps(sample, ensure_ascii=False) + '\n')
    return samples


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run_dir', help='case 目录或 controller-* 会话目录')
    parser.add_argument('--out', default='sft_samples.jsonl', help='输出 JSONL')
    parser.add_argument('--dump-labels', default=None,
                        help='expert_agent.py 写出的 sft_labels.jsonl（可选）')
    parser.add_argument('--stride', type=int, default=1,
                        help='每 N 帧取一条（默认 1，即 20Hz）')
    parser.add_argument('--max-samples', type=int, default=None)
    parser.add_argument('--case', default=None, help='会话目录中选择哪个 case')
    parser.add_argument('--keep-degraded', action='store_true',
                        help='保留 warmup / 降级 / 错误帧（默认丢弃）')
    args = parser.parse_args(argv)
    try:
        samples = collect(
            args.run_dir, out_path=args.out, stride=args.stride,
            max_samples=args.max_samples, keep_degraded=args.keep_degraded,
            dump_labels=args.dump_labels, case_name=args.case)
    except (FileNotFoundError, ValueError, json.JSONDecodeError) as exc:
        print('ERROR:', exc)
        return 1
    print('wrote %d samples -> %s' % (len(samples), args.out))
    return 0


if __name__ == '__main__':
    sys.exit(main())
