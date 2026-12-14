# -*- coding: utf-8 -*-
"""把 PDM-Lite 避障采集的前向相机帧与对应帧遥测合成单图，并编码视频。

输入：
  --events   agent_events.jsonl（含 type=step 的 ego/control/telemetry）
  --frames   前向相机落盘目录（frame_000010.jpg ...）
  --out      合成 PNG 输出目录
  --video    输出 mp4（默认 12 fps）
  --stride   每隔 N 个 agent step 取一帧（默认 10）

对时：预览相机每 10 帧落盘一张，agent 每 step 一条事件；按采样序号近似对齐，
不伪造任何指标。缺失值写 null 并在图上标注。
"""
from __future__ import annotations

import argparse
import json
import math
import os
from pathlib import Path

import cv2
import numpy as np


def load_steps(path: Path):
    rows = []
    with path.open(errors="replace") as f:
        for line in f:
            try:
                d = json.loads(line)
            except Exception:
                continue
            if d.get("type") == "step":
                rows.append(d)
    return rows


def fmt(v, digits=2):
    if v is None or (isinstance(v, float) and not math.isfinite(v)):
        return "null"
    return ("%." + str(digits) + "f") % v


def draw_panel(step, width: int, height: int) -> np.ndarray:
    panel = np.full((height, width, 3), 22, dtype=np.uint8)
    ego = step.get("ego") or {}
    ctrl = step.get("control") or {}
    tele = step.get("telemetry") or {}
    pred = step.get("prediction") or {}

    def line(text, y, color=(210, 210, 210), scale=0.62):
        cv2.putText(panel, str(text), (12, y), cv2.FONT_HERSHEY_SIMPLEX,
                    scale, color, 1, cv2.LINE_AA)

    line("PDM-Lite S5 avoidance | t=%.2f" % step.get("simulation_time", -1), 26, (255, 220, 120), 0.7)
    line("source       : %s" % tele.get("source", "null"), 52)
    line("speed        : %s m/s" % fmt(ego.get("speed")), 74)
    line("route_s      : %s m" % fmt(ego.get("route_s")), 96)
    line("throttle     : %s" % fmt(ctrl.get("throttle")), 118)
    line("brake        : %s" % fmt(ctrl.get("brake")), 140)
    line("steer        : %s" % fmt(ctrl.get("steer"), 3), 162)
    line("target_speed : %s" % fmt(tele.get("target_speed")), 184)
    line("prediction   : %s frame=%s" % (pred.get("source", "null"), pred.get("frame_idx", "null")), 206)
    safety = tele.get("safety_layer") or {}
    line("safety       : applied=%s reason=%s" % (
        safety.get("applied", False), ",".join(safety.get("reasons", [])) or "none"), 228)
    line("ego x,y,yaw  : %s %s %s" % (fmt(ego.get("x")), fmt(ego.get("y")), fmt(ego.get("yaw"), 3)), 250)

    # 简单的控制条形图，帮助视频里直观看出避障时的油门/刹车/转向。
    def bar(label, value, y, color):
        v = 0.0 if value is None else max(0.0, min(1.0, abs(float(value))))
        cv2.rectangle(panel, (12, y), (width - 12, y + 14), (55, 55, 55), -1)
        cv2.rectangle(panel, (12, y), (12 + int((width - 24) * v), y + 14), color, -1)
        cv2.putText(panel, label, (16, y + 12), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1, cv2.LINE_AA)

    bar("throttle", ctrl.get("throttle"), 274, (60, 170, 60))
    bar("brake", ctrl.get("brake"), 296, (60, 60, 190))
    bar("|steer|", ctrl.get("steer"), 318, (190, 150, 60))
    return panel


def composite(front: np.ndarray, step: dict, out_w: int = 1280) -> np.ndarray:
    front_h, front_w = front.shape[:2]
    new_w = out_w
    new_h = int(front_h * new_w / front_w)
    front = cv2.resize(front, (new_w, new_h), interpolation=cv2.INTER_AREA)
    panel = draw_panel(step, new_w, 350)
    out = np.vstack([front, panel])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--events", required=True)
    ap.add_argument("--frames", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--video", default="")
    ap.add_argument("--stride", type=int, default=10)
    ap.add_argument("--fps", type=int, default=12)
    args = ap.parse_args()

    steps = load_steps(Path(args.events))
    frames = sorted(Path(args.frames).glob("frame_*.jpg"))
    if not steps:
        raise SystemExit("no step events")
    if not frames:
        raise SystemExit("no front camera frames")

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    sample = steps[:: max(1, args.stride)]
    # 预览每 10 帧落盘一张；按采样序号近似取对应帧，越界则取最后一张。
    n = min(len(sample), len(frames))
    for i in range(n):
        img = cv2.imread(str(frames[i]))
        if img is None:
            continue
        merged = composite(img, sample[i])
        cv2.imwrite(str(out_dir / ("%06d.jpg" % i)), merged,
                    [int(cv2.IMWRITE_JPEG_QUALITY), 85])

    print("composed %d images into %s" % (n, out_dir))
    if args.video:
        first = out_dir / "000000.jpg"
        if not first.exists():
            raise SystemExit("no composed images")
        h, w = cv2.imread(str(first)).shape[:2]
        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        writer = cv2.VideoWriter(args.video, fourcc, args.fps, (w, h))
        for p in sorted(out_dir.glob("*.jpg")):
            writer.write(cv2.imread(str(p)))
        writer.release()
        print("video %s" % args.video)


if __name__ == "__main__":
    main()
