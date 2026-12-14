#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""固定 CARLA 验证场景集的管理工具。

验证集写入 autopilot_validation_set.json，一旦冻结就不要随训练轮次改动，
以保证跨轮指标可比。本工具只做本地 catalog 校验，不运行仿真、不连接网络。

命令：
    python tools/autopilot_validation_set.py --list
    python tools/autopilot_validation_set.py --check
    python tools/autopilot_validation_set.py --add S1-0001 --tags junction,straight
    python tools/autopilot_validation_set.py --remove S1-0001

``--check`` 只确认 case 存在于官方 catalog 的本地副本（cases.txt）且
scene/level/town 一致；expected_tags 来自文档语义，不由 catalog 自动验证。
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

DEFAULT_SET_PATH = Path(__file__).resolve().with_name('autopilot_validation_set.json')


# --------------------------------------------------------------------------- #
# 读写
# --------------------------------------------------------------------------- #
def resolve_catalog_path(config: dict, set_path: Path = DEFAULT_SET_PATH) -> Path:
    raw = config.get('catalog') or '../cases.txt'
    path = Path(str(raw))
    if path.is_absolute():
        return path
    # 优先相对验证集 JSON；若 JSON 被复制到别处，再回退到工具自带的目录。
    candidate = (set_path.resolve().parent / path).resolve()
    if candidate.is_file():
        return candidate
    fallback = (DEFAULT_SET_PATH.parent / path).resolve()
    return fallback if fallback.is_file() else candidate


def load_set(path: Path | str = DEFAULT_SET_PATH) -> dict:
    path = Path(path)
    with open(path, encoding='utf-8') as fh:
        config = json.load(fh)
    if not isinstance(config, dict) or not isinstance(config.get('cases'), list):
        raise ValueError('验证集 JSON 缺少 cases 列表：%s' % path)
    return config


def save_set(config: dict, path: Path | str = DEFAULT_SET_PATH) -> None:
    path = Path(path)
    with open(path, 'w', encoding='utf-8') as fh:
        json.dump(config, fh, ensure_ascii=False, indent=2)
        fh.write('\n')


def load_catalog(path: Path | str) -> dict[str, dict]:
    """读 cases.txt（case_id / scene / level / town，制表符分隔）。"""
    path = Path(path)
    catalog: dict[str, dict] = {}
    if not path.is_file():
        raise FileNotFoundError('官方 catalog 本地副本不存在：%s' % path)
    for line in path.read_text(encoding='utf-8').splitlines():
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        parts = line.split('\t') if '\t' in line else line.split()
        if len(parts) < 2:
            continue
        catalog[parts[0]] = {
            'case_id': parts[0],
            'scene': parts[1],
            'level': parts[2] if len(parts) > 2 else None,
            'town': parts[3] if len(parts) > 3 else None,
        }
    return catalog


def iter_cases(config: dict) -> list[dict]:
    """按 stratum + case_id 稳定排序，保证跨轮顺序一致。"""
    return sorted(config.get('cases', []),
                  key=lambda c: (str(c.get('stratum') or ''), str(c.get('case_id') or '')))


# --------------------------------------------------------------------------- #
# 校验
# --------------------------------------------------------------------------- #
def check_set(config: dict, catalog: dict[str, dict]) -> list[dict]:
    """返回逐 case 校验结果：{case_id, ok, problems[]}。"""
    results: list[dict] = []
    seen: set[str] = set()
    for case in iter_cases(config):
        cid = str(case.get('case_id') or '')
        problems: list[str] = []
        if not cid:
            problems.append('case_id 为空')
        if cid in seen:
            problems.append('case_id 重复')
        seen.add(cid)

        entry = catalog.get(cid)
        if entry is None:
            problems.append('不在官方 catalog（%s）中' % 'cases.txt')
        else:
            for key in ('scene', 'level', 'town'):
                expected = case.get(key)
                if expected is not None and entry.get(key) != expected:
                    problems.append('%s 不匹配：验证集=%r catalog=%r'
                                    % (key, expected, entry.get(key)))
        tags = case.get('expected_tags')
        if not isinstance(tags, list) or not tags:
            problems.append('expected_tags 为空（应从文档语义填充或标 unclassified）')
        results.append({'case_id': cid, 'ok': not problems, 'problems': problems})
    return results


def format_check(results: list[dict], config: dict, catalog: dict[str, dict]) -> str:
    lines = ['catalog cases: %d, validation cases: %d'
             % (len(catalog), len(results))]
    for item in results:
        lines.append('  [%s] %s' % ('OK' if item['ok'] else 'FAIL', item['case_id']))
        for problem in item['problems']:
            lines.append('      - ' + problem)
    n_ok = sum(1 for item in results if item['ok'])
    lines.append('check: %d/%d OK' % (n_ok, len(results)))
    lines.append('note: expected_tags 来自文档语义，catalog 不含 case.json.path，未自动验证标签。')
    return '\n'.join(lines)


def format_list(config: dict) -> str:
    groups: dict[str, list[dict]] = {}
    for case in iter_cases(config):
        groups.setdefault(str(case.get('stratum') or case.get('scene') or 'other'),
                          []).append(case)
    lines = ['%s (version=%s)' % (config.get('name', 'validation-set'),
                                  config.get('version', '?'))]
    for stratum, cases in sorted(groups.items()):
        semantics = config.get('scene_semantics', {}).get(cases[0].get('scene'), {})
        label = semantics.get('label', '')
        lines.append('%s [%s] %d cases' % (stratum, label, len(cases)))
        for case in cases:
            lines.append('  %-9s %-3s %-3s %-13s tags=%s'
                         % (case.get('case_id'), case.get('scene'),
                            case.get('level'), case.get('town'),
                            ','.join(case.get('expected_tags') or [])))
    lines.append('total: %d cases' % sum(len(v) for v in groups.values()))
    return '\n'.join(lines)


# --------------------------------------------------------------------------- #
# 增删
# --------------------------------------------------------------------------- #
def add_case(config: dict, catalog: dict[str, dict], case_id: str,
             tags: list[str] | None = None) -> tuple[bool, str]:
    """新增 case；必须存在于官方 catalog。返回 (changed, message)。"""
    case_id = case_id.strip()
    entry = catalog.get(case_id)
    if entry is None:
        return False, 'ERROR: %s 不在官方 catalog 中，拒绝添加' % case_id
    for case in config.get('cases', []):
        if case.get('case_id') == case_id:
            return False, 'ERROR: %s 已在验证集中' % case_id

    scene = entry['scene']
    semantics = config.get('scene_semantics', {}).get(scene, {})
    default_tags = list(semantics.get('expected_tags') or ['unclassified'])
    used_tags = list(tags) if tags else default_tags
    case: dict[str, Any] = {
        'case_id': case_id,
        'scene': scene,
        'level': entry.get('level'),
        'town': entry.get('town'),
        'stratum': semantics.get('stratum') or ('%s-other' % scene),
        'expected_tags': used_tags,
    }
    config.setdefault('cases', []).append(case)
    note = '' if tags or semantics else '（该 scene 无文档语义，expected_tags=unclassified）'
    return True, 'added %s -> %s%s' % (case_id, case['stratum'], note)


def remove_case(config: dict, case_id: str) -> tuple[bool, str]:
    cases = config.get('cases', [])
    before = len(cases)
    config['cases'] = [c for c in cases if c.get('case_id') != case_id]
    removed = before - len(config['cases'])
    if not removed:
        return False, 'ERROR: %s 不在验证集中' % case_id
    return True, 'removed %s' % case_id


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #
def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument('--set', default=str(DEFAULT_SET_PATH),
                        help='验证集 JSON 路径（默认随工具自带）')
    parser.add_argument('--catalog', help='覆盖 cases.txt 路径（默认取 JSON 的 catalog 字段）')
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument('--list', action='store_true', help='按分层列出验证集')
    action.add_argument('--check', action='store_true',
                        help='校验所有 case 是否在官方 catalog 中且元数据一致')
    action.add_argument('--add', metavar='CASE_ID', help='新增 case（必须存在于 catalog）')
    action.add_argument('--remove', metavar='CASE_ID', help='删除 case')
    parser.add_argument('--tags', help='与 --add 搭配，逗号分隔；缺省取 scene 文档语义')
    parser.add_argument('--format', choices=('text', 'json'), default='text',
                        help='--list/--check 的输出格式')
    args = parser.parse_args(argv)

    set_path = Path(args.set).expanduser().resolve()
    try:
        config = load_set(set_path)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print('ERROR: 读取验证集失败：%s' % exc, file=sys.stderr)
        return 2

    if args.list:
        if args.format == 'json':
            print(json.dumps(config, ensure_ascii=False, indent=2))
        else:
            print(format_list(config))
        return 0

    catalog_path = (Path(args.catalog).expanduser().resolve() if args.catalog
                    else resolve_catalog_path(config, set_path))
    try:
        catalog = load_catalog(catalog_path)
    except (OSError, ValueError) as exc:
        print('ERROR: 读取 catalog 失败：%s' % exc, file=sys.stderr)
        return 2

    if args.check:
        results = check_set(config, catalog)
        if args.format == 'json':
            print(json.dumps({'catalog': str(catalog_path), 'results': results},
                             ensure_ascii=False, indent=2))
        else:
            print(format_check(results, config, catalog))
        return 0 if all(item['ok'] for item in results) else 1

    if args.add:
        tags = [t.strip() for t in args.tags.split(',') if t.strip()] if args.tags else None
        changed, message = add_case(config, catalog, args.add, tags)
        if not changed:
            print(message, file=sys.stderr)
            return 2
        save_set(config, set_path)
        print(message)
        print('written: %s' % set_path)
        return 0

    if args.remove:
        changed, message = remove_case(config, args.remove)
        if not changed:
            print(message, file=sys.stderr)
            return 2
        save_set(config, set_path)
        print(message)
        print('written: %s' % set_path)
        return 0

    parser.print_help()
    return 1


if __name__ == '__main__':
    sys.exit(main())
