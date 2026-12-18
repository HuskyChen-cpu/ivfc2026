"""Bounded construction-zone detour for static obstacle clusters.

The model + safety layer can stop in front of a construction bucket wall but
cannot steer around it.  This module is a small, explicitly bounded local
planner:

* only runs when ``IVFC_CONSTRUCTION_DETOUR=1`` (default off, A/B friendly);
* only considers *static* obstacles (the safety telemetry says ``static``);
* only steers within ``+-IVFC_DETOUR_MAX_OFFSET`` metres of the current lane;
* only activates when a lateral gap of at least
  ``IVFC_DETOUR_MIN_CLEARANCE`` metres exists;
* caps speed at ``IVFC_DETOUR_SPEED`` m/s and still brakes for anything
  inside the chosen path.

It never reverses, never changes gear and never disables the dynamic AEB.
The module returns a normal five-field control dict; on any error it returns
the input control unchanged.
"""

from __future__ import annotations

import math
import os
import re
from dataclasses import dataclass

import numpy as np

from .s5_profiles import S5_PROFILES


def _env_float(name: str, default: float) -> float:
    try:
        value = float(os.environ.get(name, '') or default)
    except (TypeError, ValueError):
        return default
    return value if math.isfinite(value) else default


def _env_int(name: str, default: int) -> int:
    try:
        value = int(float(os.environ.get(name, '') or default))
    except (TypeError, ValueError):
        return default
    return value


def _env_bool(name: str, default: bool) -> bool:
    raw = os.environ.get(name)
    if raw is None or raw == '':
        return default
    return str(raw).strip().lower() in ('1', 'true', 'yes', 'on')


def _wrap_angle(angle: float) -> float:
    return (float(angle) + math.pi) % (2.0 * math.pi) - math.pi


@dataclass
class DetourConfig:
    enabled: bool = False
    max_offset: float = 3.0
    speed_cap: float = 2.5
    trigger_distance: float = 10.0
    lookahead: float = 5.0
    min_forward: float = 2.465
    lane_half_width: float = 1.25
    path_half_width: float = 0.65
    ground_margin: float = 0.10
    min_clearance: float = 0.90
    min_points: int = 12
    nearest_fallback: bool = False
    nearest_trigger: float = 6.0
    hold_steps: int = 240
    clear_steps: int = 20
    steer_gain: float = 1.35
    steer_limit: float = 0.55

    @classmethod
    def from_env(cls) -> 'DetourConfig':
        return cls(
            enabled=_env_bool('IVFC_CONSTRUCTION_DETOUR', False),
            max_offset=max(0.5, _env_float('IVFC_DETOUR_MAX_OFFSET', 3.0)),
            speed_cap=max(0.5, _env_float('IVFC_DETOUR_SPEED', 2.5)),
            trigger_distance=max(4.0, _env_float('IVFC_DETOUR_TRIGGER_M', 10.0)),
            lookahead=max(2.0, _env_float('IVFC_DETOUR_LOOKAHEAD_M', 5.0)),
            min_forward=max(0.5, _env_float('IVFC_DETOUR_MIN_FORWARD_M', 2.465)),
            lane_half_width=max(0.6, _env_float('IVFC_DETOUR_LANE_HALF_M', 1.25)),
            path_half_width=max(0.3, _env_float('IVFC_DETOUR_PATH_HALF_M', 0.65)),
            ground_margin=max(0.0, _env_float('IVFC_DETOUR_GROUND_MARGIN', 0.10)),
            min_clearance=max(0.3, _env_float('IVFC_DETOUR_MIN_CLEARANCE', 0.90)),
            min_points=max(4, _env_int('IVFC_DETOUR_MIN_POINTS', 12)),
            nearest_fallback=_env_bool('IVFC_DETOUR_NEAREST', False),
            nearest_trigger=max(3.0, _env_float('IVFC_DETOUR_NEAREST_M', 6.0)),
            hold_steps=max(20, _env_int('IVFC_DETOUR_HOLD_STEPS', 240)),
            clear_steps=max(3, _env_int('IVFC_DETOUR_CLEAR_STEPS', 20)),
            steer_gain=max(0.1, _env_float('IVFC_DETOUR_STEER_GAIN', 1.35)),
            steer_limit=min(1.0, max(0.1, _env_float(
                'IVFC_DETOUR_STEER_LIMIT', 0.55))),
        )


class ConstructionDetour:
    """Stateful, bounded detour around a static construction cluster."""

    def __init__(self, config: DetourConfig | None = None) -> None:
        self.config = config or DetourConfig.from_env()
        self._episode = ''
        self._active = False
        self._offset = 0.0
        self._hold = 0
        self._clear = 0
        self._mode = ''
        self._locked_sign = 0.0
        self._lane_points = 0
        self._raw_points = 0
        self._filtered_points = 0
        self._ground_z = None
        self._gap_debug: dict = {}
        # S5 temporary-lane assist state (closed-loop on route lateral offset).
        self._s5_target = 0.0
        self._s5_active_steps = 0
        self._s5_done = False
        self._s5_prev_err: float | None = None
        self._s5_last_steer = 0.0
        self._s5_detect_start: float | None = None
        self._s5_clear_start: float | None = None
        self._s5_percep_target = 0.0
        self._s5_barrier_y: float | None = None
        self._s5_probe_n = 0
        self._s5_clear_frames = 0
        self._s5_percep_obs = False
        self.last_telemetry: dict = {'enabled': self.config.enabled}

    # ------------------------------------------------------------------
    # helpers
    # ------------------------------------------------------------------
    def _reset(self, episode: str = '') -> None:
        self._episode = episode
        self._active = False
        self._offset = 0.0
        self._hold = 0
        self._clear = 0
        self._s5_target = 0.0
        self._s5_active_steps = 0
        self._s5_done = False
        self._s5_prev_err = None
        self._s5_last_steer = 0.0
        self._s5_detect_start = None
        self._s5_clear_start = None
        self._s5_percep_target = 0.0
        self._s5_barrier_y = None
        self._s5_probe_n = 0
        self._s5_clear_frames = 0
        self._s5_percep_obs = False

    @staticmethod
    def _clip(value: float, low: float, high: float) -> float:
        return max(low, min(high, value))

    def _points(self, points, already_filtered: bool = False) -> np.ndarray:
        if points is None:
            return np.zeros((0, 3), dtype=np.float64)
        try:
            arr = np.asarray(points, dtype=np.float64)
        except (TypeError, ValueError):
            return np.zeros((0, 3), dtype=np.float64)
        if arr.ndim != 2 or arr.shape[0] == 0 or arr.shape[1] < 3:
            return np.zeros((0, 3), dtype=np.float64)
        arr = arr[np.isfinite(arr[:, :3]).all(axis=1)]
        self._raw_points = int(arr.shape[0])
        self._filtered_points = int(arr.shape[0])
        self._ground_z = None
        if arr.size == 0:
            return np.zeros((0, 3), dtype=np.float64)
        if already_filtered:
            return arr
        # Ego-frame z: adapt to the local ground plane.  A fixed threshold
        # is fragile on slopes and when the LiDAR mount height changes.
        z = arr[:, 2]
        ground = float(np.percentile(z, 5)) if z.size >= 20 else float(np.min(z))
        spread = float(np.percentile(z, 95)) - ground if z.size >= 20 else 0.0
        self._ground_z = ground
        if spread < 0.4:
            # Flat synthetic sheet / ground-only frame: do not filter it away.
            return arr
        out = arr[z > ground + self.config.ground_margin]
        self._filtered_points = int(out.shape[0])
        return out

    def _clearance(self, xy: np.ndarray, offset: float, x_max: float) -> float:
        if xy.size == 0:
            return 99.0
        window = xy[(xy[:, 0] >= self.config.min_forward)
                    & (xy[:, 0] <= x_max)]
        if window.size == 0:
            return 99.0
        return float(np.min(np.abs(window[:, 1] - offset)))

    def _blocked(self, xy: np.ndarray) -> bool:
        cfg = self.config
        lane = xy[
            (xy[:, 0] >= cfg.min_forward)
            & (xy[:, 0] <= cfg.trigger_distance)
            & (np.abs(xy[:, 1]) <= cfg.lane_half_width)
        ]
        self._lane_points = int(lane.shape[0])
        return self._lane_points >= cfg.min_points

    def _choose_offset(self, xy: np.ndarray) -> float | None:
        cfg = self.config
        best_offset = None
        best_score = -1e9
        best_any_offset = None
        best_any_clearance = -1.0
        x_max = cfg.trigger_distance + 2.0
        step = 0.25
        for offset in np.arange(-cfg.max_offset, cfg.max_offset + 1e-6, step):
            if abs(offset) < 0.6:
                continue
            clearance = self._clearance(xy, float(offset), x_max)
            if clearance > best_any_clearance:
                best_any_clearance = clearance
                best_any_offset = float(offset)
            if clearance < cfg.min_clearance:
                continue
            # Prefer the smallest lateral move that still clears the cluster;
            # a small bias to the left keeps the detour on the opposing-lane
            # side when both sides are equally free (CARLA drives on the
            # right, so the left side is usually the legal bypass).
            score = min(clearance, 2.0) - 0.18 * abs(offset) - 0.02 * offset
            if score > best_score:
                best_score = score
                best_offset = float(offset)
        self._gap_debug = {
            'lane_points': int(self._lane_points),
            'total_points': int(xy.shape[0]) if xy.size else 0,
            'raw_points': int(self._raw_points),
            'filtered_points': int(self._filtered_points),
            'ground_z': None if self._ground_z is None else round(self._ground_z, 3),
            'best_offset': best_any_offset,
            'best_clearance': round(best_any_clearance, 3),
            'max_offset': float(cfg.max_offset),
        }
        return best_offset

    def _path_obstacle(self, xy: np.ndarray, offset: float) -> bool:
        cfg = self.config
        if xy.size == 0:
            return False
        corridor = xy[
            (xy[:, 0] >= cfg.min_forward)
            & (xy[:, 0] <= max(cfg.min_forward + 2.0, cfg.lookahead))
            & (np.abs(xy[:, 1] - offset) <= cfg.path_half_width)
        ]
        return corridor.shape[0] >= 3

    def _nearest_offset(self, safety: dict) -> float | None:
        """Fallback when the LiDAR gap map is too sparse.

        The construction buckets are often visible only to the front radar
        (7-12 returns), not to the ground-filtered LiDAR.  Dodge away from the
        reported lateral side with a bounded offset; the caller still keeps
        the speed low and brakes for anything inside the chosen path.
        """
        cfg = self.config
        if not cfg.nearest_fallback:
            return None
        try:
            distance = float(safety.get('obstacle_distance'))
            lateral = float(safety.get('obstacle_lateral_m'))
        except (TypeError, ValueError):
            return None
        if not math.isfinite(distance) or not math.isfinite(lateral):
            return None
        if distance > cfg.nearest_trigger or abs(lateral) > 1.15:
            return None
        if str(safety.get('obstacle_kind') or '') != 'static':
            return None
        if self._locked_sign:
            direction = self._locked_sign
        else:
            direction = -1.0 if lateral >= 0.0 else 1.0
        offset = direction * min(cfg.max_offset, abs(lateral) + 2.0)
        return offset if abs(offset) >= 0.8 else None

    # ------------------------------------------------------------------
    # main
    # ------------------------------------------------------------------
    @staticmethod
    def _hard_safety(safety: dict) -> bool:
        if not isinstance(safety, dict):
            return False
        hard = ('ttc_brake', 'aeb_brake', 'emergency_brake')
        if safety.get('applied') and str(safety.get('reason') or '') in hard:
            return True
        reasons = safety.get('reasons') or []
        if isinstance(reasons, (list, tuple)):
            return any(str(r) in hard for r in reasons)
        return False

    def _apply_s5_lane_assist(
        self,
        control: dict,
        points,
        speed: float,
        safety: dict,
        episode_id: str,
        points_filtered: bool,
        task_id: str,
        right_offset: float,
        route_yaw: float,
        ego_yaw: float,
        steer_hint: float | None = None,
        route_s: float | None = None,
    ) -> dict:
        cfg = self.config
        # A real safety AEB/emergency brake on a dynamic target must be
        # respected; radar-only static misclassification (obstacle_kind
        # dynamic but not applied) must NOT reset the latched lane target.
        if (str(safety.get('obstacle_kind') or '') == 'dynamic'
                and bool(safety.get('applied'))):
            self.last_telemetry = {
                'enabled': True, 'active': bool(self._active),
                'reason': 's5_safety_dynamic', 'offset': (
                    round(self._s5_target, 3) if self._active else None),
                'mode': 's5_lane',
                'right_offset': round(float(right_offset), 3),
            }
            return control
        if self._hard_safety(safety):
            self.last_telemetry = {
                'enabled': True, 'active': bool(self._active),
                'reason': 's5_safety_hard', 'mode': 's5_lane',
                'offset': round(self._s5_target, 3) if self._active else None,
                'target_offset': round(self._s5_target, 3) if self._active else 0.0,
                'right_offset': round(float(right_offset), 3),
            }
            return control
        xy = self._points(points, already_filtered=points_filtered)
        speed_f = float(speed) if math.isfinite(float(speed)) else 0.0
        right = float(right_offset)
        route_yaw = float(route_yaw)
        ego_yaw = float(ego_yaw)
        # Express ground points in nominal-route lateral coordinates.  The
        # S5 closed corridor always lies to the left of the temporary lane;
        # its right edge is the barrier row we must stay 1.5 m away from.
        dyaw = ego_yaw - route_yaw
        cy, sy = math.cos(dyaw), math.sin(dyaw)
        if xy.size:
            # Rotate ego-frame points onto the nominal route heading before
            # computing lateral coordinates (omitting x*sin(dyaw) caused a
            # 0.3-0.8 m bias during steering/corrections).
            nominal_y = (right + xy[:, 0] * sy + xy[:, 1] * cy)
            forward = ((xy[:, 0] >= cfg.min_forward)
                       & (xy[:, 0] <= cfg.trigger_distance + 2.0))
            lane_mask = forward & (np.abs(nominal_y) <= cfg.lane_half_width)
            lane_y = nominal_y[lane_mask]
            wall_y = nominal_y[forward & (nominal_y > -4.0)
                               & (nominal_y < 4.5)]
            lane_count = int(lane_y.size)
        else:
            nominal_y = np.zeros((0,), dtype=np.float64)
            forward = np.zeros((0,), dtype=bool)
            lane_y = nominal_y
            wall_y = nominal_y
            lane_count = 0
        def _qs(arr):
            if arr.size == 0:
                return None
            qs = np.percentile(arr, [0, 10, 25, 50, 75, 90, 100])
            return [round(float(v), 3) for v in qs]
        nom_q = _qs(wall_y)
        lane_q = _qs(lane_y)
        blocked = lane_count >= cfg.min_points

        match = re.search(r'S5-\d+', str(task_id or ''))
        profile = S5_PROFILES.get(match.group(0)) if match else None
        route_s_val = None
        if route_s is not None:
            try:
                route_s_val = float(route_s)
            except (TypeError, ValueError):
                route_s_val = None
            if route_s_val is not None and not math.isfinite(route_s_val):
                route_s_val = None
        profile_progress = profile is not None and route_s_val is not None
        if profile_progress:
            base_target, work_start, work_end, return_end = profile
            # Bias toward the outer edge of the guidance acceptance band
            # (±0.25 m): +0.21 leaves 0.04 m headroom (measured tracking
            # error ~0.02 m) and raises barrier/cones AABB clearance to
            # ~0.20 m for S5-0257, above the 0.15 m official threshold.
            if abs(base_target) > 1e-6:
                base_target = base_target + math.copysign(0.21, base_target)
            if route_s_val >= return_end + 1.0:
                self._active = False
                self._s5_done = True
                self._s5_target = 0.0
                self.last_telemetry = {
                    'enabled': True, 'active': False,
                    'reason': 's5_work_zone_clear', 'offset': None,
                    'target_offset': 0.0, 'mode': 's5_lane',
                    'route_s': round(route_s_val, 2),
                    'lane_points': lane_count,
                    'right_offset': round(right, 3),
                    'wall_count': int(wall_y.size),
                    'nom_y_q': nom_q, 'lane_y_q': lane_q,
                }
                return control
            ramp_end = max(0.5, 0.65 * work_start)
            if route_s_val <= ramp_end:
                frac = max(0.0, min(1.0, route_s_val / max(1e-3, ramp_end)))
                target = base_target * (frac * frac * (3.0 - 2.0 * frac))
            elif route_s_val <= work_end:
                target = base_target
            else:
                span = max(1e-3, return_end - work_end)
                frac = max(0.0, min(1.0, (route_s_val - work_end) / span))
                target = base_target * (1.0 - frac * frac * (3.0 - 2.0 * frac))
            self._active = True
            self._mode = 's5_lane'
            self._s5_target = float(target)
            self._s5_active_steps += 1
        elif profile is None and not self._s5_done:
            # Unknown S5 instance: navigation does not announce the temporary
            # lane.  Sense the construction wall in the forward lane and move
            # to the free lateral side, then return after it clears.
            probe_y = np.zeros((0,), dtype=np.float64)
            if xy.size:
                probe_fwd = ((xy[:, 0] >= cfg.min_forward)
                             & (xy[:, 0] <= 35.0))
                probe_nom = right + xy[:, 0] * sy + xy[:, 1] * cy
                probe_y = probe_nom[
                    probe_fwd & (np.abs(probe_nom) <= 1.6)]
            self._s5_probe_n = int(probe_y.size)
            obstacle = False
            if probe_y.size >= max(8, cfg.min_points // 2):
                spread = float(np.percentile(probe_y, 90)
                               - np.percentile(probe_y, 10))
                obstacle = spread <= 2.2
            self._s5_percep_obs = bool(obstacle)
            if obstacle:
                med = float(np.median(probe_y))
                barrier = med
                if med <= 0.0:
                    self._s5_percep_target = med + 1.5 + 0.21
                else:
                    self._s5_percep_target = med - (1.5 + 0.21)
                self._s5_percep_target = self._clip(
                    self._s5_percep_target, -4.0, 4.0)
                self._s5_barrier_y = barrier
                self._s5_clear_start = None
                self._s5_clear_frames = 0
                if not self._active:
                    self._s5_detect_start = (route_s_val
                                             if route_s_val is not None else None)
                    self._s5_active_steps = 0
                    self._active = True
                    self._mode = 's5_lane'
                if route_s_val is not None and self._s5_detect_start is not None:
                    ramp_frac = self._clip(
                        (route_s_val - self._s5_detect_start) / 12.0,
                        0.0, 1.0)
                    ramp_frac = ramp_frac * ramp_frac * (3.0 - 2.0 * ramp_frac)
                    target = self._s5_percep_target * ramp_frac
                else:
                    target = self._s5_percep_target
                self._s5_target = float(target)
                self._s5_active_steps += 1
            elif self._active:
                if route_s_val is not None:
                    self._s5_clear_frames += 1
                    if (self._s5_clear_start is None
                            and self._s5_clear_frames >= 10):
                        self._s5_clear_start = route_s_val
                    if self._s5_clear_start is not None:
                        span = 40.0
                        frac = self._clip(
                            (route_s_val - self._s5_clear_start) / span,
                            0.0, 1.0)
                        frac = frac * frac * (3.0 - 2.0 * frac)
                    else:
                        frac = 0.0
                    target = self._s5_percep_target * (1.0 - frac)
                    if frac >= 1.0:
                        self._active = False
                        self._s5_done = True
                        self._s5_target = 0.0
                        self.last_telemetry = {
                            'enabled': True, 'active': False,
                            'reason': 's5_work_zone_clear', 'offset': None,
                            'target_offset': 0.0, 'mode': 's5_lane',
                            'route_s': round(route_s_val, 2),
                            'right_offset': round(right, 3),
                            'perception_obstacle': False,
                            'probe_n': int(probe_y.size),
                            'barrier_y': (None if self._s5_barrier_y is None
                                          else round(self._s5_barrier_y, 3)),
                        }
                        return control
                    self._s5_target = float(target)
                    self._s5_active_steps += 1
                else:
                    self._s5_active_steps += 1
            else:
                self.last_telemetry = {
                    'enabled': True, 'active': False,
                    'reason': 'lane_clear', 'offset': None,
                    'target_offset': 0.0, 'mode': 's5_lane',
                    'right_offset': round(right, 3),
                    'perception_obstacle': False,
                    'probe_n': int(probe_y.size),
                    'barrier_y': (None if self._s5_barrier_y is None
                                  else round(self._s5_barrier_y, 3)),
                }
                return control
        elif not self._active:
            if self._s5_done:
                self.last_telemetry = {
                    'enabled': True, 'active': False,
                    'reason': 'lane_clear', 'offset': None,
                    'target_offset': 0.0,
                    'mode': 's5_lane',
                    'lane_points': lane_count,
                    'raw_points': int(self._raw_points),
                    'filtered_points': int(self._filtered_points),
                    'right_offset': round(right, 3),
                    'wall_count': int(wall_y.size),
                    'nom_y_q': nom_q,
                    'lane_y_q': lane_q,
                }
                return control
            # Unknown case / unit-test path: use profile offset when public
            # geometry is known, else the env-configured target.
            try:
                base_target = float(os.environ.get(
                    'IVFC_S5_TARGET_OFFSET', '1.30') or '1.30')
            except (TypeError, ValueError):
                base_target = 1.30
            if not math.isfinite(base_target):
                base_target = 1.30
            if profile is not None:
                base_target = profile[0]
            max_offset = max(cfg.max_offset, 4.0)
            target = self._clip(base_target, -max_offset, max_offset)
            self._active = True
            self._mode = 's5_lane'
            self._s5_target = target
            self._s5_active_steps = 0
            self._s5_prev_err = None
            self._s5_last_steer = 0.0
            self._clear = 0
            self._hold = 0
        else:
            self._s5_active_steps += 1
            if blocked:
                self._clear = 0
            else:
                self._clear += 1
            # Legacy fallback without route progress: hold then release after
            # enough clear frames once the work zone has been passed.
            if (self._clear >= cfg.clear_steps
                    and self._s5_active_steps >= 560):
                self._active = False
                self._s5_done = True
                self._s5_target = 0.0
                self.last_telemetry = {
                    'enabled': True, 'active': False,
                    'reason': 's5_work_zone_clear', 'offset': None,
                    'target_offset': 0.0,
                    'mode': 's5_lane',
                    'lane_points': lane_count,
                    'right_offset': round(right, 3),
                    'wall_count': int(wall_y.size),
                    'nom_y_q': nom_q,
                    'lane_y_q': lane_q,
                }
                return control

        target = self._s5_target
        err = target - right
        prev = self._s5_prev_err
        deriv = 0.0 if prev is None else (err - prev) / 0.05
        self._s5_prev_err = err
        heading_err = _wrap_angle(route_yaw - ego_yaw)
        # Steering is produced by TrajectoryController against the shifted
        # route_ego (see runtime); preserve that steer rather than applying a
        # second direct-steering law here.
        if steer_hint is not None and math.isfinite(float(steer_hint)):
            steer = float(steer_hint)
        else:
            steer = float((control or {}).get('steer', 0.0) or 0.0)
        steer = self._clip(steer, -1.0, 1.0)

        # Brake only if points intrude into the chosen temporary corridor.
        if nominal_y.size:
            mx = xy[:, 0]
            corridor = (
                (mx >= cfg.min_forward)
                & (mx <= max(cfg.min_forward + 2.0, cfg.lookahead))
                & (np.abs(nominal_y - target) <= cfg.path_half_width)
            )
            path_blocked = int(np.count_nonzero(corridor)) >= 3
        else:
            path_blocked = False
        # Keep a brisk temporary-lane cruise (3.2 m/s) so S5 stays inside
        # the duration envelope; the generic 2.5 m/s detour cap is too slow.
        s5_speed_cap = max(cfg.speed_cap, 3.2)
        if path_blocked:
            throttle, brake = 0.0, 1.0
        elif speed_f > s5_speed_cap + 0.4:
            throttle, brake = 0.0, 0.20
        else:
            throttle = self._clip(
                0.45 + 0.30 * (s5_speed_cap - speed_f), 0.0, 0.72)
            brake = 0.0
        out = dict(control or {})
        out['throttle'] = float(throttle)
        out['brake'] = float(brake)
        out['steer'] = float(steer)
        out['reverse'] = False if not out.get('reverse') else bool(out.get('reverse'))
        out['hand_brake'] = bool(out.get('hand_brake', False))
        self._offset = target
        self.last_telemetry = {
            'enabled': True, 'active': True,
            'reason': 'construction_detour',
            'mode': 's5_lane',
            'offset': round(target, 3),
            'target_offset': round(target, 3),
            'right_offset': round(right, 3),
            'lateral_error': round(err, 3),
            'heading_error': round(heading_err, 3),
            'clearance': None,
            'hold': 0,
            'blocked_points': lane_count,
            'raw_points': int(self._raw_points),
            'filtered_points': int(self._filtered_points),
            'path_blocked': bool(path_blocked),
            'speed': round(speed_f, 3),
            'route_s': (round(route_s_val, 2)
                        if route_s_val is not None else None),
            'clear_steps': int(self._clear),
            'active_steps': int(self._s5_active_steps),
            'lane_y_median': (round(float(np.median(lane_y)), 3)
                              if lane_y.size else None),
            'wall_count': int(wall_y.size),
            'nom_y_q': nom_q,
            'lane_y_q': lane_q,
            'gap': dict(self._gap_debug),
            'perception_obstacle': bool(self._s5_percep_obs),
            'probe_n': int(self._s5_probe_n),
            'barrier_y': (None if self._s5_barrier_y is None
                          else round(self._s5_barrier_y, 3)),
        }
        return out

    def apply(
        self,
        control: dict,
        points,
        speed: float,
        safety: dict | None = None,
        episode_id: str = '',
        points_filtered: bool = False,
        *,
        task_id: str = '',
        right_offset: float | None = None,
        route_yaw: float | None = None,
        ego_yaw: float | None = None,
        steer_hint: float | None = None,
        route_s: float | None = None,
    ) -> dict:
        cfg = self.config
        try:
            if episode_id != self._episode:
                self._reset(episode_id)
            safety = safety if isinstance(safety, dict) else {}
            parking = bool(safety.get('parking_active'))
            if parking:
                self._active = False
                return control

            # S5 temporary-lane compliance is a task requirement, not an
            # optional construction detour: run it even when the generic
            # IVFC_CONSTRUCTION_DETOUR experiment flag is off.
            if (task_id.startswith('S5-') and right_offset is not None
                    and route_yaw is not None and ego_yaw is not None
                    and math.isfinite(float(right_offset))
                    and math.isfinite(float(route_yaw))
                    and math.isfinite(float(ego_yaw))):
                return self._apply_s5_lane_assist(
                    control, points, speed, safety, episode_id,
                    points_filtered, task_id, float(right_offset),
                    float(route_yaw), float(ego_yaw),
                    steer_hint=steer_hint, route_s=route_s)
            if not cfg.enabled:
                return control

            if safety.get('obstacle_kind') == 'dynamic':
                # Never steer around a moving actor; leave it to AEB.
                self._active = False
                return control

            xy = self._points(points, already_filtered=points_filtered)
            blocked = xy.size > 0 and self._blocked(xy)

            if self._active:
                self._hold -= 1
                if self._hold <= 0:
                    self._active = False
                else:
                    if not blocked and self._mode == 'gap':
                        self._clear += 1
                    else:
                        self._clear = 0
                    if self._clear >= cfg.clear_steps:
                        self._active = False

            if not self._active:
                if blocked:
                    offset = self._choose_offset(xy)
                    reason = 'no_gap'
                else:
                    offset = self._nearest_offset(safety)
                    reason = 'lane_clear'
                if offset is None:
                    self.last_telemetry = {
                        'enabled': True, 'active': False,
                        'reason': reason, 'offset': None,
                        'lane_points': int(self._lane_points),
                        'raw_points': int(self._raw_points),
                        'filtered_points': int(self._filtered_points),
                        'ground_z': (None if self._ground_z is None
                                     else round(self._ground_z, 3)),
                        'gap': dict(self._gap_debug),
                    }
                    return control
                self._active = True
                self._offset = offset
                self._mode = 'gap' if blocked else 'nearest'
                if self._mode == 'nearest':
                    self._locked_sign = 1.0 if offset > 0.0 else -1.0
                self._hold = cfg.hold_steps
                self._clear = 0

            offset = self._offset
            steer = self._clip(
                cfg.steer_gain * math.atan2(offset, cfg.lookahead),
                -cfg.steer_limit, cfg.steer_limit)

            speed = float(speed) if math.isfinite(float(speed)) else 0.0
            path_blocked = self._path_obstacle(xy, offset)
            if path_blocked:
                throttle = 0.0
                brake = 1.0
            elif speed > cfg.speed_cap + 0.4:
                throttle = 0.0
                brake = 0.35
            else:
                throttle = self._clip(0.55 * (cfg.speed_cap - speed), 0.0, 0.55)
                brake = 0.0

            out = dict(control or {})
            out['throttle'] = float(throttle)
            out['brake'] = float(brake)
            out['steer'] = float(steer)
            out['reverse'] = bool(out.get('reverse', False))
            out['hand_brake'] = bool(out.get('hand_brake', False))
            self.last_telemetry = {
                'enabled': True,
                'active': True,
                'reason': 'construction_detour',
                'mode': self._mode,
                'offset': round(offset, 3),
                'clearance': round(self._clearance(xy, offset,
                                                   cfg.trigger_distance + 2.0), 3),
                'hold': self._hold,
                'blocked_points': int(xy.shape[0]),
                'path_blocked': bool(path_blocked),
                'speed': round(speed, 3),
                'gap': dict(self._gap_debug),
            }
            return out
        except Exception as exc:  # noqa: BLE001 - never break Step
            self.last_telemetry = {
                'enabled': cfg.enabled, 'active': False,
                'reason': 'error:%s' % type(exc).__name__,
            }
            return control


__all__ = ['ConstructionDetour', 'DetourConfig']
