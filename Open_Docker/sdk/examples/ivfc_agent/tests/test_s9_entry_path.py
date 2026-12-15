"""Geometry/regression tests for the S9 analytic entry path and bay gate."""

import math
from types import SimpleNamespace
import unittest

from ivfc_agent.parallel_park import Box2D, VehicleSpec, path_collides, vehicle_corners
from ivfc_agent.s9_controller import S9ControllerConfig, S9ParkingController
from ivfc_agent.s9_parking import BayEstimate


class TestS9EntryGeometry(unittest.TestCase):
    def _controller(self, l_center=2.98):
        ctrl = S9ParkingController(S9ControllerConfig(enabled=True))
        bay = BayEstimate(valid=True, reason='ok', s_center=37.52,
                          l_center=l_center, side=1, yaw=math.pi / 2,
                          world_center=(-91.61, -97.38),
                          gap_length=9.5)
        bay.obstacles = [Box2D(-12.75, 0, 0, 1.92, 0.88),
                         Box2D(-6.5, 0, 0, 1.92, 0.88),
                         Box2D(5.62, 0, 0, 1.92, 0.88)]
        ctrl.bay = bay
        ctrl.bay_origin = (-91.61, -97.38, math.pi / 2)
        return ctrl

    def test_analytic_entry_keeps_full_body_in_corridor(self):
        ctrl = self._controller()
        self.assertTrue(ctrl._make_entry_follower())
        pts = ctrl._entry_plan_local
        self.assertGreater(len(pts), 20)
        ymax = -9.0
        ymin = 9.0
        for p in pts:
            corners = vehicle_corners(p.x, p.y, p.yaw, VehicleSpec())
            ymax = max(ymax, max(c[1] for c in corners))
            ymin = min(ymin, min(c[1] for c in corners))
            self.assertEqual(p.gear, -1)
        # Outer kerb is ~+1.22m relative to bay centre; keep clear margin.
        self.assertLessEqual(ymax, 1.16)
        self.assertGreaterEqual(ymin, -5.35)
        self.assertEqual(pts[-1].gear, -1)
        self.assertAlmostEqual(pts[-1].x, -1.3936, delta=0.05)
        self.assertAlmostEqual(pts[-1].y, -0.04, delta=0.02)
        # Clearance from the parked row boxes.
        obs = [Box2D(-6.31, 0, 0, 1.92, 0.90),
               Box2D(6.77, 0, 0, 1.92, 0.90)]
        hits = sum(1 for p in pts
                   if path_collides(p.x, p.y, p.yaw, VehicleSpec(), obs, 0.15))
        self.assertEqual(hits, 0)

    def test_safe_bay_gate_accepts_safe_pose_and_rejects_sidewalk_overhang(self):
        ctrl = self._controller()
        # Approximate r48 parking-end pose (inside bay) and bad aligning pose.
        self.assertTrue(ctrl._park_box_safe(-1.25, -0.075, math.radians(0.1)))
        self.assertFalse(ctrl._park_box_safe(-1.85, -0.09, math.radians(-1.3)))
        self.assertFalse(ctrl._park_box_safe(-1.30, -0.25, 0.0))


if __name__ == '__main__':
    unittest.main()
