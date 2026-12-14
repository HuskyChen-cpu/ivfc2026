#!/usr/bin/env python3
"""Kill a collection case when the expert is clearly stuck.

Watches the last row of ``expert.jsonl``; a case is stuck when it keeps
commanding throttle while speed stays ~0 (e.g. S5-0004: speed=0.01,
steer=0.80, throttle=0.75), or when simulation time stops advancing.
The collection process is started with ``setsid`` so the whole process group
can be terminated cleanly.
"""
from __future__ import annotations

import argparse
import json
import os
import signal
import time
from pathlib import Path


def read_last(path: Path):
    try:
        lines = [ln for ln in path.read_text(encoding="utf-8", errors="replace").splitlines() if ln.strip()]
        if not lines:
            return None
        row = json.loads(lines[-1])
        ego = row.get("ego") or {}
        ctrl = row.get("control") or {}
        return (float(row.get("simulation_time", 0.0)),
                float(ego.get("speed", 0.0)),
                float(ctrl.get("throttle", 0.0)),
                float(ctrl.get("brake", 0.0)),
                float(ctrl.get("steer", 0.0)))
    except Exception:
        return None


def kill_group(pid: int):
    try:
        pgid = os.getpgid(pid)
    except ProcessLookupError:
        return
    try:
        os.killpg(pgid, signal.SIGTERM)
    except ProcessLookupError:
        return
    deadline = time.time() + 10
    while time.time() < deadline:
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return
        time.sleep(0.5)
    try:
        os.killpg(pgid, signal.SIGKILL)
    except ProcessLookupError:
        pass


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--expert", required=True)
    ap.add_argument("--pid", type=int, required=True)
    ap.add_argument("--flag", required=True)
    ap.add_argument("--startup-grace", type=float, default=180.0)
    ap.add_argument("--stuck-sim-sec", type=float, default=30.0)
    ap.add_argument("--stuck-wall-sec", type=float, default=60.0)
    ap.add_argument("--no-progress-wall", type=float, default=150.0)
    args = ap.parse_args()

    expert = Path(args.expert)
    start = time.time()
    last_sim = None
    last_sim_change = start
    still_since = None       # wall time when throttle-on/speed-zero began
    still_sim_start = None   # simulation time at that moment

    while True:
        try:
            os.kill(args.pid, 0)
        except ProcessLookupError:
            return 0
        time.sleep(5)
        now = time.time()
        row = read_last(expert)
        if row is None:
            if now - start > args.startup_grace:
                Path(args.flag).write_text("no_expert\n")
                print("[watch] no expert after %.0fs -> kill" % (now - start), flush=True)
                kill_group(args.pid)
                return 0
            continue

        sim, speed, throttle, brake, steer = row
        if last_sim is None or sim > last_sim + 1e-6:
            last_sim = sim
            last_sim_change = now

        # A stopped car with throttle applied is the signature of a stuck
        # planner; braking at a light is not counted.
        throttle_stuck = speed < 0.15 and throttle > 0.20 and brake < 0.10
        if throttle_stuck:
            if still_since is None:
                still_since = now
                still_sim_start = sim
        else:
            still_since = None
            still_sim_start = None

        if still_since is not None:
            wall = now - still_since
            sim_span = sim - (still_sim_start or sim)
            if wall >= args.stuck_wall_sec and sim_span >= args.stuck_sim_sec:
                Path(args.flag).write_text("stuck_speed\n")
                print("[watch] stuck speed=%.2f throttle=%.2f brake=%.2f steer=%.2f "
                      "sim_span=%.1fs wall=%.0fs -> kill"
                      % (speed, throttle, brake, steer, sim_span, wall), flush=True)
                kill_group(args.pid)
                return 0

        if now - last_sim_change >= args.no_progress_wall:
            Path(args.flag).write_text("no_progress\n")
            print("[watch] simulation_time frozen for %.0fs -> kill" % (now - last_sim_change),
                  flush=True)
            kill_group(args.pid)
            return 0


if __name__ == "__main__":
    raise SystemExit(main())
