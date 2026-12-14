#!/usr/bin/env python3
"""IVFC 自动推进守护脚本（只读监控 + 触发下一步，不改任何数据）。

作用：在本机/工作站的后台任务完成后，按 docs/IVFC_PHASE_PLAN.md 的 Phase 1-5
自动推进。本脚本只输出"下一步该做什么"和状态，不执行删除/清理/跨目录操作；
真正的动作由 Agent（我）在收到通知后执行，符合"不影响他人任务和数据"的约束。

用法：
    python3 tools/auto_orchestrator.py            # 查看当前状态与下一步
    python3 tools/auto_orchestrator.py --watch     # 每 60 秒刷新（前台，Ctrl+C 退出）
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time

BASE = '/home/husky/IdeaProjects/ivfc2026'
OD = BASE + '/Open_Docker'
SSH = ['ssh', '-o', 'BatchMode=yes', '-o', 'ConnectTimeout=10', 'root1@192.168.50.2']
WS = '/home/root1/桌面/autocar/Open_Docker'


def local(cmd: str) -> str:
    try:
        return subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=15).stdout.strip()
    except Exception as e:
        return f'<err {e}>'


def remote(cmd: str) -> str:
    try:
        return subprocess.run(SSH + [cmd], capture_output=True, text=True, timeout=20).stdout.strip()
    except Exception as e:
        return f'<ssh err {e}>'


def status() -> dict:
    s = {}
    # r4 训练
    s['r4_proc'] = remote(f'P=$(cat {WS}/sft_train_r4.pid 2>/dev/null); [ -n "$P" ] && ps -o etime,%cpu -p "$P" 2>/dev/null | tail -1 || echo finished')
    s['r4_step'] = remote(f'grep "epoch=" {WS}/sft_train_r4.log 2>/dev/null | tail -1')
    s['r4_saved'] = remote(f'find {WS}/sft_out_diverse_r4 -name adapter_model.safetensors -printf "%s bytes\\n" 2>/dev/null')
    # 工作站资源
    s['ws_gpu'] = remote('nvidia-smi --query-gpu=memory.used --format=csv,noheader')
    s['ws_disk'] = remote('df -h / | tail -1')
    s['ws_mem'] = remote('free -g | awk "NR==2{print \\$7\\" GB avail\\"}"')
    s['others'] = remote('nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader | grep -v "$(cat ' + WS + '/sft_train_r4.pid 2>/dev/null)" | grep -v "^$" || echo "无他人GPU任务"')
    # 本机资产
    s['cases'] = local(f'wc -l < {OD}/autopilot_collect/high_quality_cases.tsv 2>/dev/null || echo 0')
    s['full_data'] = local(f'du -sh {OD}/autopilot_collect/runs/full-* 2>/dev/null | tail -1')
    s['prepared'] = local(f'find {OD}/data/precomputed -name "*.pt" 2>/dev/null | wc -l')
    s['local_service'] = local('systemctl --user is-active ivfc-full-smoke.service 2>/dev/null || echo inactive')
    return s


def next_action(s: dict):
    if 'finished' not in s['r4_proc'] and s['r4_proc'] and not s['r4_proc'].startswith('<err'):
        return '⏳ r4 训练进行中 → 等待完成；同时可并行：执行 S1-0001 真实 BEV 特征预计算（本机授权目录）'
    if not s['r4_saved']:
        return '⚠️ r4 进程已结束但未找到 adapter → 检查 sft_train_r4.log 末尾错误'
    return ('✅ r4 完成（LoRA 已保存）→ 下一步：① 评估过拟合风险 ② 用 S1-0001 真实 BEV .pt 做 r5 '
            '（micro-batch 1 + grad_accum 8 + lr 3e-5 + replay 10-20%）③ 起 remote 模型服务做闭环测试（安全层强制注入）')


def show():
    s = status()
    print('===== IVFC 自动推进状态 =====')
    print(f'r4 进程     : {s["r4_proc"]}')
    print(f'r4 最新     : {s["r4_step"][-160:]}')
    print(f'r4 adapter  : {s["r4_saved"] or "尚未保存"}')
    print(f'工作站 GPU  : {s["ws_gpu"]}')
    print(f'工作站磁盘  : {s["ws_disk"]}')
    print(f'工作站内存  : {s["ws_mem"]}')
    print(f'他人 GPU 任务: {s["others"]}')
    print(f'高质量 case : {s["cases"]} 条')
    print(f'完整范式数据: {s["full_data"] or "无"}')
    print(f'已生成 .pt  : {s["prepared"]}')
    print(f'本机采集服务: {s["local_service"]}')
    print(f'\n下一步 → {next_action(s)}')
    print('\n路线见 docs/IVFC_PHASE_PLAN.md；安全权限与服务配置已写入该文件。')


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--watch', action='store_true')
    a = p.parse_args()
    while True:
        os.system('clear' if a.watch else 'true')
        show()
        if not a.watch:
            break
        try:
            time.sleep(60)
        except KeyboardInterrupt:
            break


if __name__ == '__main__':
    main()
