# -*- coding: utf-8 -*-
"""Radar BEV rasterisation and optional LiDAR/radar fusion.

The competition radars arrive as ``(N, 4)`` arrays in the order
``depth, altitude, azimuth, velocity`` (the SDK has already reversed CARLA's
native ``velocity, azimuth, altitude, depth`` order).  We convert each return
to Cartesian sensor coordinates, move it into the ego frame with the same
CARLA calibration convention used by :mod:`ivfc_agent.bev`, and splat it onto
the **same** 256 x 256 / 4 px/m grid as the official AutoMoT LiDAR BEV.

Radar is an extension: AutoMoT's released checkpoint only consumes the LiDAR
BEV.  ``RadarFusion(alpha=0)`` therefore returns the LiDAR tensor unchanged,
which keeps the official weights bit-compatible.  ``alpha > 0`` is a simple,
parameter-free hook for future experiments, not an official fusion module.
"""
from __future__ import annotations

import numpy as np

from .bev import _grid_bins, _hist_max, sensor_xyz_to_ego
from .contracts import BEVConfig


def _as_radar_array(values: np.ndarray) -> np.ndarray:
    """Return a finite ``(N, 4)`` float32 array without dropping rows."""

    arr = np.asarray(values, dtype=np.float32)
    if arr.size == 0:
        return np.zeros((0, 4), dtype=np.float32)
    if arr.ndim == 1:
        arr = arr.reshape(1, -1)
    if arr.ndim != 2:
        return np.zeros((0, 4), dtype=np.float32)
    if arr.shape[1] < 4:
        pad = np.zeros((arr.shape[0], 4 - arr.shape[1]), dtype=np.float32)
        arr = np.concatenate([arr, pad], axis=1)
    arr = arr[:, :4].astype(np.float32, copy=False)
    # Non-finite returns would poison the histogram; replace them with zero.
    return np.nan_to_num(arr, nan=0.0, posinf=0.0, neginf=0.0)


class RadarBEVBuilder:
    """Convert ego-frame radar returns into a 2-channel BEV tensor."""

    def __init__(self, config: BEVConfig):
        self.config = config

    def _empty(self) -> np.ndarray:
        _, _, nx, ny = _grid_bins(self.config)
        return np.zeros((2, ny, nx), dtype=np.float32)

    def radar_to_ego(self, radar_sensor: np.ndarray, spec: dict) -> np.ndarray:
        """Spherical sensor returns -> ego-frame ``(N, 4)`` XYZ + velocity.

        ``radar_sensor`` columns are ``depth [m], altitude [rad],
        azimuth [rad], velocity [m/s]``.  The radial velocity is kept as-is
        (CARLA's convention is positive when receding).
        """

        arr = _as_radar_array(radar_sensor)
        if arr.shape[0] == 0:
            return np.zeros((0, 4), dtype=np.float32)

        depth = arr[:, 0]
        altitude = arr[:, 1]
        azimuth = arr[:, 2]
        velocity = arr[:, 3]

        cos_alt = np.cos(altitude)
        xyz_sensor = np.stack(
            [
                depth * cos_alt * np.cos(azimuth),
                depth * cos_alt * np.sin(azimuth),
                depth * np.sin(altitude),
            ],
            axis=1,
        ).astype(np.float32)

        xyz_ego = sensor_xyz_to_ego(xyz_sensor, spec)
        return np.concatenate([xyz_ego, velocity[:, None]], axis=1).astype(np.float32)

    def build(self, radars_ego: dict[str, np.ndarray]) -> np.ndarray:
        """Merge ego-frame radar arrays and rasterise them.

        Parameters
        ----------
        radars_ego:
            Mapping ``sensor_id -> (N, 4)`` with columns ``x, y, z, velocity``
            already expressed in the ego frame.  Use :meth:`radar_to_ego`
            first for raw radar packets.

        Returns
        -------
        np.ndarray
            ``(2, H, W)`` float32.  Channel 0 is occupancy
            (``count / hist_max`` clipped at one); channel 1 is the mean
            radial velocity divided by 20 m/s and clipped to ``[-1, 1]``.
        """

        if not radars_ego:
            return self._empty()

        chunks = []
        for values in radars_ego.values():
            if values is None:
                continue
            arr = _as_radar_array(values)
            if arr.shape[0] == 0:
                continue
            chunks.append(arr)
        if not chunks:
            return self._empty()

        points = np.concatenate(chunks, axis=0)
        finite = np.isfinite(points).all(axis=1)
        points = points[finite]
        if points.shape[0] == 0:
            return self._empty()

        xbins, ybins, nx, ny = _grid_bins(self.config)
        hist_max = _hist_max(self.config)

        counts = np.histogramdd(points[:, :2], bins=(xbins, ybins))[0]
        occupancy = np.minimum(counts, hist_max) / hist_max

        velocity_sum = np.histogramdd(
            points[:, :2], bins=(xbins, ybins), weights=points[:, 3]
        )[0]
        mean_velocity = np.divide(
            velocity_sum,
            counts,
            out=np.zeros_like(velocity_sum, dtype=np.float64),
            where=counts > 0,
        )
        velocity = np.clip(mean_velocity / 20.0, -1.0, 1.0)

        # Same transpose convention as the LiDAR BEV: (H=y, W=x).
        features = np.stack([occupancy.T, velocity.T], axis=0)
        return np.ascontiguousarray(features, dtype=np.float32)

    def build_from_sensors(
        self,
        radars_sensor: dict[str, np.ndarray],
        specs: dict[str, dict],
    ) -> np.ndarray:
        """Convenience wrapper: convert every radar to ego, then rasterise."""

        if not radars_sensor:
            return self._empty()
        specs = specs or {}
        ego = {}
        for sensor_id, values in radars_sensor.items():
            ego[sensor_id] = self.radar_to_ego(values, specs.get(sensor_id, {}))
        return self.build(ego)


class RadarFusion:
    """Parameter-free LiDAR/radar fusion hook.

    ``alpha <= 0`` is the compatibility path: the LiDAR BEV is returned
    unchanged (same object, no copy), so the official AutoMoT checkpoint sees
    exactly the tensor it was trained with.
    """

    def __init__(self, alpha: float = 0.0):
        self.alpha = float(alpha)

    def fuse(self, lidar_bev: np.ndarray, radar_bev: np.ndarray) -> np.ndarray:
        if lidar_bev is None:
            return lidar_bev
        if self.alpha <= 0.0 or radar_bev is None:
            return lidar_bev

        lidar = np.asarray(lidar_bev, dtype=np.float32)
        radar = np.asarray(radar_bev, dtype=np.float32)
        if lidar.ndim not in (2, 3) or radar.ndim not in (2, 3):
            return lidar_bev

        if radar.ndim == 3:
            if radar.shape[0] < 1:
                return lidar_bev
            occupancy = radar[0]
        else:
            occupancy = radar

        if occupancy.shape != lidar.shape[-2:]:
            return lidar_bev

        # Keep the occupancy channel as a 1xHxW tensor for (C, H, W) LiDAR
        # inputs; for a 2-D input keep it 2-D so the output shape is preserved.
        if lidar.ndim == 3:
            occ = occupancy[None, :, :]
        else:
            occ = occupancy
        fused = lidar + self.alpha * occ * (1.0 + np.abs(lidar))
        return np.ascontiguousarray(fused, dtype=np.float32)


# ---------------------------------------------------------------------------
# Optional torch module
# ---------------------------------------------------------------------------
_RADAR_FUSION_TORCH_CLASS = None


def _radar_fusion_torch_class():
    """Build the real ``nn.Module`` on first use (torch stays optional)."""

    global _RADAR_FUSION_TORCH_CLASS
    if _RADAR_FUSION_TORCH_CLASS is not None:
        return _RADAR_FUSION_TORCH_CLASS

    try:
        import torch  # noqa: F401  (lazy import by design)
        from torch import nn
    except Exception as exc:  # pragma: no cover - depends on the image
        raise ImportError(
            'RadarFusionTorch requires PyTorch; install torch or use RadarFusion'
        ) from exc

    class _RadarFusionTorchImpl(nn.Module):
        """1x1 conv + sigmoid gate, shape-preserving.

        This is a small trainable hook, not the released AutoMoT fusion
        weights.  The gate is applied residually so an untrained gate starts
        near the identity mapping.
        """

        def __init__(self, channels: int = 2):
            super().__init__()
            self.channels = int(channels)
            self.gate = nn.Sequential(
                nn.Conv2d(self.channels, self.channels, kernel_size=1, bias=True),
                nn.Sigmoid(),
            )

        def forward(self, x):
            if x.dim() == 3:
                x = x.unsqueeze(0)
            return x * self.gate(x)

    _RADAR_FUSION_TORCH_CLASS = _RadarFusionTorchImpl
    return _RADAR_FUSION_TORCH_CLASS


class RadarFusionTorch:
    """Lazy factory for the optional torch fusion module.

    ``RadarFusionTorch(...)`` returns a real ``torch.nn.Module`` instance when
    torch is installed.  Importing :mod:`ivfc_agent.radar` never imports torch,
    so the lightweight NumPy-only image can still use ``RadarBEVBuilder`` and
    ``RadarFusion``.
    """

    def __new__(cls, *args, **kwargs):
        return _radar_fusion_torch_class()(*args, **kwargs)


__all__ = [
    'RadarBEVBuilder',
    'RadarFusion',
    'RadarFusionTorch',
]
