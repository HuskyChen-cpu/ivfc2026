#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""构建 r9 干净 SFT 数据：只保留官方 driving_status=passed 且速度 >= 0.5 m/s 的帧。

规则（与 r9 训练计划一致）：
1. case -> driving_status 映射优先取第一个 run，再依次用后续 run 兜底；
   只认字符串 ``passed``，``task_failed`` / ``infrastructure_error`` / null 全部剔除。
2. 速度用 ``clean_sft_data.extract_speed`` 从 prompt（或显式字段）解析；
   ``speed >= --min-speed`` 才保留。
3. 唯一例外：S6（traffic_light）且 decision 含 stop/slow 的红灯帧，
   即使速度 < 0.5 也保留（r8 数据无 S6，预期 0 行）。
4. 按 (case_id, source_frame) 去重（保留文件顺序中的第一行）。
5. 输出前不校验 BEV 文件是否存在；由调用方用工作站 ``test -f`` / Python 复核。

用法::

    python3 Open_Docker/tools/filter_r9_passed_moving.py \
        -i Open_Docker/data/sft/r8_34cases_clean.jsonl \
        -o Open_Docker/data/sft/r9_passed_moving.jsonl \
        --stats-json Open_Docker/data/sft/r9_passed_moving.stats.json

本脚本只依赖标准库与 ``clean_sft_data``，不加载模型、不改官方 SDK/镜像。
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import sys
from collections import Counter, OrderedDict
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from clean_sft_data import (  # noqa: E402
    decision_has_stop,
    extract_speed,
    load_jsonl,
    speed_distribution,
    write_jsonl,
)

DEFAULT_RUNS = (
    "high-quality-20261130T213715",
    "high-quality-20261130T194002",
)
TOKEN_WORDS = ("left", "right", "stop", "slow")


def build_status_map(runs_root: str, run_names: Sequence[str]) -> Dict[str, str]:
    """按 run 优先级建立 case -> driving_status；先出现的 run 优先。"""
    status: Dict[str, str] = {}
    for run in run_names:
        pattern = os.path.join(runs_root, run, "*", "session.json")
        for path in sorted(glob.glob(pattern)):
            try:
                with open(path, "r", encoding="utf-8") as stream:
                    session = json.load(stream)
            except (OSError, json.JSONDecodeError) as exc:
                print(f"[r9] 跳过无法读取的 session {path}: {exc}", file=sys.stderr)
                continue
            for item in session.get("cases") or []:
                case_id = item.get("case")
                if not case_id:
                    # 兜底：目录名形如 009_S1-0093
                    case_id = os.path.basename(os.path.dirname(path)).split("_", 1)[-1]
                value = item.get("driving_status")
                # 先出现的 run（更高优先级）优先，后续 run 只补缺失 case。
                status.setdefault(case_id, value if isinstance(value, str) else "null")
    return status


def is_red_light_exception(row: Mapping[str, Any]) -> bool:
    """S6 traffic_light 且 decision 含 stop/slow 的合法红灯帧。"""
    case_id = str(row.get("case_id") or "")
    if not case_id.startswith("S6"):
        return False
    decision = row.get("decision_token")
    if not isinstance(decision, str):
        return False
    lowered = decision.lower()
    return "stop" in lowered or "slow" in lowered


def decision_has_turn(decision: Any, word: str) -> bool:
    return isinstance(decision, str) and word in decision.lower()


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="过滤 r8 JSONL：仅 passed + speed>=阈值（S6 红灯例外）",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--input", "-i", required=True, help="r8 清洗后 JSONL")
    parser.add_argument("--output", "-o", required=True, help="r9 输出 JSONL")
    parser.add_argument("--stats-json", default="", help="可选统计 JSON 输出路径")
    parser.add_argument("--runs-root", default="autopilot_collect/runs",
                        help="autopilot_collect/runs 目录")
    parser.add_argument("--runs", default=",".join(DEFAULT_RUNS),
                        help="逗号分隔的 run 名，按优先级从高到低")
    parser.add_argument("--speed-field", default="speed")
    parser.add_argument("--min-speed", type=float, default=0.5)
    parser.add_argument("--case-field", default="case_id")
    parser.add_argument("--frame-field", default="source_frame")
    parser.add_argument("--quiet", action="store_true")
    args = parser.parse_args(argv)

    run_names = tuple(x.strip() for x in args.runs.split(",") if x.strip())
    status = build_status_map(args.runs_root, run_names)
    records = load_jsonl(args.input)

    totals: Counter = Counter()
    per_case: "OrderedDict[str, Dict[str, Any]]" = OrderedDict()
    kept: List[Mapping[str, Any]] = []
    kept_keys: set = set()
    speeds_before: List[Optional[float]] = []
    speed_drops: Counter = Counter()
    duplicate_rows = 0
    red_light_exceptions = 0

    for row in records:
        totals["input_rows"] += 1
        case_id = str(row.get(args.case_field) or "")
        speed = extract_speed(row, args.speed_field)
        speeds_before.append(speed)
        info = per_case.setdefault(case_id, {
            "case_id": case_id,
            "driving_status": status.get(case_id, "missing"),
            "input_rows": 0,
            "kept": 0,
            "dropped_status": 0,
            "dropped_slow": 0,
            "dropped_duplicate": 0,
            "dropped_other": 0,
            "red_light_exception": 0,
        })
        info["input_rows"] += 1

        driving = status.get(case_id)
        if driving != "passed":
            info["dropped_status"] += 1
            totals["dropped_status"] += 1
            totals[f"dropped_status_{driving}"] += 1
            continue

        red_light = is_red_light_exception(row)
        if speed is None or speed < args.min_speed:
            if not red_light:
                info["dropped_slow"] += 1
                totals["dropped_slow"] += 1
                speed_drops[case_id] += 1
                continue
            info["red_light_exception"] += 1
            red_light_exceptions += 1

        key = (case_id, row.get(args.frame_field))
        if key in kept_keys:
            info["dropped_duplicate"] += 1
            totals["dropped_duplicate"] += 1
            duplicate_rows += 1
            continue
        kept_keys.add(key)
        info["kept"] += 1
        totals["kept_rows"] += 1
        kept.append(row)

    totals["removed_rows"] = totals["input_rows"] - totals["kept_rows"]
    totals["cases_total"] = len(per_case)
    totals["cases_kept"] = sum(1 for x in per_case.values() if x["kept"] > 0)
    totals["cases_dropped"] = totals["cases_total"] - totals["cases_kept"]
    totals["red_light_exceptions"] = red_light_exceptions
    totals["duplicate_rows"] = duplicate_rows

    token_counts = {
        word: sum(1 for row in kept if decision_has_turn(row.get("decision_token"), word))
        for word in TOKEN_WORDS
    }
    stop_any = sum(1 for row in kept if decision_has_stop(row.get("decision_token")))
    stats: Dict[str, Any] = {
        "input": os.path.abspath(args.input),
        "output": os.path.abspath(args.output),
        "runs": list(run_names),
        "min_speed": args.min_speed,
        "total_rows": totals["input_rows"],
        "kept_rows": totals["kept_rows"],
        "removed_rows": totals["removed_rows"],
        "removed_by_reason": {
            "driving_status_not_passed": totals["dropped_status"],
            "speed_below_min": totals["dropped_slow"],
            "duplicate_case_frame": totals["dropped_duplicate"],
        },
        "status_breakdown": {
            key[len("dropped_status_"):]: value
            for key, value in sorted(totals.items())
            if key.startswith("dropped_status_")
        },
        "cases_total": totals["cases_total"],
        "cases_kept": totals["cases_kept"],
        "cases_dropped": totals["cases_dropped"],
        "red_light_exceptions": red_light_exceptions,
        "token_counts": token_counts,
        "stop_any": stop_any,
        "speed_kept": speed_distribution(
            [extract_speed(row, args.speed_field) for row in kept]),
        "speed_input": speed_distribution(speeds_before),
        "speed_dropped_by_case": dict(speed_drops),
        "per_case": list(per_case.values()),
    }

    write_jsonl(args.output, kept)
    if args.stats_json:
        parent = os.path.dirname(os.path.abspath(args.stats_json))
        if parent:
            os.makedirs(parent, exist_ok=True)
        with open(args.stats_json, "w", encoding="utf-8") as stream:
            json.dump(stats, stream, ensure_ascii=False, indent=2)
            stream.write("\n")

    if not args.quiet:
        print(json.dumps(stats, ensure_ascii=False, indent=2))
    print(f"[r9] 输入 {stats['total_rows']} 行 -> 保留 {stats['kept_rows']} 行 "
          f"({stats['cases_kept']}/{stats['cases_total']} case)，剔除 {stats['removed_rows']} 行",
          file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
