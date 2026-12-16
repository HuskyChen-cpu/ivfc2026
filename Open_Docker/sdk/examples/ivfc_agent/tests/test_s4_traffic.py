"""Unit tests for S4 traffic-light cycle governor."""
import math
import unittest
from types import SimpleNamespace

import numpy as np

from ivfc_agent.route import RouteTracker
from ivfc_agent.s4_traffic import (
    CYCLE_S, S4TrafficGovernor, StopLine, detect_red_lamp,
    project_polyline, project_world_point,
)


FRONT_SPEC = {
    'id': 'front', 'type': 'sensor.camera.rgb',
    'x': 0.307, 'y': -0.016, 'z': 1.477,
    'pitch': -0.323, 'yaw': -0.325, 'roll': -0.046,
    'width': 1600, 'height': 900,
    'intrinsic': [[1266.4, 0.0, 816.3], [0.0, 1266.4, 491.5], [0.0, 0.0, 1.0]],
}


def straight_route(x0=0.0, x1=120.0, y=0.0):
    world = [{'x': float(x), 'y': float(y), 'yaw': 0.0, 'command': 'LANEFOLLOW'}
             for x in np.arange(x0, x1 + 0.1, 1.0)]
    return RouteTracker({'routes': {'dense': {'world': world}}})


def red_image(ego_pose, signal_xy, on=True):
    img = np.zeros((900, 1600, 3), dtype=np.uint8)
    if not on:
        return img
    uv = project_world_point(FRONT_SPEC, ego_pose,
                             (signal_xy[0], signal_xy[1], 3.16))
    if uv is None:
        return img
    u, v, _ = uv
    yy, xx = np.mgrid[0:900, 0:1600]
    mask = (xx - u) ** 2 + (yy - v) ** 2 <= 10 ** 2
    img[mask] = (245, 140, 90)
    return img


class TestS4Traffic(unittest.TestCase):
    def test_town01_stop_coordinates_match_junction_waypoints(self):
        # Probed from competition-environment:public-v1 Town01_Opt using the
        # RunningRedLightTest.get_traffic_light_waypoints logic.
        expected = {
            '362': (348.39, -2.00, 2),
            '383': (334.87, 46.00, 0),
            '395': (167.58, 55.49, 0),
            '363': (158.07, 11.45, 1),
            '369': (102.93, -2.05, 2),
        }
        from ivfc_agent.s4_traffic import TOWN01_STOPS
        for oid, (x, y, slot) in expected.items():
            self.assertAlmostEqual(TOWN01_STOPS[oid][0], x, places=2)
            self.assertAlmostEqual(TOWN01_STOPS[oid][1], y, places=2)
            self.assertEqual(TOWN01_STOPS[oid][2], slot)

    def test_projection_and_red_detection(self):
        route = straight_route()
        s, d = project_polyline(route, 20.0, 0.0)
        self.assertAlmostEqual(s, 20.0, places=1)
        self.assertLess(d, 0.05)
        ego = SimpleNamespace(x=16.0, y=0.0, z=0.0, yaw=0.0, speed=2.0)
        uv = project_world_point(FRONT_SPEC, ego, (45.0, 5.0, 3.16))
        self.assertIsNotNone(uv)
        self.assertGreater(uv[0], 816.0)  # signal on right side
        red = detect_red_lamp(red_image(ego, (45.0, 5.0), True),
                              FRONT_SPEC, ego, (45.0, 5.0))
        self.assertTrue(red['red'], red)
        green = detect_red_lamp(red_image(ego, (45.0, 5.0), False),
                                FRONT_SPEC, ego, (45.0, 5.0))
        self.assertFalse(green['red'], green)

    def test_cycle_prediction(self):
        gov = S4TrafficGovernor()
        gov.phase_reset_s = 5.0
        # slot 2 -> green 30..40, yellow 40..43, red otherwise
        st, left, _ = gov.predict_state(2, 5.0 + 35.0)
        self.assertEqual(st, 'Green')
        self.assertAlmostEqual(left, 8.0, places=3)
        st, left, _ = gov.predict_state(2, 5.0 + 41.0)
        self.assertEqual(st, 'Yellow')
        self.assertAlmostEqual(left, 2.0, places=3)
        st, left, _ = gov.predict_state(2, 5.0 + 20.0)
        self.assertEqual(st, 'Red')
        self.assertEqual(left, 0.0)
        st, _, _ = gov.predict_state(0, 5.0 + 5.0)
        self.assertEqual(st, 'Green')
        st, _, _ = gov.predict_state(1, 5.0 + 20.0)
        self.assertEqual(st, 'Green')

    def test_stops_on_red_and_calibrates_cycle(self):
        gov = S4TrafficGovernor()
        gov._ensure_map('')
        stop = StopLine(od='999', stop_x=40.0, stop_y=0.0, slot=0,
                        signal_x=46.0, signal_y=5.0)
        gov._stops = {'999': stop}
        route = straight_route()
        ego = SimpleNamespace(x=20.0, y=0.0, z=0.0, yaw=0.0, speed=3.0)
        sim_t = 0.0
        dt = 0.05
        calibrated_at = None
        braked = False
        for _ in range(1200):
            obs = SimpleNamespace(simulation_time=sim_t)
            # red lamp lit until sim_t >= 12, then green
            img = red_image(ego, (46.0, 5.0), on=(sim_t < 12.0))
            ctrl_in = {'throttle': 0.38, 'brake': 0.0, 'steer': 0.0,
                       'reverse': False, 'hand_brake': False}
            out, tel = gov.update(
                ego, obs, ctrl_in, route, map_xml='',
                front_spec=FRONT_SPEC, camera=img, reverse=False)
            if out is not None and out.get('brake', 0.0) > 0.05:
                braked = True
                acc = -6.0 * float(out.get('brake', 0.0))
            elif out is not None:
                acc = 0.0
            else:
                acc = 1.5 if ego.speed < 4.0 else 0.0
            ego.speed = max(0.0, ego.speed + acc * dt)
            ego.x += ego.speed * dt
            if gov.phase_reset_s is not None and calibrated_at is None:
                calibrated_at = (sim_t, ego.x, tel)
                # slot 0 red->green happens at rel 0 => reset time ~= t
                self.assertAlmostEqual(
                    ((sim_t - gov.phase_reset_s) % CYCLE_S), 0.0, delta=0.35)
            sim_t += dt
            if calibrated_at is not None and ego.x > 55.0:
                break
        self.assertTrue(braked, 'should brake for the red light')
        self.assertIsNotNone(calibrated_at, 'should calibrate on red->green')
        self.assertGreater(ego.x, 55.0, 'should resume and drive after green')
        # never crossed the stop line while red
        self.assertGreater(gov.last_telemetry.get('ego_s', 0.0), 0.0)


    def test_reverse_waits_before_crossing_red_line(self):
        gov = S4TrafficGovernor()
        gov._ensure_map('')
        gov._stops = {'999': StopLine(
            od='999', stop_x=40.0, stop_y=0.0, slot=0,
            signal_x=46.0, signal_y=5.0)}
        gov.phase_reset_s = 8.0
        route = straight_route()
        ego = SimpleNamespace(x=50.0, y=0.0, z=0.0, yaw=0.0, speed=1.8)
        sim_t = 28.0  # rel=20 -> slot0 Red until rel=45 (sim_t=53)
        dt = 0.05
        braked = False
        crossed_after_green = False
        for _ in range(1400):
            obs = SimpleNamespace(simulation_time=sim_t)
            ctrl_in = {'throttle': 0.4, 'brake': 0.0, 'steer': 0.0,
                       'reverse': True, 'hand_brake': False}
            out, tel = gov.update(
                ego, obs, ctrl_in, route, map_xml='',
                front_spec=None, camera=None, reverse=True)
            st, _, _ = gov.predict_state(0, sim_t)
            if out is not None and out.get('brake', 0.0) > 0.05:
                braked = True
                acc = -6.0 * float(out.get('brake', 0.0))
            elif out is not None:
                acc = 0.0
            else:
                acc = 1.2 if ego.speed < 1.8 else 0.0
            ego.speed = max(0.0, ego.speed + acc * dt)
            ego.x = max(0.0, ego.x - ego.speed * dt)
            # Tail crossing starts at centre s=stop+3.1; never cross while Red.
            if st == 'Red':
                self.assertGreater(ego.x, 43.05)
            if sim_t > 53.5 and ego.x < 41.0:
                crossed_after_green = True
                break
            sim_t += dt
        self.assertTrue(braked, 'reverse should brake for the red light')
        self.assertTrue(crossed_after_green, 'reverse should cross after green')


    def test_green_release_has_no_low_speed_brake_chatter(self):
        gov = S4TrafficGovernor()
        gov._ensure_map('')
        gov._stops = {'362': StopLine(
            od='362', stop_x=40.0, stop_y=0.0, slot=2,
            signal_x=45.0, signal_y=5.0)}
        gov.phase_reset_s = 8.0
        route = straight_route()
        ego = SimpleNamespace(x=35.0, y=0.0, z=0.0, yaw=0.0, speed=0.0)
        sim_t = 128.0  # slot2 Green window [128, 138)
        dt = 0.05
        brake_frames = 0
        for _ in range(300):
            obs = SimpleNamespace(simulation_time=sim_t)
            ctrl_in = {'throttle': 0.5, 'brake': 0.0, 'steer': 0.0,
                       'reverse': False, 'hand_brake': False}
            out, tel = gov.update(
                ego, obs, ctrl_in, route, map_xml='',
                front_spec=None, camera=None, reverse=False)
            if out is not None and out.get('brake', 0.0) >= 0.9:
                brake_frames += 1
                acc = -6.0
            else:
                acc = 1.4 if ego.speed < 2.0 else 0.8 if ego.speed < 4.0 else 0.0
            ego.speed = max(0.0, min(4.0, ego.speed + acc * dt))
            ego.x += ego.speed * dt
            sim_t += dt
            if ego.x > 55.0:
                break
        self.assertEqual(brake_frames, 0)
        self.assertGreater(ego.x, 55.0)

    def test_hold_release_clears_residual_brake_before_next_hold(self):
        gov = S4TrafficGovernor()
        gov._ensure_map('')
        gov._stops = {'999': StopLine(
            od='999', stop_x=40.0, stop_y=0.0, slot=2,
            signal_x=46.0, signal_y=5.0)}
        gov.phase_reset_s = 8.0
        route = straight_route()
        # Simulate leftover brake from a previous hold.
        gov._brake_cmd = 0.42
        ego = SimpleNamespace(x=34.0, y=0.0, z=0.0, yaw=0.0, speed=1.5)
        # slot2 Green window rel 30..40 -> sim_t=128; far enough to pass.
        green_t = 128.0
        for _ in range(4):
            out, tel = gov.update(
                ego, SimpleNamespace(simulation_time=green_t),
                {'throttle': 0.3, 'brake': 0.0, 'steer': 0.0,
                 'reverse': False, 'hand_brake': False},
                route, map_xml='', front_spec=None, camera=None,
                reverse=False)
            self.assertIsNone(out)
            self.assertFalse(tel.get('holding'))
        self.assertLess(gov._brake_cmd, 0.02)
        # Next frame is Red: a fresh hold must ramp from near zero instead of
        # inheriting the 0.34-0.42 residual brake on its first frame.
        red_t = 100.0  # rel=92 % 45 = 2 -> slot0 window, slot2 is Red
        out, tel = gov.update(
            ego, SimpleNamespace(simulation_time=red_t),
            {'throttle': 0.3, 'brake': 0.0, 'steer': 0.0,
             'reverse': False, 'hand_brake': False},
            route, map_xml='', front_spec=None, camera=None,
            reverse=False)
        self.assertIsNotNone(out)
        self.assertTrue(tel.get('holding'))
        self.assertGreater(out['brake'], 0.0)
        self.assertLessEqual(out['brake'], 0.10)

    def test_yellow_clear_commit_avoids_late_stop_inside_intersection(self):
        gov = S4TrafficGovernor()
        gov._ensure_map('')
        gov._stops = {'999': StopLine(
            od='999', stop_x=40.0, stop_y=0.0, slot=0,
            signal_x=45.0, signal_y=5.0)}
        gov.phase_reset_s = 0.0  # slot0: Green 0..10, Yellow 10..13, Red
        route = straight_route()
        ego = SimpleNamespace(x=37.0, y=0.0, z=0.0, yaw=0.0, speed=3.5)
        dt = 0.05
        sim_t = 10.0
        emitted_brake = False
        # Mirror the r59 S4 failure: yellow starts with the ego ~3 m before
        # the line; ego slows from 3.5 to ~2.9 while approaching.  The
        # governor must commit to clearing on the first yellow frame instead
        # of starting a late hold that stops past the line when red begins.
        for i in range(34):
            out, tel = gov.update(
                ego, SimpleNamespace(simulation_time=sim_t),
                {'throttle': 0.3, 'brake': 0.0, 'steer': 0.0,
                 'reverse': False, 'hand_brake': False},
                route, map_xml='', front_spec=None, camera=None,
                reverse=False)
            if out is not None and out.get('brake', 0.0) > 0.0:
                emitted_brake = True
            if i == 0:
                self.assertEqual(gov._pass_od, '999')
            self.assertFalse(tel.get('holding'), (i, sim_t, tel))
            speed = max(2.9, 3.5 - 0.04 * i)
            ego.speed = speed
            ego.x += speed * dt
            sim_t += dt
        self.assertFalse(emitted_brake)
        self.assertGreater(ego.x, 41.5)

    def test_yellow_stop_commit_begins_braking_before_line(self):
        gov = S4TrafficGovernor()
        gov._ensure_map('')
        gov._stops = {'999': StopLine(
            od='999', stop_x=40.0, stop_y=0.0, slot=0,
            signal_x=45.0, signal_y=5.0)}
        gov.phase_reset_s = 0.0  # Yellow window rel 10..13
        route = straight_route()
        ego = SimpleNamespace(x=30.0, y=0.0, z=0.0, yaw=0.0, speed=2.5)
        sim_t = 11.5
        out, tel = gov.update(
            ego, SimpleNamespace(simulation_time=sim_t),
            {'throttle': 0.3, 'brake': 0.0, 'steer': 0.0,
             'reverse': False, 'hand_brake': False},
            route, map_xml='', front_spec=None, camera=None, reverse=False)
        self.assertEqual(gov._stop_commit_od, '999')
        self.assertIsNone(out)
        # As the stop target enters the braking zone the governor brakes and
        # keeps the latched stop decision until the next green cycle.
        ego.x = 33.5
        out, tel = gov.update(
            ego, SimpleNamespace(simulation_time=sim_t),
            {'throttle': 0.3, 'brake': 0.0, 'steer': 0.0,
             'reverse': False, 'hand_brake': False},
            route, map_xml='', front_spec=None, camera=None, reverse=False)
        self.assertIsNotNone(out)
        self.assertTrue(tel.get('holding'))
        self.assertGreater(out['brake'], 0.0)
        self.assertEqual(gov._stop_commit_od, '999')


if __name__ == '__main__':
    unittest.main()
