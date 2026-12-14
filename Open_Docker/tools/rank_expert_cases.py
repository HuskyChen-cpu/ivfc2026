#!/usr/bin/env python3
"""扫描所有 expert.jsonl，按转向方差/刹车比例排序，找出信息量大的 case。"""
import glob
import json
import os
import sys

import numpy as np

base = sys.argv[1] if len(sys.argv) > 1 else '.'
paths = sorted(glob.glob(os.path.join(base, '[0-9]*', '**', 'expert.jsonl'), recursive=True))
print('files:', len(paths))

rows = []
for p in paths:
    st, br, sp = [], [], []
    with open(p) as f:
        for line in f:
            try:
                o = json.loads(line)
            except Exception:
                continue
            c = o.get('control')
            if not c:
                continue
            st.append(float(c.get('steer', 0)))
            br.append(1.0 if float(c.get('brake', 0)) > 0.5 else 0.0)
            sp.append(float((o.get('ego') or {}).get('speed', 0)))
    if len(st) < 20:
        continue
    # case 目录名：从 base 之后的第一个路径段取
    rel = p[len(base):].lstrip('/')
    case = rel.split('/')[0]
    rows.append((float(np.std(st)), float(np.mean(br)), float(np.std(sp)), len(st), case))

print('--- top 10 by steer_std ---')
for r in sorted(rows, key=lambda x: x[0], reverse=True)[:10]:
    print('steer_std=%.4f brake_frac=%.3f speed_std=%.2f n=%d %s' % r)
print('--- top 10 by brake_frac ---')
for r in sorted(rows, key=lambda x: x[1], reverse=True)[:10]:
    print('steer_std=%.4f brake_frac=%.3f speed_std=%.2f n=%d %s' % r)
