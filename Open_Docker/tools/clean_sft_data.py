#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SFT JSONL 保守清洗：只剔除「真卡死 case」与「超长静止段中间帧」。

关键陷阱（r6 batch1 复盘）
--------------------------
prompt 里的速度是**历史帧速度**，warmup 期 speed=0 是正常启动帧，不能简单
逐帧按 ``speed < 0.5`` 剔除。本脚本按 case 分组、在 case 内按时间顺序处理：

a. 整个 case 的速度都 < 0.5（且帧数 >= --min-case-frames，速度全部可解析）
   → 剔除**整个 case**（真卡死）；
b. 连续静止段（speed < 0.5 **且** decision 含 ``stop``）长度 > N（默认 20）
   → 只保留段首/段尾各 K 帧（默认 3），中间帧剔除；
c. 孤立 warmup 帧（speed ~= 0 且同一 case 内前、后相邻帧速度均 > 1）
   → 保留，并且**不参与静止段判定**（即打断静止段），避免误删启动帧。

默认只写清洗后的 JSONL；``--dry-run`` 只打印统计、不写盘。所有阈值都可用 CLI
覆盖，过滤逻辑保守：无法解析速度 / 无 case_id / 帧数不足时一律保留。

用法：::

    python3 Open_Docker/tools/clean_sft_data.py \
        --input Open_Docker/data/sft/r6_batch1.jsonl \
        --output Open_Docker/data/sft/r6_batch1_clean.jsonl
    python3 Open_Docker/tools/clean_sft_data.py -i in.jsonl --dry-run

本脚本只依赖标准库，不加载模型、不连工作站、不改官方 SDK / 协议 / 镜像。
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import statistics
import sys
from collections import Counter, OrderedDict
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

# 官方 prompt 里的速度文本："... and your current velocity is 3.45 m/s. ..."
SPEED_RE = re.compile(
    r"current\s+velocity\s+is\s+([+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?)\s*m\s*/\s*s",
    re.IGNORECASE,
)
# decision_token 形如 "stop+straight, stop+straight, stop+straight"；
# 用边界匹配避免把 "stopping" 之类的词误判为 stop。
STOP_RE = re.compile(r"(?<![a-z])(?:stop|brake)(?![a-z])|刹车", re.IGNORECASE)

SPEED_BINS: Tuple[Tuple[float, str], ...] = (
    (0.5, "<0.5"),
    (1.0, "0.5-1"),
    (3.0, "1-3"),
    (8.0, "3-8"),
)
UNKNOWN_BIN = "unknown"


def _to_float(value: Any) -> Optional[float]:
    """把标量安全转成有限 float；失败返回 None（保守：视为未知速度）。"""
    if value is None or isinstance(value, bool):
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) else None


def extract_speed(row: Mapping[str, Any], speed_field: str = "speed") -> Optional[float]:
    """从显式速度字段或官方 prompt 文本里取速度（m/s）。

    兼容 r6/r7 JSONL：``r6_batch1.jsonl`` 没有独立 speed 字段，速度只出现在
    ``prompt`` 的 ``current velocity is X.XX m/s`` 片段里。显式字段优先级更高，
    便于以后数据管线直接带 ``speed`` / ``ego.speed``。
    """
    for key in (speed_field, "ego_speed", "speed", "velocity"):
        if key and key in row:
            value = _to_float(row[key])
            if value is not None:
                return value
    ego = row.get("ego")
    if isinstance(ego, Mapping):
        for key in ("speed", "velocity"):
            if key in ego:
                value = _to_float(ego[key])
                if value is not None:
                    return value
    prompt = row.get("prompt")
    if isinstance(prompt, str):
        match = SPEED_RE.search(prompt)
        if match:
            return _to_float(match.group(1))
    return None


def decision_has_stop(value: Any) -> bool:
    """decision（字符串 / 列表）里是否含 stop 词元；含 brake/刹车也视为停。"""
    if isinstance(value, str):
        return bool(STOP_RE.search(value))
    if isinstance(value, (list, tuple)):
        return any(decision_has_stop(item) for item in value)
    return False


def is_warmup_frame(
    speeds: Sequence[Optional[float]],
    index: int,
    *,
    warmup_max_speed: float = 0.05,
    neighbor_min_speed: float = 1.0,
) -> bool:
    """是否是「单帧近零速度 + 前后相邻帧均 > 1」的正常 warmup 帧。

    必须同一 case 内同时存在前、后帧；首尾帧信息不足时不判 warmup（保守）。
    """
    if index <= 0 or index >= len(speeds) - 1:
        return False
    current = speeds[index]
    if current is None or current > warmup_max_speed:
        return False
    previous, following = speeds[index - 1], speeds[index + 1]
    return (previous is not None and previous > neighbor_min_speed
            and following is not None and following > neighbor_min_speed)


def speed_bucket(speed: Optional[float]) -> str:
    """把速度归到固定分桶，便于对比清洗前后的分布。"""
    if speed is None:
        return UNKNOWN_BIN
    for upper, label in SPEED_BINS:
        if speed < upper:
            return label
    return ">=8"


def speed_distribution(speeds: Sequence[Optional[float]]) -> Dict[str, Any]:
    """统计速度分布：分桶计数、占比、p50 / 均值 / 极值 / 零速帧数。"""
    known = [s for s in speeds if s is not None]
    buckets: Dict[str, int] = {label: 0 for _, label in SPEED_BINS}
    buckets[">=8"] = 0
    buckets[UNKNOWN_BIN] = 0
    for speed in speeds:
        buckets[speed_bucket(speed)] += 1
    total = len(speeds)
    result: Dict[str, Any] = {
        "count": total,
        "buckets": buckets,
        "percent": {k: round(100.0 * v / total, 2) if total else 0.0
                    for k, v in buckets.items()},
        "zero_or_near_zero": sum(1 for s in known if s < 0.05),
        "unknown": buckets[UNKNOWN_BIN],
    }
    if known:
        result.update({
            "min": round(min(known), 4),
            "max": round(max(known), 4),
            "mean": round(statistics.fmean(known), 4),
            "p50": round(statistics.median(known), 4),
        })
    return result


def _group_by_case(
    records: Sequence[Mapping[str, Any]], case_field: str
) -> Tuple["OrderedDict[str, List[int]]", int]:
    """按 case_id 分组（返回原行号列表），无 case_id 的行单独成组并计数。"""
    groups: "OrderedDict[str, List[int]]" = OrderedDict()
    missing = 0
    for index, row in enumerate(records):
        case_id = row.get(case_field)
        if case_id is None or str(case_id).strip() == "":
            missing += 1
            key = "__no_case_%d__" % index  # 单例组：不触发 case 级过滤
        else:
            key = str(case_id)
        groups.setdefault(key, []).append(index)
    return groups, missing


def _case_order(
    records: Sequence[Mapping[str, Any]], indices: Sequence[int]
) -> List[int]:
    """case 内按 source_frame 排序（能解析时），否则沿用文件顺序。"""
    frames: List[Optional[int]] = []
    for index in indices:
        value = records[index].get("source_frame")
        try:
            frames.append(int(value) if value is not None else None)
        except (TypeError, ValueError):
            frames.append(None)
    if all(frame is not None for frame in frames):
        return sorted(indices, key=lambda i: int(records[i]["source_frame"]))
    return list(indices)


def clean_records(
    records: Sequence[Mapping[str, Any]],
    *,
    max_stationary: int = 20,
    keep_edges: int = 3,
    min_case_frames: int = 2,
    stationary_speed: float = 0.5,
    warmup_max_speed: float = 0.05,
    neighbor_min_speed: float = 1.0,
    case_field: str = "case_id",
    decision_field: str = "decision_token",
    speed_field: str = "speed",
) -> Tuple[List[Mapping[str, Any]], Dict[str, Any]]:
    """执行三种保守过滤，返回（保留记录，统计）。

    记录始终保持原始文件顺序；case 内排序只用于判定「连续静止段」。
    """
    if max_stationary < 1:
        raise ValueError("--max-stationary 必须 >= 1")
    if keep_edges < 1:
        raise ValueError("--keep-edges 必须 >= 1")
    if min_case_frames < 1:
        raise ValueError("--min-case-frames 必须 >= 1")

    total = len(records)
    speeds: List[Optional[float]] = [
        extract_speed(row, speed_field) for row in records
    ]
    kept = set(range(total))
    removed = Counter()
    groups, missing_case = _group_by_case(records, case_field)
    cases_dropped = 0
    trimmed_segments = 0
    warmup_kept = 0

    for grouped in groups.values():
        ordered = _case_order(records, grouped)
        case_speeds = [speeds[i] for i in ordered]

        # (a) 整 case 静止：所有帧速度都必须可解析且 < 阈值，且帧数足够。
        if (len(ordered) >= min_case_frames and all(s is not None for s in case_speeds)
                and all(s is not None and s < stationary_speed for s in case_speeds)):
            for index in ordered:
                kept.discard(index)
            removed["case_all_stationary"] += len(ordered)
            cases_dropped += 1
            continue

        # (c) 孤立 warmup 帧：保留且打断静止段。
        warmup = [is_warmup_frame(
            case_speeds, i,
            warmup_max_speed=warmup_max_speed,
            neighbor_min_speed=neighbor_min_speed,
        ) for i in range(len(ordered))]
        warmup_kept += sum(warmup)

        # (b) 连续静止段：speed<阈值 且 decision 含 stop，排除 warmup 帧。
        stationary = [
            case_speeds[i] is not None and case_speeds[i] < stationary_speed
            and decision_has_stop(records[ordered[i]].get(decision_field))
            and not warmup[i]
            for i in range(len(ordered))
        ]
        i = 0
        while i < len(stationary):
            if not stationary[i]:
                i += 1
                continue
            end = i
            while end + 1 < len(stationary) and stationary[end + 1]:
                end += 1
            length = end - i + 1
            if length > max_stationary:
                edges = set(range(i, min(i + keep_edges, end + 1)))
                edges.update(range(max(end - keep_edges + 1, i), end + 1))
                for pos in range(i, end + 1):
                    if pos not in edges:
                        kept.discard(ordered[pos])
                        removed["stationary_segment_middle"] += 1
                trimmed_segments += 1
            i = end + 1

    kept_records = [records[i] for i in range(total) if i in kept]
    kept_speeds = [speeds[i] for i in range(total) if i in kept]
    stats: Dict[str, Any] = {
        "input_rows": total,
        "kept_rows": len(kept_records),
        "removed_rows": total - len(kept_records),
        "removed_by_reason": {
            "case_all_stationary": removed["case_all_stationary"],
            "stationary_segment_middle": removed["stationary_segment_middle"],
        },
        "cases_total": len(groups),
        "cases_dropped": cases_dropped,
        "cases_kept": len(groups) - cases_dropped,
        "rows_missing_case_id": missing_case,
        "rows_unknown_speed": sum(1 for s in speeds if s is None),
        "warmup_frames_kept": warmup_kept,
        "trimmed_segments": trimmed_segments,
        "speed_before": speed_distribution(speeds),
        "speed_after": speed_distribution(kept_speeds),
        "settings": {
            "max_stationary": max_stationary,
            "keep_edges": keep_edges,
            "min_case_frames": min_case_frames,
            "stationary_speed": stationary_speed,
            "warmup_max_speed": warmup_max_speed,
            "neighbor_min_speed": neighbor_min_speed,
            "case_field": case_field,
            "decision_field": decision_field,
        },
    }
    return kept_records, stats


def load_jsonl(path: str) -> List[Dict[str, Any]]:
    """逐行读取 JSONL；非法行跳过并打印警告（不伪造数据）。"""
    records: List[Dict[str, Any]] = []
    with open(path, "r", encoding="utf-8") as stream:
        for lineno, line in enumerate(stream, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError as exc:
                print(f"[clean_sft_data] 跳过非法 JSON 第 {lineno} 行: {exc}",
                      file=sys.stderr)
                continue
            if not isinstance(row, dict):
                print(f"[clean_sft_data] 跳过非 object 第 {lineno} 行", file=sys.stderr)
                continue
            records.append(row)
    return records


def write_jsonl(path: str, records: Iterable[Mapping[str, Any]]) -> int:
    """写出清洗后的 JSONL，返回写入行数。"""
    parent = os.path.dirname(os.path.abspath(path))
    if parent:
        os.makedirs(parent, exist_ok=True)
    count = 0
    with open(path, "w", encoding="utf-8") as stream:
        for row in records:
            stream.write(json.dumps(row, ensure_ascii=False) + "\n")
            count += 1
    return count


def format_stats(stats: Mapping[str, Any]) -> str:
    """可读的统计摘要（JSON 格式，便于日志解析）。"""
    return json.dumps(stats, ensure_ascii=False, indent=2)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="保守清洗 SFT JSONL：剔除真卡死 case / 超长静止段中间帧，保留 warmup 帧",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    p.add_argument("--input", "-i", required=True, help="输入 SFT JSONL")
    p.add_argument("--output", "-o", default="",
                   help="输出 JSONL；空 = <input 去后缀>.cleaned.jsonl；--dry-run 时不写")
    p.add_argument("--decision-field", default="decision_token",
                   help="decision 字段名（含 stop 词元）")
    p.add_argument("--case-field", default="case_id", help="case 分组字段名")
    p.add_argument("--speed-field", default="speed",
                   help="显式速度字段名；缺失时从 prompt 的 current velocity 解析")
    p.add_argument("--stationary-speed", type=float, default=0.5,
                   help="静止速度阈值（m/s）")
    p.add_argument("--max-stationary", type=int, default=20,
                   help="连续静止段超过该帧数才裁剪中间帧（默认 20）")
    p.add_argument("--keep-edges", type=int, default=3,
                   help="超长静止段段首/段尾各保留帧数（默认 3）")
    p.add_argument("--min-case-frames", type=int, default=2,
                   help="判整 case 卡死所需的最少帧数（单帧不判，保守）")
    p.add_argument("--warmup-max-speed", type=float, default=0.05,
                   help="warmup 帧的速度上限（近似 0）")
    p.add_argument("--neighbor-min-speed", type=float, default=1.0,
                   help="warmup 帧前后相邻帧速度下限")
    p.add_argument("--dry-run", action="store_true",
                   help="只统计、不写清洗后的 JSONL")
    p.add_argument("--stats-json", default="",
                   help="可选：把统计另写一份 JSON（显式指定时才写）")
    p.add_argument("--quiet", action="store_true", help="不打印统计摘要")
    return p


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    if not os.path.isfile(args.input):
        raise FileNotFoundError(f"输入 JSONL 不存在: {args.input}")
    records = load_jsonl(args.input)
    kept, stats = clean_records(
        records,
        max_stationary=args.max_stationary,
        keep_edges=args.keep_edges,
        min_case_frames=args.min_case_frames,
        stationary_speed=args.stationary_speed,
        warmup_max_speed=args.warmup_max_speed,
        neighbor_min_speed=args.neighbor_min_speed,
        case_field=args.case_field,
        decision_field=args.decision_field,
        speed_field=args.speed_field,
    )
    if not args.quiet:
        print(format_stats(stats))
    if args.stats_json:
        parent = os.path.dirname(os.path.abspath(args.stats_json))
        if parent:
            os.makedirs(parent, exist_ok=True)
        with open(args.stats_json, "w", encoding="utf-8") as stream:
            json.dump(stats, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
    if args.dry_run:
        print(f"[clean_sft_data] --dry-run：未写出（保留 {stats['kept_rows']} / "
              f"{stats['input_rows']} 条）", file=sys.stderr)
        return 0
    output = args.output or (os.path.splitext(args.input)[0] + ".cleaned.jsonl")
    written = write_jsonl(output, kept)
    print(f"[clean_sft_data] 写出 {written} 条 -> {output}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
