#!/usr/bin/env python3
"""Compose front-camera review videos with telemetry overlay.

Input is a small JSON manifest so the same tool can handle:
  - full-rate camera dumps: evaluation/case/autopilot/cameras/front/*.jpg
  - SDK preview frames:    evaluation/case/front_frames/*.png

Manifest:
{
  "fps": 20,
  "cases": [
    {"case_id": "S7-0033", "dir": "/path/0001-S7-0033",
     "label": "S7 L3 BasicAgent expert"},
    ...
  ]
}

Outputs one mp4 per case and optionally a concatenated review video. Uses only
PIL + numpy + ffmpeg; no CARLA / model dependency.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 1280, 720
FPS_DEFAULT = 20
CRF = "23"
FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")


def font(size: int, bold: bool = False):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    try:
        return ImageFont.truetype(str(FONT_DIR / name), size)
    except Exception:
        return ImageFont.load_default()


F_TITLE = font(42, True)
F_CASE = font(28, True)
F_BODY = font(22)
F_SMALL = font(18)
F_CLOCK = font(24, True)


def find_eval_dir(case_dir: Path) -> Path:
    p = case_dir.resolve()
    if (p / "evaluation" / "case").is_dir():
        return p / "evaluation" / "case"
    if (p / "autopilot").is_dir() or (p / "front_frames").is_dir():
        return p
    raise FileNotFoundError(f"cannot locate evaluation/case under {case_dir}")


def numeric_frames(directory: Path, suffixes=(".jpg", ".jpeg", ".png")):
    if not directory.is_dir():
        return []
    out = []
    for p in directory.iterdir():
        if p.suffix.lower() in suffixes and p.stem.isdigit():
            out.append(p)
    return sorted(out, key=lambda p: int(p.stem))


def find_frames(eval_dir: Path):
    """Return (frames, fps, source_name). Prefer full-rate expert camera dump."""
    candidates = [
        (eval_dir / "autopilot" / "cameras" / "front", 20, "camera/front"),
        (eval_dir / "front_frames", 5, "front_frames"),
    ]
    cam_root = eval_dir / "autopilot" / "cameras"
    if cam_root.is_dir():
        for d in sorted(cam_root.iterdir()):
            if d.is_dir():
                candidates.append((d, 20, f"camera/{d.name}"))
    for directory, fps, name in candidates:
        frames = numeric_frames(directory)
        if frames:
            return frames, fps, name
    raise FileNotFoundError("no camera/front_frames images")


def load_expert(eval_dir: Path):
    p = eval_dir / "autopilot" / "expert.jsonl"
    if not p.is_file():
        return {}
    rows = {}
    with p.open(encoding="utf-8") as fh:
        for line in fh:
            try:
                row = json.loads(line)
            except Exception:
                continue
            fid = row.get("frame_id")
            if fid is not None:
                rows[int(fid)] = row
    return rows


def nearest_row(rows, frame_id: int):
    if not rows:
        return None
    if frame_id in rows:
        return rows[frame_id]
    keys = np.fromiter(rows.keys(), dtype=np.int64)
    k = int(keys[np.argmin(np.abs(keys - frame_id))])
    return rows[k]


def fit_frame(path: Path, canvas_w=W, canvas_h=H, band_top=54, band_bottom=92):
    """Resize preserving aspect ratio into the free area between overlay bands."""
    img = Image.open(path).convert("RGB")
    avail_w, avail_h = canvas_w, canvas_h - band_top - band_bottom
    scale = min(avail_w / img.width, avail_h / img.height)
    nw, nh = max(1, int(img.width * scale)), max(1, int(img.height * scale))
    img = img.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas = Image.new("RGB", (canvas_w, canvas_h), (10, 12, 16))
    canvas.paste(img, ((canvas_w - nw) // 2, band_top + (avail_h - nh) // 2))
    return canvas


def draw_overlay(canvas: Image.Image, case_id: str, label: str, source: str,
                 frame_path: Path, row, idx: int, total: int, fps: float):
    d = ImageDraw.Draw(canvas, "RGBA")
    d.rectangle((0, 0, W, 54), fill=(8, 10, 14, 225))
    d.text((16, 10), f"{case_id}", fill=(255, 210, 66), font=F_CASE)
    d.text((150, 17), label, fill=(225, 235, 245), font=F_SMALL)
    d.text((W - 150, 17), source, fill=(140, 190, 255), font=F_SMALL)

    d.rectangle((0, H - 92, W, H), fill=(8, 10, 14, 230))
    t = float(row.get("simulation_time", 0)) if row else 0.0
    ego = (row or {}).get("ego") or {}
    ctrl = (row or {}).get("control") or {}
    speed = float(ego.get("speed", 0))
    steer = float(ctrl.get("steer", 0))
    thr = float(ctrl.get("throttle", 0))
    brake = float(ctrl.get("brake", 0))
    fid = int(row.get("frame_id", frame_path.stem)) if row else int(frame_path.stem)
    d.text((18, H - 78), f"t={t:6.2f}s   frame={fid:6d}   {idx + 1}/{total}",
           fill=(230, 238, 245), font=F_CLOCK)
    d.text((18, H - 42), f"speed={speed:4.1f} m/s   steer={steer:+.3f}   "
                        f"throttle={thr:4.2f}   brake={brake:4.2f}",
           fill=(160, 220, 255), font=F_BODY)

    # speed gauge
    x0, y0, bw = 760, H - 66, 420
    d.rectangle((x0, y0, x0 + bw, y0 + 16), fill=(38, 42, 52))
    frac = max(0.0, min(1.0, speed / 12.0))
    d.rectangle((x0, y0, x0 + int(bw * frac), y0 + 16), fill=(90, 210, 130))
    d.text((x0 + bw + 12, y0 - 4), f"{speed:4.1f}", fill=(230, 238, 245), font=F_SMALL)
    d.text((x0, y0 - 26), "speed / 12 m/s", fill=(150, 170, 190), font=F_SMALL)


def title_frame(case_id: str, label: str, source: str, n: int, total: int) -> Image.Image:
    img = Image.new("RGB", (W, H), (12, 16, 22))
    d = ImageDraw.Draw(img)
    d.text((42, 74), "IVFC front-camera review", fill=(120, 180, 255), font=F_BODY)
    d.text((42, 150), case_id, fill=(255, 210, 66), font=F_TITLE)
    d.text((42, 220), label, fill=(235, 242, 250), font=F_BODY)
    d.text((42, 280), f"source: {source}", fill=(160, 200, 230), font=F_BODY)
    d.text((42, H - 90), f"frames: {total}   sample: {n}", fill=(150, 170, 190), font=F_BODY)
    return img


def open_writer(path: Path, fps: float):
    if not shutil.which("ffmpeg"):
        raise RuntimeError("ffmpeg not found")
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", f"{fps:g}", "-i", "-", "-an",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", CRF,
           "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(path)]
    return subprocess.Popen(cmd, stdin=subprocess.PIPE)


def render_case(case: dict, out_dir: Path, fps_override=None):
    case_id = str(case["case_id"])
    case_dir = Path(case["dir"])
    eval_dir = find_eval_dir(case_dir)
    frames, fps, source = find_frames(eval_dir)
    if fps_override:
        fps = float(fps_override)
    stride = max(1, int(case.get("stride", 1)))
    if stride > 1:
        frames = frames[::stride]
        source = f"{source} @1/{stride}"
    rows = load_expert(eval_dir)
    label = str(case.get("label", ""))
    out = out_dir / f"{case_id}_front.mp4"

    total = len(frames)
    writer = open_writer(out, fps)
    assert writer.stdin is not None
    try:
        for _ in range(max(1, int(round(fps)))):
            writer.stdin.write(np.asarray(title_frame(case_id, label, source, 1, total),
                                          dtype=np.uint8).tobytes())
        for i, path in enumerate(frames):
            canvas = fit_frame(path)
            row = nearest_row(rows, int(path.stem))
            draw_overlay(canvas, case_id, label, source, path, row, i, total, fps)
            writer.stdin.write(np.asarray(canvas, dtype=np.uint8).tobytes())
    finally:
        writer.stdin.close()
    rc = writer.wait()
    if rc != 0:
        raise RuntimeError(f"ffmpeg failed for {out} (rc={rc})")
    return dict(case_id=case_id, path=str(out), frames=total, fps=fps,
                source=source, bytes=out.stat().st_size)


def concat_videos(paths, out: Path):
    if len(paths) == 1:
        shutil.copy2(paths[0], out)
        return
    list_path = out.with_suffix(".concat.txt")
    with list_path.open("w", encoding="utf-8") as fh:
        for p in paths:
            fh.write("file '%s'\n" % Path(p).resolve())
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
           "-f", "concat", "-safe", "0", "-i", str(list_path),
           "-c:v", "libx264", "-preset", "veryfast", "-crf", CRF,
           "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    list_path.unlink(missing_ok=True)
    if r.returncode != 0:
        raise RuntimeError(f"concat failed: {r.stderr[-400:]}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--combined", default="")
    ap.add_argument("--fps", type=float, default=None)
    args = ap.parse_args()

    manifest = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
    fps = args.fps or manifest.get("fps")
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    results = []
    for case in manifest["cases"]:
        info = render_case(case, out_dir, fps_override=fps)
        results.append(info)
        print("  %-10s frames=%-5d fps=%-4g %7.1f MB  %s"
              % (info["case_id"], info["frames"], info["fps"],
                 info["bytes"] / 1e6, info["path"]))
    if args.combined:
        combined = out_dir / args.combined
        concat_videos([r["path"] for r in results], combined)
        print("combined -> %s (%.1f MB)" % (combined, combined.stat().st_size / 1e6))
    (out_dir / "manifest.used.json").write_text(
        json.dumps(dict(fps=fps, results=results), indent=2, ensure_ascii=False),
        encoding="utf-8")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise
