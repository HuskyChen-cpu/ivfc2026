#!/usr/bin/env python3
"""只读统计 research 验证用。"""
import json
import collections

STATE = '/media/root1/3b683efe-17ed-4ba0-86a6-7e4e1bbe8e71/tmp/datasets/rl_policy_search/state.json'
with open(STATE) as f:
    d = json.load(f)
h = [x for x in d['history'] if isinstance(x, dict)]
print('trial', d['trial'], 'passed', {k: len(v) for k, v in d['passed'].items()},
      'cases', d['passed']['L1'], 'best', round(d['best_reward'], 2))
ps = [x for x in h if x['status'] == 'passed']
print('passed detail', [(x['case'], x['params'].get('IVFC_DYNAMIC_LOOKAHEAD'),
                        round(x['params'].get('IVFC_STEER_KP', 0), 2),
                        round(x['params'].get('IVFC_AUTOMOT_BRAKE_SPEED', 0), 2)) for x in ps])
for lab, fn in (('dyn=1', lambda p: p.get('IVFC_DYNAMIC_LOOKAHEAD') == 1),
                ('dyn=0', lambda p: p.get('IVFC_DYNAMIC_LOOKAHEAD') == 0)):
    g = [x for x in h if fn(x['params'])]
    c = collections.Counter(x['cause'] for x in g)
    print(lab, 'n', len(g), 'pass', sum(1 for x in g if x['status'] == 'passed'),
          'timeout', c.get('timeout_vehicle_braked', 0))
