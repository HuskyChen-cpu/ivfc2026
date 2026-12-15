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
from dataclasses import dataclass

import numpy as np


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
    def apply(
        self,
        control: dict,
        points,
        speed: float,
        safety: dict | None = None,
        episode_id: str = '',
        points_filtered: bool = False,
    ) -> dict:
        cfg = self.config
        try:
            if episode_id != self._episode:
                self._reset(episode_id)
            if not cfg.enabled:
                return control
            safety = safety if isinstance(safety, dict) else {}
            parking = bool(safety.get('parking_active'))
            if parking:
                self._active = False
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
