#!/usr/bin/env python3
"""把 agent_events.jsonl 中每帧模型输出的 route_ego 连成路线，生成 MP4。

画面只含三样东西：
  1. prediction.route_ego 的 20 个点连成的蓝色折线（投影到世界坐标）
  2. 当前 ego 位置点
  3. 帧号 / 仿真时间文字

无原始坐标的帧（route_ego 是 {shape,min,max,mean} 摘要 dict、None 或长度异常）
直接跳过并统计，绝不猜测或补点。

route_ego 点按 ego 坐标 [forward, left] 解释，世界变换：
  x_w = x + cos(yaw) * f - sin(yaw) * l
  y_w = y + sin(yaw) * f + cos(yaw) * l

用法:
  python model_route_video.py input.jsonl output.mp4 [options]

依赖: numpy, matplotlib, ffmpeg (libx264)
"""

import argparse
import json
import os
import subprocess
import sys
from collections import Counter

import numpy as np

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def project_to_world(route, ego):
    """把 route_ego 的逐点坐标投影到世界坐标。

    接受 list/tuple 形式的 20 个 [forward, left] 点；也兼容 40 个浮点数
    （展开为 20 对）以及 {'forward','left'} / {'f','l'} 形式的点。
    返回 (20, 2) 数组；无法解析时返回 None，绝不编造坐标。
    """
    if not isinstance(route, (list, tuple)):
        return None
    pts = list(route)
    if len(pts) == 40 and all(isinstance(v, (int, float)) for v in pts):
        pts = [pts[i:i + 2] for i in range(0, 40, 2)]

    out = []
    for p in pts:
        if isinstance(p, dict):
            if "forward" in p and "left" in p:
                f, l = p["forward"], p["left"]
            elif "f" in p and "l" in p:
                f, l = p["f"], p["l"]
            else:
                return None
        elif isinstance(p, (list, tuple)) and len(p) >= 2:
            f, l = p[0], p[1]
        else:
            return None
        try:
            out.append((float(f), float(l)))
        except (TypeError, ValueError):
            return None

    arr = np.asarray(out, dtype=np.float64)
    if arr.ndim != 2 or arr.shape[1] != 2:
        return None
    try:
        x, y = float(ego["x"]), float(ego["y"])
        yaw = float(ego.get("yaw", 0.0))
    except (KeyError, TypeError, ValueError):
        return None
    c, s = np.cos(yaw), np.sin(yaw)
    world = np.empty_like(arr)
    world[:, 0] = x + c * arr[:, 0] - s * arr[:, 1]
    world[:, 1] = y + s * arr[:, 0] + c * arr[:, 1]
    return world


def load_frames(path, expected_points):
    """读取 step 事件，返回 (可用帧列表, 各类跳过原因计数)。"""
    usable = []
    skipped = Counter()
    total_steps = 0
    with open(path, "r", encoding="utf-8") as fh:
        for lineno, line in enumerate(fh, 1):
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
            if world is None or len(world) != expected_points:
                skipped["route_ego_bad_shape_or_values"] += 1
                continue
            usable.append({
                "frame_id": obj.get("frame_id", len(usable)),
                "time": obj.get("simulation_time"),
                "ego": (float(ego["x"]), float(ego["y"])),
                "route": world,
            })
    return usable, skipped, total_steps


def fixed_limits(frames, margin, width, height):
    """由所有可用帧算出固定坐标范围；等比例，不随帧跳动。"""
    pts = [f["route"] for f in frames]
    pts += [np.asarray([f["ego"]]) for f in frames]
    allp = np.vstack(pts)
    lo = allp.min(axis=0)
    hi = allp.max(axis=0)
    span = hi - lo
    pad = np.maximum(span * margin, 2.0)
    lo -= pad
    hi += pad
    span = hi - lo
    center = (lo + hi) / 2.0
    # 让坐标框比例接近画面比例，避免 axis equal 后留大片空白
    target = 0.92 * width / height
    if span[0] / span[1] < target:
        span[0] = span[1] * target
    else:
        span[1] = span[0] / target
    return (center[0] - span[0] / 2, center[0] + span[0] / 2,
            center[1] - span[1] / 2, center[1] + span[1] / 2)


def write_video(frames, out_path, limits, fps, stride, width, height, crf, title):
    xmin, xmax, ymin, ymax = limits
    fig, ax = plt.subplots(figsize=(width / 100.0, height / 100.0), dpi=100)
    fig.subplots_adjust(left=0.02, right=0.98, bottom=0.03, top=0.90)
    ax.set_xlim(xmin, xmax)
    ax.set_ylim(ymin, ymax)
    ax.set_aspect("equal", adjustable="box")
    ax.axis("off")
    line, = ax.plot([], [], "-", color="#1f77b4", lw=2.2, zorder=2)
    dot, = ax.plot([], [], "o", color="#222222", ms=6, zorder=3)

    cmd = [
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{width}x{height}", "-r", str(fps), "-i", "-", "-an",
        "-c:v", "libx264", "-preset", "medium", "-crf", str(crf),
        "-pix_fmt", "yuv420p", "-movflags", "+faststart", out_path,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    written = 0
    try:
        for f in frames[::stride]:
            r = f["route"]
            line.set_data(r[:, 0], r[:, 1])
            dot.set_data([f["ego"][0]], [f["ego"][1]])
            t = f["time"]
            time_txt = f"{float(t):.2f}s" if isinstance(t, (int, float)) else "n/a"
            label = f"{title or os.path.basename(out_path)}  frame {f['frame_id']}  t={time_txt}"
            ax.set_title(label, fontsize=14, pad=8)
            fig.canvas.draw()
            rgb = np.asarray(fig.canvas.buffer_rgba())[:, :, :3]
            proc.stdin.write(rgb.tobytes())
            written += 1
    finally:
        if proc.stdin:
            proc.stdin.close()
    stderr = proc.stderr.read().decode("utf-8", "replace")
    rc = proc.wait()
    plt.close(fig)
    if rc != 0:
        raise RuntimeError(f"ffmpeg failed ({rc}): {stderr.strip()}")
    return written


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input", help="agent_events.jsonl")
    ap.add_argument("output", help="output .mp4")
    ap.add_argument("--fps", type=int, default=12, help="output fps (default 12)")
    ap.add_argument("--stride", type=int, default=1,
                    help="use every Nth valid frame (default 1)")
    ap.add_argument("--width", type=int, default=1280)
    ap.add_argument("--height", type=int, default=720)
    ap.add_argument("--crf", type=int, default=23)
    ap.add_argument("--points", type=int, default=20,
                    help="expected route_ego point count (default 20)")
    ap.add_argument("--margin", type=float, default=0.10,
                    help="extra margin as fraction of data span (default 0.10)")
    ap.add_argument("--title", default=None, help="optional video title prefix")
    args = ap.parse_args(argv)

    if args.stride < 1 or args.fps < 1 or args.points < 2:
        ap.error("--stride/--fps must be >=1 and --points >=2")

    frames, skipped, total = load_frames(args.input, args.points)
    n_out = len(frames[::args.stride])
    print(f"scanned steps: {total}")
    print(f"usable route_ego frames: {len(frames)}")
    for k, v in sorted(skipped.items()):
        print(f"skipped [{k}]: {v}")
    print(f"output frames (stride {args.stride}): {n_out}")
    if not n_out:
        print("no frame with raw route_ego coordinates -> no video written "
              "(summary-only data cannot be visualised without inventing points)")
        return 2

    out_dir = os.path.dirname(os.path.abspath(args.output))
    os.makedirs(out_dir, exist_ok=True)
    limits = fixed_limits(frames, args.margin, args.width, args.height)
    written = write_video(frames, args.output, limits, args.fps, args.stride,
                          args.width, args.height, args.crf, args.title)
    size_mb = os.path.getsize(args.output) / 1024 / 1024
    print(f"wrote: {args.output}  frames={written}  duration={written / args.fps:.2f}s "
          f"size={size_mb:.2f}MB  limits={tuple(round(v, 1) for v in limits)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
