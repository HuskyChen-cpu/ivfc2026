# -*- coding: utf-8 -*-
"""回归测试：AutoMoT 横向 PID 的可配置预瞄（ISSUE-018）。

默认行为必须保持官方公式（0.1m 点列下 idx=24，约 2.4m）；
显式 lookahead_m 时按米取点，避免模型 route 近端噪声主导转向。
"""
import sys
import unittest
from pathlib import Path

import numpy as np

_HERE = Path(__file__).resolve().parent
_EXAMPLES = _HERE.parent.parent
if str(_EXAMPLES) not in sys.path:
    sys.path.insert(0, str(_EXAMPLES))

from ivfc_agent.models.automot_agent_backend import _LateralPIDController  # noqa: E402


def _route_with_offset(offset_x: float = 10.0, lateral: float = 1.0) -> np.ndarray:
    """0.1m 点列的直线 route；在 offset_x 之后横向偏移 lateral。"""
    x = np.arange(0.0, 20.0 + 1e-6, 0.1, dtype=np.float32)
    y = np.where(x >= offset_x - 1e-6, lateral, 0.0).astype(np.float32)
    return np.stack([x, y], axis=1)


class TestAutomotLookahead(unittest.TestCase):
    def test_default_uses_official_index(self):
        ctrl = _LateralPIDController(default_lookahead=24)
        # 2.4m 处仍在直线段（y=0），默认预瞄不应看到 10m 处的偏移
        steer = ctrl.step(_route_with_offset(), current_speed=6.5)
        self.assertAlmostEqual(steer, 0.0, places=6)

    def test_explicit_lookahead_sees_offset(self):
        ctrl = _LateralPIDController(default_lookahead=24)
        # 10m 处 y=1m，显式预瞄应产生正（右）转
        steer = ctrl.step(_route_with_offset(), current_speed=6.5, lookahead_m=10.0)
        self.assertGreater(steer, 0.1)

    def test_explicit_lookahead_zero_is_official(self):
        ctrl = _LateralPIDController(default_lookahead=24)
        a = ctrl.step(_route_with_offset(), current_speed=6.5)
        ctrl2 = _LateralPIDController(default_lookahead=24)
        b = ctrl2.step(_route_with_offset(), current_speed=6.5, lookahead_m=0.0)
        self.assertAlmostEqual(a, b, places=6)

    def test_lookahead_clamps_at_route_end(self):
        # 路线末端只剩 10m：100 个 0.1m 点，lookahead_m=10 会算出 idx=100，
        # 必须夹到 99，不能越界触发 rule fallback。
        ctrl = _LateralPIDController(default_lookahead=24)
        route = np.zeros((100, 2), dtype=np.float32)
        route[:, 0] = np.arange(100, dtype=np.float32) * 0.1
        steer = ctrl.step(route, current_speed=6.5, lookahead_m=10.0)
        self.assertTrue(np.isfinite(steer))

    def test_empty_route_returns_zero(self):
        ctrl = _LateralPIDController(default_lookahead=24)
        steer = ctrl.step(np.zeros((0, 2), dtype=np.float32),
                          current_speed=6.5, lookahead_m=10.0)
        self.assertEqual(steer, 0.0)


if __name__ == '__main__':
    unittest.main()
