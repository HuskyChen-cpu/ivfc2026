#!/usr/bin/env python3
"""CPU-only check of AutoMoT prediction frame/age conventions.

`AsyncPolicy` transforms `prediction.route/traj` from `prediction.ego_pose`
(inference-time pose) to the current ego pose. This test verifies the
`transform_points` convention and documents the 1.0s safety age limit.

No CARLA/GPU/model.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

SDK_EXAMPLES = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/sdk/examples")
sys.path.insert(0, str(SDK_EXAMPLES))

from ivfc_agent.geometry import transform_points  # noqa: E402


def main() -> None:
    pts = np.array([[1.0, 0.0], [2.0, 0.0]], dtype=np.float64)

    # same heading, prediction 2m behind current: +1m/+2m become -1m/0m
    out = transform_points(pts, (10.0, 0.0, 0.0), (12.0, 0.0, 0.0))
    assert np.allclose(out, [[-1.0, 0.0], [0.0, 0.0]]), out

    # prediction at yaw=90deg, current yaw=0: ego +x becomes world +y
    out = transform_points(pts, (0.0, 0.0, math.pi / 2), (0.0, 0.0, 0.0))
    assert np.allclose(out, [[0.0, 1.0], [0.0, 2.0]], atol=1e-9), out

    # round trip
    out2 = transform_points(out, (0.0, 0.0, 0.0), (0.0, 0.0, math.pi / 2))
    assert np.allclose(out2, pts, atol=1e-9), out2

    print("OK: transform_points(pred_pose -> current pose) convention;")
    print("    yaw90 example:", out[0].round(6).tolist())
    print("    max_prediction_age default = 1.0s; inference latency >1s will be stale/braked.")


if __name__ == "__main__":
    main()
