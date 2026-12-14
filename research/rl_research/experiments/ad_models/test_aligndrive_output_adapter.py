#!/usr/bin/env python3
"""CPU-only test for the AlignDrive planning-output adapter.

Verifies:
  * AlignDrive `waypoints` is (15,2) absolute @5Hz (0.2 s), 3 s horizon;
  * [lateral, forward] -> [forward, lateral] axis/sign;
  * 0.5 s resampling by time interpolation (no speed integration);
  * straight / zero / curved / 10 m/s cases;
  * shape and horizon validation.

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np

from aligndrive_output_adapter import aligndrive_to_automot_6x2

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research")
INF = ROOT / "repos/ad_models/aligndrive/inference_config.py"
MOD = ROOT / "repos/ad_models/aligndrive/longitudinal_planning_module.py"


def main() -> None:
    inf = INF.read_text()
    mod = MOD.read_text()

    assert "'valid_waypoints': 6" in inf
    assert "'spatial': 'spatial_interval_2_traj'" in inf
    assert "'temporal': 'temporal_interval_2_traj'" in inf
    assert "temporal_stride = int(temporal_grand.split('_')[2])" in mod
    assert "temporal_stride / 10.0" in mod
    assert "np.cumsum" in mod
    assert "meraged_waypoints[:, 1:] - meraged_waypoints[:, :-1]" in mod

    # Straight 5 m/s: 1 m per 0.2 s, forward 1..15 m.
    forward = np.arange(1.0, 16.0)
    wp = np.stack([np.zeros_like(forward), forward], axis=-1)  # [lateral, forward]
    out = aligndrive_to_automot_6x2(wp)
    assert out.shape == (6, 2)
    assert np.allclose(out[:, 0], [2.5, 5.0, 7.5, 10.0, 12.5, 15.0])
    assert np.allclose(out[:, 1], 0.0)

    # 10 m/s: forward 2..30 m -> 5..30 m at 0.5 s.
    wp10 = np.stack([np.zeros_like(forward), forward * 2.0], axis=-1)
    out10 = aligndrive_to_automot_6x2(wp10)
    assert np.allclose(out10[:, 0], [5.0, 10.0, 15.0, 20.0, 25.0, 30.0])

    # Zero speed -> all zeros.
    assert np.allclose(aligndrive_to_automot_6x2(np.zeros((15, 2))), 0.0)

    # Axis/sign: lateral +1 -> output lateral -1.
    wp_curve = wp.copy()
    wp_curve[:, 0] = 1.0
    out_curve = aligndrive_to_automot_6x2(wp_curve)
    assert np.allclose(out_curve[:, 1], -1.0)
    assert np.allclose(out_curve[:, 0], [2.5, 5.0, 7.5, 10.0, 12.5, 15.0])

    # Parity with manual time interpolation on a curved path.
    lat = 0.1 * forward
    wp_manual = np.stack([lat, forward], axis=-1)
    src_t = np.arange(1, 16) * 0.2
    out_t = np.arange(1, 7) * 0.5
    ref_x = np.interp(out_t, src_t, forward)
    ref_y = np.interp(out_t, src_t, -lat)
    assert np.allclose(aligndrive_to_automot_6x2(wp_manual), np.stack([ref_x, ref_y], axis=-1))

    # Shape / horizon validation.
    for bad in (np.zeros((14, 2)), np.zeros((15, 3))):
        try:
            aligndrive_to_automot_6x2(bad)
        except ValueError:
            pass
        else:
            raise AssertionError("bad shape accepted")
    try:
        aligndrive_to_automot_6x2(wp, out_dt=0.6)  # 3.6 s > 3.0 s
    except ValueError:
        pass
    else:
        raise AssertionError("oversized horizon accepted")

    print("OK: AlignDrive planning-output adapter (CPU only).")
    print("  waypoints: (15,2) absolute @5Hz (0.2s), 3s horizon")
    print("  [lateral, forward] -> [forward, lateral] = [wp[:,1], -wp[:,0]]")
    print("  target 0.5s: time interpolation, no speed integration")
    print("  5m/s -> 2.5..15m; 10m/s -> 5..30m; zero -> origin")
    print("  => 15x2 @5Hz -> 6x2 @0.5s; sign/position smoke still needed")


if __name__ == "__main__":
    main()
