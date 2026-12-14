#!/usr/bin/env python3
"""Summarize an r17 L2 nine-scene closed-loop suite.

Expected layout:
  <run_root>/<case_id>/closed_loop_summary.json
  <run_root>/<case_id>/**/report.json
  <run_root>/<case_id>/**/evaluation/case/RouteScenario_*.json
  <run_root>/<case_id>/**/evaluation/case/controls.jsonl
"""
from __future__ import annotations

import glob
import json
import os
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

SUITE = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/autopilot_collect/l2_suite.tsv")
ALLOWED_FAIL = "S5-0004"


def read_suite(path: Path) -> List[Dict[str, str]]:
    rows: List[Dict[str, str]] = []
    if not path.is_file():
        return rows
    with path.open(encoding="utf-8") as fh:
        header = fh.readline().rstrip("\n").split("\t")
        for line in fh:
            line = line.rstrip("\n")
            if not line.strip():
                continue
            vals = line.split("\t")
            if len(vals) < len(header):
                vals += [""] * (len(header) - len(vals))
            rows.append(dict(zip(header, vals)))
    return rows


def read_json(path: Optional[str]) -> Dict[str, Any]:
    if not path or not os.path.isfile(path):
        return {}
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def first_glob(pattern: str) -> Optional[str]:
    hits = sorted(glob.glob(pattern, recursive=True))
    return hits[0] if hits else None


def controls_stats(out: str) -> Tuple[Optional[int], Optional[float], Optional[int]]:
    path = first_glob(os.path.join(out, "**", "evaluation", "case", "controls.jsonl"))
    if not path:
        return None, None, None
    rows: List[Dict[str, Any]] = []
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            for line in fh:
                line = line.strip()
                if line:
                    try:
                        rows.append(json.loads(line))
                    except Exception:
                        pass
    except OSError:
        return None, None, None
    if not rows:
        return 0, 0.0, 0
    max_brake = 0.0
    brake_frames = 0
    longest = 0
    run = 0
    for row in rows:
        ctrl = row.get("requested_control") or row.get("applied_control") or {}
        try:
            brake = float(ctrl.get("brake", 0.0) or 0.0)
        except (TypeError, ValueError):
            brake = 0.0
        max_brake = max(max_brake, brake)
        if brake >= 0.9:
            brake_frames += 1
            run += 1
            longest = max(longest, run)
        else:
            run = 0
    return len(rows), max_brake, longest


def case_result(case: str, out: str) -> Dict[str, Any]:
    summary = read_json(os.path.join(out, "closed_loop_summary.json"))
    report_path = first_glob(os.path.join(out, "**", "report.json"))
    report = read_json(report_path)
    driving = summary.get("driving_status")
    report_status = report.get("status")
    collision = None
    route_completion = None
    failed_criteria: List[str] = []
    route_path = first_glob(os.path.join(out, "**", "evaluation", "case", "RouteScenario_*.json"))
    route_doc = read_json(route_path)
    if route_doc:
        for crit in route_doc.get("criteria", []) or []:
            name = str(crit.get("name") or "")
            if name == "CollisionTest":
                try:
                    collision = float(crit.get("actual"))
                except (TypeError, ValueError):
                    collision = None
            if name == "RouteCompletionTest":
                try:
                    route_completion = float(crit.get("actual"))
                except (TypeError, ValueError):
                    route_completion = None
            if not bool(crit.get("success", True)):
                failed_criteria.append(name)
    steps, max_brake, longest_brake = controls_stats(out)
    lifecycle = report.get("lifecycle") or {}
    try:
        wall_time = float(lifecycle.get("wall_seconds"))
    except (TypeError, ValueError):
        wall_time = None
    # Per-case remote model calls: the agent runtime records a cumulative
    # model_calls counter in each step telemetry; take the last step of the
    # case. This matches the service-side inference log without needing to
    # correlate wall-clock timestamps.
    model_calls = None
    events = first_glob(os.path.join(out, "**", "algorithm_output", "agent_events.jsonl"))
    if events:
        try:
            with open(events, encoding="utf-8", errors="replace") as fh:
                for line in fh:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        obj = json.loads(line)
                    except Exception:
                        continue
                    if obj.get("type") != "step":
                        continue
                    tel = obj.get("telemetry") or {}
                    if tel.get("model_calls") is not None:
                        try:
                            model_calls = int(tel["model_calls"])
                        except (TypeError, ValueError):
                            pass
        except OSError:
            pass
    safety = summary.get("safety_layer_interventions")
    try:
        safety_i = int(safety) if safety is not None else None
    except (TypeError, ValueError):
        safety_i = None
    abnormal_brake = bool(
        (safety_i is not None and safety_i > 1000)
        or (longest_brake is not None and longest_brake >= 400)
    )

    reason = "ok"
    if not summary:
        reason = "no closed_loop_summary.json"
    elif driving != "passed":
        reason = "driving=%s" % (driving,)
        if failed_criteria:
            reason += "; failed=" + ",".join(failed_criteria[:5])
        elif report_status:
            reason += "; report=%s" % report_status
    elif collision is None:
        reason = "missing CollisionTest"
    elif collision != 0:
        reason = "collision=%s" % collision
    elif route_completion is not None and route_completion < 100:
        reason = "route_completion=%s" % route_completion

    # 官方 L2 通过口径只看 driving + collision + route completion。
    # safety 介入次数是诊断指标（abnormal_brake），不作为通过门槛，
    # 否则会把官方 driving=passed 的 case 误判为 fail。
    passed = bool(
        driving == "passed"
        and collision == 0
        and (route_completion is None or route_completion >= 100)
    )
    if passed and abnormal_brake:
        reason = "ok; warning=abnormal_brake safety=%s longest_brake=%s" % (
            safety_i, longest_brake)
    return {
        "case_id": case,
        "scene": case.split("-")[0],
        "level": "L2",
        "passed": passed,
        "driving_status": driving,
        "report_status": report_status,
        "collision": collision,
        "route_completion": route_completion,
        "safety_interventions": safety_i,
        "steps": steps,
        "wall_time_s": wall_time,
        "service_infer_calls": model_calls,
        "max_brake": max_brake,
        "longest_brake_ge_0.9": longest_brake,
        "abnormal_brake": abnormal_brake,
        "failed_criteria": failed_criteria,
        "reason": reason,
        "weights_source": summary.get("weights_source"),
        "bev_source": summary.get("bev_source"),
        "controller_rc": summary.get("controller_rc"),
        "output": out,
    }


def main() -> int:
    if len(sys.argv) < 2:
        print("usage: r17_l2_parse.py <run_root> [suite.tsv]", file=sys.stderr)
        return 2
    run_root = Path(sys.argv[1])
    run_root.mkdir(parents=True, exist_ok=True)
    suite_path = Path(sys.argv[2]) if len(sys.argv) > 2 else SUITE
    suite = read_suite(suite_path)
    if not suite:
        print("empty suite", file=sys.stderr)
        return 2
    runs = [case_result(row["case_id"], str(run_root / row["case_id"])) for row in suite]
    passed = sum(1 for r in runs if r["passed"])
    if passed >= 8:
        verdict = "PASS"
    elif passed >= 5:
        verdict = "CONTINUE"
    else:
        verdict = "FAIL_DATA_METHOD"
    payload = {
        "suite": str(suite_path),
        "run_root": str(run_root),
        "total": len(runs),
        "passed_count": passed,
        "thresholds": {"pass": 8, "continue": 5},
        "allowed_fail": ALLOWED_FAIL,
        "verdict": verdict,
        "runs": runs,
    }
    (run_root / "l2_summary.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    lines = ["case_id\tscene\tpassed\tdriving\tcollision\troute_completion\tsafety\tsteps\twall_s\tinfer_calls\tabnormal_brake\tlongest_brake\tweights_source\treason"]
    for r in runs:
        lines.append("\t".join(str(r[k]) for k in (
            "case_id", "scene", "passed", "driving_status", "collision",
            "route_completion", "safety_interventions", "steps",
            "wall_time_s", "service_infer_calls",
            "abnormal_brake", "longest_brake_ge_0.9", "weights_source", "reason")))
    (run_root / "l2_summary.tsv").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print("\nL2 passed %d/%d -> %s" % (passed, len(runs), verdict))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
