# -*- coding: utf-8 -*-
"""Convert collect_sft samples into the AutoMoT SFT JSONL schema.

Maps:
    target_point + next_target_point + speed -> official prompt string
    control                                  -> decision token sequence
    future_3s_waypoints                      -> traj (6x2)

默认保持旧的三段式 control 映射不变；``--meta-actions`` 打开后改用
``meta_action_tokens`` 从 6x2 轨迹反推 now/+1s/+2s 的纵横向组合。
``--decision-vocab-out`` 可同步写出与所选映射匹配的 decision_vocab.json。
"""
from __future__ import annotations

import argparse
import json
import os
import sys

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_HERE)
_EXAMPLES = os.path.join(_ROOT, 'sdk', 'examples')
if _EXAMPLES not in sys.path:
    sys.path.insert(0, _EXAMPLES)
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

from ivfc_agent.models.prompt import build_prompt  # noqa: E402

import meta_action_tokens  # noqa: E402


def legacy_decision_vocab() -> dict:
    """旧映射的 5^3=125 个三段 token -> id（与 --decision-vocab 兼容）。"""
    words = ('stop', 'right', 'left', 'accelerate', 'constant')
    sequences = ['%s, %s, %s' % (a, b, c)
                 for a in words for b in words for c in words]
    return {token: index for index, token in enumerate(sorted(sequences))}


def build_decision_vocab(meta_actions: bool = False) -> dict:
    """按当前映射生成完整的 decision_vocab.json 内容。"""
    return (meta_action_tokens.meta_action_vocab() if meta_actions
            else legacy_decision_vocab())


def decision_token(control: dict) -> str:
    steer = float(control.get('steer', 0.0))
    throttle = float(control.get('throttle', 0.0))
    brake = float(control.get('brake', 0.0))
    if brake > 0.5:
        return 'stop, stop, stop'
    if steer > 0.08:
        return 'right, right, right'
    if steer < -0.08:
        return 'left, left, left'
    if throttle > 0.2:
        return 'accelerate, accelerate, accelerate'
    return 'constant, constant, constant'


def convert(in_path: str, out_path: str, meta_actions: bool = False,
            decision_vocab_out: str | None = None) -> int:
    kept, skipped = 0, 0
    with open(in_path, encoding='utf-8') as fin, open(out_path, 'w', encoding='utf-8') as fout:
        for line in fin:
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)
            traj = row.get('future_3s_waypoints')
            if not isinstance(traj, list) or len(traj) != 6:
                skipped += 1
                continue
            tp = np.asarray(row.get('target_point', [0.0, 0.0]), dtype=np.float32)
            ntp = np.asarray(row.get('next_target_point', [10.0, 0.0]), dtype=np.float32)
            speed = float(row.get('ego', {}).get('speed', 0.0))
            token = (meta_action_tokens.decision_token(traj, speed, row.get('control', {}))
                     if meta_actions else decision_token(row.get('control', {})))
            out = {
                'prompt': build_prompt(speed, tp, ntp),
                'decision_token': token,
                'traj': traj,
                'bev_feature': None,
                'source_frame': row.get('frame_id'),
                'case_id': row.get('case_id'),
                'route_sha256': row.get('route_sha256'),
            }
            fout.write(json.dumps(out, ensure_ascii=False) + '\n')
            kept += 1
    print('wrote %d samples -> %s (skipped %d)' % (kept, out_path, skipped))
    if decision_vocab_out:
        count = meta_action_tokens.write_decision_vocab(
            decision_vocab_out, build_decision_vocab(meta_actions))
        print('wrote %d decision tokens -> %s' % (count, decision_vocab_out))
    return kept


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument('input')
    p.add_argument('-o', '--out', required=True)
    p.add_argument('--meta-actions', action='store_true',
                   help='从 6x2 轨迹生成 now/+1s/+2s 纵横向 meta-action token')
    p.add_argument('--decision-vocab-out', default=None,
                   help='同步写出 --decision-vocab 可直接加载的 JSON 词表')
    a = p.parse_args()
    convert(a.input, a.out, meta_actions=a.meta_actions,
            decision_vocab_out=a.decision_vocab_out)


if __name__ == '__main__':
    main()
