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


if __name__ == '__main__':
    unittest.main()
