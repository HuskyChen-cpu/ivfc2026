#!/usr/bin/env python3
"""只读分析：是否存在一组参数满足所有 case。"""
import json
import collections

STATE = '/media/root1/3b683efe-17ed-4ba0-86a6-7e4e1bbe8e71/tmp/datasets/rl_policy_search/state.json'
with open(STATE) as f:
    d = json.load(f)
h = [x for x in d['history'] if isinstance(x, dict)]

# 1. 每个 case 的尝试次数、通过次数
by_case = collections.defaultdict(lambda: {'n': 0, 'pass': 0, 'causes': collections.Counter()})
for x in h:
    c = x['case']
    by_case[c]['n'] += 1
    if x['status'] == 'passed':
        by_case[c]['pass'] += 1
    by_case[c]['causes'][x['cause']] += 1

multi = [(c, v['n'], v['pass']) for c, v in by_case.items() if v['n'] >= 2]
multi.sort(key=lambda t: -t[1])
print('=== 重复测试的 case（n>=2）===')
for c, n, p in multi[:20]:
    print(f'{c}: n={n} pass={p} causes={dict(by_case[c]["causes"])}')

# 2. 成功参数组之间的距离
passed = [x for x in h if x['status'] == 'passed']
keys = ['IVFC_MAX_SPEED', 'IVFC_TARGET_SPEED', 'IVFC_MAX_THROTTLE',
        'IVFC_STEER_KP', 'IVFC_STEER_KI', 'IVFC_STEER_KD',
        'IVFC_BRAKE_KP', 'IVFC_AUTOMOT_BRAKE_SPEED', 'IVFC_AUTOMOT_BRAKE_RATIO',
        'IVFC_DYNAMIC_LOOKAHEAD']
print('\n=== 5 组成功参数 ===')
for x in passed:
    p = x['params']
    print(x['case'], ' '.join(f'{k.split("_")[-1]}={round(p.get(k,0),2)}' for k in keys))

print('\n=== 成功组两两差异（连续量，取 max/min 比值）===')
for k in keys[:-1]:
    vals = [x['params'].get(k, 0) or 0 for x in passed]
    lo, hi = min(vals), max(vals)
    print(f'{k}: min={round(lo,3)} max={round(hi,3)} ratio={round(hi/max(lo,1e-6),1)}')

# 3. 判据恒定性（同 case 多次判据值是否一致）
print('\n=== 同 case 判据值一致性（失败轮）===')
for c, n, p in multi[:10]:
    evs = []
    for x in h:
        if x['case'] == c and x.get('evidence'):
            evs.append(str(x['evidence'])[:70])
    if len(set(evs)) <= 1 and evs:
        print(f'{c}: {n} 次判据完全相同 -> {evs[0]}')
    elif evs:
        print(f'{c}: {len(evs)} 条判据记录，{len(set(evs))} 种不同值')
