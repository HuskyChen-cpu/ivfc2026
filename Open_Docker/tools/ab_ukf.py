#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""A/B: 定位漂移场景下 UKF 开/关对照（不写 state.json）。

用法: python3 tools/ab_ukf.py <trial_index> <case>
复用 ab_official_control 的镜像构建与跑 case 逻辑，仅切换 IVFC_USE_UKF。
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rl_policy_search as r  # noqa: E402


def run(params: dict, case: str, ukf: str, tag: str) -> dict:
    build = Path('/tmp/ivfc_ukf_build_%s' % ukf)
    if build.exists():
        shutil.rmtree(build)
    build.mkdir()
    src = r.WS / 'sdk' / 'examples' / 'ivfc_agent'
    lines = ['FROM myteam/model:automot-agent-port']
    for rel in ('contracts.py', 'config.py', 'controller.py', 'policy.py', 'safety.py',
                'safety_layer.py', 'runtime.py', 'ego_state.py', 'route.py', 'sensors.py',
                'telemetry.py', 'ivfc_bev.py', 'ukf.py', 'bev.py', 'geometry.py',
                'ego_encoder.py', 'expert_avoidance.py',
                'lidar_fusion.py', 'parking_escape.py', 'models/automot_backend.py',
                'models/automot_agent_backend.py', 'models/automot_loader.py',
                'models/factory.py', 'models/rule_backend.py',
                'models/remote_backend.py'):
        s = src / rel
        if s.is_file():
            t = build / rel
            t.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(s, t)
            lines.append('COPY --chown=1000:1000 %s /app/ivfc_agent/%s' % (rel, rel))
    for k, v in params.items():
        lines.append('ENV %s=%s' % (k, r.env_literal(v)))
    lines.append('ENV IVFC_USE_UKF=%s' % ukf)
    (build / 'Dockerfile').write_text('\n'.join(lines) + '\n')
    subprocess.run(['docker', 'build', '-f', 'Dockerfile', '-t', tag, '.'],
                   cwd=build, capture_output=True, text=True, timeout=900)
    stamp = time.strftime('%Y%m%d-%H%M%S')
    out = r.D / ('ukf_%s_%s_%s' % (ukf, stamp, case)) / case
    out.parent.mkdir(parents=True, exist_ok=True)
    cmd = ['python3', 'controller.py',
           '--environment-image', 'competition-environment:public-v1',
           '--agent-image', tag, '--case', case, '--view', 'front', '--skip-check',
           '--sim-gpu', '0', '--agent-gpu', '0', '--agent-cpus', '4',
           '--agent-memory', '20g', '--timeout', '600',
           '--startup-timeout', '600', '--step-timeout', '60',
           '--output', str(out)]
    p = subprocess.run(cmd, cwd=r.WS, capture_output=True, text=True, timeout=1500)
    (out.parent / 'controller.log').write_text(p.stdout + p.stderr, encoding='utf-8')
    info = r.diagnose(out.parent)
    info['ukf'] = ukf
    info['root'] = str(out.parent)
    return info


def main():
    idx = int(sys.argv[1]) if len(sys.argv) > 1 else 187
    case = sys.argv[2] if len(sys.argv) > 2 else 'S7-0033'
    s = json.loads(r.STATE.read_text())
    params = dict(s['history'][idx]['params'])
    print('params history[%d], case=%s' % (idx, case), flush=True)
    for ukf in ('0', '1'):
        info = run(params, case, ukf, 'myteam/model:ab-ukf-%s' % ukf)
        print(json.dumps(info, ensure_ascii=False, default=str), flush=True)


if __name__ == '__main__':
    main()
