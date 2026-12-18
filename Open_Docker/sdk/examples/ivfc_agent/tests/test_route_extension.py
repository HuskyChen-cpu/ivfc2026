"""Unit tests for Scene6 parking-route reconstruction geometry."""

import unittest

from ivfc_agent.route import RouteTracker


def _straight_route():
    world = [
        {'x': float(x), 'y': 0.0, 'z': 0.0, 'yaw': 0.0,
         'command': 'LANEFOLLOW'}
        for x in range(0, 41)
    ]
    gps = [
        {'lon': x / 111000.0, 'lat': 0.0, 'z': 0.0,
         'command': 'LANEFOLLOW'}
        for x in range(0, 41)
    ]
    return RouteTracker({'routes': {'dense': {
        'world': world, 'gps': gps}}})


class TestParkingRouteExtension(unittest.TestCase):
    def test_endpoint_accounts_for_gnss_antenna_offset(self):
        route = _straight_route()
        new_route = route.extended_to_parking_point(
            70.0, 5.0, 0.0, 10.0, 0.0,
            stop_margin_m=0.4, straight_overshoot_m=2.0,
            gps_offset_m=1.3936, step_m=0.5)
        self.assertIsNotNone(new_route)
        end = new_route.world[-1]
        # GPS path ends 1.3936 m behind the actor; actor then sits 0.4 m
        # toward the lane from the bay, plus 2.0 m straight look-ahead.
        self.assertAlmostEqual(end[0], 70.0 - 1.3936 + 2.0, places=2)
        self.assertAlmostEqual(end[1], 5.0 - 0.4, places=2)
        # The GPS-stop abeam point (before straight overshoot) is shifted back.
        pts = new_route.world
        min_dist = min(((p[0] - 70.0) ** 2 + (p[1] - 5.0) ** 2) ** 0.5
                       for p in pts)
        self.assertLess(min_dist, 0.8)
        self.assertGreater(len(new_route.gps), 2)

    def test_short_redirect_merge_is_smooth(self):
        route = _straight_route()
        new_route = route.extended_to_parking_point(
            70.0, 3.0, 0.0, 62.0, 0.0,
            stop_margin_m=0.35, straight_overshoot_m=2.5,
            gps_offset_m=1.3936, step_m=0.5)
        self.assertIsNotNone(new_route)
        import math
        pts = new_route.world[-8:]
        max_heading = max(
            abs(math.degrees(math.atan2(float(b[1] - a[1]),
                                        float(b[0] - a[0]))))
            for a, b in zip(pts[:-1], pts[1:])
            if abs(float(b[0] - a[0])) + abs(float(b[1] - a[1])) > 1e-6)
        # The old zero-span branch put the full lateral offset into one
        # 0.5 m step (~63 deg); smooth merge must stay well below that.
        self.assertLess(max_heading, 45.0)
        self.assertAlmostEqual(float(new_route.world[-1][1]), 3.0 - 0.35,
                               places=2)

    def test_early_pre_shift_is_capped_for_boundary_clearance(self):
        # r42: early shift toward the parking strip is capped at
        # pre_frac=0.12 so a yaw-angled ego cannot clip a boundary vehicle
        # (S6-0169 p1_rear_boundary collision at pre_frac=0.20).
        route = _straight_route()
        new_route = route.extended_to_parking_point(
            70.0, 5.0, 0.0, 40.0, 0.0,
            stop_margin_m=0.35, straight_overshoot_m=2.5,
            gps_offset_m=1.3936, step_m=0.5)
        self.assertIsNotNone(new_route)
        plateau = [float(y) for x, y in new_route.world
                   if 54.0 <= float(x) <= 63.0]
        self.assertTrue(plateau)
        # lateral=5.0, pre_frac=0.12 -> 0.60 m (old 0.20 -> 1.00 m).
        self.assertAlmostEqual(max(plateau), 0.60, places=2)
        self.assertLessEqual(max(abs(y) for y in plateau), 0.65)
        # The final merge still reaches the bay-side stop offset.
        end = new_route.world[-1]
        self.assertGreater(float(end[1]), 4.0)

    def test_origin_override_after_driving_past_route_end(self):
        route = _straight_route()
        new_route = route.extended_to_parking_point(
            70.0, 5.0, 0.0, 55.0, 2.0,
            straight_overshoot_m=2.0, gps_offset_m=1.3936, step_m=0.5,
            origin_xy=(55.0, 2.0), origin_yaw=0.0)
        self.assertIsNotNone(new_route)
        # Starts from the live ego pose, not the stale P0 route endpoint.
        self.assertAlmostEqual(float(new_route.world[0][0]), 55.0, places=2)
        self.assertAlmostEqual(float(new_route.world[0][1]), 2.0, places=2)
        self.assertEqual(len(new_route.gps), len(new_route.world))
        self.assertLess(float(new_route.world[:, 0].max()), 73.0)


if __name__ == '__main__':
    unittest.main()
