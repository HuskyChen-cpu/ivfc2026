# -*- coding: utf-8 -*-
"""Temporary probe: dump the real Reset/Step request structure to /output."""
import json
import os

import numpy as np


def _summ(value, depth=0):
    if depth > 4:
        return '<max-depth>'
    if isinstance(value, np.ndarray):
        info = {'ndarray': str(value.dtype), 'shape': list(value.shape)}
        if value.size and value.dtype.kind in 'biuf':
            info['min'] = float(np.nanmin(value))
            info['max'] = float(np.nanmax(value))
        return info
    if isinstance(value, dict):
        return {str(k): _summ(v, depth + 1) for k, v in list(value.items())[:60]}
    if isinstance(value, (list, tuple)):
        head = [_summ(v, depth + 1) for v in list(value)[:4]]
        if len(value) > 4:
            head.append('<%d more>' % (len(value) - 4))
        return head
    if isinstance(value, str):
        return value if len(value) <= 200 else value[:200] + '...<%d chars>' % len(value)
    if isinstance(value, (int, float, bool)) or value is None:
        return value
    return '<%s>' % type(value).__name__


class Agent:
    def reset(self, request):
        self.n = 0
        os.makedirs('/output', exist_ok=True)
        with open('/output/probe_reset.json', 'w', encoding='utf-8') as f:
            json.dump(_summ(request), f, indent=2, ensure_ascii=False)
        print('PROBE reset keys:', sorted(request.keys()), flush=True)

    def run_step(self, request):
        self.n += 1
        if self.n <= 3:
            with open('/output/probe_step%d.json' % self.n, 'w', encoding='utf-8') as f:
                json.dump(_summ(request), f, indent=2, ensure_ascii=False)
            lidar = (request.get('sensors') or {}).get('lidar', {}).get('data')
            if lidar is not None:
                np.save('/output/lidar_step%d.npy' % self.n, np.asarray(lidar))
            print('PROBE step', self.n, 'sensors:',
                  {k: (v.get('valid'), getattr(v.get('data'), 'shape', None))
                   for k, v in request.get('sensors', {}).items()}, flush=True)
        return dict(throttle=0.0, brake=1.0, steer=0.0,
                    reverse=False, hand_brake=False)

    def close(self):
        pass
