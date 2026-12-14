#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""只读检查官方 AutoMoT 权重是否就绪（P0-1 前置，不下载、不修改任何文件）。

用法：
    python3 Open_Docker/tools/check_official_weights.py
    python3 Open_Docker/tools/check_official_weights.py /path/to/checkpoints

判定条件（与 automot_utils.load_model_mot 的实际读取一致）：
  1. config.json 含 text_config 与 vision_config（Qwen3VL 配置来源）
  2. tokenizer.json 或 tokenizer_config.json 至少一个存在
  3. model.safetensors / model-*.safetensors / ema.safetensors 至少一个存在
  4. BEV encoder 权重在 model.safetensors 内以 `bev_encoder.*` 前缀共存（需 safetensors 库才能核验；本脚本只看文件存在）
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CANDIDATES = [
    ROOT / 'Open_Docker' / 'weights' / 'automot',
    Path('/home/root1/桌面/autocar/Automot/checkpoints'),
    Path('/home/root1/桌面/autocar/Automot/weights/automot'),
]


def candidate_dirs(explicit: str | None) -> list[Path]:
    out: list[Path] = []
    if explicit:
        out.append(Path(explicit).expanduser())
    for key in ('AUTOMOT_MODEL_PATH', 'QWEN3VL_PATH'):
        value = os.environ.get(key)
        if value:
            out.append(Path(value).expanduser())
    out.extend(DEFAULT_CANDIDATES)
    seen, result = set(), []
    for p in out:
        key = str(p)
        if key not in seen:
            seen.add(key)
            result.append(p)
    return result


def inspect(path: Path) -> dict:
    report: dict = {'path': str(path), 'exists': path.is_dir(), 'checks': {}, 'ready': False}
    if not path.is_dir():
        report['note'] = '目录不存在'
        return report
    config_path = path / 'config.json'
    config_ok = False
    if config_path.is_file():
        try:
            cfg = json.loads(config_path.read_text(encoding='utf-8'))
            config_ok = isinstance(cfg.get('text_config'), dict) and isinstance(cfg.get('vision_config'), dict)
        except (OSError, ValueError):
            config_ok = False
    report['checks']['config.json(text_config+vision_config)'] = config_ok
    report['checks']['tokenizer'] = (path / 'tokenizer.json').is_file() or (path / 'tokenizer_config.json').is_file()

    weights = sorted(
        [p.name for p in path.glob('model-*.safetensors')]
        + [p.name for p in path.glob('*.safetensors')]
    )
    report['checks']['safetensors'] = bool(weights)
    report['weights'] = weights[:10]
    report['ready'] = all(report['checks'].values())
    return report


def main() -> int:
    explicit = sys.argv[1] if len(sys.argv) > 1 else None
    reports = [inspect(p) for p in candidate_dirs(explicit)]
    ready = [r for r in reports if r['ready']]
    print('=== 官方 AutoMoT 权重就绪检查（只读） ===')
    for r in reports:
        print('\n- {path}: {state}'.format(
            path=r['path'], state='READY' if r['ready'] else r.get('note', 'MISSING')))
        for name, ok in r.get('checks', {}).items():
            print('    {0} {1}'.format('[OK]' if ok else '[--]', name))
        if r.get('weights'):
            print('    files: ' + ', '.join(r['weights']))
    print('\n=== 结论 ===')
    if ready:
        print('READY: ' + ready[0]['path'])
        print('下一步：构建 Dockerfile.automot → controller --check-only → S1-0001 冒烟')
        return 0
    print('NOT READY：未找到完整官方权重。')
    print('请从 HuggingFace Oscar-Huang/AutoMoT 下载到授权目录，不要伪造或用其它模型替代。')
    return 1


if __name__ == '__main__':
    raise SystemExit(main())
