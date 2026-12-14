#!/usr/bin/env python3
"""批量验证：用 5 组 L1 成功参数跑对应 L3 case，一次性跑完。

不修改主 state.json / cases.json；结果写到独立 l3_verify_results.jsonl
和 closed_loop_results/l3_verify_* 目录。复用 rl_policy_search 的 run_trial。
"""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, '/home/root1/桌面/autocar/Open_Docker/tools')
import rl_policy_search as rps

STATE = Path('/media/root1/3b683efe-17ed-4ba0-86a6-7e4e1bbe8e71/tmp/datasets/rl_policy_search/state.json')
RESULTS = Path('/media/root1/3b683efe-17ed-4ba0-86a6-7e4e1bbe8e71/tmp/datasets/rl_policy_search/l3_verify_results.jsonl')

# L1 成功 case -> 对应 L3 case（同场景不同 level 变体）
MAPPING = {
    'S3-0261': 'S3-0263',
    'S7-0196': 'S7-0198',
    'S3-0251': 'S3-0253',
    'S7-0081': 'S7-0083',
    'S8-0003': 'S8-0013',
}


def main():
    with open(STATE) as f:
        d = json.load(f)
    passed = [x for x in d['history'] if isinstance(x, dict) and x['status'] == 'passed']

    tasks = []
    for x in passed:
        l1 = x['case']
        l3 = MAPPING.get(l1)
        if not l3:
            continue
        # normalize_params 保证 INT 维度合法（修复旧浮点 bug）
        params = rps.normalize_params(x['params'])
        tasks.append((l1, l3, params))

    print('L3 batch verify: %d tasks' % len(tasks), flush=True)
    for l1, l3, params in tasks:
        print('[%s] %s -> %s params=%s' %
              (time.strftime('%F %T'), l1, l3,
               {k: round(v, 3) if isinstance(v, float) else v
                for k, v in params.items() if k in ('IVFC_STEER_KP', 'IVFC_BRAKE_KP',
                                                    'IVFC_DYNAMIC_LOOKAHEAD',
                                                    'IVFC_MODEL_PERIOD_STEPS')}), flush=True)

        # 用独立 trial id 避免与主搜索 tag 冲突
        s = {'trial': 9000 + len(RESULTS.read_text().splitlines()) if RESULTS.exists() else 9000}
        info = rps.run_trial(s, params, l3)
        info['l1_case'] = l1
        info['l3_case'] = l3
        info['source_params'] = 'l1_success'
        info['trial'] = s['trial']

        with open(RESULTS, 'a') as f:
            f.write(json.dumps(info, ensure_ascii=False) + '\n')

        print('[%s] RESULT %s status=%s cause=%s route=%s coll=%s ev=%s' %
              (time.strftime('%F %T'), l3, info['status'], info['cause'],
               info['route'], info['collision'], info.get('evidence')), flush=True)

    print('L3 batch verify DONE', flush=True)


if __name__ == '__main__':
    main()
