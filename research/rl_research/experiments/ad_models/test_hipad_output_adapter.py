#!/usr/bin/env python3
"""CPU-only test for the HiP-AD planning-output adapter.

Verifies:
  * HiP-AD `plan_speed_5hz` is (6,2) absolute @5Hz (0.2 s), 1.2 s horizon;
  * [lateral, forward] -> [forward, lateral] axis/sign;
  * first 1.2 s interpolation, later constant-velocity extrapolation;
  * straight / zero / curved / 10 m/s cases;
  * shape validation.

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np

from hipad_output_adapter import hipad_to_automot_6x2

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research")
AGENT = ROOT / "repos/ad_models/hipad/b2d_agent.py"
CFG = ROOT / "repos/ad_models/hipad/stage2_config.py"


def main() -> None:
    agent = AGENT.read_text()
    cfg = CFG.read_text()
    assert "waypoint_time=0.2" in agent
    assert "plan_speed_5hz" in agent
    assert "fut_ts = 6" in cfg
    assert "ego_fut_ts = 6" in cfg

    # Straight 5 m/s: 1 m per 0.2 s, forward 1..6 m.
    forward = np.arange(1.0, 7.0)
    wp = np.stack([np.zeros_like(forward), forward], axis=-1)  # [lateral, forward]
    out = hipad_to_automot_6x2(wp)
    assert out.shape == (6, 2)
    assert np.allclose(out[:, 0], [2.5, 5.0, 7.5, 10.0, 12.5, 15.0])
    assert np.allclose(out[:, 1], 0.0)

    # 10 m/s: forward 2..12 m -> 5..30 m at 0.5 s.
    wp10 = np.stack([np.zeros_like(forward), forward * 2.0], axis=-1)
    out10 = hipad_to_automot_6x2(wp10)
    assert np.allclose(out10[:, 0], [5.0, 10.0, 15.0, 20.0, 25.0, 30.0])

    # Zero speed -> all zeros.
    assert np.allclose(hipad_to_automot_6x2(np.zeros((6, 2))), 0.0)

    # Axis/sign: lateral +1 -> output lateral -1.
    wp_curve = wp.copy()
    wp_curve[:, 0] = 1.0
    out_curve = hipad_to_automot_6x2(wp_curve)
    assert np.allclose(out_curve[:, 1], -1.0)
    assert np.allclose(out_curve[:, 0], [2.5, 5.0, 7.5, 10.0, 12.5, 15.0])

    # Curved constant velocity: lateral grows 0.1 m per step.
    lat = 0.1 * forward
    wp_manual = np.stack([lat, forward], axis=-1)
    out_manual = hipad_to_automot_6x2(wp_manual)
    # First two points interpolate; later points extrapolate with the same velocity.
    expected_x = np.array([2.5, 5.0, 7.5, 10.0, 12.5, 15.0])
    expected_y = np.array([-0.25, -0.5, -0.75, -1.0, -1.25, -1.5])
    assert np.allclose(out_manual[:, 0], expected_x)
    assert np.allclose(out_manual[:, 1], expected_y)

    # Shape validation.
    for bad in (np.zeros((5, 2)), np.zeros((6, 3))):
        try:
            hipad_to_automot_6x2(bad)
        except ValueError:
            pass
        else:
            raise AssertionError("bad shape accepted")

    print("OK: HiP-AD planning-output adapter (CPU only).")
    print("  plan_speed_5hz: (6,2) absolute @5Hz (0.2s), 1.2s horizon")
    print("  [lateral, forward] -> [forward, lateral] = [wp[:,1], -wp[:,0]]")
    print("  first 1.2s interpolated; later constant-velocity extrapolation")
    print("  5m/s -> 2.5..15m; 10m/s -> 5..30m; zero -> origin")
    print("  => fallback only; AlignDrive has a real 3s horizon")


if __name__ == "__main__":
    main()
