# -*- coding: utf-8 -*-
"""纯 NumPy UKF 回补件单测：权重、自行车模型、角度回绕、预测-更新闭环。"""
import math
import os
import sys
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_EXAMPLES = os.path.dirname(os.path.dirname(_HERE))
if _EXAMPLES not in sys.path:
    sys.path.insert(0, _EXAMPLES)

from ivfc_agent.ukf import (  # noqa: E402
    UKF4D, bicycle_model_forward, normalize_angle, residual, state_mean,
)


class TestUKF4D(unittest.TestCase):
    def test_weights_sum_to_one(self):
        f = UKF4D()
        wm, wc = f._w
        self.assertEqual(len(wm), 9)
        self.assertAlmostEqual(float(np.sum(wm)), 1.0)
        # 协方差权重不归一到 1：Wc0 = λ/(n+λ) + 1 - α² + β，其余各 1/(2(n+λ))
        self.assertAlmostEqual(float(np.sum(wc)), 2.0 - f.alpha ** 2 + f.beta)

    def test_bicycle_model_moves_forward_and_brake_no_reverse(self):
        x = np.array([0.0, 0.0, 0.0, 5.0])
        nxt = bicycle_model_forward(x, 0.05, 0.0, 0.0, False)
        self.assertGreater(nxt[0], 0.0)
        self.assertAlmostEqual(nxt[1], 0.0)
        braked = bicycle_model_forward(np.array([0.0, 0.0, 0.0, 0.1]), 0.05, 0.0, 0.0, True)
        self.assertGreaterEqual(braked[3], 0.0)

    def test_angle_mean_and_residual_wrap(self):
        states = np.array([[0.0, 0.0, 3.14, 0.0], [0.0, 0.0, -3.14, 0.0]])
        mean = state_mean(states, np.array([0.5, 0.5]))
        self.assertTrue(abs(mean[2]) > 3.0)  # 跨 ±π 的均值应接近 π 而非 0
        self.assertAlmostEqual(abs(residual([0, 0, 3.14, 0], [0, 0, -3.14, 0])[2]),
                               abs(normalize_angle(2 * 3.14)), places=4)
        # 官方 normalize_angle 把值映射到 (-π, π]，故 -π 与 π 都取 +π
        self.assertAlmostEqual(normalize_angle(-math.pi), math.pi)
        self.assertLessEqual(normalize_angle(math.pi), math.pi)

    def test_predict_update_pulls_toward_measurement(self):
        f = UKF4D(dt=0.05)
        f.initialize([0.0, 0.0, 0.0, 0.0])
        f.predict({'steer': 0.0, 'throttle': 0.5, 'brake': False})
        before = float(f.x[0])
        f.update([1.0, 0.0, 0.0, 1.0])
        self.assertGreater(float(f.x[0]), before)
        self.assertGreater(float(f.x[3]), 0.0)
        self.assertTrue(np.all(np.isfinite(f.P)))
        self.assertTrue(np.allclose(f.P, f.P.T, atol=1e-9))


if __name__ == '__main__':
    unittest.main()
