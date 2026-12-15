"""Unit test for S4 pure-pursuit detour route following."""
import math
import unittest
from types import SimpleNamespace

import numpy as np

from ivfc_agent.route import RouteTracker
from ivfc_agent.s4_follow import S4FollowConfig, S4RouteFollower


class TestS4Follow(unittest.TestCase):
    def test_follows_straight_then_curve(self):
        # 60m straight east, then 90-degree left arc of radius 12, then 30m.
        pts = [(float(x), 0.0) for x in np.arange(0.0, 60.0, 1.0)]
        cx, cy, rad = 60.0, 12.0, 12.0
        for i in range(1, 25):
            ang = -math.pi / 2 + (math.pi / 2) * i / 24.0
            pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
        for i in range(1, 31):
            pts.append((cx, cy + float(i)))
        world = [{'x': x, 'y': y, 'yaw': 0.0, 'command': 'LANEFOLLOW'}
                 for x, y in pts]
        route = RouteTracker({'routes': {'dense': {'world': world}}})
        ego = SimpleNamespace(x=0.0, y=0.0, yaw=0.0, speed=0.0)
        fol = S4RouteFollower(S4FollowConfig(max_speed=3.5))
        self.assertTrue(fol.start(route, ego))
        x, y, yaw, speed, steer = 0.0, 0.0, 0.0, 0.0, 0.0
        dt = 0.05
        max_dist = 0.0
        for _ in range(5000):
            ego = SimpleNamespace(x=x, y=y, yaw=yaw, speed=speed)
            ctrl, tel = fol.update(ego, dt)
            if ctrl is None:
                break
            acc = float(ctrl['throttle']) * 3.2 - float(ctrl['brake']) * 4.0
            speed = max(0.0, speed + acc * dt)
            steer += (float(ctrl['steer']) - steer) * min(1.0, dt / 0.15)
            wheel = steer * 0.97
            ymid = yaw + 0.5 * speed / 2.85 * math.tan(wheel) * dt
            x += speed * math.cos(ymid) * dt
            y += speed * math.sin(ymid) * dt
            yaw += speed / 2.85 * math.tan(wheel) * dt
            proj = route.project_world(x, y)
            max_dist = max(max_dist, proj.distance)
            last_ctrl = ctrl
        self.assertTrue(fol.completed, tel)
        self.assertGreaterEqual(float(last_ctrl['brake']), 0.95)
        self.assertEqual(float(last_ctrl['steer']), 0.0)
        self.assertLess(max_dist, 1.0)
        self.assertLess(math.hypot(x - pts[-1][0], y - pts[-1][1]), 5.0)


if __name__ == '__main__':
    unittest.main()
