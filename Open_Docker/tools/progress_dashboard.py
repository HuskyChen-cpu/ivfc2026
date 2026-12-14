#!/usr/bin/env python3
"""Collection dashboard: each machine reports its own active queue/results."""
from __future__ import annotations

import glob
import html
import json
import os
import re
import shutil
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "tools" / "review_videos" / "progress.html"
REMOTE = "root1@192.168.50.2"
REMOTE_BASE = "/media/root1/3b683efe-17ed-4ba0-86a6-7e4e1bbe8e71/tmp/datasets/autopilot_collect"
SCENES = ["S1", "S2", "S3", "S4", "S6", "S7", "S8", "S9", "news8"]


def read_queue_dir(run_dir: Path):
    rows = []
    plan = run_dir / "queue.plan.tsv"
    if plan.is_file():
        lines = plan.read_text(encoding="utf-8", errors="replace").splitlines()
        if lines:
            hdr = lines[0].split("\t")
            for i, line in enumerate(lines[1:], 1):
                vals = line.split("\t")
                if len(vals) >= len(hdr):
                    row = dict(zip(hdr, vals))
                    row["idx"] = i
                    rows.append(row)
        return rows
    qdir = run_dir / "_queue"
    if qdir.is_dir():
        for p in sorted(qdir.glob("*.tsv"), key=lambda x: (int(re.match(r"(\d+)", x.name).group(1)) if re.match(r"(\d+)", x.name) else 9999, x.name)):
            lines = p.read_text(encoding="utf-8", errors="replace").splitlines()
            if len(lines) < 2:
                continue
            hdr = lines[0].split("\t")
            vals = lines[1].split("\t")
            if len(vals) >= len(hdr):
                row = dict(zip(hdr, vals))
                m = re.match(r"(\d+)", p.name)
                row["idx"] = int(m.group(1)) if m else len(rows) + 1
                rows.append(row)
    return rows


def read_results(run_dir: Path):
    rows = {}
    p = run_dir / "results.tsv"
    if not p.is_file():
        return rows
    lines = p.read_text(encoding="utf-8", errors="replace").splitlines()
    if not lines:
        return rows
    hdr = lines[0].split("\t")
    for line in lines[1:]:
        vals = line.split("\t")
        if len(vals) >= len(hdr):
            row = dict(zip(hdr, vals))
            rows[row.get("case_id", "")] = row
    return rows


def review_counts(run_dir: Path):
    out = {}
    base = run_dir / "review_frames"
    if not base.is_dir():
        return out
    for d in base.iterdir():
        if d.is_dir():
            jpg = sum(1 for _ in d.rglob("*.jpg"))
            allf = sum(1 for _ in d.rglob("*") if _.is_file())
            out[d.name] = {"jpg": jpg, "files": allf}
    return out


def last_current(pattern):
    logs = sorted(glob.glob(pattern), key=os.path.getmtime)
    if not logs:
        return None, ""
    current, tail = None, []
    with open(logs[-1], encoding="utf-8", errors="replace") as fh:
        for line in fh:
            tail.append(line.rstrip())
            m = re.match(r"^\[(\d+)\]\s+(\S+)", line)
            if m:
                current = {"idx": int(m.group(1)), "case_id": m.group(2)}
    return current, "\n".join(tail[-10:])


def snapshot_local():
    dirs = sorted(glob.glob(str(ROOT / "autopilot_collect" / "runs" / "rotate_lean_local*")), key=os.path.getmtime)
    run_dir = Path(dirs[-1]) if dirs else None
    mem = {}
    try:
        for line in Path("/proc/meminfo").read_text().splitlines():
            k, v = line.split(":", 1)
            mem[k] = int(v.strip().split()[0])
    except Exception:
        pass
    du = shutil.disk_usage("/")
    current, tail = last_current("/tmp/opencode/rotate_local*.log")
    return {
        "run_dir": str(run_dir) if run_dir else "",
        "queue": read_queue_dir(run_dir) if run_dir else [],
        "results": read_results(run_dir) if run_dir else {},
        "review": review_counts(run_dir) if run_dir else {},
        "current": current, "tail": tail,
        "disk_free": du.free, "disk_total": du.total,
        "mem_avail_mb": mem.get("MemAvailable", 0) // 1024,
        "mem_total_mb": mem.get("MemTotal", 0) // 1024,
    }


REMOTE_CODE = r"""
import glob, json, os, re, shutil
base = %r
dirs = [d for d in glob.glob(base + '/rotate_lean_*') if os.path.isdir(d)]
dirs.sort(key=lambda p: os.path.getmtime(p))
run_dir = dirs[-1] if dirs else ''
def read_jsonl_results(d):
    out = {}
    p = os.path.join(d, 'results.tsv')
    if not os.path.isfile(p):
        return out
    lines = open(p, encoding='utf-8', errors='replace').read().splitlines()
    if not lines:
        return out
    hdr = lines[0].split('\t')
    for line in lines[1:]:
        vals = line.split('\t')
        if len(vals) >= len(hdr):
            r = dict(zip(hdr, vals)); out[r.get('case_id','')] = r
    return out
def read_queue(d):
    rows = []
    plan = os.path.join(d, 'queue.plan.tsv')
    if os.path.isfile(plan):
        lines = open(plan, encoding='utf-8', errors='replace').read().splitlines()
        if lines:
            hdr = lines[0].split('\t')
            for i, line in enumerate(lines[1:], 1):
                vals = line.split('\t')
                if len(vals) >= len(hdr):
                    r = dict(zip(hdr, vals)); r['idx'] = i; rows.append(r)
        return rows
    qdir = os.path.join(d, '_queue')
    if not os.path.isdir(qdir):
        return rows
    for p in sorted(glob.glob(qdir + '/*.tsv')):
        lines = open(p, encoding='utf-8', errors='replace').read().splitlines()
        if len(lines) < 2:
            continue
        hdr = lines[0].split('\t'); vals = lines[1].split('\t')
        if len(vals) >= len(hdr):
            r = dict(zip(hdr, vals))
            m = re.match(r'(\d+)', os.path.basename(p))
            r['idx'] = int(m.group(1)) if m else len(rows) + 1
            rows.append(r)
    rows.sort(key=lambda r: r.get('idx', 9999))
    return rows
def review_counts(d):
    out = {}
    b = os.path.join(d, 'review_frames')
    if not os.path.isdir(b):
        return out
    for name in os.listdir(b):
        p = os.path.join(b, name)
        if os.path.isdir(p):
            jpg = sum(1 for root, _, files in os.walk(p) for f in files if f.endswith('.jpg'))
            allf = sum(1 for root, _, files in os.walk(p) for f in files)
            out[name] = {'jpg': jpg, 'files': allf}
    return out
logs = sorted(glob.glob('/tmp/opencode/rotate_remote*.log'), key=os.path.getmtime)
current, tail = None, []
if logs:
    lines = open(logs[-1], encoding='utf-8', errors='replace').read().splitlines()
    tail = lines[-10:]
    for line in lines:
        m = re.match(r'^\[(\d+)\]\s+(\S+)', line)
        if m:
            current = {'idx': int(m.group(1)), 'case_id': m.group(2)}
du = shutil.disk_usage('/media/root1/3b683efe-17ed-4ba0-86a6-7e4e1bbe8e71')
mem = {}
try:
    for line in open('/proc/meminfo'):
        k, v = line.split(':', 1); mem[k] = int(v.strip().split()[0])
except Exception:
    pass
print(json.dumps({
    'run_dir': run_dir,
    'queue': read_queue(run_dir),
    'results': read_jsonl_results(run_dir),
    'review': review_counts(run_dir),
    'current': current, 'tail': '\n'.join(tail),
    'disk_free': du.free, 'disk_total': du.total,
    'mem_avail_mb': mem.get('MemAvailable', 0) // 1024,
    'mem_total_mb': mem.get('MemTotal', 0) // 1024,
}, ensure_ascii=False))
""" % REMOTE_BASE


def snapshot_remote():
    try:
        r = subprocess.run(
            ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=8", REMOTE, "python3", "-"],
            input=REMOTE_CODE, text=True, capture_output=True, timeout=30,
        )
        if r.returncode != 0:
            return {"error": (r.stderr or "ssh failed")[-300:], "queue": [], "results": {}, "review": {}}
        return json.loads(r.stdout)
    except Exception as exc:
        return {"error": str(exc)[:300], "queue": [], "results": {}, "review": {}}


def fmt_size(n):
    n = float(n)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if n < 1024 or unit == "TB":
            return f"{n:.1f} {unit}" if unit != "B" else f"{int(n)} B"
        n /= 1024


def side_status(row, snap):
    res = snap.get("results", {}).get(row["case_id"])
    if res:
        return res.get("status", "unknown"), res.get("reason", "-") or "-", res
    cur = snap.get("current")
    if cur and str(cur.get("case_id")) == row["case_id"]:
        return "running", "current", {}
    return "pending", "-", {}


def summarize(snap):
    q = snap.get("queue", [])
    counts = {"ok": 0, "failed": 0, "stuck": 0, "skipped": 0, "pending": 0, "running": 0}
    scenes = {s: {"total": 0, **counts} for s in SCENES}
    for row in q:
        s = row.get("scene", "")
        st, _, _ = side_status(row, snap)
        if s in scenes:
            scenes[s]["total"] += 1
            scenes[s][st] = scenes[s].get(st, 0) + 1
        counts[st] = counts.get(st, 0) + 1
    counts["done"] = counts["ok"] + counts["failed"] + counts["stuck"] + counts["skipped"] + counts["running"]
    counts["total"] = len(q)
    counts["review_jpg"] = sum(v.get("jpg", 0) for v in snap.get("review", {}).values())
    return counts, scenes


def pill(st):
    cls = {"ok": "ok", "failed": "bad", "stuck": "warn", "skipped": "muted",
           "pending": "pending", "running": "run"}.get(st, "muted")
    return f'<span class="pill {cls}">{html.escape(st)}</span>'


def build():
    local = snapshot_local()
    remote = snapshot_remote()
    lt, ls = summarize(local)
    rt, rs = summarize(remote)

    # union of both queues, by case_id
    union = {}
    for side, snap in (("local", local), ("remote", remote)):
        for row in snap.get("queue", []):
            cid = row["case_id"]
            if cid not in union:
                union[cid] = dict(row)
            union[cid][side] = row
    order = []
    for snap in (local, remote):
        for row in snap.get("queue", []):
            if row["case_id"] not in order:
                order.append(row["case_id"])

    scene_html = []
    for s in SCENES:
        l, r = ls[s], rs[s]
        def mini(c, total):
            done = c["ok"] + c["failed"] + c["stuck"] + c["skipped"] + c["running"]
            pct = (done / total * 100) if total else 0
            return (f'<div class="mini"><span class="ok">{c["ok"]} ok</span> '
                    f'<span class="bad">{c["failed"]} fail</span> '
                    f'<span class="warn">{c["stuck"]} stuck</span> '
                    f'<span class="muted">{c["pending"]} pending</span></div>'
                    f'<div class="bar"><i style="width:{pct:.1f}%"></i></div>')
        scene_html.append(
            f'<tr><td class="scene">{s}</td>'
            f'<td>{l["total"]}{mini(l, l["total"])}</td>'
            f'<td>{r["total"]}{mini(r, r["total"])}</td></tr>'
        )

    case_html = []
    for n, cid in enumerate(order, 1):
        c = union[cid]
        lrow = c.get("local") or c
        rrow = c.get("remote") or c
        lst, lr, lres = side_status(lrow, local) if c.get("local") else ("—", "", {})
        rst, rr, rres = side_status(rrow, remote) if c.get("remote") else ("—", "", {})
        lf = lres.get("frames", "—") if c.get("local") else "—"
        rf = rres.get("frames", "—") if c.get("remote") else "—"
        lj = local.get("review", {}).get(cid, {}).get("jpg", 0)
        rj = remote.get("review", {}).get(cid, {}).get("jpg", 0)
        case_html.append(
            f'<tr><td>{n:02d}</td><td class="case">{html.escape(cid)}</td>'
            f'<td>{html.escape(c.get("scene",""))} / {html.escape(c.get("level",""))}</td>'
            f'<td>{pill(lst) if lst != "—" else "—"}<span class="small">{html.escape(str(lr))}</span></td>'
            f'<td>{pill(rst) if rst != "—" else "—"}<span class="small">{html.escape(str(rr))}</span></td>'
            f'<td>{html.escape(str(lf))} <span class="small">({lj} jpg)</span></td>'
            f'<td>{html.escape(str(rf))} <span class="small">({rj} jpg)</span></td></tr>'
        )

    now = time.strftime("%Y-%m-%d %H:%M:%S")
    lrun = os.path.basename(local.get("run_dir", ""))
    rrun = os.path.basename(remote.get("run_dir", ""))
    disk_l = f'{fmt_size(local.get("disk_free", 0))} free / {fmt_size(local.get("disk_total", 0))}'
    disk_r = f'{fmt_size(remote.get("disk_free", 0))} free / {fmt_size(remote.get("disk_total", 0))}' if not remote.get("error") else "unavailable"
    mem_l = f'{local.get("mem_avail_mb", 0)} MB available / {local.get("mem_total_mb", 0)} MB'
    mem_r = f'{remote.get("mem_avail_mb", 0)} MB available / {remote.get("mem_total_mb", 0)} MB' if not remote.get("error") else "unavailable"
    cur_l = (local.get("current") or {}).get("case_id", "-")
    cur_r = (remote.get("current") or {}).get("case_id", "-")

    return f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta http-equiv="refresh" content="30">
<title>IVFC 采集进度</title>
<style>
:root {{ --bg:#0d1117; --panel:#161b22; --line:#30363d; --text:#e6edf3; --muted:#8b949e;
        --green:#3fb950; --red:#f85149; --orange:#d29922; --blue:#58a6ff; --purple:#bc8cff; }}
* {{ box-sizing:border-box; }}
body {{ margin:0; background:var(--bg); color:var(--text); font:14px/1.45 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif; }}
.wrap {{ max-width:1400px; margin:0 auto; padding:24px; }}
h1 {{ margin:0 0 4px; font-size:24px; }} .sub {{ color:var(--muted); margin-bottom:18px; }}
.grid {{ display:grid; grid-template-columns:repeat(4,1fr); gap:12px; margin-bottom:18px; }}
.card {{ background:var(--panel); border:1px solid var(--line); border-radius:10px; padding:14px 16px; }}
.card .label {{ color:var(--muted); font-size:12px; text-transform:uppercase; letter-spacing:.06em; }}
.card .big {{ font-size:26px; font-weight:700; margin-top:4px; }}
.card .small {{ color:var(--muted); font-size:12px; margin-top:4px; }}
.panel {{ background:var(--panel); border:1px solid var(--line); border-radius:10px; padding:16px; margin-bottom:18px; }}
.panel h2 {{ font-size:16px; margin:0 0 12px; }}
table {{ width:100%; border-collapse:collapse; }}
th {{ text-align:left; color:var(--muted); font-weight:600; font-size:12px; padding:8px 8px; border-bottom:1px solid var(--line); }}
td {{ padding:7px 8px; border-bottom:1px solid #21262d; vertical-align:middle; }}
tr:last-child td {{ border-bottom:0; }}
.scene, .case {{ font-weight:700; color:var(--blue); }}
.mini span {{ margin-right:8px; font-size:12px; }}
.mini .ok, .ok {{ color:var(--green); }} .mini .bad, .bad {{ color:var(--red); }}
.mini .warn, .warn {{ color:var(--orange); }} .mini .muted, .muted {{ color:var(--muted); }}
.bar {{ height:6px; background:#21262d; border-radius:4px; overflow:hidden; margin-top:6px; }}
.bar i {{ display:block; height:100%; background:linear-gradient(90deg,var(--blue),var(--purple)); }}
.pill {{ display:inline-block; border-radius:999px; padding:1px 8px; font-size:11px; font-weight:700; margin-right:6px; }}
.pill.ok {{ background:rgba(63,185,80,.15); color:var(--green); }}
.pill.bad {{ background:rgba(248,81,73,.15); color:var(--red); }}
.pill.warn {{ background:rgba(210,153,34,.18); color:var(--orange); }}
.pill.muted {{ background:rgba(139,148,158,.15); color:var(--muted); }}
.pill.pending {{ background:rgba(139,148,158,.10); color:var(--muted); }}
.pill.run {{ background:rgba(88,166,255,.18); color:var(--blue); }}
.small {{ color:var(--muted); font-size:11px; }}
.two {{ display:grid; grid-template-columns:1fr 1fr; gap:18px; }}
.mono {{ font-family:ui-monospace,SFMono-Regular,Consolas,monospace; font-size:12px; white-space:pre-wrap; color:#9da7b3; }}
.note {{ color:var(--muted); font-size:12px; margin-top:8px; }}
</style></head>
<body><div class="wrap">
<h1>IVFC 自动采集进度</h1>
<div class="sub">快照 {now} · 30 秒自动刷新 · 本地 {lt['total']} case · 工作站 {rt['total']} case · S5 不采 · 每场景连续 4 个卡死才永久跳过</div>

<div class="grid">
  <div class="card"><div class="label">本地批次</div><div class="big">{lt['done']} / {lt['total']}</div><div class="small">ok {lt['ok']} · failed {lt['failed']} · stuck {lt['stuck']} · review {lt['review_jpg']} jpg</div></div>
  <div class="card"><div class="label">工作站批次</div><div class="big">{rt['done']} / {rt['total']}</div><div class="small">ok {rt['ok']} · failed {rt['failed']} · stuck {rt['stuck']} · review {rt['review_jpg']} jpg</div></div>
  <div class="card"><div class="label">当前 case</div><div class="big">{html.escape(str(cur_l))}</div><div class="small">本地 · 工作站 {html.escape(str(cur_r))}</div></div>
  <div class="card"><div class="label">本地资源</div><div class="big">{local.get('mem_avail_mb', 0)} MB</div><div class="small">可用内存 · 磁盘 {disk_l}</div></div>
</div>

<div class="panel"><h2>场景进度</h2>
<table><thead><tr><th>场景</th><th>本地</th><th>工作站</th></tr></thead>
<tbody>{''.join(scene_html)}</tbody></table></div>

<div class="panel"><h2>逐 case</h2>
<table><thead><tr><th>#</th><th>case</th><th>scene</th><th>本地</th><th>工作站</th><th>本地帧</th><th>工作站帧</th></tr></thead>
<tbody>{''.join(case_html)}</tbody></table></div>

<div class="two">
  <div class="panel"><h2>资源 / 批次</h2>
    <table><tbody>
      <tr><td>本地磁盘</td><td>{disk_l}</td></tr>
      <tr><td>工作站磁盘</td><td>{disk_r}</td></tr>
      <tr><td>本地内存</td><td>{mem_l}</td></tr>
      <tr><td>工作站内存</td><td>{mem_r}</td></tr>
      <tr><td>本地 run</td><td class="mono">{html.escape(lrun)}</td></tr>
      <tr><td>工作站 run</td><td class="mono">{html.escape(rrun)}</td></tr>
    </tbody></table>
  </div>
  <div class="panel"><h2>最近日志</h2>
    <div class="mono">[本地]<br>{html.escape(local.get('tail',''))}<br><br>[工作站]<br>{html.escape(remote.get('tail', remote.get('error','')))}</div>
  </div>
</div>
<div class="note">数据源：两边当前 run 的 _queue + results.tsv + review_frames + 日志。每 30 秒刷新；后台生成器持续更新。</div>
</div></body></html>"""


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(build(), encoding="utf-8")
    print(OUT)


if __name__ == "__main__":
    main()
