"""Offline kinematic mission test for the S9 shoulder-parking controller."""

import math
from types import SimpleNamespace

import numpy as np

from ivfc_agent.parallel_park import Box2D, VehicleSpec, path_collides, vehicle_corners
from ivfc_agent.perception_monitor import (
    PerceptionFreezeConfig, PerceptionFreezeMonitor)
from ivfc_agent.s9_controller import S9ControllerConfig, S9ParkingController


def _box_surface_points(cx, cy, length, width, z_vals):
    hx, hy = length / 2.0, width / 2.0
    pts = []
    n_len = max(3, int(length / 0.15))
    n_wid = max(2, int(width / 0.15))
    for z in z_vals:
        for t in np.linspace(-hx, hx, n_len):
            pts.append((cx + t, cy - hy, z))
            pts.append((cx + t, cy + hy, z))
        for t in np.linspace(-hy, hy, n_wid):
            pts.append((cx - hx, cy + t, z))
            pts.append((cx + hx, cy + t, z))
    return pts


def test_s9_shoulder_parallel_parking_mission_sim():
    route = np.column_stack((np.arange(0, 140.0, 1.0), np.zeros(140)))
    parked = [18.175, 24.69, 31.202, 44.287, 50.841, 57.395,
              70.496, 83.6, 96.7, 109.8]
    shoulder_y = 2.967
    car_pts = []
    for cx in parked:
        car_pts.extend(_box_surface_points(
            cx, shoulder_y, 3.84, 1.76, (-1.2, -0.6, 0.0, 0.2)))
    car_pts = np.asarray(car_pts)
    gx = np.arange(0.0, 120.0, 0.5)
    ground = np.array([(x, y, -1.7) for x in gx
                       for y in (-2, 0, 1, 2, 3.5, 4.5)])

    def make_lidar(ego):
        wx = np.concatenate([car_pts[:, 0], ground[:, 0]])
        wy = np.concatenate([car_pts[:, 1], ground[:, 1]])
        wz = np.concatenate([car_pts[:, 2], ground[:, 2]])
        c, s = math.cos(ego.yaw), math.sin(ego.yaw)
        ox = ego.x + 1.3936 * c
        oy = ego.y + 1.3936 * s
        dx, dy = wx - ox, wy - oy
        lx = c * dx + s * dy
        ly = -s * dx + c * dy
        mask = (np.abs(lx) < 45) & (np.abs(ly) < 8)
        return np.column_stack(
            (lx[mask], ly[mask], wz[mask], np.zeros(int(mask.sum()))))

    bay_s = 37.745
    dt = 0.05
    tsim = 0.0
    s, lateral, yaw, speed = 0.0, 0.0, 0.0, 4.0
    frame = 0
    trigger_s = 20.745
    triggered_at = None
    collision_steps = 0
    hold_pose = None
    monitor = PerceptionFreezeMonitor(PerceptionFreezeConfig())
    ctrl_obj = S9ParkingController(S9ControllerConfig(enabled=True))
    spec = VehicleSpec()
    boxes = [Box2D(x, shoulder_y, 0, 1.92, 0.88) for x in parked]
    for _step in range(3000):
        ego = SimpleNamespace(x=s, y=lateral, yaw=yaw,
                              speed=speed, route_s=s)
        if triggered_at is None and s >= trigger_s:
            triggered_at = tsim
        now = tsim
        abnormal = False
        fid = frame
        ts = now
        if triggered_at is not None:
            elapsed = now - triggered_at
            if elapsed < 0.2 or 0.6 <= elapsed < 12.0:
                abnormal = True
                fid = int(round(triggered_at * 20))
                ts = triggered_at
        samples = {
            cid: SimpleNamespace(
                sensor_id=cid, kind='camera', valid=True,
                frame_id=fid, timestamp=ts)
            for cid in ('front', 'rear', 'front_left', 'front_right',
                        'rear_left', 'rear_right')}
        obs = SimpleNamespace(simulation_time=now, frame_id=frame,
                              sensor_samples=samples)
        mon = monitor.update(obs)
        base = {'throttle': 0.45, 'brake': 0.0, 'steer': 0.0,
                'reverse': False, 'hand_brake': False}
        ctrl, tel = ctrl_obj.update(
            now=now, dt=dt, ego=ego, lidar_ego=make_lidar(ego),
            route_world=route, task_id='S9-0006-navigation',
            monitor_phase=mon['phase'],
            monitor_confirmed=bool(mon['confirmed']),
            monitor_recovered=bool(mon['recovered']),
            base_control=base)
        # Balanced-coast S9 followers must not emit partial-brake pulses
        # while following; braking is reserved for final_stop/segment_end.
        st_now = str(tel.get('state', '')) if isinstance(tel, dict) else ''
        fst = tel.get('follower') if isinstance(tel, dict) else None
        if (ctrl is not None and st_now in ('parking', 'exiting')
                and isinstance(fst, dict) and fst.get('edge') == 'follow'):
            assert float(ctrl.get('brake', 0.0)) == 0.0
            assert float(ctrl.get('throttle', 0.0)) <= 0.42 + 1e-6
        if ctrl_obj.state == 'holding' and hold_pose is None:
            hold_pose = (s, lateral, yaw)
        if ctrl_obj.state == 'holding':
            # Every body corner must remain inside the S9 authorized bay.
            corners = vehicle_corners(s, lateral, yaw, spec)
            hold_inside = all(
                (bay_s - 4.5) <= px <= (bay_s + 4.5)
                and (shoulder_y - 1.2125) <= py <= (shoulder_y + 1.2125)
                for px, py in corners)
            if not hold_inside:
                globals()['HOLD_VIOLATIONS'] = (
                    globals().get('HOLD_VIOLATIONS', 0) + 1)
        if ctrl is None:
            ctrl = {
                'throttle': 0.45 if speed < 4 else 0.0,
                'brake': 0.0 if speed < 4.2 else 0.3,
                'steer': -2.0 * lateral - 2.0 * yaw,
                'reverse': False, 'hand_brake': False}
        steer = max(-1.0, min(1.0, float(ctrl.get('steer', 0.0))))
        gear = -1 if ctrl.get('reverse') else 1
        thr = float(ctrl.get('throttle', 0.0))
        brk = float(ctrl.get('brake', 0.0))
        acc = thr * 1.5 - brk * 2.5
        vmag = max(0.0, abs(speed) + acc * dt)
        if brk > 0.5 and vmag < 0.03:
            vmag = 0.0
        speed = gear * vmag
        wheel = steer * 0.97
        yaw_mid = yaw + 0.5 * speed / 2.85 * math.tan(wheel) * dt
        s += speed * math.cos(yaw_mid) * dt
        lateral += speed * math.sin(yaw_mid) * dt
        yaw += speed / 2.85 * math.tan(wheel) * dt
        if path_collides(s, lateral, yaw, spec, boxes, 0.0):
            collision_steps += 1
        # S9 sidewalk / outside-route-lane corridor: every corner must stay
        # inside the driving+shoulder strip (absolute y in [-1.75, 4.2]);
        # the outer edge is 1.233m beyond the bay row centre.
        cs = vehicle_corners(s, lateral, yaw, spec)
        rel_y = [p[1] - shoulder_y for p in cs]
        max_lat = max(globals().get('MAX_LAT', -9.0), max(rel_y))
        globals()['MAX_LAT'] = max_lat
        center_y = lateral + 1.3936 * math.sin(yaw)
        if abs(center_y) > 2.25 and (
                min(p[1] for p in cs) < -1.75 - 0.02
                or max(p[1] for p in cs) > 4.2 + 0.02):
            globals()['CORRIDOR_VIOLATIONS'] = (
                globals().get('CORRIDOR_VIOLATIONS', 0) + 1)
        if ctrl_obj.state == 'holding' and hold_pose is None:
            hold_pose = (s, lateral, yaw)
        if ctrl_obj.state == 'holding':
            # Every body corner must remain inside the S9 authorized bay.
            corners = vehicle_corners(s, lateral, yaw, spec)
            hold_inside = all(
                (bay_s - 4.5) <= px <= (bay_s + 4.5)
                and (shoulder_y - 1.2125) <= py <= (shoulder_y + 1.2125)
                for px, py in corners)
            if not hold_inside:
                globals()['HOLD_VIOLATIONS'] = (
                    globals().get('HOLD_VIOLATIONS', 0) + 1)
        frame += 1
        tsim += dt
        if ctrl_obj.state == 'done':
            break
    assert ctrl_obj.state == 'done'
    assert collision_steps == 0
    assert globals().get('CORRIDOR_VIOLATIONS', 0) == 0
    assert globals().get('HOLD_VIOLATIONS', 0) == 0
    assert globals().get('MAX_LAT', 99.0) <= 1.20
    for state in ('approach', 'parking', 'aligning', 'holding',
                  'exiting', 'resume_lane'):
        assert state in ctrl_obj.state_history, state
    assert hold_pose is not None
    hs, hy, hyaw = hold_pose
    bay_l = shoulder_y
    actor_x = (hs - bay_s) + 1.3936 * math.cos(hyaw)
    actor_y = (hy - bay_l) + 1.3936 * math.sin(hyaw)
    assert abs(actor_x) <= 2.0
    assert abs(actor_y - (-0.04)) <= 0.09
    assert abs(math.degrees(hyaw)) <= 4.0
    assert speed > 0.8
    assert s > bay_s + 7.5
    assert abs(lateral) < 0.7


def test_s9_response_offset_profile():
    ctrl = S9ParkingController(S9ControllerConfig(response_offset_m=1.20))
    ctrl.bay = SimpleNamespace(l_center=3.2, gap_length=9.0)
    ctrl.approach_dist0 = 17.0
    xs = [-9.5, -7.0, -2.5, 0.0, 0.5, 1.0]
    vals = {x: ctrl._response_offset(8.0 - x) for x in xs}
    assert vals[-9.5] == 0.0
    assert vals[-7.0] > 0.3
    assert abs(vals[-2.5] - 1.20) < 1e-6
    assert vals[0.0] < 0.8
    assert vals[0.5] == 0.0
    ctrl.bay = SimpleNamespace(l_center=-3.2, gap_length=9.0)
    assert abs(ctrl._response_offset(8.0 - (-2.5)) + 1.20) < 1e-6
