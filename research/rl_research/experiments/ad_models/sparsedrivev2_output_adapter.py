#!/usr/bin/env python3
"""Reference SparseDriveV2 planning-output adapter (CPU only).

SparseDriveV2 B2D outputs:
  * `lat_reg_final`: (15, 2) spatial path, **[lateral, forward]**, 1 m spacing,
    first point ~1 m ahead (anchor `path_1m_pts_15_*`);
  * `lon_reg_final`: (6,) speed sequence, **m/s**, each over 0.5 s.

AutoMoT / IVFC expects a 6x2 trajectory at 0.5 s in **[forward, lateral]**.

The correct conversion is *not* a plain resample of the 15 path points:
  * swap/sign: [forward, lateral] = [lat[:, 1], -lat[:, 0]];
  * prepend the ego origin (0, 0);
  * integrate speeds: d_k = sum_{i<=k} v_i * 0.5;
  * interpolate the path at d_k (linear extrapolation beyond 15 m, matching
    upstream `tools/kmeans/interp_traj.py`).

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

import numpy as np

DT = 0.5
PATH_POINTS = 15
SPEED_POINTS = 6
PATH_SPACING_M = 1.0


def _interp1d_extrap(x: np.ndarray, xp: np.ndarray, fp: np.ndarray) -> np.ndarray:
    """np.interp + linear extrapolation, same as upstream interp_traj.py."""
    x = np.asarray(x, dtype=np.float64)
    xp = np.asarray(xp, dtype=np.float64)
    fp = np.asarray(fp, dtype=np.float64)
    y = np.interp(x, xp, fp)
    if len(xp) >= 2:
        m_left = (fp[1] - fp[0]) / (xp[1] - xp[0])
        left = x < xp[0]
        y[left] = fp[0] + m_left * (x[left] - xp[0])
        m_right = (fp[-1] - fp[-2]) / (xp[-1] - xp[-2])
        right = x > xp[-1]
        y[right] = fp[-1] + m_right * (x[right] - xp[-1])
    return y


def latlon_to_automot_6x2(
    lat_reg_final: np.ndarray,
    lon_reg_final: np.ndarray,
    dt: float = DT,
) -> np.ndarray:
    """Convert SparseDriveV2 `lat_reg_final` + `lon_reg_final` to 6x2.

    Args:
        lat_reg_final: (15, 2) in [lateral, forward] metres, 1 m spacing.
        lon_reg_final: (6,) speed in m/s, each over `dt` seconds.
        dt: speed interval, default 0.5 s.

    Returns:
        (6, 2) float64 in [forward, lateral] metres, at 0.5 s intervals.
    """
    lat = np.asarray(lat_reg_final, dtype=np.float64)
    lon = np.asarray(lon_reg_final, dtype=np.float64).reshape(-1)
    if lat.shape != (PATH_POINTS, 2):
        raise ValueError(f"lat_reg_final must be ({PATH_POINTS}, 2), got {lat.shape}")
    if lon.shape != (SPEED_POINTS,):
        raise ValueError(f"lon_reg_final must be ({SPEED_POINTS},), got {lon.shape}")

    # [lateral, forward] -> [forward, lateral] = [lat[:,1], -lat[:,0]]
    path = np.stack([lat[:, 1], -lat[:, 0]], axis=-1)  # (15, 2)

    # Prepend ego origin; path points are ~1 m, 2 m, ..., 15 m.
    pad_path = np.concatenate([np.zeros((1, 2), dtype=np.float64), path], axis=0)
    seg = np.linalg.norm(np.diff(pad_path, axis=0), axis=-1)
    s = np.concatenate([[0.0], np.cumsum(seg)])  # (16,)

    # Speed integration: distance at the end of each 0.5 s interval.
    target_d = np.cumsum(lon * dt)  # (6,)

    x = _interp1d_extrap(target_d, s, pad_path[:, 0])
    y = _interp1d_extrap(target_d, s, pad_path[:, 1])
    return np.stack([x, y], axis=-1)  # (6, 2)


# Alias for readability in agent code.
to_automot_6x2 = latlon_to_automot_6x2
