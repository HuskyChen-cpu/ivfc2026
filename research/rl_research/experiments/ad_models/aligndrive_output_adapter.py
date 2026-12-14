#!/usr/bin/env python3
"""Reference AlignDrive planning-output adapter (CPU only).

AlignDrive B2D closed-loop output:
  * `waypoints`: (15, 2) **absolute** positions, 5 Hz (0.2 s), 3 s horizon;
  * frame convention from the PID: `[lateral, forward]` (same as SparseDriveV2);
  * `waypoints_timestep = temporal_stride / 10.0 = 2 / 10 = 0.2 s`.

AutoMoT / IVFC expects 6x2 at 0.5 s in `[forward, lateral]`.

Conversion:
  * swap/sign: [forward, lateral] = [wp[:, 1], -wp[:, 0]];
  * source times = 0.2, 0.4, ..., 3.0 s;
  * target times = 0.5, 1.0, ..., 3.0 s;
  * linear interpolation (no speed integration: AlignDrive waypoints are
    already temporal, unlike SparseDriveV2's 1 m spatial path).

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

import numpy as np

SRC_DT = 0.2
SRC_POINTS = 15
OUT_DT = 0.5
OUT_POINTS = 6


def aligndrive_to_automot_6x2(
    waypoints: np.ndarray,
    src_dt: float = SRC_DT,
    out_dt: float = OUT_DT,
) -> np.ndarray:
    """Convert AlignDrive (15,2) [lateral, forward] @5Hz to (6,2) @0.5s.

    Args:
        waypoints: (15, 2) absolute positions in [lateral, forward] metres.
        src_dt: source timestep, default 0.2 s (5 Hz).
        out_dt: output timestep, default 0.5 s.

    Returns:
        (6, 2) float64 in [forward, lateral] metres at 0.5 s.
    """
    wp = np.asarray(waypoints, dtype=np.float64)
    if wp.shape != (SRC_POINTS, 2):
        raise ValueError(f"waypoints must be ({SRC_POINTS}, 2), got {wp.shape}")

    # [lateral, forward] -> [forward, lateral] = [wp[:,1], -wp[:,0]]
    path = np.stack([wp[:, 1], -wp[:, 0]], axis=-1)  # (15, 2)

    src_t = np.arange(1, SRC_POINTS + 1, dtype=np.float64) * src_dt  # 0.2..3.0
    out_t = np.arange(1, OUT_POINTS + 1, dtype=np.float64) * out_dt  # 0.5..3.0
    if out_t[-1] > src_t[-1] + 1e-9:
        raise ValueError(f"output horizon {out_t[-1]} exceeds source {src_t[-1]}")

    x = np.interp(out_t, src_t, path[:, 0])
    y = np.interp(out_t, src_t, path[:, 1])
    return np.stack([x, y], axis=-1)  # (6, 2)


# Alias for readability in agent code.
to_automot_6x2 = aligndrive_to_automot_6x2
