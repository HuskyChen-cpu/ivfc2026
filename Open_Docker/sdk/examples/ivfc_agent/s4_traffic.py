"""S4 traffic-light governor for the Town01 closure-detour task.

The S4 batch scenario restores ordinary CARLA traffic-light cycles.  Town01
lights are grouped into 12 synchronized 45 s cycles (10 s green, 3 s yellow,
32 s red per approach) with three phase slots per junction (green starts at
0/15/30 s after the scenario's light reset).  This module stops the ego before
signalised stop lines on its nominal/bypass routes, calibrates the cycle phase
from a red->green transition observed in the front camera at the first light,
and then predicts all remaining light states deterministically.
"""

from __future__ import annotations

import math
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from typing import Any

import numpy as np

from .opendrive import OpenDriveGraph

CYCLE_S = 45.0
GREEN_S = 10.0
YELLOW_S = 3.0
RED_S = CYCLE_S - GREEN_S - YELLOW_S  # 32 s

# Town01 signal stop lines that bound our S4-0002 lane direction.
# Coordinates are the actual CARLA map waypoints at the junction entry used
# by RunningRedLightTest.get_traffic_light_waypoints (probe against
# competition-environment:public-v1, Town01_Opt).  The earlier values came
# from the traffic-light actor/trigger position ~7-10m before these
# waypoints, which let the car cross late in yellow/red even though our
# predicted phase was still yellow.
# key: CARLA traffic light opendrive_id; value: (stop_x, stop_y, phase_slot)
TOWN01_STOPS: dict[str, tuple[float, float, int]] = {
    '362': (348.39, -2.00, 2),  # road0 lane -1 (initial/reverse/replan)
    '383': (334.87, 46.00, 0),  # road16 lane -1 (northbound)
    '395': (167.58, 55.49, 0),  # road10 lane 1 (westbound)
    '363': (158.07, 11.45, 1),  # road25 lane 1 (southbound)
    '369': (102.93, -2.05, 2),  # road2 lane -1 (westbound)
}

SIGNAL_LAMP_Z = 3.16  # world height of the top lamp fitted from S4 debug frames
STOP_BACK_M = 4.0     # forward: hold centre 4 m before stop line
REVERSE_BACK_M = 4.5  # reverse: hold centre so tail stays behind the line


def _wrap_positive(x: float, period: float = CYCLE_S) -> float:
    return x % period


@dataclass
class StopLine:
    od: str
    stop_x: float
    stop_y: float
    slot: int | None
    signal_x: float = 0.0
    signal_y: float = 0.0
    route_s: float | None = None
    route_dist: float = 1e9
    reverse_s: float | None = None
    reverse_dist: float = 1e9


def project_polyline(route: Any, x: float, y: float) -> tuple[float, float]:
    """Return (arc-length s, lateral distance) of point on route polyline."""
    if route is None:
        return 0.0, 1e9
    world = np.asarray(getattr(route, 'world', np.zeros((0, 2))), dtype=np.float64)
    arc = np.asarray(getattr(route, 'arc', np.zeros((0,))), dtype=np.float64)
    if world.ndim != 2 or world.shape[0] < 2:
        return 0.0, 1e9
    p = np.array([float(x), float(y)], dtype=np.float64)
    a = world[:-1]
    b = world[1:]
    ab = b - a
    denom = np.sum(ab * ab, axis=1)
    denom = np.where(denom < 1e-12, 1e-12, denom)
    t = np.clip(np.sum((p - a) * ab, axis=1) / denom, 0.0, 1.0)
    proj = a + ab * t[:, None]
    d2 = np.sum((proj - p) ** 2, axis=1)
    i = int(np.argmin(d2))
    s = float(arc[i] + t[i] * (arc[i + 1] - arc[i]))
    return s, float(math.sqrt(float(d2[i])))


def _ref_pose(road: dict, s: float) -> tuple[float, float, float]:
    geoms = road['geoms']
    g = geoms[0]
    for cand in geoms:
        if cand.s <= s + 1e-6:
            g = cand
        else:
            break
    ds = max(0.0, min(g.length, s - g.s))
    if abs(g.k) < 1e-9 or g.kind != 'arc':
        return (g.x + ds * math.cos(g.hdg),
                g.y + ds * math.sin(g.hdg), g.hdg)
    k = g.k
    return (g.x + (math.sin(g.hdg + k * ds) - math.sin(g.hdg)) / k,
            g.y - (math.cos(g.hdg + k * ds) - math.cos(g.hdg)) / k,
            g.hdg + k * ds)


def parse_signal_positions(map_xml: str) -> dict[str, tuple[float, float]]:
    """Compute CARLA-world positions of all OpenDRIVE signals by id."""
    out: dict[str, tuple[float, float]] = {}
    if not map_xml:
        return out
    try:
        root = ET.fromstring(map_xml)
    except Exception:
        return out
    try:
        graph = OpenDriveGraph.parse(map_xml)
    except Exception:
        return out
    for road_el in root.findall('road'):
        rid = str(road_el.get('id'))
        road = graph.roads.get(rid)
        if road is None:
            continue
        for sig in road_el.findall('.//signal'):
            sid = str(sig.get('id') or '')
            if not sid:
                continue
            try:
                s = float(sig.get('s', 0.0))
                t = float(sig.get('t', 0.0))
            except (TypeError, ValueError):
                continue
            xr, yr, h = _ref_pose(road, s)
            nx, ny = -math.sin(h), math.cos(h)
            x2 = xr + t * nx
            y2 = yr + t * ny
            out[sid] = (float(x2), float(-y2))
    return out


def _rot_z(a: float) -> np.ndarray:
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]])


def _rot_y(a: float) -> np.ndarray:
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0.0, s], [0.0, 1.0, 0.0], [-s, 0.0, c]])


def _rot_x(a: float) -> np.ndarray:
    c, s = math.cos(a), math.sin(a)
    return np.array([[1.0, 0.0, 0.0], [0.0, c, -s], [0.0, s, c]])


def project_world_point(front_spec: dict, ego: Any, point: tuple[float, float, float]
                        ) -> tuple[float, float, float] | None:
    """Project a world point into the front camera; return (u, v, depth)."""
    if not isinstance(front_spec, dict):
        return None
    K = front_spec.get('intrinsic')
    if not (isinstance(K, list) and len(K) >= 3):
        return None
    try:
        fx = float(K[0][0]); fy = float(K[1][1])
        cx = float(K[0][2]); cy = float(K[1][2])
    except Exception:
        return None
    ex = float(getattr(ego, 'x', 0.0))
    ey = float(getattr(ego, 'y', 0.0))
    ez = float(getattr(ego, 'z', 0.0) or 0.0)
    yaw = float(getattr(ego, 'yaw', 0.0))
    off = np.array([
        float(front_spec.get('x', 0.0)),
        float(front_spec.get('y', 0.0)),
        float(front_spec.get('z', 1.5)),
    ], dtype=np.float64)
    C = np.array([ex, ey, ez], dtype=np.float64) + _rot_z(yaw) @ off
    V = np.asarray(point, dtype=np.float64) - C
    yawc = yaw + math.radians(float(front_spec.get('yaw', 0.0)))
    R = (_rot_z(yawc)
         @ _rot_y(math.radians(float(front_spec.get('pitch', 0.0))))
         @ _rot_x(math.radians(float(front_spec.get('roll', 0.0)))))
    pc = R.T @ V
    if pc[0] <= 0.3:
        return None
    u = cx + fx * pc[1] / pc[0]
    v = cy - fy * pc[2] / pc[0]
    return float(u), float(v), float(pc[0])


def detect_red_lamp(image: Any, front_spec: dict, ego: Any,
                    signal_xy: tuple[float, float],
                    lamp_z: float = SIGNAL_LAMP_Z) -> dict[str, Any]:
    """Detect a lit red traffic-light lamp near the projected signal head."""
    out = {'red': False, 'count': 0, 'uv': None, 'depth': None}
    if image is None or not isinstance(front_spec, dict):
        return out
    uv = project_world_point(front_spec, ego,
                             (float(signal_xy[0]), float(signal_xy[1]), float(lamp_z)))
    if uv is None:
        return out
    u, v, depth = uv
    out['uv'] = (round(u, 1), round(v, 1))
    out['depth'] = round(depth, 2)
    try:
        arr = np.asarray(image)
        if arr.ndim != 3 or arr.shape[2] < 3:
            return out
        h, w = arr.shape[:2]
        K = front_spec.get('intrinsic')
        fx = float(K[0][0])
        rad = max(14, int(0.85 * fx / max(depth, 1.0)))
        x0 = max(0, int(u) - rad)
        x1 = min(w, int(u) + rad + 1)
        y0 = max(0, int(v) - rad)
        y1 = min(h, int(v) + rad + 1)
        if x1 <= x0 or y1 <= y0:
            return out
        sub = arr[y0:y1, x0:x1, :3]
        if sub.dtype != np.uint8:
            sub = sub.astype(np.uint8, copy=False)
        R = sub[:, :, 0].astype(np.int16)
        G = sub[:, :, 1].astype(np.int16)
        B = sub[:, :, 2].astype(np.int16)
        mask = (R > 170) & ((R - G) > 45) & ((G - B) > 5) & (G > 55)
        count = int(mask.sum())
        out['count'] = count
        out['red'] = count >= 18
    except Exception:
        return out
    return out


class S4TrafficGovernor:
    """Hold at red/yellow signalised stop lines; calibrate cycle from camera."""

    def __init__(self) -> None:
        self.reset()

    def reset(self) -> None:
        self._signals: dict[str, tuple[float, float]] | None = None
        self._route_key: int | None = None
        self._stops: dict[str, StopLine] = {}
        self.phase_reset_s: float | None = None
        self._calib_first_done = False
        self._approach_od: str | None = None
        self._red_seen = False
        self._no_red_streak = 0
        self._stopped_frames = 0
        self.hold_od: str | None = None
        self.hold_frames = 0
        self._brake_cmd = 0.0
        self._last_sim_t: float | None = None
        # Latched yellow/red decisions per approach: once a vehicle can clear
        # on yellow, do not switch to a late hold that stops inside the
        # intersection; once committed to stop, hold until green.
        self._pass_od: str | None = None
        self._stop_commit_od: str | None = None
        self.last_telemetry: dict[str, Any] = {'active': False}

    def _ensure_map(self, map_xml: str) -> None:
        if self._signals is not None:
            return
        self._signals = parse_signal_positions(map_xml or '')
        self._stops = {}
        for od, (sx, sy, slot) in TOWN01_STOPS.items():
            pos = self._signals.get(od, (sx, sy))
            self._stops[od] = StopLine(
                od=od, stop_x=sx, stop_y=sy, slot=slot,
                signal_x=float(pos[0]), signal_y=float(pos[1]))

    def _update_route_stops(self, route: Any) -> None:
        key = id(route)
        if key == self._route_key:
            return
        self._route_key = key
        self._pass_od = None
        self._stop_commit_od = None
        for stop in self._stops.values():
            s, dist = project_polyline(route, stop.stop_x, stop.stop_y)
            stop.route_s = s if dist <= 2.8 else None
            stop.route_dist = dist

    def predict_state(self, slot: int | None, sim_time: float) -> tuple[str | None, float, float]:
        """Return (state, seconds_left_before_red, rel_phase)."""
        if slot is None or self.phase_reset_s is None:
            return None, 0.0, 0.0
        rel = _wrap_positive(float(sim_time) - float(self.phase_reset_s))
        base = 15.0 * float(slot)
        if base <= rel < base + GREEN_S:
            return 'Green', (base + GREEN_S + YELLOW_S) - rel, rel
        if base + GREEN_S <= rel < base + GREEN_S + YELLOW_S:
            return 'Yellow', (base + GREEN_S + YELLOW_S) - rel, rel
        return 'Red', 0.0, rel

    def _selected_stop(self, ego_s: float, reverse: bool) -> tuple[StopLine | None, float, bool]:
        """Return (stop, signed target distance, line is still ahead)."""
        best: tuple[StopLine | None, float, bool] = (None, 1e9, False)
        for stop in self._stops.values():
            if stop.route_s is None:
                continue
            s = float(stop.route_s)
            if reverse:
                d_line = ego_s - s  # >0 while centre is west (behind line in rev)
                # consider until tail has crossed: center still > s_stop - 4
                if d_line < -1.0 or d_line > 26.0:
                    continue
                target = s + REVERSE_BACK_M
                d_target = ego_s - target
            else:
                d_line = s - ego_s  # >0 while line ahead
                if d_line < -2.0 or d_line > 26.0:
                    continue
                target = s - STOP_BACK_M
                d_target = target - ego_s
            if abs(d_target) < abs(best[1]):
                best = (stop, d_target, d_line > 0.0)
        return best

    def _hold_control(self, control: dict | None, speed: float = 0.0,
                      d_target: float = 0.0, dt: float = 0.05) -> dict:
        base = control if isinstance(control, dict) else {}
        dt_eff = max(1e-3, min(0.2, float(dt)
                              if math.isfinite(float(dt)) else 0.05))
        v = abs(float(speed))
        dist = max(0.05, float(d_target))
        if v <= 0.06:
            target = 0.50
        elif dist <= 0.12:
            target = 0.48
        else:
            # Arrive at the target smoothly with decel ~ v^2/(2*dist).
            decel = v * v / (2.0 * dist)
            target = max(0.12, min(0.48, decel / 7.0 + 0.06))
        step = 1.6 * dt_eff
        self._brake_cmd += max(-step, min(step, target - self._brake_cmd))
        brake = max(0.0, min(1.0, self._brake_cmd))
        # At standstill always provide enough brake to hold the stop line.
        if v <= 0.06:
            brake = max(brake, min(0.50, self._brake_cmd + 0.02))
        return {
            'throttle': 0.0,
            'brake': float(brake),
            'steer': float(base.get('steer', 0.0) or 0.0),
            'reverse': bool(base.get('reverse', False)),
            'hand_brake': False,
        }

    def update(self, ego: Any, obs: Any, control: dict | None, route: Any, *,
               map_xml: str = '', front_spec: dict | None = None,
               camera: Any = None, reverse: bool = False) -> tuple[dict | None, dict]:
        self._ensure_map(map_xml)
        if not self._stops or route is None:
            self._brake_cmd = 0.0
            self.hold_od = None
            self.hold_frames = 0
            self._pass_od = None
            self._stop_commit_od = None
            return None, {'active': False}
        self._update_route_stops(route)
        try:
            sim_time = float(getattr(obs, 'simulation_time', 0.0) or 0.0)
        except (TypeError, ValueError):
            sim_time = 0.0
        dt_ctl = 0.05
        if self._last_sim_t is not None:
            cand = sim_time - self._last_sim_t
            if 0.0 < cand <= 0.5:
                dt_ctl = cand
        self._last_sim_t = sim_time
        ego_s, ego_dist = project_polyline(route, float(ego.x), float(ego.y))
        stop, d_target, line_ahead = self._selected_stop(ego_s, reverse)
        if stop is None:
            self._brake_cmd = max(0.0, self._brake_cmd - 0.2)
            self.hold_od = None
            self.hold_frames = 0
            self._pass_od = None
            self._stop_commit_od = None
            self.last_telemetry = {
                'active': True, 'calibrated': self.phase_reset_s is not None,
                'phase_reset_s': (round(self.phase_reset_s, 3)
                                  if self.phase_reset_s is not None else None),
                'sim_time': round(sim_time, 2),
                'ego_s': round(ego_s, 2), 'stop': None,
            }
            return None, dict(self.last_telemetry)

        speed = abs(float(getattr(ego, 'speed', 0.0) or 0.0))
        s_line = float(stop.route_s)
        if reverse:
            # route_s grows in the forward direction; while west of the line
            # (ego_s > s_line) the ego approaches it in reverse.
            dist_line = max(0.0, ego_s - s_line)
            target_s = s_line + REVERSE_BACK_M
            # Tail-far point crosses the stop line when centre is 3.1 m west.
            clear_dist = max(0.0, dist_line - 3.1)
        else:
            dist_line = max(0.0, s_line - ego_s)
            target_s = s_line - STOP_BACK_M
            # Tail-close/far segment starts crossing when centre is 1.8 m past.
            clear_dist = max(0.0, dist_line + 1.8)
        # Continuous kinematic estimate under a conservative launch
        # acceleration (1.3 m/s^2) avoids braking chatter around low speeds.
        acc = 1.3
        t_need = ((-speed + math.sqrt(speed * speed + 2.0 * acc * clear_dist))
                  / acc + 0.7) if clear_dist > 0.0 else 0.0

        # Run camera red-lamp check when close enough to be reliable.
        red_info = {'red': False, 'count': 0, 'uv': None}
        close_enough = (abs(d_target) < 16.0 and speed < 3.5) or (
            d_target < 6.0 and d_target > -2.0)
        if close_enough and front_spec is not None and camera is not None:
            red_info = detect_red_lamp(camera, front_spec, ego,
                                       (stop.signal_x, stop.signal_y))
        red = bool(red_info.get('red'))

        calibrated = self.phase_reset_s is not None
        slot = stop.slot
        state, safe_left, rel = self.predict_state(slot, sim_time)

        # Track per-approach calibration observations.
        if self._approach_od != stop.od:
            self._approach_od = stop.od
            self._red_seen = False
            self._no_red_streak = 0
            self._stopped_frames = 0
            self._pass_od = None
            self._stop_commit_od = None
        if self._pass_od is not None and self._pass_od != stop.od:
            self._pass_od = None
        if (self._stop_commit_od is not None
                and self._stop_commit_od != stop.od):
            self._stop_commit_od = None

        hold = False
        release_safe = False
        if calibrated:
            # Re-anchor the phase whenever a red->green transition is
            # observed at close range; this absorbs small cycle drift.
            if red:
                self._red_seen = True
                self._no_red_streak = 0
            elif self._red_seen:
                self._no_red_streak += 1
                if self._no_red_streak >= 3 and slot is not None:
                    self.phase_reset_s = _wrap_positive(
                        sim_time - 15.0 * float(slot))
                    self._red_seen = False
                    self._no_red_streak = 0
                    state, safe_left, rel = self.predict_state(slot, sim_time)
            if self._pass_od == stop.od:
                # Committed to clear on yellow: if the camera suddenly sees
                # an actual red while the line is still ahead, abort the pass.
                if red and dist_line > 0.5:
                    self._pass_od = None
                    self._stop_commit_od = stop.od
                    hold = True
                else:
                    hold = False
                    release_safe = True
            elif self._stop_commit_od == stop.od:
                if state == 'Green' and not red and safe_left >= t_need + 0.8:
                    self._stop_commit_od = None
                    hold = False
                    release_safe = True
                else:
                    hold = True
            elif state == 'Yellow':
                # Yellow: either commit to clear before red or stop before the
                # stop line.  Never start braking only after getting too close
                # to the line (which leaves the ego stopped inside the
                # intersection when the light turns red).
                if red:
                    self._stop_commit_od = stop.od
                    hold = True
                elif safe_left >= t_need + 0.5:
                    self._pass_od = stop.od
                    hold = False
                    release_safe = True
                elif dist_line <= max(1.2, 0.6 * speed):
                    self._pass_od = stop.od
                    hold = False
                    release_safe = True
                else:
                    self._stop_commit_od = stop.od
                    hold = True
            else:
                hold = (state == 'Red') or (safe_left < t_need + 0.8) or red
                if hold:
                    self._stop_commit_od = stop.od
                if not hold:
                    release_safe = True
        else:
            # Uncalibrated: stop at every signal stop line briefly, watch the
            # lamp.  A red->not-red transition calibrates the shared cycle.
            force_stop = True
            hold = force_stop
            if red:
                self._red_seen = True
                self._no_red_streak = 0
            elif self._red_seen:
                self._no_red_streak += 1
            if speed < 0.25 and abs(d_target) < 1.2:
                self._stopped_frames += 1
            else:
                self._stopped_frames = 0
            if self._red_seen and self._no_red_streak >= 3 and slot is not None:
                offset = 15.0 * float(slot)
                self.phase_reset_s = _wrap_positive(sim_time - offset)
                calibrated = True
                self._calib_first_done = True
                hold = False
                release_safe = True
                state, safe_left, rel = self.predict_state(slot, sim_time)
            elif (not self._red_seen and self._stopped_frames >= 12
                  and not red):
                # Arrived on green/yellow; release without calibration and
                # try again at the next light.
                self._calib_first_done = True
                hold = False
                release_safe = True

        # Decide whether we are close enough to brake / already holding.
        brake_zone = max(3.5, speed * speed / (2.0 * 1.5) + 2.5)
        should_brake = False
        if hold:
            if d_target <= brake_zone or self.hold_od == stop.od:
                should_brake = True
        new_control = None
        if should_brake:
            # Do not creep past the line while still held.
            new_control = self._hold_control(control, speed, d_target,
                                             dt_ctl)
            self.hold_od = stop.od
            self.hold_frames += 1
        else:
            # Release residual traffic-hold brake when not holding so the
            # next red-light hold starts from zero instead of pulsing
            # 0.34-0.42 brake on its first frame.
            if self.hold_od == stop.od and not hold:
                self.hold_od = None
                self.hold_frames = 0
            self._brake_cmd = max(0.0, self._brake_cmd - 4.0 * dt_ctl)
            if self._brake_cmd < 1e-3:
                self._brake_cmd = 0.0
        tel = {
            'active': True,
            'calibrated': calibrated,
            'phase_reset_s': (round(self.phase_reset_s, 3)
                              if self.phase_reset_s is not None else None),
            'sim_time': round(sim_time, 2),
            'od': stop.od,
            'slot': slot,
            'reverse': bool(reverse),
            'ego_s': round(ego_s, 2),
            'stop_s': round(s_line, 2),
            'd_target': round(d_target, 2),
            'dist_line': round(dist_line, 2),
            'speed': round(speed, 2),
            'state': state,
            'safe_left': round(safe_left, 2),
            'rel': round(rel, 2),
            't_need': round(t_need, 2),
            'red_seen_ever': bool(self._red_seen),
            'camera': red_info,
            'holding': bool(should_brake),
            'hold_od': self.hold_od,
            'hold_frames': int(self.hold_frames),
        }
        self.last_telemetry = tel
        return new_control, tel


__all__ = [
    'S4TrafficGovernor', 'StopLine', 'TOWN01_STOPS', 'detect_red_lamp',
    'parse_signal_positions', 'project_polyline', 'project_world_point',
]
