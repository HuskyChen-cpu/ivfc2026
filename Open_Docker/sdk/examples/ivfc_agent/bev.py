# -*- coding: utf-8 -*-
"""LiDAR bird's-eye-view (BEV) rasterisation.

The grid and the histogram normalisation intentionally mirror AutoMoT's
official LiDAR preprocessing (``lidar_to_histogram_features`` in
``leaderboard/team_code/bev_data_utils.py`` and
``BEVEncoderBackbone.lidar_to_histogram_features``):

* ``min_x..max_x`` / ``min_y..max_y`` with ``pixels_per_meter`` bins,
  default 256 x 256 at 4 px/m.
* ``np.histogramdd`` over ``(x, y)``, clipped at ``hist_max_per_pixel`` and
  divided by it, so one return in a cell is ``1 / 5 = 0.2``.
* The official code returns ``hist.T``.  Consequently the output height
  dimension indexes **y** and the width dimension indexes **x**.  We keep
  exactly that orientation; do not silently swap the axes.

Only NumPy is imported at module import time.  ``geometry.sensor_to_ego`` is
resolved lazily so that this module has no circular dependency on the
geometry module and still works when the geometry module is absent.
"""
from __future__ import annotations

from typing import Any

import numpy as np

from .contracts import BEVConfig


# ---------------------------------------------------------------------------
# Sensor -> ego transform
# ---------------------------------------------------------------------------
_GEOMETRY_SENSOR_TO_EGO = None
_GEOMETRY_CHECKED = False


def _resolve_geometry_sensor_to_ego():
    """Return ``geometry.sensor_to_ego`` when the sibling module provides it.

    The import is deliberately lazy: ``geometry.py`` may import this module,
    and the lightweight test environment may not have every framework module
    installed yet.  Any import/attribute problem simply means "not available"
    and the local CARLA-compatible transform below is used instead.
    """

    global _GEOMETRY_SENSOR_TO_EGO, _GEOMETRY_CHECKED
    if _GEOMETRY_CHECKED:
        return _GEOMETRY_SENSOR_TO_EGO
    _GEOMETRY_CHECKED = True
    try:  # pragma: no cover - depends on the sibling module being present
        from . import geometry as _geometry

        candidate = getattr(_geometry, 'sensor_to_ego', None)
        if callable(candidate):
            _GEOMETRY_SENSOR_TO_EGO = candidate
    except Exception:
        _GEOMETRY_SENSOR_TO_EGO = None
    return _GEOMETRY_SENSOR_TO_EGO


def _spec_get(spec: Any, key: str, default: float = 0.0) -> float:
    """Read a pose field from a dict or a dataclass-like object."""

    if spec is None:
        return default
    if isinstance(spec, dict):
        value = spec.get(key, default)
    else:
        value = getattr(spec, key, default)
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _spec_pose(spec: Any):
    """Extract ``(x, y, z, roll, pitch, yaw)``; angles are returned in radians.

    The competition SDK's sensor specification (``fixed_sensors.py``) stores
    CARLA rotations in **degrees** (``carla_rotation_deg``).  We therefore
    default to degrees, while accepting an explicit ``rotation_units='rad'``
    (or ``angles_in_degrees=False``) for callers that already converted.
    """

    x = _spec_get(spec, 'x', 0.0)
    y = _spec_get(spec, 'y', 0.0)
    z = _spec_get(spec, 'z', 0.0)

    # Also accept a nested location/translation list, which some SDK wrappers
    # use instead of flat x/y/z keys.
    if isinstance(spec, dict):
        for key in ('location', 'translation', 'actor_location_m'):
            loc = spec.get(key)
            if isinstance(loc, (list, tuple, np.ndarray)) and len(loc) >= 3:
                x, y, z = float(loc[0]), float(loc[1]), float(loc[2])
                break

    roll = _spec_get(spec, 'roll', 0.0)
    pitch = _spec_get(spec, 'pitch', 0.0)
    yaw = _spec_get(spec, 'yaw', 0.0)

    # Support nested rotation dictionaries too.
    if isinstance(spec, dict):
        for key in ('rotation', 'carla_rotation_deg'):
            rot = spec.get(key)
            if isinstance(rot, dict):
                roll = float(rot.get('roll', roll))
                pitch = float(rot.get('pitch', pitch))
                yaw = float(rot.get('yaw', yaw))
                break

    units = ''
    if isinstance(spec, dict):
        units = str(spec.get('rotation_units', '')).strip().lower()
    radians = units.startswith('rad')
    if isinstance(spec, dict) and spec.get('angles_in_degrees') is False:
        radians = True
    if radians:
        roll, pitch, yaw = np.rad2deg(roll), np.rad2deg(pitch), np.rad2deg(yaw)

    return x, y, z, float(np.deg2rad(roll)), float(np.deg2rad(pitch)), float(np.deg2rad(yaw))


def _carla_rotation_matrix(roll: float, pitch: float, yaw: float) -> np.ndarray:
    """CARLA actor-from-sensor rotation matrix.

    CARLA's rotation is left-handed for pitch/roll: the rig's
    ``T_actor_from_sensor_carla`` equals ``Rz(yaw) @ Ry(-pitch) @ Rx(-roll)``.
    The official AutoMoT LiDAR helper only had a yaw term; using the full
    CARLA convention is a strict generalisation and matches the supplied
    IVFC calibration matrices (including the small LiDAR pitch/roll).
    """

    # CARLA's pitch/roll signs are inverted relative to a right-handed
    # ZYX Euler convention; the supplied rig matrices confirm Ry(-pitch)
    # and Rx(-roll).
    cr, sr = np.cos(-roll), np.sin(-roll)
    cp, sp = np.cos(-pitch), np.sin(-pitch)
    cy, sy = np.cos(yaw), np.sin(yaw)
    rx = np.array([[1.0, 0.0, 0.0],
                   [0.0, cr, -sr],
                   [0.0, sr, cr]], dtype=np.float64)
    ry = np.array([[cp, 0.0, sp],
                   [0.0, 1.0, 0.0],
                   [-sp, 0.0, cp]], dtype=np.float64)
    rz = np.array([[cy, -sy, 0.0],
                   [sy, cy, 0.0],
                   [0.0, 0.0, 1.0]], dtype=np.float64)
    return rz @ ry @ rx


def sensor_xyz_to_ego(points_xyz: np.ndarray, spec: Any) -> np.ndarray:
    """Transform ``(N, 3)`` sensor-frame XYZ points into the ego frame.

    Prefers ``geometry.sensor_to_ego`` when available; otherwise applies the
    same rotation + translation locally.  The local implementation uses the
    CARLA calibration convention and accepts the SDK's degree-valued spec.
    """

    points = np.asarray(points_xyz, dtype=np.float32)
    if points.size == 0:
        return points.reshape(0, 3)
    if points.ndim == 1:
        points = points.reshape(1, -1)
    if points.shape[1] < 3:
        pad = np.zeros((points.shape[0], 3 - points.shape[1]), dtype=np.float32)
        points = np.concatenate([points, pad], axis=1)
    points = points[:, :3]

    geometry_fn = _resolve_geometry_sensor_to_ego()
    if geometry_fn is not None:
        try:
            transformed = np.asarray(geometry_fn(points, spec), dtype=np.float32)
            if (transformed.ndim == 2 and transformed.shape[0] == points.shape[0]
                    and transformed.shape[1] >= 3):
                return transformed[:, :3].astype(np.float32, copy=False)
        except Exception:
            # A partially implemented sibling module must not break BEV
            # generation; fall through to the local transform.
            pass

    x, y, z, roll, pitch, yaw = _spec_pose(spec)
    rotation = _carla_rotation_matrix(roll, pitch, yaw)
    translation = np.array([x, y, z], dtype=np.float64)
    ego = points.astype(np.float64) @ rotation.T + translation
    return ego.astype(np.float32)


# ---------------------------------------------------------------------------
# Histogram grid
# ---------------------------------------------------------------------------
def _grid_bins(config: BEVConfig):
    """Build the exact AutoMoT histogram edges.

    AutoMoT uses ``np.linspace(min, max, (max - min) * int(ppm) + 1)``.
    ``BEVConfig.width/height`` use ``round``; with the default 4 px/m the two
    are identical (256 bins).  ``round`` keeps non-square / non-integer
    configurations consistent with the declared output shape.
    """

    nx = max(1, int(round((config.max_x - config.min_x) * config.pixels_per_meter)))
    ny = max(1, int(round((config.max_y - config.min_y) * config.pixels_per_meter)))
    xbins = np.linspace(float(config.min_x), float(config.max_x), nx + 1)
    ybins = np.linspace(float(config.min_y), float(config.max_y), ny + 1)
    return xbins, ybins, nx, ny


def _hist_max(config: BEVConfig) -> float:
    return float(max(1, int(config.hist_max_per_pixel)))


def _splat_points(points_xyz: np.ndarray, config: BEVConfig) -> np.ndarray:
    """Voxelise points into the official ``(H=y, W=x)`` occupancy image."""

    xbins, ybins, nx, ny = _grid_bins(config)
    if points_xyz.shape[0] == 0:
        return np.zeros((ny, nx), dtype=np.float32)
    hist = np.histogramdd(points_xyz[:, :2], bins=(xbins, ybins))[0]
    hist = np.minimum(hist, _hist_max(config)) / _hist_max(config)
    # Official orientation: histogramdd returns (x_bin, y_bin); .T makes the
    # first axis y and the second axis x, exactly like AutoMoT.
    return hist.T.astype(np.float32)


# ---------------------------------------------------------------------------
# Public builder
# ---------------------------------------------------------------------------
class LidarBEVBuilder:
    """Convert ego-frame LiDAR points into the AutoMoT BEV tensor."""

    def __init__(self, config: BEVConfig):
        self.config = config

    @property
    def shape(self):
        return (self.config.channels, self.config.height, self.config.width)

    def _empty(self) -> np.ndarray:
        return np.zeros(self.shape, dtype=np.float32)

    def build(self, lidar_ego: np.ndarray) -> np.ndarray:
        """Build ``(C, H, W)`` float32 BEV features from ``(N, 3|4)`` points.

        With ``use_ground_plane=False`` (the official checkpoint default) the
        single channel contains only points above ``split_height``.  With
        ``use_ground_plane=True`` channel 0 is the ground plane
        (``z <= split_height``) and channel 1 is everything above it, matching
        AutoMoT's ``np.stack([below, above], axis=-1)``.
        """

        if lidar_ego is None:
            return self._empty()

        points = np.asarray(lidar_ego, dtype=np.float32)
        if points.size == 0:
            return self._empty()
        if points.ndim == 1:
            points = points.reshape(1, -1)
        if points.ndim != 2:
            return self._empty()
        if points.shape[1] < 3:
            pad = np.zeros((points.shape[0], 3 - points.shape[1]), dtype=np.float32)
            points = np.concatenate([points, pad], axis=1)

        xyz = points[:, :3]
        finite = np.isfinite(xyz).all(axis=1)
        xyz = xyz[finite]
        if xyz.shape[0] == 0:
            return self._empty()

        # Official: lidar = lidar[lidar[..., 2] < config.max_height_lidar].
        # BEVConfig.max_height defaults to 100 m, i.e. effectively no cap.
        xyz = xyz[xyz[:, 2] < float(self.config.max_height)]
        if xyz.shape[0] == 0:
            return self._empty()

        above = xyz[xyz[:, 2] > float(self.config.split_height)]
        above_features = _splat_points(above, self.config)

        if self.config.use_ground_plane:
            below = xyz[xyz[:, 2] <= float(self.config.split_height)]
            below_features = _splat_points(below, self.config)
            features = np.stack([below_features, above_features], axis=0)
        else:
            features = above_features[None, :, :]

        return np.ascontiguousarray(features, dtype=np.float32)

    def to_ego(self, lidar_sensor: np.ndarray, spec: dict) -> np.ndarray:
        """Transform sensor-frame ``(N, 3|4)`` LiDAR into the ego frame.

        Extra columns (intensity) are preserved, so a ``(N, 4)`` input yields
        a ``(N, 4)`` output with the first three columns rotated/translated.
        """

        points = np.asarray(lidar_sensor, dtype=np.float32)
        if points.size == 0:
            cols = points.shape[1] if points.ndim == 2 else 3
            return np.zeros((0, max(3, cols)), dtype=np.float32)
        if points.ndim == 1:
            points = points.reshape(1, -1)
        if points.ndim != 2:
            return np.zeros((0, 3), dtype=np.float32)

        xyz = points[:, :3]
        if xyz.shape[1] < 3:
            pad = np.zeros((xyz.shape[0], 3 - xyz.shape[1]), dtype=np.float32)
            xyz = np.concatenate([xyz, pad], axis=1)
        ego_xyz = sensor_xyz_to_ego(xyz, spec)
        if points.shape[1] > 3:
            return np.concatenate([ego_xyz, points[:, 3:]], axis=1).astype(np.float32)
        return ego_xyz.astype(np.float32)

    def build_from_sensor(self, lidar_sensor: np.ndarray, spec: dict) -> np.ndarray:
        """Convenience wrapper: sensor frame -> ego frame -> BEV."""

        return self.build(self.to_ego(lidar_sensor, spec))


def build_lidar_bev(lidar_ego: np.ndarray, config: BEVConfig | None = None) -> np.ndarray:
    """Functional shortcut around :class:`LidarBEVBuilder`."""

    if config is None:
        config = BEVConfig()
    return LidarBEVBuilder(config).build(lidar_ego)


__all__ = [
    'LidarBEVBuilder',
    'build_lidar_bev',
    'sensor_xyz_to_ego',
]
