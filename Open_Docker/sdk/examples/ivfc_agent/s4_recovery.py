"""S4 late-evidence recovery: reverse to a pre-junction staging point.

The S4 fog hides the closure until ~95m away, often after the legal detour
junction has been passed.  When field evidence appears, this helper drives
the car backward along the original route lane to a staging point shortly
before the nominal/detour divergence, then hands control back so the
replanned route can be followed forward through the detour.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

import numpy as np

from .parallel_park import PathPoint, VehicleSpec
from .s9_controller import FollowerConfig, PathFollower
from .s9_parking import point_at_route_s


@dataclass
class S4RecoveryConfig:
    staging_margin_m: float = 18.0
    reverse_speed: float = 1.8
    point_step_m: float = 0.5
    stop_threshold: float = 0.18


class S4RecoveryController:
    def __init__(self, config: S4RecoveryConfig | None = None) -> None:
        self.config = config or S4RecoveryConfig()
        self.vehicle = VehicleSpec()
        self.reset()

    def reset(self) -> None:
        self.state = 'idle'
        self.follower: PathFollower | None = None
        self.staging_s = 0.0
        self.start_s = 0.0
        self._brake_cmd = 0.0
        self.last_telemetry: dict[str, Any] = {'state': 'idle'}

    @property
    def active(self) -> bool:
        return self.state in ('braking', 'reversing', 'replan_ready')

    def start(self, ego: Any, route_world: np.ndarray,
              staging_s: float, current_s: float | None = None) -> bool:
        self.reset()
        world = np.asarray(route_world, dtype=np.float64)
        if world.ndim != 2 or world.shape[0] < 2:
            return False
        if current_s is None:
            current_s = float(getattr(ego, 'route_s', 0.0) or 0.0)
        current_s = float(current_s)
        self.start_s = current_s
        self.staging_s = float(staging_s)
        if current_s <= self.staging_s + 1.0:
            self.state = 'replan_ready'
            self.last_telemetry = {'state': self.state,
                                   'start_s': current_s,
                                   'staging_s': self.staging_s}
            return True
        step = max(0.2, float(self.config.point_step_m))
        pts: list[PathPoint] = []
        _, _, yaw0 = point_at_route_s(world, current_s)
        pts.append(PathPoint(float(ego.x), float(ego.y), yaw0, -1, 0.0))
        s = current_s - step
        while s > self.staging_s + 0.05:
            x, y, yaw = point_at_route_s(world, s)
            pts.append(PathPoint(float(x), float(y), float(yaw), -1, 0.0))
            s -= step
        x, y, yaw = point_at_route_s(world, self.staging_s)
        pts.append(PathPoint(float(x), float(y), float(yaw), -1, 0.0))
        if len(pts) < 3:
            self.state = 'replan_ready'
            return True
        fcfg = FollowerConfig(
            max_speed=float(self.config.reverse_speed),
            min_speed=0.30,
            stop_ramp_dist=1.2,
            stop_distance=0.20,
            gear_stop_distance=0.40,
            k_cte=1.0, k_yaw=1.5,
            balanced_coast=True)
        self.follower = PathFollower(pts, fcfg, self.vehicle)
        self.state = 'braking'
        self.last_telemetry = {
            'state': self.state, 'start_s': round(current_s, 2),
            'staging_s': round(self.staging_s, 2),
            'points': len(pts),
        }
        return True

    def stop(self) -> None:
        self.reset()

    def update(self, ego: Any, dt: float) -> tuple[dict | None, dict]:
        cfg = self.config
        if self.state == 'idle':
            return None, {'state': 'idle'}
        if self.state == 'braking':
            speed = abs(float(ego.speed))
            if speed < cfg.stop_threshold:
                self.state = 'reversing'
            dt_eff = max(1e-3, min(0.2, float(dt)
                                  if math.isfinite(float(dt)) else 0.05))
            target = max(0.12, min(0.55, 0.12 + 0.18 * speed))
            step = 1.2 * dt_eff
            self._brake_cmd += max(-step, min(step,
                                              target - self._brake_cmd))
            brake = max(0.0, min(1.0, self._brake_cmd))
            return ({'throttle': 0.0, 'brake': brake, 'steer': 0.0,
                     'reverse': False, 'hand_brake': False},
                    {'state': 'braking',
                     'speed': round(float(ego.speed), 2),
                     'brake': round(brake, 3)})
        if self.state == 'reversing' and self.follower is not None:
            ctrl, fst = self.follower.update(
                float(ego.x), float(ego.y), float(ego.yaw),
                float(ego.speed), float(dt))
            if fst.get('completed'):
                self.state = 'replan_ready'
                return ({'throttle': 0.0, 'brake': 1.0, 'steer': 0.0,
                         'reverse': False, 'hand_brake': False},
                        {'state': 'replan_ready',
                         'follower': fst})
            return ctrl, {'state': 'reversing', 'follower': fst}
        if self.state == 'replan_ready':
            return ({'throttle': 0.0, 'brake': 1.0, 'steer': 0.0,
                     'reverse': False, 'hand_brake': False},
                    {'state': 'replan_ready'})
        return None, {'state': self.state}


__all__ = ['S4RecoveryConfig', 'S4RecoveryController']
