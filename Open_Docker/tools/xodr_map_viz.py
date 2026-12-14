#!/usr/bin/env python3
"""解析 OpenDRIVE 道路几何作为地图底图，叠加专家/agent 轨迹。

只解析 planView/geometry 的 line 与 arc（足够生成路网骨架），
paramPoly3 用端点连线近似。不依赖 CARLA / pygame。

用法:
  python xodr_map_viz.py <map.xodr> <expert.jsonl|none> <agent_events.jsonl|none> <out.png> [title]
"""
import json
import math
import sys
import xml.etree.ElementTree as ET

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def parse_road_geometry(xodr_path):
    tree = ET.parse(xodr_path)
    roads = []
    for road in tree.getroot().findall('road'):
        plan = road.find('planView')
        if plan is None:
            continue
        pts = []
        for geom in plan.findall('geometry'):
            try:
                x0 = float(geom.get('x'))
                y0 = float(geom.get('y'))
                hdg = float(geom.get('hdg'))
                length = float(geom.get('length'))
            except (TypeError, ValueError):
                continue
            if length <= 0:
                continue
            n = max(2, int(length / 2.0) + 1)
            child = list(geom)
            kind = child[0].tag if child else 'line'
            if kind == 'arc':
                try:
                    k = float(child[0].get('curvature'))
                except (TypeError, ValueError):
                    k = 0.0
                if abs(k) > 1e-9:
                    for s in np.linspace(0, length, n):
                        a = hdg + k * s
                        pts.append((x0 + (math.sin(a) - math.sin(hdg)) / k,
                                    y0 - (math.cos(a) - math.cos(hdg)) / k))
                    continue
            # line / spiral / parampoly3: 直线近似
            for s in np.linspace(0, length, n):
                pts.append((x0 + math.cos(hdg) * s, y0 + math.sin(hdg) * s))
        if len(pts) >= 2:
            roads.append(np.asarray(pts, dtype=np.float64))
    return roads


def load_expert(path):
    pts, tp = [], []
    with open(path) as f:
        for line in f:
            try:
                o = json.loads(line)
            except Exception:
                continue
            ego = o.get('ego') or {}
            if not all(k in ego for k in ('x', 'y')):
                continue
            pts.append((float(ego['x']), float(ego['y'])))
            if o.get('target_point'):
                t = o['target_point']
                x, y = float(ego['x']), float(ego['y'])
                yaw = float(ego.get('yaw', 0))
                c, s = math.cos(yaw), math.sin(yaw)
                tp.append((x + c * float(t[0]) - s * float(t[1]),
                           y + s * float(t[0]) + c * float(t[1])))
    return np.asarray(pts), np.asarray(tp)


def load_agent(path):
    pts = []
    with open(path) as f:
        for line in f:
            try:
                o = json.loads(line)
            except Exception:
                continue
            if o.get('type') != 'step':
                continue
            ego = o.get('ego') or {}
            if all(k in ego for k in ('x', 'y')):
                pts.append((float(ego['x']), float(ego['y'])))
    return np.asarray(pts)


def main():
    xodr = sys.argv[1]
    exp_path = sys.argv[2]
    agt_path = sys.argv[3]
    out = sys.argv[4]
    title = sys.argv[5] if len(sys.argv) > 5 else 'Route on CARLA map'

    roads = parse_road_geometry(xodr)
    print('roads parsed:', len(roads))
    fig, ax = plt.subplots(figsize=(14, 12))
    for r in roads:
        ax.plot(r[:, 0], r[:, 1], '-', color='#b0b0b0', lw=0.8, alpha=0.7, zorder=1)

    if exp_path != 'none':
        e, tp = load_expert(exp_path)
        if len(e):
            ax.plot(e[:, 0], e[:, 1], '-', color='tab:blue', lw=2,
                    label='expert trajectory', zorder=3)
            ax.plot(e[0, 0], e[0, 1], 'o', color='tab:blue', ms=7, zorder=4)
            ax.plot(e[-1, 0], e[-1, 1], 's', color='tab:blue', ms=7, zorder=4)
        if len(tp):
            ax.plot(tp[::max(1, len(tp) // 120), 0],
                    tp[::max(1, len(tp) // 120), 1], '.',
                    color='tab:cyan', ms=2, alpha=0.5,
                    label='expert target_point (10m)', zorder=2)

    if agt_path != 'none':
        a = load_agent(agt_path)
        if len(a):
            ax.plot(a[:, 0], a[:, 1], '-', color='tab:red', lw=2,
                    label='agent trajectory', zorder=4)
            ax.plot(a[0, 0], a[0, 1], 'o', color='tab:red', ms=7, zorder=5)
            ax.plot(a[-1, 0], a[-1, 1], 'X', color='tab:red', ms=9, zorder=5)

    ax.set_title(title)
    ax.set_xlabel('world X (m)')
    ax.set_ylabel('world Y (m)')
    ax.legend(loc='best', fontsize=9)
    ax.grid(True, alpha=0.2)
    ax.set_aspect('equal', adjustable='datalim')
    fig.tight_layout()
    fig.savefig(out, dpi=150)
    print('saved:', out)


if __name__ == '__main__':
    main()
