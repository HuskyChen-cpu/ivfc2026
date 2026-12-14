# -*- coding: utf-8 -*-
"""运行环境诊断（纯 stdlib + numpy，不导入框架重模块）。

用法：
    python tools/check_env.py --require rule
    python tools/check_env.py --require automot

退出码：0 满足要求；1 不满足。
"""
from __future__ import annotations

import argparse
import os
import platform
import sys


def _section(title: str) -> None:
    print('\n== %s ==' % title)


def _check_numpy() -> bool:
    try:
        import numpy as np
        print('numpy:', np.__version__)
        return True
    except Exception as exc:
        print('numpy: MISSING (%s)' % exc)
        return False


def _check_torch() -> bool:
    try:
        import torch
        print('torch:', torch.__version__)
        print('cuda available:', torch.cuda.is_available())
        if torch.cuda.is_available():
            for i in range(torch.cuda.device_count()):
                print('  gpu%d: %s  %.1f GB' % (
                    i, torch.cuda.get_device_name(i),
                    torch.cuda.get_device_properties(i).total_memory / 1024 ** 3))
        return True
    except Exception as exc:
        print('torch: MISSING (%s)' % exc)
        return False


def _check_output() -> bool:
    for path in (os.environ.get('IVFC_LOG_DIR', '/output'), '/tmp'):
        try:
            os.makedirs(path, exist_ok=True)
            probe = os.path.join(path, '.ivfc_write_test')
            with open(probe, 'w', encoding='utf-8') as fh:
                fh.write('ok')
            os.remove(probe)
            print('writable log dir:', path)
            return True
        except OSError as exc:
            print('not writable:', path, exc)
    return False


def _check_automot() -> bool:
    ok = True
    src = os.environ.get('AUTOMOT_SRC', '/app/automot_src')
    model = os.environ.get('AUTOMOT_MODEL_PATH', '/app/weights/automot')
    print('AUTOMOT_SRC:', src, 'exists=', os.path.isdir(src))
    print('AUTOMOT_MODEL_PATH:', model, 'exists=', os.path.isdir(model))
    ok &= os.path.isdir(src)
    needed = ('config.json', 'model.safetensors',
              'tokenizer.json', 'preprocessor_config.json', 'bev_config.json')
    for name in needed:
        path = os.path.join(model, name)
        exists = os.path.isfile(path)
        print('  %-28s %s' % (name, 'OK' if exists else 'MISSING'))
        if name in ('config.json', 'model.safetensors'):
            ok &= exists
    return bool(ok)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--require', choices=('rule', 'automot'), default='rule')
    args = parser.parse_args()

    _section('system')
    print('python:', sys.version.replace('\n', ' '))
    print('platform:', platform.platform())
    print('machine:', platform.machine())

    _section('runtime')
    ok = _check_numpy()
    torch_ok = _check_torch()
    ok &= _check_output()

    if args.require == 'automot':
        _section('automot')
        ok &= torch_ok
        ok &= _check_automot()

    print('\nresult:', 'PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
