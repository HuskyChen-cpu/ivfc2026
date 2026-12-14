#!/usr/bin/env python3
"""用模型闭环日志生成带注释的路径规划视频（不使用任何 expert 字段）。

画面规范：
  - Ego：黑色填充矩形，4.5m × 1.9m，按 ego.yaw 朝向。
  - 未来路径：prediction.route_ego 20 点投影世界坐标后，每点画开放矩形
    1.6m × 1.0m，切线方向由相邻点决定，灰色，近→远 alpha 0.9→0.08、lw 1.6→0.5。
  - 目标点：prediction.target_point（蓝色实心圆 + 短垂线）、
    next_target_point（浅蓝空心圆）投影后醒目显示；缺失则不画。
  - 已走路径：起始帧到当前帧的 ego 位置绿色折线（lw≈2）。
  - 雷达障碍：safety_layer.enabled 且 obstacle_points>0 且 obstacle_distance 可用时，
    沿 ego 前向按距离画橙色矩形（dynamic/vehicle 4.5×1.9m，static/未知 1.5×1.5m）；
    details 中若有显式 x/y 则直接用。否则不画，角落写 obstacle 为 null。
    绝不把 sensors.radar_* 的 shape/points 元数据当障碍。
  - 固定世界坐标范围（全部 ego + route + target + 障碍位置并集 + margin），equal aspect。

用法:
  python model_path_annotated_video.py <agent_events.jsonl> <out.mp4> \
      [--case S5-0010] [--stride 2] [--fps 12]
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
from matplotlib.patches import Polygon


def world_from_ego(ego, f, l):
    x, y = float(ego["x"]), float(ego["y"])
    yaw = float(ego.get("yaw", 0.0))
    c, s = math.cos(yaw), math.sin(yaw)
    return x + c * f - s * l, y + s * f + c * l


def route_to_world(route, ego):
    """20 点 [forward,left] -> 世界坐标；非 list/长度异常返回 None。"""
    if not isinstance(route, (list, tuple)) or len(route) != 20:
        return None
    out = []
    for p in route:
        if not isinstance(p, (list, tuple)) or len(p) < 2:
            return None
        try:
            out.append((float(p[0]), float(p[1])))
        except (TypeError, ValueError):
            return None
    arr = np.asarray(out, dtype=float)
    x, y = float(ego["x"]), float(ego["y"])
    yaw = float(ego.get("yaw", 0.0))
    c, s = math.cos(yaw), math.sin(yaw)
    w = np.empty_like(arr)
    w[:, 0] = x + c * arr[:, 0] - s * arr[:, 1]
    w[:, 1] = y + s * arr[:, 0] + c * arr[:, 1]
    return w


def pair_to_world(value, ego):
    if not isinstance(value, (list, tuple)) or len(value) < 2:
        return None
    try:
        return world_from_ego(ego, float(value[0]), float(value[1]))
    except (TypeError, ValueError):
        return None


def obstacle_info(obj):
    """只读 telemetry.safety_layer 的真实障碍字段。"""
    tel = obj.get("telemetry") or {}
    sl = tel.get("safety_layer") or {}
    if not isinstance(sl, dict):
        return {"has": False, "n": 0, "text": "radar obstacle: null (safety_layer missing)"}
    try:
        n = int(sl.get("obstacle_points", 0) or 0)
    except (TypeError, ValueError):
        n = 0
    enabled = bool(sl.get("enabled", False))
    dist = sl.get("obstacle_distance")
    kind = sl.get("obstacle_kind")
    ttc = sl.get("ttc")
    details = sl.get("details")

    if not enabled or n <= 0 or dist is None:
        return {"has": False, "n": n,
                "text": f"radar obstacle: null (obstacle_points={n})"}
    try:
        dist = float(dist)
    except (TypeError, ValueError):
        return {"has": False, "n": n,
                "text": f"radar obstacle: null (invalid distance, obstacle_points={n})"}
    kind_s = str(kind) if kind is not None else "null"
    ttc_s = f"{float(ttc):.1f}s" if isinstance(ttc, (int, float)) else "null"

    # details 通常只是文字说明；只有显式坐标时才直接使用，不推测横向位置
    pos = None
    if isinstance(details, dict):
        if all(k in details for k in ("x", "y")):
            try:
                pos = (float(details["x"]), float(details["y"]))
            except (TypeError, ValueError):
                pos = None
    elif isinstance(details, (list, tuple)):
        for d in details:
            if isinstance(d, dict) and all(k in d for k in ("x", "y")):
                try:
                    pos = (float(d["x"]), float(d["y"]))
                    break
                except (TypeError, ValueError):
                    pass
    if pos is None:
        pos = "forward"  # 沿 ego 前向按 obstacle_distance 放置（无方位角时的唯一可复现约定）
    return {"has": True, "n": n, "dist": dist, "kind": kind_s, "ttc": ttc_s,
            "pos": pos,
            "text": f"radar obstacle: {n} ({kind_s}, d={dist:.2f}m, ttc={ttc_s})"}


def lidar_to_world(value, ego):
    """telemetry.lidar_ego_sample 的 [forward,left,z] -> 世界 XY + 原始 z。"""
    if not isinstance(value, (list, tuple)) or not value:
        return None
    pts = []
    for p in value:
        if isinstance(p, (list, tuple)) and len(p) >= 3:
            try:
                pts.append((float(p[0]), float(p[1]), float(p[2])))
            except (TypeError, ValueError):
                continue
    if not pts:
        return None
    a = np.asarray(pts, dtype=float)
    x, y = float(ego["x"]), float(ego["y"])
    yaw = float(ego.get("yaw", 0.0))
    c, s = math.cos(yaw), math.sin(yaw)
    wx = x + c * a[:, 0] - s * a[:, 1]
    wy = y + s * a[:, 0] + c * a[:, 1]
    return np.column_stack([wx, wy, a[:, 2]])


def load_steps(path):
    rows = []
    stats = {"total_steps": 0, "usable": 0, "route_none": 0, "route_bad": 0,
             "obstacle_frames": 0, "target_frames": 0, "next_target_frames": 0,
             "target_missing": 0, "lidar_frames": 0, "lidar_points": 0,
             "lidar_missing_frames": 0}
    for line in open(path, "r", encoding="utf-8"):
        line = line.strip()
        if not line:
            continue
        try:
            o = json.loads(line)
        except json.JSONDecodeError:
            continue
        if o.get("type") != "step":
            continue
        stats["total_steps"] += 1
        ego = o.get("ego") or {}
        if not all(k in ego for k in ("x", "y", "yaw")):
            continue
        pred = o.get("prediction") or {}
        route = pred.get("route_ego") if isinstance(pred, dict) else None
        if route is None:
            stats["route_none"] += 1
            continue
        world = route_to_world(route, ego)
        if world is None:
            stats["route_bad"] += 1
            continue

        tp = pair_to_world(pred.get("target_point"), ego) if isinstance(pred, dict) else None
        ntp = pair_to_world(pred.get("next_target_point"), ego) if isinstance(pred, dict) else None
        if tp is None:
            stats["target_missing"] += 1
        else:
            stats["target_frames"] += 1
        if ntp is not None:
            stats["next_target_frames"] += 1
        obs = obstacle_info(o)
        if obs["has"]:
            stats["obstacle_frames"] += 1

        tel = o.get("telemetry") or {}
        lidar = lidar_to_world(tel.get("lidar_ego_sample"), ego)
        if lidar is None:
            stats["lidar_missing_frames"] += 1
        else:
            stats["lidar_frames"] += 1
            stats["lidar_points"] += len(lidar)

        ctrl = o.get("control") or {}
        try:
            steer = float(ctrl.get("steer", 0.0))
        except (TypeError, ValueError):
            steer = 0.0
        rows.append({
            "frame": o.get("frame_id", len(rows)),
            "t": float(o.get("simulation_time", len(rows))),
            "ego": (float(ego["x"]), float(ego["y"])),
            "yaw": float(ego["yaw"]),
            "speed": float(ego.get("speed", 0.0) or 0.0),
            "steer": steer,
            "route": world,
            "tp": tp,
            "ntp": ntp,
            "obs": obs,
            "lidar": lidar,
        })
        stats["usable"] += 1
    return rows, stats


def obstacle_world(row):
    obs = row["obs"]
    if not obs["has"]:
        return None
    if isinstance(obs["pos"], tuple):
        return np.array(obs["pos"], dtype=float)
    d = obs["dist"]
    return np.array([row["ego"][0] + math.cos(row["yaw"]) * d,
                     row["ego"][1] + math.sin(row["yaw"]) * d])


def obstacle_size(obs):
    kind = str(obs.get("kind", "")).lower()
    if kind in ("vehicle", "dynamic", "car", "truck"):
        return 4.5, 1.9
    return 1.5, 1.5


def oriented_rect(cx, cy, yaw, length, width):
    c, s = math.cos(yaw), math.sin(yaw)
    fx, fy = c, s          # forward
    lx, ly = -s, c         # left
    corners = [(length / 2, width / 2), (length / 2, -width / 2),
               (-length / 2, -width / 2), (-length / 2, width / 2)]
    pts = [(cx + f * fx + l * lx, cy + f * fy + l * ly) for f, l in corners]
    return np.asarray(pts + [pts[0]])


def tangent_yaws(ego_xy, ego_yaw, route):
    out = []
    for i, p in enumerate(route):
        prev = np.asarray(ego_xy) if i == 0 else route[i - 1]
        nxt = route[i + 1] if i < len(route) - 1 else np.asarray(p)
        d = nxt - prev
        if np.linalg.norm(d) < 1e-9:
            d = np.array([math.cos(ego_yaw), math.sin(ego_yaw)])
        out.append(math.atan2(d[1], d[0]))
    return out


def fixed_limits(rows, width, height, margin=0.08):
    parts = [np.array([r["ego"] for r in rows])]
    parts += [r["route"] for r in rows]
    for r in rows:
        if r["tp"] is not None:
            parts.append(np.array([r["tp"]]))
        if r["ntp"] is not None:
            parts.append(np.array([r["ntp"]]))
        op = obstacle_world(r)
        if op is not None:
            parts.append(op.reshape(1, 2))
    allp = np.vstack(parts)
    lo, hi = allp.min(axis=0), allp.max(axis=0)
    pad = np.maximum((hi - lo) * margin, 3.0)
    lo, hi = lo - pad, hi + pad
    span = hi - lo
    center = (lo + hi) / 2
    ratio = 0.94 * width / height
    if span[0] / span[1] < ratio:
        span[0] = span[1] * ratio
    else:
        span[1] = span[0] / ratio
    return (center[0] - span[0] / 2, center[0] + span[0] / 2,
            center[1] - span[1] / 2, center[1] + span[1] / 2)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input")
    ap.add_argument("output")
    ap.add_argument("--case", default="S1-0011", help="case label shown in the title")
    ap.add_argument("--fps", type=int, default=12)
    ap.add_argument("--stride", type=int, default=2)
    ap.add_argument("--crf", type=int, default=23)
    ap.add_argument("--width", type=int, default=1280)
    ap.add_argument("--height", type=int, default=720)
    args = ap.parse_args(argv)
    if args.stride < 1:
        ap.error("--stride must be >= 1")

    rows, stats = load_steps(args.input)
    print("stats:", stats)
    if not rows:
        print("no frame with raw route_ego list -> no video written")
        return 2

    shown = rows[::args.stride]
    width, height = args.width, args.height
    lim = fixed_limits(rows, width, height)
    fig, ax = plt.subplots(figsize=(width / 100.0, height / 100.0), dpi=100)
    fig.subplots_adjust(left=0.02, right=0.98, bottom=0.14, top=0.88)
    ax.set_xlim(*lim[:2])
    ax.set_ylim(*lim[2:])
    ax.set_aspect("equal", adjustable="box")
    ax.axis("off")

    lidar_rows = [r["lidar"] for r in rows if r["lidar"] is not None]
    if lidar_rows:
        zvals = np.concatenate([a[:, 2] for a in lidar_rows])
        zlo, zhi = float(np.percentile(zvals, 1)), float(np.percentile(zvals, 99))
    else:
        zlo, zhi = 0.0, 1.0
    lidar_scatter = ax.scatter([], [], s=2.2, c=[], cmap="coolwarm",
                               vmin=zlo, vmax=zhi, alpha=0.35, zorder=1)

    past_line, = ax.plot([], [], "-", color="#009933", lw=2.0, zorder=2)
    route_lines = []
    for i in range(20):
        alpha = 0.9 - (0.9 - 0.08) * i / 19.0
        lw = 1.6 - (1.6 - 0.5) * i / 19.0
        ln, = ax.plot([], [], "-", color="#808080", alpha=alpha, lw=lw, zorder=3)
        route_lines.append(ln)

    target_dot, = ax.plot([], [], "o", color="#1f77b4", ms=7, zorder=6)
    target_bar, = ax.plot([], [], "-", color="#1f77b4", lw=1.6, zorder=6)
    next_dot, = ax.plot([], [], "o", mfc="none", mec="#8ecae6", mew=1.6, ms=9, zorder=6)

    ego_patch = Polygon(oriented_rect(0, 0, 0, 4.5, 1.9), closed=True,
                        facecolor="black", edgecolor="black", zorder=7)
    ax.add_patch(ego_patch)
    obs_patch = Polygon(oriented_rect(0, 0, 0, 1.5, 1.5), closed=True,
                        facecolor="#fdae6b", edgecolor="#e6550d", lw=2, alpha=0.55,
                        zorder=5)
    ax.add_patch(obs_patch)
    obs_patch.set_visible(False)

    obs_text = ax.text(0.01, 0.02, "", transform=ax.transAxes, fontsize=10,
                       color="#333333", va="bottom",
                       bbox=dict(facecolor="white", edgecolor="#cccccc", alpha=0.85, pad=3),
                       zorder=10)
    fig.text(0.5, 0.075,
             "LiDAR: colored by z (blue=low / red=high) — raw ego-frame points, no class labels; clipped to fixed view",
             ha="center", fontsize=8.3, color="#333333")
    fig.text(0.5, 0.048,
             "black rect: ego | gray open rects: predicted route (near→far fades) | green: driven path",
             ha="center", fontsize=8.3, color="#333333")
    fig.text(0.5, 0.021,
             "blue dot + bar: target_point (~10m) | light-blue hollow: next_target_point (~20m) | "
             "orange rect: fused LiDAR+mmWave obstacle (forward-projected by distance; no bearing in data)",
             ha="center", fontsize=8.3, color="#333333")

    def update(k):
        r = shown[k]
        past = np.array([q["ego"] for q in rows if q["t"] <= r["t"]])
        if len(past) == 0:
            past = np.array([r["ego"]])
        past_line.set_data(past[:, 0], past[:, 1])
        if r["lidar"] is not None:
            L = r["lidar"]
            lidar_scatter.set_offsets(np.column_stack([L[:, 0], L[:, 1]]))
            lidar_scatter.set_array(L[:, 2])
        else:
            lidar_scatter.set_offsets(np.empty((0, 2)))
            lidar_scatter.set_array(np.empty(0))
        route = r["route"]
        yaws = tangent_yaws(r["ego"], r["yaw"], route)
        for i, ln in enumerate(route_lines):
            poly = oriented_rect(route[i, 0], route[i, 1], yaws[i], 1.6, 1.0)
            ln.set_data(poly[:, 0], poly[:, 1])

        if r["tp"] is not None:
            tx, ty = r["tp"]
            target_dot.set_data([tx], [ty])
            dx, dy = -math.sin(r["yaw"]), math.cos(r["yaw"])
            target_bar.set_data([tx - 0.9 * dx, tx + 0.9 * dx],
                                [ty - 0.9 * dy, ty + 0.9 * dy])
        else:
            target_dot.set_data([], [])
            target_bar.set_data([], [])
        if r["ntp"] is not None:
            nx, ny = r["ntp"]
            next_dot.set_data([nx], [ny])
        else:
            next_dot.set_data([], [])

        ego_patch.set_xy(oriented_rect(r["ego"][0], r["ego"][1], r["yaw"], 4.5, 1.9))
        op = obstacle_world(r)
        if op is not None:
            L, W = obstacle_size(r["obs"])
            obs_patch.set_xy(oriented_rect(op[0], op[1], r["yaw"], L, W))
            obs_patch.set_visible(True)
        else:
            obs_patch.set_visible(False)
        obs_text.set_text(r["obs"]["text"])
        lidar_n = len(r["lidar"]) if r["lidar"] is not None else None
        ax.set_title(f"model test (not expert) | {args.case} | frame {r['frame']} | "
                     f"t={r['t']:.2f}s | speed={r['speed']:.2f} m/s | "
                     f"obstacle_points={r['obs']['n']} | lidar_points={lidar_n}",
                     fontsize=12.5, pad=10)

    out_dir = os.path.dirname(os.path.abspath(args.output))
    os.makedirs(out_dir, exist_ok=True)
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
           "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{width}x{height}", "-r", str(args.fps), "-i", "-", "-an",
           "-c:v", "libx264", "-preset", "medium", "-crf", str(args.crf),
           "-pix_fmt", "yuv420p", "-movflags", "+faststart", args.output]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        for k in range(len(shown)):
            update(k)
            fig.canvas.draw()
            rgb = np.asarray(fig.canvas.buffer_rgba())[:, :, :3]
            assert rgb.shape[:2] == (height, width)
            proc.stdin.write(rgb.tobytes())
    finally:
        if proc.stdin:
            proc.stdin.close()
    err = proc.stderr.read().decode("utf-8", "replace")
    rc = proc.wait()
    plt.close(fig)
    if rc:
        raise RuntimeError(f"ffmpeg failed ({rc}): {err.strip()}")
    print(f"wrote {args.output}: frames={len(shown)} stride={args.stride} "
          f"duration={len(shown) / args.fps:.2f}s "
          f"size={os.path.getsize(args.output) / 1048576:.2f}MB limits={tuple(round(v,1) for v in lim)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
