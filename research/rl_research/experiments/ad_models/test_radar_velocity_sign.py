#!/usr/bin/env python3
"""CPU-only check of CARLA radar velocity/azimuth signs vs the SDK safety layer.

CARLA radar semantics (0.9.7 release note + CARLA Talks):
  * radial velocity positive = moving away from the radar (blue);
  * radial velocity negative = approaching the radar (red);
  * azimuth positive = to the radar's right.

The SDK `SafetyLayer._radar_front()` keeps `velocity` as-is, and
`_front_obstacle_ex()` computes `closing = max(0, -raw)`. That is correct for
CARLA's sign convention.

This test uses the real `_radar_front()` with synthetic returns and checks:
  1. +azimuth -> +y (right) in the sensor frame;
  2. raw velocity -5 -> closing 5 (approaching);
  3. raw velocity +5 -> closing 0 (receding).

No CARLA, no GPU, no model weights.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker")
SDK_EXAMPLES = ROOT / "sdk/examples"
sys.path.insert(0, str(SDK_EXAMPLES))

from ivfc_agent.safety_layer import SafetyLayer  # noqa: E402


def closing_from_raw(raw: float) -> float:
    """Same formula as SafetyLayer._front_obstacle_ex()."""
    return max(0.0, -float(raw))


def one_return(azimuth: float, velocity: float) -> dict:
    arr = np.array([[10.0, 0.0, azimuth, velocity]], dtype=np.float64)
    return {"sensors": {"radar_front": {"data": arr, "valid": True}}}


def main() -> None:
    # +azimuth is to the right in CARLA / sensor frame.
    pts, vel = SafetyLayer._radar_front(one_return(azimuth=+0.1, velocity=-5.0))
    assert pts is not None and vel is not None
    assert pts.shape == (1, 3) and vel.shape == (1,)
    assert pts[0, 0] > 9.9 and pts[0, 1] > 0.9, pts
    assert np.isclose(vel[0], -5.0)

    # negative = approaching -> positive closing speed.
    assert np.isclose(closing_from_raw(vel[0]), 5.0)
    # positive = receding -> no closing.
    assert np.isclose(closing_from_raw(+5.0), 0.0)

    print("OK: CARLA radar velocity/azimuth sign (CPU only).")
    print("  +azimuth -> sensor y>0 (right):", pts[0].round(4).tolist())
    print("  raw velocity -5 -> closing 5.0 (approaching, red)")
    print("  raw velocity +5 -> closing 0.0 (receding, blue)")
    print("  SDK 'closing = max(0, -raw)' matches CARLA semantics.")


if __name__ == "__main__":
    main()
