#!/usr/bin/env python3
"""从采集日志里切出真实红绿灯「停车-起步」片段。

数据来源必须是采集时就记录下来的真实灯态（remote_agent 在 expert.jsonl 每帧
写 `lights=[{id,dist,state}]`），不从场景名或路线猜灯。用法：

    python3 tools/collect_traffic_light.py \
        --runs-root autopilot_collect/runs/high-quality-s2-expand \
        --out data/sft/traffic_light_frames.jsonl

输出每行：
    {"case_id":..., "frame_id":..., "scene":"traffic_light",
     "light_class":"red_stop"|"green_go", "light_id":..., "state":..., "speed":...}

判定规则（可调）：
* 只认本车道前方的灯：forward<=--max-forward，|lateral|<=--lane-half-width；
* 最近灯距离 <= --red-dist（默认 45m）；
* 红灯帧且 ego speed <= --stop-speed（默认 0.6 m/s）且 brake>=0.15 或 throttle<=0.05；
* 连续满足 >= --min-dwell 秒才算一次合法红灯停车（默认 1.0s）；
* 停车片段之后、灯变绿且 ego 加速到 >= --go-speed（默认 2.0 m/s）的帧记为 green_go。

只读本地日志，不启仿真、不改官方数据。
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import sys


def _num(value, default=0.0):
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _nearest_light(row, lane_half_width=6.0, max_forward=70.0):
    """只认本车道前方的灯：forward>0、|lateral| 小。

    没有 forward/lateral 的旧日志（v2 之前）直接跳过，避免把 50m 外
    邻路红灯当成自己的停车信号。
    """
    lights = row.get('lights')
    if not isinstance(lights, list) or not lights:
        return None
    best = None
    for item in lights:
        if not isinstance(item, dict):
            continue
        forward = item.get('forward')
        lateral = item.get('lateral')
        if forward is None or lateral is None:
            continue
        forward = _num(forward, -1e9)
        lateral = _num(lateral, 1e9)
        if forward < 0.0 or forward > max_forward or abs(lateral) > lane_half_width:
            continue
        if best is None or forward < best[0]:
            best = (forward, item)
    if best is None:
        return None
    # 返回 (距离, 灯)，距离仍用真实直线距离，调用方只看灯态
    return (_num(best[1].get('dist'), best[0]), best[1])


def _is_red_stop(row, nearest, stop_speed):
    """判断单帧是否构成「红灯且本车已停住」。

    参数:
        row: expert.jsonl 一行（含 ego/control）。
        nearest: _nearest_light 的结果 (dist, light) 或 None。
        stop_speed: 停车速度上限（m/s）。
    返回:
        bool；灯态不是字面量 'Red' 直接 False（大小写敏感，与采集端一致）。
    边界:
        * brake>=0.15 或 throttle<=0.05 二者取一即可，因为不同控制器
          在停车时可能只压刹车不给油门，或反之；用「或」避免漏掉停机帧。
        * ego/control 缺字段按 0 处理，等同于「没踩油门」，可能把无数据帧
          判成停车，因此依赖前置的 lights 字段存在性过滤。
    """
    if nearest is None:
        return False
    dist, light = nearest
    if light.get('state') != 'Red':
        return False
    speed = _num((row.get('ego') or {}).get('speed'))
    control = row.get('control') or {}
    brake = _num(control.get('brake'))
    throttle = _num(control.get('throttle'))
    return speed <= stop_speed and (brake >= 0.15 or throttle <= 0.05)


def _is_green_go(row, nearest, go_speed):
    """判断单帧是否构成「绿灯/黄灯 + 已加速起步」。

    Yellow 也算起步：真实路口黄灯期间通过的帧同样是有效决策样本，
    而且采集端灯态可能在红->绿过渡帧短暂报 Yellow。
    """
    if nearest is None:
        return False
    _dist, light = nearest
    speed = _num((row.get('ego') or {}).get('speed'))
    return light.get('state') in ('Green', 'Yellow') and speed >= go_speed


def scan_case(expert_path, case_id, args):
    """扫描单个 case 的 expert.jsonl，切出 red_stop / green_go 帧。

    参数:
        expert_path: <run>/<NNN_case>/0001-*/evaluation/case/autopilot/expert.jsonl
        case_id: 已去掉序号前缀的 case 名（如 S6-0012），写进每条输出。
        args: argparse 命名空间，用到 red_dist/stop_speed/go_speed/
              min_dwell/go_window/lane_half_width/max_forward。
    返回:
        (rows, stats)；rows 为待写盘的 dict 列表，stats 为逐 case 计数。
        没有 lights 字段时返回空 rows + reason='no lights field'，
        以便上层区分「老日志不支持」与「支持但没遇到红灯」。
    边界:
        * 只收含 lights 字段的帧；旧日志整段跳过。
        * 红灯片段内部允许短暂抖动（1~2 帧速度回升/灯态闪），
          只有连续时长达标 min_dwell 才算一次停车，避免把噪声切碎。
    """
    rows = []
    for line in open(expert_path, encoding='utf-8', errors='replace'):
        try:
            row = json.loads(line)
        except Exception:
            continue
        if 'lights' not in row:
            continue
        rows.append(row)
    if not rows:
        return [], dict(case_id=case_id, frames_with_lights=0, red_frames=0,
                        segments=0, red_stop=0, green_go=0, reason='no lights field')

    out = []
    stats = dict(case_id=case_id, frames_with_lights=len(rows), red_frames=0,
                 segments=0, red_stop=0, green_go=0, resets=0)
    red_run = []
    after_stop_until = None
    go_frames = 0

    def flush_run():
        nonlocal red_run
        if not red_run:
            return
        # 用首尾 simulation_time 之差判 dwelling，而不是数帧数：
        # 日志可能丢帧/变采样率，按秒算才不受采样密度影响。
        t0 = _num(red_run[0].get('simulation_time'))
        t1 = _num(red_run[-1].get('simulation_time'))
        if (t1 - t0) >= args.min_dwell:
            stats['segments'] += 1
            for row in red_run:
                nearest = _nearest_light(row, args.lane_half_width, args.max_forward)
                dist, light = nearest if nearest else (None, {})
                out.append(dict(case_id=case_id, frame_id=int(row.get('frame_id', 0)),
                                simulation_time=row.get('simulation_time'),
                                scene='traffic_light', light_class='red_stop',
                                light_id=light.get('id'), light_dist=dist,
                                state=light.get('state'),
                                speed=_num((row.get('ego') or {}).get('speed'))))
                stats['red_stop'] += 1
        red_run = []

    for row in rows:
        nearest = _nearest_light(row, args.lane_half_width, args.max_forward)
        # red_frames 是诊断指标：本车道前方 red_dist 内红灯帧数，
        # 包含未停车通过的帧，因此可能远大于 red_stop。
        if nearest and _num(nearest[0], 1e9) <= args.red_dist:
            if nearest[1].get('state') == 'Red':
                stats['red_frames'] += 1
        if _is_red_stop(row, nearest, args.stop_speed):
            red_run.append(row)
            # 记住「停车后 go_window 秒内」的窗口，用于抓随后的起步帧；
            # 每多一帧停车就刷新窗口，长红灯也能正确覆盖起步瞬间。
            after_stop_until = _num(row.get('simulation_time')) + args.go_window
            go_frames = 0
            continue
        # 红灯片段里出现短暂抖动（速度/灯态）不立刻截断，只按 dwell 判定
        flush_run()
        if after_stop_until is not None:
            sim_t = _num(row.get('simulation_time'))
            if sim_t <= after_stop_until and _is_green_go(row, nearest, args.go_speed):
                dist, light = nearest
                out.append(dict(case_id=case_id, frame_id=int(row.get('frame_id', 0)),
                                simulation_time=row.get('simulation_time'),
                                scene='traffic_light', light_class='green_go',
                                light_id=light.get('id'), light_dist=dist,
                                state=light.get('state'),
                                speed=_num((row.get('ego') or {}).get('speed'))))
                go_frames += 1
                stats['green_go'] += 1
            elif sim_t > after_stop_until:
                after_stop_until = None
        if row.get('ego') is None:
            # ego 缺失通常是 sim reset/切场景；只计数诊断，不参与过滤。
            stats['resets'] += 1
    flush_run()
    return out, stats


def find_experts(runs_root):
    """按固定目录层级产出 (expert.jsonl 路径, case_id)。

    层级：runs_root/<NNN_case>/<0001-*>/evaluation/case/autopilot/expert.jsonl。
    case_id 去掉 NNN_ 前缀；空则 'unknown'，保证输出永远有 case 字段。
    """
    pattern = os.path.join(runs_root, '*', '0001-*', 'evaluation', 'case',
                           'autopilot', 'expert.jsonl')
    for path in sorted(glob.glob(pattern)):
        case_key = os.path.basename(os.path.dirname(os.path.dirname(os.path.dirname(
            os.path.dirname(os.path.dirname(path))))))
        case_id = case_key.split('_', 1)[-1] or 'unknown'
        yield path, case_id


def main(argv=None):
    """命令行入口：遍历 runs-root 下所有 case，输出红绿灯停车/起步帧 JSONL。

    返回:
        0 表示至少写到行或有 case 被扫描；否则 1（便于 cron/服务判断空跑）。
    注意:
        输出是「真实灯态切片」，不是完整 trajectory；下游按 frame_id 回原始
        expert.jsonl 取上下文，避免本工具复制大段轨迹。
    """
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--runs-root', required=True)
    p.add_argument('--out', default='data/sft/traffic_light_frames.jsonl')
    # 45m：Carla 城市路口停车线常见 20~40m，留余量但排除 50m+ 的邻路红灯。
    p.add_argument('--red-dist', type=float, default=45.0,
                   help='本车道前方灯的最大直线距离')
    p.add_argument('--lane-half-width', type=float, default=6.0,
                   help='灯相对自车横向偏移上限（米）')
    p.add_argument('--max-forward', type=float, default=70.0,
                   help='灯相对自车纵向距离上限（米）')
    # 0.6 m/s ≈ 允许 2Hz 采样下 1 帧的轻微挪动，不算「起步」。
    p.add_argument('--stop-speed', type=float, default=0.6)
    # 2.0 m/s 明显高于停车阈值，避免把「刚松刹车」误记成 green_go。
    p.add_argument('--go-speed', type=float, default=2.0)
    # 1.0s：至少要 1 秒持续红灯停车才可信，短于它的多为起步失败/急刹。
    p.add_argument('--min-dwell', type=float, default=1.0)
    p.add_argument('--go-window', type=float, default=8.0,
                   help='红灯停车后多少秒内的起步帧算 green_go')
    args = p.parse_args(argv)

    written = 0
    totals = dict(cases=0, cases_with_light=0, red_frames=0, segments=0,
                  red_stop=0, green_go=0)
    per_case = []
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, 'w', encoding='utf-8') as fout:
        for expert, case_id in find_experts(args.runs_root):
            rows, stats = scan_case(expert, case_id, args)
            totals['cases'] += 1
            if stats['frames_with_lights']:
                totals['cases_with_light'] += 1
            for key in ('red_frames', 'segments', 'red_stop', 'green_go'):
                totals[key] += stats.get(key, 0)
            per_case.append(stats)
            for row in rows:
                fout.write(json.dumps(row, ensure_ascii=False) + '\n')
                written += 1
    print(json.dumps(dict(out=args.out, written=written, **totals), ensure_ascii=False))
    for stats in per_case:
        if stats.get('segments'):
            print('  %-10s light_frames=%-5d red_frames=%-5d segments=%-2d '
                  'red_stop=%-4d green_go=%-4d'
                  % (stats['case_id'], stats['frames_with_lights'], stats['red_frames'],
                     stats['segments'], stats['red_stop'], stats['green_go']))
    return 0 if written or totals['cases'] else 1


if __name__ == '__main__':
    sys.exit(main())
