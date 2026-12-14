#!/usr/bin/env python3
"""把模型输出的 route/traj 投影回世界坐标，叠加 ego 实际轨迹可视化。

数据来源：agent_events.jsonl 的 step 事件
  - ego: {x, y, yaw, speed}               世界系 ego 位姿
  - prediction.route_ego / future_3s_waypoints: 模型输出（ego 系 [forward,left]）

坐标变换用 ivfc_agent.geometry.ego_to_world 的同一公式：
  x_w = x + cos(yaw)*f - sin(yaw)*l
  y_w = y + sin(yaw)*f + cos(yaw)*l

用法: python visualize_model_route.py <agent_events.jsonl> <output.png> [stride]
  stride: 每隔多少帧画一组模型路线（默认 25）
"""
import json
import math
import sys

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def ego_to_world(points, x, y, yaw):
    p = np.asarray(points, dtype=np.float64).reshape(-1, 2)
    c, s = math.cos(float(yaw)), math.sin(float(yaw))
    out = np.empty_like(p)
    out[:, 0] = float(x) + c * p[:, 0] - s * p[:, 1]
    out[:, 1] = float(y) + s * p[:, 0] + c * p[:, 1]
    return out


def main():
    path, out = sys.argv[1], sys.argv[2]
    stride = int(sys.argv[3]) if len(sys.argv) > 3 else 25

    steps = []
    with open(path) as f:
        for line in f:
            try:
                o = json.loads(line)
            except Exception:
                continue
            if o.get('type') != 'step':
                continue
            ego = o.get('ego') or {}
            if not all(k in ego for k in ('x', 'y', 'yaw')):
                continue
            pred = o.get('prediction')
            route = traj = None
            if isinstance(pred, dict):
                r = pred.get('route_ego')
                t = pred.get('future_3s_waypoints')
                if isinstance(r, list) and len(r) >= 2:
                    route = np.asarray(r, dtype=np.float64)
                if isinstance(t, list) and len(t) >= 2:
                    traj = np.asarray(t, dtype=np.float64)
            steps.append({
                'frame': int(o.get('frame_id', 0)),
                'x': float(ego['x']), 'y': float(ego['y']),
                'yaw': float(ego['yaw']), 'speed': float(ego.get('speed', 0)),
                'route': route, 'traj': traj,
                'steer': float((o.get('control') or {}).get('steer', 0)),
            })

    if not steps:
        print('no step events')
        return
    print('steps:', len(steps), 'with_model_route:',
          sum(1 for s in steps if s['route'] is not None))

    xy = np.array([[s['x'], s['y']] for s in steps])
    fig, ax = plt.subplots(figsize=(12, 10))

    # ego 实际行驶轨迹
    ax.plot(xy[:, 0], xy[:, 1], '-', color='0.35', lw=1.5,
            label='ego actual trajectory', zorder=2)
    ax.plot([xy[0, 0]], [xy[0, 1]], 'go', ms=10, label='start', zorder=5)
    ax.plot([xy[-1, 0]], [xy[-1, 1]], 'rs', ms=10, label='end', zorder=5)

    # 模型输出：每隔 stride 帧画一组
    n_route = n_traj = 0
    for i, s in enumerate(steps):
        if s['route'] is not None and i % stride == 0:
            w = ego_to_world(s['route'], s['x'], s['y'], s['yaw'])
            ax.plot(w[:, 0], w[:, 1], '-o', color='tab:blue', alpha=0.45,
                    ms=2, lw=1.0, zorder=3)
            if n_route == 0:
                ax.plot([], [], '-o', color='tab:blue', ms=2,
                        label='model route (ego-frame projected)')
            n_route += 1
        if s['traj'] is not None and i % stride == 0:
            w = ego_to_world(s['traj'], s['x'], s['y'], s['yaw'])
            ax.plot(w[:, 0], w[:, 1], '-s', color='tab:red', alpha=0.5,
                    ms=3, lw=1.0, zorder=4)
            if n_traj == 0:
                ax.plot([], [], '-s', color='tab:red', ms=3,
                        label='model traj (3s)')
            n_traj += 1

    ax.set_xlabel('world X (m)')
    ax.set_ylabel('world Y (m)')
    ax.set_title('Model route/traj vs ego trajectory\n(model route samples: %d, traj: %d)'
                 % (n_route, n_traj))
    ax.legend(loc='best', fontsize=8)
    ax.grid(True, alpha=0.3)
    ax.set_aspect('equal', adjustable='datalim')
    fig.tight_layout()
    fig.savefig(out, dpi=150)
    print('saved:', out, 'route_samples=', n_route, 'traj_samples=', n_traj)


if __name__ == '__main__':
    main()
