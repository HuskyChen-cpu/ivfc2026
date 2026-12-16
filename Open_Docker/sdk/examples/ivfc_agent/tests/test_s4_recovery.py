"""Unit tests for S4 late-evidence reverse recovery."""
import math
import unittest
from types import SimpleNamespace

import numpy as np

from ivfc_agent.s4_recovery import S4RecoveryController


class TestS4Recovery(unittest.TestCase):
    def test_reverse_path_tracks_back_to_staging_and_completes(self):
        route = np.column_stack((np.arange(0.0, 140.0, 1.0), np.zeros(140)))
        ego = SimpleNamespace(x=60.0, y=0.0, yaw=0.0, speed=4.0, route_s=60.0)
        rec = S4RecoveryController()
        self.assertTrue(rec.start(ego, route, 20.0, 60.0))
        self.assertTrue(rec.follower.config.balanced_coast)
        x, y, yaw, speed = 60.0, 0.0, 0.0, 4.0
        dt = 0.05
        for _ in range(4000):
            ego = SimpleNamespace(x=x, y=y, yaw=yaw, speed=speed, route_s=x)
            ctrl, tel = rec.update(ego, dt)
            self.assertIsNotNone(ctrl)
            steer = float(ctrl.get('steer', 0.0))
            gear = -1.0 if ctrl.get('reverse') else 1.0
            acc = float(ctrl.get('throttle', 0.0)) * 1.5 \
                - float(ctrl.get('brake', 0.0)) * 2.5
            v = max(0.0, abs(speed) + acc * dt)
            if ctrl.get('brake', 0.0) > 0.5 and v < 0.03:
                v = 0.0
            speed = gear * v
            wheel = steer * 0.97
            ymid = yaw + 0.5 * speed / 2.85 * math.tan(wheel) * dt
            x += speed * math.cos(ymid) * dt
            y += speed * math.sin(ymid) * dt
            yaw += speed / 2.85 * math.tan(wheel) * dt
            if rec.state == 'replan_ready':
                break
        self.assertEqual(rec.state, 'replan_ready')
        self.assertAlmostEqual(x, 20.0, delta=0.25)
        self.assertAlmostEqual(y, 0.0, delta=0.05)
        self.assertAlmostEqual(math.degrees(yaw), 0.0, delta=1.0)


if __name__ == '__main__':
    unittest.main()
