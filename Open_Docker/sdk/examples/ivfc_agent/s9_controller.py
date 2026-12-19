"""Pure-pursuit / feedforward follower for S9 parallel-parking paths."""

from __future__ import annotations

import math
import time
from dataclasses import dataclass, field
from typing import Any, Sequence

import numpy as np

from .parallel_park import PathPoint, VehicleSpec, wrap_angle


def _clamp(v: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, v))


@dataclass
class FollowerConfig:
    max_speed: float = 0.75
    min_speed: float = 0.20
    stop_ramp_dist: float = 0.55
    stop_distance: float = 0.12
    gear_stop_distance: float = 0.16
    gear_dwell_s: float = 0.45
    k_cte: float = 0.75
    k_yaw: float = 1.15
    steer_limit: float = 0.78
    steer_output_scale: float = 1.03
    throttle_base: float = 0.18
    throttle_speed_gain: float = 0.30
    throttle_error_gain: float = 0.45
    throttle_max: float = 0.55
    brake_base: float = 0.15
    brake_speed_gain: float = 0.60
    brake_max: float = 0.90
    # S9-only low-speed comfort mode: balanced throttle feedforward plus
    # coasting for moderate overspeed instead of partial-brake pulses.
    # Left off by default so S4Recovery keeps its existing behavior.
    balanced_coast: bool = False


@dataclass
class PathFollower:
    path: Sequence[PathPoint]
    config: FollowerConfig = field(default_factory=FollowerConfig)
    vehicle: VehicleSpec = field(default_factory=VehicleSpec)

    idx: int = 0
    seg_end_idx: int = 0
    gear: int = 1
    dwell_time: float = 0.0
    completed: bool = False
    _last_speed: float = 0.0
    _at_segment_end: bool = False
    _waiting_switch: bool = False
    _ctl_mode: str = 'coast'
    _ctl_throttle: float = 0.0
    _ctl_brake: float = 0.0

    def __post_init__(self) -> None:
        if not self.path:
            self.completed = True
            return
        self.idx = 0
        self.gear = int(self.path[0].gear)
        self._update_segment_end()

    def _update_segment_end(self) -> None:
        i = self.idx
        gear = int(self.path[i].gear)
        self.gear = gear
        j = i
        while j + 1 < len(self.path) and int(self.path[j + 1].gear) == gear:
            j += 1
        self.seg_end_idx = j

    def _reset_smooth_state(self) -> None:
        self._ctl_mode = 'coast'
        self._ctl_throttle = 0.0
        self._ctl_brake = 0.0

    def _locate(self, x: float, y: float) -> None:
        # Monotonic nearest-point search around the current index.  Allow a
        # small backward window to recover from measurement jitter.
        # Monotonic progress: never jump back into a previous gear segment
        # whose start/end points overlap the current one.
        lo = self.idx
        hi = min(len(self.path), max(self.idx + 1, self.seg_end_idx + 1))
        best_i = self.idx
        best_d = float('inf')
        for i in range(lo, hi):
            p = self.path[i]
            d = (p.x - x) ** 2 + (p.y - y) ** 2
            if d < best_d:
                best_d = d
                best_i = i
        self.idx = max(lo, min(hi - 1, best_i))
        self._update_segment_end()

    def _steer_to_point(self, x: float, y: float, yaw: float,
                        p: PathPoint) -> float:
        cfg = self.config
        # Feedforward steer of the current path node (motion primitive steer).
        ex_f = math.cos(yaw)
        ex_l = math.sin(yaw)
        dx, dy = x - p.x, y - p.y
        # Ego position in path-node frame; lateral error positive when path
        # point lies to the left of ego.
        c, s = math.cos(p.yaw), math.sin(p.yaw)
        px = c * dx + s * dy      # ego longitudinal along path
        py = -s * dx + c * dy     # ego lateral (left positive)
        cte = -py
        yaw_err = wrap_angle(p.yaw - yaw)
        steer = (p.steer
                 + cfg.k_cte * cte
                 + self.gear * cfg.k_yaw * yaw_err)
        return _clamp(steer, -cfg.steer_limit, cfg.steer_limit)

    def update(self, x: float, y: float, yaw: float, speed: float,
               dt: float) -> tuple[dict, dict]:
        """Return five-field control and status telemetry."""
        cfg = self.config
        if self.completed or not self.path:
            return self._stop_control(), {
                'completed': True, 'idx': self.idx, 'gear': self.gear,
                'edge': 'completed'}
        self._locate(x, y)
        p_end = self.path[self.seg_end_idx]
        d_end = math.hypot(p_end.x - x, p_end.y - y)
        last_segment = self.seg_end_idx >= len(self.path) - 1
        speed_mag = abs(float(speed))
        self._last_speed = speed_mag

        # Wait at segment end until nearly stopped; intermediate segments
        # also dwell briefly for a direction change (Apollo gear partition).
        if self._waiting_switch:
            if speed_mag > 0.08:
                self.dwell_time = 0.0
                self._reset_smooth_state()
                out = self._brake_control()
                return out, self._status('stopping_at_switch', d_end)
            if last_segment:
                self.completed = True
                self._reset_smooth_state()
                return self._brake_control(), self._status(
                    'completed', d_end)
            self.dwell_time += max(0.0, float(dt))
            if self.dwell_time < cfg.gear_dwell_s:
                self._reset_smooth_state()
                return self._brake_control(), self._status(
                    'gear_dwell', d_end)
            # Advance into the next gear segment.
            self.idx = min(len(self.path) - 1, self.seg_end_idx + 1)
            self._update_segment_end()
            self._waiting_switch = False
            self.dwell_time = 0.0
        else:
            if self.idx >= self.seg_end_idx or d_end <= cfg.gear_stop_distance:
                self._waiting_switch = True
                self.dwell_time = 0.0
                self._reset_smooth_state()
                return self._brake_control(), self._status(
                    'segment_end', d_end)

        # Speed command: taper near the active segment end.
        if d_end <= cfg.stop_ramp_dist:
            desired = max(cfg.min_speed,
                          cfg.max_speed * (d_end - cfg.stop_distance)
                          / max(1e-3, cfg.stop_ramp_dist - cfg.stop_distance))
            if d_end <= cfg.stop_distance + 0.02:
                desired = 0.0
        else:
            desired = cfg.max_speed
        p = self.path[self.idx]
        steer = self._steer_to_point(x, y, yaw, p)
        steer_out = _clamp(steer * cfg.steer_output_scale, -1.0, 1.0)
        out = {
            'steer': float(steer_out),
            'reverse': bool(self.gear < 0),
            'hand_brake': False,
        }
        if desired <= 0.01:
            self._reset_smooth_state()
            out.update({'throttle': 0.0, 'brake': 1.0})
            return out, self._status('final_stop', d_end)
        dt_eff = max(1e-3, min(0.2, float(dt) if math.isfinite(float(dt))
                              else 0.05))
        thr_cap = (min(cfg.throttle_max, 0.42)
                   if cfg.balanced_coast else cfg.throttle_max)
        if cfg.balanced_coast:
            # Balanced feedforward + coast band: partial brake is reserved
            # for final_stop/segment_end; only a runaway high-speed overspeed
            # (> 1.5 m/s, far above S9 follow speeds) falls back to brake.
            brake_fallback = (
                speed_mag > desired + 0.45 and speed_mag > 1.5)
            if self._ctl_mode == 'drive':
                if brake_fallback:
                    mode = 'brake'
                elif speed_mag > desired + 0.10:
                    mode = 'coast'
                else:
                    mode = 'drive'
            elif self._ctl_mode == 'coast':
                if brake_fallback:
                    mode = 'brake'
                elif speed_mag <= max(0.0, desired - 0.02):
                    mode = 'drive'
                else:
                    mode = 'coast'
            else:  # brake
                if brake_fallback:
                    mode = 'brake'
                elif speed_mag > desired + 0.10:
                    mode = 'coast'
                elif speed_mag <= max(0.0, desired - 0.02):
                    mode = 'drive'
                else:
                    mode = 'coast'
            self._ctl_mode = mode
            if mode == 'drive':
                thr = (0.16 + 0.05 * desired
                       + 0.20 * max(0.0, desired - speed_mag))
                thr_target = _clamp(thr, 0.0, thr_cap)
                brk_target = 0.0
            elif mode == 'coast':
                thr_target = 0.0
                brk_target = 0.0
            else:
                thr_target = 0.0
                brk_target = _clamp(
                    cfg.brake_base
                    + cfg.brake_speed_gain * (speed_mag - desired),
                    cfg.brake_base, cfg.brake_max)
        else:
            # 速度迟滞：避免在目标速度附近逐帧切换油门/刹车造成低速抖动。
            if self._ctl_mode not in ('drive', 'brake'):
                if speed_mag > desired + 0.10:
                    mode = 'brake'
                else:
                    mode = 'drive'
            elif self._ctl_mode == 'drive':
                mode = 'brake' if speed_mag > desired + 0.14 else 'drive'
            else:
                mode = 'drive' if speed_mag < desired - 0.02 else 'brake'
            self._ctl_mode = mode
            if mode == 'drive':
                if speed_mag < desired + 0.02:
                    thr = (cfg.throttle_base
                           + cfg.throttle_speed_gain * desired
                           + cfg.throttle_error_gain * max(
                               0.0, desired - speed_mag))
                else:
                    # 接近目标速度后只保留小幅维持油门，不再追着速度噪声冲高。
                    thr = cfg.throttle_base + 0.20 * desired
                thr_target = _clamp(thr, 0.0, cfg.throttle_max)
                brk_target = 0.0
            else:
                thr_target = 0.0
                brk_target = _clamp(
                    cfg.brake_base
                    + cfg.brake_speed_gain * (speed_mag - desired),
                    cfg.brake_base, cfg.brake_max)
        # 一阶输出平滑 + 油门/刹车互斥的缓慢交接，降低低速纵向 jerk。
        alpha_thr = min(1.0, dt_eff / (0.24 + dt_eff))
        alpha_brk = min(1.0, dt_eff / (0.20 + dt_eff))
        if cfg.balanced_coast:
            if mode == 'brake':
                self._ctl_brake += alpha_brk * (
                    brk_target - self._ctl_brake)
                self._ctl_throttle = max(
                    0.0, self._ctl_throttle
                    - min(1.0, 4.0 * dt_eff) * self._ctl_throttle)
                out.update({'throttle': 0.0,
                            'brake': _clamp(self._ctl_brake, 0.0,
                                            min(0.55, cfg.brake_max))})
            else:
                # Drive/coast must not leak residual partial brake.
                self._ctl_brake = 0.0
                self._ctl_throttle += alpha_thr * (
                    thr_target - self._ctl_throttle)
                out.update({
                    'throttle': _clamp(self._ctl_throttle, 0.0, thr_cap),
                    'brake': 0.0})
        elif brk_target > 0.0:
            self._ctl_brake += alpha_brk * (brk_target - self._ctl_brake)
            self._ctl_throttle = max(
                0.0, self._ctl_throttle
                - min(1.0, 4.0 * dt_eff) * self._ctl_throttle)
            out.update({'throttle': 0.0,
                        'brake': _clamp(self._ctl_brake, 0.0,
                                        min(0.55, cfg.brake_max))})
        else:
            if self._ctl_brake > 0.02:
                self._ctl_brake = max(
                    0.0, self._ctl_brake - 2.5 * dt_eff)
                out.update({'throttle': 0.0,
                            'brake': _clamp(self._ctl_brake, 0.0,
                                            min(0.55, cfg.brake_max))})
            else:
                self._ctl_brake = 0.0
                self._ctl_throttle += alpha_thr * (
                    thr_target - self._ctl_throttle)
                out.update({
                    'throttle': _clamp(self._ctl_throttle, 0.0, thr_cap),
                    'brake': 0.0})
        return out, self._status('follow', d_end)

    @staticmethod
    def _stop_control() -> dict:
        return {'throttle': 0.0, 'brake': 1.0, 'steer': 0.0,
                'reverse': False, 'hand_brake': False}

    def _brake_control(self) -> dict:
        return {'throttle': 0.0, 'brake': 1.0, 'steer': 0.0,
                'reverse': bool(self.gear < 0), 'hand_brake': False}

    def _status(self, edge: str, d_end: float) -> dict:
        return {
            'completed': bool(self.completed),
            'idx': int(self.idx),
            'seg_end_idx': int(self.seg_end_idx),
            'gear': int(self.gear),
            'd_end': round(float(d_end), 3),
            'dwell_s': round(float(self.dwell_time), 3),
            'edge': edge,
        }


__all__ = ['FollowerConfig', 'PathFollower']


# ---------------------------------------------------------------------------
# S9 persistent-fault -> shoulder-bay parking controller
# ---------------------------------------------------------------------------
from .s9_parking import (  # noqa: E402
    BayEstimate, S9Config, detect_parking_bay, point_at_route_s,
    project_points_to_polyline,
    world_path_from_local, world_to_local_pose)
from .parallel_park import (  # noqa: E402
    Box2D, PathPoint, PlannerConfig, plan_parallel_park)


@dataclass
class S9ControllerConfig:
    enabled: bool = True
    staging_offset_m: float = 8.0
    # Parked rear-axle lateral offset relative to the detected bay centre;
    # a small bias toward the road keeps the full body off the outer curb.
    park_lateral_offset_m: float = -0.04
    park_steer_rad: float = 0.62
    caution_speed: float = 1.0
    approach_speed: float = 1.3
    # Early lateral pull-over dip during the approach so the emergency
    # response is visible inside the 8 s fault-response window.
    response_offset_m: float = 1.20
    park_speed: float = 0.45
    exit_speed: float = 0.55
    resume_speed: float = 1.5
    hold_seconds: float = 3.4
    max_hold_speed: float = 0.12
    stop_enter_distance: float = 0.35
    clear_stop_speed: float = 0.08
    planner_margin_m: float = 0.28
    planner_max_expansions: int = 160000
    s9_bay: S9Config = field(default_factory=S9Config)
    follower: FollowerConfig = field(default_factory=FollowerConfig)


class S9ParkingController:
    """Stage machine: wait -> bay search -> approach -> park -> hold -> exit."""

    def __init__(self, config: S9ControllerConfig | None = None,
                 vehicle: VehicleSpec | None = None) -> None:
        self.config = config or S9ControllerConfig()
        self.vehicle = vehicle or VehicleSpec()
        self.last_telemetry: dict = {'state': 'idle'}
        self.reset()

    def reset(self) -> None:
        self.state = 'waiting'
        self.bay: BayEstimate | None = None
        self.bay_origin = (0.0, 0.0, 0.0)
        self.staging_s = 0.0
        self.staging_pose_local = (0.0, 0.0, 0.0)
        self.approach_dist0 = 1.0
        self.response_offset = 0.0
        self.entry_plan: list[PathPoint] = []
        self.exit_plan: list[PathPoint] = []
        self.follower: PathFollower | None = None
        self.hold_timer = 0.0
        self.resume_timer = 0.0
        self.plan_wall_s = 0.0
        self.retries = 0
        self.state_history: list[str] = ['waiting']
        self._stop_timer = 0.0
        self._evt_counter = 0
        self.align_timer = 0.0
        self.align_total = 0.0
        self.align_gear = 1
        self._reset_speed_state()
        self._ctl_dt = 0.05
        self.last_telemetry = {'state': self.state}

    def _reset_speed_state(self) -> None:
        self._speed_mode = 'coast'
        self._speed_throttle = 0.0
        self._speed_brake = 0.0

    def _set_state(self, state: str) -> None:
        if state != self.state:
            self.state = state
            self.state_history.append(state)
            # 避免上一状态的速度平滑/制动残留在新状态首帧输出。
            self._reset_speed_state()

    @staticmethod
    def _route_s_at(route_world: Any, x: float, y: float) -> float:
        s, _lat, _yaw = project_points_to_polyline(
            np.asarray([[x, y]], dtype=np.float64),
            np.asarray(route_world, dtype=np.float64))
        return float(s[0]) if s.size else 0.0

    def _world_pose_local(self, ego: Any) -> tuple[float, float, float]:
        ox, oy, oyaw = self.bay_origin
        return world_to_local_pose(
            float(ego.x), float(ego.y), float(ego.yaw), ox, oy, oyaw)

    def _local_point_to_world(self, lx: float, ly: float
                              ) -> tuple[float, float]:
        ox, oy, oyaw = self.bay_origin
        c, s = math.cos(oyaw), math.sin(oyaw)
        return ox + c * lx - s * ly, oy + s * lx + c * ly

    def _speed_control(self, base: dict | None, speed: float,
                       desired: float, *, reverse: bool = False,
                       steer: float | None = None,
                       max_throttle: float = 0.55) -> dict:
        out = dict(base or {})
        if steer is not None:
            out['steer'] = float(steer)
        out['reverse'] = bool(reverse)
        out['hand_brake'] = False
        speed_mag = abs(float(speed))
        dt = max(1e-3, min(0.2, float(getattr(self, '_ctl_dt', 0.05)
                                      or 0.05)))
        max_thr = _clamp(float(max_throttle), 0.0, 1.0)
        desired = max(0.0, float(desired))
        # Balanced feedforward + drive/coast/brake modes.  At low speed,
        # partial brake causes CARLA wheel lock and a brake/re-accelerate
        # limit cycle, so brake is only used for true stops (desired <= 0.01)
        # or a large high-speed overspeed fallback (v > 2.2 m/s).
        brake_overspeed = (
            desired > 0.01
            and speed_mag > desired + 0.45
            and speed_mag > 2.2)
        if desired <= 0.01:
            mode = 'brake'
        elif self._speed_mode == 'drive':
            if brake_overspeed:
                mode = 'brake'
            elif speed_mag > desired + 0.10:
                mode = 'coast'
            else:
                mode = 'drive'
        elif self._speed_mode == 'brake':
            if brake_overspeed:
                mode = 'brake'
            elif speed_mag > desired + 0.10:
                mode = 'coast'
            elif speed_mag <= max(0.0, desired - 0.05):
                mode = 'drive'
            else:
                mode = 'coast'
        else:  # coast (including initial/reset state)
            if brake_overspeed:
                mode = 'brake'
            elif speed_mag <= max(0.0, desired - 0.03):
                mode = 'drive'
            else:
                mode = 'coast'
        self._speed_mode = mode
        if mode == 'drive':
            thr_target = _clamp(
                0.15 + 0.05 * desired
                + 0.20 * max(0.0, desired - speed_mag), 0.0, max_thr)
            brk_target = 0.0
        elif mode == 'coast':
            thr_target = 0.0
            brk_target = 0.0
        else:
            thr_target = 0.0
            if desired <= 0.01:
                if speed_mag < 0.05:
                    brk_target = 0.40
                else:
                    brk_target = _clamp(
                        0.14 + 0.28 * speed_mag, 0.14, 0.45)
            else:
                brk_target = _clamp(
                    0.08 + 0.38 * (speed_mag - desired), 0.08, 0.45)
        alpha_thr = min(1.0, dt / (0.28 + dt))
        alpha_brk = min(1.0, dt / (0.22 + dt))
        if mode == 'brake':
            self._speed_brake += alpha_brk * (
                brk_target - self._speed_brake)
            self._speed_throttle = max(
                0.0, self._speed_throttle
                - min(1.0, 4.0 * dt) * self._speed_throttle)
            out['throttle'] = 0.0
            out['brake'] = _clamp(self._speed_brake, 0.0, 0.55)
        else:
            # Drive/coast must not leak residual partial brake at low speed.
            self._speed_brake = 0.0
            self._speed_throttle += alpha_thr * (
                thr_target - self._speed_throttle)
            out['throttle'] = _clamp(
                self._speed_throttle, 0.0, max_thr)
            out['brake'] = 0.0
        return out

    def _lane_follow(self, route_world: np.ndarray, ego: Any,
                     route_s: float, desired_speed: float,
                     base: dict | None, *,
                     lateral_offset: float = 0.0,
                     lookahead: float | None = None) -> tuple[dict, float]:
        """Steer toward the route centreline ahead; return (control, dist)."""
        spec = self.vehicle
        route_world = np.asarray(route_world, dtype=np.float64)
        ego_s = float(route_s)
        if lookahead is None:
            lookahead = max(1.6, 0.9 * max(0.5, abs(float(ego.speed))))
        s_tgt = min(float(len(route_world)) + 1e4, ego_s + lookahead)
        # Route polyline is in metres; s is arc length already handled by
        # point_at_route_s, so s_tgt is clamped inside the helper.
        tx, ty, tyaw = point_at_route_s(route_world, s_tgt)
        if abs(float(lateral_offset)) > 1e-6:
            tx += -math.sin(tyaw) * float(lateral_offset)
            ty += math.cos(tyaw) * float(lateral_offset)
        dx, dy = tx - float(ego.x), ty - float(ego.y)
        c, s = math.cos(float(ego.yaw)), math.sin(float(ego.yaw))
        fx = c * dx + s * dy
        fy = -s * dx + c * dy
        Ld = max(0.4, math.hypot(fx, fy))
        steer = math.atan2(2.0 * spec.wheelbase * fy, Ld * Ld)
        steer = _clamp(steer, -0.55, 0.55)
        ctrl = self._speed_control(
            base, float(ego.speed), desired_speed, steer=steer)
        return ctrl, math.hypot(dx, dy)

    def _response_offset(self, dist_s: float) -> float:
        """Early pull-over bump kept inside the open gap before the front car."""
        if self.bay is None:
            return 0.0
        amp = float(self.config.response_offset_m)
        if amp <= 0.0:
            return 0.0
        staging = float(self.config.staging_offset_m)
        x = staging - float(dist_s)  # ego reference x relative to bay centre
        gap = float(getattr(self.bay, 'gap_length', 9.0) or 9.0)
        gap = max(6.0, min(12.0, gap))
        half = 0.5 * gap
        x_start = staging - max(1.0, float(self.approach_dist0))
        x_peak = max(x_start + 0.5, -half + 1.2)
        # Clear the front parked car (front bumper = reference + 3.84 m)
        # with a safety margin before starting the return to lane centre.
        x_end = half - 3.84 - 0.85
        x_hold_end = x_end - max(0.8, 0.22 * gap)
        if x_hold_end < x_peak + 0.2:
            x_hold_end = x_peak + 0.2
        if x_end < x_hold_end + 0.25:
            x_end = x_hold_end + 0.25

        def smooth(t: float) -> float:
            t = max(0.0, min(1.0, float(t)))
            return t * t * (3.0 - 2.0 * t)

        if x <= x_start or x >= x_end:
            w = 0.0
        elif x < x_peak:
            w = smooth((x - x_start) / max(1e-6, x_peak - x_start))
        elif x <= x_hold_end:
            w = 1.0
        else:
            w = 1.0 - smooth((x - x_hold_end) / max(1e-6, x_end - x_hold_end))
        side = 1.0 if float(self.bay.l_center) >= 0.0 else -1.0
        return side * amp * w

    def _make_entry_follower(self) -> bool:
        if self.bay is None:
            return False
        spec = self.vehicle
        ox, oy, oyaw = self.bay_origin
        start_y = -float(self.bay.l_center)
        goal_y = float(self.config.park_lateral_offset_m)
        dy = goal_y - start_y
        if abs(dy) < 0.3:
            return False
        sgn = 1.0 if dy >= 0.0 else -1.0
        wb = float(spec.wheelbase)
        r = float(spec.reference_to_center)
        # Pick the weakest steering whose two-arc S-curve fits the staging
        # longitudinal budget.  The reverse S-curve keeps every body corner
        # inside the road+shoulder corridor (no sidewalk overhang).
        chosen = None
        for steer_rad in (self.config.park_steer_rad, 0.47, 0.49, 0.51,
                          0.53, 0.55):
            kappa = math.tan(float(steer_rad)) / wb
            val = abs(dy) * kappa / 2.0
            if val <= 0.0 or val >= 0.98:
                continue
            theta = math.acos(1.0 - val)
            arc_len = theta / kappa
            x0 = 2.0 * math.sin(theta) / kappa
            straight = (float(self.config.staging_offset_m) + r) - x0
            if straight >= 0.04:
                chosen = (float(steer_rad), kappa, theta, arc_len,
                          x0, straight)
                break
        if chosen is None:
            return False
        steer_rad, kappa, theta, arc_len, x0, straight = chosen
        xs = float(self.config.staging_offset_m) - straight
        ys = start_y
        ds = 0.15
        pts: list[PathPoint] = []
        # Reverse straight at yaw 0.
        n_str = max(1, int(round(straight / ds)))
        for i in range(n_str):
            t = straight * i / n_str
            pts.append(PathPoint(xs + straight - t, ys, 0.0, -1, 0.0))
        # First constant-curvature arc (steer +sgn*s), then counter arc.
        n_arc = max(4, int(round(arc_len / ds)))
        x_arc_start = xs
        for i in range(n_arc + 1):
            ang = theta * i / n_arc
            x = x_arc_start - math.sin(ang) / kappa
            y = ys + sgn * (1.0 - math.cos(ang)) / kappa
            pts.append(PathPoint(x, y, -sgn * ang, -1, sgn * steer_rad))
        xa = x_arc_start - math.sin(theta) / kappa
        ya = ys + sgn * (1.0 - math.cos(theta)) / kappa
        for i in range(1, n_arc + 1):
            phi2 = theta * i / n_arc
            x = xa - (math.sin(theta)
                      - math.sin(theta - phi2)) / kappa
            y = ya + sgn * (math.cos(theta - phi2)
                            - math.cos(theta)) / kappa
            yaw = sgn * (phi2 - theta)
            pts.append(PathPoint(x, y, yaw, -1, -sgn * steer_rad))
        if not pts:
            return False
        # Snap final point to the exact target pose.
        last = pts[-1]
        pts[-1] = PathPoint(-r, goal_y, 0.0, -1, last.steer)
        world_path = world_path_from_local(pts, ox, oy, oyaw)
        fcfg = FollowerConfig(
            max_speed=self.config.park_speed,
            k_cte=1.2, k_yaw=1.8, balanced_coast=True)
        self.entry_plan = world_path
        self._entry_plan_local = pts
        self.follower = PathFollower(world_path, fcfg, spec)
        self.plan_wall_s = 0.0
        return True

    def _make_exit_follower(self, ego: Any) -> bool:
        if self.bay is None:
            return False
        spec = self.vehicle
        ox, oy, oyaw = self.bay_origin
        start_local = world_to_local_pose(
            float(ego.x), float(ego.y), float(ego.yaw), ox, oy, oyaw)
        exit_lane_y = -float(self.bay.l_center)
        # Criterion wants actor centre x > bay x_max + 3m (bay half length
        # 4.5m -> +7.5m from bay centre); aim a bit beyond, back on lane.
        goal_local = (10.0, exit_lane_y, 0.0)
        planner_cfg = PlannerConfig(
            step_size=0.35, xy_resolution=0.1,
            yaw_resolution=math.radians(4.0),
            goal_xy_tolerance=0.30,
            goal_yaw_tolerance=math.radians(5.0),
            heuristic_weight=1.5,
            obstacle_margin=self.config.planner_margin_m,
            max_expansions=self.config.planner_max_expansions,
            bounds_x=(-3.5, 15.0),
            bounds_y=(-abs(exit_lane_y) - 2.5, 2.5),
            corner_y_bounds=(-4.68, 1.14))
        t0 = time.perf_counter()
        path = plan_parallel_park(
            start_local, goal_local, self.bay.obstacles,
            spec=spec, cfg=planner_cfg)
        self.plan_wall_s = time.perf_counter() - t0
        if not path:
            return False
        world_path = world_path_from_local(path, ox, oy, oyaw)
        fcfg = FollowerConfig(
            max_speed=self.config.exit_speed,
            k_cte=1.2, k_yaw=1.8, balanced_coast=True)
        self.exit_plan = world_path
        self.follower = PathFollower(world_path, fcfg, spec)
        return True

    def _park_box_safe(self, lx: float, ly: float, lyaw: float) -> bool:
        """Conservative full-body containment inside the shoulder bay.

        Bounds are in the detected bay frame; allowed margins absorb the
        detection bias (~0.22m longitudinal) and pose-estimation jitter while
        keeping every vehicle corner inside the S9 authorized bay polygon.
        """
        spec = self.vehicle
        r = float(spec.reference_to_center)
        hl = 0.5 * float(spec.length)
        hw = 0.5 * float(spec.width)
        c, sn = math.cos(lyaw), math.sin(lyaw)
        cx = lx + r * c
        cy = ly + r * sn
        for sx in (-1.0, 1.0):
            for sy in (-1.0, 1.0):
                px = cx + c * sx * hl - sn * sy * hw
                py = cy + sn * sx * hl + c * sy * hw
                if not (-4.20 <= px <= 4.65 and -1.175 <= py <= 1.19):
                    return False
        return True

    def update(
        self,
        *,
        now: float,
        dt: float,
        ego: Any,
        lidar_ego: Any,
        route_world: Any,
        task_id: str,
        monitor_phase: str,
        monitor_confirmed: bool,
        monitor_recovered: bool,
        base_control: dict | None,
    ) -> tuple[dict | None, dict]:
        cfg = self.config
        if not cfg.enabled:
            self.last_telemetry = {'state': 'disabled'}
            return None, self.last_telemetry
        self._ctl_dt = max(0.01, min(0.2, float(dt)
                                      if math.isfinite(float(dt)) else 0.05))
        route_world = np.asarray(route_world, dtype=np.float64)
        route_s = getattr(ego, 'route_s', None)
        try:
            route_s = float(route_s)
        except (TypeError, ValueError):
            route_s = float('nan')
        if not math.isfinite(route_s) or route_s <= 0.0:
            route_s = self._route_s_at(route_world, float(ego.x), float(ego.y))
        try:
            speed = float(ego.speed)
        except (TypeError, ValueError):
            speed = 0.0
        control: dict | None = None
        status: dict[str, Any] = {'state': self.state}

        if self.state == 'waiting':
            if monitor_confirmed:
                self._set_state('bay_search')
            elif monitor_phase == 'suspect':
                # Transient or persistent anomaly not yet confirmed: slow
                # down gently while keeping lane steering from the policy.
                steer = float((base_control or {}).get('steer', 0.0) or 0.0)
                control = self._speed_control(
                    base_control, speed, cfg.caution_speed, steer=steer,
                    max_throttle=0.35)
                status = {'state': 'caution_suspect'}
            else:
                self.last_telemetry = {'state': 'waiting'}
                return None, self.last_telemetry

        if self.state == 'caution_suspect':
            # handled above; keep explicit for clarity
            self._set_state('waiting')

        if self.state == 'bay_search':
            # Keep the lane at caution speed while scanning for a bay.
            steer = float((base_control or {}).get('steer', 0.0) or 0.0)
            ctrl, _ = self._lane_follow(
                route_world, ego, route_s, cfg.caution_speed, base_control)
            control = ctrl
            est = detect_parking_bay(
                lidar_ego, float(ego.x), float(ego.y), float(ego.yaw),
                route_world, route_s, cfg.s9_bay)
            status = {'state': 'bay_search', 'bay_reason': est.reason,
                      'debug': est.debug}
            if est.valid:
                self.bay = est
                self.bay_origin = (est.world_center[0], est.world_center[1],
                                   est.yaw)
                self.staging_s = est.s_center + cfg.staging_offset_m
                self.staging_pose_local = (
                    cfg.staging_offset_m, -est.l_center, 0.0)
                self.approach_dist0 = max(1.0, self.staging_s - route_s)
                self.response_offset = 0.0
                self._set_state('approach')

        if self.state == 'approach':
            if self.bay is None:
                self._set_state('bay_search')
            else:
                dist_s = self.staging_s - route_s
                desired = _clamp(0.65 * max(0.0, dist_s - 0.12), 0.0,
                                 cfg.approach_speed)
                if dist_s <= 0.12:
                    desired = 0.0
                offset = self._response_offset(dist_s)
                self.response_offset = float(offset)
                look = None
                if abs(offset) > 1e-4:
                    look = 2.2 + 0.5 * max(0.0, speed)
                ctrl, _ = self._lane_follow(
                    route_world, ego, route_s, desired, base_control,
                    lateral_offset=offset, lookahead=look)
                if dist_s <= 0.18 and abs(speed) < 0.08:
                    self._stop_timer += max(0.0, float(dt))
                else:
                    self._stop_timer = 0.0
                if dist_s <= 0.15:
                    ctrl = self._speed_control(
                        ctrl, speed, 0.0,
                        steer=float(ctrl.get('steer', 0.0) or 0.0))
                control = ctrl
                status = {
                    'state': 'approach',
                    'dist_s': round(dist_s, 3),
                    'stop_timer': round(self._stop_timer, 2),
                    'response_offset': round(self.response_offset, 3),
                }
                if dist_s <= 0.18 \
                        and abs(speed) < 0.08 \
                        and self._stop_timer >= 0.20:
                    self._entry_start_local = \
                        self._world_pose_local(ego)
                    t0 = time.perf_counter()
                    ok = self._make_entry_follower()
                    if ok:
                        self._set_state('parking')
                    else:
                        self.retries += 1
                        self._set_state('bay_search')
                        status['state'] = 'approach_plan_failed'
                    status['plan_wall_s'] = round(
                        time.perf_counter() - t0, 2)

        if self.state == 'parking':
            if self.follower is None:
                self._set_state('bay_search')
            else:
                ctrl, fst = self.follower.update(
                    float(ego.x), float(ego.y), float(ego.yaw),
                    speed, float(dt))
                control = ctrl
                status = {'state': 'parking', 'follower': fst,
                          'plan_wall_s': round(self.plan_wall_s, 2)}
                if fst.get('completed'):
                    self.align_timer = 0.0
                    self.align_total = 0.0
                    self.align_gear = 0
                    self._set_state('aligning')

        if self.state == 'aligning':
            if self.bay is None:
                self._set_state('holding')
            else:
                lx, ly, lyaw = self._world_pose_local(ego)
                goal_x = -float(self.vehicle.reference_to_center)
                center_x = lx + float(self.vehicle.reference_to_center)
                ex = goal_x - lx
                ey = float(self.config.park_lateral_offset_m) - ly
                eyaw = wrap_angle(0.0 - lyaw)
                self.align_total += max(0.0, float(dt))
                aligned = self._park_box_safe(lx, ly, lyaw)
                if aligned:
                    control = self._speed_control(
                        base_control, speed, 0.0, steer=0.0)
                    if abs(speed) < 0.06:
                        self.align_timer += max(0.0, float(dt))
                    else:
                        self.align_timer = 0.0
                    status = {
                        'state': 'aligning', 'aligned': True,
                        'ex': round(ex, 3), 'ey': round(ey, 3),
                        'eyaw_deg': round(math.degrees(eyaw), 2),
                        'timer': round(self.align_timer, 2),
                    }
                    if self.align_timer >= 0.25:
                        self.hold_timer = 0.0
                        self._set_state('holding')
                else:
                    self.align_timer = 0.0
                    # Keep one gear for the correction episode (avoid
                    # per-step chatter around lateral error zero).  Switch
                    # only when the bay corridor boundary is reached.
                    gear = int(self.align_gear) if self.align_gear else 0
                    if gear not in (1, -1):
                        if abs(ex) > 0.10:
                            gear = 1 if ex > 0.0 else -1
                        else:
                            gear = -1 if lyaw > 0.0 else 1
                    if gear > 0 and center_x > 1.55:
                        gear = -1
                    elif gear < 0 and center_x < -1.55:
                        gear = 1
                    self.align_gear = gear
                    desired_yaw = _clamp(gear * 3.0 * ey,
                                         -math.radians(12.0),
                                         math.radians(12.0))
                    yaw_err_cmd = wrap_angle(desired_yaw - lyaw)
                    steer_rad = _clamp(gear * 3.0 * yaw_err_cmd,
                                       -0.65, 0.65)
                    steer_cmd = steer_rad * 1.0
                    desired = _clamp(1.0 * abs(ey) + 0.10, 0.10, 0.25)
                    ctrl = self._speed_control(
                        base_control, speed, desired,
                        reverse=(gear < 0), steer=steer_cmd,
                        max_throttle=0.35)
                    control = ctrl
                    status = {
                        'state': 'aligning', 'aligned': False,
                        'ex': round(ex, 3), 'ey': round(ey, 3),
                        'eyaw_deg': round(math.degrees(eyaw), 2),
                        'gear': gear, 'steer_deg': round(
                            math.degrees(steer_rad), 1),
                        'center_x': round(center_x, 2),
                        'total_s': round(self.align_total, 2),
                    }
                    if self.align_total > 25.0 and self._park_box_safe(
                            lx, ly, lyaw):
                        self.hold_timer = 0.0
                        self._set_state('holding')

        if self.state == 'holding':
            control = {'throttle': 0.0, 'brake': 1.0, 'steer': 0.0,
                       'reverse': False, 'hand_brake': False}
            if abs(speed) < cfg.max_hold_speed:
                self.hold_timer += max(0.0, float(dt))
            else:
                self.hold_timer = 0.0
            status = {'state': 'holding',
                      'hold_s': round(self.hold_timer, 2),
                      'recovered': bool(monitor_recovered)}
            if (self.hold_timer >= cfg.hold_seconds
                    and monitor_recovered):
                t0 = time.perf_counter()
                if self._make_exit_follower(ego):
                    self._set_state('exiting')
                else:
                    self.retries += 1
                    self.hold_timer = max(0.0, cfg.hold_seconds - 0.5)
                status['exit_plan_wall_s'] = round(
                    time.perf_counter() - t0, 2)

        if self.state == 'exiting':
            if self.follower is None:
                self._set_state('resume_lane')
            else:
                ctrl, fst = self.follower.update(
                    float(ego.x), float(ego.y), float(ego.yaw),
                    speed, float(dt))
                control = ctrl
                status = {'state': 'exiting', 'follower': fst,
                          'plan_wall_s': round(self.plan_wall_s, 2)}
                if fst.get('completed'):
                    self.resume_timer = 0.0
                    self._set_state('resume_lane')

        if self.state == 'resume_lane':
            ctrl, _ = self._lane_follow(
                route_world, ego, route_s, cfg.resume_speed, base_control)
            control = ctrl
            tx, ty, lane_yaw = point_at_route_s(route_world, route_s)
            lat_err = (-(float(ego.x) - tx) * math.sin(lane_yaw)
                       + (float(ego.y) - ty) * math.cos(lane_yaw))
            heading_err = wrap_angle(float(ego.yaw) - lane_yaw)
            lx, _ly, lyaw = self._world_pose_local(ego)
            actor_x = lx + float(self.vehicle.reference_to_center) * math.cos(lyaw)
            lane_ok = (abs(lat_err) < 0.5
                       and abs(heading_err) < math.radians(5.0)
                       and actor_x > 8.0)
            if speed > 0.85 and lane_ok:
                self.resume_timer += max(0.0, float(dt))
            elif self.resume_timer > 0.0:
                self.resume_timer = 0.0
            status = {'state': 'resume_lane',
                      'resume_timer': round(self.resume_timer, 2),
                      'speed': round(speed, 2),
                      'lat_err': round(lat_err, 3),
                      'heading_err_deg': round(math.degrees(heading_err), 2),
                      'actor_x': round(actor_x, 2)}
            if self.resume_timer >= 0.8:
                self._set_state('done')

        if self.state == 'done':
            self.last_telemetry = {'state': 'done',
                                   'history': list(self.state_history)}
            return None, self.last_telemetry

        status['state'] = self.state
        status['history'] = list(self.state_history)
        if self.bay is not None:
            status['bay'] = {
                's': round(self.bay.s_center, 2),
                'l': round(self.bay.l_center, 2),
                'gap': round(self.bay.gap_length, 2),
                'obstacles': len(self.bay.obstacles),
            }
            status['bay_debug'] = self.bay.debug
            status['bay_obstacles'] = [
                [round(b.cx, 2), round(b.cy, 2),
                 round(math.degrees(b.yaw), 1),
                 round(b.hx, 2), round(b.hy, 2)]
                for b in self.bay.obstacles]
        self.last_telemetry = status
        return control, status
