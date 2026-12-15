#!/usr/bin/env python3
"""Build a 6ch SFT dataset from exact-L2 collection runs and merge with old 6ch data.

Inputs:
  --collection-root: autopilot_collect batch containing results.tsv with
      status=ok + feature_status=ok rows and features/<idx>_<case>/ dirs.
  --old-jsonl: existing 6ch training JSONL (e.g. r20_6ch_full.jsonl).
  --remote-features-dir: destination directory on training workstation where
      the local features/ directory will be rsynced (used to rewrite bev_feature).
  --out: combined JSONL path.

Recovers spatial_route_points (20x2 ego frame) from each case's expert.jsonl +
runtime_route.xml using the same projection logic as tools/r14_build_dataset.py.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import os
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np

HORIZON_M = 35.0
N_POINTS = 20
TRAJ_STEPS = 6


def world_to_ego(points: np.ndarray, x: float, y: float, yaw: float) -> np.ndarray:
    arr = np.asarray(points, dtype=np.float64).reshape(-1, 2)
    c, s = math.cos(float(yaw)), math.sin(float(yaw))
    dx = arr[:, 0] - float(x)
    dy = arr[:, 1] - float(y)
    out = np.empty_like(arr)
    out[:, 0] = c * dx + s * dy
    out[:, 1] = -s * dx + c * dy
    return out


def load_route(path: Path):
    root = ET.parse(path).getroot()
    node = root.find("./route/waypoints")
    if node is None:
        return None
    pts = []
    for pos in node.findall("position"):
        pts.append([float(pos.get("x")), float(pos.get("y"))])
    if len(pts) < 2:
        return None
    arr = np.asarray(pts, dtype=np.float64)
    seg = np.linalg.norm(np.diff(arr, axis=0), axis=1)
    s = np.concatenate([[0.0], np.cumsum(seg)])
    return arr, s


def project_s(x: float, y: float, arr: np.ndarray, s: np.ndarray) -> float:
    d = np.diff(arr, axis=0)
    seg2 = np.sum(d * d, axis=1)
    seg2[seg2 < 1e-12] = 1e-12
    t = np.clip(((x - arr[:-1, 0]) * d[:, 0] + (y - arr[:-1, 1]) * d[:, 1]) / seg2, 0, 1)
    proj = arr[:-1] + t[:, None] * d
    dist2 = np.sum((proj - np.array([x, y])) ** 2, axis=1)
    i = int(np.argmin(dist2))
    return float(s[i] + t[i] * (s[i + 1] - s[i]))


def sample_route(arr: np.ndarray, s: np.ndarray, queries: np.ndarray) -> np.ndarray:
    out = []
    for q in queries:
        i = int(np.searchsorted(s, q, side="right")) - 1
        i = max(0, min(i, len(s) - 2))
        span = s[i + 1] - s[i]
        t = 0.0 if span <= 0 else (q - s[i]) / span
        out.append(arr[i] + t * (arr[i + 1] - arr[i]))
    return np.asarray(out, dtype=np.float64)


def build_spatial_route(ego: Dict[str, Any], route) -> List[List[float]]:
    arr, s = route
    s0 = project_s(float(ego["x"]), float(ego["y"]), arr, s)
    step = HORIZON_M / (N_POINTS - 1)
    queries = np.clip(s0 + np.arange(N_POINTS) * step, 0.0, float(s[-1]))
    world = sample_route(arr, s, queries)
    local = world_to_ego(world, float(ego["x"]), float(ego["y"]), float(ego["yaw"]))
    local[0] = [0.0, 0.0]
    return [[round(float(x), 4), round(float(y), 4)] for x, y in local]


def load_expert_frames(path: Path) -> Dict[int, Dict[str, Any]]:
    frames: Dict[int, Dict[str, Any]] = {}
    with path.open("r", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            try:
                row = json.loads(line)
                frames[int(row["frame_id"])] = row["ego"]
            except Exception:
                continue
    return frames


def validate_row(row: Dict[str, Any], where: str) -> None:
    if not row.get("prompt"):
        raise ValueError(f"{where}: empty prompt")
    if not row.get("decision_token"):
        raise ValueError(f"{where}: empty decision_token")
    traj = row.get("traj")
    if not isinstance(traj, list) or len(traj) != TRAJ_STEPS or any(
            not isinstance(p, (list, tuple)) or len(p) != 2 for p in traj):
        raise ValueError(f"{where}: bad traj {traj!r}")
    route = row.get("spatial_route_points")
    if not isinstance(route, list) or len(route) != N_POINTS:
        raise ValueError(f"{where}: spatial route must be [{N_POINTS}, 2]")
    for point in route:
        if (not isinstance(point, (list, tuple)) or len(point) != 2
                or not all(math.isfinite(float(v)) for v in point)):
            raise ValueError(f"{where}: bad spatial point {point!r}")


def find_case_artifacts(case_out: Path) -> Tuple[Path, Path]:
    experts = list(case_out.glob("**/evaluation/case/autopilot/expert.jsonl"))
    routes = list(case_out.glob("**/evaluation/case/runtime_route.xml"))
    if not experts or not routes:
        raise FileNotFoundError(
            f"missing expert/runtime_route under {case_out}: "
            f"expert={experts} route={routes}")
    return experts[0], routes[0]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--collection-root", required=True)
    ap.add_argument("--old-jsonl", default="")
    ap.add_argument("--remote-features-dir", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--stats-out", default="")
    args = ap.parse_args()

    root = Path(args.collection_root).resolve()
    results = root / "results.tsv"
    if not results.is_file():
        raise SystemExit(f"missing {results}")
    remote_features_dir = args.remote_features_dir.rstrip("/")

    new_rows: List[Dict[str, Any]] = []
    case_rows: Dict[str, int] = {}
    skipped = {"missing_pt": 0, "bad_expert": 0, "bad_row": 0, "duplicate": 0}
    seen = set()
    with results.open(encoding="utf-8", errors="replace", newline="") as fh:
        for rec in csv.DictReader(fh, delimiter="\t"):
            if rec.get("status") != "ok" or rec.get("feature_status") != "ok":
                continue
            case_id = str(rec["case_id"])
            case_out = Path(rec["out_dir"])
            feat_dir = Path(rec["feature_out"])
            index = feat_dir / "index.full.jsonl"
            if not index.is_file():
                continue
            expert_path, route_path = find_case_artifacts(case_out)
            expert = load_expert_frames(expert_path)
            route = load_route(route_path)
            if not expert or route is None:
                skipped["bad_expert"] += 1
                continue
            n_kept = 0
            with index.open(encoding="utf-8", errors="replace") as fh:
                for lineno, line in enumerate(fh, 1):
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        row = json.loads(line)
                        frame_id = int(row.get("source_frame") or -1)
                        rel = row.get("bev_feature")
                        if not rel:
                            skipped["missing_pt"] += 1
                            continue
                        src_pt = feat_dir / Path(str(rel)).name
                        if not src_pt.is_file():
                            skipped["missing_pt"] += 1
                            continue
                        key = (str(row.get("case_id") or case_id), frame_id)
                        if key in seen:
                            skipped["duplicate"] += 1
                            continue
                        ego = expert.get(frame_id)
                        if ego is None:
                            nearest = min(expert, key=lambda k: abs(k - frame_id))
                            if abs(nearest - frame_id) > 30:
                                skipped["bad_expert"] += 1
                                continue
                            ego = expert[nearest]
                        row["case_id"] = case_id
                        row["source_frame"] = frame_id
                        if not row.get("scene"):
                            row["scene"] = case_id.split("-")[0]
                        row["spatial_route_points"] = build_spatial_route(ego, route)
                        remote_pt = (
                            f"{remote_features_dir}/{feat_dir.name}/{src_pt.name}")
                        row["bev_feature"] = remote_pt
                        row["bev_encoder_feature"] = remote_pt
                        if "transfuser_feature" in row:
                            row["transfuser_feature"] = remote_pt
                        validate_row(row, f"{case_id}:{lineno}")
                        seen.add(key)
                        new_rows.append(row)
                        n_kept += 1
                    except Exception as exc:
                        skipped["bad_row"] += 1
                        print(f"[warn] {case_id}:{lineno} skip: {exc}")
            case_rows[case_id] = n_kept
            print(f"[l2] {case_id}: rows={n_kept}")

    old_rows: List[Dict[str, Any]] = []
    if args.old_jsonl:
        with open(args.old_jsonl, encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                row = json.loads(line)
                key = (str(row.get("case_id") or ""), int(row.get("source_frame") or -1))
                if key in seen:
                    skipped["duplicate"] += 1
                    continue
                seen.add(key)
                old_rows.append(row)

    all_rows = old_rows + new_rows
    all_rows.sort(key=lambda r: (str(r.get("case_id")), int(r.get("source_frame") or -1)))
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as fh:
        for row in all_rows:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")

    cases = sorted({str(r.get("case_id") or "") for r in all_rows})
    scenes: Dict[str, int] = {}
    for row in all_rows:
        scene = str(row.get("scene") or str(row.get("case_id") or "").split("-")[0])
        scenes[scene] = scenes.get(scene, 0) + 1
    stats = {
        "collection_root": str(root),
        "old_jsonl": args.old_jsonl,
        "out": str(out_path),
        "old_rows": len(old_rows),
        "new_rows": len(new_rows),
        "total_rows": len(all_rows),
        "new_case_rows": case_rows,
        "cases": len(cases),
        "scenes": scenes,
        "skipped": skipped,
        "spatial_rows": sum(
            1 for r in all_rows
            if isinstance(r.get("spatial_route_points"), list)
            and len(r["spatial_route_points"]) == N_POINTS),
    }
    stats_path = Path(args.stats_out) if args.stats_out else out_path.with_suffix(".stats.json")
    stats_path.write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(stats, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
