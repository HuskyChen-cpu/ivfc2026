#!/usr/bin/env python3
"""CPU-only native-output -> adapter -> official controller integration.

For each 6V candidate, build a native-style output:

  * SparseDriveV2: lat_reg_final (15,2) spatial path + lon_reg_final (6,) m/s;
  * AlignDrive:   waypoints (15,2) @5Hz;
  * HiP-AD:       plan_speed_5hz (6,2) @5Hz (1.2 s).

Run the reference adapter, then the official `TrajectoryController`. Also check
the SparseDriveV2 zero-speed case brakes instead of creeping.

No CARLA, no GPU, no weights, no model inference.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
EXAMPLES = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/sdk/examples")
for p in (HERE, EXAMPLES):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from ivfc_agent.config import ControlSettings  # noqa: E402
from ivfc_agent.controller import CONTROL_KEYS, TrajectoryController  # noqa: E402
from aligndrive_output_adapter import aligndrive_to_automot_6x2  # noqa: E402
from hipad_output_adapter import hipad_to_automot_6x2  # noqa: E402
from sparsedrivev2_output_adapter import latlon_to_automot_6x2  # noqa: E402


def route_curve(n: int = 20) -> np.ndarray:
    x = np.arange(n, dtype=np.float64)
    return np.stack([x, -0.01 * x * x], axis=-1)


def sdv2_native(speed: float) -> tuple[np.ndarray, np.ndarray]:
    fwd = np.arange(1, 16, dtype=np.float64)
    lat = -0.01 * fwd * fwd
    return np.stack([lat, fwd], axis=-1), np.full(6, speed, dtype=np.float64)


def align_native(speed: float) -> np.ndarray:
    t = np.arange(1, 16, dtype=np.float64) * 0.2
    fwd = speed * t
    lat = -0.005 * fwd * fwd
    return np.stack([lat, fwd], axis=-1)


def hipad_native(speed: float) -> np.ndarray:
    t = np.arange(1, 7, dtype=np.float64) * 0.2
    fwd = speed * t
    lat = -0.005 * fwd * fwd
    return np.stack([lat, fwd], axis=-1)


def check_control(control: dict, *, expect_drive: bool) -> None:
    assert set(control) == set(CONTROL_KEYS)
    for key in ("throttle", "brake", "steer"):
        assert np.isfinite(control[key]), (key, control[key])
    assert 0.0 <= control["throttle"] <= 1.0
    assert 0.0 <= control["brake"] <= 1.0
    assert -1.0 <= control["steer"] <= 1.0
    assert isinstance(control["reverse"], bool)
    assert isinstance(control["hand_brake"], bool)
    if expect_drive:
        assert control["throttle"] > 0.0
        assert control["brake"] < 1e-9
        assert control["steer"] < 0.0  # right-hand curve
    else:
        assert control["throttle"] == 0.0
        assert control["brake"] > 0.9


def main() -> None:
    route = route_curve()
    rows = []

    cases = [
        ("sparsedrivev2", sdv2_native(4.0), lambda n: latlon_to_automot_6x2(*n)),
        ("aligndrive", align_native(4.0), aligndrive_to_automot_6x2),
        ("hipad", hipad_native(4.0), hipad_to_automot_6x2),
    ]
    for model, native, adapter in cases:
        traj = adapter(native)
        assert traj.shape == (6, 2)
        assert np.isfinite(traj).all()
        assert traj[-1, 0] > 0.0
        ctrl = TrajectoryController(ControlSettings())
        control = ctrl.control(route, traj, speed=4.0, dt=0.05)
        check_control(control, expect_drive=True)
        if isinstance(native, tuple):
            native_shape = tuple(np.asarray(x).shape for x in native)
        else:
            native_shape = np.asarray(native).shape
        rows.append((model, native_shape, traj[-1], control))

    # Zero-speed SparseDriveV2 must brake, not creep.
    lat, lon0 = sdv2_native(4.0)
    stop_traj = latlon_to_automot_6x2(lat, np.zeros_like(lon0))
    assert np.allclose(stop_traj, 0.0)
    stop_control = TrajectoryController(ControlSettings()).control(
        route, stop_traj, speed=4.0, dt=0.05
    )
    check_control(stop_control, expect_drive=False)

    print("OK: S7 6V native output -> adapter -> controller (CPU only).")
    print("  model          native        endpoint [fwd,lat]   throttle  brake  steer")
    for model, shape, end, c in rows:
        print(f"  {model:14s} {str(shape):12s} ({end[0]:5.1f},{end[1]:5.1f})     {c['throttle']:6.3f}  {c['brake']:5.3f}  {c['steer']:+.3f}")
    print("  SparseDriveV2 zero-speed -> throttle=0, brake=1.0 (stop)")
    print("  => all three adapters feed the official controller without shape/NaN issues")


if __name__ == "__main__":
    main()
