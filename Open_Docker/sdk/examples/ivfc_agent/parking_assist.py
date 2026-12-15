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
    ) -> dict:
        cfg = self.config
        try:
            if not cfg.enabled or not isinstance(task, dict):
                return control
            kind = self._task_type(task)
            if 'park' not in kind:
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
                    # taper smoothly for the parallel merge/stop.  Stronger
                    # low-speed throttle avoids the weak P-law limit cycle.
                    desired = min(2.2, max(0.25, 0.42 * (actor_distance - 0.45)))
                    if speed < desired - 0.08:
                        out['throttle'] = max(0.0, min(
                            0.75, 0.22 + 0.18 * desired
                            + 0.55 * (desired - speed)))
                        out['brake'] = 0.0
                    elif speed > desired + 0.20:
                        out['throttle'] = 0.0
                        out['brake'] = min(
                            0.8, max(0.15, 0.15 + 0.8 * (speed - desired)))
                    else:
                        out['throttle'] = max(0.0, min(
                            0.55, 0.18 + 0.14 * desired))
                        out['brake'] = 0.0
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
                if speed < desired:
                    out['throttle'] = max(
                        0.0, min(0.35, 0.15 + 0.4 * (desired - speed)))
                    out['brake'] = 0.0
                else:
                    out['throttle'] = 0.0
                    out['brake'] = min(
                        1.0, max(0.15, 0.3 + 2.0 * (speed - desired)))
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
