# -*- coding: utf-8 -*-
"""自车状态融合。

优先级：

1. ``yaw``：``compass - pi/2``（AutoMoT 官方 ``preprocess_compass``），
   NaN 时回退到路线切向或上一帧，做 0.25 系数低通抑制抖动；
2. 位置：GPS 有效时用路线投影给出世界坐标；失效时用 ``speed/yaw`` 做
   航位推算，保证短时 GPS 故障不会让轨迹控制崩溃；
3. 速度：原始 speed 低通；加速度优先取 IMU 的前向加速度 ``imu[0]``。

:meth:`features` 生成固定 17 维 ego 特征，布局与 ``ego_encoder.py`` 一致。
"""
from __future__ import annotations

import math
import traceback
from typing import Any

import numpy as np

from .contracts import EgoState, Observation
from .ego_encoder import EgoFeatureBuilder
from .geometry import wrap_angle
from .route import RouteTracker
from .ukf import UKF4D, UKF6D


_YAW_ALPHA = 0.25
_SPEED_ALPHA = 0.35


def _finite(value: Any, default: float = 0.0) -> float:
    try:
        out = float(value)
    except (TypeError, ValueError):
        return default
    return out if math.isfinite(out) else default


class EgoStateEstimator:
    """逐帧融合 GPS / IMU / speed 的轻量状态估计器。"""

    def __init__(self, settings, route_tracker: RouteTracker):
        self.settings = settings
        self.route = route_tracker
        self._feature_builder = EgoFeatureBuilder(origin_xy=route_tracker.start_xy)
        self.reset()

    @staticmethod
    def _normalized_mode(settings) -> str:
        mode = str(getattr(settings, 'drift_mode', 'raw') or 'raw').strip().lower()
        if mode == 'raw' and getattr(settings, 'use_ukf', False):
            mode = 'ukf'
        if mode not in ('raw', 'ukf', 'ukf_map', 'ukf_bias', 'ukf_bias_map', 'blend'):
            mode = 'raw'
        return mode

    def _build_ukf(self, mode: str):
        if mode in ('ukf', 'ukf_map'):
            return UKF4D()
        if mode in ('ukf_bias', 'ukf_bias_map'):
            return UKF6D()
        return None

    def set_drift_mode(self, mode: str) -> None:
        """Switch estimator mode in place without losing route progress."""
        mode = str(mode or 'raw').strip().lower()
        if mode not in ('raw', 'ukf', 'ukf_map', 'ukf_bias', 'ukf_bias_map', 'blend'):
            mode = 'raw'
        self.drift_mode = mode
        self._state = None
        self._yaw = None
        self._speed = 0.0
        self._last_map_offset = None
        self._ukf = self._build_ukf(mode)
        self._prev_raw_gps_world = None

    def reset(self) -> None:
        self._state: EgoState | None = None
        self._yaw: float | None = None
        self._speed: float = 0.0
        # 漂移处理模式：raw/ukf/ukf_map/ukf_bias/ukf_bias_map/blend。
        # 兼容旧的 IVFC_USE_UKF=1：mode=raw 时自动切到官方 4D UKF。
        mode = self._normalized_mode(self.settings)
        self.drift_mode = mode
        self._gps_gate_chi2 = float(getattr(self.settings, 'gps_gate_chi2', 0.0) or 0.0)
        self._gps_gate_inflate = max(
            1.0, float(getattr(self.settings, 'gps_gate_inflate', 10.0) or 10.0))
        self._map_sigma_m = max(
            1e-3, float(getattr(self.settings, 'map_sigma_m', 0.30) or 0.30))
        self._map_gate_m = max(
            0.0, float(getattr(self.settings, 'map_gate_m', 3.0) or 3.0))
        self._map_gate_chi2 = float(
            getattr(self.settings, 'map_gate_chi2', 0.0) or 0.0)
        self._last_map_offset: float | None = None
        self._prev_raw_gps_world: tuple[float, float] | None = None
        self._ukf = self._build_ukf(mode)
        self.route.reset()

    # ------------------------------------------------------------------
    # 主入口
    # ------------------------------------------------------------------
    def update(
        self,
        obs: Observation,
        route_tracker: RouteTracker | None = None,
        control: dict | None = None,
    ) -> EgoState:
        route = route_tracker or self.route
        now = float(obs.simulation_time)
        dt = max(1e-3, _finite(obs.dt, 0.05))

        # ---- 朝向 ----
        raw_yaw = None
        if obs.imu is not None and obs.imu.size >= 7:
            compass = _finite(obs.imu[6], float('nan'))
            if math.isfinite(compass):
                raw_yaw = wrap_angle(compass - math.pi / 2.0)
        if raw_yaw is None:
            proj = route.project_world(
                self._state.x, self._state.y) if self._state is not None else None
            raw_yaw = proj.tangent_yaw if proj is not None else (
                self._yaw if self._yaw is not None else 0.0)
        yaw_measurement = raw_yaw
        if self._ukf is None:
            if self._yaw is None:
                self._yaw = raw_yaw
            else:
                self._yaw += _YAW_ALPHA * wrap_angle(raw_yaw - self._yaw)
            self._yaw = wrap_angle(self._yaw)

        # ---- 速度 / 加速度 ----
        speed_raw = max(0.0, _finite(obs.speed, 0.0))
        if self._ukf is None:
            self._speed += _SPEED_ALPHA * (speed_raw - self._speed)
        speed = max(0.0, self._speed)
        ax = _finite(obs.imu[0], 0.0) if obs.imu is not None and obs.imu.size >= 1 else 0.0
        gz = _finite(obs.imu[5], 0.0) if obs.imu is not None and obs.imu.size >= 6 else 0.0
        if self._state is not None and dt > 0:
            accel_fallback = (speed - self._state.speed) / dt
            yaw_rate_fallback = wrap_angle(self._yaw - self._state.yaw) / dt
        else:
            accel_fallback, yaw_rate_fallback = 0.0, 0.0
        accel = ax if abs(ax) > 1e-6 else accel_fallback
        yaw_rate = gz if abs(gz) > 1e-6 else yaw_rate_fallback

        # ---- 位置 ----
        x, y, z = 0.0, 0.0, 0.0
        route_index, route_s = 0, 0.0
        gps_array = None
        valid = False
        proj = None
        raw_x = raw_y = None
        bias_x = bias_y = 0.0
        if obs.gps_valid and obs.gps is not None:
            proj = route.project_gps(obs.gps)
        if proj is not None:
            # 用 GPS 的真实世界坐标做 ego 位姿（保留横向偏差）；
            # proj.x/y 是吸附到路线折线的点，仅用于 s/index/command。
            raw_x = getattr(proj, 'raw_x', None)
            raw_y = getattr(proj, 'raw_y', None)
            if raw_x is not None and raw_y is not None:
                x, y = float(raw_x), float(raw_y)
            else:
                x, y = proj.x, proj.y  # 旧调用方/单样本路线的回退
            z = _finite(obs.gps[2], 0.0) if obs.gps.size >= 3 else 0.0
            route_index, route_s = proj.index, proj.s
            valid = True
            gps_array = obs.gps.copy()
        elif self._state is not None:
            # 航位推算：一小段时间内保持位置连续。注意 state.valid 表示
            # 上一帧是否有 GPS，而不是状态是否可用；GPS 持续失效时必须在
            # 上一帧推算位置的基础上继续积分，不能回退到路线起点。
            x = self._state.x + speed * math.cos(self._yaw) * dt
            y = self._state.y + speed * math.sin(self._yaw) * dt
            z = self._state.z
            route_index, route_s = self._state.route_index, self._state.route_s
            xproj = route.project_world(x, y, hint_index=route_index)
            if xproj is not None:
                route_index, route_s = xproj.index, xproj.s
            valid = False
        else:
            # 首帧且 GPS 无效：从路线起点开始，避免坐标跳到 (0,0) 之外。
            x, y = route.start_xy
            valid = False

        if self._ukf is not None:
            # 官方范式：每次先用上一帧控制量 predict，再用当帧 GPS/罗盘/速度计 update。
            # GPS 失效时只 predict（航位推算），不把过期观测当真值。
            self._ukf.dt = dt
            # Final S7 drift ends abruptly when the event leaves the route.
            # A raw-GPS jump much larger than one frame of motion means the
            # injected offset was removed; clear biased state by reinitialising
            # the filter on the true measurement instead of carrying a stale
            # bias down the remaining long route.
            reset_after_jump = False
            if (valid and raw_x is not None and raw_y is not None
                    and isinstance(self._ukf, UKF6D)
                    and self._ukf.initialized
                    and self._prev_raw_gps_world is not None):
                px, py = self._prev_raw_gps_world
                raw_dx = float(raw_x) - px
                raw_dy = float(raw_y) - py
                cy, sy = math.cos(float(yaw_measurement)), math.sin(float(yaw_measurement))
                fwd_delta = raw_dx * cy + raw_dy * sy
                lat_delta = -raw_dx * sy + raw_dy * cy
                # S7 drift ramps smoothly while injected and shifts mostly
                # laterally (0.5-4 m depending on level); removal snaps raw
                # GPS sideways/backwards in one frame.  Ignore ordinary
                # longitudinal motion (and synthetic forward-only GPS jumps).
                if (abs(lat_delta) > 0.30
                        or fwd_delta < speed * dt - 0.35):
                    reset_after_jump = True
            if valid and raw_x is not None and raw_y is not None:
                self._prev_raw_gps_world = (float(raw_x), float(raw_y))
            measurement = np.array([x, y, yaw_measurement, speed_raw], dtype=float)
            if reset_after_jump:
                self._ukf = UKF6D()
                self._ukf.dt = dt
                self._ukf.initialize(measurement)
                x, y = float(measurement[0]), float(measurement[1])
                self._yaw = wrap_angle(float(measurement[2]))
                self._speed = max(0.0, float(measurement[3]))
                speed = self._speed
            elif valid:
                if not self._ukf.initialized:
                    self._ukf.initialize(measurement)
                else:
                    self._ukf.predict(control)
                    if isinstance(self._ukf, UKF6D):
                        # 6D：GPS 观测 h(s)=[x+b_x, y+b_y, yaw, speed]；
                        # 慢漂移由 b_x/b_y 吸收，配合地图观测使其可观测。
                        self._ukf.update_gps(
                            measurement,
                            gate_chi2=(self._gps_gate_chi2 or None),
                            inflate=self._gps_gate_inflate)
                    else:
                        self._ukf.update(measurement)
                    if self.drift_mode in ('ukf_map', 'ukf_bias_map'):
                        self._apply_map_update(
                            route, proj,
                            float(self._ukf.x[0]), float(self._ukf.x[1]))
            elif self._ukf.initialized:
                self._ukf.predict(control)
            if self._ukf.initialized:
                x, y = float(self._ukf.x[0]), float(self._ukf.x[1])
                yaw_fused = float(self._ukf.x[2])
                speed_fused = float(self._ukf.x[3])
                self._yaw = wrap_angle(yaw_fused)
                self._speed = max(0.0, speed_fused)
                speed = self._speed
                if isinstance(self._ukf, UKF6D):
                    bias_x = float(self._ukf.x[4])
                    bias_y = float(self._ukf.x[5])
                xproj = route.project_world(x, y, hint_index=route_index)
                if xproj is not None:
                    route_index, route_s = xproj.index, xproj.s

        state = EgoState(
            x=float(x), y=float(y), z=float(z),
            yaw=float(self._yaw), speed=float(speed),
            yaw_rate=float(yaw_rate), accel=float(accel),
            timestamp=now, valid=bool(valid),
            route_index=int(route_index), route_s=float(route_s),
            gps=gps_array,
        )
        # 附加原始 IMU / 控制量，供 17 维 ego 特征使用（dataclass 允许动态属性）。
        state.imu = obs.imu.copy() if obs.imu is not None else None
        state.ax = accel
        state.ay = _finite(obs.imu[1], 0.0) if obs.imu is not None and obs.imu.size >= 2 else 0.0
        state.az = _finite(obs.imu[2], 0.0) if obs.imu is not None and obs.imu.size >= 3 else 0.0
        state.drift_debug = {
            'mode': self.drift_mode,
            'gps_xy': ([float(raw_x), float(raw_y)]
                       if raw_x is not None and raw_y is not None else None),
            'fused_xy': [float(x), float(y)],
            'bias_xy': [float(bias_x), float(bias_y)],
            'gps_mahalanobis': (
                float(getattr(self._ukf, 'last_gps_mahalanobis', 0.0))
                if self._ukf is not None else None),
            'gps_gated': (
                bool(getattr(self._ukf, 'last_gps_gated', False))
                if self._ukf is not None else None),
            'map_used': (
                bool(getattr(self._ukf, 'last_map_used', False))
                if self._ukf is not None else None),
            'map_offset': self._last_map_offset,
            'map_mahalanobis': (
                float(getattr(self._ukf, 'last_map_mahalanobis', 0.0))
                if self._ukf is not None else None),
        }
        self._state = state
        return state

    def _apply_map_update(self, route: RouteTracker, proj, x: float,
                          y: float) -> float | None:
        """路线横向地图观测：仅在 LANEFOLLOW 且偏移不超门限时使用。

        地图观测的期望值是 0（车道中心），R 由 ``map_sigma_m`` 控制。
        只有 6D 偏置状态才能把“GPS 说偏了、地图说在车道内”的差异
        吸收进 b_x/b_y；4D 模式只把 x/y 拉回车道。
        """
        self._last_map_offset = None
        if proj is None or self._ukf is None:
            return None
        try:
            command = str(getattr(proj, 'command', '')).strip().upper()
            if command and command != 'LANEFOLLOW':
                return None
            right = (-math.sin(float(proj.tangent_yaw)),
                     math.cos(float(proj.tangent_yaw)))
            lat = ((float(x) - float(proj.x)) * right[0]
                   + (float(y) - float(proj.y)) * right[1])
            self._last_map_offset = float(lat)
            if abs(lat) > self._map_gate_m:
                return None
            hint = int(getattr(proj, 'index', 0))
            saved_hint = getattr(route, '_last_index', hint)

            def _map_fn(state) -> float:
                p = route.project_world(
                    float(state[0]), float(state[1]), hint_index=hint)
                if p is None:
                    return float('nan')
                cmd = str(getattr(p, 'command', '')).strip().upper()
                if cmd and cmd != 'LANEFOLLOW':
                    return float('nan')
                rr = (-math.sin(float(p.tangent_yaw)),
                      math.cos(float(p.tangent_yaw)))
                return ((float(state[0]) - float(p.x)) * rr[0]
                        + (float(state[1]) - float(p.y)) * rr[1])

            try:
                self._ukf.update_map(
                    _map_fn, z=0.0,
                    r=float(self._map_sigma_m) ** 2,
                    gate_chi2=(self._map_gate_chi2 or None),
                    inflate=self._gps_gate_inflate)
            finally:
                route._last_index = saved_hint
        except Exception:
            traceback.print_exc()
        return self._last_map_offset

    def features(
        self,
        state: EgoState,
        prev_state: EgoState | None = None,
        prev_control: dict | None = None,
    ) -> np.ndarray:
        """生成 17 维 ego 特征（形状固定、数值有限）。"""
        return self._feature_builder.build(state, prev_state, prev_control)


__all__ = ['EgoStateEstimator']
