# -*- coding: utf-8 -*-
"""把 CARLA Autopilot 采集的专家数据转换成 AutoMoT SFT JSONL。

与 ``convert_collect_sft.py`` 输出 schema 保持一致，额外带 ``source`` 标记：
    prompt / decision_token / traj / bev_feature / source_frame /
    case_id / route_sha256 / source

输入支持：单个 expert.jsonl、glob、多个文件、runs 根目录（自动递归找
``autopilot/expert.jsonl``）。case_id / route_sha256 优先取行内字段，其次从
autopilot/manifest.json、evaluation/case/case.json 等邻近清单推断，最后从
``0001-S1-0001`` 这类目录名推断。
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import sys
from collections import Counter

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
# 与 convert_collect_sft.py 一致：注入 SDK examples 路径后复用其 decision_token / build_prompt
_EXAMPLES = os.path.join(os.path.dirname(_HERE), 'sdk', 'examples')
if _EXAMPLES not in sys.path:
    sys.path.insert(0, _EXAMPLES)
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

from convert_collect_sft import (  # noqa: E402
    build_decision_vocab, build_prompt, decision_token,
)
import meta_action_tokens  # noqa: E402

SOURCE_NAME = 'carla_autopilot'
_MANIFEST_NAMES = ('manifest.json', 'case.json', 'run_manifest.json')


def resolve_inputs(specs) -> list[str]:
    """把 CLI 输入展开成去重后的 expert.jsonl 路径列表。

    - 含 glob 通配符：交给 glob 展开；命中的目录继续按 runs 根目录处理
    - 目录：递归查找 ``**/autopilot/expert.jsonl``（也兼容目录本身就是 autopilot）
    - 文件：直接使用
    """
    found: list[str] = []
    for spec in specs:
        if any(ch in spec for ch in '*?['):
            matches = sorted(glob.glob(spec, recursive=True))
        else:
            matches = [spec]

        expanded: list[str] = []
        for match in matches:
            if os.path.isdir(match):
                expanded.extend(sorted(glob.glob(
                    os.path.join(match, '**', 'autopilot', 'expert.jsonl'),
                    recursive=True,
                )))
                direct = os.path.join(match, 'expert.jsonl')
                if os.path.isfile(direct):
                    expanded.append(direct)
            else:
                expanded.append(match)

        if not expanded:
            print('warning: no expert.jsonl matched: %s' % spec, file=sys.stderr)
        for path in expanded:
            if not os.path.isfile(path):
                continue
            norm = os.path.normpath(os.path.abspath(path))
            if norm not in found:
                found.append(norm)
    return found


def _find_key(obj, key: str):
    """在 JSON 清单里递归找字段：先查顶层，再按广度向下找第一个非空值。"""
    if isinstance(obj, dict):
        if obj.get(key) is not None:
            return obj[key]
        for value in obj.values():
            found = _find_key(value, key)
            if found is not None:
                return found
    elif isinstance(obj, list):
        for value in obj:
            found = _find_key(value, key)
            if found is not None:
                return found
    return None


def load_context(path: str) -> dict:
    """从 expert.jsonl 附近的 manifest / case.json 推断 case 元信息。"""
    ctx: dict = {}
    directory = os.path.dirname(os.path.abspath(path))
    search_dirs = [directory]
    parent = directory
    for _ in range(4):  # autopilot -> evaluation/case -> case 目录 -> run 目录
        parent = os.path.dirname(parent)
        if not parent or parent in search_dirs:
            break
        search_dirs.append(parent)

    for directory in search_dirs:
        for name in _MANIFEST_NAMES:
            manifest = os.path.join(directory, name)
            if not os.path.isfile(manifest):
                continue
            try:
                with open(manifest, encoding='utf-8') as f:
                    data = json.load(f)
            except (OSError, ValueError):
                continue
            for key in ('case_id', 'route_sha256'):
                if ctx.get(key) is None:
                    value = _find_key(data, key)
                    if value is not None:
                        ctx[key] = value

    if ctx.get('case_id') is None:
        # 形如 0001-S1-0001 的目录名去掉运行序号
        for part in os.path.normpath(path).split(os.sep):
            if len(part) > 5 and part[0].isdigit() and '-' in part:
                ctx['case_id'] = part.split('-', 1)[1]
                break
    return ctx


def _is_number(value) -> bool:
    if isinstance(value, bool):
        return False
    try:
        float(value)
    except (TypeError, ValueError):
        return False
    return True


def validate_row(row: dict) -> str | None:
    """校验一行 expert 数据，返回跳过原因（None 表示可用）。"""
    traj = row.get('traj')
    if (not isinstance(traj, list) or len(traj) != 6
            or any(not isinstance(p, (list, tuple)) or len(p) != 2
                   or not all(_is_number(v) for v in p) for p in traj)):
        return 'bad_traj'

    control = row.get('control')
    if (not isinstance(control, dict)
            or any(key not in control or not _is_number(control[key])
                   for key in ('throttle', 'brake', 'steer'))):
        return 'missing_control'

    ego = row.get('ego')
    speed = ego.get('speed') if isinstance(ego, dict) else None
    if not _is_number(speed) or float(speed) < 0.0 or float(speed) > 60.0:
        return 'bad_speed'
    return None


def convert(inputs, out_path: str, stride: int = 1, max_samples: int = 0,
            case_id: str | None = None,
            route_sha256: str | None = None,
            meta_actions: bool = False,
            decision_vocab_out: str | None = None) -> dict:
    """读取所有输入、过滤/去重后写出 SFT JSONL，返回并打印统计信息。

    ``meta_actions=True`` 时改用 6x2 轨迹反推 now/+1s/+2s 的纵横向组合，
    名字与官方 token 词表一致；默认关闭以兼容旧数据。
    """
    if stride < 1:
        raise ValueError('stride 必须 >= 1')
    if max_samples < 0:
        raise ValueError('max_samples 必须 >= 0')

    files = resolve_inputs(list(inputs))
    if not files:
        raise FileNotFoundError('没有找到任何 expert.jsonl')

    total = 0
    kept = 0
    skipped_reasons: Counter = Counter()
    decisions: Counter = Counter()
    cases: Counter = Counter()
    seen: set[tuple] = set()

    out_dir = os.path.dirname(os.path.abspath(out_path))
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)

    with open(out_path, 'w', encoding='utf-8') as fout:
        for path in files:
            ctx = load_context(path)
            with open(path, encoding='utf-8') as fin:
                frame_index = 0
                for line in fin:
                    line = line.strip()
                    if not line:
                        continue
                    total += 1
                    frame_index += 1
                    if (frame_index - 1) % stride != 0:
                        skipped_reasons['stride'] += 1
                        continue
                    if max_samples and kept >= max_samples:
                        skipped_reasons['max_samples'] += 1
                        continue

                    try:
                        row = json.loads(line)
                    except ValueError:
                        skipped_reasons['bad_json'] += 1
                        continue
                    if not isinstance(row, dict):
                        skipped_reasons['bad_json'] += 1
                        continue

                    reason = validate_row(row)
                    if reason:
                        skipped_reasons[reason] += 1
                        continue

                    row_case = row.get('case_id') or ctx.get('case_id') or case_id
                    row_route = (row.get('route_sha256') or ctx.get('route_sha256')
                                 or route_sha256)
                    dedup_key = (row_case, row.get('frame_id'))
                    if dedup_key in seen:
                        skipped_reasons['duplicate'] += 1
                        continue
                    seen.add(dedup_key)

                    speed = float(row['ego']['speed'])
                    tp = np.asarray(row.get('target_point', [0.0, 0.0]), dtype=np.float32)
                    ntp = np.asarray(row.get('next_target_point', [10.0, 0.0]), dtype=np.float32)
                    token = (meta_action_tokens.decision_token(
                        row['traj'], speed, row['control'])
                        if meta_actions else decision_token(row['control']))
                    out = {
                        'prompt': build_prompt(speed, tp, ntp),
                        'decision_token': token,
                        'traj': row['traj'],
                        'bev_feature': None,
                        'source_frame': row.get('frame_id'),
                        'case_id': row_case,
                        'route_sha256': row_route,
                        'source': SOURCE_NAME,
                    }
                    fout.write(json.dumps(out, ensure_ascii=False) + '\n')
                    kept += 1
                    decisions[token] += 1
                    cases[row_case] += 1

    stats = {
        'inputs': files,
        'total': total,
        'kept': kept,
        'skipped': dict(skipped_reasons),
        'decisions': dict(decisions),
        'cases': dict(cases),
    }
    print('inputs: %d file(s)' % len(files))
    print('total frames: %d' % total)
    print('kept: %d -> %s' % (kept, out_path))
    if skipped_reasons:
        print('skipped: ' + ', '.join('%s=%d' % (k, v)
                                     for k, v in sorted(skipped_reasons.items())))
    else:
        print('skipped: none')
    print('decision distribution:')
    for token, count in decisions.most_common():
        print('  %-40s %d (%.1f%%)' % (token, count, 100.0 * count / max(kept, 1)))
    print('case distribution (%d):' % len(cases))
    for case, count in cases.most_common():
        print('  %-24s %d' % (case, count))
    if decision_vocab_out:
        count = meta_action_tokens.write_decision_vocab(
            decision_vocab_out, build_decision_vocab(meta_actions))
        print('wrote %d decision tokens -> %s' % (count, decision_vocab_out))
    return stats


def main() -> None:
    p = argparse.ArgumentParser(
        description='Convert CARLA autopilot expert.jsonl to AutoMoT SFT JSONL.')
    p.add_argument('input', nargs='+',
                   help='expert.jsonl 文件 / glob / runs 根目录（可多个）')
    p.add_argument('-o', '--out', required=True, help='输出 SFT JSONL 路径')
    p.add_argument('--stride', type=int, default=1, help='每 N 帧取 1 帧（默认 1）')
    p.add_argument('--max-samples', type=int, default=0, help='最多保留样本数（0=不限）')
    p.add_argument('--case-id', default=None, help='清单缺失时使用的 case_id')
    p.add_argument('--route-sha256', default=None, help='清单缺失时使用的 route_sha256')
    p.add_argument('--meta-actions', action='store_true',
                   help='从 6x2 轨迹生成 now/+1s/+2s 纵横向 meta-action token')
    p.add_argument('--decision-vocab-out', default=None,
                   help='同步写出 --decision-vocab 可直接加载的 JSON 词表')
    a = p.parse_args()
    convert(a.input, a.out, stride=a.stride, max_samples=a.max_samples,
            case_id=a.case_id, route_sha256=a.route_sha256,
            meta_actions=a.meta_actions,
            decision_vocab_out=a.decision_vocab_out)


if __name__ == '__main__':
    main()
