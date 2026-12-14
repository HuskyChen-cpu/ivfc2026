#!/usr/bin/env python3
"""按 manifest 生成专家逐帧 planning 视频 + 场景 pass/non-pass 左右对比视频。

画面元素：专家当前帧 6 点 traj（红）、10m/20m target（蓝）、
专家已走轨迹（浅灰）、当前 ego（红大点）；若 agent_events 可用则叠加
agent 已走轨迹（深灰），若 prediction.route_ego 为原始 list 则再叠加紫色模型路线。
summary dict / None 不绘制、不编造，只在统计中标出。

用法:
  python scene_compare_videos.py manifest.json output_dir [--fps 12]
"""

import argparse
import json
import math
import os
import subprocess
import sys

import numpy as np

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model_route_video import project_to_world  # noqa: E402


def world_xy(x, y, yaw, f, l):
    c, s = math.cos(yaw), math.sin(yaw)
    return float(x + c * f - s * l), float(y + s * f + c * l)


def load_expert(path):
    rows = []
    for line in open(path, "r", encoding="utf-8"):
        line = line.strip()
        if not line:
            continue
        try:
            o = json.loads(line)
        except json.JSONDecodeError:
            continue
        ego = o.get("ego") or {}
        if not all(k in ego for k in ("x", "y")):
            continue
        x, y = float(ego["x"]), float(ego["y"])
        yaw = float(ego.get("yaw", 0.0))
        traj = []
        for p in (o.get("traj") or []):
            if isinstance(p, (list, tuple)) and len(p) >= 2:
                try:
                    traj.append(world_xy(x, y, yaw, float(p[0]), float(p[1])))
                except (TypeError, ValueError):
                    pass
        if len(traj) != 6:
            continue  # 不补点、不伪造
        def target(key):
            v = o.get(key)
            if isinstance(v, (list, tuple)) and len(v) >= 2:
                try:
                    return world_xy(x, y, yaw, float(v[0]), float(v[1]))
                except (TypeError, ValueError):
                    return None
            return None
        ctrl = o.get("control") or {}
        try:
            steer = float(ctrl.get("steer", 0.0))
        except (TypeError, ValueError):
            steer = 0.0
        rows.append({
            "frame": o.get("frame_id", len(rows)),
            "t": float(o.get("simulation_time", len(rows))),
            "ego": (x, y),
            "traj": np.asarray(traj),
            "tp": target("target_point"),
            "ntp": target("next_target_point"),
            "speed": float(ego.get("speed", 0.0) or 0.0),
            "steer": steer,
        })
    return rows


def load_agent(path):
    steps, raw, summary, missing = [], 0, 0, 0
    if not path:
        return steps, {"raw": 0, "summary": 0, "missing": 0, "steps": 0}
    for line in open(path, "r", encoding="utf-8"):
        line = line.strip()
        if not line:
            continue
        try:
            o = json.loads(line)
        except json.JSONDecodeError:
            continue
        if o.get("type") not in (None, "step"):
            continue
        ego = o.get("ego") or {}
        if not all(k in ego for k in ("x", "y")):
            continue
        route = None
        pred = o.get("prediction")
        if isinstance(pred, dict):
            v = pred.get("route_ego")
            if isinstance(v, dict):
                summary += 1
            elif v is None:
                missing += 1
            else:
                w = project_to_world(v, ego)
                if w is not None and len(w) == 20:
                    route = w
                    raw += 1
                else:
                    summary += 1
        else:
            missing += 1
        try:
            t = float(o.get("simulation_time", len(steps)))
        except (TypeError, ValueError):
            t = float(len(steps))
        steps.append({"t": t, "xy": (float(ego["x"]), float(ego["y"])), "route": route})
    times = np.array([s["t"] for s in steps])
    return steps, {"raw": raw, "summary": summary, "missing": missing, "steps": len(steps), "times": times}


def choose_frames(n, max_frames):
    stride = max(1, int(math.ceil(n / float(max_frames))))
    idx = list(range(0, n, stride))[:max_frames]
    return idx, stride


def limits_for(expert_rows, agent_steps, agent_meta, ratio, margin=0.10):
    arrays = []
    if expert_rows:
        arrays.append(np.array([[r["ego"][0], r["ego"][1]] for r in expert_rows] +
                               [p for r in expert_rows for p in r["traj"]] +
                               [r["tp"] for r in expert_rows if r["tp"]] +
                               [r["ntp"] for r in expert_rows if r["ntp"]], dtype=float))
    if agent_steps:
        arrays.append(np.array([s["xy"] for s in agent_steps], dtype=float))
        routes = [s["route"] for s in agent_steps if s["route"] is not None]
        if routes:
            arrays.append(np.vstack(routes))
    if not arrays:
        return (-10.0, 10.0, -10.0, 10.0)
    allp = np.vstack(arrays)
    lo, hi = allp.min(axis=0), allp.max(axis=0)
    pad = np.maximum((hi - lo) * margin, 2.0)
    lo, hi = lo - pad, hi + pad
    span = hi - lo
    center = (lo + hi) / 2.0
    if span[0] / span[1] < ratio:
        span[0] = span[1] * ratio
    else:
        span[1] = span[0] / ratio
    return (center[0] - span[0] / 2, center[0] + span[0] / 2,
            center[1] - span[1] / 2, center[1] + span[1] / 2)


class Panel:
    def __init__(self, ax, limits, case, agent_steps, agent_meta):
        self.ax = ax
        self.case = case
        self.agent_steps = agent_steps
        self.agent_meta = agent_meta
        ax.set_xlim(*limits[:2])
        ax.set_ylim(*limits[2:])
        ax.set_aspect("equal", adjustable="box")
        ax.axis("off")
        self.l_exp, = ax.plot([], [], "-", color="#bcbcbc", lw=1.3, zorder=1)
        self.l_traj, = ax.plot([], [], "-o", color="#d62728", ms=3.5, lw=2.0, zorder=4)
        self.l_tp, = ax.plot([], [], "o", color="#1f77b4", ms=6, zorder=5)
        self.l_ntp, = ax.plot([], [], "s", mfc="none", mec="#1f77b4", mew=1.4, ms=7, zorder=5)
        self.l_ego, = ax.plot([], [], "o", color="#d62728", mec="white", mew=1.0, ms=8, zorder=6)
        self.l_agent = None
        self.l_model = None
        if agent_steps:
            self.l_agent, = ax.plot([], [], "-", color="#3b3b3b", lw=1.6, alpha=0.85, zorder=3)
            if agent_meta["raw"]:
                self.l_model, = ax.plot([], [], "-", color="#8e44ad", lw=1.7, zorder=3)

    def update(self, k):
        r = self.case["rows"][k]
        self.l_exp.set_data([p[0] for p in r["past"]], [p[1] for p in r["past"]])
        t = r["traj"]
        self.l_traj.set_data(t[:, 0], t[:, 1])
        if r["tp"]:
            self.l_tp.set_data([r["tp"][0]], [r["tp"][1]])
        else:
            self.l_tp.set_data([], [])
        if r["ntp"]:
            self.l_ntp.set_data([r["ntp"][0]], [r["ntp"][1]])
        else:
            self.l_ntp.set_data([], [])
        self.l_ego.set_data([r["ego"][0]], [r["ego"][1]])
        if self.l_agent:
            steps = self.agent_steps
            j = int(np.searchsorted(self.agent_meta["times"], r["t"], side="right")) - 1
            if j >= 0:
                xy = np.array([s["xy"] for s in steps[:j + 1]])
                self.l_agent.set_data(xy[:, 0], xy[:, 1])
                if self.l_model:
                    route = steps[j]["route"]
                    if route is not None:
                        self.l_model.set_data(route[:, 0], route[:, 1])
                    else:
                        self.l_model.set_data([], [])
            else:
                self.l_agent.set_data([], [])
                if self.l_model:
                    self.l_model.set_data([], [])


def make_case(case, scene, max_frames):
    rows = load_expert(case["expert"])
    agent_steps, meta = load_agent(case.get("agent"))
    idx, stride = choose_frames(len(rows), max_frames)
    sel = []
    for i in idx:
        d = dict(rows[i])
        d["past"] = [r["ego"] for r in rows[:i + 1]]
        sel.append(d)
    out = dict(case)
    out.update({"rows": sel, "agent_steps": agent_steps, "meta": meta, "stride": stride,
                "n_expert": len(rows), "scene": scene})
    return out


def add_past_for_indices(case, indices):
    """对比视频按公共帧号取帧时，重新计算已走轨迹。"""
    full = case["all_rows"]
    sel = []
    for i in indices:
        d = dict(full[i])
        d["past"] = [r["ego"] for r in full[:i + 1]]
        sel.append(d)
    case["rows"] = sel


def write_video(path, fig, n_frames, fps, crf, width, height, update_fn):
    """逐帧调用 update_fn(k) 后再写入 ffmpeg，保证画面随帧变化。"""
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
           "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{width}x{height}", "-r", str(fps), "-i", "-", "-an",
           "-c:v", "libx264", "-preset", "medium", "-crf", str(crf),
           "-pix_fmt", "yuv420p", "-movflags", "+faststart", path]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        for k in range(n_frames):
            update_fn(k)
            fig.canvas.draw()
            rgb = np.asarray(fig.canvas.buffer_rgba())[:, :, :3]
            assert rgb.shape[:2] == (height, width), (rgb.shape, width, height)
            proc.stdin.write(rgb.tobytes())
    finally:
        if proc.stdin:
            proc.stdin.close()
    err = proc.stderr.read().decode("utf-8", "replace")
    rc = proc.wait()
    if rc:
        raise RuntimeError(f"ffmpeg failed {rc}: {err.strip()}")


def legend_text():
    s = "red: expert 6-pt traj  |  blue: 10m / 20m target  |  light gray: expert past path  |  red dot: ego"
    s += "  |  dark gray: agent path (if available)  |  purple: model raw route (if available)"
    return s


def render_case_video(case, out_dir, fps, max_frames, crf):
    if not case["rows"]:
        return None
    width, height = 1280, 720
    limits = limits_for(case["all_rows"], case["agent_steps"], case["meta"], width / height * 0.90)
    fig, ax = plt.subplots(figsize=(width / 100, height / 100), dpi=100)
    fig.subplots_adjust(left=0.02, right=0.98, bottom=0.10, top=0.86)
    panel = Panel(ax, limits, case, case["agent_steps"], case["meta"])
    fig.suptitle(f"{case['case_id']}  [{case['status']}]  {case['scene']} / {case.get('town','')}  - expert planning", fontsize=14)
    fig.text(0.5, 0.035, legend_text(), ha="center", fontsize=8.5, color="#333333")
    note = "agent data missing" if not case["agent_steps"] else (
        "model raw coords missing (summary/None)" if not case["meta"]["raw"] else "model raw route shown")
    ax.text(0.01, 0.99, note, transform=ax.transAxes, va="top", fontsize=9, color="#555555")
    path = os.path.join(out_dir, "videos", f"{case['case_id']}_planning.mp4")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    n = len(case["rows"])

    def update(k):
        r = case["rows"][k]
        panel.update(k)
        ax.set_title(f"frame {r['frame']}  t={r['t']:.2f}s  v={r['speed']:.2f} m/s  steer={r['steer']:+.3f}  (1/{case['stride']} expert frames)",
                     fontsize=11, pad=8)

    write_video(path, fig, n, fps, crf, width, height, update)
    plt.close(fig)
    return {"path": path, "frames": n, "duration": n / float(fps),
            "size_mb": os.path.getsize(path) / 1024 / 1024,
            "expert_frames": case["n_expert"], "agent_steps": case["meta"]["steps"],
            "model_raw_frames": case["meta"]["raw"],
            "model_missing_frames": case["meta"]["summary"] + case["meta"]["missing"]}


def render_compare(scene, passed, failed, out_dir, fps, crf, max_frames):
    width, height = 1600, 720
    fig, axes = plt.subplots(1, 2, figsize=(width / 100, height / 100), dpi=100)
    fig.subplots_adjust(left=0.025, right=0.975, bottom=0.10, top=0.86, wspace=0.06)
    panels = [None, None]
    labels = ["PASSED", "FAILED / NON-PASSED"]
    cases = [passed, failed]
    for i, case in enumerate(cases):
        ax = axes[i]
        if case is None:
            ax.axis("off")
            ax.text(0.5, 0.5, f"{labels[i]} case missing\n(no usable row in results.tsv)",
                    ha="center", va="center", fontsize=14, color="#777777")
            continue
        limits = limits_for(case["all_rows"], case["agent_steps"], case["meta"], (width / 2) / height * 0.88)
        panels[i] = Panel(ax, limits, case, case["agent_steps"], case["meta"])
        ax.text(0.01, 0.99, "model raw coords missing" if not case["meta"]["raw"] else "model raw route shown",
                transform=ax.transAxes, va="top", fontsize=8, color="#555555")

    left_n = len(passed["rows"]) if passed else 0
    right_n = len(failed["rows"]) if failed else 0
    n = min(left_n, right_n) if (passed and failed) else max(left_n, right_n, 1)
    n = min(n, max_frames)
    if passed:
        ip = np.unique(np.linspace(0, left_n - 1, n).astype(int))
        add_past_for_indices(passed, ip)
    if failed:
        if passed:
            jf = np.unique(np.linspace(0, right_n - 1, n).astype(int))
        else:
            jf = np.unique(np.linspace(0, right_n - 1, n).astype(int))
        add_past_for_indices(failed, jf)
        n = len(jf)
    if passed and failed:
        n = min(len(passed["rows"]), len(failed["rows"]))

    fig.suptitle(f"{scene} - expert planning comparison", fontsize=15)
    fig.text(0.5, 0.035, legend_text(), ha="center", fontsize=8.5, color="#333333")
    path = os.path.join(out_dir, "videos", f"compare_{scene}.mp4")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    def update(k):
        for i, case in enumerate(cases):
            if case is None:
                continue
            kk = min(k, len(case["rows"]) - 1)
            r = case["rows"][kk]
            panels[i].update(kk)
            label = f"{labels[i]} {case['case_id']} ({case['status']})"
            axes[i].set_title(f"{label} | frame {r['frame']} | t={r['t']:.2f}s | v={r['speed']:.2f} | steer={r['steer']:+.3f}",
                              fontsize=10.5, pad=8)

    write_video(path, fig, n, fps, crf, width, height, update)
    plt.close(fig)
    return {"path": path, "frames": n, "duration": n / float(fps),
            "size_mb": os.path.getsize(path) / 1024 / 1024}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("manifest")
    ap.add_argument("output_dir")
    ap.add_argument("--fps", type=int, default=12)
    ap.add_argument("--max-frames", type=int, default=400)
    ap.add_argument("--crf", type=int, default=23)
    args = ap.parse_args(argv)

    manifest = json.load(open(args.manifest, encoding="utf-8"))
    os.makedirs(os.path.join(args.output_dir, "videos"), exist_ok=True)
    report = {"generated_at": None, "fps": args.fps, "cases": {}, "comparisons": {}, "missing": {}}
    import datetime
    report["generated_at"] = datetime.datetime.now().isoformat(timespec="seconds")
    prepared = {}
    for scene, sc in manifest["scenes"].items():
        entry = {}
        for side in ("passed", "failed"):
            c = sc.get(side)
            if not c:
                entry[side] = None
                continue
            case = make_case(c, scene, args.max_frames)
            case["all_rows"] = load_expert(c["expert"])
            if not case["all_rows"]:
                entry[side] = None
                report["missing"].setdefault(scene, []).append(f"{side}: expert file unusable")
                continue
            info = render_case_video(case, args.output_dir, args.fps, args.max_frames, args.crf)
            if info:
                report["cases"][c["case_id"]] = info
                print(f"CASE {scene} {side} {c['case_id']}: {info['frames']} frames, {info['size_mb']:.2f}MB", flush=True)
            entry[side] = case
        prepared[scene] = entry
        comp = render_compare(scene, entry["passed"], entry["failed"],
                              args.output_dir, args.fps, args.crf, args.max_frames)
        report["comparisons"][scene] = comp
        print(f"COMPARE {scene}: {comp['frames']} frames, {comp['size_mb']:.2f}MB", flush=True)

    rp = os.path.join(args.output_dir, "videos", "generation_report.json")
    with open(rp, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    print("report:", rp)


if __name__ == "__main__":
    main()
