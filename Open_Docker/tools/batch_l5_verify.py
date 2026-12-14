#!/usr/bin/env python3
"""批量验证：只对 L3 成功的 3 个 case，用同一组成功参数跑对应 L5 case。"""

import json
import sys
import time
from pathlib import Path

sys.path.insert(0, '/home/root1/桌面/autocar/Open_Docker/tools')
import rl_policy_search as rps

STATE = Path('/media/root1/3b683efe-17ed-4ba0-86a6-7e4e1bbe8e71/tmp/datasets/rl_policy_search/state.json')
RESULTS = Path('/media/root1/3b683efe-17ed-4ba0-86a6-7e4e1bbe8e71/tmp/datasets/rl_policy_search/l5_verify_results.jsonl')

# L3 成功的 3 个 -> 对应 L5 case。参数来自其 L1 成功源。
MAPPING = {
    'S7-0198': ('S7-0200', 'S7-0196'),   # L3成功 -> (L5 case, L1成功参数源)
    'S7-0083': ('S7-0085', 'S7-0081'),
    'S8-0013': ('S8-0023', 'S8-0003'),
}


def main():
    with open(STATE) as f:
        d = json.load(f)
    success = {x['case']: x['params'] for x in d['history']
               if isinstance(x, dict) and x['status'] == 'passed'}

    tasks = []
    for l3, (l5, l1src) in MAPPING.items():
        if l1src not in success:
            print('WARN: L1 source %s not in passed, skip' % l1src, flush=True)
            continue
        params = rps.normalize_params(success[l1src])
        tasks.append((l3, l5, params))

    print('L5 batch verify: %d tasks' % len(tasks), flush=True)
    for l3, l5, params in tasks:
        print('[%s] %s -> %s params(kp=%.2f brake_kp=%.2f dyn=%s period=%s)' %
              (time.strftime('%F %T'), l3, l5,
               params.get('IVFC_STEER_KP', 0), params.get('IVFC_BRAKE_KP', 0),
               params.get('IVFC_DYNAMIC_LOOKAHEAD'),
               params.get('IVFC_MODEL_PERIOD_STEPS')), flush=True)

        n = len(RESULTS.read_text().splitlines()) if RESULTS.exists() else 0
        s = {'trial': 9100 + n}
        info = rps.run_trial(s, params, l5)
        info['l3_case'] = l3
        info['l5_case'] = l5
        info['source_params'] = 'l1_success_via_l3'
        info['trial'] = s['trial']

        with open(RESULTS, 'a') as f:
            f.write(json.dumps(info, ensure_ascii=False) + '\n')

        print('[%s] RESULT %s status=%s cause=%s route=%s coll=%s ev=%s' %
              (time.strftime('%F %T'), l5, info['status'], info['cause'],
               info['route'], info['collision'], info.get('evidence')), flush=True)

    print('L5 batch verify DONE', flush=True)


if __name__ == '__main__':
    main()
