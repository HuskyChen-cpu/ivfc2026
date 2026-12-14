# -*- coding: utf-8 -*-
"""回归测试：GPS 横向偏差必须保留在 ego 位姿（ISSUE-001 修复）。

修复前：project_gps 返回吸附到路线折线的点，ego.y 恒等于路线中心，
横向偏差被抹掉（543 帧偏差恒 0）。修复后：ego 位姿用真实 GPS 世界坐标。
"""
import sys
import unittest
from pathlib import Path

import numpy as np

_HERE = Path(__file__).resolve().parent
_EXAMPLES = _HERE.parent.parent
if str(_EXAMPLES) not in sys.path:
    sys.path.insert(0, str(_EXAMPLES))

from ivfc_agent.route import RouteTracker  # noqa: E402


def _navigation():
    # 直线路线：world 从 (0,0) 到 (100,0)，GPS 折线用等比例度数表示
    return {
        'routes': {'dense': {
            'world': [
                {'x': 0.0, 'y': 0.0, 'yaw': 0.0, 'command': 'LANEFOLLOW'},
                {'x': 50.0, 'y': 0.0, 'yaw': 0.0, 'command': 'LANEFOLLOW'},
                {'x': 100.0, 'y': 0.0, 'yaw': 0.0, 'command': 'LANEFOLLOW'},
            ],
            'gps': [
                {'lon': 0.0, 'lat': 0.0},
                {'lon': 0.0005, 'lat': 0.0},
                {'lon': 0.001, 'lat': 0.0},
            ],
        }}
    }


class TestGpsPoseFix(unittest.TestCase):
    def test_raw_position_preserves_lateral_offset(self):
        tracker = RouteTracker(_navigation())
        # GPS 上报位置偏离路线 y=+2m（lat 增加对应 world y 增加，同号）
        gps = np.array([0.0005, 0.00002, 0.0], dtype=np.float64)  # lat=2m/scale
        proj = tracker.project_gps(gps)
        self.assertIsNotNone(proj)
        # 吸附点仍在路线中心附近
        self.assertAlmostEqual(proj.y, 0.0, places=2)
        # 真实位置必须保留 +2m 横向偏差
        self.assertIsNotNone(proj.raw_x)
        self.assertIsNotNone(proj.raw_y)
        self.assertGreater(proj.raw_y, 1.0)  # 关键：不再恒为 0

    def test_raw_defaults_backward_compatible(self):
        # 旧调用方构造的 RouteProjection 不含 raw 字段时仍可用
        from ivfc_agent.route import RouteProjection
        p = RouteProjection(x=1.0, y=2.0, index=0, s=0.0,
                            distance=0.0, command='LANEFOLLOW', tangent_yaw=0.0)
        self.assertIsNone(p.raw_x)
        self.assertIsNone(p.raw_y)


if __name__ == '__main__':
    unittest.main()
