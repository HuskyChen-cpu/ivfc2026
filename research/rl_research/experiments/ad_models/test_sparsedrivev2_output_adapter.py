#!/usr/bin/env python3
"""CPU-only test for the SparseDriveV2 planning-output adapter.

Verifies:
  * config says lat=15 points at 1 m, lon=6 speeds at 0.5 s;
  * [lateral, forward] -> [forward, lateral] axis/sign;
  * speed integration + path interpolation at cumulative distances;
  * straight / curved / zero / high-speed / varying-speed cases;
  * parity with upstream `tools/kmeans/interp_traj.py` extrapolation.

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np

from sparsedrivev2_output_adapter import latlon_to_automot_6x2

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research")
CONFIG = ROOT / "repos/ad_models/sparsedrivev2/projects/configs/sparsedrive_stage2.py"


def interp1d_extrap(x, xp, fp):
    x = np.asarray(x, dtype=float)
    xp = np.asarray(xp, dtype=float)
    fp = np.asarray(fp, dtype=float)
    y = np.interp(x, xp, fp)
    m_left = (fp[1] - fp[0]) / (xp[1] - xp[0])
    left = x < xp[0]
    y[left] = fp[0] + m_left * (x[left] - xp[0])
    m_right = (fp[-1] - fp[-2]) / (xp[-1] - xp[-2])
    right = x > xp[-1]
    y[right] = fp[-1] + m_right * (x[right] - xp[-1])
    return y


def upstream_traj(path_forward_lateral: np.ndarray, speed: np.ndarray) -> np.ndarray:
    """Upstream tools/kmeans/interp_traj.py algorithm, [forward, lateral]."""
    target_distance = np.cumsum(speed * 0.5)
    pad_path = np.concatenate([np.zeros((1, 2)), path_forward_lateral], axis=0)
    distance = np.linalg.norm(np.diff(pad_path, axis=0), axis=-1).cumsum()
    distance = np.concatenate([np.zeros((1,)), distance])
    return np.array(
        [
            interp1d_extrap(target_distance, distance, pad_path[:, 0]),
            interp1d_extrap(target_distance, distance, pad_path[:, 1]),
        ]
    ).T


def lat_from_path(path_forward_lateral: np.ndarray) -> np.ndarray:
    """Inverse of [forward, lateral] = [lat[:,1], -lat[:,0]]."""
    lat = np.empty_like(path_forward_lateral)
    lat[:, 1] = path_forward_lateral[:, 0]
    lat[:, 0] = -path_forward_lateral[:, 1]
    return lat


def main() -> None:
    cfg = CONFIG.read_text()
    assert "lat_fut_ts = 15" in cfg
    assert "lon_fut_ts = 6" in cfg
    assert 'lat=dict(interval=1, num_pts=15' in cfg
    assert "path_1m_pts_15" in cfg
    assert "time_points = [(0, 0.5), (0.5, 1), (1, 1.5), (1.5, 2), (2, 2.5), (2.5, 3)]" in cfg

    # Straight path: 1..15 m forward, zero lateral.
    forward = np.arange(1.0, 16.0)
    path = np.stack([forward, np.zeros_like(forward)], axis=-1)
    lat = lat_from_path(path)
    assert np.allclose(lat[:, 1], forward)
    assert np.allclose(lat[:, 0], 0.0)

    out = latlon_to_automot_6x2(lat, np.full(6, 5.0))
    assert out.shape == (6, 2)
    assert np.allclose(out[:, 0], [2.5, 5.0, 7.5, 10.0, 12.5, 15.0])
    assert np.allclose(out[:, 1], 0.0)
    assert np.all(np.diff(out[:, 0]) > 0)

    # Axis/sign: lat[0] = +1 -> output lateral = -1.
    lat_curve = lat.copy()
    lat_curve[:, 0] = 1.0
    out_curve = latlon_to_automot_6x2(lat_curve, np.full(6, 5.0))
    assert np.allclose(out_curve[:, 1], -1.0)
    assert np.all(out_curve[:, 0] > 0)
    assert np.all(np.isfinite(out_curve))

    # Zero speed -> all points at ego origin.
    out_zero = latlon_to_automot_6x2(lat, np.zeros(6))
    assert np.allclose(out_zero, 0.0)

    # Varying speed: distances 1,3,6,10,15,21 m; straight path -> exact.
    speeds = np.array([2.0, 4.0, 6.0, 8.0, 10.0, 12.0])
    out_var = latlon_to_automot_6x2(lat, speeds)
    assert np.allclose(out_var[:, 0], np.cumsum(speeds * 0.5))
    assert np.allclose(out_var[:, 1], 0.0)

    # High speed: 20 m/s -> 10..60 m; linear extrapolation beyond 15 m.
    out_fast = latlon_to_automot_6x2(lat, np.full(6, 20.0))
    assert np.allclose(out_fast[:, 0], np.cumsum(np.full(6, 20.0) * 0.5))
    assert np.allclose(out_fast[:, 1], 0.0)
    assert np.all(np.isfinite(out_fast))

    # Parity with upstream algorithm on a curved path.
    path_curve = np.stack([forward, 0.15 * forward], axis=-1)
    lat_curve = lat_from_path(path_curve)
    for speed in (np.full(6, 3.0), np.array([1.0, 2.0, 3.0, 4.0, 5.0, 6.0]), np.full(6, 20.0)):
        ours = latlon_to_automot_6x2(lat_curve, speed)
        ref = upstream_traj(path_curve, speed)
        assert np.allclose(ours, ref, atol=1e-12), (ours, ref)

    # Shape validation.
    for bad_lat, bad_lon in ((np.zeros((14, 2)), np.zeros(6)), (np.zeros((15, 2)), np.zeros(5))):
        try:
            latlon_to_automot_6x2(bad_lat, bad_lon)
        except ValueError:
            pass
        else:
            raise AssertionError("expected ValueError")

    print("OK: SparseDriveV2 planning-output adapter (CPU only).")
    print("  config: lat 15 pts @1m, lon 6 speeds @0.5s")
    print("  [lateral, forward] -> [forward, lateral] = [lat[:,1], -lat[:,0]]")
    print("  speed integration d_k = cumsum(v*0.5); path interpolated at d_k")
    print("  straight 5m/s -> 2.5..15m; zero -> origin; 20m/s -> 10..60m extrapolated")
    print("  parity with upstream interp_traj.py on curved paths")
    print("  => 15x2 + 6 speed -> 6x2 @0.5s, not a plain 15->6 resample")


if __name__ == "__main__":
    main()
