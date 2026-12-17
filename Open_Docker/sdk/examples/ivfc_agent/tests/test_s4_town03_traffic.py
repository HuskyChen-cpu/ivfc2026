"""Town03 stop-sign and traffic-light governor tests."""

import math
import os
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np

from ivfc_agent.route import RouteTracker
from ivfc_agent.s4_traffic import (
    STOP_SIGN_STOP_FRAMES, TOWN01_STOPS, S4TrafficGovernor,
    detect_signal_lamp, parse_town03_map, project_world_point,
)


FRONT_SPEC = {
    'id': 'front', 'type': 'sensor.camera.rgb',
    'x': 0.307, 'y': -0.016, 'z': 1.477,
    'pitch': -0.323, 'yaw': -0.325, 'roll': -0.046,
    'width': 1600, 'height': 900,
    'intrinsic': [[1266.4, 0.0, 816.3], [0.0, 1266.4, 491.5],
                  [0.0, 0.0, 1.0]],
}

MAP_TOWN03 = '''<OpenDRIVE>
<header date="2020-07-31T16:15:37"/>
<road id="1" length="120" junction="-1">
 <planView><geometry s="0" x="0" y="0" hdg="0" length="120"><line/></geometry></planView>
 <lanes><laneOffset s="0" a="0" b="0" c="0" d="0"/>
  <laneSection s="0">
   <left><lane id="1" type="driving"><width sOffset="0" a="3.5" b="0" c="0" d="0"/></lane></left>
   <center><lane id="0" type="none"/></center>
   <right><lane id="-1" type="driving"><width sOffset="0" a="3.5" b="0" c="0" d="0"/></lane></right>
  </laneSection></lanes>
 <objects>
  <object id="10" name="Stencil_STOP" s="40" t="-1.75" hdg="0" orientation="+" type="-1" width="2.3" length="2.9"/>
 </objects>
 <signals>
  <signal id="100" s="112" t="4" type="1000001" dynamic="yes"/>
  <signalReference id="100" s="110" t="0" orientation="-"><validity fromLane="-1" toLane="-1"/></signalReference>
  <signal id="101" s="112" t="-4" type="1000001" dynamic="yes"/>
  <signalReference id="101" s="110" t="0" orientation="-"><validity fromLane="1" toLane="1"/></signalReference>
 </signals>
</road>
<controller id="201" sequence="2"><control signalId="100" type=""/></controller>
<controller id="202" sequence="1"/>
<controller id="203" sequence="2"/>
<controller id="204" sequence="3"/>
<controller id="301" sequence="1"/>
<controller id="302" sequence="2"/>
<controller id="303" sequence="0"><control signalId="101" type=""/></controller>
<junction id="7" name="j7">
 <controller id="201" sequence="2"/><controller id="202" sequence="1"/>
 <controller id="203" sequence="2"/><controller id="204" sequence="3"/>
</junction>
<junction id="8" name="j8">
 <controller id="301" sequence="1"/><controller id="302" sequence="2"/>
 <controller id="303" sequence="0"/>
</junction>
</OpenDRIVE>'''

MAP_OVERLAP = MAP_TOWN03.replace('s="110"', 's="48"')

MAP_ROAD2 = '''<OpenDRIVE>
<header date="2020-07-31T16:15:37"/>
<road id="2" length="104.39" junction="-1">
 <planView>
  <geometry s="0" x="-12.106499144186472" y="199.55896922613357" hdg="3.1164678126086698" length="38.5410212600313"><line/></geometry>
  <geometry s="38.5410212600313" x="-50.6353563871711" y="200.52720438140028" hdg="3.1164678126086698" length="41.917657847644882"><arc curvature="3.6711157981514669e-2"/></geometry>
  <geometry s="80.458679107676176" x="-78.514995575951172" y="174.84999847412109" hdg="-1.627871735110948" length="11.427840025153811"><line/></geometry>
  <geometry s="91.886519132829989" x="-79.166890140464446" y="163.4407670751196" hdg="-1.6278717351109475" length="12.503480867170026"><arc curvature="2.0e-3"/></geometry>
 </planView>
 <objects>
  <object id="2242" name="Stencil_STOP" s="103.41614972844172" t="-8.749997106766173" hdg="8.2193600974278525e-6" orientation="-" type="-1" width="2.3535333974853359" length="2.9276206459131231"/>
 </objects>
</road>
</OpenDRIVE>'''


def route_x(y=1.75, length=120.0, step=1.0, x0=0.0):
    world = [{'x': float(x), 'y': float(y), 'yaw': 0.0,
              'command': 'LANEFOLLOW'}
             for x in np.arange(x0, x0 + length + 0.01, step)]
    return RouteTracker({'routes': {'dense': {'world': world}}})


def route_through(x, y, yaw, half=20.0, step=1.0):
    dx, dy = math.cos(yaw), math.sin(yaw)
    world = []
    n = int(2 * half / step)
    for i in range(n + 1):
        d = -half + i * step
        world.append({'x': x + d * dx, 'y': y + d * dy,
                      'yaw': math.degrees(yaw), 'command': 'LANEFOLLOW'})
    return RouteTracker({'routes': {'dense': {'world': world}}})


def lamp_image(color, ego, signal_xy=(112.0, -4.0), z=3.8):
    img = np.zeros((900, 1600, 3), dtype=np.uint8)
    uv = project_world_point(FRONT_SPEC, ego,
                             (signal_xy[0], signal_xy[1], z))
    if uv is None:
        return img
    u, v, _ = uv
    yy, xx = np.mgrid[0:900, 0:1600]
    img[(xx - u) ** 2 + (yy - v) ** 2 <= 10 ** 2] = color
    return img


CONTROL = {'throttle': 0.3, 'brake': 0.0, 'steer': 0.0,
           'reverse': False, 'hand_brake': False}


def step_dynamics(ego, out, dt, max_speed=3.0, throttle_acc=1.5,
                  decel_gain=6.0):
    if out is not None:
        brake = float(out.get('brake', 0.0) or 0.0)
        throttle = float(out.get('throttle', 0.0) or 0.0)
        if brake > 0.0:
            acc = -decel_gain * brake
        elif throttle > 0.0:
            acc = throttle_acc
        else:
            acc = 0.0
    else:
        acc = 1.5 if ego.speed < max_speed else 0.0
    ego.speed = max(0.0, ego.speed + acc * dt)
    if ego.speed > max_speed:
        ego.speed = max_speed
    ego.x += ego.speed * dt


class TestTown03Parsing(unittest.TestCase):
    def test_parse_stop_signs_refs_and_controller_groups(self):
        signs, refs, groups, sigpos = parse_town03_map(MAP_TOWN03)
        self.assertEqual(len(signs), 1)
        sign = signs[0]
        self.assertEqual(sign.od, 'stop:10')
        self.assertAlmostEqual(sign.x, 40.0, places=3)
        self.assertAlmostEqual(sign.y, 1.75, places=3)
        self.assertAlmostEqual(sign.yaw, 0.0, places=3)
        # Signal reference uses lane centre: lane -1 sits at y=1.75,
        # lane +1 at y=-1.75 and travels opposite to the route.
        by_key = {(r.od, r.lane): r for r in refs}
        self.assertEqual(len(refs), 2)
        self.assertAlmostEqual(by_key[('100', -1)].x, 110.0, places=3)
        self.assertAlmostEqual(by_key[('100', -1)].y, 1.75, places=3)
        self.assertAlmostEqual(by_key[('100', -1)].yaw, 0.0, places=3)
        self.assertAlmostEqual(by_key[('101', 1)].yaw, math.pi, places=3)
        # Controller slot order from XML is only an untrusted guess; assert
        # junction membership, cycle length and a valid slot index instead.
        self.assertEqual(groups['100'][0], '7')
        self.assertEqual(groups['100'][2], 60.0)
        self.assertIn(groups['100'][1], (0, 1, 2, 3))
        self.assertEqual(groups['101'][0], '8')
        self.assertEqual(groups['101'][2], 45.0)
        self.assertIn(groups['101'][1], (0, 1, 2))
        self.assertEqual(len(sigpos), 2)
        self.assertAlmostEqual(sigpos['100'][0], 112.0, places=3)
        self.assertAlmostEqual(sigpos['101'][1], 4.0, places=3)

    def test_map_without_stop_objects_keeps_town01_legacy_stops(self):
        start = MAP_TOWN03.index(' <objects>')
        end = MAP_TOWN03.index(' </objects>') + len(' </objects>')
        map_no_signs = MAP_TOWN03[:start] + MAP_TOWN03[end:]
        gov = S4TrafficGovernor()
        gov._ensure_map(map_no_signs)
        self.assertFalse(gov._town03)
        self.assertEqual(set(gov._stops), set(TOWN01_STOPS))
        self.assertTrue(all(s.mode == 'town01' for s in gov._stops.values()))

    def test_route_matching_respects_lateral_and_direction(self):
        gov = S4TrafficGovernor()
        gov._ensure_map(MAP_TOWN03)
        route = route_x(1.75)
        gov._update_route_stops(route)
        sign = gov._stop_signs[0]
        self.assertIsNotNone(sign.route_s)
        self.assertAlmostEqual(sign.route_s, 40.0, places=1)
        self.assertAlmostEqual(sign.target_s, 42.0, places=1)
        self.assertEqual(set(gov._stops), {'100'})
        stop = gov._stops['100']
        self.assertAlmostEqual(stop.route_s, 110.0, places=1)
        self.assertEqual(stop.slot, 0)
        self.assertEqual(stop.junction, '7')
        self.assertAlmostEqual(stop.cycle_s, 60.0)
        self.assertAlmostEqual(stop.stop_x, 110.0, places=2)
        self.assertAlmostEqual(stop.stop_y, 1.75, places=2)

        # Adjacent lane (3.5 m lateral) and opposite-direction lane excluded.
        gov2 = S4TrafficGovernor()
        gov2._ensure_map(MAP_TOWN03)
        gov2._update_route_stops(route_x(5.25))
        self.assertIsNone(gov2._stop_signs[0].route_s)
        self.assertEqual(gov2._stops, {})
        gov3 = S4TrafficGovernor()
        gov3._ensure_map(MAP_TOWN03)
        world = [{'x': float(x), 'y': 1.75, 'yaw': 180.0,
                  'command': 'LANEFOLLOW'}
                 for x in np.arange(120.0, -0.1, -1.0)]
        rev_route = RouteTracker({'routes': {'dense': {'world': world}}})
        gov3._update_route_stops(rev_route)
        self.assertIsNone(gov3._stop_signs[0].route_s)
        self.assertEqual(gov3._stops, {})

    def test_road2_stop_obj_coordinate_fixture(self):
        signs, _, _, _ = parse_town03_map(MAP_ROAD2)
        self.assertEqual(len(signs), 1)
        sign = signs[0]
        self.assertEqual(sign.od, 'stop:2242')
        self.assertLess(math.hypot(sign.x + 88.56, sign.y + 152.43), 0.3)
        target_x = sign.x + 2.0 * math.cos(sign.yaw)
        target_y = sign.y + 2.0 * math.sin(sign.yaw)
        self.assertLess(math.hypot(target_x + 88.509, target_y + 150.268),
                        0.3)

    def test_public_town03_map_counts_and_coordinates(self):
        path = '/opt/carla/CarlaUE4/Content/Carla/Maps/OpenDrive/Town03_Opt.xodr'
        if not os.path.exists(path):
            self.skipTest('public Town03 map not mounted on host')
        with open(path, encoding='utf-8') as fh:
            xml = fh.read()
        signs, refs, groups, sigpos = parse_town03_map(xml)
        self.assertEqual(len(signs), 22)
        self.assertEqual(len(refs), 112)
        self.assertEqual(len(sigpos), 38)
        self.assertEqual(len(groups), 38)
        by_od = {s.od: s for s in signs}
        s2242 = by_od['stop:2242']
        self.assertLess(math.hypot(s2242.x + 88.56, s2242.y + 152.43), 0.3)
        self.assertLess(math.hypot(by_od['stop:2214'].x + 74.70,
                                   by_od['stop:2214'].y + 123.14), 0.3)
        self.assertLess(math.hypot(by_od['stop:2272'].x + 63.61,
                                   by_od['stop:2272'].y + 139.64), 0.3)
        self.assertEqual(groups['1998'][0], '238')
        self.assertEqual(groups['1998'][2], 60.0)
        self.assertEqual(groups['2015'][0], '861')
        self.assertEqual(groups['2015'][2], 60.0)


class TestTown03StopSigns(unittest.TestCase):
    def test_stops_latches_releases_and_does_not_retrigger(self):
        gov = S4TrafficGovernor()
        route = route_x(1.75)
        ego = SimpleNamespace(x=20.0, y=1.75, z=0.0, yaw=0.0, speed=3.0)
        sim_t = 0.0
        dt = 0.05
        latched = None
        stopped_frames = 0
        for _ in range(400):
            out, tel = gov.update(
                ego, SimpleNamespace(simulation_time=sim_t), CONTROL, route,
                map_xml=MAP_TOWN03, front_spec=None, camera=None)
            if (tel.get('mode') == 'stop_sign'
                    and ego.speed < 0.08
                    and abs(float(tel.get('d_target', 9.0))) <= 1.0):
                stopped_frames += 1
            if tel.get('latched'):
                latched = tel
                break
            step_dynamics(ego, out, dt)
            sim_t += dt
        self.assertIsNotNone(latched, 'stop sign should be latched')
        self.assertGreaterEqual(stopped_frames, STOP_SIGN_STOP_FRAMES)
        self.assertLess(abs(latched['ego_s'] - 42.0), 1.0)
        self.assertAlmostEqual(latched['stop_s'], 40.0, places=1)
        self.assertAlmostEqual(latched['target_s'], 42.0, places=1)
        # Release after latching and never re-trigger behind the sign.
        brake_after_latch = False
        for _ in range(200):
            out, tel = gov.update(
                ego, SimpleNamespace(simulation_time=sim_t), CONTROL, route,
                map_xml=MAP_TOWN03, front_spec=None, camera=None)
            if out is not None and out.get('brake', 0.0) > 0.0:
                brake_after_latch = True
            step_dynamics(ego, out, dt)
            sim_t += dt
            if ego.x > 50.0:
                break
        self.assertGreater(ego.x, 50.0)
        self.assertFalse(brake_after_latch)

    def test_reverse_ignores_stop_sign(self):
        gov = S4TrafficGovernor()
        route = route_x(1.75)
        ego = SimpleNamespace(x=40.0, y=1.75, z=0.0, yaw=0.0, speed=2.0)
        out, tel = gov.update(
            ego, SimpleNamespace(simulation_time=10.0),
            {'throttle': 0.3, 'brake': 0.0, 'steer': 0.0,
             'reverse': True, 'hand_brake': False},
            route, map_xml=MAP_TOWN03, reverse=True)
        self.assertIsNone(out)
        self.assertNotEqual(tel.get('mode'), 'stop_sign')
        self.assertFalse(tel.get('holding', False))

    def test_replan_route_recomputes_and_clears_latch(self):
        gov = S4TrafficGovernor()
        route = route_x(1.75)
        ego = SimpleNamespace(x=20.0, y=1.75, z=0.0, yaw=0.0, speed=3.0)
        sim_t = 0.0
        dt = 0.05
        for _ in range(400):
            out, tel = gov.update(
                ego, SimpleNamespace(simulation_time=sim_t), CONTROL, route,
                map_xml=MAP_TOWN03)
            step_dynamics(ego, out, dt)
            sim_t += dt
            if tel.get('latched'):
                break
        self.assertTrue(tel.get('latched'))
        # New route object (replan) resets the latch; ego is still at the
        # sign target so it must hold/track again.
        new_route = route_x(1.75)
        out, tel = gov.update(
            ego, SimpleNamespace(simulation_time=sim_t), CONTROL, new_route,
            map_xml=MAP_TOWN03)
        self.assertEqual(tel.get('mode'), 'stop_sign')
        self.assertFalse(tel.get('latched'))
        self.assertTrue(tel.get('holding'))
        self.assertIsNotNone(out)
        # A replan that avoids the sign leaves it unmatched.
        gov._update_route_stops(route_x(5.25))
        self.assertIsNone(gov._stop_signs[0].route_s)

    def test_stop_sign_with_controller_decel_calibration(self):
        # controller.py maps brake -> decel ~= 10 * brake; verify the full
        # approach reaches the 8-frame latch within 1 m of the target.
        gov = S4TrafficGovernor()
        route = route_x(1.75)
        ego = SimpleNamespace(x=20.0, y=1.75, z=0.0, yaw=0.0, speed=3.0)
        sim_t = 0.0
        dt = 0.05
        latched = None
        max_frames = 0
        for _ in range(800):
            out, tel = gov.update(
                ego, SimpleNamespace(simulation_time=sim_t), CONTROL, route,
                map_xml=MAP_TOWN03)
            if tel.get('mode') == 'stop_sign':
                max_frames = max(max_frames,
                                 int(tel.get('stop_frames', 0)))
            if tel.get('latched'):
                latched = tel
                break
            step_dynamics(ego, out, dt, decel_gain=10.0)
            sim_t += dt
        self.assertIsNotNone(latched)
        self.assertEqual(latched.get('stop_frames'), STOP_SIGN_STOP_FRAMES)
        self.assertGreaterEqual(max_frames, STOP_SIGN_STOP_FRAMES)
        self.assertLessEqual(ego.x, 42.0)
        self.assertGreater(ego.x, 41.0)
        self.assertGreaterEqual(latched.get('d_target', 0.0), 0.15)
        self.assertLessEqual(latched.get('d_target', 9.0), 1.0)
        self.assertLess(ego.speed, 0.08)
        self.assertLess(abs(ego.x - 42.0), 4.0)
        # Release and continue past the sign.
        brake_after_latch = False
        for _ in range(200):
            out, tel = gov.update(
                ego, SimpleNamespace(simulation_time=sim_t), CONTROL, route,
                map_xml=MAP_TOWN03)
            if out is not None and out.get('brake', 0.0) > 0.0:
                brake_after_latch = True
            step_dynamics(ego, out, dt, decel_gain=10.0)
            sim_t += dt
            if ego.x > 50.0:
                break
        self.assertGreater(ego.x, 50.0)
        self.assertFalse(brake_after_latch)

    def test_creep_from_early_stop_reaches_latch(self):
        gov = S4TrafficGovernor()
        route = route_x(1.75)
        # Stopped 3 m short of the target: hold_control must creep forward.
        ego = SimpleNamespace(x=39.0, y=1.75, z=0.0, yaw=0.0, speed=0.0)
        out, tel = gov.update(
            ego, SimpleNamespace(simulation_time=0.0), CONTROL, route,
            map_xml=MAP_TOWN03)
        self.assertEqual(tel.get('mode'), 'stop_sign')
        self.assertTrue(tel.get('holding'))
        self.assertIsNotNone(out)
        self.assertGreaterEqual(out.get('throttle', 0.0), 0.18)
        self.assertLessEqual(out.get('throttle', 1.0), 0.25)
        self.assertEqual(out.get('brake', 0.0), 0.0)
        sim_t = 0.05
        dt = 0.05
        latched = None
        for _ in range(500):
            out, tel = gov.update(
                ego, SimpleNamespace(simulation_time=sim_t), CONTROL, route,
                map_xml=MAP_TOWN03)
            if tel.get('latched'):
                latched = tel
                break
            step_dynamics(ego, out, dt, decel_gain=10.0)
            sim_t += dt
        self.assertIsNotNone(latched)
        self.assertLessEqual(ego.x, 42.0)
        self.assertGreater(ego.x, 41.0)

    def test_stop_sign_completes_before_overlapping_signal(self):
        gov = S4TrafficGovernor()
        route = route_x(1.75)
        ego = SimpleNamespace(x=25.0, y=1.75, z=0.0, yaw=0.0, speed=3.0)
        sim_t = 0.0
        dt = 0.05
        saw_sign_latch = False
        saw_signal_hold = False
        for _ in range(500):
            out, tel = gov.update(
                ego, SimpleNamespace(simulation_time=sim_t), CONTROL, route,
                map_xml=MAP_OVERLAP)
            if tel.get('latched'):
                saw_sign_latch = True
            if (saw_sign_latch and tel.get('mode') == 'town03'
                    and tel.get('holding')):
                saw_signal_hold = True
                break
            step_dynamics(ego, out, dt)
            sim_t += dt
        self.assertTrue(saw_sign_latch)
        self.assertTrue(saw_signal_hold)
        self.assertLess(ego.x, 48.0)


class TestTown03Signals(unittest.TestCase):
    def test_phase_prediction_for_three_and_four_controller_groups(self):
        gov = S4TrafficGovernor()
        # 4-controller junction: T=60, slot 1 green 15..25, yellow 25..28.
        state, left, _ = gov.predict_state(1, 15.0, cycle_s=60.0,
                                           reset_s=0.0)
        self.assertEqual(state, 'Green')
        self.assertAlmostEqual(left, 13.0, places=3)
        state, left, _ = gov.predict_state(1, 27.0, cycle_s=60.0,
                                           reset_s=0.0)
        self.assertEqual(state, 'Yellow')
        self.assertAlmostEqual(left, 1.0, places=3)
        state, _, _ = gov.predict_state(1, 28.0, cycle_s=60.0, reset_s=0.0)
        self.assertEqual(state, 'Red')
        state, _, _ = gov.predict_state(1, 14.9, cycle_s=60.0, reset_s=0.0)
        self.assertEqual(state, 'Red')
        # 3-controller junction: T=45, slot 2 green 30..40, yellow 40..43.
        state, left, _ = gov.predict_state(2, 30.0, cycle_s=45.0,
                                           reset_s=0.0)
        self.assertEqual(state, 'Green')
        self.assertAlmostEqual(left, 13.0, places=3)
        state, left, _ = gov.predict_state(2, 41.0, cycle_s=45.0,
                                           reset_s=0.0)
        self.assertEqual(state, 'Yellow')
        self.assertAlmostEqual(left, 2.0, places=3)
        state, _, _ = gov.predict_state(2, 43.0, cycle_s=45.0, reset_s=0.0)
        self.assertEqual(state, 'Red')

        stop = gov._stops.get('100')
        self.assertIsNone(stop)
        gov2 = S4TrafficGovernor()
        gov2._ensure_map(MAP_TOWN03)
        gov2._update_route_stops(route_x(1.75))
        stop = gov2._stops['100']
        gov2._junction_phase['od:100'] = 0.0
        state, left, _ = gov2._predict_town03(stop, 5.0)
        self.assertEqual(state, 'Green')
        self.assertAlmostEqual(left, 8.0, places=3)

    def test_red_hold_micro_pulse_and_green_release(self):
        gov = S4TrafficGovernor()
        route = route_x(1.75)
        gov._ensure_map(MAP_TOWN03)
        gov._junction_phase['od:100'] = 0.0
        line_s = 110.0
        ego = SimpleNamespace(x=95.0, y=1.75, z=0.0, yaw=0.0, speed=2.0)
        sim_t = 30.0  # slot0 cycle60: red 13..60
        dt = 0.05
        pulse_done_seen = False
        pulse_phases = set()
        pulse_displacement = 0.0
        pulse_count_max = 0
        max_pulse_speed = 0.0
        crossed_after_green = None
        for _ in range(1500):
            out, tel = gov.update(
                ego, SimpleNamespace(simulation_time=sim_t), CONTROL, route,
                map_xml=MAP_TOWN03, front_spec=None, camera=None)
            phase = tel.get('pulse_phase')
            if phase:
                pulse_phases.add(phase)
            if tel.get('pulse_done'):
                pulse_done_seen = True
                pulse_displacement = max(
                    pulse_displacement,
                    float(tel.get('pulse_displacement', 0.0)))
            pulse_count_max = max(pulse_count_max,
                                  int(tel.get('pulse_count', 0)))
            if sim_t < 60.0:
                self.assertLess(ego.x, line_s - 3.0,
                                'must not cross stop line while red')
            step_dynamics(ego, out, dt,
                          throttle_acc=2.0 if (out is not None
                                               and out.get('throttle', 0) > 0)
                          else 1.5)
            if (phase in ('accel', 'brake')
                    or (tel.get('pulse_done') and sim_t < 62.0
                        and not crossed_after_green)):
                max_pulse_speed = max(max_pulse_speed, ego.speed)
            sim_t += dt
            if ego.x > line_s + 1.0:
                crossed_after_green = sim_t
                break
        self.assertIn('accel', pulse_phases)
        self.assertIn('brake', pulse_phases)
        self.assertTrue(pulse_done_seen)
        self.assertEqual(pulse_count_max, 1)
        self.assertLess(pulse_displacement, 0.5)
        self.assertGreaterEqual(max_pulse_speed, 0.15)
        self.assertIsNotNone(crossed_after_green)
        self.assertGreaterEqual(crossed_after_green, 60.0)

    def test_camera_none_releases_eventually_with_periodic_pulse(self):
        gov = S4TrafficGovernor()
        route = route_x(1.75)
        line_s = 110.0
        ego = SimpleNamespace(x=105.8, y=1.75, z=0.0, yaw=0.0, speed=0.0)
        sim_t = 0.0
        dt = 0.05
        max_stall = 0.0
        stall = 0.0
        pulse_count = 0
        pulse_disp = 0.0
        saw_still = False
        saw_stopped = False
        released = None
        crossed = None
        for _ in range(2600):
            out, tel = gov.update(
                ego, SimpleNamespace(simulation_time=sim_t), CONTROL, route,
                map_xml=MAP_TOWN03, front_spec=None, camera=None)
            if tel.get('still_s', 0.0) >= 1.0:
                saw_still = True
            if tel.get('stopped_frames', 0) >= 8:
                saw_stopped = True
            pulse_count = max(pulse_count, int(tel.get('pulse_count', 0)))
            if tel.get('pulse_done'):
                pulse_disp = max(pulse_disp,
                                 float(tel.get('pulse_displacement', 0.0)))
            if tel.get('blind_release') and released is None:
                released = sim_t
            step_dynamics(ego, out, dt, decel_gain=10.0)
            if ego.speed < 0.1:
                stall += dt
                max_stall = max(max_stall, stall)
            else:
                stall = 0.0
            sim_t += dt
            if released is None:
                self.assertLess(ego.x, line_s - 3.0)
            if ego.x > line_s + 1.0:
                crossed = sim_t
                break
        self.assertTrue(saw_still)
        self.assertTrue(saw_stopped)
        self.assertGreaterEqual(pulse_count, 1)
        self.assertLess(pulse_disp, 0.5)
        self.assertLess(max_stall, 38.0)
        self.assertIsNotNone(released, 'camera=None must not deadlock')
        self.assertIsNotNone(crossed)
        self.assertGreaterEqual(crossed, released)

    def test_red_phase_sweep_pulse_prevents_blocked(self):
        red_lamp = {
            'red': True, 'green': False, 'yellow': False,
            'red_count': 100, 'green_count': 0, 'yellow_count': 0,
            'color': 'Red', 'uv': (1.0, 1.0), 'depth': 5.0,
        }
        route = route_x(1.75)
        line_s = 110.0
        dummy_cam = np.zeros((1, 1, 3), dtype=np.uint8)
        with patch('ivfc_agent.s4_traffic.detect_signal_lamp',
                   return_value=red_lamp):
            for offset in range(0, 51, 5):
                gov = S4TrafficGovernor()
                gov._ensure_map(MAP_TOWN03)
                gov._junction_phase['od:100'] = 0.0
                ego = SimpleNamespace(x=105.8, y=1.75, z=0.0, yaw=0.0,
                                      speed=0.0)
                obs = SimpleNamespace(simulation_time=float(offset))
                # Debounce warm-up while stationary at the stop target.
                for _ in range(2):
                    gov.update(
                        ego, obs, CONTROL, route, map_xml=MAP_TOWN03,
                        front_spec=FRONT_SPEC, camera=dummy_cam)
                sim_t = float(offset)
                dt = 0.05
                max_stall = 0.0
                stall = 0.0
                pulse_count = 0
                for _ in range(1000):  # 50 s > 2 * PULSE_AFTER_S
                    out, tel = gov.update(
                        ego, SimpleNamespace(simulation_time=sim_t),
                        CONTROL, route, map_xml=MAP_TOWN03,
                        front_spec=FRONT_SPEC, camera=dummy_cam)
                    pulse_count = max(
                        pulse_count, int(tel.get('pulse_count', 0)))
                    self.assertLess(ego.x, line_s - 3.0)
                    step_dynamics(ego, out, dt, decel_gain=10.0)
                    if ego.speed < 0.1:
                        stall += dt
                        max_stall = max(max_stall, stall)
                    else:
                        stall = 0.0
                    sim_t += dt
                self.assertGreaterEqual(pulse_count, 1, offset)
                self.assertLess(max_stall, 38.0, offset)
                self.assertLess(ego.x, line_s - 3.0, offset)

    def test_camera_colour_max_area_and_debounce(self):
        # Red + green both above threshold: larger valid area wins.
        ego = SimpleNamespace(x=80.0, y=1.75, z=0.0, yaw=0.0, speed=0.0)
        img = np.zeros((900, 1600, 3), dtype=np.uint8)
        uv = project_world_point(FRONT_SPEC, ego, (112.0, -4.0, 3.8))
        self.assertIsNotNone(uv)
        u, v, _ = uv
        yy, xx = np.mgrid[0:900, 0:1600]
        img[(xx - u) ** 2 + (yy - v) ** 2 <= 12 ** 2] = (240, 70, 50)
        img[(xx - u - 20) ** 2 + (yy - v) ** 2 <= 6 ** 2] = (40, 200, 80)
        info = detect_signal_lamp(img, FRONT_SPEC, ego, (112.0, -4.0))
        self.assertTrue(info['red'])
        self.assertTrue(info['green'])
        self.assertEqual(info['color'], 'Red')
        img2 = np.zeros((900, 1600, 3), dtype=np.uint8)
        img2[(xx - u) ** 2 + (yy - v) ** 2 <= 12 ** 2] = (40, 200, 80)
        img2[(xx - u - 20) ** 2 + (yy - v) ** 2 <= 6 ** 2] = (240, 70, 50)
        info2 = detect_signal_lamp(img2, FRONT_SPEC, ego, (112.0, -4.0))
        self.assertEqual(info2['color'], 'Green')

        # Two-frame debounce in the governor.
        gov = S4TrafficGovernor()
        route = route_x(1.75)
        ego_g = SimpleNamespace(x=102.5, y=1.75, z=0.0, yaw=0.0, speed=0.0)
        sim_t = 50.0
        red_img = lamp_image((240, 70, 50), ego_g)
        green_img = lamp_image((40, 200, 80), ego_g)
        obs = SimpleNamespace(simulation_time=sim_t)
        out, tel = gov.update(
            ego_g, obs, CONTROL, route, map_xml=MAP_TOWN03,
            front_spec=FRONT_SPEC, camera=red_img)
        self.assertEqual(tel.get('cam_color_raw'), 'Red')
        self.assertIsNone(tel.get('cam_color'))
        out, tel = gov.update(
            ego_g, obs, CONTROL, route, map_xml=MAP_TOWN03,
            front_spec=FRONT_SPEC, camera=red_img)
        self.assertEqual(tel.get('cam_color'), 'Red')
        self.assertTrue(tel.get('holding'))
        # One green frame is not enough to flip the stable colour.
        out, tel = gov.update(
            ego_g, obs, CONTROL, route, map_xml=MAP_TOWN03,
            front_spec=FRONT_SPEC, camera=green_img)
        self.assertEqual(tel.get('cam_color_raw'), 'Green')
        self.assertEqual(tel.get('cam_color'), 'Red')
        self.assertTrue(tel.get('holding'))
        # Second consistent green frame flips and releases.
        out, tel = gov.update(
            ego_g, obs, CONTROL, route, map_xml=MAP_TOWN03,
            front_spec=FRONT_SPEC, camera=green_img)
        self.assertEqual(tel.get('cam_color'), 'Green')
        self.assertFalse(tel.get('holding'))

    def test_camera_colour_detection_and_fog_attenuation(self):
        ego = SimpleNamespace(x=80.0, y=1.75, z=0.0, yaw=0.0, speed=0.0)
        cases = {
            'Red': (240, 70, 50),
            'Green': (40, 200, 80),
            'Yellow': (240, 180, 40),
            'fog_red': (205, 95, 75),
            'fog_green': (95, 185, 105),
            'fog_yellow': (220, 175, 55),
        }
        expected = {'Red': 'Red', 'Green': 'Green', 'Yellow': 'Yellow',
                    'fog_red': 'Red', 'fog_green': 'Green',
                    'fog_yellow': 'Yellow'}
        for name, color in cases.items():
            info = detect_signal_lamp(
                lamp_image(color, ego), FRONT_SPEC, ego, (112.0, -4.0))
            self.assertEqual(info['color'], expected[name], (name, info))
            self.assertIsNotNone(info['uv'])
            self.assertIsNotNone(info['depth'])
        # Existing orange-red lamp colour must not be classified as yellow.
        info = detect_signal_lamp(
            lamp_image((245, 140, 90), ego), FRONT_SPEC, ego,
            (112.0, -4.0))
        self.assertEqual(info['color'], 'Red')
        # A long lamp height (e.g. 4.6 m) is found by the height scan.
        info = detect_signal_lamp(
            lamp_image((240, 70, 50), ego, z=4.6), FRONT_SPEC, ego,
            (112.0, -4.0))
        self.assertEqual(info['color'], 'Red')
        # Dark/saturated non-lamp or uniform fog image yields no colour.
        dark = np.zeros((900, 1600, 3), dtype=np.uint8)
        dark[:, :] = (110, 110, 110)
        info = detect_signal_lamp(dark, FRONT_SPEC, ego, (112.0, -4.0))
        self.assertIsNone(info['color'])
        self.assertFalse(info['red'])
        self.assertFalse(info['green'])
        self.assertFalse(info['yellow'])

    def test_camera_ignores_pale_dawn_sky_false_red(self):
        # foggy_dawn sky patch matches the old loose red mask; the lamp
        # mask must ignore it and only pick up a saturated lamp core.
        ego = SimpleNamespace(x=80.0, y=1.75, z=0.0, yaw=0.0, speed=0.0)
        sky = np.empty((900, 1600, 3), dtype=np.uint8)
        sky[:, :] = (218, 162, 138)
        info = detect_signal_lamp(sky, FRONT_SPEC, ego, (112.0, -4.0))
        self.assertIsNone(info['color'])
        self.assertFalse(info['red'])
        red = lamp_image((240, 70, 50), ego)
        red[sky[:, :, 0] == 218] = (218, 162, 138)
        # Draw a small saturated lamp core on top of the sky background.
        uv = project_world_point(FRONT_SPEC, ego, (112.0, -4.0, 3.8))
        u, v, _ = uv
        yy, xx = np.mgrid[0:900, 0:1600]
        red[(xx - u) ** 2 + (yy - v) ** 2 <= 8 ** 2] = (240, 70, 50)
        info2 = detect_signal_lamp(red, FRONT_SPEC, ego, (112.0, -4.0))
        self.assertEqual(info2['color'], 'Red')

    def test_camera_detects_overhead_mast_arm_lamps(self):
        # Town03 anchor is the roadside pole; real lamp heads sit 5-12 m
        # laterally along the arm at ~6.7 m height (seen in S4-0106 debug).
        ego = SimpleNamespace(x=80.0, y=1.75, z=0.0, yaw=0.0, speed=0.0)
        img = np.zeros((900, 1600, 3), dtype=np.uint8)
        yy, xx = np.mgrid[0:900, 0:1600]
        for ylamp in (-1.0, 2.0, 5.0):
            uv = project_world_point(FRONT_SPEC, ego, (112.0, ylamp, 6.7))
            self.assertIsNotNone(uv)
            u, v, _ = uv
            img[(xx - u) ** 2 + (yy - v) ** 2 <= 5 ** 2] = (240, 70, 50)
        info = detect_signal_lamp(img, FRONT_SPEC, ego, (112.0, -4.0))
        self.assertTrue(info['red'], info)
        self.assertEqual(info['color'], 'Red')
        self.assertIsNotNone(info['uv'])
        self.assertIsNotNone(info['depth'])
        # A green lamp on the same mast arm must win when red is off.
        img2 = np.zeros((900, 1600, 3), dtype=np.uint8)
        for ylamp in (-1.0, 2.0, 5.0):
            u, v, _ = project_world_point(
                FRONT_SPEC, ego, (112.0, ylamp, 6.3))
            img2[(xx - u) ** 2 + (yy - v) ** 2 <= 5 ** 2] = (40, 220, 80)
        info2 = detect_signal_lamp(img2, FRONT_SPEC, ego, (112.0, -4.0))
        self.assertTrue(info2['green'], info2)
        self.assertEqual(info2['color'], 'Green')

    def test_camera_rejects_oversized_yellow_facade_patch(self):
        # A large bright-yellow/orange facade must not be counted as a lamp
        # cluster (S4-0106 signal 2020 false-Yellow deadlock).
        ego = SimpleNamespace(x=80.0, y=1.75, z=0.0, yaw=0.0, speed=0.1)
        img = np.zeros((900, 1600, 3), dtype=np.uint8)
        img[:, :] = (235, 170, 65)
        info = detect_signal_lamp(img, FRONT_SPEC, ego, (112.0, -4.0))
        self.assertIsNone(info['color'])
        self.assertFalse(info['yellow'])
        self.assertFalse(info['red'])
        # Also check the debounce clears a stale colour after repeated None.
        gov = S4TrafficGovernor()
        route = route_x(1.75)
        ego_g = SimpleNamespace(x=102.5, y=1.75, z=0.0, yaw=0.0, speed=0.0)
        red_img = lamp_image((240, 70, 50), ego_g)
        blank = np.zeros((900, 1600, 3), dtype=np.uint8)
        obs = SimpleNamespace(simulation_time=50.0)
        for _ in range(2):
            gov.update(ego_g, obs, CONTROL, route, map_xml=MAP_TOWN03,
                       front_spec=FRONT_SPEC, camera=red_img)
        for _ in range(6):
            _, tel = gov.update(ego_g, obs, CONTROL, route,
                                map_xml=MAP_TOWN03, front_spec=FRONT_SPEC,
                                camera=blank)
        self.assertIsNone(tel.get('cam_color'))

    def test_camera_relative_height_on_elevated_road(self):
        # Signals on elevated Town03 roads have world z ~14.7 m; height must
        # be measured relative to local road/ego z (~8 m), not absolute z.
        ego = SimpleNamespace(x=80.0, y=1.75, z=8.0, yaw=0.0, speed=0.0)
        img = lamp_image((240, 70, 50), ego, z=14.7)
        info = detect_signal_lamp(img, FRONT_SPEC, ego, (112.0, -4.0))
        self.assertEqual(info['color'], 'Red')
        self.assertTrue(info['red'])

    def test_camera_static_yellow_times_out_to_unknown(self):
        yellow = {'red': False, 'green': False, 'yellow': True,
                  'red_count': 0, 'green_count': 0, 'yellow_count': 120,
                  'color': 'Yellow', 'uv': (1.0, 1.0), 'depth': 20.0}
        gov = S4TrafficGovernor()
        route = route_x(1.75)
        ego = SimpleNamespace(x=102.5, y=1.75, z=0.0, yaw=0.0, speed=0.0)
        dummy = np.zeros((1, 1, 3), dtype=np.uint8)
        sim_t = 50.0
        with patch('ivfc_agent.s4_traffic.detect_signal_lamp',
                   return_value=yellow):
            for _ in range(130):
                _, tel = gov.update(
                    ego, SimpleNamespace(simulation_time=sim_t),
                    CONTROL, route, map_xml=MAP_TOWN03,
                    front_spec=FRONT_SPEC, camera=dummy)
                sim_t += 0.05
        # Static background must not stay Yellow forever; late frames clear.
        self.assertEqual(tel.get('cam_color_raw'), 'Yellow')
        self.assertIsNone(tel.get('cam_color'))

    def test_camera_red_to_green_calibrates_junction_and_overrides(self):
        gov = S4TrafficGovernor()
        route = route_x(1.75)
        ego = SimpleNamespace(x=102.5, y=1.75, z=0.0, yaw=0.0, speed=0.0)
        sim_t = 100.0
        cal_at = None
        for i in range(12):
            color = (240, 70, 50) if i < 4 else (40, 200, 80)
            out, tel = gov.update(
                ego, SimpleNamespace(simulation_time=sim_t), CONTROL, route,
                map_xml=MAP_TOWN03, front_spec=FRONT_SPEC,
                camera=lamp_image(color, ego))
            if i == 0:
                self.assertTrue(tel.get('holding'))
                self.assertIsNotNone(out)
                self.assertTrue(out.get('brake', 0.0) > 0.0
                                or out.get('throttle', 0.0) > 0.0)
            if tel.get('calibrated') and cal_at is None:
                cal_at = sim_t
                expected = (sim_t - 15.0 * 0.0) % 60.0
                self.assertAlmostEqual(
                    gov._junction_phase['od:100'], expected, delta=0.05)
            sim_t += 0.05
        self.assertIsNotNone(cal_at, 'red->green must calibrate junction')
        self.assertAlmostEqual(gov._junction_phase['od:100'],
                               cal_at % 60.0, delta=0.1)

        # Calibrated Green at sim=5 predicts release; camera yellow/red
        # overrides the prediction and holds before the line (2-frame
        # colour debounce requires two consecutive frames).
        gov2 = S4TrafficGovernor()
        gov2._junction_phase['od:100'] = 0.0
        ego2 = SimpleNamespace(x=102.5, y=1.75, z=0.0, yaw=0.0, speed=0.0)
        obs = SimpleNamespace(simulation_time=5.0)
        out, tel = gov2.update(
            ego2, obs, CONTROL, route, map_xml=MAP_TOWN03,
            front_spec=FRONT_SPEC, camera=None)
        self.assertIsNone(out)
        self.assertFalse(tel.get('holding'))
        for _ in range(2):
            out, tel = gov2.update(
                ego2, obs, CONTROL, route, map_xml=MAP_TOWN03,
                front_spec=FRONT_SPEC,
                camera=lamp_image((240, 180, 40), ego2))
        self.assertIsNotNone(out)
        self.assertTrue(tel.get('holding'))
        self.assertEqual(tel.get('cam_color'), 'Yellow')
        for _ in range(2):
            out, tel = gov2.update(
                ego2, obs, CONTROL, route, map_xml=MAP_TOWN03,
                front_spec=FRONT_SPEC,
                camera=lamp_image((240, 70, 50), ego2))
        self.assertIsNotNone(out)
        self.assertTrue(tel.get('holding'))
        self.assertEqual(tel.get('cam_color'), 'Red')

    def test_camera_timed_out_color_stays_muted_until_green(self):
        yellow = {'red': False, 'green': False, 'yellow': True,
                  'red_count': 0, 'green_count': 0, 'yellow_count': 120,
                  'color': 'Yellow', 'uv': (1.0, 1.0), 'depth': 20.0}
        green = {'red': False, 'green': True, 'yellow': False,
                 'red_count': 0, 'green_count': 120, 'yellow_count': 0,
                 'color': 'Green', 'uv': (1.0, 1.0), 'depth': 20.0}
        gov = S4TrafficGovernor()
        route = route_x(1.75)
        ego = SimpleNamespace(x=102.5, y=1.75, z=0.0, yaw=0.0, speed=0.0)
        dummy = np.zeros((1, 1, 3), dtype=np.uint8)
        sim_t = 50.0
        with patch('ivfc_agent.s4_traffic.detect_signal_lamp',
                   return_value=yellow):
            for _ in range(130):
                _, tel = gov.update(
                    ego, SimpleNamespace(simulation_time=sim_t),
                    CONTROL, route, map_xml=MAP_TOWN03,
                    front_spec=FRONT_SPEC, camera=dummy)
                sim_t += 0.05
            self.assertIsNone(tel.get('cam_color'))
            for _ in range(5):
                _, tel = gov.update(
                    ego, SimpleNamespace(simulation_time=sim_t),
                    CONTROL, route, map_xml=MAP_TOWN03,
                    front_spec=FRONT_SPEC, camera=dummy)
                sim_t += 0.05
            self.assertIsNone(tel.get('cam_color'))
        with patch('ivfc_agent.s4_traffic.detect_signal_lamp',
                   return_value=green):
            for _ in range(2):
                _, tel = gov.update(
                    ego, SimpleNamespace(simulation_time=sim_t),
                    CONTROL, route, map_xml=MAP_TOWN03,
                    front_spec=FRONT_SPEC, camera=dummy)
                sim_t += 0.05
        self.assertEqual(tel.get('cam_color'), 'Green')

    def test_camera_intermittent_misses_still_time_out(self):
        yellow = {'red': False, 'green': False, 'yellow': True,
                  'red_count': 0, 'green_count': 0, 'yellow_count': 120,
                  'color': 'Yellow', 'uv': (1.0, 1.0), 'depth': 20.0}
        blank = {'red': False, 'green': False, 'yellow': False,
                 'red_count': 0, 'green_count': 0, 'yellow_count': 0,
                 'color': None, 'uv': None, 'depth': None}
        seq = []
        for i in range(190):
            seq.append(blank if (i % 30) < 5 else yellow)
        gov = S4TrafficGovernor()
        route = route_x(1.75)
        ego = SimpleNamespace(x=102.5, y=1.75, z=0.0, yaw=0.0, speed=0.0)
        dummy = np.zeros((1, 1, 3), dtype=np.uint8)
        sim_t = 50.0
        with patch('ivfc_agent.s4_traffic.detect_signal_lamp',
                   side_effect=seq):
            for _ in range(len(seq)):
                _, tel = gov.update(
                    ego, SimpleNamespace(simulation_time=sim_t),
                    CONTROL, route, map_xml=MAP_TOWN03,
                    front_spec=FRONT_SPEC, camera=dummy)
                sim_t += 0.05
        self.assertIsNone(tel.get('cam_color'))

    def test_hold_control_preserves_safety_brake_and_handbrake(self):
        gov = S4TrafficGovernor()
        out = gov._hold_control(
            {'throttle': 0.2, 'brake': 0.9, 'steer': 0.1,
             'reverse': False, 'hand_brake': False},
            speed=0.1, d_target=5.0, dt=0.05)
        self.assertGreaterEqual(out['brake'], 0.9)
        self.assertEqual(out['throttle'], 0.0)
        out2 = gov._hold_control(
            {'throttle': 0.2, 'brake': 0.0, 'steer': 0.0,
             'reverse': False, 'hand_brake': True},
            speed=0.0, d_target=5.0, dt=0.05)
        self.assertTrue(out2['hand_brake'])
        self.assertEqual(out2['throttle'], 0.0)
        out3 = gov._hold_control(
            {'throttle': 0.2, 'brake': 0.8, 'steer': 0.0,
             'reverse': False, 'hand_brake': False},
            speed=1.0, d_target=5.0, dt=0.05)
        self.assertGreaterEqual(out3['brake'], 0.8)
        self.assertEqual(out3['throttle'], 0.0)

    def test_low_speed_yellow_near_line_clears(self):
        yellow = {'red': False, 'green': False, 'yellow': True,
                  'red_count': 0, 'green_count': 0, 'yellow_count': 120,
                  'color': 'Yellow', 'uv': (1.0, 1.0), 'depth': 20.0}
        gov = S4TrafficGovernor()
        route = route_x(1.75)
        ego = SimpleNamespace(x=109.5, y=1.75, z=0.0, yaw=0.0, speed=0.3)
        dummy = np.zeros((1, 1, 3), dtype=np.uint8)
        with patch('ivfc_agent.s4_traffic.detect_signal_lamp',
                   return_value=yellow):
            for i in range(3):
                _, tel = gov.update(
                    ego, SimpleNamespace(simulation_time=50.0 + 0.05 * i),
                    CONTROL, route, map_xml=MAP_TOWN03,
                    front_spec=FRONT_SPEC, camera=dummy)
        self.assertEqual(tel.get('cam_color'), 'Yellow')
        self.assertFalse(tel.get('holding'))


if __name__ == '__main__':
    unittest.main()
