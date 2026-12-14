#!/usr/bin/env python3
"""查看工作站 AutoMoT SFT 训练进度（只读，不改任何东西）。

用法：
    python3 tools/train_progress.py            # 默认看 sft_train_r3.log
    python3 tools/train_progress.py r2          # 看 sft_train_r2.log
    python3 tools/train_progress.py --watch     # 每 10 秒刷新
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import time

BASE = '/home/root1/桌面/autocar/Open_Docker'
SSH = ['ssh', '-o', 'BatchMode=yes', '-o', 'ConnectTimeout=10', 'root1@192.168.50.2']

STEP_RE = re.compile(r'epoch=(\d+) step=(\d+) ce=([\d.]+) l1=([\d.]+) loss=([\d.]+)')


def ssh_cmd(cmd: str) -> str:
    try:
        r = subprocess.run(SSH + [cmd], capture_output=True, text=True, timeout=20)
        return r.stdout.strip()
    except Exception as e:
        return f'<ssh error: {e}>'


def get_status(tag: str) -> dict:
    log = f'{BASE}/sft_train_{tag}.log'
    pid = f'{BASE}/sft_train_{tag}.pid'
    out = {}
    out['proc'] = ssh_cmd(f'P=$(cat {pid} 2>/dev/null); [ -n "$P" ] && ps -o pid,etime,%cpu,rss,stat -p "$P" 2>/dev/null | tail -1 || echo "已结束"')
    out['gpu'] = ssh_cmd('nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv,noheader')
    out['log'] = ssh_cmd(f'tail -40 {log} 2>/dev/null')
    out['saved'] = ssh_cmd(f'find {BASE}/sft_out_diverse_{tag}/final -type f -printf "%f %s\\n" 2>/dev/null | head')
    out['disk'] = ssh_cmd('df -h / | tail -1')
    return out


def parse_steps(log: str):
    rows = []
    for line in log.splitlines():
        m = STEP_RE.search(line)
        if m:
            rows.append(dict(epoch=int(m[1]), step=int(m[2]),
                             ce=float(m[3]), l1=float(m[4]), total=float(m[5])))
    return rows


def show(tag: str):
    s = get_status(tag)
    rows = parse_steps(s['log'])
    print(f'===== AutoMoT SFT 第 {tag} 轮进度 =====')
    print(f'进程: {s["proc"]}')
    print(f'GPU : {s["gpu"]}')
    print(f'磁盘: {s["disk"]}')
    if rows:
        last = rows[-1]
        total_steps = {'r2': 16083, 'r3': 16083, 'r4': 16083}.get(tag, 0)
        pct = f'{last["step"]/total_steps*100:.1f}%' if total_steps else '?'
        ces = [r['ce'] for r in rows]
        l1s = [r['l1'] for r in rows]
        # 最近 20 步均值 vs 前 20 步均值，看趋势
        recent = ces[-20:] if len(ces) >= 20 else ces
        early = ces[:20] if len(ces) >= 20 else ces
        print(f'\n步数: {last["step"]}/{total_steps} ({pct})  epoch={last["epoch"]}')
        print(f'最近 loss: ce={last["ce"]:.3f} l1={last["l1"]:.3f} total={last["total"]:.3f}')
        print(f'CE 均值: 早期 {sum(early)/len(early):.2f} → 最近 {sum(recent)/len(recent):.2f}  '
              f'({"下降 ✅" if sum(recent)<sum(early) else "未降 ⚠️"})')
        print(f'CE 范围: {min(ces):.2f} – {max(ces):.2f}   L1 范围: {min(l1s):.3f} – {max(l1s):.3f}')
        print('\n最近 5 条:')
        for r in rows[-5:]:
            print(f'  step={r["step"]:>6} ce={r["ce"]:6.2f} l1={r["l1"]:.3f} loss={r["total"]:6.2f}')
    else:
        print('\n暂无 loss 日志（可能还在加载 13GB checkpoint）')
        print(s['log'][-400:])
    if s['saved']:
        print(f'\n已保存: \n{s["saved"]}')


def main():
    p = argparse.ArgumentParser()
    p.add_argument('tag', nargs='?', default='r3', help='轮次 tag: r2/r3，默认 r3')
    p.add_argument('--watch', action='store_true', help='每 10 秒刷新')
    a = p.parse_args()
    while True:
        os.system('clear' if a.watch else 'true')
        show(a.tag)
        if not a.watch:
            break
        try:
            time.sleep(10)
        except KeyboardInterrupt:
            break


if __name__ == '__main__':
    main()
