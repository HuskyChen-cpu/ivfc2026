#!/usr/bin/env python3
"""Offline frame-card renderer for the standalone dataset viewer page.

Runs with the vla-adapter python (needs torch + PIL + numpy):

    /home/husky/anaconda3/envs/vla-adapter/bin/python \
        tools/render_viewer_frames.py --cases S2-0002 S2-0003

Each JSONL row becomes one JPG frame card plus one raw front-camera view in
    tools/viewer_frames/<case_id>/<source_frame>.jpg
    tools/viewer_frames/<case_id>/<source_frame>_front.jpg

A manifest (tools/viewer_manifest.json) is written and, unless --no-embed is
given, inlined into tools/dataset_viewer.html so the page works over file://.

This script is read-only with respect to JSONL / .pt inputs and never starts
a server or touches running services.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import numpy as np
import torch
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_JSONL = ROOT / "data" / "sft" / "local_viewer.jsonl"
ALL_JSONL = ROOT / "data" / "sft" / "viewer_all.jsonl"
RUN_DIR = ROOT / "autopilot_collect" / "runs" / "high-quality-s2-expand"
DEFAULT_OUT = ROOT / "tools" / "viewer_frames"
DEFAULT_MANIFEST = ROOT / "tools" / "viewer_manifest.json"
DEFAULT_HTML = ROOT / "tools" / "dataset_viewer.html"

CARD_W, CARD_H = 1200, 1170
BG = (14, 16, 20)
FG = (232, 238, 245)
DIM = (139, 151, 168)
GREEN = (126, 231, 135)
AMBER = (255, 189, 46)
BLUE = (160, 200, 255)
RED = (255, 120, 120)

_MARK_START = "/* __MANIFEST_START__ */"
_MARK_END = "/* __MANIFEST_END__ */"
_CASES_START = "/* __CASES_START__ */"
_CASES_END = "/* __CASES_END__ */"


# ---------------------------------------------------------------------------
# Fonts: PIL default font only (scaled through the bundled bitmap font engine)
# ---------------------------------------------------------------------------
def default_font(size: int):
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


F_TITLE = default_font(24)
F_BODY = default_font(17)
F_SMALL = default_font(15)


def wrap(draw: ImageDraw.ImageDraw, text, font, max_width: int, limit: int = 3):
    lines, cur = [], ""
    for ch in str(text):
        trial = cur + ch
        if cur and draw.textlength(trial, font=font) > max_width:
            lines.append(cur)
            cur = ch
            if len(lines) >= limit - 1:
                break
        else:
            cur = trial
    if cur and len(lines) < limit:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------------------
# Feature loading
# ---------------------------------------------------------------------------
def load_feature(rel):
    """Return dict with bev/history arrays, or {'error': ...} on failure.

    A broken/unresolvable .pt is reported as null in the card; nothing is
    fabricated from other rows.
    """
    if not isinstance(rel, str) or not rel.strip():
        return {"error": "bev_feature is null"}
    p = Path(rel.strip())
    if not p.is_absolute():
        p = ROOT / p
    if not p.is_file():
        return {"error": f"feature path unresolved: {rel}"}
    try:
        try:
            obj = torch.load(str(p), map_location="cpu", weights_only=False)
        except TypeError:
            obj = torch.load(str(p), map_location="cpu")
        bev = np.asarray(obj["bev_grid"].detach().cpu().numpy(), dtype=np.float32)
        hist = np.asarray(obj["history_rgb"].detach().cpu().numpy(), dtype=np.uint8)
        if bev.ndim != 3 or hist.ndim != 4:
            return {"error": f"unexpected shapes bev={bev.shape} history={hist.shape}"}
        return {
            "bev": bev,
            "history": hist,
            "names": [str(x) for x in obj.get("bev_channel_names", [])],
            "history_frames": [str(x) for x in obj.get("history_frames", [])],
            "frame_nums": [str(x) for x in obj.get("frame_nums", [])],
            "path": str(p),
            "error": None,
        }
    except Exception as exc:
        return {"error": f"torch.load failed: {exc}"}


def bev_thumb(feat: dict, c: int, cell: int) -> Image.Image:
    img = Image.new("RGB", (cell, cell + 22), BG)
    d = ImageDraw.Draw(img)
    if feat.get("error") or c >= len(feat.get("bev", [])):
        d.text((8, 8), "null (unavailable)", fill=RED, font=F_SMALL)
        return img
    v = np.clip(np.nan_to_num(feat["bev"][c], nan=0.0).astype(np.float32), 0.0, 1.0)
    v = np.sqrt(v)  # gamma boost so sparse occupancy cells remain visible
    gray = Image.fromarray((v * 255).astype(np.uint8), "L").convert("RGB")
    img.paste(gray.resize((cell, cell), Image.Resampling.BILINEAR), (0, 0))
    d.rectangle((0, cell, cell, cell + 22), fill=(12, 14, 18))
    name = feat["names"][c] if c < len(feat["names"]) else f"channel_{c}"
    d.text((6, cell + 3), name[:40], fill=FG, font=F_SMALL)
    return img


def history_thumb(feat: dict, h: int, width: int = 270) -> Image.Image:
    height = width // 2
    img = Image.new("RGB", (width, height + 18), BG)
    d = ImageDraw.Draw(img)
    if feat.get("error") or h >= len(feat.get("history", [])):
        d.text((8, 8), "null (unavailable)", fill=RED, font=F_SMALL)
        return img
    arr = np.transpose(feat["history"][h], (1, 2, 0))
    rgb = Image.fromarray(arr, "RGB").resize((width, height), Image.Resampling.BILINEAR)
    img.paste(rgb, (0, 0))
    d.rectangle((0, height, width, height + 18), fill=(12, 14, 18))
    fr = feat["history_frames"][h] if h < len(feat["history_frames"]) else str(h)
    d.text((6, height + 1), f"history frame {fr}", fill=FG, font=F_SMALL)
    return img


# ---------------------------------------------------------------------------
# Frame card
# ---------------------------------------------------------------------------
def render_card(row: dict, feat: dict | None = None) -> Image.Image:
    img = Image.new("RGB", (CARD_W, CARD_H), BG)
    d = ImageDraw.Draw(img)
    if feat is None:
        feat = load_feature(row.get("bev_feature"))
    case, sf = str(row.get("case_id", "?")), row.get("source_frame", "?")

    d.text((24, 12), f"IVFC FRAME CARD   |   case {case}   |   frame {sf}", fill=GREEN, font=F_TITLE)
    y = 46
    for ln in wrap(d, "prompt: " + str(row.get("prompt", "")), F_BODY, CARD_W - 48, limit=2):
        d.text((24, y), ln, fill=FG, font=F_BODY)
        y += 21
    d.text((24, y), "decision_token: " + str(row.get("decision_token", "")), fill=AMBER, font=F_BODY)
    y += 23
    traj = row.get("traj", [])
    traj_s = "; ".join(
        "(" + ",".join(f"{float(v):.2f}" for v in pt) + ")"
        for pt in traj[:6]
    ) if isinstance(traj, list) else str(traj)
    for ln in wrap(d, "traj: " + traj_s, F_BODY, CARD_W - 48, limit=2):
        d.text((24, y), ln, fill=BLUE, font=F_BODY)
        y += 21
    d.text((24, y), f"source: {row.get('source', '?')}    source_frame: {sf}", fill=DIM, font=F_BODY)
    y += 23
    if feat.get("error"):
        d.text((24, y), f"feature: null   [{feat['error']}]", fill=RED, font=F_SMALL)
    else:
        d.text((24, y), "feature: " + feat["path"], fill=(110, 190, 150), font=F_SMALL)

    # 6 BEV channels in a 2x3 grid (extra vertical gap leaves room for name bars)
    cell, gap, vgap = 340, 12, 34
    gx = (CARD_W - (3 * cell + 2 * gap)) // 2
    for c in range(6):
        x = gx + (c % 3) * (cell + gap)
        yy = 190 + (c // 3) * (cell + vgap)
        img.paste(bev_thumb(feat, c, cell), (x, yy))
        d.rectangle((x, yy, x + cell - 1, yy + cell + 21), outline=(52, 58, 68), width=1)

    d.text((45, 938), "HISTORY RGB (4 frames)", fill=FG, font=F_BODY)
    hw, hgap = 270, 10
    hx = (CARD_W - (4 * hw + 3 * hgap)) // 2
    for h in range(4):
        x = hx + h * (hw + hgap)
        img.paste(history_thumb(feat, h, hw), (x, 966))
        d.rectangle((x, 966, x + hw - 1, 966 + hw // 2 + 17), outline=(52, 58, 68), width=1)
    d.text((45, 1140), "offline dataset viewer - rendered on demand", fill=DIM, font=F_SMALL)
    return img


# ---------------------------------------------------------------------------
# Front camera view (history_rgb[-1], raw resize of the real front camera)
# ---------------------------------------------------------------------------
def front_view(feat: dict) -> Image.Image | None:
    """Return the last history RGB frame as-is: array 256x512 (PIL 512x256)."""
    hist = feat.get("history") if not feat.get("error") else None
    if hist is None or len(hist) == 0:
        return None
    arr = np.asarray(hist[-1])
    if arr.ndim == 4:
        arr = arr[-1]
    if arr.ndim != 3 or arr.shape[0] not in (3, 4):
        return None
    arr = np.transpose(arr[:3], (1, 2, 0))
    return Image.fromarray(np.ascontiguousarray(arr), "RGB")


# ---------------------------------------------------------------------------
# All-cases dataset: feature cases (reused as-is) + telemetry-only cases
# ---------------------------------------------------------------------------
def _read_jsonl(path: Path) -> tuple[list[dict], int]:
    rows, bad = [], 0
    with path.open("r", encoding="utf-8-sig") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
                if isinstance(obj, dict):
                    rows.append(obj)
                else:
                    bad += 1
            except Exception:
                bad += 1
    return rows, bad


def _case_statuses() -> dict:
    statuses: dict[str, dict] = {}
    if RUN_DIR.is_dir():
        for sj in RUN_DIR.glob("*/session.json"):
            try:
                d = json.loads(sj.read_text(encoding="utf-8"))
            except Exception:
                continue
            for c in d.get("cases", []):
                cid = str(c.get("case") or "")
                if not cid:
                    continue
                st = statuses.setdefault(cid, {"attempts": [], "driving": []})
                if c.get("status"):
                    st["attempts"].append(str(c["status"]))
                if c.get("driving_status"):
                    st["driving"].append(str(c["driving_status"]))
        # expert.jsonl can exist for attempts with no usable session.json
        for ef in RUN_DIR.glob("**/expert.jsonl"):
            m = re.search(r"0001-([A-Z0-9-]+)", str(ef))
            if m:
                statuses.setdefault(m.group(1), {"attempts": [], "driving": []})
    return statuses


def _classify(info: dict) -> str:
    a, ds = info["attempts"], info["driving"]
    if not a and not ds:
        return "no_session"
    if "passed" in ds:
        return "passed"
    if any(x in ds for x in ("task_failed", "infrastructure_error")) or \
       any(x in ("failed", "validation_failed", "cleanup_failed") for x in a):
        return "failed"
    if any(x in ("cancelled", "running") for x in a):
        return "skipped"
    return "failed"


def _driving_label(info: dict) -> str:
    ds = info["driving"]
    return "passed" if "passed" in ds else (ds[0] if ds else "")


def _embed_cases(html_path: Path, cases: list[dict]):
    if not html_path.is_file():
        return
    html = html_path.read_text(encoding="utf-8")
    if _CASES_START not in html or _CASES_END not in html:
        print(f"[warn] case markers not found in {html_path}", file=sys.stderr)
        return
    payload = json.dumps(cases, ensure_ascii=False, separators=(",", ":"))
    payload = payload.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    head, rest = html.split(_CASES_START, 1)
    _, tail = rest.split(_CASES_END, 1)
    html_path.write_text(head + _CASES_START + " " + payload + " " + _CASES_END + tail, encoding="utf-8")
    print(f"[render] embedded {len(cases)} case statuses into {html_path}")


def build_all_jsonl(html_path: Path) -> list[dict]:
    """Write data/sft/viewer_all.jsonl and inline the full case list."""
    statuses = _case_statuses()
    feature_rows, _ = _read_jsonl(DEFAULT_JSONL)
    by_case: dict[str, list] = {}
    for r in feature_rows:
        by_case.setdefault(str(r.get("case_id", "")), []).append(r)

    expert_files: dict[str, Path] = {}
    if RUN_DIR.is_dir():
        for ef in RUN_DIR.glob("**/expert.jsonl"):
            m = re.search(r"0001-([A-Z0-9-]+)", str(ef))
            if not m:
                continue
            cid = m.group(1)
            old = expert_files.get(cid)
            if old is None or ef.stat().st_size > old.stat().st_size:
                expert_files[cid] = ef

    out = []
    for cid, rows in by_case.items():
        info = statuses.setdefault(cid, {"attempts": [], "driving": []})
        st, dl = _classify(info), _driving_label(info)
        for r in rows:                      # reuse the 1,731 stride-5 feature rows verbatim
            nr = dict(r)
            nr.update(status=st, driving_status=dl, has_feature=True)
            out.append(nr)

    for cid in sorted(expert_files):
        if cid in by_case:
            continue
        info = statuses.setdefault(cid, {"attempts": [], "driving": []})
        st, dl = _classify(info), _driving_label(info)
        erows, _ = _read_jsonl(expert_files[cid])
        for j, r in enumerate(erows):       # stride=10 for telemetry-only cases
            if j % 10:
                continue
            ctrl, ego = r.get("control") or {}, r.get("ego") or {}
            out.append({
                "case_id": cid,
                "source_frame": r.get("frame_id"),
                "simulation_time": r.get("simulation_time"),
                "speed": ego.get("speed"),
                "steer": ctrl.get("steer"),
                "throttle": ctrl.get("throttle"),
                "brake": ctrl.get("brake"),
                "traj": r.get("traj", []),
                "ego": {"x": ego.get("x"), "y": ego.get("y"), "yaw": ego.get("yaw")},
                "status": st,
                "driving_status": dl,
                "source": r.get("source", ""),
                "has_feature": False,
            })

    ALL_JSONL.parent.mkdir(parents=True, exist_ok=True)
    ALL_JSONL.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in out), encoding="utf-8")
    print(f"[render] wrote {len(out)} rows / {len(set(r['case_id'] for r in out))} data cases to {ALL_JSONL}")

    counts: dict[str, int] = {}
    for r in out:
        cid = str(r.get("case_id", ""))
        counts[cid] = counts.get(cid, 0) + 1
    all_cases = [{
        "case_id": cid,
        "status": _classify(info),
        "driving_status": _driving_label(info),
        "has_feature": cid in by_case,
        "rows": counts.get(cid, 0),
    } for cid, info in sorted(statuses.items())]
    _embed_cases(html_path, all_cases)
    return all_cases


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def safe_name(value) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "_", str(value)) or "NA"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--jsonl", type=Path, default=DEFAULT_JSONL, help="source JSONL (read-only)")
    ap.add_argument("--out-dir", type=Path, default=DEFAULT_OUT, help="frame card output directory")
    ap.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST, help="manifest JSON output")
    ap.add_argument("--html", type=Path, default=DEFAULT_HTML, help="HTML page to inline manifest into")
    ap.add_argument("--no-embed", action="store_true", help="do not rewrite the HTML manifest")
    ap.add_argument("--cases", nargs="*", default=None, help="only these case_id values")
    ap.add_argument("--limit", type=int, default=0, help="max rows to render after --cases filter; 0 = all")
    ap.add_argument("--skip-existing", action="store_true",
                    help="reuse existing card AND front JPGs (only missing ones are rendered)")
    ap.add_argument("--quality", type=int, default=88, help="JPEG quality")
    ap.add_argument("--build-all", action="store_true",
                    help="build data/sft/viewer_all.jsonl (all cases, telemetry stride=10) and exit")
    args = ap.parse_args(argv)

    if args.build_all:
        cs = build_all_jsonl(args.html)
        print("[render] case statuses: " + str(
            {c["case_id"]: c["status"] for c in cs}))
        return 0

    if not args.jsonl.is_file():
        ap.error(f"JSONL not found: {args.jsonl}")
    cases = set(args.cases) if args.cases else None
    rows = []
    with args.jsonl.open("r", encoding="utf-8-sig") as f:
        for lineno, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError as exc:
                print(f"[warn] skip malformed line {lineno}: {exc}", file=sys.stderr)
                continue
            if not isinstance(obj, dict):
                continue
            if cases and str(obj.get("case_id", "")) not in cases:
                continue
            rows.append(obj)
            if args.limit and len(rows) >= args.limit:
                break

    args.out_dir.mkdir(parents=True, exist_ok=True)

    def rel_of(p: Path) -> str:
        try:
            return p.relative_to(args.html.parent).as_posix()
        except ValueError:
            return p.as_posix()

    manifest = []
    errors = 0
    for n, row in enumerate(rows, 1):
        has_feature = bool(row.get("has_feature", True)) and bool(row.get("bev_feature"))
        entry = {
            "case_id": str(row.get("case_id", "")),
            "source_frame": row.get("source_frame"),
            "prompt": str(row.get("prompt", "")),
            "decision_token": str(row.get("decision_token", "")),
            "source": str(row.get("source", "")),
            "traj": row.get("traj", []),
            "status": str(row.get("status", "")),
            "driving_status": str(row.get("driving_status", "")),
        }
        for k in ("simulation_time", "speed", "steer", "throttle", "brake",
                  "ego", "target_point", "next_target_point"):
            if k in row:
                entry[k] = row[k]
        if has_feature:
            case = safe_name(row.get("case_id", "NA"))
            sf = safe_name(row.get("source_frame", "NA"))
            outdir = args.out_dir / case
            outdir.mkdir(parents=True, exist_ok=True)
            jpg = outdir / f"{sf}.jpg"
            front_jpg = outdir / f"{sf}_front.jpg"
            feat = load_feature(row.get("bev_feature"))
            if feat.get("error"):
                errors += 1
            if not (args.skip_existing and jpg.is_file()):
                render_card(row, feat).save(jpg, quality=args.quality)
            if not (args.skip_existing and front_jpg.is_file()):
                front = front_view(feat)
                if front is None:
                    # never fabricate a camera image: keep an explicit null placeholder
                    front = Image.new("RGB", (512, 256), BG)
                    ImageDraw.Draw(front).text((12, 12), "null (front camera unavailable)", fill=RED, font=F_SMALL)
                front.save(front_jpg, quality=args.quality)
            entry.update({
                "path": rel_of(jpg), "front_path": rel_of(front_jpg),
                "telemetry": False, "has_feature": True, "feature_error": feat.get("error"),
            })
        else:
            # No .pt feature: no image files at all, the HTML draws telemetry on canvas.
            entry.update({
                "path": None, "front_path": None,
                "telemetry": True, "has_feature": False, "feature_error": None,
            })
        manifest.append(entry)
        if n % 50 == 0 or n == len(rows):
            print(f"[render] {n}/{len(rows)} case={entry['case_id']} frame={entry['source_frame']}", flush=True)

    args.manifest.parent.mkdir(parents=True, exist_ok=True)
    args.manifest.write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[render] wrote {len(manifest)} entries to {args.manifest} (feature errors: {errors})")

    if not args.no_embed and args.html.is_file():
        html = args.html.read_text(encoding="utf-8")
        if _MARK_START in html and _MARK_END in html:
            payload = json.dumps(manifest, ensure_ascii=False, separators=(",", ":"))
            payload = payload.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
            head, rest = html.split(_MARK_START, 1)
            _, tail = rest.split(_MARK_END, 1)
            new_html = head + _MARK_START + " " + payload + " " + _MARK_END + tail
            args.html.write_text(new_html, encoding="utf-8")
            print(f"[render] embedded manifest into {args.html}")
        else:
            print(f"[warn] manifest markers not found in {args.html}; HTML not modified", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
