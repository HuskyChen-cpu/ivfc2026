#!/usr/bin/env python3
"""为所有 case 生成审查视频。

- 有前视帧卡的 case：直接复用 *_front.mp4（真实相机画面）
- 无 .pt 特征但有 expert.jsonl 的 case：按 stride=10 画遥测帧（速度/转向/油门/刹车/轨迹），
  明确标注 TELEMETRY，不伪造相机画面
- 完全没数据的 case：NO DATA 占位片
输出 tools/review_videos/<case>_*.mp4 + index.html
"""
from __future__ import annotations
import glob
import json
import os
import subprocess
from collections import defaultdict
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
RUNS = ROOT / 'autopilot_collect' / 'runs'
OUT = ROOT / 'tools' / 'review_videos'
FRONT = ROOT / 'tools' / 'viewer_frames'
FPS = 5
STRIDE = 10
W, H = 1024, 512

try:
    F_TITLE = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22)
    F_BODY = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 17)
except Exception:
    F_TITLE = F_BODY = ImageFont.load_default()


def fg(path):
    try:
        return ImageFont.truetype(path, 18)
    except Exception:
        return ImageFont.load_default()


FONT_TITLE = fg('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')
FONT = fg('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')


def collect_cases():
    """case -> dict(status, frames from expert.jsonl with most frames)."""
    cases = {}
    for d in glob.glob(str(RUNS / '**' / 'session.json'), recursive=True):
        try:
            c = (json.load(open(d)).get('cases') or [{}])[0]
        except Exception:
            continue
        cid = c.get('case')
        if not cid:
            continue
        st = c.get('driving_status') or c.get('status') or 'unknown'
        cur = cases.setdefault(cid, dict(status=st, expert=None, n=0))
        if st == 'passed':
            cur['status'] = 'passed'
        elif cur['status'] == 'passed' and st != 'passed':
            pass
    # expert: pick the file with most lines for each case
    best = {}
    for p in glob.glob(str(RUNS / '**' / 'expert.jsonl'), recursive=True):
        cid = ''
        parts = Path(p).parts
        import re
        prefixes = ('S1-', 'S2-', 'S3-', 'S4-', 'S5-', 'S6-', 'S7-', 'S8-', 'S9-', 'news8-')
        for part in parts:
            if part.startswith(prefixes):
                cid = part.split('.')[0]
                break
            m = re.match(r'^\d+[_-](S\d+-|news8-)', part)
            if m:
                cid = part.split('_', 1)[1] if '_' in part else part.split('-', 1)[1]
                cid = cid.split('.')[0]
                break
        if not cid:
            continue
        try:
            n = sum(1 for _ in open(p))
        except Exception:
            continue
        if n > best.get(cid, (0, ''))[0]:
            best[cid] = (n, p)
    for cid, (n, p) in best.items():
        cases.setdefault(cid, dict(status='no_session', expert=None, n=0))['expert'] = p
        cases[cid]['n'] = n
    return dict(sorted(cases.items()))


def telemetry_frame(row, case, status, i, total):
    img = Image.new('RGB', (W, H), (14, 16, 20))
    d = ImageDraw.Draw(img)
    sp = float((row.get('ego') or {}).get('speed', 0))
    ctrl = row.get('control') or {}
    thr, brake, steer = (float(ctrl.get(k, 0)) for k in ('throttle', 'brake', 'steer'))
    d.text((24, 16), 'TELEMETRY (no camera / no BEV feature) - NOT a video frame', fill=(255, 189, 46), font=FONT_TITLE)
    d.text((24, 48), 'case %s   status=%s   sample %d/%d   t=%.2fs   frame=%s'
           % (case, status, i + 1, total, float(row.get('simulation_time', 0)), row.get('frame_id')),
           fill=(232, 238, 245), font=FONT)
    # gauges
    def bar(label, value, y, color, maximum=1.0):
        d.text((24, y), label, fill=(160, 200, 255), font=FONT)
        x0, bw = 150, 420
        d.rectangle((x0, y + 2, x0 + bw, y + 18), fill=(40, 44, 52))
        frac = max(0.0, min(1.0, value / maximum))
        d.rectangle((x0, y + 2, x0 + int(bw * frac), y + 18), fill=color)
        d.text((x0 + bw + 10, y), '%.2f' % value, fill=(232, 238, 245), font=FONT)
    bar('speed m/s', sp, 92, (126, 231, 135), 8.0)
    bar('throttle', thr, 132, (126, 231, 135))
    bar('brake', brake, 172, (255, 120, 120))
    bar('steer', steer, 212, (160, 200, 255))
    # trajectory
    t = row.get('traj') or []
    if len(t) == 6:
        d.text((24, 260), 'planned trajectory (ego frame, next 3s)', fill=(160, 200, 255), font=FONT)
        ox, oy, scale = 300, 440, 55
        d.line((ox - 100, oy, ox + 700, oy), fill=(60, 66, 76), width=1)
        d.line((ox, oy - 150, ox, oy + 60), fill=(60, 66, 76), width=1)
        pts = [(ox + float(p[0]) * scale, oy + float(p[1]) * scale) for p in t]
        for a, b in zip(pts, pts[1:]):
            d.line((a[0], a[1], b[0], b[1]), fill=(126, 231, 135), width=4)
        for p in pts:
            d.ellipse((p[0] - 5, p[1] - 5, p[0] + 5, p[1] + 5), fill=(255, 189, 46))
    d.text((24, 480), 'This case has no saved camera/features (raw was slimmed). Data from expert.jsonl only.',
           fill=(139, 151, 168), font=FONT)
    return img


def nodata_frame(case, status):
    img = Image.new('RGB', (W, H), (14, 16, 20))
    d = ImageDraw.Draw(img)
    d.text((W // 2 - 130, H // 2 - 30), 'NO DATA', fill=(255, 120, 120), font=FONT_TITLE)
    d.text((W // 2 - 180, H // 2 + 10), 'case %s  status=%s' % (case, status), fill=(232, 238, 245), font=FONT)
    return img


def encode(frames_dir: Path, out: Path):
    imgs = sorted(glob.glob(str(frames_dir / '*.png')))
    if not imgs:
        return False
    lst = OUT / ('_tmp_' + out.stem + '.txt')
    with open(lst, 'w', encoding='utf-8') as fh:
        for f in imgs:
            fh.write("file '%s'\nduration %.4f\n" % (f, 1.0 / FPS))
    cmd = ['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error', '-f', 'concat', '-safe', '0',
           '-i', str(lst), '-r', str(FPS), '-c:v', 'libx264', '-preset', 'veryfast',
           '-crf', '23', '-pix_fmt', 'yuv420p', str(out)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    lst.unlink(missing_ok=True)
    return r.returncode == 0 and out.is_file()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    cases = collect_cases()
    entries = []
    for case, info in cases.items():
        front = OUT / (case + '_front.mp4')
        if front.is_file():
            entries.append((case, info['status'], 'front', front.name, 0))
            continue
        # real front jpgs but mp4 missing -> make it
        jpgs = sorted(glob.glob(str(FRONT / case / '*_front.jpg')))
        if jpgs:
            lst = OUT / ('_tmp_' + case + '.txt')
            with open(lst, 'w', encoding='utf-8') as fh:
                for f in jpgs:
                    fh.write("file '%s'\nduration %.4f\n" % (f, 1.0 / FPS))
            cmd = ['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error', '-f', 'concat', '-safe', '0',
                   '-i', str(lst), '-vf', 'scale=1024:512:flags=lanczos,setsar=1', '-r', str(FPS),
                   '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '23', '-pix_fmt', 'yuv420p', str(front)]
            r = subprocess.run(cmd, capture_output=True, text=True)
            lst.unlink(missing_ok=True)
            if r.returncode == 0:
                entries.append((case, info['status'], 'front', front.name, len(jpgs)))
                continue
        # telemetry
        p = info.get('expert')
        if p and info['n'] > 0:
            rows = []
            with open(p, encoding='utf-8', errors='replace') as fh:
                for i, line in enumerate(fh):
                    if i % STRIDE:
                        continue
                    try:
                        rows.append(json.loads(line))
                    except Exception:
                        continue
            if not rows:
                rows = [json.loads(open(p).readline())]
            tmp = OUT / ('_tele_' + case)
            tmp.mkdir(exist_ok=True)
            for f in tmp.glob('*.png'):
                f.unlink()
            for i, r in enumerate(rows):
                telemetry_frame(r, case, info['status'], i, len(rows)).save(tmp / ('%05d.png' % i))
            out = OUT / (case + '_telemetry.mp4')
            ok = encode(tmp, out)
            for f in tmp.glob('*.png'):
                f.unlink()
            tmp.rmdir()
            if ok:
                entries.append((case, info['status'], 'telemetry', out.name, len(rows)))
                continue
        # nodata
        tmp = OUT / ('_nodata_' + case)
        tmp.mkdir(exist_ok=True)
        nodata_frame(case, info['status']).save(tmp / '00000.png')
        out = OUT / (case + '_nodata.mp4')
        ok = encode(tmp, out)
        for f in tmp.glob('*.png'):
            f.unlink()
        tmp.rmdir()
        if ok:
            entries.append((case, info['status'], 'nodata', out.name, 1))

    with open(OUT / 'index.html', 'w', encoding='utf-8') as fh:
        fh.write('<!DOCTYPE html><html><head><meta charset="utf-8"><title>IVFC 全 case 审查视频</title>'
                 '<style>body{background:#0e1014;color:#e8eef5;font-family:"Segoe UI","Microsoft YaHei",sans-serif;'
                 'padding:20px}.g{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}.c{background:#191b20;'
                 'border:1px solid #343a44;border-radius:8px;padding:10px}h3{margin:0 0 6px;font-size:14px}'
                 'video{width:100%;border-radius:4px}.tag{font-size:11px;color:#8b97a8}</style></head><body>'
                 '<h1>IVFC 全 case 审查视频</h1><div class="g">')
        for case, status, kind, name, n in entries:
            fh.write('<div class="c"><h3>%s <span class="tag">%s · %s · %s frames</span></h3>'
                     '<video controls preload="metadata" src="%s"></video></div>'
                     % (case, status, kind, n, name))
        fh.write('</div></body></html>')
    print('videos', len(entries), '->', OUT)
    from collections import Counter
    print('kinds', dict(Counter(e[2] for e in entries)))
    print('statuses', dict(Counter(e[1] for e in entries)))


if __name__ == '__main__':
    main()
