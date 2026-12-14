#!/usr/bin/env python3
"""扫描目录中的 agent_events.jsonl，找出含逐点原始 route_ego 的文件。

用法:
  python find_modelcoords.py <dir> [--points 20] [--all] [--pattern '*agent*.jsonl']

默认匹配 agent_events.jsonl 及暂存文件（如 S1_agent.jsonl）；
可用 --pattern 覆盖。找到第一个可用文件后即停止扫描；
--all 会扫描全部匹配文件并列出结果。
"可用" 定义为 prediction.route_ego 是 list（或扁平 40 点）且能投影成
N×2 坐标，N 由 --points 指定（默认 20）。summary dict / None 不算。
"""

import argparse
import fnmatch
import json
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model_route_video import project_to_world  # noqa: E402


def scan_file(path, points):
    usable = 0
    total_steps = 0
    skipped = Counter()
    with open(path, "r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                skipped["invalid_json"] += 1
                continue
            if obj.get("type") not in (None, "step"):
                continue
            total_steps += 1
            pred = obj.get("prediction")
            if not isinstance(pred, dict):
                skipped["prediction_missing"] += 1
                continue
            route = pred.get("route_ego")
            if isinstance(route, dict):
                skipped["route_ego_summary_dict"] += 1
                continue
            if route is None:
                skipped["route_ego_none"] += 1
                continue
            ego = obj.get("ego")
            if not isinstance(ego, dict):
                skipped["ego_missing"] += 1
                continue
            world = project_to_world(route, ego)
            if world is None or len(world) != points:
                skipped["route_ego_bad_shape_or_values"] += 1
                continue
            usable += 1
    return usable, total_steps, skipped


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("directory", help="directory to scan recursively")
    ap.add_argument("--points", type=int, default=20)
    ap.add_argument("--pattern", default="*agent*.jsonl",
                    help="filename glob (default: *agent*.jsonl, matches "
                         "agent_events.jsonl and staged S1_agent.jsonl)")
    ap.add_argument("--all", action="store_true",
                    help="scan every file instead of stopping at the first hit")
    args = ap.parse_args(argv)

    root = os.path.abspath(args.directory)
    if not os.path.isdir(root):
        ap.error(f"not a directory: {root}")

    candidates = []
    for dirpath, _dirs, files in os.walk(root):
        for name in files:
            if fnmatch.fnmatch(name, args.pattern):
                candidates.append(os.path.join(dirpath, name))
    candidates.sort()
    print(f"SCAN {root}: {len(candidates)} file(s) matching {args.pattern}")
    if not candidates:
        print(f"NO FILE MATCHING {args.pattern} FOUND")
        return 1

    first = None
    for path in candidates:
        usable, total, skipped = scan_file(path, args.points)
        status = "USABLE" if usable else "no raw coords"
        print(f"  [{status}] {path}  usable={usable}/{total} steps"
              f"  skipped={dict(skipped)}", flush=True)
        if usable and first is None:
            first = (path, usable, total)
            if not args.all:
                break

    if first:
        print(f"FIRST USABLE: {first[0]}  usable_frames={first[1]}  "
              f"total_steps={first[2]}")
        return 0
    print("NO FILE WITH RAW route_ego LIST FOUND")
    return 1


if __name__ == "__main__":
    sys.exit(main())
