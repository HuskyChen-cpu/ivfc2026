# -*- coding: utf-8 -*-
"""Tests for comfort-oriented longitudinal and low-speed controller smoothing."""
import math

import numpy as np

from ivfc_agent.config import ControlSettings
from ivfc_agent.controller import TrajectoryController
from ivfc_agent.parking_assist import ParkingAssist, ParkingConfig
from ivfc_agent.s9_controller import S9ControllerConfig, S9ParkingController


def _route():
    return np.array([[i * 0.5, 0.0] for i in range(80)], np.float32)


def _traj(speed=6.0):
    return np.array([[speed * 0.5 * (i + 1), 0.0] for i in range(6)],
                    np.float32)


def test_comfort_controller_limits_launch_scale_and_jerk():
    c = TrajectoryController(ControlSettings())
    route, traj = _route(), _traj(6.0)
    v = 0.0
    a_meas = 0.0
    dt = 0.05
    prev_cmd = 0.0
    peak = 0.0
    for _ in range(120):
        ctrl = c.control(route, traj, v, dt, accel=a_meas)
        # Throttle never exceeds the old controller ceiling.
        assert ctrl['throttle'] <= 0.75 + 1e-6
        # Internal acceleration command is jerk-limited.
        assert abs(c._comfort_a_cmd - prev_cmd) <= 2.5 * dt + 1e-6
        prev_cmd = c._comfort_a_cmd
        peak = max(peak, c._comfort_a_cmd)
        # Simple steady-state throttle->accel fit from CARLA logs.
        a_meas = (-4.7888 + 9.7017 * ctrl['throttle']
                  + 0.513 * v - 0.0705 * v * v)
        v = max(0.0, v + a_meas * dt)
    assert peak <= 1.8 + 1e-6
    assert v <= 4.9


def test_comfort_controller_stop_is_progressive():
    c = TrajectoryController(ControlSettings())
    route = _route()
    stop = np.zeros((6, 2), np.float32)
    first = c.control(route, stop, 4.0, 0.05, accel=0.0)
    assert first['throttle'] == 0.0
    assert 0.0 < first['brake'] < 0.1
    prev_cmd = c._comfort_a_cmd
    for _ in range(20):
        ctrl = c.control(route, stop, 4.0, 0.05, accel=0.0)
        assert ctrl['brake'] < 0.5
        assert abs(c._comfort_a_cmd - prev_cmd) <= 2.5 * 0.05 + 1e-6
        prev_cmd = c._comfort_a_cmd


def test_comfort_controller_caps_cruise_speed():
    c = TrajectoryController(ControlSettings())
    route, traj = _route(), _traj(6.0)
    first = c.control(route, traj, 5.4, 0.05, accel=0.0)
    assert first['throttle'] == 0.0
    for _ in range(20):
        ctrl = c.control(route, traj, 5.4, 0.05, accel=0.0)
    # Above the 4.8 m/s comfort cap the controller must request braking.
    assert ctrl['throttle'] == 0.0
    assert ctrl['brake'] > 0.0
    assert c._comfort_a_cmd < 0.0


def test_legacy_controller_still_available_when_disabled():
    c = TrajectoryController(ControlSettings(comfort_enabled=False))
    stop = np.zeros((6, 2), np.float32)
    ctrl = c.control(_route(), stop, 3.0, 0.05)
    assert ctrl['brake'] >= 0.99


def test_parking_assist_route_approach_brake_is_smoothed():
    assist = ParkingAssist(ParkingConfig(enabled=True))
    base = {'throttle': 0.7, 'brake': 0.0, 'steer': 0.2,
            'reverse': False, 'hand_brake': False}
    out = assist.apply(base, {'type': 'park_at_destination',
                              'destination': {'x': 20.0, 'y': 0.0, 'z': 0.0}},
                       (0.0, 0.0, 0.0), 0.0, 5.0,
                       route_follow=True, route_steer=0.2, dt=0.05)
    assert out['throttle'] == 0.0
    assert 0.0 < out['brake'] < 0.15
    # Repeated steps converge to a bounded comfortable brake command.
    for _ in range(20):
        out = assist.apply(base, {'type': 'park_at_destination',
                                  'destination': {'x': 20.0, 'y': 0.0,
                                                  'z': 0.0}},
                           (0.0, 0.0, 0.0), 0.0, 5.0,
                           route_follow=True, route_steer=0.2, dt=0.05)
    assert 0.05 < out['brake'] <= 0.45


def test_s9_speed_control_brake_ramps_instead_of_bang_bang():
    ctrl = S9ParkingController(S9ControllerConfig(enabled=True))
    ctrl._ctl_dt = 0.05
    ctrl._speed_mode = 'coast'
    base = {'steer': 0.0, 'reverse': False, 'hand_brake': False}
    out = ctrl._speed_control(base, 1.60, 1.30, steer=0.0)
    assert out['throttle'] == 0.0
    assert 0.0 < out['brake'] < 0.08
    for _ in range(20):
        out = ctrl._speed_control(base, 1.60, 1.30, steer=0.0)
    assert 0.10 <= out['brake'] <= 0.35


def test_s9_follower_smooths_follow_actuators():
    from ivfc_agent.parallel_park import PathPoint
    from ivfc_agent.s9_controller import FollowerConfig, PathFollower
    path = [PathPoint(0.5 * i, 0.0, 0.0, 1, 0.0) for i in range(60)]
    fol = PathFollower(path, FollowerConfig(max_speed=0.5))
    # First drive command must be ramped rather than jumping to full throttle.
    out, _ = fol.update(0.0, 0.0, 0.0, 0.0, 0.05)
    assert 0.0 < out['throttle'] < 0.12
    assert out['brake'] == 0.0
