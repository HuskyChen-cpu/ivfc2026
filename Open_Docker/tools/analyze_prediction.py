#!/usr/bin/env python3
"""实证检查模型输出的 route/traj 是否真的参与规划（而非退化成直线/常数）。"""
import json
import sys

import numpy as np

path = sys.argv[1]
rows = []
with open(path) as f:
    for line in f:
        try:
            o = json.loads(line)
        except Exception:
            continue
        if 'prediction' not in o or not isinstance(o['prediction'], dict):
            continue
        p = o['prediction']
        route = p.get('route_ego')
        traj = p.get('future_3s_waypoints')
        if not route or not traj:
            continue
        r = np.asarray(route, dtype=np.float64)
        t = np.asarray(traj, dtype=np.float64)
        if r.ndim != 2 or t.ndim != 2 or r.shape[0] < 2 or t.shape[0] < 2:
            continue
        ctrl = o.get('control') or o.get('requested_control') or {}
        rows.append({
            'route': r, 'traj': t,
            'steer': float(ctrl.get('steer', 0)),
            'throttle': float(ctrl.get('throttle', 0)),
            'brake': float(ctrl.get('brake', 0)),
            'speed': float(o.get('ego', {}).get('speed', 0)),
            'traj_speed': float(o.get('traj_speed', 0)),
        })

print('frames with prediction:', len(rows))
if not rows:
    sys.exit()

R = np.stack([x['route'] for x in rows])
T = np.stack([x['traj'] for x in rows])
print('route shape:', R.shape, 'traj shape:', T.shape)

# route: 20 个空间点 [forward, left]。看横向(left)是否非零/变化。
ry = R[:, :, 1]
print('route left(y): abs_max=%.4f mean| |=%.4f std_over_frames=%.4f'
      % (np.abs(ry).max(), np.abs(ry).mean(), float(ry.std(axis=0).mean())))
print('  route y at idx 5/10/19 first frame:',
      [round(float(ry[0, i]), 4) for i in (5, 10, 19)])

# traj: 6 个时序点 [forward, left]。看横向与间距(速度)。
ty = T[:, :, 1]
tx = T[:, :, 0]
spacing = np.diff(tx, axis=1)  # 每 0.5s 前进距离
print('traj left(y): abs_max=%.4f mean| |=%.4f' % (np.abs(ty).max(), np.abs(ty).mean()))
print('traj forward spacing: mean=%.4f std=%.4f min=%.4f max=%.4f'
      % (spacing.mean(), spacing.std(), spacing.min(), spacing.max()))
print('traj_speed meta: mean=%.3f std=%.3f'
      % (np.mean([x['traj_speed'] for x in rows]), np.std([x['traj_speed'] for x in rows])))

# 控制与模型输出的相关性：steer vs route 在预瞄点的横向偏移角
angles = np.arctan2(ry[:, 10], np.maximum(ry[:, 10] * 0 + R[:, 10, 0], 1e-3))
steers = np.array([x['steer'] for x in rows])
if np.std(steers) > 1e-6 and np.std(angles) > 1e-6:
    corr = float(np.corrcoef(angles, steers)[0, 1])
    print('corr(route_yaw_idx10, steer)=%.4f steer_std=%.4f' % (corr, steers.std()))
else:
    print('steer or angle constant; steer_std=%.6f angle_std=%.6f'
          % (steers.std(), angles.std()))

# 是否退化：route/traj 横向恒为 0
print('DEGENERATE_CHECK: route_y_all_zero=%s traj_y_all_zero=%s'
      % (bool(np.allclose(ry, 0, atol=1e-6)), bool(np.allclose(ty, 0, atol=1e-6))))
