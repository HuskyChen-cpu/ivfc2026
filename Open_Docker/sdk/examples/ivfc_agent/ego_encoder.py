# -*- coding: utf-8 -*-
"""Compact ego-state feature vector and optional torch encoder.

The 17 features are deliberately small and cheap to compute at 20 Hz.  They
are **not** part of the released AutoMoT checkpoint (AutoMoT's action branch
consumes camera + LiDAR BEV features); they are a hook for a future ego-status
encoder or for the rule backend.  Normalisation constants are fixed here so
training and inference cannot drift apart.

No torch import happens at module import time.  ``EgoMLP`` is a lazy factory
that returns a real ``torch.nn.Module`` only when torch is installed.
"""
from __future__ import annotations

from typing import Any

import numpy as np

from .contracts import EgoState


FEATURE_NAMES = (
    'x_rel',
    'y_rel',
    'z',
    'sin_yaw',
    'cos_yaw',
    'speed',
    'ax',
    'ay',
    'az',
    'gx',
    'gy',
    'gz',
    'yaw_rate',
    'accel',
    'steer_prev',
    'throttle_prev',
    'brake_prev',
)

_IMU_KEYS = ('ax', 'ay', 'az', 'gx', 'gy', 'gz')
_CONTROL_KEYS = ('steer', 'throttle', 'brake')


def _lookup(obj: Any, key: str, default=None):
    """Read a field from a dict or a dataclass-like object."""

    if obj is None:
        return default
    if isinstance(obj, dict):
        return obj.get(key, default)
    return getattr(obj, key, default)


def _raw_float(obj: Any, key: str, default=None):
    """Return a finite float or ``default`` (which may be ``None``)."""

    value = _lookup(obj, key, default)
    try:
        value = float(value)
    except (TypeError, ValueError):
        return default
    return value if np.isfinite(value) else default


def _imu_vector(state: EgoState) -> np.ndarray:
    """Extract ``ax, ay, az, gx, gy, gz`` from whatever the caller supplies.

    ``EgoState`` itself has no raw IMU fields, so the normal path returns
    zeros.  We also accept a duck-typed state with an ``imu`` array/dict or
    direct ``ax..gz`` attributes, which keeps this builder useful when the
    runtime later attaches raw IMU samples.
    """

    out = np.zeros(6, dtype=np.float32)
    imu = _lookup(state, 'imu', None)

    if imu is not None:
        if isinstance(imu, dict):
            for i, key in enumerate(_IMU_KEYS):
                out[i] = _raw_float(imu, key, 0.0) or 0.0
            return out
        if isinstance(imu, (list, tuple, np.ndarray)):
            values = np.asarray(imu, dtype=np.float64).reshape(-1)
            for i in range(min(6, values.size)):
                if np.isfinite(values[i]):
                    out[i] = float(values[i])
            return out
        # Object with ax..gz attributes.
        for i, key in enumerate(_IMU_KEYS):
            out[i] = _raw_float(imu, key, 0.0) or 0.0
        return out

    # No nested IMU object: allow direct fields on the state itself.
    for i, key in enumerate(_IMU_KEYS):
        out[i] = _raw_float(state, key, 0.0) or 0.0
    return out


def _normalise_angle(angle: float) -> float:
    return float(np.arctan2(np.sin(angle), np.cos(angle)))


class EgoFeatureBuilder:
    """Build the fixed 17-element ego feature vector.

    Normalisation (all values then clipped to ``[-5, 5]``)::

        x_rel/50, y_rel/50, z/10, sin(yaw), cos(yaw), speed/20,
        ax/10, ay/10, az/10, gx/2, gy/2, gz/2,
        yaw_rate/2, accel/10,
        steer_prev, throttle_prev, brake_prev
    """

    def __init__(self, origin_xy: tuple[float, float] = (0.0, 0.0)):
        self.origin_xy = (float(origin_xy[0]), float(origin_xy[1]))

    def build(
        self,
        state: EgoState,
        prev_state: EgoState | None = None,
        prev_control: dict | None = None,
    ) -> np.ndarray:
        x = _raw_float(state, 'x', 0.0) or 0.0
        y = _raw_float(state, 'y', 0.0) or 0.0
        z = _raw_float(state, 'z', 0.0) or 0.0
        yaw = _raw_float(state, 'yaw', 0.0) or 0.0
        speed = _raw_float(state, 'speed', 0.0) or 0.0

        yaw_rate = _raw_float(state, 'yaw_rate', None)
        accel = _raw_float(state, 'accel', None)

        # If the fused state does not carry these derivatives, estimate them
        # from the previous state.  This is a fallback only; explicit values
        # always win.
        if prev_state is not None:
            dt = (_raw_float(state, 'timestamp', 0.0) or 0.0) - (
                _raw_float(prev_state, 'timestamp', 0.0) or 0.0
            )
            if dt > 1e-6:
                if yaw_rate is None:
                    prev_yaw = _raw_float(prev_state, 'yaw', 0.0) or 0.0
                    yaw_rate = _normalise_angle(yaw - prev_yaw) / dt
                if accel is None:
                    prev_speed = _raw_float(prev_state, 'speed', 0.0) or 0.0
                    accel = (speed - prev_speed) / dt
        if yaw_rate is None:
            yaw_rate = 0.0
        if accel is None:
            accel = 0.0

        imu = _imu_vector(state)

        control = np.zeros(3, dtype=np.float32)
        for i, key in enumerate(_CONTROL_KEYS):
            control[i] = _raw_float(prev_control, key, 0.0) or 0.0

        features = np.array(
            [
                (x - self.origin_xy[0]) / 50.0,
                (y - self.origin_xy[1]) / 50.0,
                z / 10.0,
                np.sin(yaw),
                np.cos(yaw),
                speed / 20.0,
                imu[0] / 10.0,
                imu[1] / 10.0,
                imu[2] / 10.0,
                imu[3] / 2.0,
                imu[4] / 2.0,
                imu[5] / 2.0,
                yaw_rate / 2.0,
                accel / 10.0,
                control[0],
                control[1],
                control[2],
            ],
            dtype=np.float32,
        )
        # Clip after normalisation so a sensor spike cannot dominate the MLP.
        return np.clip(np.nan_to_num(features, nan=0.0, posinf=0.0, neginf=0.0),
                       -5.0, 5.0).astype(np.float32)


# ---------------------------------------------------------------------------
# Optional torch encoder
# ---------------------------------------------------------------------------
_EGO_MLP_CLASS = None


def _ego_mlp_class():
    """Build the real ``nn.Module`` on first use (torch stays optional)."""

    global _EGO_MLP_CLASS
    if _EGO_MLP_CLASS is not None:
        return _EGO_MLP_CLASS

    try:
        import torch  # noqa: F401  (lazy import by design)
        from torch import nn
    except Exception as exc:  # pragma: no cover - depends on the image
        raise ImportError('EgoMLP requires PyTorch; install torch to use it') from exc

    class _EgoMLPImpl(nn.Module):
        """17 -> 128 -> 256 with GELU activations."""

        def __init__(self):
            super().__init__()
            self.net = nn.Sequential(
                nn.Linear(17, 128),
                nn.GELU(),
                nn.Linear(128, 256),
                nn.GELU(),
            )

        def forward(self, x):
            if x.dim() == 1:
                x = x.unsqueeze(0)
            return self.net(x)

    _EGO_MLP_CLASS = _EgoMLPImpl
    return _EGO_MLP_CLASS


class EgoMLP:
    """Lazy factory for the optional torch ego encoder.

    ``EgoMLP()`` returns a real ``torch.nn.Module`` when torch is installed;
    importing :mod:`ivfc_agent.ego_encoder` never imports torch.
    """

    def __new__(cls, *args, **kwargs):
        return _ego_mlp_class()(*args, **kwargs)


__all__ = [
    'FEATURE_NAMES',
    'EgoFeatureBuilder',
    'EgoMLP',
]
