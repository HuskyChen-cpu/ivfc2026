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
    stop_yaw_deg: float = 4.9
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
            stop_yaw_deg=max(1.0, _env_float('IVFC_PARKING_STOP_YAW_DEG', 4.9)),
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
        self._engaged = False
        self._align_phase = 0
        self._align_steps = 0
        self._align_start_along = 0.0

    def _inactive_telemetry(self, reason: str, **extra) -> None:
        telemetry = {
            'enabled': bool(self.config.enabled),
            'active': False,
            'reason': reason,
        }
        telemetry.update(extra)
        self.last_telemetry = telemetry

    def _early_release(self, control: dict, reason: str, *,
                       dt: float = 0.05) -> dict:
        """Update telemetry and avoid dropping back to base throttle.

        Called when a parking task is active but its target/pose becomes
        temporarily invalid.  If the assist was already shaping throttle or
        brake, decay toward coast instead of letting the base policy's high
        throttle leak through (which causes low-speed launch/brake spikes).
        """
        if not self._engaged:
            self.reset()
            self._inactive_telemetry(reason)
            return control
        dt_eff = max(1e-3, min(0.2, float(dt)
                              if math.isfinite(float(dt)) else 0.05))
        out = dict(control or {})
        self._mode = 'coast'
        self._throttle = max(
            0.0, self._throttle
            - min(1.0, 4.0 * dt_eff) * self._throttle)
        if self._brake > 0.02:
            self._brake = max(0.0, self._brake - 2.0 * dt_eff)
            brake = max(0.0, min(1.0, self._brake))
        else:
            self._brake = 0.0
            brake = 0.0
        out['throttle'] = 0.0
        out['brake'] = brake
        self._inactive_telemetry(reason)
        return out

    def _yield_to_safety(self, control: dict, reason: str, **extra) -> dict:
        self.reset()
        self._inactive_telemetry(reason, **extra)
        return control

    def _smooth_speed(self, speed: float, desired: float,
                      throttle_fn, *, dt: float,
                      max_throttle: float = 0.45,
                      max_brake: float = 0.45) -> tuple[float, float]:
        """Hysteresis + first-order actuator smoothing for low-speed approach.

        Uses drive/coast/brake modes: moderate overspeed coasts with zero
        throttle/brake instead of pulsing partial brake at low speed (CARLA
        locks its wheels for even ~0.02 brake below ~2 m/s).  Brake is kept
        for true stops (desired <= 0.01) or large high-speed overspeed.
        """
        speed_mag = abs(float(speed))
        dt_eff = max(1e-3, min(0.2, float(dt)
                              if math.isfinite(float(dt)) else 0.05))
        desired = max(0.0, float(desired))
        brake_overspeed = (
            desired > 0.01
            and speed_mag > desired + 0.45
            and speed_mag > 2.2)
        if desired <= 0.01:
            mode = 'brake'
        elif self._mode == 'drive':
            if brake_overspeed:
                mode = 'brake'
            elif speed_mag > desired + 0.10:
                mode = 'coast'
            else:
                mode = 'drive'
        elif self._mode == 'brake':
            if brake_overspeed:
                mode = 'brake'
            elif speed_mag > desired + 0.10:
                mode = 'coast'
            elif speed_mag <= max(0.0, desired - 0.05):
                mode = 'drive'
            else:
                mode = 'coast'
        else:  # coast (including initial state)
            if brake_overspeed:
                mode = 'brake'
            elif speed_mag <= max(0.0, desired - 0.03):
                mode = 'drive'
            else:
                mode = 'coast'
        self._mode = mode
        if mode == 'drive':
            thr_target = max(0.0, min(max_throttle,
                                      float(throttle_fn(speed_mag, desired))))
            brk_target = 0.0
        elif mode == 'coast':
            thr_target = 0.0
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
        if mode == 'brake':
            self._brake += alpha_b * (brk_target - self._brake)
            self._throttle = max(
                0.0, self._throttle
                - min(1.0, 4.0 * dt_eff) * self._throttle)
            return 0.0, max(0.0, min(1.0, self._brake))
        # Coast/drive never emit residual partial brake.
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
                self._inactive_telemetry(
                    'disabled' if not cfg.enabled else 'no_task')
                return control
            kind = self._task_type(task)
            if 'park' not in kind:
                self.reset()
                self._inactive_telemetry('not_parking')
                return control
            destination = task.get('destination')
            if not isinstance(destination, dict):
                return self._early_release(control, 'no_destination', dt=dt)
            try:
                tx = float(destination['x'])
                ty = float(destination['y'])
            except (KeyError, TypeError, ValueError):
                return self._early_release(
                    control, 'invalid_destination', dt=dt)
            try:
                x, y, yaw = (float(v) for v in pose)
            except (TypeError, ValueError):
                return self._early_release(control, 'invalid_pose', dt=dt)
            if not all(math.isfinite(v) for v in (tx, ty)):
                return self._early_release(
                    control, 'invalid_destination', dt=dt)
            if not all(math.isfinite(v) for v in (x, y, yaw)):
                return self._early_release(control, 'invalid_pose', dt=dt)
            safety = safety if isinstance(safety, dict) else {}
            if safety.get('parking_active'):
                return self._yield_to_safety(
                    control, 'yield_parking_escape')
            dynamic_near = (
                safety.get('obstacle_kind') == 'dynamic'
                and safety.get('obstacle_distance') is not None
                and float(safety['obstacle_distance']) < 6.0)
            # Only yield to a near dynamic obstacle when the safety layer
            # actually took control (applied=True).  Otherwise keep the
            # assist's own balanced low-speed control so the base policy's
            # 0.5-0.75 throttle cannot leak through after a brake release.
            if dynamic_near and bool(safety.get('applied')):
                return self._yield_to_safety(
                    control, 'yield_dynamic',
                    obstacle_distance=round(
                        float(safety['obstacle_distance']), 2))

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
                ex, ey = tx - ax, ty - ay
                actor_distance = math.hypot(ex, ey)
                # Express the remaining error in the instructed bay frame so
                # the final stop keeps the whole footprint inside the slot
                # (not merely inside the 0.8 m scenario radius).
                tyaw = float(target_yaw)
                along_bay = ex * math.cos(tyaw) + ey * math.sin(tyaw)
                cross_bay = -ex * math.sin(tyaw) + ey * math.cos(tyaw)
                inside = (abs(along_bay) <= 0.22
                          and abs(cross_bay) <= 0.10
                          and abs(yaw_err) <= math.radians(2.5))
                # If we stopped/slowed near the bay with the heading still
                # misaligned, a short reverse arc restores yaw instead of
                # freezing a 5-10 deg error at along_bay<=0.  Reverse moves
                # the actor back toward the bay centre while turning.
                if not inside and self._align_phase == 0:
                    if (abs(float(speed)) < 0.15
                            and abs(yaw_err) > math.radians(2.5)
                            and -0.25 <= along_bay <= 0.15
                            and abs(cross_bay) <= 0.20):
                        self._align_phase = 1
                        self._align_steps = 0
                        self._align_start_along = float(along_bay)
                if not inside and self._align_phase in (1, 2):
                    step = int(self._align_steps) + 1
                    if self._align_phase == 1:
                        aligned = abs(yaw_err) <= math.radians(1.8)
                        moved = (along_bay - self._align_start_along >= 0.85)
                        if (aligned or moved or along_bay >= 0.42
                                or step >= 120):
                            self._align_phase = 2
                            step = 1
                        else:
                            self._align_steps = step
                            steer_mag = (
                                0.55 if abs(yaw_err) > math.radians(2.0)
                                else min(0.55, 6.0 * abs(yaw_err)))
                            steer = -math.copysign(steer_mag, yaw_err)
                            spd_mag = abs(float(speed))
                            out['throttle'] = (
                                0.32 if spd_mag < 0.45 else 0.0)
                            out['brake'] = 0.0
                            out['steer'] = steer
                            out['reverse'] = True
                            out['hand_brake'] = False
                            self._engaged = True
                            self.last_telemetry = {
                                'enabled': True, 'active': True,
                                'reason': 'reverse_align',
                                'route_follow': True,
                                'distance': round(distance, 2),
                                'along': round(along, 2),
                                'cross': round(cross, 2),
                                'bay_along': round(along_bay, 2),
                                'bay_cross': round(cross_bay, 2),
                                'yaw_err_deg': round(
                                    math.degrees(yaw_err), 1),
                                'align_phase': 1,
                            }
                            return out
                    if self._align_phase == 2:
                        spd_mag = abs(float(speed))
                        if spd_mag < 0.08 or step >= 15:
                            self._align_phase = 0
                            self._align_steps = 0
                        else:
                            self._align_steps = step
                            out['throttle'] = 0.0
                            out['brake'] = 0.8
                            out['steer'] = 0.0
                            out['reverse'] = False
                            out['hand_brake'] = False
                            self._engaged = True
                            self.last_telemetry = {
                                'enabled': True, 'active': True,
                                'reason': 'reverse_align_stop',
                                'route_follow': True,
                                'distance': round(distance, 2),
                                'along': round(along, 2),
                                'cross': round(cross, 2),
                                'bay_along': round(along_bay, 2),
                                'bay_cross': round(cross_bay, 2),
                                'yaw_err_deg': round(
                                    math.degrees(yaw_err), 1),
                                'align_phase': 2,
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
                else:
                    if along_bay <= 0.0:
                        # Overshot the bay centre: stop instead of driving
                        # away (a pursuit bearing would treat the target
                        # behind as ahead and accelerate around the loop).
                        steer = 0.0
                        desired = 0.0
                    else:
                        if actor_distance <= 0.9:
                            # Final parallel-bay alignment near the centre:
                            # aim directly at the bay centre and kill yaw.
                            by = (ex * math.cos(yaw) + ey * math.sin(yaw))
                            bx = (-ex * math.sin(yaw) + ey * math.cos(yaw))
                            bearing = math.atan2(bx, max(0.20, by))
                            steer = 1.15 * bearing + 1.25 * yaw_err
                            steer = max(-0.6, min(0.6, steer))
                        elif (route_steer is not None
                              and math.isfinite(float(route_steer))):
                            # Keep following the rebuilt route's straight
                            # final section while merging; switching to
                            # direct pursuit too early fights the heading.
                            steer = float(route_steer)
                        else:
                            steer = float(control.get('steer', 0.0) or 0.0)
                        # Taper by remaining along-bay distance (earlier
                        # than 2-D distance) and cap speed when yaw error is
                        # large so heading can converge before the window.
                        yaw_allow = (
                            1.9 if abs(yaw_err) <= math.radians(2.5)
                            else max(0.35, 1.9 - 3.0 * abs(yaw_err)))
                        desired = min(
                            1.9, yaw_allow,
                            max(0.22, 0.65 * math.sqrt(along_bay)))
                    out['steer'] = max(-0.8, min(0.8, steer))
                    thr, brk = self._smooth_speed(
                        speed, desired,
                        lambda v, d: (0.14 + 0.055 * d
                                      + 0.15 * max(0.0, d - v)),
                        dt=dt, max_throttle=0.45, max_brake=0.42)
                    throttle = max(0.0, min(0.45, thr))
                    brake = max(0.0, min(1.0, brk))
                    # CARLA's MKZ has a low-throttle deadband (~0.18 keeps
                    # it at 0.03 m/s).  Only add torque above it at very low
                    # speed while the bay is still ahead; applying this at
                    # speed pins throttle and prevents slowing for the stop.
                    if (brake <= 0.0 and throttle > 0.0
                            and speed < 0.25
                            and actor_distance < 3.2
                            and along_bay > 0.25
                            and actor_distance > 0.30):
                        throttle = max(throttle, 0.32)
                    out['throttle'] = throttle
                    out['brake'] = brake
                    out['reverse'] = False
                    out['hand_brake'] = False
                    reason = 'route_approach'
                self._engaged = True
                self.last_telemetry = {
                    'enabled': True, 'active': True, 'reason': reason,
                    'route_follow': True,
                    'distance': round(distance, 2),
                    'along': round(along, 2),
                    'cross': round(cross, 2),
                    'bay_along': round(along_bay, 2),
                    'bay_cross': round(cross_bay, 2),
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

            self._engaged = True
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
