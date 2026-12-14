#!/usr/bin/env python3
"""把每个 case 的前视帧卡合成 mp4，供人工审查。纯本地，只读 viewer_frames。"""
from __future__ import annotations
import glob
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / 'tools' / 'viewer_frames'
OUT = ROOT / 'tools' / 'review_videos'
FPS = 5


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    made, failed = [], []
    for case_dir in sorted(SRC.iterdir()):
        if not case_dir.is_dir():
            continue
        frames = sorted(glob.glob(str(case_dir / '*_front.jpg')),
                        key=lambda p: int(Path(p).stem.split('_')[0]))
        if not frames:
            continue
        list_path = OUT / (case_dir.name + '.concat.txt')
        with open(list_path, 'w', encoding='utf-8') as fh:
            for f in frames:
                fh.write("file '%s'\nduration %.4f\n" % (f, 1.0 / FPS))
        out_path = OUT / (case_dir.name + '_front.mp4')
        cmd = ['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error',
               '-f', 'concat', '-safe', '0', '-i', str(list_path),
               '-vf', 'scale=1024:512:flags=lanczos,setsar=1',
               '-r', str(FPS), '-c:v', 'libx264', '-preset', 'veryfast',
               '-crf', '23', '-pix_fmt', 'yuv420p', str(out_path)]
        r = subprocess.run(cmd, capture_output=True, text=True)
        list_path.unlink(missing_ok=True)
        if r.returncode == 0 and out_path.is_file():
            made.append((case_dir.name, len(frames), out_path.stat().st_size // 1024))
        else:
            failed.append((case_dir.name, r.stderr[-300:]))
    print('made', len(made), 'videos in', OUT)
    for name, n, kb in made:
        print('  %-12s frames=%-4d %6d KB' % (name, n, kb))
    for name, err in failed:
        print('  FAILED', name, err)


if __name__ == '__main__':
    main()
