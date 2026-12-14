#!/usr/bin/env python3
"""Reference HiP-AD planning-output adapter (CPU only).

HiP-AD B2D output:
  * `plan_speed_5hz`: (6, 2) absolute positions, 5 Hz (0.2 s), 1.2 s horizon;
  * frame convention from the PID: `[lateral, forward]`;
  * `waypoint_time=0.2`.

AutoMoT / IVFC expects 6x2 at 0.5 s (3 s). Only the first 1.2 s is observed;
the remaining 1.8 s is a **constant-velocity extrapolation** from the last
source segment. This is a fallback adapter, not a replacement for AlignDrive's
3 s output.

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

import numpy as np

SRC_DT = 0.2
SRC_POINTS = 6
OUT_DT = 0.5
OUT_POINTS = 6


def hipad_to_automot_6x2(
    waypoints: np.ndarray,
    src_dt: float = SRC_DT,
    out_dt: float = OUT_DT,
) -> np.ndarray:
    """Convert HiP-AD (6,2) [lateral, forward] @5Hz to (6,2) @0.5s.

    The first 1.2 s is linearly interpolated; later points use constant
    velocity from the last source segment.
    """
    wp = np.asarray(waypoints, dtype=np.float64)
    if wp.shape != (SRC_POINTS, 2):
        raise ValueError(f"waypoints must be ({SRC_POINTS}, 2), got {wp.shape}")

    # [lateral, forward] -> [forward, lateral] = [wp[:,1], -wp[:,0]]
    path = np.stack([wp[:, 1], -wp[:, 0]], axis=-1)  # (6, 2)

    src_t = np.arange(1, SRC_POINTS + 1, dtype=np.float64) * src_dt  # 0.2..1.2
    out_t = np.arange(1, OUT_POINTS + 1, dtype=np.float64) * out_dt  # 0.5..3.0

    x = np.interp(out_t, src_t, path[:, 0])
    y = np.interp(out_t, src_t, path[:, 1])

    # Constant-velocity extrapolation beyond the last source point.
    last_t = src_t[-1]
    vel = (path[-1] - path[-2]) / src_dt  # m/s in [forward, lateral]
    extra = out_t > last_t + 1e-9
    if extra.any():
        dt = (out_t[extra] - last_t)[:, None]
        x[extra] = path[-1, 0] + vel[0] * dt[:, 0]
        y[extra] = path[-1, 1] + vel[1] * dt[:, 0]

    return np.stack([x, y], axis=-1)  # (6, 2)


# Alias for readability in agent code.
to_automot_6x2 = hipad_to_automot_6x2
