#!/usr/bin/env python3
"""CPU-only check: local Bench2Drive comfort metric pitfalls.

The paper "Comfortably Stuck" (arXiv 2610.21741) reports that Bench2Drive's
comfort metric has implementation errors and rewards standing still. The local
AutoMoT release script `third_party/AutoMoT-release/tools/
efficiency_smoothness_benchmark.py` shows three concrete issues:

  1. `time_interval=0.1` while metric_info is logged at 20 Hz (0.05 s), so
     jerk/yaw derivatives are off by ~2x;
  2. `_z_yaw_acc = savgol_filter(_z_yaw_rate, ...)` has no `deriv=1`, so the
     "yaw acceleration" check is actually a smoothed yaw **rate**;
  3. `_phase_unwrap()` is applied to `angular_velocity` (rad/s), not a heading;
     unwrapping a rate is semantically wrong.

This test parses the local script and demonstrates (1) and (2) numerically.
No CARLA, no GPU, no model weights.
"""
from __future__ import annotations

import re
from pathlib import Path

import numpy as np
from scipy.signal import savgol_filter

SCRIPT = Path(
    "/home/husky/IdeaProjects/ivfc2026/third_party/AutoMoT-release/tools/"
    "efficiency_smoothness_benchmark.py"
)


def main() -> None:
    src = SCRIPT.read_text()

    assert "time_interval: float = 0.1" in src
    assert "per_step: int = 20" in src
    assert "_z_yaw_acc = savgol_filter(" in src
    assert "_z_yaw_rate = savgol_filter(" in src
    assert "_phase_unwrap(_z_angular_rate)" in src

    # (1) Data is logged at 20 Hz; using delta=0.1 halves a linear jerk.
    dt_true = 0.05
    t = np.arange(0, 1.0 + 1e-9, dt_true)
    accel = 10.0 * t  # constant jerk 10 m/s^3
    jerk_01 = savgol_filter(accel, 7, 2, deriv=1, delta=0.1)
    jerk_005 = savgol_filter(accel, 7, 2, deriv=1, delta=0.05)
    # Ignore filter edge effects; compare the middle.
    mid = slice(3, -3)
    ratio = float(np.median(jerk_005[mid] / jerk_01[mid]))
    assert 1.8 < ratio < 2.2, ratio

    # (2) "yaw acceleration" is smoothed yaw rate, not its derivative.
    yaw_rate = 0.1 + 2.0 * t  # true yaw acceleration 2.0 rad/s^2
    smoothed_rate = savgol_filter(yaw_rate, 7, 2, deriv=0)
    true_yaw_acc = np.gradient(yaw_rate, dt_true)
    mid_value = float(smoothed_rate[10])
    mid_acc = float(true_yaw_acc[10])
    assert 0.8 < mid_value < 1.4, mid_value
    assert 1.8 < mid_acc < 2.2, mid_acc
    assert abs(mid_value - mid_acc) > 0.5

    print("OK: B2D comfort metric pitfalls (CPU only).")
    print("  time_interval=0.1 vs metric_info 20Hz (0.05s): jerk ratio",
          round(ratio, 3))
    print("  yaw-rate at t=0.5:", round(mid_value, 3),
          "vs true yaw accel:", round(mid_acc, 3))
    print("  `_z_yaw_acc` has no deriv=1 -> it is smoothed yaw rate")
    print("  `_phase_unwrap(angular_rate)` is semantically wrong")
    print("  -> do not treat local B2D smoothness as a trustworthy comfort metric")


if __name__ == "__main__":
    main()
