"""Deterministic pure-pursuit follower for the S4 replanned detour route."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

import numpy as np

from .geometry import wrap_angle


@dataclass
class S4FollowConfig:
    wheelbase: float = 2.85
    steer_scale: float = 1.04  # effective wheel angle per control unit ~0.97
    max_speed: float = 4.0
    min_speed: float = 1.8
    lat_accel_max: float = 1.05
    lookahead_base: float = 2.4
    lookahead_gain: float = 0.45
    lookahead_min: float = 2.8
    lookahead_max: float = 5.5
    curvature_window_m: float = 13.0
    goal_tolerance_m: float = 2.0
    # Balanced drive/coast/brake: moderate overspeed coasts instead of
    # pulsing partial brake, which causes a throttle-brake limit cycle and
    # comfort violations in CARLA at low speeds.
    balanced_coast: bool = True
    coast_band: float = 0.12
    brake_overspeed: float = 0.45
    launch_throttle_max: float = 0.48


class S4RouteFollower:
    def __init__(self, config: S4FollowConfig | None = None) -> None:
        self.config = config or S4FollowConfig()
        self.reset()

    def reset(self) -> None:
        self.active = False
        self.route = None
        self.idx = 0
        self.steps = 0
        self.completed = False
        self.last_telemetry: dict[str, Any] = {'active': False}
        self._kappa = np.zeros(0, dtype=np.float64)
        self._arc = np.zeros(0, dtype=np.float64)
        self._mode = 'coast'
        self._throttle = 0.0
        self._brake = 0.0

    def start(self, route: Any, ego: Any) -> bool:
        self.reset()
        try:
            world = np.asarray(route.world, dtype=np.float64)
            arc = np.asarray(route.arc, dtype=np.float64)
            yaws = np.asarray(route.world_yaw, dtype=np.float64)
            if world.shape[0] < 3 or arc.shape[0] != world.shape[0]:
                return False
            self.route = route
            self._arc = arc
            n = world.shape[0]
            kappa = np.zeros(n, dtype=np.float64)
            for i in range(1, n - 1):
                ds = max(0.2, float(arc[i + 1] - arc[i - 1]))
                kappa[i] = abs(float(wrap_angle(
                    float(yaws[i + 1]) - float(yaws[i])))) / ds
            self._kappa = kappa
            proj = route.project_world(float(ego.x), float(ego.y))
            self.idx = int(proj.index) if proj is not None else 0
            self.active = True
            self.completed = False
            self.steps = 0
            self.last_telemetry = {'active': True, 'route_len': float(arc[-1])}
            return True
        except Exception:
            self.reset()
            return False

    def _point_at_s(self, s: float) -> tuple[float, float, float]:
        route = self.route
        world = route.world
        arc = self._arc
        yaws = route.world_yaw
        s = max(0.0, min(float(arc[-1]), float(s)))
        i = int(np.searchsorted(arc, s, side='right') - 1)
        i = max(0, min(i, len(world) - 2))
        d = max(1e-9, float(arc[i + 1] - arc[i]))
        t = (s - float(arc[i])) / d
        x = float(world[i, 0] + t * (world[i + 1, 0] - world[i, 0]))
        y = float(world[i, 1] + t * (world[i + 1, 1] - world[i, 1]))
        yaw = float(yaws[i]) + t * float(
            wrap_angle(float(yaws[i + 1]) - float(yaws[i])))
        return x, y, float(wrap_angle(yaw))

    def _kappa_ahead(self, s: float) -> float:
        if self._kappa.size == 0:
            return 0.0
        s1 = min(float(self._arc[-1]), s + self.config.curvature_window_m)
        i0 = int(np.searchsorted(self._arc, max(0.0, s), side='left'))
        i1 = int(np.searchsorted(self._arc, s1, side='right'))
        i0 = max(0, min(i0, self._kappa.size - 1))
        i1 = max(i0 + 1, min(i1, self._kappa.size))
        return float(np.max(self._kappa[i0:i1])) if i1 > i0 else 0.0

    def update(self, ego: Any, dt: float) -> tuple[dict | None, dict]:
        cfg = self.config
        if not self.active or self.route is None:
            return None, {'active': False}
        self.steps += 1
        proj = self.route.project_world(
            float(ego.x), float(ego.y), hint_index=self.idx)
        if proj is None:
            return None, {'active': False}
        self.idx = int(proj.index)
        s_now = float(proj.s)
        route_len = float(self._arc[-1])
        speed = max(0.0, float(ego.speed))
        if s_now >= route_len - cfg.goal_tolerance_m:
            self.completed = True
            self.active = False
            self.last_telemetry = {
                'active': False, 'completed': True,
                'route_s': round(s_now, 2), 'steps': self.steps}
            return ({'throttle': 0.0, 'brake': 1.0, 'steer': 0.0,
                     'reverse': False, 'hand_brake': False},
                    dict(self.last_telemetry))
        ld = max(cfg.lookahead_min,
                 min(cfg.lookahead_max,
                     cfg.lookahead_base + cfg.lookahead_gain * speed))
        tx, ty, _tyaw = self._point_at_s(s_now + ld)
        c, sn = math.cos(float(ego.yaw)), math.sin(float(ego.yaw))
        dx, dy = tx - float(ego.x), ty - float(ego.y)
        lx = c * dx + sn * dy
        ly = -sn * dx + c * dy
        dist = max(0.5, math.hypot(dx, dy))
        alpha = math.atan2(ly, lx)
        curvature = 2.0 * math.sin(alpha) / dist
        steer_rad = math.atan(cfg.wheelbase * curvature)
        steer = max(-1.0, min(1.0, steer_rad * cfg.steer_scale))
        kappa_ahead = self._kappa_ahead(s_now)
        # Limit lateral acceleration ahead of sharp curves.
        if kappa_ahead > 1e-4:
            curve_speed = math.sqrt(cfg.lat_accel_max / kappa_ahead)
        else:
            curve_speed = cfg.max_speed
        desired = max(cfg.min_speed, min(cfg.max_speed, curve_speed))
        # Comfortable arrival taper: approach the goal tolerance slowly rather
        # than holding max speed until the final hard latch brake.
        remaining = max(0.0, route_len - s_now - cfg.goal_tolerance_m)
        stop_speed = math.sqrt(2.0 * 1.0 * remaining)
        desired = min(desired, stop_speed)
        dt_eff = max(1e-3, min(0.2, float(dt)
                              if math.isfinite(float(dt)) else 0.05))
        if cfg.balanced_coast:
            # Drive/coast/brake with a deadband around desired speed:
            # partial brake is reserved for true stops or large overspeed;
            # moderate overspeed coasts with zero throttle/brake.
            brake_fallback = (
                desired <= 0.01
                or speed > desired + cfg.brake_overspeed)
            if self._mode == 'drive':
                if brake_fallback:
                    mode = 'brake'
                elif speed > desired + cfg.coast_band:
                    mode = 'coast'
                else:
                    mode = 'drive'
            elif self._mode == 'coast':
                if brake_fallback:
                    mode = 'brake'
                elif speed <= max(0.0, desired - 0.03):
                    mode = 'drive'
                else:
                    mode = 'coast'
            else:  # brake (including initial state)
                if brake_fallback:
                    mode = 'brake'
                elif speed <= max(0.0, desired - 0.03):
                    mode = 'drive'
                elif speed > desired + cfg.coast_band:
                    mode = 'coast'
                else:
                    mode = 'coast'
            self._mode = mode
            if mode == 'drive':
                # Balanced feedforward keeps launch acceleration bounded
                # (old 0.18+0.14*desired saturated at 0.58 -> +3 m/s^2).
                thr_target = max(0.0, min(
                    cfg.launch_throttle_max,
                    0.16 + 0.07 * desired
                    + 0.12 * max(0.0, desired - speed)))
                brk_target = 0.0
            elif mode == 'coast':
                thr_target = 0.0
                brk_target = 0.0
            else:
                thr_target = 0.0
                if desired <= 0.01:
                    brk_target = max(0.15, min(0.85, 0.15 + 0.32 * speed))
                else:
                    brk_target = max(0.10, min(
                        0.75, 0.10 + 0.30 * (speed - desired)))
        else:
            # Legacy bang-bang-ish behavior (kept configurable for A/B).
            if desired <= 0.01:
                mode = 'brake'
            elif self._mode == 'drive':
                mode = 'brake' if speed > desired + 0.16 else 'drive'
            elif self._mode == 'brake':
                mode = 'drive' if speed < desired - 0.04 else 'brake'
            else:
                if speed < desired - 0.05:
                    mode = 'drive'
                elif speed > desired + 0.12:
                    mode = 'brake'
                else:
                    mode = 'drive'
            self._mode = mode
            if mode == 'drive':
                if speed < desired + 0.02:
                    thr_target = max(0.0, min(
                        0.58, 0.18 + 0.14 * desired
                        + 0.30 * max(0.0, desired - speed)))
                else:
                    thr_target = min(0.45, 0.16 + 0.05 * desired)
                brk_target = 0.0
            else:
                thr_target = 0.0
                if desired <= 0.01:
                    brk_target = max(0.15, min(0.85, 0.15 + 0.32 * speed))
                else:
                    brk_target = max(0.10, min(
                        0.75, 0.10 + 0.30 * (speed - desired)))
        alpha_thr = min(1.0, dt_eff / (0.28 + dt_eff))
        alpha_brk = min(1.0, dt_eff / (0.22 + dt_eff))
        if mode == 'brake':
            self._brake += alpha_brk * (brk_target - self._brake)
            self._throttle = max(
                0.0, self._throttle
                - min(1.0, 4.0 * dt_eff) * self._throttle)
            throttle = 0.0
            brake = max(0.0, min(0.9, self._brake))
        elif mode == 'coast':
            # Drive/coast must not leak residual partial brake.
            self._brake = 0.0
            self._throttle = 0.0
            throttle = 0.0
            brake = 0.0
        else:
            if self._brake > 0.02:
                self._brake = max(0.0, self._brake - 2.5 * dt_eff)
                throttle = 0.0
                brake = max(0.0, min(0.9, self._brake))
            else:
                self._brake = 0.0
                self._throttle += alpha_thr * (thr_target - self._throttle)
                thr_ceiling = (cfg.launch_throttle_max
                               if cfg.balanced_coast else 0.58)
                throttle = max(0.0, min(thr_ceiling, self._throttle))
                brake = 0.0
        ctrl = {'throttle': float(throttle), 'brake': float(brake),
                'steer': float(steer), 'reverse': False,
                'hand_brake': False}
        self.last_telemetry = {
            'active': True, 'mode': mode, 'route_s': round(s_now, 2),
            'route_len': round(route_len, 1),
            'desired_speed': round(desired, 2),
            'kappa_ahead': round(kappa_ahead, 4),
            'lookahead': round(ld, 2), 'steer': round(steer, 3),
            'completed': False, 'steps': self.steps,
        }
        return ctrl, dict(self.last_telemetry)


__all__ = ['S4FollowConfig', 'S4RouteFollower']
