#!/usr/bin/env python3
"""Offline S5 -> scenario-bridge planner (no CARLA/GPU).

Reads an existing S5 runtime_route.xml, finds the upstream/downstream gate cones
and the barrier lateral side, and emits the parameters needed to register a
LEAD ActiveScenario (InvadingTurn for obstacle=left, ConstructionObstacle for
obstacle=right) or a PDM-Lite tuple. This is a geometry/planning check only;
it does not spawn actors or run the simulator.
"""
from __future__ import annotations

import argparse
import glob
import json
import math
from collections import Counter
from pathlib import Path

import numpy as np
import xml.etree.ElementTree as ET


def parse_route(path: Path):
    root = ET.parse(path).getroot()
    route = root.find("route")
    town = route.attrib.get("town")
    points = []
    for pos in route.find("waypoints").iter("position"):
        points.append([float(pos.attrib["x"]), float(pos.attrib["y"]), float(pos.attrib["z"])])
    points = np.asarray(points, dtype=np.float64)
    sc = route.find("scenarios").find("scenario")
    scenario_type = sc.attrib.get("type")
    params = {}
    actors = []
    for elem in list(sc):
        if elem.tag == "trigger_point":
            params["trigger"] = {k: float(v) for k, v in elem.attrib.items()}
        elif elem.tag == "other_actor":
            actors.append({k: (float(v) if k in ("x", "y", "z", "yaw") else v)
                           for k, v in elem.attrib.items()})
        else:
            params[elem.tag] = elem.attrib
    return town, points, scenario_type, params, actors


def arc_length(points: np.ndarray) -> np.ndarray:
    d = np.linalg.norm(np.diff(points[:, :2], axis=0), axis=1)
    return np.concatenate([[0.0], np.cumsum(d)])


def nearest_index(points: np.ndarray, xy: np.ndarray) -> int:
    return int(np.argmin(np.linalg.norm(points[:, :2] - xy[None, :2], axis=1)))


def tangent_right(points: np.ndarray, idx: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    i0 = max(0, idx - 1)
    i1 = min(len(points) - 1, idx + 1)
    p0, p1 = points[i0, :2], points[i1, :2]
    yaw = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    forward = np.array([math.cos(yaw), math.sin(yaw)])
    # CARLA/UE right vector for x-forward, y-right, yaw around z: (-sin, cos)
    right = np.array([-math.sin(yaw), math.cos(yaw)])
    return forward, right, np.array([math.cos(yaw), math.sin(yaw)])


def plan_one(path: Path):
    town, points, scenario_type, params, actors = parse_route(path)
    arc = arc_length(points)
    work_start = float(params.get("work_start_s_m", {}).get("value", "nan"))
    work_end = float(params.get("work_end_s_m", {}).get("value", "nan"))
    temp_dir = params.get("temporary_shift_direction", {}).get("value")
    barrier_lat_manifest = params.get("barrier_lateral_m", {}).get("value")

    def actor_arc(a):
        xy = np.array([a["x"], a["y"]])
        i = nearest_index(points, xy)
        return i, float(arc[i])

    up = [a for a in actors if str(a.get("rolename", "")).startswith("s5b_gate_upstream_")]
    down = [a for a in actors if str(a.get("rolename", "")).startswith("s5b_gate_downstream_")]
    barriers = [a for a in actors if str(a.get("rolename", "")).startswith("s5b_barrier_")]
    if not up or not down:
        raise ValueError("missing s5b_gate_upstream/downstream actors")

    first = min(up, key=lambda a: actor_arc(a)[1])
    last = max(down, key=lambda a: actor_arc(a)[1])
    first_idx, first_arc = actor_arc(first)
    last_idx, last_arc = actor_arc(last)

    # Barrier nearest to work_start determines the obstacle side.
    target_barrier = min(barriers, key=lambda a: abs(actor_arc(a)[1] - work_start)) if barriers else None
    if target_barrier is not None:
        bidx, barc = actor_arc(target_barrier)
        _, right, _ = tangent_right(points, bidx)
        bxy = np.array([target_barrier["x"], target_barrier["y"]])
        lateral = float(np.dot(bxy - points[bidx, :2], right))
        obstacle_side = "right" if lateral > 0 else "left"
    else:
        bidx, barc, lateral, obstacle_side = None, None, None, None

    # Lead obstacle_direction is the obstacle side; right -> ego shifts left.
    lead_direction = obstacle_side
    # PDM-Lite tuple uses the same direction field.
    # InvadingTurn's shift_route_for_invading_turn() always shifts to the ego's
    # right (the lateral normal is [[0,-1],[1,0]] @ route_dir and the offset is
    # abs()-ed), so it only applies when the obstacle is on the left.
    recommended = "InvadingTurn" if obstacle_side == "left" else "ConstructionObstacle"
    prop_types = Counter(a.get("model") for a in actors if a.get("model"))
    construction_type_compatible = (
        prop_types.get("static.prop.constructioncone", 0) > 0
        and prop_types.get("static.prop.trafficwarning", 0) > 0
    )
    first_model = first.get("model")
    last_model = last.get("model")
    first_last_are_cones = (
        "cone" in str(first_model).lower() and "cone" in str(last_model).lower()
    )
    process_distance_m = 50.0  # LEAD/PDM-Lite default_max_distance_to_process_scenario
    return {
        "runtime_route": str(path),
        "town": town,
        "scenario_type": scenario_type,
        "temp_shift_direction": temp_dir,
        "work_start_s_m": work_start,
        "work_end_s_m": work_end,
        "first_actor": {
            "rolename": first.get("rolename"),
            "arc_s": first_arc,
            "x": first.get("x"), "y": first.get("y"), "z": first.get("z"),
        },
        "last_actor": {
            "rolename": last.get("rolename"),
            "arc_s": last_arc,
            "x": last.get("x"), "y": last.get("y"), "z": last.get("z"),
        },
        "barrier_for_side": None if target_barrier is None else {
            "rolename": target_barrier.get("rolename"),
            "arc_s": barc,
            "lateral_m": lateral,
        },
        "barrier_lateral_m_manifest": barrier_lat_manifest,
        "obstacle_direction": obstacle_side,
        "lead_direction": lead_direction,
        "recommended_bridge": recommended,
        "first_model": first_model,
        "last_model": last_model,
        "first_last_are_cones": first_last_are_cones,
        "process_distance_m": process_distance_m,
        "first_arc_margin_to_process_m": process_distance_m - first_arc,
        "prop_types": dict(prop_types),
        "construction_type_compatible": construction_type_compatible,
        "construction_type_note": (
            "LEAD distance_to_construction_site counts only "
            "static.prop.constructioncone + static.prop.trafficwarning; "
            "S5 trafficcone01/streetbarrier are not counted -> inf distance."
        ),
        "sanity": {
            "first_before_work_start": first_arc < work_start,
            "last_after_work_end": last_arc > work_end,
            "first_before_last": first_arc < last_arc,
        },
        # obstacle=left: InvadingTurn (shift_route_for_invading_turn always right)
        "invading_turn_active_scenario_fields": {
            "name": "InvadingTurn",
            "first_cone": first.get("rolename"),
            "last_cone": last.get("rolename"),
            "offset_m": 2.0,
            "obstacle_rolenames": [a.get("rolename") for a in actors
                                   if "cone" in str(a.get("rolename", "")).lower()
                                   or "barrier" in str(a.get("rolename", "")).lower()],
            "applicable": obstacle_side == "left",
        },
        # obstacle=right: ConstructionObstacle (shift_route_around_actors)
        "lead_active_scenario_fields": {
            "name": "ConstructionObstacle",
            "first_actor": first.get("rolename"),
            "last_actor": last.get("rolename"),
            "direction": lead_direction,
        },
        "pdm_lite_tuple": [
            "ConstructionObstacle",
            [first.get("rolename"), last.get("rolename"), lead_direction,
             False, 1e9, 1e9, False],
        ],
        "pdm_lite_invading_turn_tuple": [
            "InvadingTurn",
            [first.get("rolename"), last.get("rolename"), 2.0],
        ],
        "pdm_lite_invading_turn_applicable": obstacle_side == "left",
        "pdm_lite_existing_path": (
            "shift_route_for_invading_turn" if obstacle_side == "left"
            else "ConstructionObstacle tuple / custom left shift"
        ),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--glob", default="")
    args = ap.parse_args()
    paths = sorted(Path(p) for p in glob.glob(args.glob)) if args.glob else []
    if not paths:
        raise SystemExit("pass --glob '<.../runtime_route.xml>'")
    out = [plan_one(p) for p in paths]
    print(json.dumps(out, indent=2, ensure_ascii=False))
    # Compact table for quick reading.
    for r in out:
        print(f"{Path(r['runtime_route']).parent.parent.parent.name}: "
              f"first={r['first_actor']['rolename']}({r['first_actor']['arc_s']:.1f}) "
              f"last={r['last_actor']['rolename']}({r['last_actor']['arc_s']:.1f}) "
              f"obstacle={r['obstacle_direction']} temp={r['temp_shift_direction']} "
              f"work={r['work_start_s_m']:.1f}-{r['work_end_s_m']:.1f} "
              f"lateral={r['barrier_for_side']['lateral_m'] if r['barrier_for_side'] else None}")


if __name__ == "__main__":
    main()
