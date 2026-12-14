#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""A/B 对照：开源 agent 官方控制律 vs 当前移植版（不写 state.json）。

用法（工作站）：
  python3 tools/ab_official_control.py <trial_index> <case> [0|1|both]

从 state.json history 取指定 trial 的参数（固定参数，保证单一变量），
构建派生镜像时注入 IVFC_OFFICIAL_CONTROL=0/1，跑同一 case 并诊断。
不修改 state.json / cases.json，不碰其它进程。
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rl_policy_search as r  # noqa: E402


def _verify_image(tag: str, build: Path, rels: list[str]) -> None:
    """校验镜像内被 COPY 的文件与源文件 md5 一致，防止静默用旧层。"""
    names = [rel for rel in rels if (build / rel).is_file()]
    if not names:
        return
    script = ';'.join(
        'md5sum /app/ivfc_agent/%s' % rel for rel in names)
    proc = subprocess.run(
        ['docker', 'run', '--rm', '--entrypoint', 'sh', tag, '-c', script],
        capture_output=True, text=True, timeout=300)
    if proc.returncode != 0:
        raise RuntimeError('镜像校验失败（%s）：%s' % (tag, proc.stderr[-500:]))
    inside = {}
    for line in proc.stdout.splitlines():
        digest, _, path = line.partition('  ')
        if path:
            inside[path.strip()] = digest.strip()
    for rel in names:
        local = hashlib.md5((build / rel).read_bytes()).hexdigest()
        got = inside.get('/app/ivfc_agent/%s' % rel)
        if got != local:
            raise RuntimeError(
                '镜像 %s 内 %s 与源文件不一致（镜像=%s 源=%s），'
                '可能命中旧构建缓存' % (tag, rel, got, local))
    print('镜像校验 OK：%d 个文件 md5 一致' % len(names), flush=True)


def build_and_run(params: dict, case: str, official: str, tag: str,
                  extra_env: dict | None = None) -> dict:
    build = Path('/tmp/ivfc_ab_build_%s' % official)
    if build.exists():
        shutil.rmtree(build)
    build.mkdir()
    agent_src = r.WS / 'sdk' / 'examples' / 'ivfc_agent'
    base_image = os.environ.get(
        'IVFC_AB_BASE_IMAGE', 'myteam/model:automot-agent-port').strip()
    if not base_image:
        base_image = 'myteam/model:automot-agent-port'
    lines = ['FROM %s' % base_image]
    copied = []
    for rel in ('contracts.py', 'config.py', 'controller.py', 'policy.py', 'safety.py',
                'safety_layer.py', 'runtime.py', 'ego_state.py', 'route.py', 'sensors.py',
                'telemetry.py', 'ivfc_bev.py', 'ukf.py', 'bev.py', 'geometry.py',
                'ego_encoder.py', 'expert_avoidance.py',
                'lidar_fusion.py', 'parking_escape.py', 'models/automot_backend.py',
                'models/automot_agent_backend.py', 'models/automot_loader.py',
                'models/factory.py', 'models/rule_backend.py',
                'models/remote_backend.py'):
        source = agent_src / rel
        if not source.is_file():
            continue
        target = build / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
        copied.append(rel)
        lines.append('COPY --chown=1000:1000 %s /app/ivfc_agent/%s' % (rel, rel))
    for k, v in params.items():
        lines.append('ENV %s=%s' % (k, r.env_literal(v)))
    for k, v in (extra_env or {}).items():
        lines.append('ENV %s=%s' % (k, v))
    lines.append('ENV IVFC_OFFICIAL_CONTROL=%s' % official)
    (build / 'Dockerfile').write_text('\n'.join(lines) + '\n')
    # COPY 层按文件内容做缓存校验，改了源文件会自动失效，无需 --no-cache。
    proc = subprocess.run(
        ['docker', 'build', '-f', 'Dockerfile', '-t', tag, '.'],
        cwd=build, capture_output=True, text=True, timeout=900)
    if proc.returncode != 0:
        raise RuntimeError('docker build 失败：%s' % proc.stderr[-800:])
    _verify_image(tag, build, copied)

    stamp = time.strftime('%Y%m%d-%H%M%S')
    out = r.D / ('ab_%s_%s_%s' % (official, stamp, case)) / case
    out.parent.mkdir(parents=True, exist_ok=True)
    cmd = ['python3', 'controller.py',
           '--environment-image', 'competition-environment:public-v1',
           '--agent-image', tag, '--case', case, '--view', 'front', '--skip-check',
           '--sim-gpu', '0', '--agent-gpu', '0', '--agent-cpus', '4',
           '--agent-memory', '20g', '--timeout', '600',
           '--startup-timeout', '600', '--step-timeout', '60',
           '--output', str(out)]
    proc = subprocess.run(cmd, cwd=r.WS, capture_output=True, text=True, timeout=1500)
    (out.parent / 'controller.log').write_text(
        'rc=%s\n=== STDOUT ===\n%s\n=== STDERR ===\n%s\n'
        % (proc.returncode, proc.stdout, proc.stderr), encoding='utf-8')
    print('controller rc=%s out=%s' % (proc.returncode, out.parent), flush=True)
    if proc.returncode != 0:
        print('stderr tail:', proc.stderr[-800:], flush=True)
    info = r.diagnose(out.parent)
    info['official'] = official
    info['root'] = str(out.parent)
    return info


def main():
    if len(sys.argv) < 3:
        print('usage: ab_official_control.py <trial_index> <case> [0|1|both]')
        return 2
    idx = int(sys.argv[1])
    case = sys.argv[2]
    mode = sys.argv[3] if len(sys.argv) > 3 else 'both'
    state = json.loads(r.STATE.read_text())
    params = dict(state['history'][idx]['params'])
    # 可选覆盖：KEY=VALUE ...（例如 IVFC_AUTOMOT_LOOKAHEAD_M=10）
    extra_env = {}
    for token in sys.argv[4:]:
        if '=' in token:
            key, value = token.split('=', 1)
            extra_env[key.strip()] = value.strip()
    print('params from history[%d], case=%s, mode=%s, extra_env=%s'
          % (idx, case, mode, extra_env), flush=True)
    results = []
    modes = ('0', '1') if mode == 'both' else (mode,)
    for official in modes:
        # 稳定 tag：COPY 层按内容校验，代码变了会自动重建，不必每次新 tag。
        info = build_and_run(params, case, official,
                             'myteam/model:ab-official-%s' % official,
                             extra_env=extra_env)
        results.append(info)
        print(json.dumps(info, ensure_ascii=False, default=str), flush=True)
    return 0


if __name__ == '__main__':
    sys.exit(main())
