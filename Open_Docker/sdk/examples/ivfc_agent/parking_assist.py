"""Low-speed parking assist for the published parking task.

The driving model gets the ego close to the bay but stops at ~half of the
parking-completion metric.  This module only takes over in the last few
metres of a ``park_at_destination`` / ``find_legal_parking_space`` task:

* uses the public ``task.destination`` (no private evaluator data);
* aligns to the route's terminal heading, which is the bay direction;
* caps speed at ~1.2 m/s and stops inside a small along/cross/yaw window;
* yields to dynamic safety overrides and to the official ParkingEscape.

It is off by default (``IVFC_PARKING_ASSIST=1`` for A/B) and never changes
the five-field control contract.
"""

from __future__ import annotations

import math
import os
from dataclasses import dataclass


def _env_bool(name: str, default: bool) -> bool:
    raw = os.environ.get(name)
    if raw is None or raw == '':
        return default
    return str(raw).strip().lower() in ('1', 'true', 'yes', 'on')


def _env_float(name: str, default: float) -> float:
    try:
        value = float(os.environ.get(name, '') or default)
    except (TypeError, ValueError):
        return default
    return value if math.isfinite(value) else default


def _wrap(angle: float) -> float:
    return (angle + math.pi) % (2.0 * math.pi) - math.pi


@dataclass
class ParkingConfig:
    enabled: bool = False
    activate_distance: float = 25.0
    stop_along: float = 0.65
    stop_cross: float = 0.30
    stop_yaw_deg: float = 4.5
    max_speed: float = 1.2
    allow_reverse: bool = False

    @classmethod
    def from_env(cls) -> 'ParkingConfig':
        return cls(
            enabled=_env_bool('IVFC_PARKING_ASSIST', False),
            activate_distance=max(
                5.0, _env_float('IVFC_PARKING_ACTIVATE_M', 25.0)),
            stop_along=max(0.2, _env_float('IVFC_PARKING_STOP_ALONG_M', 0.65)),
            stop_cross=max(0.1, _env_float('IVFC_PARKING_STOP_CROSS_M', 0.30)),
            stop_yaw_deg=max(1.0, _env_float('IVFC_PARKING_STOP_YAW_DEG', 4.5)),
            max_speed=max(0.3, _env_float('IVFC_PARKING_MAX_SPEED', 1.2)),
            allow_reverse=_env_bool('IVFC_PARKING_ALLOW_REVERSE', False),
        )


class ParkingAssist:
    def __init__(self, config: ParkingConfig | None = None) -> None:
        self.config = config or ParkingConfig.from_env()
        self.last_telemetry: dict = {'enabled': self.config.enabled}
        self.reset()

    def reset(self) -> None:
        self._mode = 'coast'
        self._throttle = 0.0
        self._brake = 0.0

    def _smooth_speed(self, speed: float, desired: float,
                      throttle_fn, *, dt: float,
                      max_throttle: float = 0.75,
                      max_brake: float = 0.45) -> tuple[float, float]:
        """Hysteresis + first-order actuator smoothing for low-speed approach."""
        speed_mag = abs(float(speed))
        dt_eff = max(1e-3, min(0.2, float(dt)
                              if math.isfinite(float(dt)) else 0.05))
        if desired <= 0.01:
            mode = 'brake'
        elif self._mode == 'drive':
            mode = 'brake' if speed_mag > desired + 0.20 else 'drive'
        elif self._mode == 'brake':
            mode = 'drive' if speed_mag < desired - 0.05 else 'brake'
        else:
            if speed_mag < desired - 0.04:
                mode = 'drive'
            elif speed_mag > desired + 0.12:
                mode = 'brake'
            else:
                mode = 'drive'
        self._mode = mode
        if mode == 'drive':
            thr_target = max(0.0, min(max_throttle,
                                      float(throttle_fn(speed_mag, desired))))
            brk_target = 0.0
        else:
            thr_target = 0.0
            if desired <= 0.01:
                brk_target = max(0.16, min(0.85, 0.16 + 0.45 * speed_mag))
            else:
                brk_target = max(0.08, min(max_brake,
                                           0.08 + 0.25 * (
                                               speed_mag - desired)))
        alpha_t = min(1.0, dt_eff / (0.25 + dt_eff))
        alpha_b = min(1.0, dt_eff / (0.28 + dt_eff))
        if brk_target > 0.0:
            self._brake += alpha_b * (brk_target - self._brake)
            self._throttle = max(
                0.0, self._throttle
                - min(1.0, 4.0 * dt_eff) * self._throttle)
            return 0.0, max(0.0, min(1.0, self._brake))
        if self._brake > 0.02:
            self._brake = max(0.0, self._brake - 2.0 * dt_eff)
            return 0.0, max(0.0, min(1.0, self._brake))
        self._brake = 0.0
        self._throttle += alpha_t * (thr_target - self._throttle)
        return max(0.0, min(1.0, self._throttle)), 0.0

    @staticmethod
    def _task_type(task: dict) -> str:
        return str(task.get('type') or '').lower()

    def apply(
        self,
        control: dict,
        task: dict | None,
        pose: tuple[float, float, float],
        target_yaw: float,
        speed: float,
        safety: dict | None = None,
        *,
        route_follow: bool = False,
        route_steer: float | None = None,
        dt: float = 0.05,
    ) -> dict:
        cfg = self.config
        try:
            if not cfg.enabled or not isinstance(task, dict):
                self.reset()
                return control
            kind = self._task_type(task)
            if 'park' not in kind:
                self.reset()
                return control
            destination = task.get('destination')
            if not isinstance(destination, dict):
                return control
            try:
                tx = float(destination['x'])
                ty = float(destination['y'])
                x, y, yaw = (float(v) for v in pose)
            except (KeyError, TypeError, ValueError):
                return control
            if not all(math.isfinite(v) for v in (tx, ty, x, y, yaw)):
                return control
            safety = safety if isinstance(safety, dict) else {}
            if safety.get('parking_active'):
                return control
            if (safety.get('obstacle_kind') == 'dynamic'
                    and safety.get('obstacle_distance') is not None
                    and float(safety['obstacle_distance']) < 6.0):
                return control

            dx, dy = tx - x, ty - y
            distance = math.hypot(dx, dy)
            if distance > cfg.activate_distance:
                self.reset()
                self.last_telemetry = {
                    'enabled': True, 'active': False,
                    'reason': 'far', 'distance': round(distance, 2),
                }
                return control

            along = dx * math.cos(yaw) + dy * math.sin(yaw)
            cross = -dx * math.sin(yaw) + dy * math.cos(yaw)
            yaw_err = _wrap(float(target_yaw) - yaw)
            inside = (abs(along) <= cfg.stop_along
                      and abs(cross) <= cfg.stop_cross
                      and abs(yaw_err) <= math.radians(cfg.stop_yaw_deg))
            out = dict(control or {})
            if route_follow:
                # Scene6 redirected explicit parallel bay (beyond P0):
                # keep the controller's route-following steer and slow/stop
                # by 2-D distance to the instructed destination.  Direct
                # steering from 25 m would cut across parked boundary cars.
                # GNSS is mounted 1.3936 m behind the actor origin.
                ax = x + 1.3936 * math.cos(yaw)
                ay = y + 1.3936 * math.sin(yaw)
                actor_distance = math.hypot(tx - ax, ty - ay)
                inside = (actor_distance <= 0.68
                          and abs(yaw_err) <= math.radians(cfg.stop_yaw_deg))
                if inside:
                    self.reset()
                    out['throttle'] = 0.0
                    out['brake'] = 1.0
                    out['steer'] = 0.0
                    out['reverse'] = False
                    out['hand_brake'] = False
                    reason = 'parked'
                else:
                    if (route_steer is not None
                            and math.isfinite(float(route_steer))):
                        steer = float(route_steer)
                    else:
                        steer = float(control.get('steer', 0.0) or 0.0)
                    out['steer'] = max(-0.8, min(0.8, steer))
                    # Cruise down the open lane at a useful speed, then
                    # taper smoothly for the parallel merge/stop.  Use a
                    # hysteresis + smoothed low-speed controller to avoid
                    # throttle/brake bang-bang and hard longitudinal pulses.
                    desired = min(1.9, max(0.22,
                                           0.42 * (actor_distance - 0.45)))
                    thr, brk = self._smooth_speed(
                        speed, desired,
                        lambda v, d: (0.20 + 0.10 * d
                                      + 0.32 * max(0.0, d - v)),
                        dt=dt, max_throttle=0.62, max_brake=0.42)
                    out['throttle'] = max(0.0, min(0.62, thr))
                    out['brake'] = max(0.0, min(1.0, brk))
                    out['reverse'] = False
                    out['hand_brake'] = False
                    reason = 'route_approach'
                self.last_telemetry = {
                    'enabled': True, 'active': True, 'reason': reason,
                    'route_follow': True,
                    'distance': round(distance, 2),
                    'along': round(along, 2),
                    'cross': round(cross, 2),
                    'yaw_err_deg': round(math.degrees(yaw_err), 1),
                }
                return out
            if inside:
                self.reset()
                out['throttle'] = 0.0
                out['brake'] = 1.0
                out['steer'] = 0.0
                out['reverse'] = False
                out['hand_brake'] = False
                reason = 'parked'
            elif along < -0.20 and cfg.allow_reverse:
                out['reverse'] = True
                out['steer'] = 0.0
                out['brake'] = 0.0
                out['throttle'] = 0.20 if speed > -0.25 else 0.0
                out['hand_brake'] = False
                reason = 'reverse'
            else:
                steer = 0.6 * cross + 1.5 * yaw_err
                out['steer'] = max(-0.8, min(0.8, steer))
                desired = min(
                    cfg.max_speed,
                    max(0.12, (max(along, 0.0) - 0.35) * 0.8))
                thr, brk = self._smooth_speed(
                    speed, desired,
                    lambda v, d: (0.15 + 0.30 * max(0.0, d - v)),
                    dt=dt, max_throttle=0.35, max_brake=0.50)
                out['throttle'] = max(0.0, min(0.35, thr))
                out['brake'] = max(0.0, min(1.0, brk))
                out['reverse'] = False
                out['hand_brake'] = False
                reason = 'approach'

            self.last_telemetry = {
                'enabled': True, 'active': True, 'reason': reason,
                'distance': round(distance, 2),
                'along': round(along, 2),
                'cross': round(cross, 2),
                'yaw_err_deg': round(math.degrees(yaw_err), 1),
            }
            return out
        except Exception as exc:  # noqa: BLE001 - never break Step
            self.last_telemetry = {
                'enabled': cfg.enabled, 'active': False,
                'reason': 'error:%s' % type(exc).__name__,
            }
            return control


__all__ = ['ParkingAssist', 'ParkingConfig']
