# -*- coding: utf-8 -*-
"""6D UKF 漂移融合回归测试。

场景：直线路线 y=0，GPS 的 y 分量带慢漂移；地图观测（路线横向偏移）
期望为 0。没有地图观测时位置与偏置不可观测；加上地图观测后，偏置应
被估计出来，融合位置应保持在车道中心附近。
"""
import sys
import unittest
from pathlib import Path

import numpy as np

_HERE = Path(__file__).resolve().parent
_EXAMPLES = _HERE.parent.parent
if str(_EXAMPLES) not in sys.path:
    sys.path.insert(0, str(_EXAMPLES))

from ivfc_agent.ukf import UKF6D  # noqa: E402


class TestUKF6DBias(unittest.TestCase):
    def test_bias_estimated_from_map_observation(self):
        dt = 0.05
        f = UKF6D(dt=dt)
        true_x, true_y, yaw, speed = 0.0, 0.0, 0.0, 2.0
        bias_y = 0.0
        f.initialize(np.array([true_x, true_y + bias_y, yaw, speed]))
        for i in range(200):
            true_x += speed * dt
            bias_y = min(2.0, 0.12 * (i + 1) * dt)
            z = np.array([true_x, true_y + bias_y, yaw, speed])
            f.predict({'steer': 0.0, 'throttle': 0.1, 'brake': False})
            f.update_gps(z)
            # 地图观测：路线沿 x，横向偏移就是 state[1]
            f.update_map(lambda s: float(s[1]), z=0.0, r=0.09)
        self.assertLess(abs(float(f.x[1])), 0.30,
                        'fused y should stay near lane center')
        self.assertLess(abs(float(f.x[5]) - bias_y), 0.50,
                        'bias_y should track the injected GPS drift')


if __name__ == '__main__':
    unittest.main()
